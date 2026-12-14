#!/bin/sh
# Prints the Superpowers "using-superpowers" guide so it is in context at session start.
# Reads one local file. No network, no other commands.
f="$(dirname "$0")/../skills/using-superpowers/SKILL.md"
[ -r "$f" ] && cat "$f"
exit 0
