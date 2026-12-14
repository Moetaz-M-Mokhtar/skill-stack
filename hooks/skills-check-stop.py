#!/usr/bin/env python3
"""Stop hook: holds Claude to the `Skills check:` line that using-superpowers requires.

Runs once when a turn ends. Reads only the local transcript file. No network.
Blocks (exit 2, reason on stderr) at most once per stop when, in a turn that edited files:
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
    """Return [(skill, 'ran'|'skipped', rest_of_segment)] for every known skill named in one `|` segment."""
    found, taken = [], segment
    for name in names:  # longest first, so "using-git-worktrees" wins over shorter overlaps
        m = re.search(rf"(?<![\w-])(?:[\w-]+:)?{re.escape(name)}(?![\w-])", taken)
        if m:
            found.append((m.start(), name))
            taken = taken[:m.start()] + " " * (m.end() - m.start()) + taken[m.end():]
    if not found:
        return []
    last_end = max(segment.find(n, pos) + len(n) for pos, n in found)
    status = STATUS.search(segment, last_end) or STATUS.search(segment)
    word = status.group(1).lower() if status else "skipped"
    verdict = "ran" if word == "ran" else "skipped"
    rest = segment[status.end():] if status else ""
    return [(name, verdict, rest) for _, name in sorted(found)]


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

    edited = any(b.get("type") == "tool_use" and b.get("name") in EDIT_TOOLS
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
