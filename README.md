# Hard Memory Template

A modular, file-based memory system for working with AI assistants over months and years without starting over every session.

Built from the architecture behind [Written In The Genome](https://writteninthegenome.blog/)'s Hard Memory system, generalized so anyone can adopt it: a researcher, a writer, a developer, a small business owner, or anyone whose AI keeps forgetting what matters.

## The idea in one paragraph

Chat history is not memory. Hard Memory is a set of plain markdown files that hold what an assistant needs to know about you, your people, your rules, and your work. The files load at the start of every session, so the assistant opens the conversation already knowing. When something changes, the file changes, not just the chat. Corrections are written down once and never need to be repeated.

## What is in the box

| Piece | What it does |
|---|---|
| `core/` | The five core files: who you are, what is durably true, how the assistant should operate, its persona, and local tool notes. |
| `rules/` | The hard rules: a generalized standing rule set with stable IDs and an index, covering memory, evidence, verification, authority, and delegation. Adopt as is, then add your own domain rules under it. |
| `people/` and `groups/` | One page per person or group that matters, with an index. Facts and relationships, stated by you, never guessed. |
| `registers/` | Structured tables (CSV) for anything you will look up twice: assets, inventory, contacts, content, accounts. Recall becomes a lookup, not a re-audit. |
| `modules/` | Optional rule packs you adopt or delete: workflow gates for delegated work, evidence standards for research, evidence levels for stored facts (L0 to L3), and wiki intake (a quarantined raw-to-wiki pipeline: `knowledge/raw/` to `knowledge/staging/` to a human gate to canonical files). |
| `knowledge/` | Where the wiki-intake module works: `raw/` holds unedited sources, `staging/` holds unverified agent drafts. Nothing here is canonical until it passes the promotion gate. |
| `tools/` | The enforcement scripts: a facts-freshness checker, a forbidden-pattern gate, a trigger-file version stamper, a branch verification script, a zero-dependency FTS5 search (`search_memory.py`), and a link/orphan lint (`check_links.py`), each mapped to the hard rule it enforces. |
| `lite/` | The Lite edition: the same core files, rules, and registers, set up to run from a single Google Drive folder. No GitHub, no Git, no scripts; the gates are done by hand. |
| `USE_CASE.md` | A real use case, scrubbed of names and private details: how this system runs two long projects at once, and how to map it to your own work. |
| `SETUP.md` | The interview. Answer the questions and your core files are drafted. |
| `ADAPTERS.md` | How to point different AI tools at these files: Muse, ChatGPT, Gemini, coding agents, or no AI at all. |

## Why this is different: the trust layer

Anyone can auto-compile 500 Markdown notes in an afternoon. Without
guardrails, those wikis quietly turn into noise: one bad extraction gets
treated as truth and cited by ten future pages. Hard Memory is the trust
layer around the notes:

- **Version-pinned rules.** Standing rules live in one place and are
  pinned to version tags, so behavior changes deliberately, never by drift.
- **Freshness checks.** Actionable facts carry a source and a date, and a
  gate flags them when they go stale.
- **Human-approved separation.** Raw sources, agent drafts, and stated
  facts live in different places. Compiled material is quarantined in
  staging (see `modules/wiki-intake/`) until a human gate promotes only
  verified, source-cited facts into the canonical files.
- **Verification gates.** Forbidden-pattern, freshness, link, and branch
  checks run in CI, so "done" is checked, not claimed.

Search and browsing stay boring on purpose: a zero-dependency SQLite
FTS5 script (`tools/search_memory.py`), plain Markdown links checked by
`tools/check_links.py`, and optional read-only graph viewing in Obsidian
(see `ADAPTERS.md`). No vector database, no cloud memory API, no lock-in.

## The Trust Stack

Three gates, working as one system, are what make the trust layer
enforceable instead of aspirational: a skill intake quarantine for
anything external entering the system, the quarantined raw-to-wiki
pipeline above, and verification gates under version-pinned rules
(freshness, forbidden patterns, link lint, search smoke test, and
origin read-back before a merge counts). The full write-up, with what
each gate refuses, lives in the Little Brother repo as
[TRUST_STACK.md](https://github.com/witg-labs/little-brother/blob/main/TRUST_STACK.md).

## The five rules that make it work

1. **Durable facts only in the core memory.** Day-to-day detail lives in dated logs and case files. The core file stays small enough to load whole, every time.
2. **Write it down when it is said.** A fact, preference, or correction is saved the moment it is learned, with its date and source.
3. **Registers for repeat lookups.** If a question will be asked twice, it gets a table, not a memory.
4. **Rules are versioned.** Standing rules live in one place and get pinned to version tags, so updates are deliberate, never drift.
5. **Nothing personal is ever published from your private copy.** This template is the architecture. Your filled-in copy is yours alone.

## Quick start

1. Copy this repo (or use it as a template) into a private repo or a local folder of your own.
2. Open it with your AI assistant and say: **"Run setup mode."** The repo ships with `SETUP_MODE.md`, a protocol your agent follows to interview you and fill in every file from your answers. No manual editing required.
3. Prefer to do it by hand? Work through `SETUP.md` and fill in `core/` yourself. Read `USE_CASE.md` first to see how the finished system behaves in real use.
4. Point your AI tool at the folder using `ADAPTERS.md`.
5. Adopt only the `modules/` you need. The rest stay dormant.

## License

MIT. Use it, adapt it, build on it. A credit line back to Written In The Genome is appreciated, not required.


## Citation and related works

Hard Memory Template, by Jequan Davis, Written In The Genome. Archived on Zenodo. Cite all versions (concept DOI, always resolves to the latest): https://doi.org/10.5281/zenodo.25650343. The v1.3.1 deposit: https://doi.org/10.5281/zenodo.25650344.

Related: Little Brother, the personal AI operating system these rules run inside: https://doi.org/10.5281/zenodo.25650335.
