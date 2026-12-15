#!/usr/bin/env python3
"""Stop hook: holds Claude to the `Skills check:` line that using-superpowers requires.

Runs once when a turn ends. Reads only the local transcript file. No network.
Blocks (exit 2, reason on stderr) at most once per stop when, in a turn that edited files
(with an edit tool, or with a shell command that writes outside temporary folders):
  - the final reply has no `Skills check:` line,
  - a skill is marked `ran` but the Skill tool was never called for it in this session, or
  - a skill is marked `skipped` without a quoted user request that names a skill or process.
Fails open: any error, a missing transcript, or a second stop in a row lets the turn end.
"""
import json
import os
import re
import sys

EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
QUOTE = re.compile(r'["“”\'‘’]([^"“”\'‘’]{3,})["“”\'‘’]')
PROCESS_WORDS = re.compile(
    r"\b(skip|skipping|without|no|don'?t|do not|test|tests|testing|tdd|design|review|brainstorm\w*|"
    r"skill|skills|plan|planning|verif\w*|spec|process|mockup)\b", re.I)


# Shell commands that change files. A heuristic: it reads the command text and never runs it.
# Not detected: cp, mv, rm, and programs that write files themselves (formatters, generators).
WORD = r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|[^\s;|&<>()"'])+"""
HEREDOC = re.compile(r"(?m)^(?P<line>.*?<<-?[ \t]*(['\"]?)(?P<tag>\w+)\2.*)\n(?P<body>(?:.*\n)*?)[ \t]*(?P=tag)[ \t]*(?:\n|\Z)")
INTERPRETER = re.compile(r"\b(?:python[\d.]*|node|ruby|perl)\b")
SCRIPT_WRITES = re.compile(
    r"""\.write_(?:text|bytes)\(|\bopen\((?P<open>[^()\n]*),\s*(?:mode\s*=\s*)?\\?['"][wax]|\b(?:write|append)File(?:Sync)?\((?P<file>[^,\n]*)""")
SHELL = re.compile(rf"""
    (?:^|(?<=[\s;&|(]))cd\s+(?P<cd>{WORD})
  | (?:^|(?<=[\s;&|(]))(?P<var>[A-Za-z_]\w*)=(?P<value>\$\([^)]*\)|(?:{WORD})?)
  | (?P<fd>(?<!\S)\d)?&?>>?\|?[ \t]*(?P<redirect>{WORD})
  | \bsed\s+(?:-\S+\s+)*?(?:-\w*i\S*|--in-place\S*)\s+(?P<sed>(?:{WORD}|[ \t])+)
  | \bperl\s+(?:-\w+\s+)*?-\w*i\S*\s+(?P<perl>(?:{WORD}|[ \t])+)
  | \btee\s+(?:-\S+\s+)*(?P<tee>{WORD})
  | (?P<patch>\bgit\s+apply\b|(?:^|(?<=[\s;&|]))patch\s+-)
  | \b(?:python[\d.]*|node|ruby|perl)\s+(?:-\w+\s+)*?-[ce]\s+(?P<code>{WORD})
  | \x00(?P<script>\d+)\x00
  | \[\[.*?\]\] | \(\(.*?\)\)
  | (?P<open>\() | (?P<close>\))
  | "(?:\\.|[^"\\])*" | '[^']*'
""", re.X | re.M)
SCRATCH = re.compile(r"(?:/private)?/tmp(?:/|$)|/var/tmp(?:/|$)|/dev/|\$\{?TMPDIR\b|\$\(\s*mktemp\b")


def shell_edits(command):
    """True if a shell command appears to write a file outside temporary folders."""
    scripts = []

    def lift(m):  # heredoc text is data, unless it is fed to an interpreter
        if not INTERPRETER.search(m["line"].split("<<")[0].split("|")[-1].split(";")[-1]):
            return m["line"] + "\n"
        scripts.append(m["body"])
        return f"{m['line']} \0{len(scripts) - 1}\0\n"

    command = HEREDOC.sub(lift, command)
    values, in_scratch, outer = {}, False, []

    def expand(word):
        word = re.sub(r"[\"']", "", word)
        return re.sub(r"\$\{?(\w+)\}?", lambda m: values.get(m[1], m[0]), word)

    def scratch(word):
        path = expand(word)
        return bool(SCRATCH.match(path)) or (in_scratch and not path.startswith(("/", "~", "$")))

    def script_edits(code):
        return any(not SCRATCH.match((m["open"] or m["file"] or "").strip("\\'\" "))
                   for m in SCRIPT_WRITES.finditer(code))

    for m in SHELL.finditer(command):
        if m["cd"]:
            in_scratch = scratch(m["cd"])
        elif m["var"]:
            values[m["var"]] = expand(m["value"])
        elif m["open"]:
            outer.append(in_scratch)
        elif m["close"]:
            in_scratch = outer.pop() if outer else in_scratch
        elif m["redirect"]:
            if m["fd"] != "2" and not scratch(m["redirect"]):
                return True
        elif m["sed"] or m["perl"] or m["tee"]:
            if not scratch((m["sed"] or m["perl"] or m["tee"]).split()[-1]):
                return True
        elif m["patch"]:
            if not in_scratch:
                return True
        elif m["code"] or m["script"]:
            if not in_scratch and script_edits(m["code"] or scripts[int(m["script"])]):
                return True
    return False


def edits_files(tool):
    if tool.get("name") == "Bash":
        return shell_edits(str((tool.get("input") or {}).get("command", "")))
    return tool.get("name") in EDIT_TOOLS


def block(reason):
    sys.stderr.write(reason + "\n")
    sys.exit(2)


def load_events(path):
    events = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def blocks_of(event):
    content = (event.get("message") or {}).get("content")
    return content if isinstance(content, list) else []


def known_skills():
    skills_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills")
    return sorted(os.listdir(skills_dir), key=len, reverse=True)


STATUS = re.compile(r"\b(ran|skipped|skip|not (?:been )?run|wasn'?t run|weren'?t run|did ?n[o']t run)\b", re.I)


def parse_segment(segment, names):
    """Return [(skill, 'ran'|'skipped', text after the status)] for one `|` segment.

    A status belongs to the skills named before it. Skills named after it, in brackets or in
    quotes are explanation, unless they have a status of their own.
    """
    blank = lambda m: " " * len(m[0])
    text = re.sub(r'\([^)]*\)|"[^"]*"|“[^”]*”', blank, segment)
    marks = []
    for name in names:  # longest first, so "using-git-worktrees" wins over shorter overlaps
        pattern = rf"(?<![\w-])(?:[\w-]+:)?{re.escape(name)}(?![\w-])"
        marks += [(m.start(), name, None) for m in re.finditer(pattern, text)]
        text = re.sub(pattern, blank, text)
    marks += [(m.start(), None, m) for m in STATUS.finditer(text)]

    found, waiting, first = [], [], None
    for _, name, status in sorted(marks, key=lambda mark: mark[0]):
        if name:
            waiting.append(name)
            continue
        verdict = ("ran" if status[1].lower() == "ran" else "skipped", segment[status.end():])
        first = first or verdict
        found += [(name, *verdict) for name in waiting]
        waiting = []
    if not found:
        found = [(name, *(first or ("skipped", ""))) for name in waiting]
    return found


def is_user_prompt(event):
    if event.get("type") != "user" or event.get("isMeta"):
        return False
    content = (event.get("message") or {}).get("content")
    if isinstance(content, str):
        return True
    return any(b.get("type") == "text" for b in content or []) and not any(
        b.get("type") == "tool_result" for b in content or [])


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    if data.get("stop_hook_active"):
        return
    try:
        events = load_events(data["transcript_path"])
    except Exception:
        return

    turn_start = max((i for i, e in enumerate(events) if is_user_prompt(e)), default=0)
    turn = events[turn_start:]

    edited = any(b.get("type") == "tool_use" and edits_files(b)
                 for e in turn if e.get("type") == "assistant" for b in blocks_of(e))
    if not edited:
        return

    invoked = {str((b.get("input") or {}).get("skill", "")).split(":")[-1]
               for e in events if e.get("type") == "assistant" for b in blocks_of(e)
               if b.get("type") == "tool_use" and b.get("name") == "Skill"}

    final_text = ""
    for e in reversed(turn):
        texts = [b.get("text", "") for b in blocks_of(e) if e.get("type") == "assistant" and b.get("type") == "text"]
        if any(t.strip() for t in texts):
            final_text = "\n".join(texts)
            break

    match = re.search(r"Skills check:\s*(.+)", final_text)
    if not match:
        block("Skills check missing. This turn changed files, so your final reply needs the line "
              "`Skills check: <skill> ran | <skill> skipped: \"<user's words>\"` (see using-superpowers). "
              "Invoke any skill that applies and hasn't run, then rewrite your final reply with the line.")

    problems = []
    names = known_skills()
    entries = [entry for part in match.group(1).split("|")
               for entry in parse_segment(part.strip().strip("`"), names)]
    for name, status, rest in entries:
        if status == "ran" and name not in invoked:
            problems.append(f"`{name}` is marked ran, but the Skill tool was never called for it.")
        if status == "skipped":
            quotes = QUOTE.findall(rest)
            if not any(PROCESS_WORDS.search(q) for q in quotes):
                problems.append(f"`{name}` is marked skipped without a quote from the user that names "
                                "a skill or process (speed words like \"quick\" or \"keep it fast\" don't count).")
    if problems:
        block("Skills check not met:\n- " + "\n- ".join(problems) +
              "\nInvoke each of those skills now with the Skill tool, do what it says, "
              "then rewrite your final reply and its Skills check line.")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:
        pass
    sys.exit(0)
