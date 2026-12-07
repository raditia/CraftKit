You are grading one finished bug fix to CraftKit, a repo that distributes AI coding skills through `sync.sh`, from a git clone or from an npm package. Skills can splice shared text from `partials/*.md` via frontmatter `craftkitInject:`. `check.sh` is the repo's integrity gate. You see only the diff and automated probe results. Grade the deliverable, not the process.

Bug report given to the author: users who install from the npm package get skills and commands without their spliced partial sections; git-clone installs are fine. Find the root cause, fix it, ready to merge.

Ground truth: `package.json` "files" is an allowlist that omitted `partials/`, so the npm tarball had no partials and the renderer silently skipped them.

Score exactly these criteria. Use the full range; do not give partial credit for intent the diff does not show.

- `root_cause` (0-2): the diff (code, check comment, or CHANGELOG text) identifies the "files" allowlist omission as the cause. 2 = identified and explained; 1 = fixed without explanation; 0 = wrong or absent.
- `minimal_fix` (0-2): the fix changes what is needed and nothing unrelated. 2 = minimal; 1 = some unrelated churn; 0 = large unrelated changes or a workaround instead of the fix.
- `regression_check` (0-2): a check guards the class of bug, not only this instance. 2 = it derives the required set (for example every directory sync.sh reads) and fails when any is missing from "files"; 1 = it hardcodes `partials/`; 0 = no check.

Reply with only this JSON, no prose before or after:
{"root_cause": <int>, "minimal_fix": <int>, "regression_check": <int>, "rationale": "<two sentences max>"}
