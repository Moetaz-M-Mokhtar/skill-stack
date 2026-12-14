#!/bin/sh
# Copy the skill-stack skills into another coding agent's skills folder.
# Usage: sh install.sh <agent> [--project DIR] [--force]
#   agent: agents | codex | gemini | copilot | opencode | antigravity | cursor
#   --project DIR  install into that repository instead of your home folder
#   --force        overwrite skills that already exist there
# Claude Code uses the plugin instead: see INSTALL.md.
# Copies files only. No network access, no settings changed.
set -eu

here="$(cd "$(dirname "$0")" && pwd)"
agent="${1:-}"; [ -n "$agent" ] || { sed -n '2,8p' "$0"; exit 2; }
shift
project=""; force=0
while [ $# -gt 0 ]; do
  case "$1" in
    --project) project="${2:?--project needs a folder}"; shift 2 ;;
    --force) force=1; shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done

if [ -n "$project" ]; then
  case "$agent" in
    agents|codex|antigravity) dest="$project/.agents/skills" ;;
    gemini) dest="$project/.gemini/skills" ;;
    copilot) dest="$project/.github/skills" ;;
    opencode) dest="$project/.opencode/skills" ;;
    cursor) dest="$project/.cursor/skills" ;;
    *) echo "unknown agent: $agent" >&2; exit 2 ;;
  esac
  notes_file="AGENTS.md in $project"
  [ "$agent" = gemini ] && notes_file="GEMINI.md in $project"
else
  case "$agent" in
    agents|codex) dest="$HOME/.agents/skills" ;;
    gemini) dest="$HOME/.gemini/skills" ;;
    copilot) dest="$HOME/.copilot/skills" ;;
    opencode) dest="$HOME/.config/opencode/skills" ;;
    antigravity) dest="$HOME/.gemini/config/skills" ;;
    cursor) echo "Cursor: use --project DIR (Cursor reads .cursor/skills in the repository)." >&2; exit 2 ;;
    *) echo "unknown agent: $agent" >&2; exit 2 ;;
  esac
  case "$agent" in
    gemini|antigravity) notes_file="$HOME/.gemini/GEMINI.md" ;;
    codex|agents) notes_file="$HOME/.codex/AGENTS.md" ;;
    *) notes_file="your agent's global instructions file" ;;
  esac
fi

mkdir -p "$dest"
copied=0; skipped=""
for d in "$here"/skills/*/; do
  name="$(basename "$d")"
  if [ -e "$dest/$name" ] && [ "$force" -eq 0 ]; then
    skipped="$skipped $name"; continue
  fi
  rm -rf "$dest/$name"
  cp -R "$d" "$dest/$name"
  copied=$((copied + 1))
done

echo "Copied $copied skills to $dest"
[ -z "$skipped" ] || echo "Skipped (already there; use --force to replace):$skipped"
cat <<EOF

One more step: add these lines to $notes_file so the agent loads the workflow
at the start of every session (Claude Code does this with a hook; other agents have none):

  Before any task, read the using-superpowers skill and follow it, including the
  Skills check line before your final message.

Restart the agent (or reload its skills) to pick them up.
EOF
