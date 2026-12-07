#!/usr/bin/env python3
"""Inventory every agent-facing markdown file: path, bytes, load mode, class.

Load mode is derived, not recorded: a file is always-on when sync.sh puts it in a
managed block (rules/ without platform:, or a skill with alwaysApply: true), on-demand
when it installs as a skill/command/agent, root when Claude/Codex auto-load it in this
repo, and opened-only otherwise.
"""
import pathlib, re, sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
SKIP = {"node_modules", ".git", ".claude", "dist"}


def front(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def classify(rel, text):
    fm = front(text)
    top = rel.parts[0]
    if rel.name in ("CLAUDE.md", "AGENTS.md") and len(rel.parts) == 1:
        return "root", "repo-instruction"
    if top == "rules":
        return ("platform-scoped" if "platform:" in fm else "always-on"), "product-rule"
    if top == "skills":
        return ("always-on" if "alwaysApply: true" in fm else "on-demand"), "product-skill"
    if top == "commands":
        return "on-demand", "product-command"
    if top == "agents":
        return "spawned", "product-agent"
    if top == "partials":
        return "spliced", "product-partial"
    if rel.name == "CHANGELOG.md" or rel.parts[:2] in (("docs", "adr"), ("docs", "planning"), ("docs", "research")):
        return "opened-only", "record"
    return "opened-only", "reference-doc"


rows = []
for p in sorted(ROOT.rglob("*.md")):
    rel = p.relative_to(ROOT)
    if SKIP & set(rel.parts):
        continue
    text = p.read_text(errors="replace")
    load, cls = classify(rel, text)
    rows.append((str(rel), p.stat().st_size, load, cls))

print("path\tbytes\tload\tclass")
for r in rows:
    print("\t".join(map(str, r)))
totals = {}
for _, b, load, cls in rows:
    totals[(load, cls)] = totals.get((load, cls), 0) + b
for (load, cls), b in sorted(totals.items(), key=lambda kv: -kv[1]):
    print(f"# total\t{b}\t{load}\t{cls}", file=sys.stderr)
