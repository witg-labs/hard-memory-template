# Wiki Intake Protocol

Instructions for any agent running this module. Follow them exactly;
the gate is the point of the module.

## Commands

### `/ingest <source>`

1. Copy or save the source, unedited, into `knowledge/raw/`. Name it
   `YYYY-MM-DD-short-title.ext`. Never edit a raw file after filing it.
2. Create a staging page from `templates/staging-page.md` in
   `knowledge/staging/`, named after the source.
3. Fill the staging frontmatter:

   ```yaml
   ---
   source: knowledge/raw/YYYY-MM-DD-short-title.ext
   date: YYYY-MM-DD
   status: unverified
   extracted_by: <agent name and model, if known>
   ---
   ```

4. In the staging page body: a faithful summary, the candidate facts as
   a bullet list (each with the raw page/line/section it came from, when
   the source allows), and open questions. Do not resolve ambiguity;
   record it.
5. Stop. Do not promote anything in the same pass as ingestion.

### `/wiki-compile`

1. Read staging pages with `status: unverified`.
2. Draft or update concept pages in `knowledge/staging/` from
   `templates/concept-page.md`, linking related pages with `[[backlinks]]`
   and listing them in each page's Backlinks section.
3. When two staging pages disagree, write the conflict into both pages
   under a `## Conflicts` heading. Never silently pick a winner.
4. Run `python3 tools/check_links.py` and fix any broken `[[backlink]]`
   it reports in staging.
5. Present the staging pages to the owner for the gate. Compilation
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

If any box is unchecked, the fact stays in staging. Unverified is a
valid, useful state; a plausible guess in a canonical file is not.

## What never happens

- No compiled text written directly into `core/`, `people/`, `groups/`,
  or `registers/`.
- No staging page cited as a source for another promotion. Sources are
  raw files and primary records, never the agent's own drafts.
- No raw file edited, summarized in place, or deleted to make a
  conflict disappear.
