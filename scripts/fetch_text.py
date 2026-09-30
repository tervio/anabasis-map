#!/usr/bin/env python3
"""Parse the Project Gutenberg text of Dakyns' Anabasis into data/anabasis_dakyns.json.

The raw file, data/raw/pg1170.txt, is committed; this script reads it and touches the
network only with --download, when the raw file is missing or you ask for a fresh copy.
The structured output is what scripts/build_text.py renders and what Wave 2's citations
are checked against, so its shape is fixed by docs/ROADMAP.md:

    {"meta": {...}, "books": [{"n": 1, "preamble": [...], "chapters": [{"n": 1, "paragraphs": [
        {"section": 1, "marks": [[1, 0], [5, 812]], "text": "...", "notes": [{"n": 1, "text": "..."}]}
    ]}]}]}

What the parser sees in the Gutenberg file:

  * "BOOK I" .. "BOOK VII" at column 0; a roman numeral alone on a line for a chapter.
  * Books II-VII open with an indented paragraph in parentheses, Dakyns' recap of the
    story so far. It is kept as the book's `preamble`, not as a chapter paragraph.
  * Paragraphs are blocks of unindented wrapped lines separated by blank lines.
  * The section numbers of the standard reference system are printed in the right
    margin, at the end of the line on which the section begins. Only about a fifth of
    paragraphs carry one on their first line; most sit mid-paragraph, and some
    paragraphs carry several. Every one is kept in `marks` as [section, offset], the
    offset being the character position in `text` of the start of the line it was
    printed on. `section` repeats the first mark when it sits on the first line, and is
    null otherwise. The build anchors every mark, so a citation lands on the line where
    its section begins, not merely the paragraph.
  * Dakyns' footnotes are blocks that start " (n) " and continue with indented lines,
    placed after the paragraph that refers to them with an inline "(n)". They are
    attached to that paragraph and keep his per-chapter numbering.
  * Text in braces is the Gutenberg preparer's transliteration of Greek words.

    python3 scripts/fetch_text.py               # parse the committed raw file
    python3 scripts/fetch_text.py --download    # fetch the raw file first, then parse
"""

import argparse
import hashlib
import json
import pathlib
import re
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "pg1170.txt"
OUT = ROOT / "data" / "anabasis_dakyns.json"

EBOOK = 1170
URL = f"https://www.gutenberg.org/cache/epub/{EBOOK}/pg{EBOOK}.txt"
FETCHED = "2026-09-30"   # the date the committed raw file was downloaded

RE_START = re.compile(r"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK")
RE_END = re.compile(r"^\*\*\* END OF THE PROJECT GUTENBERG EBOOK")
RE_BOOK = re.compile(r"^BOOK ([IVX]+)\s*$")
RE_CHAPTER = re.compile(r"^\s*([IVX]+)\.?\s*$")
RE_NOTE = re.compile(r"^ \((\d+)\) (.*)$")
RE_MARGIN = re.compile(r"^(.*\S) {2,}(\d+)\s*$")

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50}


def roman(s):
    total = 0
    for i, ch in enumerate(s):
        v = ROMAN[ch]
        if i + 1 < len(s) and ROMAN[s[i + 1]] > v:
            total -= v
        else:
            total += v
    return total


def download(dest):
    print("fetching", URL, file=sys.stderr)
    req = urllib.request.Request(URL, headers={"User-Agent": "anabasis-map fetch_text.py"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def body_lines(text):
    """The lines between the Gutenberg start and end markers, from the first BOOK
    heading on. The header, the dedication and the preparer's note are dropped."""
    lines = [l.rstrip("\r") for l in text.split("\n")]
    start = next(i for i, l in enumerate(lines) if RE_START.match(l))
    end = next(i for i, l in enumerate(lines) if RE_END.match(l))
    lines = lines[start + 1:end]
    first = next(i for i, l in enumerate(lines) if RE_BOOK.match(l))
    return lines[first:]


def blocks(lines):
    """Blank-line separated blocks, each a list of non-blank lines."""
    out, cur = [], []
    for l in lines:
        if l.strip():
            cur.append(l)
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def paragraph(block):
    """A body paragraph: join the wrapped lines, pull the marginal numbers out."""
    marks, pieces, offset = [], [], 0
    for i, line in enumerate(block):
        m = RE_MARGIN.match(line)
        if m:
            line = m.group(1)
            marks.append([int(m.group(2)), offset])
        piece = line.strip()
        pieces.append(piece)
        offset += len(piece) + 1
    text = " ".join(pieces)
    section = marks[0][0] if marks and marks[0][1] == 0 else None
    return {"section": section, "marks": marks, "text": text, "notes": []}


def note(block):
    m = RE_NOTE.match(block[0])
    pieces = [m.group(2).strip()] + [l.strip() for l in block[1:]]
    return {"n": int(m.group(1)), "text": " ".join(pieces)}


def parse(text):
    books, warnings = [], []
    book = chapter = None
    for block in blocks(body_lines(text)):
        first = block[0]
        m = RE_BOOK.match(first)
        if m and len(block) == 1:
            book = {"n": roman(m.group(1)), "preamble": [], "chapters": []}
            books.append(book)
            chapter = None
            continue
        m = RE_CHAPTER.match(first)
        if m and len(block) == 1 and book is not None:
            chapter = {"n": roman(m.group(1)), "paragraphs": []}
            book["chapters"].append(chapter)
            continue
        if RE_NOTE.match(first):
            n = note(block)
            paras = chapter["paragraphs"] if chapter else []
            marker = f"({n['n']})"
            home = next((p for p in reversed(paras) if marker in p["text"]), None)
            if home is None:
                warnings.append(f"book {book['n']} ch {chapter['n'] if chapter else '-'}: "
                                f"note ({n['n']}) has no paragraph citing it; attached to the last")
                home = paras[-1]
            home["notes"].append(n)
            continue
        if chapter is None:
            # indented, in parentheses: Dakyns' recap at the head of books II-VII
            book["preamble"].append(" ".join(l.strip() for l in block))
            continue
        chapter["paragraphs"].append(paragraph(block))
    return books, warnings


def check(books):
    """Structural problems: numbering out of order, marks not increasing."""
    problems = []
    if [b["n"] for b in books] != list(range(1, len(books) + 1)):
        problems.append(f"books numbered {[b['n'] for b in books]}")
    for b in books:
        ns = [c["n"] for c in b["chapters"]]
        if ns != list(range(1, len(ns) + 1)):
            problems.append(f"book {b['n']}: chapters numbered {ns}")
        for c in b["chapters"]:
            secs = [s for p in c["paragraphs"] for s, _ in p["marks"]]
            if secs != sorted(secs) or len(secs) != len(set(secs)):
                problems.append(f"book {b['n']} ch {c['n']}: sections out of order {secs}")
            if not secs or secs[0] != 1:
                problems.append(f"book {b['n']} ch {c['n']}: no section 1 mark")
            notes = [n["n"] for p in c["paragraphs"] for n in p["notes"]]
            if notes != list(range(1, len(notes) + 1)):
                problems.append(f"book {b['n']} ch {c['n']}: notes numbered {notes}")
    return problems


def counts(books):
    paras = [p for b in books for c in b["chapters"] for p in c["paragraphs"]]
    return {
        "books": len(books),
        "chapters": sum(len(b["chapters"]) for b in books),
        "paragraphs": len(paras),
        "section_marks": sum(len(p["marks"]) for p in paras),
        "footnotes": sum(len(p["notes"]) for p in paras),
        "words": sum(len(p["text"].split()) for p in paras),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--download", action="store_true", help="fetch the raw file from Project Gutenberg first")
    ap.add_argument("--raw", type=pathlib.Path, default=RAW)
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    args = ap.parse_args()

    if args.download or not args.raw.exists():
        download(args.raw)
    raw = args.raw.read_bytes()
    books, warnings = parse(raw.decode("utf-8"))
    for w in warnings:
        print("warning:", w, file=sys.stderr)
    problems = check(books)
    if problems:
        print(f"{len(problems)} problem(s):", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
        return 1

    doc = {
        "meta": {
            "title": "Anabasis",
            "author": "Xenophon",
            "translator": "H. G. Dakyns",
            "source": f"Project Gutenberg eBook #{EBOOK}, plain text",
            "source_url": URL,
            "fetched": FETCHED,
            "raw_file": str(args.raw.relative_to(ROOT)) if args.raw.is_relative_to(ROOT) else str(args.raw),
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "license": "The translation is in the public domain. The Project Gutenberg header and "
                       "footer are stripped and the Project Gutenberg trademark is not used.",
            "notes": [
                "Section numbers are the marginal numbers of the Gutenberg text, kept in `marks` "
                "as [section, character offset in `text` of the line the number was printed on]. "
                "`section` repeats the first mark only when it is on the paragraph's first line.",
                "Footnotes are Dakyns', numbered per chapter, attached to the paragraph that "
                "cites them with an inline (n).",
                "Words in braces are the Gutenberg preparer's transliterations of Greek.",
                "Books II-VII open with Dakyns' recap of the story so far, kept as `preamble`.",
            ],
            "counts": counts(books),
        },
        "books": books,
    }
    args.out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
    c = doc["meta"]["counts"]
    print(f"wrote {args.out.relative_to(ROOT) if args.out.is_relative_to(ROOT) else args.out}  "
          f"{c['books']} books, {c['chapters']} chapters, {c['paragraphs']} paragraphs, "
          f"{c['section_marks']} section marks, {c['footnotes']} footnotes, {c['words']} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
