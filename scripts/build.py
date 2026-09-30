#!/usr/bin/env python3
"""Build every output in dist/ from data/ and src/, validating everything first.

    python3 scripts/build.py          # validate, build all outputs, check links, write
    python3 scripts/build.py --check  # the same without writing dist/

The outputs (see docs/ROADMAP.md), each from its own scripts/build_<output>.py:

    dist/anabasis_map.html   the interactive map        build_map.py
    dist/anabasis.html       the text, Dakyns            build_text.py
    dist/provenance.html     per-place sourcing          build_provenance.py
    dist/anabasis_map.svg    static CSS-only map         build_svg.py
    dist/index.html          landing page                (here)

Standard library only; the network is never touched. data/geo.json comes from
scripts/fetch_geo.py and data/anabasis_dakyns.json from scripts/fetch_text.py, both
committed. The build fails on invalid data and on any link, in any output, whose
target does not exist. It also rewrites meta.counts in data/places.json so the
numbers there cannot drift from the data.
"""

import argparse
import json
import sys

import common
import build_map
import build_provenance
import build_svg
import build_text


def report(name, problems):
    if problems:
        print(f"{len(problems)} problem(s) in {name}:", file=sys.stderr)
        for p in problems:
            print("  -", p, file=sys.stderr)
    return not problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate and build in memory, write nothing")
    args = ap.parse_args()

    ctx = common.load_context()
    ok = True
    ok &= report(common.TEXT.name, common.validate_text(ctx.text))
    ok &= report(common.PLACES.name, common.validate_places(ctx.places, ctx.text_index, refs_required=True))
    ok &= report(common.GEO.name, common.validate_geo(ctx.geo))
    if ctx.provenance is None:
        ok = report(common.PROVENANCE.name, ["missing; run scripts/fetch_pleiades.py"])
    else:
        ok &= report(common.PROVENANCE.name, common.validate_provenance(ctx.provenance, ctx.places))
    if not ok:
        return 1

    # keep meta.counts honest on every build
    ctx.places["meta"]["counts"] = common.counts(ctx.places)
    common.PLACES.write_text(json.dumps(ctx.places, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    outputs = {
        common.OUTPUTS["map"]: build_map.build(ctx),
        common.OUTPUTS["text"]: build_text.build(ctx),
        common.OUTPUTS["provenance"]: build_provenance.build(ctx),
        common.OUTPUTS["svg"]: build_svg.build(ctx),
    }
    if not report("links", common.check_links(outputs)):
        return 1

    c = ctx.places["meta"]["counts"]
    t = ctx.text["meta"]["counts"]
    print(f"data ok: {c['places_total']} places, {c['on_route']} on route, {c['mentions_total']} mentions; "
          f"text {t['chapters']} chapters, {t['paragraphs']} paragraphs, {t['footnotes']} footnotes")
    if args.check:
        print("check ok:", ", ".join(f"{n} {len(d.encode('utf-8')) // 1024} KB" for n, d in outputs.items()))
        return 0

    common.DIST.mkdir(exist_ok=True)
    for name, doc in outputs.items():
        (common.DIST / name).write_text(doc, encoding="utf-8")
        print(f"built dist/{name}  {len(doc.encode('utf-8')) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
