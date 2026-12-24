# Wiki Intake Protocol

Instructions for any agent running this module. Follow them exactly;
the gate is the point of the module.

## Commands

### `/ingest <source>`

1. Copy or save the source, unedited, into `knowledge/raw/`. Name it
   `YYYY-MM-DD-short-title.ext`. Never edit a raw file after filing it.
   Compile state is never written into the raw file; it lives in the
   ingest register (step 2), so raw files stay exactly as received.
2. Add one row for the source to `registers/ingest-register.csv`:

   ```csv
   source_file,filed_date,source_type,staging_page,status,promoted_to,notes
   knowledge/raw/YYYY-MM-DD-short-title.ext,YYYY-MM-DD,article,knowledge/staging/YYYY-MM-DD-short-title.md,filed,,
   ```

   `status` is one of `filed`, `compiled-staged`, `promoted`,
   `discarded`. This register is the single source of truth for what
   has been compiled; `/wiki-compile` reads it, never the raw files'
   contents or timestamps.
3. Create a staging page from `templates/staging-page.md` in
   `knowledge/staging/`, named after the source, and add a row for it
   to `knowledge/staging/INDEX.md`.
4. Fill the staging frontmatter:

   ```yaml
   ---
   title: <source title>
   source: knowledge/raw/YYYY-MM-DD-short-title.ext
   source_type: article | transcript | paper | export
   date: YYYY-MM-DD
   status: unverified
   extracted_by: <agent name and model, if known>
   tags: []
   ---
   ```

   `source` and `date` are required: `tools/check_links.py` warns on a
   staging page missing either, because a draft without provenance
   cannot pass the gate.
5. In the staging page body: a faithful summary, the candidate facts as
   a bullet list (each with the raw page/line/section it came from, when
   the source allows), and open questions. Do not resolve ambiguity;
   record it.
6. Stop. Do not promote anything in the same pass as ingestion.

### `/wiki-compile`

1. Scan `registers/ingest-register.csv` for rows with `status: filed`
   only, and compile those sources. **Idempotency guarantee:** a source
   whose register row is not `filed` is skipped without being read, so
   running `/wiki-compile` twice in a row is a no-op the second time.
   Nothing changes, nothing is re-extracted, and no tokens are spent
   re-reading sources already compiled.
2. For each `filed` source, read its staging page and draft or update
   concept pages in `knowledge/staging/` from
   `templates/concept-page.md`, linking related pages with `[[backlinks]]`
   and listing them in each page's Backlinks section. Then set the
   source's register row to `status: compiled-staged`.
3. When two staging pages disagree, write the conflict into both pages
   under a `## Conflicts` heading. Never silently pick a winner.
4. Update `knowledge/staging/INDEX.md` with every staging page created
   or changed in this run. The index covers staging only; canonical
   indexes (`people/`, `groups/`, `registers/`) are unchanged by
   compilation.
5. Run `python3 tools/check_links.py` and fix any broken `[[backlink]]`
   it reports in staging. Note its stale-staging warnings: a staging
   page still `status: unverified` more than 90 days after its
   frontmatter `date` is flagged so it gets promoted or discarded
   deliberately instead of rotting (threshold: `STALE_STAGING_DAYS`
   at the top of `tools/check_links.py`).
6. Present the staging pages to the owner for the gate. Compilation
   never promotes.

## The promotion gate

A fact may leave staging only when every box is true:

- [ ] The claim was checked against the raw source in `knowledge/raw/`
      (not against another staging page).
- [ ] The source is named, with a date, in the destination file.
- [ ] A human approved the promotion, or a named `tools/` script
      verified the mechanically checkable part and a human approved
      the rest.
- [ ] The destination is the correct canonical file: a repeatable fact
      to `registers/`, a person fact to that person's page in
      `people/`, a group fact to `groups/`, a durable fact to `core/`.
- [ ] The staging page is updated to `status: promoted` with the
      destination named, or deleted.
- [ ] The promoted fact carries an evidence level (see
      `modules/evidence-levels/`) in the destination file: L1 at
      minimum, because the owner approved it here; L3 only when this
      gate checked it against a primary source or record.
- [ ] The source's row in `registers/ingest-register.csv` is updated
      to `status: promoted` (or `discarded`) with the destination in
      `promoted_to`, and its row in `knowledge/staging/INDEX.md` is
      updated to match.

If any box is unchecked, the fact stays in staging. Unverified is a
valid, useful state; a plausible guess in a canonical file is not.

## What never happens

- No compiled text written directly into `core/`, `people/`, `groups/`,
  or `registers/`.
- No staging page cited as a source for another promotion. Sources are
  raw files and primary records, never the agent's own drafts.
- No raw file edited, summarized in place, or deleted to make a
  conflict disappear.
