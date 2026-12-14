#!/bin/bash
# PreToolUse hook: blocks destructive git commands. Fails closed: if the input can't be read, it blocks.
# A seatbelt against accidents, not a security boundary (a determined command can still hide git, e.g. via eval).

block() { echo "BLOCKED: $1 The user has prevented you from doing this." >&2; exit 2; }

command -v jq >/dev/null 2>&1 || block "git-guardrails needs jq to read the command, and jq is not installed."

INPUT=$(cat)
COMMAND=$(printf '%s' "$INPUT" | jq -r '.tool_input.command // empty' 2>/dev/null) \
  || block "git-guardrails could not parse the hook input."
[ -n "$COMMAND" ] || exit 0

# Normalise: every run of whitespace (tabs, newlines, doubled spaces) becomes one space.
NORM=$(printf '%s' "$COMMAND" | tr -s '[:space:]' ' ')

# Drop git's global options so "git -C dir push" and "git -c k=v push" read as "git push".
GLOBAL_OPT='(-C [^ ]+|-c [^ ]+|--[a-z-]+=[^ ]+|--(git-dir|work-tree|namespace|exec-path|super-prefix|config-env) [^ ]+|--[a-z-]+|-[pPh])'
NORM=$(printf '%s' "$NORM" | sed -E ":a; s/(^|[^[:alnum:]_.-])git ${GLOBAL_OPT} /\1git /; ta")

DANGEROUS=(
  'git push( |$)'
  'git reset( [^;&|]*)? --hard'
  'git clean( [^;&|]*)? (-[a-zA-Z]*f|--force)'
  'git branch( [^;&|]*)? (-[a-zA-Z]*D|--delete [^;&|]*--force|--force [^;&|]*--delete)'
  'git (checkout|restore)( --)? \.( |$|;|&|\|)'
)

for pattern in "${DANGEROUS[@]}"; do
  if printf '%s' "$NORM" | grep -qE "(^|[^[:alnum:]_.-])$pattern"; then
    block "'$COMMAND' matches dangerous pattern '$pattern'."
  fi
done

exit 0
