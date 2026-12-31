"""What the build scripts share: paths, the projection, data loading, validation,
citation resolution, and link checking across outputs.

Standard library only. scripts/build.py imports this, and so does every
scripts/build_<output>.py; the fetch_*.py scripts do not need it.
"""

import bisect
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
PALEO_AEGEAN = DATA_DIR / "paleo_aegean.json"
PALEO_RIVERS = DATA_DIR / "paleo_rivers.json"
PALEO_LAKES = DATA_DIR / "paleo_lakes.json"
LAKES = DATA_DIR / "lakes.json"
PREVIEW = ROOT / "src" / "preview.jpg"      # the picture a shared link shows, copied to dist/
AREAS = DATA_DIR / "areas.json"
TERRAIN = DATA_DIR / "terrain.json"
LEGS = DATA_DIR / "legs.json"
ROUTE = DATA_DIR / "route.json"
RECONSTRUCTIONS = DATA_DIR / "reconstructions.json"
EPISODES = DATA_DIR / "episodes.json"
RELEASE = DATA_DIR / "release.json"
QUESTIONS = DATA_DIR / "questions.json"
TEMPLATE = ROOT / "src" / "map.template.html"

# The outputs, by the key each build_<output>.py goes under, and their file names.
# Links between outputs use these names as relative paths within dist/. The map is the
# landing page (the owner, 2026-12-31).
OUTPUTS = {
    "map": "index.html",
    "text": "anabasis.html",
    "provenance": "provenance.html",
    "about": "about.html",
}

# size budgets on disk (docs/ROADMAP.md, Wave 7): the build warns above them
BUDGETS = {"map": 8 * 1024 * 1024}

VALID_KINDS = {"route", "route_nearby", "person_origin", "contingent_origin", "referenced"}
VALID_CONFIDENCE = {"high", "medium", "low", "region"}
VALID_METHODS = {"pleiades_match", "modern_site", "stage_count", "centroid", "disputed", "unsourced"}

# The typefaces, as Google Fonts serves them (woff2, the Latin and extended Latin subsets),
# unchanged, with their licences beside them. Each page carries them, so that it asks no
# other server for anything.
FONTS = ROOT / "src" / "fonts"
FACES = [("IBM Plex Sans Condensed", 400, "normal"), ("IBM Plex Sans Condensed", 500, "normal"), ("IBM Plex Sans Condensed", 600, "normal"),
         ("Spectral", 400, "normal"), ("Spectral", 500, "normal"), ("Spectral", 400, "italic")]
SUBSETS = {"latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF",
           "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"}


def font_css():
    """The @font-face rules with the font files inlined."""
    import base64
    out = ['/* IBM Plex Sans Condensed, Copyright (c) 2017 IBM Corp. with Reserved Font Name "Plex"; Spectral, Copyright 2017 The Spectral '
           'Project Authors (https://github.com/productiontype/Spectral). Both under the SIL Open Font License 1.1, https://openfontlicense.org */']
    for family, weight, style in FACES:
        for subset, span in SUBSETS.items():
            name = f"{family.lower().replace(' ', '-')}-{weight}{'i' if style == 'italic' else ''}-{subset}.woff2"
            data = base64.b64encode((FONTS / name).read_bytes()).decode("ascii")
            out.append(f'@font-face{{font-family:"{family}";font-style:{style};font-weight:{weight};font-display:swap;'
                       f'src:url(data:font/woff2;base64,{data}) format("woff2");unicode-range:{span}}}')
    return "\n".join(out)


# ---- projection ------------------------------------------------------------------
# Equirectangular, standard parallel 38N: one unit is 0.01 degrees of latitude, and
# longitude is scaled by cos 38N. The same constants as px()/py() in the map template.

K = math.cos(math.radians(38))
KM_PER_DEG = 111.32   # kilometres in a degree of latitude, and of longitude at the equator;
                      # at the standard parallel a degree of longitude is KM_PER_DEG * K = 87.7 km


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


def load_paleos():
    """Every reconstructed region as {id, title, meta, layers}, in the order they are drawn:
    the Gulf head (data/paleo.json), then the regions of data/paleo_aegean.json, which is a
    file of its own because its licence is (ODbL), and those of data/paleo_rivers.json
    and data/paleo_lakes.json."""
    out = []
    if PALEO.exists():
        d = load_paleo()
        out.append({"id": "gulf", "title": "The head of the Persian Gulf", "meta": d["meta"], "layers": d["layers"]})
    for path in (PALEO_AEGEAN, PALEO_RIVERS, PALEO_LAKES):
        if not path.exists():
            continue
        d = load_json(path)
        out += [{"id": r["id"], "title": r["title"], "meta": d["meta"], "layers": r["layers"]} for r in d["regions"]]
    return out


def load_lakes():
    """The lake labels of data/lakes.json."""
    return load_json(LAKES)["lakes"]


def lake_labels(ctx):
    """The lake labels for the map: the ancient name with the modern in parentheses where it
    differs, a lake with no certain ancient name having only the modern one, in parentheses
    too; the tooltip; and `size`, the longer side in degrees of latitude of the ring the
    label stands in, so that the page can leave out the name of a lake too small to see."""
    rings, out = [r["pts"] for r in ctx.geo["fine"]["lakes"]], []
    for l in load_lakes():
        ring = next(r for r in rings if in_rings((l["lon"], l["lat"]), [r]))
        xs, ys = [p[0] for p in ring], [p[1] for p in ring]
        size = max((max(xs) - min(xs)) * math.cos(math.radians(38)), max(ys) - min(ys))
        out.append({"t": f"({l['name']})" if l["first"] is None else l["name"] + (f" ({l['modern']})" if l.get("modern") else ""), "name": l["name"], "lon": l["lon"], "lat": l["lat"], "size": round(size, 3),
                    "note": l["note"] + (f" {l['first']}." if l["first"] and l["first"].split()[0] not in ("Barrington", "Pleiades") else "")})
    return sorted(out, key=lambda l: -l["size"])


def validate_lakes(lakes, geo):
    """Every label stands in a lake the map draws, and says where its name is from."""
    problems, seen = [], set()
    rings = geo["fine"]["lakes"] if geo.get("fine") else geo["lakes"]
    for l in lakes:
        for field in ("id", "name", "note"):
            if not l.get(field):
                problems.append(f"{l.get('id')}: no {field}")
        if l.get("id") in seen:
            problems.append(f"{l['id']}: twice")
        seen.add(l.get("id"))
        if "first" not in l:
            problems.append(f"{l['id']}: `first` missing (null where no ancient name is certain)")
        elif l["first"] is None and l.get("modern"):
            problems.append(f"{l['id']}: `modern` beside a `name` that is itself the modern one (`first` is null)")
        if not in_rings((l["lon"], l["lat"]), [r["pts"] for r in rings]):
            problems.append(f"{l['id']}: the label at {l['lat']}, {l['lon']} is in no lake the map draws")
    return problems


def load_areas():
    return load_json(AREAS)


def load_terrain():
    return load_json(TERRAIN)


def load_legs():
    return load_json(LEGS)


def load_route():
    return load_json(ROUTE)


def load_reconstructions():
    return load_json(RECONSTRUCTIONS)


def load_episodes():
    return load_json(EPISODES)


def load_release():
    return load_json(RELEASE)


def load_questions():
    return load_json(QUESTIONS)


def route_of(places):
    """Places on the march, in route order."""
    return sorted((p for p in places if p.get("route_sequence")), key=lambda p: p["route_sequence"])


# ---- stages as points and regions (Wave 9) -------------------------------------------
# A stage whose feature type is a people, region or district is a region: the march
# passed through it, and its coordinates are its label's position, never a point the
# path visits. A leg of the march runs between consecutive point stages, and the
# regions between them are constraints the path must enter (data/legs.json `through`).
# Nothing is stored: the kind is derived here and only here.

def stage_kind(p):
    """'region' for a people, region or district, 'point' for everything else."""
    return "region" if p.get("feature_type") in PEOPLE_TYPES else "point"


def point_stages(places):
    return [p for p in route_of(places) if stage_kind(p) == "point"]


def region_stages(places):
    return [p for p in route_of(places) if stage_kind(p) == "region"]


def legs_between(places):
    """The expected legs: (from point, to point, [regions between]) for each pair of
    consecutive point stages, in march order."""
    stages = route_of(places)
    out, pending, start = [], [], None
    for p in stages:
        if stage_kind(p) == "point":
            if start is not None:
                out.append((start, p, pending))
            start, pending = p, []
        else:
            pending.append(p)
    return out


def named(places):
    """The places Xenophon names: everything that is not a context object."""
    return [p for p in places if not p.get("context")]


def drawn_ids(ctx):
    """The named places inside the basemap box, which are the ones the map draws."""
    x0, y0, x1, y1 = ctx.geo["meta"]["bbox"]
    return {p["id"] for p in named(ctx.places["places"]) if x0 <= p["lon"] <= x1 and y0 <= p["lat"] <= y1}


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

def also_names(place):
    """The alternative names to show beside a place: those its `modern` line does not
    already give, so that Khabur is not both "also Khabur" and "modern Khabur"."""
    return [a for a in place.get("alt_names", [])
            if not re.search(r"(?<!\w)" + re.escape(a) + r"(?!\w)", place.get("modern") or "")]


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
        # the owner, 2026-12-31: the country is Turkey, and its towns keep their Turkish letters
        if re.search(r"T[uü]rkiye", json.dumps(p, ensure_ascii=False)):
            problems.append(f"{where}: write Turkey, not Turkiye (docs/DECISIONS.md, 'Ancient names, modern names')")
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


GEO_LAYERS = (("coasts", lambda c: c), ("rivers", lambda r: r["pts"]), ("lakes", lambda l: l["pts"]))
RIVER_IDENTIFICATION = {"secure", "conventional"}
NAMED_RIVER_WARN_KM = 5


def _validate_layers(geo, bbox, prefix=""):
    problems = []
    x0, y0, x1, y1 = bbox
    for key, pts_of in GEO_LAYERS:
        items = geo.get(key)
        if not isinstance(items, list) or not items:
            problems.append(f"{prefix}{key}: missing or empty")
            continue
        for i, item in enumerate(items):
            try:
                pts = pts_of(item)
            except (KeyError, TypeError):
                problems.append(f"{prefix}{key}[{i}]: malformed entry")
                continue
            if len(pts) < (3 if key == "lakes" else 2):
                problems.append(f"{prefix}{key}[{i}]: too few vertices ({len(pts)})")
            for lon, lat in pts:
                if not (x0 - 1e-9 <= lon <= x1 + 1e-9 and y0 - 1e-9 <= lat <= y1 + 1e-9):
                    problems.append(f"{prefix}{key}[{i}]: vertex outside bbox ({lon}, {lat})")
                    break
    return problems


def validate_geo(geo):
    """Return a list of problems with data/geo.json. Structure and range only: the
    geometry itself comes from Natural Earth and HydroRIVERS and is not second-guessed
    here. The fine layers (Wave 7) and the named rivers are checked the same way."""
    problems = []
    meta = geo.get("meta", {})
    bbox = meta.get("bbox")
    if not (isinstance(bbox, list) and len(bbox) == 4):
        problems.append("meta.bbox missing or malformed")
        bbox = [-180, -90, 180, 90]
    problems += _validate_layers(geo, bbox)
    if "fine" in geo:
        problems += _validate_layers(geo["fine"], bbox, "fine.")
    x0, y0, x1, y1 = bbox
    for i, r in enumerate(geo.get("named_rivers", [])):
        for field in ("id", "name", "reach", "identification", "distance_km", "note", "pts"):
            if field not in r:
                problems.append(f"named_rivers[{i}]: missing '{field}'")
        if r.get("identification") not in RIVER_IDENTIFICATION:
            problems.append(f"named_rivers[{i}] {r.get('id')}: bad identification '{r.get('identification')}'")
        pts = r.get("pts") or []
        if len(pts) < 2:
            problems.append(f"named_rivers[{i}] {r.get('id')}: too few vertices")
        for lon, lat in pts:
            if not (x0 - 1e-9 <= lon <= x1 + 1e-9 and y0 - 1e-9 <= lat <= y1 + 1e-9):
                problems.append(f"named_rivers[{i}] {r.get('id')}: vertex outside bbox ({lon}, {lat})")
                break
    return problems


def check_named_rivers(geo, places_doc):
    """Warnings, not failures: every named river must be a river place; a river place
    whose line (named or not) is more than NAMED_RIVER_WARN_KM away, or that has no
    line at all, is reported, since the point is never moved to meet the line."""
    warnings = []
    by_id = {p["id"]: p for p in places_doc["places"]}
    lines = {}
    for r in geo.get("named_rivers", []):
        p = by_id.get(r["id"])
        if p is None or "river" not in p.get("feature_type", ""):
            warnings.append(f"named river {r['id']} is not a river place")
            continue
        lines[r["id"]] = min(lines.get(r["id"], 1e9), r["distance_km"])
    not_drawn = {n["id"]: n for n in geo.get("meta", {}).get("named_rivers", {}).get("not_drawn", [])}
    for pid, d in sorted(lines.items()):
        if d > NAMED_RIVER_WARN_KM:
            warnings.append(f"{pid} stands {d} km from its river line (recorded, not corrected)")
    for p in named(places_doc["places"]):
        if "river" in p.get("feature_type", "") and p["id"] not in lines:
            why = not_drawn.get(p["id"], {}).get("why", "not in the river table")
            warnings.append(f"{p['id']} has no river line: {why}")
    return warnings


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


# ---- the reconstructed regions: substituting the basemap (Wave 4) ------------------
# data/paleo.json (the Gulf head) and data/paleo_aegean.json (Miletus, Ephesus) hold polylines in named layers, each layer with a replace_box.
# Inside that box the modern Natural Earth geometry of the layer is dropped and the
# reconstruction drawn instead; the dropped modern coast (and lake outlines) are kept
# aside so the map can draw them dotted. This happens here, once, so the interactive
# map and the SVG show the same picture.

PALEO_LAYERS = {"coast": "coasts", "rivers": "rivers", "lake": "lakes", "marsh": None, "courses": None, "added_lakes": None}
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


def in_rings(p, rings):
    """Whether a point is inside the rings, even-odd."""
    odd = False
    for r in rings:
        for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
            if (ay > p[1]) != (by > p[1]) and p[0] < ax + (p[1] - ay) * (bx - ax) / (by - ay):
                odd = not odd
    return odd


def _split_by_rings(pts, rings):
    """A polyline cut where it crosses the rings: [(inside, points), ...] in its order."""
    out = []
    for a, b in zip(pts, pts[1:]):
        ts = {0.0, 1.0}
        for r in rings:
            for c, d in zip(r, r[1:] + r[:1]):
                rx, ry, sx, sy = b[0] - a[0], b[1] - a[1], d[0] - c[0], d[1] - c[1]
                den = rx * sy - ry * sx
                if abs(den) < 1e-15:
                    continue
                t = ((c[0] - a[0]) * sy - (c[1] - a[1]) * sx) / den
                u = ((c[0] - a[0]) * ry - (c[1] - a[1]) * rx) / den
                if 0 < t < 1 and 0 <= u <= 1:
                    ts.add(t)
        ts = sorted(ts)
        at = lambda t: [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]
        for t0, t1 in zip(ts, ts[1:]):
            inside = in_rings(at((t0 + t1) / 2), rings)
            if out and out[-1][0] == inside:
                out[-1][1].append(at(t1))
            else:
                out.append((inside, [at(t0), at(t1)]))
    return out


def _end_rivers(rivers, rings, stems=False):
    """(rivers, what was cut off) where the ancient sea reached further than the modern: a
    stem, which runs downstream, ends where it first meets that water; of any other line the
    stretches in the water go, and those between two of them."""
    kept, cut = [], []
    for r in rivers:
        parts = _split_by_rings(r["pts"], rings)
        wet = [i for i, (inside, _) in enumerate(parts) if inside]
        if not wet:
            kept.append(r)
            continue
        if stems:
            keep, rest = parts[:wet[0]], parts[wet[0]:]
            cut.append(_round3([p for _, pts in rest for p in pts]))
        else:
            keep = [q for i, q in enumerate(parts) if not q[0] and (i < wet[0] or i > wet[-1])]
        kept += [dict(r, pts=_round3(pts)) for _, pts in keep if len(_round3(pts)) > 1]
    return kept, cut


def _at(pts, p):
    """(segment, point) of the nearest point to p on a polyline."""
    best = min(range(len(pts) - 1), key=lambda i: _nearest_on(p, [pts[i:i + 2]])[0])
    return best, _nearest_on(p, [pts[best:best + 2]])[1]


def _splice(stem, course):
    """(the stem with the stretch between its points nearest the course's two ends replaced
    by the course, the stretch replaced). Both run downstream."""
    i, a = _at(stem, course[0])
    j, b = _at(stem, course[-1])
    if (j, _dist(stem[j], b)) <= (i, _dist(stem[i], a)):
        raise ValueError("the course does not run downstream along the river")
    return _round3(stem[:i + 1] + [a] + course + [b] + stem[j + 1:]), _round3([a] + stem[i + 1:j + 1] + [b])


MODERN_COURSE_KM = 2     # a modern river this near a reconstructed one is not drawn beside it
MODERN_COURSE_MIN_KM = 10   # nor is a stretch shorter than this


def _away_from(lines, others):
    """The stretches of the lines further than MODERN_COURSE_KM from every other line, each with
    the vertex before and after it."""
    out = []
    for pts in lines:
        far = [_nearest_on(p, others)[0] > MODERN_COURSE_KM for p in pts] if others else [True] * len(pts)
        i = 0
        while i < len(pts):
            if not far[i]:
                i += 1
                continue
            j = i
            while j + 1 < len(pts) and far[j + 1]:
                j += 1
            run = pts[max(0, i - 1):j + 2]
            if sum(haversine_km(a[0], a[1], b[0], b[1]) for a, b in zip(run, run[1:])) >= MODERN_COURSE_MIN_KM:
                out.append(run)
            i = j + 1
    return out


def _box_intersection(a, b):
    return [max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])]


def _substitute_layers(src, paleo, bbox, tol, with_lines=True):
    """The substitution on one set of layers (the coarse basemap, or its fine level):
    returns (layers, dropped, summary, problems). with_lines=False only drops and cuts,
    for layers that get no reconstruction drawn into them."""
    problems = []
    out = {"coasts": list(src.get("coasts", [])), "rivers": list(src.get("rivers", [])), "lakes": list(src.get("lakes", []))}
    dropped_all = {"coasts": [], "lakes": []}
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
                    kept.append(piece if key == "coasts" else dict(item, pts=piece))
                    for end in (piece[0], piece[-1]):
                        if _on_edge(end, box):
                            cuts.append(end)
        joins = 0
        drawn = []
        for line in (spec["lines"] if with_lines else []):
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
            dropped_all[key].extend(dropped)
        summary[layer] = {"replace_box": spec["replace_box"], "lines": len(drawn),
                          "vertices": sum(len(d if key == "coasts" else d["pts"]) for d in drawn),
                          "modern_dropped": len(dropped), "joins": joins}
    return out, dropped_all, summary, problems


def substitute_paleo(geo, paleo):
    """Return (geo with the reconstruction drawn in, problems). geo is not modified.

    Per layer: modern pieces inside the replace_box are dropped and the reconstructed
    lines drawn instead. A reconstructed line whose end lies on the replace_box edge
    (but not on the map's own edge, where every line simply stops) is joined to the
    nearest cut end of a dropped modern line on that edge, within
    meta.join_tolerance_deg; a coast that cannot be joined is a problem. The dropped
    modern coast pieces and lake rings go into geo["dropped"] to be drawn dotted.
    The fine level (Wave 7) gets exactly the same treatment, with its own dropped
    pieces under geo["fine"]["dropped"]; the named rivers are cut at the box and get
    nothing drawn into them, since the reconstruction is already in the river layers.
    A coast layer may carry `water`, the ancient sea inside its box: the rivers end where
    they reach it. What the named rivers lose either way is their modern course, kept in
    geo["dropped"]["rivers"] to be drawn dotted like the modern shore, except where it runs
    beside the reconstructed one. The regions are substituted one after another, each
    adding to `dropped` and to meta.paleo.regions. A `courses` layer has no box: each of its
    lines is spliced into the stem of the river it names, in place of the modern stretch,
    and the river lines it `absorbs` go. An `added_lakes` layer has none either: its rings
    are drawn as lakes, and the modern lakes a ring `replaces` by name are dropped. `replaced` keeps those stretches by river until
    drop_doubled_rivers has used them."""
    bbox = geo["meta"]["bbox"]
    tol = paleo["meta"].get("join_tolerance_deg", 0.03)
    layers, dropped, summary, problems = _substitute_layers(geo, paleo, bbox, tol)
    before = geo.get("dropped", {})
    out = {"meta": dict(geo["meta"]), **layers,
           "dropped": {**{k: before.get(k, []) + v for k, v in dropped.items()}, "rivers": list(before.get("rivers", []))}}
    water = paleo["layers"].get("coast", {}).get("water")
    if geo.get("named_rivers") is not None:
        cut, _, _, more = _substitute_layers({"rivers": geo["named_rivers"]}, paleo, bbox, tol, with_lines=False)
        out["named_rivers"] = cut["rivers"]
        problems += more
        gone = []
        if paleo["layers"].get("rivers"):
            rbox = _box_intersection(paleo["layers"]["rivers"]["replace_box"], bbox)
            gone = [q for r in geo["named_rivers"] for q in split_by_box(r["pts"], rbox)[0]]
        if water:
            out["named_rivers"], more_gone = _end_rivers(out["named_rivers"], water, stems=True)
            gone += more_gone
        out["dropped"]["rivers"] += _away_from(gone, [l["pts"] for l in paleo["layers"].get("rivers", {}).get("lines", [])])
    if water:
        out["rivers"] = _end_rivers(out["rivers"], water)[0]
    if geo.get("fine"):
        fl, fd, fs, more = _substitute_layers(geo["fine"], paleo, bbox, tol)
        if water:
            fl["rivers"] = _end_rivers(fl["rivers"], water)[0]
        fb = geo["fine"].get("dropped", {})
        out["fine"] = {"meta": geo["fine"].get("meta", {}), **fl, "dropped": {k: fb.get(k, []) + v for k, v in fd.items()}}
        summary = {k: dict(v, fine=fs.get(k)) for k, v in summary.items()}
        problems += more
    replaced = {k: list(v) for k, v in geo.get("replaced", {}).items()}
    for line in paleo["layers"].get("courses", {}).get("lines", []):
        stem = max((r for r in out["named_rivers"] if r["id"] == line["river"]), key=lambda r: len(r["pts"]), default=None)
        if stem is None:
            problems.append(f"courses: '{line['name']}' replaces a stretch of {line['river']}, which has no line")
            continue
        try:
            pts, old = _splice(stem["pts"], line["pts"])
        except ValueError as e:
            problems.append(f"courses: '{line['name']}': {e}")
            continue
        out["named_rivers"] = [dict(r, pts=pts) if r is stem else r for r in out["named_rivers"]]
        replaced.setdefault(line["river"], []).append(old)
        absorbed = [r["pts"] for r in out["fine"]["rivers"] if r.get("name") in line.get("absorbs", [])]
        out["dropped"]["rivers"] += _away_from([old] + absorbed, [pts])
        for level in (out, out["fine"]):
            level["rivers"] = [r for r in level["rivers"] if r.get("name") not in line.get("absorbs", [])]
        summary["courses"] = {"lines": len(paleo["layers"]["courses"]["lines"]), "vertices": len(line["pts"]),
                              "replaced_km": round(sum(haversine_km(a[0], a[1], b[0], b[1]) for a, b in zip(old, old[1:])))}
    out["replaced"] = replaced
    added = paleo["layers"].get("added_lakes", {}).get("lines", [])
    if added:
        gone = {n for l in added for n in l.get("replaces", [])}
        for level in (out, out.get("fine")):
            if level is None:
                continue
            level["dropped"]["lakes"] = level["dropped"]["lakes"] + [l["pts"] + [l["pts"][0]] for l in level["lakes"] if l.get("name") in gone]
            level["lakes"] = [l for l in level["lakes"] if l.get("name") not in gone] + [{"name": l["name"], "pts": l["pts"][:-1]} for l in added]
        summary["added_lakes"] = {"lines": len(added), "vertices": sum(len(l["pts"]) for l in added)}
    regions = list(geo["meta"].get("paleo", {}).get("regions", []))
    regions.append({"id": paleo.get("id", "gulf"), "source": paleo["meta"]["source"], "licence": paleo["meta"]["licence"],
                    "legend": paleo["meta"]["legend"], "layers": summary})
    legends = list(dict.fromkeys(r["legend"] for r in regions))
    out["meta"]["paleo"] = {"regions": regions,
                            "legend": "Coasts, rivers and lakes c. 400 BC, reconstructed: " + "; ".join(legends) + ". Dotted: the modern ones"}
    return out, problems


def substitute_all(geo, paleos):
    """(geo with every reconstructed region drawn in, problems)."""
    problems = []
    for p in paleos:
        geo, more = substitute_paleo(geo, p)
        problems += [f"{p['id']}: {m}" for m in more]
    return geo, problems


# Natural Earth's names (as the file spells them) for the rivers Xenophon names. Both
# sources draw them, a few kilometres apart; the HydroRIVERS stem in named_rivers is the
# one kept.
DOUBLED_RIVERS = {
    "maeander_river": ("Byk Menderes",), "pyramus_river": ("Ceyhan",), "halys_river": ("Kiz?lirmak",),
    "euphrates": ("Euphrates", "Al Furat", "Firat", "Murat"), "tigris": ("Tigris", "Dicle"),
    "phasis_river_armenia": ("Aras",), "iris_river": ("Kelkit",),
}
# the reconstruction's lines that carry a named river on to the Gulf (data/paleo.json)
RECONSTRUCTED_RIVERS = {"Euphrates": "euphrates", "Tigris": "tigris", "Tigris, below Qurnah": "tigris"}
DOUBLED_KM = 8        # a coarse line this near its named stem is the same river
DOUBLED_KEEP_KM = 25  # a shorter stray of the coarse line beyond that is still the same river


def _nearest_on(p, lines):
    """(kilometres, point) of the nearest point to p on the given polylines."""
    kx, ky = 111.32 * math.cos(math.radians(p[1])), 110.95
    best = (1e9, None)
    for pts in lines:
        for a, b in zip(pts, pts[1:]):
            ax, ay, bx, by = (a[0] - p[0]) * kx, (a[1] - p[1]) * ky, (b[0] - p[0]) * kx, (b[1] - p[1]) * ky
            dx, dy = bx - ax, by - ay
            sq = dx * dx + dy * dy
            t = 0 if sq == 0 else max(0, min(1, -(ax * dx + ay * dy) / sq))
            d = math.hypot(ax + t * dx, ay + t * dy)
            if d < best[0]:
                best = (d, [round(a[0] + t * (b[0] - a[0]), 3), round(a[1] + t * (b[1] - a[1]), 3)])
    return best


def drop_doubled_rivers(geo):
    """The coarse rivers without the stretches a named river already draws. What is left
    of a coarse line (a headwater, another branch) is joined to the named stem where it
    was cut. What belongs to a named river without being its stem (that remainder, and
    the reconstructed course to the Gulf at both levels) carries its id as "of", so that
    the interactive map can light the whole river."""
    stems = collections.defaultdict(list)
    for r in geo.get("named_rivers", []):
        stems[r["id"]].append(r["pts"])
    for pid, old in geo.get("replaced", {}).items():     # Natural Earth's line of the modern bed goes too
        stems[pid] += old
    last = lambda rs: [dict(r, of=RECONSTRUCTED_RIVERS[r["name"]]) if r.get("name") in RECONSTRUCTED_RIVERS else r for r in rs]
    of = {name: pid for pid, names in DOUBLED_RIVERS.items() for name in names}
    rivers = []
    for r in geo["rivers"]:
        lines = stems.get(of.get(r.get("name")))
        if not lines:
            rivers.append(r)
            continue
        dense = []          # (point, is a vertex of the line), a step of about 2 km
        for a, b in zip(r["pts"], r["pts"][1:]):
            n = max(1, int(haversine_km(a[0], a[1], b[0], b[1]) / 2))
            dense += [([a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n], i == 0) for i in range(n)]
        dense.append((r["pts"][-1], True))
        near = [_nearest_on(p, lines) for p, _ in dense]
        i = 0
        while i < len(dense):
            if near[i][0] <= DOUBLED_KM:
                i += 1
                continue
            j = i
            while j + 1 < len(dense) and near[j + 1][0] > DOUBLED_KM:
                j += 1
            run = [p for p, _ in dense[i:j + 1]]
            if sum(haversine_km(a[0], a[1], b[0], b[1]) for a, b in zip(run, run[1:])) >= DOUBLED_KEEP_KM:
                pts = [p for p, vertex in dense[i:j + 1] if vertex]
                if i > 0:
                    pts.insert(0, near[i - 1][1])
                if j + 1 < len(dense):
                    pts.append(near[j + 1][1])
                if len(pts) > 1:
                    pid = of[r["name"]]
                    rivers.append(dict(r, pts=pts) if r["name"] == "Kelkit" else dict(r, pts=pts, of=pid))
            i = j + 1
    out = {k: v for k, v in dict(geo, rivers=last(rivers)).items() if k != "replaced"}
    if geo.get("fine"):
        out["fine"] = dict(geo["fine"], rivers=last(geo["fine"]["rivers"]))
    return out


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
        box = spec.get("replace_box") if layer not in ("courses", "added_lakes") else [bx0, by0, bx1, by1]
        if not (isinstance(box, list) and len(box) == 4 and box[0] < box[2] and box[1] < box[3]):
            problems.append(f"{layer}: replace_box missing or malformed")
            continue
        for i, line in enumerate(spec.get("lines", [])):
            where = f"{layer}[{i}] {line.get('name', '')}".strip()
            pts = line.get("pts")
            if not isinstance(pts, list) or len(pts) < 2:
                problems.append(f"{where}: fewer than two vertices")
                continue
            if layer == "courses" and not line.get("river"):
                problems.append(f"{where}: names no river")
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


# ---- the relief and the water mask (Wave 7) ------------------------------------------
# data/terrain.json describes the greyscale relief image beside it, which the pages
# inline as a data URI and blend onto the land colour, and the water mask the image was
# cut with: a 1-bit PNG written by scripts/fetch_terrain.py with no row filtering, so
# that it can be read here with zlib alone.

import base64
import zlib

WATER_TYPES = ("sea", "harbour", "coast", "strait")


def read_mask_png(path):
    """A 1-bit greyscale PNG with filter type 0 on every row -> (width, height, rows),
    rows being a list of bytes objects, bits packed MSB first, 1 = land. Refuses
    anything else, since this is not a general PNG reader."""
    data = pathlib.Path(path).read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: not a PNG")
    pos, idat, width = 8, [], None
    while pos < len(data):
        n = int.from_bytes(data[pos:pos + 4], "big")
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            width, height, depth, ctype = int.from_bytes(body[:4], "big"), int.from_bytes(body[4:8], "big"), body[8], body[9]
            if depth != 1 or ctype != 0 or body[12] != 0:
                raise ValueError(f"{path}: expected a 1-bit greyscale PNG without interlacing")
        elif kind == b"IDAT":
            idat.append(body)
        pos += 12 + n
    if width is None:
        raise ValueError(f"{path}: no IHDR")
    raw = zlib.decompress(b"".join(idat))
    stride = (width + 7) // 8 + 1
    if len(raw) != stride * height:
        raise ValueError(f"{path}: {len(raw)} bytes of image data, expected {stride * height}")
    rows = []
    for y in range(height):
        row = raw[y * stride:(y + 1) * stride]
        if row[0] != 0:
            raise ValueError(f"{path}: row {y} uses PNG filter {row[0]}; the mask must be written unfiltered")
        rows.append(row[1:])
    return width, height, rows


def mask_cell(mask, bbox, lon, lat):
    """(col, row) of the mask cell holding a point, or None outside the bbox."""
    width, height, _ = mask
    x0, y0, x1, y1 = bbox
    if not (x0 <= lon <= x1 and y0 <= lat <= y1):
        return None
    col = min(int((lon - x0) / (x1 - x0) * width), width - 1)
    row = min(int((y1 - lat) / (y1 - y0) * height), height - 1)
    return col, row


def mask_land(mask, col, row):
    _, _, rows = mask
    return (rows[row][col >> 3] >> (7 - (col & 7))) & 1 == 1


SEA_JOIN_DEG = 0.1      # the widest gap closed between two coast ends inside the box
SEA_AGREEMENT = 0.99    # the share of sampled cells on which the fill and the mask agree


def sea_rings(layer, bbox, mask):
    """(rings, agreement): the coasts of one level of the basemap closed into rings whose
    even-odd fill is the sea. The coasts are lines, cut where the box cuts them. Pieces
    that meet inside the box are joined end to end (the reconstructed Gulf head meets the
    modern coast so, within SEA_JOIN_DEG); a line that ends on the box's edge is closed
    along the edge, always clockwise. Crossing any coast then changes the parity and
    nothing else does, so the fill is the sea or its complement, and the water mask says
    which: if the complement, the box itself is added as one more ring. agreement is the
    share of sampled cells, lakes left out, where fill and mask agree."""
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0

    def edge(p):
        """The distance clockwise round the box from its top left corner, or None inside it."""
        x, y = p
        if abs(y - y1) < 1e-6: return x - x0
        if abs(x - x1) < 1e-6: return w + (y1 - y)
        if abs(y - y0) < 1e-6: return w + h + (x1 - x)
        if abs(x - x0) < 1e-6: return 2 * w + h + (y - y0)
        return None

    rings = [list(c) for c in layer["coasts"] if c[0] == c[-1]]
    open_ = [list(c) for c in layer["coasts"] if c[0] != c[-1]]
    while True:
        ends = [(i, e, c[e]) for i, c in enumerate(open_) for e in (0, -1) if edge(c[e]) is None]
        if not ends:
            break
        pairs = [(math.dist(p, q), i, e, j, f) for n, (i, e, p) in enumerate(ends) for j, f, q in ends[n + 1:]]
        if not pairs or min(pairs)[0] > SEA_JOIN_DEG:
            raise ValueError(f"a coast ends inside the map box at {ends[0][2]} and meets no other")
        _, i, e, j, f = min(pairs)
        if i == j:
            rings.append(open_.pop(i))
            continue
        a = open_[i] if e == -1 else open_[i][::-1]
        b = open_[j] if f == 0 else open_[j][::-1]
        open_ = [c for n, c in enumerate(open_) if n not in (i, j)] + [a + b]
    corners = [(w, [x1, y1]), (w + h, [x1, y0]), (2 * w + h, [x0, y0]), (2 * (w + h), [x0, y1])]
    round_ = 2 * (w + h)
    for c in open_:
        s, t = edge(c[-1]), edge(c[0])
        if t < s:
            t += round_
        rings.append(c + [p for turn in (0, round_) for d, p in corners if s < d + turn < t])

    def inside_row(shapes, y):
        """The sorted crossings of the shapes' edges with a parallel, for the parity."""
        xs = []
        for r in shapes:
            for (ax, ay), (bx, by) in zip(r, r[1:] + r[:1]):
                if (ay > y) != (by > y):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
        return sorted(xs)

    lakes = [l["pts"] for l in layer["lakes"]]
    same = total = 0
    for n in range(80):
        lat = y0 + (n + 0.5) * h / 80
        sea_x, lake_x = inside_row(rings, lat), inside_row(lakes, lat)
        for m in range(140):
            lon = x0 + (m + 0.5) * w / 140
            if bisect.bisect(lake_x, lon) % 2:
                continue
            total += 1
            same += (bisect.bisect(sea_x, lon) % 2 == 1) != mask_land(mask, *mask_cell(mask, bbox, lon, lat))
    if same * 2 < total:
        rings.append([[x0, y1], [x1, y1], [x1, y0], [x0, y0]])
        same = total - same
    return rings, same / total


def geo_with_sea(ctx):
    """The basemap as the interactive map inlines it: ctx.geo with the sea's rings at
    both levels."""
    geo = dict(ctx.geo)
    if ctx.mask:
        geo["sea"] = sea_rings(geo, geo["meta"]["bbox"], ctx.mask)[0]
        if geo.get("fine"):
            geo["fine"] = dict(geo["fine"], sea=sea_rings(geo["fine"], geo["meta"]["bbox"], ctx.mask)[0])
    return geo


def validate_sea(ctx):
    """The sea both maps fill must be the sea of the water mask."""
    problems = []
    for name, layer in (("coarse", ctx.geo), ("fine", ctx.geo.get("fine"))):
        if not layer or not ctx.mask:
            continue
        try:
            share = sea_rings(layer, ctx.geo["meta"]["bbox"], ctx.mask)[1]
        except ValueError as e:
            problems.append(f"the sea, {name} level: {e}")
            continue
        if share < SEA_AGREEMENT:
            problems.append(f"the sea, {name} level: the fill agrees with the water mask on {share:.1%} of the cells sampled, under {SEA_AGREEMENT:.0%}")
    return problems


def image_size(data):
    """(width, height) from the header of a PNG, JPEG or WebP, standard library only."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:2] == b"\xff\xd8":
        pos = 2
        while pos < len(data):
            if data[pos] != 0xFF:
                raise ValueError("malformed JPEG")
            marker = data[pos + 1]
            if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                pos += 2
                continue
            n = int.from_bytes(data[pos + 2:pos + 4], "big")
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                return int.from_bytes(data[pos + 7:pos + 9], "big"), int.from_bytes(data[pos + 5:pos + 7], "big")
            pos += 2 + n
        raise ValueError("JPEG without a frame header")
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if kind == b"VP8L":
            b = data[21:25]
            return 1 + (b[0] | ((b[1] & 0x3F) << 8)), 1 + ((b[1] >> 6) | (b[2] << 2) | ((b[3] & 0x0F) << 10))
        if kind == b"VP8 ":
            return int.from_bytes(data[26:28], "little") & 0x3FFF, int.from_bytes(data[28:30], "little") & 0x3FFF
    raise ValueError("not a PNG, JPEG or WebP")


def data_uri(path):
    data = pathlib.Path(path).read_bytes()
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}[pathlib.Path(path).suffix[1:].lower()]
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


MASK_TOLERANCE_CELLS = 3     # the Natural Earth coast is 1:10m, good to about a kilometre


def validate_terrain(terrain, geo, places_doc, mask):
    """terrain.json's bbox equals geo.json's; each image's dimensions and size match
    what the file says; the mask's too; every named place whose feature type is not a
    sea, harbour, coast or strait lies on a land cell of the mask. Returns (problems,
    warnings): a place within one cell of land passes; one further off is a warning,
    listed for a human since the point is never moved, and a problem only when it is a
    high-confidence point more than MASK_TOLERANCE_CELLS from any land."""
    problems, warnings = [], []
    meta = terrain.get("meta", {})
    if meta.get("bbox") != geo["meta"]["bbox"]:
        problems.append(f"bbox {meta.get('bbox')} differs from geo.json's {geo['meta']['bbox']}")
    for key in ("html", "svg"):
        img = terrain.get("images", {}).get(key)
        if not img:
            problems.append(f"images.{key} missing")
            continue
        path = DATA_DIR / img["file"]
        if not path.exists():
            problems.append(f"images.{key}: {img['file']} missing")
            continue
        data = path.read_bytes()
        w, h = image_size(data)
        if (w, h) != (img.get("width"), img.get("height")):
            problems.append(f"images.{key}: {img['file']} is {w}x{h}, terrain.json says {img.get('width')}x{img.get('height')}")
        if len(data) != img.get("bytes"):
            problems.append(f"images.{key}: {img['file']} is {len(data)} bytes, terrain.json says {img.get('bytes')}")
    m = terrain.get("mask", {})
    if mask is None:
        problems.append("mask missing")
        return problems, warnings
    width, height, _ = mask
    if (width, height) != (m.get("width"), m.get("height")):
        problems.append(f"mask is {width}x{height}, terrain.json says {m.get('width')}x{m.get('height')}")
    bbox = geo["meta"]["bbox"]
    cell_km = (bbox[3] - bbox[1]) / height * 111.0
    for p in named(places_doc["places"]):
        if any(t in p["feature_type"] for t in WATER_TYPES):
            continue
        cell = mask_cell(mask, bbox, p["lon"], p["lat"])
        if cell is None:
            continue
        col, row = cell
        def land_within(n):
            return any(mask_land(mask, c, r) for c in range(max(col - n, 0), min(col + n + 1, width))
                       for r in range(max(row - n, 0), min(row + n + 1, height)))
        if land_within(1):
            continue
        far = not land_within(MASK_TOLERANCE_CELLS)
        msg = (f"{p['id']} ({p['feature_type']}, {p['coord_confidence']}) lies on a water cell of the mask, "
               f"{'more' if far else 'less'} than {MASK_TOLERANCE_CELLS * cell_km:.1f} km from land (recorded, not moved)")
        if far and p["coord_confidence"] == "high":
            problems.append(msg)
        else:
            warnings.append(msg)
    return problems, warnings


# ---- the legs and the inferred line of march (Wave 8) ----------------------------------

LEG_MODES = {"march", "sail"}
ROUTE_CONFIDENCE = {"attested", "inferred", "uncertain"}
CONSTRAINT_KINDS = {"bank", "corridor", "via", "avoid", "inland"}
RE_BRANCH_CASE = re.compile(r"^D[1-9][0-9]*$")
EXTENT_KINDS = {"polygon", "argued", "unknown"}
EXTENT_SHAPES = {"disc", "corridor", "polygon"}
SAIL_WHY = {"cited", "must have been"}
COORD_METHODS = {"author", "gazetteer", "georeferenced"}
ROUTE_END_KM = 1.0
MARKER_SLACK_KM = 3.0   # a region marker may lie this far outside its corridor extent (the build's loose check)


def haversine_km(lon1, lat1, lon2, lat2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))


def _extent_problems(where, t, areas, text_index):
    """Problems with one `through` entry's extent (data/legs.json, Wave 9)."""
    problems = []
    ext = t.get("extent")
    if not isinstance(ext, dict) or ext.get("kind") not in EXTENT_KINDS:
        return [f"{where}: through {t.get('id')} needs an extent of kind polygon, argued or unknown"]
    if ext["kind"] == "polygon":
        if not (areas and t["id"] in areas.get("areas", {})):
            problems.append(f"{where}: through {t['id']} says polygon but data/areas.json has none")
    elif ext["kind"] == "argued":
        shape = ext.get("shape")
        if shape not in EXTENT_SHAPES:
            problems.append(f"{where}: through {t['id']} argued extent has shape '{shape}'")
        elif shape == "disc":
            if not (isinstance(ext.get("radius_km"), (int, float)) and ext["radius_km"] > 0):
                problems.append(f"{where}: through {t['id']} disc needs radius_km")
        elif shape == "corridor":
            if not (ext.get("river") or ext.get("coast")):
                problems.append(f"{where}: through {t['id']} corridor needs a river or coast: true")
            if not (isinstance(ext.get("max_km"), (int, float)) and ext["max_km"] > 0):
                problems.append(f"{where}: through {t['id']} corridor needs max_km")
            b = ext.get("between")
            if not (isinstance(b, list) and len(b) == 2):
                problems.append(f"{where}: through {t['id']} corridor needs between [id, id]")
        elif shape == "polygon":
            ring = ext.get("ring")
            if not (isinstance(ring, list) and len(ring) >= 4 and ring[0] == ring[-1]):
                problems.append(f"{where}: through {t['id']} polygon extent needs a closed ring of at least four vertices")
        if not ext.get("sources"):
            problems.append(f"{where}: through {t['id']} argued extent cites no sources")
        if ext.get("confidence") != "argued":
            problems.append(f"{where}: through {t['id']} argued extent must say confidence: argued")
        for r in ext.get("refs", []):
            if not parse_citation(r):
                problems.append(f"{where}: through {t['id']} extent: malformed citation '{r}'")
            elif text_index is not None and text_index.resolve(r) is None:
                problems.append(f"{where}: through {t['id']} extent: citation {r} does not resolve")
    else:
        if not ext.get("note"):
            problems.append(f"{where}: through {t['id']} is unknown and says not why")
    return problems


def validate_legs(legs, places_doc, text_index=None, areas=None):
    """Exactly one leg per consecutive pair of point stages, in order; `through` equal
    to the region stages between them; every region with an extent or unknown with a
    note; modes march or sail, a sail leg cited or 'must have been'; constraint kinds
    from the vocabulary; every citation resolves; figures with sane spans. Returns
    (problems, warnings): a warning where a region with an areas.json polygon uses an
    argued extent and does not say why."""
    problems, warnings = [], []
    places = places_doc["places"]
    stages = route_of(places)
    if stages and stage_kind(stages[0]) != "point":
        problems.append(f"the first stage ({stages[0]['id']}) is a region; the first and last stages must be points")
    if stages and stage_kind(stages[-1]) != "point":
        problems.append(f"the last stage ({stages[-1]['id']}) is a region; the first and last stages must be points")
    entries = legs.get("legs")
    if not isinstance(entries, list):
        return ["legs missing or not a list"], warnings
    expected = legs_between(places)
    got = [(l.get("from"), l.get("to")) for l in entries]
    if got != [(a["id"], b["id"]) for a, b, _ in expected]:
        problems.append(f"legs are not one per consecutive pair of point stages in order ({len(got)} legs, {len(expected)} pairs)")
        return problems, warnings
    area_ids = set(areas.get("areas", {})) if areas else set()
    for i, (l, (a, b, regions)) in enumerate(zip(entries, expected)):
        where = f"leg {l.get('n')} {l.get('from')} -> {l.get('to')}"
        if l.get("n") != i + 1:
            problems.append(f"{where}: n must be {i + 1}")
        if l.get("from_seq") != a["route_sequence"] or l.get("to_seq") != b["route_sequence"]:
            problems.append(f"{where}: from_seq/to_seq must be {a['route_sequence']}/{b['route_sequence']}")
        through = l.get("through", [])
        if [t.get("id") for t in through] != [r["id"] for r in regions]:
            problems.append(f"{where}: through must be {[r['id'] for r in regions]}, in order")
        else:
            for t in through:
                problems += _extent_problems(where, t, areas, text_index)
                ext = t.get("extent") or {}
                if t["id"] in area_ids and ext.get("kind") != "polygon" and not ext.get("why_not_polygon"):
                    warnings.append(f"{where}: {t['id']} has a polygon in data/areas.json but the extent used is {ext.get('kind')} and the note does not say why")
                if t.get("excursion") and not t.get("note"):
                    problems.append(f"{where}: through {t['id']} is an excursion without a note")
        if l.get("mode") not in LEG_MODES:
            problems.append(f"{where}: bad mode '{l.get('mode')}'")
        if l.get("mode") == "sail":
            sail = l.get("sail")
            if not isinstance(sail, dict) or sail.get("why") not in SAIL_WHY:
                problems.append(f"{where}: a sail leg needs sail.why of 'cited' or 'must have been'")
            elif sail["why"] == "cited" and not sail.get("ref"):
                problems.append(f"{where}: a cited sail leg needs sail.ref")
        if "also_by_sea" in l:
            problems.append(f"{where}: also_by_sea is retired (Wave 10, Phase 5): a body that went by sea is a branch")
        if l.get("voyage") is not None:
            problems += _voyage_problems(where, l, text_index)
        for key in ("stathmoi", "parasangs"):
            if l.get(key) is not None and not (isinstance(l[key], int) and l[key] > 0):
                problems.append(f"{where}: {key} must be a positive integer or null")
        cites = list(l.get("refs", [])) + [f.get("ref") for f in l.get("figures", [])] + [c.get("ref") for c in l.get("clues", [])]
        if l.get("halt_ref"):
            cites.append(l["halt_ref"])
        if isinstance(l.get("sail"), dict) and l["sail"].get("ref"):
            cites.append(l["sail"]["ref"])
        for r in cites:
            if not parse_citation(r):
                problems.append(f"{where}: malformed citation '{r}'")
            elif text_index is not None and text_index.resolve(r) is None:
                problems.append(f"{where}: citation {r} does not resolve")
        for f in l.get("figures", []):
            sp = f.get("span")
            if not (isinstance(sp, list) and len(sp) == 2 and 1 <= sp[0] < sp[1] <= b["route_sequence"] and sp[1] > a["route_sequence"]):
                problems.append(f"{where}: figure span {sp} must end at or before this leg's to stage and after its from stage")
        for c in l.get("clues", []):
            if not c.get("text"):
                problems.append(f"{where}: a clue without text")
        problems += _constraint_problems(where, l, places)
        if l.get("attested") is not None and not (isinstance(l["attested"], int) and 0 <= l["attested"] < len(l.get("clues", []))):
            problems.append(f"{where}: attested does not name one of the leg's clues")
    problems += _branch_problems(legs, places, text_index, areas)
    return problems, warnings


def _constraint_problems(where, l, places):
    problems = []
    ids = {p["id"] for p in places}
    for c in l.get("constraints", []):
        if c.get("kind") not in CONSTRAINT_KINDS:
            problems.append(f"{where}: bad constraint kind '{c.get('kind')}'")
        if not isinstance(c.get("clue"), int) or not 0 <= c["clue"] < len(l.get("clues", [])):
            problems.append(f"{where}: constraint does not cite one of its clues")
        if c.get("kind") == "avoid" and not (c.get("polygon") or c.get("area") or (c.get("around") in ids and isinstance(c.get("radius_km"), (int, float)))):
            problems.append(f"{where}: avoid needs a polygon, an area, or a place to go around with radius_km")
        if c.get("kind") == "inland" and not (isinstance(c.get("min_km"), (int, float)) and isinstance(c.get("ends_km"), (int, float))):
            problems.append(f"{where}: inland needs min_km and ends_km")
    return problems


def _voyage_problems(where, l, text_index):
    """A march leg whose body went first by ship: the landing cited, argued with its
    source and a coordinate by an allowed method."""
    v = l["voyage"]
    problems = []
    if l.get("mode") != "march":
        problems.append(f"{where}: a voyage belongs to a march leg")
    if v.get("why") not in SAIL_WHY or not v.get("ref"):
        problems.append(f"{where}: the voyage needs why and ref")
    elif text_index is not None and text_index.resolve(v["ref"]) is None:
        problems.append(f"{where}: the voyage's citation {v['ref']} does not resolve")
    for k in ("lat", "lon"):
        if not isinstance(v.get(k), (int, float)):
            problems.append(f"{where}: the landing needs {k}")
    cm = v.get("coord_method")
    if not (isinstance(cm, dict) and cm.get("method") in COORD_METHODS and cm.get("detail")):
        problems.append(f"{where}: the landing needs coord_method with method and detail")
    for k in ("source", "page", "identification", "note"):
        if not v.get(k):
            problems.append(f"{where}: the landing needs {k}")
    return problems


def is_sortie(br):
    """A branch that leaves the line at a stage and comes back to it, by the places of `via`."""
    return bool(br.get("via"))


def sortie_places(ctx):
    """{place id: its sortie} for the places a sortie reached: no stages, but shown with the
    march once the stage it set out from is reached, in the sortie's order."""
    return {v: br for br in (ctx.legs or {}).get("branches", []) if is_sortie(br) for v in br["via"]}


def _branch_problems(legs, places, text_index, areas):
    """Every branch: a unique id, a case number, its unit and leader, march or sail (sail
    cited), its ends point stages in march order with the legs between them listed, its
    regions among those between its ends, its clues, constraints and citations sound."""
    problems = []
    branches = legs.get("branches", [])
    if not isinstance(branches, list):
        return ["branches must be a list"]
    stages = {p["id"]: p for p in route_of(places)}
    ids = set()
    for br in branches:
        where = f"branch {br.get('id')}"
        if not RE_EPISODE_ID.match(str(br.get("id", ""))) or br["id"] in ids:
            problems.append(f"{where}: id missing, malformed or repeated")
        ids.add(br.get("id"))
        if not RE_BRANCH_CASE.match(str(br.get("case", ""))):
            problems.append(f"{where}: case must be a divided-march case number, D1 and on")
        for k in ("name", "unit", "who", "size"):
            if not br.get(k):
                problems.append(f"{where}: missing {k}")
        a, b = stages.get(br.get("from")), stages.get(br.get("to"))
        if not a or not b or stage_kind(a) != "point" or stage_kind(b) != "point":
            problems.append(f"{where}: from and to must be point stages")
            continue
        if is_sortie(br):
            by_id = {p["id"]: p for p in places}
            if a is not b or br.get("from_seq") != a["route_sequence"] or br.get("to_seq") != a["route_sequence"]:
                problems.append(f"{where}: a sortie leaves and returns to one stage")
            if br.get("mode") != "march" or br.get("through") or not br.get("summary"):
                problems.append(f"{where}: a sortie is a march with a summary and no regions")
            for v in br["via"]:
                if v not in by_id or by_id[v].get("route_sequence"):
                    problems.append(f"{where}: via {v} must be a place that is not a stage")
        elif not (br.get("from_seq") == a["route_sequence"] < b["route_sequence"] == br.get("to_seq")):
            problems.append(f"{where}: from_seq and to_seq must be its stages' numbers, in march order")
        spanned = [l["n"] for l in legs["legs"] if l["from_seq"] >= a["route_sequence"] and l["to_seq"] <= b["route_sequence"]]
        if br.get("legs") != spanned:
            problems.append(f"{where}: legs must be {spanned}, the legs between its ends")
        for t in br.get("through", []):
            st = stages.get(t.get("id"))
            if not st or stage_kind(st) != "region" or not a["route_sequence"] < st["route_sequence"] < b["route_sequence"]:
                problems.append(f"{where}: through {t.get('id')} is not a region stage between its ends")
            else:
                problems += _extent_problems(where, t, areas, text_index)
        if br.get("mode") not in LEG_MODES:
            problems.append(f"{where}: bad mode '{br.get('mode')}'")
        if br.get("mode") == "sail":
            sail = br.get("sail")
            if not isinstance(sail, dict) or sail.get("why") not in SAIL_WHY or (sail["why"] == "cited" and not sail.get("ref")):
                problems.append(f"{where}: a sail branch needs sail.why, and sail.ref when cited")
        if not br.get("clues"):
            problems.append(f"{where}: a branch rests on the text: at least one clue")
        problems += _constraint_problems(where, br, places)
        if br.get("attested") is not None and not (isinstance(br["attested"], int) and 0 <= br["attested"] < len(br.get("clues", []))):
            problems.append(f"{where}: attested does not name one of its clues")
        cites = list(br.get("refs", [])) + [c.get("ref") for c in br.get("clues", [])] + [c.get("ref") for c in br.get("constraints", [])]
        if isinstance(br.get("sail"), dict) and br["sail"].get("ref"):
            cites.append(br["sail"]["ref"])
        for r in cites:
            if not parse_citation(r):
                problems.append(f"{where}: malformed citation '{r}'")
            elif text_index is not None and text_index.resolve(r) is None:
                problems.append(f"{where}: citation {r} does not resolve")
    return problems


def _km_to_polyline(x, y, pts):
    return km_to_ring(x, y, pts)


def marker_in_extent(point, extent, region, geo, areas, places_by_id=None):
    """Whether a region stage's marker lies inside the region's extent (the build's
    check, loose for corridors: MARKER_SLACK_KM beyond the stated width). Returns
    (ok, description)."""
    x, y = point
    kind = extent.get("kind")
    if kind == "unknown":
        return True, "unknown"
    if kind == "polygon":
        ring = areas["areas"][region["id"]]["polygon"]
        return point_in_ring(x, y, ring), "the areas.json polygon"
    shape = extent.get("shape")
    if shape == "disc":
        d = haversine_km(x, y, region["lon"], region["lat"])
        return d <= extent["radius_km"] + 0.5, f"a disc of {extent['radius_km']} km"
    if shape == "polygon":
        return point_in_ring(x, y, extent["ring"]), "an argued polygon"
    if shape == "corridor":
        # between the two bounding points, by projection onto their chord
        ends = []
        for e in extent.get("between", []):
            if isinstance(e, str):
                q = places_by_id[e] if places_by_id else None
                if q is None:
                    return False, f"between names {e}, which is not a place"
                ends.append((q["lon"], q["lat"]))
            else:
                ends.append((e[0], e[1]))
        if len(ends) == 2:
            (ax, ay), (bx, by) = ends
            dx, dy = (bx - ax) * K, by - ay
            t = ((x - ax) * K * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-12)
            if not (-0.02 <= t <= 1.02):
                return False, "beyond the corridor's ends"
        if extent.get("coast"):
            layers = geo.get("fine") or geo
            best = min((_km_to_polyline(x, y, c) for c in layers["coasts"]), default=1e9)
            return best <= extent["max_km"] + MARKER_SLACK_KM, f"within {extent['max_km']} km of the coast"
        lines = [r["pts"] for r in geo.get("named_rivers", []) if r["id"] == extent["river"]]
        if not lines:
            return False, f"the river {extent['river']} has no line"
        best = min(_km_to_polyline(x, y, l) for l in lines)
        return best <= extent["max_km"] + MARKER_SLACK_KM, f"within {extent['max_km']} km of {extent['river']}"
    return False, "an extent of unknown shape"


def validate_route(route, legs, places_doc, geo, areas=None):
    """Exactly one leg per consecutive pair of point stages, in order; the mode as
    data/legs.json has it; confidence from the vocabulary; each leg's first and last
    point within ROUTE_END_KM of its stages' coordinates; every point inside the map
    box; `stages[]` one per stage in order with its kind, and for a region stage a
    marker that is a vertex of its leg's path and lies inside the region's extent."""
    problems = []
    places = places_doc["places"]
    stages = route_of(places)
    by_id = {p["id"]: p for p in places}
    entries = route.get("legs")
    if not isinstance(entries, list):
        return ["legs missing or not a list"]
    expected = legs_between(places)
    if [(l.get("from"), l.get("to")) for l in entries] != [(a["id"], b["id"]) for a, b, _ in expected]:
        problems.append(f"route legs are not one per consecutive pair of point stages in order ({len(entries)} legs, {len(expected)} pairs)")
        return problems
    leg_modes = {l["n"]: l["mode"] for l in legs.get("legs", [])} if legs else {}
    legs_by_n = {l["n"]: l for l in legs.get("legs", [])} if legs else {}
    branches_of = {}
    for b in (legs.get("branches", []) if legs else []):
        for n in b["legs"]:
            branches_of.setdefault(n, []).append(b)
    leg_through = {l["n"]: {t["id"]: t for t in l.get("through", [])} for l in legs.get("legs", [])} if legs else {}
    x0, y0, x1, y1 = geo["meta"]["bbox"]
    by_n = {}
    for l in entries:
        where = f"route leg {l.get('n')} {l['from']} -> {l['to']}"
        by_n[l.get("n")] = l
        if l.get("mode") not in LEG_MODES:
            problems.append(f"{where}: bad mode '{l.get('mode')}'")
        if leg_modes and leg_modes.get(l.get("n")) != l.get("mode"):
            problems.append(f"{where}: mode '{l.get('mode')}' differs from legs.json's '{leg_modes.get(l.get('n'))}'")
        if l.get("confidence") not in ROUTE_CONFIDENCE:
            problems.append(f"{where}: bad confidence '{l.get('confidence')}'")
        pts = l.get("points")
        if not isinstance(pts, list) or len(pts) < 2:
            problems.append(f"{where}: points needs at least two points")
            continue
        a, b = by_id[l["from"]], by_id[l["to"]]
        for what, pt, p in (("first", pts[0], a), ("last", pts[-1], b)):
            d = haversine_km(pt[0], pt[1], p["lon"], p["lat"])
            if d > ROUTE_END_KM:
                problems.append(f"{where}: {what} point is {d:.2f} km from {p['id']}")
        for x, y in pts:
            if not (x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9):
                problems.append(f"{where}: vertex ({x}, {y}) outside the map box")
                break
        if "also_by_sea_points" in l:
            problems.append(f"{where}: also_by_sea_points is retired; a body that went by sea is a branch")
        lv = l.get("landing_vertex")
        voyage = (legs_by_n.get(l["n"]) or {}).get("voyage")
        if (lv is not None) != bool(voyage):
            problems.append(f"{where}: landing_vertex goes with a voyage in data/legs.json and nowhere else")
        elif lv is not None:
            if not (isinstance(lv, int) and 0 < lv < len(pts) - 1):
                problems.append(f"{where}: landing_vertex must be an inner vertex")
            elif haversine_km(pts[lv][0], pts[lv][1], voyage["lon"], voyage["lat"]) > ROUTE_END_KM:
                problems.append(f"{where}: landing_vertex is not the landing")
        if l.get("divided") is not None and l["divided"] != [b["id"] for b in branches_of.get(l["n"], [])]:
            problems.append(f"{where}: divided must name the branches that span it, {[b['id'] for b in branches_of.get(l['n'], [])]}")
        if l.get("divided") is None and branches_of.get(l["n"]):
            problems.append(f"{where}: a branch spans it, so it is divided")
    # the branches: one per branch of data/legs.json, in order, its ends at its stages
    want = legs.get("branches", []) if legs else []
    got = route.get("branches", [])
    if [b.get("id") for b in got] != [b["id"] for b in want]:
        problems.append(f"route branches must be data/legs.json's, in order ({len(got)} against {len(want)})")
    else:
        for b, w in zip(got, want):
            where = f"route branch {b['id']}"
            if b.get("mode") != w["mode"] or b.get("from") != w["from"] or b.get("to") != w["to"]:
                problems.append(f"{where}: mode and ends must be legs.json's")
            if b.get("confidence") not in ROUTE_CONFIDENCE:
                problems.append(f"{where}: bad confidence '{b.get('confidence')}'")
            pts = b.get("points")
            if not isinstance(pts, list) or len(pts) < 2:
                problems.append(f"{where}: points needs at least two points")
                continue
            for what, pt, p in (("first", pts[0], by_id[w["from"]]), ("last", pts[-1], by_id[w["to"]])):
                if haversine_km(pt[0], pt[1], p["lon"], p["lat"]) > ROUTE_END_KM:
                    problems.append(f"{where}: {what} point is not at {p['id']}")
            if b.get("via") != w.get("via"):
                problems.append(f"{where}: via must be legs.json's")
            for v in w.get("via", []):
                if min(haversine_km(x, y, by_id[v]["lon"], by_id[v]["lat"]) for x, y in pts) > ROUTE_END_KM:
                    problems.append(f"{where}: the line does not reach {v}")
            if any(not (x0 - 1e-9 <= x <= x1 + 1e-9 and y0 - 1e-9 <= y <= y1 + 1e-9) for x, y in pts):
                problems.append(f"{where}: a vertex outside the map box")
    # the markers
    smarks = route.get("stages")
    if not isinstance(smarks, list):
        problems.append("stages missing or not a list")
        return problems
    if [m.get("id") for m in smarks] != [p["id"] for p in stages]:
        problems.append(f"stages must list every stage in route order ({len(smarks)} entries, {len(stages)} stages)")
        return problems
    for m, p in zip(smarks, stages):
        where = f"stage {m.get('sequence')} {p['id']}"
        if m.get("sequence") != p["route_sequence"] or m.get("kind") != stage_kind(p):
            problems.append(f"{where}: sequence/kind must be {p['route_sequence']}/{stage_kind(p)}")
        pt = m.get("point")
        if not (isinstance(pt, list) and len(pt) == 2):
            problems.append(f"{where}: needs a point [lon, lat]")
            continue
        if stage_kind(p) == "point":
            if haversine_km(pt[0], pt[1], p["lon"], p["lat"]) > ROUTE_END_KM:
                problems.append(f"{where}: the marker of a point stage must be its coordinate")
            continue
        leg = by_n.get(m.get("leg"))
        if leg is None:
            problems.append(f"{where}: leg {m.get('leg')} does not exist")
            continue
        v = m.get("vertex")
        if not (isinstance(v, int) and 0 <= v < len(leg["points"])) or [round(c, 4) for c in leg["points"][v]] != [round(c, 4) for c in pt]:
            problems.append(f"{where}: the marker must be vertex {v} of leg {leg['n']}'s points")
        t = leg_through.get(leg["n"], {}).get(p["id"])
        if t is None:
            problems.append(f"{where}: leg {leg['n']} does not pass through {p['id']} in data/legs.json")
            continue
        ok, what = marker_in_extent(pt, t["extent"], p, geo, areas, by_id)
        if not ok:
            problems.append(f"{where}: the marker lies outside its extent ({what})")
        if t["extent"].get("kind") == "unknown" and not m.get("note"):
            problems.append(f"{where}: the extent is unknown and the marker has no note saying how it was placed")
    return problems


def validate_reconstructions(recon, places_doc, legs, geo):
    """Every waypoint has a source among sources[], a leg or stage that exists, a
    coordinate inside the map box, a coord_method from the vocabulary, a page or map,
    and a paraphrase of at most a sentence; every source has id, citation, licence."""
    problems = []
    sources = recon.get("sources")
    wps = recon.get("waypoints")
    if not isinstance(sources, list) or not isinstance(wps, list):
        return ["reconstructions.json needs sources[] and waypoints[]"]
    ids = set()
    for s in sources:
        for k in ("id", "citation", "licence"):
            if not s.get(k):
                problems.append(f"source {s.get('id')}: missing {k}")
        if s.get("id") in ids:
            problems.append(f"source {s['id']}: duplicate id")
        ids.add(s.get("id"))
        if s.get("file") and not (ROOT / s["file"]).exists():
            problems.append(f"source {s['id']}: file {s['file']} does not exist")
    by_id = {p["id"]: p for p in places_doc["places"]}
    leg_pairs = {(l["from"], l["to"]) for l in legs.get("legs", [])} if legs else set()
    x0, y0, x1, y1 = geo["meta"]["bbox"]
    for i, w in enumerate(wps):
        where = f"waypoint {i} ({w.get('source')}: {w.get('what', '')[:40]})"
        if w.get("source") not in ids:
            problems.append(f"{where}: unknown source")
        if w.get("stage") is not None:
            p = by_id.get(w["stage"])
            if p is None or not p.get("route_sequence"):
                problems.append(f"{where}: stage {w.get('stage')} is not a stage")
        elif w.get("leg") is not None:
            lg = w["leg"]
            if not (isinstance(lg, list) and len(lg) == 2 and tuple(lg) in leg_pairs):
                problems.append(f"{where}: leg {lg} is not a leg of data/legs.json")
        else:
            problems.append(f"{where}: needs a stage or a leg")
        for k in ("lat", "lon"):
            if not isinstance(w.get(k), (int, float)):
                problems.append(f"{where}: missing {k}")
        if isinstance(w.get("lat"), (int, float)) and isinstance(w.get("lon"), (int, float)):
            if not (x0 <= w["lon"] <= x1 and y0 <= w["lat"] <= y1):
                problems.append(f"{where}: outside the map box")
        cm = w.get("coord_method")
        if not (isinstance(cm, dict) and cm.get("method") in COORD_METHODS and cm.get("detail")):
            problems.append(f"{where}: coord_method needs method (author, gazetteer or georeferenced) and detail")
        if not (w.get("page") or w.get("map")):
            problems.append(f"{where}: needs a page or a map")
        if not w.get("what"):
            problems.append(f"{where}: needs what (what the author identifies)")
        para = w.get("paraphrase", "")
        if not para or len(para) > 320:
            problems.append(f"{where}: paraphrase must be present and at most a sentence")
        if w.get("unverified"):
            problems.append(f"{where}: an unverified recollection is a note, never a waypoint")
    return problems


def refresh_reconstructions(recon, places_doc):
    """The derived fields of data/reconstructions.json, kept honest on every build like
    places.json's counts: each stage waypoint's km_from_our_point (from the stage's
    coordinate in places.json, which a sourced correction may have moved) and
    meta.counts. Everything else in the file is curated by hand."""
    by_id = {p["id"]: p for p in places_doc["places"]}
    wps, notes = recon["waypoints"], recon.get("notes", [])
    for w in wps:
        p = by_id.get(w.get("stage")) if w.get("stage") else None
        if p is not None:
            w["km_from_our_point"] = round(haversine_km(p["lon"], p["lat"], w["lon"], w["lat"]), 1)
    stage_km = [w["km_from_our_point"] for w in wps if w.get("stage") and "km_from_our_point" in w]
    recon["meta"]["counts"] = {
        "sources": len(recon["sources"]),
        "waypoints": len(wps),
        "notes": len(notes),
        "waypoints_by_source": {s["id"]: sum(1 for w in wps if w["source"] == s["id"]) for s in recon["sources"]},
        "notes_by_source": {s["id"]: sum(1 for n in notes if n["source"] == s["id"]) for s in recon["sources"]},
        "by_coord_method": {m: sum(1 for w in wps if w["coord_method"]["method"] == m) for m in sorted(COORD_METHODS)},
        "stage_waypoints": sum(1 for w in wps if w.get("stage")),
        "leg_waypoints": sum(1 for w in wps if w.get("leg")),
        "stages_with_a_waypoint": len({w["stage"] for w in wps if w.get("stage")}),
        "within_15_km_of_our_point": sum(1 for k in stage_km if k <= 15),
        "beyond_50_km_of_our_point": sum(1 for k in stage_km if k > 50),
    }
    return recon


# ---- episodes (Wave 10, Phase 3) -----------------------------------------------------
# data/episodes.json is curated by hand and never seeded: every episode read from the
# text in Phase 2, each numbered by its book (II.3 is the third of Book II, a number
# kept once given), cited, and placed as the text allows: at a place, at a share along a
# leg, in a region, or nowhere. An episode is drawn where its location is high; the rest
# stay in the lists with their note until a location is found. `highlights` is the
# owner's choice of the episodes shown at every zoom and on the SVG, by number.

ROMAN_BOOKS = ("I", "II", "III", "IV", "V", "VI", "VII")
EPISODE_CONFIDENCE = ("high", "medium", "low")
EPISODE_SUMMARY_MAX = 200
RE_EPISODE_N = re.compile(r"^(I|II|III|IV|V|VI|VII)\.([1-9][0-9]*)$")
RE_EPISODE_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def episode_book(e):
    """The book an episode is numbered in: 'II.3' -> 2."""
    return ROMAN_BOOKS.index(e["n"].split(".")[0]) + 1


def episode_drawn(e):
    """Drawn on the maps: a high location at a place, along a leg or along a branch."""
    at = e.get("at") or {}
    return e.get("confidence") == "high" and ("place" in at or "leg" in at or "branch" in at)


def validate_episodes(doc, places_doc, text_index=None, legs=None):
    """Ids and numbers unique and well formed, a number's book that of the first
    citation, every citation resolving, the place, leg, branch or region existing, a
    fraction within its leg or branch, the summary within the cap, a note on every
    location, and every highlight an episode that is drawn."""
    problems = []
    eps = doc.get("episodes")
    if not isinstance(eps, list) or not eps:
        return ["episodes.json needs a non-empty episodes[]"]
    by_id = {p["id"]: p for p in places_doc["places"]}
    n_legs = len(legs["legs"]) if legs else None
    branch_ids = {b["id"] for b in legs.get("branches", [])} if legs else None
    ids, ns = set(), {}
    for i, e in enumerate(eps):
        where = f"episode {e.get('n') or i} ({e.get('id')})"
        for k in ("n", "id", "title", "refs", "confidence", "summary", "location_note"):
            if not e.get(k):
                problems.append(f"{where}: missing {k}")
        if "at" not in e:
            problems.append(f"{where}: missing at (null where not locatable)")
        if not RE_EPISODE_ID.match(str(e.get("id", ""))):
            problems.append(f"{where}: id must be lower-case words joined by hyphens")
        elif e["id"] in ids:
            problems.append(f"{where}: duplicate id")
        ids.add(e.get("id"))
        m = RE_EPISODE_N.match(str(e.get("n", "")))
        if not m:
            problems.append(f"{where}: number must be a book in Roman numerals and a number, as II.3")
        elif e["n"] in ns:
            problems.append(f"{where}: duplicate number")
        else:
            ns[e["n"]] = e
        refs = e.get("refs") or []
        for r in refs:
            if not parse_citation(r):
                problems.append(f"{where}: malformed citation {r!r}")
            elif text_index and text_index.resolve(r) is None:
                problems.append(f"{where}: citation {r} does not resolve to an anchor in the text")
        if m and refs and parse_citation(refs[0]) and parse_citation(refs[0])[0] != episode_book(e):
            problems.append(f"{where}: numbered in Book {m.group(1)} but its first citation is {refs[0]}")
        if e.get("confidence") not in EPISODE_CONFIDENCE:
            problems.append(f"{where}: confidence must be one of {', '.join(EPISODE_CONFIDENCE)}")
        if len(e.get("summary") or "") > EPISODE_SUMMARY_MAX:
            problems.append(f"{where}: summary is {len(e['summary'])} characters, over the cap of {EPISODE_SUMMARY_MAX}")
        at = e.get("at")
        if at is None:
            if e.get("confidence") == "high":
                problems.append(f"{where}: not locatable, so its confidence cannot be high")
            continue
        if not isinstance(at, dict) or len(at.keys() & {"place", "leg", "branch", "region"}) != 1:
            problems.append(f"{where}: at must be null or one of place, leg, branch or region")
            continue
        if "place" in at:
            p = by_id.get(at["place"])
            if p is None or p.get("context"):
                problems.append(f"{where}: place {at['place']!r} is not a named place")
        elif "leg" in at:
            if not isinstance(at["leg"], int) or (n_legs and not 1 <= at["leg"] <= n_legs):
                problems.append(f"{where}: leg {at['leg']!r} is not a leg of data/legs.json")
            f = at.get("fraction")
            if not isinstance(f, (int, float)) or not 0 <= f <= 1:
                problems.append(f"{where}: a leg location needs a fraction between 0 and 1")
        elif "branch" in at:
            if branch_ids is not None and at["branch"] not in branch_ids:
                problems.append(f"{where}: branch {at['branch']!r} is not a branch of data/legs.json")
            f = at.get("fraction")
            if not isinstance(f, (int, float)) or not 0 <= f <= 1:
                problems.append(f"{where}: a branch location needs a fraction between 0 and 1")
        else:
            p = by_id.get(at["region"])
            if p is None or not is_people(p):
                problems.append(f"{where}: region {at['region']!r} is not a people, region or district")
            if e.get("confidence") == "high":
                problems.append(f"{where}: a region is never a high location")
    hl = doc.get("highlights")
    if not isinstance(hl, list):
        problems.append("highlights must be a list of episode numbers")
    else:
        for n in hl:
            if n not in ns:
                problems.append(f"highlight {n}: no episode has that number")
            elif not episode_drawn(ns[n]):
                problems.append(f"highlight {n}: not drawn (its location is not high), so it cannot be a highlight")
        if len(set(hl)) != len(hl):
            problems.append("highlights: a number is listed twice")
    return problems


def episode_counts(doc):
    eps = doc["episodes"]
    where = collections.Counter(("none" if not e["at"] else next(iter(e["at"].keys() & {"place", "leg", "branch", "region"}))) for e in eps)
    return {
        "episodes": len(eps),
        "by_book": {b: sum(1 for e in eps if e["n"].split(".")[0] == b) for b in ROMAN_BOOKS},
        "by_confidence": {c: sum(1 for e in eps if e["confidence"] == c) for c in EPISODE_CONFIDENCE},
        "located": {k: where.get(k, 0) for k in ("place", "leg", "branch", "region", "none")},
        "drawn": sum(1 for e in eps if episode_drawn(e)),
        "highlights": len(doc.get("highlights", [])),
    }


def _ref_key(r):
    b, c, s = parse_citation(r)
    return (b, c, s or 0)


def stage_books(places):
    """{sequence: book} for every stage: the book of its first route mention, a stage
    without one taking the book of the stage before it."""
    out, last = {}, 1
    for p in route_of(places):
        bks = [m["book"] for m in p["mentions"] if m["kind"] == "route"]
        last = max(last, min(bks)) if bks else last
        out[p["route_sequence"]] = last
    return out


def _along(points, fraction):
    """The point a share of the way along a polyline, measured in projected units."""
    seg = [math.hypot(px(b[0]) - px(a[0]), py(b[1]) - py(a[1])) for a, b in zip(points, points[1:])]
    goal, run = fraction * sum(seg), 0.0
    for (a, b), d in zip(zip(points, points[1:]), seg):
        if run + d >= goal and d > 0:
            t = (goal - run) / d
            return [round(a[0] + t * (b[0] - a[0]), 4), round(a[1] + t * (b[1] - a[1]), 4)]
        run += d
    return [points[-1][0], points[-1][1]]


def episodes_for_drawing(ctx):
    """What both maps need of each episode: its book, its point where it is drawn (the
    place's coordinates, or the share along the drawn leg), the stage from which the
    stage slider shows it (the place's own stage, else the last of its leg or branch,
    else the stage reached when the text tells it), a line saying where it is, and
    whether it is a highlight. In the file's order, which is the text's."""
    places = ctx.places["places"]
    by_id = {p["id"]: p for p in places}
    legs = {l["n"]: l for l in route_for_drawing(ctx)[0]}
    branches = {b["id"]: b for b in branches_for_drawing(ctx)}
    seq_of = {p["id"]: p["route_sequence"] for p in places if p.get("route_sequence")}
    firsts = []
    for p in route_of(places):
        refs = [r for m in p["mentions"] if m["kind"] in ("route", "route_nearby") for r in m["refs"]]
        if refs:
            firsts.append((min(_ref_key(r) for r in refs), p["route_sequence"]))
    hl = set(ctx.episodes.get("highlights", []))
    out = []
    for e in ctx.episodes["episodes"]:
        at = e.get("at") or {}
        d = {"id": e["id"], "n": e["n"], "book": episode_book(e), "title": e["title"], "summary": e["summary"],
             "refs": e["refs"], "confidence": e["confidence"], "note": e["location_note"],
             "drawn": episode_drawn(e), "hl": e["n"] in hl}
        key = _ref_key(e["refs"][0])
        stage = max((sq for k, sq in firsts if k <= key), default=1)
        if "place" in at:
            p = by_id[at["place"]]
            d["place"] = p["id"]
            d["where"] = p["name"]
            stage = p.get("route_sequence") or stage
            if d["drawn"]:
                d["point"] = [p["lon"], p["lat"]]
        elif "leg" in at:
            l = legs[at["leg"]]
            d["leg"] = at["leg"]
            d["where"] = (f"leg {at['leg']}, {by_id[l['from']]['name']} to {by_id[l['to']]['name']}, "
                          f"about {round(at['fraction'] * 100)}% along")
            stage = seq_of[l["to"]]
            if d["drawn"]:
                d["point"] = _along(l["points"], at["fraction"])
        elif "branch" in at:
            b = branches.get(at["branch"])
            d["branch"] = at["branch"]
            if b is None:          # --chords draws no branches
                d["where"] = f"on the branch {at['branch']}"
            else:
                d["where"] = f"{b['name']}, about {round(at['fraction'] * 100)}% along"
                stage = b["to_seq"]
                if d["drawn"]:
                    d["point"] = _along(b["points"], at["fraction"])
        elif "region" in at:
            d["region"] = at["region"]
            d["where"] = "in " + by_id[at["region"]]["name"]
        else:
            d["where"] = "not locatable: the text names no place for it"
        d["stage"] = stage
        out.append(d)
    return out


def book_extents(ctx):
    """For each book, the box of the line of march it covers (every leg that runs
    from a stage of that book or earlier to a stage of that book or later), at least two
    degrees each way, and the last stage the book reaches: what the map's book menu
    zooms to."""
    places = ctx.places["places"]
    books = stage_books(places)
    seq_of = {p["id"]: p["route_sequence"] for p in places if p.get("route_sequence")}
    legs = route_for_drawing(ctx)[0]
    out = []
    for b in range(1, 8):
        pts = [pt for l in legs if books[seq_of[l["from"]]] <= b <= books[seq_of[l["to"]]] for pt in l["points"]]
        lon0, lon1 = min(p[0] for p in pts), max(p[0] for p in pts)
        lat0, lat1 = min(p[1] for p in pts), max(p[1] for p in pts)
        cx, cy, hw, hh = (lon0 + lon1) / 2, (lat0 + lat1) / 2, max(lon1 - lon0, 2) / 2, max(lat1 - lat0, 2) / 2
        out.append({"n": b, "roman": ROMAN_BOOKS[b - 1],
                    "bbox": [round(cx - hw, 3), round(cy - hh, 3), round(cx + hw, 3), round(cy + hh, 3)],
                    "last_stage": max(sq for sq, bk in books.items() if bk == b)})
    return out


def route_for_drawing(ctx):
    """The legs both maps draw: data/route.json's, or, with build.py --chords, the
    straight chords between the point stages in the same shape, for comparison. Each
    leg: n, from, to, mode, confidence, points, landing_vertex where the body went by
    ship to a landing first, divided where a branch spans it. Also the stage markers
    (route.json stages[]), one per stage."""
    places = ctx.places["places"]
    if ctx.chords or ctx.route is None:
        modes = {l["n"]: l["mode"] for l in ctx.legs["legs"]} if ctx.legs else {}
        out, marks = [], []
        for n, (a, b, regions) in enumerate(legs_between(places), start=1):
            out.append({"n": n, "from": a["id"], "to": b["id"], "mode": modes.get(n, "march"), "confidence": "inferred",
                        "points": [[a["lon"], a["lat"]], [b["lon"], b["lat"]]]})
        for p in route_of(places):
            marks.append({"sequence": p["route_sequence"], "id": p["id"], "kind": stage_kind(p), "point": [p["lon"], p["lat"]]})
        return out, marks, "the straight chords between the point stages (a comparison build, not the inferred line)"
    keys = ("n", "from", "to", "mode", "confidence", "points", "why_uncertain", "landing_vertex", "divided")
    legs = [{k: l[k] for k in keys if k in l} for l in ctx.route["legs"]]
    marks = [{k: m[k] for k in ("sequence", "id", "kind", "point", "leg", "vertex", "km_from_previous", "note") if k in m} for m in ctx.route["stages"]]
    return legs, marks, "Line of march, inferred from the text, the terrain and the reconstructions"


def branches_for_drawing(ctx):
    """The branches both maps draw (data/route.json branches[]), each with `reveal`:
    for every stage strictly between its ends, the share of the main line's length
    between them (none for a sortie, shown whole at its stage) that the stage's marker has reached, so that the stage slider shows
    the same share of the branch. Empty with --chords."""
    if ctx.chords or ctx.route is None:
        return []
    km = {m["sequence"]: m.get("km_along") for m in ctx.route["stages"]}
    out = []
    for b in ctx.route.get("branches", []):
        k0, k1 = km.get(b["from_seq"]), km.get(b["to_seq"])
        reveal = []
        for sq in range(b["from_seq"] + 1, b["to_seq"]):
            if None not in (k0, k1, km.get(sq)) and k1 > k0:
                reveal.append([sq, round(max(0.0, min(1.0, (km[sq] - k0) / (k1 - k0))), 3)])
        out.append({k: b[k] for k in ("id", "case", "name", "unit", "mode", "from", "to", "from_seq", "to_seq", "confidence", "sentence", "points")}
                   | {"reveal": reveal} | ({"via": b["via"]} if is_sortie(b) else {}))
    return out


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
    block = tpl[start:end].replace("__FONTS__", "").strip()
    if ":root{" not in block or 'data-theme="light"' not in block:
        raise ValueError("could not find the theme tokens in the map template")
    return block


def typographic(s):
    """Dakyns' text as the Gutenberg file has it, with its ASCII double hyphen shown
    as a dash. The words are not touched."""
    return s.replace("--", "—")


_OPENS_QUOTE = set(" \t\n([{-—“‘")


def smart_quotes(s):
    """The Gutenberg file's straight quotes as curly ones, one character for one so
    that offsets into the text still hold. A quote opens after the start, a space, a
    bracket, a dash or another opening quote, and closes otherwise; an apostrophe is
    a closing single quote."""
    out, prev = [], " "
    for ch in s:
        if ch == '"':
            ch = "“" if prev in _OPENS_QUOTE else "”"
        elif ch == "'":
            ch = "‘" if prev in _OPENS_QUOTE else "’"
        out.append(ch)
        prev = ch
    return "".join(out)


def prose(s):
    """A whole passage of Dakyns (a note, a recap) set for the page: curly quotes and
    dashes. A paragraph cut at marks and links takes smart_quotes() whole first and
    typographic() by the piece."""
    return typographic(smart_quotes(s))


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


# ---- the release and the open questions ---------------------------------------------

RELEASE_STATUS = {"pre-release", "release"}
RE_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")


def validate_release(doc):
    """The version and status the About page states, a date, the repository and the issues
    URL, the licence, and credits each saying what, who and under which licence."""
    problems = []
    for k in ("version", "status", "date", "repository", "issues", "site", "made_with", "licence", "credits"):
        if not doc.get(k):
            problems.append(f"release.json: missing {k}")
    if problems:
        return problems
    if doc["status"] not in RELEASE_STATUS:
        problems.append(f"release.json: status must be one of {sorted(RELEASE_STATUS)}")
    if not RE_ISO_DATE.match(doc["date"]):
        problems.append("release.json: date must be YYYY-MM-DD")
    for k in ("repository", "issues", "site"):
        if not doc[k].startswith("https://"):
            problems.append(f"release.json: {k} must be an https URL")
    lic = doc["licence"]
    for k in ("name", "url", "file", "notes", "by", "covers"):
        if not lic.get(k):
            problems.append(f"release.json: licence needs {k}")
    for k in ("file", "notes"):
        if lic.get(k) and not (ROOT / lic[k]).exists():
            problems.append(f"release.json: licence.{k} {lic[k]} does not exist")
    for i, c in enumerate(doc["credits"]):
        for k in ("what", "who", "licence"):
            if not c.get(k):
                problems.append(f"release.json: credit {i} needs {k}")
    return problems


# a small sea, the line of march and its last stage, in the colours of the dark theme
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%2310303C'/%3E"
        "%3Cpath d='M5 21 L11 24 L18 18 L25 21 L23 11 L12 8' fill='none' stroke='%23E4A93C' stroke-width='3' stroke-linejoin='round' stroke-linecap='round'/%3E"
        "%3Ccircle cx='12' cy='8' r='3.4' fill='%23F0C979'/%3E%3C/svg%3E")


def with_card(doc, name, release):
    """A page with its icon and the title, description and picture that a shared link shows,
    taken from the page's own title and description."""
    title = re.search(r"<title>(.*?)</title>", doc).group(1)
    m = re.search(r'<meta name="description" content="([^"]*)">\n', doc)
    site = release["site"]
    url = site if name == OUTPUTS["map"] else site + name
    tags = (f'<link rel="icon" href="{ICON}">\n<meta property="og:type" content="website">\n<meta property="og:title" content="{title}">\n'
            f'<meta property="og:description" content="{m.group(1)}">\n<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{site}{PREVIEW.name}">\n<meta name="twitter:card" content="summary_large_image">\n')
    return doc[:m.end()] + tags + doc[m.end():]


def release_line(doc):
    """'Version 1.0, a pre-release of 21 October 2026': what the About page says."""
    y, m, d = (int(x) for x in doc["date"].split("-"))
    when = f"{d} {MONTHS[m - 1]} {y}"
    if doc["status"] == "release":
        return f"Version {doc['version']}, {when}"
    return f"Version {doc['version']}, a pre-release of {when}"


def leg_number(legs_doc, a, b):
    """The number of the leg between two consecutive point stages, or None."""
    for leg in legs_doc["legs"]:
        if leg["from"] == a and leg["to"] == b:
            return leg["n"]
    return None


def validate_questions(doc, places_doc, text_index=None, legs=None):
    """Ids unique and well formed, a title and a text, every place a named place, every
    leg a pair of consecutive point stages that is a leg, every citation a section mark
    the text prints (the mark in force, not a section it lacks)."""
    problems = []
    qs = doc.get("questions")
    if not isinstance(qs, list) or not qs:
        return ["questions.json needs a non-empty questions[]"]
    names = {p["id"] for p in named(places_doc["places"])}
    ids = set()
    for i, q in enumerate(qs):
        where = f"question {q.get('id') or i}"
        for k in ("id", "title", "text"):
            if not q.get(k):
                problems.append(f"{where}: missing {k}")
        if not RE_EPISODE_ID.match(str(q.get("id", ""))):
            problems.append(f"{where}: id must be lower-case words joined by hyphens")
        elif q["id"] in ids:
            problems.append(f"{where}: duplicate id")
        ids.add(q.get("id"))
        for pid in q.get("places", []):
            if pid not in names:
                problems.append(f"{where}: place {pid} is not a named place")
        for pair in q.get("legs", []):
            if not (isinstance(pair, list) and len(pair) == 2):
                problems.append(f"{where}: a leg is a pair of stage ids")
            elif legs is not None and leg_number(legs, *pair) is None:
                problems.append(f"{where}: no leg runs from {pair[0]} to {pair[1]}")
        for r in q.get("refs", []):
            if not parse_citation(r):
                problems.append(f"{where}: malformed citation '{r}'")
            elif text_index is not None and text_index.resolve(r) != r:
                problems.append(f"{where}: {r} is not a section mark the text prints (it resolves to {text_index.resolve(r)})")
    return problems


# ---- the build context -----------------------------------------------------------

class Context:
    """The loaded data every build script draws on. Optional files (provenance, the
    name index) are None when absent; build.py decides what is required."""

    def __init__(self):
        self.places = load_places()
        self.geo_modern = load_geo()
        self.paleos = load_paleos()
        # the basemap every output draws: the modern one with the reconstructed regions substituted
        self.geo = substitute_all(self.geo_modern, self.paleos)[0]
        self.geo = drop_doubled_rivers(self.geo)
        self.text = load_text()
        self.text_index = TextIndex(self.text)
        self.areas = load_areas() if AREAS.exists() else None
        self.terrain = load_terrain() if TERRAIN.exists() else None
        self.mask = read_mask_png(DATA_DIR / self.terrain["mask"]["file"]) if self.terrain else None
        self.legs = load_legs() if LEGS.exists() else None
        self.route = load_route() if ROUTE.exists() else None
        self.reconstructions = load_reconstructions() if RECONSTRUCTIONS.exists() else None
        self.episodes = load_episodes() if EPISODES.exists() else None
        self.chords = False   # build.py --chords: draw the chords instead of the inferred line
        self.provenance = load_provenance() if PROVENANCE.exists() else None
        self.name_index = load_name_index() if NAME_INDEX.exists() else None
        self.release = load_release() if RELEASE.exists() else None
        self.questions = load_questions() if QUESTIONS.exists() else None

    @property
    def by_id(self):
        return {p["id"]: p for p in self.places["places"]}


def load_context():
    return Context()
