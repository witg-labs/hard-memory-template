# Changelog

All notable changes to the Hard Memory Template. Versions are pinned with git tags.

## [1.1.0] - 2026-12-23

- Wiki intake module in `modules/wiki-intake/`: a quarantined raw-to-wiki pipeline. Raw sources file unedited in `knowledge/raw/`, agent drafts (`/ingest`, `/wiki-compile`) compile into `knowledge/staging/` only, and a human promotion gate moves only verified, source-cited facts into `registers/`, `people/`, `groups/`, or `core/`. Ships the protocol, staging and concept page templates with `[[backlinks]]`, and the empty `knowledge/` layout.
- `tools/search_memory.py`: zero-dependency full-text search over the memory tree using SQLite FTS5 (Python stdlib only). Ranked CLI results with snippets; index at `.hard-memory-search.db` (gitignored), rebuilt automatically when stale.
- `tools/check_links.py`: link and graph lint. Validates `[[wikilinks]]` and Markdown links (exit 1 on broken links), flags pages missing a title heading, orphan pages, and duplicate staging concepts.
- `ADAPTERS.md`: optional Obsidian read-only viewer and Quartz public-subset publishing. Canonical format remains plain Markdown and CSV; `.obsidian/` is gitignored.
- README: trust-layer positioning (version-pinned rules, freshness checks, human-approved separation of raw notes from stated facts).
- CI: two steps for `validate.yml` (link lint, search smoke test) are documented in `tools/README.md` under "Running the gates in CI" for owners to paste in; workflow files can only be changed with a token carrying the `workflow` scope, so they are not silently bundled here.

## [Unreleased]

- Lite edition in `lite/`: a Google Drive based edition of the template that does not use GitHub. Same core files, hard rules, and registers, adapted for Drive (version history instead of tags, gates done by hand per `lite/GATES_BY_HAND.md`), with its own `README.md` and `SETUP.md`.

## [1.0.0] - 2026-11-22

First tagged release.

- Core file set in `core/`: `AGENTS.md`, `MEMORY.md`, `SOUL.md`, `TOOLS.md`, `USER.md`.
- Generalized hard rules HR-001 to HR-015 in `rules/`, with the rule index.
- People and group pages: one page per person or group, with indexes.
- Registers in `registers/`: a CSV register template and the FACTS register (`registers/FACTS.md`).
- Modules in `modules/`: workflow gates (handoff template and completion contract) and evidence standards.
- `USE_CASE.md`: a real use case, scrubbed of names and private details.
- Setup and adoption files: `SETUP.md`, `SETUP_MODE.md`, `ADAPTERS.md`.
- Enforcement tools in `tools/`: `check_facts_freshness.py`, `check_forbidden_patterns.py`, `render_trigger_files.py`, `verify_branch.sh`, each mapped to the rule it enforces in `tools/README.md`.
- CI workflow (`.github/workflows/validate.yml`) running the forbidden-pattern gate and the facts-freshness check on push and pull request.
