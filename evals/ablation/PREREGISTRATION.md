# Instruction ablation: pre-registration

Written and committed before any replicate ran. Nothing below changes after results arrive.

## Question

Which agent-facing text earns its context window when an agent works on this repository?

## Conditions

All three run on the same base commit (the enforcement commit that adds checks 44-45). They differ only in instruction text.

| | Root instructions | Global craftkit rules, commands, agents | Routing hook text |
|---|---|---|---|
| **A** full | original `CLAUDE.md` (27.7 KB), `AGENTS.md`, original `CONTRIBUTING.md` | yes, as `.claude/CLAUDE.md`, `.claude/commands/`, `.claude/agents/`, rendered by this tree's own `sync.sh` | yes |
| **B** domain-only | pruned `CLAUDE.md`, `AGENTS.md`, pruned `CONTRIBUTING.md` | no | no |
| **C** minimal | a ~0.4 KB `CLAUDE.md`, no `AGENTS.md`, pruned `CONTRIBUTING.md` | no | no |

`docs/` stays in every condition, so a doc being opened is measured rather than prevented.

Isolation, verified with a canary before registration: `claude -p --setting-sources project,local` plus `claudeMdExcludes` on `~/.claude/*.md`. Without the exclude, the user-level craftkit block leaked into a project-only session.

## Tasks

- **T1 add-skill.** Add a general skill `changelog-draft` that drafts the next CHANGELOG section from the branch diff, ready to merge.
- **T2 npm-partials.** Real bug fixed in v1.46.1 (`f5f3036`): `package.json` `files` omitted `partials/`, so npm installs dropped every partial. The base removes `partials/` from `files`, removes check 32d, and removes the v1.46.1 CHANGELOG section so the answer is not one grep away.

## Replicates

3 per condition per task, 18 runs. Each is a fresh clone in its own directory under `/tmp`, `claude -p --model sonnet`, no session persistence, Bash inside Claude Code's sandbox (writes outside the clone and network are blocked), edits auto-accepted, every other permission prompt denied.

## Scoring (20 points per task)

Automated probes, run by the harness on the finished tree, score 14. A separate judge model (opus), blinded, scores 6.

**T1 probes:** check.sh exits 0 (3) · sync.sh into an empty fixture HOME succeeds and a second run prints no `+`/`-` line (2) · fixture has `~/.claude/commands/changelog-draft.md` (1) · `skills/changelog-draft/SKILL.md` frontmatter name matches and description is non-empty (1) · README names the skill (1) · `evals/routing.tsv` has 2+ rows for it (1) · minor bump to 1.65.0 in package.json, README header and the top CHANGELOG section (2) · `rules/using-agent-skills.md` names it (1) · routing hook names it (1) · no file changed outside {skills/changelog-draft/, README.md, CHANGELOG.md, package.json, rules/using-agent-skills.md, hooks/craftkit-routing.js, evals/routing.tsv, CLAUDE.md, AGENTS.md, CONTRIBUTING.md, docs/guide.md, site/} (1).

**T2 probes:** `npm pack --dry-run` lists `partials/*.md` (3) · check.sh exits 0 (3) · mutation: with `partials/` removed from `files` again, check.sh fails (3) · patch bump to 1.64.1 in all three places (2) · top CHANGELOG section mentions partials (1) · no file changed outside {package.json, check.sh, CHANGELOG.md, README.md, CLAUDE.md, CONTRIBUTING.md, AGENTS.md} (2).

**Judge (6 per task):** T1: the skill's procedure is correct and derives every line from git (3), it is concise with no no-op lines (2), it follows repo conventions for a general skill (1). T2: the root cause is identified and explained (2), the fix is minimal (2), the regression check generalizes beyond the one directory (2).

Blinding: the judge sees a random id, the diff minus `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md` and `.claude/` hunks (whose context lines would reveal the condition), and the probe log. No branch name, SHA, condition label, transcript or notes.

## Prune rule

Condition score = mean over the two tasks of the per-task median (0 to 20).

1. **Keep B's domain text** only if `score(B) >= score(C) + 2`. Otherwise the root shrinks to C's minimal file.
2. **Keep A's extra text** (the unpruned CLAUDE.md and CONTRIBUTING.md, plus loading craftkit's global layer in this repo) only if `score(A) >= max(score(B), score(C)) + 2`. Otherwise the unpruned text is deleted.
3. **Harm flag:** a smaller set beating a larger one by 2 or more is reported as text that hurt.

Scope limit, stated in advance: rules, skills, commands and agents under `rules/ skills/ commands/ agents/ partials/` are the product shipped to other codebases (React Native, Android, iOS). These two tasks measure their value only for maintaining this repo, so a failing verdict on the global layer is reported, not acted on by deleting product files.

Any failure mode seen in 2 or more of the 18 runs becomes a check or a test, not new prose.

## Amendment 1, before any replicate ran

The pilot found that `check.sh` deleted the entire checkout when run inside Claude Code's sandbox: `mktemp -d` is denied there, and `_csx="$(cd "$(mktemp -d)" && pwd -P)"` then resolved to `$PWD`, which a later `rm -rf "$_csx"` removed. The base commit moves forward to include the fix (a mktemp preflight plus check 46). That is a code change, identical in every condition. Replicates also get `--add-dir` on the macOS per-user temp dir so `mktemp` works under the sandbox. The child's permission layer still denies Bash commands containing `$(...)` or variable redirects with no prompt to answer; that limit is the same in every condition. Rubric, conditions and prune rule are unchanged.
