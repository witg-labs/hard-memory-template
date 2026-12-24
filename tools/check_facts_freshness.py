#!/usr/bin/env python3
"""List stale facts in registers/FACTS.md.

A fact is stale when its Verified date is more than STALE_DAYS old or cannot
be parsed. Exit code 1 when any stale fact is found, so CI or a monthly sweep
can gate on it. Usage: python3 tools/check_facts_freshness.py [path]

Also warns (never fails) when a fact row carries no source, or no evidence
level in the optional fifth column. Levels are L0 to L3, defined in
modules/evidence-levels/EVIDENCE_LEVELS.md. A fact with no level is a fact
nobody can weigh, so the warning keeps the convention visible.
"""
import re
import sys
from datetime import date
from pathlib import Path

STALE_DAYS = 60
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("registers/FACTS.md")
    today = date.today()
    stale = []
    warnings = []
    checked = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or "---" in line or "Verified" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        checked += 1
        if len(cells) < 3 or not cells[2]:
            warnings.append((cells[0], "no source in the Source column"))
        level = cells[4] if len(cells) > 4 else ""
        if not re.search(r"L[0-3]\b", level):
            warnings.append((cells[0], "no evidence level (L0 to L3) in the Level column"))
        m = DATE_RE.search(cells[3])
        if not m:
            stale.append((cells[0], "no parseable Verified date"))
            continue
        verified = date.fromisoformat(m.group(0))
        age = (today - verified).days
        if age > STALE_DAYS:
            stale.append((cells[0], f"verified {verified.isoformat()}, {age} days old"))
    print(f"Checked {checked} facts in {path}")
    if warnings:
        print(f"WARNINGS ({len(warnings)}):")
        for name, why in warnings:
            print(f"  - {name}: {why}")
    if stale:
        print(f"STALE ({len(stale)}):")
        for name, why in stale:
            print(f"  - {name}: {why}")
        return 1
    print("All facts fresh.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
