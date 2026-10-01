"""What the build scripts share: paths, the projection, data loading, validation,
citation resolution, and link checking across outputs.

Standard library only. scripts/build.py imports this, and so does every
scripts/build_<output>.py; the fetch_*.py scripts do not need it.
"""

import collections
import html
import json
import math
import pathlib
import re
import sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DIST = ROOT / "dist"
PLACES = DATA_DIR / "places.json"
GEO = DATA_DIR / "geo.json"
TEXT = DATA_DIR / "anabasis_dakyns.json"
PROVENANCE = DATA_DIR / "provenance.json"
NAME_INDEX = DATA_DIR / "name_index.json"
PALEO = DATA_DIR / "paleo.json"
AREAS = DATA_DIR / "areas.json"
TEMPLATE = ROOT / "src" / "map.template.html"

# The outputs, by the key each build_<output>.py goes under, and their file names.
# Links between outputs use these names as relative paths within dist/.
OUTPUTS = {
    "map": "anabasis_map.html",
    "svg": "anabasis_map.svg",
    "text": "anabasis.html",
    "provenance": "provenance.html",
    "index": "index.html",
}

VALID_KINDS = {"route", "route_nearby", "person_origin", "contingent_origin", "referenced"}
VALID_CONFIDENCE = {"high", "medium", "low", "region"}
VALID_METHODS = {"pleiades_match", "modern_site", "stage_count", "centroid", "disputed", "unsourced"}

FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Condensed:wght@400;500;600"
         "&family=Spectral:ital,wght@0,400;0,500;1,400&display=swap")


# ---- projection ------------------------------------------------------------------
# Equirectangular, standard parallel 38N: one unit is 0.01 degrees of latitude, and
# longitude is scaled by cos 38N. The same constants as px()/py() in the map template.

K = math.cos(math.radians(38))


def px(lon):
    return lon * K * 100


def py(lat):
    return -lat * 100


# ---- loading ---------------------------------------------------------------------

def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def load_places():
    return load_json(PLACES)


def load_geo():
    return load_json(GEO)


def load_text():
    return load_json(TEXT)


def load_provenance():
    return load_json(PROVENANCE)


def load_name_index():
    return load_json(NAME_INDEX)


def load_paleo():
    return load_json(PALEO)


def load_areas():
    return load_json(AREAS)


def route_of(places):
    """Places on the march, in route order."""
    return sorted((p for p in places if p.get("route_sequence")), key=lambda p: p["route_sequence"])


def named(places):
    """The places Xenophon names: everything that is not a context object."""
    return [p for p in places if not p.get("context")]


def context_of(places):
    """The context objects: drawn as background, never named in the text."""
    return [p for p in places if p.get("context")]


# ---- peoples and nations (Wave 5) ----------------------------------------------------
# A people, region or district is a territory, not a settlement: drawn as a label in
# spaced capitals, never as a ring. Its prominence is derived from its mentions, not
# from a flag: encountered on its own ground, or merely mentioned.

PEOPLE_TYPES = {"people/territory", "region", "district"}
ENCOUNTERED_KINDS = {"route", "route_nearby"}
AREA_CONFIDENCE = {"conventional", "argued", "vague"}
LABEL_PREFIXES = ("Country of the ", "Territory of the ", "The ")


def is_people(p):
    return p.get("feature_type") in PEOPLE_TYPES and not p.get("context")


def peoples(places):
    return [p for p in places if is_people(p)]


def prominence(p):
    """'encountered' if any mention is route or route_nearby, else 'mentioned'."""
    return "encountered" if any(m.get("kind") in ENCOUNTERED_KINDS for m in p.get("mentions", [])) else "mentioned"


def people_label(name):
    """The map label for a people or nation: the bare name, capitalised, the article
    and 'Country of the' stripped ('Country of the Carduchi' -> 'CARDUCHI')."""
    for pre in LABEL_PREFIXES:
        if name.startswith(pre):
            name = name[len(pre):]
            break
    return name.upper()


def peoples_in_list_order(places):
    """Encountered peoples first in route order (those without a stage after them, by
    name), then the mentioned ones alphabetically: the order the sidebar and the
    provenance page use."""
    ps = peoples(named(places))
    enc = [p for p in ps if prominence(p) == "encountered"]
    men = [p for p in ps if prominence(p) == "mentioned"]
    enc.sort(key=lambda p: (0, p["route_sequence"]) if p.get("route_sequence") else (1, p["name"]))
    men.sort(key=lambda p: p["name"])
    return enc + men


def point_in_ring(x, y, ring):
    inside = False
    n = len(ring)
    for i in range(n - 1):
        (x1, y1), (x2, y2) = ring[i], ring[i + 1]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                inside = not inside
    return inside


def km_to_ring(x, y, ring):
    """Great-circle-ish distance in km from a point to the nearest point of a ring,
    in the page's projected space (good enough at these latitudes)."""
    best = None
    for a, b in zip(ring, ring[1:]):
        ax, ay, bx, by, px_, py_ = a[0] * K, a[1], b[0] * K, b[1], x * K, y
        dx, dy = bx - ax, by - ay
        t = 0.0 if dx == 0 and dy == 0 else max(0.0, min(1.0, ((px_ - ax) * dx + (py_ - ay) * dy) / (dx * dx + dy * dy)))
        d = math.hypot(px_ - (ax + t * dx), py_ - (ay + t * dy))
        best = d if best is None or d < best else best
    return (best or 0.0) * 111.0


def validate_areas(areas, places_doc, geo, text_index=None):
    """Every key a people, region or district that exists; rings closed with at least
    four vertices, inside the map box; the centroid inside the ring or within the
    stated distance; source, confidence and note present; refs resolving."""
    problems = []
    meta = areas.get("meta", {})
    tol = meta.get("centroid_tolerance_km")
    if not isinstance(tol, (int, float)):
        problems.append("meta.centroid_tolerance_km missing")
        tol = 0
    entries = areas.get("areas")
    if not isinstance(entries, dict):
        return problems + ["areas missing or not an object"]
    by_id = {p["id"]: p for p in places_doc["places"]}
    x0, y0, x1, y1 = geo["meta"]["bbox"]
    for pid, a in entries.items():
        p = by_id.get(pid)
        if p is None:
            problems.append(f"{pid}: not a place")
            continue
        if not is_people(p):
            problems.append(f"{pid}: not a people, region or district ({p.get('feature_type')})")
        if not a.get("source"):
            problems.append(f"{pid}: no source")
        if a.get("confidence") not in AREA_CONFIDENCE:
            problems.append(f"{pid}: bad confidence '{a.get('confidence')}'")
        if not a.get("note"):
            problems.append(f"{pid}: no note")
        for r in a.get("refs", []):
            if not parse_citation(r):
                problems.append(f"{pid}: malformed citation '{r}'")
            elif text_index is not None and text_index.resolve(r) is None:
                problems.append(f"{pid}: citation {r} does not resolve")
        # a sourced polygon (Wave 6) names its map and licence and records its fit's residuals;
        # a median above 25 km is a warning, not a failure, as the roadmap asks
        if a.get("map"):
            fit = a.get("fit") or {}
            if not a.get("licence"):
                problems.append(f"{pid}: sourced from a map but no licence recorded")
            if not isinstance(fit.get("median_km"), (int, float)) or not isinstance(fit.get("p90_km"), (int, float)):
                problems.append(f"{pid}: sourced from a map but the fit residual (median_km, p90_km) is not recorded")
            elif fit["median_km"] > 25:
                print(f"warning: {pid}: the {a['map']} map's fit has a median residual of {fit['median_km']} km, above 25 km", file=sys.stderr)
        rings = [("polygon", a.get("polygon"))]
        for i, alt in enumerate(a.get("alternatives", [])):
            if not alt.get("source"):
                problems.append(f"{pid}: alternative {i} has no source")
            if alt.get("confidence") not in AREA_CONFIDENCE:
                problems.append(f"{pid}: alternative {i} has bad confidence '{alt.get('confidence')}'")
            for r in alt.get("refs", []):
                if not parse_citation(r):
                    problems.append(f"{pid}: alternative {i}: malformed citation '{r}'")
                elif text_index is not None and text_index.resolve(r) is None:
                    problems.append(f"{pid}: alternative {i}: citation {r} does not resolve")
            rings.append((f"alternative {i}", alt.get("polygon")))
        for what, ring in rings:
            if not isinstance(ring, list) or len(ring) < 5:
                problems.append(f"{pid}: {what} needs at least four vertices plus the closing one")
                continue
            if ring[0] != ring[-1]:
                problems.append(f"{pid}: {what} ring is not closed")
            for x, y in ring:
                if not (x0 <= x <= x1 and y0 <= y <= y1):
                    problems.append(f"{pid}: {what} vertex ({x}, {y}) outside the map box")
                    break
            if not point_in_ring(p["lon"], p["lat"], ring):
                d = km_to_ring(p["lon"], p["lat"], ring)
                if d > tol:
                    problems.append(f"{pid}: centroid is {d:.0f} km outside its {what} (tolerance {tol} km)")
    return problems


def in_page_order(places):
    """Route order first, then the rest alphabetically, then the context objects
    alphabetically: the order every list uses."""
    rest = sorted((p for p in named(places) if not p.get("route_sequence")), key=lambda p: p["name"])
    return route_of(places) + rest + sorted(context_of(places), key=lambda p: p["name"])


# ---- citations and the text index ------------------------------------------------

RE_CITATION = re.compile(r"^([1-7])\.(\d{1,2})(?:\.(\d{1,3}))?$")


def parse_citation(s):
    """'1.2.6' -> (1, 2, 6); '1.2' -> (1, 2, None); anything else -> None."""
    m = RE_CITATION.match(s) if isinstance(s, str) else None
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), (int(m.group(3)) if m.group(3) else None)


def chapter_anchors(book_n, chapter_n, paragraphs):
    """Assign anchors to a chapter's paragraphs and section marks.

    Returns a list, one entry per paragraph: (paragraph_id, [(section, mark_id, offset), ...]).
    A paragraph whose first line carries a section number gets that citation as its id
    ('1.2.6'). One that does not shares the most recent section's anchor with a letter
    suffix ('1.2.6b', then '1.2.6c'). Every section number printed mid-paragraph gets
    its own anchor at its offset, so a citation lands on the line where the section
    begins. The first paragraph of a chapter always carries section 1 (validate_text
    checks), so every paragraph has a base to hang from."""
    out = []
    last = f"{book_n}.{chapter_n}.1"
    suffix = collections.Counter()
    for p in paragraphs:
        marks = []
        if p["section"] is not None:
            pid = f"{book_n}.{chapter_n}.{p['section']}"
        else:
            suffix[last] += 1
            pid = last + "bcdefghijklmnopqrstuvwxyz"[suffix[last] - 1]
        for section, offset in p["marks"]:
            mid = f"{book_n}.{chapter_n}.{section}"
            marks.append((section, mid, offset))
            last = mid
        out.append((pid, marks))
    return out


class TextIndex:
    """Everything the other outputs need to know about the text: which anchors exist
    and what a citation resolves to."""

    def __init__(self, text_doc):
        self.ids = set()
        self.marks = {}       # (book, chapter) -> [(section, id)], ascending
        self.chapters = {}    # (book, chapter) -> first paragraph id
        self.anchors = {}     # (book, chapter) -> chapter_anchors() result
        for b in text_doc["books"]:
            self.ids.add(str(b["n"]))
            for c in b["chapters"]:
                key = (b["n"], c["n"])
                self.ids.add(f"{b['n']}.{c['n']}")
                anchors = chapter_anchors(b["n"], c["n"], c["paragraphs"])
                self.anchors[key] = anchors
                self.chapters[key] = anchors[0][0] if anchors else None
                marks = []
                for pid, ms in anchors:
                    self.ids.add(pid)
                    for section, mid, _ in ms:
                        self.ids.add(mid)
                        marks.append((section, mid))
                self.marks[key] = sorted(marks)

    def resolve(self, citation):
        """The anchor a citation lands on: the greatest section mark of that chapter
        not above the cited section; the chapter itself for a chapter-level citation.
        None if the citation is malformed or the chapter does not exist."""
        parsed = parse_citation(citation)
        if not parsed:
            return None
        b, c, s = parsed
        if (b, c) not in self.marks:
            return None
        if s is None:
            return f"{b}.{c}"
        best = None
        for section, mid in self.marks[(b, c)]:
            if section <= s:
                best = mid
            else:
                break
        return best


# ---- validation ------------------------------------------------------------------

def validate_places(doc, text_index=None, refs_required=False):
    """Return a list of problems. Empty list means the data is sound."""
    problems = []
    places = doc["places"]

    ids = [p["id"] for p in places]
    for pid, n in collections.Counter(ids).items():
        if n > 1:
            problems.append(f"duplicate id: {pid} ({n}x)")

    seqs = sorted(p["route_sequence"] for p in places if p.get("route_sequence"))
    if seqs:
        for s, n in collections.Counter(seqs).items():
            if n > 1:
                problems.append(f"duplicate route_sequence: {s} ({n}x)")
        missing = [n for n in range(1, seqs[-1] + 1) if n not in seqs]
        if missing:
            problems.append(f"gaps in route_sequence: {missing}")

    for p in places:
        where = p.get("id", "<no id>")
        for field in ("id", "name", "feature_type", "lat", "lon", "coord_confidence", "mentions"):
            if field not in p:
                problems.append(f"{where}: missing field '{field}'")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", str(p.get("id", ""))):
            problems.append(f"{where}: id is not a lowercase slug")
        if not -90 <= p.get("lat", 999) <= 90:
            problems.append(f"{where}: lat out of range ({p.get('lat')})")
        if not -180 <= p.get("lon", 999) <= 180:
            problems.append(f"{where}: lon out of range ({p.get('lon')})")
        if p.get("coord_confidence") not in VALID_CONFIDENCE:
            problems.append(f"{where}: bad coord_confidence '{p.get('coord_confidence')}'")
        if p.get("context"):
            if p.get("mentions"):
                problems.append(f"{where}: a context object cannot carry mentions")
            if p.get("route_sequence"):
                problems.append(f"{where}: a context object cannot be a stage of the march")
            if not p.get("note"):
                problems.append(f"{where}: a context object needs a note saying why it is here")
            for r in p.get("see", []):
                if not parse_citation(r):
                    problems.append(f"{where}: malformed citation '{r}' in see")
                elif text_index is not None and text_index.resolve(r) is None:
                    problems.append(f"{where}: citation {r} in see does not resolve")
        else:
            if not p.get("mentions"):
                problems.append(f"{where}: no mentions")
            if p.get("note") or p.get("see"):
                problems.append(f"{where}: note and see belong to context objects only")
        for a in p.get("alternatives", []):
            for field in ("lat", "lon", "source", "note"):
                if field not in a:
                    problems.append(f"{where}: alternative missing '{field}'")
            if not (-90 <= a.get("lat", 999) <= 90 and -180 <= a.get("lon", 999) <= 180):
                problems.append(f"{where}: alternative out of range")
        for m in p.get("mentions", []):
            if m.get("kind") not in VALID_KINDS:
                problems.append(f"{where}: bad mention kind '{m.get('kind')}'")
            if not isinstance(m.get("book"), int) or not 1 <= m.get("book", 0) <= 7:
                problems.append(f"{where}: mention book should be 1-7, got {m.get('book')}")
            if not m.get("detail"):
                problems.append(f"{where}: mention with no detail")
            refs = m.get("refs")
            if refs is None:
                if refs_required:
                    problems.append(f"{where}: book {m.get('book')} mention has no refs")
                continue
            if not isinstance(refs, list) or not refs:
                problems.append(f"{where}: refs must be a non-empty list")
                continue
            for r in refs:
                parsed = parse_citation(r)
                if not parsed:
                    problems.append(f"{where}: malformed citation '{r}'")
                    continue
                if parsed[0] != m.get("book"):
                    problems.append(f"{where}: citation {r} is not in book {m.get('book')}")
                if parsed[2] is None and not m.get("ref_note"):
                    problems.append(f"{where}: chapter-level citation {r} needs a ref_note")
                if text_index is not None and text_index.resolve(r) is None:
                    problems.append(f"{where}: citation {r} does not resolve")

    return problems


def validate_geo(geo):
    """Return a list of problems with data/geo.json. Structure and range only: the
    geometry itself comes from Natural Earth and is not second-guessed here."""
    problems = []
    meta = geo.get("meta", {})
    bbox = meta.get("bbox")
    if not (isinstance(bbox, list) and len(bbox) == 4):
        problems.append("meta.bbox missing or malformed")
        bbox = [-180, -90, 180, 90]
    x0, y0, x1, y1 = bbox
    layers = (("coasts", lambda c: c), ("rivers", lambda r: r["pts"]), ("lakes", lambda l: l["pts"]))
    for key, pts_of in layers:
        items = geo.get(key)
        if not isinstance(items, list) or not items:
            problems.append(f"{key}: missing or empty")
            continue
        for i, item in enumerate(items):
            try:
                pts = pts_of(item)
            except (KeyError, TypeError):
                problems.append(f"{key}[{i}]: malformed entry")
                continue
            if len(pts) < (3 if key == "lakes" else 2):
                problems.append(f"{key}[{i}]: too few vertices ({len(pts)})")
            for lon, lat in pts:
                if not (x0 - 1e-9 <= lon <= x1 + 1e-9 and y0 - 1e-9 <= lat <= y1 + 1e-9):
                    problems.append(f"{key}[{i}]: vertex outside bbox ({lon}, {lat})")
                    break
    return problems


def validate_text(doc):
    """Return a list of problems with data/anabasis_dakyns.json: the structure the
    anchors depend on."""
    problems = []
    books = doc.get("books", [])
    if [b.get("n") for b in books] != list(range(1, 8)):
        problems.append(f"expected books 1-7, got {[b.get('n') for b in books]}")
    for b in books:
        ns = [c.get("n") for c in b.get("chapters", [])]
        if ns != list(range(1, len(ns) + 1)):
            problems.append(f"book {b.get('n')}: chapters numbered {ns}")
        for c in b.get("chapters", []):
            where = f"book {b.get('n')} ch {c.get('n')}"
            paras = c.get("paragraphs", [])
            if not paras:
                problems.append(f"{where}: no paragraphs")
                continue
            if paras[0].get("section") != 1:
                problems.append(f"{where}: first paragraph does not start at section 1")
            secs = []
            for p in paras:
                if not p.get("text"):
                    problems.append(f"{where}: empty paragraph")
                for mark in p.get("marks", []):
                    if not (isinstance(mark, list) and len(mark) == 2 and 0 <= mark[1] <= len(p.get("text", ""))):
                        problems.append(f"{where}: malformed mark {mark}")
                        continue
                    secs.append(mark[0])
                if p.get("section") is not None and (not p.get("marks") or p["marks"][0] != [p["section"], 0]):
                    problems.append(f"{where}: section {p.get('section')} not the first mark at offset 0")
            if secs != sorted(set(secs)):
                problems.append(f"{where}: section marks not strictly increasing: {secs}")
            notes = [n.get("n") for p in paras for n in p.get("notes", [])]
            if notes != list(range(1, len(notes) + 1)):
                problems.append(f"{where}: footnotes numbered {notes}")
    return problems


def validate_provenance(prov, places_doc):
    """One entry per place, no extras, each well-formed."""
    problems = []
    entries = prov.get("places")
    if not isinstance(entries, dict):
        return ["provenance.places missing or not an object"]
    ids = {p["id"] for p in places_doc["places"]}
    for pid in sorted(ids - set(entries)):
        problems.append(f"{pid}: no provenance entry")
    for pid in sorted(set(entries) - ids):
        problems.append(f"{pid}: provenance entry for a place that does not exist")
    for pid, e in entries.items():
        if e.get("method") not in VALID_METHODS:
            problems.append(f"{pid}: bad method '{e.get('method')}'")
        if not isinstance(e.get("references"), list):
            problems.append(f"{pid}: references must be a list")
        if not e.get("reasoning"):
            problems.append(f"{pid}: no reasoning")
        if not e.get("checked"):
            problems.append(f"{pid}: no checked date")
        pl = e.get("pleiades")
        if pl is not None:
            for field in ("id", "uri", "title", "lat", "lon", "distance_km"):
                if field not in pl:
                    problems.append(f"{pid}: pleiades block missing '{field}'")
        if e.get("method") == "pleiades_match" and pl is None:
            problems.append(f"{pid}: method pleiades_match without a pleiades block")
    return problems


def counts(doc):
    places = doc["places"]
    kinds = collections.Counter(m["kind"] for p in places for m in p["mentions"])
    return {
        "places_total": len(places),
        "named": len(named(places)),
        "context": len(context_of(places)),
        "on_route": sum(1 for p in places if p.get("route_sequence")),
        "with_alternatives": sum(1 for p in places if p.get("alternatives")),
        "peoples": {"encountered": sum(1 for p in peoples(named(places)) if prominence(p) == "encountered"),
                    "mentioned": sum(1 for p in peoples(named(places)) if prominence(p) == "mentioned")},
        "mentions_total": sum(kinds.values()),
        "mentions_by_kind": dict(sorted(kinds.items())),
        "coord_confidence": dict(sorted(collections.Counter(
            p["coord_confidence"] for p in places).items())),
    }


# ---- the reconstructed Gulf head: substituting the basemap (Wave 4) ----------------
# data/paleo.json holds polylines in named layers, each layer with a replace_box.
# Inside that box the modern Natural Earth geometry of the layer is dropped and the
# reconstruction drawn instead; the dropped modern coast (and lake outlines) are kept
# aside so both maps can draw them dotted. This happens here, once, so the interactive
# map and the SVG show the same picture.

PALEO_LAYERS = {"coast": "coasts", "rivers": "rivers", "lake": "lakes", "marsh": None}
PALEO_CONFIDENCE = {"high", "medium", "low"}


def _clip_segment(a, b, box):
    """Liang-Barsky: the part of a-b inside box as (p, q, t0, t1), or None."""
    x0, y0, x1, y1 = box
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if p == 0:
            if q < 0:
                return None
            continue
        t = q / p
        if p < 0:
            if t > t1:
                return None
            t0 = max(t0, t)
        else:
            if t < t0:
                return None
            t1 = min(t1, t)
    return [a[0] + t0 * dx, a[1] + t0 * dy], [a[0] + t1 * dx, a[1] + t1 * dy], t0, t1


def _round3(pts):
    out = []
    for x, y in pts:
        q = [round(x, 3) + 0.0, round(y, 3) + 0.0]
        if not out or q != out[-1]:
            out.append(q)
    return out


def split_by_box(pts, box):
    """A polyline split at a box: (pieces inside, pieces outside), each cut exactly at
    the box edge, rounded to the basemap's three decimals."""
    inside, outside, cur_in, cur_out = [], [], [], []
    def flush(cur, dest):
        if len(cur) > 1:
            dest.append(cur)
        return []
    for a, b in zip(pts, pts[1:]):
        seg = _clip_segment(a, b, box)
        if seg is None:
            cur_in = flush(cur_in, inside)
            if not cur_out:
                cur_out = [a]
            cur_out.append(b)
            continue
        p, q, t0, t1 = seg
        if t0 > 0:
            if not cur_out:
                cur_out = [a]
            cur_out.append(p)
        cur_out = flush(cur_out, outside)
        if not cur_in or cur_in[-1] != p:
            cur_in = flush(cur_in, inside)
            cur_in = [p]
        cur_in.append(q)
        if t1 < 1:
            cur_in = flush(cur_in, inside)
            cur_out = [q, b]
    flush(cur_in, inside)
    flush(cur_out, outside)
    return [_round3(x) for x in inside if len(_round3(x)) > 1], [_round3(x) for x in outside if len(_round3(x)) > 1]


def _on_edge(p, box, eps=1e-6):
    x0, y0, x1, y1 = box
    return (abs(p[0] - x0) < eps or abs(p[0] - x1) < eps or abs(p[1] - y0) < eps or abs(p[1] - y1) < eps)


def _same_edge(p, q, box, eps=1e-6):
    x0, y0, x1, y1 = box
    for v in (x0, x1):
        if abs(p[0] - v) < eps and abs(q[0] - v) < eps:
            return True
    for v in (y0, y1):
        if abs(p[1] - v) < eps and abs(q[1] - v) < eps:
            return True
    return False


def _dist(p, q):
    """Distance in the page's projected space, in degrees of latitude."""
    return math.hypot((p[0] - q[0]) * K, p[1] - q[1])


def _box_intersection(a, b):
    return [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]


def substitute_paleo(geo, paleo):
    """Return (geo with the reconstruction drawn in, problems). geo is not modified.

    Per layer: modern pieces inside the replace_box are dropped and the reconstructed
    lines drawn instead. A reconstructed line whose end lies on the replace_box edge
    (but not on the map's own edge, where every line simply stops) is joined to the
    nearest cut end of a dropped modern line on that edge, within
    meta.join_tolerance_deg; a coast that cannot be joined is a problem. The dropped
    modern coast pieces and lake rings go into geo["dropped"] to be drawn dotted."""
    problems = []
    out = {"meta": dict(geo["meta"]), "coasts": list(geo["coasts"]), "rivers": list(geo["rivers"]),
           "lakes": list(geo["lakes"]), "dropped": {"coasts": [], "lakes": []}}
    bbox = geo["meta"]["bbox"]
    tol = paleo["meta"].get("join_tolerance_deg", 0.03)
    summary = {}
    for layer, spec in paleo["layers"].items():
        key = PALEO_LAYERS.get(layer)
        if key is None:
            continue
        box = _box_intersection(spec["replace_box"], bbox)
        cuts = []       # ends of modern pieces cut at the box edge
        kept, dropped = [], []
        if key == "lakes":
            for lake in out["lakes"]:
                pts = lake["pts"]
                if any(box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in pts):
                    dropped.append(pts + [pts[0]])
                else:
                    kept.append(lake)
        else:
            for item in out[key]:
                pts = item if key == "coasts" else item["pts"]
                inside, outside = split_by_box(pts, box)
                if not inside:
                    kept.append(item)
                    continue
                dropped.extend(inside)
                for piece in outside:
                    kept.append(piece if key == "coasts" else {"name": item["name"], "pts": piece})
                    for end in (piece[0], piece[-1]):
                        if _on_edge(end, box):
                            cuts.append(end)
        joins = 0
        drawn = []
        for line in spec["lines"]:
            pieces, _ = split_by_box(line["pts"], bbox)
            for pts in pieces:
                pts = list(pts)
                for at in (0, -1):
                    end = pts[at]
                    if _on_edge(end, bbox):
                        continue
                    on_edge = _on_edge(end, box)
                    if key == "coasts" and not on_edge:
                        continue
                    # a coast joins across its edge; a river joins the cut end of the modern
                    # river it continues wherever that end is, within the tolerance
                    near = [c for c in cuts if _same_edge(c, end, box)] if on_edge else cuts
                    best = min(near, key=lambda c: _dist(c, end)) if near else None
                    if best is not None and _dist(best, end) <= tol:
                        if best != end:
                            if at == 0:
                                pts.insert(0, best)
                            else:
                                pts.append(best)
                            joins += 1
                    elif key == "coasts":
                        problems.append(f"{layer}: '{line['name']}' ends at {end} on the replace_box edge "
                                        f"but no modern coast is cut within {tol} degrees of it")
                if key == "coasts":
                    drawn.append(pts)
                elif key == "rivers":
                    drawn.append({"name": line["name"], "pts": pts})
                else:
                    drawn.append({"name": line["name"], "pts": pts[:-1] if pts[0] == pts[-1] else pts})
        out[key] = kept + drawn
        if key in ("coasts", "lakes"):
            out["dropped"][key].extend(dropped)
        summary[layer] = {"replace_box": spec["replace_box"], "lines": len(drawn),
                          "vertices": sum(len(d if key == "coasts" else d["pts"]) for d in drawn),
                          "modern_dropped": len(dropped), "joins": joins}
    out["meta"]["paleo"] = {"source": paleo["meta"]["source"], "licence": paleo["meta"]["licence"],
                            "legend": paleo["meta"]["legend"], "layers": summary}
    return out, problems


def validate_paleo(paleo, geo):
    """Structure and the rules the roadmap sets: every line has at least two vertices
    inside the map box, a non-empty source, a known confidence, a note, and lies within
    its layer's replace_box; every layer names a box; the coast joins the modern coast
    at the box edges (substitute_paleo reports that)."""
    problems = []
    meta = paleo.get("meta", {})
    for field in ("source", "licence", "legend", "join_tolerance_deg"):
        if not meta.get(field):
            problems.append(f"meta.{field} missing")
    layers = paleo.get("layers")
    if not isinstance(layers, dict) or not layers:
        return problems + ["layers missing or empty"]
    bx0, by0, bx1, by1 = geo["meta"]["bbox"]
    for layer, spec in layers.items():
        if layer not in PALEO_LAYERS:
            problems.append(f"{layer}: unknown layer (expected one of {sorted(PALEO_LAYERS)})")
            continue
        box = spec.get("replace_box")
        if not (isinstance(box, list) and len(box) == 4 and box[0] < box[2] and box[1] < box[3]):
            problems.append(f"{layer}: replace_box missing or malformed")
            continue
        for i, line in enumerate(spec.get("lines", [])):
            where = f"{layer}[{i}] {line.get('name', '')}".strip()
            pts = line.get("pts")
            if not isinstance(pts, list) or len(pts) < 2:
                problems.append(f"{where}: fewer than two vertices")
                continue
            if not line.get("source"):
                problems.append(f"{where}: no source")
            if line.get("confidence") not in PALEO_CONFIDENCE:
                problems.append(f"{where}: bad confidence '{line.get('confidence')}'")
            if not line.get("note"):
                problems.append(f"{where}: no note")
            inside = 0
            for x, y in pts:
                if not (box[0] - 1e-9 <= x <= box[2] + 1e-9 and box[1] - 1e-9 <= y <= box[3] + 1e-9):
                    problems.append(f"{where}: vertex ({x}, {y}) outside the layer's replace_box")
                    break
                if bx0 <= x <= bx1 and by0 <= y <= by1:
                    inside += 1
            if inside < 2:
                problems.append(f"{where}: fewer than two vertices inside the map box")
    if not problems:
        problems += substitute_paleo(geo, paleo)[1]
    return problems


# ---- HTML helpers ----------------------------------------------------------------

def esc(s):
    return html.escape(str(s), quote=True)


def theme_css():
    """The colour tokens, lifted from the map template so every output shares them.
    The block runs from the start of the template's <style> to its first rule that
    is not a :root token block."""
    tpl = TEMPLATE.read_text(encoding="utf-8")
    start = tpl.index("<style>") + len("<style>")
    end = tpl.index("*,*::before,*::after")
    block = tpl[start:end].strip()
    if ":root{" not in block or 'data-theme="light"' not in block:
        raise ValueError("could not find the theme tokens in the map template")
    return block


def typographic(s):
    """Dakyns' text as the Gutenberg file has it, with its ASCII double hyphen shown
    as a dash. The words are not touched."""
    return s.replace("--", "—")


# ---- link checking ---------------------------------------------------------------

class _Collector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if d.get("id"):
            self.ids.add(d["id"])
        for key in ("href", "xlink:href"):
            if d.get(key) is not None:
                self.hrefs.append((tag, d[key]))


def scan(document):
    """ids and hrefs in an HTML or SVG document."""
    c = _Collector()
    c.feed(document)
    return c.ids, c.hrefs


def check_links(outputs, virtual=None):
    """outputs: {filename: document text}. Every relative link in every document must
    name an output that exists and, if it has a fragment, an id in it. `virtual` maps an
    output to fragments it answers without a static id: the interactive map selects the
    place named in its hash in script, so its fragments are the place ids. Returns problems."""
    scanned = {name: scan(doc) for name, doc in outputs.items()}
    for name, ids in (virtual or {}).items():
        if name in scanned:
            scanned[name] = (scanned[name][0] | set(ids), scanned[name][1])
    problems = []
    for name, (_, hrefs) in scanned.items():
        seen = set()
        for tag, href in hrefs:
            if href in seen:
                continue
            seen.add(href)
            if re.match(r"^[a-z][a-z0-9+.-]*:", href):
                continue  # absolute: https:, mailto:, ...
            path, _, frag = href.partition("#")
            target = name if path in ("", ".") else path
            if target not in scanned:
                problems.append(f"{name}: link to '{href}' but no output named '{target}'")
                continue
            if frag and frag not in scanned[target][0]:
                problems.append(f"{name}: link to '{href}' but no id '{frag}' in {target}")
    return problems


# ---- the build context -----------------------------------------------------------

class Context:
    """The loaded data every build script draws on. Optional files (provenance, the
    name index) are None when absent; build.py decides what is required."""

    def __init__(self):
        self.places = load_places()
        self.geo_modern = load_geo()
        self.paleo = load_paleo() if PALEO.exists() else None
        # the basemap every output draws: the modern one with the Gulf head substituted
        self.geo = substitute_paleo(self.geo_modern, self.paleo)[0] if self.paleo else self.geo_modern
        self.text = load_text()
        self.text_index = TextIndex(self.text)
        self.areas = load_areas() if AREAS.exists() else None
        self.provenance = load_provenance() if PROVENANCE.exists() else None
        self.name_index = load_name_index() if NAME_INDEX.exists() else None

    @property
    def by_id(self):
        return {p["id"]: p for p in self.places["places"]}


def load_context():
    return Context()
