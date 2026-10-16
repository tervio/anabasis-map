#!/usr/bin/env python3
"""Build dist/provenance.html: one entry per place saying how its coordinates were
arrived at, from data/provenance.json and data/places.json.

Places come in route order, then the rest alphabetically. Each entry carries our
coordinates and confidence, the method, the Pleiades match with a link and the
distance between the two points, the references, the one-sentence reasoning, and the
place's mentions. Entry ids are place ids, so provenance.html#trapezus is Trapezus.
Importable (build(ctx) returns the page) and runnable on its own:

    python3 scripts/build_provenance.py
"""

import collections
import re
import sys

import build_svg
import common
from common import esc

METHOD = {
    "pleiades_match": "matched to Pleiades",
    "modern_site": "modern site, no gazetteer match",
    "stage_count": "reconstructed from stage counts",
    "centroid": "regional centroid",
    "disputed": "disputed identification",
    "unsourced": "unsourced",
}
CONF = {"high": "secure site", "medium": "approximate", "low": "reconstructed", "region": "regional centre"}
KIND = {
    "route": "The army passed here",
    "route_nearby": "Beside the march",
    "person_origin": "Home of",
    "contingent_origin": "Troops from here",
    "referenced": "Mentioned only",
}

CSS = """
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
body{
  margin:0;background:var(--ground);color:var(--ink);
  font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:15px;line-height:1.45;
  -webkit-font-smoothing:antialiased;
}
a{color:var(--coast);text-decoration:none}
a:hover{text-decoration:underline}
.page{max-width:1080px;margin:0 auto;padding:32px 24px 120px}
header h1{font-family:Spectral,Georgia,serif;font-weight:400;font-size:30px;line-height:1.1;margin:0 0 8px}
header p{max-width:78ch;margin:0 0 10px;color:var(--ink-dim)}
header p.lede{color:var(--ink);font-family:Spectral,Georgia,serif;font-size:17px}
.summary{display:flex;flex-wrap:wrap;gap:8px 22px;margin:18px 0 6px;font-size:13.5px;color:var(--ink-dim)}
.summary b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}
.attempts{font-size:12.5px;color:var(--ink-dim);margin:6px 0 0}
.attempts li{margin:2px 0}
nav.idx{margin:26px 0 34px;padding:14px 16px;border:1px solid var(--edge);background:var(--panel);border-radius:2px}
nav.idx h2{font-size:12.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-dim);margin:0 0 8px;font-weight:600}
nav.idx ol{list-style:none;margin:0;padding:0;columns:4;column-gap:18px;font-size:13px}
nav.idx ol li{break-inside:avoid;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
nav.idx .seq{color:var(--route);font-variant-numeric:tabular-nums;display:inline-block;width:2.2em;text-align:right;margin-right:6px}
nav.idx .off{color:var(--ink-dim);display:inline-block;width:2.2em;text-align:right;margin-right:6px}
nav.idx h2+ol{margin-bottom:12px}
section.place{border-top:1px solid var(--edge);padding:20px 0 22px;scroll-margin-top:12px}
section.place:target{background:color-mix(in srgb,var(--route) 10%,transparent);box-shadow:0 0 0 14px color-mix(in srgb,var(--route) 10%,transparent)}
section.place h2{font-family:Spectral,Georgia,serif;font-weight:500;font-size:22px;margin:0 0 2px;line-height:1.15}
section.place h2 .stage{font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:12.5px;color:var(--route);margin-left:10px;font-weight:600;vertical-align:middle}
section.place .sub{color:var(--ink-dim);font-size:13.5px;margin:0 0 12px}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px 36px}
dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:4px 14px;font-size:13.5px;align-content:start}
dt{color:var(--ink-dim)}
dd{margin:0;font-variant-numeric:tabular-nums}
dd.method{color:var(--route)}
dd.reason{font-family:Spectral,Georgia,serif;font-size:14.5px;line-height:1.5}
dd.far{color:var(--route)}
.mentions{margin:0;padding:0;list-style:none;font-size:13.5px}
.mentions li{padding:6px 0 0;margin:6px 0 0;border-top:1px dashed var(--edge)}
.mentions .kind{color:var(--route);font-size:12.5px}
.mentions .kind span{color:var(--ink-dim)}
.mentions .txt{font-family:Spectral,Georgia,serif;font-size:14.5px;line-height:1.45;margin:1px 0 0}
.mentions .refs{font-size:12.5px;color:var(--ink-dim)}
.links{display:flex;flex-wrap:wrap;gap:6px 18px;margin:14px 0 0;font-size:13.5px}
.top{position:fixed;right:16px;bottom:16px;font-size:12.5px;background:var(--panel);border:1px solid var(--edge);padding:4px 9px;border-radius:2px}
h2.grp{font-family:Spectral,Georgia,serif;font-weight:400;font-size:24px;margin:48px 0 6px;padding-top:18px;border-top:2px solid var(--edge)}
p.grp{color:var(--ink-dim);max-width:78ch;margin:0 0 18px}
section.context h2{font-style:italic;color:var(--ink-dim)}
.plab{font-size:11px;letter-spacing:.14em;font-weight:600}
.legs{margin:0;padding:0;list-style:none}
.legs li{border-top:1px dashed var(--edge);padding:9px 0 8px;font-size:13.5px}
.legs .hd{margin:0 0 2px}
.legs .hd b{font-weight:600}
.legs .hd .n{color:var(--route);font-variant-numeric:tabular-nums;display:inline-block;width:2.4em}
.legs .hd .c{color:var(--ink-dim);margin-left:8px}
.legs .hd .c.unc{color:var(--route)}
.legs .nums{color:var(--ink-dim);font-variant-numeric:tabular-nums;margin:0 0 2px;font-size:12.5px}
.legs .why{font-family:Spectral,Georgia,serif;font-size:14px;line-height:1.45;margin:0}
.legs .refs{font-size:12.5px;color:var(--ink-dim);margin:2px 0 0}
.legs .flag{color:var(--route)}
.legs .branch{margin:8px 0 2px 2.4em;padding:6px 0 0 10px;border-left:2px solid var(--route-dim)}
.legs .hd .c.hl{color:var(--episode)}
.legs .hd .n.ep{color:var(--episode);width:3.4em}
h3.bk{font-family:Spectral,Georgia,serif;font-weight:500;font-size:18px;margin:26px 0 2px}
dd .src{color:var(--ink-dim);font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:13px}
@media (max-width:760px){
  .page{padding:20px 16px 80px}
  .cols{grid-template-columns:1fr}
  nav.idx ol{columns:2}
}
"""


def fmt_coord(lat, lon):
    return f"{lat:.4f}, {lon:.4f}"


def build(ctx):
    prov = ctx.provenance
    if prov is None:
        raise ValueError(f"{common.PROVENANCE.name} is missing; run scripts/fetch_pleiades.py")
    entries = prov["places"]
    places = common.in_page_order(ctx.places["places"])
    route_len = len(common.route_of(ctx.places["places"]))
    cross = getattr(ctx, "cross_links", False)   # Wave 3: links to the map and the text
    on_svg = build_svg.drawn_ids(ctx) if cross else set()

    areas = ctx.areas["areas"] if ctx.areas else {}
    ppl = common.peoples(common.named(ctx.places["places"]))
    n_enc = sum(1 for p in ppl if common.prominence(p) == "encountered")
    by_method = collections.Counter(e["method"] for e in entries.values())
    matched = [e for e in entries.values() if e.get("pleiades")]
    dists = sorted(e["pleiades"]["distance_km"] for e in matched)
    median = dists[len(dists) // 2] if dists else 0
    within5 = sum(1 for d in dists if d <= 5)

    idx_route = "".join(
        f'<li><span class="seq">{p["route_sequence"]}</span><a href="#{p["id"]}">{esc(p["name"])}</a></li>'
        for p in places if p.get("route_sequence"))
    idx_rest = "".join(
        f'<li><span class="off">·</span><a href="#{p["id"]}">{esc(p["name"])}</a></li>'
        for p in places if not p.get("route_sequence") and not p.get("context"))
    idx_ctx = "".join(
        f'<li><span class="off">·</span><a href="#{p["id"]}">{esc(p["name"])}</a></li>'
        for p in places if p.get("context"))

    route_marks = {m["id"]: m for m in ctx.route["stages"]} if ctx.route else {}
    seq_of = {q["id"]: q["route_sequence"] for q in places if q.get("route_sequence")}
    leg_reaching = {}
    through_of = {}
    if ctx.route:
        for lg in ctx.route["legs"]:
            for sq in range(seq_of[lg["from"]] + 1, seq_of[lg["to"]] + 1):
                leg_reaching[sq] = lg
    if ctx.legs:
        for lg in ctx.legs["legs"]:
            for t in lg.get("through", []):
                through_of[t["id"]] = t
    recon_by_stage = {}
    src_names = source_names(ctx)
    if ctx.reconstructions:
        for w in ctx.reconstructions["waypoints"] + ctx.reconstructions.get("notes", []):
            if w.get("stage"):
                recon_by_stage.setdefault(w["stage"], []).append(w)
    eps_at = {}
    for x in (common.episodes_for_drawing(ctx) if ctx.episodes else []):
        if x.get("place") or x.get("region"):
            eps_at.setdefault(x.get("place") or x.get("region"), []).append(x)
    body = []
    first_ctx = True
    for p in places:
        e = entries[p["id"]]
        pl = e.get("pleiades")
        h = []
        if p.get("context") and first_ctx:
            first_ctx = False
            h.append('<h2 class="grp" id="context">Context only: places Xenophon does not name</h2>'
                     '<p class="grp">Drawn on the maps as background labels, like the coastlines of regions the army never '
                     'saw: the text alludes to them, or an editor supplied the name, but Xenophon never writes it. They '
                     'carry no mentions; their coordinates have provenance like any other.</p>')
        h.append(f'<section class="place{" context" if p.get("context") else ""}" id="{p["id"]}">')
        stage = f'<span class="stage">stage {p["route_sequence"]} of {route_len}</span>' if p.get("route_sequence") else ""
        h.append(f'<h2>{esc(p["name"])}{stage}</h2>')
        sub = p["feature_type"] + (" · " + p["modern"] if p.get("modern") else "")
        if p.get("alt_names"):
            sub += " · also " + ", ".join(p["alt_names"])
        h.append(f'<p class="sub">{esc(sub)}</p>')
        h.append('<div class="cols"><dl>')
        h.append(f'<dt>Our point</dt><dd>{fmt_coord(p["lat"], p["lon"])} · {CONF[p["coord_confidence"]]} ({p["coord_confidence"]})</dd>')
        if p.get("route_sequence") and ctx.route:
            mk = route_marks.get(p["id"])
            if common.stage_kind(p) == "region":
                where = f' · marker on the line at {fmt_coord(mk["point"][1], mk["point"][0])}' if mk and mk.get("point") else ""
                note = f' {esc(mk["note"])}.' if mk and mk.get("note") else ""
                thr = through_of.get(p["id"])
                ext = f' Extent used: {extent_words(thr["extent"])}. {esc(thr["note"])}' if thr else ""
                h.append(f'<dt>Stage</dt><dd>a region the march passed through, not a point it reached: the line enters its extent on leg {mk.get("leg")}{where}.{note}{ext} '
                         "The coordinates above are the label's position and never an endpoint of the inference.</dd>")
            lg = leg_reaching.get(p["route_sequence"])
            if lg:
                h.append(f'<dt>The line</dt><dd>leg {lg["n"]} <a href="#leg-{lg["n"]}">{esc(lg["from"].replace("_", " "))} → {esc(lg["to"].replace("_", " "))}</a> ({lg["mode"]}, {lg["confidence"]}): {esc(lg.get("sentence", ""))}</dd>')
        rw = recon_by_stage.get(p["id"], [])
        if rw:
            items = []
            for w in rw:
                if "lat" in w:
                    items.append(f'{esc(src_names.get(w["source"], w["source"]))} p. {esc(str(w["page"]))}: {esc(w["what"])}, {esc(w.get("identification") or "")} '
                                 f'({fmt_coord(w["lat"], w["lon"])}, {w.get("km_from_our_point", 0):.0f} km from our point). {esc(w["paraphrase"])}')
                else:
                    items.append(f'{esc(src_names.get(w["source"], w["source"]))} p. {esc(str(w["page"]))}: {esc(w["paraphrase"])} (no coordinate: {esc(w["why_no_waypoint"])})')
            h.append('<dt>Reconstructions</dt><dd>' + "<br>".join(items) + '</dd>')
        if common.is_people(p):
            prom = common.prominence(p)
            h.append(f'<dt>Prominence</dt><dd>{"met on the march, on its own ground" if prom == "encountered" else "only mentioned"}'
                     f' · drawn as a label, <span class="plab">{esc(common.people_label(p["name"]))}</span></dd>')
            a = areas.get(p["id"])
            if a:
                src = esc(a["source"]) + (f" ({esc(a['licence'])})" if a.get("licence") else "")
                fit = ""
                if a.get("fit"):
                    fit = (f' <span class="src">Georeferenced: {esc(a["fit"]["method"])}; residual median {a["fit"]["median_km"]} km, '
                           f'90th percentile {a["fit"]["p90_km"]} km.</span>')
                h.append(f'<dt>Extent</dt><dd class="reason">{esc(a["confidence"])}: {esc(a["note"])} <span class="src">Source: {src}.</span>{fit}</dd>')
                for alt in a.get("alternatives", []):
                    h.append(f'<dt>Alternative outline</dt><dd class="reason">{esc(alt["confidence"])}: {esc(alt["note"])} '
                             f'<span class="src">Source: {esc(alt["source"])}.</span></dd>')
            else:
                h.append('<dt>Extent</dt><dd>none drawn: no citable source lets one be argued, so the label stands alone</dd>')
        if eps_at.get(p["id"]):
            h.append('<dt>Episodes</dt><dd>' + "<br>".join(f'<a href="#ep-{x["id"]}">{esc(x["n"])} {esc(x["title"])}</a>' for x in eps_at[p["id"]]) + '</dd>')
        h.append(f'<dt>Method</dt><dd class="method">{METHOD[e["method"]]}</dd>')
        if pl:
            far = ' class="far"' if pl["distance_km"] > 25 else ""
            prec = f' · {esc(pl["precision"])} precision' if pl.get("precision") else ""
            h.append(f'<dt>Pleiades</dt><dd><a href="{esc(pl["uri"])}">{esc(pl["title"])}</a> ({esc(pl["id"])})'
                     f' · {fmt_coord(pl["lat"], pl["lon"])}{prec}</dd>')
            h.append(f'<dt>Distance</dt><dd{far}>{pl["distance_km"]:.1f} km between the two points</dd>')
        else:
            h.append('<dt>Pleiades</dt><dd>no match</dd>')
        if e.get("references"):
            h.append('<dt>References</dt><dd>' + "; ".join(esc(r) for r in e["references"]) + "</dd>")
        h.append(f'<dt>Reasoning</dt><dd class="reason">{esc(e["reasoning"])}</dd>')
        h.append(f'<dt>Checked</dt><dd>{esc(e["checked"])}</dd>')
        for a in p.get("alternatives", []):
            src = f'<a href="{esc(a["uri"])}">{esc(a["source"])}</a>' if a.get("uri") else esc(a["source"])
            h.append(f'<dt>Alternative</dt><dd class="reason">{src} · {fmt_coord(a["lat"], a["lon"])}. {esc(a["note"])} '
                     f'The maps light it up when the place is hovered or selected.</dd>')
        if p.get("context"):
            see = ""
            if p.get("see"):
                if cross:
                    see = " · " + ", ".join(f'<a href="{common.OUTPUTS["text"]}#{ctx.text_index.resolve(r)}">{esc(r)}</a>' for r in p["see"])
                else:
                    see = " · " + ", ".join(esc(r) for r in p["see"])
            h.append(f'<dt>Why it is here</dt><dd class="reason">{esc(p["note"])}{see}</dd>')
        h.append("</dl>")
        h.append('<ul class="mentions">')
        for m in p["mentions"]:
            who = f" {esc(m['person'])}" if m.get("person") else ""
            refs = ""
            if m.get("refs"):
                if cross:
                    refs = " · " + ", ".join(
                        f'<a href="{common.OUTPUTS["text"]}#{ctx.text_index.resolve(r)}">{esc(r)}</a>' for r in m["refs"])
                else:
                    refs = " · " + ", ".join(esc(r) for r in m["refs"])
            h.append(f'<li><p class="kind">{KIND[m["kind"]]}{who} <span>· Book {m["book"]}{refs}</span></p>'
                     f'<p class="txt">{esc(m["detail"])}</p></li>')
        h.append("</ul></div>")
        if cross and p.get("context"):
            h.append('<p class="links"><span>A background label on both maps; not selectable</span></p>')
        elif cross:
            svg = (f'<a href="{common.OUTPUTS["svg"]}#{p["id"]}">On the SVG map</a>' if p["id"] in on_svg
                   else '<span>Outside the SVG map\'s frame</span>')
            h.append(f'<p class="links"><a href="{common.OUTPUTS["map"]}#{p["id"]}">On the map</a>{svg}</p>')
        h.append("</section>")
        body.append("\n".join(h))

    meta = prov["meta"]
    attempts = "".join(f'<li>{esc(a["source"])}: <code>{esc(a["url"])}</code> · {esc(a["result"])}</li>'
                       for a in meta.get("attempts", []))
    n = len(places)
    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Anabasis map: where the coordinates come from</title>
<meta name="description" content="Provenance for every place on the Anabasis map: method, Pleiades match, distance, references and reasoning.">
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
<header>
<h1>Where the coordinates come from</h1>
<p class="lede">One entry for each of the {n} places on the map: how its point was arrived at, what a citable
gazetteer says, and how far apart the two are.</p>
<p>The coordinates in <code>places.json</code> were compiled from general geographic knowledge, not transcribed from
a gazetteer. This page records that honestly, and then records what <a href="https://pleiades.stoa.org/">Pleiades</a>
says for each place: the matching entry, found by name and confirmed by proximity, and the distance between its
representative point and ours. Nothing was moved to fit. A large distance is a discrepancy for a human to judge, not an
error that has been corrected. Pleiades data is CC-BY 3.0, copyright its contributors.</p>
<div class="summary">
<span><b>{len(matched)}</b> of {n} matched to Pleiades</span>
<span><b>{sum(1 for p in places if p.get("alternatives"))}</b> with an alternative location</span>
<span><b>{sum(1 for p in places if p.get("context"))}</b> context only</span>
<span><b>{len(ppl)}</b> peoples and nations, {n_enc} met on the march, {len(areas)} with an extent ({sum(1 for a in areas.values() if a.get("map"))} from a cited map, {sum(1 for a in areas.values() if not a.get("map"))} argued from the text)</span>
<span><b>{within5}</b> within 5 km</span>
<span>median distance <b>{median:.1f} km</b></span>
{"".join(f'<span><b>{by_method[k]}</b> {METHOD[k]}</span>' for k in METHOD if by_method.get(k))}
</div>
{('<p class="links"><a href="' + common.OUTPUTS["map"] + '">The interactive map</a><a href="' + common.OUTPUTS["text"] + '">The text</a><a href="' + common.OUTPUTS["svg"] + '">The map as an SVG</a><a href="' + common.OUTPUTS["index"] + '">About this set</a></p>') if cross else ''}
<p class="attempts">Compiled {esc(meta.get("compiled", ""))}, Pleiades from {esc(meta.get("pleiades_snapshot") or "no source")}. Sources tried, in order:</p>
<ul class="attempts">{attempts}</ul>
</header>
<nav class="idx">
<h2>On the march</h2>
<ol>{idx_route}</ol>
<h2>Named, not visited</h2>
<ol>{idx_rest}</ol>
<h2><a href="#context">Context only, never named</a></h2>
<ol>{idx_ctx}</ol>
{'<h2><a href="#basemap">The basemap at the head of the Gulf</a></h2>' if ctx.paleo else ''}
{'<h2><a href="#march">The line of march</a></h2>' if ctx.route else ''}
{'<h2><a href="#episodes">Episodes</a></h2>' if ctx.episodes else ''}
</nav>
"""
    body.append(basemap_section(ctx))
    body.append(march_section(ctx))
    body.append(episodes_section(ctx))
    tail = """
<a class="top" href="#">Top</a>
</div>
</body>
</html>
"""
    return head + "\n".join(body) + tail


PALEO_CONF = {"high": "the source draws it and independent evidence agrees",
              "medium": "the source draws it; an atlas-scale synthesis",
              "low": "another period's line carried forward; indicative"}


def basemap_section(ctx):
    """The basemap substitution at the head of the Gulf (Wave 4): what was drawn in
    place of the modern shoreline, from which source, and what was dropped."""
    if not ctx.paleo:
        return ""
    meta = ctx.paleo["meta"]
    summary = ctx.geo["meta"]["paleo"]["layers"]
    h = ['<h2 class="grp" id="basemap">The basemap at the head of the Gulf</h2>',
         '<p class="grp">Everywhere else the coasts, rivers and lakes are Natural Earth, the modern shoreline. At the head '
         'of the Persian Gulf, where the geography has changed more since 400 BC than anywhere on the map, the modern '
         'basemap is dropped inside a box and a reconstruction drawn as the coast instead: ' + esc(meta["legend"]) +
         '. The substitution happens once, in <code>scripts/common.py</code>, so both maps show the same picture. '
         'The dropped modern shoreline is drawn under it as a thin dotted line.</p>',
         '<section class="place" id="basemap-source"><h2>Source</h2>',
         f'<div class="cols"><dl><dt>Source</dt><dd class="reason">{esc(meta["source"])}</dd>',
         f'<dt>Licence</dt><dd>{esc(meta["licence"])}</dd>',
         f'<dt>File</dt><dd><code>{esc(meta["source_file"])}</code>, seeded into <code>data/paleo.json</code> by <code>{esc(meta["seeded_by"])}</code> on {esc(meta["seeded"])}</dd>',
         f'<dt>Processing</dt><dd class="reason">{esc(meta["processing"])}.</dd>',
         '</dl><ul class="mentions">']
    for n in meta.get("notes", []):
        h.append(f'<li><p class="txt">{esc(n)}</p></li>')
    h.append('</ul></div></section>')
    for layer, spec in ctx.paleo["layers"].items():
        sm = summary.get(layer, {})
        box = spec["replace_box"]
        h.append(f'<section class="place" id="basemap-{esc(layer)}"><h2>{esc(layer.capitalize())} layer</h2>')
        h.append(f'<p class="sub">replaced within {box[0]}–{box[2]}°E, {box[1]}–{box[3]}°N · '
                 f'{sm.get("modern_dropped", 0)} modern piece{"s" if sm.get("modern_dropped", 0) != 1 else ""} dropped · '
                 f'{sm.get("lines", 0)} reconstructed line{"s" if sm.get("lines", 0) != 1 else ""}, {sm.get("vertices", 0)} vertices · '
                 f'{sm.get("joins", 0)} join{"s" if sm.get("joins", 0) != 1 else ""} to the modern line at the box edge</p>')
        if spec.get("note"):
            h.append(f'<p class="grp">{esc(spec["note"])}</p>')
        if spec["lines"]:
            h.append('<ul class="mentions">')
            for line in spec["lines"]:
                mouth = f' · mouth at {line["mouth"][1]:.3f}, {line["mouth"][0]:.3f}' if line.get("mouth") else ""
                h.append(f'<li><p class="kind">{esc(line["name"])} <span>· {esc(line["confidence"])}: {esc(PALEO_CONF[line["confidence"]])}'
                         f' · {len(line["pts"])} vertices{mouth} · from the feature “{esc(line["feature"])}”</span></p>'
                         f'<p class="txt">{esc(line["note"])}</p></li>')
            h.append('</ul>')
        h.append('</section>')
    if meta.get("not_drawn"):
        h.append('<section class="place" id="basemap-not-drawn"><h2>In the source file, not drawn</h2><ul class="mentions">')
        for nd in meta["not_drawn"]:
            h.append(f'<li><p class="kind">{esc(nd["feature"])} <span>· {esc(nd["why"])}</span></p></li>')
        h.append('</ul></section>')
    h.append('<p class="grp">The reconstructions disagree, and which one the map follows and why is recorded in '
             '<code>docs/DECISIONS.md</code> and <code>docs/SOURCES.md</code>.</p>')
    return "\n".join(h)


def main():
    ctx = common.load_context()
    out = common.DIST / common.OUTPUTS["provenance"]
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(ctx), encoding="utf-8")
    print(f"built {out.relative_to(common.ROOT)}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())


def march_section(ctx):
    """The line of march (Waves 8-9): per leg, the numbers and a sentence of reasoning,
    the regions passed and their markers, the reconstructions considered, linking the
    passages, from data/route.json, data/legs.json and data/reconstructions.json."""
    if not ctx.route or not ctx.legs:
        return ""
    cross = getattr(ctx, "cross_links", False)
    meta = ctx.route["meta"]
    c = meta["counts"]
    by_n = {l["n"]: l for l in ctx.legs["legs"]}
    by_id = ctx.by_id
    marks = {m["id"]: m for m in ctx.route["stages"]}
    recon_meta = ctx.reconstructions["meta"]["counts"] if ctx.reconstructions else {}
    src_name = source_names(ctx)
    h = ['<h2 class="grp" id="march">The line of march</h2>',
         f'<p class="grp">The brass line on both maps is the most likely route, inferred leg by leg between the point stages and drawn '
         f'solid whatever its confidence; the uncertainty is said here and in each stage\'s entry, not in the line. '
         f'The method: {esc(meta["method"])}. Run {esc(meta["run"][:10])} in {meta["seconds"]} s; the parameters and the package '
         f'versions are in <code>data/route.json</code>, the cost model and the per-leg table in <code>docs/DECISIONS.md</code>, '
         f'what the text says about each leg, cited, in <code>data/legs.json</code>, and what the researchers identify, cited, in '
         f'<code>data/reconstructions.json</code>. Nothing here moves a point: where the inference or a researcher argues against one, '
         f'that is a number below, not a change.</p>',
         '<div class="summary">',
         f'<span><b>{c["stages_by_kind"]["point"]}</b> point stages and <b>{c["stages_by_kind"]["region"]}</b> regions passed through; <b>{c["legs"]}</b> legs, {c["path_km_total"]:,.0f} km of path against {c["chord_km_total"]:,.0f} km of chords</span>',
         f'<span><b>{c["by_confidence"]["attested"]}</b> attested, <b>{c["by_confidence"]["inferred"]}</b> inferred, <b>{c["by_confidence"]["uncertain"]}</b> uncertain, all drawn solid</span>',
         f'<span><b>{c["by_mode"]["sail"]}</b> legs by sea, each cited, and <b>{c["with_voyage"]}</b> by ship to a landing and then on foot; '
         f'<b>{c["branches"]}</b> branches where the army divided, over <b>{c["divided_legs"]}</b> legs</span>',
         f'<span>the Roman-road attractor moved <b>{c["moved_by_roads"]}</b> of {c["land_legs_compared"]} land paths by more than {meta["parameters"]["moved_km"]} km; '
         f'the reconstructions moved <b>{c["moved_by_reconstructions"]}</b> of the {c["land_legs_with_waypoints"]} with a waypoint in reach</span>',
         f'<span><b>{recon_meta.get("waypoints", 0)}</b> cited waypoints from {recon_meta.get("sources", 0)} sources, {c["waypoints_in_a_window"]} of them within a leg\'s window</span>',
         f'<span><b>{c["parasang_figures_flagged"]}</b> of {c["parasang_figures"]} parasang counts outside {meta["parameters"]["parasang_flag_range_km"][0]}–{meta["parameters"]["parasang_flag_range_km"][1]} km a parasang</span>',
         '</div>',
         '<ul class="legs">']
    # a branch is listed once, under the last leg it spans
    branch_src = {x["id"]: x for x in ctx.legs.get("branches", [])}
    branches_at = {}
    for ob in ctx.route.get("branches", []):
        branches_at.setdefault(ob["legs"][-1], []).append(ob)
    for l in ctx.route["legs"]:
        leg = by_n[l["n"]]
        d = l["diagnostics"]
        a, b = by_id[l["from"]], by_id[l["to"]]
        link = (lambda p: f'<a href="#{p["id"]}">{esc(p["name"])}</a>')
        through = ""
        if leg["through"]:
            parts = []
            for t in leg["through"]:
                r = by_id[t["id"]]
                m = marks.get(t["id"], {})
                mk = f', marker at {fmt_coord(m["point"][1], m["point"][0])}' if m.get("point") else ""
                parts.append(f'{link(r)} ({"excursion; " if t.get("excursion") else ""}{extent_words(t["extent"])}{mk})')
            through = ' <span class="c">through ' + "; ".join(parts) + "</span>"
        nums = []
        if d.get("zero_length"):
            nums.append("the two stages are one point")
        else:
            nums.append(f'path {d.get("path_km", 0):.0f} km, chord {d["chord_km"]:.0f} km' + (f' (×{d["detour"]})' if d.get("detour") else ""))
        if d.get("voyage_km") is not None:
            nums.append(f'by ship to the landing {d["voyage_km"]:.0f} km')
        for f in d.get("figures", []):
            fig = []
            if f.get("stathmoi"):
                fig.append(f'{f["stathmoi"]} stage{"s" if f["stathmoi"] != 1 else ""}')
            if f.get("parasangs"):
                fig.append(f'{f["parasangs"]} parasangs' + (" over part of them" if f.get("parasangs_partial") else ""))
            span = f'stages {f["span"][0]}–{f["span"][1]}' if f["span"] != [leg["from_seq"], leg["to_seq"]] else "this leg"
            txt = "Xenophon: " + ", ".join(fig) + f" over {span} ({f['span_km']:.0f} km)"
            if f.get("km_per_parasang") is not None:
                txt += f': {f["km_per_parasang"]:.1f} km a parasang' + (' <span class="flag">outside 4.5–6.5</span>' if f.get("parasang_flag") else "")
            elif f.get("km_per_stathmos") is not None:
                txt += f': {f["km_per_stathmos"]:.0f} km a stage'
            nums.append(txt)
        runs = d.get("runs", {})
        if runs.get("no_roads"):
            nr = runs["no_roads"]
            nums.append(f'roads moved the path by up to {nr["moved_max_km"]:.1f} km' if nr.get("moved") else "roads did not move the path")
            nums.append(f'{d["road_share"] * 100:.0f}% on a road')
        if d.get("reconstruction_waypoints_used"):
            nrc = runs.get("no_reconstructions", {})
            nums.append(f'the reconstructions moved the path by up to {nrc["moved_max_km"]:.1f} km' if nrc.get("moved") else "the reconstructions did not move the path")
        if leg["halt_days"]:
            nums.append(f'{leg["halt_days"]} day{"s" if leg["halt_days"] != 1 else ""} halted at {esc(b["name"])}')
        for hw in leg.get("halts_within", []):
            nums.append(f'{hw["days"]} days halted among the {esc(by_id[hw["stage"]]["name"])}')
        why = [esc(l.get("sentence", ""))]
        if l["mode"] == "sail":
            sw = leg["sail"]
            why.append("By sea because " + ("the text says so" if sw["why"] == "cited" else "no land path joins the stages: it must have been") + f' ({sw["ref"]}).')
        if leg.get("voyage"):
            v = leg["voyage"]
            why.append(f'By ship first, as the text says ({v["ref"]}), to the landing drawn at {esc(v["identification"])} '
                       f'({fmt_coord(v["lat"], v["lon"])}; {esc(src_name.get(v["source"], v["source"]))} p. {esc(v["page"])}; {esc(v["coord_method"]["detail"])}). {esc(v["note"])}')
        if d.get("constraints_applied"):
            why.append("Constraints: " + "; ".join(esc(x) for x in d["constraints_applied"]) + ".")
        if d.get("constraints_dropped"):
            why.append("Dropped: " + "; ".join(esc(x) for x in d["constraints_dropped"]) + ".")
        if d.get("endpoint_snapped_km"):
            why.append("A stage in the sea on the mask, routed from the nearest land cell: " + "; ".join(f'{esc((a if k == "from" else b)["name"])} {v} km' for k, v in d["endpoint_snapped_km"].items()) + "; the point is not moved.")
        if d.get("unroutable") or d.get("sail_unroutable"):
            why.append(esc(d.get("note")) + ".")
        wps = d.get("reconstruction_waypoints", [])
        if wps:
            items = []
            for w in wps:
                where = "" if w["in_window"] else f', {w["km_from_nearest_endpoint"]:.0f} km from the leg and out of reach'
                ours = f', {w["km_from_our_point"]:.0f} km from our point' if w.get("km_from_our_point") is not None and w.get("stage") else ""
                items.append(f'{esc(src_name.get(w["source"], w["source"]))} p. {esc(str(w["page"]))}: {esc(w["what"])}, {esc(w.get("identification") or "")}{ours}{where}')
            why.append(f'Reconstructions considered ({d.get("reconstruction_waypoints_used", 0)} within the window, attracting): ' + "; ".join(items) + ".")
        for n in leg.get("notes", []):
            why.append(esc(n))
        for t in leg["through"]:
            why.append(f'{esc(by_id[t["id"]]["name"])}: {esc(t["note"])}')
        refs = ""
        if leg["refs"]:
            if cross:
                refs = " · ".join(f'<a href="{common.OUTPUTS["text"]}#{ctx.text_index.resolve(r)}">{esc(r)}</a>' for r in leg["refs"])
            else:
                refs = " · ".join(esc(r) for r in leg["refs"])
        clues = "; ".join(esc(x["text"]) for x in leg["clues"])
        mode = "by ship, then march" if leg.get("voyage") else l["mode"]
        h.append(f'<li id="leg-{l["n"]}"><p class="hd"><span class="n">{l["n"]}</span><b>{link(a)} → {link(b)}</b>'
                 f'<span class="c{" unc" if l["confidence"] == "uncertain" else ""}">{mode}, {l["confidence"]}</span>{through}</p>'
                 f'<p class="nums">{" · ".join(nums)}</p>'
                 f'<p class="why">{" ".join(why)}</p>'
                 + (f'<p class="refs">In the text: {refs}. {clues}.</p>' if refs else ""))
        for ob in branches_at.get(l["n"], []):
            h.append(branch_entry(ctx, ob, branch_src[ob["id"]], link, cross))
        h.append("</li>")
    h.append("</ul>")
    h.append('<p class="grp">Marsh, desert going, season and snow are not modelled; the roads are those of c. AD 150, five centuries '
             'after the march, and the reconstructions are what their authors could read and walk, which is why every leg is run with '
             'and without each. A march never crosses water; a leg is by sea only where the text says so or no land path exists. '
             'Parasangs are a diagnostic, not a target: Herodotus\' parasang is 30 stadia, about 5.3 km, and '
             'a low figure may be an hour\'s march on rough ground (Paradeisopoulos 2014) rather than an error.</p>')
    return "\n".join(h)


def episodes_section(ctx):
    """The episodes (Wave 10, Phase 3): one entry each, by book in text order, saying
    where the text puts it, how surely, why, and whether the maps draw it."""
    if not ctx.episodes:
        return ""
    cross = getattr(ctx, "cross_links", False)
    eps = common.episodes_for_drawing(ctx)
    c = common.episode_counts(ctx.episodes)
    by_id = ctx.by_id
    h = ['<h2 class="grp" id="episodes">Episodes</h2>',
         f'<p class="grp">The memorable incidents of the text, {c["episodes"]} of them, numbered by book (II.3 is the third of Book II), '
         'each cited and placed as the text allows: at a place it names, at a share along a leg, in a region, or nowhere. An episode '
         'is drawn on the maps, as a diamond beside the place, where that location is high; the place\'s own coordinate has its entry '
         'above, with its own confidence. The highlights, chosen by the owner and listed in <code>data/episodes.json</code>, show at '
         'every zoom on the interactive map and alone on the SVG; the other drawn episodes appear on zooming in or on choosing their '
         'book. The rest are listed here and in the map\'s list, with the reason, until a location is found.</p>',
         '<div class="summary">',
         f'<span><b>{c["drawn"]}</b> drawn, <b>{c["highlights"]}</b> of them highlights</span>',
         f'<span>located at a place <b>{c["located"]["place"]}</b>, on a leg <b>{c["located"]["leg"]}</b>, in a region <b>{c["located"]["region"]}</b>, not locatable <b>{c["located"]["none"]}</b></span>',
         f'<span>location high <b>{c["by_confidence"]["high"]}</b>, medium <b>{c["by_confidence"]["medium"]}</b>, low <b>{c["by_confidence"]["low"]}</b></span>',
         '</div>']
    book = 0
    for e in eps:
        if e["book"] != book:
            if book:
                h.append("</ul>")
            book = e["book"]
            h.append(f'<h3 class="bk">Book {common.ROMAN_BOOKS[book - 1]}</h3><ul class="legs">')
        if e.get("place"):
            where = f'at <a href="#{e["place"]}">{esc(by_id[e["place"]]["name"])}</a>'
        elif e.get("leg"):
            where = f'on <a href="#leg-{e["leg"]}">{esc(e["where"])}</a>'
        elif e.get("region"):
            where = f'in <a href="#{e["region"]}">{esc(by_id[e["region"]]["name"])}</a>'
        else:
            where = "not locatable"
        status = ("a highlight" if e["hl"] else "drawn as you zoom in") if e["drawn"] else "not drawn"
        if cross:
            refs = " · ".join(f'<a href="{common.OUTPUTS["text"]}#{ctx.text_index.resolve(r)}">{esc(r)}</a>' for r in e["refs"])
            refs += f' · <a href="{common.OUTPUTS["map"]}#ep-{e["id"]}">On the map</a>'
        else:
            refs = " · ".join(esc(r) for r in e["refs"])
        h.append(f'<li id="ep-{e["id"]}"><p class="hd"><span class="n ep">{esc(e["n"])}</span><b>{esc(e["title"])}</b>'
                 f'<span class="c{" hl" if e["hl"] else ""}">{status}</span></p>'
                 f'<p class="nums">{where} · location {e["confidence"]}</p>'
                 f'<p class="why">{esc(e["summary"])}</p>'
                 f'<p class="refs">Placed: {esc(e["note"])}</p>'
                 f'<p class="refs">In the text: {refs}</p></li>')
    h.append("</ul>")
    return "\n".join(h)


def branch_entry(ctx, ob, br, link, cross):
    """A branch (Wave 10, Phase 5) under the last leg it spans: the body, its leader and
    size, its way and how it was drawn, the clues and the notes, the passages."""
    by_id = ctx.by_id
    d = ob["diagnostics"]
    nums = [f'path {d.get("path_km", 0):.0f} km, chord {d["chord_km"]:.0f} km']
    runs = d.get("runs", {})
    if runs.get("no_roads"):
        nr = runs["no_roads"]
        nums.append(f'roads moved the path by up to {nr["moved_max_km"]:.1f} km' if nr.get("moved") else "roads did not move the path")
    if d.get("constraints_applied"):
        nums.append("constraints: " + "; ".join(esc(x) for x in d["constraints_applied"]))
    span = f'legs {ob["legs"][0]}–{ob["legs"][-1]}' if len(ob["legs"]) > 1 else f'leg {ob["legs"][0]}'
    if cross:
        refs = " · ".join(f'<a href="{common.OUTPUTS["text"]}#{ctx.text_index.resolve(r)}">{esc(r)}</a>' for r in br["refs"])
    else:
        refs = " · ".join(esc(r) for r in br["refs"])
    clues = "; ".join(f'{esc(c["text"])} ({c["ref"]})' for c in br["clues"])
    return (f'<div class="branch" id="branch-{ob["id"]}"><p class="hd"><span class="n">{esc(ob["case"])}</span>'
            f'<b>{esc(ob["name"][0].upper() + ob["name"][1:])}: {link(by_id[ob["from"]])} → {link(by_id[ob["to"]])}</b>'
            f'<span class="c{" unc" if ob["confidence"] == "uncertain" else ""}">branch over {span}, {"by sea" if ob["mode"] == "sail" else "march"}, {ob["confidence"]}</span></p>'
            f'<p class="nums">{esc(br["unit"])}; led by {esc(br["who"])}; {esc(br["size"])} · {" · ".join(nums)}</p>'
            f'<p class="why">{esc(ob["sentence"])} {" ".join(esc(n) for n in br["notes"])}</p>'
            f'<p class="refs">In the text: {refs}. {clues}.</p></div>')


def extent_words(ext):
    """One phrase for a region's extent (data/legs.json through[].extent)."""
    if ext["kind"] == "polygon":
        return "the areas.json polygon"
    if ext["kind"] == "unknown":
        return "extent unknown, constrains nothing"
    if ext.get("shape") == "disc":
        return f"an argued disc of {ext['radius_km']} km about the label"
    if ext.get("shape") == "corridor":
        return f"an argued corridor within {ext['max_km']} km of {'the coast' if ext.get('coast') else 'the ' + ext.get('river', '').replace('_river', '').replace('_', ' ')}"
    return "an argued polygon"


def source_names(ctx):
    """'Ainsworth 1844' from a source's citation."""
    out = {}
    for s in (ctx.reconstructions or {}).get("sources", []):
        author = s["citation"].split(",")[0]
        year = re.search(r"\((\d{4})\)", s["citation"])
        out[s["id"]] = f"{author} {year.group(1) if year else ''}".strip()
    return out
