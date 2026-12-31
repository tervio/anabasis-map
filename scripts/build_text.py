#!/usr/bin/env python3
"""Build dist/anabasis.html: the Anabasis in Dakyns' translation, from
data/anabasis_dakyns.json.

Every book, chapter, paragraph and section mark is anchored (ids "1", "1.2",
"1.2.6", "1.2.6b"; see common.chapter_anchors), the section numbers sit in the
margin, and Dakyns' footnotes stand beside the paragraph that cites them. When a
name index is loaded (Wave 3), place names are linked to the map. Importable
(build(ctx) returns the page) and runnable on its own:

    python3 scripts/build_text.py
"""

import collections
import re
import sys

import common
from common import esc

ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
RE_FN = re.compile(r"\((\d+)\)")
RE_BRACES = re.compile(r"\{([^{}]*)\}")

CSS = """
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{
  margin:0;background:var(--ground);color:var(--ink);
  font-family:Spectral,Georgia,serif;font-size:22px;line-height:1.55;
  -webkit-font-smoothing:antialiased;
  --gutter:70px;   /* the section numbers' column, left of the text */
}
a{color:var(--coast);text-decoration:none}
a:hover{text-decoration:underline}
.page{display:grid;grid-template-columns:310px minmax(0,1fr);min-height:100vh}
nav.toc{
  position:sticky;top:0;height:100vh;overflow-y:auto;padding:22px 18px 40px;
  border-right:1px solid var(--edge);background:var(--panel);
  font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:17.5px;
}
nav.toc h1{font-family:Spectral,Georgia,serif;font-weight:400;font-size:28.5px;line-height:1.1;margin:0 0 4px}
nav.toc .by{color:var(--ink-dim);margin:0 0 16px;font-size:17px}
nav.toc ol{list-style:none;margin:0;padding:0}
nav.toc>ol>li{margin:0 0 10px}
nav.toc .bk{display:block;font-weight:600;color:var(--ink);margin-bottom:3px}
nav.toc .ch{display:flex;flex-wrap:wrap;gap:2px 6px}
nav.toc .ch a{color:var(--ink-dim);padding:0 3px;min-width:1.6em;text-align:center;border-radius:2px}
nav.toc .ch a:hover{background:color-mix(in srgb,var(--coast) 16%,transparent);text-decoration:none;color:var(--ink)}
nav.toc .links{margin-top:18px;padding-top:14px;border-top:1px solid var(--edge);display:flex;flex-direction:column;gap:4px}
nav.toc .links a{color:var(--ink-dim)}
main{padding:36px 40px 120px;max-width:1180px}
.front{max-width:calc(var(--measure) + var(--gutter));margin:0 0 44px;font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:18px;color:var(--ink-dim)}
.front p{margin:0 0 8px}
h2.book{
  font-weight:400;font-size:39px;letter-spacing:.02em;margin:64px 0 6px;padding-top:14px;
  border-top:1px solid var(--edge);color:var(--ink);
}
h2.book:first-of-type{margin-top:0;border-top:0;padding-top:0}
h2 small,h3 small{font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:16px;letter-spacing:.08em;color:var(--ink-dim);text-transform:uppercase;display:block;margin-bottom:2px}
h3.chapter{font-weight:500;font-size:27.5px;margin:44px 0 14px;color:var(--ink)}
.preamble{max-width:calc(var(--measure) + var(--gutter));color:var(--ink-dim);font-style:italic;margin:0 0 20px}
.para{display:grid;grid-template-columns:minmax(0,calc(var(--measure) + var(--gutter))) clamp(200px,calc(100vw - 1140px),350px);column-gap:36px;align-items:start;margin:0 0 1.1em}
.para p{margin:0;position:relative;padding-left:var(--gutter);text-indent:0}
.sec{
  position:absolute;left:0;width:2.6em;text-align:right;
  font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:15.5px;
  color:var(--route);font-variant-numeric:tabular-nums;line-height:1.55;padding-top:.28em;
  user-select:none;
}
.sec:target,.sec.hit{color:var(--sel)}
p:target{background:color-mix(in srgb,var(--route) 14%,transparent);border-radius:2px;
  box-shadow:0 0 0 6px color-mix(in srgb,var(--route) 14%,transparent)}
.sec:target::before{content:"";position:absolute;left:3em;right:-.6em;top:0;height:1.55em;
  border-left:2px solid var(--route);pointer-events:none}
sup.fn{font-size:.72em;line-height:0;vertical-align:.45em;font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif}
sup.fn a{color:var(--route)}
aside.notes{
  font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:17px;line-height:1.45;
  color:var(--ink-dim);padding-top:.35em;
}
aside.notes p{margin:0 0 .6em;padding-left:1.8em;text-indent:-1.8em}
aside.notes p:target{color:var(--ink)}
aside.notes .n{color:var(--route);display:inline-block;width:1.8em;text-indent:0}
aside.notes p.ep .n{color:var(--episode)}
aside.notes p.ep a{color:var(--ink)}
aside.notes p.ep a:hover{color:var(--coast)}
a.place{color:inherit;border-bottom:1px dotted var(--coast)}
a.place:hover{color:var(--coast);text-decoration:none;border-bottom-style:solid}
/* the right margin (docs/DECISIONS.md): hyphens everywhere, justified only where the column
   is wide enough (about 600 px) for the word gaps to stay even; notes and lists ragged */
.para p,.preamble,.front p{-webkit-hyphens:auto;hyphens:auto;hyphenate-limit-chars:7 3 4;text-wrap:pretty}
.front code{-webkit-hyphens:manual;hyphens:manual}
aside.notes p{-webkit-hyphens:manual;hyphens:manual;text-align:left}
@media (min-width:1065px),(min-width:690px) and (max-width:900px){.para>p,.preamble,.front p{text-align:justify}}
/* no room for the notes beside a full column: they stand under their paragraph */
@media (max-width:1299px){
  .para{grid-template-columns:minmax(0,calc(var(--measure) + var(--gutter)))}
  aside.notes{padding:6px 0 0 var(--gutter)}
}
@media (max-width:900px){
  .page{grid-template-columns:1fr}
  nav.toc{position:static;height:auto;border-right:0;border-bottom:1px solid var(--edge)}
  main{padding:24px 16px 80px}
  .para{grid-template-columns:minmax(0,calc(var(--measure) + 2.6em))}
  .para p{padding-left:2.6em}
  .sec{width:2.1em}
  aside.notes{padding:6px 0 0 2.6em}
}
"""


def render_paragraph(text, marks, notes, links=()):
    """The inside of a <p>: the text escaped, with a section number span at every
    mark offset, footnote markers linked to the notes beside the paragraph, and
    (Wave 3) place names linked to the map.

    marks: [(section, id_or_None, offset)]; links: [(start, end, href, title)],
    non-overlapping, sorted. Section spans break the text where the sections begin,
    links at word boundaries; a section never begins inside a place name."""
    have = {n["n"] for n in notes}
    text = common.smart_quotes(text)
    cuts = sorted({0, len(text)} | {m[2] for m in marks} | {b for l in links for b in l[:2]})
    mark_at = {m[2]: m for m in marks}
    link_at = {l[0]: l for l in links}
    out = []
    open_link = None
    for a, b in zip(cuts, cuts[1:]):
        if a in mark_at:
            section, mid, _ = mark_at[a]
            attr = f' id="{esc(mid)}"' if mid else ""
            out.append(f'<span class="sec"{attr}>{section}</span>')
        if open_link and a >= open_link[1]:
            out.append("</a>")
            open_link = None
        if a in link_at:
            open_link = link_at[a]
            title = f' title="{esc(open_link[3])}"' if open_link[3] else ""
            out.append(f'<a class="place" href="{esc(open_link[2])}"{title}>')
        out.append(fn_markers(greek(esc(common.typographic(text[a:b]))), have))
    if open_link:
        out.append("</a>")
    return "".join(out)


def greek(html_text):
    """The Gutenberg transcriber's transliterations of Greek, in braces in the file,
    set in italics without the braces."""
    return RE_BRACES.sub(r'<i lang="grc-Latn">\1</i>', html_text)


def fn_markers(html_text, have):
    """Inline (n) markers become links when the paragraph carries note n."""
    def sub(m):
        n = int(m.group(1))
        if n not in have:
            return m.group(0)
        return f'<sup class="fn"><a href="#{{FN}}-{n}">({n})</a></sup>'
    return RE_FN.sub(sub, html_text)


class Annotator:
    """Finds place names in a paragraph from data/name_index.json and turns them into
    links to the map. Forms are matched case-sensitively at word boundaries, longest
    first; an ambiguous form is resolved to the one candidate with a mention in the
    book, else left unlinked and reported. Keeps the counts the name report needs."""

    def __init__(self, ctx):
        idx = ctx.name_index
        self.forms = dict(idx["forms"])
        self.ambiguous = {f: list(ids) for f, ids in idx.get("ambiguous", {}).items()}
        self.ignore = set(idx.get("ignore", []))
        self.open = dict(idx.get("open", {}))
        self._caps = None
        self.by_id = ctx.by_id
        self.books = {pid: {m["book"] for m in p["mentions"]} for pid, p in self.by_id.items()}
        allforms = sorted(set(self.forms) | set(self.ambiguous), key=len, reverse=True)
        self.rx = re.compile(r"(?<![A-Za-z])(" + "|".join(re.escape(f) for f in allforms) + r")(?![A-Za-z])")
        self.linked = collections.Counter()      # place id -> occurrences linked
        self.linked_forms = collections.Counter()
        self.unresolved = []                     # (form, citation, candidates)

    def links(self, book, cite, text):
        out = []
        for m in self.rx.finditer(text):
            form = m.group(1)
            pid = self.forms.get(form)
            if pid is None:
                cands = [c for c in self.ambiguous[form] if book in self.books[c]]
                if len(cands) != 1:
                    self.unresolved.append((form, cite, self.ambiguous[form]))
                    continue
                pid = cands[0]
            self.linked[pid] += 1
            self.linked_forms[form] += 1
            out.append((m.start(), m.end(), f"{common.OUTPUTS['map']}#{pid}", self.by_id[pid]["name"]))
        return out

    def capitals(self, text_doc):
        """Every capitalised word of the text with its count and first citations, and
        the set of words that also occur in lower case. Computed once."""
        if self._caps is not None:
            return self._caps
        caps, lower = collections.Counter(), set()
        where = collections.defaultdict(list)
        ti = TextIndexRef.index
        for b in text_doc["books"]:
            for c in b["chapters"]:
                anchors = ti.anchors[(b["n"], c["n"])]
                for p, (pid, _) in zip(c["paragraphs"], anchors):
                    for w in re.findall(r"[A-Za-z]+(?:-[A-Za-z]+)*", p["text"]):
                        if w[0].isupper():
                            caps[w] += 1
                            if len(where[w]) < 3 and pid not in where[w]:
                                where[w].append(pid)
                        else:
                            lower.add(w.lower())
        self._caps = (caps, where, lower)
        return self._caps

    def unmatched(self, text_doc):
        """Capitalised words that never occur in lower case, were never linked, and are
        neither ignored nor an open question: what a human should look at.
        {word: (count, [citations])}"""
        caps, where, lower = self.capitals(text_doc)
        linked_words = set()
        for f in self.linked_forms:
            linked_words.update(f.split())
        return {w: (n, where[w]) for w, n in caps.items()
                if w.lower() not in lower and w not in linked_words and w not in self.ignore and w not in self.open}

    def open_questions(self, text_doc):
        """The index's open words with their counts, citations and notes.
        {word: (count, [citations], note)}; a count of 0 means the word no longer occurs."""
        caps, where, _ = self.capitals(text_doc)
        return {w: (caps.get(w, 0), where.get(w, []), note) for w, note in self.open.items()}

    def stale(self, text_doc):
        """Ignore and open entries that no longer occur capitalised in the text."""
        caps, _, _ = self.capitals(text_doc)
        return sorted(w for w in self.ignore | set(self.open) if not caps.get(w))


class TextIndexRef:
    index = None


def build(ctx):
    doc = ctx.text
    meta = doc["meta"]
    TextIndexRef.index = ctx.text_index
    cross = getattr(ctx, "cross_links", False)
    annotator = Annotator(ctx) if (cross and ctx.name_index) else None
    ctx.annotator = annotator

    # the episodes (Wave 10, Phase 3): each noted beside the paragraph where its first
    # citation lands, linked to it on the map
    ep_at = collections.defaultdict(list)
    if cross and ctx.episodes:
        for e in ctx.episodes["episodes"]:
            ep_at[ctx.text_index.resolve(e["refs"][0])].append(e)
    toc = []
    body = []
    for b in doc["books"]:
        bn = b["n"]
        toc.append(f'<li><a class="bk" href="#{bn}">Book {ROMAN[bn]}</a><div class="ch">'
                   + "".join(f'<a href="#{bn}.{c["n"]}" title="Book {ROMAN[bn]}, chapter {ROMAN[c["n"]]}">{ROMAN[c["n"]]}</a>'
                             for c in b["chapters"])
                   + "</div></li>")
        body.append(f'<h2 class="book" id="{bn}"><small>Xenophon, Anabasis</small>Book {ROMAN[bn]}</h2>')
        for pre in b.get("preamble", []):
            body.append(f'<p class="preamble">{greek(esc(common.prose(pre)))}</p>')
        for c in b["chapters"]:
            cn = c["n"]
            cid = f"{bn}.{cn}"
            body.append(f'<h3 class="chapter" id="{cid}"><small>Book {ROMAN[bn]}</small>Chapter {ROMAN[cn]}</h3>')
            anchors = ctx.text_index.anchors[(bn, cn)]
            for p, (pid, marks) in zip(c["paragraphs"], anchors):
                # the first-line mark shares the paragraph's id: no second id for it
                spans = [(s, (None if off == 0 and pid == mid else mid), off) for s, mid, off in marks]
                links = annotator.links(bn, pid, p["text"]) if annotator else ()
                inner = render_paragraph(p["text"], spans, p["notes"], links)
                inner = inner.replace("{FN}", f"fn-{cid}")
                body.append(f'<div class="para"><p id="{pid}">{inner}</p>')
                eps = [e for a in dict.fromkeys([pid] + [mid for _, mid, _ in marks]) for e in ep_at.get(a, [])]
                if p["notes"] or eps:
                    body.append('<aside class="notes">' + "".join(
                        f'<p class="ep"><span class="n">◆</span><a href="{common.OUTPUTS["map"]}#ep-{esc(e["id"])}" '
                        f'title="This episode on the map">{esc(e["n"])} {esc(e["title"])}</a></p>' for e in eps) + "".join(
                        f'<p id="fn-{cid}-{n["n"]}"><span class="n">({n["n"]})</span>{greek(esc(common.prose(n["text"])))}</p>'
                        for n in p["notes"]) + "</aside>")
                body.append("</div>")

    counts = meta["counts"]
    links = ""
    if cross:
        links = (f'<div class="links"><a href="{common.OUTPUTS["map"]}">The interactive map</a>'
                 f'<a href="{common.OUTPUTS["svg"]}">The map as an SVG</a>'
                 f'<a href="{common.OUTPUTS["provenance"]}">Where the coordinates come from</a>'
                 f'<a href="{common.OUTPUTS["index"]}">About this set</a></div>')
    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Xenophon, Anabasis: the text</title>
<meta name="description" content="The Anabasis of Xenophon in H. G. Dakyns' translation, every paragraph and section anchored, place names linked to the map.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{common.FONTS}" rel="stylesheet">
<style>
{common.theme_css()}
{CSS.strip()}
</style>
</head>
<body>
<div class="page">
<nav class="toc" aria-label="Contents">
<h1>Anabasis</h1>
<p class="by">Xenophon, translated by H. G. Dakyns</p>
<ol>
{"".join(toc)}
</ol>
{links}
</nav>
<main>
<div class="front">
<p>The text is H. G. Dakyns' translation of the <i>Anabasis</i> (1890s), as digitised by Project Gutenberg
({esc(meta['source'])}, public domain). The numbers in the margin are the section numbers of the
standard reference system, printed where each section begins; the anchors on this page follow them,
so that <code>#1.2.6</code> lands on Book I, chapter 2, section 6. The Gutenberg file prints each number beside
a nearby line, often a line or two after the section begins; here each stands at the words the section begins
with, placed by comparison with Brownson's Loeb translation, and the transcription's evident misprints are corrected.
Footnotes are Dakyns' own, numbered by chapter; the Greek in them is given in the Gutenberg transcriber's
transliteration, in italics.{" Place names are linked to the map: a dotted underline marks one." if annotator else ""}{" A diamond in the margin marks where an episode of the story begins, with its number, and links to it on the map." if ep_at else ""}</p>
<p>{counts['books']} books, {counts['chapters']} chapters, {counts['paragraphs']} paragraphs, {counts['section_marks']} section marks, {counts['footnotes']} footnotes.</p>
</div>
"""
    tail = """
</main>
</div>
</body>
</html>
"""
    return head + "\n".join(body) + tail


def main():
    ctx = common.load_context()
    out = common.DIST / common.OUTPUTS["text"]
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(ctx), encoding="utf-8")
    print(f"built {out.relative_to(common.ROOT)}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
