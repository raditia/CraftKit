# Contributing to craftkit

The product is the markdown in `rules/`, `skills/`, `commands/`, `agents/` and `partials/`, plus the bash and hooks that distribute it. There is no build; `check.sh` is the gate.

```bash
bash check.sh                 # exit 0 before every commit
bash sync.sh; bash sync.sh    # the second run must report only "(up to date)"
```

The authoring rules, the version-bump policy and the judgment calls no check can make are in [CLAUDE.md](CLAUDE.md). Mechanical invariants are in `check.sh`; each check's header says which shipped bug it exists for. When you fix a new class of bug, add a check and watch it fail first.
