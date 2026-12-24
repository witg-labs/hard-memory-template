# Wiki Intake: the quarantined raw-to-wiki pipeline

LLM-compiled wikis are fast: drop in transcripts, articles, and papers,
and an agent compiles them into cross-linked articles with `[[backlinks]]`.
Their weakness is compounding hallucination. One bad extraction gets
treated as truth and cited by ten future pages, and the wiki quietly
turns into noise.

This module keeps the speed and removes the pollution. Compiled material
is quarantined until a human (or a verification script) promotes it.

## The pipeline

```
knowledge/raw/  ->  knowledge/staging/  ->  GATE  ->  canonical files
  raw sources       agent drafts           human     core/, people/,
                                           check     groups/, registers/
```

1. **Raw.** Unedited sources go in `knowledge/raw/`, exactly as received:
   transcripts, articles, papers, exports. Raw files are evidence, never
   edited after filing.
2. **Staging.** The agent compiles drafts into `knowledge/staging/` only:
   summaries, concept pages, and `[[backlinks]]`. Staging pages are
   explicitly unverified (see the frontmatter in the templates).
3. **Gate.** Nothing moves out of staging on the agent's say-so. A human
   checks each claim against its raw source, or a `tools/` verification
   script checks what is mechanically checkable.
4. **Canonical.** Only verified facts are promoted, and only into the
   canonical files (`registers/`, `people/`, `groups/`, `core/`), each
   with its source citation retained. The staging page is then marked
   `status: promoted` (or deleted), never left posing as truth.

The hard rule: **the agent never writes compiled material directly into
`core/`, `people/`, `groups/`, or `registers/`.** If you catch it doing
so, that is a rule violation, not a shortcut.

Bookkeeping that keeps the quarantine honest, all of it plain files:

- **Ingest register** (`registers/ingest-register.csv`): one row per raw
  source with its compile state (`filed`, `compiled-staged`,
  `promoted`, `discarded`). `/wiki-compile` scans the register and only
  compiles `filed` sources, so a rerun is a provable no-op and raw
  files are never edited to track state.
- **Staging index** (`knowledge/staging/INDEX.md`): one row per staging
  page, updated by `/wiki-compile` and by the promotion gate on every
  run. It indexes staging only; canonical indexes are untouched.
- **Staleness warning:** `tools/check_links.py` flags staging pages
  still unverified 90 days after their frontmatter date, so quarantined
  drafts get promoted or discarded deliberately instead of rotting.

## Layout

```
knowledge/
  raw/        # .gitkeep ships empty; file sources here, unedited
  staging/    # agent drafts live here until gated; INDEX.md is its index
modules/wiki-intake/
  WIKI_INTAKE.md              # the /ingest and /wiki-compile protocol
  templates/staging-page.md   # draft page with unverified frontmatter
  templates/concept-page.md   # concept page with a Backlinks section
registers/
  ingest-register.csv         # compile state for every raw source
```

Adopting this module is optional. Delete the folder and the `knowledge/`
tree if you do not compile external sources.
