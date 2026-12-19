---
name: topic-shelf
description: Use when the user asks to set aside or save a topic, to resume/recall one ("resume topic X", "what did we decide about X"), to close/reopen one ("close topic X", "this is done"), or when the discussion has produced concrete decisions, plans or figures worth saving (propose setting them aside, ask once).
version: 1.7.1
author: Demis Troisi
license: MIT
platforms: [windows, linux, macos]
metadata:
  hermes:
    tags: [archive, notes, memory, topics]
---

# Topic shelf

A flat folder of one Markdown note per topic, plus a generated index and a
ranked search script. The archive is the durable, user-readable copy of a
discussion; a semantic memory tool (e.g. Hindsight), when available, is an
optional recall layer on top. Write note bodies in the user's language; keep
front matter keys, section headings, scripts and this skill in English.

## When to Use

Use when the user asks to set aside / save the current topic ("set this topic
aside", "save this"), asks to resume or recall a saved topic ("resume topic X",
"let's go back to X", "what did we say about X"), asks to close a finished
topic ("close topic X", "this is done", "we will not need this anymore") or
to reopen a closed one, or when a new durable topic should be recorded
outside the chat. Trigger phrases depend on the user's language: match the
intent, not the exact words.

## Location

The shelf folder is `~/topic-shelf` by default. Resolve it in this order:

1. `TOPIC_ARCHIVE_DIR` environment variable, if set;
2. `~/topic-shelf` if it exists;
3. otherwise create `~/topic-shelf` yourself, copy `scripts/rebuild_index.py`
   and `scripts/search_topics.py` from this skill's folder into it, and tell
   the user where the shelf was created. Never ask the user to choose the
   location; `TOPIC_ARCHIVE_DIR` is the escape hatch for a custom path.

On every use, if the scripts are missing from the shelf folder, copy them
from this skill's folder; if they differ from the skill's copies, replace
them.

Inside the folder:

- one note per topic, flat (no subfolders), filename = topic name, e.g. `Trip 2027.md`
- `index.md` — generated; never edit by hand
- `rebuild_index.py` — regenerates the index: run `python3 rebuild_index.py`
  from inside the archive folder
- `search_topics.py` — ranked keyword search over every note: run
  `python3 search_topics.py <keywords>` from inside the archive folder

Run the scripts with `python3`; on Windows use `python` instead.

## Note format

Every note starts with front matter (keys in English, values in the user's
language, except `status`):

```
---
title: Topic name
updated: 2026-12-19
status: open
aliases: synonym one, synonym two
summary: One line: what the topic is and what the note answers.
tags: tag1, tag2
---
```

- `status`: `open` or `closed`. A topic is `closed` only when finished or
  abandoned; say so when closing it, and set it back to `open` if revived.
- `aliases`: synonyms and likely rephrasings of the topic, comma-separated.
  This is what makes recall work when the user's wording differs from the
  title. When the user recalls a topic with a new wording, add it to aliases.
- `summary`: one line only; it is what the index shows.

Body: these four sections are the contract, in this order (extra sections are
allowed between them):

```
# <Title>

## Decisions
...what was decided, with dates...

## Open points
...what remains to be done or verified...

## Sources
...sources, links, file paths...

## History
- 2026-12-19: note created.
...one line per meaningful change: date + what changed...
```

Two content rules:

- Never delete a decision: when one changes, mark the old bullet
  `(superseded YYYY-MM-DD)` and add the new dated bullet below it, so the
  note tells how the decision evolved.
- A resolved open point leaves `## Open points`: record the resolution in
  `## Decisions` or `## History` with the date. Do not leave checkboxes or
  strikethroughs behind (the index script ignores them anyway, but the note
  should stay clean).

Dates ISO. Keep facts, figures, decisions, sources and open points; do not
copy the whole chat.

## Workflow: save a topic

1. Check whether a note already exists: list the `.md` files in the
   archive folder and search the topic keywords in `index.md` and in the
   notes' front matter (`aliases`, `summary`) with your file-search tool
   (in Hermes: `search_files`). If a note covers the same topic, update it
   (read it first, then patch); do not create a duplicate.
2. Write or update the note with your file-writing tool (in Hermes:
   `write_file` or `patch`): bump `updated`, keep `status` truthful, and
   add a one-line entry to `## History`. If the
   note is large, read only the sections you need to update (plus
   `## History`) instead of the whole file.
3. Run `rebuild_index.py` so `index.md` matches; read the warnings it prints
   and fix the note before moving on.
4. If a semantic memory tool is available (in Hermes: `hindsight_retain`),
   store the CURRENT 2-4 line summary naming the note file and folder -
   also after every update, so memory never keeps a stale summary. If none is available, skip
   this step: the note and the index are the source of truth.
5. Reply with the note path and one-line summary.

## Workflow: recall a topic

1. Search in this order (cheap to expensive):
   - `python3 search_topics.py <keywords>` in the archive folder (on
     Windows: `python`) — ranked matches over title, aliases, tags,
     summary, filename and body, accents normalized; add `-m` to also get
     the matching sections with line ranges;
   - search the archive folder's file names for `*<keyword>*` with your
     file-search tool (in Hermes: `search_files`);
   - search the index content for `<keyword>` with your content-search
     tool (in Hermes: `search_files`); never read the whole index when it
     grows, search it;
   - search the content of the folder's `.md` files (body text and front
     matter, `aliases` included);
   - if every keyword search above fails and `index.md` is small (< ~200
     lines), read it fully and match the request against titles and
     summaries yourself (semantic match by the agent); if the index is
     larger, ask the user for a better keyword instead of guessing;
   - a semantic memory tool with the topic and description (in Hermes:
     `hindsight_recall`) — optional fallback when the user's wording
     differs; skip if the agent has no semantic memory tool, the local
     search covers name and aliases;
   - last resort: search past conversations with your session-history
     tool (in Hermes: `session_search`).
2. If several notes match, prefer `status: open`; list titles and summaries
   and ask which one when still ambiguous.
3. Read the chosen note surgically:
   - map its sections, e.g. `grep -n "^## " <file>` or your platform's
     equivalent text tool (a few lines of output);
   - read the front matter plus only the sections that answer the question,
     e.g. `sed -n 'START,ENDp' <file>` with the line ranges from
     `search_topics.py -m` or from the section map;
   - read the whole note with your file-reading tool (in Hermes:
     `read_file`) only when it is small (< ~200 lines) or the question
     genuinely needs everything;
   - cite the file name. Answer "what changed?" from `## History` only.
4. If nothing exists, say so plainly; do not invent.

## Workflow: close or reopen a topic

1. Find the note (same search as recall).
2. Set `status: closed` (or back to `open`), bump `updated`, and add a
   one-line `## History` entry saying why.
3. Run `rebuild_index.py`; reply with the new status.

## Proactive suggestion ("shall I set this aside?")

When the discussion has produced concrete durable value - decisions made,
figures gathered, a plan formed, the kind of content that belongs in a
note - you may propose saving it. Rules:

- Ask at a natural pause, never mid-flow: one line naming the topic, e.g.
  "Shall I set this aside as <topic>?" Never a panel, never a list.
- At most once per topic per session. A "no" or no answer closes the
  topic for the session: do not ask again.
- Never for software projects whose repository owns the documentation.
- If a note for the topic already exists, propose an update instead
  ("Shall I update <note>?"); skip if the note was already updated during
  this session.
- The save itself follows the normal save workflow and happens ONLY after
  an explicit yes. Never write without it.

## Rules

- Never rename or delete notes without asking.
- Never create subfolders or tag taxonomies; keep it flat.
- Keep `updated` truthful: change it only when content changed.
- Keep `status` truthful: `open` while the topic is alive, `closed` only when
  finished or abandoned.
- Keep scripts, this skill, generated index text and controlled values
  (`status`) in English; write note bodies and free-form front matter values
  in the user's language.
- Act on the index script's warnings: it flags malformed notes, possible
  duplicates (merge them after asking) and stale open notes (not updated in
  180+ days: review or re-date them).
- The index shows each note's open-point count: top-level bullets in
  `## Open points` (indented sub-bullets are details, not points), ignoring
  checked-off (`- [x]`), struck-through (`~~...~~`) and fully-parenthesized
  placeholder lines.
- Do not write into this archive for software projects whose repository
  already owns the documentation.
- The skill ships no user data: the folder is configurable and notes stay on
  the user's machine. Safe to share the skill, the scripts and an empty
  template with others.
