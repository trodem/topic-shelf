#!/usr/bin/env python3
"""Rank notes in this folder against a keyword query.

Standard library only. Searches title, aliases, tags, summary, filename and
body of every note; accents are normalized so accented and unaccented forms
match each other. Prints the best matches first.

Run:  python3 search_topics.py [-m] <keywords...>  (on Windows: python)
  -m, --matches   also print which sections of each note matched, with line
                  ranges, so the agent can read only those lines
"""
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
# Field weights: where a hit counts more.
WEIGHTS = {
    "title": 5,
    "aliases": 4,
    "filename": 3,
    "tags": 3,
    "summary": 2,
    "body": 1,
}
MAX_SECTIONS_SHOWN = 5


def normalize(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def tokenize(text):
    return normalize(text).split()


def parse_front_matter(text):
    """Return (meta, body, body_start); body_start is the 0-based line index
    where the body begins in the file."""
    m = re.match(r"^\ufeff?---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return {}, text, 0
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip().lower()] = val.strip()
    body_start = text[:m.end()].count("\n")
    return meta, text[m.end():], body_start


def field_tokens(meta, body, filename):
    return {
        "title": tokenize(meta.get("title", "")),
        "aliases": tokenize(meta.get("aliases", "")),
        "filename": tokenize(filename[:-3]),
        "tags": tokenize(meta.get("tags", "")),
        "summary": tokenize(meta.get("summary", "")),
        "body": tokenize(body),
    }


def score_note(query_tokens, fields):
    total = 0
    hits = []
    for field, weight in WEIGHTS.items():
        field_toks = fields[field]
        if not field_toks:
            continue
        matched = [q for q in query_tokens if q in field_toks]
        if matched:
            total += weight * len(matched)
            hits.append(field)
    return total, hits


def hit_sections(lines, body_start, query_tokens):
    """Return [(heading, start, end, hits)] for each section (## .. ######)
    of the body containing at least one query token. Lines are 1-based."""
    heads = [i for i in range(body_start, len(lines)) if re.match(r"^#{2,6} ", lines[i])]
    heads.append(len(lines))
    results = []
    for j in range(len(heads) - 1):
        start, end = heads[j], heads[j + 1]
        toks = set(tokenize(" ".join(lines[start:end])))
        hits = [q for q in query_tokens if q in toks]
        if hits:
            results.append((lines[start].strip(), start + 1, end, hits))
    return results


def main():
    args = sys.argv[1:]
    show_matches = any(a in ("-m", "--matches") for a in args)
    query = " ".join(a for a in args if not a.startswith("-"))
    if not query.strip():
        print("Usage: python3 search_topics.py [-m] <keywords...>  (use python on Windows)")
        return 0
    query_tokens = tokenize(query)
    results = []
    for name in sorted(os.listdir(HERE)):
        if not name.lower().endswith(".md") or name in ("index.md", "indice.md"):
            continue
        with open(os.path.join(HERE, name), "r", encoding="utf-8") as fh:
            text = fh.read()
        meta, body, body_start = parse_front_matter(text)
        score, hits = score_note(query_tokens, field_tokens(meta, body, name))
        if score > 0:
            title = meta.get("title") or name[:-3]
            status = meta.get("status", "")
            updated = meta.get("updated", "")
            sections = hit_sections(text.splitlines(), body_start, query_tokens) if show_matches else []
            results.append((score, title, status, updated, name, hits, sections))
    results.sort(key=lambda r: (-r[0], r[4].lower()))
    if not results:
        print(f"No matches for: {query}")
        return 0
    print(f"Matches for: {query}")
    for score, title, status, updated, name, hits, sections in results[:5]:
        extras = "; ".join(x for x in (status, updated) if x)
        line = f"  {score:>3}  {title} ({name}"
        if extras:
            line += f" [{extras}]"
        line += f") matched: {', '.join(hits)}"
        print(line)
        for heading, start, end, shits in sections[:MAX_SECTIONS_SHOWN]:
            print(f"      L{start}-{end}  {heading} (hits: {', '.join(shits)})")
        if len(sections) > MAX_SECTIONS_SHOWN:
            print(f"      ... and {len(sections) - MAX_SECTIONS_SHOWN} more sections")
    return 0


if __name__ == "__main__":
    sys.exit(main())
