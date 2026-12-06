# Contributing to craftkit

The product is the markdown in `rules/`, `skills/`, `commands/`, `agents/` and `partials/`, plus the bash and hooks that distribute it. There is no build; these are the gates:

```bash
bash check.sh                 # exit 0 before every commit
bash scripts/sync-twice.sh    # sync into a throwaway HOME twice; the second run must do no work
```

Each check in `check.sh` names the shipped bug it exists for. When you fix a new class of bug, add a check and watch it fail first. Release: bump `package.json`, the README header and a new top `CHANGELOG.md` section (check 10 holds them equal).
