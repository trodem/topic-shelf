#!/usr/bin/env python3
"""Rebuild index.md from the front matter of every note in this folder.

Note format (at top of file):

---
title: Name of the topic
updated: YYYY-MM-DD
status: open | closed
aliases: comma, separated synonyms
summary: One line describing the topic.
tags: tag1, tag2
---

Run:  python3 rebuild_index.py  (on Windows: python)

Problems (missing front matter, missing title/updated/summary, non-ISO date,
unknown status, possible duplicate notes, stale open notes) are printed as
WARNING lines on stderr; the index is still written so no note silently
disappears.
"""
import os
import re
import sys
import unicodedata
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "index.md")
REQUIRED = ("title", "updated", "summary")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
STATUSES = ("open", "closed")
# Warn about open notes not updated for longer than this.
STALE_DAYS = 180
# Warn when two notes share more than this fraction of their distinctive
# title/alias tokens (a token is distinctive when it appears in at most
# 2 notes, so generic words shared by many notes never trigger).
DUPLICATE_RATIO = 0.5


def count_open_points(lines):
    """Count open top-level bullets in the '## Open points' section
    (indented sub-bullets are details of a point, not points). A bullet does
    not count when it is checked off (- [x]), struck through (~~...~~) or a
    placeholder (content entirely in parentheses)."""
    total = 0
    in_section = False
    for line in lines:
        if line.startswith("## "):
            in_section = line.strip() == "## Open points"
            continue
        if not in_section:
            continue
        if not line.startswith(("- ", "* ")):
            continue
        text = line[2:].strip()
        if text.startswith("["):
            if text[:3].lower() == "[x]":
                continue
            if text[:3] == "[ ]":
                text = text[3:].strip()
        if not text:
            continue
        if text.startswith("(") and text.endswith(")"):
            continue
        if text.startswith("~~") and text.endswith("~~"):
            continue
        total += 1
    return total


def tokenize(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).split()


def parse_front_matter(text):
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip().lower()] = val.strip()
    return meta


def check(name, meta, warnings, today):
    if meta is None:
        warnings.append(f"{name}: missing or invalid front matter")
        return
    for key in REQUIRED:
        if not meta.get(key):
            warnings.append(f"{name}: missing required field '{key}'")
    upd = meta.get("updated", "")
    if upd and not DATE_RE.match(upd):
        warnings.append(f"{name}: 'updated' is not an ISO date (YYYY-MM-DD): {upd}")
    status = meta.get("status")
    if status and status not in STATUSES:
        warnings.append(f"{name}: unknown 'status': {status} (expected 'open' or 'closed')")
    if upd and DATE_RE.match(upd) and status != "closed":
        y, m, d = (int(x) for x in upd.split("-"))
        days = (today - date(y, m, d)).days
        if days > STALE_DAYS:
            warnings.append(f"{name}: not updated since {upd} ({days} days) - maybe review")


def check_duplicates(items, warnings):
    """items: [(file, title, aliases)]. Warn on identical normalized titles
    and on pairs sharing more than DUPLICATE_RATIO of their distinctive
    title/alias tokens."""
    sets = []
    df = {}
    for fname, title, aliases in items:
        toks = set(tokenize(f"{title} {aliases}"))
        sets.append((fname, title, toks))
        for t in toks:
            df[t] = df.get(t, 0) + 1
    distinctive = {t for t, n in df.items() if n <= 2}
    norm_titles = {}
    for fname, title, toks in sets:
        key = " ".join(sorted(tokenize(title)))
        if key in norm_titles:
            warnings.append(f"duplicate title: '{title}' in {fname} and {norm_titles[key]}")
        else:
            norm_titles[key] = fname
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            f1, t1, s1 = sets[i]
            f2, t2, s2 = sets[j]
            a, b = s1 & distinctive, s2 & distinctive
            if not a or not b:
                continue
            shared = a & b
            if len(shared) / min(len(a), len(b)) > DUPLICATE_RATIO:
                warnings.append(
                    f"possible duplicate: '{t1}' ({f1}) ~ '{t2}' ({f2}) "
                    f"share: {', '.join(sorted(shared)[:5])}"
                )


def main():
    notes = []
    warnings = []
    items = []
    today = date.today()
    for name in sorted(os.listdir(HERE)):
        if not name.lower().endswith(".md") or name == "index.md":
            continue
        with open(os.path.join(HERE, name), "r", encoding="utf-8") as fh:
            note_text = fh.read()
        meta = parse_front_matter(note_text)
        check(name, meta, warnings, today)
        meta = meta or {}
        title = meta.get("title") or name[:-3]
        items.append((name, title, meta.get("aliases", "")))
        notes.append({
            "title": title,
            "summary": meta.get("summary", ""),
            "updated": meta.get("updated", ""),
            "status": meta.get("status", ""),
            "tags": meta.get("tags", ""),
            "open_points": count_open_points(note_text.splitlines()),
            "file": name,
        })
    check_duplicates(items, warnings)
    notes.sort(key=lambda n: (n["updated"], n["title"].lower()), reverse=True)
    topics = "topic" if len(notes) == 1 else "topics"
    lines = [
        "# Topic index",
        "",
        f"Regenerated by rebuild_index.py on {today.isoformat()} — {len(notes)} {topics}.",
        "Do not edit by hand: update the note header, then rerun the script.",
        "",
    ]
    for n in notes:
        parts = [f"- **{n['title']}**"]
        if n["summary"]:
            parts.append("— " + n["summary"])
        extras = []
        if n["status"]:
            extras.append(n["status"])
        if n["updated"]:
            extras.append(n["updated"])
        if n["open_points"]:
            extras.append(f"{n['open_points']} open point" + ("" if n["open_points"] == 1 else "s"))
        if n["tags"]:
            extras.append("tags: " + n["tags"])
        if extras:
            parts.append("(" + "; ".join(extras) + ")")
        parts.append("· file: " + n["file"])
        lines.append(" ".join(parts))
    lines.append("")
    with open(INDEX, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    for w in warnings:
        print(f"WARNING: {w}", file=sys.stderr)
    warn = f", {len(warnings)} warning" + ("" if len(warnings) == 1 else "s") if warnings else ""
    print(f"index.md regenerated: {len(notes)} {topics}{warn}")


if __name__ == "__main__":
    main()
