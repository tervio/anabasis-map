#!/usr/bin/env python3
"""The map as one static SVG, no script anywhere in it. Not published and not part of the
build since 2026-12-31 (docs/DECISIONS.md): a possible follow-up, kept here so that it can
be taken up again, and no longer kept in step with the interactive map.

Same projection, basemap, route and markers as the interactive map, framed to the
basemap's box (19-49E, 29-46N) so that the Greek mainland and Mesopotamia are in the
picture as well as the march. Places outside that box are listed in the <desc> and not
drawn. Every marker is <g id="<place id>">, so anabasis_map.svg#trapezus highlights
Trapezus through :target; hovering or focusing a marker shows a tooltip drawn in the
file and revealed by CSS alone (name, modern name, confidence, mentions by book). The
colour tokens are the map template's, so prefers-color-scheme works the same way.
Importable (build(ctx) returns the document) and runnable on its own:

    python3 scripts/build_svg.py OUT.svg
"""

import math
import pathlib
import re
import sys
import textwrap

import common
from common import esc, px, py, K, KM_PER_DEG

VB_W = 1200          # rendered width in user units; the height follows the box
PAD = 0              # the box is the picture
FONT_STACK = '"IBM Plex Sans Condensed","Helvetica Neue",Arial,sans-serif'
SERIF_STACK = 'Spectral,Georgia,serif'
TIP_W = 325
TIP_LINE = 17
TIP_CHARS = 46       # wrap width for mention details, in characters
SCALE_KM = 400           # the fixed scale bar (Wave 10, Phase 1): kilometres, ticks every SCALE_KM_STEP
SCALE_KM_STEP = 100
SCALE_PARASANGS = 60     # parasangs, ticks every SCALE_PARASANG_STEP, their stadia under them
SCALE_PARASANG_STEP = 10
LEGEND_BOX_W = 450       # wide enough for the title
LEGEND_TOP = 43          # its title, then the rows at LEGEND_LINE
LEGEND_LINE = 16.5
SCALE_BOX_W = 343        # the scale bar's own box, with the source credits under the bar
SCALE_BOX_LON = 35.5     # its left edge: over the desert, between the Delta and Babylon
SCALE_BAR_H = 118        # the bar and its caption, before the credits

CONF = {"high": "secure site", "medium": "approximate", "low": "reconstructed", "region": "regional centre"}
KIND = {
    "route": "The army passed here",
    "route_nearby": "Beside the march",
    "person_origin": "Home of",
    "contingent_origin": "Troops from here",
    "referenced": "Mentioned only",
}
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII"]

# Sea labels, hand-placed as in the template. The Gulf's two words sit in the
# reconstructed water of c. 400 BC, which the frame cuts at 49E, so they are anchored
# to the frame's edge rather than centred as the interactive map centres them. The
# Mediterranean's stands on two lines, between the legend and the coast of Syria.
SEAS = [("EUXINE (BLACK SEA)", 34.2, 42.9, 19.5, "middle"), ("AEGEAN", 25.2, 38.4, 15.5, "middle"),
        ("MEDITERRANEAN", 33.1, 34.0, 15.5, "middle"), ("SEA", 33.1, 33.55, 15.5, "middle"),
        ("PERSIAN", 48.97, 30.28, 11.5, "end"), ("GULF", 48.97, 30.06, 11.5, "end")]

CSS = """
.bg{fill:var(--land)}
.sea-fill{fill:var(--water);fill-rule:evenodd}
.relief{mix-blend-mode:var(--relief-blend);opacity:var(--relief-opacity)}
.grid{stroke:var(--grid);stroke-width:.6;fill:none;vector-effect:non-scaling-stroke}
.river{stroke:var(--river);stroke-width:1.1;fill:none;stroke-linecap:round;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.lake{fill:var(--water);stroke:var(--coast);stroke-width:.9;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.coast{stroke:var(--coast);stroke-width:1.3;fill:none;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.modern{stroke:var(--coast);stroke-width:.8;fill:none;stroke-dasharray:1.2 2.6;stroke-linecap:round;opacity:.75;vector-effect:non-scaling-stroke}
.route{stroke:var(--route);stroke-width:2.2;fill:none;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
.route.sail{stroke-width:2.4;stroke-dasharray:1 5}
.route.branch{stroke-width:1.4;opacity:.7}
.route.branch.sail{stroke-dasharray:1 4}
.rmk{fill:none;stroke:var(--pt-route);stroke-width:1.1}
.sea{fill:var(--sea-label);letter-spacing:4px;text-anchor:middle;font-family:FONT}
text{font-family:FONT;fill:var(--ink)}
text{-webkit-user-select:none;user-select:none}
.mk{cursor:pointer;outline:none}
.mk .dot{stroke-width:1.4}
.mk.on .dot{fill:var(--pt-route)}
.mk.off .dot{fill:var(--pt-other)}
.mk.on.recon .dot{fill:none;stroke:var(--pt-route)}
.mk.off.recon .dot{fill:none;stroke:var(--pt-other)}
.mk .ring{fill:none;stroke:var(--sel);stroke-width:1.2;opacity:0}
.mk .hit{fill:transparent}
.mk .lab{font-size:12.5px;paint-order:stroke;stroke:var(--land);stroke-width:2.6px;stroke-linejoin:round;opacity:0;pointer-events:none}
.mk.shown .lab{opacity:1}
.mk:hover .lab,.mk.people:hover .plab{text-decoration:underline}
.mk:hover>.ring{opacity:1}
.mk:hover .lab,.mk:focus .lab,.mk:focus-within .lab,.mk:target .lab{opacity:1}
.mk:target .ring,.mk:focus .ring{opacity:1}
.mk:target .dot{stroke:var(--sel);stroke-width:1.6}
.mk.people .plab{font-size:12.5px;font-weight:500;letter-spacing:2.3px;text-anchor:middle;fill:var(--ink);paint-order:stroke;stroke:var(--land);stroke-width:2.4px;stroke-linejoin:round;cursor:pointer}
.mk.people.men .plab{font-size:10.5px;font-weight:400;letter-spacing:1.7px;fill:var(--ink-dim);opacity:.85}
.mk.people .ring{fill:none;stroke:var(--sel);stroke-width:1;opacity:0}
.mk.people:target .ring,.mk.people:focus .ring{opacity:1}
.area{fill:var(--ink);fill-opacity:.05;stroke:var(--ink-dim);stroke-width:1;stroke-dasharray:4 3;stroke-linejoin:round;opacity:.8;vector-effect:non-scaling-stroke}
.mk.people.men .area{fill-opacity:0;opacity:0}
.mk.people:hover .area,.mk.people:focus .area,.mk.people:focus-within .area,.mk.people:target .area{fill-opacity:.12;opacity:1;stroke:var(--sel)}
.altarea{fill:none;stroke:var(--ink-dim);stroke-width:1;stroke-dasharray:1.5 3;stroke-linejoin:round;opacity:0;vector-effect:non-scaling-stroke}
.mk.people:hover .altarea,.mk.people:focus .altarea,.mk.people:focus-within .altarea,.mk.people:target .altarea{opacity:.9}
.ctx{font-size:13px;font-style:italic;fill:var(--ctx-label);text-anchor:middle;paint-order:stroke;stroke:var(--land);stroke-width:2px;stroke-linejoin:round}
.alt{display:none}
.mk:hover .alt,.mk:focus .alt,.mk:focus-within .alt,.mk:target .alt{display:block}
.alt line{stroke-width:1;stroke-dasharray:3 3}
.alt .adot{fill:none;stroke-width:1.2;stroke-dasharray:2 1.5;cursor:help}
.mk.on .alt line,.mk.on .alt .adot{stroke:var(--pt-route)}
.mk.off .alt line,.mk.off .alt .adot{stroke:var(--pt-other)}
.alt .alab{font-size:11.5px;fill:var(--ink-dim);paint-order:stroke;stroke:var(--land);stroke-width:2.6px;stroke-linejoin:round}
.dm{fill:var(--episode);stroke:var(--ground);stroke-width:1}
.tip{display:none}
.mk:hover .tip,.mk:focus .tip,.mk:focus-within .tip,.mk:target .tip{display:block}
.mk:hover,.mk:focus,.mk:focus-within,.mk:target{isolation:isolate}
.tip .box{fill:var(--panel);stroke:var(--edge);stroke-width:1;fill-opacity:.96}
.tip text{font-size:13.5px;fill:var(--ink)}
.tip .name{font-family:SERIF;font-size:18px;font-weight:500}
.tip .dim{fill:var(--ink-dim)}
.tip .k{fill:var(--route)}
.tip a text{fill:var(--coast)}
.tip a:hover text{text-decoration:underline}
.tip .bridge{pointer-events:all}
.legend text{font-size:14.5px;fill:var(--ink-dim)}
.legend .met{font-size:9.5px;font-weight:500;letter-spacing:1.3px;fill:var(--ink)}
.legend .men{font-size:8.5px;letter-spacing:1px}
.legend .ctx{font-size:13px;fill:var(--ctx-label)}
.legend .t{font-family:SERIF;font-size:21px;fill:var(--ink)}
.legend .box{fill:var(--panel);fill-opacity:.86;stroke:var(--edge)}
.scale line{stroke:var(--ink);stroke-width:1}
.scale text{font-size:12.5px;text-anchor:middle;fill:var(--ink-dim)}
.scale .num{fill:var(--ink)}
.scale .st{font-size:11.5px}
.scale .unit,.scale .cap{text-anchor:start}
.scale .cap{font-size:13px}
""".replace("FONT", FONT_STACK).replace("SERIF", SERIF_STACK)


def anchors_from_template():
    """The ids whose labels always show, read from the template so the two maps agree."""
    tpl = common.TEMPLATE.read_text(encoding="utf-8")
    m = re.search(r"var ANCHORS = \{([^}]*)\}", tpl)
    if not m:
        raise ValueError("ANCHORS not found in the map template")
    return {k.strip() for k in re.findall(r"(\w+):1", m.group(1))}


def units_from_template():
    """The parasang in kilometres and the stadia in a parasang, read from the template so
    the two maps measure alike (the figures and their sources: docs/DECISIONS.md)."""
    tpl = common.TEMPLATE.read_text(encoding="utf-8")
    m1 = re.search(r"var PARASANG_KM = ([0-9.]+);", tpl)
    m2 = re.search(r"var STADIA_PER_PARASANG = (\d+);", tpl)
    if not (m1 and m2):
        raise ValueError("PARASANG_KM or STADIA_PER_PARASANG not found in the map template")
    return float(m1.group(1)), int(m2.group(1))


def scale_block(k, x, y):
    """The scale bar, in its own box beside the legend: one baseline at `y` + 20,
    kilometres ticked above it, parasangs below with their stadia under them (the stadia
    numbered at every other tick), then the caption. User units per kilometre follow from the projection and the frame: a
    degree of longitude at the standard parallel is KM_PER_DEG * K = 87.7 km and spans
    k * (px(1) - px(0)) user units (common.px scales longitude by K = cos 38 and by
    100; k scales projected units to the picture, VB_W over the box's width), so the
    bar is true at 38N, which the caption says; 400 km come to 182 units, 60
    parasangs to 154. The ticks are at `x`; the unit words follow each bar."""
    parasang_km, stadia_per_parasang = units_from_template()
    caption = [f"A parasang of {stadia_per_parasang} stadia ({parasang_km:.2f} km);",
               "Xenophon's is sometimes shorter.", "True at 38°N."]
    u_per_km = k * (px(1) - px(0)) / (KM_PER_DEG * K)
    y0 = y + 20
    out = ['<g class="scale">']
    km_len = SCALE_KM * u_per_km
    par_len = SCALE_PARASANGS * parasang_km * u_per_km
    out.append(f'<line x1="{x}" y1="{y0}" x2="{x + max(km_len, par_len):.1f}" y2="{y0}"/>')
    for i in range(0, SCALE_KM + 1, SCALE_KM_STEP):
        tx = x + i * u_per_km
        out.append(f'<line x1="{tx:.1f}" y1="{y0 - 5}" x2="{tx:.1f}" y2="{y0}"/>')
        out.append(f'<text class="num" x="{tx:.1f}" y="{y0 - 8}">{i}</text>')
    out.append(f'<text class="unit" x="{x + km_len + 8 + 3.4 * len(str(SCALE_KM)):.1f}" y="{y0 - 8}">km</text>')
    for i in range(0, SCALE_PARASANGS + 1, SCALE_PARASANG_STEP):
        tx = x + i * parasang_km * u_per_km
        out.append(f'<line x1="{tx:.1f}" y1="{y0}" x2="{tx:.1f}" y2="{y0 + 5}"/>')
        out.append(f'<text class="num" x="{tx:.1f}" y="{y0 + 18}">{i}</text>')
        if i % (2 * SCALE_PARASANG_STEP) == 0:   # stadia at every other tick: seven five-figure numbers would touch
            out.append(f'<text class="st" x="{tx:.1f}" y="{y0 + 32}">{i * stadia_per_parasang:,}</text>')
    # the unit words start clear of the last number (about 6.8 units a character at 12.5 px)
    out.append(f'<text class="unit" x="{x + par_len + 8 + 3.4 * len(str(SCALE_PARASANGS)):.1f}" y="{y0 + 18}">parasangs</text>')
    out.append(f'<text class="unit" x="{x + par_len + 8 + 3.4 * len(f"{SCALE_PARASANGS * stadia_per_parasang:,}"):.1f}" y="{y0 + 32}">stadia</text>')
    for i, t in enumerate(caption):
        out.append(f'<text class="cap" x="{x - 2}" y="{y0 + 51 + 15 * i}">{esc(t)}</text>')
    out.append("</g>")
    return out


def path_d(pts, k, tx, ty):
    return " ".join(("L" if i else "M") + f"{(k * px(p[0]) + tx):.1f} {(k * py(p[1]) + ty):.1f}" for i, p in enumerate(pts))


def label_width(text, size, spacing, factor=0.72):
    """An estimate of a label's rendered width, generous enough for the fallback face."""
    return len(text) * size * factor + spacing * max(len(text) - 1, 0)


# Offsets a people or context label may take, nearest first: (dx, dy), dx in half widths of
# the label (plus a little), dy in user units. Finer and wider than the template's OFFSETS,
# because the picture has no zoom to make room.
OFFSETS = [(dx / 4, dy * 8.5) for dx in range(-8, 9) for dy in range(-8, 9)]


def overlaps(a, b, margin=2):
    return a[0] < b[0] + b[2] + margin and a[0] + a[2] + margin > b[0] and a[1] < b[1] + b[3] + margin and a[1] + a[3] + margin > b[1]


MEN_MARK_COST = 4    # the same for a people only mentioned, whose label is fainter
CTX_REACH = 45       # a context label further than this from its point would mislead: left out
MARK_COST = 1.2      # as in the template: a marker under a label weighs as much as this many steps of 17 away


def place_people(people, taken, frame, marks=(), reach=None, mark_cost=MARK_COST):
    """Give each people or context label a spot near its own point, clear of every label
    already placed, a marker under it counting against it. The labels are placed together,
    not one after another: a label may take the spot of up to two others where the sum of
    the costs falls once those have found new ones, so that on a crowded coast nobody is
    pushed far from home. The cost grows with the square of the distance for the same
    reason. No label goes further than reach (its own, where it has one), and one held to a reach is never
    put on a marker; one with an on_land test keeps its middle on land. Returns {id: (dx, dy, w, h)} and the ids that found no spot."""
    options = []
    for n in people:
        w, h, mine = n["w"], n["h"], []
        for fx, oy in OFFSETS:
            ox = fx * (w / 2 + 6)
            box, far = (n["x"] + ox - w / 2, n["y"] + oy - h * 0.75, w, h), math.hypot(ox, oy)
            off = box[0] < 4 or box[1] < 4 or box[0] + w > frame[0] - 4 or box[1] + h > frame[1] - 4
            if off or (reach and far > n.get("reach", reach)) or (n.get("on_land") and not n["on_land"](n["x"] + ox, n["y"] + oy)) or any(overlaps(box, t, 3) for t in taken):
                continue
            on = sum(overlaps(box, t) for t in marks)
            if reach and on:
                continue
            mine.append(((far / 17) ** 2 / 2 + mark_cost * on, ox, oy, box))
        options.append(sorted(mine))
    at = [None] * len(people)
    LOST = 1000   # the cost of a label with no spot

    def cost(i, a):
        return a[i][0] if a[i] else LOST if options[i] else 0

    def first_clear(i, a):
        return next((o for o in options[i] if not any(b and k != i and overlaps(o[3], b[3], 3) for k, b in enumerate(a))), None)

    for i in range(len(people)):
        at[i] = first_clear(i, at)
    for _ in range(20):
        moved = False
        for i in range(len(people)):
            for o in options[i]:
                if o[0] >= cost(i, at):
                    break
                out_of_way = [k for k, b in enumerate(at) if b and k != i and overlaps(o[3], b[3], 3)]
                if len(out_of_way) > 2:
                    continue
                trial = list(at)
                trial[i] = o
                for k in out_of_way:
                    trial[k] = None
                for k in out_of_way:
                    trial[k] = first_clear(k, trial)
                if sum(cost(k, trial) for k in [i] + out_of_way) < sum(cost(k, at) for k in [i] + out_of_way) - 1e-9:
                    at, moved = trial, True
                    break
        if not moved:
            break
    out, crowded = {}, []
    for n, spot in zip(people, at):
        w, h = n["w"], n["h"]
        if spot is None:
            crowded.append(n["p"]["id"])
            if reach:
                continue
            spot = (0, 0, 0, (n["x"] - w / 2, n["y"] - h * 0.75, w, h))
        out[n["p"]["id"]] = (spot[1], spot[2], w, h)
        taken.append(spot[3])
    return out, crowded


NAME_GAP = 9   # as in the template: between two names on one line, or they read as one


def place_beside(x, y, w, taken, marks, frame, any_spot=False):
    """The spot (dx, dy) of a place label beside its marker: the first of the interactive
    map's eight (spotsFor) clear of the labels placed, of every marker and of the frame's
    edge, or None; with any_spot (the anchors) at worst the one that meets the fewest."""
    best = None
    for i, (ox, oy) in enumerate(((9, 4.6), (-9 - w, 4.6), (-w / 2, -8.5), (-w / 2, 18.5), (7, -6), (7, 15.5), (-7 - w, -6), (-7 - w, 15.5))):
        box = (x + ox, y + oy - 10.5, w, 13)
        wide = (box[0] - NAME_GAP + 2, box[1], w + 2 * NAME_GAP - 4, box[3])
        off = box[0] < 0 or box[1] < 0 or box[0] + w > frame[0] or box[1] + box[3] > frame[1]
        bad = 100 * sum(overlaps(wide, t) for t in taken) + 10 * sum(overlaps(box, t) for t in marks) + 50 * off
        if bad and not any_spot:
            continue
        cost = (bad
                + 1.5 * sum(overlaps(box, t, 7) for t in marks) + i)
        if best is None or cost < best[0]:
            best = (cost, ox, oy, box)
    if best is None:
        return None
    taken.append(best[3])
    return best[1], best[2]


ALT_CHAR_W = 6.3   # px a character of an 11.5px source label, a little generous


def alt_marks(p, X, Y, x, y, y0=0.0, at=(9, 4.6)):
    """The place's alternative locations inside its marker group, whose origin is at
    (x, y): a dashed line from (0, y0), the dot or the middle of a people's label, to a
    dashed ring with its source, shown by the CSS while the marker is hovered or focused.
    A source label goes to the first spot by its ring clear of the rings and the labels
    already placed; one with no room is left out (the tooltip lists every source)."""
    out, y1 = [], f"{y0:.1f}" if y0 else "0"
    alts = [(a, X(a["lon"]) - x, Y(a["lat"]) - y) for a in p.get("alternatives", [])]
    taken = [(dx - 5, dy - 5, dx + 5, dy + 5) for _, dx, dy in alts] + [(-7, -7, 7, 7)]
    if y0 == 0:   # the settlement's own label, beside its dot
        taken.append((at[0] - 1, at[1] - 15, at[0] + 6 + 8.6 * len(p["name"]), at[1] + 5.7))
    for a, dx, dy in alts:
        w, label = ALT_CHAR_W * len(a["source"]), ""
        for ox, oy in ((8, 4.2), (-8 - w, 4.2), (-w / 2, -10), (-w / 2, 19), (8, -9), (8, 18), (-8 - w, -9),
                       (-8 - w, 18), (8, -25), (8, 34), (-8 - w, -25), (-8 - w, 34)):
            b = (dx + ox, dy + oy - 11.7, dx + ox + w, dy + oy + 4)
            if not any(b[0] < t[2] and t[0] < b[2] and b[1] < t[3] and t[1] < b[3] for t in taken):
                taken.append(b)
                label = f'<text class="alab" x="{b[0]:.1f}" y="{dy + oy:.1f}">{esc(a["source"])}</text>'
                break
        out.append(f'<g class="alt"><line x1="0" y1="{y1}" x2="{dx:.1f}" y2="{dy:.1f}"/>'
                   f'<circle class="adot" cx="{dx:.1f}" cy="{dy:.1f}" r="4"><title>{esc(a["note"])}</title></circle>'
                   f'{label}</g>')
    return out


def tooltip(p, x, y, vb_w, vb_h, mention_lines, cross=False, extra=()):
    """A <g class="tip"> beside the marker: name, modern name, confidence, mentions.
    mention_lines: [(label, [wrapped detail lines], href or None)]. With cross links
    the name links to the place's provenance entry. An invisible rect bridges the gap
    between the marker and the box so the tooltip stays open while the pointer moves
    onto it."""
    lines = [("name", esc(p["name"]), f"{common.OUTPUTS['provenance']}#{p['id']}" if cross else None)]
    if common.also_names(p):
        lines.append(("dim", esc(", ".join(common.also_names(p))), None))
    lines.append(("dim", esc(p["feature_type"] + (" · " + p["modern"] if p.get("modern") else "")), None))
    lines.append(("dim", esc(f"{p['lat']:.3f}, {p['lon']:.3f} · {CONF[p['coord_confidence']]}"), None))
    for cls, text in extra:
        lines.append((cls, esc(text), None))
    for a in p.get("alternatives", []):
        lines.append(("k", esc(f"Alternative: {a['source']}, lit on the map"), a.get("uri")))
        for d in textwrap.wrap(a["note"], TIP_CHARS):
            lines.append(("", esc(d), None))
    for label, detail, href in mention_lines:
        lines.append(("k", label, href))
        for d in detail:
            lines.append(("", esc(d), None))
    return tip_box(lines, x, y, vb_w, vb_h)


def tip_box(lines, x, y, vb_w, vb_h):
    """The tooltip's box, beside the marker at (x, y), kept inside the picture: lines
    of (class, escaped text, href or None)."""
    rows = (vb_h - 32) // TIP_LINE   # a tooltip taller than the picture is set in columns
    cols = -(-len(lines) // rows)
    rows = -(-len(lines) // cols)
    h = TIP_LINE * rows + 16
    w = TIP_W * cols
    ox, oy = 12, -14
    if x + ox + w > vb_w - 8:
        ox = max(-12 - w, 8 - x)
    if y + oy + h > vb_h - 8:
        oy = vb_h - 8 - h - y
    if y + oy < 8:
        oy = 8 - y
    # bridge, in marker coordinates, from the marker to the near edge of the box
    if ox > 0:
        bx0, bx1 = -12, ox + 2
    else:
        bx0, bx1 = min(ox + w - 2, 0), 12
    out = [f'<g class="tip" transform="translate({ox},{oy})">',
           f'<rect class="bridge" x="{bx0 - ox}" y="{-12 - oy}" width="{bx1 - bx0}" height="24" fill="transparent"/>',
           f'<rect class="box" x="0" y="0" width="{w}" height="{h}" rx="2"/>']
    for i, (cls, text, href) in enumerate(lines):
        tx, ty = 10 + TIP_W * (i // rows), 20 + TIP_LINE * (i % rows) + (5 if i else 0)
        c = f' class="{cls}"' if cls else ""
        if href:
            out.append(f'<a href="{esc(href)}"><text x="{tx}" y="{ty}"{c}>{text}</text></a>')
        else:
            out.append(f'<text x="{tx}" y="{ty}"{c}>{text}</text>')
    out.append("</g>")
    return "\n".join(out)


def episode_tip(ctx, place, eps, rest, x, y, vb_w, vb_h):
    """The tooltip of a highlight's diamond: the place, then each highlight there with
    its number, its passages linked to the text and its summary; and how many more
    episodes the interactive map has at that place."""
    cross = getattr(ctx, "cross_links", False)
    lines = [("name", esc(place["name"]), f"{common.OUTPUTS['provenance']}#ep-{eps[0]['id']}" if cross else None)]
    for e in eps:
        href = f"{common.OUTPUTS['text']}#{ctx.text_index.resolve(e['refs'][0])}" if cross else None
        lines.append(("k", esc(f"{e['n']} · {e['title']}"), None))
        for d in textwrap.wrap(e["summary"], TIP_CHARS):
            lines.append(("", esc(d), None))
        lines.append(("dim", esc("In the text: " + ", ".join(e["refs"])), href))
    if rest:
        lines.append(("dim", esc(f"{rest} more episode{'s' if rest > 1 else ''} here on the interactive map"), None))
    return tip_box(lines, x - 7, y - 7, vb_w, vb_h)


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
    eps = common.episodes_for_drawing(ctx) if ctx.episodes else []
    spots = {}   # place id -> the highlights there, the only episodes the SVG draws
    for e in eps:
        if e["hl"] and e.get("place") and ctx.by_id[e["place"]] in inside:
            spots.setdefault(e["place"], []).append(e)
    desc = (f"The route of Cyrus and the Ten Thousand from Sardis to Pergamum, 401-399 BC, with every place "
            f"Xenophon names in the Anabasis: {len(inside)} of {len(places)} places drawn, {len(route)} on the march, "
            f"{sum(1 for p in inside if common.is_people(p))} of them peoples and nations drawn as labels in capitals, "
            f"and {len(ctx_inside)} places drawn as background context only, which he does not name. "
            f"Equirectangular projection, standard parallel 38N, framed to {x0}-{x1}E, {y0}-{y1}N. "
            f"{sum(len(v) for v in spots.values())} highlights among the episodes of the story are marked with a diamond. "
            f"Hover or focus a marker for its record; anabasis_map.svg#<place id> highlights a place. "
            + (f"{geo['meta']['paleo']['legend']}. " if geo["meta"].get("paleo") else "")
            + (f"Outside the frame and not drawn: {', '.join(p['name'] for p in outside)}. " if outside else "")
            + (f"{common.release_line(ctx.release)}; the data {ctx.release['licences']['data']['name']}, the code "
               f"{ctx.release['licences']['code']['name']}; credits and corrections: {ctx.release['repository']}." if ctx.release else ""))
    out.append('<?xml version="1.0" encoding="UTF-8"?>')
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
               f'viewBox="0 0 {vb_w} {vb_h}" width="{vb_w}" height="{vb_h}" role="img" aria-labelledby="title desc">')
    out.append("<title id=\"title\">The march of the Ten Thousand, 401–399 BC</title>")
    out.append(f'<desc id="desc">{esc(desc)}</desc>')
    out.append("<style>\n" + common.theme_css() + "\n" + CSS.strip() + "\n</style>")
    out.append(f'<rect class="bg" x="0" y="0" width="{vb_w}" height="{vb_h}"/>')
    # the relief (Wave 7): one greyscale JPEG over the box, blended onto the land
    # colour; the sea is drawn over it, in the lakes' colour, from the coasts closed
    # round the edge of the box (common.sea_rings)
    if ctx.terrain:
        img = ctx.terrain["images"]["svg"]
        out.append(f'<image class="relief" x="0" y="0" width="{vb_w}" height="{vb_h}" preserveAspectRatio="none" '
                   f'href="{common.data_uri(common.DATA_DIR / img["file"])}"/>')

    sea = common.sea_rings((geo.get("fine") or geo), geo["meta"]["bbox"], ctx.mask)[0] if ctx.mask else []
    if sea:
        out.append('<path class="sea-fill" d="' + "".join(path_d(r, k, tx, ty) + "Z" for r in sea) + '"/>')

    # grid, in the same 2-degree steps as the interactive map
    out.append('<g class="grid">')
    for lon in range(int(x0) + (int(x0) % 2), int(x1) + 1, 2):
        out.append(f'<path d="M{X(lon):.1f} 0V{vb_h}"/>')
    for lat in range(int(y0) + (int(y0) % 2), int(y1) + 1, 2):
        out.append(f'<path d="M0 {Y(lat):.1f}H{vb_w}"/>')
    out.append("</g>")

    out.append("<g>")
    # the SVG cannot switch levels with the zoom: it draws the fine coasts and lakes
    # (Wave 7) with the coarse rivers, and the rivers Xenophon names under them all;
    # the modern shoreline where the reconstruction of c. 400 BC replaced it is thin
    # and dotted, underneath
    shore = geo.get("fine") or geo
    dropped = shore.get("dropped", {"coasts": [], "lakes": []})
    for c in dropped["coasts"] + dropped["lakes"]:
        out.append(f'<path class="modern" d="{path_d(c, k, tx, ty)}"/>')
    for r in geo.get("named_rivers", []):
        out.append(f'<path class="river" d="{path_d(r["pts"], k, tx, ty)}"><title>{esc(r["name"])} — {esc(r["note"])}</title></path>')
    for r in geo["rivers"]:
        out.append(f'<path class="river" d="{path_d(r["pts"], k, tx, ty)}"/>')
    for l in shore["lakes"]:
        out.append(f'<path class="lake" d="{path_d(l["pts"], k, tx, ty)}Z"/>')
    for c in shore["coasts"]:
        out.append(f'<path class="coast" d="{path_d(c, k, tx, ty)}"/>')
    out.append("</g>")
    # the line of march (Waves 8-9): one path per leg of data/route.json between
    # consecutive point stages, every march leg solid whatever its confidence (the
    # uncertainty is said in words, here in the title), a sail leg in its own dash;
    # never the chord (build.py --chords draws that instead, and the legend says so);
    # where the army divided (Wave 10, Phase 5) the other bodies' ways are drawn thin,
    # dotted by sea, under the main line, which is Xenophon's where he was with a unit;
    # a leg whose body first went by ship is dotted up to the landing
    legs, marks, route_legend = common.route_for_drawing(ctx)
    out.append('<g class="march">')
    for b in common.branches_for_drawing(ctx):
        cls = "route branch" + (" sail" if b["mode"] == "sail" else "")
        out.append(f'<path class="{cls}" d="{path_d(b["points"], k, tx, ty)}"><title>Where the army divided ({esc(b["case"])}): {esc(b["sentence"])}</title></path>')
    for l in legs:
        lv = l.get("landing_vertex")
        parts = [(l["points"], l["mode"] == "sail")] if lv is None else [(l["points"][:lv + 1], True), (l["points"][lv:], False)]
        why = f'; {l["why_uncertain"]}' if l.get("why_uncertain") else ""
        mode = "by ship to a landing, then on foot" if lv is not None else l["mode"]
        for pts, sail in parts:
            cls = "route" + (" sail" if sail else "")
            out.append(f'<path class="{cls}" d="{path_d(pts, k, tx, ty)}"><title>Leg {l["n"]}: {esc(l["from"].replace("_", " "))} to '
                       f'{esc(l["to"].replace("_", " "))} ({mode}, {l["confidence"]}{esc(why)})</title></path>')
    out.append('</g>')

    for t, lon, lat, size, anchor in SEAS:
        out.append(f'<text class="sea" x="{X(lon):.1f}" y="{Y(lat):.1f}" font-size="{size}" text-anchor="{anchor}">{esc(t)}</text>')
    # peoples and nations (Wave 5): a label in spaced capitals is the marker, placed by
    # the build so that it collides with no settlement label and no other people label;
    paleo = geo["meta"].get("paleo")
    paleo_lines = textwrap.wrap(paleo["legend"], 56) if paleo else []
    credit = "Coasts, lakes and the main rivers: Natural Earth" + (f"; {ctx.terrain['credit'][0].lower() + ctx.terrain['credit'][1:]}" if ctx.terrain else "")
    if ctx.release:
        credit += f". {common.release_line(ctx.release)}; data {ctx.release['licences']['data']['name']}"
    credit_lines = textwrap.wrap(credit, 48)
    route_lines = textwrap.wrap(route_legend, 56)
    lh = LEGEND_TOP + LEGEND_LINE * (len(route_lines) + 11 + len(paleo_lines))
    lx, ly = 10, vb_h - lh - 10
    sw, sh = SCALE_BOX_W, SCALE_BAR_H + 15 * len(credit_lines) + 4
    sx, sy = round(X(SCALE_BOX_LON)), vb_h - sh - 10
    # the two boxes; no label is placed under either
    boxes = {"legend": (lx, ly, LEGEND_BOX_W, lh), "scale bar": (sx, sy, sw, sh)}

    # every label with room is shown, as on the interactive map (layoutLabels): the anchors,
    # the peoples met, those only mentioned, the other stages, the other places. The peoples
    # all come before the stages here: a people has no marker, so its label must be drawn
    areas = ctx.areas["areas"] if ctx.areas else {}
    def dot_box(lon, lat, r, off=0):
        return (X(lon) + off - r, Y(lat) + off - r, 2 * r, 2 * r)

    dots = {p["id"]: dot_box(p["lon"], p["lat"], 3) for p in inside if not common.is_people(p)}
    others = [dot_box(*m["point"], 2.6) for m in marks if m["kind"] == "region" and m.get("point")]
    others += [dot_box(ctx.by_id[pid]["lon"], ctx.by_id[pid]["lat"], 3.8, -7) for pid in spots]
    taken = list(boxes.values())
    for t, lon, lat, size, anchor in SEAS:
        w = label_width(t, size, 4)
        taken.append((X(lon) - (w if anchor == "end" else w / 2), Y(lat) - size * 0.75, w, size))
    beside = {}
    all_marks = list(dots.values()) + others

    def place_named(want, any_spot=False):
        for p in inside:
            if p["id"] in dots and p["id"] not in beside and want(p):
                spot = place_beside(X(p["lon"]), Y(p["lat"]), label_width(p["name"], 12.5, 0, 0.5), taken,
                                    others + [b for i, b in dots.items() if i != p["id"]], (vb_w, vb_h), any_spot)
                if spot:
                    beside[p["id"]] = spot

    place_named(lambda p: p["id"] in anchors, True)
    taken += [dots[i] for i in dots if i in anchors]   # and no other label may cover their markers
    people = []
    for p in common.peoples_in_list_order(ctx.places["places"]):
        if p in inside:
            enc = common.prominence(p) == "encountered"
            size, spacing = (12.5, 2.3) if enc else (10.5, 1.7)
            label = common.people_label(p["name"])
            people.append({"p": p, "x": X(p["lon"]), "y": Y(p["lat"]), "enc": enc, "label": label, "size": size,
                           "w": label_width(label, size, spacing), "h": size})
    placed, crowded = place_people([n for n in people if n["enc"]], taken, (vb_w, vb_h), all_marks)
    more, more_crowded = place_people([n for n in people if not n["enc"]], taken, (vb_w, vb_h), all_marks, mark_cost=MEN_MARK_COST)
    placed.update(more)
    crowded += more_crowded
    place_named(lambda p: p.get("route_sequence"))
    place_named(lambda p: True)
    if crowded:
        print(f"note: {len(crowded)} people label(s) found no clear spot in the SVG and sit on their centroid", file=sys.stderr)

    # context objects: background labels with their explanation as a title, placed last
    ctx_labels = [{"p": p, "x": X(p["lon"]), "y": Y(p["lat"]), "w": label_width(p["name"], 13, 0, 0.5), "h": 13} for p in ctx_inside]
    # a mountain range is long: its label may go further along it, but not out to sea
    def on_land(x, y):
        lon0, lat0, lon1, lat1 = geo["meta"]["bbox"]
        lon = lon0 + (x - X(lon0)) / (X(lon1) - X(lon0)) * (lon1 - lon0)
        lat = lat0 + (y - Y(lat0)) / (Y(lat1) - Y(lat0)) * (lat1 - lat0)
        cell = common.mask_cell(ctx.mask, geo["meta"]["bbox"], lon, lat)
        return cell is None or common.mask_land(ctx.mask, *cell)

    for n in ctx_labels:
        if n["p"]["feature_type"] == "mountain range" and ctx.mask:
            n["reach"], n["on_land"] = 2.5 * CTX_REACH, on_land
    ctx_placed, ctx_crowded = place_people(ctx_labels, taken, (vb_w, vb_h), all_marks, reach=CTX_REACH)
    out.append('<g class="context">')
    for p in ctx_inside:
        if p["id"] in ctx_crowded:
            continue
        dx, dy, _, _ = ctx_placed[p["id"]]
        out.append(f'<text class="ctx" x="{X(p["lon"]) + dx:.1f}" y="{Y(p["lat"]) + dy:.1f}"><title>{esc(p["name"])} — shown for context, '
                   f'not named by Xenophon. {esc(p["note"])}</title>{esc(p["name"])}</text>')
    out.append("</g>")
    if ctx_crowded:
        print(f"note: no room in the SVG for the context label(s) {', '.join(ctx_crowded)}; the interactive map shows them as it zooms", file=sys.stderr)

    # a region stage's marker: a small open mark on the line where the march entered
    # its extent (data/route.json stages[]); the label stays at the region's position
    out.append('<g class="regionmarks">')
    for m in marks:
        if m["kind"] == "region" and m.get("point"):
            p = ctx.by_id[m["id"]]
            if p in inside:
                note = m.get("note") or "the march enters the region here"
                out.append(f'<circle class="rmk" cx="{X(m["point"][0]):.1f}" cy="{Y(m["point"][1]):.1f}" r="2.6"><title>Stage {m["sequence"]}, through {esc(p["name"])}: {esc(note)}</title></circle>')
    out.append('</g>')
    # markers: hollow rings for reconstructed and regional points, as on the interactive map
    out.append('<g class="markers">')
    for p in inside:
        x, y = X(p["lon"]), Y(p["lat"])
        if common.is_people(p):
            dx, dy, w, h = placed[p["id"]]
            enc = common.prominence(p) == "encountered"
            cls = "mk people " + ("enc" if enc else "men") + (" on" if p.get("route_sequence") else " off")
            out.append(f'<g id="{esc(p["id"])}" class="{cls}" transform="translate({x + dx:.1f},{y + dy:.1f})" tabindex="0">')
            out.append(f'<title>{esc(p["name"])}</title>')
            a = areas.get(p["id"])
            if a:
                d = " ".join(("L" if i else "M") + f"{X(q[0]) - x - dx:.1f} {Y(q[1]) - y - dy:.1f}" for i, q in enumerate(a["polygon"]))
                out.append(f'<path class="area" d="{d}Z"/>')
                for alt in a.get("alternatives", []):
                    d = " ".join(("L" if i else "M") + f"{X(q[0]) - x - dx:.1f} {Y(q[1]) - y - dy:.1f}" for i, q in enumerate(alt["polygon"]))
                    out.append(f'<path class="altarea" d="{d}Z"/>')
            out.append(f'<rect class="ring" x="{-w / 2 - 3:.1f}" y="{-h * 0.75 - 2:.1f}" width="{w + 6:.1f}" height="{h + 4:.1f}" rx="2"/>')
            out.append(f'<text class="plab" x="0" y="0">{esc(common.people_label(p["name"]))}</text>')
            out += alt_marks(p, X, Y, x + dx, y + dy, y0=-h / 4)
            out.append(f'<rect class="hit" x="{-w / 2 - 3:.1f}" y="{-h * 0.75 - 2:.1f}" width="{w + 6:.1f}" height="{h + 4:.1f}"/>')
            extra = [("k", "Met on the march, on its own ground" if enc else "Only mentioned")]
            if a:
                extra.append(("k", f"Extent, {a['confidence']}"))
                extra += [("", t) for t in textwrap.wrap(a["note"], TIP_CHARS)]
                extra += [("dim", t) for t in textwrap.wrap("Source: " + a["source"] + (f" ({a['licence']})" if a.get("licence") else ""), TIP_CHARS)]
                if a.get("fit"):
                    extra += [("dim", t) for t in textwrap.wrap(f"Fit residual: median {a['fit']['median_km']} km, p90 {a['fit']['p90_km']} km", TIP_CHARS)]
                for alt in a.get("alternatives", []):
                    extra += [("dim", t) for t in textwrap.wrap(f"Alternative outline, dotted ({alt['confidence']}): {alt['note']}", TIP_CHARS)]
            out.append(tooltip(p, x + dx, y + dy, vb_w, vb_h, mention_lines(ctx, p), cross, extra))
            out.append("</g>")
            continue
        on = bool(p.get("route_sequence"))
        recon = p["coord_confidence"] in ("low", "region")
        cls = "mk " + ("on" if on else "off") + (" recon" if recon else "") + (" shown" if p["id"] in beside else "")
        r = 4 if on else 3.3
        ox, oy = beside.get(p["id"], (9, 4.6))
        out.append(f'<g id="{esc(p["id"])}" class="{cls}" transform="translate({x:.1f},{y:.1f})" tabindex="0">')
        out.append(f'<title>{esc(p["name"])}</title>')
        out.append('<circle class="ring" r="8"/>')
        out.append(f'<circle class="dot" r="{r}"/>')
        if p["id"] in beside:   # the label is as good a target as the marker
            out.append(f'<rect class="hit" x="{ox:.1f}" y="{oy - 10.5:.1f}" width="{label_width(p["name"], 12.5, 0, 0.5):.1f}" height="14"/>')
        out.append(f'<text class="lab" x="{ox:.1f}" y="{oy:.1f}">{esc(p["name"])}</text>')
        out += alt_marks(p, X, Y, x, y, at=(ox, oy))
        out.append('<circle class="hit" r="9"/>')
        out.append(tooltip(p, x, y, vb_w, vb_h, mention_lines(ctx, p), cross))
        out.append("</g>")
    out.append("</g>")
    # the highlights among the episodes (Wave 10, Phase 3): a diamond above and to the
    # left of the place, the tooltip saying what happened there; the other episodes are
    # on the interactive map only, where zooming in shows them
    ep_points = []
    out.append('<g class="episodes">')
    for pid, hs in spots.items():
        p = ctx.by_id[pid]
        x, y = X(p["lon"]), Y(p["lat"])
        rest = sum(1 for e in eps if e.get("place") == pid and e["drawn"]) - len(hs)
        ep_points.append((pid, x - 7, y - 7))
        out.append(f'<g id="ep-{esc(hs[0]["id"])}" class="mk ep" transform="translate({x:.1f},{y:.1f})" tabindex="0">')
        out.append(f'<title>{esc(p["name"])}: ' + esc("; ".join(e["n"] + " " + e["title"] for e in hs)) + '</title>')
        out.append('<circle class="ring" cx="-7" cy="-7" r="8"/>')
        out.append('<path class="dm" d="M-7 -11.6L-2.4 -7L-7 -2.4L-11.6 -7Z"/>')
        out.append('<circle class="hit" cx="-7" cy="-7" r="8"/>')
        out.append(episode_tip(ctx, p, hs, rest, x, y, vb_w, vb_h))
        out.append("</g>")
    out.append("</g>")

    # legend
    # neither box may hide a place: every marker and label anchor drawn must lie clear of both
    hidden = [f"{p['id']} under the {name}" for p in inside for name, (bx, by, bw, bh) in boxes.items()
              if bx - 4 <= X(p["lon"]) <= bx + bw + 4 and by - 4 <= Y(p["lat"]) <= by + bh + 4]
    hidden += [f"the episode diamond at {pid} under the {name}" for pid, ex, ey in ep_points for name, (bx, by, bw, bh) in boxes.items()
               if bx - 4 <= ex <= bx + bw + 4 and by - 4 <= ey <= by + bh + 4]
    if hidden:
        raise ValueError("the SVG's legend boxes hide places: " + ", ".join(hidden))
    out.append(f'<g class="legend" transform="translate({boxes['legend'][0]},{boxes['legend'][1]})">')
    out.append(f'<rect class="box" x="0" y="0" width="{LEGEND_BOX_W}" height="{lh}" rx="2"/>')
    out.append('<text class="t" x="14" y="26">The march of the Ten Thousand, 401–399 BC</text>')
    ln = '<line x1="14" y1="-5" x2="32" y2="-5" '
    dash = 'stroke="var(--route)" stroke-width="2"'
    rows = [(f'{ln}{dash}/>', route_lines),
            (f'{ln}{dash} stroke-dasharray="1 4" stroke-linecap="round"/>', ["By sea"]),
            (f'{ln}class="route branch"/>', ["Army divided: the other bodies"]),
            ('<circle cx="23" cy="-5" r="4.6" fill="var(--pt-route)"/>', ["Stage of the march"]),
            ('<circle cx="23" cy="-5" r="3" class="rmk"/>', ["Region passed through: its marker"]),
            ('<circle cx="23" cy="-5" r="3.8" fill="none" stroke="var(--pt-other)" stroke-width="1.5"/>', ["Named only · hollow: reconstructed"]),
            ('<circle cx="23" cy="-5" r="3.8" fill="none" stroke="var(--pt-route)" stroke-width="1.3" stroke-dasharray="2 1.5"/>', ["Alternative location, on hover"]),
            ('<text class="ctx" x="23" y="0">Ab</text>', ["Context only, never named"]),
            ('<text class="met" x="14" y="0">AB</text>', ["People or nation met on the march"]),
            ('<text class="men" x="15" y="0">AB</text>', ["People or nation only mentioned"]),
            ('<rect x="15" y="-11" width="16" height="12" fill="var(--ink)" fill-opacity=".08" stroke="var(--ink-dim)" stroke-width="1" stroke-dasharray="2.5 2"/>', ["Extent, from a cited map or argued"]),
            ('<path class="ep dm" d="M23 -11L29 -5L23 1L17 -5Z"/>', ["Episode, a highlight of the story"])]
    if paleo:   # the same legend line as the interactive map, wrapped to the box
        rows.append((f'{ln}class="modern"/>', paleo_lines))
    y = LEGEND_TOP + 5
    for swatch, texts in rows:
        out.append(f'<g transform="translate(0,{y:g})">{swatch}' + "".join(f'<text x="44" y="{LEGEND_LINE * i:g}">{esc(t)}</text>' for i, t in enumerate(texts)) + "</g>")
        y += LEGEND_LINE * len(texts)
    out.append("</g>")
    # the scale bar (Wave 10, Phase 1) in its own box over the empty desert south of
    # Syria, with the source credits under it
    out.append(f'<g class="legend" transform="translate({boxes['scale bar'][0]},{boxes['scale bar'][1]})">')
    out.append(f'<rect class="box" x="0" y="0" width="{sw}" height="{sh}" rx="2"/>')
    out.extend(scale_block(k, 14, 4))
    for i, t in enumerate(credit_lines):
        out.append(f'<text x="12" y="{SCALE_BAR_H + 6 + 15 * i}" font-size="13">{esc(t)}</text>')
    out.append("</g>")
    out.append("</svg>")
    doc = "\n".join(out) + "\n"
    if "<script" in doc.lower():
        raise ValueError("the SVG must not contain a script element")
    return doc


def main():
    if len(sys.argv) != 2:
        print("usage: build_svg.py OUT.svg (the SVG is not one of the published pages)", file=sys.stderr)
        return 2
    out = pathlib.Path(sys.argv[1])
    out.write_text(build(common.load_context()), encoding="utf-8")
    print(f"built {out}  {out.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
