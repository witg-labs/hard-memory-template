#!/usr/bin/env python3
"""Zero-dependency full-text search over a Hard Memory tree (SQLite FTS5).

Stdlib only. Indexes Markdown, CSV, and text files under the canonical
memory directories and lets an agent query the archive deterministically
from the CLI: no vector database, no API keys, no cloud lock-in.

Usage:
    python3 tools/search_memory.py "your query"
    python3 tools/search_memory.py --rebuild "your query"
    python3 tools/search_memory.py --limit 5 "your query"
    python3 tools/search_memory.py --root /path/to/tree "your query"

The index lives at <root>/.hard-memory-search.db (gitignored). It is
rebuilt automatically when missing or when any indexed file is newer
than the index.
"""
import argparse
import sqlite3
import sys
from pathlib import Path

INDEX_DIRS = ["core", "rules", "people", "groups", "registers", "modules", "knowledge"]
EXTENSIONS = {".md", ".csv", ".txt"}
SKIP_DIRS = {".git", "__pycache__", ".obsidian", "node_modules"}


def iter_files(root: Path):
    for name in INDEX_DIRS:
        base = root / name
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*")):
            if any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.is_file() and path.suffix.lower() in EXTENSIONS:
                yield path


def build_index(root: Path, db_path: Path) -> int:
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            "CREATE VIRTUAL TABLE docs USING fts5(path, title, body, tokenize='porter unicode61')"
        )
        count = 0
        for path in iter_files(root):
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            title = ""
            for line in text.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            rel = str(path.relative_to(root))
            conn.execute("INSERT INTO docs(path, title, body) VALUES (?, ?, ?)", (rel, title, text))
            count += 1
        conn.commit()
    finally:
        conn.close()
    return count


def index_is_stale(root: Path, db_path: Path) -> bool:
    if not db_path.exists():
        return True
    mtime = db_path.stat().st_mtime
    return any(p.stat().st_mtime > mtime for p in iter_files(root))


def fts5_available() -> bool:
    try:
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE VIRTUAL TABLE t USING fts5(x)")
        conn.close()
        return True
    except sqlite3.Error:
        return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Search a Hard Memory tree with SQLite FTS5.")
    parser.add_argument("query", help="FTS5 query, e.g. 'verification gate' or freshness")
    parser.add_argument("--rebuild", action="store_true", help="Force a full index rebuild")
    parser.add_argument("--limit", type=int, default=10, help="Maximum results (default 10)")
    parser.add_argument("--root", default=".", help="Tree root (default: current directory)")
    args = parser.parse_args(argv)

    if not fts5_available():
        print("SQLite FTS5 is not available in this Python build; search cannot run.", file=sys.stderr)
        print("Fallback: use your editor search or `grep -r` over the tree.", file=sys.stderr)
        return 2

    root = Path(args.root).resolve()
    db_path = root / ".hard-memory-search.db"
    if args.rebuild or index_is_stale(root, db_path):
        count = build_index(root, db_path)
        print(f"Indexed {count} files.", file=sys.stderr)

    conn = sqlite3.connect(str(db_path))
    try:
        rows = conn.execute(
            "SELECT path, title, snippet(docs, 2, '[', ']', ' ... ', 12), rank "
            "FROM docs WHERE docs MATCH ? ORDER BY rank LIMIT ?",
            (args.query, args.limit),
        ).fetchall()
    except sqlite3.Error as exc:
        print(f"Query error: {exc}", file=sys.stderr)
        return 2
    finally:
        conn.close()

    if not rows:
        print("No matches.")
        return 0
    for path, title, snippet, rank in rows:
        heading = f" - {title}" if title else ""
        print(f"{path}{heading} (rank {rank:.3f})")
        print(f"  {snippet.strip()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
