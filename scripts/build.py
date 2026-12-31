#!/usr/bin/env python3
"""Build every output in dist/ from data/ and src/, validating everything first.

    python3 scripts/build.py          # validate, build all outputs, check links, write
    python3 scripts/build.py --check  # the same without writing dist/

The outputs (see docs/ROADMAP.md), each from its own scripts/build_<output>.py:

    dist/index.html          the interactive map        build_map.py
    dist/anabasis.html       the text, Dakyns            build_text.py
    dist/provenance.html     per-place sourcing          build_provenance.py
    dist/about.html          about the set, credits      (here)

It also writes docs/NAME_REPORT.md, the list of capitalised words in the text that
matched no place name, for a human to review (not with --check).

Standard library only; the network is never touched. data/geo.json comes from
scripts/fetch_geo.py and data/anabasis_dakyns.json from scripts/fetch_text.py, both
committed. The build fails on invalid data and on any link, in any output, whose
target does not exist. It also rewrites meta.counts in data/places.json,
data/episodes.json, data/provenance.json and data/reconstructions.json so the numbers
there cannot drift from the data.
"""

import re
import argparse
import json
import sys

import common
import build_map
import build_provenance
import build_text


NAME_REPORT = common.ROOT / "docs" / "NAME_REPORT.md"


def report(name, problems):
    if problems:
        print(f"{len(problems)} problem(s) in {name}:", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
    return not problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate and build in memory, write nothing")
    ap.add_argument("--chords", action="store_true", help="draw the straight chords between the stages instead of the inferred line of march, for comparison")
    args = ap.parse_args()

    ctx = common.load_context()
    ok = True
    ok &= report(common.TEXT.name, common.validate_text(ctx.text))
    ok &= report(common.PLACES.name, common.validate_places(ctx.places, ctx.text_index, refs_required=True))
    ok &= report(common.GEO.name, common.validate_geo(ctx.geo_modern))
    if len({id(p["meta"]) for p in ctx.paleos}) < 4:
        ok = report(common.PALEO.name, ["missing, or paleo_aegean.json, paleo_rivers.json or paleo_lakes.json is; run the scripts/seed_paleo*.py"])
    else:
        for region in ctx.paleos:
            ok &= report(f"the reconstruction {region['id']}", common.validate_paleo(region, ctx.geo_modern))
        ok &= report(common.GEO.name + " with the reconstruction", common.validate_geo(ctx.geo))
        ok &= report(common.LAKES.name, common.validate_lakes(common.load_lakes(), ctx.geo))
    for w in common.check_named_rivers(ctx.geo, ctx.places):
        print("warning:", w, file=sys.stderr)
    if ctx.areas is None:
        ok = report(common.AREAS.name, ["missing"])
    else:
        ok &= report(common.AREAS.name, common.validate_areas(ctx.areas, ctx.places, ctx.geo_modern, ctx.text_index))
    if ctx.legs is None:
        ok = report(common.LEGS.name, ["missing; run scripts/seed_legs.py"])
    else:
        problems, warnings = common.validate_legs(ctx.legs, ctx.places, ctx.text_index, ctx.areas)
        for w in warnings:
            print("warning:", w, file=sys.stderr)
        ok &= report(common.LEGS.name, problems)
    if ctx.reconstructions is None:
        ok = report(common.RECONSTRUCTIONS.name, ["missing"])
    else:
        ok &= report(common.RECONSTRUCTIONS.name, common.validate_reconstructions(ctx.reconstructions, ctx.places, ctx.legs, ctx.geo))
    if ctx.episodes is None:
        ok = report(common.EPISODES.name, ["missing"])
    else:
        ok &= report(common.EPISODES.name, common.validate_episodes(ctx.episodes, ctx.places, ctx.text_index, ctx.legs))
    if ctx.route is None:
        ok = report(common.ROUTE.name, ["missing; run scripts/infer_route.py"])
    else:
        ok &= report(common.ROUTE.name, common.validate_route(ctx.route, ctx.legs, ctx.places, ctx.geo, ctx.areas))
    if ctx.terrain is None:
        ok = report(common.TERRAIN.name, ["missing; run scripts/fetch_terrain.py"])
    else:
        problems, warnings = common.validate_terrain(ctx.terrain, ctx.geo, ctx.places, ctx.mask)
        for w in warnings:
            print("warning:", w, file=sys.stderr)
        ok &= report(common.TERRAIN.name, problems)
        ok &= report(common.GEO.name, common.validate_sea(ctx))
    if ctx.provenance is None:
        ok = report(common.PROVENANCE.name, ["missing; run scripts/fetch_pleiades.py"])
    else:
        ok &= report(common.PROVENANCE.name, common.validate_provenance(ctx.provenance, ctx.places))
    if ctx.name_index is None:
        ok = report(common.NAME_INDEX.name, ["missing; run scripts/seed_name_index.py"])
    else:
        ok &= report(common.NAME_INDEX.name, validate_name_index(ctx))
    if ctx.release is None:
        ok = report(common.RELEASE.name, ["missing"])
    else:
        ok &= report(common.RELEASE.name, common.validate_release(ctx.release))
    if ctx.questions is None:
        ok = report(common.QUESTIONS.name, ["missing"])
    else:
        ok &= report(common.QUESTIONS.name, common.validate_questions(ctx.questions, ctx.places, ctx.text_index, ctx.legs))
    if not ok:
        return 1

    # keep meta.counts honest on every build
    ctx.places["meta"]["counts"] = common.counts(ctx.places)
    common.PLACES.write_text(json.dumps(ctx.places, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    ctx.episodes["meta"]["counts"] = common.episode_counts(ctx.episodes)
    common.EPISODES.write_text(json.dumps(ctx.episodes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    entries = ctx.provenance["places"]
    ctx.provenance["meta"]["counts"] = {"places": len(entries),
                                        "pleiades_matches": sum(1 for e in entries.values() if e.get("pleiades"))}
    common.PROVENANCE.write_text(json.dumps(ctx.provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if ctx.reconstructions is not None:
        common.refresh_reconstructions(ctx.reconstructions, ctx.places)
        common.RECONSTRUCTIONS.write_text(json.dumps(ctx.reconstructions, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")

    ctx.cross_links = True
    ctx.chords = args.chords
    if args.chords:
        print("drawing the chords between the stages instead of the inferred line of march (--chords)", file=sys.stderr)
    outputs = {
        common.OUTPUTS["map"]: build_map.build(ctx),
        common.OUTPUTS["text"]: build_text.build(ctx),
        common.OUTPUTS["provenance"]: build_provenance.build(ctx),
    }
    outputs[common.OUTPUTS["about"]] = build_about(ctx)
    outputs = {name: common.with_card(doc, name, ctx.release) for name, doc in outputs.items()}
    left = [f"{name}: the placeholder {m} was not filled" for name, doc in outputs.items()
            for m in sorted(set(re.findall(r"__[A-Z]+__", re.sub(r"base64,[^\")]+", "", doc))))]
    if not report("placeholders", left):
        return 1
    # the map selects its hash in script: a place id, or ep- and an episode id
    virtual = {common.OUTPUTS["map"]: {p["id"] for p in common.named(ctx.places["places"])}
               | {"ep-" + e["id"] for e in ctx.episodes["episodes"]}}
    if not report("links", common.check_links(outputs, virtual)):
        return 1
    # the map builds its links to the text in script from the inlined anchor table:
    # every anchor in that table must exist in the text page
    text_ids = common.scan(outputs[common.OUTPUTS["text"]])[0]
    refs = ({r for p in ctx.places["places"] for m in p["mentions"] for r in m["refs"]}
            | {r for e in ctx.episodes["episodes"] for r in e["refs"]})
    bad = sorted(r for r in refs if ctx.text_index.resolve(r) not in text_ids)
    if not report("ref anchors", [f"citation {r} resolves to no anchor in the text page" for r in bad]):
        return 1
    names = name_report(ctx)

    c = ctx.places["meta"]["counts"]
    t = ctx.text["meta"]["counts"]
    rc = ctx.route["meta"]["counts"]
    ec = ctx.episodes["meta"]["counts"]
    print(f"data ok: {c['places_total']} places, {c['on_route']} on route ({rc['stages_by_kind']['point']} points, {rc['stages_by_kind']['region']} regions), "
          f"{c['mentions_total']} mentions, "
          f"{c['peoples']['encountered']} peoples encountered and {c['peoples']['mentioned']} mentioned, "
          f"{len(ctx.areas['areas'])} with an extent; "
          f"text {t['chapters']} chapters, {t['paragraphs']} paragraphs, {t['footnotes']} footnotes; "
          f"route {rc['legs']} legs, {rc['by_confidence']['attested']} attested, {rc['by_confidence']['inferred']} inferred, "
          f"{rc['by_confidence']['uncertain']} uncertain, {rc['by_mode']['sail']} by sea; "
          f"{ctx.reconstructions['meta']['counts']['waypoints']} reconstruction waypoints; "
          f"{ec['episodes']} episodes, {ec['drawn']} drawn, {ec['highlights']} highlights")
    a = ctx.annotator
    print(f"names: {sum(a.linked.values())} occurrences linked to {len(a.linked)} places, "
          f"{len(a.unresolved)} ambiguous left unlinked, {names['open']} open questions, {names['unmatched']} capitalised words unmatched")
    # the size budgets (docs/ROADMAP.md, Wave 7): a warning, not a failure
    for key, limit in common.BUDGETS.items():
        size = len(outputs[common.OUTPUTS[key]].encode("utf-8"))
        if size > limit:
            print(f"warning: {common.OUTPUTS[key]} is {size / 1048576:.2f} MB, over its budget of {limit / 1048576:.0f} MB", file=sys.stderr)
    if args.check:
        print("check ok:", ", ".join(f"{n} {len(d.encode('utf-8')) // 1024} KB" for n, d in outputs.items()))
        return 0

    common.DIST.mkdir(exist_ok=True)
    for name, doc in outputs.items():
        (common.DIST / name).write_text(doc, encoding="utf-8")
        print(f"built dist/{name}  {len(doc.encode('utf-8')) // 1024} KB")
    (common.DIST / common.PREVIEW.name).write_bytes(common.PREVIEW.read_bytes())
    NAME_REPORT.write_text(names["text"], encoding="utf-8")
    print(f"wrote {NAME_REPORT.relative_to(common.ROOT)}")
    return 0


def validate_name_index(ctx):
    """Every id in the index must be a place; forms and ambiguous must not overlap; a
    word is at most one of a form, ignored or open, and every open word has its note."""
    problems = []
    idx = ctx.name_index
    ids = set(ctx.by_id)
    for f, pid in idx.get("forms", {}).items():
        if pid not in ids:
            problems.append(f"form '{f}' -> unknown place '{pid}'")
    for f, cands in idx.get("ambiguous", {}).items():
        if f in idx.get("forms", {}):
            problems.append(f"'{f}' is both a form and ambiguous")
        if not isinstance(cands, list) or len(cands) < 2:
            problems.append(f"ambiguous '{f}' needs at least two candidates")
        for pid in cands:
            if pid not in ids:
                problems.append(f"ambiguous '{f}' -> unknown place '{pid}'")
    forms = set(idx.get("forms", {})) | set(idx.get("ambiguous", {}))
    ignore, open_ = set(idx.get("ignore", [])), idx.get("open", {})
    for w in sorted(ignore & set(open_)):
        problems.append(f"'{w}' is both ignored and open")
    for w in sorted((ignore | set(open_)) & forms):
        problems.append(f"'{w}' is a form and also ignored or open")
    for w, note in open_.items():
        if not isinstance(note, str) or not note.strip():
            problems.append(f"open '{w}' needs a note saying why the question is open")
    return problems


def name_report(ctx):
    """docs/NAME_REPORT.md: what the name index did not catch, for a human."""
    a = ctx.annotator
    c_ctx = ", ".join(sorted(p["id"] for p in common.context_of(ctx.places["places"])))
    unmatched = a.unmatched(ctx.text)
    rows = sorted(unmatched.items(), key=lambda kv: (-kv[1][0], kv[0]))
    open_q = sorted(a.open_questions(ctx.text).items(), key=lambda kv: kv[0])
    stale = a.stale(ctx.text)
    lines = ["# Name report", "",
             "Written by `scripts/build.py` on every build. It lists the capitalised words in "
             "Dakyns' text that the name index (`data/name_index.json`) did not link to any place, "
             "for a human to review: most are people, gods and sentence-initial words, but a place "
             "the dataset lacks, or a spelling the index lacks, would show up here too. A word that "
             "also occurs in lower case anywhere in the text is left out as not a proper noun. A word "
             "that is not a place goes into `IGNORE` in `scripts/seed_name_index.py`, a form of a place "
             "into `EXTRA`, and a word that may name a place the index cannot link into `OPEN` with the "
             "note saying why the question is open; re-seed the index and rebuild.", "",
             "## Summary", "",
             f"- Occurrences of place names linked to the map: {sum(a.linked.values())}, "
             f"across {len(a.linked)} places and {len(a.linked_forms)} surface forms.",
             f"- Named places with no linked occurrence: "
             + ", ".join(sorted(p["id"] for p in common.named(ctx.places["places"]) if p["id"] not in a.linked)) + ".",
             f"- Context objects (never named, never linked): {c_ctx}.",
             f"- Ambiguous forms left unlinked: {len(a.unresolved)} occurrences.",
             f"- Capitalised words set aside as not places (`ignore`): {len(a.ignore)}.",
             f"- Open questions (`open`): {len(open_q)} words, each with its note below.",
             f"- Capitalised words matched by nothing: {len(rows)} distinct words.", ""]
    if stale:
        lines += [f"- Index entries that no longer occur in the text: {', '.join(stale)}.", ""]
    if a.unresolved:
        lines += ["## Ambiguous occurrences left unlinked", "",
                  "The form is claimed by several places and none, or more than one, has a mention in "
                  "that book. Resolve by giving the right place a mention in the book, or by editing the index.", "",
                  "| form | at | candidates |", "| --- | --- | --- |"]
        for form, cite, cands in a.unresolved:
            lines.append(f"| {form} | [{cite}]({common.OUTPUTS['text']}#{cite}) | {', '.join(cands)} |")
        lines.append("")
    if open_q:
        lines += ["## Open questions", "",
                  "Words that may name a place but are not linked, with the reason the question is "
                  "open (the `OPEN` table of `scripts/seed_name_index.py`).", "",
                  "| word | count | first at | why open |", "| --- | --- | --- | --- |"]
        for w, (n, where, note) in open_q:
            lines.append(f"| {w} | {n} | {', '.join(where)} | {note.replace('|', '/')} |")
        lines.append("")
    lines += ["## Capitalised words matched by nothing", ""]
    if rows:
        lines += ["| word | count | first at |", "| --- | --- | --- |"]
        for w, (n, where) in rows:
            lines.append(f"| {w} | {n} | {', '.join(where)} |")
    else:
        lines.append("None: every capitalised word is linked, ignored or an open question.")
    lines.append("")
    return {"text": "\n".join(lines), "unmatched": len(rows), "open": len(open_q)}


def build_about(ctx):
    """dist/about.html: the three other pages, one paragraph each."""
    c = ctx.places["meta"]["counts"]
    t = ctx.text["meta"]["counts"]
    pm = ctx.provenance["meta"]["counts"]
    rc = ctx.route["meta"]["counts"]
    ec = common.episode_counts(ctx.episodes)
    o = common.OUTPUTS
    r = ctx.release

    def code(page, frag):
        """A page and an anchor as code, with places to break it, so that a justified line before it is not stretched."""
        return f"<code>{page.replace('_', '_<wbr>').replace('.', '<wbr>.')}<wbr>#{frag}</code>"

    credits = "\n".join(
        f'<li><b>{common.esc(c["what"])}</b>: '
        + (f'<a href="{common.esc(c["url"])}">{common.esc(c["who"])}</a>' if c.get("url") else common.esc(c["who"]))
        + f'; {common.esc(c["licence"])}.{" <small>" + common.esc(c["notice"]) + "</small>" if c.get("notice") else ""}</li>' for c in r["credits"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>About · The march of the Ten Thousand, 401–399 BC</title>
<meta name="description" content="About a set of pages on Xenophon's Anabasis: an interactive map of every place named, the text with every section anchored, and the provenance of every coordinate.">
<style>
{common.font_css()}
{common.theme_css()}
*,*::before,*::after{{box-sizing:border-box}}
body{{margin:0;background:var(--ground);color:var(--ink);font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:21px;line-height:1.5;-webkit-font-smoothing:antialiased}}
.page{{max-width:calc(var(--measure) + 48px);margin:0 auto;padding:56px 24px 96px}}
h1{{font-family:Spectral,Georgia,serif;font-weight:400;font-size:44px;line-height:1.1;margin:0 0 10px}}
.page>p.lede{{font-family:Spectral,Georgia,serif;font-size:23.5px;color:var(--ink-dim);margin:0 0 36px}}
ul{{list-style:none;margin:0;padding:0}}
li{{border-top:1px solid var(--edge);padding:18px 0}}
li a.t{{font-family:Spectral,Georgia,serif;font-size:28.5px;color:var(--ink);text-decoration:none}}
li a.t:hover{{color:var(--coast)}}
li p{{margin:4px 0 0;color:var(--ink-dim)}}
li code{{font-size:17px;color:var(--ink-dim)}}
h2{{font-family:Spectral,Georgia,serif;font-weight:400;font-size:28.5px;margin:40px 0 8px;padding-top:16px;border-top:1px solid var(--edge)}}
.page>p{{color:var(--ink-dim);margin:0}}
.page>p a,ul.credits a{{color:var(--coast);text-decoration:none}}
.page>p a:hover,ul.credits a:hover{{text-decoration:underline}}
ul.credits li{{border:0;padding:3px 0;font-size:18px;color:var(--ink-dim)}}
ul.credits b{{font-weight:500;color:var(--ink)}}
.foot{{margin-top:36px;padding-top:14px;border-top:1px solid var(--edge);font-size:17.5px;color:var(--ink-dim)}}
.foot a{{color:var(--coast);text-decoration:none}}
.foot a:hover{{text-decoration:underline}}
/* the right margin, as in the text page (docs/DECISIONS.md) */
.page>p,li p{{-webkit-hyphens:auto;hyphens:auto;hyphenate-limit-chars:7 3 4;text-wrap:pretty}}
code{{-webkit-hyphens:manual;hyphens:manual}}
@media (min-width:650px){{.page>p,li p{{text-align:justify}}}}
</style>
</head>
<body>
<div class="page">
<h1>The march of the Ten Thousand</h1>
<p class="lede">Xenophon's <i>Anabasis</i> as places: {c['named']} that he names, {c['on_route']} of them on the line of march from Sardis to Pergamum, {c['mentions_total']} mentions, every one cited to the text; and {c['context']} more drawn as background for context. Three views of one dataset, each a single file.</p>
<ul>
<li><a class="t" href="{o['map']}">The interactive map</a><p>Pan, zoom and walk the march stage by stage over the relief; every place opens its record with its mentions, each linked to the passage. The line of march is the most likely route, inferred leg by leg from the text, the terrain and the researchers' reconstructions, and drawn solid ({rc['by_confidence']['attested']} legs attested by the text, {rc['by_confidence']['inferred']} inferred, {rc['by_confidence']['uncertain']} uncertain, each saying why); {rc['stages_by_kind']['region']} of the {c['on_route']} stages are regions the march passed through rather than points it reached. The {c['peoples']['encountered'] + c['peoples']['mentioned']} peoples and nations are labels in spaced capitals, {c['peoples']['encountered']} of them met on their own ground, {len(ctx.areas['areas'])} with an argued extent. {ec['episodes']} episodes of the story are numbered by book and placed where the text puts them: diamonds mark the {ec['highlights']} highlights, and every one with a secure location ({ec['drawn']}) as you zoom in or choose a book. {code(o['map'], 'trapezus')} opens on a place.</p></li>
<li><a class="t" href="{o['text']}">The text</a><p>The <i>Anabasis</i> in H. G. Dakyns' translation, {t['paragraphs']} paragraphs and {t['section_marks']} section numbers anchored, {t['footnotes']} footnotes, and every place name linked to the map. {code(o['text'], '4.7.24')} is the sea sighted.</p></li>
<li><a class="t" href="{o['provenance']}">Where the coordinates come from</a><p>One entry per place: the method, the Pleiades match ({pm['pleiades_matches']} of {pm['places']}), the distance between the two points, and the reasoning; a point moves only by a sourced correction, its old position recorded. And a card for every leg of the march and every branch where the army divided, under a method summary that defines the terms the cards use: what the text says, how the line was drawn, and why it is as certain as it is.</p></li>
</ul>
<h2 id="feedback">Corrections and questions</h2>
<p>This is a first version, and every decision in it is open to revision. Where the data stops for want of a source, the provenance page says so: its <a href="{o['provenance']}#open-questions">open questions</a> ({len(ctx.questions['questions'])} of them) name what would settle each. A correction is most useful with its source, a page or a coordinate: <a href="{common.esc(r['issues'])}">open an issue</a> on the <a href="{common.esc(r['repository'])}">repository</a>, where the data, the scripts that build these pages and the record of every decision are kept.</p>
<h2 id="made-with">How it was made</h2>
<p>{common.esc(r['made_with'])}</p>
<h2 id="credits">Credits and licences</h2>
<ul class="credits">
{credits}
</ul>
<p class="foot">{common.esc(common.release_line(r))}. By {common.esc(r['licence']['by'])}, under the licence {common.esc(r['licence']['name'])} (<a href="{common.esc(r['licence']['url'])}">its terms</a>): it covers {common.esc(r['licence']['covers'].replace(' below', ' above'))}. Built from <code>data/</code> by <code>scripts/build.py</code>.</p>
</div>
</body>
</html>
"""



if __name__ == "__main__":
    sys.exit(main())
