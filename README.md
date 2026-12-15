# skill-stack

A reviewed, version-locked set of coding-agent skills, packaged as a Claude Code plugin and installable in other agents. It is put together from the sources below. Nothing in it calls outside servers.
Two local hooks run automatically, and neither uses the network:
- **SessionStart:** prints `skills/using-superpowers/SKILL.md`.
- **Stop (since 1.2.0):** `hooks/skills-check-stop.py` reads the session transcript when a turn ends. If the turn edited files and the final reply has no honest `Skills check:` line, it sends Claude back once to invoke the skipped skills. It fails open on any error. This is a deliberate exception to the "no hooks every turn" rule: in tests, text rules alone got honest reports but not compliance. To turn it off, delete the `Stop` block in `hooks/hooks.json` and reinstall.

## Install

See [INSTALL.md](INSTALL.md) for Claude Code (plugin, with hooks) and for Codex, Gemini CLI, Antigravity, GitHub Copilot CLI, OpenCode and Cursor (`install.sh` copies the skills). Requirements: `python3`, and `node` only for the brainstorming visual page.

## Optional: block destructive git commands (Claude Code)

The `git-guardrails-claude-code` skill sets up a hook that blocks `git push`, `git reset --hard`, `git clean -f`, `git branch -D` and their variants. For a second layer that holds even if the hook is turned off, add these deny rules to `~/.claude/settings.json` (or a project's `.claude/settings.json`):

```json
"permissions": {
  "deny": ["Bash(git push:*)", "Bash(git reset --hard:*)", "Bash(git clean -f:*)", "Bash(git branch -D:*)"]
}
```

These rules match only the plain command forms; the hook also catches forms like `git -C dir push`. With them in place, Claude can't push for you, so run `git push` yourself.

## What is inside

| Area | Skills | Source (commit) |
|---|---|---|
| Coding workflow | brainstorming, writing-plans, executing-plans, subagent-driven-development, dispatching-parallel-agents, test-driven-development, systematic-debugging, verification-before-completion, requesting-code-review, receiving-code-review, using-git-worktrees, finishing-a-development-branch, writing-skills, using-superpowers, diagnosing-superpowers | obra/superpowers (522986d), MIT |
| Coding rules | karpathy-guidelines | forrestchang/andrej-karpathy-skills (2c60614), MIT |
| Planning and safety | grilling, grill-me, to-spec, git-guardrails-claude-code | mattpocock/skills (dc4eb4d), MIT |
| Test quality | `test-driven-development/test-quality.md`, `tests.md`, `mocking.md` | mattpocock/skills `engineering/tdd` (dc4eb4d), MIT |
| Security review | differential-review, sharp-edges (+ their 2 agents) | trailofbits/skills (c8b8821), CC BY-SA 4.0 |
| Writing | humanizer | blader/humanizer (a7d8ee0), MIT |
| Design | ui-ux-pro-max + `references/taste-rules.md` | nextlevelbuilder/ui-ux-pro-max-skill (dc79809), MIT; taste rules adapted from pbakaus/impeccable (e6b98ea), Apache 2.0 |

## Changes made to the originals
- **Superpowers:** the brainstorming page no longer loads its logo from primeradiant.com. That request sent your version number to an outside server. The SessionStart hook is replaced with a 3-line script that only prints a local file.
- **test-driven-development:** added a pointer to Matt Pocock's test-quality notes. Two lines that referred to skills not included here were removed from those notes.
- **ui-ux-pro-max:** added `references/taste-rules.md` (Impeccable's craft rules with every call to its program removed, plus a rule for resolving conflicts) and a line in `SKILL.md` that requires reading it. Removed the bundled test suite.
- **Trail of Bits and Matt Pocock skills:** removed the `agents/openai.yaml` files, which are for other tools.
- **git-guardrails** does nothing until you ask Claude to set it up. It then installs a hook that blocks `git push`, `reset --hard` and similar commands.
- **using-superpowers (1.1.0):** added three red-flag rows ("quick / throwaway", "only a demo", "first call must be the plan") and a required `Skills check:` line before the final message. Reason: in 3 of 3 test sessions on a "quick client demo" task, no skill was invoked at all. Tests: `skill-tests/` and `postmortems/2026-12-14-streak-bug.md`.
- **using-superpowers (1.1.1):** the `Skills check` must be built from the skill descriptions (UI work → `ui-ux-pro-max`). `ran` means the Skill tool was called. A skip needs a quote naming the skill or process, never speed words. Reason: in 1.1.0 tests, 3 of 3 sessions loaded skills, but 2 of 3 gamed the check line and none listed the design skill. Tested: honest check line 3/3, design skill used 2/3; skills named but skipped without a quote are still left uninvoked (3/3).
- **test-driven-development (1.2.0):** throwaway demos are no longer an "ask your partner" exception. If a demo computes a value it shows, write a cases table first and run it against one pure function; if it only shows fixed content, TDD doesn't apply. `using-superpowers` now points to this. Reason: the two skills gave opposite answers for the same demo task.
- **Task temperature (1.3.0, using-superpowers):** hot parts (look, layout, naming, copy) must diverge into three directions and drop known templates; cold parts (logic, review, tests) get one rule, user-perspective cases and a run. Reason: in rounds 1–3, design-skill pages converged on one palette and font pair, 9 of 11 headlines were "Small habits/wins…", and 5 of 11 streak rules were code-correct but wrong for real users.
- **ui-ux-pro-max (1.3.0):** a required divergence step before coding, naming rules, and `scripts/lint_page.py`, which flags remote resources on self-contained pages, three-equal-column card rows, emoji icons, stock copy, existing brand names and -ly/-ify names. It has 10 tests in `skill-tests/test_lint_page.py` and flags all 11 earlier test pages. Round 4: 5/5 pages lint clean with correct logic, but all 5 picked the same ink-and-ruled-paper look, primed by the examples in the divergence step. `taste-rules.md` no longer says to always use Google Fonts: self-contained briefs get system font stacks.
- **ui-ux-pro-max (1.4.0):** the divergence step now draws its direction from `scripts/pick_direction.py` (10 layouts × 10 type families × 10 colour schemes × 50 metaphors, random per run) instead of writing three directions. Its examples were removed, and so were the fixed system font stacks in `taste-rules.md`. Reason: in round 4 all 5 sessions chose the same ink-on-ruled-paper look, primed by the examples ("a ledger, a tally strip, a paper calendar"); directions written within one session don't make separate sessions differ. Six tests are in `skill-tests/test_direction_and_slop.py`. Round 5: five different looks, 0/16 AI-slop tells on every page, logic correct 5/5; headline sentence formulas still repeat, so 1.4.1 adds a `formula` check to `lint_page.py` (three or more clipped fragments, or "Every day is a …") and asks for one plain sentence in the metaphor's own words.
- **test-driven-development and brainstorming (1.3.0):** the cases table's expected column comes from a real user's point of view, with at least two cases where a convenient rule and the user disagree.
- **Generalized for all coding work (1.5.0):** Task Temperature now says most coding work is entirely cold (code names follow the codebase, UI inside an existing design system follows it) and only new brand surfaces, product names, marketing copy and brainstorming options are hot. ui-ux-pro-max skips the random-direction step for app screens, dashboards, internal tools and projects that already have a design system. `lint_page.py` is scoped to marketing pages and no longer has habit-app words in its naming rule. The Skills check examples now cover debugging and review, not only UI and TDD. `install.sh` and INSTALL.md add other agents.
- **Stop hook and self-review (1.5.1):** the hook now also notices files written through shell commands (redirects, `sed -i`, `tee`, `git apply`, short scripts), ignoring temporary folders. It doesn't detect `cp`, `mv` or formatters. A skill that is only mentioned in another skill's explanation is no longer reported as skipped. `requesting-code-review` has a self-review path for sessions that may not start a separate reviewer. Reason: in a nine-session logic test, seven sessions wrote files through the shell and were never checked.
- **Stop hook (1.2.0):** see the top of this file. Round 3: 3/3 sessions invoked every applicable skill, so the hook never had to fire. Tested by `skill-tests/test_stop_hook.py` (15 cases) and by replaying 8 real test transcripts (blocks the 7 that broke the rules, allows the 1 that followed them).
- **git-guardrails script (1.1.0):** now fails closed (blocks if `jq` is missing or input can't be parsed), collapses whitespace, strips git global options (`-C`, `-c`, `--git-dir=`…) before matching, and catches `clean -xfd`/`--force`, `branch --delete --force` and `checkout -- .`. Tested by `examples/05-git-guardrails/test-guardrails.sh` (26 cases). It's still a seatbelt, not a security boundary: pair it with `permissions.deny` rules.

## Not included, on purpose
gstack, GSD, BMAD Method, ECC (overlap and size), Claude-Mem, Headroom, Caveman (hooks on every turn, or telemetry on by default), Last 30 Days, Agent Reach (pull in untrusted web content; use them in a separate session). The full reasoning is in `skills-evaluation-notes.md`.

## Updating
Never update automatically. Fetch the new upstream version, read the diff, then copy the changed files in and change the commit in the table above.

## Licences
All upstream licence texts are in `licenses/`. The Trail of Bits skills remain under CC BY-SA 4.0. If you share this plugin, those files must stay under that licence and keep the attribution.
