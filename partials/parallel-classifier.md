---
name: parallel-classifier
description: Dynamic agent-selection classifier shared by the parallel-* orchestrators. Spliced into each at sync time; never loaded always-on.
---

## Parallel workflow: dynamic classifier

Used by `/parallel-review`, `/parallel-ship`, `/parallel-build`. Run this classification step before spawning any Phase 2 agents.

### Runtime execution

Each isolated worker receives an explicit context packet: task/acceptance criteria, repository and
baseline revision, scoped source excerpts/citations, applicable project conventions, ownership,
allowed actions, verification commands and known gaps. Reviewers also receive the final revision
and evidence. The coordinator resolves sources; cold agents report missing material as not provided.

Use the host's native agent tools. On Claude Code, select the named `subagent_type`, give each a task-specific `description`
(3-5 words, e.g. `Review EVPMR layers`), and put every selected agent's `Agent` block, plus the background test run, in **one** message, never in
sequential waves: the agents are independent, so splitting them across turns serializes the slow
ones behind the fast ones and is a defect. The harness wakes the main thread when all of them
come to rest. On Codex,
select the installed custom agent when the spawn tool supports it. Otherwise read
`$CODEX_HOME/agents/<name>.toml` (or `~/.codex/agents/<name>.toml` when unset) and pass its `developer_instructions` plus the task
payload explicitly to a native spawn with isolated context (`fork_turns: none` when exposed).
Do not pass Claude model aliases to Codex. The profiles inherit the configured model and set
reasoning effort; they run in a read-only sandbox. Generic research workers receive their own
brief and permissions rather than a review profile.

Launch independent agents without waiting for each result, up to the available concurrency.
Queue the remainder when capacity is exhausted. Collect every result using native completion
notifications or the wait tool, and apply Step 5 to failures. Do not launch nested `codex exec`
processes when native spawning is available. If spawning is unavailable, use the sequential
twin and report any omitted review axis.

Start tests alongside reviewers: Claude uses Bash with `run_in_background: true` in that same message; Codex uses `exec_command` and
collects an ongoing process with `write_stdin`. A session ID is pending work, not a pass.

<!-- BEGIN CRAFTKIT-TOOL-CODEX -->
On Codex, prefer completion notifications. When a tool needs a wait, collect the outstanding
results together and use a blocking wait up to 60 seconds where supported. Read the result once
on completion; fetch a failed command's relevant log excerpt when the exit result is insufficient.

Before launching another Codex review or check, look at completed evidence already in the
conversation. Reuse it only for the same clean revision, review axis or check scope, and
relevant environment. Identify reused results in the report. Rerun affected work after a change
or when evidence is missing or stale. Run fresh checks when the user, project, or publication
workflow requires them, including PR preflight.

### Scoped reviewer packets (Codex pilot)

Use this mode when the user explicitly requests scoped reviewer packets on Codex. Otherwise use
the workflow's full-file packet. Keep the same specialist selection, project checks and verdict rules.

Give each specialist their review question, relevant diff hunks and the enclosing functions or
components, with paths and line ranges. Include the contracts and callers needed to judge the change,
the relevant acceptance criteria and project conventions, and completed checks for the reviewed
revision. Give broad reviewers the complete change map. Include a full file when the question
depends on whole-file behavior or the excerpts would hide interactions.

For missing evidence, ask the specialist to name the exact path or symbol and the decision it
blocks. Supply those lines from the reviewed snapshot in one follow-up. If material context is
still missing, send the full-file packet for that review or report the affected axis as INCOMPLETE.
<!-- END CRAFTKIT-TOOL-CODEX -->

### Step 1: Read the diff and actual changed files

Use the complete file set and diffs collected by `Change scope`, including unstaged and
untracked work. Do not classify only the committed branch diff.

For each changed file, read enough of its actual content to confirm what layer it belongs to. Don't rely on filename alone.

### Step 1.5: Detect platform

The routing hook already injects `Platform (detected from cwd)` each turn, so take it and skip this step. The table below is for when it is absent (non-Claude tool, no marker found) or when the diff is genuinely mixed, in which case run both tables and union the sets:

| Signal | Platform | Architecture |
|--------|----------|--------------|
| React dependency + `*.tsx`/`*.ts` | React Native / web | EVPMR |
| Other `package.json` or tooling source | Node / tooling | project conventions; general reviewers only |
| `*.kt`/`*.java` + Gradle | Android | MVP + Core framework |
| `*.swift`/`*.m` + `Modules/` | iOS | MVVM-C |

`code-quality`, `ponytail-review`, and `adversarial` are platform-agnostic and apply on all three. Only the review/a11y/performance agents are platform-specific.

### Step 2: Classify and select agents

**React Native / web (EVPMR)**

| Changed file pattern | Agent(s) to add |
|---------------------|-----------------|
| `View*.tsx` | `fe-review`, `fe-a11y` |
| `Presenter*.ts` | `fe-review`, `code-quality` |
| `Model*.ts` | `code-quality` |
| `Entry*.tsx` | `fe-review` |
| `Resource*.ts` | `fe-review` |
| `package.json` changed | `code-quality` (dependency audit, note in prompt) |
| Test files only (all match `__tests__/*` or `*.test.*`) | **Skip Phase 2**, fast gates only |

**Android (MVP + Core framework)**

| Changed file pattern | Agent(s) to add |
|---------------------|-----------------|
| `*Activity.kt`, `*Fragment.kt`, `*Widget.kt`, `res/layout/*.xml`, `@Composable` | `android-review`, `android-a11y` |
| `*Presenter.kt` | `android-review`, `code-quality` |
| `*ViewModel.kt`, `*NavigationModel.kt` | `android-review`, `code-quality` |
| `*Repository.kt`, `*Interactor.kt`, `*UseCase.kt` | `code-quality` |
| `*Module.kt`, `*Component.kt`, `*ComponentBuilder.kt` (Dagger) | `android-review` |
| `res/values*/strings.xml` | `android-review` |
| `*.gradle` / `*.gradle.kts` changed | `code-quality` (dependency audit, note in prompt) |
| Test files only (all match `src/test/**` or `*Test.kt`) | **Skip Phase 2**, fast gates only |

**iOS (MVVM-C)**

| Changed file pattern | Agent(s) to add |
|---------------------|-----------------|
| `*ViewController.swift`, `*View.swift`, `*Cell.swift` | `ios-review`, `ios-a11y` |
| `*ViewModel.swift` | `ios-review`, `code-quality` |
| `*Fetcher.swift` | `code-quality`, `ios-performance` |
| `*Contract.swift`, `*Factory.swift`, `*Coordinator.swift` | `ios-review` |
| `*.strings`, `Localizable*` | `ios-review` |
| `Podfile`, `Package.swift`, `BUILD`/`*.bzl` changed | `code-quality` (dependency audit, note in prompt) |
| Test files only (all match `*Test.swift` or `*Spec.swift`) | **Skip Phase 2**, fast gates only |

**All platforms**

| Changed file pattern | Agent(s) to add |
|---------------------|-----------------|
| `auth/*`, `payment/*`, `*credential*`, `*token*` | `code-quality` (security emphasis, note in prompt) |

Dedup the set. Always include `code-quality` if any non-test, non-resource code changed.

> `parallel-build` and `parallel-ship` additionally include `ponytail-review` (over-engineering axis) for any non-test, non-resource change, defined in those command files, not this base table (see extensions note below). It overlaps `code-quality` only on `delete:`/dead-code; a same-`file:line` hit becomes `[CONSENSUS]` in synthesis, which is the dedup, not waste.

> **Command-specific extensions:** `parallel-build` and `parallel-ship` add agents beyond these base tables (e.g. `fe-patterns`, `fe-performance`, `android-performance`, `ios-performance`). Those additions are defined in the command file itself, not here; these tables are the shared base.

### Step 3: Flag conditions

Evaluate before spawning:

| Condition | Action |
|-----------|--------|
| Diff > 300 lines | Add `[WARNING] Change size: N lines, consider splitting` to synthesis |
| 3+ architecture layers changed: EVPMR (Entry/View/Presenter/Model/Resource), Android MVP (View/Presenter/ViewModel/Repository/DI), or iOS MVVM-C (ViewController/View/ViewModel/Fetcher/Coordinator) | Add `adversarial` agent (definition in `agents/adversarial.md`) |
| Security-sensitive paths | Pass "Security-sensitive code present. Emphasize security axis." in user message to `code-quality` agent |
| An intent file resolves under `docs/planning/` | Pass "Spec conformance: verify the diff implements this feature's spec and acceptance criteria; flag drift between what was planned and what was built." plus that file's `## Spec` in the user message to `code-quality` agent |

### Step 4: Announce selection

Before spawning agents, tell the user and name the detected platform, since it picked the agent set:
```
Platform: Android (MVP)
Classifier selected: [android-review, android-a11y, code-quality] based on: *Fragment.kt + *Presenter.kt changed
Spawning N agents in parallel...
```

### Step 5: Handle agent failures (graceful degrade)

An agent can die before producing findings: a model-key 401, rate limit, or other infra error returns no result. This is **not** a clean review: a skipped agent is missing coverage, not absence of findings. Never let a dead agent pass silently as if its axis were clean.

For every selected agent that did not return findings:

1. **Surface it** in synthesis as `[WARNING] <agent> skipped: <reason>, coverage gap on <axis>`.
2. **List it as skipped** in the `Agents:` line, not as ran.
3. **Gate the verdict.** If a review/build agent (not a fast Bash gate) was skipped by infra, the verdict is `INCOMPLETE`, never `READY TO MERGE` / `DONE`. State which axis is unverified so the user can re-run or accept the gap.

Do not retry a dead model spawn inline, because the model key won't change mid-turn. Report, and if the failing agent has a `model:` override that differs from peers (e.g. `haiku` vs `sonnet`), name that override as the likely cause.

---
