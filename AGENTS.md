# AGENTS.md — topic-shelf development rules

Read this before changing anything in this repository. It applies to every
agent (Hermes, Claude Code, Cursor, or any other) working on the project.

## What this project is

topic-shelf is a plain-Markdown topic shelf for AI agents: one folder, one
note per topic, a generated index, a ranked search script. No server, no
database, no dependencies. Files are the source of truth; the agent is the
librarian.

## Layout

- `SKILL.md` — the skill, in the Agent Skills format. This is the product.
- `scripts/rebuild_index.py` — regenerates `index.md` from note front matter.
- `scripts/search_topics.py` — ranked keyword search over every note.
- `examples/example-note.md` — empty note template.
- `README.md`, `LICENSE` (MIT) — presentation and legal.

## Hard rules

1. **Everything in English**: code, output messages, skill text, docs,
   contract values (`status: open|closed`), index boilerplate and section
   headings (`Decisions`, `Open points`, `Sources`, `History`). Note bodies
   stay in the user's language — that is user data, not project code.
2. **No user data, ever**: personal notes (contacts, travel, anything
   private) must never enter this repository. The repo ships only the skill,
   the scripts, an empty template, the README and the LICENSE.
3. **Two copies, always in sync**: the maintainer's agent has the skill
   installed at `%LOCALAPPDATA%/hermes/skills/topic-shelf/` (Hermes). Every
   change to `SKILL.md` or `scripts/` must be applied to BOTH this repo and
   the installed copy, then verified with `diff` — the diff must be empty
   before the work is called done. External contributors touch only the repo.
4. **Version bump on every change**: update `version:` in the SKILL.md front
   matter (semver: patch for fixes, minor for behavior changes).
5. **The maintainer's personal archive is off limits**: it lives outside this
   repository, uses a localized vocabulary, and must never be read into,
   copied into, or migrated into the repo without an explicit instruction
   from the maintainer.
6. **Behavior contract (since v1.3.0)**: the shelf folder is resolved as
   `TOPIC_ARCHIVE_DIR` → existing `~/topic-shelf` → the agent creates
   `~/topic-shelf` itself, copies the scripts into it and informs the user.
   Never ask the user to choose the location. Semantic memory (e.g.
   Hindsight) is optional: note files and the index are the source of truth,
   semantic memory is only a recall safety net.
   Since v1.4.x, recall reads notes surgically (section map plus only the
   sections that answer the question) and, when keyword search fails and
   `index.md` is small (< ~200 lines), the agent matches semantically
   against titles and summaries instead of guessing.
   Since v1.5.0, the skill covers the full lifecycle (close/reopen
   triggers) and rebuild_index.py also warns about possible duplicates
   (similar title/aliases) and stale open notes (180+ days untouched).
   Since v1.6.0, the agent may propose saving a topic when the discussion
   produced durable value - at most once per topic per session, at natural
   pauses, never for software projects, and it writes only after an
   explicit yes from the user.
   Since v1.7.0, decisions are never deleted (mark the old one
   `(superseded YYYY-MM-DD)` and add the new dated bullet) and the index
   shows each note's open-point count, counting only top-level bullets and
   ignoring checked-off, struck-through and fully-parenthesized ones
   (v1.7.1 fix).
7. **Agent-agnostic text**: in SKILL.md, README and these docs, describe
   actions generically (search files, write the note) and name Hermes
   tools only as examples (`in Hermes: ...`). Invoke scripts with
   `python3` (Windows: `python`).

## Test procedure (run before calling any change done)

1. Create an empty folder, copy `scripts/rebuild_index.py` and
   `scripts/search_topics.py` into it.
2. Copy `examples/example-note.md` into it → run `python3 rebuild_index.py` →
   expect `index.md regenerated: 1 topic` and no warnings.
3. Run `python3 search_topics.py <a keyword from the template>` → the example
   note must rank first, and the generated `index.md` must NOT appear as a
   match.
4. Add a broken note (no front matter) → run `python3 rebuild_index.py` →
   expect `WARNING: ... missing or invalid front matter` on stderr and
   `index.md regenerated: 2 topics, 1 warning`; the broken note must still
   appear in the index.
5. Remove the broken note, rebuild → clean output, `1 topic`.

## Publishing checklist (only when the maintainer says "pubblichiamo")

- [ ] `git init` in this folder; first commit with all files.
- [ ] Create the public GitHub repository named `topic-shelf` (the local
      folder is `topic-shelf-repo`; the GitHub name is free: only an empty
      0-star repository exists).
- [ ] Verify the repo contains no personal data: grep for user paths, user
      names and private topics.
- [ ] Push, then open the public page and verify the README renders
      correctly.

## Open decisions

- Migration of the maintainer's existing localized note archive into the new
  shelf: undecided — do nothing without an explicit instruction.
