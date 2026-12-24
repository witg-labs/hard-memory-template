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

## Layout

```
knowledge/
  raw/        # .gitkeep ships empty; file sources here, unedited
  staging/    # .gitkeep ships empty; agent drafts live here until gated
modules/wiki-intake/
  WIKI_INTAKE.md              # the /ingest and /wiki-compile protocol
  templates/staging-page.md   # draft page with unverified frontmatter
  templates/concept-page.md   # concept page with a Backlinks section
```

Adopting this module is optional. Delete the folder and the `knowledge/`
tree if you do not compile external sources.
