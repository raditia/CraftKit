# CLAUDE.md

CraftKit (`@raditia/craftkit`) is the source of truth for AI coding rules, skills, commands and agents that `sync.sh` distributes into Claude Code, Cursor, Gemini CLI and Codex CLI. The product is the markdown in `rules/`, `skills/`, `commands/`, `agents/`, `partials/` plus the bash and hooks that distribute it. Those rules are installed into your own session, so editing them changes future behavior for every synced tool.

Only what no check can catch lives here. Mechanical invariants live in `check.sh`, each check's header comment saying why it exists; read the relevant one instead of expecting prose.

## Gate

```bash
bash check.sh                 # exit 0 before every commit
bash sync.sh; bash sync.sh    # first prints "Sync complete.", second reports only "(up to date)"
```

Any `+`/`-` line on the second sync is a diff-skip bug. `sync.sh` writes into `$HOME`, so run it into a fixture (`HOME=$(mktemp -d) bash sync.sh`) when you must not touch your installed copy. When you fix a new class of bug, add a check and watch it fail before it passes.

## Content model

| Dir | Becomes |
|-----|---------|
| `rules/*.md` | always-on, unless frontmatter `platform:` scopes it |
| `skills/<name>/SKILL.md` | slash command `/<name>`; `alwaysApply: true` makes it a rule instead |
| `commands/*.md` | orchestrator workflows that spawn agents |
| `agents/*.md` | cold subagents: they inherit no rule and no CLAUDE.md |
| `partials/*.md` | installs nowhere; spliced into a host via frontmatter `craftkitInject:` |

`craftkitInject: a, b` resolves each name as `partials/` then `rules/` then `skills/`. Prefer it over copying rule text into an agent. Deleting or renaming a source file uninstalls the old name on the next sync.

## Judgment the checks cannot make

- **Conflict check first.** Before adding content, scan `rules/ skills/ commands/ agents/ partials/` for the same concept, trigger phrase, or an opposite rule. On a hit, stop and ask: extend existing, replace, or keep both (and why).
- **Token audit.** Every line must change behavior versus the default. Content already in an always-on rule is referenced, not repeated. Prose that fits a table or bullet becomes one.
- **Naming.** A skill's directory name is its slash command and `skills/` stays flat. Platform skills take a prefix (`fe-`, `android-`, `ios-`); general skills take a bare name.
- **Discovery tree.** A new or renamed skill also updates the skill tree in `rules/using-agent-skills.md` and the README, and gets a routing entry in `hooks/craftkit-routing.js`, whose text mirrors that rule's routing table.
- **Writing.** State the target behavior rather than the ban. One strong concept word beats a list of adjectives. End steps on a checkable bound. A skill's `description` decides when it is invoked, so front-load its trigger. No em-dashes in prose.
- **Version bump.** Bump `package.json`, the README `# craftkit \`vX.Y.Z\`` header and a new top `## vX.Y.Z — YYYY-MM-DD` section in `CHANGELOG.md`, sized by the change: major for a revamp or removed/renamed skill or changed install behavior, minor for anything new or extended, patch for a fix that adds nothing. A mixed release takes the largest. Name the kind in the commit message.
- **Renaming a managed-block marker** migrates the block already on users' disks first (`sync.sh:craftkit_migrate_markers`) and changes every adapter in one release, or each adapter appends a second block.
- **Retiring a tool adapter** takes two releases: first a teardown pass that replays the adapter's own uninstalls over its state files, then deletion.
- **Never edit installed files** (`~/.claude/`, `~/.cursor/`, `~/GEMINI.md`, `~/.codex/`, `~/.agents/skills/`). Edit source here.
