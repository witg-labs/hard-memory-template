#!/usr/bin/env python3
"""Link and graph lint for a Hard Memory tree. Stdlib only.

Checks, across the main tree (lite/ is a self-contained edition and is
checked as its own tree when run with --root lite):

- Broken [[wikilinks]]: target does not resolve to a file (by stem or path)
- Broken Markdown links: [text](relative/path) target does not exist
- Missing frontmatter/heading in people/ and groups/ pages: every page
  must start (after optional YAML frontmatter) with a `# Title` heading,
  matching the shape of people/PERSON_TEMPLATE.md
- Orphans: pages in people/, groups/, registers/, modules/ not referenced
  by any INDEX.md, README.md, or any other file's link
- Duplicate concepts: the same top-level heading used by more than one
  page under knowledge/staging/
- Stale staging: pages under knowledge/staging/ (except INDEX.md) still
  `status: unverified` whose frontmatter `date` is older than
  STALE_STAGING_DAYS days. A warning, never a failure: unverified is a
  valid state, but a page rotting in quarantine should be visible so it
  gets promoted or discarded deliberately.
- Staging frontmatter: pages under knowledge/staging/ (except INDEX.md)
  missing the `source` or `date` frontmatter field. A warning.

Exit 1 on broken links (the hard failure). Other findings are warnings
and exit 0. Run: python3 tools/check_links.py [--root .]
"""
import argparse
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

# A staging page still `status: unverified` this many days after its
# frontmatter date is reported as stale. Tune to your review cadence.
STALE_STAGING_DAYS = 90

SKIP_DIRS = {".git", "__pycache__", ".obsidian", "node_modules", "lite"}
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
MDLINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "#", "data:")


def iter_md(root: Path):
    for path in sorted(root.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "", text)
    return text


def parse_frontmatter(text: str) -> dict:
    """Minimal YAML frontmatter read: top-level `key: value` pairs only."""
    fields = {}
    if not text.startswith("---"):
        return fields
    end = text.find("\n---", 3)
    if end == -1:
        return fields
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, _, value = line.partition(":")
            fields[key.strip().lower()] = value.strip().strip('"').strip("'")
    return fields


def has_title_heading(text: str) -> bool:
    body = text
    if body.startswith("---"):
        end = body.find("\n---", 3)
        if end != -1:
            body = body[end + 4:]
    for line in body.splitlines():
        if line.strip():
            return line.startswith("# ")
    return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Lint links and graph health in a Hard Memory tree.")
    parser.add_argument("--root", default=".", help="Tree root (default: current directory)")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    files = list(iter_md(root))
    # Map wikilink targets: by relative path without suffix, and by stem.
    by_path, by_stem = {}, defaultdict(list)
    for p in files:
        rel = str(p.relative_to(root).with_suffix(""))
        by_path[rel.lower()] = p
        by_path[str(p.relative_to(root)).lower()] = p
        by_stem[p.stem.lower()].append(p)

    broken, missing_title, referenced = [], [], set()
    staging_headings = defaultdict(list)
    stale_staging, staging_frontmatter = [], []

    for path in files:
        rel = str(path.relative_to(root))
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = strip_code(raw)

        if rel.startswith(("people/", "groups/")) and path.name not in ("INDEX.md", "PERSON_TEMPLATE.md"):
            if not has_title_heading(raw):
                missing_title.append(rel)

        if rel.startswith("knowledge/staging/"):
            for line in raw.splitlines():
                if line.startswith("# "):
                    staging_headings[line[2:].strip().lower()].append(rel)
                    break
            if path.name != "INDEX.md":
                fm = parse_frontmatter(raw)
                missing = [f for f in ("source", "date") if not fm.get(f)]
                if missing:
                    staging_frontmatter.append(f"{rel}: missing frontmatter: {', '.join(missing)}")
                filed = None
                if fm.get("date"):
                    try:
                        filed = date.fromisoformat(fm["date"][:10])
                    except ValueError:
                        filed = None
                if filed and fm.get("status", "").lower() == "unverified":
                    age = (date.today() - filed).days
                    if age > STALE_STAGING_DAYS:
                        stale_staging.append(f"{rel}: {age} days old, still unverified (filed {fm['date']})")

        for target in WIKILINK_RE.findall(text):
            t = target.strip()
            key = t.lower()
            hit = by_path.get(key) or by_path.get((key + ".md")) or by_stem.get(Path(t).stem.lower())
            if hit:
                targets = hit if isinstance(hit, list) else [hit]
                for h in targets:
                    referenced.add(str(h.relative_to(root)))
            else:
                broken.append(f"{rel}: [[{t}]]")

        for target in MDLINK_RE.findall(text):
            t = target.strip()
            if t.startswith(EXTERNAL_PREFIXES):
                continue
            t_path = t.split("#", 1)[0]
            if not t_path:
                continue
            resolved = (path.parent / t_path).resolve()
            try:
                resolved_rel = str(resolved.relative_to(root))
            except ValueError:
                continue
            if resolved.exists():
                referenced.add(resolved_rel)
            else:
                broken.append(f"{rel}: ({t})")

    # Orphans: canonical pages nobody references.
    orphans = []
    for prefix in ("people/", "groups/", "registers/", "modules/"):
        for path in files:
            rel = str(path.relative_to(root))
            if not rel.startswith(prefix):
                continue
            if path.name in ("INDEX.md", "README.md"):
                continue
            if rel not in referenced:
                orphans.append(rel)

    duplicates = {h: ps for h, ps in staging_headings.items() if len(ps) > 1}

    print(f"Checked {len(files)} markdown files.")
    print(f"Broken links: {len(broken)}")
    for item in broken:
        print(f"  BROKEN {item}")
    print(f"Warnings: missing title heading: {len(missing_title)}; orphans: {len(orphans)}; duplicate staging concepts: {len(duplicates)}; stale staging: {len(stale_staging)}; staging frontmatter: {len(staging_frontmatter)}")
    for item in missing_title:
        print(f"  NO-TITLE {item}")
    for item in orphans:
        print(f"  ORPHAN {item}")
    for heading, pages in sorted(duplicates.items()):
        print(f"  DUPLICATE '{heading}': {', '.join(pages)}")
    print(f"Stale staging (unverified, older than {STALE_STAGING_DAYS} days): {len(stale_staging)}")
    for item in stale_staging:
        print(f"  STALE {item}")
    for item in staging_frontmatter:
        print(f"  FRONTMATTER {item}")

    return 1 if broken else 0


if __name__ == "__main__":
    raise SystemExit(main())
