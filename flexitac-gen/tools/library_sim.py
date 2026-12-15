#!/usr/bin/env python3
"""Write each Library sensor's simulation config, web/library/sim/<id>.json (``surface.simulation``).

usage: python3 tools/library_sim.py [--check] [--only ID,ID,...]

For every sensor of web/library/entries.json this sends its fit's own request (``fits/<id>.json``)
through ``surface.api.fit``, checks the design it gets back is the Library's (the same build id),
maps it onto the part (``surface.api.map_placement``) and writes the map's simulation document
under the sensor's id, its part named: ``rss-flexitac-sensor/v2`` (every taxel's centre and normal,
row by column, on a flat face or a curved one), which RoboSimStudio loads as
``rss.flexitac(sensor="<file>")`` on the robot hand that carries the part.  The Library's page
links each sensor's file ("Simulation config").  ``--check`` writes nothing and fails on a file
that is missing or differs.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from surface import api, simulation  # noqa: E402

LIBRARY = ROOT / "web" / "library"
SIM = LIBRARY / "sim"


def document(ident: str, variant: dict, parts: dict) -> str:
    """The simulation config of the Library sensor ``ident``, as written to disk."""
    fit = json.loads((LIBRARY / variant["fit"]).read_text(encoding="utf-8"))
    part = parts[variant["part"]]
    mesh = (LIBRARY / part["mesh"]["file"]).read_bytes()
    request = fit["request"]
    reply = api.fit(request, mesh)
    if not reply.get("ok"):
        raise RuntimeError(f"{ident}: the fit failed: {reply.get('code')} {reply.get('error')}")
    proposal = reply["proposals"][0]
    if proposal["build_id"] != variant["build_id"]:
        raise RuntimeError(f"{ident}: the fit builds {proposal['build_id']}, the Library has {variant['build_id']}")
    header = {k: request[k] for k in ("unit", "name", "selection") if k in request}
    header.update(placement=proposal["placement"], design=proposal["design"], options=proposal["placement"]["options"])
    mapped = api.map_placement(header, mesh)
    sim = mapped.get("simulation")
    if sim is None:
        raise RuntimeError(f"{ident}: the map has no simulation document (a grid of one row or one column)")
    came_from = f"FlexiTac-Gen Library {ident} ({part.get('title', variant['part'])}), build {variant['build_id']}"
    return simulation.dumps(dict(sim, id=ident, source=dict(sim["source"], part=variant["part"], **{"from": came_from})))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="write nothing; fail on a file that is missing or differs")
    ap.add_argument("--only", default="", help="comma-separated sensor ids")
    args = ap.parse_args()
    entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
    parts = json.loads((LIBRARY / "parts.json").read_text(encoding="utf-8"))["parts"]
    only = set(filter(None, args.only.split(",")))
    bad = 0
    SIM.mkdir(exist_ok=True)
    for ident, variant in sorted(entries["variants"].items()):
        if only and ident not in only:
            continue
        try:
            text = document(ident, variant, parts)
        except (RuntimeError, ValueError) as error:
            print(error, file=sys.stderr)
            bad += 1
            continue
        target = SIM / f"{ident}.json"
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                print(f"{ident}: {target.relative_to(ROOT)} is missing or out of date", file=sys.stderr)
                bad += 1
            continue
        target.write_text(text, encoding="utf-8")
        sim = json.loads(text)
        held = simulation.taxels(sim)
        print(f"{ident}: {len(sim['xyz_mm'])} x {len(sim['xyz_mm'][0])}, {len(held)} taxels at {sim['pitch_mm']:g} mm, "
              f"flat to {simulation.lattice(held)[3]:.4g} mm, {len(text) / 1000:.0f} kB")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
