# Changelog

All notable changes to the Hard Memory Template. Versions are pinned with git tags.

## [1.3.0] - 2026-12-23

- Evidence levels for memory: new module `modules/evidence-levels/` defines a four-level scale for stored facts (L0 Unverified, L1 Stated, L2 Corroborated, L3 Verified), with promotion rules, demotion on conflict, and the rule that conflicts are shown, not smoothed. The level travels with the fact as (level, source, date).
- Convention wired into the templates: `core/MEMORY.md` guidance, `people/PERSON_TEMPLATE.md`, and `registers/FACTS.md` (new Level column, with a worked example row). The wiki-intake promotion checklist now names the level a promoted fact enters at: L1 minimum, L3 only with a primary source.
- `tools/check_facts_freshness.py` warns (never fails) when a FACTS row carries no source or no evidence level.
- README: short Trust Stack section naming the three gates (skill intake quarantine, quarantined raw-to-wiki pipeline, verification gates under version-pinned rules) and pointing to the full write-up in the Little Brother repo.

## [1.2.0] - 2026-12-23

- Compile-state register: `registers/ingest-register.csv` tracks every raw source (`source_file`, `filed_date`, `source_type`, `staging_page`, `status`, `promoted_to`, `notes`). `/ingest` adds a row, `/wiki-compile` compiles only `status: filed` rows and sets them `compiled-staged`, and promotion updates the row. Compile state lives in the register, never in the raw file, so a `/wiki-compile` rerun is a provable no-op.
- Staging master index: `knowledge/staging/INDEX.md` indexes every quarantined staging page; `/wiki-compile` and the promotion gate update it on every run. Canonical indexes are unchanged.
- Stale staging warning: `tools/check_links.py` now warns (never fails) on staging pages still `status: unverified` more than 90 days after their frontmatter `date`. The threshold is the `STALE_STAGING_DAYS` constant at the top of the script.
- Richer staging frontmatter: the staging and concept templates now carry `title`, `source_type`, and `tags` alongside `source`, `date`, `status`, and `extracted_by`, and `check_links.py` warns on staging pages missing the required `source` or `date` field.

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
