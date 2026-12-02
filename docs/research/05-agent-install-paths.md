# E. Installing an Agent Skill (SKILL.md repo) across AI coding agents

Research date: **2026-12-02**. Every claim below comes from a page or source file fetched on that date unless it is marked **[UNCONFIRMED]** or **[INFERRED]**. Raw copies of the fetched pages are in `(raw page copy, not included) next to this file.

Notation: `~` = home directory. On Windows, `~` means `%USERPROFILE%` (for example `C:\Users\<you>`). Only a few vendors state the Windows path outright; where a vendor does not, the Windows path is marked [INFERRED].

---

## 0. Key findings for a repo with `SKILL.md` at its root

1. **`.agents/skills/` is the closest thing to a universal path.** Codex, Gemini CLI, Cursor, GitHub Copilot, OpenCode, Devin Desktop/Windsurf, Roo Code, Goose, Amp, Kiro (CLI 3.7.1+) and Antigravity all read `<project>/.agents/skills/<name>/SKILL.md`. Most of them also read `~/.agents/skills/<name>/`. **Claude Code does not read `.agents/skills`**: its documented locations are `~/.claude/skills` and `.claude/skills` only. **Cline's docs do not list `.agents/skills`** either; they list `.cline/skills`, `.clinerules/skills` and `.claude/skills`.
2. **Several agents also read `.claude/skills/` for compatibility:** GitHub Copilot, OpenCode, Cline, Goose, Amp and Devin CLI. Cursor's docs say "Grok Build" does too (see the Cursor section).
3. **Folder name must equal the `name` field.** The spec requires it, and Roo, Cline and Amp enforce it.
4. **`npx skills add owner/repo` supports a root `SKILL.md`.** Its discovery list starts with "Root directory (if it contains `SKILL.md`)".
5. **`gh skill install` may not.** It auto-discovers `skills/*/SKILL.md`, and you can force a path with a `.../SKILL.md` argument. Whether it finds a SKILL.md at the repo root is **[UNCONFIRMED]**. The safest layout puts the skill at `skills/<name>/SKILL.md`, or documents `gh skill install owner/repo SKILL.md`, which is also [UNCONFIRMED].
6. **Kiro IDE's "Import skill from a repository URL"** requires the URL to "point to a subdirectory in the repository, not the repository root". **A root-level SKILL.md cannot be imported by URL in the Kiro IDE.**
7. **Claude Code plugin marketplace with a root SKILL.md works. I tested it locally with Claude Code 2.1.334.** The test used a `.claude-plugin/marketplace.json` with `"source": "./"` and a `.claude-plugin/plugin.json`. `claude plugin validate .` passed. `claude plugin marketplace add ./dir` and `claude plugin install` both succeeded. `claude plugin details` showed `Skills (1)`. This worked with and without `"skills": ["./"]` in plugin.json.

**Recommended repo layout for maximum reach** (my synthesis, not from any one vendor):
```
repo/
├── .claude-plugin/
│   ├── marketplace.json     # Claude Code: /plugin marketplace add owner/repo
│   └── plugin.json          # Claude Code plugin manifest ("skills": ["./"])
├── SKILL.md                 # name: <repo-skill-name>; folder name == name once installed
├── references/  scripts/  assets/
└── README.md                # per-agent install table (see section 20)
```
Optionally mirror the skill as `skills/<name>/` (a symlink or copy) so that `gh skill`, Kiro import-by-URL and other `skills/*/SKILL.md` scanners find it.

---

## 1. Agent Skills open standard (agentskills.io)

- Source: https://agentskills.io/specification (also https://agentskills.io/specification.md), checked 2026-12-02. **Confidence: high.**
- **Directory:** `skill-name/SKILL.md` is required. `scripts/`, `references/` and `assets/` are optional, and any other files are allowed.
- **Frontmatter fields:**

| Field | Required | Constraints |
|---|---|---|
| `name` | Yes | 1–64 chars. Lowercase `a-z`, `0-9` and `-` only. Cannot start or end with `-`. No `--`. **Must match the parent directory name.** |
| `description` | Yes | 1–1024 chars, non-empty. Say what the skill does and when to use it. |
| `license` | No | License name or a reference to a bundled license file |
| `compatibility` | No | 1–500 chars. Environment requirements |
| `metadata` | No | String→string map |
| `allowed-tools` | No | Space-separated pre-approved tools. **Experimental** |

- **Size guidance:** metadata is about 100 tokens and is loaded at startup. The instructions body should stay **under 5,000 tokens**. **Keep SKILL.md under 500 lines.** Reference files should be one level deep and use relative paths.
- **Validation:** `skills-ref validate ./my-skill` (https://github.com/agentskills/agentskills/tree/main/skills-ref).
- **Client implementation guide** (https://agentskills.io/client-implementation/adding-skills-support.md): clients should scan `<project>/.<client>/skills/`, `<project>/.agents/skills/`, `~/.<client>/skills/` and `~/.agents/skills/`. The guide calls `.agents/skills/` "a widely-adopted convention for cross-client skill sharing". The spec itself does not mandate locations. Some clients also scan `.claude/skills/`.
- **Client showcase** (https://agentskills.io/clients): lists Amp, Claude/Claude Code, Codex, Cursor, Gemini CLI, GitHub Copilot/VS Code, Goose, Kiro, OpenCode, Roo Code, Junie, OpenHands, Factory, Letta, Mistral Vibe, Trae and others. **Windsurf, Cline, Antigravity and Aider are not on the showcase list.** Windsurf, Cline and Antigravity do support skills according to their own docs.

## 2. `skills` CLI (vercel-labs/skills, `npx skills`)

- Sources: https://github.com/vercel-labs/skills (README, `docs/agents.md`, `docs/commands.md`, `docs/creating-skills.md`, main branch pushed 2026-12-02), checked 2026-12-02. **Confidence: high.**
- Requires **Node.js 22.20+**. The README says it supports "OpenCode, Claude Code, Codex, Cursor and 75 more".
- **Syntax:**
```bash
npx skills add owner/repo                       # interactive: choose skills and agents; project scope by default
npx skills add owner/repo -g                    # global (user) scope
npx skills add owner/repo --skill my-skill -a claude-code -a codex -y
npx skills add owner/repo@v1.2.3 --skill my-skill   # pin a tag or commit
npx skills add https://github.com/owner/repo/tree/main/skills/my-skill
npx skills add ./local-path
npx skills add owner/repo --list                # list without installing
npx skills add owner/repo --all                 # all skills to all agents
npx skills list | find | check | update | remove | init | use | install | sync
```
  Options: `-g/--global`, `-a/--agent <agents...>`, `-s/--skill <names|glob>`, `-l/--list`, `--copy` (copy instead of symlink), `--rename`, `-y/--yes`, `--all`, `-q`, `--bypass-audit`. Project installs are recorded in `skills-lock.json`, and the files go to `.agents/skills/<name>`, which is then symlinked to each agent's folder.
- **Discovery inside the source repo:** the root directory (if it contains SKILL.md), `skills/`, `skills/.curated/`, `skills/.experimental/`, `skills/.system/`, `.agents/skills/` and every agent-specific dir. It walks each container up to 3 levels deep. It also reads skills declared in `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`. Custom paths go in a `skills.sh.json` `paths` field.
- **Agent → path table** (selected rows, verbatim from docs/agents.md):

| Agent | `--agent` | Project | Global |
|---|---|---|---|
| Claude Code | `claude-code` | `.claude/skills/` | `~/.claude/skills/` |
| Codex, Cline, Warp, Zed, Pi, Kimi… | `codex`, `cline`, … | `.agents/skills/` | `~/.agents/skills/` |
| Amp | `amp` | `.agents/skills/` | `~/.config/agents/skills/` |
| Antigravity | `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` |
| Cursor | `cursor` | `.agents/skills/` | `~/.cursor/skills/` |
| Gemini CLI | `gemini-cli` | `.agents/skills/` | `~/.gemini/skills/` |
| GitHub Copilot | `github-copilot` | `.agents/skills/` | `~/.copilot/skills/` |
| OpenCode | `opencode` | `.agents/skills/` | `~/.config/opencode/skills/` |
| Goose | `goose` | `.goose/skills/` | `~/.config/goose/skills/` |
| Kiro CLI | `kiro-cli` | `.kiro/skills/` | `~/.kiro/skills/` |
| Roo Code | `roo` | `.roo/skills/` | `~/.roo/skills/` |
| Windsurf | `windsurf` | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` |
| Devin for Terminal | `devin` | `.devin/skills/` | `~/.config/devin/skills/` |
| Grok Build | `grok` | `.grok/skills/` | `~/.grok/skills/` |
| AiderDesk | `aider-desk` | `.aider-desk/skills/` | `~/.aider-desk/skills/` |

- **Discrepancy:** for Cline the CLI writes to `.agents/skills/`, but Cline's own docs do not list that directory (section 10). Plain Aider is not listed. "AiderDesk" is a separate product.

## 3. GitHub CLI `gh skill` (alternative installer)

- Sources: https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills and https://cli.github.com/manual/gh_skill_install, checked 2026-12-02. **Confidence: high.**
- Public preview. Needs **gh 2.90.0+**.
- Commands: `gh skill search TOPIC`, `gh skill preview OWNER/REPO SKILL`, `gh skill install OWNER/REPO [SKILL][@TAG|@SHA] [--pin v] [--agent <id>] [--scope project|user] [--dir path] [--all] [--force] [--from-local]`, `gh skill update [--all]`, `gh skill publish [--dry-run|--fix]`.
- Defaults: `--agent github-copilot` and `--scope project`. About 50 agent ids are supported: claude-code, cursor, codex, gemini-cli, antigravity, amp, cline, goose, kiro-cli, opencode, roo, warp, junie, grok and others. At project scope, Copilot, Cursor, Codex, Gemini CLI, Antigravity, Amp, Cline, OpenCode and Warp share `.agents/skills`.
- Discovery uses `skills/*/SKILL.md`, including nested prefixes. A `.../SKILL.md` argument forces a path. Root-level SKILL.md discovery is **[UNCONFIRMED]**.
- Installing writes provenance (repo, ref, tree SHA) into the installed SKILL.md frontmatter.

---

## 4. Claude Code (CLI, desktop app "Code" tab, VS Code)

- Sources: https://code.claude.com/docs/en/skills.md, https://code.claude.com/docs/en/claude-directory.md, https://code.claude.com/docs/en/desktop.md, all checked 2026-12-02. **Confidence: high.**
- **Native support:** yes. Claude Code is the originator of the format.
- **Paths:**
  - User: `~/.claude/skills/<skill-name>/SKILL.md`. On Windows `~/.claude` resolves to `%USERPROFILE%\.claude` (documented), or to `CLAUDE_CONFIG_DIR` if that is set.
  - Project: `.claude/skills/<skill-name>/SKILL.md`. Claude Code loads this from the start directory and every parent up to the repo root. Nested `<subdir>/.claude/skills` load on demand.
  - Enterprise: `.claude/skills/` inside the managed-settings dir, for example `/etc/claude-code/.claude/skills/` on Linux.
  - Plugin: `<plugin>/skills/<name>/SKILL.md`, invoked as `/plugin-name:skill-name`.
  - `~/.claude/skills/synced/` is **reserved** for skills synced from claude.ai. Do not name a skill `synced`.
  - Claude Code does **not** list `.agents/skills` anywhere in its docs.
- **Frontmatter:** all fields are optional, and `description` is recommended. Claude Code extensions include `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `allowed-tools`, `disallowed-tools`, `model`, `effort`, `context: fork`, `agent`, `background`, `hooks`, `paths` and `shell`. `license` and `compatibility` are accepted but ignored. **The combined `description` + `when_to_use` is truncated at 1,536 chars** in the skill listing. If `name` is omitted, it defaults to the directory name.
- **Install:** copy or clone the folder into one of the paths above, or use `npx skills add owner/repo -a claude-code [-g]`, or install as a plugin (section 6).
- **Restart:** not needed. Claude Code watches `~/.claude/skills`, project `.claude/skills` and `--add-dir` dirs live. If a new skill doesn't appear, run `/reload-skills`. Plugin changes need `/reload-plugins` or a restart.
- **Invocation:** automatic (the model matches the description) or `/skill-name`. In the desktop app, type `/` or use **+ → Slash commands**. Desktop local sessions load `~/.claude/skills/`. Cowork and cloud sessions do **not** read `~/.claude/skills/`; they use skills synced from the claude.ai account.
- **Fallback:** `CLAUDE.md` (not needed).

## 5. Claude.ai web / Claude Desktop app (chat & Cowork): upload a ZIP

- Sources: https://support.claude.com/en/articles/12512180-using-skills-in-claude and https://support.claude.com/en/articles/12512198-how-to-create-custom-skills, checked 2026-12-02. **Confidence: high.**
- **Native support:** yes. Available on Free, Pro, Max, Ultra, Team and Enterprise. It requires **Code execution and file creation** ("Create and edit files"), turned on in Settings → Capabilities. On Team/Enterprise, an owner must enable Skills in Organization settings → Plugins & skills → Policy.
- **Install:** **Customize → Skills → "Upload a skill"**, then upload a ZIP. **The ZIP must contain the skill folder as its root**: `my-skill.zip/my-skill/SKILL.md`, not files loose at the ZIP root. The folder name should match the skill name. Toggle the skill on afterwards.
- **Help-center limits differ from the spec:** `name` max 64 chars, and `description` **max 200 characters** (help article wording). Keep the description ≤200 chars if you want to be safe on claude.ai. The spec allows 1024.
- **Invocation:** automatic. Claude decides when to use it.
- **Sync:** enabled account skills also load in Claude Code (v2.1.273+, signed in with claude.ai) under `~/.claude/skills/synced/`, in Cowork, and in the Office add-ins. Team/Enterprise users can share or publish to the org.
- **For our release:** attach a ready `<name>.zip` (folder-at-root) to each GitHub Release.

## 6. Claude Code plugin marketplace (`/plugin marketplace add owner/repo`)

- Sources: https://code.claude.com/docs/en/plugin-marketplaces.md, https://code.claude.com/docs/en/plugins/marketplace-reference.md, https://code.claude.com/docs/en/plugins/manifest-reference.md, https://code.claude.com/docs/en/discover-plugins.md, https://code.claude.com/docs/en/plugins/publish.md, all checked 2026-12-02. **Confidence: high. Locally verified with Claude Code 2.1.334.**
- **marketplace.json** goes at `<repo>/.claude-plugin/marketplace.json`. Required: `name`, `owner` (with `owner.name` required) and `plugins[]`. Each entry needs `name` and `source`. Relative `source` paths resolve from the repo root (the dir containing `.claude-plugin/`), must start with `./`, and cannot contain `..`. `"."`/`"./"` means the root itself. Other source types: `{ "source": "github", "repo": "owner/repo", "ref"?, "sha"? }`, `{ "source": "git-subdir", "url": "owner/repo", "path": "sub/dir" }`, `url`, `archive`, `npm`, `command`. Names may use letters, digits, `.`, `_` and `-`, and must start with a letter or digit. **Reserved names** include `agent-skills`, `anthropic-agent-skills`, `claude-plugins-official`, names starting `claudeai-`, and others.
- **plugin.json** goes at `<plugin-root>/.claude-plugin/plugin.json` and is optional. Only `name` is required (kebab-case). **The name cannot start with `claude-`, `anthropic-` or `cc-plugin-`, and `claude`/`anthropic` as a whole word triggers a warning.** `"skills"` accepts paths that add to the default `skills/` scan, and `"."`/`"./"` names the plugin root, so a root SKILL.md works. Keep the entry name in marketplace.json and the plugin.json name identical.
- **Minimal valid example** (a repo whose root holds SKILL.md; this passed `claude plugin validate` and installed):
```json
// .claude-plugin/marketplace.json
{
  "name": "video-effects-marketplace",
  "description": "Marketplace for the video-effects skill",
  "owner": { "name": "Your Name" },
  "plugins": [
    { "name": "video-effects", "source": "./", "description": "One-line description" }
  ]
}
```
```json
// .claude-plugin/plugin.json
{
  "name": "video-effects",
  "description": "One-line description",
  "version": "0.1.0",
  "author": { "name": "Your Name" },
  "skills": ["./"]
}
```
  Variants for a multi-plugin repo: `"source": "./plugins/foo"`, `"source": { "source": "github", "repo": "owner/other-repo" }` or `"source": { "source": "git-subdir", "url": "owner/monorepo", "path": "tools/foo" }`.
- **User commands:**
```text
/plugin marketplace add owner/repo            # or owner/repo#v1.0.0 to pin
/plugin install video-effects@video-effects-marketplace
# one step (v2.1.275+): /plugin install video-effects --marketplace owner/repo
# shell: claude plugin marketplace add owner/repo && claude plugin install video-effects@video-effects-marketplace [--scope user|project|local]
```
  In a session, `/plugin install` opens the details panel so the user can choose a scope. Shell installs load on next start or after `/reload-plugins`. **The skill becomes `/video-effects:video-effects`**, because plugin skills are namespaced. Desktop app: **+ → Add plugins** in a local Code-tab session. Authors can validate with `claude plugin validate .`, and test without a marketplace via `claude --plugin-dir ./repo`.
- **Note:** `npx skills add` also reads `.claude-plugin/marketplace.json` and `plugin.json`. Codex's ChatGPT desktop app reads a "legacy-compatible" `$REPO_ROOT/.claude-plugin/marketplace.json` (section 7).

## 7. OpenAI Codex (CLI, IDE extension, ChatGPT desktop app)

- Sources: https://developers.openai.com/codex/skills, https://developers.openai.com/codex/plugins/build, and the source file `openai/codex` `codex-rs/ext/skills/src/host_roots.rs` (main @ `1396b2e0`, 2026-12-02), all checked 2026-12-02. **Confidence: high.**
- **Native support:** yes ("open agent skills standard"). `name` and `description` are required.
- **Paths (docs):**
  - REPO: `$CWD/.agents/skills`, `$CWD/../.agents/skills`, up to `$REPO_ROOT/.agents/skills`
  - USER: **`$HOME/.agents/skills`**
  - ADMIN: `/etc/codex/skills`
  - SYSTEM: bundled (`skill-creator`, `skill-installer`)
- **Answer to (b): does Codex read `~/.codex/skills` or `~/.agents/skills`? Both.** The docs list only `~/.agents/skills` for user skills. The source code also still scans `$CODEX_HOME/skills` (default `~/.codex/skills`), with this comment in `host_roots.rs`:
  > `// Deprecated user skills location ($CODEX_HOME/skills), kept for backward compatibility.`
  
  followed by `home_dir.join(".agents").join("skills")`. It also scans `<project>/.codex/skills` (Project config-layer folder) and `/etc/codex/skills`. **Use `~/.agents/skills`.** `~/.codex/skills` works but is deprecated.
  Permalink: https://github.com/openai/codex/blob/1396b2e0e72648cb63530dd2e968ee8dd8508da3/codex-rs/ext/skills/src/host_roots.rs
- **Windows:** `%USERPROFILE%\.agents\skills` [INFERRED from `home_dir`].
- **Install:** copy the folder; ask Codex `$skill-installer <name or repo URL>`; or run `npx skills add owner/repo -a codex`.
- **Restart:** "Codex detects skill changes automatically. If an update doesn't appear, restart Codex."
- **Invocation:** implicit (by description), or explicit with `/skills` or by typing `$` to mention a skill (`$my-skill`). In ChatGPT it is `@skill`. An optional `agents/openai.yaml` sets the display name and `policy.allow_implicit_invocation: false`.
- **Plugins (optional):** `codex plugin marketplace add owner/repo [--ref main]`, and `/plugins` in the CLI. Marketplace files live at `$REPO_ROOT/.agents/plugins/marketplace.json` and `~/.agents/plugins/marketplace.json`, plus a **legacy-compatible `$REPO_ROOT/.claude-plugin/marketplace.json`** that the ChatGPT desktop app reads. The plugin manifest is a root `plugin.json` (agent-plugins.org schema), with `.codex-plugin/plugin.json` as a fallback.
- **Fallback:** `AGENTS.md`.

## 8. Gemini CLI

- Source: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md (mirrored at https://geminicli.com/docs/cli/skills/), checked 2026-12-02. **Confidence: high.**
- **Native support:** yes, based on agentskills.io.
- **Paths:** user `~/.gemini/skills/` or the **`~/.agents/skills/`** alias. Workspace `.gemini/skills/` or the **`.agents/skills/`** alias. Within a tier, `.agents/skills` wins. Skills can also come bundled in extensions. Windows: `%USERPROFILE%\.gemini\skills` [INFERRED].
- **Install CLI:**
```bash
gemini skills install https://github.com/owner/repo.git [--path sub/dir] [--scope user|workspace] [--consent]
gemini skills list --all
gemini skills uninstall my-skill --scope workspace
```
  In a session: `/skills list`, `/skills link <path> [--scope]`, `/skills enable|disable <name>`, `/skills reload`.
- **Restart:** not needed. Use `/skills reload`. Discovery otherwise happens at session start.
- **Invocation:** the model calls `activate_skill` when the description matches, and **the user must approve a consent prompt** before the skill loads.
- **Fallback:** `GEMINI.md`.

## 9. Cursor (docs now branded "Grok Build")

- Source: https://cursor.com/docs/context/skills, checked 2026-12-02. **Note:** the page title is "Agent skills | SpaceXSI Docs" and the body calls the product **"Grok Build"**. I report the content as served. **Confidence: medium-high** (paths are clear; the branding change is surprising).
- **Native support:** yes ("Agent Skills is an open standard").
- **Paths (Agents Window):** project **`.agents/skills/`** and `.cursor/skills/`. User **`~/.agents/skills/`** and `~/.cursor/skills/`. The Terminal UI reads `./.grok/skills/`, `~/.grok/skills/` and `~/.agents/skills/`. The docs say "`~/.agents/skills/` is the only directory both surfaces read". They also say: "For compatibility, Grok Build also loads skills from `.claude/skills/`, `.codex/skills/`, `~/.claude/skills/`, `~/.codex/skills/`". Nested `.cursor/skills/` folders in subdirectories are scoped to that subtree.
- **Install:** there is no URL install of a single skill. "Skills aren't imported on their own." To install from GitHub, package the skills as a plugin with a **`.cursor-plugin/marketplace.json`**, import the repo in Customize → From GitHub Repository, then install the plugin. Otherwise copy the folder, or use `npx skills add owner/repo -a cursor`.
- **Restart:** not documented ("When Grok Build starts, it automatically discovers skills") **[UNCONFIRMED whether hot reload]**.
- **Invocation:** automatic, or type `/` and pick the skill. `disable-model-invocation: true` makes it manual-only.
- **Fallback:** `.cursor/rules/*.mdc`, `AGENTS.md`.

## 10. Cline

- Source: https://docs.cline.bot/features/skills, checked 2026-12-02. **Confidence: high.**
- **Native support:** yes. Activated through a `skills` tool, with a toggle per skill.
- **Paths:** project `.cline/skills/` (recommended), `.clinerules/skills/` and `.claude/skills/`. Global `~/.cline/skills/` (macOS/Linux) and **`C:\Users\USERNAME\.cline\skills\` (Windows, documented)**. A global skill wins over a project skill with the same name. **`.agents/skills` is not listed**, although `npx skills` and `gh skill` install Cline to `.agents/skills`. Treat that as **[UNCONFIRMED] for Cline** and prefer `.cline/skills` or `.claude/skills`.
- **Rules:** `name` must exactly match the directory name. Keep SKILL.md under 5k tokens.
- **Install:** copy the folder ("Cline will detect them automatically"), or use **New skill…** in the Skills tab.
- **Invocation:** automatic, or a slash command `/skill-name`. Manage skills under the scale icon → Skills tab.
- **Fallback:** `.clinerules/`.

## 11. Roo Code

- Source: https://docs.roocode.com/features/skills, checked 2026-12-02. **Confidence: high for the docs.** **Warning: the GitHub repo `RooCodeInc/Roo-Code` is archived** (`archived: true`, last push 2026-05-15). The product is unmaintained.
- **Paths (documented, Windows included):** global `~/.roo/skills/<name>/SKILL.md` and `~/.agents/skills/<name>/SKILL.md` (Windows `%USERPROFILE%\.roo\skills\…` and `%USERPROFILE%\.agents\skills\…`). Project `.roo/skills/` and `.agents/skills/`. Mode-specific variants are `skills-<modeSlug>/`, for example `.roo/skills-code/`.
- **Rules:** `name` must equal the directory or symlink name. 1–64 chars, lowercase, no `--`. Description 1–1024 chars.
- **Restart:** not needed. File watchers detect SKILL.md changes.
- **Invocation:** automatic. No dedicated skill slash command is documented.
- **Fallback:** `.roo/rules/`, custom instructions.

## 12. GitHub Copilot (VS Code agent mode, Copilot CLI, cloud/coding agent)

- Sources: https://docs.github.com/en/copilot/concepts/agents/about-agent-skills, https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills, https://code.visualstudio.com/docs/agents/reference/agent-skills-reference, https://code.visualstudio.com/docs/copilot/customization/agent-skills, all checked 2026-12-02. **Confidence: high.**
- **Native support:** yes, in the Copilot app, Copilot CLI, cloud agent, code review, and agent mode in VS Code, Visual Studio and JetBrains.
- **Paths (GitHub docs):** project `.github/skills`, `.claude/skills` or **`.agents/skills`**. Personal `~/.copilot/skills` or **`~/.agents/skills`**. For **cloud sandbox sessions**, personal skills must live in `.copilot/skills` in your *dotfiles* repo. The cloud agent otherwise uses the repo's project skills.
- **VS Code reference:** the Copilot harness uses `.github/skills/` and `~/.copilot/skills/`. The Claude harness uses `.claude/skills/` and `~/.claude/skills/`. The Codex harness uses `.agents/skills/` and `~/.agents/skills/`. The deprecated local harness also reads `.claude/` and `.agents/`. `chat.agentSkillsLocations` is deprecated.
- **Install:** `gh skill install owner/repo [skill]` (section 3). VS Code also offers **Customization Marketplace (Preview)** → Install. Copilot CLI has `copilot skill add <FILE|URL|DIRECTORY>`. Otherwise copy the folder.
- **Restart:** Copilot CLI uses `/skills reload`. VS Code: start a new session with the harness.
- **Invocation:** automatic, or `/skill-name` in chat (VS Code and CLI). Manage in the CLI with `/skills list|get|add|remove`.
- **Fallback:** `.github/copilot-instructions.md`, `AGENTS.md`.

## 13. OpenCode

- Source: https://opencode.ai/docs/skills/, checked 2026-12-02. **Confidence: high.**
- **Paths:** global `~/.config/opencode/skills`, with compatibility dirs **`~/.claude/skills`** and **`~/.agents/skills`**. Project `.opencode/skills`, with compatibility dirs `.claude/skills` and `.agents/skills`. Project dirs are searched from cwd up to the filesystem root. Extra dirs or HTTP catalogs go in the `"skills": [...]` array in `opencode.json`. Windows path **[UNCONFIRMED]**.
- **Notes:** the skill **ID comes from the directory name**, and frontmatter `name` is only a display label. Skills without a `description` are not advertised. `disable-model-invocation: true` (or `metadata.opencode/autoinvoke: false`) hides the skill from the model.
- **Invocation:** the model calls the `skill` tool. A user can mention **`@skill-id`**. Permissions use `{ "action": "skill", ... }` rules.
- **Restart:** not documented **[UNCONFIRMED]**.
- **Fallback:** `AGENTS.md`.

## 14. Windsurf → now "Devin Desktop" (Devin Local agent)

- Sources: https://docs.windsurf.com/windsurf/cascade/skills, which **308-redirects** to https://docs.devin.ai/desktop/devin-local/customizations, and https://docs.devin.ai/cli/extensibility/skills/overview.md, checked 2026-12-02. The Devin docs index describes "the transition from Windsurf to Devin Desktop". **Confidence: medium-high.**
- **Native support:** yes. Skills use progressive disclosure, with `name` (lowercase/digits/hyphens) and `description`.
- **Paths (Devin Desktop / Devin Local):** workspace `.devin/skills/<name>/`, which also reads **`.agents/skills/`** and legacy **`.windsurf/skills/`**. Global `~/.config/devin/skills/<name>/`, which also reads **`~/.agents/skills/`**.
- **Devin CLI:** additionally reads `~/.codeium/<channel>/skills/` (`windsurf`, `windsurf-next`, `windsurf-insiders`), `~/.kiro/skills/`, `.claude/skills/`, `.github/skills/`, `.codex/skills/` and `.kiro/skills/`. **Windows (documented):** `%APPDATA%\devin\skills\<name>\SKILL.md`.
- **Install:** copy the folder. Plugins can be installed from GitHub with `devin plugins` and expose `/<plugin>:<skill>`. `npx skills -a windsurf` targets `.windsurf/skills/` and `~/.codeium/windsurf/skills/`.
- **Invocation:** automatic, or `/skill-name`.
- **Fallback:** `.devin/rules/`, legacy `.windsurf/rules/*.md`, `.windsurfrules`, `AGENTS.md`.

## 15. Goose

- Source: https://goose-docs.ai/docs/guides/context-engineering/using-skills. The old `block.github.io/goose/...` URL now 404s and points to goose-docs.ai. Checked 2026-12-02. **Confidence: high.**
- **Native support:** yes, through the built-in Skills platform extension, which is enabled by default.
- **Paths:** global **`~/.agents/skills/`**, project **`.agents/skills/`**, plugins `~/.agents/plugins/<plugin>/`. For backward compatibility Goose also reads `.goose/skills/`, `.claude/skills/`, `~/.claude/skills/` and platform config dirs. (`npx skills -a goose` uses `.goose/skills` and `~/.config/goose/skills`.) Windows **[UNCONFIRMED]**.
- **Invocation:** automatic, or ask "Use the X skill…". In the CLI, `/skills <name> [<name>…]` loads skills. `goose skills list` lists them.
- **Restart:** skills are discovered at session start, so start a new session **[INFERRED]**.
- **Fallback:** `.goosehints`, `AGENTS.md`.

## 16. Amp

- Source: https://ampcode.com/docs/markdown/customize/skills (lastModified 2026-10-21), checked 2026-12-02. **Confidence: high.**
- **Paths, in precedence order (first `name` wins):** `~/.config/agents/skills/` → `~/.agents/skills/` → `~/.config/amp/skills/` → project `.agents/skills/` (and parents) → `.claude/skills/` → `~/.claude/skills/` → `~/.claude/plugins/cache/` → `amp.skills.path` → personal and workspace hosted skill repos → official skills. Amp searches up to 5 levels deep. Windows **[UNCONFIRMED]**.
- **Install:** `amp skill add <github repo | git URL | local path>` (add `--global` for `~/.config/agents/skills/`), or ask Amp "Install the skills from github.com/owner/repo". `amp skills list [--json]`.
- **Restart:** not needed. Ask "Reload my skills" (the `reload_skills` tool).
- **Invocation:** automatic, or ask Amp to use the skill. No slash syntax is documented. Plugin skills are `<plugin>:<skill>`.
- **Rule:** in hosted repos, the directory name must equal `name`.
- **Fallback:** `AGENTS.md`.

## 17. Kiro (IDE + CLI)

- Source: https://kiro.dev/docs/skills/, checked 2026-12-02. **Confidence: high.**
- **Paths:** workspace `.kiro/skills/` (IDE, CLI, Web, Mobile). Global `~/.kiro/skills/` (IDE and CLI). **Kiro CLI 3.7.1+** also reads `.agents/skills/` and `~/.agents/skills/`, with `.kiro` winning on conflict. Whether the IDE reads `.agents/skills` is **[UNCONFIRMED]**. Custom agents must list skills in `resources`, for example `"skill://.kiro/skills/*/SKILL.md"`.
- **Install (IDE):** Skills panel → **+ → Import a skill** → from a repository URL (GitHub/GitLab) or from a folder. **The URL must point to a skill subdirectory, not the repo root.** It defaults to the `main` branch. Imported skills "work immediately".
- **Invocation:** automatic, or `/skill-name`, with text after it passed as context.
- **Fallback:** `.kiro/steering/`, Powers.

## 18. Google Antigravity (App, CLI `agy`, IDE)

- Source: https://antigravity.google/docs/skills, checked 2026-12-02. **Confidence: high.**
- **Paths:** workspace **`<root>/.agents/skills/<skill>/`** (also read in each parent up to the repo root; legacy `.agent/skills` is still supported). Global **`~/.gemini/config/skills/<skill>/`**. The CLI also reads `~/.gemini/antigravity-cli/skills/`, `~/.gemini/skills/` and plugin skills in `~/.gemini/config/plugins/<plugin>/skills/`. The IDE also reads the legacy `~/.gemini/antigravity/skills/`. Windows **[UNCONFIRMED]**.
- **Install:** copy the folder, or `agy plugin install https://github.com/<owner>/<repo>` (also `agy plugin install ./path` and `agy plugin list`).
- **Restart:** CLI uses `/skills reload` or a new conversation.
- **Invocation:** automatic, or `/<skill-name>`.
- **Fallback:** Rules (`AGENTS.md`/`GEMINI.md`-style workspace rules).

## 19. Aider

- Sources: https://aider.chat/docs/usage/conventions.html, checked 2026-12-02. A GitHub code search of `Aider-AI/aider` found no `SKILL.md` or `AGENTS.md` handling. The latest release is v0.86.0 (2025-08-09). **Confidence: high that there is no native support.**
- **Native support:** **no.**
- **Fallback:** load the skill as read-only context: `aider --read SKILL.md` or `/read SKILL.md` in chat. To always load it, add it to `.aider.conf.yml`:
```yaml
read: [path/to/skill/SKILL.md]
```
  Referenced files under `references/` have to be added with `/read` by hand. Note that "AiderDesk", a separate GUI, *does* support skills (`.aider-desk/skills/`) according to the `npx skills` table.

---

## 20. Compatibility table

| Agent | Native SKILL.md | Project path(s) | User/global path(s) | Install command | Reload / restart | User invocation | Fallback | Conf. |
|---|---|---|---|---|---|---|---|---|
| Claude Code (CLI/desktop/VS Code) | Yes | `.claude/skills/<n>/` | `~/.claude/skills/<n>/` (Win `%USERPROFILE%\.claude\skills`) | `/plugin marketplace add owner/repo` + `/plugin install p@m`; `npx skills add owner/repo -a claude-code` | Live watch; `/reload-skills`; plugins `/reload-plugins` | auto or `/name` (plugin: `/plugin:name`) | CLAUDE.md | High |
| Claude.ai / Desktop chat & Cowork | Yes | n/a | Account (Customize → Skills) | Upload ZIP (folder at ZIP root) | Toggle on | auto | Project instructions | High |
| OpenAI Codex | Yes | `.agents/skills/` (cwd→repo root); `.codex/skills` (code) | `~/.agents/skills/` (docs); `~/.codex/skills` deprecated but read (code); `/etc/codex/skills` | `$skill-installer`; `npx skills add -a codex`; `codex plugin marketplace add owner/repo` | Auto-detect; else restart | auto, `$name`, `/skills` | AGENTS.md | High |
| Gemini CLI | Yes | `.gemini/skills/`, `.agents/skills/` | `~/.gemini/skills/`, `~/.agents/skills/` | `gemini skills install <git-url> [--path] [--scope]` | `/skills reload` | auto (with consent prompt) | GEMINI.md | High |
| Cursor ("Grok Build") | Yes | `.agents/skills/`, `.cursor/skills/` (+ `.claude`/`.codex` compat) | `~/.agents/skills/`, `~/.cursor/skills/` | Plugin via `.cursor-plugin/marketplace.json`; `npx skills add -a cursor` | [UNCONFIRMED] | auto or `/name` | `.cursor/rules`, AGENTS.md | Med-High |
| GitHub Copilot (VS Code/CLI/cloud) | Yes | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.copilot/skills/`, `~/.agents/skills/` | `gh skill install owner/repo [skill]`; `copilot skill add <url>` | CLI `/skills reload`; VS Code new session | auto or `/name` | copilot-instructions.md, AGENTS.md | High |
| OpenCode | Yes | `.opencode/skills/`, `.claude/skills/`, `.agents/skills/` | `~/.config/opencode/skills/`, `~/.claude/skills/`, `~/.agents/skills/` | `npx skills add -a opencode`; `skills` array in opencode.json | [UNCONFIRMED] | auto (skill tool) or `@id` | AGENTS.md | High |
| Windsurf → Devin Desktop | Yes | `.devin/skills/`, `.agents/skills/`, `.windsurf/skills/` | `~/.config/devin/skills/`, `~/.agents/skills/` (CLI also `~/.codeium/windsurf/skills/`; Win `%APPDATA%\devin\skills`) | copy; `devin plugins`; `npx skills add -a windsurf` | [UNCONFIRMED] | auto or `/name` | `.devin/rules`, `.windsurfrules`, AGENTS.md | Med-High |
| Cline | Yes | `.cline/skills/`, `.clinerules/skills/`, `.claude/skills/` | `~/.cline/skills/` (Win `C:\Users\<u>\.cline\skills`) | copy (auto-detected); `npx skills -a cline` writes `.agents/skills` [UNCONFIRMED that Cline reads it] | auto-detect | auto or `/name` | `.clinerules/` | High |
| Roo Code (archived repo) | Yes | `.roo/skills/`, `.agents/skills/` (+ `skills-<mode>/`) | `~/.roo/skills/`, `~/.agents/skills/` (Win documented) | copy; `npx skills -a roo` | File watcher | auto | `.roo/rules/` | High (product archived) |
| Goose | Yes | `.agents/skills/` (+ `.goose/`, `.claude/` compat) | `~/.agents/skills/` (+ `~/.claude/skills/`) | copy; `npx skills -a goose` | New session [INFERRED] | auto, "use X skill", `/skills name` | .goosehints, AGENTS.md | High |
| Amp | Yes | `.agents/skills/`, `.claude/skills/` | `~/.config/agents/skills/`, `~/.agents/skills/`, `~/.config/amp/skills/`, `~/.claude/skills/` | `amp skill add <repo|url|path> [--global]` | "Reload my skills" | auto / ask | AGENTS.md | High |
| Kiro | Yes | `.kiro/skills/` (+ `.agents/skills/` in CLI ≥3.7.1) | `~/.kiro/skills/` (+ `~/.agents/skills/` CLI) | IDE: Import skill from repo URL (**subdir only**) / folder | Works immediately | auto or `/name` | `.kiro/steering/` | High |
| Antigravity | Yes | `.agents/skills/` (legacy `.agent/skills`) | `~/.gemini/config/skills/` (CLI also `~/.gemini/skills/`) | `agy plugin install https://github.com/owner/repo` | CLI `/skills reload` | auto or `/name` | Rules | High |
| Aider | **No** | n/a | n/a | n/a | n/a | n/a | `aider --read SKILL.md` / `.aider.conf.yml` `read:` | High |

### Things I could not confirm from a primary source
- Whether `gh skill install owner/repo` discovers a **root-level** SKILL.md. Its docs only promise `skills/*/SKILL.md` plus explicit `.../SKILL.md` paths.
- Whether **Cline** reads `.agents/skills/`. The `npx skills` and `gh skill` tools assume it does, but Cline's docs don't list it.
- Whether the **Kiro IDE** reads `.agents/skills/` (documented for CLI 3.7.1+ only).
- Hot-reload behavior in Cursor, OpenCode and Devin Desktop.
- Windows paths for Gemini CLI, Codex, OpenCode, Goose, Amp, Antigravity and Cursor. They are presumably `%USERPROFILE%\…` equivalents, but that is not stated.
- Why the Cursor docs carry "Grok Build / SpaceXSI" branding. I did not research it further; the paths are reported as served.
- Claude.ai's 200-char description limit comes from the help center and conflicts with the 1024 in the spec. Keep descriptions ≤200 chars for claude.ai uploads to be safe.
