# Installing skill-stack

skill-stack is a set of folders, each with a `SKILL.md` file. Most coding agents now read that format, so the same skills work in Claude Code, Codex, Gemini CLI, Antigravity, GitHub Copilot CLI, OpenCode and Cursor. Claude Code gets the most: it runs the plugin with its two hooks and two review subagents. The other agents get the skills, plus one line you add to their instructions file.

Requirements: `python3` (the design skill's scripts) and, optionally, `node` (the brainstorming visual page). Nothing in skill-stack uses the network.

Repository: https://github.com/Moetaz-M-Mokhtar/skill-stack

## What works where

| Part | Claude Code | Other agents |
|---|---|---|
| All 24 skills | Yes | Yes |
| Workflow loaded at session start (`using-superpowers`) | Automatic (SessionStart hook) | Add one line to the instructions file (below) |
| `Skills check` enforced when a turn ends | Yes (Stop hook) | No. The skill still asks for the line; nothing enforces it |
| Review subagents (`agents/adversarial-modeler`, `agents/sharp-edges-analyzer`) | Yes | No. `differential-review` and `sharp-edges` do the same work inline |
| `git-guardrails-claude-code` | Yes | Claude Code only: it installs a Claude Code hook |

## Claude Code

From GitHub:

```bash
claude plugin marketplace add Moetaz-M-Mokhtar/skill-stack
```

```bash
claude plugin install skill-stack@skill-stack-local
```

From a local copy instead, replace the first command with:

```bash
claude plugin marketplace add /path/to/skill-stack
```

Restart Claude Code and run `/plugin` to check that **skill-stack** is enabled. To update after pulling a new version: `claude plugin marketplace update skill-stack-local`, then `claude plugin update skill-stack@skill-stack-local`. To remove it: `claude plugin uninstall skill-stack@skill-stack-local`.

## Other agents

Clone the repository once:

```bash
git clone https://github.com/Moetaz-M-Mokhtar/skill-stack.git
```

Then run the installer for your agent. It only copies the skill folders and prints the instructions line to add. Add `--project /path/to/repo` to install into one repository instead of your home folder, and `--force` to replace skills that are already there (for updates).

| Agent | Command | Installs to (user / `--project`) | Instructions file for the extra line |
|---|---|---|---|
| Codex | `sh skill-stack/install.sh codex` | `~/.agents/skills` / `<repo>/.agents/skills` | `~/.codex/AGENTS.md` or the repo's `AGENTS.md` |
| Gemini CLI | `sh skill-stack/install.sh gemini` | `~/.gemini/skills` / `<repo>/.gemini/skills` | `~/.gemini/GEMINI.md` or the repo's `GEMINI.md` |
| Antigravity | `sh skill-stack/install.sh antigravity` | `~/.gemini/config/skills` / `<repo>/.agents/skills` | `~/.gemini/GEMINI.md` or the repo's `AGENTS.md` |
| GitHub Copilot CLI | `sh skill-stack/install.sh copilot` | `~/.copilot/skills` / `<repo>/.github/skills` | the repo's `AGENTS.md` or `.github/copilot-instructions.md` |
| OpenCode | `sh skill-stack/install.sh opencode` | `~/.config/opencode/skills` / `<repo>/.opencode/skills` | the repo's `AGENTS.md` |
| Cursor | `sh skill-stack/install.sh cursor --project /path/to/repo` | `<repo>/.cursor/skills` (project only) | a rule in `.cursor/rules/` or the repo's `AGENTS.md` |
| Any of Codex, Gemini CLI, Copilot CLI, OpenCode | `sh skill-stack/install.sh agents` | `~/.agents/skills`, the shared folder they all read | as above |

The line to add to the instructions file:

```text
Before any task, read the using-superpowers skill and follow it, including the Skills check line before your final message.
```

Restart the agent, or reload its skills (`/skills reload` in Copilot CLI, `/skills` in Gemini CLI), and check that the skills are listed (Codex: type `$`; Gemini CLI: `gemini skills list`; Copilot CLI: `copilot skill list`; Cursor: type `/` in Agent chat; Antigravity: the Customizations menu in the agent panel).

Each `using-superpowers/references/<agent>-tools.md` file tells the skills how to map their actions ("dispatch a subagent", "create a todo") to that agent's own tools. The skills read the right file themselves.

**Version notes.** These folders match each agent's documentation as of December 2026, and some have moved between versions. If an agent doesn't list the skills, check its current docs: Antigravity's global folder has also been `~/.gemini/antigravity/skills`, and older Codex builds used `~/.codex/skills`. Copying works better than symlinking (Codex has been reported to skip symlinked skills).

To uninstall, delete the copied skill folders from the folder listed above, and remove the line from the instructions file.

## Sources

- Codex: [Agent Skills](https://developers.openai.com/codex/skills)
- Gemini CLI: [Agent Skills](https://geminicli.com/docs/cli/skills/), [Managing Agent Skills](https://geminicli.com/docs/cli/using-agent-skills/)
- Antigravity: [Agent skills](https://antigravity.google/docs/skills)
- GitHub Copilot CLI: [Adding agent skills](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)
- OpenCode: [Agent Skills](https://opencode.ai/docs/skills)
- Cursor: [Agent Skills](https://cursor.com/docs/skills)
