# topic-shelf

**Too many chats, and you can't remember what you decided? Ask your agent.**

After a few months with an AI assistant you end up with dozens of chats with
vague titles. To find out "what did we decide about X?" you have to reopen
them one by one.

topic-shelf is an [Agent Skill](https://agentskills.io) that gives your agent
a shelf of topics: one plain Markdown note per topic, with the decisions, the
open points, the sources and the history. You ask, the agent answers from the
note, not from a conversation you have to reread.

```
You:    What did we decide about the trip to Japan?
Agent:  From "Trip 2027.md": flights booked for 3-17 April, budget 4,000 CHF,
        Kyoto ryokan still to choose (open point).
```

## Why not just "agent memory"?

Most memory skills store loose facts for the agent. topic-shelf is an archive
of **topics**, built for you to read too:

- **One note per topic** with four fixed sections: Decisions, Open points,
  Sources, History. Every topic resumes already in order.
- **Open / closed status**, so finished topics stay out of the way.
- **Aliases**: recall works even when you use different words than the title.
- **Open points counted in the index**: "what's still pending?" is answered
  by the index alone.
- **Your files, on your disk**: readable and editable without any agent, and
  the same shelf works with every agent you use.
- **Cheap on tokens**: the agent searches first, then reads only the sections
  it needs.

## What you can say

Match the intent, in any language:

| You say | The agent |
|---|---|
| "Set this aside" / "Save this topic" | writes or updates the note |
| "Let's resume the trip" / "What did we say about X?" | finds the note and answers from it |
| "What topics do I have?" | reads the index |
| "Close this topic" / "Reopen X" | changes its status |

When a discussion reaches concrete decisions, the agent may ask once:
*"Shall I set this aside as <topic>?"* It saves only after an explicit yes.

## What a note looks like

```markdown
---
title: Trip 2027
updated: 2026-12-19
status: open
aliases: Japan trip, holiday April
summary: Two weeks in Japan in April 2027: flights, budget, lodging.
tags: travel
---

# Trip 2027

## Decisions
- 2026-12-10: flights booked, 3-17 April.
- 2026-12-10: budget 3,000 CHF. (superseded 2026-12-19)
- 2026-12-19: budget 4,000 CHF.

## Open points
- Choose the ryokan in Kyoto.

## Sources
- Booking confirmation: ~/Documents/flights-2027.pdf

## History
- 2026-12-10: note created.
- 2026-12-19: budget added.
```

Write note bodies in your own language; keep the keys, the section headings
and `status` in English.

## Install

topic-shelf follows the open [Agent Skills](https://agentskills.io) format, so
it works with any agent that reads `SKILL.md` files (Hermes Agent, Claude Code,
Codex, Cursor, GitHub Copilot and others).

Copy the `topic-shelf` folder into your agent's skills folder, for example:

| Agent | Folder |
|---|---|
| Hermes Agent | `~/.hermes/skills/topic-shelf` (on Windows: `%LOCALAPPDATA%\hermes\skills\topic-shelf`) |
| Claude Code | `~/.claude/skills/topic-shelf` |
| Others | see your agent's documentation on skills |

**Requirements:** Python 3, standard library only — `python3` on Linux/Mac,
`python` on Windows. No other dependencies.

## Where the notes live

By default in `~/topic-shelf`, created on first use. To use another folder,
set the `TOPIC_ARCHIVE_DIR` environment variable.

```
~/topic-shelf/
├── Trip 2027.md
├── New car.md
├── index.md            # generated, do not edit
├── rebuild_index.py    # regenerates the index and checks the notes
└── search_topics.py    # ranked keyword search
```

The index script also warns about malformed notes, possible duplicates and
open topics not touched for 180 days.

Open the folder with any Markdown editor (Obsidian, VS Code, ...): the notes
are plain files you can read and edit by hand - only `index.md` is off-limits.

## Privacy

The skill ships no data. Your notes stay on your machine; nothing is sent
anywhere by the skill itself.

## Not for

Software projects whose repository already holds the documentation: keep
those docs in the repo.

## License

MIT — see `LICENSE`.
