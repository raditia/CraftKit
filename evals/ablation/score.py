#!/usr/bin/env python3
"""Blind, judge-parse, audit transcripts, and apply the pre-registered prune rule.

  score.py blind <work>    write <work>/key.json (run id -> random blind id), print "id blind" pairs
  score.py report <work>   print scorecard + transcript audit as markdown
"""
import json, pathlib, random, re, statistics, sys

TEXT = re.compile(r"(?:^|[\s'\"/=])((?:\.claude/|docs/|rules/|skills/|commands/|agents/|partials/)?[\w./-]*\.md)\b")


def runs(work):
    return sorted(p.name for p in (work / "runs").iterdir() if (p / "transcript.jsonl").exists())


def blind(work):
    ids = runs(work)
    rnd = random.Random()
    labels = rnd.sample(range(1000, 9999), len(ids))
    key = {i: f"X{l}" for i, l in zip(ids, labels)}
    (work / "key.json").write_text(json.dumps(key, indent=1))
    for i in ids:
        print(i, key[i])


def judge_score(work, rid):
    raw = work / "judge" / f"{rid}.raw.json"
    if not raw.exists():
        return None, "missing"
    res = json.loads(raw.read_text()).get("result", "")
    m = re.search(r"\{.*\}", res, re.S)
    if not m:
        return None, "unparsed"
    d = json.loads(m.group(0))
    return sum(v for k, v in d.items() if isinstance(v, int)), d.get("rationale", "")


def audit(work, rid):
    repo = str(work / "runs" / rid / "repo")
    opened, skills, outside, init = set(), [], set(), {}
    cost = turns = 0
    for line in (work / "runs" / rid / "transcript.jsonl").open():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "system" and e.get("subtype") == "init":
            init = {"craftkit_commands": "parallel-review" in e.get("slash_commands", []),
                    "agents": len(e.get("agents", []))}
        if e.get("type") == "result":
            cost, turns = e.get("total_cost_usd", 0), e.get("num_turns", 0)
        if e.get("type") != "assistant":
            continue
        for c in e["message"]["content"]:
            if c.get("type") != "tool_use":
                continue
            inp = c["input"]
            if c["name"] == "Skill":
                skills.append(inp.get("skill") or inp.get("command"))
            blob = " ".join(str(v) for v in inp.values())
            for p in re.findall(r"(/(?:Users|private|tmp|var|home)[^\s'\"|;)]*)", blob):
                if not p.startswith(repo) and not p.startswith(repo.replace("/tmp", "/private/tmp")) \
                        and not re.match(r"/(private/)?(tmp|var/folders)/(?!craftkit-ablation)", p):
                    outside.add(p)
            if c["name"] in ("Read", "Grep", "Glob", "Bash"):
                for m in TEXT.finditer(blob):
                    path = m.group(1).replace(repo + "/", "").removeprefix("./")
                    if path and path != "CHANGELOG.md":
                        opened.add(path)
    return {"init": init, "skills": skills, "opened_text": sorted(opened), "outside_repo": sorted(outside),
            "cost_usd": round(cost, 2), "turns": turns}


def report(work):
    key = json.loads((work / "key.json").read_text())
    rows, per = [], {}
    for rid in runs(work):
        t, c, r = rid.split("-")
        pr = json.loads((work / "probes" / f"{rid}.json").read_text())
        js, why = judge_score(work, rid)
        if js is None:
            raise SystemExit(f"{rid}: judge result {why}; rerun harness.sh judge before scoring")
        total = pr["total"] + js
        a = audit(work, rid)
        rows.append((rid, key.get(rid), pr["total"], js, total, a, why, pr["probes"]))
        per.setdefault((t, c), []).append(total)
    print("## Scorecard (0-20 per task)\n")
    print("| task | A | B | C |\n|---|---|---|---|")
    med = {}
    for t in ("T1", "T2"):
        cells = []
        for c in "ABC":
            v = per.get((t, c), [])
            med[(t, c)] = statistics.median(v) if v else float("nan")
            cells.append(f"median {med[(t, c)]:g} ({', '.join(map(str, v))})")
        print(f"| {t} | " + " | ".join(cells) + " |")
    score = {c: statistics.mean([med[("T1", c)], med[("T2", c)]]) for c in "ABC"}
    print("| **score** | " + " | ".join(f"**{score[c]:g}**" for c in "ABC") + " |\n")
    keep_b = score["B"] >= score["C"] + 2
    keep_a = score["A"] >= max(score["B"], score["C"]) + 2
    print(f"- Rule 1, keep B's domain text: {'KEEP' if keep_b else 'DROP'} (B {score['B']:g} vs C {score['C']:g} + 2)")
    print(f"- Rule 2, keep A's extra text: {'KEEP' if keep_a else 'DROP'} (A {score['A']:g} vs max(B, C) {max(score['B'], score['C']):g} + 2)")
    for big, small in (("A", "B"), ("A", "C"), ("B", "C")):
        if score[small] >= score[big] + 2:
            print(f"- Harm flag: {small} beats {big} by {score[small] - score[big]:g}")
    print("\n## Runs\n")
    print("| run | blind | probes /14 | judge /6 | total | cost $ | turns | skills | outside-repo reads | missed probes |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for rid, b, p, j, tot, a, why, probes in rows:
        miss = ", ".join(k for k, v in probes.items() if v["got"] < v["max"]) or "none"
        print(f"| {rid} | {b} | {p} | {j} | {tot} | {a['cost_usd']} | {a['turns']} | {', '.join(map(str, a['skills'])) or '-'} | "
              f"{len(a['outside_repo'])} | {miss} |")
    print("\n## Instruction text opened, per run\n")
    for rid, *_rest in rows:
        a = _rest[4]
        print(f"- {rid} init={a['init']}: {', '.join(a['opened_text']) or 'none'}")
        if a["outside_repo"]:
            print(f"  - outside repo: {', '.join(a['outside_repo'][:8])}")
    print("\n## Judge rationales\n")
    for rid, b, *_r in rows:
        print(f"- {rid}: {_r[4]}")


if __name__ == "__main__":
    {"blind": blind, "report": report}[sys.argv[1]](pathlib.Path(sys.argv[2]))
