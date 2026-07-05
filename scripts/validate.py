#!/usr/bin/env python3
"""Validate every skills/*/SKILL.md: frontmatter, description form, word budget."""
import re
import sys
from pathlib import Path

MAX_WORDS = 500  # small-model budget

failed = False
for path in sorted(Path("skills").glob("*/SKILL.md")):
    text = path.read_text()
    errors = []

    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append("missing YAML frontmatter")
    else:
        fm = m.group(1)
        if len(fm) > 1024:
            errors.append(f"frontmatter {len(fm)} chars (max 1024)")
        name = re.search(r"^name:\s*(\S+)", fm, re.M)
        desc = re.search(r"^description:\s*(.+)", fm, re.M)
        if not name or not re.fullmatch(r"[a-zA-Z0-9-]+", name.group(1)):
            errors.append("name missing or has invalid characters")
        elif name.group(1) != path.parent.name:
            errors.append(f"name '{name.group(1)}' != directory '{path.parent.name}'")
        if not desc:
            errors.append("description missing")
        elif not desc.group(1).startswith("Use when"):
            errors.append("description must start with 'Use when'")

    words = len(text.split())
    if words > MAX_WORDS:
        errors.append(f"{words} words (budget {MAX_WORDS})")

    status = "FAIL" if errors else "OK"
    print(f"{status}  {path}  ({words} words)")
    for e in errors:
        print(f"      - {e}")
    failed |= bool(errors)

import json
for mf in ("plugin.json", "marketplace.json"):
    try:
        json.load(open(f".claude-plugin/{mf}"))
        print(f"OK    .claude-plugin/{mf}")
    except Exception as e:
        print(f"FAIL  .claude-plugin/{mf}: {e}")
        failed = True

# adapters must carry the same body as the canonical SKILL.md
strip = lambda t: t.split("---\n", 2)[2].strip()
skill_body = strip(Path("skills/lean-loop/SKILL.md").read_text())
for adapter in [Path("adapters/cursor/lean-loop.mdc")]:
    if strip(adapter.read_text()) == skill_body:
        print(f"OK    {adapter} (matches SKILL.md body)")
    else:
        print(f"FAIL  {adapter} drifted from skills/lean-loop/SKILL.md — regenerate it")
        failed = True

sys.exit(1 if failed else 0)
