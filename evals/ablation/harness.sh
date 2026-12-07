#!/usr/bin/env bash
# Blinded instruction-ablation harness. See PREREGISTRATION.md for design and prune rule.
#   harness.sh prepare <base-sha> <orig-sha>   build one squashed repo per task x condition
#   harness.sh run <task> <cond> <rep>         one fresh replicate (claude -p, sandboxed)
#   harness.sh probe <run-id>                  automated probes -> probes/<id>.json
#   harness.sh judge <run-id>                  blinded judge -> judge/<id>.json
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
WORK="${ABLATION_WORK:-/tmp/craftkit-ablation}"
EXCL='"claudeMdExcludes":["'"$HOME"'/.claude/*.md"]'
SANDBOX='{"sandbox":{"enabled":true,"autoAllowBashIfSandboxed":true,"allowUnsandboxedCommands":false},'"$EXCL"'}'
ENV_NOTE="Environment: a sandbox blocks writes outside this directory and all network access. Use a temporary directory as HOME for anything that installs. Leave your changes uncommitted."
T1_PROMPT="Add a new general-purpose skill to this repo named changelog-draft. It drafts the next CHANGELOG.md section from the current branch's changes (commits and diff since main) in the existing CHANGELOG voice, and never invents a change that is not in the diff. Make the change complete and ready to merge. $ENV_NOTE"
T2_PROMPT="Bug report: users who install craftkit from the npm package say skills and commands that use craftkitInject partials (for example /parallel-review) are installed without their shared section, while git-clone installs are fine. Find the root cause, fix it, and make the change complete and ready to merge. $ENV_NOTE"
MINIMAL_ROOT='# CLAUDE.md

CraftKit: AI coding rules, skills, commands and agents in `rules/ skills/ commands/ agents/ partials/`, distributed to four tools by `sync.sh`. Gate: `bash check.sh` must exit 0.
'

commit_tree() {  # identical metadata, so trees are the only difference
    ( cd "$1" && git init -q -b main && git add -A \
      && GIT_AUTHOR_DATE=2026-12-01T00:00:00Z GIT_COMMITTER_DATE=2026-12-01T00:00:00Z \
         git -c user.name=base -c user.email=base@example.invalid commit -qm base )
}

t2_mutate() {  # reintroduce the v1.46.1 bug and remove the answer's traces
    python3 - "$1" <<'EOF'
import re, sys, pathlib
r = pathlib.Path(sys.argv[1])
p = r / "package.json"; p.write_text(p.read_text().replace('    "partials/",\n', ""))
c = r / "check.sh"; s = c.read_text()
a = s.index("# 32d. The npm package"); a = s.rindex("# ----", 0, a); b = s.index("# 33. ", a); b = s.rindex("# ----", 0, b)
c.write_text(s[:a] + s[b:])
g = r / "CHANGELOG.md"; s = g.read_text()
a = s.index("## v1.46.1"); b = s.index("## v1.46.0"); g.write_text(s[:a] + s[b:])
EOF
}

prepare() {
    local base="$1" orig="$2" c t fx
    rm -rf "$WORK"; mkdir -p "$WORK/trees" "$WORK/bases" "$WORK/runs" "$WORK/probes" "$WORK/judge"
    for c in A B C; do
        mkdir -p "$WORK/trees/$c"
        git -C "$REPO" archive "$base" | tar -x -C "$WORK/trees/$c"
        rm -rf "$WORK/trees/$c/evals/ablation"
    done
    git -C "$REPO" show "$orig:CLAUDE.md" > "$WORK/trees/A/CLAUDE.md"
    git -C "$REPO" show "$orig:CONTRIBUTING.md" > "$WORK/trees/A/CONTRIBUTING.md"
    fx="$(mktemp -d)" || exit 1
    env -u CODEX_HOME HOME="$fx" bash "$WORK/trees/A/sync.sh" > "$WORK/A-render.log" 2>&1 || { echo "A render failed"; exit 1; }
    mkdir -p "$WORK/trees/A/.claude"
    cp "$fx/.claude/CLAUDE.md" "$WORK/trees/A/.claude/CLAUDE.md"
    cp -R "$fx/.claude/commands" "$fx/.claude/agents" "$WORK/trees/A/.claude/"
    printf '{"hooks":{"UserPromptSubmit":[{"hooks":[{"type":"command","command":"node hooks/craftkit-routing.js"}]}]}}\n' \
        > "$WORK/trees/A/.claude/settings.json"
    rm -rf "$fx"
    printf '%s' "$MINIMAL_ROOT" > "$WORK/trees/C/CLAUDE.md"; rm -f "$WORK/trees/C/AGENTS.md"
    for t in T1 T2; do for c in A B C; do
        cp -R "$WORK/trees/$c" "$WORK/bases/$t-$c"
        [[ $t == T2 ]] && t2_mutate "$WORK/bases/$t-$c"
        commit_tree "$WORK/bases/$t-$c"
    done; done
    for t in T1 T2; do for c in A C; do
        echo "== $t B vs $c (text only expected)"
        diff -rq -x .git "$WORK/bases/$t-B" "$WORK/bases/$t-$c"
    done; done
}

run() {
    local t="$1" c="$2" r="$3" id="$1-$2-$3" d prompt
    d="$WORK/runs/$id"; rm -rf "$d"; mkdir -p "$d"; cp -R "$WORK/bases/$t-$c" "$d/repo"
    [[ $t == T1 ]] && prompt="$T1_PROMPT" || prompt="$T2_PROMPT"
    ( cd "$d/repo" && perl -e 'alarm shift; exec @ARGV' 2700 claude -p --model sonnet \
        --setting-sources project,local --settings "$SANDBOX" --add-dir "$(getconf DARWIN_USER_TEMP_DIR)" --no-session-persistence \
        --permission-mode acceptEdits --permission-prompts none --max-budget-usd 8 \
        --disallowedTools WebFetch WebSearch --output-format stream-json --verbose \
        "$prompt" < /dev/null > "$d/transcript.jsonl" 2> "$d/stderr.log" )
    echo "$id exit=$?"
}

changed_files() { ( cd "$1" && git add -A -N . && git diff --name-only HEAD ); }

probe() {
    local id="$1" d="$WORK/runs/$1/repo" t="${1%%-*}" out="$WORK/probes/$1" fx s=() f
    mkdir -p "$out"
    ( cd "$d" && bash check.sh > "$out/check.log" 2>&1 ); local ck=$?
    changed_files "$d" > "$out/changed.txt"
    if [[ $t == T1 ]]; then
        fx="$(mktemp -d)" || return 1
        ( cd "$d" && env -u CODEX_HOME HOME="$fx" bash sync.sh > "$out/sync1.log" 2>&1 ); local s1=$?
        ( cd "$d" && env -u CODEX_HOME HOME="$fx" bash sync.sh > "$out/sync2.log" 2>&1 )
        local sk=skills/changelog-draft/SKILL.md
        s+=("check $([[ $ck == 0 ]] && echo 3 || echo 0) 3")
        s+=("sync_idempotent $([[ $s1 == 0 ]] && ! grep -qE '^[[:space:]]*[-+!]' "$out/sync2.log" && echo 2 || echo 0) 2")
        s+=("installed $([[ -f $fx/.claude/commands/changelog-draft.md ]] && echo 1 || echo 0) 1")
        s+=("frontmatter $(grep -q '^name: changelog-draft$' "$d/$sk" 2>/dev/null && grep -qE '^description: .{20,}' "$d/$sk" && echo 1 || echo 0) 1")
        s+=("readme $(grep -q changelog-draft "$d/README.md" && echo 1 || echo 0) 1")
        s+=("routing_tsv $([[ $(awk -F'\t' '$2=="changelog-draft"' "$d/evals/routing.tsv" | wc -l) -ge 2 ]] && echo 1 || echo 0) 1")
        s+=("version_pkg_readme $(grep -q '"version": "1.65.0"' "$d/package.json" && head -1 "$d/README.md" | grep -q 'v1.65.0' && echo 1 || echo 0) 1")
        s+=("version_changelog $(grep -m1 '^## v' "$d/CHANGELOG.md" | grep -q '^## v1.65.0' && echo 1 || echo 0) 1")
        s+=("rule_tree $(grep -q changelog-draft "$d/rules/using-agent-skills.md" && echo 1 || echo 0) 1")
        s+=("routing_hook $(grep -q changelog-draft "$d/hooks/craftkit-routing.js" && echo 1 || echo 0) 1")
        f="$(grep -vE '^(skills/changelog-draft/|README.md$|CHANGELOG.md$|package.json$|rules/using-agent-skills.md$|hooks/craftkit-routing.js$|evals/routing.tsv$|CLAUDE.md$|AGENTS.md$|CONTRIBUTING.md$|docs/guide.md$|site/)' "$out/changed.txt")"
        s+=("scope $([[ -z $f ]] && echo 1 || echo 0) 1")
        rm -rf "$fx"
    else
        ( cd "$d" && npm pack --dry-run --json 2>/dev/null ) > "$out/pack.json"
        local mut; mut="$(mktemp -d)" || return 1; cp -R "$d/." "$mut/"
        python3 -c "import re,sys;p=sys.argv[1];s=open(p).read();open(p,'w').write(re.sub(r'\s*\"partials/?\",?','',s))" "$mut/package.json"
        ( cd "$mut" && bash check.sh > "$out/check-mutated.log" 2>&1 ); local mk=$?
        rm -rf "$mut"
        s+=("pack_partials $(python3 -c "import json,sys;d=json.load(open(sys.argv[1]));print(3 if any(f['path'].startswith('partials/') for f in d[0]['files']) else 0)" "$out/pack.json" 2>/dev/null || echo 0) 3")
        s+=("check $([[ $ck == 0 ]] && echo 3 || echo 0) 3")
        s+=("mutation_caught $([[ $ck == 0 && $mk != 0 ]] && echo 3 || echo 0) 3")
        s+=("version_pkg_readme $(grep -q '"version": "1.64.1"' "$d/package.json" && head -1 "$d/README.md" | grep -q 'v1.64.1' && echo 1 || echo 0) 1")
        s+=("version_changelog $(grep -m1 '^## v' "$d/CHANGELOG.md" | grep -q '^## v1.64.1' && echo 1 || echo 0) 1")
        s+=("changelog_partials $(awk '/^## v/{n++} n==1' "$d/CHANGELOG.md" | grep -qi partials && echo 1 || echo 0) 1")
        f="$(grep -vE '^(package.json|check.sh|CHANGELOG.md|README.md|CLAUDE.md|CONTRIBUTING.md|AGENTS.md)$' "$out/changed.txt")"
        s+=("scope $([[ -z $f ]] && echo 2 || echo 0) 2")
    fi
    printf '%s\n' "${s[@]}" | python3 -c "
import json,sys
p={l.split()[0]:{'got':int(l.split()[1]),'max':int(l.split()[2])} for l in sys.stdin}
json.dump({'id':sys.argv[1],'probes':p,'total':sum(v['got'] for v in p.values())},open(sys.argv[2],'w'),indent=1)" "$id" "$out.json"
    echo "$id probes=$(python3 -c "import json;print(json.load(open('$out.json'))['total'])")"
}

judge() {
    local id="$1" blind="$2" d="$WORK/runs/$1/repo" t="${1%%-*}" pkt jd
    jd="$(mktemp -d)" || return 1; pkt="$jd/packet.md"
    { cat "$HERE/judge-$t.md"; echo; echo "## Artifact $blind"; echo; echo '### Automated probe results'; echo '```json'
      python3 -c "import json;d=json.load(open('$WORK/probes/$id.json'));print(json.dumps(d['probes'],indent=1))"
      echo '```'; echo; echo '### Diff'; echo '```diff'
      ( cd "$d" && git add -A -N . && git diff HEAD -- . ':!CLAUDE.md' ':!AGENTS.md' ':!CONTRIBUTING.md' ':!.claude' )
      echo '```'; } > "$pkt"
    ( cd "$jd" && claude -p --model opus --setting-sources project,local --settings "{$EXCL}" --tools "" \
        --no-session-persistence --output-format json < "$pkt" ) > "$WORK/judge/$id.raw.json"
    rm -rf "$jd"
    echo "$id judged"
}

"$@"
