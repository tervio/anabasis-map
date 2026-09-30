#!/usr/bin/env python3
"""Build dist/anabasis_map.svg: the map as one static SVG, no script anywhere in it.

Same projection, basemap, route and markers as the interactive map, framed to the
basemap's box (19-49E, 29-46N) so that the Greek mainland and Mesopotamia are in the
picture as well as the march. Places outside that box are listed in the <desc> and not
drawn. Every marker is <g id="<place id>">, so anabasis_map.svg#trapezus highlights
Trapezus through :target; hovering or focusing a marker shows a tooltip drawn in the
file and revealed by CSS alone (name, modern name, confidence, mentions by book). The
colour tokens are the map template's, so prefers-color-scheme works the same way.
Importable (build(ctx) returns the document) and runnable on its own:

    python3 scripts/build_svg.py
"""

import re
import sys
import textwrap

import common
from common import esc, px, py

VB_W = 1200          # rendered width in user units; the height follows the box
PAD = 0              # the box is the picture
FONT_STACK = '"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif'
SERIF_STACK = 'Spectral,Georgia,serif'
TIP_W = 250
TIP_LINE = 13
TIP_CHARS = 46       # wrap width for mention details, in characters

CONF = {"high": "secure site", "medium": "approximate", "low": "reconstructed", "region": "regional centre"}
KIND = {
    "route": "The army passed here",
    "route_nearby": "Beside the march",
    "person_origin": "Home of",
    "contingent_origin": "Troops from here",
    "referenced": "Mentioned only",
}
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII"]

# Sea labels, hand-placed as in the template.
SEAS = [("BLACK SEA", 34.2, 42.9, 15), ("AEGEAN", 25.2, 38.4, 12), ("MEDITERRANEAN SEA", 32.4, 34.0, 13)]

CSS = """
.bg{fill:var(--ground)}
.grid{stroke:var(--grid);stroke-width:.6;fill:none;vector-effect:non-scaling-stroke}
.river{stroke:var(--river);stroke-width:1.1;fill:none;stroke-linecap:round;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.lake{fill:var(--lake);stroke:var(--coast);stroke-width:.9;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.coast{stroke:var(--coast);stroke-width:1.3;fill:none;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.route{stroke:var(--route);stroke-width:2.2;fill:none;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
.sea{fill:var(--sea-label);letter-spacing:3px;text-anchor:middle;font-family:FONT}
text{font-family:FONT;fill:var(--ink)}
.mk{cursor:pointer;outline:none}
.mk .dot{stroke-width:1.4}
.mk.on .dot{fill:var(--pt-route)}
.mk.off .dot{fill:var(--pt-other)}
.mk.on.recon .dot{fill:none;stroke:var(--pt-route)}
.mk.off.recon .dot{fill:none;stroke:var(--pt-other)}
.mk .ring{fill:none;stroke:var(--sel);stroke-width:1.2;opacity:0}
.mk .hit{fill:transparent}
.mk .lab{font-size:9.5px;paint-order:stroke;stroke:var(--ground);stroke-width:2.6px;stroke-linejoin:round;opacity:0;pointer-events:none}
.mk.anchor .lab{opacity:1}
.mk:hover .lab,.mk:focus .lab,.mk:focus-within .lab,.mk:target .lab{opacity:1}
.mk:target .ring,.mk:focus .ring{opacity:1}
.mk:target .dot{stroke:var(--sel);stroke-width:1.6}
.ctx{font-size:10px;font-style:italic;fill:var(--sea-label);text-anchor:middle;paint-order:stroke;stroke:var(--ground);stroke-width:2px;stroke-linejoin:round}
.alt{display:none}
.mk:hover .alt,.mk:focus .alt,.mk:focus-within .alt,.mk:target .alt{display:block}
.alt line{stroke-width:1;stroke-dasharray:3 3}
.alt .adot{fill:none;stroke-width:1.2;stroke-dasharray:2 1.5;cursor:help}
.mk.on .alt line,.mk.on .alt .adot{stroke:var(--pt-route)}
.mk.off .alt line,.mk.off .alt .adot{stroke:var(--pt-other)}
.alt .alab{font-size:9px;fill:var(--ink-dim);paint-order:stroke;stroke:var(--ground);stroke-width:2.6px;stroke-linejoin:round}
.tip{display:none}
.mk:hover .tip,.mk:focus .tip,.mk:focus-within .tip,.mk:target .tip{display:block}
.mk:hover,.mk:focus,.mk:focus-within,.mk:target{isolation:isolate}
.tip .box{fill:var(--panel);stroke:var(--edge);stroke-width:1;fill-opacity:.96}
.tip text{font-size:10.5px;fill:var(--ink)}
.tip .name{font-family:SERIF;font-size:14px;font-weight:500}
.tip .dim{fill:var(--ink-dim)}
.tip .k{fill:var(--route)}
.tip a text{fill:var(--coast)}
.tip a:hover text{text-decoration:underline}
.tip .bridge{pointer-events:all}
.legend text{font-size:11px;fill:var(--ink-dim)}
.legend .t{font-family:SERIF;font-size:16px;fill:var(--ink)}
.legend .box{fill:var(--panel);fill-opacity:.86;stroke:var(--edge)}
""".replace("FONT", FONT_STACK).replace("SERIF", SERIF_STACK)


def anchors_from_template():
    """The ids whose labels always show, read from the template so the two maps agree."""
    tpl = common.TEMPLATE.read_text(encoding="utf-8")
    m = re.search(r"var ANCHORS = \{([^}]*)\}", tpl)
    if not m:
        raise ValueError("ANCHORS not found in the map template")
    return {k.strip() for k in re.findall(r"(\w+):1", m.group(1))}


def path_d(pts, k, tx, ty):
    return " ".join(("L" if i else "M") + f"{(k * px(p[0]) + tx):.1f} {(k * py(p[1]) + ty):.1f}" for i, p in enumerate(pts))


def tooltip(p, x, y, vb_w, vb_h, mention_lines, cross=False):
    """A <g class="tip"> beside the marker: name, modern name, confidence, mentions.
    mention_lines: [(label, [wrapped detail lines], href or None)]. With cross links
    the name links to the place's provenance entry. An invisible rect bridges the gap
    between the marker and the box so the tooltip stays open while the pointer moves
    onto it."""
    lines = [("name", esc(p["name"]), f"{common.OUTPUTS['provenance']}#{p['id']}" if cross else None)]
    if p.get("alt_names"):
        lines.append(("dim", esc(", ".join(p["alt_names"])), None))
    lines.append(("dim", esc(p["feature_type"] + (" · " + p["modern"] if p.get("modern") else "")), None))
    lines.append(("dim", esc(f"{p['lat']:.3f}, {p['lon']:.3f} · {CONF[p['coord_confidence']]}"), None))
    for a in p.get("alternatives", []):
        lines.append(("k", esc(f"Alternative: {a['source']}, lit on the map"), a.get("uri")))
        for d in textwrap.wrap(a["note"], TIP_CHARS):
            lines.append(("", esc(d), None))
    for label, detail, href in mention_lines:
        lines.append(("k", label, href))
        for d in detail:
            lines.append(("", esc(d), None))
    h = 12 + TIP_LINE * len(lines) + 6
    w = TIP_W
    ox, oy = 12, -14
    if x + ox + w > vb_w - 8:
        ox = -12 - w
    if y + oy + h > vb_h - 8:
        oy = vb_h - 8 - h - y
    if y + oy < 8:
        oy = 8 - y
    # bridge, in marker coordinates, from the marker to the near edge of the box
    if ox > 0:
        bx0, bx1 = -12, ox + 2
    else:
        bx0, bx1 = ox + w - 2, 12
    out = [f'<g class="tip" transform="translate({ox},{oy})">',
           f'<rect class="bridge" x="{bx0 - ox}" y="{-12 - oy}" width="{bx1 - bx0}" height="24" fill="transparent"/>',
           f'<rect class="box" x="0" y="0" width="{w}" height="{h}" rx="2"/>']
    ty = 12 + 3
    for i, (cls, text, href) in enumerate(lines):
        ty = 12 + 3 + TIP_LINE * i + (4 if i else 0)
        c = f' class="{cls}"' if cls else ""
        if href:
            out.append(f'<a href="{esc(href)}"><text x="10" y="{ty}"{c}>{text}</text></a>')
        else:
            out.append(f'<text x="10" y="{ty}"{c}>{text}</text>')
    out.append("</g>")
    return "\n".join(out)


def mention_lines(ctx, p):
    """One labelled line per mention: 'I · The army passed here' and the paraphrase,
    wrapped. With cross links (Wave 3) the label links to the text."""
    cross = getattr(ctx, "cross_links", False)
    out = []
    for m in p["mentions"]:
        label = f"{ROMAN[m['book']]} · {KIND[m['kind']]}" + (f" {m['person']}" if m.get("person") else "")
        href = None
        if cross and m.get("refs"):
            href = f"{common.OUTPUTS['text']}#{ctx.text_index.resolve(m['refs'][0])}"
            label += " · " + ", ".join(m["refs"])
        out.append((esc(label), textwrap.wrap(m["detail"], TIP_CHARS), href))
    return out


def drawn_ids(ctx):
    """The places inside the basemap box, which are the ones the SVG draws and the
    only ones anabasis_map.svg#<id> can highlight."""
    x0, y0, x1, y1 = ctx.geo["meta"]["bbox"]
    return {p["id"] for p in common.named(ctx.places["places"]) if x0 <= p["lon"] <= x1 and y0 <= p["lat"] <= y1}


def build(ctx):
    geo = ctx.geo
    places = common.in_page_order(common.named(ctx.places["places"]))
    context = sorted(common.context_of(ctx.places["places"]), key=lambda p: p["name"])
    route = common.route_of(ctx.places["places"])
    anchors = anchors_from_template()
    cross = getattr(ctx, "cross_links", False)
    x0, y0, x1, y1 = geo["meta"]["bbox"]

    # the box fills the picture: k scales projected units to user units
    k = VB_W / (px(x1) - px(x0))
    vb_w = VB_W
    vb_h = round(k * (py(y0) - py(y1)))
    tx = -k * px(x0)
    ty = -k * py(y1)

    def X(lon): return k * px(lon) + tx
    def Y(lat): return k * py(lat) + ty

    out = []
    inside = [p for p in places if x0 <= p["lon"] <= x1 and y0 <= p["lat"] <= y1]
    outside = [p for p in places if p not in inside]
    ctx_inside = [p for p in context if x0 <= p["lon"] <= x1 and y0 <= p["lat"] <= y1]
    desc = (f"The route of Cyrus and the Ten Thousand from Sardis to Pergamum, 401-399 BC, with every place "
            f"Xenophon names in the Anabasis: {len(inside)} of {len(places)} places drawn, {len(route)} on the march, "
            f"and {len(ctx_inside)} places drawn as background context only, which he does not name. "
            f"Equirectangular projection, standard parallel 38N, framed to {x0}-{x1}E, {y0}-{y1}N. "
            f"Hover or focus a marker for its record; anabasis_map.svg#<place id> highlights a place. "
            + (f"Outside the frame and not drawn: {', '.join(p['name'] for p in outside)}." if outside else ""))
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'viewBox="0 0 {vb_w} {vb_h}" width="{vb_w}" height="{vb_h}" role="img" aria-labelledby="title desc">')
    out.append("<title id=\"title\">The march of the Ten Thousand</title>")
    out.append(f'<desc id="desc">{esc(desc)}</desc>')
    out.append("<style>\n" + common.theme_css() + "\n" + CSS.strip() + "\n</style>")
    out.append(f'<rect class="bg" x="0" y="0" width="{vb_w}" height="{vb_h}"/>')

    # grid, in the same 2-degree steps as the interactive map
    out.append('<g class="grid">')
    for lon in range(int(x0) + (int(x0) % 2), int(x1) + 1, 2):
        out.append(f'<path d="M{X(lon):.1f} 0V{vb_h}"/>')
    for lat in range(int(y0) + (int(y0) % 2), int(y1) + 1, 2):
        out.append(f'<path d="M0 {Y(lat):.1f}H{vb_w}"/>')
    out.append("</g>")

    out.append("<g>")
    for r in geo["rivers"]:
        out.append(f'<path class="river" d="{path_d(r["pts"], k, tx, ty)}"/>')
    for l in geo["lakes"]:
        out.append(f'<path class="lake" d="{path_d(l["pts"], k, tx, ty)}Z"/>')
    for c in geo["coasts"]:
        out.append(f'<path class="coast" d="{path_d(c, k, tx, ty)}"/>')
    out.append("</g>")
    out.append(f'<path class="route" d="{path_d([(p["lon"], p["lat"]) for p in route], k, tx, ty)}"/>')

    for t, lon, lat, size in SEAS:
        out.append(f'<text class="sea" x="{X(lon):.1f}" y="{Y(lat):.1f}" font-size="{size}">{esc(t)}</text>')
    # context objects: background labels with their explanation as a title
    out.append('<g class="context">')
    for p in ctx_inside:
        out.append(f'<text class="ctx" x="{X(p["lon"]):.1f}" y="{Y(p["lat"]):.1f}"><title>{esc(p["name"])} — shown for context, '
                   f'not named by Xenophon. {esc(p["note"])}</title>{esc(p["name"])}</text>')
    out.append("</g>")

    # markers: hollow rings for reconstructed and regional points, as on the interactive map
    out.append('<g class="markers">')
    for p in inside:
        x, y = X(p["lon"]), Y(p["lat"])
        on = bool(p.get("route_sequence"))
        recon = p["coord_confidence"] in ("low", "region")
        cls = "mk " + ("on" if on else "off") + (" recon" if recon else "") + (" anchor" if p["id"] in anchors else "")
        r = 4 if on else 3
        out.append(f'<g id="{esc(p["id"])}" class="{cls}" transform="translate({x:.1f},{y:.1f})" tabindex="0">')
        out.append(f'<title>{esc(p["name"])}</title>')
        out.append('<circle class="ring" r="8"/>')
        out.append(f'<circle class="dot" r="{r}"/>')
        out.append(f'<text class="lab" x="8" y="3.6">{esc(p["name"])}</text>')
        for a in p.get("alternatives", []):
            dx, dy = X(a["lon"]) - x, Y(a["lat"]) - y
            out.append(f'<g class="alt"><line x1="0" y1="0" x2="{dx:.1f}" y2="{dy:.1f}"/>'
                       f'<circle class="adot" cx="{dx:.1f}" cy="{dy:.1f}" r="4"><title>{esc(a["note"])}</title></circle>'
                       f'<text class="alab" x="{dx + 7:.1f}" y="{dy + 3.6:.1f}">{esc(a["source"])}</text></g>')
        out.append('<circle class="hit" r="9"/>')
        out.append(tooltip(p, x, y, vb_w, vb_h, mention_lines(ctx, p), cross))
        out.append("</g>")
    out.append("</g>")

    # legend
    lx, ly = 14, vb_h - 128
    out.append(f'<g class="legend" transform="translate({lx},{ly})">')
    out.append('<rect class="box" x="0" y="0" width="236" height="114" rx="2"/>')
    out.append('<text class="t" x="12" y="22">The march of the Ten Thousand</text>')
    out.append('<line x1="12" y1="39" x2="26" y2="39" stroke="var(--route)" stroke-width="2"/><text x="34" y="43">Line of march</text>')
    out.append('<circle cx="19" cy="55" r="4" fill="var(--pt-route)"/><text x="34" y="59">Stage of the march</text>')
    out.append('<circle cx="19" cy="70" r="3.2" fill="none" stroke="var(--pt-other)" stroke-width="1.4"/><text x="34" y="74">Named, not visited · hollow: reconstructed</text>')
    out.append('<circle cx="19" cy="85" r="3.2" fill="none" stroke="var(--pt-route)" stroke-width="1.2" stroke-dasharray="2 1.5"/><text x="34" y="89">Alternative location, on hover</text>')
    out.append('<text class="ctx" x="19" y="104">Ab</text><text x="34" y="104">Context only, never named</text>')
    out.append("</g>")
    out.append("</svg>")
    doc = "\n".join(out) + "\n"
    if "<script" in doc.lower():
        raise ValueError("the SVG must not contain a script element")
    return doc


def main():
    ctx = common.load_context()
    out = common.DIST / common.OUTPUTS["svg"]
    out.parent.mkdir(exist_ok=True)
    out.write_text(build(ctx), encoding="utf-8")
    print(f"built {out.relative_to(common.ROOT)}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
