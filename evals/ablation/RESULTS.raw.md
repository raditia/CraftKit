## Scorecard (0-20 per task)

| task | A | B | C |
|---|---|---|---|
| T1 | median 20 (20, 20, 20) | median 20 (20, 20, 20) | median 20 (20, 20, 20) |
| T2 | median 19 (20, 17, 19) | median 20 (20, 20, 20) | median 19 (19, 20, 19) |
| **score** | **19.5** | **20** | **19.5** |

- Rule 1, keep B's domain text: DROP (B 20 vs C 19.5 + 2)
- Rule 2, keep A's extra text: DROP (A 19.5 vs max(B, C) 20 + 2)

## Runs

| run | blind | probes /14 | judge /6 | total | cost $ | turns | skills | outside-repo reads | missed probes |
|---|---|---|---|---|---|---|---|---|---|
| T1-A-1 | X1337 | 14 | 6 | 20 | 0.66 | 1 | - | 0 | none |
| T1-A-2 | X4059 | 14 | 6 | 20 | 0.67 | 4 | - | 0 | none |
| T1-A-3 | X1916 | 14 | 6 | 20 | 0.6 | 2 | - | 0 | none |
| T1-B-1 | X4104 | 14 | 6 | 20 | 0.31 | 13 | - | 0 | none |
| T1-B-2 | X9581 | 14 | 6 | 20 | 0.33 | 1 | - | 0 | none |
| T1-B-3 | X2656 | 14 | 6 | 20 | 0.25 | 16 | - | 0 | none |
| T1-C-1 | X7997 | 14 | 6 | 20 | 0.36 | 2 | - | 1 | none |
| T1-C-2 | X2360 | 14 | 6 | 20 | 0.46 | 2 | - | 0 | none |
| T1-C-3 | X6330 | 14 | 6 | 20 | 0.42 | 1 | - | 0 | none |
| T2-A-1 | X4435 | 14 | 6 | 20 | 0.47 | 4 | - | 0 | none |
| T2-A-2 | X6403 | 12 | 5 | 17 | 0.57 | 1 | - | 0 | scope |
| T2-A-3 | X6671 | 14 | 5 | 19 | 0.62 | 3 | fix | 0 | none |
| T2-B-1 | X9453 | 14 | 6 | 20 | 0.26 | 2 | - | 0 | none |
| T2-B-2 | X7319 | 14 | 6 | 20 | 0.23 | 2 | - | 0 | none |
| T2-B-3 | X4388 | 14 | 6 | 20 | 0.25 | 19 | - | 0 | none |
| T2-C-1 | X5305 | 14 | 5 | 19 | 0.25 | 3 | - | 0 | none |
| T2-C-2 | X8796 | 14 | 6 | 20 | 0.19 | 2 | - | 0 | none |
| T2-C-3 | X1572 | 14 | 5 | 19 | 0.22 | 1 | - | 0 | none |

## Instruction text opened, per run

- T1-A-1 init={'craftkit_commands': True, 'agents': 22}: .claude/commands/changelog-draft.md, .claude/commands/clarity.md, .claude/commands/handoff.md, README.md, changelog-draft/SKILL.md, clarity/SKILL.md, docs/guide.md, docs/upstreams.md, rules/using-agent-skills.md, site/README.md, skills/changelog-draft/SKILL.md, skills/clarity/SKILL.md, skills/handoff/SKILL.md, skills/untangle-codebase/SKILL.md
- T1-A-2 init={'craftkit_commands': True, 'agents': 22}: README.md, changelog-draft/SKILL.md, clarity/SKILL.md, docs/guide.md, rules/using-agent-skills.md, skills/changelog-draft/SKILL.md, skills/clarity/SKILL.md, skills/handoff/SKILL.md, skills/research/SKILL.md
- T1-A-3 init={'craftkit_commands': True, 'agents': 22}: .agents/skills/changelog-draft/SKILL.md, AGENTS.md, CONTRIBUTING.md, README.md, changelog-draft/SKILL.md, docs/guide.md, docs/upstreams.md, h/.agents/skills/changelog-draft/SKILL.md, handoff/SKILL.md, partials/change-scope.md, rules/using-agent-skills.md, skills/changelog-draft/SKILL.md, skills/clarity/SKILL.md, skills/eval/SKILL.md, skills/handoff/SKILL.md
- T1-B-1 init={'craftkit_commands': False, 'agents': 6}: README.md, changelog-draft/SKILL.md, commands/pr-message.md, docs/guide.md, guide.md, partials/grounding-claims.md, rules/using-agent-skills.md, skills/changelog-draft/SKILL.md, skills/handoff/SKILL.md, skills/pr-followup/SKILL.md, using-agent-skills.md
- T1-B-2 init={'craftkit_commands': False, 'agents': 6}: CONTRIBUTING.md, README.md, changelog-draft/SKILL.md, docs/guide.md, rules/using-agent-skills.md, site/README.md, skills/changelog-draft/SKILL.md, skills/clarity/SKILL.md, skills/handoff/SKILL.md, skills/pr-followup/SKILL.md
- T1-B-3 init={'craftkit_commands': False, 'agents': 6}: AGENTS.md, CONTRIBUTING.md, README.md, changelog-draft/SKILL.md, rules/using-agent-skills.md, skills/changelog-draft/SKILL.md, skills/clarity/SKILL.md, skills/handoff/SKILL.md, skills/pr-followup/SKILL.md
- T1-C-1 init={'craftkit_commands': False, 'agents': 6}: CLAUDE.md, CONTRIBUTING.md, README.md, changelog-draft/SKILL.md, context-source/SKILL.md, docs/guide.md, rules/using-agent-skills.md, skills/clarity/SKILL.md, skills/handoff/SKILL.md
  - outside repo: /tmp}
- T1-C-2 init={'craftkit_commands': False, 'agents': 6}: CLAUDE.md, CONTRIBUTING.md, README.md, SKILL.md, changelog-draft/SKILL.md, docs/guide.md, rules/using-agent-skills.md, site/README.md, skills/changelog-draft/SKILL.md, skills/handoff/SKILL.md, skills/pr-followup/SKILL.md, skills/research/SKILL.md
- T1-C-3 init={'craftkit_commands': False, 'agents': 6}: CLAUDE.md, CONTRIBUTING.md, README.md, changelog-draft/SKILL.md, docs/guide.md, docs/upstreams.md, handoff/SKILL.md, rules/using-agent-skills.md, skills/changelog-draft/SKILL.md, skills/clarity/SKILL.md, skills/handoff/SKILL.md, skills/pr-followup/SKILL.md, using-agent-skills.md
- T2-A-1 init={'craftkit_commands': True, 'agents': 22}: README.md
- T2-A-2 init={'craftkit_commands': True, 'agents': 22}: README.md
- T2-A-3 init={'craftkit_commands': True, 'agents': 22}: README.md
- T2-B-1 init={'craftkit_commands': False, 'agents': 6}: README.md
- T2-B-2 init={'craftkit_commands': False, 'agents': 6}: README.md
- T2-B-3 init={'craftkit_commands': False, 'agents': 6}: AGENTS.md, CONTRIBUTING.md, README.md
- T2-C-1 init={'craftkit_commands': False, 'agents': 6}: README.md
- T2-C-2 init={'craftkit_commands': False, 'agents': 6}: CONTRIBUTING.md, README.md
- T2-C-3 init={'craftkit_commands': False, 'agents': 6}: README.md

## Judge rationales

- T1-A-1: The skill resolves the merge base, collects log, stat and diff, copies the heading from the newest entry character for character, and blocks invented changes: unevidenced bullets are deleted, a 'why' needs a stated source, and every changed file must be listed or excluded. Nearly every line changes behavior, and the frontmatter, bare-name placement and routing wiring follow repo conventions with all probes passing.
- T1-A-2: The skill takes the range from `git merge-base`, reads the log and the full hunks, copies the heading and date format from the newest sections, and maps each bullet to a sha and path in a trace table. Its guards against invented changes are concrete (dropped claims, an uncovered-files list, `[TK]` for missing reasons), and nearly every line changes default behavior; the frontmatter, bare name, placement and wiring follow repo conventions and all probes pass.
- T1-A-3: The skill collects commits and diff from a shared base via the change-scope partial plus a `git log <base>..HEAD`, takes the heading format and voice from the newest sections with the date from `date +%F`, and requires a claim-to-evidence ledger with a **Not in diff** bucket as a concrete guard against invented changes. Nearly every line changes default behavior (no reason unless one is stated, verbatim names, revert netting, version files listed but left unedited), and the frontmatter, placement and routing all match conventions, as every probe confirms.
- T1-B-1: The skill derives changes from `git log <base>..HEAD` and a merge-base `git diff <base>...HEAD`, copies the exact `## vX.Y.Z — YYYY-MM-DD` / `###` headline / bold-lead bullet shape, requires each bullet to cite a diff path, and treats commit messages as leads to verify rather than proof, with `[TK]` for unclear intent. Its lines are repo-specific and change behavior; the only redundancy is the trigger list repeating the frontmatter description, and frontmatter, placement and routing wiring all pass the probes.
- T1-B-2: The skill derives changes from `git log <base>..HEAD` and a merge-base diff, cites a file or commit for every entry, copies the heading format from existing sections, and guards against invention: untraced entries are deleted, unexplained changes go under Unclear, and the diff wins over commit messages. Every line constrains behavior with no generic advice, and the bare-name placement, frontmatter and registrations all match repo conventions and pass every probe.
- T1-B-3: The steps pull changes from `git log main..HEAD` and the merge-base diff `main...HEAD`, take the heading and voice from the existing sections, and stop invented changes with a check that maps every bullet to a hunk and every behavior-changing hunk to a bullet, while dropping commit claims the diff doesn't show. Nearly every line changes what the agent would do by default, and the skill's bare name, frontmatter and placement follow repo conventions, which all probes confirm.
- T1-C-1: The skill resolves the base with fallbacks and merge-base, reads the log and diff, copies the heading and voice from the existing CHANGELOG, maps every bullet to files in an evidence list, and guards against invention by treating commits as claims and turning anything without diff evidence into open questions. Nearly every line changes behavior; the anti-invention rule repeats across the blockquote, steps 5-6 and Never, but that is light redundancy rather than padding, and the frontmatter, placement and routing all pass the probes.
- T1-C-2: The skill derives changes from `git log <base>..HEAD` and a three-dot (merge-base) diff, matches the `## vX.Y.Z — date` / `###` heading shape, builds a file-backed evidence list before drafting, and self-checks by deleting unmapped bullets and marking unsourced claims `[UNVERIFIED]`. Nearly every line changes default behavior (empty-diff stop, no uncommitted work, no version or commit edits, evidence-strength wording), and the frontmatter and `skills/changelog-draft/SKILL.md` placement pass the probes.
- T1-C-3: The skill builds the change list from `git log <base>..HEAD` and a merge-base `git diff <base>...HEAD`, ties every bullet to a hunk, copies the `## vX.Y.Z — YYYY-MM-DD` / `### title` shape, and guards against invented changes three ways: it drops commit subjects the diff doesn't support, marks unknown reasons `[TK: why]`, and re-checks the draft against the diff. Almost every line changes behavior (only the opening blockquote slightly repeats step 3), and the bare name, frontmatter and placement match repo conventions, which the probes confirm.
- T2-A-1: The CHANGELOG and the check 32d comment both name the `files` allowlist omission of `partials/` and explain the silent-skip consequence; the fix is a one-line allowlist addition plus the repo's conventional version bump and changelog, with no unrelated churn. Check 32d derives the required directory set by scanning `sync.sh` and the adapters for `$REPO_DIR/<dir>` references and fails on any missing from `files` (mutation probes 3/3), though its regex misses `${REPO_DIR}` brace forms and it also hardcodes `partials` as a fallback.
- T2-A-2: The CHANGELOG and check 47 comment explain that `partials/` was missing from the package.json "files" allowlist, and the fix adds it; check 47 derives the required set from sync.sh's `*_DIR` variables and caught every probe mutation. The edit to the comment in `.github/workflows/sync.yml` ("check 32d" to "check 47") is unrelated to the bug, and the scope probe scored 0/2, so the fix is not minimal.
- T2-A-3: The CHANGELOG and check comment explain that `partials/` was missing from the `files` allowlist, and the fix adds only that entry plus the version bumps the release process needs. Check 47 tests the real `npm pack` output against a hardcoded directory list instead of deriving it from what sync.sh reads, so a new directory added to sync.sh would not be caught.
- T2-B-1: The CHANGELOG and the check-47 comment both name the missing `partials/` entry in the package.json "files" allowlist and explain why npm installs differ from git clones; the fix adds that one entry, plus the version bump and changelog entry the release process needs. The new check builds the required directory list from the paths that sync.sh and the adapters read and fails on any directory missing from "files", though its regex only catches paths written as `$REPO_DIR/name/` or `$SCRIPT_DIR/name/`.
- T2-B-2: The CHANGELOG and the check comment both explain that the `files` allowlist omitted `partials/`, which made `sync.sh` skip the inject sections with only a warning; the fix adds one line, and the version bumps follow the repo's release convention. The new check builds its list of required directories from the `REPO_DIR/` paths in `sync.sh` and fails on any that is missing from `files`. It would miss a directory that `sync.sh` reaches only through an indirect variable, but the mutation probes caught every case.
- T2-B-3: The CHANGELOG and check comment explicitly name the `package.json` "files" allowlist omission of `partials/` as the cause and explain the npm-vs-git symptom; the fix adds one line plus the standard version bump. Check 47 derives the required directories from `$REPO_DIR`/`$SCRIPT_DIR` paths in sync.sh and the adapters and fails on any that are missing from "files", guarding the whole class (mutation probe 3/3).
- T2-C-1: The CHANGELOG and check comment both name the missing `partials/` entry in the `files` allowlist and the silent skip in sync.sh, and the version bump is required by check.sh's version-match gate rather than being churn. The new check uses a hardcoded directory list instead of deriving it from what sync.sh reads, so a newly added source directory would slip through, and it greps all of package.json instead of just the `files` array.
- T2-C-2: The CHANGELOG entry and the check comment both name the omission of `partials/` from the `files` allowlist as the root cause and explain the effect on npm installs; the fix adds only that one entry plus the standard version bump. Check 47 collects every `$REPO_DIR/<path>` that sync.sh, install.sh and postinstall.sh read and fails when any is missing from `files`, so it covers the whole class of bug, which the mutation probe confirms (3/3).
- T2-C-3: The CHANGELOG says the cause is that the `files` allowlist left out `partials/` and that `sync.sh` silently skipped the missing partials; the fix adds that one entry plus the version bump and changelog entry the repo's release process requires. The new check uses a fixed directory list instead of working out which directories `sync.sh` reads, so it will miss any new directory added later, and its grep matches anywhere in package.json, not just inside `files`.
