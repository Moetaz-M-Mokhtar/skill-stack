# Skills evaluation notes

Last updated: 2026-12-14

## How we decide
- For each area, pick **one base skill** and add the best rules from the others as plain instructions.
- Leave out the other skills' programs, hooks and auto-updates.
- Read every script, hook and settings file before installing anything. Lock each source to an exact version (commit).
- Avoid anything that runs automatically on every turn, keeps memory between sessions, or pulls in web content, unless it is clearly worth the risk.

## Design: decided
- **Base:** UI UX Pro Max (nextlevelbuilder/ui-ux-pro-max-skill, tested at commit dc79809, MIT licence).
  - Local Python scripts and data files only. No network access, no hooks.
- **Borrow from Impeccable** (pbakaus/impeccable, tested at commit e6b98ea, Apache 2.0): its rule list, `reference/craft-floor.md`.
  - Skip its program: it downloads and runs a prebuilt executable.
  - Skip its hooks: they run after every edit, at session start and at the end of each turn.

### Test result (Larder landing page, same brief for both)
- **Pro Max:** clean and accessible, but generic: centred headline, app mockup, three feature cards.
- **Impeccable's rules:** distinctive (shelf price tags, blue and yellow), with a working list at the top of the page. Riskier.
- **Why Impeccable can disappoint:** it is a long process (questions, a page for choosing directions, image mockups, a reviewer agent). When its program or any step is missing, it falls back to plain rules.

### Before the merge is finished
1. **Settle the conflicts.** Pro Max's suggestions include fonts Impeccable calls overused: Inter (×50), Space Grotesk (22), Outfit (20), Cormorant (20), Playfair Display (10). They also include glassmorphism, bento grids, gradient text and rows of feature cards. Rule: Pro Max proposes, Impeccable's rules veto, then pick a replacement.
2. **Remove the calls to Impeccable's program.** Replace `impeccable shot` with a Playwright screenshot and `impeccable font-fetch` with a Google Fonts link.
3. **Licence:** keep Impeccable's copyright notice and note what was changed (credits file in the skill folder).
4. **Prompt injection:** none found in Pro Max's data files. The two hits were false alarms ("ui.shadcn.com").
5. **Test on more page types:** a dashboard, a form-heavy screen, a mobile app screen and "fix an existing page", each as Pro Max alone vs Impeccable rules vs the merged skill.
6. **Context cost:** Pro Max's main instructions are about 19 KB and Impeccable's rule list about 4 KB. Keep the merged skill under roughly 25 KB and load detailed files only when needed.
7. **Install only the merged skill**, so the originals don't compete to load.
8. **Read all of Pro Max's Python code.** So far only scanned for network access and running other programs.
9. **Lock versions** and read the changes before taking any update.
10. **Final self-check:** accessibility plus taste checklist, with a screenshot reviewed at desktop and mobile sizes.

## Other areas still to compare
- **Coding workflow (first priority):** Superpowers vs GSD vs BMAD vs gstack. Rule overlays: Karpathy, Pocock, ECC, Ponytail.
- **Diagrams and slides:** Diagram Design vs Archify. PPT Master vs Anthropic's built-in pptx skill.
- **Writing:** Humanizer vs Marketing Skills vs I Have ADHD.
- **Research:** Last 30 Days vs Agent Reach vs Graphify vs Understand Anything vs the built-in deep-research skill. Highest prompt-injection exposure.
- **Memory and token saving:** Claude-Mem vs Headroom vs Caveman vs no plugin, just a good CLAUDE.md. Highest risk.
- **Video:** OpenMontage vs HyperFrames. Both run code, so check closely.

## Coding workflow: reviewed 2026-12-14 (read the code, no side-by-side run yet)
| Repo (commit) | Size | Runs automatically | Verdict |
|---|---|---|---|
| obra/superpowers (522986d) | 15 skills | 1 SessionStart hook: injects a local file (~3 KB); no network | **Base** |
| forrestchang/andrej-karpathy-skills (2c60614) | 1 skill, 2.5 KB, no code | nothing | **Add** |
| mattpocock/skills (dc4eb4d) | 40 skills, no network code | nothing (git-guardrails installs a safety hook only if asked) | **Cherry-pick**: tdd, grilling, to-spec, diagnosing-bugs, git-guardrails |
| gsd-build/get-shit-done (bdcaab2) | 67 commands, 33 agents, ~700 KB | installer adds up to 13 hooks; checks npm for updates every session | Skip; borrow the idea of its read-injection scanner |
| bmad-code-org/BMAD-METHOD (466d382) | 54 skills | hooks on 4 events (runs Python via uv) | Skip |
| garrytan/gstack (888aa86) | 72 skills, 1.3 MB of instructions, ~1,100 code files | update check and second-model reviews on by default (they send code to Codex) | Skip; maybe borrow review checklists as text |
| affaan-m/everything-claude-code (4adeee6) | 571 skills, 5.6 MB | hooks on 6 events, plus an MCP config | Skip |

## Other areas: quick scan only (keyword-based, not a full audit)
- **Add:**
  - blader/humanizer: instructions only, no code.
  - anthropics/skills: from Anthropic; docx, pptx, xlsx and pdf are already built in.
  - trailofbits/skills: from a well-known security firm. Cherry-pick individual skills, not the plugin hooks.
- **Cherry-pick the text only:**
  - coreyhaines31/marketingskills: 53 skills; skip their scripts that call outside services.
  - Leonxlnx/taste-skill: a second source of design-taste rules to compare with Impeccable.
- **Use only in a throwaway session with no secrets:**
  - mvanhorn/last30days-skill: can read X login cookies from your browser (opt-in) and has a Stop hook.
  - Panniantong/Agent-Reach.
  - safishamsi/graphify and Lum1104/Understand-Anything: both have hooks. Run them on demand and don't install the hooks.
- **Skip:**
  - thedotmack/claude-mem: hooks on 6 events, including every prompt you send; about 1,500 code files; MCP servers.
  - chopratejas/headroom: telemetry on by default; sits in front of all your model traffic.
  - JuliusBrussee/caveman: telemetry on by default, stored with your IP address.
- **Only if you actually make video or decks:**
  - calesthio/OpenMontage: 141 skills.
  - heygen-com/hyperframes: about 6,100 code files.
  - hugohe3/ppt-master: compare with the built-in pptx skill first.
- **Only if job hunting:** santifer/career-ops. Its npm install runs a script automatically, and it adds a SessionStart hook and an MCP config.
- **Not found yet:** Ponytail, Archify, Diagram Design, I Have ADHD, Rea. Need links.
