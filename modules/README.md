# Modules

Modules are optional rule packs. Adopt the ones that fit your work, delete the rest, and write your own in the same shape: one folder, one clear rule set, examples included.

## Included

- `workflow-gates/` — For delegating work to another AI or a person: a handoff template and a completion contract, so delegated work comes back verifiable instead of plausible.
- `evidence-standards/` — For research of any kind: how to grade sources, what counts as proof, and how to record a negative result. Ships with a genealogy-flavored example; rewrite the standards for your field.
- `evidence-levels/` — For the memory files themselves: a four-level scale (L0 Unverified to L3 Verified) that grades every stored fact by how much checking stands behind it, with promotion and demotion rules. The scale is identical in the Little Brother repo.
- `wiki-intake/` — For compiling external sources (transcripts, articles, papers) into linked notes without polluting the canonical files: raw sources are quarantined in `knowledge/raw/`, agent drafts live in `knowledge/staging/`, and only human-gated, source-cited facts are promoted to `registers/`, `people/`, `groups/`, or `core/`.

## Writing your own module

1. Name the domain in the folder name.
2. State each rule as a testable sentence: what must be true, and how anyone can check it.
3. Include one worked example.
4. Reference the module from `core/AGENTS.md` so it loads with the core rules.
