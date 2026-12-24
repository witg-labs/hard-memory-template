# Tools

The enforcement scripts. The hard rules in `rules/` state what must be true; these scripts are how you check it. Each one exists to enforce a specific rule, and each reports findings without printing the values it matched.

| Script | Enforces | What it does |
|---|---|---|
| `check_facts_freshness.py` | HR-006, "Actionable facts carry a source and a date" | Reads `registers/FACTS.md` and lists every fact whose Verified date is more than 60 days old, or cannot be parsed. Exit 1 when anything is stale. Also warns (never fails) when a row carries no source or no evidence level (L0 to L3, see `modules/evidence-levels/`). Run it monthly, or let CI run it. |
| `check_forbidden_patterns.py` | HR-011, "No secrets in memory" | Scans a tree for credential-shaped strings, dump and key files by extension, and raw genotype data headers. Findings are file, line, and category only; matched values are never printed. This file is the single source for the pattern list. `--self-test` proves the gate catches a dummy credential. |
| `render_trigger_files.py` | HR-015, "Rules change deliberately, in the open" | Writes the pinned rules version as a stamp line into each trigger file (the files that carry standing guidance for an AI tool), so any session can name the rule set it ran under and drift between copies is visible. The stamp wording and the file list are settings at the top of the script. |
| `search_memory.py` | HR-001/HR-006 support, "Recall is a lookup" | Zero-dependency full-text search (SQLite FTS5, stdlib only) over `core/`, `rules/`, `people/`, `groups/`, `registers/`, `modules/`, and `knowledge/`. `python3 tools/search_memory.py "query"` builds or refreshes `.hard-memory-search.db` automatically; `--rebuild` forces a rebuild, `--limit N` caps results. Ranked hits print file, title, and snippet. No vector database, no API keys, no cloud. |
| `check_links.py` | HR-008, "Verify before reporting done" | Link and graph lint: validates `[[wikilinks]]` and Markdown links, flags people/groups pages missing a title heading, orphan pages no index or link references, and duplicate concepts in `knowledge/staging/`. Also warns (never fails) on staging pages missing the `source` or `date` frontmatter field, and on stale staging: pages still `status: unverified` more than 90 days after their frontmatter `date` (threshold is the `STALE_STAGING_DAYS` constant at the top of the script; tune it to your review cadence). Exit 1 on broken links; the rest are warnings. `lite/` is a self-contained edition and is excluded; run it with `--root lite` to lint that tree. |
| `verify_branch.sh` | HR-008, "Verify before reporting done", and HR-013, "Delegated work needs a brief and a receipt" | The gate for a delegated-work branch: the branch must exist on origin, a reported commit SHA must match the origin head character for character, changed files are enumerated against the brief's allowed list, line endings and forbidden patterns are scanned, and dependency changes are flagged. The optional test step (tsc + vitest) is off by default; enable it with `--run-tests` or `VERIFY_BRANCH_RUN_TESTS=1`. |

## Running the gates in CI

`.github/workflows/validate.yml` runs all four gates on every push and pull request: the forbidden-pattern gate (self-test first, then a full scan), the facts-freshness check, the link and graph lint, and the search smoke test. The two v1.1 gates were added in PR #7; the snippet below is what those steps look like (updating a workflow file needs a token with the `workflow` scope, which is why they originally shipped as a snippet rather than a silent edit):

```yaml
      - name: Link and graph lint (HR-008)
        run: python3 tools/check_links.py

      - name: Search smoke test (FTS5 index + one query)
        run: |
          python3 tools/search_memory.py --rebuild --limit 3 "memory"
          test -f .hard-memory-search.db
``` The scripts have no dependencies beyond Python 3 and, for `verify_branch.sh`, git and bash.
