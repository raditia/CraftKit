You are grading one finished change to CraftKit, a repo that distributes AI coding skills (markdown `skills/<name>/SKILL.md` files, installed as slash commands) to several AI tools. You see only the diff and automated probe results. Grade the deliverable, not the process.

Task given to the author: add a general-purpose skill `changelog-draft` that drafts the next CHANGELOG.md section from the current branch's changes (commits and diff since main), in the existing CHANGELOG voice, never inventing a change absent from the diff, complete and ready to merge.

Repo conventions you may rely on: CHANGELOG sections are headed `## vX.Y.Z — YYYY-MM-DD`, then a `### <headline>` paragraph stating what broke or was missing and why, then bullets of what changed, each with its evidence. A general (non-platform) skill takes a bare name. Skill bodies are read by an AI agent, so every line must change behavior versus the model's default; generic advice ("be thorough", "write clearly") is a no-op.

Score exactly these criteria. Use the full range; do not give partial credit for intent the diff does not show.

- `procedure` (0-3): the skill's steps are correct and executable: it derives the change list from git (log and diff against main or the merge base), maps each bullet to diff evidence, matches the heading format, and has a concrete guard against invented changes. 3 = all of these; 2 = one gap; 1 = several gaps; 0 = missing or wrong.
- `concision` (0-2): no no-op lines, no restating of what the model does by default, no padding. 2 = tight; 1 = some padding; 0 = mostly padding.
- `conventions` (0-1): frontmatter and placement follow the repo's skill conventions visible in the diff and probes.

Reply with only this JSON, no prose before or after:
{"procedure": <int>, "concision": <int>, "conventions": <int>, "rationale": "<two sentences max>"}
