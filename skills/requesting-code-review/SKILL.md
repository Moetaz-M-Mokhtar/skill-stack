---
name: requesting-code-review
description: Use when completing tasks, implementing major features, or before merging to verify work meets requirements
---

# Requesting Code Review

Dispatch a code reviewer subagent to catch issues before they cascade. The reviewer gets precisely crafted context for evaluation — never your session's history.

**Core principle:** Review early, review often.

## When to Request Review

**Mandatory:**
- After completing major feature
- Before merge to main

**Optional but valuable:**
- When stuck (fresh perspective)
- Before refactoring (baseline check)
- After fixing complex bug

**Executing a plan?** superpowers:subagent-driven-development reviews each task with its own task reviewer, and both it and superpowers:executing-plans end with one whole-branch review using [code-reviewer.md](code-reviewer.md). Follow their review steps; don't add a review of your own after each task.

## How to Request

**1. Get git SHAs:**
```bash
BASE_SHA=$(git rev-parse HEAD~1)  # or: git merge-base origin/main HEAD
HEAD_SHA=$(git rev-parse HEAD)
```

**2. Dispatch code reviewer subagent:**

Dispatch a `general-purpose` subagent, filling the template at [code-reviewer.md](code-reviewer.md)

**Placeholders:**
- `[DESCRIPTION]` - Brief summary of what you built
- `[PLAN_OR_REQUIREMENTS]` - What it should do
- `[BASE_SHA]` - Starting commit
- `[HEAD_SHA]` - Ending commit

**3. Act on feedback:**
- Fix Critical issues immediately
- Fix Important issues before proceeding
- Note Minor issues for later
- Push back if reviewer is wrong (with reasoning)

## No Reviewer Available: Self-Review

Use this when you have no subagent tool, or your instructions let you start subagents only when your human partner asks and they haven't. Loading this skill is not their request.

1. **Reread the request** in your human partner's own words, not your summary of it.
2. **Read the whole diff**, new files included: `git status --short`, then `git diff` and each untracked file.
3. **Work through [code-reviewer.md](code-reviewer.md)** as the reviewer: "What to Check" and "Declined to judge".
4. **Run at least three inputs your tests don't cover**, chosen to break the change: a boundary, an unusual order of events, and another caller of the code you changed. Reading is not running.
5. **Fix what you find**, with a failing test first, then run the whole suite again.
6. **Report it as what it was:** `requesting-code-review ran (self-review, no separate reviewer)`. In the reply, say which inputs you tried and what the review found.

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I can't dispatch a reviewer, so I'll write `not run`" | The self-review above needs no subagent. Do it, then report it as a self-review. |
| "I'll just review the diff myself" (when you can dispatch) | You're the coordinator — reviewing the diff inline burns the context window you need to keep driving the work. Dispatch a reviewer subagent: the diff and the evaluation live in its context, and only the findings come back to you. |
| "The reviewer needs my whole session history to understand the change" | Hand it precisely crafted context, never your session's history. That keeps the reviewer on the work product, not your thought process. |

## Red Flags

**Never:**
- Skip review because "it's simple"
- Ignore Critical issues
- Proceed with unfixed Important issues
- Argue with valid technical feedback

**If reviewer wrong:**
- Push back with technical reasoning
- Show code/tests that prove it works
- Request clarification

See template at: [code-reviewer.md](code-reviewer.md)
