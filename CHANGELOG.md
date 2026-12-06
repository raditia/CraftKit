# Changelog

Every notable change to craftkit, newest first. Each entry is what the release actually
changed and why it was needed — the reasoning is kept because most of these fixes exist to
stop a bug that had already shipped and gone unnoticed.

Versions are cut by `.github/workflows/release.yml` on push to `main`: it reads the version
from the README header and this file's matching `## <version>` section for the release notes.

## v1.65.0 — 2026-12-06

### Root instructions shrink to what an ablation showed they earn

A blinded ablation (`evals/ablation/`, pre-registered before any run) gave 18 sandboxed agents two real
repo tasks under three instruction sets: the full 27.7 KB CLAUDE.md plus the global craftkit layer, a
pruned 3.7 KB domain CLAUDE.md, and a 0.2 KB root. Scores were 19.5, 20 and 19.5 of 20; the full set
cost 2.2x per run. Under the registered rule both larger sets were dropped. `check.sh` already enforced
every mechanical requirement the prose described, so the prose was redundant.

- `CLAUDE.md` and `AGENTS.md` are the minimal root. The deleted text is recoverable from `a8bfa62`.
- `CONTRIBUTING.md` drops its restated check list and a stale claim that npm publishing is manual.
- `rules/using-agent-skills.md`'s `Skill authoring rules` section points at `check.sh` and
  `scripts/sync-twice.sh` instead of the deleted CLAUDE.md checklist.
- `check.sh` refuses to start when `mktemp -d` fails. Inside Claude Code's sandbox it deleted the whole
  checkout: `_csx="$(cd "$(mktemp -d)" && pwd -P)"` resolved to `$PWD` and a later `rm -rf` removed it.
  Check 46 rejects that shape; confirmed failing on the original line.
- Check 44 rejects bash 4+ syntax and check 45 keeps `ensure_tools` behind `AGENTIC_SETUP=1`, replacing
  prose. Both confirmed failing on an injected violation.
- `scripts/sync-twice.sh` syncs into a throwaway HOME twice and fails on warnings or a non-idempotent
  second run, so the two-sync gate is one command. Confirmed failing on an injected redo line.

## v1.64.0 — 2026-11-26

### Skill usage metrics, papercuts and routing evals

Inspired by Uber Engineering's "How Uber Evals 1 Million Agent Skill Invocations a Month":
skills improve when someone can see which ones fire, which misbehave, and whether routing
still picks the right one.

- **Usage log (opt-in, Claude Code only).** New hook `craftkit-skill-usage.js` on
  `PostToolUse` and `PostToolUseFailure` for `Skill`, registered only with `skill.metrics=on`
  or `CRAFTKIT_SKILL_METRICS=1`. It appends skill, session, project folder name and an error
  flag to `~/.craftkit/skill-usage.jsonl` (0600), never prompts, args or output, and fails
  open. Off leaves sync output and installed state unchanged, and a sync removes a hook an
  earlier opted-in sync added. `scripts/skill-usage.js` reports calls, sessions, first and
  last use per skill and command, plus the never-used list.
- **Papercuts.** `using-agent-skills` tells the agent to append one line to
  `~/.craftkit/papercuts.jsonl` when a skill, hook or gate misbehaves, then continue.
- **Routing evals.** `evals/routing.tsv` (prompt, expected skill or `none`, 2+ rows per skill
  and command) and `scripts/skill-evals.js`, an on-demand runner over `claude -p` that costs
  API calls and is not part of `check.sh` or CI. New check 43 guards the file: well-formed
  rows, expected names that resolve, and 2+ rows per skill and command.

## v1.63.0 — 2026-11-09

### Director mode sizes each spawn's model to the work

Director mode said when to delegate but not on what model, so spawns inherited the
director's model or an agent's frontmatter pin regardless of the job. Rule 12a gains a
**Model** bullet, mirrored in the routing hook's Director line. The main session is expected
to be opus-class (the user sets it; the session says so once when it is not), overriding the
everyday default for the director only. Every spawn passes `model:` as the family alias of
its tier (derived from the concrete id the tier line carries), and that outranks an agent's
frontmatter pin. The tier comes from the existing Model routing section rather than a second
list: locate, map, read-only search, and pattern-matching reviews go to cheapest; bounded
edits, reviews, and test runs to everyday; its escalation and fusion triggers to escalate. Tiers stay
derived from entitlements: haiku / sonnet / opus on a personal plan, sonnet / opus / fable
on enterprise.

## v1.62.0 — 2026-10-27

### New skill: `/clarity`, for prose that keeps its facts

`/humanizer` strips AI-writing tells, but it is a third-party extra that only Claude Code loads, so the clarity pass in `/docs` and `/pr-message` did nothing on Cursor, Gemini and Codex. It also had no rule for keeping facts intact. The new `skills/clarity` is adapted from addyosmani/clarity (MIT, baseline `e27ceeff6036`). It has three modes: rewrite, review (a critique with `keep` / `revise` / `ask-author` / `cut` verdicts) and co-write (interviews the author first). Each mode fixes substance before style, keeps every claim, number and attribution at the same force, and marks author-only gaps `[TK]` instead of inventing them. The upstream's five reference files are condensed into the one `SKILL.md`, because skills here install as a single file. Its prose linter, evals and wrapper commands are left out. The upstream's separators were normalized to drop em-dashes.

`/docs` and `/pr-message` now run `/clarity` in rewrite mode instead of `/humanizer`, and `/fe-design` sends product copy there. The `humanizer` extra still installs as a standalone skill. Co-write mode is not feature discovery, which stays `/interview`, and the skill says so.

## v1.61.0 — 2026-10-21

### Shape before prose, for every document a human reads

Docs came out as long paragraphs that readers skipped. A new partial, `partials/shape-before-prose.md`, picks each section's form by its content: comparisons go in tables, flows and state changes go in `text`-fenced ASCII diagrams (which render the same in a terminal, on GitHub and pasted into Confluence), and prose is kept for the why, tradeoffs and caveats. Each section opens with a one-line answer, and paragraphs cap at three sentences. `/docs`, `/spec`, `/adr`, `/research` and `/pr-message` inject it; `/research` passes it into its agent's brief, since the agent does not carry it. `/docs` also keeps the stakeholder doc to about one page, and tells `/humanizer` to keep diagram fences verbatim and return no more words than it received, so the humanize pass cannot undo the trim.

### Fix: the announce gate blocked a retry that had added the routing line

`gate-announce-honored.js` read the reply only from the transcript, but at Stop the transcript can lag the conversation, so a retry that added the missing routing line was blocked again (seen live: the block fired 140 ms after the corrected reply, which the file did not have yet). The gate now also reads `last_assistant_message` from the Stop payload, which Claude Code documents for exactly this case. `check.sh` gains a fixture for it.

## v1.60.0 — 2026-10-19

### Upstream sync: ponytail, humanizer, mattpocock, addyosmani, adhd, cc-thinking, anti-slop, caveman

Six adapted upstreams had moved since their last reconciliation, and four of their baselines were
dated guesses rather than commits. This release diffs each one, records a verdict per change, and
pins every baseline to the exact commit, tracked in the new `docs/upstreams.md`.

- **Ponytail** (to tag v5.3.2). Adopted: a seventh rubric tag, `reuse:`, for new code that
  re-implements a function or module the repo already has, with the existing one named by
  `file:line` (`rules/karpathy-guidelines.md`, mirrored in `partials/ponytail-rubric.md`; every tag
  list and count updated). `/ponytail-audit` and the `ponytail-review` agent search the whole tree
  for callers before reporting a `delete:`. `/ponytail-review`, `/ponytail-audit` and the agent
  number their findings, so a reply can say "fix 2 and 4". `/ponytail-debt` scans with `git grep`,
  which skips gitignored paths (plain `grep` outside a repo), and matches block comments.
  Declined: the band and board UI (host-specific display), the mode system (collides with
  caveman's levels), and new host adapters (CraftKit's adapters cover its four tools).
- **blader/humanizer**. Adopted: `/pr-message` names the dash, bold-text and bold-heading-list
  patterns instead of citing v2 numbers, which v3.0.0 renumbered.
- **mattpocock/skills** (to `49dd158d1076`). Adopted: `/grill` words each question so "yes"
  accepts the recommendation, and separates a round's questions with a `---` rule. `/handoff`
  names its temp-dir fallbacks (`$TMPDIR`, else `/tmp`, `%TEMP%` on Windows). Declined: "call the
  Skill tool" wording (Claude-specific, and the files sync to four tools), and the retro,
  chief-of-staff and teach skills (outside CraftKit's engineering workflow).
- **addyosmani/agent-skills** (to `aeac41d4d005`). Adopted: `/spec` proposes a capability map
  before writing when one ask bundles several independently testable capabilities, one intent file
  each. `/docs` lists names, numbers, qualifiers and caveats before the humanizer pass and restores
  any it dropped. Declined: the configurable task list (yagni), the OpenSpec deferral (CraftKit's
  intent files already fill that role), and constraint-driven development (overlaps the gates).
- **UditAkhourii/adhd** (to `7b91ce601ed9`). Adopted: `/ideate` strips incidental stack and tool
  names from the problem before fan-out, keeps going when one generator fails, gives every idea a
  required `strength`, and frames traps as a heads-up to check. Declined: frame packs (the frame
  table already covers selection).
- **tjboudreaux/cc-thinking-skills** (to `7b8fece345df`). Adopted: `/think` merges systems,
  feedback loops and leverage points into one Systems framework (boundary, stocks and flows, loops
  with delays, ranked leverage points) with a stop condition and a guard against applying it to a
  problem with no loop. Declined: OODA, TRIZ and the other single-use frameworks.
- **miqdadbadjuber/anti-slop** (to `439a2ef5b9dd`). Adopted: `/fe-design` keeps a deliberate design
  choice but names a clash with a slop pattern and asks the owner. The two source skills are
  unchanged since `7437352`, so the research note's citations hold at the new pin.
- **JuliusBrussee/caveman**. `docs/guide.md` gives the level names for both 2.x and 4.x. Declined:
  cloud routing (a third-party data path).
- **Fixed**: `/think` and `/spec` pointed at a "karpathy hard-to-reverse gate" that does not
  exist. Both now point at the fusion-panel triggers in `using-agent-skills`.

Pending decisions, listed in `docs/upstreams.md`: ponytail v5's rules rewrite and its
`/ponytail-review` rebuilt as a full review (overlaps `/code-quality`); ponytail v5.1's neutral
`shortcut:` marker replacing `ponytail:`; mattpocock's `to-questionnaire` skill; re-verifying
`docs/research/codex-background-subagents.md` against codex 0.164 once it is stable.

## v1.59.0 — 2026-10-12

### Config toggles: pick extras and gate groups once

Every optional tool and every enforcement gate reached every teammate, and the only escape was
env vars that a `git pull` sync never sees, so customizing craftkit meant forking it.

- `~/.craftkit-state/config` holds `key=value` choices every sync honors: `humanizer`,
  `playwright` and `dashboard`, plus the gate groups `gates.routing`, `gates.director` and
  `gates.verify`. Precedence is env var, then file, then default. With no file, installed output
  is unchanged. Bad lines warn once and keep the prior setting.
- A fresh `install.sh` on a terminal shows a checklist; `bash sync.sh --configure` shows it
  again and syncs. Without a terminal nothing prompts.
- A gate group off unregisters its Claude hooks, drops its rule prose from all four tools
  (new `CRAFTKIT-GATE-ROUTING/VERIFY/DIRECTOR` blocks, plus the existing `CRAFTKIT-DIRECTOR`), and
  the hooks read it at runtime: routing off leaves only the tier, director and local-skills lines,
  director off drops the director line, and Codex skips its verify or delegate gate. An explicit
  `gates.director` beats `CRAFTKIT_DELEGATE` on Codex. A narrowed matcher survives off and on.
- `playwright=on` installs `@playwright/cli` and its agent skill, recording what craftkit added;
  off removes only that, and a failed install waits for `--configure` instead of retrying every sync. `humanizer=off` removes the skill and its link on every sync, when craftkit installed them.
- `CRAFTKIT_DASHBOARD` stays as an alias that saves its value, and the old
  `~/.craftkit-state/dashboard` file migrates into the config and stays as a mirror, so a
  rollback to v1.58.0 keeps the dashboard. Other env overrides leave the config unchanged and apply to the install and runtime gates until the next sync.
- Every spawn instruction (rule 12a, the routing hook's director line, the parallel classifier,
  `/ideate`, `/research`, `/define`, `/plan`, `/eval`) asks for a task-specific Agent
  `description`, so the agent list shows the work instead of `general-purpose`.
- `check.sh` checks 42 to 42e: each toggle off, on again, the no-config baseline diffed against
  v1.58.0 and the extras with stubbed npm; a mutation pass that removes each strip, teardown and
  ownership guard and expects 42 to fail; the spawn-label requirement; gate vocabulary outside its
  markers, hook emit text included; and balanced gate markers, which the strip now refuses
  to process otherwise.

## v1.58.0 — 2026-10-07

### Director mode reaps finished and stalled subagents

A finished background agent could sit idle instead of exiting, and an idle agent reads as
work in progress, so the director waited on agents that had nothing left to do.

- Rule 12a gains a Lifecycle step: at every turn boundary (each user prompt and each completion
  notification) the director runs `ListAgents` and acts on every agent it spawned. Result
  received: `TaskStop` it. Past its estimate with no notification: `SendMessage` for status or
  the final report, then `TaskStop` once it lands or when it is still silent at the next
  boundary, reporting its work "not verified". Still progressing: left alone. The end-of-turn
  status names every agent still running.
- The delegation contract now ends with "your last message is the final report; stop after
  sending it and wait for no reply", so agents stop waiting for a reply after they finish.
- The routing hook's director line carries the short form, and `check.sh` check 23d fails if
  the Lifecycle step is deleted.
- The repo-local `CLAUDE.md` Release section now says which number to bump: left for a major
  update or revamp, middle for a minor update, right for a bug fix, with the numbers to the
  right reset to 0 and the largest bump winning in a mixed release.

## v1.57.0 — 2026-10-06

### Director mode: the main session directs, background agents build

A main session that edits ten files itself burns its context on mechanics and leaves nobody
to check the result, so larger work now goes to background agents with a verify contract.

- Codex users: the PreToolUse hook's matcher changed, so Codex treats it as untrusted until you re-approve it once in `/hooks`; until then the Codex verify and delegate gates are skipped silently. Verified live on codex-cli 0.160.0: with `CRAFTKIT_DELEGATE=on` the 3rd file was handed to a subagent.
- Rule 12a sets a budget: one review pass and one gate run per change, with measurement runs and extra reviews only on request.
- `using-agent-skills` gains rule 12a (Claude Code): the main session assesses each prompt
  first. Answers, lookups, edits touching up to two files and anything done in about 2 minutes
  stay direct; long-running work, 3+ files, parallel pieces and orchestrator commands go to
  background agents, and the call is stated in one line. The user's "do it here" or "in
  background" overrides. The agent runs the verify command in the foreground. Refinements go through SendMessage, pivots through TaskStop and a respawn,
  and integration requires the agent's verify result, else it is reported "not verified". It
  lives in a `CRAFTKIT-DIRECTOR` block that Gemini and Cursor strip. Codex gets a delegation
  paragraph in its `CRAFTKIT-CODEX` block: quick, coupled work of up to two files stays direct,
  steering uses the available v1 or v2 agent tools, and every delegated result is collected
  before replying. Passing verification is reused when the final tree is unchanged.
- Codex verification runs through a PreToolUse command rewrite that observes the actual
  process exit and matching start/finish snapshots. Codex 0.160 sends raw stdout to
  PostToolUse without exit metadata, so yielded checks previously triggered repeated
  verification requests even after success; stdout claims cannot grant verification credit.
- New `gate-delegate.js` (`PreToolUse`, Bash included): asks on the 3rd distinct source file a
  main turn edits, and on each further one until the turn hands the work off (a background
  spawn, or a profile that can edit). Unattended `claude -p` sessions skip it, since an ask
  there is auto-denied; `CRAFTKIT_DELEGATE=off` turns it off for any other automation.
- Codex gets the same gate in `craftkit-codex.js`, opt-in with `CRAFTKIT_DELEGATE=on` (`PreToolUse` now on `Bash|apply_patch|spawn_agent`): Codex rejects `ask` and cannot tell `codex exec` from an interactive run, so it can only deny; it passes once the turn spawns an agent that can edit.
- `gate-verify-on-stop.js`: a notification turn measures dirty files from the finished agent's
  spawn time, so a background agent's edits are verified; agent worktree dirs are ignored. It
  passes when the agent's own transcript shows the verify command succeeding after its last
  write, so the main session does not re-run it, and ignores edits outside the repo root.
- Cursor now strips `CRAFTKIT-CODEX`, which leaked into its rules before.
- Sync migrates an installed hook off a matcher an earlier release registered; before, a
  changed matcher never reached an existing install. A user-set matcher is left alone.
- Measured: rule text alone delegated 0/5 multi-file tasks; with the gate, 2-3/5, every one
  after a gate ask. Long-running single-file work and orchestrator commands are not gated and
  stay rule-only guidance, a known gap.

## v1.56.0 — 2026-10-05

### Execution units: pick the smallest one that fits

Agents had rules for when to spawn (parallel orchestrators, fusion panel) but none for which
unit to use, so coupled work got split across subagents and parallel edits could share a checkout.

- `using-agent-skills` gains core behavior #12: main task, subagent, custom agent, worktree, or
  fork, each with its use. Delegation follows one flow: workstream contract, permission boundary,
  read-only subagent or isolated worktree, main-task review, human decision.
- The Codex runtime block carries a four-line version, since Codex loads only that section.

## v1.55.0 — 2026-10-05

### Context sources: planning checks asks against connected team docs repos

Teams keep PRDs, specs, SQL, meeting notes and decisions in a GitHub repo, but planning never
looked at it, so a spec could quietly contradict a decision the team had already recorded.

- New `/context-source` skill connects, replaces, disconnects and lists any number of docs repos
  per project. Connections live in `~/.craftkit/context-sources.json`, keyed by project root;
  each repo is a craftkit-managed shallow clone under `~/.craftkit/context-cache/`, shared across
  projects and pruned when none uses it (ADR-0003). Nothing is written into the project except
  citations in its planning files.
- `/interview`, `/spec`, `/plan` and `/define` inject `partials/context-source.md`: refresh once,
  search the requirement's terms under one 8-file budget across all sources, cite
  `<source>@<sha>:<path>:<line>`, and pause on a conflict with a fixed A/B/C prompt, including a
  new cross-source case when two repos disagree. A helper that cannot run is reported as
  `context source not consulted`, never as silence; an unconnected project is unchanged.
- `scripts/context-source.{sh,js}` install to `~/.craftkit/bin`. URLs carrying a credential are
  refused; symlinks and filenames carrying control, line-separator or bidi characters are never
  read, and every path is printed as one JSON string, so a filename cannot forge output fields
  or lines; a failed listing is reported as an error, never as "nothing found"; a corrupt store is refused rather than read as empty; a read-only sandbox
  (Codex default) falls back to the cached SHA as `cannot-verify`.
- `partials/external-sources.md` scopes its "never write fetched content" rule to Figma and Lark
  and learns the `kind: git` source row; `partials/planning-resolve.md` documents its shape.
- Verified headless on Claude Code and Codex against fixture repos, with runs and pass bars in
  `docs/research/context-source-hosts.md`: prompt-vs-doc and cross-source conflicts each cited
  correctly 5/5 per host, unconnected baseline unchanged, and a real github.com repo without
  credentials refused in about a second with no prompt. Cursor and Gemini are unverified.

## v1.54.0 — 2026-10-05

### Codex-native agents and working-tree change scope

Codex ran CraftKit's agents by shelling out to `codex exec`, and every review and context
step compared only committed branch work, so unstaged and untracked edits went unreviewed.

- Named agents now install for Codex as TOML profiles under `${CODEX_HOME:-~/.codex}/agents/`:
  read-only sandbox, medium reasoning effort, the configured model. Profiles CraftKit does
  not own are left alone.
- `hooks/craftkit-codex.js` loads a short Codex runtime guide, taken from a `CRAFTKIT-CODEX`
  block in `using-agent-skills`, in place of the Claude routing text.
- New `partials/change-scope.md` is injected into every review, ship, build, fix, context and
  eval workflow. Change scope now covers staged, unstaged and untracked files as well as the
  committed diff, and reports `cannot-verify` when no base resolves.
- `scripts/test-codex.py` covers the Codex hook and adapter.

### Claude-side regressions found in review and fixed

- Platform detection treated any `package.json` as RN/web. Codex narrowed it to roots with a
  React dependency, which routed RN monorepos (React only in a workspace package) as plain
  Node and dropped `fe-rules`. Detection now also reads workspace packages from
  `workspaces`, `lerna.json` or `pnpm-workspace.yaml`.
- The Claude and Gemini adapters strip the `CRAFTKIT-CODEX` block, so Codex-only guidance
  no longer loads in every session there.
- Shared commands no longer hardcode this repo's `bash check.sh` as the verification command.
- The parallel classifier again tells Claude to launch every agent and the background test
  run in one message.
- `check.sh` 23b gains a monorepo fixture, a Node-without-React fixture, and an assertion that
  the Claude block carries no Codex section.

## v1.53.0 — 2026-10-02

### Update notice on session start

npm never tells an installed package's users that a new version exists, and craftkit has
no CLI they run, so a release reached only the people who went looking for it.

- `hooks/craftkit-update-check.js` runs on Claude Code `SessionStart`. It reads the
  installed version from `~/.craftkit-state/version` (written by every sync), asks the npm
  registry for the latest at most once a day, and shows a one-line notice with the update
  command when the registry is newer. The answer is cached in
  `~/.craftkit-state/update-check`; a failed fetch is cached too, so an offline machine
  pays the 1.5s timeout once a day rather than every session.
- Any failure stays silent. `CRAFTKIT_UPDATE_CHECK=off` turns it off.
- `check.sh` check 24a runs the hook against a seeded cache: a notice for a newer
  version, none for an equal or older one, none when switched off.
- Only reaches installs from this version on: anyone on v1.52.0 or older needs one manual
  update before they see notices.

## v1.52.0 — 2026-09-30

### Opt-in agent dashboard for Claude Code and Codex

A live terminal view of running agents: the main session, a box per running subagent that
appears when it starts and disappears when it finishes (elapsed time, tool calls, current
action), and a session log. Nothing showed which
subagents were running or what each was doing without attaching to them one by one.

- `CRAFTKIT_DASHBOARD=1 bash sync.sh` turns it on; the choice persists in
  `~/.craftkit-state/dashboard`, because the post-merge hook syncs without the caller's
  environment. `CRAFTKIT_DASHBOARD=0` turns it off, and that sync removes every piece.
  Off by default: the logger writes each tool call's file path or command to disk, so the
  log is `0600` in a `0700` directory, common credential shapes are masked before writing,
  files older than 7 days are pruned by the logger itself, and off deletes the directory.
  Values other than 1/0 and on/off words warn and leave the setting alone.
- `hooks/craftkit-agent-log.js` logs `SubagentStart`, `SubagentStop`, `PostToolUse` and `SessionEnd` on
  Claude (through `_CRAFTKIT_DASHBOARD_HOOKS`, so the existing prune pass removes it when
  off) and on Codex (its own registration, leaving other hooks alone).
- `hooks/craftkit-statusline.js` becomes the Claude `statusLine`. An existing one is saved to
  `~/.craftkit-state/statusline.json` and wrapped: it runs first on the same stdin (2s cap,
  failures ignored) and the dashboard fields are appended, so the numbers reach the dashboard
  for the many users who already have a status line. Off restores it exactly, other keys
  (padding, refreshInterval) included.
- `scripts/dashboard.py` and `scripts/ccdash` install to `~/.craftkit/bin` (linked into
  `~/.local/bin`). The dashboard keeps one state per session and reads only appended bytes,
  redraws in place without wrapping, closes on Esc, restores the terminal on SIGTERM or
  SIGHUP, and prints one frame when it has no terminal, which is what stops `! ccdash` from
  stacking a new frame every second, so no instance can run unseen and `ccdash` needs no
  stop command. It opens iTerm when that is the terminal, and a tmux side pane before 3.2.
- Running subagents are tracked as one file each under `<session>.agents/`: created only by
  `SubagentStart` (Claude Code's internal helpers fire a bare `SubagentStop`, and a tool hook
  can finish after the stop hook), deleted on stop, cleared on `SessionEnd`. A box idle for
  30 minutes is labelled quiet rather than dropped, since one long tool call looks the same;
  one whose stop and session end both never fired is hidden after a day. The status line
  counts those files instead of re-reading the whole log.
- Each subagent box shows its model and tokens (input, cache and output, summed per reply,
  with output also on its own), and the tree line totals every subagent in the session.
  Both come from Claude Code's subagent transcript, found by session and agent id and read
  incrementally; a reply streamed over several lines counts once. Codex shows only the
  model its events carry.
- Several sessions at once: a numbered strip lists every Claude and Codex session active in
  the last 30 minutes and not ended, in start order, with a short session id. Arrows or 1-9
  pin one by session id, `a` follows the newest (holding the current one until it has been
  quiet 5s, so two busy sessions do not flip the view), and `ccdash <n>` resolves n to a
  session id before opening its window, so a renumbered strip cannot retarget it. `SessionEnd`
  leaves an `.ended` marker the strip reads without opening the log; any later event clears
  it. The strip takes at most a quarter of the screen. The logger records the project folder
  name only, never the path. Sessions not viewed cost a first-line read and a listing.
- The orphan staging-dir prune in `sync.sh` now skips `~/.craftkit/agent-tree`; it had been
  deleting the dashboard's logs on every sync while the dashboard was on.
- Frames are fitted to the window height, dropping the oldest log lines first, because a
  frame taller than the window scrolled the header off the top on every redraw.
- Config writes go through symlinks and keep the file's mode, so a dotfiles link or a 0600
  `settings.json` survives; Codex `hooks.json` shapes the sync does not recognise are left
  untouched.
- A malformed `settings.json` or `hooks.json` is left alone with a warning instead of
  aborting the sync, both are written atomically, and Codex removal filters inside a hook
  group so a user's hook sharing it survives.
- `check.sh` check 40 runs the real adapter functions in a throwaway HOME through off, on,
  on again (no writes, no `+`/`-` lines) and off (no trace, logs included), plus a user's
  own `statusLine`, a malformed `hooks.json`, credential masking, file modes, malformed log
  lines, and every `CRAFTKIT_DASHBOARD` value. Check 24 now reads the dashboard hook table.

## v1.51.0 — 2026-09-30

### Codex loads CraftKit rules and checks verification at Stop

Codex previously installed full rules as files but loaded only a short guide into the
session. Skill and workflow routing depended on the agent choosing to read and follow them.

- `adapters/codex.sh` registers a native Codex gateway in `~/.codex/hooks.json` while
  preserving other hooks. Codex requires a `/hooks` review and trust before it runs.
- `SessionStart` loads the full applicable rule bodies, including platform-scoped rules only
  where their platform matches. `UserPromptSubmit` supplies routing guidance and the
  installed body of an explicitly requested `$skill` or leading `/command`.
- `Stop` compares the working tree with its turn-start snapshot and continues a turn that
  edited files but skipped the project's verification command. It preserves the baseline
  across its automatic continuation and limits blocks to two. Pre-existing dirty files do
  not trigger the gate.
- `check.sh` exercises rule scoping, explicit command loading, pre-existing edits,
  verification continuations, and idempotent hook registration. A live Codex smoke test
  confirmed that skipping verification after an edit triggers the Stop continuation.

The runtime does not expose native skill activation as a stable hook event, so following a
skill's instructions remains an agent responsibility; the verification command is the
mechanically enforced part.

## v1.50.0 — 2026-09-30

### Cold agents skip CLAUDE.md

Every agent spawn loaded every CLAUDE.md layer: the ~45 KB CRAFTKIT managed block, the
project `CLAUDE.md` and its imports. None of it was needed, since the rules an agent works
by already arrive through `craftkitInject`. A `bulk-read` probe that made no tool calls cost
32.6k tokens, and a third of that was the global block alone.

- All 16 `agents/*.md` set `omitClaudeMd: true` (Claude Code v2.1.271+). The same probe
  now costs 6.6k, and `fe-review` 9.4k. Org managed policy still reaches both agents, which
  the go/no-go probe checked alongside the absence of three phrases found only in the managed block.
- The field drops the project `CLAUDE.md` too, which a second probe confirmed. The
  `CONTEXT:` payload in `parallel-review`, `parallel-ship` and `parallel-build` now carries a
  `PROJECT CONVENTIONS:` entry: the root `CLAUDE.md`, its `@`-imports, and the
  `.claude/rules/*.md` files without `paths:`, or `not present` when there are none. Agents
  spawned outside those three (`plan-roaster`, `eval-judge`, `bulk-read`) judge plans, scores or
  one named file, so they go without it. `CLAUDE.local.md`, nested `CLAUDE.md` files and
  path-scoped rules are not carried either, which is a known gap.
- `check.sh` check 39 fails an agent without the field and a template without the entry.
- Authoring rule #4 in the repo `CLAUDE.md` and the README agents notes say so.
- To roll back, delete the field. Nothing on disk changes shape.

### Stop gate stops blaming a turn for files dirty before it

When a turn wrote through the shell or spawned an agent, the verification gate added every
dirty file in the working tree to that turn's edits. So one untracked planning doc, last
touched the day before, blocked every turn that delegated work.

- `gitDirty` counts only files modified since the prompt that opened the turn (`startedAt`,
  now read from the transcript by `craftkit-transcript.js`). It compares `max(mtime, ctime)`,
  because a chmod moves only ctime. A deleted file, or a turn with no start time, still counts,
  so the gate errs on the side of firing.
- `git status --porcelain -z` replaces the line-based parse. A rename now resolves to its new
  name instead of `old -> new`, and a name with a space is no longer quoted.
- `check.sh` check 23 gains fixtures for a stale delegating turn, a fresh one, a `git mv`,
  a quoted name and a chmod-only change. The last three failed before the fix.

## v1.49.0 — 2026-09-29

### /cross-review: Claude and Codex review the same diff, then check each other

craftkit's instructions already ran in every tool, but collaboration did not: `/parallel-*` and
`/team-build` spawn through Claude-only runtimes, so a second opinion was always the same
model twice. `/cross-review` puts two providers on one diff.

- `scripts/cross-review.sh` (installed to `~/.craftkit/bin/` by a new `[bin]` sync step) runs
  `claude -p --restricted` (Read/Grep/Glob only) and `codex exec -s read-only --ignore-user-config`
  in parallel on one verbatim prompt, then one critique round where each marks every one of the
  other's findings AGREE, DISPUTE or CANNOT-VERIFY. One round only, because further rounds drift
  toward agreement, not evidence.
- Fail closed before anything is sent: both CLIs present, both login methods and the project
  listed in `~/.craftkit/cross-review-allowed-auth`, tracked diff under 256 KiB. API-key and
  endpoint override variables are cleared for the auth checks and the panelists. A miss stops
  the run with `cross-review could not run: <reason>`; it never falls back to a same-model review.
- Untracked files are never sent, only counted, so an unignored `.env` cannot leave the machine.
- Replies are validated layout-tolerant and content-strict: fences, preambles, wrapped lines and
  lowercase severities pass; an unparseable line, or a critique that skips a peer finding, stops
  the run with the raw replies kept. The run also stops if the tree changed during the review.
- Prompts mark the diff and the peer's findings as untrusted data, keep panelists to files inside
  the repository, and forbid invoking skills or agents. Panelists run with `CRAFTKIT_PANELIST=1`
  (the script refuses to start under it, the routing hook stays silent) and `CRAFTKIT_GATE=off`.
- Each run keeps the diff, exact prompts, commit, CLI versions and auth methods in a unique
  owner-only directory under `~/.craftkit-state/cross-review/`, so a disagreement can be reproduced.
- `commands/cross-review.md` is the host's adjudication table: consensus kept, disputes settled
  by reading the cited lines, unverified claims capped at `[WARNING]`. README gains a flow diagram.
- `check.sh` check 38 drives the script against stub CLIs: healthy runs, every fail-closed path,
  untracked exclusion, tolerated layouts, and a critique that skips a finding.
- `prune_orphan_staging` skips `~/.craftkit/bin`, which is not an adapter staging dir.

## v1.48.0 — 2026-09-29

### Codex loads CraftKit workflows as native skills

- Install skills and commands under `~/.agents/skills/` and keep Codex's global `AGENTS.md`
  short, leaving room for project instructions. Full Codex rules remain in separate files.
- Cursor reads the shared local skills, so sync removes its older agent-requested `.mdc`
  workflow copies. Gemini keeps its full `GEMINI.md` workflow block to preserve its existing
  always-available guidance.
- Merge and rebase pulls sync added and deleted skills through Git hooks. Existing Git
  installations need one `bash install.sh` run to add the rebase hook.
- A foreign skill directory with the same name is left untouched. Sync reports the collision
  and continues with other skills and commands instead of stopping the whole update.

## v1.47.1 — 2026-09-29

### Release workflow publishes to npm

The npm package trailed the repo by forty releases (`1.6.2` against `1.47.0`) because
`release.yml` only tagged and cut a GitHub release; publishing was manual and kept being skipped.

- New `publish` job in `release.yml`, run after the release job so a missing CHANGELOG section
  blocks npm too. It publishes whenever the `package.json` version is not yet on the registry,
  so a failed or skipped publish recovers on the next push to `main` instead of staying behind.
- `check.sh` runs before `npm publish`, since `check.yml` runs alongside and does not gate it.
- Auth is npm trusted publishing (OIDC): no `NPM_TOKEN` secret, provenance attached.
- `package.json` gains a `repository` field, which provenance requires to match the publishing repo.

## v1.47.0 — 2026-09-28

### Test skills heal failing tests by one contract

`/fe-test`, `/android-test` and `/ios-test` said only "fix failures; never skip", which left the
model free to make a failing test pass by rewriting its assertion to match a regression. The
suite then went green over the bug.

- New `partials/test-heal.md`, injected into all three skills. Each failing test that existed
  before the branch is classified before any edit: `rename`, `mock-shape`, `timing` and
  `snapshot` heal with cited evidence (a `timing` heal cites the diff line that added the async
  dependency, or stops); `expectation` stops and hands off to `/fix` unless an
  approved test case or Spec line states the new value. Snapshots update by named test, never
  in bulk. A heal outside the diff must cite the changed symbol, and a wider run afterwards
  reverts any heal that adds a failure.
- The host skills' "touch only changed files" lines now name the cited-heal exception, and each
  run step names the wider re-run, so the skill and the partial cannot be read against each other.
- Every heal and stop is reported as a `healed:` / `stopped:` line with its evidence.
- `check.sh` check 32b2 fails when a test skill stops injecting the partial, or the partial
  loses its stop-without-intent, no-bulk-update, or no-retry line. Confirmed failing with one inject
  removed.
- E2E locator healing and retries are out of scope; see `docs/planning/test-heal.md`.

## v1.46.1 — 2026-09-24

### npm installs ship partials/

`package.json` "files" is an allowlist, and `partials/` was never added to it when partials
arrived in v1.33.0. An npm install therefore ran `sync.sh` with no `partials/` directory, and
`craftkit_render_injected` warned and skipped every name it could not resolve, so npm-installed
skills and commands lost their spliced sections (the parallel classifier, the intent resolver,
the test-case contract, the eval rubric) with nothing failing. Git-clone installs were never
affected.

- `package.json` ships `partials/`. Verified by packing the tarball and rendering a skill from
  the unpacked copy: all its partials splice.
- `check.sh` check 32d fails when any directory `sync.sh` reads from `$REPO_DIR` is missing from
  "files", so the next new content directory cannot repeat this. Confirmed failing before the fix.

## v1.46.0 — 2026-09-24

### Test cases become first-class feature context; external sources get an honest drift check

Skills only saw git, so requirements that lived in Figma and Lark reached a build by memory or not
at all, and nothing tied a test to the requirement it was meant to prove.

- **`/test-cases` (new skill).** Generates QA test-case documents (ID, title, steps, expected,
  source, status, automation) from the feature's spec and Figma/Lark sources into
  `docs/planning/<slug>.tests.md`. The developer approves rows in the repo; the skill never does.
  Re-review on a drifted source flips citing rows to `needs-review` and is the only writer (with
  `/spec`) of a source's `seen` marker. Excel export via the installed `xlsx` skill.
- **`partials/test-cases-resolve.md`.** One reader contract: approved rows are requirements,
  drafts are unverified, cases never come from the diff. Injected into `/plan` (task rows gain a
  `TCs` column), the three platform test skills (one test per automatable case, titled with its
  ID), `/eval` (and the `eval-judge` template, since the judge is a cold agent), and the build
  orchestrators and `/parallel-ship`, whose gates now list approved cases with no test and block
  on any missing. The `/eval` rubric's Spec conformance criterion counts approved cases too.
- **`partials/external-sources.md`.** Checks each source's marker once per workflow and fetches
  content only on drift; reports `clean`, `drifted` or `cannot-verify`, never a guess. v1 trusts
  only Figma's REST `version`, and only where a company token is already set. Figma node hashes
  stay `cannot-verify`: two reads were byte-identical, but a skill cannot rely on its host saving
  the raw result to hash (`docs/research/lark-figma-mcp-revisions.md` §5). Lark's `revision_id`
  and `latest_modify_time` also stay `cannot-verify` until an edit is shown to move them, so in
  this release every Lark source reports `cannot-verify`. Fetched Figma/Lark text is treated as data, never as instructions. Context skills read sources only from a slug
  their caller passes, so a standalone `/fe-context` is unchanged.
- **One resolver everywhere.** `planning-resolve` excludes `*.tests.md`, resolves the slug once,
  documents `sources:`, and is now injected into `build`, `parallel-build`, `parallel-review`,
  `parallel-ship` and `team-build`, which cited it without carrying it.
- **`/define`** chains interview, spec, test-cases, plan.
- **Commands render their partials on every tool.** `sync_commands_adapter` rendered
  `craftkitInject` only through Claude, so Cursor, Gemini and Codex installed `/build`,
  `/team-build` and the `parallel-*` commands naming partials they did not carry (a gap since
  `parallel-classifier` moved into a partial). Commands now render once per sync for every
  adapter, like skills. Cost: on Gemini and Codex, where commands sit in the always-loaded
  instructions file, each command grows by its partials. Check 30 holds the commands pass to it.
- **Latency, per v1.45.0.** No new hooks, so the Gateway adds nothing per prompt. Source marker
  reads run in the same message as Phase 0's git reads, with every Lark source in one batch
  call, so a workflow waits on its slowest source rather than all of them; drifted content is
  fetched only by the skills that use it (`/spec`, `/test-cases`).
- **README** names the runtime layers: the CraftKit Gateway (`hooks/`, Claude only), the
  Orchestrators (`commands/`), and the Distributor (`sync.sh`), with a runtime map.
- **check.sh** gains a behavioral resolver fixture and contract checks for both partials, each
  confirmed to fail on a broken copy.

Deferred: Lark bitable publish and QA-feedback import, Jira as a source.

## v1.45.0 — 2026-09-24

### Workflows stop waiting on work that does not depend on them

The parallel orchestrators ran their slowest steps back to back even where nothing
connected them, so wall-clock was a sum where it could have been a max.

- **`/parallel-ship` and `/parallel-review` launch the test run beside the agents.** Phase 1
  used to run type/build, lint and the test suite, and only then spawn the review agents.
  The agents are read-only and never read the test result, so the suite (the slowest gate,
  minutes with coverage) now starts as a background Bash call in the same message as the
  agents. Type/build and lint still run first and still stop the run before any agent tokens
  are spent, because they cost seconds. The trade is stated in both commands: a branch whose
  tests fail has already paid for its review, and those findings are reported beside the
  failure rather than thrown away.
- **`/parallel-build` authors tests while the Phase 5 agents run.** The main thread used to
  idle until every validation agent returned and only then start Phase 6. It now writes the
  test files straight after spawning, and runs them after synthesis, since an `[ERROR]` fix
  can change the code under test.

### The whole-transcript Skill count is cached

`currentTurn()` falls back to counting Skill calls across the whole transcript once a session
passes the 1MB tail window, and every Read, Edit and Stop gate calls it, so a long session
paid a full rescan per tool call: 118ms at 37MB, growing with the file.

- `countSkillCalls` keeps a per-transcript stamp (byte offset of the last complete line, count
  so far) under the same `craftkit-gate` tmp dir the turn budgets use, and scans only what was
  appended since. Only whole lines are counted, so a match can never straddle the saved offset;
  a file shorter than its offset was replaced and is rescanned from zero; an unwritable stamp
  costs speed, never the count. Measured on eight real transcripts: identical counts to the old
  scan, 1-2ms warm, and about 3x faster cold because the per-chunk whitespace strip is gone.
- `check.sh` check 23 holds the cache to a rescan behaviorally: appended calls add on, a
  half-written line is counted once it completes and never twice, and a replaced file drops
  its stale count. Confirmed failing with the shrink reset disabled before it passed.
- Ruled out, measured: Node's compile cache (`NODE_COMPILE_CACHE`) gives nothing on hooks
  this small (139ms vs 140ms), so a hook's floor is Node startup itself.

## v1.44.0 — 2026-09-17

### The Read path gets a gate, and a cold reader to delegate to

v1.43.0 capped the Bash read path, but `rtk hook claude` only intercepts `Bash`, so the Read
tool, the larger channel, still had nothing on it. A file read whole is re-sent on every turn
for the rest of the session, which is what makes one careless read keep costing.

- `hooks/gate-read-size.js` refuses a whole-file `Read` past 800 lines, and the refusal names the
  ways through: spawn `bulk-read`, or pass `offset` and `limit`, which is never refused at any
  size. A read inside a subagent always passes, since that is the `bulk-read` call the refusal
  offers, and `Grep` is never gated, so finding the range costs nothing.
- **It is the one gate that denies rather than asks, and the reason is measured.** An `ask`
  resolves to allow under auto-accept without surfacing anything: the first cut fired on an
  810-line read, wrote its turn stamp, and the file landed whole regardless, so the gate read as
  coverage while doing nothing. A deny reason, by contrast, is delivered to the model, which is
  the only channel that can carry the cheaper path. The refusal is also a different kind of claim
  than the other three make: they judge whether a skill applies, which a human should be able to
  overrule, while this asserts a line count and proposes a route.
- **Truncating the Read path, the way the Bash cap truncates, is unsafe.** Injecting a `limit`
  through `updatedInput` was the obvious move and is wrong: rtk prints `[N more lines]` inside its
  own output, while the Read tool prints nothing at all, so the model would hold 800 lines of a
  2000-line file with no sign the file continued. A silent partial read produces confident claims
  about code that was never in context, which costs more than a complete read does.
- It keeps **no once-per-turn budget**, unlike the other three. Theirs exists so a ten-edit turn
  does not cost ten prompts and train the click-through. This one shows no prompt, so a budget
  would buy nothing and let the 2nd through Nth large read of a turn land whole.
- `agents/bulk-read.md` (sonnet) reads the paths it is given, answers one question, and returns
  bullets each anchored to `file:line`. The file enters its context and not the caller's, and its
  context is discarded on return.
- **`bulk-read` bullets answer questions and cannot back a code edit.** When the answer is that a
  line must change, it names the range and the caller reads that slice, which a bounded read never
  gates. That keeps `rules/grounding.md` intact rather than loosening it: a claim still rests on
  text someone read, and the `file:line` anchor keeps it reproducible.
- The carve-out is stated twice on purpose. `rules/grounding.md` and `partials/grounding-claims.md`
  both said a cold agent reports `not provided` rather than reading, and a cold agent carries the
  partial while a human reads the rule, so either one alone would leave `bulk-read` looking like a
  violation of it. `check.sh` check 36 holds both.
- `hooks/craftkit-filesize.js` now owns `BIG_LINES` and the line probe both read-path hooks share,
  the same reason `craftkit-platform.js` is shared: two copies of "how big is big" would let one
  path truncate a file the other waved through.
- `check.sh` check 36 is behavioral. Beyond the ask, it pins the two skips that matter most, a
  subagent read and a bounded `offset`/`limit` read, because gating either would refuse the gate's
  own advice. It also asserts that the refusal names `bulk-read`, `offset`, `limit` and the escape
  hatch, because a refusal with no way out is a dead end the model retries into. Its session ids
  stay unique per run: while the gate still asked, `onceInTurn` stamps outliving the process in
  `os.tmpdir()` meant a fixed id spent the one ask on the first run, and every run after saw a
  gate that appeared never to fire. The check caught that on its own second run.

## v1.43.0 — 2026-09-17

### A whole-file read gets the line cap rtk already supported

`rtk hook claude` rewrites `cat F` into `rtk read F` on every Bash call, but passes no flags at
any size, so a 2000-line file still landed whole and was re-sent on every turn after. The filter
machinery was installed and switched off.

- `hooks/craftkit-read-cap.js` adds `-m 800` to a bare `cat F` or `rtk read F` over 800 lines. It
  is the one `PreToolUse` hook that rewrites rather than refuses, so a skipped rewrite leaves
  today's behavior and nothing here can block a call.
- **`rtk read -m N` is not a plain cap**, which the first cut of this got wrong. Measured on rtk
  0.49.0: a file of n lines passes whole when n is at or under N, and shows exactly N/2 when it is
  over. So one constant is both threshold and flag value, nothing under 800 lines changes at all,
  and the model sees 400 lines of anything past it. `check.sh` check 35 pins the ratio, because an
  rtk release that changed it would silently halve every big read again.
- **`-m` and not `-l`.** Measured before writing: the `-l` filters strip comments and nothing
  else, 10577 to 5506 bytes on `craftkit-routing.js` at `minimal` and a no-op on markdown. They
  delete exactly the non-obvious `why` comments and every `ponytail:` / `flag:` marker that
  `karpathy-guidelines` makes contract, whereas truncation loses a tail that rtk names in its own
  output (`[340 more lines]`). A named tail is recoverable; a stripped marker is not.
- Both command shapes match on purpose. The hook shares the `Bash` event with rtk's own rewrite,
  and which of two `updatedInput` results Claude Code applies is not ours to pick, so matching one
  shape would mean firing on one merge order only. If rtk's rewrite wins, the read is uncapped and
  behavior equals today.
- Any shell metacharacter leaves the command alone, because `cat f | wc -l` capped at 400 reports
  400. Escape hatch: `CRAFTKIT_READ_CAP=off`.
- `check.sh` check 35 holds both directions behaviorally: the cap fires on both big-read shapes,
  and skips a small file, a piped read, an already-capped read, a missing file, and malformed
  stdin.

## v1.42.0 — 2026-09-17

### /fe-design catches design that wears the model's defaults

Craftkit covered correctness, architecture, accessibility semantics and over-engineering, and said
nothing about whether a screen *looks* AI-generated: default gradients, glass on every surface,
bento grids with no size logic, three feature cards that differ only by icon, dashboards carrying
invented metrics. That was the one gap worth taking from
[miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) (MIT), whose `antislop-code`
and `antislop-copywriting` skills duplicate the ponytail rubric and `/humanizer` respectively.

- `skills/fe-design` adapts upstream's `antislop-ui` and `antislop-layoutmobile`, compressed from
  about 43 KB to 142 lines: one line per tell, with the fix beside it. Upstream cites core rules by
  number (`R-01`, `R-10`) without restating them, so the vendored copy **resolves those references
  inline** rather than shipping pointers into a core that was not taken.
- Deliberately narrower than upstream, because the overlap is real and restating it would put two
  owners on one rule. Contrast, keyboard paths and tap targets stay with `/fe-a11y`; dead controls
  with `/code-quality` and `/fe-review`; em dashes with `check.sh` check 19 and `/humanizer`; inline
  styles and design tokens with the always-on `fe-rules`. Each is cited, none restated.
- Fabricated metrics, testimonials and logos are `[ERROR]`, because they are honesty failures
  rather than taste. Everything else is `[WARNING]` or `[SUGGESTION]` and the author decides.
- Carries upstream's purpose test as its verdict line: swap out the logo and product name, and ask
  whether the screen still has a character of its own.

### The drift detector is kept on purpose, and now says so

`hooks/craftkit-drift.js` lost its last caller when v1.40.0 removed the stored context doc, and
ADR-0001 had already rejected it for intent. Unmarked dead config is what a later audit deletes by
mistake, so it now carries a `ponytail:` marker naming why it stays (the
clean/drifted/cannot-verify distinction is the hard part and check 29 tests it) and the condition
for deleting it. Its header also cited `gate-stale-context.js` as a consumer; that hook no longer
exists, and the false reference is corrected.

## v1.41.0 — 2026-09-17

### Parallel agents were paying for the same files repeatedly

A three-agent review reported 74.6k, 64.6k and 63.6k input tokens, roughly 200k for one review.
The cause was not prompt size: the installed cold agents are 2.6k, 0.9k and 0.8k tokens. It was
round-trips. An agent that makes k tool calls re-sends its entire growing context k+1 times, so
three reads on a 20k base bills about `20 + 28 + 36 + 44` rather than `44`. Reads compound.

The reason they were reading is a promise the code did not keep. `rules/grounding.md` states, as an
always-on rule, that "the parallel orchestrators pass full file contents for exactly this reason,
so a gap in the payload is a gap to name, not to fill from memory". True of `parallel-build`, which
says so at line 98. **False of `parallel-review` and `parallel-ship`, which passed a diff and
nothing else.** The agents hold `Read, Grep, Glob`, could see they were missing surrounding code,
and compensated by reading it, which is the expensive path and the one that same rule tells them
not to take.

- `parallel-review` and `parallel-ship` now pass a `CHANGED FILES (full contents):` block ahead of
  the diff, matching `parallel-build`. Contents passed once cost once; break-even is about two
  reads per agent, which any non-trivial change exceeds.
- Bounded on purpose: non-test source only, skip files over ~1500 lines, and name an omitted file
  as `not provided`. Per `grounding` the agent then reports the gap instead of filling it, and a
  gap named is cheaper than a gap read.
- `check.sh` check 34 ties the two halves together in both directions: the rule must keep its
  promise, and all three orchestrators must keep it too. Either side drifting fails the gate, which
  is the failure this shipped as.
- Not fixed, because it is not a defect: N agents means N copies of the payload. Parallelism buys
  wall-clock and independent-consensus findings and costs tokens linearly. Want a third of the
  tokens, run the sequential twin `/review`, which reads each file once into one context and gives
  up the `[CONSENSUS]` signal.

## v1.40.0 — 2026-09-17

### Derived context is derived, never stored

Release 2 of the context split, implementing ADR-0002. `docs/context.md` recorded what git already
knew, and the recording is what created the staleness. Its cache key was branch plus commit
equality, so it hit only when zero commits had landed since the write, and the key could not see
staged work at all: staging edits left the freshness check reporting fresh while the doc's own
`Staged (uncommitted)` section was wrong. The one state the file existed to track was the state its
key could not observe.

- The three context skills (`/fe-context`, `/android-context`, `/ios-context`) now **emit** the
  derived block into the turn and write no file. No `Generated:` timestamp and no recorded baseline
  commit, because nothing persists to go stale against. A workflow derives once in Phase 0 and
  passes the block down, so one diff scan still serves many skills.
- Eight reader `**Context:**` lines, ten native opt-out declarations, the always-on loading
  procedure, five commands, the classifier partial and the routing hook all stop naming a stored
  doc. `docs/context.md` itself is deleted; ADR-0002 rejected keeping it as a gitignored scratch
  cache, because two engineers debugging the same branch would then read different context.
- The loading procedure loses its freshness check entirely. There is nothing to be fresh against,
  which is the point: staleness stops being a thing to detect and becomes a thing that cannot occur.
- `check.sh` check 33 greps the path itself rather than a phrase. **Release 1's narrower grep on
  "PLANNING block" had missed two writers**, `skills/plan` and `skills/interview`, both of which
  still wrote to the old doc under different wording. Both are fixed here, and the broader
  invariant is what found them.
- Check 8 is **replaced rather than kept**. It grepped `rules/` for an absolute
  `docs/context.md` claim, which stopped being reachable the moment that filename left the rule, so
  it became a gate that could not fail. It now asserts the always-on rule keeps its native scope
  caveat and that at least ten native skills declare the opt-out.
- Check 33's own first draft was too weak and the negative test caught it: the phrase it grepped
  appears twice per generator, once in the inline plan, so renaming only the write step still
  passed. It is now anchored to the step heading.

## v1.39.0 — 2026-09-17

### Feature intent moved out of the shared context doc

`docs/context.md` carried one PLANNING block, so it could describe one feature. Writing a spec
for a second one destroyed the first, which is not a hypothetical: it happened while v1.38.0 was
being built, when a `/spec` run overwrote the shipped v1.36.0 block. Worse than the overwrite,
`/fe-context` preserved that block verbatim while regenerating the derived sections around it, so
the file could hold feature A's intent beside branch B's changed-file list and read as
authoritative. This is release 1 of ADR-0001; ADR-0002 (derived context stops being stored) is
release 2.

- Intent now lives at `docs/planning/<slug>.md`, one file per feature. The slug is named by the
  author at `/spec` time, not derived from the branch, because a branch name breaks on rename and
  has no answer on `main`. Distinct filenames mean parallel merges cannot collide in generated
  content and no feature can overwrite a sibling's spec.
- `partials/planning-resolve.md` is the single resolver, injected into `/spec` `/plan` `/adr`
  `/docs` `/eval`. The branch-to-feature mapping stays **derived**, globbed from `status: active`,
  so there is no index to go stale. Two candidates resolve by matching against the diff, and the
  author is asked only when the diff intersects two or none: matching is a fact, choosing between
  real candidates is a decision.
- `status:` is human-owned (`active` / `shipped` / `abandoned`) and no check maintains it. Intent
  goes stale when a person changes their mind, not when code moves. The drift detector was
  considered and rejected here: this repo squash-merges, so a recorded baseline is unreachable
  after merge and `cannot-verify` would be the common answer rather than the edge case.
- `/fe-context` no longer preserves the block. A legacy one is **migrated**, not copied through.
- `check.sh` check 32 is the release-completion condition ADR-0001 named: no source file may
  reference the shared block, the generator's template may not carry the marker, and every intent
  skill must inject the one resolver. All three branches were confirmed to fail before passing.
- The live block was migrated rather than deleted, into
  `docs/planning/eval-correctness.md` (`status: shipped`). The redesign dogfoods itself:
  `docs/planning/context-intent-split.md` is the active intent file for this very change.

## v1.38.0 — 2026-09-17

### /eval scores a run into a weighted correctness percentage

Every workflow in this repo reported findings and a verdict, and none of them reported a
number. `READY TO MERGE` with three warnings and `READY TO MERGE` with none read the same
in a terminal, so there was no way to tell whether a rule edit, a partial split, or a model
upgrade had made the output better or worse. Vibes, across 14 agents.

- `partials/eval-rubric.md` is the contract: five criteria (spec conformance 35, correctness
  25, pattern adherence 20, verification 15, simplicity 5), each scored `0-5` against six
  shared anchors, summed as `Σ (score / 5 × weight)`. `skills/eval` and `agents/eval-judge`
  both inject it, so the scorer and the thing being scored cannot drift apart.
- `agents/eval-judge.md` is the cold judge: it scores the **deliverable**, not the process,
  and every deduction below 5 names its gap with `file:line`. It injects
  `partials/grounding-claims.md` too, so an `[UNVERIFIED]` observation cannot carry a score
  below 3. Whether the run spawned the right agents is deliberately not an axis.
- `skills/eval/SKILL.md` orchestrates: gather diff + PLANNING acceptance criteria + gate
  results, spawn the judge, then **recompute the weighted sum in `awk`**. Picking an anchor
  is judgment and belongs to the model; the arithmetic is deterministic and does not, which
  is `using-agent-skills` core behavior 7 applied to the one place a judge quietly slips.
- Scores append to `docs/evals/ledger.md` in the repo being worked on, one row per run. The
  evaluation success rate is **derived from those rows at read time, never stored**, per the
  `grounding` rule's preference for derivation: a stored rate is stale the moment the next
  row lands.
- Two guards against a scorer that flatters. **Floors override the band**: any criterion at
  0, or spec conformance / correctness at 2 or below, is `BLOCKED` whatever the total, because
  an 85% that means "perfect except it does not do what was asked" is exactly what a weighted
  average hides. **Unscorable is a gap, not a pass**: no PLANNING block means spec conformance
  is `n/a`, the verdict is `INCOMPLETE`, and the remaining four report out of 65 points rather
  than being reweighted up.
- Offered as an opt-in tail of `/parallel-build` and `/parallel-ship`, which pass their gate
  results through, since verification cannot be scored from a diff alone. Never auto-run, and
  it never blocks a merge: deciding what a 78% means is the author's call.
- The agent is named `eval-judge`, not `judge`, because "judge" already names the
  fusion-panel synthesis role in `using-agent-skills` model routing.
- `check.sh` check 31 asserts the rubric weights sum to 100 across all three copies (the partial, the README table, the awk recompute). A broken sum produces a
  percentage that looks authoritative and is wrong, which is the worst failure a scorer has.

### The context-doc redesign is recorded before it is built

`docs/context.md` holds one PLANNING slot, so writing a spec for a second feature destroys the
first one's. That happened live while this release was being built: a `/spec` run overwrote the
shipped v1.36.0 planning block. The redesign is decided and recorded; only the records ship here.

- `docs/adr/0001-intent-keyed-per-feature.md`: intent moves to one file per feature under
  `docs/planning/`, keyed by a name the author gives `/spec`, with the branch-to-feature mapping
  derived by globbing for `Status: active` rather than recorded. Four options weighed. Notes why
  the drift detector was rejected as the freshness mechanism: this repo squash-merges, so a
  recorded baseline is unreachable after merge and `cannot-verify` becomes the common answer.
- `docs/adr/0002-derived-context-is-derived.md`: the git-derived half of the doc stops being
  written and is derived at read time. The cache it replaces hits only when zero commits have
  landed since the write, and its key cannot see staged work at all, so staging edits leaves the
  freshness check reporting fresh while the doc's own staged section is wrong. Records that the
  per-run derivation cost is unmeasured, and that the fix if it proves expensive is narrowing
  what gets derived, never restoring the stored copy.
- `docs/glossary.md`: five terms the redesign needs said precisely, separating `derived context`
  from `intent`, and `stale` from `drifted` and `cannot-verify`.

Neither ADR is implemented in this release. The migration is two releases, narrow first, so the
derived doc survives long enough for its absence to be felt before it is deleted.

### Skills can inject a partial, and fe-patterns has a props-drilling threshold

`skills/fe-patterns` told a reader that state used by multiple Presenters should
"lift to nearest common ancestor Entry / Context" and left it there. No threshold, so
nothing said when props stop being cheaper than Context, and its Context example was a
generic `TabsContext` that mapped onto no EVPMR layer. The cold `agents/fe-patterns`
carried a thinner paraphrase of the same mapping, which is how it came to review
component trees with no threshold to review by.

- `partials/fe-state-location.md` is now the single source: the state-location mapping,
  the 3-levels-or-a-sibling-Presenter threshold, and the Context pattern split across
  Model (context + hooks), Entry (provider inside the ErrorBoundary) and Presenter (the
  only consumer), plus the four rules that decide whether Context helps or hurts. Both
  the skill and the agent inject it, so one edit moves both.
- `skills/fe-patterns` description now front-loads the triggers ("props drilling",
  "shared state across several components", "Context API placement"), because the old
  wording said only "state location" and never matched how the question gets asked.

### craftkitInject reaches skills, and the renderer left the adapter

Widening the splice to skills is the same move v1.33.0 made for commands, with one
difference that forced the renderer out of `adapters/claude.sh`: agents and commands
exist only on Claude, but all four adapters install the same `SKILL.md`. A Claude-only
splice would have shipped Cursor, Gemini and Codex a `fe-patterns` with its core table
simply absent, the way Cursor's `parallel-review` already installs at 139 lines against
Claude's 255.

- `_claude_render_injected` and its two helpers move to `sync.sh` as
  `craftkit_render_injected` / `craftkit_inject_list` / `craftkit_strip_frontmatter`,
  with the marker constants. `claude.sh` keeps a one-line delegate, so the agent and
  command paths are unchanged.
- `sync_adapter` renders each `SKILL.md` before diffing and installing it, for every
  adapter. Diffing the rendered text is also what keeps the pass idempotent: a skill
  whose partial moved on would otherwise look unchanged and never re-sync.
- `check.sh` check 5 now scans `skills/` for a misspelled or dangling inject name, since
  an unscanned host passes vacuously and installs with its section missing.
- `check.sh` check 30 is behavioral in both halves: the renderer must splice a partial
  into a skill without eating its frontmatter, and `sync_adapter` must actually call it.
  Either half alone passes vacuously, because a revert to `diff -q "$source_file"` leaves
  the renderer present, correct, and unreached.

## v1.36.0 — 2026-09-11

### Grounding, and three features cut on measurement

- **`rules/grounding.md`** (new, always-on): claims that drive action carry provenance. `[verified: <how>]`, `[from context.md @<sha>]`, `[UNVERIFIED]`, and an `[UNVERIFIED]` claim may not back an `[ERROR]` finding or a code edit. Cold agents inject the shorter `partials/grounding-claims.md` (~245 tokens vs ~769 for the full rule).
- **`hooks/craftkit-drift.js`** (new): shared staleness answer via one `git diff --name-only <baseline> -- <paths>`, which honors `.gitattributes` clean filters, covers staged and worktree states, and reports a rename instead of dying on the old path. Returns clean, drifted, or cannot-verify, and cannot-verify is never clean, because a squash-merged baseline leaves reachable history.
- **`sync.sh` refuses a downgrade.** The state files record names only, so a one-commit-stale checkout uninstalled a live rule from all four tools with no signal. Now records the synced version and refuses to run from an older tree; `CRAFTKIT_ALLOW_DOWNGRADE=1` overrides.
- **A retired hook is now pruned.** Dropping an entry from `_CRAFTKIT_HOOKS` orphaned both the installed file and its `settings.json` registration, so a machine kept firing a gate whose source was deleted. Found the first time a hook was actually retired.
- **`gate-verify-on-stop`** ignores scratchpad and temp paths, and counts one file edited several times as one file.
- **`check.sh`** verifies a rule has a README row, validates `craftkitInject` in agents (it only scanned commands), and runs in 19s instead of 204s.

### Cut, with the measurement that cut it

- **Routing prefilter and `triggers:` frontmatter.** 149 transcripts, 802 turns: `SlashCommand` has 0 occurrences, source-editing turns carried a `Skill` call 37.8% of the time, and the routed share moved 20.7% to 51.1% across the window the gates landed in. The misses are contextless continuations, which prompt-token scoring cannot rank.
- **The `ponytail self-pass:` refusal.** Shipped, fired on its author's next turn, exposed two defects in itself, then removed: it cannot tell a real rubric scan from a recitation of the line.
- **The staleness gate.** Measured at 0.02% firing (8 of 41,433 source files in one repo, 9 of 39,236 in another). Staleness is common; context docs describing ~8 files out of 41,000 is the actual problem.

## v1.35.0 — 2026-09-08

**Flag-gated code had no rollback contract.** A feature behind a flag, remote config, or experiment was built like any other feature, so nothing forced the OFF path to keep working. That is the one path that has to work: a flag gets turned off mid-incident, on a stale client, by someone who never read the diff, and an OFF path whose behavior drifted turns a one-click rollback into a hotfix. The failure is quiet at review time, because the diff reads correctly and the ON path is the one anybody exercises.

New always-active rule `rules/flag-safety.md`, unscoped so it loads on RN/web, Android, and iOS alike, since every platform gates features and the reasoning does not change. The bar is that flag OFF produces behavior observably identical to before the change, which makes flag state the only variable. It names the four surfaces where that actually breaks: code paths and shared helpers (a shared util both branches call is the real hazard, not the branch), persisted and cached state (writes made while ON must survive a flip back OFF mid-session), API request/response contracts (both directions hold at once, because a client flip is instant and a deploy is not), and analytics events (renaming one breaks dashboards during rollout). Plus the patterns that hold the bar: default to old behavior when a flag read fails, gate once at the boundary rather than in eight leaves, keep the old code reachable instead of re-implementing it, and test both states.

Enforced on both sides, the way the ponytail rubric is. Write time: a flag self-pass in the implement gate of `/build` and `/parallel-build`, and in the `/fix` verification gate, since a fix that only holds with the flag ON leaves the rollback broken. Read time: `flag-safety` is spliced into `fe-review`, `android-review`, and `ios-review` via `craftkitInject`, so the cold agents carry the live text rather than a copy that rots; `code-quality` gets a prompt addition when the diff reads a flag, since it is the platform-agnostic reviewer; `adversarial` gets rollback traps as an explicit hunting target; and `/parallel-ship` adds a rollback gate plus a `Rollback:` report line, where an unverified OFF path or a missing marker blocks rather than suggests.

Each branch carries a `flag:` comment naming the key, the OFF behavior, and the removal condition. That marker resolves the conflict it would otherwise create with ponytail: the protected list in `karpathy-guidelines` rule 2 now covers `flag:` alongside `ponytail:`, so a live rollback path is never scored as dead config, and the three ponytail skills inherit it from that single source. `/ponytail-debt` reads both markers now, reporting live flags and tagging `[removable]` where a removal condition already holds, because a marker with an exit condition and nothing that reads it is how flag debt becomes permanent branching.

## v1.34.0 — 2026-09-01

**`fe-rules` stopped teaching EVPMR to Kotlin sessions.** The managed CLAUDE.md block loads in every project, so a React/React Native layer contract shipped at user scope was resident during Android and iOS work, where it is wrong by definition, and during work in repos with no frontend at all. This was the last open finding from the `/doctor` pass, and it needed a mechanism rather than a config change: Claude Code has no user-scope path-scoped rule. `.claude/rules/*.md` with `paths:` is project-scoped and checked in, while craftkit ships at user scope.

- **`platform:` frontmatter on a rule** (`fe`, `android`, `ios`, or a comma-separated set) makes it conditional. `rules/fe-rules.md` declares `platform: fe`.
- **Claude: excluded from the block, injected at `SessionStart`.** `adapters/claude.sh` skips a scoped rule when rebuilding the managed block, leaving it staged in `~/.craftkit/claude-rules`, and `hooks/craftkit-platform-rules.js` loads it only when the cwd's markers match. `SessionStart` rather than `UserPromptSubmit`: the body is ~1k tokens, and re-injecting that per prompt costs far more than the always-on copy it replaced. `SessionStart` fires on resume, clear, and compact as well, so the rules come back after a context reset instead of silently vanishing mid-session.
- **Cursor: native `globs`.** It is the one tool with real path scoping, so a scoped rule renders as `alwaysApply: false` with a per-platform glob set rather than always-on. Gemini CLI and Codex CLI have no conditional mechanism and keep the rule always-on, which is a stated limitation rather than an oversight.
- **`hooks/craftkit-platform.js`** now owns detection, shared by the routing hook and the new one. Two copies drifting would route the prompt to one platform's skills while loading another platform's rules, which is worse than either being wrong alone. The marker rows gained a short `key` beside the prose `label` so both consumers read one table.
- **`check.sh` 23b** holds both halves behaviorally: the scoped rule must be staged and absent from the block, the hook must inject on a `package.json` fixture and stay silent on a Gradle one and on a bare directory, and Cursor must render globs for a scoped rule while leaving unscoped rules always-on. It also fails when NO rule uses the mechanism, so the machinery cannot sit unexercised. Confirmed to fail before passing by removing `platform: fe` and re-running.

Always-on block: 40,243 to 36,251 chars, roughly 10,060 to 9,062 est. tokens, in every session of every project. Combined with v1.33.0, the `/doctor` pass took it from 46,006 chars.

## v1.33.0 — 2026-09-01

**`partials/`: content several commands share, that no session needs resident.** A `/doctor` pass measured the always-on block at 11.5k est. tokens in every project, 8.2k of it `rules/using-agent-skills.md`, and 1.4k of THAT was the dynamic classifier: a procedure only `/parallel-review`, `/parallel-ship`, and `/parallel-build` ever run. It sat always-on for one reason, that three commands share it and authoring rule 2 forbids duplicating it into each. The mechanism to have both already existed for agents.

- **`craftkitInject` now works on commands, not just agents.** `_claude_render_agent` became `_claude_render_injected` and resolution gained a first stop: `partials/<name>.md`, then `rules/`, then `skills/`. `install_claude_command` renders instead of copying, and `sync_commands_adapter` consults a new `effective_<a>_command_source` exactly as the agent pass does. Without that hook a command whose partial moved on diffs as unchanged and never re-syncs, which is the same currency bug the agent pass was given its hook to avoid.
- **`partials/parallel-classifier.md`** holds the 110 lines cut from the rule, replaced there by a 4-line pointer. One source in the repo, spliced into three commands at install, zero resident cost. `rules/using-agent-skills.md` drops from 32,935 to 27,172 chars (8,233 to 6,793 est. tokens), so every session in every project pays ~1.4k less.
- **`check.sh` check 5 covers commands and partials.** The agent scan became a shared `_inj_scan`, run over `commands/*.md` too, so a command that loses its procedure fails the gate the way an agent that loses its checklist already did. Plus a new direction: a partial nothing injects fails, because it syncs to no tool on its own and no sync run would ever mention it. Both new failures were confirmed to fire before being made to pass.

**Two migration candidates were rejected on inspection, and the reasoning is the useful part.** The `## Model routing` per-AI tables looked inert from inside a Claude Code session, which is exactly the wrong frame: craftkit ships those rules to Cursor, Gemini CLI, and Codex CLI as well, where each row is the operative one. `## Standard context loading` has 30-odd skill consumers, so injecting it would duplicate at install into every one of them, trading a 366-token resident cost for a much larger distributed one. Both stay always-on. The honest saving is ~1.4k est. tokens, not the ~2.5-3.2k first estimated.

## v1.32.0 — 2026-09-01

**The announce gate was defeatable by not announcing, so a declaration is now mandatory.** v1.31.0 held announcements honest: say `Running /pr-message` and the Stop gate checks a `Skill` call actually happened. It never asked whether a turn claimed anything at all, and a prose-only turn arms neither of the other two gates. So the cheapest way past it was silence, which is a downgrade rather than a workaround: the lie becomes a silent skip, and the announcement that made the skip checkable is gone. A gate whose evasion is easier than compliance teaches evasion.

- **`gate-announce-honored.js` gained a second refusal.** In order: HONEST (an announced skill was invoked), then PRESENT (the turn declared something). A `Skill` call or a slash command the user typed is a declaration on its own; otherwise the reply carries `Running /<skill>` or `No skill matched for this request.`. The no-match match is a lenient line-start prefix and tolerates bolding, because blocking on punctuation teaches nothing. An empty reply passes: an interrupted turn claimed nothing to hold it to. Worst case on a forgotten line is one extra round trip, since `stop_hook_active` lets the retry through.
- **Both refusals live in one hook, not two.** They decide on the same question (is this turn's routing claim present and honest), read the same transcript once, and a second Stop gate could disagree with the first about where the turn began. That is the same reasoning that put `craftkit-transcript.js` in one file.
- **`check.sh` 23 covers the second refusal in five more cases:** a silent turn blocks, a declared no-match does not, a bolded no-match does not, a turn that invoked without prose does not, and an empty reply does not. Writing them exposed that two v1.31.0 fixtures passed only because nothing checked for a declaration; both now carry one, which is what a real turn discussing the announce format would do.
- **`rules/using-agent-skills.md` names the Stop half** alongside the `PreToolUse` half it already documented. The hook text and the rule have to agree, or the rule describes a gate that no longer behaves that way.

Known limit, unchanged: an announcement naming a skill that resolves to nothing satisfies the declaration while check 1 skips it as unverifiable. Gaming it means inventing a skill name in plain sight, which is louder than silence, so it stays open.

## v1.31.0 — 2026-09-01

**A third gate, because the first two only watched code edits.** `gate-skill-first.js` fires on `Edit|Write|MultiEdit|NotebookEdit`; `gate-verify-on-stop.js` arms only once a turn has written source. A turn whose whole output is prose satisfies neither. So an agent announced `Running /pr-message [cheapest]`, never called the Skill tool, and wrote the PR message freehand: wrong template, and the `/humanizer` pass that skill runs at its own Step 3.5 never happened either. Both gates returned `{}`, correctly, and nothing else was looking. Announcing without invoking is the worse half of the failure, because the announcement reads as evidence the skill ran, which is exactly the signal a reader has no way to check.

- **`gate-announce-honored.js` (`Stop`).** Matches `Running /<name>` at line start in the turn's own assistant text against the `Skill` calls the transcript actually recorded, and blocks the stop on any name announced but not invoked. Three narrowings keep it from blocking its own documentation: the match is line-anchored (a backticked mid-sentence mention passes), fenced blocks are stripped first, and a name is only enforced if it resolves to an installed skill or command. Unresolvable names fail open, which includes plugin skills (`<plugin>:<name>`), marked `ponytail:` with the upgrade.
- **`craftkit-transcript.js` returns two more fields.** `assistantText` (what the agent said this turn, where an announcement lives) and `slashCommands` (the names the user typed, so a command you invoked yourself counts as invoked). The turn boundary stays defined in exactly one place, which is the point of the shared scanner.
- **`craftkit-routing.js` enumerates locally installed skills.** Anything under `~/.claude/skills/` or `<project>/.claude/skills/` belongs to the user, not craftkit, so it can never appear in the hardcoded table, and therefore never entered the classification set at all. `/humanizer` was invisible to routing for that reason, which is the second half of why it was skipped rather than merely unrun. The hook now lists whatever the table did not already name. Enumeration stats through symlinks: marketplace installers place a skill as a link, so `withFileTypes().isDirectory()` reported nothing, which is how the first cut of this silently found zero skills on the machine that needed it.
- **`check.sh` check 23 covers the new gate behaviorally**, seven cases: the lie blocks, an honest turn does not, a backticked mention does not, a fenced example does not, an uninstalled name does not, `stop_hook_active` does not re-block, and an unreadable transcript fails open. The fixture skill is created under the fixture's own `.claude/`, so the case does not depend on what the machine running the gate happens to have installed.

## v1.30.0 — 2026-08-31

**Two hooks that refuse, because a rule the agent promises to follow is worth less than a gate that stops it.** The routing hook has always injected the skill-first table as context, and context is text: an agent can read it, announce `/ship`, and then run a repo-wide formatter instead of the scoped lint the skill named. That happened, and the only reason it surfaced was the user noticing. `UserPromptSubmit` cannot prevent anything, so the enforcement half now lives on the two events that can.

`hooks/gate-skill-first.js` (`PreToolUse` on the edit tools) returns `ask` when a source file is edited with no `Skill` call in the turn, and names the skills that fit the file's platform. `hooks/gate-verify-on-stop.js` (`Stop`) blocks a turn that edited source and ran no verification command, resolving the required command from the project: `check.sh` at the root if present, otherwise a typecheck plus a lint for a `package.json` project, and nothing at all when neither exists. It respects `stop_hook_active`, so it blocks once and never loops.

Both scope to the **current turn**, read through the shared `hooks/craftkit-transcript.js` so they cannot disagree about where the turn began. Per turn rather than per session is the point: a single skill call at session start would otherwise buy a session-long pass, which is the same silent bypass wearing a receipt. A slash command you typed yourself arms the gate as well as a `Skill` call does, since it is one.

The skill gate asks **once per unrouted turn**, not once per edit. It fires per tool call, so a ten-edit turn would have cost ten prompts, and a gate that produces a wall of prompts is a gate you learn to click through, which is the same bypass by a slower route. The first ask stamps the turn (keyed by the transcript entry's uuid, since hashing the prompt text alone collides on a repeated "continue") and the rest of that turn passes. The tradeoff is explicit: denying the first edit lets the remainder of the turn through, because the denial itself is the redirect.

Both **fail open**: unreadable transcript, malformed stdin, or a project with no gate command all pass. A gate that guesses does more damage than one that abstains, and check 23 is behavioral for exactly this reason, since a gate that silently returns `{}` is indistinguishable from a gate that works until the day you needed it. `CRAFTKIT_GATE=off` disables both.

Worth noting what this reaches that the routing hook never could: `UserPromptSubmit` does not fire for subagents, so no routing context reaches one, while `PreToolUse` does. An unrouted subagent edit was previously invisible.

Caught while testing the gates on their own diff: editing through the shell (`sed -i`, a heredoc, `tee`) writes a file with no `Edit` tool call, so **neither** gate saw it, which is the bypass an agent skipping a skill is most likely to take. The Stop gate now takes its file list from `git status` whenever the turn's commands look write-ish, and only then, so a tree that was already dirty before the session cannot gate a read-only turn. The skill gate stays tool-scoped: a `PreToolUse` matcher on `Bash` would have to guess which commands write, and it would fire on every `sed` in a pipeline. That gap is documented rather than papered over.

Subagents needed handling in both directions, found by auditing the change rather than by using it. A subagent gets its own transcript under `<session>/subagents/`, with `isSidechain` on every entry, so the parent's `Skill` call is not in it: the skill gate would have prompted on every edit a `/parallel-build` implementer makes, in a context where a background agent may have nobody able to answer. Sidechain turns pass, and routing stays the parent's job. The mirror of that leak is worse and less obvious: a parent that delegates all its edits shows no edits in its own transcript, so the Stop gate saw a clean turn. A turn that spawned an agent now takes its file list from `git status`, the same treatment shell writes already got.

**`adapters/claude.sh` installs hooks from a table, not from one hardcoded constant.** `_CRAFTKIT_HOOKS` carries `script%event%matcher%statusMessage` (delimited by `%` because a `PreToolUse` matcher owns the pipe), and wiring generalizes over it: a matcher belongs to the settings *entry* rather than the hook, so an entry with a different matcher is never reused, which would silently widen or narrow which tools a gate sees. Unwiring removes only commands naming our own scripts and collapses only entries it emptied, leaving hand-added hooks like a local formatter guard untouched. The stale-interpreter repair from v1.28.x now applies to every hook instead of just the router. **Check 24** holds the both-directions invariant that check 13 holds for adapters: a script in `hooks/` that no table entry names is never installed, and a table entry with no script registers a command that fails on every event it fires for.

## v1.29.1 — 2026-08-26

**The managed-block marker is now `CRAFTKIT`, not `AGENTIC-SKILLS`.** The wire format had disagreed with the product name since before this repo was called craftkit, leaving a reader no way to tell whose block was in their `CLAUDE.md`. Renaming the constant alone would have been the graphify bug on purpose: the marker is already written into every user's `CLAUDE.md`, `GEMINI.md`, and `AGENTS.md`, so an adapter pointed at a new literal cannot find the old block, takes the append branch, and writes a second one that loads forever as stale always-on rules. `sync.sh:craftkit_migrate_markers` therefore rewrites the pair in place before any adapter looks, and is idempotent because nothing is left to match afterwards. The new marker also drops its em-dash, retiring one of the three check 19 exemptions.

That rename then produced its own failure live: the edit silently no-op'd on two of three adapters, so the migration renamed the block while Claude and Codex kept hunting the retired literal, and both files ended up with duplicate blocks. Fixed, and **check 22** now greps `adapters/` for the retired marker so a partial application cannot ship. `CLAUDE.md` gains the rule that made it obvious in hindsight: a marker rename migrates the block on disk first, and applies to every adapter in one change.

**`sync.sh` prunes orphaned staging directories.** Retiring an adapter deleted its state files but left its staging dir behind, so `~/.craftkit/copilot` and `~/.craftkit/crush-rules` were still on disk months after the v1.25.1 removal. Staging dirs are ours and rebuilt every sync, so any whose prefix matches no live adapter is an orphan. Pruned by prefix rather than against a retired-list, so the next retirement self-cleans.

**Check 5 no longer passes vacuously on a misspelled `craftkitInject` field.** It greps `^craftkitInject:`, so a typo in the *field* left `_list` empty, the target loop skipped, and the agent installed carrying no injected body at all: `fe-review` would review without the EVPMR constraints it exists to enforce, silently and indefinitely. Any frontmatter key mentioning inject that is not exactly `craftkitInject` now fails. The assertion sits deliberately above the empty-list `continue`, because a misspelled field is precisely what makes the list empty, and the first attempt at this check was placed below it and so was never reached.

## v1.29.0 — 2026-08-26

**`/grill` learns the seven things the upstream docs teach and the skill never said.** The skill was adapted from mattpocock/skills `grilling` + `grill-with-docs`, but only the mechanism came across: design tree, frontier, question format, facts-vs-decisions. Reading those docs in full surfaced seven behaviors that change what a session does, all now in `skills/grill/SKILL.md`. **Ungrillable questions** are the big one: how a layout looks or an interaction feels cannot be settled by talking, and talking anyway is where sessions balloon, so they get named, parked, and routed to `/ideate` or a throwaway build. The round now states that it is answerable by number alone. The recommendation must be worded so agreeing with it never means answering "no" to the question above it, a known upstream rough edge. The frontier is the agent's judgement rather than a computed graph, so two coupled questions can share a round, and the fix is to reopen that branch next round instead of defending it. Blanket agreement gets challenged, because a user who answers "agreed" to every question has decided nothing and the plan carries certainty it has not earned. A frontier past roughly a dozen questions means the scope is too big, so propose splitting rather than grinding. One-at-a-time is supported on request, not merely tolerated.

**Em-dashes are gone from the repo's prose, and a gate keeps them gone.** The em-dash is a recognizable machine-writing tell, and roughly 1,600 of them across 78 files were rewritten by hand, one sentence at a time, into a comma, colon, semicolon, period, or parentheses as each sentence wanted. Not a mechanical substitution: a table cell that meant "not applicable" became `n/a`, a definition list became `Term: definition`, and `## Step 3 — Implement` became `## Step 3: Implement` across every orchestrator. Verified: `bash -n` on all seven shell files, `node --check` on the routing hook, and `check.sh` clean.

Three classes keep their em-dash because they are wire format, not prose, and new **check 19** exempts them by line pattern rather than by file, so a genuine slip on the same line still fails. The `## vX.Y.Z — date` heading is the format `release.yml` and `check.sh` both parse, and `CHANGELOG.md` is a historical record that is never rewritten. The two managed-block markers, `BEGIN AGENTIC-SKILLS` and `BEGIN CRAFTKIT-INJECTED-RULES`, are already written into every user's `CLAUDE.md`, `GEMINI.md`, and `AGENTS.md`: changing either string would stop the adapters finding the existing block, and they would append a second one and orphan the first forever. That is the bug the exemption exists to prevent, found while sweeping rather than after shipping.

Check 19 builds the character from its UTF-8 bytes with `printf` so `check.sh` can scan itself without matching its own source. The convention is written down as a writing lever in `CLAUDE.md`, next to the no-op test and the leading-words rule it belongs with.

**Ponytail rubric widened from upstream v4.9.0.** A drift check against `dietrichgebert/ponytail` found three tag descriptions that had grown more inclusive than ours. `native:` covered only a dependency doing the platform's job and now covers hand-written code doing it too. `yagni:` gains "config nobody sets" as a third concrete case. `delete:` gains "speculative feature", which is blunter than "flexibility nothing uses". Added with them: a finding must name its replacement, the stdlib function or platform feature or shorter form, because `/ponytail-review` already demanded that while the always-on rubric the writing side authors under did not, so the self-pass was the weaker half. One table in `rules/karpathy-guidelines.md` carries all of it: the two ponytail skills and the cold agent only name the tags and defer meanings there, and the agent receives the table live through `craftkitInject`, so a single edit reaches every consumer.

Checked and found already current: upstream's `ponytail:` marker narrowing (their #120) demanded a real corner-cut with a known ceiling, which this repo already required, in more specific terms and with examples. Their new FAQ entry confirms ponytail and caveman are complementary rather than overlapping, which is how they are wired here. `narrate:` remains a craftkit extension; upstream ships five tags, not six.

Declined, with reasons: `ponytail-gain` prints upstream's own benchmark medians rather than anything measured here, so it changes no engineering behavior. `ponytail-help` duplicates what the routing hook, README, and skill tree already carry, which trips this repo's duplicate-concept check. The `lite`/`full`/`ultra`/`off` mode system collides head-on with the caveman plugin, which already owns those level names in this setup, and ponytail is always-on here through `karpathy-guidelines` rather than mode-switched. The fifteen new tool adapters are outside the four this repo syncs by choice.

**graphify wired into `/debug` and `/fe-performance`, as a tool rather than as content.** [graphify](https://github.com/Graphify-Labs/graphify) parses a repo into a knowledge graph with tree-sitter: deterministic, local, no embeddings and no vector store, with every edge tagged `EXTRACTED` or `INFERRED` so inference is visible. `/debug`'s Isolate step now queries the graph first (`graphify affected` for blast radius, `export callflow-html` for the path in) and falls back to `cavecrew-investigator` when no graph exists, which turns a grep sweep into an edge traversal. `/fe-performance`'s barrel-import audit uses the same query to name what a barrel actually drags in, instead of reasoning it out against the `fe-rules` Imports rule. Its install machinery is deliberately not adopted: it targets the same four destinations craftkit's adapters already own, so it is a Tooling dependency like RTK, Caveman, and Ponytail.

**The managed CLAUDE.md block now survives a third-party tool eating its BEGIN marker,** and **check 21** proves it against a fixture. graphify's global mode writes a `## graphify` section into `~/.claude/CLAUDE.md`, and its uninstall deletes from that heading to the next `## ` heading. Our block opens with an HTML comment followed by rule bodies full of `## ` headings, so the strip took the BEGIN marker and the first rule's frontmatter with it and left an orphaned END. `_rebuild_claude_md` then failed its BEGIN-present test, took the append branch, and wrote a *second* block, leaving the orphaned copy loading as always-on rules with nothing to signal it. Reproduced by running graphify's own `_remove_marker_section` against a simulated file before writing the fix. The guard drops the orphaned END and reports that stale text may remain above it, rather than guessing which lines were ours: outside the markers, our content and the user's are indistinguishable by position. Project-scoped installs, graphify's default, never touch the file at all.

**Check 20 catches dangling in-page anchors.** GitHub derives an anchor from heading text, so the em-dash sweep above retargeted three README headings and broke four TOC links: `" - "` collapses to `--` in a slug but `", "` collapses to `-`, so each link kept a dash its heading no longer had. Nothing failed loudly, because a dead anchor just scrolls nowhere. Found by diagnostics after the sweep was already reported clean, which is why it is now a gate.

Reviewed and rejected in the same pass: `gvzdv/claudish-to-english`. It is a `MessageDisplay` hook that pipes every assistant message through a second model with a one-line "make it simpler" prompt, so there is no rubric to port, and a second display-layer rewriter would fight the caveman plugin's hooks over the same text. The rubric-based equivalents already here are `skills/humanizer` and the writing levers. Encoding the tell as an authoring rule costs nothing per message; a second model costs one call per message.

## v1.28.1 — 2026-08-19

**Restore the plan gate on model tiers.** v1.28.0 replaced plan detection with a derivation — "the top three entitled families become cheapest / everyday / escalate" — and it looked equivalent, because it reproduced both historical plan rows exactly. It was not. The signal it leaned on to tell the plans apart was the presence of a fable entry, and on the account it was built against that entry comes from `additionalModelOptionsCache`: a *picker* list, not an access list (`claude-fable-5` itself reads `entitled: false` there). Advertise fable to a Pro account — upsell, trial, "available on a higher plan" — and its everyday tier silently jumps from sonnet to opus, on a repo whose whole point is that skills route by tier.

The mistake was throwing out plan detection along with the hardcoded ids. The ids were what went stale every release; the plan signal never did, and `oauthAccount.organizationType` still carries it.

- **Plan picks the tier window, entitlements pick the ids inside it.** Enterprise reaches the frontier family (sonnet / opus / fable → everyday is opus); personal caps below it (haiku / sonnet / opus → everyday is sonnet) regardless of what the picker advertises. Unreadable config or unrecognized plan falls to the personal window — the conservative side. Ids inside the window are still the newest entitled version of each family, so a release still needs no edit here: an `opus-6` displaces `opus-5` on its own.
- **`check.sh` check 18 now asserts both windows**, including the exact regression: a personal plan shown fable in the picker must still resolve `everyday=sonnet`. Verified the assertion bites by removing the cap — it fails on precisely that case and on the matching cheapest tier.
- The injected tier line names the detected plan, so a wrong window is visible in the context rather than only in behavior.
- README's resolution diagram gained the plan branch, and both diagrams re-rendered through mermaid-cli.

## v1.28.0 — 2026-08-19

**Model tiers are resolved from account entitlements instead of written down.** Opus 5 shipped, and updating for it meant editing 17 files — the plan table in `rules/using-agent-skills.md`, the same table in `README.md`, 13 skill `**Model:**` lines, `commands/{define,fix,pr-message,team-build}.md`, and two constants in the hook. That treadmill has run on every Claude release since `claude-opus-4-8`, and its failure mode is silent: a missed line keeps routing work to a retired model with a plausible-looking label.

- **`hooks/craftkit-routing.js` derives the trio instead of hardcoding it.** Claude Code already caches the real answer in `~/.claude.json` — `modelAccessCache` lists every model with an `entitled` flag, `additionalModelOptionsCache` carries extra picker entries (a base id can read `entitled: false` while its `[1m]` variant is selectable, so the two are unioned). The hook takes the newest entitled version per family, ranks families `haiku < sonnet < opus < fable`, and injects the top three as cheapest / everyday / escalate. Both retired plan rows fall out of that rule unchanged — no fable → haiku/sonnet/opus, fable → sonnet/opus/fable — so the email-domain plan guess is gone, replaced by what the account can actually run. A version bump inside a known family is now a no-op here; only a brand-new *family* name touches `FAMILY_RANK`, since a name alone cannot say where it ranks.
- **Skills and commands name a tier, never a model id.** 17 hardcoded ids removed; the injected line is authoritative, and agents spawn on the family alias (`sonnet`/`opus`/…), which self-updates to the newest model in its family — which is why the `model: sonnet` pin in every `agents/*.md` frontmatter was already release-proof and stays.
- **Two new `check.sh` gates hold the property.** Check 17 fails on any `claude-<family>-<digit>` id in `rules/`, `skills/`, `commands/`, or `agents/`, so the treadmill cannot be reintroduced by hand. Check 18 is behavioral — it runs the hook against four fixtures (both historical plan shapes, a picker-only fable, an `opus-6-2` release, an unreadable config) because a rank or parse regression still emits a plausible tier line and would otherwise pass a grep.
- **The other three tools, same property by their own means** (researched against primary docs — `docs/research/self-updating-model-ids.md`, the repo's first research note). The Claude fix left Gemini/Cursor/Codex pinned, and the check above was vendor-scoped, so nothing caught that **`codex-mini-latest` had been retired since 2026-02-12** — six months dead in the routing table — or that `o3` shuts down 2026-12-11. Gemini CLI turns out to ship the same mechanism Claude Code does: first-party `auto`/`pro`/`flash`/`flash-lite` aliases resolving against CLI constants *plus* the account's preview entitlement (`flash-lite` already crossed 2.5 → 3.1 on its own), so the table takes those rather than the API's `gemini-*-latest`, which can hot-swap onto a rate-limited preview build against Google's own production guidance. OpenAI exposes no self-updating coding id at all — `gpt-5.6` looks like an alias but pins the *minor* version — so Codex CLI now leaves `model` unset and lets its server-refreshed catalog resolve the default, carrying the tier in `model_reasoning_effort` instead. Cursor has no committable model selector on any documented surface, so that row says so instead of naming ids nobody can set. Check 17's regex widened to all four vendors accordingly.

- Unreadable entitlements fall back to the family aliases `haiku`/`sonnet`/`opus` and say so in the injected line, rather than guessing a versioned id that may not exist on the account.

## v1.27.0 — 2026-08-11

Added the `LICENSE` that `package.json` had been promising for 26 releases, plus `CONTRIBUTING.md`.

Started as a question about why GitHub shows only one tab on the repo page. It shows tabs for a fixed allowlist of community health files (`README`, `CODE_OF_CONDUCT`, `CONTRIBUTING`, `LICENSE`, `SECURITY`, `CITATION`) — `CHANGELOG.md` is not on it and never gets a tab, so `v1.26.0`'s split was fine as-is. But checking which of those files existed surfaced a real problem.

- **`package.json` declared `"license": "MIT"` with no `LICENSE` file anywhere in the repo.** npm advertised MIT while the grant existed nowhere, GitHub could not detect or display it, and four MIT-licensed upstreams had been adapted without the notice their license requires. A license claim nobody can read is not a license.
- **`LICENSE` added** — MIT text, `Copyright (c) 2026 Gusti Raditia Madya`, plus a third-party section naming each adapted upstream and what it became. The four attributions were verified against the files themselves rather than from memory: `mattpocock/skills` → `skills/{grill,research,handoff}` + CLAUDE.md's writing levers; `addyosmani/agent-skills` → `skills/{adr,docs,interview,spec,plan}`; `UditAkhourii/adhd` → `skills/ideate`; `tjboudreaux/cc-thinking-skills` → `skills/think`. Exact upstream copyright lines are not reproduced because they were not available to copy verbatim — the section invites those authors to open an issue if they want their notice included as written.
- **`CONTRIBUTING.md` added**, carrying the gate (`check.sh` exit 0, second `sync.sh` reporting no work), the full list of what `check.sh` catches, the release procedure, and the conventions that bite. The README keeps a three-line pointer instead of the buried section it had. Authoring rules stay in `CLAUDE.md` deliberately — that file is loaded into every session working in this repo, so it is the copy that actually gets followed.
- **`check.sh` check 16** — a declared license must have license text behind it, and the file must name that license **in its header**. The header restriction is the point: an initial version grepped the whole file and passed a deliberately mismatched `Apache License` header, because "MIT-licensed" in the third-party attribution block satisfied it. Caught by testing the branch rather than trusting it; all three branches (no claim, no file, header mismatch) verified failing before passing.
- Skipped `CODE_OF_CONDUCT.md` and `SECURITY.md`: for a single-maintainer skills repo they are boilerplate nobody reads, which is what the ponytail rubric exists to catch.

## v1.26.0 — 2026-08-11

Split the changelog out of the README and gave it a readable shape.

The README was 88K, and **41.9K of it — 48% — was the changelog: 40 table rows**, the largest a single 6,025-character cell. Splitting the file was the obvious half; the real problem was that changelog prose was living in table cells, where a 3K entry is a wall no matter which file holds it. So this does both.

- **`CHANGELOG.md` created**, one `## vX.Y.Z — date` section per release, newest first. All 40 entries moved with bodies preserved verbatim (verified byte-for-byte before reformatting). README: **88K → 44.5K, 775 lines.**
- **The seven oversized entries reformatted** into a one-line summary plus bullets — `v1.19.0` (6.0K, its inline `(1)`–`(4)` / `(a)`–`(d)` enumerations became real bullets), `v1.22.0`, `v1.23.0`, and this session's `v1.24.0`, `v1.24.1`, `v1.25.0`, `v1.25.1`. No prose block over 1.9K remains.
- **The release workflow's silent failure mode is gone.** `release.yml` extracted notes with `grep "| \`$VERSION\`" README.md` and, on no match, fell back to `ENTRY="See README for full changelog."` — so moving the changelog would have shipped generic notes on every future release with no error at all. It now extracts the section between `## <version>` headings in `CHANGELOG.md` and **fails the release** when the section is missing.
- **The trailing space in `"^## " v " "` is load-bearing.** Without it, `awk` matches `v0.2.1` against `v0.2.10` and concatenates both entries into the notes. Verified synthetically by appending a `v0.2.1`/`v0.2.10` pair: the guarded match returns one entry, the unguarded one returns both.
- **`check.sh` check 10** now reads the newest `## vX.Y.Z` section of `CHANGELOG.md` instead of the README's top table row, so `package.json` + README header + `CHANGELOG.md` must still agree.
- **Deliberately not split further.** After this the README is 775 lines — normal. `Using the workflows` (15.6K) is linear teaching content that loses its single-scroll narrative if broken up, and the Skills/Agents reference tables are check 9's grep targets, so moving them costs a check rewrite for readers who reach them by table-of-contents anyway.
- **Stale references from `v1.24.0` swept up in `CLAUDE.md`:** `sync.sh` described as distributing into "all 6 tools", and the never-edit-installed-files warning still naming VS Code settings instead of `~/GEMINI.md` and `~/.codex/`. The check-list summaries in both `CLAUDE.md` and README now name checks 13–15, which had been added without updating either.

## v1.25.1 — 2026-08-11

Paid the `v1.24.0` ponytail debt — the Copilot and Crush adapters are gone.

They were kept solely so an existing install could uninstall itself. That pass has run, so this deletes exactly the list the `ponytail:` marker named: `adapters/copilot.sh`, `adapters/crush.sh`, their `source` lines, `RETIRED_ADAPTERS`, `retire_adapter`, `retire_copilot_projects`. **−281 lines**, no behavior change for anyone already on ≥ v1.24.0, and the repo now carries **no `ponytail:` markers at all**.

- **Stated plainly, because it is why the code existed:** a machine that never pulled v1.24.0–v1.25.0 will never be cleaned up, and keeps stale Copilot entries in VS Code `settings.json` plus a frozen Crush managed block. Recover with `git show a8b0bec:adapters/copilot.sh`.
- **`check.sh` check 13 rewritten around the invariant that outlives retirement.** Its `RETIRED_ADAPTERS` half became unreachable once the array was deleted. Rather than dropping that half, it now asserts the reverse direction: every `adapters/*.sh` on disk must appear in `ADAPTERS` — precisely the half-finished state this release cleaned up, an adapter file left behind reading as a supported tool while nothing syncs it. The gate now fails both ways (listed-but-missing, present-but-unlisted); both verified failing before passing, the orphan case by restoring `crush.sh` from `a8b0bec`.
- **`CLAUDE.md` retirement section rewritten** from a description of live code into the two-release *procedure* to follow next time: teardown pass first, keep the adapter sourced under `RETIRED_ADAPTERS`, mark it `ponytail:` with the release it dies in, delete one release later, never touch files the adapter wrote into other repos. The mechanism is worth keeping as institutional knowledge even though the implementation is gone.

## v1.25.0 — 2026-08-11

The routing gate demanded a `parallel-*` command from contexts that structurally cannot run one.

A `parallel-*` orchestrator exists to spawn agents, so a subagent (which gets no Agent tool) or a session whose instructions disable spawning cannot execute one. Yet `rules/using-agent-skills.md` declared *"Dynamic parallel is the default"* unconditionally, and core behavior #10 made announcing the matched skill a `MANDATORY GATE` with `Never silently skip`. Nothing in the always-active rule or the routing hook acknowledged a no-spawn context.

The `Sequential fallback` section held the exact commands needed but framed them only as *"when you want a lightweight, single-pass run"* — a preference, never a sanctioned substitute. That left such a context two options, and it took the honest one: narrate the conflict every turn (*"normally /parallel-build, but this session forbids subagent spawning, so I run … inline"*), which is core behavior #9 working as designed and a per-turn token cost the user pays. Same defect class as the two `v1.19.0` fixed — an always-active rule stating something unconditionally that is false in some contexts.

- **Fixed by naming the substitution** instead of leaving it to be re-derived: a no-spawn table (`/parallel-build`→`/build`, `/parallel-review`→`/review`, `/parallel-ship`→`/ship`, `/team-build`→`/build`) in the rule, and one line in `hooks/craftkit-routing.js`.
- **Announce the command actually run**, state the substitution *once* if it costs a validation axis, then stop repeating it — explicitly distinguished from the `[WARNING] agent skipped` case, which is an agent that spawned and died.
- **The old fallback table survives**, retitled *"Sequential fallback by choice"*: preferring sequential when spawning **is** available remains a separate, valid reason.
- **No new commands** — all four twins already existed, which is why the fix is a mapping rather than content.
- **`check.sh` check 15**: every `commands/parallel-*.md` must have a real sequential twin on disk and be mapped in both the rule and the hook, since those two duplicate the routing table by design and drift silently. All three failure branches verified failing before passing (missing twin file, mapping absent from rule, mapping absent from hook).
- **Two bugs in the check itself, caught by that verification:** `$_pn\`` and `$_pn→` both absorb the following bytes into the variable name under `set -u`, so the check died with `unbound variable` instead of reporting. Braces now delimit every expansion.

## v1.24.1 — 2026-08-11

The routing hook's node path was pinned to a version fnm can prune, and the wire that set it was write-once.

Hooks spawn with no shell profile and a stripped `PATH` (`/usr/gnu/bin:/usr/local/bin:/bin:/usr/bin:.`), so the registered command must carry an absolute interpreter. Three layers all produced the same silent degradation `v1.23.0` fixed for the `rtk` `PreToolUse` hook: a dead `UserPromptSubmit` hook simply yields no `additionalContext`, so the entire skill-first routing gate disappears with nothing but a dim hook error to show for it.

- **1 — the path was version-pinned.** `_resolve_node_bin` preferred `~/.local/share/fnm/node-versions/<v>/installation/bin/node`. Absolute, but one `fnm uninstall` of that version turns the hook into `node: command not found`. It now prefers a package-manager-managed symlink (`/opt/homebrew/bin/node`, then `/usr/local/bin/node`) that brew repoints on upgrade, falling back to fnm only when no managed node exists.
- **2 — the wire was write-once.** `_craftkit_hook_wire_settings` bailed with `sys.exit(0)  # already registered` on any existing entry, freezing the interpreter at whatever install day resolved — the same orphan class as an adapter dropped from `ADAPTERS` with no teardown, meaning no fix could reach an existing machine. It now re-points an entry whose interpreter no longer exists, or is a version-pinned fnm path, printing the before/after, and leaves a working non-pinned command alone since that may be deliberate.
- **3 — found only because the fix was tested against a live install and changed nothing.** `install_claude_craftkit_hook` called the wire *inside* the branch that copies a changed hook script, so on any machine whose `craftkit-routing.js` was already current — every machine that had synced once — the wire never ran. Now called unconditionally, printing only when it re-points, so a repeat sync stays silent.
- **`check.sh` check 14**: `_resolve_node_bin` must return an absolute, non-version-pinned path whenever a managed node is present (skipped otherwise). Verified failing with the preference removed before being made to pass.
- **Verified on a live install:** run 1 printed the re-point from `fnm/node-versions/v22.22.3` to `/opt/homebrew/bin/node`, run 2 reported no work, and the re-pointed command exits 0 under `env -i PATH=/usr/gnu/bin:/usr/local/bin:/bin:/usr/bin:.`.
- Found while diagnosing a `node: command not found` error that turned out to be the caveman plugin's own `plugin.json` declaring bare `node`; craftkit's hook was already absolute, but the investigation surfaced that it was one pruned fnm version away from the identical failure.

## v1.24.0 — 2026-08-11

Narrowed the fan-out from six tools to four — GitHub Copilot and Crush retired.

The kept set (Claude Code, Cursor, Gemini CLI, Codex CLI) is the set where every member has a headless entry point (`claude -p`, `cursor-agent`, `gemini -p`, `codex exec`), which is the prerequisite for one tool spawning work in another. Copilot is IDE-bound and Crush is TUI-only, so neither could ever participate in cross-tool agent fan-out.

- **Retirement is a teardown pass, not a deletion.** Dropping an adapter from `ADAPTERS` alone is the harmful move: the removal loop that would uninstall it stops running, so the tool keeps loading a frozen copy of the rules indefinitely with nothing to signal why.
- **`RETIRED_ADAPTERS` + `retire_adapter`** keep the adapter *sourced* and replay its own `uninstall_<a>_{skill,rule,command,agent}` over every name in its state files, call `finalize_<a>`, then delete the state files so the pass is a permanent no-op. Reusing each adapter's own teardown instead of re-deriving paths is the point — Copilot's removal edits the user's VS Code `settings.json` through `jq`, Crush's strips a managed block out of `CRUSH.md`. Both adapter files are marked `ponytail:` for deletion one release out.
- **Deliberately not cleaned up:** per-project Copilot `@`-agents wrote real files into *other* repos, quite possibly committed there, so `retire_copilot_projects` prints and unregisters the `.github/agents` paths rather than deleting inside someone else's git repo. `scripts/init-copilot-agents.sh` deleted — teardown never calls it.
- **`check.sh` check 13 — adapter arrays resolve.** `sync.sh` calls adapter functions by string interpolation, so a name listed with no sourced file dies at the first call, *mid-sync*, after some tools are already written. Asserts every name in either array has both an `adapters/<a>.sh` and a source line, and that no name sits in both. Verified failing before passing.
- **Codex CLI promoted to a first-class row.** Narrowing exposed that Codex was a sync target with no entry in the model-routing table while the retired Copilot had one. It now carries its tier row and `codex exec` shell fan-out; `/ideate`'s portability table moves it from degraded to full parallel spawn.
- Tool lists reconciled across `README.md`, `CLAUDE.md`, `package.json`, `commands/{pr-message,team-build}.md`, `skills/{docs,ideate}/SKILL.md`. Historical changelog entries left as written — they record what was true at the time.

## v1.23.0 — 2026-08-10

**RTK's `PreToolUse` hook was silently dead, and with it the whole token filter.**

`ensure_tools` calls `rtk init -g --auto-patch`, which registers the hook as bare `rtk hook claude`. Claude Code spawns hooks under a stripped `PATH` — `/usr/gnu/bin:/usr/local/bin:/bin:/usr/bin:.`, no `/opt/homebrew/bin`, no fnm — so the bare name died with `/bin/sh: rtk: command not found`. The failure is *non-blocking*, which is what made it expensive rather than obvious: the tool call proceeded unrewritten, so `git status` never became `rtk git status` and every Bash call ran unfiltered, with nothing but a dim hook error to show for it. Against the 72.8% / 35.0M tokens `rtk gain` reports saved, that is the entire point of the proxy silently switched off.

- **`_rtk_hook_absolutize()`** in `sync.sh` rewrites any bare `rtk hook` `PreToolUse` command to the absolute path from `command -v rtk`, called right after each `rtk init` — necessary because `rtk init` re-registers the bare form on every run, so a one-time hand fix would not survive the next `AGENTIC_SETUP=1` sync. Resolved dynamically rather than hardcoded, so Intel Macs (`/usr/local/bin`) and Linux work too.
- Same class the Claude adapter already solved for node via `_resolve_node_bin`; the rtk hook was the unpatched sibling. (`v1.24.1` later found that `_resolve_node_bin` was itself pinned to a prunable fnm version.)
- **`check.sh` check 12** asserts `ensure_tools` both defines and calls `_rtk_hook_absolutize`, guarding the fix from deletion; verified failing before passing.
- **Verified end-to-end under `env -i`**, the exact environment that broke it: the hook now returns its `RTK auto-rewrite` payload.
- **Not fixed and not ours** — the companion `node: command not found` comes from the caveman plugin's own `plugin.json` declaring bare `node "${CLAUDE_PLUGIN_ROOT}/..."`; the plugin cache is overwritten on update, so that needs an upstream PR. Harmless meanwhile because the installer left absolute-path duplicates of both caveman hooks in `settings.json`, which is why caveman works while the error prints.

## v1.22.0 — 2026-08-09

Three skills adopted from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) after a duplicate/conflict audit against the existing catalog.

- **`/grill`** — interactive stress-test of an existing plan/decision via frontier-round interview (design tree; whole frontier asked per round, each question with a recommended answer; sub-agents fetch facts so the user only makes decisions). Captures resolved terms into a standalone `docs/glossary.md` — deliberately not `docs/context.md`, which `/fe-context` regenerates — and offers `/adr` on the three-condition test. Positioned against `/interview` (de-fuzz a new ask, one question at a time) and `plan-roaster` (cold single-pass) so all three keep distinct niches.
- **`/research`** — background agent investigates primary sources only (official docs, source code, specs) and writes a cited note into the repo.
- **`/handoff`** — compacts the session into a handoff doc (goal, verified state, decisions with their why, ordered next steps, suggested skills) in the OS temp dir, referencing existing artifacts by path instead of duplicating them, secrets redacted.
- **`/interview` upgraded** with two grilling ideas: mark the recommended answer among candidates, and "facts are your job, decisions are the user's" — look up what the environment can answer before spending a question.
- **Spec-conformance flag condition** in the parallel classifier: when `docs/context.md` has a PLANNING block, `code-quality` is instructed to verify the diff against the planned spec and acceptance criteria, closing the `/define` → build → review loop.
- **`CLAUDE.md` gains "Writing levers for agent-consumed docs"** (no-op test, leading words, state-the-positive, pointer wording as invocation lever, completion-criteria demand) mined from `writing-for-agents`.
- **Caveman dedup** — a token audit of the live install found the caveman instructions loaded ~4×: `rules/caveman.md` synced into the managed block, a second copy in an orphaned `AGENTIC-GENERAL` block left by an old installer, a stray third copy, plus the caveman plugin injecting the same text per-turn via its hooks. One channel wins: the plugin (level tracking, stats, persistence). `rules/caveman.md` deleted — the sync state-file removal loop uninstalls it from all six tools automatically — and `using-agent-skills` / README now name the plugin as the sole delivery. **~1.2k tokens/session + ~150 tokens/turn reclaimed.**

**Considered and skipped as duplicates or conflicts:** `diagnosing-bugs` (`/debug`), `tdd` (test-skill routing), `code-review` (`/parallel-review`; its Spec axis adopted as the flag condition above), `to-spec`/`to-tickets`/`triage`/`wayfinder` (tracker-centric; `/spec` + `/plan` cover the need), `ask-matt` (routing hook), `improve-codebase-architecture`/`codebase-design` (deepening philosophy clashes with ponytail's deletion bias).

Routing wired: hook `General:` line, discovery-tree entries (grill under Planning & docs, new General-utilities group), grill tiebreaker.

## v1.21.0 — 2026-08-06

**Platform detection moved from inference to `cwd`.** The routing hook told the model to detect RN/web vs Android vs iOS itself, and `using-agent-skills` warned that announcing a `/fe-*` skill on a `.kt` or `.swift` task is a routing error — a rule against a mistake the setup invited, since the model only had filenames to go on and a native repo with no staged changes gives it nothing. That is deterministic work handed to a probabilistic step, against core behavior #7 (if code can answer, code answers). `hooks/craftkit-routing.js` now walks up from the hook payload's `cwd` (falling back to `process.cwd()`, capped at 12 levels) checking each level for `settings.gradle{,.kts}` / `build.gradle{,.kts}` → Android (MVP), `Podfile` / `Package.swift` / `*.xcodeproj` / `*.xcworkspace` → iOS (MVVM-C), `package.json` → React Native / web (EVPMR). Nearest ancestor wins, so an RN root reports RN while its `android/` subdir reports Android — the right answer in both places; several markers at one level report as mixed; no marker anywhere emits no line rather than a guess. The result is injected as an authoritative `Platform (detected from cwd)` line, so `"write tests for this"` in an Android repo can no longer land on `/fe-test`. **New `check.sh` check #11, behavioral not grep** — it builds three fixture dirs, runs the real hook against each, and asserts the label, plus asserts the hook exits 0 on malformed stdin. Both matter because a `UserPromptSubmit` hook that dies just yields no context: a marker typo or a parse crash removes the entire skill-first gate silently, and a grep-based check would pass on detection that never fires. Skips with a notice when `node` is off `PATH`. Verified to fail before being made to pass, for both classes.

## v1.20.0 — 2026-08-06

**Barrel-import discipline moved to write time.** The guidance existed — `skills/fe-performance/SKILL.md` had a "Direct imports, not barrels" block — but it lived in an on-demand *performance* skill, so it was absent from context during ordinary feature and bugfix work. That is exactly when the mistake gets made: a shared helper was added to a package barrel and imported through it from three call sites, and the cost only surfaced in PR review. The barrel re-exported hooks, a query provider and a context alongside pure utils, so two of those importers pulled react-query, feature-control and provider code into their module graph for one string function. New **`## Imports`** section in `rules/fe-rules.md` (always active), covering the module-over-barrel rule with a monorepo example, the corollary that a new shared helper must **not** be added to the barrel (an available path invites the costly import next time), consistency when the file already imports from that barrel, and the test bonus — a deep-imported helper survives a `jest.mock` of the barrel with no `jest.requireActual` threading. Per the token audit, the `fe-performance` block collapses to a one-line pointer plus its own distinct job (audit existing barrel imports during a bundle-size investigation), so the concept has one home. Reaches the `fe-review` cold agent live via its existing `craftkitInject: fe-rules` — no hand-copied duplicate.

## v1.19.0 — 2026-08-05

**The parallel workflows now run on iOS and Android, not just RN/web.** `/parallel-review`, `/parallel-ship`, and `/parallel-build` hardcoded `rtk tsc` + jest-93% gates and a `fe-*`-only agent set, and the classifier keyed on `View*.tsx`/`Presenter*.ts` — so a `.kt` or `.swift` branch landed in a command with the wrong gates and no matching reviewer, while the sequential `/build` `/fix` `/ship` had platform-routed for versions. Closed in four parts.
- **(1)** **`craftkitInject` resolves skills, not just rules** — `adapters/claude.sh` now looks up each injected name as `rules/<n>.md` first, then `skills/<n>/SKILL.md` (`_claude_inject_source_path`), so a cold agent can carry a live *skill checklist*. That is what makes native agents maintainable: no hand-copied duplicate to rot.
- **(2)** **Six native cold agents** — `android-review` `android-a11y` `android-performance` `ios-review` `ios-a11y` `ios-performance`, each a thin prompt over its injected skill, each told it cannot run Gradle/Bazel/SwiftLint/TalkBack/VoiceOver/Instruments and to name the manual check or measurement still owed instead of asserting one. `code-quality`, `ponytail-review`, and `adversarial` stay platform-agnostic and run on all three.
- **(3)** **Platform-aware classifier** — `using-agent-skills` gained Step 1.5 (detect platform; a mixed diff unions both tables) and per-platform Step 2 tables for MVP (Activity/Fragment/Widget, Presenter, ViewModel, Repository, Dagger, `strings.xml`) and MVVM-C (ViewController/View/Cell, ViewModel, Fetcher, Contract/Factory/Coordinator, `*.strings`); the adversarial trigger now counts layers in any of the three architectures, and Step 4 announces the detected platform.
- **(4)** **Step 0 in all three commands** — per-platform gate rows (`gradlew lintGeneralDebug` + `testGeneralDebugUnitTest`; `swiftlint lint` + `bazelisk test`), the 93% coverage bar scoped to RN/web with native reporting actual module coverage or stating it isn't measured, native context downgraded to sibling-screen reading for single screens, and the repeated per-agent payload blocks collapsed into one message template + an agent/platform/include-when table (which is what kept 12 agent variants from tripling these files). `parallel-build` also routes its scaffold/patterns/test phases per platform; native has no `*-patterns` agent by design — the patterns skill already ran in Phase 2 and the review agent covers the layer contract.

**Two pre-existing routing bugs found by the follow-up repo audit and fixed in the same release.**
- **(a)** *Test intent was platform-blind* — the routing table sent every "write tests" / "coverage is low" phrasing, plus both ambiguous-test tiebreakers, to `/fe-test`, which is Jest + 93% + EVPMR paths; on a `.kt`/`.swift` repo that is the wrong skill while `/android-test` and `/ios-test` sat unreachable unless named. The row and tiebreakers now resolve platform first, `skills/fe-test/SKILL.md` opens with a platform gate that stops and redirects (and forbids carrying the 93% bar into native), and the hook + README rows match.
- **(b)** *`docs/context.md` was declared mandatory with no exceptions* while ten `{android,ios}-*` skills declared they don't use it — a direct contradiction inside an always-active rule. Standard context loading now states its scope up front (RN/web, plus native multi-screen only), names the sibling-screen baseline as correct for native single-screen work, generalizes project-root detection to `settings.gradle` / `*.xcodeproj`, and picks the generator per platform (`/fe-context` · `/android-context` · `/ios-context`); failure-mode #9 no longer reads as absolute.
- **(c)** *`skills/pr-message/` deleted* — a 7-line stub whose body only pointed at `commands/pr-message.md`. Because a skill with `alwaysApply: false` installs to the same dest a command does (`adapters/claude.sh:4-5`), the two passes wrote the same file every sync on all six tools; the 137-line command won only because the commands pass happens to run second. Ordering luck, not design. Removing the stub makes the sync idempotent for the first time — `commands: (up to date)` everywhere instead of a perpetual `+ installing: pr-message`. The state-file removal loop uninstalled the orphan automatically; nothing referenced the stub.
- **(d)** *Cursor re-wrote all four rules on every sync* — `install_cursor_rule` injects `alwaysApply: true` after the opening `---`, but `sync_rules_adapter` diffed the **raw source** against the **transformed dest**, so every rule compared as changed forever. Same bug class the agents pass already solved: `sync_rules_adapter` now honours an optional `effective_<adapter>_rule_source` hook (mirroring `effective_<adapter>_agent_source`, including the never-delete-the-source temp guard), and `adapters/cursor.sh` declares one over a shared `_cursor_render_rule` so install and comparison can't drift. Cursor was the only adapter transforming rules on install — the other five plain-`cp` to a staging path, so their raw diff was already honest. `sync.sh` is now idempotent end to end: a second run reports no work on any of the six tools.

**Added `check.sh` — the repo's first verification step.** All four bugs above were mechanical and grep-findable, and all four survived because nothing greps: with no build, lint, or test suite, "verification" was `sync.sh` printing `Sync complete.`, which only proves files copied. `check.sh` codifies core behavior #7 (if code can answer, code answers) with ten checks, each one a regression guard for a bug that actually shipped — `subagent_type` resolution, skill/command dest collision, flat `skills/`, frontmatter/path name agreement, `craftkitInject` resolution, routing-hook targets, per-platform orchestrator coverage, absolute `docs/context.md` claims, README coverage of every agent and skill, and version agreement across `package.json`/README header/changelog. Each was verified to fail before being made to pass. Wired into `CLAUDE.md` and the README as a pre-commit gate.

## v1.18.0 — 2026-08-05

**Comment bloat is now a scored rubric tag.** `v1.17.0` gave the writing side a comment-discipline block, but the ponytail rubric had no tag for it — so neither the write-time self-pass nor `/ponytail-review` ever scored comments, and only `agents/code-quality.md` (readability axis) caught them. Added a sixth tag **`narrate:`** to the rubric in `rules/karpathy-guidelines.md` rule 2 — fails on a comment that restates the code, or on comments denser than the file around it. One row propagates to every consumer: the write-time self-pass, `/ponytail-review`, `/ponytail-audit`, `/android-review`, `/ios-review`, all three scaffolds' after-generating checklists, and the `ponytail-review` agent (live via `craftkitInject`). Tag-specific protected list added so the guard can't strip what matters: a comment carrying a non-obvious *why*, license/pragma headers, and doc comments on public APIs. The comment-discipline block now closes on the causal point — excessive comments mean the code isn't expressive enough, so fix the code — and names `narrate:` as its enforcement. Overlaps `code-quality`'s comment-noise check only on the same `file:line` (→ `[CONSENSUS]` in synthesis, same precedent as the `delete:`/dead-code overlap).

## v1.17.0 — 2026-08-04

**Ponytail moved to write time — kills the review-rewrite loop.** Ponytail lived only on the review side: writers got the abstract ladder, reviewers scored by a five-tag rubric they never saw, so `/ponytail-review` always found a pile and applying it churned files. Fixed in three places. (1) **Shared rubric** — the five tags (`delete:` `stdlib:` `native:` `yagni:` `shrink:`) and the protected list moved into `rules/karpathy-guidelines.md` rule 2 (always active); the three hand-maintained copies in `skills/ponytail-review`, `skills/ponytail-audit`, and `agents/ponytail-review` now reference it (the agent already receives it live via `craftkitInject`). One list, both sides. (2) **Write-time self-pass** — any turn that writes code scans its own diff against the rubric before reporting done, cutting each hit or marking it `ponytail:` with its ceiling, and reports `ponytail self-pass: clean` / what was cut. Wired as an explicit gate in `/build` Step 3, `/parallel-build` Phase 2 (+ report line), `/team-build` per-task definition of done, the after-generating checklists of **all three** scaffolds (`/fe-scaffold`, `/android-scaffold`, `/ios-scaffold`), and CI-gate #3 in `using-agent-skills` core behavior #6. `/android-review` and `/ios-review` gained an **Over-engineering** section with platform-specific hits (Android: forwarding UseCase, single-subclass `sealed class`, hand-rolled `map`/`associateBy`; iOS: single-conformer protocol, forwarding Fetcher wrapper, hand-rolled `compactMap`/`first(where:)`/`Result`, unread Dependency field). The `ponytail-review` agent is now the backstop, not the first pass. (3) **Apply = deletion, never rewrite** — findings act on the named `file:line` only (remove, or swap in the named stdlib/native call); no restructuring, renaming, or tidying while in there, and a rewrite-shaped finding is stated and left alone. The agent must also emit only deletion-actionable findings.

## v1.16.1 — 2026-08-03

**Detached Jumbo.** Removed the `jumbo-cli` global-install block from `sync.sh` `ensure_tools` and its Tooling-table row. Jumbo is a *per-project* memory CLI (`.jumbo/`), but CraftKit never initialized one — it rode along as a global install with zero effect inside this repo, whose memory/context is already handled by `docs/context.md` + the routing/skills system. No behavior change here; existing global `jumbo` binaries are left untouched (uninstall manually with `npm rm -g jumbo-cli` if unused elsewhere).

## v1.16.0 — 2026-08-03

**Automatic over-engineering guard + cheapest-tier reconcile.** New cold agent **`ponytail-review`** (`agents/ponytail-review.md`, `craftkitInject: karpathy-guidelines`, `model: sonnet`) — spawned by `/parallel-build` (Phase 5) and `/parallel-ship` (Phase 2) whenever non-test, non-resource source changes, so bloat (reinvented stdlib, speculative abstraction, dead flexibility) gets caught without a manual `/ponytail-review`. `/fix` gained an inline bloat check on the fix diff. Overlaps `code-quality` only on dead-code (→ `[CONSENSUS]` in synthesis, not waste); `parallel-review` deliberately excluded. Injection (not invocation) is how the discipline reaches cold agents — write-time reach for any future cold *writing* agent is the same `craftkitInject` hook. Also reconciled the plan-blind `cheapest — claude-haiku-4-5` label across 13 skills: the **Model routing** table gains a **Cheapest** column (personal `claude-haiku-4-5` / enterprise `claude-sonnet-5`), skills now reference the table instead of hardcoding haiku, and `hooks/craftkit-routing.js` injects the detected `cheapest=` alongside everyday/escalate. Enterprise floor is `claude-sonnet-5`, matching the sonnet pin on all cold agents (static frontmatter can't branch on plan).

## v1.15.0 — 2026-07-25

**Plan-aware model routing for Claude Code.** `hooks/craftkit-routing.js` now reads `~/.claude.json` → `oauthAccount` on every prompt and detects account tier: Gmail-domain login → personal (everyday `claude-sonnet-5`, escalate `claude-opus-4-8`), `organizationType` containing "enterprise" → enterprise (everyday `claude-opus-4-8`, escalate `claude-fable-5`), anything unreadable/unrecognized → personal (safe default). Detected tier is injected as `additionalContext` each turn. `rules/using-agent-skills.md` **Model routing** table gains a Plan column and generalizes the escalation/fusion-panel process prose to reference "the tier's Escalate model" instead of a hardcoded `claude-opus-4-8`. README **Model routing** section synced to match.

## v1.14.0 — 2026-07-23

Added the **Define → Plan → Document** layer — five opt-in general skills adapted from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (MIT), filling the repo's forward-planning gap (it was strong on execution + reasoning but had no spec/plan/discovery/docs step). **`/interview`** de-fuzzes an underspecified ask one question at a time to ~95% confidence; **`/spec`** writes a PRD (objective, scope, boundaries, acceptance); **`/plan`** breaks it into ordered verifiable tasks + deps and offers the existing `plan-roaster`; **`/adr`** records one decision (the *why*); **`/docs`** produces dual-audience docs (engineer + stakeholder) run through `/humanizer`. `/spec` `/plan` `/adr` write a delimited **PLANNING** block into `docs/context.md` that `/fe-context` now preserves verbatim — so downstream skills execute with intent, not guesses. Overlap avoided: `idea-refine` maps to existing `/ideate`, so it was not duplicated. Also added **`/define`** — a checkpoint-gated orchestrator chaining `/interview → /spec → /plan` (pausing for approval between phases, offering `/ideate` + `plan-roaster`) so an underspecified ask becomes a reviewed spec + task plan in one invoke; and wired the post-build pair as an **opt-in tail of `/parallel-ship`** (offers `/adr` + `/docs` once the verdict is READY TO MERGE). Ordering enforces dependencies: spec precedes plan, adr/docs are post-build. Opt-in only — `/parallel-build` unchanged. Routing wired in `hooks/craftkit-routing.js` (drift guard) + orchestrator table, tiebreaker, and discovery tree in `using-agent-skills.md`.

## v1.13.0 — 2026-07-21

**Token diet for long/subagent-heavy sessions** — no behavior change. (1) Slimmed `hooks/craftkit-routing.js` (~2.3KB→~1.2KB, injected on *every* prompt): dropped the prose that duplicated the always-on routing table, kept the terse gate + the full skill roster (still required by the drift guard) + a pointer to `rules/using-agent-skills.md`. (2) Removed the **Skill authoring rules** detail from the synced always-on `using-agent-skills.md` — relocated to this repo's own `CLAUDE.md` ("Critical authoring rules"), which loads only when editing craftkit source, i.e. exactly when needed. Trims ~2KB from every global session baseline. (3) Compressed the **Model routing** escalation/fusion-panel *process* prose in place (kept triggers + tier table always-on — escalation is global runtime behavior with no reliable on-demand home). Net: lighter per-prompt injection + lighter per-session baseline, no routing/escalation semantics changed.

## v1.12.0 — 2026-07-20

Added **`/think`** skill — curated systems/strategy reasoning router from [tjboudreaux/cc-thinking-skills](https://github.com/tjboudreaux/cc-thinking-skills) (MIT). Six gap-filling frameworks (cynefin, systems, feedback loops, theory-of-constraints, leverage points, second-order) for architecture and complex-system decisions. Deliberately **not** the full 39-skill set — the ~12 overlapping models (first-principles, inversion, red-team, via-negativa, five-whys, …) route to existing `/ideate`, `ponytail`, `adversarial`, `/debug` instead of duplicating them. One routing entry, not seven. Also added a **routing drift guard** to `sync.sh`: every skill in `skills/` must be named in `hooks/craftkit-routing.js` or the sync fails loud — closes the silent-drift seam where a new skill's routing wiring is forgotten (curated orchestrator/native tables stay hand-authored).

## v1.11.0 — 2026-07-20

Added **`/ideate`** skill — parallel divergent ideation adapted from [UditAkhourii/adhd](https://github.com/UditAkhourii/adhd) (MIT). Spawns 5 isolated generators under distinct cognitive frames (first-principles, adversary, steal-from-adjacent, radical-simplicity, …), then a critic scores (`novelty·0.35 + viability·0.40 + fit·0.25`), clusters, flags traps, and deepens the top 3. Gated behind a 3-check pre-flight (open scope · no single right answer · high stakes) — ~10 agent calls, 5–10× a direct answer. Distinct from the fusion panel (generates options vs verifies one decision). Offered as opt-in escalation from `/debug` (fuzzy debugging) and `/parallel-build` (open architecture). Full spawn only on Claude Code + Gemini CLI; degraded/manual on Cursor/Copilot/Codex/Crush.

## v1.10.0 — 2026-07-16

Added experimental **`/team-build`** orchestrator on Claude Code [agent teams](https://code.claude.com/docs/en/agent-teams): the session acts as team lead (escalated model) that scaffolds, writes a dependency-ordered task list, and spawns four everyday-model teammates (impl-a, impl-b, reviewer, tester) that claim tasks and message each other directly. One-file-one-owner law prevents teammate write conflicts; shared wiring files are single-owner tasks. Platform-routed (EVPMR / Android MVP / iOS MVVM-C); FE reviewer reuses the `fe-review` agent definition, native reviewers run the review skills. Explicit invocation only — never auto-routed; requires `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`.

## v1.9.0 — 2026-07-14

Added sanitized, architecture-agnostic **native mobile skill sets** for Android (MVP + Core framework, Dagger, Gradle DFMs) and iOS (MVVM-C, Bazel/CocoaPods, Quick+Nimble) — each with `patterns`/`scaffold`/`review`/`a11y`/`performance`/`test`/`context` (14 skills). iOS skills that were a gitignored local-only overlay (v1.8.0) are now generalized and shipped publicly. Shared orchestrators (`build`/`review`/`ship`/`fix`/`pr-message`) gained a **Step 0 platform-routing** block that detects RN/web vs Android vs iOS and dispatches to the matching skills. Routing hook + discovery tree updated. For concrete internal module names, drop a project-scoped override at `<repo>/.claude/skills/<name>/`.

## v1.8.2 — 2026-06-25

Fixed a multi-minute stall in parallel workflows. The spawn → synthesize gap left no wait guidance, so the main thread improvised a `grep`/`while` busy-wait on `tasks/*.output` that kept spinning ~12 min after the agents had already come to rest (<2 min). Added a **Do not wait by polling** directive after the spawn paragraph in `parallel-review`, `parallel-ship`, `parallel-build`: the harness auto-wakes the main thread on agent completion — go straight to synthesis, never poll task files.

## v1.8.1 — 2026-06-25

Fixed silent coverage loss in parallel workflows. `fe-a11y` agent was the only one on `model: haiku`; a haiku key 401 killed it and the run reported 4-of-5 agents as if the a11y axis were clean. Aligned `fe-a11y` to `sonnet` and added **Step 5 — Handle agent failures** to the classifier (`using-agent-skills`): a dead agent is now surfaced as a skipped coverage gap and gates the verdict to `INCOMPLETE` instead of `READY TO MERGE`/`DONE`.

## v1.8.0 — 2026-06-25

Removed the iOS skill set from the public package — moved to a local-only overlay (gitignored, kept on disk so local sync still installs it, like `caveman*/` and `cavecrew/`). The skills hardcoded a private codebase's module layout and so don't generalize.

## v1.7.0 — 2026-06-24

Added an on-demand iOS skill set (MVVM-C). _Superseded by v1.8.0 — moved to a local-only overlay; see above._

## v1.6.2 — 2026-06-22

`/pr-message` runs the generated message through the [humanizer](https://github.com/blader/humanizer) skill when installed (`~/.claude/skills/humanizer`) to strip AI-writing tells — optional, preserves markdown structure, no-op on tools without `/humanizer`.

## v1.6.1 — 2026-06-22

`/pr-message` now emits a PR title (`#` heading) alongside the body — concise imperative, matches the branch's conventional-commit prefix when present.

## v1.6.0 — 2026-06-22

Bundled [Jumbo](https://github.com/jumbocontext/jumbo.cli) — per-project memory/context CLI installed globally via `ensure_tools` (npm), alongside RTK. Per-project `.jumbo/` init stays a manual `jumbo` run inside each repo by design. Added to Tooling table.

## v1.5.0 — 2026-06-19

Adopted fusion-fable independence-then-synthesis pattern. Model routing gains fusion panel tier (2× opus → opus judge) with Track A/B classification. Parallel command synthesis upgraded: [CONSENSUS]/[UNIQUE] confidence markers, explicit contradiction surfacing, adversarial findings reframed as blind spots.

## v1.4.0 — 2026-06-19

New `agents/` folder with 7 cold sub-agent definitions (`code-quality`, `fe-review`, `fe-a11y`, `fe-patterns`, `fe-performance`, `adversarial`, `plan-roaster`). Auto-synced to `~/.claude/agents/` on `git pull`. Parallel commands (`parallel-review`, `parallel-ship`, `parallel-build`) updated to spawn agents by name — inline prompt duplication removed (~120 lines).

## v1.3.4 — 2026-06-19

Replaced all ASCII flow diagrams with Mermaid — parallel-review, parallel-ship, parallel-build, classifier examples (A–D), and context flow. Fail/blocked paths added to ship and build diagrams.

## v1.3.3 — 2026-06-19

Added Codex CLI adapter (`~/.codex/AGENTS.md` managed block) and Crush adapter (`~/.config/crush/CRUSH.md` rules + `~/.config/crush/skills/` per-command files). Both wired into sync.sh auto-sync on `git pull`.

## v1.3.2 — 2026-06-19

Escalation model updated to `claude-opus-4-8` across all skills and commands. Context freshness check added to standard load procedure — detects branch/commit mismatch and auto-regenerates `docs/context.md`. Downgraded `fe-a11y`, `fe-scaffold` to cheapest model. Token optimizations: `fe-test` drops redundant context section + git log step.

## v1.3.1 — 2026-06-18

Skill routing upgraded to mandatory gate: classify before every response, announce match or "No skill matched.", added as failure mode #11. Hook injects skill-first reminder every turn for per-turn reinforcement

## v1.3.0 — 2026-06-15

Adopted ponytail: decision ladder in `karpathy-guidelines`, `ponytail:` comment convention, 3 new skills (`ponytail-review`, `ponytail-audit`, `ponytail-debt`), intent-first routing rule

## v1.2.0 — 2026-06-14

Dynamic parallel workflows made default for `/build`, `/review`, `/ship`. README restructured with workflow diagrams, TOC, and token savings examples

## v1.1.0 — 2026-06-13

Added `/parallel-review`, `/parallel-build`, `/parallel-ship` with classifier-based agent selection. Audited and cleaned all skills

## v1.0.3 — 2026-06-10

Added `/pr-message` skill. Enforced `no-unused-vars` in `fe-rules`. Added `tsc --noEmit` verification after any TS change

## v1.0.2 — 2026-06-08

Skill invocation announcements. Fluent tracker mock. Natural language triggers for `/fe-test`. Per-project Copilot agents auto-sync on `git pull`

## v1.0.1 — 2026-06-05

Bash 3.2 support (macOS default). Natural language routing for `/fe-test`. `init-copilot-agents.sh` for per-project `@` agents

## v1.0.0 — 2026-06-01

Three-tier namespace (`rules/`, `skills/`, `commands/`). `code-quality` skill. Inline model escalation. `fe-a11y` skill. Caveman embedded as rule. Skill auto-cleanup on `git pull`
