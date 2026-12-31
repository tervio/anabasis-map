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
import unicodedata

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
  font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:19.5px;line-height:1.45;
  -webkit-font-smoothing:antialiased;
}
a{color:var(--coast);text-decoration:none}
a:hover{text-decoration:underline}
.page{max-width:1280px;margin:0 auto;padding:32px 24px 120px}
header h1{font-family:Spectral,Georgia,serif;font-weight:400;font-size:39px;line-height:1.1;margin:0 0 8px}
header p{max-width:var(--measure);margin:0 0 10px;color:var(--ink-dim)}
header p.lede{color:var(--ink);font-family:Spectral,Georgia,serif;font-size:22px}
.summary{display:flex;flex-wrap:wrap;gap:8px 22px;margin:18px 0 6px;font-size:17.5px;color:var(--ink-dim)}
.summary b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums}
.attempts{font-size:16px;color:var(--ink-dim);margin:6px 0 0}
.attempts li{margin:2px 0}
nav.idx{margin:26px 0 34px;padding:14px 16px;border:1px solid var(--edge);background:var(--panel);border-radius:2px}
nav.idx h2{font-size:16px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-dim);margin:0 0 8px;font-weight:600}
nav.idx ol{list-style:none;margin:0;padding:0;columns:4 225px;column-gap:18px;font-size:17px}
nav.idx ol li{break-inside:avoid;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
nav.idx .seq{color:var(--route);font-variant-numeric:tabular-nums;display:inline-block;width:2.2em;text-align:right;margin-right:6px}
nav.idx .off{color:var(--ink-dim);display:inline-block;width:2.2em;text-align:right;margin-right:6px}
nav.idx h2+ol{margin-bottom:12px}
section.place{border-top:1px solid var(--edge);padding:20px 0 22px;scroll-margin-top:12px}
section.place:target{background:color-mix(in srgb,var(--route) 10%,transparent);box-shadow:0 0 0 14px color-mix(in srgb,var(--route) 10%,transparent)}
section.place h2{font-family:Spectral,Georgia,serif;font-weight:500;font-size:28.5px;margin:0 0 2px;line-height:1.15}
section.place h2 .stage{font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:16px;color:var(--route);margin-left:10px;font-weight:600;vertical-align:middle}
section.place .sub{color:var(--ink-dim);font-size:17.5px;margin:0 0 12px}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:12px 36px}
dl{margin:0;display:grid;grid-template-columns:auto minmax(0,1fr);gap:4px 14px;font-size:17.5px;align-content:start}
dt{color:var(--ink-dim)}
dd{margin:0;font-variant-numeric:tabular-nums}
dd,li,p,code{overflow-wrap:anywhere}
dd.method{color:var(--route)}
dd.reason{font-family:Spectral,Georgia,serif;font-size:19px;line-height:1.5}
dd.far{color:var(--route)}
.mentions{margin:0;padding:0;list-style:none;font-size:17.5px}
.mentions li{padding:6px 0 0;margin:6px 0 0;border-top:1px dashed var(--edge)}
.mentions .kind{color:var(--route);font-size:16px}
.mentions .kind span{color:var(--ink-dim)}
.mentions .txt{font-family:Spectral,Georgia,serif;font-size:19px;line-height:1.45;margin:1px 0 0}
.mentions .refs{font-size:16px;color:var(--ink-dim)}
.links{display:flex;flex-wrap:wrap;gap:6px 18px;margin:14px 0 0;font-size:17.5px}
.top{position:fixed;right:16px;bottom:16px;font-size:16px;background:var(--panel);border:1px solid var(--edge);padding:4px 9px;border-radius:2px}
h2.grp{font-family:Spectral,Georgia,serif;font-weight:400;font-size:31px;margin:48px 0 6px;padding-top:18px;border-top:2px solid var(--edge)}
p.grp{color:var(--ink-dim);max-width:var(--measure);margin:0 0 18px}
section.context h2{font-style:italic;color:var(--ink-dim)}
.plab{font-size:14.5px;letter-spacing:.14em;font-weight:600}
.legs{margin:0;padding:0;list-style:none}
.legs li{border-top:1px dashed var(--edge);padding:9px 0 8px;font-size:17.5px}
.legs .hd{margin:0 0 2px}
.legs .hd b{font-weight:600}
.legs .hd .n{color:var(--route);font-variant-numeric:tabular-nums;display:inline-block;width:2.4em}
.legs .hd .c{color:var(--ink-dim);margin-left:8px}
.legs .hd .c.unc{color:var(--route)}
.legs .nums{color:var(--ink-dim);font-variant-numeric:tabular-nums;margin:0 0 2px;font-size:16px}
.legs .why{font-family:Spectral,Georgia,serif;font-size:18px;line-height:1.45;margin:0}
.legs .refs{font-size:16px;color:var(--ink-dim);margin:2px 0 0}
.legs .flag{color:var(--route)}
.legs .branch{margin:8px 0 2px 2.4em;padding:6px 0 0 10px;border-left:2px solid var(--route-dim)}
dl.terms{grid-template-columns:minmax(9em,auto) minmax(0,var(--measure));justify-content:start;gap:6px 18px;margin:6px 0 18px}
dl.terms dt{color:var(--ink)}
dfn{font-style:normal;font-weight:600}
dfn:target{background:color-mix(in srgb,var(--route) 18%,transparent)}
a.term{color:inherit;border-bottom:1px dotted var(--ink-dim)}
a.term:hover{color:var(--coast);text-decoration:none}
p.legidx{font-size:17px;color:var(--ink-dim);margin:4px 0;line-height:1.7}
p.legidx a{margin-right:4px;font-variant-numeric:tabular-nums}
section.leg .sub{font-family:Spectral,Georgia,serif;font-size:19.5px;color:var(--ink);max-width:var(--measure)}
section.branch{margin-left:2.4em;padding-left:14px;border-left:2px solid var(--route-dim)}
.legs .hd .c.hl{color:var(--episode)}
.legs .hd .n.ep{color:var(--episode);width:3.4em}
h3.bk{font-family:Spectral,Georgia,serif;font-weight:500;font-size:23.5px;margin:26px 0 2px}
dd .src{color:var(--ink-dim);font-family:"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif;font-size:17px}
/* the measure and the right margin, as on the text page (docs/DECISIONS.md): prose and lists
   no wider than --measure, hyphens in all running text, justified only where the column is
   about 600 px or wider; the two-column entries, citations, figures and notes ragged */
.legs,ul.attempts,section>.mentions,p.legidx,section.place>.sub,dl dd,.cols>.mentions{max-width:var(--measure)}
header p,p.grp,section.leg .sub,.legs .why,.mentions .txt,dl dd{-webkit-hyphens:auto;hyphens:auto;hyphenate-limit-chars:7 3 4;text-wrap:pretty}
code,.attempts,.links,dd a[href^="http"]{-webkit-hyphens:manual;hyphens:manual}
@media (min-width:650px){header p:not(.attempts):not(.links),p.grp,section>.mentions .txt,.legs .why{text-align:justify}}
@media (min-width:720px){section.leg .sub{text-align:justify}}
@media (min-width:850px){dl.terms dd{text-align:justify}}
.legs .branch .why{text-align:left}
@media (max-width:940px){
  .page{padding:20px 16px 80px}
  .cols{grid-template-columns:1fr}
}
"""


def fmt_coord(lat, lon):
    return f"{lat:.4f}, {lon:.4f}"


def build(ctx):
    prov = ctx.provenance
    if prov is None:
        raise ValueError(f"{common.PROVENANCE.name} is missing; run scripts/fetch_pleiades.py")
    entries = prov["places"]
    raids = common.sortie_places(ctx)
    # the places a sortie reached stand after the stages, in its order
    places = common.in_page_order(ctx.places["places"])
    n_st = len(common.route_of(ctx.places["places"]))
    places = places[:n_st] + [ctx.by_id[v] for v in raids] + [p for p in places[n_st:] if p["id"] not in raids]
    route_len = len(common.route_of(ctx.places["places"]))
    cross = getattr(ctx, "cross_links", False)   # Wave 3: links to the map and the text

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
    idx_route += "".join(
        f'<li><span class="off">·</span><a href="#{v}">{esc(ctx.by_id[v]["name"])}</a> (<a href="#branch-{br["id"]}">{esc(br["name"])}</a>)</li>'
        for v, br in raids.items())
    idx_rest = "".join(
        f'<li><span class="off">·</span><a href="#{p["id"]}">{esc(p["name"])}</a></li>'
        for p in places if not p.get("route_sequence") and not p.get("context") and p["id"] not in raids)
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
    body = [questions_section(ctx)]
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
        if p["id"] in raids:
            stage = f'<span class="stage">{esc(raids[p["id"]]["name"])}, from {esc(ctx.by_id[raids[p["id"]]["from"]]["name"])} and back</span>'
        h.append(f'<h2>{esc(p["name"])}{stage}</h2>')
        sub = p["feature_type"] + (" · " + p["modern"] if p.get("modern") else "")
        if common.also_names(p):
            sub += " · also " + ", ".join(common.also_names(p))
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
                h.append(f'<dt>The line</dt><dd>leg {lg["n"]} <a href="#leg-{lg["n"]}">{esc(ctx.by_id[lg["from"]]["name"])} → {esc(ctx.by_id[lg["to"]]["name"])}</a> ({lg["mode"]}, {lg["confidence"]}): {esc(lg.get("sentence", ""))}</dd>')
        if p["id"] in raids and ctx.route:
            ob = next(b for b in ctx.route["branches"] if b["id"] == raids[p["id"]]["id"])
            h.append(f'<dt>The line</dt><dd><a href="#branch-{ob["id"]}">{esc(ob["case"])}, {esc(ob["name"])}</a> ({ob["confidence"]}): {esc(ob["sentence"])}</dd>')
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
            h.append('<p class="links"><span>A background label on the map; not selectable</span></p>')
        elif cross:
            h.append(f'<p class="links"><a href="{common.OUTPUTS["map"]}#{p["id"]}">On the map</a></p>')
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
<style>
{common.font_css()}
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
a gazetteer; the places added later take Pleiades' own points. This page records that honestly, and then records what
<a href="https://pleiades.stoa.org/">Pleiades</a> says for each place: the matching entry, found by name and confirmed
by proximity, and the distance between its representative point and ours. Nothing is moved to fit a gazetteer: a point
moves only by a sourced correction the project's owner approved, and its entry then says so, with the old position and
the sources. A large distance is a discrepancy for a human to judge, not an error that has been corrected. Pleiades data
is CC-BY 3.0, copyright its contributors.</p>
<div class="summary">
<span><b>{len(matched)}</b> of {n} matched to Pleiades</span>
<span><b>{sum(1 for p in places if p.get("alternatives"))}</b> with an alternative location</span>
<span><b>{sum(1 for p in places if p.get("context"))}</b> context only</span>
<span><b>{len(ppl)}</b> peoples and nations, {n_enc} met on the march, {len(areas)} with an extent ({sum(1 for a in areas.values() if a.get("map"))} from a cited map, {sum(1 for a in areas.values() if not a.get("map"))} argued from the text)</span>
<span><b>{within5}</b> within 5 km</span>
<span>median distance <b>{median:.1f} km</b></span>
{"".join(f'<span><b>{by_method[k]}</b> {METHOD[k]}</span>' for k in METHOD if by_method.get(k))}
</div>
{('<p class="links"><a href="' + common.OUTPUTS["map"] + '">The interactive map</a><a href="' + common.OUTPUTS["text"] + '">The text</a><a href="' + common.OUTPUTS["about"] + '">About</a></p>') if cross else ''}
<p class="attempts">Compiled {esc(meta.get("compiled", ""))}, Pleiades from {esc(meta.get("pleiades_snapshot") or "no source")}. Sources tried, in order:</p>
<ul class="attempts">{attempts}</ul>
</header>
<nav class="idx">
{'<h2><a href="#open-questions">Open questions</a></h2>' if ctx.questions else ''}
<h2>On the march</h2>
<ol>{idx_route}</ol>
<h2>Named, not visited</h2>
<ol>{idx_rest}</ol>
<h2><a href="#context">Context only, never named</a></h2>
<ol>{idx_ctx}</ol>
{'<h2><a href="#basemap">Where the basemap is ancient</a></h2>' if ctx.paleos else ''}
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
    """Where the basemap is a reconstruction (Wave 4, and the gulfs of 2026-12-31): region by
    region, what was drawn in place of the modern lines, from which source, and what was
    dropped."""
    if not ctx.paleos:
        return ""
    summaries = {r["id"]: r["layers"] for r in ctx.geo["meta"]["paleo"]["regions"]}
    plural = lambda n, word: f"{n} {word}{'' if n == 1 else 's'}"
    names = [p["title"][0].lower() + p["title"][1:] for p in ctx.paleos]
    h = ['<h2 class="grp" id="basemap">Where the basemap is ancient</h2>',
         '<p class="grp">The coasts, rivers and lakes are the modern ones (Natural Earth, HydroRIVERS), except where the geography '
         'has changed most since 400 BC and a source draws it as it was: ' + esc(", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]) +
         '. There the modern lines are dropped inside a box and the reconstruction drawn as the coast instead; a lake is simply added. What was dropped, the '
         'modern shoreline and the modern course of a river Xenophon names, stays on the map as a thin dotted line. Elsewhere the '
         'rivers run in their modern beds, which in the plains are not always the ancient ones: the Pyramus is said to have reached the '
         'sea at Mallus, but where the Cilician rivers ran about 400 BC is unresolved, so they are left as they are.</p>']
    seen = set()
    for p in ctx.paleos:
        meta, rid = p["meta"], p["id"]
        pre = "basemap" if rid == "gulf" else f"basemap-{rid}"
        h.append(f'<section class="place" id="{pre}-source"><h2>{esc(p["title"])}</h2>')
        h.append(f'<div class="cols"><dl><dt>Source</dt><dd class="reason">{esc(meta["source"])}</dd>'
                 f'<dt>Licence</dt><dd>{esc(meta["licence"])}</dd>'
                 f'<dt>File</dt><dd><code>{esc(meta["source_file"])}</code>, seeded into <code>data/{meta["seeded_by"].split("/")[-1][5:-3]}.json</code> by <code>{esc(meta["seeded_by"])}</code> on {esc(meta["seeded"])}</dd>'
                 f'<dt>Processing</dt><dd class="reason">{esc(meta["processing"])}.</dd></dl>')
        notes = [n for n in meta.get("notes", []) if n not in seen]
        if notes:
            h.append('<ul class="mentions">' + "".join(f'<li><p class="txt">{esc(n)}</p></li>' for n in notes) + '</ul>')
        h.append('</div></section>')
        for layer, spec in p["layers"].items():
            sm = summaries.get(rid, {}).get(layer, {})
            box = spec.get("replace_box")
            h.append(f'<section class="place" id="{pre}-{esc(layer)}"><h2>{esc(p["title"])}: {esc(layer.replace("_", " "))}</h2>')
            if layer == "added_lakes":
                h.append(f'<p class="sub">{plural(sm.get("lines", 0), "lake")} drawn, {sm.get("vertices", 0)} vertices</p>')
            elif box is None:
                h.append(f'<p class="sub">{sm.get("replaced_km", 0)} km of the modern bed replaced, {sm.get("vertices", 0)} vertices</p>')
            else:
                h.append(f'<p class="sub">replaced within {box[0]}–{box[2]}°E, {box[1]}–{box[3]}°N · '
                     f'{plural(sm.get("modern_dropped", 0), "modern piece")} dropped · '
                     f'{plural(sm.get("lines", 0), "reconstructed line")}, {sm.get("vertices", 0)} vertices · '
                     f'{plural(sm.get("joins", 0), "join")} to the modern line at the box edge</p>')
            if spec.get("note"):
                h.append(f'<p class="grp">{esc(spec["note"])}</p>')
            if spec["lines"]:
                h.append('<ul class="mentions">')
                said = set()
                for line in spec["lines"]:
                    mouth = f' · mouth at {line["mouth"][1]:.3f}, {line["mouth"][0]:.3f}' if line.get("mouth") else ""
                    h.append(f'<li><p class="kind">{esc(line["name"])} <span>· {esc(line["confidence"])}: {esc(PALEO_CONF[line["confidence"]])}'
                             f' · {len(line["pts"])} vertices{mouth} · from the feature “{esc(line["feature"])}”</span></p>'
                             + (f'<p class="txt">{esc(line["note"])}</p>' if line["note"] not in said else "") + '</li>')
                    said.add(line["note"])
                h.append('</ul>')
            h.append('</section>')
        nd = [n for n in meta.get("not_drawn", []) if n["feature"] not in seen]
        if nd:
            h.append(f'<section class="place" id="{pre}-not-drawn"><h2>In the same source, not drawn</h2><ul class="mentions">')
            h += [f'<li><p class="kind">{esc(n["feature"])} <span>· {esc(n["why"])}</span></p></li>' for n in nd]
            h.append('</ul></section>')
        seen |= set(meta.get("notes", [])) | {n["feature"] for n in meta.get("not_drawn", [])}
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


GITHUB = "https://github.com/tervio/anabasis-map/blob/master/"

# The fixed vocabulary of the leg cards (Wave 10, Phase 6): every term defined once in
# the method summary, with an anchor #term-<key>; a card links each term it uses through
# Terms, and the build fails on a term the summary does not define.
TERMS = {
    "path": ("least-cost path", "The way the inference finds between two stages: the cheapest route over the ETOPO 2022 relief at 15 arc-seconds (about 450 m), each step to one of 16 neighbouring cells costing its walking time; exact and deterministic (Dijkstra)."),
    "time": ("walking time", "Tobler's hiking function on the slope in the direction of travel, v = 6 exp(−3.5 |s + 0.05|) km/h: fastest on a gentle descent, slower uphill and down steep slopes. The hours a card gives measure the path's difficulty; they are not a day count."),
    "chord": ("chord", "The straight line between the two stages; the path's length over the chord's is the detour."),
    "water": ("water impassable", "A march never touches a water cell of the mask, which is drawn from the vector coasts and lakes (with the Gulf head of c. 400 BC), never from elevation; the run fails if a march path crosses water."),
    "river": ("river barrier", "Every HydroRIVERS reach of 10 m³/s or more is a line one cell wide priced by its mean discharge: an hour, and an hour more per 100 m³/s, to cross; from 300 m³/s impassable except within 3 km of a crossing the text gives (a river stage, a via point, an end on the river)."),
    "extent": ("extent", "Where a region stage lies for the path: the region's polygon in data/areas.json, or an extent argued from the text (a disc about the label, a corridor along a river or the coast, a polygon), or unknown, which constrains nothing. The path must enter each region's extent in order; the region's marker is the midpoint of the path's run inside it."),
    "constraint": ("constraint", "What a clue of the text imposes on the path: a river kept on one side (bank), a river or the coast followed (corridor), a place passed (via), an area or a place kept clear of (avoid), the sea kept away from (inland). A constraint the stages themselves contradict is dropped, and the card says so."),
    "attractor": ("attractor", "A tested influence: the Roman roads of c. AD 150 (Itiner-e) and the researchers' cited waypoints (data/reconstructions.json) lower the cost near them and never force the path. Every march is run with and without each, and the card says how far each moved it; a move under 1 km counts as none."),
    "snapped": ("snapped", "A stage on a water cell of the mask (a harbour, or a point the coast puts at sea) is routed from the nearest land cell, and a sea leg from the nearest water cell; the distance is recorded and the point never moved."),
    "parasang": ("parasang diagnostic", "The length of the path between the stages a figure of Xenophon's counts, over its parasangs. Herodotus' parasang is 30 stadia, about 5.3 km; Xenophon's often comes out shorter, which may be an hour's march on rough ground rather than an error."),
    "flag": ("flagged", "A figure whose kilometres a parasang fall outside 4.5–6.5; outside 2.5–8 it disagrees with the text and makes the leg uncertain."),
    "attested": ("attested", "The text names the road, pass, valley or crossing, and the path follows it."),
    "inferred": ("inferred", "The least-cost path meets no contradiction in the text."),
    "uncertain": ("uncertain", "An end is a reconstructed point, a figure disagrees with the text, the text gives no landing or no way, or no path was found. Drawn solid like every leg; the uncertainty is said here and in the sidebar."),
    "cited": ("sail, cited", "The text says the body whose line is drawn went by ship. The path is the shortest water path, kept near the coast where the text implies coasting."),
    "must": ("sail, must have been", "No land path joins the stages, so the body went by sea. No leg needs this today."),
    "voyage": ("voyage", "A march leg whose body went first by ship: the water path to the landing, then the march from it. A landing the text does not name is argued from a cited source and makes the leg uncertain."),
    "branch": ("branch", "Another large body's way where the army divided, run like a leg between the stages where it parted and rejoined, drawn thin on the maps. The line is the way of the body Xenophon was with (docs/DECISIONS.md, the divided marches D1 to D4). The raid on Asidates from Pergamum and back is drawn the same way (D29)."),
    "divided": ("divided", "A leg a branch spans: the army was more than one body there."),
}


class Terms:
    """Links to the summary's definitions, remembering which terms the cards used."""

    def __init__(self):
        self.used = set()

    def __call__(self, key, text=None):
        self.used.add(key)
        label = TERMS[key][0] if key in TERMS else key
        return f'<a class="term" href="#term-{key}">{esc(text or label)}</a>'


def march_section(ctx):
    """The line of march (Waves 8-10): a method summary that defines the cards' terms
    once, then one card per leg in the form of the place cards, each branch's card
    after the last leg it spans (Wave 10, Phase 6). From data/route.json,
    data/legs.json and data/reconstructions.json."""
    if not ctx.route or not ctx.legs:
        return ""
    T = Terms()
    meta = ctx.route["meta"]
    c = meta["counts"]
    p = meta["parameters"]
    recon_meta = ctx.reconstructions["meta"]["counts"] if ctx.reconstructions else {}
    branch_src = {x["id"]: x for x in ctx.legs.get("branches", [])}
    branches_at = {}
    for ob in ctx.route.get("branches", []):
        # a sortie spans no leg: its card follows the leg that ends where it set out
        n = ob["legs"][-1] if ob["legs"] else next(l["n"] for l in ctx.legs["legs"] if l["to_seq"] == ob["from_seq"])
        branches_at.setdefault(n, []).append(ob)
    cards = []
    for l in ctx.route["legs"]:
        cards.append(leg_card(ctx, l, T))
        for ob in branches_at.get(l["n"], []):
            cards.append(branch_card(ctx, ob, branch_src[ob["id"]], T))
    missing = sorted(T.used - set(TERMS))
    if missing:
        raise ValueError("leg cards use terms the method summary does not define: " + ", ".join(missing))
    idx = " ".join(f'<a href="#leg-{l["n"]}">{l["n"]}</a>' for l in ctx.route["legs"])
    idx_b = " ".join(f'<a href="#branch-{b["id"]}">{esc(b["case"])} {esc(b["name"])}</a>' for b in ctx.route.get("branches", []))
    terms = "".join(f'<dt><dfn id="term-{k}">{esc(label)}</dfn></dt><dd>{esc(text)}</dd>' for k, (label, text) in TERMS.items())
    h = ['<h2 class="grp" id="march">The line of march</h2>',
         '<section class="method" id="method">',
         '<p class="grp">The brass line on the map is the most likely route, inferred leg by leg between the point stages and drawn '
         'solid whatever its confidence: the uncertainty is said in words, on each leg\'s card below and in the map\'s sidebar, not in '
         'the line. What Xenophon says of each leg, cited, is in <code>data/legs.json</code>; what the researchers identify, cited, in '
         '<code>data/reconstructions.json</code>; the inference is <code>scripts/infer_route.py</code> and its reasoning '
         f'<code>docs/DECISIONS.md</code>, in the repository (<a href="{GITHUB}scripts/infer_route.py">the script</a>, '
         f'<a href="{GITHUB}docs/DECISIONS.md">the decisions</a> on GitHub). Nothing here moves a point: where the inference or a '
         'researcher argues against one, that is a number on a card, not a change. Marsh, desert going, season and snow are not '
         'modelled, and the roads are five centuries later than the march, which is why every attractor is tested.</p>',
         '<div class="summary">',
         f'<span><b>{c["stages_by_kind"]["point"]}</b> point stages and <b>{c["stages_by_kind"]["region"]}</b> regions passed through; '
         f'<b>{c["legs"]}</b> legs, {c["path_km_total"]:,.0f} km of path against {c["chord_km_total"]:,.0f} km of chords</span>',
         f'<span><b>{c["by_confidence"]["attested"]}</b> attested, <b>{c["by_confidence"]["inferred"]}</b> inferred, <b>{c["by_confidence"]["uncertain"]}</b> uncertain</span>',
         f'<span><b>{c["by_mode"]["sail"]}</b> legs by sea and <b>{c["with_voyage"]}</b> by ship to a landing, each cited; '
         f'<b>{c["branches"] - c["sorties"]}</b> branches over <b>{c["divided_legs"]}</b> divided legs, and <b>{c["sorties"]}</b> raid out and back</span>',
         f'<span>the roads moved <b>{c["moved_by_roads"]}</b> of {c["land_legs_compared"]} land paths; '
         f'the reconstructions <b>{c["moved_by_reconstructions"]}</b> of the {c["land_legs_with_waypoints"]} with a waypoint in reach '
         f'({recon_meta.get("waypoints", 0)} waypoints from {recon_meta.get("sources", 0)} sources)</span>',
         f'<span><b>{c["parasang_figures_flagged"]}</b> of {c["parasang_figures"]} parasang counts flagged</span>',
         f'<span>run {esc(meta["run"][:10])}, {meta["seconds"]} s; parameters and versions in <code>data/route.json</code></span>',
         '</div>',
         '<h3 class="bk">The terms the cards use</h3>',
         f'<dl class="terms">{terms}</dl>',
         f'<p class="legidx">Legs: {idx}</p>',
         f'<p class="legidx">Branches: {idx_b}</p>' if idx_b else "",
         '</section>']
    return "\n".join(h + cards)


def _refs(ctx, refs):
    if getattr(ctx, "cross_links", False):
        return ", ".join(f'<a href="{common.OUTPUTS["text"]}#{ctx.text_index.resolve(r)}">{esc(r)}</a>' for r in refs)
    return ", ".join(esc(r) for r in refs)


def _plink(p):
    return f'<a href="#{p["id"]}">{esc(p["name"])}</a>'


def _attractors(d, T):
    """What the roads and the reconstructions did to a march, for a card."""
    runs = d.get("runs", {})
    out = []
    if runs.get("no_roads"):
        nr = runs["no_roads"]
        moved = f'moved the path by up to {nr["moved_max_km"]:.1f} km' if nr.get("moved") else "did not move the path"
        out.append(f'roads {moved} ({d.get("road_share", 0) * 100:.0f}% of it on a road)')
    if d.get("reconstruction_waypoints_used"):
        nrc = runs.get("no_reconstructions", {})
        out.append(f'reconstructions moved it by up to {nrc["moved_max_km"]:.1f} km' if nrc.get("moved") else "reconstructions did not move it")
    elif d.get("reconstruction_waypoints"):
        out.append("no reconstruction waypoint within reach")
    return (T("attractor", "Attractors") + ": " + "; ".join(out) + ".") if out else ""


def _plain(s):
    """A name without its diacritics, to match two spellings of it."""
    return "".join(c for c in unicodedata.normalize("NFKD", s.replace("ı", "i")) if not unicodedata.combining(c))


def _considered(ctx, d):
    src = source_names(ctx)
    items = []
    # the words are data/reconstructions.json's own, not the copy data/route.json took when
    # the line was inferred: a corrected spelling needs no new run
    words = {(w["source"], str(w["page"]), _plain(w["what"])): w for w in ctx.reconstructions["waypoints"]}
    for w in d.get("reconstruction_waypoints", []):
        w = {**w, **{k: v for k, v in words.get((w["source"], str(w["page"]), _plain(w["what"])), {}).items()
                     if k in ("what", "identification")}}
        where = "" if w["in_window"] else f', out of reach ({w["km_from_nearest_endpoint"]:.0f} km off)'
        ours = f', {w["km_from_our_point"]:.0f} km from our point' if w.get("km_from_our_point") is not None and w.get("stage") else ""
        items.append(f'{esc(src.get(w["source"], w["source"]))} p. {esc(str(w["page"]))}: {esc(w["what"])}, {esc(w.get("identification") or "")}{ours}{where}')
    return "; ".join(items)


def leg_card(ctx, l, T):
    """One leg's card: what the text says and how the line was drawn."""
    by_id = ctx.by_id
    leg = next(x for x in ctx.legs["legs"] if x["n"] == l["n"])
    d = l["diagnostics"]
    a, b = by_id[l["from"]], by_id[l["to"]]
    marks = {m["id"]: m for m in ctx.route["stages"]}
    rows = []
    # the stages and the regions between them
    thr = ""
    if leg["through"]:
        thr = "; through " + ", ".join(_plink(by_id[t["id"]]) for t in leg["through"])
    rows.append(("Stages", f'{_plink(a)} (stage {l["from_seq"]}) to {_plink(b)} (stage {l["to_seq"]}){thr}'))
    # the mode
    if leg.get("voyage"):
        v = leg["voyage"]
        mode = (f'{T("voyage")} ({_refs(ctx, [v["ref"]])}): by ship {d.get("voyage_km", 0):.0f} km to the landing, argued at '
                f'{esc(v["identification"])} ({esc(source_names(ctx).get(v["source"], v["source"]))} p. {esc(v["page"])}; '
                f'{esc(v["coord_method"]["detail"])}), then on foot. {esc(v["note"])}')
    elif l["mode"] == "sail":
        sw = leg["sail"]
        mode = T("cited", "by sea, cited") + f' ({_refs(ctx, [sw["ref"]])})' if sw["why"] == "cited" else T("must", "by sea, must have been")
    else:
        mode = "march, " + T("water", "never on water")
    rows.append(("Mode", mode))
    # Xenophon's figures and halts
    figs = []
    for f in leg["figures"]:
        parts = []
        if f.get("stathmoi"):
            parts.append(f'{f["stathmoi"]} stage{"s" if f["stathmoi"] != 1 else ""}')
        if f.get("parasangs"):
            parts.append(f'{f["parasangs"]} parasangs')
        span = f'stages {f["span"][0]} to {f["span"][1]}'
        figs.append(f'{", ".join(parts) or "a count"} over {span} ({_refs(ctx, [f["ref"]])})')
    if leg.get("halt_days"):
        figs.append(f'{leg["halt_days"]} day{"s" if leg["halt_days"] != 1 else ""} halted at {esc(b["name"])} ({_refs(ctx, [leg["halt_ref"]])})')
    for hw in leg.get("halts_within", []):
        figs.append(f'{hw["days"]} days halted among the {esc(by_id[hw["stage"]]["name"])} ({_refs(ctx, [hw["ref"]])})')
    rows.append(("Xenophon", "; ".join(figs) if figs else "no stage or parasang count for this leg"))
    # the path
    if d.get("zero_length"):
        rows.append(("Path", "the two stages are one point"))
    else:
        path = f'{T("path")} {d.get("path_km", 0):.0f} km, {T("chord")} {d["chord_km"]:.0f} km' + (f' (detour ×{d["detour"]})' if d.get("detour") else "")
        if d.get("hours") is not None:
            path += f'; {T("time")} {d["hours"]:.0f} h'
        if d.get("unroutable") or d.get("sail_unroutable"):
            path += f'. No path was found: the chord is drawn ({esc(d.get("note", ""))})'
        rows.append(("Path", path))
    # the parasang diagnostic
    pd = []
    for f in d.get("figures", []):
        if f.get("km_per_parasang") is not None:
            flag = " " + T("flag") if f.get("parasang_flag") else ""
            pd.append(f'{f["km_per_parasang"]:.2f} km a parasang over stages {f["span"][0]} to {f["span"][1]} ({f["span_km"]:.0f} km){flag}')
        elif f.get("km_per_stathmos") is not None:
            pd.append(f'{f["km_per_stathmos"]:.0f} km a stage over stages {f["span"][0]} to {f["span"][1]}')
    if pd:
        rows.append((T("parasang", "Parasangs"), "; ".join(pd)))
    # the attractors and the reconstructions considered
    att = _attractors(d, T)
    if att:
        rows.append(("Influences", att + (f' Considered: {_considered(ctx, d)}.' if d.get("reconstruction_waypoints") else "")))
    # constraints and snapping
    cons = []
    if d.get("constraints_applied"):
        cons.append("; ".join(esc(x) for x in d["constraints_applied"]))
    if d.get("constraints_dropped"):
        cons.append("dropped: " + "; ".join(esc(x) for x in d["constraints_dropped"]))
    if d.get("sail_constraints"):
        cons.append("; ".join(esc(x) for x in d["sail_constraints"]))
    if cons:
        rows.append((T("constraint", "Constraints"), ". ".join(cons)))
    snaps = []
    for k, v in d.get("endpoint_snapped_km", {}).items():
        who = esc(leg["voyage"]["identification"]) if (k == "from" and leg.get("voyage")) else esc((a if k == "from" else b)["name"])
        snaps.append(f'{who} {v} km')
    for k, v in (d.get("harbour_snapped_km") or {}).items():
        snaps.append(f'{esc((a if k == "from" else b)["name"])} {v} km to the water')
    if snaps:
        rows.append((T("snapped", "Snapped"), "; ".join(snaps) + "; the points are not moved"))
    # the regions' extents
    for t in leg["through"]:
        r = by_id[t["id"]]
        mk = marks.get(t["id"], {})
        where = f' Marker at {fmt_coord(mk["point"][1], mk["point"][0])}' + (f': {esc(mk["note"])}' if mk.get("note") else "") + "." if mk.get("point") else ""
        src = ""
        ext = t["extent"]
        if ext.get("sources"):
            src = " Sources: " + "; ".join(esc(s) for s in ext["sources"]) + "."
        elif ext.get("kind") == "polygon":
            src = " Source: data/areas.json."
        rows.append((T("extent", "Extent"), f'{_plink(r)}: {"excursion, constrains nothing; " if t.get("excursion") else ""}{esc(extent_words(ext))}. {esc(t["note"])}{src}{where}'))
    # the branches
    if l.get("divided"):
        rows.append((T("divided", "Divided"), "; ".join(f'<a href="#branch-{bid}">{esc(next(b for b in ctx.route["branches"] if b["id"] == bid)["name"])}</a>' for bid in l["divided"])
                     + " went another way (" + T("branch", "branches") + ")"))
    conf = T(l["confidence"])
    mode_word = "by ship, then march" if leg.get("voyage") else l["mode"]
    clues = "".join(f'<li><p class="kind">Clue <span>· {_refs(ctx, [c["ref"]])}</span></p><p class="txt">{esc(c["text"])}</p></li>' for c in leg["clues"])
    notes = "".join(f'<li><p class="kind">Note</p><p class="txt">{esc(n)}</p></li>' for n in leg.get("notes", []))
    links = f'<p class="links">{_plink(a)}{_plink(b)}'
    if getattr(ctx, "cross_links", False):
        links += f'<a href="{common.OUTPUTS["map"]}#{b["id"]}">On the map</a>'
    links += "</p>"
    return "\n".join([
        f'<section class="place leg" id="leg-{l["n"]}">',
        f'<h2>Leg {l["n"]}: {esc(a["name"])} to {esc(b["name"])}<span class="stage">{mode_word} · {conf}</span></h2>',
        f'<p class="sub">{esc(l.get("sentence", ""))}</p>',
        '<div class="cols"><dl>' + "".join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in rows) + '</dl>',
        f'<ul class="mentions">{clues}{notes}</ul></div>',
        links,
        '</section>'])


def branch_card(ctx, ob, br, T):
    """A branch's card (Wave 10, Phase 5), after the last leg it spans."""
    by_id = ctx.by_id
    d = ob["diagnostics"]
    a, b = by_id[ob["from"]], by_id[ob["to"]]
    raid = common.is_sortie(ob)
    span = "" if raid else f'legs {ob["legs"][0]} to {ob["legs"][-1]}' if len(ob["legs"]) > 1 else f'leg {ob["legs"][0]}'
    rows = [("Body", f'{esc(br["unit"])}; led by {esc(br["who"])}; {esc(br["size"])}'),
            ("Stages", f'parted from the line at {_plink(a)} (stage {ob["from_seq"]}), rejoined it at {_plink(b)} (stage {ob["to_seq"]}); '
                       + ", ".join(f'<a href="#leg-{n}">leg {n}</a>' for n in ob["legs"])
                       + ("; through " + ", ".join(_plink(by_id[t["id"]]) for t in br["through"]) if br["through"] else ""))]
    if raid:
        rows[1] = ("Way", " → ".join(_plink(by_id[x]) for x in (ob["from"], *ob["via"], ob["to"])) + f' (stage {ob["from_seq"]}, the end of the march)')
    if ob["mode"] == "sail":
        rows.append(("Mode", T("cited", "by sea, cited") + f' ({_refs(ctx, [br["sail"]["ref"]])})'))
    else:
        rows.append(("Mode", "march, " + T("water", "never on water")))
    path = f'{T("path")} {d.get("path_km", 0):.0f} km, {T("chord")} {d["chord_km"]:.0f} km'
    if d.get("hours") is not None:
        path += f'; {T("time")} {d["hours"]:.0f} h'
    rows.append(("Path", path))
    att = _attractors(d, T)
    if att:
        rows.append(("Influences", att))
    cons = d.get("constraints_applied") or d.get("sail_constraints")
    if cons:
        rows.append((T("constraint", "Constraints"), "; ".join(esc(x) for x in cons)))
    clues = "".join(f'<li><p class="kind">Clue <span>· {_refs(ctx, [c["ref"]])}</span></p><p class="txt">{esc(c["text"])}</p></li>' for c in br["clues"])
    notes = "".join(f'<li><p class="kind">Note</p><p class="txt">{esc(n)}</p></li>' for n in br.get("notes", []))
    return "\n".join([
        f'<section class="place leg branch" id="branch-{ob["id"]}">',
        f'<h2>{esc(ob["case"])}: {esc(ob["name"][0].upper() + ob["name"][1:])}, ' + (f'from {esc(a["name"])} and back' if raid else f'{esc(a["name"])} to {esc(b["name"])}')
        + f'<span class="stage">{T("branch", "drawn as a branch") if raid else T("branch") + " over " + span} · {"by sea" if ob["mode"] == "sail" else "march"} · {T(ob["confidence"])}</span></h2>',
        f'<p class="sub">{esc(ob["sentence"])}</p>',
        '<div class="cols"><dl>' + "".join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in rows) + '</dl>',
        f'<ul class="mentions">{clues}{notes}</ul></div>',
        f'<p class="links">{_plink(a)}{"".join(_plink(by_id[v]) for v in ob["via"]) if raid else _plink(b)}</p>',
        '</section>'])


def questions_section(ctx):
    """The open questions (data/questions.json): where the data stops for want of a source,
    put to the reader, each with its places, legs and passages."""
    if not ctx.questions:
        return ""
    cross = getattr(ctx, "cross_links", False)
    by_id = ctx.by_id
    qs = ctx.questions["questions"]
    issues = ctx.release["issues"] if ctx.release else None
    ask = (f' A source with a page, a coordinate or a place a gazetteer can find settles one; <a href="{esc(issues)}">open an issue</a> '
           'on the repository to send it.') if issues else ""
    h = ['<h2 class="grp" id="open-questions">Open questions</h2>',
         f'<p class="grp">{len(qs)} places where the data stops because no source the project can cite settles a point, a line '
         f'or a reading. Each says what is drawn now and what would settle it.{ask}</p>',
         '<ul class="legs">']
    for q in qs:
        links = [f'<a href="#{pid}">{esc(by_id[pid]["name"])}</a>' for pid in q.get("places", [])]
        for a, b in q.get("legs", []):
            n = common.leg_number(ctx.legs, a, b)
            links.append(f'<a href="#leg-{n}">leg {n}, {esc(by_id[a]["name"])} to {esc(by_id[b]["name"])}</a>')
        if cross:
            links += [f'<a href="{common.OUTPUTS["text"]}#{r}">{esc(r)}</a>' for r in q.get("refs", [])]
        else:
            links += [esc(r) for r in q.get("refs", [])]
        see = ""
        if q.get("see"):
            docs = []
            for one in q["see"].split("; "):
                path, sep, rest = one.partition(", ")
                doc = f'<a href="{GITHUB}{esc(path)}">{esc(path)}</a>' if path.endswith(".md") else esc(path)
                docs.append(doc + esc(sep + rest))
            see = f'<p class="refs">Working notes: {"; ".join(docs)}</p>'
        h.append(f'<li id="q-{q["id"]}"><p class="hd"><b>{esc(q["title"])}</b></p>'
                 f'<p class="why">{esc(q["text"])}</p>'
                 f'<p class="nums">{" · ".join(links)}</p>{see}</li>')
    h.append("</ul>")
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
         'is drawn on the map, as a diamond beside the place, where that location is high; the place\'s own coordinate has its entry '
         'above, with its own confidence. The highlights, chosen by the owner and listed in <code>data/episodes.json</code>, show at '
         'every zoom; the other drawn episodes appear on zooming in or on choosing their '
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
        elif e.get("branch"):
            where = f'on <a href="#branch-{e["branch"]}">{esc(e["where"])}</a>'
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
    """'Ainsworth 1844' from a source's citation, 'Brennan and Tuplin 2023' for two authors."""
    out = {}
    for s in (ctx.reconstructions or {}).get("sources", []):
        author = " and ".join(a.split()[-1] for a in s["citation"].split(",")[0].split(" and "))
        year = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", s["citation"])
        out[s["id"]] = f"{author} {year.group(1) if year else ''}".strip()
    return out
