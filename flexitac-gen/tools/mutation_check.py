#!/usr/bin/env python3
"""Mutation check: does the test suite notice known defects?

Each mutant is a small source edit that re-introduces a defect.  It is
applied to a fresh scratch copy of the project (with the CI workflow beside
it; the working tree is never touched) and the full stdlib suite runs
there; a failing suite *kills* the mutant.  The catalogue has two parts:

* ``audit/*``: the 36 baseline mutants of the 2026-10-12 audit (finding H4,
  ``claude/verification/2026-10-12-audit-report.md``) and the extras written
  while fixing C1, re-expressed for the current code.  The audit wrote them
  against the 0.1.x engine; each entry names the audit id and edits the code
  that now does the same job.  ``audit/x`` is the exception: its defect, the
  missing E_DUAL_LANE_WIDTH check, is the intended behaviour since
  2026-10-15, so it now drops the minimum slot of a narrow fan-out instead.
* ``E/*``, ``API/*``, ``X/*``, ``T/*``, ``G/*``: mutants of what the fix
  stages added (engine geometry and whole-board DRC, the API/HTTP/CLI
  surface, the exporter, the stage-T tests and documents, and the stage-G
  order requirements and gold fingers).
* ``S/*``: mutants of CAD mode (the ``surface`` package and its HTTP routes,
  2026-10-20).
* ``M/*``: mutants of the masked taxel field (``matrix.mask``,
  claude/specs/masked-field/PLAN.md), from phase P1 (2026-10-21): the
  contract, the identity, the frames and construction classes and the size
  advice; from phase P2: the class gate and the masked boards' builders
  (stub ends, lane taper, fillers, windows, the turn, the outlines and the
  registration keys), and their DRC and registration (the margin around
  the crossing region, the polygon window's records, the strict
  window-to-trace rule, the stack frame, the crossings and the masked grid),
  and from the P2 reviews' fixes (the masked grid across the electrodes,
  the window touching the outline or a cutout, P off the board, the trace
  overlap report, and the exporter and the map refusing masked builds).
  The ``DIAGONAL`` group holds the ``M/`` mutants of the diagonal Row bus
  (claude/specs/masked-field/P5-diagonal-bus.md), from phase P5a
  (2026-10-21): the integer-nanometre primitives of ``engine/bus.py``;
  and from phase P5b, re-expressed for the construction ``diagonal-bus/2``
  of ``engine/diagonal.py``: own zones, the bands' keep-out, starts, hold,
  the Row tail's root, contacts, sides, split, the DRC gate and the tail
  rules of the registration, and the contract (the identity extra, the
  generic refusal, E_ROW_BUS_INFEASIBLE); and from phase P5c: the exports
  (the taxel map and the order note of an unmasked bus, the review
  manifest's record of the bus and its read-back against ``pinout.csv``);
  and from the P5 reviews' fixes: the stack trace gap of the bands'
  keep-out, the flat lanes and the relative narrow tip of the record, and
  ``E_ROW_BUS_TAILS`` for opposite tails only; and from the tail redesign
  (P5f, 2026-10-22, the plan's section 12): the bottom row's corner on the
  field's edge, the fans' pitch, stagger, entry-angle guard and clash
  check, the contacts, the funnel's split, the one-sided tail under the
  band, and the registration's field window.  diagonal-bus/1's
  stack-rule mutants (the stub drop, D_clear, the jog, the bundle limit,
  the crossing floor, the overlap error, the corridor and descent gaps,
  the beside measure) are retired with it; and from the stacked tails
  (P5g, diagonal-bus/3, the plan's section 13): the Column board the
  straight one (no neck, its classes), the funnel's Row tail centred, and
  the registration's field and exit-side checks and its tail overlap,
  with diagonal-bus/2's side-by-side mutants (the fallback beside the
  Column tail, the Column tail's side and neck, the tail clearance and
  gap) retired; and from the shared outline (P5h, diagonal-bus/4, the
  plan's section 14): no shared outline, one cut at the field's edge or
  at the window level (retired with section 20), one of the Row board alone, sharp joins, no ear
  under a shared fillet, and the registration not checking it or passing
  a board without the level; and from the user's later decisions on it
  (the plan's section 14.2): the stacked Column copper back in the bands'
  keep-out (which retires P5b's mutant leaving it out), and the lanes of a
  receding field running straight down from their westmost point, ignoring
  the inner lanes at the field's edge, leaning past the taper cap, or
  spreading at their inward turn; and from the regular outlines (P5k,
  diagonal-bus/5, the plan's section 15): the outlines not made regular,
  the 5-degree threshold ignored, a merged run's edge its chord (cutting
  inside), the fillets not kept while the union is made regular (retired
  with section 20), the new corners left sharp, and the tails made regular too; and from the
  chamfered notches (diagonal-bus/6, the plan's section 16): the chamfer
  the hull of P (cutting inside F) and no chamfer at all; and from the
  straight sides (diagonal-bus/7, the plan's section 17): no straight
  sides, the 1.0 mm bound ignored, and the upper line the chord from the
  tip corner (not enclosing the side); and from the centred Row tail
  (diagonal-bus/10, the plan's section 27, 2026-10-27): the tail a contact
  pitch off the field's centre, the funnel's old split midway between the
  innermost lanes, one side's old tail under the band, the mirrored rows
  on the tail's near end, and one side's inner flank with its ledge along
  F's bottom back or slanting out however flat (P5f's and P5g's placement
  mutants retired with the code they mutated); and from its review (the
  plan's section 27.3): the inner flank slanting out only within half its
  drop, slanting to the tail's root instead of its hold, or not made
  monotone.  The ``FIELD_FIT`` group
  holds those of phase P5d: CAD mode's field-only containment
  (``surface/fieldfit.py``: the dispatch, the DP and its bounds, the
  fillers, the reader caps, the turn threshold, the narrow tip, F's walls,
  the tails' run, the mask's mirror, the sides) and its map (the records,
  the readout's contact order), and the P5c carry-overs
  (``field_footprint`` and ``E_BOARD_SIZE`` on the diagonal boards, the
  folded Row pins in ``ORDER_NOTES.txt``); and those of phase P5e: the
  default flip (``containment: field`` with ``shape: fill``), the map's
  containment taken from the design, the field fit's no-fit reason, and
  the browser client's Row traces and Containment (``formBody``, the
  template guard, ``setForm``, the select sync, the flat view's clip); and
  those of the P5d/P5e reviews' fixes (2026-10-22): the search (an
  unturned lattice pruned by unturned fields only, phase 0 on the usable
  edge, the quarter phases on every exit, the whole lattice first, the
  phase-aware early exit, the rectangle's pruning, the work budget, the
  frames tried, the narrow tip choosing the exit), the tails' ends
  (since the plan's section 27.3 on one line across the boards: each
  tail's own end back, and, from its review, the line pushed by the
  review's shared reach, whose mutant of each tail's own reach is
  retired with it, and from the review of 27.4 a tail reaching the line
  rounded down), the routing report (the overhang without the tails,
  the holes, a fillet's inner edges, the base edge), the map (a straight
  design's F, the Row pins by pin), the one-sided order note, and the
  browser client (the badge and the CSV of a full field, the pins from
  the pads, the stale Generate, one map request at a time); and those of
  the user's corner tolerance (the plan's section 16, 2026-10-23): the
  zones along F's whole sides (a general widening), the zones reaching
  into P (a corner taxel off the surface) and every row's corners tolerant
  (the rectangle preference's two retired with section 26.16); and
  those of the rectangular generator's diagonal Row bus (the plan's section
  18, 2026-10-24): the default flip off, the generic refusal back, the
  60-degree fans on the standard profile, ``channel`` ignored or kept on
  the surface template, the fans' start on the standard profile, the
  careful pass off (the three of the standard profile retired with section
  20), and the browser's Row traces select in Rectangular mode; and those
  of its one Column V (the plan's section 19): the bus's rule set reaching
  the straight channel's Column board and the Row fans' guard off the old
  60-degree Column entry; and those of the rectangular
  generator as a subset of CAD mode (diagonal-bus/8, the plan's section
  20): a rule of the rectangular generator's own (parity broken), the
  shared outline stopping at F's bottom, the tails' roots above the
  union's fillets, the Column V never or always capped, the straight
  channel's default tail, its served column bound, and the side overhang
  where a straight side crosses the surface's lowest level; and those of
  the user's correction, coverage first (the plan's section 21,
  2026-10-25): the shaped fields' and the masked walk's caps back at
  32 x 32 (retiring P4's M/fill-shaped-64) and reader auto uncapped (the
  rectangle preference's two retired with section 26.16); and those of
  symmetric faces (the plan's section 22, 2026-10-25): no face symmetric,
  an asymmetric row accepted as symmetric, the symmetric DP's runs shifted
  and a symmetric exit turned (a symmetric field first however few taxels
  it has retired with section 26.17, whose rule it was, and a defect again
  since section 26.19, M/sec26-symmetric-without-threshold); and those of
  the caps (the plan's section 23, 2026-10-25): the caps choosing the exit
  again, a capped field's rows taken next to the exit instead of at the
  fingertip, and the surface's tails held at 80 mm again, and from the
  review of the plan's section 27.4 (27.5) the 200 mm cap's search not run
  again nearer the exit and its refusal off; and those of the corner
  tolerance at every convex corner and the convex sides (the plan's
  section 24, diagonal-bus/9): aligned ends exempted in F's check or half
  in the DP, convex corners held in the DP (section 16's rule) or in F's
  check, the symmetric DP's old rule, no convex sides, and the hull's
  bound ignored; and those of the taxels from the fingertip (the plan's
  section 26, 2026-10-26): the rectangle's zones read before its column
  cap, the filler band between rows unchecked or held over the lower
  row's whole run, phase 2 without the band's start and phase 3 without
  its own band, the tip share ignored or measured from the lead, the
  slack a quarter pitch or none, the full guard removed, one group across
  the exits, the displaced lead dropped, the proposal key without the
  tip-first flag, a full lead's window ignored; its round 2 (26.15): the
  lead's zero-cost tie dropped, ``tip_first: false`` taking the share or
  skipping the step, the reach after the corner count, the centred phases
  dropped, the tails' reach ignored, the peel fallback removed or on the
  floor only; and its round 3c (26.16: reach first, CAD mode without
  rectangles): the pass dropping the lead's ties short of the tip-first
  field or stopping at its reach, a fit taking shape rectangle, the
  generic template or a rectangle preference silently, and the map
  refusing a saved placement that names them (the tip-first rectangles'
  three and round 2's tip-zone guard, tie-break, rectangle floor and
  column guard mutants retired with what they mutated, and with them
  P4's shape fill on the generic template, the browser's Field shape and
  Containment on the Rectangular board rules and the CAD fit's shape per
  pitch); and those of round 3c's review (26.17): the lead proposed
  beside its zero-cost tie, a tie peeled under the lead's taxels kept in
  its place, the displaced field's rank only when proposed itself, the
  taxels given counted from the lead and the map taking any value of the
  removed options; and those of the user's decision of 2026-10-27 (26.17:
  symmetric faces take a symmetric sensor): a symmetric field leading only
  within 3 % again and a symmetric group's tip share measured from every
  field; and round 3c's review's test gaps: T0 without its p / 8 slack, T0
  of exactly the lead's taxels and the pass's floor only at the farthest
  reach; and those of round 4's review (26.18): only the first exit of the
  fit without the caps searched on its own under them, those exits in their
  own order or all searched before the first field is built, a symmetric
  group's tip pass on the quarter row phases only and its slack a whole
  eighth phase, the taxels given counted from the share's M, the map taking
  on the generic template what a fit then refused, a tip-first tie taking
  the lead's place peeled under its taxels, the tie's peel check on a
  tip-first tie and a tie's equal peel refused (the verifier's MU4, MU19
  and MU13).  The ``BORDER`` group holds the
  ``S/`` mutants of CAD mode's border of the taxels (docs/CAD_BORDER.md,
  2026-10-25): the border ignored in the field fit's lattice, the map's
  ``taxels_inside_border`` never failing, and ``base.border_edge`` taken
  as the next edge.  The ``EASYEDA`` group holds the ``X/easyeda-`` mutants
  of the EasyEDA Pro projects (exporters/easyeda_pro.py,
  docs/EASYEDA_EXPORT.md, 2026-10-25): the stiffener's material name and a
  hard-coded thickness, a pad's net dropped, the outline and the coverlay
  on the wrong layers, FPC mode off, the pads' own mask openings, the
  track-to-pad rule without the electrodes, the rules rounded instead of
  floored, EasyEDA's element numbering off by one, a deflated project, the
  schematic channel broken, the routed cutouts dropped, the HTTP route and
  the web button, and the comparison tool's even-odd outline fill.

A mutant may be marked ``expect="survive"`` with the reason (an equivalent
change, or behaviour outside the stdlib suite); every other survivor is a
test gap.  A control mutant may name the only tests allowed to kill it
(``killers``); a kill by any other test is a false alarm.  Each mutant's
suite runs with ``FPC_MUTANT=<id>`` in its environment, so the suite's own
check that every catalogue edit applies skips itself in that copy.  This
script is a development tool: it lives outside ``tests/`` and is never
collected by ``unittest discover``.

Usage::

    python3 tools/mutation_check.py                 # every mutant, parallel
    python3 tools/mutation_check.py --list          # catalogue only
    python3 tools/mutation_check.py --check         # do all edits still apply?
    python3 tools/mutation_check.py --only audit/ T/chirality --jobs 8 --json out.json

Exit status: 0 when the baseline passes and every mutant not marked
``survive`` is killed; 1 when a mutant survives unexpectedly; 2 when the
baseline fails or an edit no longer applies (the catalogue needs updating).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple, Sequence

PROJECT = Path(__file__).resolve().parents[1]
WORKFLOW = PROJECT.parent / ".github" / "workflows" / "fpc-agentic-customization.yml"
# Seconds a mutant's suite run may take before it counts as a kill (--timeout).  One run of the whole suite took 670 to
# 1900 s on the development host on 2026-11-06, by its load (the baseline 1393 s), and up to about 1700 s on a GitHub
# runner, so the 900 s of before read every mutant KILLED by its timeout; 5400 s leaves room for a loaded host
# (tools/README.md).
SUITE_TIMEOUT = 5400.0
CORE = "engine/core.py"
LAYOUT = "engine/layout.py"
DRC = "engine/drc.py"
GEOMETRY = "engine/geometry.py"
PROFILE_PY = "engine/profile.py"
SCHEMA = "engine/schema.py"
PROFILE = "profiles/jlc_fpc_standard_v1.json"
GERBER = "exporters/direct_gerber.py"
IPC = "exporters/ipc356.py"
APP = "app.py"
CLI = "cli.py"
WEB = "web/app.js"


class Mutant(NamedTuple):
    id: str
    origin: str
    description: str
    edits: tuple  # ((relative path, old text, new text), ...); each old text must occur exactly once
    expect: str = "killed"
    reason: str = ""
    killers: tuple = ()  # test-name prefixes; when set, no other test may fail


def m(id: str, origin: str, description: str, *edits: tuple, expect: str = "killed", reason: str = "", killers: tuple = ()) -> Mutant:
    return Mutant(id, origin, description, tuple(edits), expect, reason, tuple(killers))


# --------------------------------------------------------------------------
# The audit's mutant set (H4), re-expressed for the current code.
# --------------------------------------------------------------------------

AUDIT = (
    m("audit/a_rev", "audit a (C1)", "pads written with lower-left semantics again (the original C1 defect)",
      (GERBER, "        lines.extend(_region(rect_corners(rectangle)))\n",
       '        lines.extend(_region(rect_corners(dict(rectangle, anchor="lower_left"))))\n')),
    m("audit/b", "audit b", "the model stores each contact's lower-left corner while it is read as its centre",
      (GEOMETRY, '    if anchor == "center":\n        x, y = (x0 + x1) / 2, (y0 + y1) / 2\n',
       '    if anchor == "center":\n        x, y = x0, y0\n')),
    m("audit/c", "audit c", "coverlay expansion negated (openings shrink instead of grow)",
      (LAYOUT, "    expansion = rules.expansion\n", "    expansion = -rules.expansion\n")),
    m("audit/d", "audit d", "route-to-route clearance violations raise no E_ROUTE_CLEARANCE",
      (DRC, '    "route_route_clearance": ("E_ROUTE_CLEARANCE", _ROUTES),\n', "")),
    m("audit/e", "audit e (H3)", "copper-to-edge rule 0 in the profile",
      (PROFILE, '"copper_to_edge_mm": 0.3,', '"copper_to_edge_mm": 0.0,')),
    m("audit/e2", "audit e (H3)", "copper-to-edge rule and the JLC capability both lowered to 0.2 mm (a consistent profile)",
      (PROFILE, '"copper_to_edge_mm": 0.3,', '"copper_to_edge_mm": 0.2,'),
      (PROFILE, '"copper_to_board_edge_mm": 0.3,', '"copper_to_board_edge_mm": 0.2,')),
    m("audit/f1", "audit f1", "quarter turn (right) is a mirror [y, x] instead of a rotation",
      (GEOMETRY, "    if turns == 1:\n        return [-y, x]\n", "    if turns == 1:\n        return [y, x]\n")),
    m("audit/f2", "audit f2", "quarter turn (right) rotates the wrong way: right behaves as left",
      (GEOMETRY, "    if turns == 1:\n        return [-y, x]\n", "    if turns == 1:\n        return [y, -x]\n")),
    m("audit/g", "audit g", "the Column board is never rotated or normalised to the origin",
      (CORE, '    apply_tail_side(column_board, design["tail"]["column_side"])\n', "    pass  # mutant\n")),
    m("audit/h", "audit h", "physical top/bottom tail lengths swapped between the roles",
      (LAYOUT, '    physical_side = "top" if design["role_mapping"]["top"] == role else "bottom"\n',
       '    physical_side = "bottom" if design["role_mapping"]["top"] == role else "top"\n')),
    m("audit/i", "audit i", "GTS written without any opening",
      (GERBER, '    for opening in board["layers"]["top_coverlay_openings"]:\n        lines.extend(_region(rect_corners(opening)))\n',
       "    for opening in []:\n        lines.extend(_region(rect_corners(opening)))\n")),
    m("audit/j", "audit j", "jlcpcb.json stiffener thickness hard-coded to 0.1",
      (GERBER, '                "thickness": group["thickness"],\n', '                "thickness": "0.1",\n')),
    m("audit/k", "audit k", "routed cutouts (the slot) missing from the GKO, writer and read-back alike",
      (GERBER, '    return [board["outline"]["points"], *board["outline"].get("cutouts", [])]\n',
       '    return [board["outline"]["points"]]\n')),
    m("audit/l", "audit l", "channel-order mapping inverted",
      (LAYOUT, '    return position if order == "ascending" else pins - position + 1\n',
       '    return pins - position + 1 if order == "ascending" else position\n')),
    m("audit/m1", "audit m1", "every electrode moved 0.5 mm toward an outline edge (Row +Y, Column -X)",
      (LAYOUT, '"row_electrode", (electrode_left, center_y - row_width / 2, electrode_right, center_y + row_width / 2)',
       '"row_electrode", (electrode_left, center_y - row_width / 2 + 0.5, electrode_right, center_y + row_width / 2 + 0.5)'),
      (LAYOUT, '"column_electrode", (middle - half, electrode_bottom, middle + half, electrode_top)',
       '"column_electrode", (middle - half - 0.5, electrode_bottom, middle + half - 0.5, electrode_top)')),
    m("audit/m2", "audit m2", "Column electrodes moved +0.5 mm in Y (route end leaves the electrode: open circuit)",
      (LAYOUT, '"column_electrode", (middle - half, electrode_bottom, middle + half, electrode_top)',
       '"column_electrode", (middle - half, electrode_bottom + 0.5, middle + half, electrode_top + 0.5)')),
    m("audit/n", "audit n", "route-to-edge violations raise no E_ROUTE_EDGE_CLEARANCE",
      (DRC, '    "route_to_outline": ("E_ROUTE_EDGE_CLEARANCE", _ROUTES),\n', "")),
    m("audit/o", "audit o", "copper outside the outline raises no E_COPPER_OUTLINE",
      (DRC, '    "copper_inside_outline": ("E_COPPER_OUTLINE", "outline.points"),\n', "")),
    m("audit/p", "audit p", "export gate on ok removed",
      (GERBER, '    if result.get("ok") is not True:\n        raise ExportError("Direct Gerber export is blocked because design validation did not pass.")\n',
       "    pass\n")),
    m("audit/p2", "audit p2", "export gates on ok and on geometry_valid removed",
      (GERBER, '    if result.get("ok") is not True:\n        raise ExportError("Direct Gerber export is blocked because design validation did not pass.")\n',
       "    pass\n"),
      (GERBER, '    if manifest.get("geometry_valid") is not True:\n        raise ExportError("Direct Gerber export is blocked because geometry is not valid.")\n',
       "    pass\n")),
    m("audit/q", "audit q", "ZIP member timestamps from the wall clock (non-deterministic)",
      (GERBER, "            info = ZipInfo(filename=name, date_time=_ZIP_TIMESTAMP)\n",
       '            info = ZipInfo(filename=name, date_time=__import__("time").localtime()[:6])\n')),
    m("audit/t", "audit t", "half turn (top) is a mirror [x, -y] instead of a rotation: right tail side, wrong chirality",
      (GEOMETRY, "    if turns == 2:\n        return [-x, -y]\n", "    if turns == 2:\n        return [x, -y]\n")),
    m("audit/u", "audit u", "SVG preview omits the connector pads",
      (CORE, "{routes}{electrodes}{pads}{slots}{_pin1_marker(board)}", "{routes}{electrodes}{slots}{_pin1_marker(board)}")),
    m("audit/v", "audit v", "static path containment check removed (directory traversal)",
      (APP, "            found = WEB_ROOT.resolve() in candidate.parents and candidate.is_file()\n",
       "            found = candidate.is_file()\n")),
    m("audit/w", "audit w", "route clearance-violation pair counter disabled",
      (DRC, '                route_pair["violations"] += 1\n', '                route_pair["violations"] += 0\n')),
    m("audit/x", "audit x", "a narrow two-lane fan-out drops the minimum slot (the audit removed the E_DUAL_LANE_WIDTH check; "
      "since 2026-10-15 such a fan-out spreads wider than the body instead, keeping the slot)",
      (LAYOUT, "        slot_width = max(min(rules.slot_width, available), rules.min_slot_width)\n",
       "        slot_width = min(rules.slot_width, available)\n")),
    m("audit/aa", "audit aa", "top and bottom Gerber ZIPs swapped",
      (GERBER, '        board = build["boards_by_side"][side]\n        groups = build',
       '        board = build["boards_by_side"]["bottom" if side == "top" else "top"]\n        groups = build')),
    m("audit/bb", "audit bb", "the contact window treats contact centres as lower-left corners (misregistered opening)",
      (LAYOUT, "    contact_boxes = [rect_bounds(pad) for pad in pads]\n",
       '    contact_boxes = [rect_bounds(dict(pad, anchor="lower_left")) for pad in pads]\n')),
    m("audit/cc", "audit cc", "design digest is a constant (build identity ignores the design)",
      (CORE, "    design_sha256 = _sha256(_canonical_json(design))\n", '    design_sha256 = _sha256("constant")\n')),
    m("audit/dd", "audit dd", "copper-to-slot violations raise no E_COPPER_CUTOUT_CLEARANCE",
      (DRC, '    "copper_to_cutout": ("E_COPPER_CUTOUT_CLEARANCE", "outline.cutouts"),\n', "")),
    m("audit/ee", "audit ee", "fan-out outline envelope shrunk onto the copper (no copper-to-edge allowance)",
      (LAYOUT, "    envelope = max(trace_width, rules.finger_width) / 2 + rules.copper_to_edge + rules.offset_allowance\n",
       "    envelope = max(trace_width, rules.finger_width) / 2 + rules.offset_allowance\n")),
    m("audit/ff", "audit ff", "route-space rule raised to 0.3 mm (the audit's Row rule 0.246 -> 0.3; since 2026-10-15 the "
      "rule is the design's trace space, which the bundle and the contact-pitch routes now violate)",
      (DRC, "    route_rule = trace_space\n", "    route_rule = max(trace_space, 0.3)\n")),
    m("audit/gg", "audit gg", "Gerber coordinates scaled by 1e5 instead of 1e6 (FSLAX46: geometry 10x too small)",
      (GERBER, "    scaled = int(round(float(value) * 1_000_000))\n", "    scaled = int(round(float(value) * 100_000))\n")),
    m("audit/hh", "audit hh", "jlcpcb.json mil conversion uses 25.4 per mm, writer and read-back alike",
      (GERBER, "_MILS_PER_MM = 39.37007874015748\n", "_MILS_PER_MM = 25.4\n")),
    m("audit/jj", "audit jj", "GKO contours not closed (last segment omitted)",
      (GERBER, "        lines.extend(_stroke([*points, points[0]]))\n", "        lines.extend(_stroke(list(points)))\n")),
    m("audit/ll", "audit ll", "route aperture written as the radius instead of the diameter",
      (GERBER, '    lines.extend(f"%ADD{aperture_codes[width]}C,{width}*%" for width in widths)\n',
       '    lines.extend(f"%ADD{aperture_codes[width]}C,{float(width) / 2:.6f}*%" for width in widths)\n')),
    m("audit/mm", "audit mm", "stiffener layer covers the whole board outline",
      (GERBER, '        lines.extend(_region(board["layers"]["bottom_stiffener"][index]["points"]))\n',
       '        lines.extend(_region(board["outline"]["points"]))\n')),
    # Extras written while fixing C1 (fix-c1/run_audit_mutants.py and mutate.py).
    m("audit/X_route_open", "C1 extra", "route strokes start at their second vertex (contact end dropped)",
      (GERBER, '        lines.extend(_stroke(route["points"]))\n', '        lines.extend(_stroke([route["points"][1], *route["points"][1:]]))\n')),
    m("audit/X_elec_centred", "C1 extra", "electrodes written with centre semantics (mirror image of C1)",
      (GERBER, "        lines.extend(_region(rect_corners(rectangle)))\n",
       '        lines.extend(_region(rect_corners(rectangle if rectangle["anchor"] == "center" else dict(rectangle, anchor="center"))))\n')),
    m("audit/X_elec_shift", "C1 extra", "emitted electrodes shifted +0.5 mm in X (GTL only)",
      (GERBER, "        lines.extend(_region(rect_corners(rectangle)))\n",
       '        lines.extend(_region(rect_corners(rectangle if rectangle["anchor"] == "center" else dict(rectangle, x=rectangle["x"] + 0.5))))\n')),
    m("audit/X_gts_elec_shift", "C1 extra", "GTS electrode openings shifted +0.5 mm in X (contact window untouched)",
      (GERBER, "        lines.extend(_region(rect_corners(opening)))\n",
       '        lines.extend(_region(rect_corners(opening if opening["kind"] == "connector_contact_opening" else dict(opening, x=opening["x"] + 0.5))))\n')),
    m("audit/X_pad_y_shift", "C1 extra", "emitted contacts shifted 0.1 mm along +Y (still touching their routes)",
      (GERBER, "        lines.extend(_region(rect_corners(rectangle)))\n",
       '        lines.extend(_region(rect_corners(rectangle if rectangle["anchor"] != "center" else dict(rectangle, y=rectangle["y"] + 0.1))))\n')),
    m("audit/X_engine_pad_and_route", "C1 extra", "contacts and their route ends moved 0.25 mm toward the tip (model and GTL agree)",
      (LAYOUT, "    center_y = tip + rules.tip_clearance + rules.contact_length / 2\n",
       "    center_y = tip + rules.tip_clearance - 0.25 + rules.contact_length / 2\n"),
      (LAYOUT, "    contact_top = tip + rules.tip_clearance + rules.contact_length\n    electrode_left",
       "    contact_top = tip + rules.tip_clearance - 0.25 + rules.contact_length\n    electrode_left"),
      (LAYOUT, "    contact_top = tip + rules.tip_clearance + rules.contact_length\n    electrode_bottom",
       "    contact_top = tip + rules.tip_clearance - 0.25 + rules.contact_length\n    electrode_bottom")),
    m("audit/X_pad_bowtie", "C1 extra", "contact regions written as bow ties (corner order swapped)",
      (GERBER, "        lines.extend(_region(rect_corners(rectangle)))\n",
       '        lines.extend(_region((lambda c: [c[0], c[2], c[1], c[3]])(rect_corners(rectangle)) if rectangle["anchor"] == "center" else rect_corners(rectangle)))\n')),
    m("audit/X_pads_clear_polarity", "C1 extra", "contacts written with clear polarity (%LPC*%)",
      (GERBER, "    for rectangle in [*copper[\"electrodes\"], *copper[\"pads\"]]:\n",
       "    lines.append(\"%LPC*%\")\n    for rectangle in [*copper[\"electrodes\"], *copper[\"pads\"]]:\n")),
    m("audit/X_row_pads_sideways", "C1 extra", "contacts shifted 0.02 mm sideways in the model (routes unchanged)",
      (LAYOUT, '        center_x = plan["tail_x"] + rules.side_offset + position * rules.pitch\n',
       '        center_x = plan["tail_x"] + rules.side_offset + position * rules.pitch + 0.02\n')),
    m("audit/X_pads_first", "C1 extra (control)", "identical artwork in another region order, writer and read-back alike: "
      "only the golden archive digests (the golden test and the digest table of PHASE2) may notice",
      (GERBER, "    for rectangle in [*copper[\"electrodes\"], *copper[\"pads\"]]:\n",
       "    for rectangle in [*copper[\"pads\"], *copper[\"electrodes\"]]:\n"),
      (GERBER, '    _same_regions(_GTL, gtl["regions"], [_corners(rect) for rect in [*copper["electrodes"], *copper["pads"]]])\n',
       '    _same_regions(_GTL, gtl["regions"], [_corners(rect) for rect in [*copper["pads"], *copper["electrodes"]]])\n'),
      killers=("test_golden_default.", "test_docs_consistency.ExportDocumentTests.test_determinism_table_matches_the_default_archives")),
)

# --------------------------------------------------------------------------
# Stage E: engine geometry and whole-board DRC.
# --------------------------------------------------------------------------

ENGINE = (
    m("E/fanout-spread-size", "fan-out spread (2026-10-15)", "the size pre-check leaves out a two-lane fan-out that spreads beyond the body",
      (LAYOUT, "    min_x = min(body_left, tail_x, hull_left)\n", "    min_x = min(body_left, tail_x)\n")),
    m("E/C2-margin", "C2", "no board margin below the Column taxel field",
      (LAYOUT, "    active_y = body_bottom + margin\n", "    active_y = body_bottom\n")),
    m("E/C3-width", "C3", "old tail width N*0.5 + 1.3 mm",
      (LAYOUT, "    return (pins - 1) * rules.pitch + 2 * rules.side_offset\n", "    return pins * rules.pitch + 1.3\n")),
    m("E/C3-contacts", "C3", "old 1.4 mm contacts (profile)",
      (PROFILE, '"contact_length_mm": 4.0,', '"contact_length_mm": 1.4,')),
    m("E/C3-row-pins", "C3", "connector.row_pins ignored (tail sized for the channel count)",
      (LAYOUT, '    return channels if value is None else int(value)\n', '    return channels\n')),
    m("E/H1-entry", "H1", "fixed 16 mm transitions: every diagonal drops 16 mm whatever its displacement (no longer parallel)",
      (LAYOUT, "            levels = [(route, rank * stagger, abs(shifts[route]) * cot) for rank, route in enumerate(run)]\n",
       "            levels = [(route, rank * stagger, 16.0) for rank, route in enumerate(run)]\n")),
    m("E/H5-electrode-route", "H5", "electrode-route clearance never fails",
      (DRC, '        ("electrode", "route"): ("electrode_route_clearance", route_rule),', '        ("electrode", "route"): ("electrode_route_clearance", -1.0),')),
    m("E/M1-stiffener", "M1", "stiffener spans the whole tail",
      (LAYOUT, "    top = tip + rules.stiffener_length\n", '    top = plan["tail_top"]\n')),
    m("E/M2-hull", "M2", "outline hull not seeded with the tail sides (notch at the shoulder)",
      (LAYOUT, "    current = start\n    answer = [[start, points[0][1]]]\n", "    current = points[0][0]\n    answer = [[current, points[0][1]]]\n")),
    m("E/M8-offset", "M8", "vertex-normal offset again (no round joins on the convex side)",
      (GEOMETRY, "        outer = turn < 0 if left else turn > 0\n", "        outer = False\n")),
    m("E/M9-width", "M9", "no minimum electrode width at validation",
      (CORE, "        elif size + _EPSILON < minimum_width:\n", "        elif False:\n")),
    m("E/M9-size", "M9", "board-size feasibility check removed",
      (LAYOUT, "        if _fits(plan, limits):\n            continue\n", "        continue\n")),
    m("E/M11-anchor", "M11", "centre anchors read as lower-left by every consumer",
      (GEOMETRY, '    if anchor == "center":\n        return (x - width / 2, y - height / 2, x + width / 2, y + height / 2)\n',
       '    if anchor == "center":\n        return (x, y, x + width, y + height)\n')),
    m("E/L4-epsilon", "L4", "0.5 um DRC tolerance instead of 1 nm (profile)",
      (PROFILE, '"numeric_epsilon_mm": 0.000001', '"numeric_epsilon_mm": 0.0005')),
    m("E/L5-deck", "L5", "single-lane bundle at a fixed 1.2 mm pitch (the old deck cap; wider than a fine-pitch field)",
      (LAYOUT, "        first = round6((centers[0] + centers[-1]) / 2 - (columns - 1) * bundle_pitch / 2)\n"
               "        decks = [round6(first + index * bundle_pitch) for index in range(columns)]\n",
       "        first = round6((centers[0] + centers[-1]) / 2 - (columns - 1) * 1.2 / 2)\n"
       "        decks = [round6(first + index * 1.2) for index in range(columns)]\n")),
    m("E/L6-merge", "L6", "coverlay windows never merge",
      (LAYOUT, "    if bridges and min(bridges) < rules.min_bridge - _FLOAT_NOISE_MM:\n", "    if False:\n")),
    m("E/L7-overhang", "L7", "Row electrodes do not overhang the taxel field",
      (LAYOUT, "    electrode_left = active_x - rules.overhang\n    electrode_right = active_x + active_width + rules.overhang\n",
       "    electrode_left = active_x\n    electrode_right = active_x + active_width\n")),
    m("E/I5-pruning", "I5", "pair checks pruned against the running minimum (inexact counters)",
      (DRC, "        gap = first.gap(second)\n        checks[name].add(",
       "        gap = first.gap(second)\n        if checks[name].measured is not None and gap > checks[name].measured:\n            continue\n        checks[name].add(")),
    m("E/parallel-sides", "VERIFY-GEO-1", "quarter-turn mixed tail sides accepted at validation",
      (CORE, '    if len(sides) == 2 and (TAIL_TURNS[sides["row_side"]] - TAIL_TURNS[sides["column_side"]]) % 2:\n', "    if False:\n")),
    m("E/field-path", "H1/D3", "DRC field paths name the role (boards.columns.*) again",
      (DRC, '{"code": code, "field": f"boards.{key}.{part}"', '{"code": code, "field": f"boards.{role}.{part}"')),
    m("E/active-margin", "D2", "active-field margin never checked",
      (DRC, '    margin_check = _Check("active_field_margin", rules.margin)\n', '    margin_check = _Check("active_field_margin", None)\n')),
    m("E/stiffener-zone", "D1", "stiffener zone never checked",
      (DRC, '    zone.add(deviation, "stiffener", rules.epsilon)\n', '    zone.add(0.0, "stiffener", rules.epsilon)\n')),
    m("E/stiffener-end", "M1 review F4", "stiffener end clearance measured to the nominal tail root",
      (DRC, '    end.add(straight, "stiffener", rules.epsilon)\n',
       '    end.add(max(along(tail_box[axis]), along(tail_box[axis + 2])) - finish, "stiffener", rules.epsilon)\n')),
    m("E/grid-always", "D11", "registration grid deviation always 0",
      (DRC, "    width = size[across] - (count - 1) * pitch\n    worst = 0.0\n", "    return 0.0\n")),
    m("E/side-offset", "D1", "outer-contact side offsets not checked",
      (DRC, "    worst = max(worst, abs(centers[0] - low - rules.side_offset), abs(high - centers[-1] - rules.side_offset))\n", "")),
    m("E/fold-back", "D11", "outline fold-backs not counted",
      (DRC, "    hits = sum(1 for _, turn in _ring_turns(points) if abs(turn) >= math.pi - 1e-9)\n", "    hits = 0\n")),
    m("E/exposure", "D7", "a contact without any opening is not an exposure failure",
      (DRC, '            exposure.fail(feature["net"])  # no opening of its net at all\n', "            pass\n")),
    m("E/connectivity-nc", "D11", "NC contacts may carry routes or electrodes",
      (DRC, "            if net_routes or net_electrodes or len(net_pads) != 1:\n", "            if len(net_pads) != 1:\n")),
    m("E/connectivity-end", "D11", "routes need not end on their electrode",
      (DRC, "            or point_box_distance(fanout[-1], rect_bounds(net_electrodes[0])) > epsilon\n", "")),
    m("E/F1-tail-grid", "review F1", "tail position not on the layout grid",
      (LAYOUT, "    tail_x = round6((body_width - width_of_tail) / 2)\n", "    tail_x = (body_width - width_of_tail) / 2\n")),
    m("E/F1-inputs", "review F1", "design inputs not taken on the layout grid",
      (LAYOUT, '        round6(matrix["pitch_x_mm"]),\n        round6(matrix["pitch_y_mm"]),\n',
       '        float(matrix["pitch_x_mm"]),\n        float(matrix["pitch_y_mm"]),\n'),
      expect="survive", reason="equivalent: generate_design canonicalises every number on the 1e-6 grid before the layout "
      "(stage A), so this second rounding is redundant; 300 random full-precision designs gave byte-identical results"),
    m("E/F1-heights", "review F1", "the fan-out's transition heights (the bends where a diagonal meets its route's own column) off the layout grid",
      (LAYOUT, "                    answer[route] = (ceil6(bundle_y + drop), bundle_y)\n", "                    answer[route] = (bundle_y + drop, bundle_y)\n"),
      (LAYOUT, "                    answer[route] = (bundle_y, floor6(bundle_y - drop))\n", "                    answer[route] = (bundle_y, bundle_y - drop)\n")),
    m("E/F2-reach", "review F2", "fillet search limited to the adjacent edges",
      (GEOMETRY, "_FILLET_REACH_RADII = 4.0\n", "_FILLET_REACH_RADII = 0.0\n")),
    m("E/F2-radius-rule", "review F2", "effective fillet radius rule removed",
      (DRC, "            fillet.add(radius, [name, [round6(vertex[0]), round6(vertex[1])]], epsilon)\n", "            pass\n")),
    m("E/F2-runs", "review F2", "concave runs not split at long edges",
      (DRC, '    fillet = _Check("concave_fillet_radius", rules.fillet_radius * math.cos(rules.arc_step / 2))\n'
            "    longest_step = 2 * rules.fillet_radius * math.sin(rules.arc_step / 2) + _ARC_CHORD_SLACK_MM\n",
       '    fillet = _Check("concave_fillet_radius", rules.fillet_radius * math.cos(rules.arc_step / 2))\n    longest_step = 1e9\n')),
    m("E/F3-field", "review F3", "grid mismatch reported at tail.column_side",
      (DRC, '                f"boards.{key}.layers.top_copper.electrodes",\n', '                "tail.column_side",\n')),
    m("E/F5-bound", "review F5", "electrode-gap bound rounded to nearest",
      (CORE, '                    f"{floor4(pitch - gap):.4f} mm.",\n', '                    f"{pitch - gap:.4f} mm.",\n')),
    m("E/F6-gbsl", "review F6", "GBSL regions shifted 0.5 mm, writer and read-back alike",
      (GERBER, '        lines.extend(_region(board["layers"]["bottom_stiffener"][index]["points"]))\n',
       '        lines.extend(_region([[x + 0.5, y] for x, y in board["layers"]["bottom_stiffener"][index]["points"]]))\n'),
      (GERBER, '        _same_regions(group["gerber"], layer["regions"], [stiffeners[index]["points"] for index in group["indices"]])\n',
       '        _same_regions(group["gerber"], layer["regions"], [[[x + 0.5, y] for x, y in stiffeners[index]["points"]] for index in group["indices"]])\n')),
    m("E/F7-nc-pins", "review F7", "NC pins numbered after the channels (not monotonic along the row)",
      (LAYOUT, '        pin = _pin_for_position(position + 1, plan["pins"], order)\n',
       '        pin = _pin_for_position(position + 1, len(nets), order) if position < len(nets) else position + 1\n')),
    m("E/body-side", "D5", "body sides never moved for fillet room (steps narrower than one fillet radius remain)",
      (LAYOUT, "    step = (side - hull) * outward\n", "    return side\n    step = (side - hull) * outward\n")),
    m("E/body-side-snap", "D5", "a body side just inside the tail or envelope below it is not made flush",
      (LAYOUT, "    if -radius < step < -1e-9:\n        return snap(hull)\n", "")),
    m("E/body-side-row", "D5", "the Row body side is never moved (a narrow step to the tail remains)",
      (LAYOUT, "    body_width = _body_side(field_right, width_of_tail, 1.0, rules.fillet_radius)\n",
       "    body_width = field_right\n")),
    m("E/bundle-pitch", "T-D3/T-D4", "bundles run 0.01 mm wider than trace width + space (still clean, but not the design's pitch)",
      (LAYOUT, "    return width, space, round6(width + space)\n", "    return width, space, round6(width + space + 0.01)\n")),
    m("E/bend-stagger", "T-D4", "bus bends without the stagger: neighbours turn at one height (diagonals closer than the pitch)",
      (LAYOUT, "            levels = [(route, rank * stagger, abs(shifts[route]) * cot) for rank, route in enumerate(run)]\n",
       "            levels = [(route, 0.0, abs(shifts[route]) * cot) for rank, route in enumerate(run)]\n")),
    m("E/stagger-side", "T-D4", "bus bends staggered the wrong way (falling toward the side the run moves to)",
      (LAYOUT, "            run = list(range(start, end + 1))[:: signs[start]]\n", "            run = list(range(start, end + 1))[:: -signs[start]]\n")),
    m("E/junction-drop", "T-D3", "the traces widen at the lowest bend, not below it (wide copper next to a bending neighbour)",
      (LAYOUT, "    return ceil6(max(0.0, (needed - rules.pitch * math.cos(angle)) / math.sin(angle)))\n", "    return 0.0\n")),
    m("E/junction-drop-mid", "T-D3 review", "the widening drop too short for bundle widths between 0.127 and 0.25 mm "
      "(the reviewer's MX1: a wide tail end within 0.246 mm of a neighbour's diagonal)",
      (LAYOUT, "    needed = rules.half_finger + trace_width / 2 + (rules.pitch - rules.finger_width) + _DIAGONAL_ALLOWANCE_MM\n",
       "    needed = rules.half_finger + trace_width / 2 + (rules.pitch - rules.finger_width) + _DIAGONAL_ALLOWANCE_MM\n"
       "    needed -= (trace_width - 0.127) / 2 if 0.127 < trace_width < 0.25 else 0.0\n")),
    m("E/bend-rounding", "T-D4 review", "the far bends of the diagonals rounded to the nearest grid value (short diagonals lean past the taper cap)",
      (LAYOUT, "                    answer[route] = (ceil6(bundle_y + drop), bundle_y)\n", "                    answer[route] = (round6(bundle_y + drop), bundle_y)\n"),
      (LAYOUT, "                    answer[route] = (bundle_y, floor6(bundle_y - drop))\n", "                    answer[route] = (bundle_y, round6(bundle_y - drop))\n")),
    m("E/junction-width", "T-D3", "the widening drop ignores the bundle trace width (too short for wide bundle traces)",
      (LAYOUT, "    needed = rules.half_finger + trace_width / 2 + (rules.pitch - rules.finger_width) + _DIAGONAL_ALLOWANCE_MM\n",
       "    needed = rules.half_finger + rules.pitch - rules.finger_width + _DIAGONAL_ALLOWANCE_MM\n")),
    m("E/envelope-width", "T-D5", "the outline envelope uses the bundle trace width, not the larger finger width",
      (LAYOUT, "    envelope = max(trace_width, rules.finger_width) / 2 + rules.copper_to_edge + rules.offset_allowance\n",
       "    envelope = trace_width / 2 + rules.copper_to_edge + rules.offset_allowance\n")),
    m("E/row-channel", "T-D6", "the Row channel keeps the old contact-pitch width (field position not from the bundle pitch)",
      (LAYOUT, "    channel_width = round6((rows - 1) * bundle_pitch + 2 * rules.side_offset)\n",
       "    channel_width = round6((rows - 1) * rules.pitch + 2 * rules.side_offset)\n")),
    m("E/row-expansion-margin", "T-D6", "the Row expansion reaches up to the active field (no active-field margin below the field)",
      (LAYOUT, "    active_y = round6(expansion_top + rules.margin)\n", "    active_y = round6(max(expansion_top, rules.margin))\n")),
    m("E/route-rule", "T-D7", "the route clearance rule is the JLC minimum, not the design's trace space",
      (DRC, "    route_rule = trace_space\n", "    route_rule = rules.min_trace_space\n")),
    m("E/finger-section-rule", "T-D3/T-D7 review", "route pairs with a tail piece held to the trace space only (no finger-section spacing in the DRC)",
      (DRC, "    finger_rule = max(route_rule, rules.pitch - rules.finger_width)\n", "    finger_rule = route_rule\n")),
    m("E/finger-section-pairs", "T-D3/T-D7 review", "only tail-to-tail pairs keep the finger-section spacing (not a tail end beside another net's fan-out piece)",
      (DRC, '        finger = kinds == ("route", "route") and "tail" in (first.piece, second.piece)\n',
       '        finger = kinds == ("route", "route") and first.piece == second.piece == "tail"\n')),
    m("E/route-width", "T-D7", "route_width never measures a deviation",
      (DRC, '        check.add(abs(width - widths[route["segment"]]), where, rules.epsilon)\n', "        check.add(0.0, where, rules.epsilon)\n")),
    m("E/route-width-minimum", "T-D7", "route_width does not check the copper's fabrication minimum",
      (DRC, "        if width < rules.min_trace_width - rules.epsilon:\n            check.fail(where)\n", "")),
    m("E/route-width-code", "T-D7", "a failing route_width record raises no E_ROUTE_WIDTH",
      (DRC, '    "route_width": ("E_ROUTE_WIDTH", _ROUTES),\n', "")),
    m("E/copper-minimum", "T-D2/N4", "the 18 um copper's trace minimum (3.5 mil) applied to the ordered 1 oz copper",
      (PROFILE_PY, "        if abs(float(thickness) - copper) <= 1e-9:\n            return float(width), float(space)\n",
       "        return float(width), float(space)\n")),
    m("E/finger-spacing", "T-D2", "profile check of the finger-section spacing (contact pitch - finger width) removed",
      (PROFILE_PY, '        at_least("E_PROFILE_FAB_LIMIT", "routing.finger_trace_width_mm", pitch - finger, minimum_space, f"finger-section spacing, contact pitch less finger width ({copper_text})")\n', "")),
    m("E/size-advice", "D3", "no two-field board-size advice",
      (LAYOUT, "    # No single change is enough: lower two fields together, in step.\n", "    return found\n")),
)

# --------------------------------------------------------------------------
# Stage A: normalization, identity, schema, SVG, HTTP and CLI.
# --------------------------------------------------------------------------

API = (
    m("API/unknown-top", "H6", "unknown top-level keys silently ignored",
      (CORE, "            else:\n                unknown.append((None, key, value))\n", "            else:\n                pass\n")),
    m("API/unknown-nested", "H6", "unknown nested keys silently ignored",
      (CORE, "                    else:\n                        unknown.append((key, sub_key, sub_value))\n", "                    else:\n                        pass\n")),
    m("API/flat-wins", "H6", "flat aliases beat nested fields",
      (CORE, "        present = [source for source in (field, *_ALIAS_SOURCES[field]) if source in supplied]\n",
       "        present = [source for source in (*_ALIAS_SOURCES[field], field) if source in supplied]\n")),
    m("API/invalid-alias", "H6", "invalid enumerated alias values ignored",
      (CORE, "        if mapped[alias] is None:\n            allowed", "        if False:\n            allowed")),
    m("API/shadowed-alias", "H6 review R2", "an invalid alias shadowed by a nested field is not an error",
      (CORE, "        if mapped[alias] is None:\n            allowed",
       "        if mapped[alias] is None and not all(target in supplied for target in targets):\n            allowed")),
    m("API/no-shadow-warning", "D13", "no W_ALIAS_SHADOWED",
      (CORE, "            if mapped.get(loser, ()) is not None and not same_value(field, source_value(loser, field), value):\n", "            if False:\n")),
    m("API/schema-version", "L3", "missing schema_version not warned",
      (CORE, '        if "schema_version" not in supplied:\n', "        if False:\n")),
    m("API/name-strip", "L3", "project_name length checked before trimming",
      (CORE, "    elif len(name.strip()) > name_limit:\n", "    elif len(name) > name_limit:\n")),
    m("API/integral-float", "L3", "integral floats stay floats",
      (CORE, "        if value.is_integer() and abs(value) <= MAX_JSON_INTEGER:\n            return int(value), None\n",
       "        if False:\n            return int(value), None\n")),
    m("API/grid-round", "D14", "numbers canonicalised to 5 decimals instead of the layout grid",
      (CORE, "            value = round6(value)  # the layout grid itself", "            value = round(value, 5)  # the layout grid itself")),
    m("API/profile-digest", "M6", "profile digest left out of the build hash",
      (CORE, '_canonical_json({"design_sha256": design_sha256, "profile_sha256": profile_sha256, **versions})',
       '_canonical_json({"design_sha256": design_sha256, **versions})')),
    m("API/exporter-version", "M6", "exporter version left out of the build hash",
      (CORE, '_canonical_json({"design_sha256": design_sha256, "profile_sha256": profile_sha256, **versions})',
       '_canonical_json({"design_sha256": design_sha256, "profile_sha256": profile_sha256, "generator": GENERATOR_VERSION})')),
    m("API/slug-fallback", "M6", "non-ASCII names collapse onto one slug",
      (CORE, '    return "tactile-fpc-" + hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()[:8]\n', '    return "tactile-fpc"\n')),
    m("API/request-warnings", "D14", "request warnings counted in the manifest",
      (CORE, '    design_warnings = [issue for issue in validation["warnings"] if issue["code"] not in REQUEST_WARNING_CODES]\n',
       '    design_warnings = list(validation["warnings"])\n')),
    m("API/cache-key", "L11 review R1", "build cache keyed by the design hash only",
      (CORE, 'cache.fetch(identity["build_sha256"], build)', 'cache.fetch(identity["design_sha256"], build)')),
    m("API/compact-layers", "D15", "compact view keeps the layers",
      (CORE, 'keys = ("id", "role", "physical_side", "units", "tail", "grid_registration", "metrics", "verification")',
       'keys = ("id", "role", "physical_side", "units", "tail", "grid_registration", "metrics", "verification", "layers")')),
    m("API/full-derived", "D15", "full view repeats derived_layout",
      (CORE, '        return {key: value for key, value in result.items() if key != "derived_layout"}\n', "        return dict(result)\n")),
    m("API/svg-flip", "H2", "SVG drawn without the Y flip (mirror of the Gerber)",
      (CORE, 'f\'<g transform="matrix(1 0 0 -1 0 {_svg_number(flip)})">\'', "f'<g transform=\"matrix(1 0 0 1 0 0)\">'")),
    m("API/active-region", "D18", "data-active-region not flipped",
      (CORE, '    active_region = (active["x"], flip - active["y"] - active["height"], active["width"], active["height"])\n',
       '    active_region = (active["x"], active["y"], active["width"], active["height"])\n')),
    m("API/pin1-marker", "D18", "pin-1 marker drawn at pin 2",
      (CORE, 'if pad.get("pin") == 1), None)', 'if pad.get("pin") == 2), None)')),
    m("API/label-fit", "H2 review", "view label not fitted to narrow boards",
      (CORE, "    label_size = min(label_size, (width + _SVG_PADDING_MM)", "    label_size = max(label_size, (width + _SVG_PADDING_MM)")),
    m("API/nan", "L1", "NaN accepted by the strict JSON reader",
      (SCHEMA, "parse_constant=_reject_constant, ", "")),
    m("API/duplicate-keys", "L1", "duplicate JSON keys accepted",
      (SCHEMA, ", object_pairs_hook=_unique_keys", "")),
    m("API/schema-open", "M14", "schema sections allow unknown keys",
      (SCHEMA, 'properties.setdefault(section, {"type": "object", "additionalProperties": False, "properties": {}})',
       'properties.setdefault(section, {"type": "object", "properties": {}})')),
    m("API/catalogue", "M14", "issue catalogue misses a DRC code",
      (SCHEMA, '    "E_NECK_WIDTH": ("drc", "The board is narrower than the tail between tail and body."),\n', "")),
    m("API/name-pattern", "M14 review", "schema name pattern accepts control characters",
      (SCHEMA, "pattern=PROJECT_NAME_PATTERN)", 'pattern="\\\\S")')),
    m("API/host-allow-list", "L2", "Host allow-list off",
      (APP, "        if name is not None and not self.server.host_allowed(name):\n", "        if False:\n")),
    m("API/configured-host", "L2 final review", "the configured --host is left out of the Host allow-list",
      (APP, "frozenset({*LOOPBACK_HOSTS, *bound, *self.extra_hosts})", "frozenset({*LOOPBACK_HOSTS, *self.extra_hosts})")),
    m("API/host-canonical", "L2 follow-up check", "the Host name is compared as the client wrote it",
      (APP, "        name = _bind_host_name(name)  # an IP literal in one notation, however the client wrote it\n", "")),
    m("API/allow-host-suffix", "L2 final review", "an --allow-host domain matches any name that ends with it, not only its subdomains",
      (APP, 'name.endswith("." + domain)', "name.endswith(domain)")),
    m("API/origin-any-https", "L2 final review", "any https:// Origin is taken as the request's own",
      (APP, 'origin in (f"http://{host.lower()}", f"https://{host.lower()}")',
       '(origin == f"http://{host.lower()}" or origin.startswith("https://"))')),
    m("API/origin-cross-loopback", "L2 final review", "an Origin naming any served host (another loopback name or port) is accepted",
      (APP, "self.server.extra_host(_host_header_name(authority))", "self.server.host_allowed(_host_header_name(authority))")),
    m("API/static-types", "final review FV-HTTP-01", "the UI files take their types from the host's mimetypes registry again",
      (APP, "        content_type = STATIC_TYPES.get(path.suffix.lower())\n", "        content_type = None\n")),
    m("API/port-range", "final review FV-HTTP-03", "--port accepts numbers outside 0-65535",
      (APP, "    if not 0 <= port <= 65535:\n", "    if port < 0:\n")),
    m("API/host-syntax", "L2", "Host syntax not validated",
      (APP, "not all(_HOST.match(host) for host in hosts)", "not all(True for host in hosts)")),
    m("API/origin", "L2", "Origin check off",
      (APP, "        if origins and (len(origins) != 1", "        if False and (len(origins) != 1")),
    m("API/content-type", "L2", "Content-Type check off",
      (APP, '    if media_type.strip().lower() != "application/json" or charset not in ("utf-8", "utf8"):\n', "    if False:\n")),
    m("API/csp", "L2", "Referrer-Policy header missing",
      (APP, '    ("Referrer-Policy", "no-referrer"),\n', "")),
    m("API/server-header", "L2", "Python version in the Server header",
      (APP, "        return self.server_version\n", "        return self.server_version + ' ' + self.sys_version\n")),
    m("API/semaphore", "D16", "no limit on concurrent generations",
      (APP, "        if not slots.acquire(blocking=False):\n", "        if not slots.acquire(blocking=True):\n")),
    m("API/chunked", "L1", "chunked bodies read as empty",
      (APP, '        if self.headers.get("Transfer-Encoding") is not None:\n            self._error(HTTPStatus.LENGTH_REQUIRED',
       '        if False:\n            self._error(HTTPStatus.LENGTH_REQUIRED')),
    m("API/timeout", "L1", "no socket timeout",
      (APP, "    timeout = SOCKET_TIMEOUT_S\n", "    timeout = None\n")),
    m("API/deadline", "L1 review", "no overall request deadline",
      (APP, "        self._reader.deadline = time.monotonic() + self.request_deadline\n", "        self._reader.deadline = None\n")),
    m("API/drain", "L1", "no lingering close after a rejected body",
      (APP, "        if self._unread_body or self._input_waiting():\n", "        if False:\n")),
    m("API/log-escape", "L1", "log lines not escaped",
      (APP, "        message = (format % args).translate(_LOG_ESCAPES)\n", "        message = format % args\n")),
    m("API/cache-bypass", "L11", "server generations bypass the build cache",
      (APP, "    result = generate_design(payload, cache=cache)\n", "    result = generate_design(payload)\n")),
    m("API/display-rule", "D10", "literal fan-out rule text",
      (APP, '    fan_out = f"≤{per_lane}: one lane"\n', '    fan_out = "≤16: one lane"\n')),
    m("API/cli-null", "M14 review", "CLI reads a null document as the default design",
      (CLI, "    if not isinstance(data, dict):\n", "    if data is not None and not isinstance(data, dict):\n")),
    m("API/cli-output", "M14 review", "CLI write failures escape as a traceback",
      (CLI, "    except OSError as error:\n        return 2, {**summary", "    except ValueError as error:\n        return 2, {**summary")),
    m("API/cli-batch-last", "M14 (stage-T review)", "a CLI batch exits with its last entry's status, not the largest",
      (CLI, "    status = max(code for code, _ in outcomes)\n", "    status = outcomes[-1][0]\n")),
    m("API/cache-size", "L11 (stage-T review)", "the server's build cache holds one build instead of 16",
      (APP, "BUILD_CACHE_SIZE = 16\n", "BUILD_CACHE_SIZE = 1\n")),
    m("API/trace-range", "T-D1", "routing.trace_width_mm / trace_space_mm ranges not enforced",
      (CORE, "        if field in grid and not low <= grid[field] <= high:\n", "        if False:\n")),
    m("API/trace-alias", "T-D1", "the flat trace_space_mm alias (the form's field) sets the trace width",
      (CORE, '    ("trace_space_mm", ("routing.trace_space_mm",), None),\n', '    ("trace_space_mm", ("routing.trace_width_mm",), None),\n')),
    m("API/trace-schema", "T-D1", "the JSON Schema and form limits allow bundle traces down to the 18 um minimum",
      (SCHEMA, '            "type": "number", "unit": "mm", "minimum": limits[f"minimum_trace_{kind}_mm"], "maximum": limits[f"maximum_trace_{kind}_mm"],\n',
       '            "type": "number", "unit": "mm", "minimum": 0.0889, "maximum": limits[f"maximum_trace_{kind}_mm"],\n')),
    m("API/svg-stroke-width", "N18", "the preview draws every route 0.254 mm wide (the stroke width written once, not per route)",
      (CORE, 'f\'<polyline class="route" stroke-width="{_svg_number(item["width_mm"])}" points=',
       'f\'<polyline class="route" stroke-width=".254" points=')),
    m("API/display-bundle", "T-D8", "the Bundle traces rule shows the profile's finger width instead of the design's bundle",
      (APP, '    width, space = float(bundle["trace_width_mm"]), float(bundle["trace_space_mm"])\n',
       '    width, space = float(routing["finger_trace_width_mm"]), float(bundle["trace_space_mm"])\n')),
    m("API/cli-codes", "M14", "CLI codes not listed by `schema`",
      (CLI, '_print(dict(design_schema(), **{"x-cli-error-codes": dict(CLI_ERROR_CODES)}), args.pretty)', "_print(design_schema(), args.pretty)")),
)

# --------------------------------------------------------------------------
# Stage X: exporter 0.2.0.
# --------------------------------------------------------------------------

EXPORT = (
    m("X/gbsl-name", "M7", "hard-coded 0.2 mm GBSL file name",
      (GERBER, '        name = f"Gerber_{side_name}StiffenerLayer_{code}{side_code}_{thickness}.{extension}"\n',
       '        name = "Gerber_BottomStiffenerLayer_pib_0.2.GBSL"\n')),
    m("X/deflate", "L10", "deflated ZIP members (bytes depend on zlib)",
      (GERBER, "from zipfile import ZIP_STORED, ZipFile, ZipInfo\n", "from zipfile import ZIP_DEFLATED as ZIP_STORED, ZipFile, ZipInfo\n")),
    m("X/same-coordinates", "L9", "TF.SameCoordinates missing, writer and read-back alike",
      (GERBER, '        f"G04 #@! TF.SameCoordinates,{build_id}*",\n', ""),
      (GERBER, '            "TF.SameCoordinates": build_id,\n', "")),
    m("X/software-version", "L9", "TF.GenerationSoftware without the version field, writer and read-back alike",
      (GERBER, '        f"G04 #@! TF.GenerationSoftware,TactileFPC,direct-gerber,{_version_number()}*",\n',
       '        "G04 #@! TF.GenerationSoftware,TactileFPC,direct-gerber*",\n'),
      (GERBER, '            "TF.GenerationSoftware": f"TactileFPC,direct-gerber,{_version_number()}",\n',
       '            "TF.GenerationSoftware": "TactileFPC,direct-gerber",\n')),
    m("X/netlist-position", "M10", "netlist contact pins from the position instead of the pin",
      (GERBER, '        points.append(_test_point(pad["net"], _CONTACT_REFDES, pad["pin"], center, x1 - x0, y1 - y0))\n',
       '        points.append(_test_point(pad["net"], _CONTACT_REFDES, pad["position"], center, x1 - x0, y1 - y0))\n')),
    m("X/netlist-nc", "M10", "NC contacts merged into one netlist net",
      (GERBER, '        points.append(_test_point(pad["net"], _CONTACT_REFDES,', '        points.append(_test_point("NC" if pad["net"].startswith("NC_") else pad["net"], _CONTACT_REFDES,')),
    m("X/netlist-far-end", "M10", "electrode test land at the near (route) end",
      (GERBER, "            center = (x1 - size / 2 if near_low else x0 + size / 2, (y0 + y1) / 2)\n",
       "            center = (x0 + size / 2 if near_low else x1 - size / 2, (y0 + y1) / 2)\n")),
    m("X/soldermask", "M10 review F5", "netlist soldermask code S1",
      (IPC, '_SOLDERMASK = "S2"', '_SOLDERMASK = "S1"')),
    m("X/pinout-pin", "M10", "pinout pin column from the position",
      (GERBER, '            writer.writerow((pad["pin"], pad["net"]', '            writer.writerow((pad["position"], pad["net"]')),
    m("X/pinout-index", "M10", "pinout logical index from the position",
      (GERBER, '            index = _channel_index(pad["net"], stem) if pad["kind"] == "connector_pad" else None\n',
       '            index = pad["position"] if pad["kind"] == "connector_pad" else None\n')),
    # Expected to survive until the verification of the merge of 2026-11-17 ("equivalent: channel k always sits at
    # position k"): the diagonal Row bus's folded pins break that; test_diagonal_export's folded row order,
    # test_export_artifacts' pinout rows and the archives' pins kill it.
    m("X/names", "M6", "artifact names without the build id",
      (GERBER, 'f"{build_id}-{side}-{roles[side]}-direct-gerber.zip"', 'f"tactile-fpc-{side}-{roles[side]}-direct-gerber.zip"')),
    m("X/manifest-names", "M6", "review manifest records other names than the downloads",
      (GERBER, '            "filename": names[key],\n', '            "filename": key + ".zip",\n')),
    m("X/identity", "L8", "identity of the result not checked",
      (GERBER, '    _check_identity(texts["design"], texts["profile"], profile, manifest)\n', "")),
    m("X/validation-counts", "M6", "validation.json counts request warnings as design warnings",
      (GERBER, '            "warning_count": len(warnings) - len(request),\n', '            "warning_count": len(warnings),\n')),
    m("X/bundle-zips", "M6", "review bundle without the Gerber ZIPs",
      (GERBER, '        files[f"gerbers/{names[key]}"] = data\n', "        pass\n")),
    m("X/bundle-profile", "M6", "review bundle without profile.json",
      (GERBER, '        "profile.json": build["profile_json"].encode("utf-8") + b"\\n",\n', "")),
    m("X/tolerance", "D17", "read-back tolerance 0.5 um instead of 2 nm",
      (GERBER, "_READBACK_TOLERANCE_MM = 2e-6\n", "_READBACK_TOLERANCE_MM = 5e-4\n")),
    m("X/board-manifest-id", "D17", "board manifest without the build id",
      (GERBER, '    keys = ("build_id", "build_sha256",', '    keys = ("build_sha256",')),
    m("X/coordinate-range", "L8", "no Gerber coordinate range check",
      (GERBER, "_MAX_COORDINATE_MM = 10_000.0\n", "_MAX_COORDINATE_MM = 1e12\n")),
    m("X/regenerate", "X review F1", "boards not compared with the engine's regeneration",
      (GERBER, '        difference = _first_difference(board_map[name], fresh["boards"][name])\n        if difference is None:',
       "        difference = None\n        if difference is None:")),
    m("X/manifest-compare", "X review F1", "manifest not compared with the regeneration",
      (GERBER, '    difference = _first_difference(manifest, fresh["manifest"])\n    if difference is not None:',
       "    difference = None\n    if difference is not None:")),
    m("X/ring-simple", "X review F2", "rings not checked for simplicity",
      (GERBER, "    if not ring_is_simple([[float(x), float(y)] for x, y in points]):\n", "    if False:\n")),
    m("X/generator", "X review", "generator version taken from the manifest",
      (GERBER, "    generator = engine_core.GENERATOR_VERSION\n", '    generator = manifest.get("generator")\n')),
    m("X/tie-break", "X review F3", "DRC extreme tie-break by raw float value",
      (DRC, "round6(value) > round6(self.measured) if self.maximum else round6(value) < round6(self.measured)",
       "value > self.measured if self.maximum else value < self.measured")),
    m("X/zip-readback", "D17", "board ZIPs not re-opened",
      (GERBER, "        data = _deterministic_zip(files)\n        _verify_zip(data, files)\n        key =", "        data = _deterministic_zip(files)\n        key =")),
    m("X/profile-top-stiffener", "X review F4", "profile accepts a top stiffener",
      (PROFILE_PY, "        if side not in STIFFENER_SIDES:\n", "        if False:\n")),
    m("X/one-aperture", "T-D3", "every route stroked with the first aperture (the fingers drawn at the bundle width), writer and read-back alike",
      (GERBER, "        lines.append(f\"D{aperture_codes[_decimal(route['width_mm'])]}*\")\n", '        lines.append("D10*")\n'),
      (GERBER, '    _same_strokes(_GTL, gtl["strokes"], [(float(route["width_mm"]), route["points"]) for route in copper["routes"]])\n',
       '    _same_strokes(_GTL, gtl["strokes"], [(float(min(r["width_mm"] for r in copper["routes"])), route["points"]) for route in copper["routes"]])\n')),
    m("X/trace-minimum", "T-D2", "the exporter accepts traces down to the 18 um minimum on 1 oz copper",
      (GERBER, "    minimum_trace = fabrication_minimum(profile)[0]\n", '    minimum_trace = min(profile["fabrication"]["single_sided_min_trace_width_mm"])\n')),
    m("X/trace-tolerance-line", "T-D9 review", "ORDER_NOTES.txt without each board's trace-tolerance line, writer and read-back alike",
      (GERBER, '        lines.extend(_note(_trace_tolerance(float(fanout), profile), "  ", "    "))\n', ""),
      (GERBER, '        phrases.append(_trace_tolerance(float(routing["trace_width_mm"]), profile))\n', "")),
    m("X/trace-tolerance-minimum", "T-D9 review", "the trace-tolerance line never says that traces come out below JLC's minimum",
      (GERBER, "    if narrowest < minimum:\n", "    if False:\n")),
    m("X/given-boards", "X review", "the given boards are written instead of the regenerated ones",
      (GERBER, '    return fresh["boards"]\n', "    return dict(board_map)\n"),
      expect="survive", reason="equivalent: the given boards were just required to be canonically equal to the regenerated ones"),
)

# --------------------------------------------------------------------------
# Stage T: the integration semantics, golden build, chirality, negative DRC
# flow, browser payload guard and documentation checks added with this tool.
# --------------------------------------------------------------------------

TESTS_AND_DOCS = (
    m("T/chirality-left", "D23/H4", "three quarter turns (left) mirrored [-y, -x]: left tail, wrong chirality",
      (GEOMETRY, "    if turns == 3:\n        return [y, -x]\n", "    if turns == 3:\n        return [-y, -x]\n")),
    m("T/row-lanes", "D23", "Row lanes reversed: ROW_01 leaves the far lane (routes cross)",
      (LAYOUT, '        lane_x = plan["lanes"][logical - 1]\n', '        lane_x = plan["lanes"][rows - logical]\n')),
    m("T/row-order", "D23", "ROW_01 is the electrode next to the tail instead of the far edge",
      (LAYOUT, "        physical_row = rows - logical\n", "        physical_row = logical - 1\n")),
    m("T/roles", "D23", "physical sides assigned the wrong way round (ids follow the swap)",
      (LAYOUT, "    for physical_side, role in mapping.items():\n", '    for physical_side, role in zip(("bottom", "top"), mapping.values()):\n')),
    m("T/default-tail", "golden", "default bottom tail 8 mm instead of 12 mm (the rectangular mode's 12 / 12, P5 section 27.7)",
      (CORE, '            "bottom_length_mm": _GENERIC_DEFAULT_BOTTOM_TAIL_MM,\n', '            "bottom_length_mm": 8.0,\n')),
    m("T/default-tail-surface", "golden", "the surface template's preset takes the generic template's 12 mm bottom tail (CAD mode's 7.5 mm minimum "
      "is its default)",
      (CORE, '        design["tail"]["bottom_length_mm"] = _SURFACE_DEFAULT_BOTTOM_TAIL_MM\n', "")),
    m("T/default-name", "golden", "default project name changed",
      (CORE, '        "project_name": "Tactile FPC 12x32",\n', '        "project_name": "Tactile FPC",\n')),
    m("T/generator-bump", "golden", "generator version bumped without updating the golden build",
      (CORE, 'GENERATOR_VERSION = "deterministic-sensor-core/0.4.0"\n', 'GENERATOR_VERSION = "deterministic-sensor-core/0.4.1"\n')),
    m("T/gerber-comment", "golden", "an extra comment line in every Gerber (geometry unchanged)",
      (GERBER, '        "%FSLAX46Y46*%",\n        "%MOMM*%",\n        "%LPD*%",\n    ]\n',
       '        "G04 extra*",\n        "%FSLAX46Y46*%",\n        "%MOMM*%",\n        "%LPD*%",\n    ]\n')),
    m("T/drc-gate", "H5", "post-generation DRC errors do not block the result",
      (CORE, '    validation["errors"].extend(built["errors"])\n', "    pass\n")),
    m("T/payload-key", "T-IDENTITY-GUARD", "browser payload gains a key the identity test does not mirror",
      (WEB, "      connector: connectorSection()\n", '      connector: connectorSection(), units: "mm"\n')),
    m("T/payload-connector", "T-IDENTITY-GUARD", "browser payload drops the nested connector section",
      (WEB, "      trace_width_mm: value(\"traceWidth\"), trace_space_mm: value(\"traceSpace\"),\n      connector: connectorSection()\n",
       "      trace_width_mm: value(\"traceWidth\"), trace_space_mm: value(\"traceSpace\")\n")),
    m("T/payload-version", "T-IDENTITY-GUARD", "browser payload drops schema_version",
      (WEB, "      schema_version: state.design?.schema_version, template_id: state.design?.template_id,\n",
       "      template_id: state.design?.template_id,\n")),
    m("T/doc-build-id", "M12", "README names a stale default build id",
      ("README.md", "tactile-fpc-12x32-ba2e9b58bd8e", "tactile-fpc-12x32-ac8bac358de6")),
    m("T/doc-code", "M12", "an issue code missing from the documented catalogue",
      ("docs/LAYOUT_SCHEMA.md", "| `E_NECK_WIDTH` | drc |", "| `E_NECK_WIDTH_GONE` | drc |")),
    m("T/doc-check", "M12", "a DRC record missing from the documented list",
      ("docs/LAYOUT_SCHEMA.md", "| `concave_fillet_radius` |", "| `concave_fillet` |")),
    m("T/doc-profile", "M12", "a documented profile value no longer matches the profile",
      ("docs/LAYOUT_SCHEMA.md", "| `routing.copper_to_edge_mm` | 0.3 |", "| `routing.copper_to_edge_mm` | 0.2 |")),
    m("T/doc-key", "M11/M12", "a layout key missing from the schema document",
      ("docs/LAYOUT_SCHEMA.md", "`neck_bounds` (from", "`neck` (from")),
    m("T/doc-range", "M12", "README quotes a wrong input range",
      ("README.md", "rows (1-64)", "rows (1-128)")),
    m("T/doc-route", "M12", "a documented HTTP error code that the server does not have",
      ("docs/API.md", "| `E_HTTP_BUSY` |", "| `E_HTTP_OVERLOADED` |")),
    m("T/doc-side-table", "D23/M12", "INTEGRATION side table: the bottom-side Row tail at the wrong corner",
      ("docs/INTEGRATION.md", "| left edge | lower-left corner |", "| left edge | lower-right corner |")),
    m("T/doc-stack-table", "D19/M12", "INTEGRATION stack table: the face-up COL_01 on the wrong side",
      ("docs/INTEGRATION.md", "| face up: `COL_01` on the left, pin 1 leftmost |", "| face up: `COL_01` on the right, pin 1 leftmost |")),
    m("T/doc-flex", "D23/M12", "INTEGRATION: wrong straight flexible length beyond the stiffener",
      ("docs/INTEGRATION.md", "6.0 mm of straight", "1.5 mm of straight")),
    m("T/doc-thickness", "L7/M12", "INTEGRATION: wrong contact-zone thickness (the 1-layer stack-up's of before 2026-11-06)",
      ("docs/INTEGRATION.md", "= 0.3 mm thick", "= 0.285 mm thick")),
    m("T/doc-alias", "H6/M12", "API.md: an alias the engine does not accept",
      ("docs/API.md", "| `rows`, `row_num` |", "| `rows`, `row_count` |")),
    m("T/doc-enum", "M12", "API.md: a tail side value the engine does not accept",
      ("docs/API.md", "| `bottom`, `top`, `left`, `right` |", "| `bottom`, `top`, `left`, `up` |")),
    m("T/doc-name-length", "L3/M12", "API.md: wrong project-name length",
      ("docs/API.md", "1-80 characters after trimming", "1-64 characters after trimming")),
    m("T/doc-retry", "M12", "API.md: wrong Retry-After",
      ("docs/API.md", "`Retry-After: 1`", "`Retry-After: 9`")),
    m("T/doc-cache", "M12", "API.md: wrong build-cache size",
      ("docs/API.md", "A build cache of 16 builds", "A build cache of 64 builds")),
    m("T/doc-entry-point", "M12", "API.md: a keyword parameter the function does not have",
      ("docs/API.md", "`build_exports(result, *, cache=None)`", "`build_exports(result, *, cache=None, strict=None)`")),
    m("T/doc-netlist-row", "M10/M12", "PHASE2: board ZIP table without netlist.ipc",
      ("docs/PHASE2_DIRECT_GERBER.md", "| `netlist.ipc` | IPC-D-356A netlist (below) |\n", "")),
    m("T/doc-file-function", "M12", "PHASE2: wrong X2 file function of the coverlay layer",
      ("docs/PHASE2_DIRECT_GERBER.md", "| `Soldermask,Top`, declared", "| `Soldermask,Bot`, declared")),
    m("T/doc-anchor", "M11/M12", "LAYOUT_SCHEMA: contacts documented with the lower-left anchor",
      ("docs/LAYOUT_SCHEMA.md", "`connector_nc_pad`; `center` anchor", "`connector_nc_pad`; `lower_left` anchor")),
    m("T/doc-readme-members", "M12", "README: board ZIP members without netlist.ipc",
      ("README.md", "an IPC-D-356A `netlist.ipc`, ", "")),
    m("T/doc-snippet", "M12", "README: a Python snippet that no longer runs",
      ("README.md", "zips = build_exports(result)\n", "zips = build_exports(result, strict=True)\n")),
    m("T/doc-ci", "L13/M12", "README: CI described on Python versions the workflow does not run",
      ("README.md", "runs the suite on Python 3.9 and 3.12", "runs the suite on Python 3.8 and 3.12")),
    m("T/doc-test-count", "M12", "handoff: a stale test count",
      ("claude/APP_HANDOFF.md", " tests in 56 modules", "0 tests in 56 modules")),
    m("T/doc-mutation-summary", "M12", "handoff: a mutation summary that the catalogue does not give",
      ("claude/APP_HANDOFF.md", "3 equivalent (`E/F1-inputs`,", "4 equivalent (`E/F1-inputs`,")),
    m("F/stale-banner", "M4", "browser: the 'Form changed' banner is never shown",
      (WEB, '    $("staleBanner").hidden = !stale;\n', '    $("staleBanner").hidden = true;\n'),
      expect="survive", reason="out of scope: browser behaviour, checked by the Playwright scripts in tools/browser, not by the stdlib suite"),
    m("F/turn-over-axis", "M3/D19", "browser: the assembly turns the top board over about the wrong axis",
      (WEB, '    return board.tail?.side === "left" || board.tail?.side === "right" ? "x" : "y";\n',
       '    return board.tail?.side === "left" || board.tail?.side === "right" ? "y" : "x";\n'),
      expect="survive", reason="out of scope: browser behaviour, checked by the Playwright scripts in tools/browser, not by the stdlib suite"),
)

# --------------------------------------------------------------------------
# Stage G: the PI stiffener (0.225 mm from stage G, 0.1 mm for the 2-layer
# 0.2 mm order since the user's decision of 2026-11-06), the profile's order
# requirements (ORDER_NOTES.txt, manifests, /api/default, the browser note)
# and the gold fingers measured on the emitted Gerbers.
# --------------------------------------------------------------------------

_REVIEW_LINES = (
    "            *(\n"
    "                f\"Set the JLCPCB order option '{record['topic']}' to {record['requirement']} for both boards ({_ORDER_NOTES}).\"\n"
    "                for record in records if record[\"kind\"] == \"order_option\"\n"
    "            ),\n"
)

GOLD_FINGERS = (
    m("G/stiffener-0.2", "G1", "default PI stiffener 0.2 mm (a consistent profile: the connector takes the 0.4 mm zone the 2-layer 0.2 mm order gives)",
      (PROFILE, '"stiffener_thickness_mm": 0.1\n', '"stiffener_thickness_mm": 0.2\n'),
      (PROFILE, '"contact_zone_thickness_mm": 0.3,', '"contact_zone_thickness_mm": 0.4,')),
    m("G/order-tolerance", "G2", "the default +/-0.1 mm outline tolerance ordered (wider than the THD0515 tail tolerance)",
      (PROFILE, '"outline_tolerance_mm": 0.05,', '"outline_tolerance_mm": 0.1,')),
    m("G/tolerance-check", "G2", "profile check accepts an outline tolerance wider than the connector's",
      (PROFILE_PY, '    if tolerance > conn["tail_width_tolerance_mm"] + 1e-12:\n', "    if False:\n")),
    m("G/thickness-check", "G2", "profile check accepts an FPC thickness JLC does not build",
      (PROFILE_PY, '    elif not _listed(order["fpc_thickness_mm"], fpc_options):\n', "    elif False:\n")),
    m("G/stackup-check", "G2", "profile check accepts a stack-up that does not add up to the ordered FPC thickness",
      (PROFILE_PY, '        if abs(layers - float(order["fpc_thickness_mm"])) >= _half_step(fpc_options):\n', "        if False:\n")),
    m("G/copper-check", "G2", "profile check accepts a copper JLC does not offer",
      (PROFILE_PY, '    elif not _listed(stack["copper_thickness_mm"], copper_options):\n', "    elif False:\n")),
    m("G/zone-check", "G1/G2", "profile check accepts a contact zone the reader connectors cannot take",
      (PROFILE_PY, '    if abs(contact_zone - conn["contact_zone_thickness_mm"]) > conn["contact_zone_thickness_tolerance_mm"] + 1e-9:\n',
       "    if False:\n")),
    # The user's decision of 2026-11-06 ("建议把补强改成 0.1 mm" -> "好的"): a 2-layer order's gold fingers by JLC's rule.
    m("G/zone-two-layer-rule", "order 2026-11-06", "profile check takes a 2-layer order's contact zone as core + copper + stiffener, not JLC's FPC + stiffener",
      (PROFILE_PY, '        contact_zone = round(math.fsum((float(order["fpc_thickness_mm"]), float(stack["stiffener_thickness_mm"]))), 6)\n',
       '        contact_zone = round(sum(float(stack[key]) for key in _CONTACT_LAYERS) + float(stack["stiffener_thickness_mm"]), 6)\n')),
    m("G/copper-entry", "G2", "the copper weight listed as a review note, not as an order option",
      (PROFILE_PY, '"copper_weight", "order_option", "Copper weight"', '"copper_weight", "review_note", "Copper weight"')),
    m("G/finish-check", "G2", "profile check accepts a surface finish JLC does not offer",
      (PROFILE_PY, "for value in (finish, ordered)) and ordered != finish:\n", "for value in (finish, ordered)) and False:\n")),
    m("G/window-note", "G2", "the notes claim JLC's full coverlay expansion beside the outer contacts",
      (PROFILE_PY, '    margin = round(min(expansion, float(conn["contact_center_to_side_edge_mm"]) - width / 2 - radius), 6)\n',
       "    margin = round(expansion, 6)\n")),
    m("G/notes-member", "G2", "board ZIPs without ORDER_NOTES.txt, writer and read-back alike",
      (GERBER, "    files[_ORDER_NOTES] = _order_notes(build, [(board, groups)])\n", ""),
      (GERBER, "_JLC_METADATA, _NETLIST, _ORDER_NOTES, _MANIFEST,", "_JLC_METADATA, _NETLIST, _MANIFEST,"),
      (GERBER, "    _check_order_notes(files[_ORDER_NOTES], build, [(board, groups)])\n", "")),
    m("G/bundle-notes", "G2", "review bundle with the notes of the top board only",
      (GERBER, '    boards = [(build["boards_by_side"][side], build["stiffener_groups"][side]) for side in ("top", "bottom")]\n',
       '    boards = [(build["boards_by_side"][side], build["stiffener_groups"][side]) for side in ("top",)]\n')),
    m("G/notes-check", "D17", "ORDER_NOTES.txt not read back",
      (GERBER, '        found = flat.find(" ".join(phrase.split()), position)\n        if found < 0:\n',
       '        found = flat.find(" ".join(phrase.split()), position)\n        if False:\n')),
    m("G/claims-check", "D17", "the contact figures of the notes not checked against the board",
      (GERBER, "            if abs(figure - stated) > _READBACK_TOLERANCE_MM:\n", "            if False:\n")),
    m("G/stiffener-claim", "D17", "the stiffener zone of the notes not checked to start at the tip",
      (GERBER, "    if abs(stiffener_start) > _READBACK_TOLERANCE_MM:\n", "    if False:\n")),
    m("G/manifest-requirements", "G2", "board manifests without the order requirements, writer and read-back alike",
      (GERBER, '        "order_requirements": _order_records(build),\n    }\n', "    }\n"),
      (GERBER, '    if json.loads(files[_MANIFEST])["order_requirements"] != _order_records(build):\n', "    if False:\n")),
    m("G/review-lines", "G2", "review manifest without the order-option lines of review_requirements",
      (GERBER, _REVIEW_LINES, "")),
    m("G/api-order", "G2", "/api/default without the order requirements",
      (APP, '        "order_requirements": order_requirements(profile, default_design(template_id)),\n', "")),
    m("G/ui-order-note", "G2", "the browser does not render the manufacturing note",
      (WEB, "      renderOrderRequirements(data.profile.order_requirements);\n", "")),
    m("G/square-tip", "G3", "square tail tip corners (no R0.30 arcs)",
      (LAYOUT, "    left = convex_corner_arc([tail_x, tip], (0.0, -1.0), (1.0, 0.0), rules.tip_radius, rules.arc_step)\n"
               "    right = convex_corner_arc([tail_x + width, tip], (1.0, 0.0), (0.0, 1.0), rules.tip_radius, rules.arc_step)\n",
       "    left = [[tail_x, tip]]\n    right = [[tail_x + width, tip]]\n")),
    m("G/emitted-finger-width", "G3", "contacts emitted 0.05 mm wider than the layout, writer and read-back alike",
      (GERBER, "        lines.extend(_region(rect_corners(rectangle)))\n",
       '        lines.extend(_region(rect_corners(dict(rectangle, width_mm=rectangle["width_mm"] + 0.05) if rectangle["anchor"] == "center" else rectangle)))\n'),
      (GERBER, '    _same_regions(_GTL, gtl["regions"], [_corners(rect) for rect in [*copper["electrodes"], *copper["pads"]]])\n',
       '    _same_regions(_GTL, gtl["regions"], [_corners(dict(rect, width_mm=rect["width_mm"] + 0.05) if rect["anchor"] == "center" else rect) '
       'for rect in [*copper["electrodes"], *copper["pads"]]])\n')),
    m("G/doc-order", "G2/M12", "README quotes the default outline tolerance as the order",
      ("README.md", "PI stiffener at the contacts, a +/-0.05 mm", "PI stiffener at the contacts, a +/-0.1 mm")),
    m("G/doc-zone", "G1/M12", "README quotes the contact zone of the old stack-up",
      ("README.md", "0.3 mm thick with the 0.1 mm stiffener", "0.285 mm thick with the 0.1 mm stiffener")),
    m("G/doc-order-table", "G2/M12", "PHASE2: an order requirement missing from the table",
      ("docs/PHASE2_DIRECT_GERBER.md", "| `surface_finish` | order option | ENIG |\n", "")),
    # Profile revision 2026-10-29: the gold-finger thickness ordered in total (JLC's gold-finger stiffener ordering
    # guide) and the coverlay windows against JLC's general 20 mm for one opening (its FPC design rules).
    m("G/gold-finger-review-note", "order 2026-10-29", "the gold-finger thickness listed as a review note, not as an order option",
      (PROFILE_PY, '"gold_finger_thickness", "order_option", "Gold fingers"', '"gold_finger_thickness", "review_note", "Gold fingers"')),
    m("G/gold-finger-stiffener", "order 2026-10-29", "the gold-finger thickness ordered as the stiffener's, not the contact zone's",
      (PROFILE_PY, 'f"Yes, Gold Fingers Thickness {_g(zone)} mm', 'f"Yes, Gold Fingers Thickness {_g(stiffener)} mm')),
    m("G/window-key-unchecked", "order 2026-10-29", "the profile check does not require JLC's general length of one coverlay opening",
      (PROFILE_PY, '"coverlay_opening_to_trace_mm", "coverlay_opening_general_max_length_mm"),', '"coverlay_opening_to_trace_mm"),')),
    m("G/window-none-longer", "order 2026-10-29", "the coverlay-window line never names a window longer than JLC's 20 mm",
      (GERBER, "        if over:\n            longest = ", "        if False:\n            longest = ")),
    m("G/window-limit-doubled", "order 2026-10-29", "the coverlay-window line names only the windows longer than twice JLC's length",
      (GERBER, '    limit = float(profile["coverlay"]["coverlay_opening_general_max_length_mm"])\n',
       '    limit = 2 * float(profile["coverlay"]["coverlay_opening_general_max_length_mm"])\n')),
    m("G/window-line-dropped", "order 2026-10-29", "ORDER_NOTES.txt without each board's coverlay-window line, writer and read-back alike",
      (GERBER, '        lines.extend(_note(_coverlay_window_note(board, profile), "  ", "    "))\n', ""),
      (GERBER, "        phrases.append(_coverlay_window_note(board, profile))\n", "")),
    m("G/window-line-unchecked", "order 2026-10-29", "the read-back does not ask for each board's coverlay-window line",
      (GERBER, "        phrases.append(_coverlay_window_note(board, profile))\n", "")),
)

# --------------------------------------------------------------------------
# CAD mode (2026-10-20): the surface package and its HTTP routes.
# --------------------------------------------------------------------------

MESH = "surface/mesh.py"
SELECT = "surface/select.py"
CHART = "surface/chart.py"
FIT = "surface/fit.py"
PLACE = "surface/place.py"
BEND = "surface/bend.py"
SURFACE_API = "surface/api.py"
ERRORS = "surface/errors.py"
FILL = "surface/fill.py"
READER = "surface/reader.py"
CAD_MAIN = "web/cad/main.js"

SURFACE = (
    m("S/no-weld", "C-D2", "STL vertices not welded: every facet stands alone",
      (MESH, "            found = index.get(key)\n", "            found = None\n")),
    m("S/no-orientation", "C-D2", "an inside-out shell is not turned outward",
      (MESH, "            orientation.append((members, volume < 0, None))\n", "            orientation.append((members, False, None))\n")),
    m("S/no-hidden", "C-D5", "walls where two parts touch stay selectable",
      (MESH, "    hidden = {facet for facet, area in overlap_area.items() if area >= HIDDEN_FRACTION * areas[facet]}\n",
       "    hidden = set()\n")),
    m("S/no-cone", "C-D5", "the selection ignores the seed-normal limit (flat faces leak into fillets)",
      (SELECT, "            if seed_cone and dot(seed_normal, mesh.normals[other]) < cos_c:\n", "            if False:\n")),
    m("S/no-blend-barrier", "C-D5", "the surface preset keeps tight blends",
      (SELECT, "            if min_radius_mm > 0 and (\n", "            if False and (\n")),
    m("S/hinge-side", "C-D6", "unfolded facets laid on the wrong side of their hinge",
      (CHART, "    if side > 0:\n        perp = (-perp[0], -perp[1])\n", "    if side < 0:\n        perp = (-perp[0], -perp[1])\n")),
    m("S/chart-mirror", "C-D6", "the chart seen from inside the part (v reversed)",
      (CHART, "    v_axis = cross(normal, u_axis)\n    return u_axis, v_axis\n", "    v_axis = cross(u_axis, normal)\n    return u_axis, v_axis\n")),
    m("S/fit-mirror", "C-D7", "the physical top board not mirrored in the outside view of the fit",
      (FIT, "        return (aw - x1, y0, aw - x0, y1) if mirrored else box\n", "        return box\n")),
    m("S/map-mirror", "C-D9", "taxel columns not mirrored for a top Column board",
      (PLACE, "                column_x[electrode[\"net\"]] = aw - cx if mirrored else cx\n", "                column_x[electrode[\"net\"]] = cx\n")),
    m("S/no-mismatch-check", "C-D9", "a design edited after the fit is mapped anyway",
      (PLACE, "    if differing:\n        raise SurfaceError(\n            \"E_SURFACE_PLACEMENT_MISMATCH\",",
       "    if False:\n        raise SurfaceError(\n            \"E_SURFACE_PLACEMENT_MISMATCH\",")),
    # S/no-strain-gate (a curved selection not cut down to its strain-limited disk) retired on 2026-11-17 with the disk:
    # the fit refuses such a selection whole since (CURVED: S/curved-beyond-limit-fitted).
    m("S/no-arc-exit", "C-D7", "rounded outlines get no arc exits (tails only across straight sides)",
      (FIT, "        if not chosen or chosen[0][\"chord_mm\"] < ARC_WHEN_SIDES_SHORTER_MM:\n", "        if False:\n"),
      (FIT, "        if best[\"chord_mm\"] < ARC_WHEN_SIDES_SHORTER_MM:\n", "        if False:\n")),
    m("S/surface-content-type", "C-D3", "surface routes accept any content type",
      (APP, "    if media_type != SURFACE_CONTENT_TYPE:\n", "    if False:\n")),
    # The fixes of the two surface/ reviews (stage F of claude/specs/cad-mode/PROGRESS.md).
    m("S/chart-raw-winding", "F-1", "the chart's handedness follows the file's winding (an inside-out STL gives a mirrored chart)",
      (CHART, "    signed = math.fsum(_tri_area(*[uv[v] for v in oriented_facet(mesh, f)]) * mesh.areas[f] for f in region)\n",
       "    signed = math.fsum(_tri_area(*[uv[v] for v in mesh.facets[f]]) * mesh.areas[f] for f in region)\n")),
    m("S/open-shell-origin", "F-3", "open shells oriented about the file's origin (moving the part flips its outside)",
      (MESH, "        a, b, c = (_sub(vertices[i], centre) for i in facets[facet])\n", "        a, b, c = (vertices[i] for i in facets[facet])\n")),
    m("S/no-cavity", "F-3", "a cavity's normals point into the material",
      (MESH, "            outward_flip = inverted != (depth % 2 == 1)\n", "            outward_flip = inverted\n")),
    m("S/keep-duplicates", "F-2", "repeated triangles are kept (the STL bomb)",
      (MESH, "            duplicates.add(facet)\n", "            pass\n")),
    m("S/no-crack-links", "F-9", "T-junctions split a face",
      (MESH, "    for f, g in cracks:\n", "    for f, g in ():\n")),
    m("S/no-crack-unfold", "F-9", "the unfolding does not cross T-junctions",
      (CHART, "                link = mesh.cracks.get((facet, other))\n", "                link = None\n")),
    m("S/no-crack-topology", "F-9", "T-junction pieces are not matched in the boundary loops",
      (CHART, "            chain = split_chain(mesh, start, end, vertex_set)\n", "            chain = [start, end]\n")),
    m("S/band-cut-first", "F-5", "a face with one hole is cut open as if it were a band",
      (CHART, '    if attempt["uv"] is None:\n', "    if True:\n")),
    m("S/pieces-allowed", "F-5", "a selection in several pieces is charted, the other pieces as holes",
      (CHART, "    if len(pieces) > 1:\n", "    if False:\n")),
    m("S/no-crease", "F-4", "creases between wide facets read as gentle bends",
      (BEND, "    return min_radius_mm * angle * angle / 8 > CREASE_LIFT_OFF_MM\n", "    return False\n")),
    m("S/gentle-skip", "F-4", "edges under 2 degrees count as flat (fine fillets vanish)",
      (BEND, "    if angle <= 0:\n", "    if angle <= math.radians(2.0):\n")),
    m("S/no-edge-inset", "F-8", "the stack sits on the surface's edge (rounding rejects the best proposals)",
      (FIT, "EDGE_INSET_MM = 1e-4\n", "EDGE_INSET_MM = 0.0\n")),
    # S/shape-by-pitch (fit_chart's rectangles: one proposal per array shape) retired with P5-diagonal-bus.md section 26.16:
    # CAD mode has no shape rectangle, so that loop is gone (Whole board and the field fit keep their own per-readout rule).
    m("S/crossing-clearance", "F-8", "an edge crossing the exit counts its clearance from its inner end only",
      (FIT, "                on_surface.append((inner, _exit_crossing(inner, outer, exit_segments)))\n",
       "                on_surface.append((inner, inner))\n")),
    m("S/short-side-exit", "F-7", "a straight side shorter than a tail is accepted as the exit",
      (FIT, '        if sides[index]["chord_mm"] < MIN_SIDE_MM:\n', "        if False:\n")),
    m("S/side-drift", "F-7", "a finely faceted fillet merges with the straight sides next to it",
      (SURFACE_API, "        if turn(i) > limit or drift > limit:\n", "        if turn(i) > limit:\n")),
    m("S/map-no-containment", "F-6", "the map does not check that the boards stay on the surface",
      (PLACE, '            "passed": clearance is not None,\n', '            "passed": True,\n')),
    m("S/map-no-tail-reach", "F-6", "tails that end on the part pass the map",
      (PLACE, "        reach = min(reach, y - tip)\n    return reach\n", "        reach = min(reach, y - tip)\n    return math.inf\n")),
    m("S/map-other-mesh", "F-6", "a placement maps onto another mesh",
      (PLACE, '    if fitted_mesh.get("sha256") != mesh.sha256 or fitted_mesh.get("unit") != mesh.unit:\n', "    if False:\n")),
    m("S/map-other-selection", "F-6", "a placement maps onto another selection",
      (PLACE, '    if selection != placement["selection"]:\n', "    if False:\n")),
    m("S/map-template-free", "F-6", "a design moved to another template keeps its placement",
      (PLACE, 'GEOMETRY_KEYS = ("template_id", "matrix",', 'GEOMETRY_KEYS = ("matrix",')),
    m("S/reader-swapped", "F-6", "FlexiTac sense and drive lines taken from the wrong connector",
      (PLACE, "    sense_index, drive_index = (row_pin, column_pin) if row_pins == 16 else (column_pin, row_pin)\n",
       "    sense_index, drive_index = (column_pin, row_pin) if row_pins == 16 else (row_pin, column_pin)\n")),
    m("S/chord-spacing", "F-6", "taxel spacing measured as a 3D chord (curved proposals fail their own map)",
      (PLACE, "    return math.fsum(norm(sub(points[k + 1], points[k])) for k in range(steps))\n", "    return norm(sub(points[-1], points[0]))\n")),
    m("S/no-placement-check", "F-6", "a damaged placement reaches the geometry (a crash, not a 422)",
      (PLACE, '    for key in ("base_from_uv", "base_inward_uv", "field_origin_base"):\n', "    for key in ():\n")),
    m("S/map-infinite-record", "F-6", "a missing measurement is written as an infinity (invalid JSON)",
      (PLACE, "    measured_value = measured if math.isfinite(measured) else None\n", "    measured_value = measured if measured != math.inf else None\n")),
    m("S/big-integer", "F-7", "an integer too large for a float crashes the request",
      (ERRORS, "    except OverflowError:\n        number = math.inf\n", "    except ZeroDivisionError:\n        number = math.inf\n")),
    m("S/long-number-header", "F-7", "a header number of thousands of digits is parsed (it freezes Python 3.9)",
      (SURFACE_API, "    if _LONG_NUMBER.search(header):\n", "    if False:\n")),
    m("S/mesh-cache-unit", "F-7", "the mesh cache ignores the unit (a mesh served at the wrong scale)",
      (SURFACE_API, "        key = (sha256, unit if unit is not None else _GUESSED_UNITS.get(sha256))\n", "        key = (sha256, _GUESSED_UNITS.get(sha256))\n")),
    m("S/shared-slot", "F-7", "CAD-mode requests take the rectangular mode's generation slots",
      (APP, "        slots = self.server.surface_slots\n", "        slots = self.server.generation_slots\n")),
    m("S/no-big-drain", "F-7", "a mesh just over the limit gets a TCP reset instead of its 413",
      (APP, "                self._drain = (size, MAX_SURFACE_DRAIN_S)\n", "                pass\n")),
    m("S/cli-map-status", "F-7", "cli.py surface map exits 0 when the map fails its checks",
      (CLI, '            return 0 if mapped["ok"] else 1, mapped\n', "            return 0, mapped\n")),
    m("S/centre-line-obstacles", "F-8", "obstacles block only the cells their centre line crosses (boards overlap their edges)",
      (FIT, "            low, high = self.y0 + j * self.h, self.y0 + (j + 1) * self.h\n            xs = [p[0]",
       "            low = high = self.y0 + (j + 0.5) * self.h\n            xs = [p[0]")),
    m("S/cli-nan-pick", "F-7", "cli.py surface takes a NaN pick (it picks facet 0)",
      (CLI, "    if len(parts) != 3 or not all(math.isfinite(part) for part in parts):\n", "    if len(parts) != 3:\n")),
    m("S/nesting-open-outer", "G-R4.1", "an open shell (a cup) makes the part standing in it a cavity",
      (MESH, "        if not closed:\n            del inside[j]\n", "        if False:\n            del inside[j]\n")),
    m("S/nesting-surface-probe", "G-R4.1", "cavities are told by parity from a shell's first vertex (a part touching a pocket wall is a cavity)",
      (MESH, "        probes[i] = _inner_probes(members, inverted, flip, facets, vertices)\n",
       "        probes[i] = [vertices[facets[members[0]][0]]]\n")),
    m("S/wedge-tie-links", "G-R4.2", "coincident walls running the same way are linked (an inside-out body joins its neighbour and stays inside-out)",
      (MESH, "    return entries, group, {g for g, value in balance.items() if abs(value) > 1}\n", "    return entries, group, set()\n")),
    m("S/coincident-walls-unfaced", "G-R4.2", "the contact face of a body turned outward keeps the file's winding (the walls are not hidden)",
      (MESH, "    if wedges:\n        _face_coincident_walls(", "    if False:\n        _face_coincident_walls(")),
    m("S/crack-walk-fine", "G-R4.3", "every open edge is walked on the finest T-junction grid (long edges cost their length)",
      (MESH, "        while length > _CRACK_STEPS * cell * _CRACK_LEVEL ** level:\n            level += 1\n",
       "        while False:\n            level += 1\n")),
    m("S/cover-no-saturation", "G-R4.4", "a facet already covered enough to be hidden is clipped again (stacked facets cost pairs x 2 clips)",
      (MESH, "            if first in saturated:\n                continue\n", "            if False:\n                continue\n")),
    m("S/far-coordinates", "G-R4.5", "huge finite ASCII coordinates reach the geometry (OverflowError, HTTP 500)",
      (MESH, "    if max(abs(value) for value in lows + highs) * scale > MAX_COORDINATE_MM:\n", "    if False:\n")),
    m("S/far-coordinates-unscaled", "G-R2.2", "the coordinate bound is checked before the unit scale",
      (MESH, "    if max(abs(value) for value in lows + highs) * scale > MAX_COORDINATE_MM:\n",
       "    if max(abs(value) for value in lows + highs) > MAX_COORDINATE_MM:\n")),
    m("S/nesting-shell-cap", "G-R4.6", "with more than 32 shells cavities are oriented outward",
      (MESH, "    if not oriented or len(bodies) < 2 or not outers:\n", "    if not oriented or len(bodies) < 2 or len(orientation) > 32 or not outers:\n")),
    m("S/crack-edges-silent", "G-R4.7", "more than MAX_CRACK_EDGES open edges skip the T-junction repair without a warning",
      (MESH, "        return {}, {}, every_edge, [], f\"More than {MAX_CRACK_EDGES} open edges; cracks (T-junctions) were not repaired.\"\n",
       "        return {}, {}, every_edge, [], None\n")),
    m("S/flat-sheet-noise", "G-R4.8", "a flat sheet far from the origin is oriented by its float32 rounding",
      (MESH, "    if limit < abs(volume) <= limit + noise * magnitude:", "    if False:")),
    m("S/ascii-name-tokens", "G-R4.10", "the solid's name is read as STL tokens (a name with 'solid' or 'facet' breaks the file)",
      (MESH, "        end = len(data) if line_end is None else line_end.start()\n", "        end = start\n")),
    m("S/cover-fixed-tolerance", "G-R2.6", "the covered-wall tolerances stay 0.05 mm on a tiny part (a file in metres read as mm)",
      (MESH, "    reach = min(1.0, math.sqrt(", "    reach = 1.0 or min(1.0, math.sqrt(")),
    m("S/crack-budget-wipes", "G-R5.2", "reaching the T-junction budget drops the repairs already found",
      (MESH, "    if not edge_splits:\n        return {}, {}, every_edge, [], warning\n",
       "    if stopped or not edge_splits:\n        return {}, {}, every_edge, [], warning\n")),
    m("S/cover-count-touching", "G-R5.3", "every pair of touching boxes counts against the covered-wall bound (a fine contact wall stays selectable)",
      (MESH, "        lift_g, lift_f = height(f, g), height(g, f)\n", "        return True\n")),
    m("S/nesting-unfiltered-rays", "G-R5.4", "every facet of an enclosing shell is tested against every probe ray",
      (MESH, "            first = bisect.bisect_left(ys, min(a[1], b[1], c[1]))\n            last = bisect.bisect_right(ys, max(a[1], b[1], c[1]))\n",
       "            first, last = 0, len(ys)\n")),
    m("S/coincident-walls-unpaired", "G-R4.2", "coincident walls facing the same way are turned round with no facet beside them to show a wrong winding (a repeated body is hidden)",
      (MESH, "            if not unpaired:\n                continue\n", "            if False:\n                continue\n")),
    m("S/contact-copies-dropped", "G-R4.2", "an inside-out body's contact facets repeating the other body's are dropped as duplicates (the body stays inside-out)",
      (MESH, "        if min(uses) >= 2 and max(uses) >= 3:\n", "        if False:\n")),
    m("S/wall-order-by-id", "G-R4.2", "coincident walls are paired in facet order (touching bodies turned in space split into two shells)",
      (MESH, "            if entries[i][2] == entries[k][2]:\n                entries[i], entries[after]", "            if False:\n                entries[i], entries[after]")),
    m("S/joined-pieces-unoriented", "G-R4.2", "a shell joined from pieces without an outside keeps the file's winding (a repeated body stays inside-out)",
      (MESH, "        elif volume < 0:\n            flipped.symmetric_difference_update(members)\n", "        elif False:\n            flipped.symmetric_difference_update(members)\n")),
    m("S/nesting-by-piece", "G-R4.2", "a body touching an inside-out body encloses nothing (its cavity is turned outward)",
      (MESH, "    body = _components(_neighbors(neighbor_lists, links + chains), degenerate) if wedges else None\n", "    body = None\n")),
    m("S/nesting-strict-box", "G-R4.1", "a part resting on a cavity's floor or wall is taken for a cavity",
      (MESH, "all(b[k] <= a[k] and a[k + 3] <= b[k + 3] for k in range(3))", "all(b[k] < a[k] and a[k + 3] < b[k + 3] for k in range(3))")),
    m("S/nesting-sweep-x", "G-R4.6", "the nesting candidates are swept along x only (parts side by side along y exhaust the budget)",
      (MESH, "    axis = min(sweeps)[1]\n", "    axis = 0\n")),
    m("S/crack-level-floor", "G-R4.3", "a cell crowded on the median edge's grid is skipped (a dense crack among long edges stays open)",
      (MESH, "                elif size / _CRACK_LEVEL >= _CRACK_FINEST_MM:\n", "                elif size > cell:\n")),
    m("S/flat-sheet-noise-wide", "G-R4.8", "the float32 allowance is 64 times the rounding (a curved sheet far from the origin loses its outside)",
      (MESH, "    noise = total * 2.0 ** -21\n", "    noise = total * 2.0 ** -18\n")),
    m("S/ascii-one-line", "G-R4.10", "a file written on one line is read by lines (its first line swallows the facets)",
      (MESH, "        one_line = last_break < current[0].end()\n", "        one_line = False\n")),
    m("S/nesting-exact-gaps", "G-R5.4", "an enclosing body with a gap of float noise is open (its cavities are turned outward)",
      (MESH, "        closed, used = _twinned(holes[j], vertices, MAX_NESTING_TESTS - tests)\n", "        closed, used = False, 0\n")),
    m("S/normals-cancel-refused", "G-R4.0", "a band whose normals cancel out exactly is refused instead of being cut open",
      (CHART, '        return {"vertex_ids": vertex_ids, "normal": None, "conflict": None, "uv": None}\n',
       '        raise SurfaceError("E_SURFACE_NOT_DEVELOPABLE")\n')),
    m("S/hinge-3d-length", "G-R3.4", "the unfolding divides the placed hinge by its 3D length (the error grows row by row on thin strips)",
      (CHART, "    ex = ((pb[0] - pa[0]) / placed, (pb[1] - pa[1]) / placed)\n", "    ex = ((pb[0] - pa[0]) / ab, (pb[1] - pa[1]) / ab)\n")),
    m("S/unfold-stretch-ignored", "G-R3.4", "an unfolding that nearly closes on a doubly curved patch counts as exact (its facets stretch by 1%)",
      (CHART, "    if conflict <= UNFOLD_CONFLICT_MM and _keeps_lengths(mesh, region, vertex_ids, uv):\n",
       "    if conflict <= UNFOLD_CONFLICT_MM:\n")),
    m("S/antipodal-cone", "G-R4.9", "a 180 degree cone still tests the seed normal (facets opposite the seed round out of a band)",
      (SELECT, "    seed_cone = theta_c_deg < 180.0\n", "    seed_cone = True\n")),
    m("S/solve-cg-only", "G-R5.0", "curved charts are solved by conjugate gradients alone (8-12 s at 2,900 vertices)",
      ("surface/solve.py", "    return free, reduced, coupled, diagonal, _factor(reduced)\n", "    return free, reduced, coupled, diagonal, None\n")),
    m("S/grid-bounding-box", "G-R5.1", "the point index holds each facet in every cell of its bounding box (hundreds per sliver of a fan)",
      (CHART, "            if cy == ay:\n", "            if True:\n")),
    m("S/seam-edge-facets-only", "G-R4.0", "a band is opened by removing the facets on its seam's edges (each inner seam vertex becomes a bowtie)",
      (CHART, "                            if z != v and frozenset((v, z)) not in seam_edges:\n", "                            if False:\n"),
      (CHART, "    sides = sorted((side(True), side(False)), key=lambda removed: math.fsum(mesh.areas[f] for f in removed))\n",
       "    sides = [side(True) | side(False)]\n")),
    m("S/unfold-singular-values", "G-R3.4", "the unfolding is tested on its singular values (a needle facet or float32 rounding makes a developable patch curved)",
      (CHART, "            if abs(dist2(uv[p], uv[q]) - length) > UNFOLD_STRAIN * length + floor:\n",
       "            if max(abs(s - 1) for s in singular_values(mesh, facet, uv)) > UNFOLD_STRAIN:\n")),
    m("S/unfold-no-float32", "G-R3.4", "the unfolding's edge lengths get no float32 allowance (fine fillets far from the origin count as curved)",
      (CHART, "    floor = UNFOLD_FLOAT32 * max(abs(x) for v in vertex_ids for x in mesh.vertices[v])\n", "    floor = 0.0\n")),
    m("S/index-drops-long", "G-R3.0", "the segment index registers a long segment in the cells filled so far (clearance overstated)",
      (FIT, "            keys = self._cells(a, b)\n", "            keys = self._keys(a, b, 0.0)\n")),
    m("S/arc-tail-corners", "G-R1.0/R3.2", "the tails are sized at their two corners (they reach less than the extension beyond an arc)",
      (FIT, "            xs += [x - 1e-9, x]\n", "            pass\n")),
    m("S/body-beyond-exit", "G-R1.1", "the containment check lets the field and the channels hang beyond the exit",
      (FIT, "        if tail_roots is not None and not _crosses_below(", "        if False and not _crosses_below(")),
    m("S/max-area-one-pitch", "G-R3.1", "max_area grows the min-pitch staircase only (fields 2-3x too small)",
      (FIT, "        pitches = max_area_pitches(pitch) if area else [pitch]\n", "        pitches = [pitch]\n")),
    m("S/tj-half-radius", "G-R3.3", "a strip split at a T-junction bends at half its radius",
      (BEND, "    if angle > 0:\n        width_f = _piece_width(", "    if False:\n        width_f = _piece_width(")),
    m("S/bends-unindexed", "G-R3.6", "every board edge is tested against every bend segment",
      (FIT, "            for c, d in bend_index.near(a, b, 0.0):\n", "            for c, d in bend_index.segments:\n")),
    m("S/scanline-all-edges", "G-R5.1", "the raster scans every outline segment on every line",
      (FIT, "        lines = _scanlines(polygons, [self.y0 + j * self.h + (eps if j == 0 else 0.0) - (eps if j == self.ny else 0.0) for j in range(self.ny + 1)])\n",
       "        lines = [_scanline(polygons, y) for y in [self.y0 + j * self.h + (eps if j == 0 else 0.0) - (eps if j == self.ny else 0.0) for j in range(self.ny + 1)]]\n")),
    # S/side-renumbered, S/strain-bisect-cold and S/strain-repeats-count (the strain-limited disk's side numbering and its
    # radius search) retired on 2026-11-17 with fit.limit_strain (CURVED).
    m("S/placement-null-to", "G-R1.3", "an explicit null base_to_uv passes the placement check (a TypeError, not a 422)",
      (PLACE, "        if key not in placement and not required:\n", "        if placement.get(key) is None and not required:\n")),
    m("S/map-exit-edges-unbounded", "G-R2.0", "exit edges beyond the chart's outline reach the containment check (an IndexError, not a 422)",
      (PLACE, '    if any(edge >= segments for edge in placement["exit_edges"]):\n', "    if False:\n")),
    m("S/placement-inward-length", "G-R2.0", "a placement's inward vector of any length scales the base frame",
      (PLACE, "    if abs(hypot2(*inward) - 1) > 1e-6:\n", "    if hypot2(*inward) < 1e-9:\n")),
    m("S/placement-unbounded", "G-R3.5", "finite but huge placement coordinates overflow the frame and the grids (a crash, not a 422)",
      (PLACE, '            finite_number(c, f"placement.{key}[{k}]", -MAX_PLACEMENT_MM, MAX_PLACEMENT_MM)\n', '            finite_number(c, f"placement.{key}[{k}]")\n')),
    m("S/distance-box-grid", "G-R1.2", "the taxel distance check searches a grid of facet boxes (long strips: hundreds of facets per taxel)",
      (PLACE, "    selected = set(chart.facets)\n    worst = 0.0\n    for point, facet in hits:\n        if facet not in selected:\n            return math.inf\n"
              "        worst = max(worst, point_triangle_distance(point, *mesh.facet_points(facet)))\n    return worst\n",
       "    points = [point for point, _ in hits]\n    if not points:\n        return 0.0\n    boxes = {}\n    for facet in chart.facets:\n"
       "        pts = mesh.facet_points(facet)\n        boxes[facet] = [min(p[k] for p in pts) for k in range(3)] + [max(p[k] for p in pts) for k in range(3)]\n"
       "    sizes = sorted(max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) for b in boxes.values())\n    cell = max(sizes[len(sizes) // 2], 0.5)\n    grid: dict = {}\n"
       "    for facet, b in boxes.items():\n        lo = [int(math.floor((b[k] - 1e-3) / cell)) for k in range(3)]\n        hi = [int(math.floor((b[k + 3] + 1e-3) / cell)) for k in range(3)]\n"
       "        for i in range(lo[0], hi[0] + 1):\n            for j in range(lo[1], hi[1] + 1):\n                for k in range(lo[2], hi[2] + 1):\n"
       "                    grid.setdefault((i, j, k), []).append(facet)\n    worst = 0.0\n    for point in points:\n"
       "        best = min((point_triangle_distance(point, *mesh.facet_points(f)) for f in grid.get(tuple(int(math.floor(c / cell)) for c in point), [])), default=math.inf)\n"
       "        worst = max(worst, best)\n    return worst\n")),
    m("S/distance-every-facet", "G-R5.1", "each taxel's distance is searched over every selected facet (sliver fans: taxels x facets)",
      (PLACE, "        worst = max(worst, point_triangle_distance(point, *mesh.facet_points(facet)))\n",
       "        worst = max(worst, min(point_triangle_distance(point, *mesh.facet_points(f)) for f in selected))\n")),
    m("S/strain-every-facet", "G-R5.5", "the strain under the boards runs the exact overlap test on every chart facet",
      (PLACE, "        if value <= worst:\n            break  # sorted: no facet further down raises the maximum\n", "        if False:\n            break\n")),
    m("S/spacing-fixed", "G-R1.4", "the spacing tolerance stays 0.5% under a raised strain limit (fit proposals fail their map)",
      (PLACE, '    spacing_limit = max(SPACING_TOLERANCE, options["strain_limit"] + SPACING_CHORD_ERROR)\n', "    spacing_limit = SPACING_TOLERANCE\n")),
    m("S/overlay-chord", "G-R1.5", "the 3D overlay stops at an arc exit's chord (the tails on the part are cut short)",
      (PLACE, "            hit = chart_point_to_3d(chart, mesh, frame.to_chart(p))\n",
       "            hit = chart_point_to_3d(chart, mesh, frame.to_chart(p)) if frame.height_above_base(p) >= -1e-9 else None\n")),
    m("S/cli-map-options", "G-R2.3", "cli.py surface map ignores --options (the placement's always win)",
      (CLI, '            if args.options is not None:\n                header["options"] = options', '            if False:\n                header["options"] = options')),
    m("S/cli-pretty-recursion", "G-R2.4", "cli.py --pretty fails on a placement nested too deeply for the indenting encoder",
      (CLI, "    except RecursionError:\n        if not pretty:\n            raise\n", "    except ZeroDivisionError:\n        if not pretty:\n            raise\n")),
    m("S/cli-value-error-input", "G-R2.2", "cli.py surface reports an internal ValueError as an input error (exit 2, not 3)",
      (CLI, '    except OSError as error:\n        return 2, _failure("E_CLI_INPUT", str(error))\n',
       '    except (OSError, ValueError) as error:\n        return 2, _failure("E_CLI_INPUT", str(error))\n')),
    m("S/cli-pick-parses-twice", "G-R5.6", "cli.py surface --pick parses the STL outside the mesh cache (twice in all)",
      (CLI, "            mesh = load_mesh(header, data)\n", '            mesh = __import__("surface.mesh", fromlist=["read_stl"]).read_stl(data, unit=args.unit)\n')),
    m("S/digit-guard-quadratic", "G-R2.5", "the header digit guard searches from every digit (quadratic in a run's length)",
      (SURFACE_API, '_LONG_NUMBER = re.compile(rb"(?<![0-9])[0-9]{%d}" % (MAX_NUMBER_DIGITS + 1))', '_LONG_NUMBER = re.compile(rb"[0-9]{%d}" % (MAX_NUMBER_DIGITS + 1))')),
    m("S/mesh-cache-bends", "G-R5.4", "the mesh cache bound ignores the meshes' bend measurements",
      (SURFACE_API, "    return mesh.facet_count + len(mesh.bend_cache) // 2\n", "    return mesh.facet_count\n")),
    m("S/cli-base-long-side", "G-R2.2", "cli.py --base converts any run of digits with int() (an internal error past 4300 digits on 3.11+)",
      (CLI, '        if len(text) <= MAX_NUMBER_DIGITS:\n            try:\n                return {"side": int(text)}\n            except ValueError:\n                pass\n',
       '        return {"side": int(text)}\n')),
    m("S/placement-depth", "G-R2.4", "map takes a placement nested at any depth (its echo is beyond the CLI's encoders: exit 3, not 1)",
      (PLACE, "    if _nesting(placement, MAX_PLACEMENT_DEPTH) > MAX_PLACEMENT_DEPTH:\n", "    if False:\n")),
    m("S/map-tails-unchecked", "G-R1.1", "the map's containment check lets the body cross the exit",
      (PLACE, ', options["edge_margin_mm"], tail_roots=tail_roots)\n', ', options["edge_margin_mm"])\n')),
)


# --------------------------------------------------------------------------
# The masked taxel field (matrix.mask): phase P1, the contract; phase P2, the builders.
# --------------------------------------------------------------------------

MASKED_FIELD = (
    m("M/full-mask-kept", "mask P1", "a full-rectangle mask is kept (the unmasked design gets another build id)",
      (CORE, "    if rows is not None and len(mask) == rows and all(pair == [1, columns] for pair in mask):\n", "    if False:\n")),
    m("M/mask-on-generic", "mask P1", "the generic template accepts matrix.mask",
      (CORE, "                    elif path in OPTIONAL_FIELDS and template_of(data) in OPTIONAL_FIELD_TEMPLATES[path]:\n",
       "                    elif path in OPTIONAL_FIELDS:\n")),
    m("M/identity-no-mask", "mask P1", "the field mask is missing from the hashed identity (a masked and an unmasked build could share an id)",
      (CORE, '        identity["mask"] = MASK_VERSION\n', "        pass\n")),
    m("M/no-column-gap-check", "mask P1", "a column whose taxels skip a row passes validation (E_MASK_COLUMN_GAP never raised)",
      (CORE, "        elif active[-1] - active[0] + 1 != len(active):\n", "        elif False:\n")),
    m("M/inactive-gap-silent", "mask P1", "no W_MASK_INACTIVE_GAP for inactive crossings closer than 0.15 mm",
      (CORE, "                if separation < MASK_INACTIVE_GAP_WARNING_MM - _EPSILON:\n", "                if False:\n")),
    m("M/size-advice-rows", "mask P1", "the size advice of a masked design lowers matrix.rows or matrix.columns (the mask no longer fits)",
      (LAYOUT, "        single = single[:3]\n", "        pass\n")),
    m("M/row-frame-sides-swapped", "mask P1", "the Row-frame slots of equal and opposite tail sides swapped",
      (LAYOUT, "    if _equal_sides(design):\n        return [(columns - last, columns - first) for first, last in _row_spans(design)]\n",
       "    if not _equal_sides(design):\n        return [(columns - last, columns - first) for first, last in _row_spans(design)]\n")),
    m("M/class-no-taper", "mask P1", "the straight Row channel ignores the lane taper (every row must reach the channel side)",
      (LAYOUT, "        tau = max(0, math.ceil(round6(edge - active_x) / pitch_x - _FLOAT_NOISE_MM))\n", "        tau = 0\n")),
    m("M/class-no-column-rule", "mask P1", "the straight Column fan-out takes columns whose stub passes a row on its far side",
      (LAYOUT, "        if 1 <= row <= rows and slot >= spans[row - 1][0]:\n", "        if False:\n")),
    m("M/export-template-only", "mask P1", "the exports name only the template among the identity extras (no mask)",
      (GERBER, "    extras = {key: manifest[key] for key in engine_core.IDENTITY_EXTRAS if key in manifest}\n",
       '    extras = {key: manifest[key] for key in ("template",) if key in manifest}\n')),
    # Phase P2, the builders: the straight Row channel and Column fan-out of masked designs.
    m("M/no-class-gate", "mask P2", "a mask outside the straight construction classes passes the feasibility check (no E_MASK_ROUTING)",
      (LAYOUT, "    _, issue = mask_class(design, profile)\n    if issue is not None:\n        errors.append(issue)\n",
       "    _, issue = mask_class(design, profile)\n    if False:\n        errors.append(issue)\n")),
    m("M/row-stub-common-end", "mask P2", "every Row stub ends at the field's common left end, short of a row that steps away from the channel",
      (LAYOUT, "        fanout += [[lanes[logical - 1], round6(center_y)], [start, round6(center_y)]]\n",
       "        fanout += [[lanes[logical - 1], round6(center_y)], [active_x - rules.overhang, round6(center_y)]]\n")),
    m("M/column-stub-common-end", "mask P2", "every Column stub ends at the field's common bottom, short of a raised column's electrode",
      (LAYOUT, "    fanout.append([center, bottom])\n", '    fanout.append([center, plan["active"][1] - rules.overhang])\n')),
    m("M/no-lane-taper", "mask P2", "the masked Row field keeps the unmasked start (no slide toward the channel along the lane taper)",
      (LAYOUT, "    if any(lo for lo, _ in spans):\n", "    if False:\n")),
    m("M/band-fillers-dropped", "mask P2", "no fillers between consecutive bands (the window ring, P and F lose the gaps between electrodes)",
      (GEOMETRY, "        fillers.append(tuple(filler))\n", "        pass\n")),
    m("M/window-no-expansion", "mask P2", "the polygon field window is the electrodes themselves, without the coverlay expansion",
      (LAYOUT, "    grow = rules.expansion\n", "    grow = 0.0\n")),
    m("M/full-span-polygon", "mask P2", "a merged window becomes a polygon even when every span is the same (not today's rectangle)",
      (LAYOUT, '    if field["kind"] != "electrode_field_opening" or all(span == spans[0] for span in spans):\n',
       '    if field["kind"] != "electrode_field_opening":\n')),
    m("M/polygon-window-unturned", "mask P2", "apply_tail_side leaves a polygon window's points in the canonical frame",
      (LAYOUT, '            rect["points"] = [convert(point) for point in rect["points"]]\n', "            pass\n")),
    m("M/active-outline-unturned", "mask P2", "apply_tail_side leaves grid_registration.active_outline in the canonical frame",
      (LAYOUT, '        registration["active_outline"] = [convert(point) for point in registration["active_outline"]]\n', "        pass\n")),
    m("M/row-body-no-bottom-width", "mask P2", "the Row body above the expansion follows the field only (not today's width where the field is as wide as its bottom row)",
      (LAYOUT, "        right = max(end, xb) if end >= reach - _FLOAT_NOISE_MM else end\n", "        right = end\n")),
    m("M/row-body-rectangle", "mask P2", "the masked Row body keeps the bottom row's width all the way up (no staircase)",
      (LAYOUT, "        right = max(end, xb) if end >= reach - _FLOAT_NOISE_MM else end\n", "        right = max(reach, xb)\n")),
    m("M/column-body-rectangle", "mask P2", "the masked Column body keeps the full height above every column (no staircase)",
      (LAYOUT, "    tops = [body_top if abs(end - full) <= _FLOAT_NOISE_MM else end for _, _, _, end in slabs]\n",
       "    tops = [body_top for _ in slabs]\n")),
    m("M/taxel-mask-frame-slots", "mask P2", "grid_registration.taxel_mask written in Row-frame slots instead of the readout's net indices",
      (LAYOUT, '        "row_spans": [[first, last] for first, last in mask],\n',
       '        "row_spans": [[lo + 1, hi + 1] for lo, hi in row_frame_spans(design)],\n')),
    # Phase P2, the DRC and registration of masked boards.
    m("M/margin-to-bounding-box", "mask P2", "the masked active-field margin measured to the crossing region's bounding box (0 on a staircase outline)",
      (DRC, '    region = [list(map(float, point)) for point in board["grid_registration"]["active_outline"]]\n',
       '    region = bounds_corners(bounds_of(board["grid_registration"]["active_outline"]))\n')),
    m("M/no-outline-equality", "mask P2", "grid_registration.active_outline need not be the region the electrodes give",
      (DRC, "    if not _same_ring(region, _electrode_region(board, rules), epsilon):\n", "    if False:\n")),
    m("M/window-shape-unchecked", "mask P2", "a polygon field window need not be simple, rectilinear and orthogonally convex",
      (DRC, "        sound = not is_polygon or (ring_is_simple(ring) and is_rectilinear(ring, epsilon) and is_orthogonally_convex(ring))\n",
       "        sound = True\n")),
    m("M/bridge-by-bounding-box", "mask P2", "the coverlay bridge to a polygon window measured to its bounding box (0 in its staircase's empty corner)",
      (DRC, "            gap = _ring_gap(rings[first_index], rings[second_index], reach)\n",
       "            gap = box_gap(ring_boxes[first_index], ring_boxes[second_index])\n")),
    m("M/strict-own-net-skip", "mask P2", "the masked window-to-trace rule skips every route of a net the window lists (today's unmasked rule: vacuous on the field window)",
      (DRC, "        opening_index, a, b = ring_edges[edge_index]\n",
       '        opening_index, a, b = ring_edges[edge_index]\n        if net in openings[opening_index]["nets"]:\n            continue\n')),
    m("M/strict-no-clip", "mask P2", "the masked window-to-trace rule does not clip a route at its own contact or electrode",
      (DRC, "        zones = [(box[0] - grow, box[1] - grow, box[2] + grow, box[3] + grow) for box in own]\n", "        zones = []\n")),
    m("M/strict-own-window-edges-kept", "mask P2", "the masked window-to-trace rule keeps the window edges on a route's own feature (the clip boundary then measures the rule itself)",
      (DRC, "            remaining = [piece for c, d in remaining for piece in segment_parts_off_box_boundary(c, d, window, epsilon)]\n",
       "            pass\n")),
    m("M/strict-inside-unchecked", "mask P2", "a route deep inside another electrode's part of a polygon window passes the window-to-trace rule",
      (DRC, "        if point_in_polygon(middles[part_index], rings[opening_index]):\n", "        if False:\n")),
    m("M/exposure-by-bounding-box", "mask P2", "an electrode's exposure measured to the polygon window's bounding box",
      (DRC, "                margins.append(_box_ring_margin(box, ring, nearest[opening_index].get(feature_index), epsilon))\n",
       "                other = bounds_of(ring)\n                margins.append(min(box[0] - other[0], box[1] - other[1], other[2] - box[2], other[3] - box[3]))\n")),
    m("M/stack-not-mirrored", "mask P2", "the stack frame does not turn the physical top board over",
      (DRC, "    flip_x, flip_y = top and across_tail, top and not across_tail\n", "    flip_x, flip_y = False, False\n")),
    m("M/no-crossing-test", "mask P2", "the stacked electrodes' crossings are never compared with the taxel mask",
      (DRC, "            if (overlap_x > epsilon and overlap_y > epsilon) != active:\n", "            if False:\n")),
    m("M/masked-grid-along-unchecked", "mask P2", "a masked electrode's ends are not checked against its span of the taxel grid",
      (DRC, "        worst = max(worst, abs(box[long_axis] - start), abs(box[long_axis + 2] - end))\n", "        pass\n")),
    m("M/taxel-masks-not-compared", "mask P2", "the two boards' taxel masks are not compared",
      (DRC, '        "taxel_mask_identical": masks[0] is not None and masks[0] == masks[1],\n', '        "taxel_mask_identical": True,\n')),
    m("M/inactive-separation-unchecked", "mask P2", "electrodes touching at an inactive crossing pass the registration",
      (DRC, '        "inactive_crossings_separated": separation is None or separation > epsilon,\n', '        "inactive_crossings_separated": True,\n')),
    # Phase P2, the reviews' fixes: the masked grid across the electrodes, record 12's touching and cutout rules,
    # P inside the outline and the trace overlap report (the exporter's refusal of masked builds,
    # M/export-masked-ungated, went with phase P3, which exports them, and the map's, M/map-masked-ungated, with
    # phase P4, which maps them).
    m("M/masked-grid-across-unchecked", "mask P2 review", "a masked electrode moved or widened across its length passes the registration",
      (DRC, "        worst = max(worst, abs(box[across] - origin[across] - index * pitch_across), abs(box[across + 2] - box[across] - cell_across))\n",
       "        pass\n")),
    m("M/window-touch-one-vertex", "mask P2 review", "a polygon window touching the outline is judged by one vertex (one on the outline fails it)",
      (DRC, "    if not any(near):\n        return point_in_polygon(inner[0], outer)\n", "    if True:\n        return point_in_polygon(inner[0], outer)\n")),
    m("M/window-cutouts-unchecked", "mask P2 review", "a polygon window may overlap a routed cutout",
      (DRC, "        if not sound or not _swept_inside(ring, outline, epsilon) or any(_rings_touch(ring, cutout, epsilon) for cutout in cutouts):\n",
       "        if not sound or not _swept_inside(ring, outline, epsilon):\n")),
    m("M/region-outside-unchecked", "mask P2 review", "a crossing region P off the board (no outline edge in reach) passes the active-field margin",
      (DRC, "    if not point_in_polygon(region[0], outline) or any(point_in_polygon(region[0], cutout) for cutout in cutouts):\n", "    if False:\n")),
    m("M/trace-overlap-unmeasured", "mask P2 review", "the registration reports no Row trace running on a Column trace in the stack",
      (DRC, "            runs.setdefault((row_net, column_net), []).append(run)\n            areas.append(run * width)\n", "            pass\n")),
    m("M/trace-overlap-crossings-counted", "mask P2 review", "the trace overlap report counts crossings at an angle as runs",
      (DRC, "        if abs(ux * vy - uy * vx) > _PARALLEL_RAD * math.hypot(vx, vy):\n            continue\n", "        pass\n")),
    # Phase P3, the exporter: the polygon field window in the GTS and its read-back, the form checks of polygon
    # openings, the taxel field of ORDER_NOTES.txt and taxels.csv with its read-back.
    m("M/gts-polygon-bounding-box", "mask P3", "the GTS writes a polygon field window as its bounding rectangle (the coverlay opens over the inactive corner)",
      (GERBER, '            ring = opening["points"]\n',
       '            xs, ys = [point[0] for point in opening["points"]], [point[1] for point in opening["points"]]\n'
       '            ring = [[min(xs), min(ys)], [max(xs), min(ys)], [max(xs), max(ys)], [min(xs), max(ys)]]\n')),
    m("M/gts-polygon-unread", "mask P3", "the read-back compares a polygon field window's GTS region with itself instead of the ring",
      (GERBER, '    _same_regions(_GTS, gts["regions"], _opening_regions(board["layers"]["top_coverlay_openings"]))\n',
       '    _same_regions(_GTS, gts["regions"], [region[:-1] if opening.get("shape") == "polygon" else expected for region, opening, expected in '
       'zip(gts["regions"], board["layers"]["top_coverlay_openings"], _opening_regions(board["layers"]["top_coverlay_openings"]))])\n')),
    m("M/polygon-kind-unchecked", "mask P3", "any coverlay opening may be a polygon, the gang contact window included",
      (GERBER, '    if opening.get("kind") != "electrode_field_opening":\n', "    if False:\n")),
    m("M/polygon-on-unmasked-board", "mask P3", "a polygon field window passes the form check on a board without a taxel mask",
      (GERBER, '    if not isinstance(registration, Mapping) or "taxel_mask" not in registration:\n', "    if False:\n")),
    m("M/polygon-rect-fields-kept", "mask P3", "a polygon opening may carry rectangle fields (a reader that knows only rectangles then opens the box)",
      (GERBER, "    if present:\n", "    if False:\n")),
    m("M/polygon-ring-unchecked", "mask P3", "a polygon field window need not be a simple ring (a self-crossing region is written)",
      (GERBER, "    _check_ring(points, label)\n", "    pass\n")),
    m("M/polygon-off-grid", "mask P3", "a polygon window's vertices need not lie on the 1e-6 mm grid",
      (GERBER, "    if any(abs(float(value) - round(float(value), 6)) > _GRID_NOISE_MM for point in points for value in point):\n", "    if False:\n")),
    m("M/polygon-slanted-edges", "mask P3", "a polygon window may have edges that are neither horizontal nor vertical",
      (GERBER, "        if first[0] != second[0] and first[1] != second[1]:\n", "        if False:\n")),
    m("M/polygon-clockwise", "mask P3", "a clockwise polygon window passes the form check",
      (GERBER, "    if twice_area <= 0:\n", "    if False:\n")),
    m("M/taxels-active-inverted", "mask P3", "taxels.csv marks the active positions 0 and the inactive ones 1",
      (GERBER, "1 if first <= column <= last else 0))\n", "0 if first <= column <= last else 1))\n")),
    m("M/taxels-not-written", "mask P3", "a masked build's review bundle has no taxels.csv",
      (GERBER, '    return {} if build["taxel_mask"] is None else {_TAXELS: _taxels(build).encode("ascii")}\n', "    return {}\n")),
    m("M/taxels-unread", "mask P3", "taxels.csv is not read back against the boards",
      (GERBER, "        _check_taxel_map(files.get(_TAXELS), build)\n", "        pass\n")),
    m("M/taxel-note-unchecked", "mask P3", "ORDER_NOTES.txt need not state a masked build's taxel field",
      (GERBER, "    phrases += _taxel_field_phrases(build)\n", "    pass\n")),
    m("M/taxel-note-positions", "mask P3", "ORDER_NOTES.txt states the R x C positions as the taxel count",
      (GERBER, "_taxel_field(registration['active_taxel_count'], mask['rows'], mask['columns'])",
       "_taxel_field(mask['rows'] * mask['columns'], mask['rows'], mask['columns'])")),
    # Phase P4, CAD mode's masked fields (surface/fill.py, the fit option shape: fill), the masked map, the readers
    # (surface/reader.py) and the web client's mask.
    m("M/fill-taxels-positions", "mask P4", "a masked proposal counts its R x C positions as its taxels",
      (FILL, '            "taxels": active,\n            "pitch_x_mm": pitch,\n', '            "taxels": rows * columns,\n            "pitch_x_mm": pitch,\n')),
    m("M/fill-field-bounding-box", "mask P4", "a masked proposal's field outline is the bounding rectangle, not P",
      (FIT, "        outlines[\"field\"] = field_polygon(result, field_origin)\n", "        pass\n")),
    m("M/fill-no-peel", "mask P4", "a masked candidate whose real outline leaves the surface is dropped instead of peeled",
      (FILL, '    if point is not None and candidate.get("peels", 0) < PEEL_RETRIES:\n', "    if False:\n")),
    m("M/fill-mask-mirrored", "mask P4", "the masked candidate's row spans are written in slot order, not as COL indices (COL_c is slot C - c)",
      (FILL, "    mask = None if full else tuple((columns - high, columns - low) for low, high in spans)\n    active = 0\n",
       "    mask = None if full else tuple((low + 1, high + 1) for low, high in spans)\n    active = 0\n")),
    m("M/fill-no-edge-inset", "mask P4", "the exact free space lets a staircase corner touch the surface's edge (the realize decides it by float noise)",
      (FILL, "        self.margin = float(margin) + fit.EDGE_INSET_MM\n", "        self.margin = float(margin)\n")),
    m("M/fill-band-half-pitch", "mask P4", "a row's band ends half a pitch above it (the probe's band: a step's dilated corner is not checked)",
      (FILL, "    up = max(pitch / 2, half + margin)\n", "    up = pitch / 2\n")),
    m("M/fill-no-taper", "mask P4", "every masked row starts at the Row channel (no lane taper)",
      (FILL, "        taus = [[max(0, math.ceil(round6(width - point) / step - _NOISE)) for width in widths] for point in points]\n",
       "        taus = [[0 for width in widths] for point in points]\n")),
    m("M/fill-not-merged", "mask P4", "the fill fit proposes masks only (a rectangle with more taxels is lost: worse than shape rectangle)",
      (FILL, "    pool = [(_rectangle_rank(c), c) for c in rectangles] + [(c[\"rank\"], c) for c in masked]\n",
       "    pool = [(c[\"rank\"], c) for c in masked]\n")),
    m("M/fill-far-ends-unclipped", "mask P4", "the masked rows keep their own far ends (far ends that recede going down are out of the straight class)",
      (FILL, "        current = min(current, ends[j])\n", "        current = ends[j]\n")),
    # M/fill-shaped-64 (masked fields up to 64 rows against the 32 x 32 cap) retired with P5-diagonal-bus.md section 21:
    # shaped fields take the rectangles' caps (M/sec21-walk-cap-32 puts the old cap back).
    m("M/map-masked-all-crossings", "mask P4", "the map of a masked design lists every R x C position as a taxel",
      (PLACE, "            if min(rx1, cx1) - max(rx0, cx0) > 1e-9 and min(ry1, cy1) - max(ry0, cy0) > 1e-9:\n", "            if True:\n")),
    m("M/map-masked-mirror", "mask P4", "the map of a masked design places its taxels mirrored across the field",
      (PLACE, "            xs = [x + shift_x for x, _ in corners]\n", "            xs = [shift_x - x for x, _ in corners]\n")),
    m("M/map-mask-record-blind", "mask P4", "taxel_mask_matches_design compares the design's mask with itself",
      (PLACE, '    found = {(item["row"], item["column"]) for item in taxels}\n', "    found = expected\n")),
    m("M/map-taxels-positions", "mask P4", "the map of a masked design wants R x C taxels on the surface",
      (PLACE, "    if mask is not None:\n        count = 0\n", "    if False:\n        count = 0\n")),
    m("M/reader-frame-16", "mask P4", "every reader's frame index takes 16 sense lines per drive line (the FlexiTac's)",
      (READER, '        "frame_index": (drive_index - 1) * sense + (sense_index - 1),\n', '        "frame_index": (drive_index - 1) * 16 + (sense_index - 1),\n')),
    m("M/reader-auto-largest", "mask P4", "reader auto takes the largest reader instead of the smallest that holds the readout",
      (READER, "        return next((name for name in READERS if holds(rows, columns, name)), None)\n",
       "        return next((name for name in reversed(list(READERS)) if holds(rows, columns, name)), None)\n")),
    m("M/reader-sides-swapped", "mask P4", "the Row lines take the drive connector when they fit the sense one",
      (READER, '        return {"row_pins": sense, "column_pins": drive}\n', '        return {"row_pins": drive, "column_pins": sense}\n')),
    m("M/reader-legacy-connector", "mask P4", "the legacy option connector: flexitac no longer sizes the tails for the FlexiTac",
      (READER, "        options[\"reader\"] = LEGACY_CONNECTOR[legacy]\n", "        options[\"reader\"] = \"none\"\n")),
    # M/fill-generic-allowed (shape fill accepted on the generic template) retired with section 26.16: CAD mode has no
    # generic template (M/sec26-cad-only-accepted refuses it again if it came back).
    m("M/web-payload-drops-mask", "mask P4", "Generate posts the form without the proposal's mask (the build is not the proposal's)",
      (WEB, "    if (state.mask && state.design?.template_id === MASK_TEMPLATE) matrix.mask = state.mask;\n",
       "    if (false) matrix.mask = state.mask;\n")),
    m("M/web-rows-edit-keeps-mask", "mask P4", "a rows or columns edit keeps the mask (it no longer has a span per row)",
      (WEB, '    if (target && ["rows", "columns"].includes(target.id)) clearMask(`${target.id} changed`);\n', "")),
    # The fixes of the P4 reviews: the reader caps the walk, the search does not depend on the placement or the
    # role option, no dominated proposal, the metrics name the map's reader, and the web client's mask and shape.
    m("M/fill-reader-uncapped", "mask P4 review", "a named reader does not cap the masked walk (16x16 then finds fewer taxels than max_rows/max_columns 16)",
      (READER, "    if option not in READERS:\n        return [(rows_cap, columns_cap)]\n", "    if True:\n        return [(rows_cap, columns_cap)]\n")),
    m("M/reader-metrics-choose", "mask P4 review", "metrics.reader is the option's choice, so a 16 x 32 readout without a reader reads null where the map names the FlexiTac",
      (READER, "    return of_design(option, row_pins, column_pins)\n", "    return choose(rows, columns, option)\n")),
    m("M/fill-seeds-placed-by-option", "mask P4 review", "the masked search takes the rectangles' phases at the placement option only (the count then depends on it)",
      (FILL, "    for placement in SEED_PLACEMENTS:\n", "    for placement in (options[\"placement\"],):\n")),
    m("M/fill-seeds-any-role", "mask P4 review", "each role's lattices take the phases of the best rectangles of either role (auto then finds less than one role alone)",
      (FILL, '        found = [c for c in rectangles if c["side"]["index"] == side["index"] and c["angle_deg"] == angle and c["role"] == role]\n',
       '        found = [c for c in rectangles if c["side"]["index"] == side["index"] and c["angle_deg"] == angle]\n')),
    m("M/fill-threshold-across-roles", "mask P4 review", "a role's search prunes on the other role's masks too",
      (FILL, "        items = self.items.get(role, {})\n", "        items = {(r, key): item for r in sorted(self.items) for key, item in self.items[r].items()}\n")),
    m("M/fill-fine-frames-across-roles", "mask P4 review", "the fine phases run on the best frames of either role, for each role",
      (FILL, "        best_frames = sorted((item for item in frame_best.values() if item[3] == role), key=lambda item: search_rank(item[0]))[:FINE_FRAMES]\n",
       "        best_frames = sorted(frame_best.values(), key=lambda item: search_rank(item[0]))[:FINE_FRAMES]\n")),
    m("M/fill-dominated-kept", "mask P4 review", "the fill fit proposes a field an earlier proposal dominates (as many taxels on no more Row and Column lines)",
      (FILL, '        if metrics["taxels"] >= taxels and metrics["rows"] <= rows and metrics["columns"] <= columns:\n', "        if False:\n")),
    m("M/web-template-clears-mask", "mask P4 review", "a switch to the Rectangular mode drops the mask (back in CAD mode the form no longer builds the proposal)",
      (WEB, "    const kept = controls.map(control => [control, control.value]);\n",
       "    if (id !== MASK_TEMPLATE) clearMask(`the template changed to ${id}`);\n    const kept = controls.map(control => [control, control.value]);\n")),
    m("M/web-mask-issues-unshown", "mask P4 review", "the server's issues at matrix.mask are shown nowhere (no control carries them)",
      (WEB, "    state.maskIssues = maskIssuesOf(validation);\n", "    state.maskIssues = [];\n")),
    m("M/web-full-field-inert", "mask P4 review", "the mask note's 'Use the full field' does nothing",
      (WEB, '  $("clearMask").addEventListener("click", () => { clearMask("you chose the full field"); onFormEdit(null); });\n', "")),
    # M/web-shape-on-generic (Field shape enabled on the Rectangular board rules) retired with section 26.16: neither
    # control exists.
)


# --------------------------------------------------------------------------
# The diagonal Row bus (claude/specs/masked-field/P5-diagonal-bus.md): phase P5a, the primitives.
# --------------------------------------------------------------------------

BUS = "engine/bus.py"

DIAGONAL = (
    m("M/bus-pop-collinear", "mask P5a", "the west chain keeps collinear points (pops on cross < 0 only)",
      (BUS, "        while len(chain) >= 2 and cross(chain[-2], chain[-1], point) <= 0:\n",
       "        while len(chain) >= 2 and cross(chain[-2], chain[-1], point) < 0:\n")),
    m("M/bus-slant-no-allowance", "mask P5a", "slanted segments are offset by the distance alone, without the 2 nm allowance",
      (BUS, "ux, uy, uy, -ux, distance_nm + (SLANT_ALLOWANCE_NM if slanted else 0))\n", "ux, uy, uy, -ux, distance_nm)\n")),
    m("M/bus-keepout-no-continuation", "mask P5a", "a lane's keep-out leaves out its continuation (the next lane cuts the bend; D2 measured route-route 0.0476 on the disk)",
      (BUS, "    return lane_offset([*chain, follow], distance_nm) + box_corners(", "    return lane_offset(list(chain), distance_nm) + box_corners(")),
    m("M/bus-keepout-no-start-box", "mask P5a", "a lane's keep-out leaves out the box around its start (a lane from a narrower row above cuts the electrode end)",
      (BUS, "    return lane_offset([*chain, follow], distance_nm) + box_corners(grow((chain[0][0], chain[0][1], chain[0][0], chain[0][1]), distance_nm))\n",
       "    return lane_offset([*chain, follow], distance_nm)\n")),
    m("M/bus-round-nearest", "mask P5a", "offset vertices are rounded to the nearest grid value instead of away from the chain",
      (BUS, "    if direction == 0 or abs(value - nearest) < _GRID_NOISE_NM:\n", "    if True:\n")),
    m("M/bus-sharp-bevel", "mask P5a", "a convex turn beyond 120 degrees takes a bevel (it cuts within about half the distance of the vertex)",
      (BUS, "        first = (one.nx + one.ux, one.ny + one.uy)\n        second = (two.nx - two.ux, two.ny - two.uy)\n",
       "        first = (one.nx, one.ny)\n        second = (two.nx, two.ny)\n")),
)

DIAGONAL_ENGINE = "engine/diagonal.py"

DIAGONAL += (
    # Phase P5b, re-expressed for diagonal-bus/2 (section 12 of the plan): the bands, the contract, the DRC gate and the
    # tail rules of the registration.
    m("M/diag-own-zone-corner", "mask P5b", "a lane may leave its own zone short of its outer-bottom corner (the plan measured strict record 14 at 0.1389 at 1.25 / 0.8 mm)",
      (DIAGONAL_ENGINE, "        points.append(corner)\n", "")),
    m("M/diag-corner-start", "mask P5b", "a lane starts at its electrode end's top corner wherever nothing straddles the centre line from above",
      (DIAGONAL_ENGINE, "    if below and not above:\n        return (x, top)\n", "    if not above:\n        return (x, top)\n")),
    m("M/diag-no-hold", "mask P5b", "the Row tail's sides do not hold straight above the tail root (the plan measured route-to-outline 0.066)",
      (DIAGONAL_ENGINE, "    return round6(rules.copper_to_edge + rules.finger_width / 2 + rules.offset_allowance)\n", "    return 0.0\n")),
    m("M/diag-gate-off", "mask P5b", "the DRC no longer treats a diagonal-bus board as masked (without its mask records strict record 14 goes vacuous)",
      (DRC, '    masked = "taxel_mask" in board["grid_registration"] or _row_bus_kind(board) == ROW_BUS_VERSION\n',
       '    masked = "taxel_mask" in board["grid_registration"]\n')),
    m("M/diag-identity-extra", "mask P5b", "a design with routing.row_sides keeps the straight channel's identity (no row_bus extra)",
      (CORE, '        identity["row_bus"] = ROW_BUS_VERSION\n', "        pass\n")),
    m("M/diag-fold-order", "mask P5b", "the contacts keep ROW_01..ROW_R in order instead of the folded order of the lanes",
      (DIAGONAL_ENGINE, '    contact_order = [f"ROW_{k:02d}" for k in (reversed(order) if flip else order)]\n',
       '    contact_order = [f"ROW_{k:02d}" for k in range(1, geo.R + 1)]\n')),
    # M/diag-generic-accepted (routing.row_sides accepted on generic designs) retired with P5-diagonal-bus.md section 18,
    # which accepts it there: M/rect-generic-refused is its inverse.
    m("M/diag-own-zone-trace-space", "mask P5b", "inside its own zone a lane may come within the trace space of another row's electrode",
      (DIAGONAL_ENGINE, " + geo.electrode_points(k, deep, start[1])\n", "\n")),
    # M/diag-mirror-contacts (the mirrored build taking the tail's near end) re-expressed by M/sec27-mirror-dropped on
    # diagonal-bus/10's line (P5-diagonal-bus.md section 27).
    m("M/diag-no-flip", "mask P5b", "a one-sided bus is always built on ROW_01's side with both",
      (DIAGONAL_ENGINE, '    geo = _Geo(design, rules, flip=sides != "both" and sides != near)\n', "    geo = _Geo(design, rules, flip=False)\n")),
    m("M/diag-split-halves", "mask P5b", "both sides split the rows in halves instead of alternately",
      (DIAGONAL_ENGINE, "        near_rows = [k for k in range(1, geo.R + 1) if k % 2 == 1]\n        far_rows = [k for k in range(1, geo.R + 1) if k % 2 == 0]\n",
       "        near_rows = [k for k in range(1, geo.R + 1) if k <= (geo.R + 1) // 2]\n        far_rows = [k for k in range(1, geo.R + 1) if k > (geo.R + 1) // 2]\n")),
    m("M/diag-window-warning", "mask P5b", "no W_STACK_TRACE_WINDOW for a stacked trace closer to the other board's window than the opening-to-trace rule",
      (DRC, "        elif gap is not None and gap < rules.opening_to_trace - epsilon:\n", "        elif False:\n")),
    m("M/diag-trace-over-electrode", "mask P5b", "a stacked trace over the other board's electrode is not counted",
      (DRC, "        if segment_box_distance(c, d, box) - radius <= epsilon:\n", "        if False:\n")),
    m("M/diag-infeasible-uncaught", "mask P5b", "an infeasible bus raises out of generate_design instead of E_ROW_BUS_INFEASIBLE",
      (CORE, "    except RowBusInfeasible as infeasible:\n", "    except KeyError as infeasible:\n")),
    # Phase P5c, the exports: the taxel map and the order note of an unmasked bus, the review manifest's record of the
    # bus and its read-back against pinout.csv.
    m("M/export-bus-no-taxel-map", "mask P5c", "an unmasked diagonal Row bus gets no taxel map (its boards carry the full field's mask, so its export fails)",
      (GERBER, "    if mask is None and row_bus(design):\n", "    if False:\n")),
    m("M/export-full-field-noted", "mask P5c", "the order notes state an unmasked bus's full field as a masked taxel field, writer and read-back alike",
      (GERBER, '    if registration["active_taxel_count"] == mask["rows"] * mask["columns"]:\n        return []\n', ""),
      (GERBER, "    if active == len(mask) * columns:\n        return []\n", "")),
    m("M/export-bus-unrecorded", "mask P5c", "the review manifest leaves out the bus's record (construction.row_bus, the contact order and its pins)",
      (GERBER, "        **_row_bus_entry(build),\n", "")),
    m("M/export-row-contacts-unread", "mask P5c", "pinout.csv is not read back against the folded Row contact order",
      (GERBER, '        _check_row_contacts(files["pinout.csv"], build)\n', "        pass\n")),
    m("M/export-row-pins-by-position", "mask P5c", "the record numbers the Row contacts' pins by position (ascending pins), whatever channel_order says",
      (GERBER, '            "row_contact_pins": [pad["pin"] for pad in contacts[: len(order)]],\n',
       '            "row_contact_pins": list(range(1, len(order) + 1)),\n')),
    # The P5 reviews' fixes: the record's flat lanes and relative narrow tip, and opposite tails only (their mutant of
    # the stack trace gap kept from the raised Column stubs is retired with that keep-out, the plan's section 14.2).
    m("M/diag-flat-rows-unlisted", "mask P5 review", "construction.row_bus.flat_lane_rows never lists a row (the disk's enclosed rows escape flat)",
      (DIAGONAL_ENGINE, "            if any(math.atan2(abs(step[0]), abs(step[1])) > geo.cap + 1e-12 for step in steps):\n",
       "            if False:\n")),
    m("M/diag-tip-excess-clause", "mask P5 review", "the relative narrow tip is the plan's least-excess clause (false on the disk built on ROW_01's side)",
      (DIAGONAL_ENGINE, "    relative = all(\n        width >= widths[0] - 1e-6 for width, field in zip(widths, field_widths) if field >= field_widths[0] - 1e-6\n    )\n",
       "    relative = min(excesses) >= excesses[0] - 1e-6\n")),
    m("M/diag-tip-absolute", "mask P5 review", "the relative narrow tip ignores the field (every row's board against the tip's)",
      (DIAGONAL_ENGINE, " for width, field in zip(widths, field_widths) if field >= field_widths[0] - 1e-6\n", " for width in widths\n")),
    m("M/diag-tails-any-unequal", "mask P5 review", "E_ROW_BUS_TAILS for any unequal tail sides (a quarter turn gets it beside E_TAIL_SIDE_PARALLEL)",
      (CORE, '        elif row_sides != CHANNEL and len(sides) == 2 and _opposite_tails(sides["row_side"], sides["column_side"]):\n',
       '        elif row_sides != CHANNEL and len(sides) == 2 and sides["row_side"] != sides["column_side"]:\n')),
    # The tail redesign (diagonal-bus/2, the plan's section 12): every lane straight down below the field, the staggered
    # fans and their guards, the funnel under the body, the one-sided tail under the band, and the registration's field
    # window (its fallback beside the Column tail, the Column tail's side and neck and the 1.0 mm tail rules retired
    # with diagonal-bus/3's stacked tails).
    m("M/diag-cut-off", "mask P5f review", "the lanes keep diagonal-bus/1's corners up to 0.3 mm below the field (three bends below it)",
      (DIAGONAL_ENGINE, "    if not raised:\n        chains = _cut_at_field(", "    if False:\n        chains = _cut_at_field(")),
    m("M/diag-cut-into-keepout", "mask P5f review", "a lane turns down on the field's edge where its ray cuts the stacked Column windows' keep-out (thin rows)",
      (DIAGONAL_ENGINE, "                        if bus.segment_enters((x, 0), (x, low), box):\n                            x, moved = box[0], True\n",
       "                        if False:\n                            x, moved = box[0], True\n")),
    m("M/diag-raised-always", "mask P5f review", "the bottom row's corner is raised onto the field's edge before the onion (the bands move up to 0.48 mm, the tip changes)",
      (DIAGONAL_ENGINE, "        built = _build(design, profile, geo, near_rows, far_rows, raised=False)\n",
       "        built = _build(design, profile, geo, near_rows, far_rows, raised=True)\n")),
    m("M/diag-fan-pitch", "mask P5f", "the fans run a grid step closer than the bundle pitch (no allowance for their bends' rounding)",
      (DIAGONAL_ENGINE, "    step = geo.bp + _FAN_ALLOWANCE_MM\n", "    step = geo.bp - _GRID_STEP_MM\n")),
    m("M/diag-fan-unstaggered", "mask P5f", "every lane of a run turns into its fan at the window level (no stagger behind the front)",
      (DIAGONAL_ENGINE, "            s = max(s, previous + step)\n", "            s = s\n")),
    m("M/diag-fan-cap-entry-angle", "mask P5f", "the fans may run at the Column fan-out's entry angle (Row traces along Column traces)",
      (DIAGONAL_ENGINE, "    caps = [cap for cap in geo.caps if abs(math.degrees(cap) - entry) > ENTRY_ANGLE_GUARD_DEG + _NOISE_MM]\n",
       "    caps = list(geo.caps)\n")),
    m("M/diag-fan-clash-ignored", "mask P5f", "lanes closer than the bundle pitch below the field build anyway",
      (DIAGONAL_ENGINE, "    if clash is not None:\n        raise RowBusInfeasible(", "    if False:\n        raise RowBusInfeasible(")),
    m("M/diag-landing-off-by-one", "mask P5f", "the last lane of the contact order lands one contact pitch beyond its contact",
      (DIAGONAL_ENGINE, "    contact = {k: round6(tail_x + rules.side_offset + (first + index) * rules.pitch) for index, k in enumerate(order)}\n",
       "    contact = {k: round6(tail_x + rules.side_offset + (first + index + (index == len(order) - 1)) * rules.pitch) for index, k in enumerate(order)}\n")),
    # M/diag-off-centre-split (the funnel's split under the near band's innermost lane), M/diag-tail-not-flush (one side's
    # outer contact a pitch outside the outermost lane) and M/diag-reader-far-contacts (a mirrored reader tail's rows at its
    # far end from the band, the tail under the band) retired with diagonal-bus/10 (P5-diagonal-bus.md section 27): the
    # split midway between the innermost lanes and the tail under the band are gone (M/sec27-split-midway and
    # M/sec27-under-band put them back), and a mirrored reader tail's rows lie at its far end by the rule.
    m("M/diag-tail-side-slant", "mask P5f review", "a tail side beyond the envelope slants out to it however flat (a reader tail wider than the field and its bands, "
      "centred under it: a long diagonal edge out to its side)",
      (DIAGONAL_ENGINE, "        if len(chain) > 1 and abs(seed - chain[-2][0]) <= chain[-2][1] - chain[-1][1]:\n", "        if len(chain) > 1:\n")),
    m("M/diag-tail-slant-above-field", "mask P5f review", "a tail side's slant out to the tail starts above F's bottom (it moves the band beside the bottom rows)",
      (DIAGONAL_ENGINE, "        upper, lower = _split_at(chain, y_field)\n        if lower:\n            chain = upper + lower[1:]\n", "")),
    m("M/diag-window-uncounted", "mask P5f", "a stacked trace over the other board's field window (between its electrodes) is not counted",
      (DRC, "        if gap <= epsilon:\n            over_windows += 1\n", "")),
    m("M/diag-window-merged-only", "mask P5f", "the field window is the merged opening only: one opening per electrode is no window",
      (DRC, '        if opening["kind"] in ("electrode_field_opening", "sensor_electrode_opening")\n    ]\n',
       '        if opening["kind"] == "electrode_field_opening"\n    ]\n')),
    m("M/diag-electrode-gate", "mask P5f review", "a stacked trace over the other board's electrode fails the registration only when it also lies over a window",
      (DRC, "        if windows or electrodes:\n", "        if windows:\n")),
    m("M/diag-electrode-per-pair", "mask P5f review", "a trace part over three electrodes counts three times (the electrode count per pair, the window count per part)",
      (DRC, "            over.add(part_index)\n", "            over.add((part_index, electrode_index))\n")),
    # The stacked tails (diagonal-bus/3, the plan's section 13): the Column board is the straight one, the funnel's Row
    # tail centred under the body, and the registration keeps the field and one exit side, not a tail gap.
    m("M/diag-column-necked", "mask P5g", "the Column board's tail root lies 1.0 mm lower than the straight board's (diagonal-bus/2's neck)",
      (DIAGONAL_ENGINE, "    plan = dict(column_plan(design, column_profile(profile) if capped else profile))\n",
       "    plan = dict(column_plan(design, column_profile(profile) if capped else profile))\n"
       "    plan[\"tail_top\"], plan[\"tip\"] = round6(plan[\"tail_top\"] - 1.0), round6(plan[\"tip\"] - 1.0)\n")),
    m("M/diag-column-straight-classes", "mask P5g", "the Column board records the straight classes (its pair builds the diagonal Row bus)",
      (DIAGONAL_ENGINE, "    plan[\"mask_class\"] = CLASSES\n", "    plan[\"mask_class\"] = {\"row\": \"straight\", \"column\": \"straight\"}\n")),
    # M/diag-tail-off-centre-pitch (with both the Row tail a contact pitch off the funnel's split) retired with
    # diagonal-bus/10's centred tail (P5-diagonal-bus.md section 27): M/sec27-off-by-pitch, in every side mode.
    m("M/diag-registration-unchecked", "mask P5g", "the registration no longer fails a stacked trace over the other board's electrodes or field window",
      (DRC, "        if windows or electrodes:\n", "        if False:\n")),
    m("M/diag-tail-sides-unchecked", "mask P5g", "the registration accepts tails that leave on different sides",
      (DRC, "    if sides[0] != sides[1]:\n", "    if False:\n")),
    m("M/diag-tail-overlap-unreported", "mask P5g", "the registration reports no overlap of the stacked tails",
      (DRC, "    keys[\"tail_overlap_width_mm\"] = round6(width) if meet else 0.0\n", "    keys[\"tail_overlap_width_mm\"] = 0.0\n")),
    # One outline over the field (diagonal-bus/4, the plan's section 14): both boards take the union of their outlines
    # down to F's bottom, each its own below, and the registration checks that the two coincide there.
    m("M/diag-shared-none", "mask P5h", "each board keeps its own outline down to the tail roots (no shared outline; the Row board still records the level)",
      (DIAGONAL_ENGINE, "    ring, smallest = _share_outline(geo, owns, column, plan, level)\n",
       "    ring, smallest = fillet_concave_corners(owns[0], rules.fillet_radius, arc_step_rad=rules.arc_step)\n")),
    # M/diag-shared-level-field-edge and M/diag-shared-level-window (the shared outline cut at the field's bottom edge
    # or at its window level, above F's bottom) retired with P5-diagonal-bus.md section 20, whose level is the tails'
    # roots: M/sec20-shared-at-field cuts it at F's bottom, diagonal-bus/7's level.
    m("M/diag-shared-row-only", "mask P5h", "the shared outline is the Row board's alone (the Column body beyond it, the disk's lower corners, is cut off)",
      (DIAGONAL_ENGINE, "    shared, used = _union_above([own, upper], level, rules, corners, depth, flank=flank)\n",
       "    shared, used = _union_above([own], level, rules, corners, depth, flank=flank)\n")),
    m("M/diag-shared-joins-sharp", "mask P5h", "a board's steps in below the shared outline keep their concave corners sharp (no R0.5 fillet)",
      (DIAGONAL_ENGINE, "    fixed = list(shared) + [point for point in ring if tuple(point) not in joined]\n", "    fixed = list(path)\n")),
    m("M/diag-shared-no-ear", "mask P5h", "under the other board's fillet into a tail wider than the field a board steps in along the level (a cusp), not a fillet radius lower",
      (DIAGONAL_ENGINE, "            if dx > dy:\n", "            if False:\n"),
      expect="survive", reason="equivalent since diagonal-bus section 20 (the verification of the merge of 2026-11-17): the level lies below the "
      "union's fillets into the tails, where _run_on runs the union's side straight down or along a side steeper than 45 degrees, so the "
      "shared path never ends heading outward (dx > dy): none of the 1306 splices of the named corpus, the regressions and 300 seeded "
      "designs, nor of 1200 more seeded designs, the largest dx - dy -1e-6 mm"),
    m("M/diag-shared-unchecked", "mask P5h", "the registration does not check that the two outlines coincide over the field",
      (DRC, "    keys[\"outlines_coincide_over_field\"] = deviation is not None and deviation <= epsilon\n", "    keys[\"outlines_coincide_over_field\"] = True\n"),
      (DRC, "    elif deviation > epsilon:\n", "    elif False:\n")),
    m("M/diag-shared-unrecorded-passes", "mask P5h", "a Row board without the shared level registers clean (the outline check skipped)",
      (DRC, "    if deviation is None:\n        errors.append((", "    if False:\n        errors.append((")),
    # The Row lanes beside the field (diagonal-bus/4 with the user's later decisions, the plan's section 14.2): the
    # stacked Column copper is no keep-out, and on a receding field each lane follows the field inward.
    m("M/diag-copper-in-k", "mask P5h", "the stacked Column copper is back in the bands' keep-out (0.15 mm from the Column stubs: the disk's enclosed rows leave flat across them, its bands 22 mm wide)",
      (DIAGONAL_ENGINE, "    boxes = windows  # the stacked Column copper is no keep-out: the boards may overlap outside the field\n",
       "    boxes = list(windows)\n"
       "    for route in column[\"layers\"][\"top_copper\"][\"routes\"]:\n"
       "        points = [[round6(p[0] - plan[\"active\"][0]) if geo.flip else round6(geo.aw - round6(p[0] - plan[\"active\"][0])), round6(p[1] - plan[\"active\"][1])] for p in route[\"points\"]]\n"
       "        for a, b in zip(points, points[1:]):\n"
       "            grow = float(route[\"width_mm\"]) / 2 + ceil6(max(geo.ts, 0.15) + geo.tw / 2 + _GRID_STEP_MM)\n"
       "            if max(a[1], b[1]) > y_hug:\n"
       "                boxes.append(bus.nm_box(min(a[0], b[0]) - grow, max(min(a[1], b[1]), y_hug), max(a[0], b[0]) + grow, max(a[1], b[1])))\n")),
    m("M/diag-hug-off", "mask P5h", "on a receding field every lane runs straight down from its westmost point (diagonal-bus/1's skirt: the disk's bands 11 mm farther out, its Row root 4.5 mm deeper)",
      (DIAGONAL_ENGINE, "        if hug is not None and hug - reach > _HUG_MIN_NM and start[1] > low:\n", "        if False:\n")),
    m("M/diag-hug-no-inner-crossings", "mask P5h", "a lane following the field inward ignores where the inner lanes' offsets cross the field's bottom edge (it comes closer than the bundle pitch)",
      (DIAGONAL_ENGINE, "        edge = [point[0] for point in points if point[1] <= low] + _crossings(offsets, low)\n",
       "        edge = [point[0] for point in points if point[1] <= low]\n")),
    m("M/diag-hug-no-cap", "mask P5h", "a lane following the field inward may lean flatter than the taper cap toward the field's bottom edge",
      (DIAGONAL_ENGINE, "            hug = min([hug] + [x + y * run // _RUN_SCALE for x, y in [*points, start] if low < y <= start[1]])\n", "            pass\n")),
    m("M/bus-hug-turn-mitred", "mask P5h", "a lane's inward turn takes the mitre (the lanes nested around it spread outward by 1 / cos(turn / 2) each)",
      (BUS, "        if before[0] > corner[0] < after[0]:\n", "        if False:\n")),
    # Regular outlines (diagonal-bus/5, the plan's section 15): no corner flatter than 5 degrees but on a fillet or the
    # tail; a flatter run becomes one straight edge outside it.
    m("M/diag-regular-off", "mask P5k", "the outlines are not made regular (diagonal-bus/4's runs of flat vertices: the crank's slanted side, 247 of 325)",
      (DIAGONAL_ENGINE, "    points = [[float(point[0]), float(point[1])] for point in ring]\n",
       "    return [[float(point[0]), float(point[1])] for point in ring]\n")),
    m("M/diag-regular-threshold-ignored", "mask P5k", "only vertices that do not turn at all merge (the grid's noise): the soft finger's 3.6-degree corners stay",
      (DIAGONAL_ENGINE, "            if alive[index] and not fixed[index] and not stuck[index] and turns[index] < _REGULAR_TURN:\n",
       "            if alive[index] and not fixed[index] and not stuck[index] and turns[index] < 1e-6:\n")),
    m("M/diag-regular-chord", "mask P5k", "a merged run's straight edge is its chord, not moved outward (it cuts inside a convex run: 0.33 mm on the soft finger)",
      (DIAGONAL_ENGINE, "    # The lower hull in (along the chord, across it: negative outward), the points in order along the chord.\n",
       "    return head, chord\n")),
    # M/diag-regular-fillets-unanchored (the boards' fillets not kept while the union is made regular) retired with
    # P5-diagonal-bus.md section 20: the union is of the boards' outlines before their fillets, filleted once.
    m("M/diag-regular-corners-sharp", "mask P5k", "the union's corners that are a board's own are left sharp (not filleted: sharp concave corners)",
      (DIAGONAL_ENGINE, "    ring, smallest = _filleted(ring, rules)\n",
       "    ring, smallest = fillet_concave_corners(ring, rules.fillet_radius, arc_step_rad=rules.arc_step, fixed=[point for own in rings for point in own],\n"
       "                                            min_turn_rad=_SHARED_MIN_TURN / rules.fillet_radius)\n")),
    m("M/diag-regular-tail", "mask P5k", "the tails are made regular too (a side running on straight into the tail tilts the tail's side)",
      (DIAGONAL_ENGINE, "    return _regular(points, {tuple(point) for point in points if point[1] <= root + _NOISE_MM})\n",
       "    return _regular(points, ())\n")),
    # Chamfered notches (diagonal-bus/6, the plan's section 16).
    m("M/diag-chamfer-inside-f", "mask P5 sec16", "a notch's chamfer is the hull of P, not of F (it cuts inside F's corners)",
      (DIAGONAL_ENGINE, "    points = sorted({(x, y) for low, high, start, end in slabs for x in (start, end) for y in (low, high)})\n",
       "    points = sorted({(x, y) for low, high, start, end in slabs for x in (start + 0.5, end - 0.5) for y in (low + 0.5, high - 0.5)})\n")),
    m("M/diag-chamfer-off", "mask P5 sec16", "a masked field keeps F's staircase at its notches (diagonal-bus/5's outline)",
      (DIAGONAL_ENGINE, "    if any(row[\"lo\"] != 0 or row[\"hi\"] != geo.C - 1 for row in geo.rows):\n        # A masked field",
       "    if False:\n        # A masked field")),
    # Straight sides at the tip (diagonal-bus/7, the plan's section 17).
    m("M/diag-straight-off", "mask P5 sec17", "the sides keep their polyline below the tip corner (diagonal-bus/6's outline: the r4 plate's stub, fillet and jog)",
      (DIAGONAL_ENGINE, "    ring = _round_ring(_straight_sides(ring, level, run, rings, _round_ring(_filleted(ring, rules)[0])))\n", "")),
    m("M/diag-straight-bound-ignored", "mask P5 sec17", "a side becomes one line however far it lies from the old one or the tip corner moves (the disk's curved sides)",
      (DIAGONAL_ENGINE, "    return all(_cross(direction, _minus(point, pivot)) ** 2 <= bound for point in points)\n", "    return True\n"),
      (DIAGONAL_ENGINE, "    if length > SIDE_STRAIGHTEN_MM * SIDE_STRAIGHTEN_MM or (_dot(move, edge) < 0.0", "    if (_dot(move, edge) < 0.0")),
    m("M/diag-straight-not-enclosing", "mask P5 sec17", "the upper line is the chord from the tip corner to the widest point (it cuts inside the jog below the corner)",
      (DIAGONAL_ENGINE, "    pivot, direction = _fit(points, 0, widest, False, True)\n",
       "    pivot, direction = points[widest], _minus(points[widest], points[0])\n")),
    # The rectangular generator (P5-diagonal-bus.md section 18, 2026-10-24): the diagonal Row bus the generic template's
    # default, routing.row_sides "channel" for the straight Row channel on both templates, the 85-degree funnel fans
    # on the standard profile, and the browser's Row traces select in both modes.
    m("M/rect-default-channel", "mask P5 sec18", "the generic default stays the straight Row channel (the default flip off)",
      (CORE, '    return "both"\n\n\ndef _opposite_tails(', '    return CHANNEL\n\n\ndef _opposite_tails(')),
    m("M/rect-generic-refused", "mask P5 sec18", "the generic template refuses routing.row_sides again (E_UNKNOWN_FIELD for both, left, right and channel)",
      (CORE, '    "routing.row_sides": frozenset({GENERIC_TEMPLATE_ID, SURFACE_TEMPLATE_ID}),\n', '    "routing.row_sides": MASK_TEMPLATES,\n')),
    # M/rect-fans-60 (the generic bus's fans at the standard profile's single 60-degree cap) retired with
    # P5-diagonal-bus.md section 20: the generic bus has CAD mode's rule set (M/sec20-* below).
    m("M/rect-channel-ignored", "mask P5 sec18", "routing.row_sides channel is taken for a side of the bus (the straight channel is never built)",
      (DIAGONAL_ENGINE, "    return sides if isinstance(sides, str) and sides in ROW_SIDES else None\n",
       "    return sides if isinstance(sides, str) else None\n")),
    m("M/rect-surface-channel-kept", "mask P5 sec18", "the surface template keeps routing.row_sides channel in its design (a new build id for its straight channel)",
      (CORE, "    if raw == CHANNEL and not defaulted:\n", "    if False:\n")),
    # M/rect-fans-above-f and M/rect-no-careful-pass (the standard profile's own fan start and careful pass) retired
    # with section 20: neither rule exists without the standard profile's bus.
    m("M/rect-web-row-sides-surface-only", "mask P5 sec18", "the form sends the Row traces on the surface template only (Rectangular mode builds its default)",
      (WEB, '    return value("rowSides") || null;\n', '    return state.design?.template_id === MASK_TEMPLATE ? value("rowSides") || null : null;\n')),
    m("M/rect-web-row-sides-hidden", "mask P5 sec18", "the Row traces select stays hidden in Rectangular mode",
      (WEB, '    $("rowSidesRow").hidden = false;\n', '    $("rowSidesRow").hidden = state.design?.template_id !== MASK_TEMPLATE;\n')),
    # One Column V in the rectangular generator (diagonal-bus/8, P5-diagonal-bus.md section 19, 2026-10-24), folded into
    # section 20: the generic bus's Column board has CAD mode's one V.  M/colv-two-lanes, M/colv-lane-capacity-16 (the
    # override's two lanes and lane capacity) and M/colv-surface-version (a version per template) retired with it.
    m("M/colv-leak-channel", "mask P5 sec19", "the bus's rule set reaches the generic straight channel too (its Column board in one V: every generic channel build changes)",
      (CORE, "    return SURFACE_TEMPLATE_ID if bus_sides(design) is not None else template_of(design)\n", "    return SURFACE_TEMPLATE_ID\n")),
    m("M/colv-entry-guard-60", "mask P5 sec19", "the Row fans keep off the standard profile's 60-degree Column entry, not the Column V's own (they run along its diagonals)",
      (DIAGONAL_ENGINE, '    entry = plan["entry_angle_deg"]\n', "    entry = 60.0\n")),
    # The rectangular generator a subset of CAD mode (diagonal-bus/8, P5-diagonal-bus.md section 20, 2026-10-24): one rule
    # set and one construction on both templates, one outline down to the tail roots, the Column V capped at 80 degrees
    # where that roots the tails no deeper; the straight channel keeps the generic profile and its 7 mm default tail.
    m("M/sec20-generic-capped-always", "mask P5 sec20", "the rectangular generator keeps a rule of its own: its Column V always at the 80-degree cap "
      "(one-sided its boards differ from CAD mode's)",
      (DIAGONAL_ENGINE, "    plan = dict(column_plan(design, column_profile(profile) if capped else profile))\n",
       "    plan = dict(column_plan(design, column_profile(profile) if capped or design.get(\"template_id\") == \"generic_matrix_v1\" else profile))\n")),
    m("M/sec20-shared-at-field", "mask P5 sec20", "the shared outline stops at F's bottom (diagonal-bus/7's level): below it each board keeps its own body and "
      "the tails leave at their own depths",
      (DIAGONAL_ENGINE, "    level = root\n", "    level = round6(-rules.margin)\n")),
    m("M/sec20-level-above-fillets", "mask P5 sec20", "the tails' roots stay at the deeper of the boards' own roots, not lowered below the union's fillets "
      "into the tails",
      (DIAGONAL_ENGINE, "        root = floor6(top)\n", "        break\n")),
    m("M/sec20-cap-ignored", "mask P5 sec20", "the Column V is never capped (the profile's own caps: the Row funnel's fans 76-78 degrees, the tails 1.9-4.0 mm deeper)",
      (DIAGONAL_ENGINE, "    for capped in (True, False) if column_profile(profile) is not profile else (True,):\n", "    for capped in (False,):\n")),
    m("M/sec20-cap-always", "mask P5 sec20", "the Column V is always capped, also where the profile's own caps root the tails higher (one-sided)",
      (DIAGONAL_ENGINE, "    for capped in (True, False) if column_profile(profile) is not profile else (True,):\n", "    for capped in (True,):\n")),
    m("M/sec20-channel-bus-tail", "mask P5 sec20", "the generic straight channel's defaulted bottom tail is the bus's 12 mm (its builds change)",
      (CORE, '    if "tail.bottom_length_mm" in defaulted and template_of(design) == TEMPLATE_ID and bus_sides(design) is None:\n',
       '    if False:\n')),
    m("M/sec20-limits-bus-only", "mask P5 sec20", "the generic template's served limits drop the straight channel's own column bound (the form allows 64 columns with channel)",
      (SCHEMA, '        specs["matrix.columns"]["channel"] = {"maximum": channel_most}\n', "")),
    # The review of section 20 (P5-diagonal-bus.md section 20.1): the straight sides' bound measured to the outline as
    # filleted, and a side meeting a flush tail on the level straight or at a filleted corner.
    m("M/sec20-straight-bound-sharp", "mask P5 sec20", "the straight sides' bound is measured to the union's sharp concave corners (fine:002's chamfered side a "
      "filleted staircase again: 1.106 mm against 0.898 mm as filleted)",
      (DIAGONAL_ENGINE, "    ring = _round_ring(_straight_sides(ring, level, run, rings, _round_ring(_filleted(ring, rules)[0])))\n",
       "    ring = _round_ring(_straight_sides(ring, level, run, rings))\n")),
    m("M/sec20-level-points-merged", "mask P5 sec20", "the union's points on the level merge while it is made regular (a flush side reaches the level outside "
      "the tail's edge and steps back: 5.5 um and +4.97 / -4.24 degrees under diagonal-bus/9's one-sided tail; since the Row tail is "
      "centred, r2712:0469's fillets into its tail's edges, ending 58 nm above the level, 83 nm and 0.52 degrees)",
      (DIAGONAL_ENGINE, "    anchors = {tuple(point) for point in below}\n", "    anchors = set()\n")),
    m("M/sec20-run-on-last-edge", "mask P5 sec20", "the union runs on below the level along its last edge, not along a flush tail's side (rand:123's "
      "1.36-degree concave corner at the level left sharp)",
      (DIAGONAL_ENGINE, "        if best is None or _cross(best, direction) * side > 0.0:\n            best = direction\n    return best\n",
       "        if best is None or _cross(best, direction) * side > 0.0:\n            best = direction\n    return None\n")),
    m("M/sec20-root-corners-merged", "mask P5 sec20", "a tail's root corner a side meets at a slant merges while the union is made regular (its fillet chases "
      "the level down: E_ROW_BUS_INFEASIBLE)",
      (DIAGONAL_ENGINE, "    anchors |= {tuple(point) for point in ring if any(\n", "    anchors |= set() and {tuple(point) for point in ring if any(\n")),
    # The centred Row tail (diagonal-bus/10, P5-diagonal-bus.md section 27, the user's request: "some tails are not within
    # the sensor's width"): the Row tail centred on the field in every side mode, its rows at positions 1..R (mirrored, the
    # tail's far end), one side's inner flank slanting out to a tail wider than F's bottom.
    m("M/sec27-off-by-pitch", "mask P5 sec27", "the Row tail lies a contact pitch east of the field's centre (the tails stacked off each other's centre)",
      (DIAGONAL_ENGINE, "    tail_x, position = round6((geo.aw - width) / 2), \"centred\"\n",
       "    tail_x, position = round6((geo.aw - width) / 2 + rules.pitch), \"centred\"\n")),
    m("M/sec27-split-midway", "mask P5 sec27", "with both the funnel's contacts part midway between the innermost lanes again (diagonal-bus/9: the tail "
      "drifts off the field's centre on an asymmetric field)",
      (DIAGONAL_ENGINE, "    tail_x, position = round6((geo.aw - width) / 2), \"centred\"\n",
       "    tail_x, position = (round6(round6((x_band[near_rows[-1]] + x_band[far_rows[-1]]) / 2) - rules.side_offset - (len(near_rows) - 0.5) * rules.pitch)\n"
       "                        if two_sided else round6((geo.aw - width) / 2)), \"centred\"\n")),
    m("M/sec27-under-band", "mask P5 sec27", "with one side the Row tail lies under the band again (diagonal-bus/9: the outermost contact the rows use "
      "under the outermost lane, the tail beyond the sensor's width)",
      (DIAGONAL_ENGINE, "    tail_x, position = round6((geo.aw - width) / 2), \"centred\"\n",
       "    tail_x, position = (round6(x_band[order[0]] - rules.side_offset - first * rules.pitch) if not two_sided\n"
       "                        else round6((geo.aw - width) / 2)), \"centred\"\n")),
    m("M/sec27-mirror-dropped", "mask P5 sec27", "mirrored, the rows take the contacts of the tail's near end (turned back, a reader tail's last positions)",
      (DIAGONAL_ENGINE, "    first = pins - rows if geo.flip else 0\n", "    first = 0\n")),
    m("M/sec27-inner-ledge", "mask P5 sec27", "one side's inner flank steps out along F's bottom to a wider tail (the prototype's flat ledge) instead of "
      "slanting out to it",
      (DIAGONAL_ENGINE, "        slant = reach < tail_east - 1e-12 and tail_east - reach <= y_field - held\n", "        slant = False\n")),
    m("M/sec27-inner-slant-flat", "mask P5 sec27", "one side's inner flank slants out to a wider tail however flat (no step where the slant would lie flatter "
      "than 45 degrees)",
      (DIAGONAL_ENGINE, "        slant = reach < tail_east - 1e-12 and tail_east - reach <= y_field - held\n",
       "        slant = reach < tail_east - 1e-12 and y_field > held\n")),
    # The review of section 27 (P5-diagonal-bus.md section 27.3): each part of the inner flank's rule.
    m("M/sec27-inner-slant-half", "mask P5 sec27.3", "one side's inner flank slants out to a wider tail only within half its drop (26.6 degrees from the "
      "vertical; steeper than 45 it steps out along F's bottom: the fin's ledges of 25.5 and 29.2 mm2)",
      (DIAGONAL_ENGINE, "        slant = reach < tail_east - 1e-12 and tail_east - reach <= y_field - held\n",
       "        slant = reach < tail_east - 1e-12 and 2 * (tail_east - reach) <= y_field - held\n")),
    m("M/sec27-inner-slant-to-root", "mask P5 sec27.3", "one side's inner flank slants out to the tail's side at the tail root, not at the hold above it "
      "(a kink at the hold)",
      (DIAGONAL_ENGINE, "                x = max(x, reach + (tail_east - reach) * (y_field - y) / (y_field - held))\n",
       "                x = max(x, reach + (tail_east - reach) * (y_field - y) / (y_field - root))\n")),
    m("M/sec27-inner-unfilled", "mask P5 sec27.3", "one side's slanted inner flank is not made monotone (below F's bottom it narrows before it widens to "
      "the tail: the fin's waists of 2.8 and 4.4 mm)",
      (DIAGONAL_ENGINE, "        east_up = _unimodal(upper + lower[::-1], 1)[::-1] if slant else _running(lower, 1) + upper[::-1]\n",
       "        east_up = (upper + _running(lower[::-1], 1)[1:])[::-1] if slant else _running(lower, 1) + upper[::-1]\n")),
    # The video's notch (P5-diagonal-bus.md section 27.8, diagonal-bus/11): one side's flank without lanes convex from the
    # field's outline corner down to the tail (_convex_flank).
    m("M/sec27-flank-none", "mask P5 sec27.8", "one side's flank keeps the Column fan-out's notch below the field's outline corner (diagonal-bus/10's "
      "outline: the video's WidowX 250 and Robotiq 3F one-sided)",
      (DIAGONAL_ENGINE, "        convex = _convex_flank(ring, level, anchors, flank, rules)\n", "        convex = None\n")),
    m("M/sec27-flank-no-end-move", "mask P5 sec27.8", "a bridge from the field's outline corner meeting the next edge flatter than 5 degrees is not moved "
      "back along it, so the choice is passed over (gguard:045's notch above its 127 mm V slope kept)",
      (DIAGONAL_ENGINE, "            if abs(_turn(_minus(v, begin), out)) < _REGULAR_TURN:\n", "            if False:\n")),
    m("M/sec27-flank-unguarded", "mask P5 sec27.8", "a bridged flank is taken however it moves the fillets into the tail (r2711:0041's 50 nm inside the old "
      "fillet, a tiny field's tails' roots moved)",
      (DIAGONAL_ENGINE, "            if (abs(_tails_straight(filleted, level) - straight) <= _NOISE_MM and not any(outside(point, filleted) for point in flank)\n",
       "            if True or (abs(_tails_straight(filleted, level) - straight) <= _NOISE_MM and not any(outside(point, filleted) for point in flank)\n")),
    m("M/sec27-flank-corner-off-grid", "mask P5 sec27.8", "the field's outline corner sought within a nanometre's float noise of F's bottom, not on the layout grid "
      "(gguard:087's corner 1 nm above it missed, its notch kept)",
      (DIAGONAL_ENGINE, "    on = [k for k in range(len(points) - 1) if abs(points[k][1] - y_field) <= _GRID_STEP_MM]  # on the layout grid\n",
       "    on = [k for k in range(len(points) - 1) if abs(points[k][1] - y_field) <= _NOISE_MM]  # on the layout grid\n")),
    m("M/sec27-flank-point-kept", "mask P5 sec27.8", "the point put on F's bottom kept where the side runs on straight through it (r2712:0161: a concave "
      "micro-corner of its own, filleted, three vertices for one)",
      (DIAGONAL_ENGINE, "    if inserted and kept[1] is stretch[1]:\n", "    if False:\n")),
    m("M/sec27-flank-anchors-ignored", "mask P5 sec27.8", "a dent of the flank holding an anchor (a point on the level, a tail's root corner) is bridged",
      (DIAGONAL_ENGINE, "                    and not any(tuple(point) in anchors for point in dent)):\n", "                    ):\n")),
    m("M/sec27-flank-irregular", "mask P5 sec27.8", "a bridged flank is taken however flat its corners (rand5:074's corner turning 2.2 degrees)",
      (DIAGONAL_ENGINE, "            if all(abs(_turn(_minus(b, a), _minus(c, b))) >= _REGULAR_TURN for a, b, c in zip(run, run[1:], run[2:])):\n",
       "            if True:\n")),
)


# --------------------------------------------------------------------------
# Phase P5d: CAD mode's field-only containment (surface/fieldfit.py, the fit option containment: field), its map, and
# the P5c carry-overs (field_footprint and E_BOARD_SIZE on the diagonal boards, the folded Row pins in ORDER_NOTES.txt).
# --------------------------------------------------------------------------

FIELDFIT = "surface/fieldfit.py"

FIELD_FIT = (
    m("M/field-board-containment", "mask P5d", "containment: field fits the whole board as before (the soft finger falls to 352)",
      (FIT, '    if options.get("containment") == "field":\n', "    if False:\n")),
    m("M/field-dp-phases-swapped", "mask P5d", "the DP reads the narrowing-left phase from the narrowing-right table and back (killed by the brute force)",
      (FIELDFIT, "    return sub, left, right, holds, left_strict, right_strict\n", "    return sub, right, left, holds, right_strict, left_strict\n")),
    m("M/field-dp-carry-short", "mask P5d", "a run carries one cell less into the row above (the DP loses fields its brute force finds)",
      (FIELDFIT, "            carry = min(carries[a], top) - a + 1 if cur is not None else 0\n", "            carry = min(carries[a], top) - a if cur is not None else 0\n")),
    m("M/field-dp-early-exit", "mask P5d", "the DP stops when its best can only equal the threshold plus one",
      (FIELDFIT, "        if max(best >> _SHIFT, reach) <= threshold:\n", "        if max(best >> _SHIFT, reach) <= threshold + 1:\n")),
    m("M/field-quadrant-least", "mask P5d", "the quadrant bound takes the window less its largest quadrant (no bound: it prunes fields that hold)",
      (FIELDFIT, "                found = max(sides)\n", "                found = min(sides)\n")),
    m("M/field-rectangle-plain", "mask P5d", "a rectangle's lower rows are freed by their own strips, not with the filler band above them",
      (FIELDFIT, "            reach = list(map(min, reach, up[j1]))\n", "            reach = list(map(min, reach, plain[j1]))\n")),
    m("M/field-fillers-unchecked", "mask P5d", "at sparse pitches the filler band between rows is not checked",
      (FIELDFIT, "    sparse = pitch - width > 2 * margin + _NOISE\n", "    sparse = False\n")),
    m("M/field-reader-uncapped", "mask P5d", "a named reader does not cap the field search (the soft finger's 48x48 proposal is 59 x 12)",
      (FIELDFIT, '    found = reader_module.field_caps(options["reader"], options["max_rows"], options["max_columns"])\n',
       '    found = reader_module.field_caps("none", options["max_rows"], options["max_columns"])\n')),
    m("M/field-no-turn-gain", "mask P5d", "a turned field needs no more taxels than the best unturned one (the equilateral plate proposes 339 turned 30 degrees)",
      (FIELDFIT, "TURN_GAIN = (103, 100)\n", "TURN_GAIN = (100, 100)\n")),
    m("M/field-no-narrow-tip", "mask P5d", "with several exits the fields within three taxels are not ranked by their tip (the crank's 64.8 mm tip)",
      (FIELDFIT, "    if not auto_exit or not kept:\n", "    if True:\n")),
    m("M/field-walls-open", "mask P5d", "F may cross the exit edge (the fit's check of F treats it as an exit, not a wall)",
      (FIELDFIT, "        found = fit.ExitOutline(space.outline, [])\n", "        found = fit.ExitOutline(space.outline, space.exit_edges)\n")),
    m("M/field-map-exit-open", "mask P5d", "the map's field_clearance lets F cross the exit edge",
      (FIELDFIT, "    region = fit.ExitOutline(outline, [])\n", "    region = fit.ExitOutline(outline, exits.exit_edges)\n")),
    m("M/field-map-board-records", "mask P5d", "the map of a field-only placement checks the whole boards (board_clearance fails beside the surface)",
      (PLACE, '    if options["containment"] == "field":\n', "    if False:\n")),
    m("M/field-tail-run-ignored", "mask P5d", "a tail is sized from its root as if the surface ended there (its end may lie on the surface)",
      (FIELDFIT, "    return {key: root - bottom_beside(lowest, x0, x1, frame) for key, (x0, x1, root) in tails.items()}\n",
       "    return {key: 0.0 for key in tails}\n")),
    m("M/field-tail-beside-on-edge", "mask P5f review", "a tail beside the surface is sized as if its root lay on the base edge (the soft finger's Column tail ended 27.8 mm past it)",
      (FIELDFIT, "    return {key: root - bottom_beside(lowest, x0, x1, frame) for key, (x0, x1, root) in tails.items()}\n",
       "    return {key: (0.0 if surface_bottom(lowest, x0, x1) is None else root - bottom_beside(lowest, x0, x1, frame)) for key, (x0, x1, root) in tails.items()}\n")),
    m("M/field-reach-beside-unmeasured", "mask P5f review", "the tail reach record of a tail beside the surface is unmeasured (infinite, shown as a dash)",
      (FIELDFIT, "    if reach == math.inf:\n        reach = bottom_beside(lowest, left, right, frame) - tip\n", "")),
    m("M/sec27-tails-own-ends", "mask P5 sec27.3", "each tail ends the extension past the surface's lowest edge under its own width, not on one line with "
      "the other (the stacked contacts apart: the slanted plate's 16 x 12 by 1.732 mm, the holed plate's turned field by 0.364)",
      (FIELDFIT, "    end = min(roots[key] - alone[key] for key in runs)\n    return {key: round(math.ceil((roots[key] - end) * 1000 - 1e-6) / 1000, 3) for key in runs}\n",
       "    return {key: round(alone[key], 3) for key in runs}\n")),
    m("M/sec27-tails-shared-reach", "mask P5 sec27.3 review", "the line pushed by the shared reach of P5d's review: every tail ends as far past "
      "the edge under it as the deepest root's shortest tail would (runs of 4 and -15 mm: 26.5 mm where 24 do; the video's galaxea "
      "26 x 10 22.989 mm where 18.101 do)",
      (FIELDFIT, "    alone = {key: max(minimum, math.ceil((run + extension) * 1000 - 1e-6) / 1000) for key, run in runs.items()}\n",
       "    reach = max([extension] + [minimum - run for run in runs.values()])\n"
       "    alone = {key: max(minimum, math.ceil((run + reach) * 1000 - 1e-6) / 1000) for key, run in runs.items()}\n")),
    m("M/sec27-tails-reach-floored", "mask P5 sec27.5", "a tail reaching the line set by the other is rounded down to the micrometre, "
      "ending short of it (29.234 mm where the line lies 29.2345674 mm below its root)",
      (FIELDFIT, "    return {key: round(math.ceil((roots[key] - end) * 1000 - 1e-6) / 1000, 3) for key in runs}\n",
       "    return {key: round(math.floor((roots[key] - end) * 1000 + 1e-6) / 1000, 3) for key in runs}\n")),
    m("M/field-mask-unmirrored", "mask P5d", "with the columns on top the mask is not mirrored (COL_01 is on the right seen from outside)",
      (FIELDFIT, "    return [(columns - high, columns - low) for low, high in cells]\n", "    return [(low + 1, high + 1) for low, high in cells]\n")),
    m("M/field-row-sides-fixed", "mask P5d", "every proposal gets both sides whatever the option row_sides",
      (FIELDFIT, '    design["routing"]["row_sides"] = options["row_sides"]\n    result = generate_design(design, cache=cache)\n',
       '    design["routing"]["row_sides"] = "both"\n    result = generate_design(design, cache=cache)\n')),
    m("M/field-readout-unfolded", "mask P5d", "the map's readout does not list the Row contact order (the folded pins)",
      (PLACE, '            mapped_result["readout"]["row_contact_order"] = list(order)\n', "            pass\n")),
    m("M/footprint-straight-plans", "mask P5d", "field_footprint measures a diagonal Row bus on the straight channel's plans (the P5c carry-over)",
      (LAYOUT, "    if row_bus(design):\n        return _diagonal_footprint(design, profile)\n", "    if False:\n        return _diagonal_footprint(design, profile)\n")),
    m("M/board-size-straight-plans", "mask P5d", "E_BOARD_SIZE measures a diagonal Row bus on the straight channel's plans (64 x 4 at 7.1 mm passes validation)",
      (LAYOUT, "    if row_bus(design):\n        errors.extend(_diagonal_size_errors(design, profile, fallback))\n", ""),
      (LAYOUT, "    for role, planner, plan in () if row_bus(design) else (", "    for role, planner, plan in () if False else (")),
    m("M/board-size-advice-unverified", "mask P5d", "the diagonal bus's size advice is the straight plans' (bounds that leave the bus too large)",
      (LAYOUT, "        for values in _size_advice(design, profile, role, modelled):\n", "        for values in _size_advice(design, profile, role, planner):\n"),
      (LAYOUT, "            if changed is not None and _fits({\"outline_size\": changed}, limits):\n", "            if True:\n")),
    m("M/export-row-pins-unnoted", "mask P5d", "ORDER_NOTES.txt does not state the folded Row pins (and the read-back does not ask for them)",
      (GERBER, "        for note in _row_contact_notes(board):\n", "        for note in ():\n"),
      (GERBER, "        phrases += _row_contact_phrases(board)\n", "")),
    # Phase P5e: field-only containment the default with shape fill, the map's containment from the design, the field
    # fit's no-fit reason, and the browser client's Row traces and Containment (the Playwright checks run them too).
    m("M/field-not-default", "mask P5e", "the fit's default stays containment board (the soft finger's default fit falls to 352)",
      (FIT, '    "containment": "field",\n', '    "containment": "board",\n')),
    m("M/map-containment-fixed", "mask P5e", "a map without containment takes the fit's default, not the design's (a straight design maps with F's records)",
      (PLACE, '    if not isinstance(raw, Mapping) or "containment" in raw:\n        return raw\n', "    if True:\n        return raw\n")),
    m("M/field-no-fit-silent", "mask P5e", "a field-only fit that finds no field gives no reason (the browser's note lists nothing)",
      (FIELDFIT, "    if not queue:\n        # Not one crossing", "    if False:\n        # Not one crossing")),
    m("M/web-payload-drops-row-sides", "mask P5e", "Generate posts the form without the proposal's routing.row_sides (the build is not the proposal's)",
      (WEB, "    if (sides) body.routing = {row_sides: sides};\n", "")),
    # M/web-row-sides-on-generic (the form sends routing.row_sides on the generic template) retired with
    # P5-diagonal-bus.md section 18, which sends it there: M/rect-web-row-sides-surface-only is its inverse.
    m("M/web-row-sides-kept", "mask P5e", "a design without routing.row_sides leaves the form's Row traces as they were (a board proposal builds a bus)",
      (WEB, '      rowSides: routing.row_sides ?? "channel",\n', "      rowSides: routing.row_sides,\n")),
    # M/web-containment-on-rectangle (Containment enabled on the Rectangular board rules) retired with section 26.16: no
    # Board rules.
    m("M/web-flat-unclipped", "mask P5e", "the flat view draws the boards solid everywhere (the parts off the surface are not told apart)",
      (CAD_MAIN, 'shape(list, className, {"clip-path": "url(#cadFlatOn)"})', "shape(list, className)")),
    # The P5d/P5e reviews' fixes (2026-10-22): the search (the turn threshold, phase 0, the quarter phases, the whole
    # lattice, the early exit, the rectangle's pruning, the work budget, the bases tried, the narrow tip), the tails, the
    # routing report (the overhang, the holes, the fillet and the base edge), the map (a straight design, the Row pins),
    # the order note of a one-sided bus, and the browser client (the badge, the CSV, the pins, the stale Generate, one
    # map request at a time).
    m("M/field-turned-prunes-unturned", "mask P5d review", "the turned fields raise an unturned lattice's threshold (they pruned the unturned field a turned one must beat)",
      (FIELDFIT, "            if kind and not turned:\n                continue\n", "")),
    m("M/field-phase-off-edge", "mask P5d review", "phase 0 puts the first crossing on the outline's extreme, not on the usable edge (a 2.6 mm strip holds no field)",
      (FIELDFIT, "    x0 = space.x0 + space.margin + phase[0] + margin\n    y0 = space.y0 + space.margin + phase[1] + margin\n",
       "    x0 = space.x0 + phase[0] + margin\n    y0 = space.y0 + phase[1] + margin\n")),
    m("M/field-quarter-found-only", "mask P5d review", "only the frames that kept a field at the coarse phases get the quarter phases (a narrow exit's field is missed)",
      (FIELDFIT, "            pitch = mine[0][1] if mine else pitches[0]\n", "            if not mine:\n                continue\n            pitch = mine[0][1]\n")),
    m("M/field-whole-lattice-unfit", "mask P5d review", "the whole lattice's field is taken even when it does not fit the caps",
      (FIELDFIT, "            if max(b for _, _, b in spans) - min(a for _, a, _ in spans) < columns_cap:\n", "            if True:\n")),
    m("M/field-early-exit-wrong-side", "mask P5d review", "the early exit bounds a left-narrowing state by the runs left of its left end (it stops too early)",
      (FIELDFIT, "                        value = (max(carried_keys) >> _SHIFT) + left_above[a]\n", "                        value = (max(carried_keys) >> _SHIFT) + right_above[a]\n")),
    m("M/field-rectangle-prune-height", "mask P5d review", "a bottom row stops growing when its widest run times the rows it has (not the rows it can take) cannot beat the best",
      (FIELDFIT, "            if widest <= 0 or min(widest, columns_cap) * tallest <= best[0]:\n", "            if widest <= 0 or min(widest, columns_cap) * height <= best[0]:\n")),
    m("M/field-budget-ignored", "mask P5d review", "the search has no work budget (the round-hole plate at 1.5 mm takes 30 s)",
      (FIELDFIT, "WORK_BUDGET = 3_000_000\n", "WORK_BUDGET = None\n")),
    m("M/field-budget-windows", "mask P5d review", "a lattice's windows go on past the work budget (only the next lattice stops)",
      (FIELDFIT, "        if bound <= floor or (budget is not None and meter[0] >= budget):\n", "        if bound <= floor:\n")),
    m("M/field-bases-found-only", "mask P5d review", "the fit lists only the frames that kept a field (E_SURFACE_NO_FIT lists no base)",
      (FIELDFIT, "        if key in tally:\n            record = {", "        if tally.get(key):\n            record = {")),
    m("M/field-narrow-tip-per-field", "mask P5d review", "the narrow tip sorts every field, not the exits (a masked 254 before the full 256 of its readout)",
      (FIELDFIT, '    near.sort(key=lambda candidate: (lead[candidate["order"]], candidate["rank"]))\n',
       '    near.sort(key=lambda candidate: (candidate["tip_mm"], candidate["rank"]))\n')),
    m("M/field-overhang-tails", "mask P5d review", "the tails' corners below the surface count as overhang beside it (the disk's Row FPC: its tail's end)",
      (FIELDFIT, "            if p[1] < lowest - 1e-6:\n                if y is None and not bottom.x0 <= p[0] <= bottom.x1 and p[1] >= root - 1e-6:\n"
                 "                    beyond = max(beyond, bottom_beside(bottom, p[0], p[0], frame) - p[1])\n                continue\n", "")),
    m("M/field-exit-corners-only", "mask P5f review", "the overhang past the base edge reads the outline's corners only (a neck as wide as its tail has none at its root)",
      (FIELDFIT, "        for p in polygon + at_root + at_lowest:\n", "        for p in polygon + at_lowest:\n")),
    m("M/field-overhang-lowest-skipped", "mask P5 sec20", "the side overhang skips where an outline crosses the surface's lowest level (a straight side running "
      "on past the base edge: the soft finger's 0.11 mm)",
      (FIELDFIT, "        for p in polygon + at_root + at_lowest:\n", "        for p in polygon + at_root:\n")),
    m("M/field-exit-beside-skipped", "mask P5f review", "a board beside the surface and past its lowest point does not count past the base edge (the soft finger's funnel read 0.0)",
      (FIELDFIT, "                if y is None and not bottom.x0 <= p[0] <= bottom.x1 and p[1] >= root - 1e-6:\n"
                 "                    beyond = max(beyond, bottom_beside(bottom, p[0], p[0], frame) - p[1])\n", "")),
    m("M/field-report-no-holes", "mask P5d review", "a board's share on the surface counts the holes as surface",
      (FIELDFIT, "    polygons = [space.outline, *holes]\n", "    polygons = [space.outline]\n")),
    m("M/field-wrap-no-rings", "mask P5d review", "the edge warning measures only the boundary edge (a R0.8 fillet's first edge shows 1.59 mm: no warning)",
      (FIELDFIT, "WRAP_RINGS = 3\n", "WRAP_RINGS = 0\n")),
    m("M/field-edges-skip-base", "mask P5d review", "the edge warning skips the base edge (the bands, the bus and the fan-out cross it)",
      (FIELDFIT, '            kind = "base" if i in exit_edges else "side"\n', '            if i in exit_edges:\n                continue\n            kind = "side"\n')),
    m("M/field-map-straight-crash", "mask P5d review", "F of a straight-channel design reads the active outline it has not (a 500 for a map with containment field)",
      (FIELDFIT, '    if "active_outline" in registration:\n        polygon = fill.field_polygon(result, (0.0, 0.0))\n',
       '    if True:\n        polygon = fill.field_polygon(result, (0.0, 0.0))\n')),
    m("M/field-row-pins-positions", "mask P5d review", "the readout's row_pin_order lists the contact positions (a reversed scan order puts ROW_02 on pin 1)",
      (PLACE, '            mapped_result["readout"]["row_pin_order"] = row_pin_order(pins["row"])\n', '            mapped_result["readout"]["row_pin_order"] = list(order)\n')),
    m("M/export-one-side-folded", "mask P5d review", "ORDER_NOTES.txt calls a one-sided bus's identity order folded",
      (GERBER, '    return "folded" if board["construction"]["row_bus"]["sides"] == "both" else "one side"\n', '    return "folded"\n')),
    m("M/web-badge-full", "mask P5e review", "a full diagonal-bus field gets the masked badge (\"708 of 59 x 12 taxels active (masked field ...)\")",
      (WEB, "    if (!mask || !(registration.active_taxel_count < mask.rows * mask.columns)) return null;\n", "    if (!mask) return null;\n")),
    m("M/web-map-pins-positions", "mask P5e review", "the map panel lists the Row contact positions as pins (wrong with Scan order Reverse)",
      (CAD_MAIN, "    const order = cad.map.readout?.row_pin_order || cad.map.readout?.row_contact_order;\n", "    const order = cad.map.readout?.row_contact_order;\n")),
    m("M/web-generate-stale", "mask P5e review", "Generate builds the proposal of the old settings after an option change",
      (CAD_MAIN, "  button.disabled = !proposal || Boolean(cad.pendingBuild) || stale;\n", "  button.disabled = !proposal || Boolean(cad.pendingBuild);\n")),
    m("M/web-two-maps", "mask P5e review", "choosing a generated proposal sends the preview and the build's map together (the server answers 503)",
      (CAD_MAIN, "  if (cad.lastResult?.ok && cad.lastResult.manifest.build_id === proposal.build_id) mapBuild(cad.lastResult, {look});\n  else previewProposal({look});\n",
       "  previewProposal({look});\n  if (cad.lastResult?.ok && cad.lastResult.manifest.build_id === proposal.build_id) mapBuild(cad.lastResult, {look});\n")),
    m("M/web-csv-full-readout", "mask P5e review", "the CSV of a full diagonal-bus field lists its readout positions with an active column",
      (CAD_MAIN, "  if (!map.readout || !(map.readout.active < map.readout.positions)) return", "  if (!map.readout) return")),
    # The corner tolerance, the rectangle preference and the chamfered notches (diagonal-bus/6, the plan's section 16).
    m("M/corner-general-widening", "mask P5 sec16", "the corner zones reach along F's whole sides (the tolerance widens every straight side: a 25.6 mm square takes 13 x 13)",
      (FIELDFIT, "    return round(min(margin, width / 3), 9)\n", "    return round(margin + width, 9)\n")),
    m("M/corner-taxels-off", "mask P5 sec16", "the zones reach into P too (a corner taxel's own corner may leave the surface: a square bitten 0.8 mm at a corner keeps 144)",
      (FIELDFIT, "        grow = -reach if (middle < y or middle > y + width) else 0.0\n", "        grow = -reach\n"),
      (FIELDFIT, "            grow = max(grow, inner)\n", "            grow = max(grow, inner) if inner > 0 else grow\n"),
      (FIELDFIT, "        across.append((x0, low, x1, high))\n",
       "        across.append((x0, low + (reach if k == 0 else 0.0), x1, high - (reach if k == count - 1 else 0.0)))\n"),
      (FIELDFIT, "        along.append((low, x0, high, x1))\n",
       "        along.append((low, x0 + (reach if k in (0, count - 1) else 0.0), high, x1 - (reach if k in (0, count - 1) else 0.0)))\n")),
    m("M/corner-zones-every-row", "mask P5 sec16", "the search leaves out every corner zone, at aligned and concave ends too (section 24 holds them: the DP and the rectangle "
      "search against brute force)",
      (FIELDFIT, "            below, own = zones[j - 1] if zones else None, zones[j] if zones else None\n", "            below, own = None, None\n"),
      (FIELDFIT, "            if j1 > j0 and zones and zones[j1] is not None:\n", "            if False:\n"),
      (FIELDFIT, "            if zones and zones[j1] is not None:\n", "            if False:\n")),
    # M/corner-preference-ignored and M/corner-preference-unbounded (the rectangle preference) retired with section 26.16:
    # CAD mode has no rectangle preference.
    # Coverage first (the user's correction, P5-diagonal-bus.md section 21): shaped fields take the rectangles' caps and
    # the rectangle preference is off by default, set only on the first field's exit and frame.
    m("M/sec21-shaped-cap-32", "mask P5 sec21", "the field fit's shaped fields are capped at 32 x 32 again (the fin's taper field 371 loses to a long side's fields)",
      (FIELDFIT, "    return list(found), list(found)\n", "    return [(min(rows, 32), min(columns, 32)) for rows, columns in found], list(found)\n")),
    m("M/sec21-walk-cap-32", "mask P5 sec21", "the board fit's masked walk is capped at 32 x 32 again (the soft finger's 44 x 8 rectangle first, not the masked 470)",
      (FILL, '        self.caps = reader_module.field_caps(options["reader"], options["max_rows"], options["max_columns"])\n',
       '        self.caps = reader_module.field_caps(options["reader"], min(options["max_rows"], 32), min(options["max_columns"], 32))\n')),
    m("M/sec21-auto-uncapped", "mask P5 sec21", "reader auto caps no field at the largest reader's 48 x 48 (fields no reader holds)",
      (READER, '    if option == "auto":\n        option = max(READERS', '    if False:\n        option = max(READERS')),
    # M/sec21-preference-across-exits and M/sec21-preference-default-5 retired with section 26.16 (no rectangle preference).
    # Symmetric sensors on symmetric faces (the user's request, P5-diagonal-bus.md section 22).
    m("M/sec22-symmetry-ignored", "mask P5 sec22", "no face is symmetric about its exit (the fin's 569 0.2 mm off its axis first, the soft finger's field off its centre)",
      (FIELDFIT, '    return {"symmetric": worst <= tolerance, "axis": axis,', '    return {"symmetric": False, "axis": axis,')),
    m("M/sec22-asymmetric-run-accepted", "mask P5 sec22", "a field centred on a symmetric exit's axis counts as symmetric with a row that is not its own mirror image",
      (FIELDFIT, '    if any(low + high != columns - 1 for low, high in candidate["cells"]):\n        return False\n', "")),
    m("M/sec22-symmetric-runs-shifted", "mask P5 sec22", "the symmetric DP's runs of an odd column count reach one column too far right (not their own mirror image)",
      (FIELDFIT, "    return [(centre - h, columns - 1 - centre + h) for h in range(centre + 1)]\n",
       "    return [(centre - h, min(columns - 1, columns - centre + h)) for h in range(centre + 1)]\n")),
    m("M/sec22-turned-on-symmetric-exit", "mask P5 sec26.19", "a symmetric exit is turned even when its symmetric field holds within 20 % of its "
      "best unturned field (the isosceles triangle's base, the right triangle's hypotenuse and the 58 mm axis-hole plate turned)",
      (FIELDFIT, "            for order, _, _ in best_frames(False, TURNED_EXITS, skipped):\n", "            for order, _, _ in best_frames(False, TURNED_EXITS):\n")),
    # M/sec22-symmetric-unbounded (a symmetric field first however few taxels it has) retired with section 26.17: the user's
    # decision of 2026-10-27 made that the rule (symmetric_leads and SYMMETRY_GAIN were gone); since section 26.19's
    # threshold it is a defect again, M/sec26-symmetric-without-threshold below.
    m("M/sec23-caps-choose-the-exit", "mask P5 sec23", "a smaller readout chooses the exit (the fin with max_rows 32: 14 x 59 on a long side first, the tails sideways)",
      (FIELDFIT, '    if info.get("capped"):\n', "    if False:\n")),
    m("M/sec23-rows-at-the-exit", "mask P5 sec23", "a capped field takes the rows next to the exit, not at the fingertip (the far end)",
      (FIELDFIT, "    return (max(0, last - cap + 1), last)\n", "    return (0, min(last, cap - 1))\n")),
    m("M/sec23-tails-at-80", "mask P5 sec23", "the surface's tails held at 80 mm again (the fin's 16 rows at the tip need 102 mm)",
      (FIT, 'TAIL_MAX_MM = {"surface": 200.0, "generic": 80.0}\n', 'TAIL_MAX_MM = {"surface": 80.0, "generic": 80.0}\n')),
    m("M/sec23-cap-not-searched-again", "mask P5 sec27.5", "a capped field whose tails would pass the 200 mm is not searched for again nearer "
      "the exit (the fin stretched 2.6 times: its mount end's 16 rows refused, a long side's 14 x 64 first)",
      (FIELDFIT, '    return max(0.0, max(lengths.values()) - fit.TAIL_MAX_MM[options["template"]])\n', "    return 0.0\n")),
    m("M/sec23-cap-not-refused", "mask P5 sec27.5", "the fit's own refusal of tails past the 200 mm off (its threshold 1000 mm higher): "
      "such a field goes to the engine, which refuses it with E_TAIL_LENGTH instead",
      (FIELDFIT, '    if max(lengths.values()) > fit.TAIL_MAX_MM[options["template"]] + 1e-9:\n        return (fit.tails_too_long(options["template"]), None)\n',
       '    if max(lengths.values()) > fit.TAIL_MAX_MM[options["template"]] + 1000.0:\n        return (fit.tails_too_long(options["template"]), None)\n')),
    # The corner tolerance at every convex corner and convex sides (the user's request, P5-diagonal-bus.md section 24).
    m("M/sec24-aligned-ends-exempt", "mask P5 sec24", "F's check leaves out the corner zones at aligned ends too (a straight side's margin may leave the surface)",
      (FIELDFIT, "        found.append((below is None or below[2] > x0 + _NOISE, below is None or below[3] < x1 - _NOISE,\n"
                 "                       above is None or above[2] > x0 + _NOISE, above is None or above[3] < x1 - _NOISE))\n",
       "        found.append((below is None or below[2] > x0 - _NOISE, below is None or below[3] < x1 + _NOISE,\n"
       "                       above is None or above[2] > x0 - _NOISE, above is None or above[3] < x1 + _NOISE))\n")),
    m("M/sec24-aligned-own-zone-dropped", "mask P5 sec24", "the DP takes an aligned predecessor without the run's own bottom left zone (aligned ends half exempted)",
      (FIELDFIT, "        x = a if bl[a] else a + 1\n", "        x = a\n")),
    m("M/sec24-convex-corners-held", "mask P5 sec24", "the DP holds a lower run's top zones at its convex corners too (section 16's rule: the crank 683, not 696)",
      (FIELDFIT, "        _masked(v0, n, tl, tr), _masked(list(map(max, v0, v1)), n, full, tr), _masked(list(map(max, v0, v2)), n, tl, full),\n"
                 "        list(map(max, v0, v1, v2, v3)), n, not all(tl), not all(tr))\n",
       "        _masked(v0, n, tl, tr), _masked(list(map(max, v0, v1)), n, tl, tr), _masked(list(map(max, v0, v2)), n, tl, tr),\n"
       "        _masked(list(map(max, v0, v1, v2, v3)), n, tl, tr), n, not all(tl), not all(tr))\n")),
    m("M/sec24-parts-four-corners", "mask P5 sec24", "F's check leaves out only the field's four corner zones (section 16's parts: the crank's 696 peeled back)",
      (FIELDFIT, "        found.append((below is None or below[2] > x0 + _NOISE, below is None or below[3] < x1 - _NOISE,\n"
                 "                       above is None or above[2] > x0 + _NOISE, above is None or above[3] < x1 - _NOISE))\n",
       "        found.append((below is None, below is None, above is None, above is None))\n")),
    m("M/sec24-symmetric-old-rule", "mask P5 sec24", "the symmetric DP holds every interior corner zone (a run over a narrower one its own bottom zones too)",
      (FIELDFIT, "                rising = [rising[h] if held[h] else (rising[h - 1] if h else -1) for h in range(count)]\n",
       "                rising = [rising[h] if held[h] else -1 for h in range(count)]\n")),
    m("M/sec24-no-convex-sides", "mask P5 sec24", "no convex sides (diagonal-bus/8's outline: the S-kink beside a narrow tip stays)",
      (DIAGONAL_ENGINE, "    convex, widest = _convex_sides(ring, level, _round_ring(_filleted(ring, rules)[0]), anchors, depth)\n",
       "    convex, widest = ring, []\n")),
    m("M/sec24-hull-unbounded", "mask P5 sec24", "convex sides bridge any dent however deep (a pocket of the staircase filled: the outline balloons)",
      (DIAGONAL_ENGINE, "            if deep <= depth + _NOISE_MM and corners_hold and not any(tuple(point) in anchors for point in points[u + 1:v]):\n",
       "            if corners_hold and not any(tuple(point) in anchors for point in points[u + 1:v]):\n")),
    # The taxels from the fingertip (the user's request of 2026-10-26, P5-diagonal-bus.md section 26): the rectangle's cap
    # before its zones (26a), the filler band over the common extent (26b), the tip-first fields (26c) and rectangles (26d).
    m("M/sec26-rectangle-zones-before-cap", "mask P5 sec26", "the full rectangle reads the right zones of a run's uncapped end (55ae8fe: a capped rectangle ends on a blocked zone)",
      (FIELDFIT, "                spans = [last[min(end, a + columns_cap - 1)] - a + 1 if end >= a and left_ok[a] else 0\n",
       "                spans = [last[end] - a + 1 if end >= a and left_ok[a] else 0\n")),
    m("M/sec26-filler-unchecked", "mask P5 sec26", "the filler band between rows at sparse pitches is not checked (a filler off the surface is left to the peel)",
      (FIELDFIT, "            filler = _free_ends(band, x0, pitch, width, margin, columns)\n", "            filler = [columns - 1] * columns\n")),
    m("M/sec26-filler-whole-run", "mask P5 sec26", "the shaped DP holds the filler over the lower row's whole run again (only runs holding it carry: 55ae8fe's model)",
      (FIELDFIT, "        carries = _row_tops(up[j], col_lo, col_hi) if band is None else tops\n", "        carries = _row_tops(up[j], col_lo, col_hi)\n")),
    m("M/sec26-filler-phase2-no-start", "mask P5 sec26", "phase 2 reads the filler band's run from the range's own start (a' may start left of b's free run of the band)",
      (FIELDFIT, "            t2[row + b] = beyond[b] if start[b] > x else ((right if tr[b] else right_strict)[x * n + b] if x <= b else -1)\n",
       "            t2[row + b] = ((right if tr[b] else right_strict)[x * n + b] if x <= b else -1)\n")),
    m("M/sec26-filler-phase3-own-band", "mask P5 sec26", "phase 3 drops the state's own band (a wider run below needs the filler over this run's cells)",
      (FIELDFIT, "            for b in range(a, min(limit, n - 1) + 1):\n", "            for b in range(a, n):\n")),
    m("M/sec26-share-ignored", "mask P5 sec26", "the tip pass keeps no field but the lead (the crank's 696 stays first, its tip gap 1.2 mm)",
      (FIELDFIT, "            pool.append(candidate)\n", "            continue\n")),
    m("M/sec26-share-from-lead", "mask P5 sec26", "the 3 % share is measured from the group's lead, not the exit's most (an asymmetric lead under the "
      "exit's most gives up more than 3 % of it)",
      (FIELDFIT, '    most = max([candidate["value"] for candidate in same] + [lead["value"]])\n', '    most = lead["value"]\n')),
    m("M/sec26-slack-quarter", "mask P5 sec26", "a reach within a quarter pitch of the farthest counts as reaching it (one-phase shifts hidden; "
      "an asymmetric group's slack since section 26.18, a symmetric group's its own)",
      (FIELDFIT, '    slack = int(round(lead["pitch"] * 1e6)) // TIP_SLACK\n', '    slack = int(round(lead["pitch"] * 1e6)) // 4\n')),
    m("M/sec26-slack-zero", "mask P5 sec26", "only the farthest reach leads (fields give up taxels for a tenth of a millimetre; an asymmetric "
      "group's slack since section 26.18)",
      (FIELDFIT, '    slack = int(round(lead["pitch"] * 1e6)) // TIP_SLACK\n', "    slack = 0\n")),
    m("M/sec26-full-guard-removed", "mask P5 sec26", "a full lead takes notched fields too (the rounded plates' full 252 turn into notched 250s)",
      (FIELDFIT, '    full = bool(lead["full"])\n    frame = {"order": lead["order"]', '    full = False\n    frame = {"order": lead["order"]')),
    m("M/sec26-group-across-exits", "mask P5 sec26", "one group per pitch and symmetry kind across the exits (a second exit's lead keeps its slot)",
      (FIELDFIT, '        group = (candidate["order"], candidate["pitch"], bool(candidate.get("symmetric")))\n',
       '        group = (candidate["pitch"], bool(candidate.get("symmetric")))\n')),
    m("M/sec26-displaced-dropped", "mask P5 sec26", "the tip-first field (and the lead's tie) replace the lead (the crank's 696 is no longer proposed)",
      (FIELDFIT, "        queue[at:at] = placed\n", "        queue[at:at + 1] = placed\n")),
    m("M/sec26-key-without-tip-lead", "mask P5 sec26", "the proposal key lacks the tip-first flag (a displaced lead of the same readout, the crank's 696, is dropped)",
      (FIELDFIT, '(bool(candidate["symmetric"]), lead)\n', '(bool(candidate["symmetric"]), False)\n'),
      (FIELDFIT, '(metrics["symmetry"]["field"], lead)\n', '(metrics["symmetry"]["field"], False)\n')),
    m("M/sec26-full-window-ignored", "mask P5 sec26", "a full lead's tip pass ignores section 23's window (its rectangles' rows read from the whole lattice, "
      "placed as the window's)",
      (FIELDFIT, "            for item in rectangles_by_top(plain[low:high + 1], up[low:high + 1], rows_cap, columns_cap, window_zones):\n",
       "            for item in rectangles_by_top(plain, up, rows_cap, columns_cap, zones):\n")),
    # M/sec26-rectangle-reference-farthest and M/sec26-rectangle-share-100 (shape rectangle's tip-first rectangle, 26d)
    # retired with section 26.16: CAD mode has no shape rectangle.  M/sec26-rectangle-window-ignored became
    # M/sec26-full-window-ignored (the same window on a full lead's pass).
    # Section 26's round 2 (26.15): the lead's zero-cost tie, tip_first false as the ties alone; and what round 1 left
    # unpinned (its review).  Its tip-zone guard and tie-break, shape rectangle's 80 % floor and column guard, and their
    # mutants (M/sec26-zone-guard-removed, M/sec26-zone-guard-lead-only, M/sec26-zone-tie-break-dropped,
    # M/sec26-tie-break-lead-dropped, M/sec26-rectangle-floor-70, M/sec26-rectangle-columns-unguarded,
    # M/sec26-rectangles-narrowest-ignored, M/sec26-symmetric-narrowest-ignored) retired with section 26.16 (reach first:
    # a pointed tip may end in a single taxel; no rectangle rule in CAD).
    m("M/sec26-tie-dropped", "mask P5 sec26", "the lead's zero-cost tie is not placed (the long taper's 844 stays 0.5 mm short of its tie)",
      (FIELDFIT, "        if _field_key(tie) != _field_key(lead):\n", "        if False:\n")),
    m("M/sec26-pass-drops-short-ties", "mask P5 sec26", "the tip pass keeps no tie of the lead short of the tip-first field's reach (T0 is the lead whenever T reaches "
      "farther: the long taper's 844 stays 0.5 mm short)",
      (FIELDFIT, "            if reach < farthest - slack and not (tie and reach >= tied - slack):\n", "            if reach < farthest - slack:\n")),
    m("M/sec26-pass-stops-at-farthest", "mask P5 sec26", "the tip pass stops at the tip-first field's reach (round 1's stop: a tie on a lattice reaching less is missed)",
      (FIELDFIT, "        if reach_top < tied - slack:\n", "        if reach_top < farthest - slack:\n")),
    m("M/sec26-false-takes-the-share", "mask P5 sec26", "tip_first false gives up taxels as true does (the 3 % share)",
      (FIELDFIT, '    return bool(options.get("tip_first", True)) and tip_on(options)\n', "    return tip_on(options)\n")),
    m("M/sec26-false-skips-the-step", "mask P5 sec26", "tip_first false skips the step (55ae8fe's order: no zero-cost ties, no metrics)",
      (FIELDFIT, '    return options.get("objective") != "max_area"\n', '    return bool(options.get("tip_first", True)) and options.get("objective") != "max_area"\n')),
    m("M/sec26-lead-reach-after-corners", "mask P5 sec26", "lead_rank puts the reach after the corner tolerance's count (a cornered field reaching farther no longer leads)",
      (FIELDFIT, "    return rank[:6] + (-tip_reach(candidate),) + rank[6:]\n", "    return rank[:7] + (-tip_reach(candidate),) + rank[7:]\n")),
    m("M/sec26-pass-no-centred", "mask P5 sec26", "the tip pass skips an asymmetric lead's centred phase (tri_a's 55 at 3.9 mm stays 0.58 mm short)",
      (FIELDFIT, "    if middle not in phases:\n        phases.append(middle)\n", "    if False:\n        phases.append(middle)\n")),
    m("M/sec26-pass-symmetric-no-centred", "mask P5 sec26", "the tip pass skips a symmetric lead's centred row phase (the equilateral's 342, the fin's 248 at 3 mm)",
      (FIELDFIT, "        if middle not in rows:\n            rows.append(middle)\n", "        if False:\n            rows.append(middle)\n")),
    m("M/sec26-pass-far-ignored", "mask P5 sec26", "the tip pass ignores the tails' reach (a field beyond the row the reach loop held the search to)",
      (FIELDFIT, "        far = None if search.reach is None else far_row(grid, search.reach)\n        for rows_cap, columns_cap in (rectangle_caps if full else shaped_caps):\n",
       "        far = None\n        for rows_cap, columns_cap in (rectangle_caps if full else shaped_caps):\n")),
    m("M/sec26-peel-fallback-removed", "mask P5 sec26", "a peeled tip-first field keeps the slot whatever it lost (below its floor, out of its lead)",
      (FIELDFIT, '        if peeled is not None and lead and not tip_peel_holds(candidate["tip"], peeled):\n', "        if False:\n")),
    m("M/sec26-peel-fallback-floor-only", "mask P5 sec26", "the peel fallback checks the floor only (a peel out of its lead or notched keeps the slot)",
      (FIELDFIT, '    return peeled["value"] >= tip["floor"] and tip_reach(peeled) >= tip["cut"] and (peeled["full"] or not tip["full"])\n',
       '    return peeled["value"] >= tip["floor"]\n')),
    # CAD mode without rectangles (the user's decision of 2026-10-26, P5-diagonal-bus.md section 26.16): a fit refuses
    # shape rectangle, the generic template and a rectangle preference; a saved placement naming them maps as fitted.
    m("M/sec26-cad-only-accepted", "mask P5 sec26.16", "a fit takes shape rectangle, the generic template and a rectangle preference silently (fitting the "
      "selected area as if they were not named)",
      (FIT, "        elif not fitted:\n", "        elif False:\n")),
    m("M/sec26-map-refuses-saved", "mask P5 sec26.16", "the map refuses a saved placement whose options name shape rectangle, the generic template or a "
      "rectangle preference (placements saved before section 26.16 no longer map)",
      (PLACE, '    options = parse_options(map_options(header.get("options", placement.get("options", {})), design), mapping=True)\n',
       '    options = parse_options(map_options(header.get("options", placement.get("options", {})), design))\n')),
    # Round 3c's review (P5-diagonal-bus.md section 26.17): the lead's zero-cost tie takes the lead's place, the displaced
    # field's rank and the taxels given are reported as documented, and a saved placement holds only what a fit accepted.
    m("M/sec26-tie-beside-the-lead", "mask P5 sec26.17", "the lead's tie no longer takes the lead's place: the lead is proposed after a tie of another "
      "readout too (round 3c: the right triangle's symmetric 272 on its hypotenuse pushed out of the five at 2.5 mm, 16 rows; "
      "since section 26.18 its leg's turned 160)",
      (FIELDFIT, '            placed[-1]["place"] = (id(lead), lead["value"])\n', "            pass\n")),
    m("M/sec26-tie-peel-holds", "mask P5 sec26.17", "a tie peeled under the lead's taxels is proposed in the lead's place (a tie gives up taxels; the lead follows it)",
      (FIELDFIT, '        if peeled is not None and candidate.get("tip_tie") and peeled["value"] < candidate["place"][1]:\n', "        if False:\n")),
    m("M/sec26-displaced-own-only", "mask P5 sec26.17", "metrics.tip.displaced names the displaced field's own proposal only (None where its tie took its place: "
      "round 3c's 376 of 738 tip-first fields on the 732 frames)",
      (FIELDFIT, "            tip[\"displaced\"] = None if root is None else places.get(root, ranks.get(root))\n",
       "            tip[\"displaced\"] = None if root is None else ranks.get(root)\n")),
    m("M/sec26-given-from-the-lead", "mask P5 sec26.17", "taxels_given counts from the displaced lead again (negative where the pass finds a larger field than the search)",
      (FIELDFIT, '            best["tip"] = dict(found, displaced=id(lead), given=found["most"] - best["value"])\n',
       '            best["tip"] = dict(found, displaced=id(lead), given=lead["value"] - best["value"])\n')),
    m("M/sec26-map-takes-any-saved-value", "mask P5 sec26.17", "the map takes any value of the removed options (shape circle, a preference of 500 %, a "
      "template object), not only what a fit accepted before section 26.16",
      (FIT, "        if mapping:\n            saved = SAVED_VALUES[key]\n", "        if mapping:\n            continue\n")),
    # The user's decisions of 2026-10-27: on a symmetric face the sensor is symmetric (section 26.17), unless a field that
    # breaks the symmetry holds at least 20 % more (section 26.19: SYMMETRY_GAIN, decided before the tip step, the rotation
    # with it); a symmetric group's tip share measured from its symmetric fields.
    m("M/sec26-symmetric-within-3-percent", "mask P5 sec26.19", "the threshold at section 22's 3 % again (the isosceles triangle's 341 on a leg "
      "before its base's symmetric 328, the 58 mm axis-hole plate's 500 before its symmetric 420)",
      (FIELDFIT, "SYMMETRY_GAIN = (120, 100)\n", "SYMMETRY_GAIN = (103, 100)\n")),
    m("M/sec26-symmetric-without-threshold", "mask P5 sec26.19", "every symmetric exit's best symmetric field first whatever another field holds "
      "(section 26.17's rule: the holed plates' symmetric 247 and 209 first again, not their turned 396 and 344)",
      (FIELDFIT, '    lead = by_tip(sorted((candidate for _, candidate in sorted(best.items()) if symmetric_leads(candidate["value"], most)),\n',
       '    lead = by_tip(sorted((candidate for _, candidate in sorted(best.items())),\n')),
    m("M/sec26-symmetric-threshold-boundary", "mask P5 sec26.19", "the symmetric field still leads a field that holds exactly 1.2 times its value "
      "(the lead's 20 % or more: at 20 % the other field leads)",
      (FIELDFIT, "    return symmetric * SYMMETRY_GAIN[0] > other * SYMMETRY_GAIN[1]\n", "    return symmetric * SYMMETRY_GAIN[0] >= other * SYMMETRY_GAIN[1]\n")),
    m("M/sec26-symmetric-threshold-after-tip", "mask P5 sec26.19", "the symmetric decision counts the tip's 3 %: taken on what the tip-first field "
      "may hold (97 % of the best symmetric field), not on the best symmetric field before the tip step (a symmetric 100 loses "
      "its lead to an asymmetric 119)",
      (FIELDFIT, '    lead = by_tip(sorted((candidate for _, candidate in sorted(best.items()) if symmetric_leads(candidate["value"], most)),\n',
       '    lead = by_tip(sorted((candidate for _, candidate in sorted(best.items()) if symmetric_leads(-(-candidate["value"] * TIP_SHARE[0] // TIP_SHARE[1]), most)),\n'),
      (FIELDFIT, '        if first is not None and id(first) not in placed and symmetric_leads(first["value"], top[candidate["order"]]):\n',
       '        if first is not None and id(first) not in placed and symmetric_leads(-(-first["value"] * TIP_SHARE[0] // TIP_SHARE[1]), top[candidate["order"]]):\n')),
    m("M/sec26-symmetric-never-turned", "mask P5 sec26.19", "an exit with a symmetric field is never turned (section 26.17's rule: the holed "
      "plates' sides unturned, their turned 396 and 344 not searched; the 59 mm axis-hole plate unturned)",
      (FIELDFIT, '            skipped = [order for order in sorted(mirrored) if symmetric_leads(max(c["value"] for c in mirrored[order]), best[order])]\n',
       "            skipped = sorted(mirrored)\n")),
    m("M/sec26-symmetric-share-from-all", "mask P5 sec26.17", "a symmetric group's tip share is measured from every field on its exit (round 3c: a "
      "symmetric field more than 3 % under an asymmetric one gives up nothing and never moves toward the tip)",
      (FIELDFIT, '    if lead.get("symmetric"):\n        same = [candidate for candidate in same if candidate.get("symmetric")]\n',
       '    if False:\n        same = [candidate for candidate in same if candidate.get("symmetric")]\n')),
    # Round 3c's review, its test gaps (section 26.17): T0's p / 8 slack, its ties of more taxels, the pass's floor within
    # the slack of the farthest reach.
    m("M/sec26-tie-slack-zero", "mask P5 sec26.17", "T0 is the farthest tie alone, no p / 8 slack (the taper's 20 x 13 at 3 mm with the 32x16 reader, "
      "not the denser 20 x 12 0.175 mm short)",
      (FIELDFIT, "    tie = min([candidate for candidate in ties if tip_reach(candidate) >= tied - slack], key=lead_rank)\n",
       "    tie = min([candidate for candidate in ties if tip_reach(candidate) >= tied], key=lead_rank)\n")),
    m("M/sec26-ties-equal-only", "mask P5 sec26.17", "T0 is of the fields with exactly the lead's taxels (tri_a's 8 x 6 = 48 under 12 rows, a tie with 6 "
      "more, not proposed with tip_first false)",
      (FIELDFIT, '    ties = [candidate for candidate in pool if candidate["value"] >= lead["value"]]\n',
       '    ties = [candidate for candidate in pool if candidate["value"] == lead["value"]]\n')),
    m("M/sec26-need-without-slack", "mask P5 sec26.17", "the pass runs a lattice at the floor only when it reaches the farthest reach itself (the "
      "disk's tip-first 16 x 23 = 318 under 16 rows, 0.05 mm short of it, missed: the 16 x 24 leads; the equilateral's 342 "
      "before section 26.18)",
      (FIELDFIT, '        need = floor if reach_top >= farthest - slack else lead["value"]\n', '        need = floor if reach_top >= farthest else lead["value"]\n')),
    # Round 4's review (P5-diagonal-bus.md section 26.18): every exit of the fit without the caps searched on its own under
    # them, a symmetric group's eighth row phases and its slack, the taxels given from the lead and its pass, the map on
    # the generic template, and the edges of the tie's place and peel (the verifier's MU4, MU19 and MU13).
    m("M/sec23-first-exit-alone", "mask P5 sec26.18", "only the first exit of the fit without the caps is searched on its own under them (round 4: the "
      "right triangle's hypotenuse prunes its legs' fields, two proposals under 12 rows)",
      (FIELDFIT, "            pending = own_exits(reference)\n", "            pending = own_exits(reference)[:1]\n")),
    m("M/sec23-own-exits-in-their-order", "mask P5 sec26.18", "the exits searched on their own go in their own order, not the fit's without the caps (the "
      "isosceles triangle's legs before its symmetric base under 12 rows)",
      (FIELDFIT, "            pending = own_exits(reference)\n", "            pending = sorted(own_exits(reference))\n")),
    m("M/sec23-own-exits-up-front", "mask P5 sec26.18", "every capped exit is searched on its own before the first field is built (the proposals the "
      "same, the work not: the fin under 32 rows searches its six exits, not two; the fin with reader auto 7.8 -> 25 s)",
      (FIELDFIT, "        if index == len(queue):\n            # The queue's end:", "        if index == len(queue) or pending:\n            # The queue's end:")),
    m("M/sec26-symmetric-tip-quarter-phases", "mask P5 sec26.18", "a symmetric group's tip pass takes the quarter row phases only (the isosceles "
      "triangle's tip-first 328 reaching 56.7 mm, not the 322 at 57.15 mm)",
      (FIELDFIT, "        rows += [round(k * pitch / TIP_ROW_PHASES, 6) for k in range(1, TIP_ROW_PHASES, 2)]\n", "")),
    m("M/sec26-symmetric-slack-eighth", "mask P5 sec26.18", "a symmetric group's slack is p / 8, a whole step of its row phases (the taper's 353 an "
      "eighth phase short of the farthest leads with 2 more taxels, not the 351)",
      (FIELDFIT, '    if lead.get("symmetric"):\n        slack = int(round(lead["pitch"] * 1e6)) // TIP_SYMMETRIC_SLACK\n', "")),
    m("M/sec26-given-from-the-exits-most", "mask P5 sec26.18", "taxels_given counts from the share's M again (the right triangle's 84 under 12 rows "
      "gives up 72, from its hypotenuse's symmetric 156 never in its place)",
      (FIELDFIT, '"most": max([lead["value"]] + [candidate["value"] for candidate in pool]),', '"most": max([most] + [candidate["value"] for candidate in pool]),')),
    m("M/sec26-map-takes-generic-fill", "mask P5 sec26.18", "the map takes on the generic template what a fit then refused (shape fill, containment "
      "field, more than 32 columns named: 88 of 9900 fuzzed option sets)",
      (FIT, '    if mapping and named.get("template") == "generic":\n', "    if False:\n")),
    m("M/sec26-tie-place-any-value", "mask P5 sec26.18", "a tip-first field that is the lead's tie takes the lead's place peeled under its taxels too "
      "(the disk's 24 x 23 lost behind the peeled 446; the verifier's MU4)",
      (FIELDFIT, '        if "place" in candidate and candidate["value"] >= candidate["place"][1]:\n', '        if "place" in candidate:\n')),
    m("M/sec26-tie-peel-check-on-tip-first", "mask P5 sec26.18", "the tie's peel check on a tip-first field that is the tie (its peel under the lead's "
      "taxels dropped though it still leads; the verifier's MU19)",
      (FIELDFIT, 'if peeled is not None and candidate.get("tip_tie") and peeled["value"] < candidate["place"][1]:',
       'if peeled is not None and "place" in candidate and peeled["value"] < candidate["place"][1]:')),
    m("M/sec26-tie-peel-equal-refused", "mask P5 sec26.18", "a tie's peel with exactly the lead's taxels gives the place back (tri_a's 7 x 6 = 42 "
      "under 12 rows; the verifier's MU13)",
      (FIELDFIT, 'peeled["value"] < candidate["place"][1]:\n            peeled = None  # a tie gives up no taxel',
       'peeled["value"] <= candidate["place"][1]:\n            peeled = None  # a tie gives up no taxel')),
)

# --------------------------------------------------------------------------
# CAD mode's border of the taxels (docs/CAD_BORDER.md, surface/border.py).
# --------------------------------------------------------------------------

BORDER_PY = "surface/border.py"

BORDER = (
    m("S/border-lattice-ignored", "CAD border", "the field fit's lattice ignores the border (its runs are not capped where a taxel square leaves it)",
      (FIELDFIT, '        if getattr(space, "border", None) is not None:\n            # The user\'s border (surface.border): a run\'s every taxel square inside it.\n',
       '        if False:\n            # The user\'s border (surface.border): a run\'s every taxel square inside it.\n')),
    m("S/border-record-not-required", "CAD border", "the map's taxels_inside_border record always passes (a taxel outside the border goes unnoticed)",
      (BORDER_PY, '        "passed": not found,\n', '        "passed": True,\n')),
    m("S/border-edge-wrong", "CAD border", "base.border_edge i is taken as the border's next edge (i + 1)",
      (BORDER_PY, '    side = edge_side(points, index, chart)\n    if not side["edges"]:\n        raise SurfaceError(CODE, f"Border edge {index} has no surface',
       '    side = edge_side(points, (index + 1) % n, chart)\n    if not side["edges"]:\n        raise SurfaceError(CODE, f"Border edge {index} has no surface')),
)

# --------------------------------------------------------------------------
# The EasyEDA Pro projects (docs/EASYEDA_EXPORT.md, exporters/easyeda_pro.py).
# --------------------------------------------------------------------------

EASYEDA_PY = "exporters/easyeda_pro.py"
COMPARE = "tools/compare_easyeda_gerbers.py"

EASYEDA = (
    m("X/easyeda-material", "EasyEDA export", "the stiffener material written as the format spec's 'PI' (EasyEDA Pro resets an unknown name to Polyimide)",
      (EASYEDA_PY, 'STIFFENER_MATERIALS = {"polyimide": "Polyimide"}', 'STIFFENER_MATERIALS = {"polyimide": "PI"}')),
    m("X/easyeda-thickness", "EasyEDA export", "the FPC_FILL thickness hard-coded to 0.2 mm instead of the profile's",
      (EASYEDA_PY, '"thickness": thickness, "path": [_ring_path(stiffener["points"])]', '"thickness": 0.2, "path": [_ring_path(stiffener["points"])]')),
    m("X/easyeda-net-dropped", "EasyEDA export", "the first pad of each footprint loses its net (PAD_NET)",
      (EASYEDA_PY, '{"partitionId": "", "padNet": pad["net"], "padLen": 0}', '{"partitionId": "", "padNet": pad["net"] if pad_number > 1 else "", "padLen": 0}')),
    m("X/easyeda-outline-layer", "EasyEDA export", "the board outline drawn on the Top Layer instead of the Board Outline Layer",
      (EASYEDA_PY, '"partitionId": "", "groupId": 0, "netName": "", "layerId": LAYER_OUTLINE,', '"partitionId": "", "groupId": 0, "netName": "", "layerId": LAYER_TOP,')),
    m("X/easyeda-coverlay-layer", "EasyEDA export", "the coverlay openings on the Bottom Solder Mask Layer",
      (EASYEDA_PY, "LAYER_TOP_COVERLAY = 5  #", "LAYER_TOP_COVERLAY = 6  #")),
    m("X/easyeda-fpc-mode", "EasyEDA export", "the stiffener layers 58 and 59 out of use (no FPC mode)",
      (EASYEDA_PY, "body.update(use=True, show=True)  # FPC mode", "body.update(use=False, show=False)  # FPC mode")),
    m("X/easyeda-pad-mask", "EasyEDA export", "the pads follow the solder-mask rule instead of a zero expansion",
      (EASYEDA_PY, '"topSolderExpansion": 0, "bottomSolderExpansion": 0, "topPasteExpansion": 0,', '"topSolderExpansion": None, "bottomSolderExpansion": None, "topPasteExpansion": 0,')),
    m("X/easyeda-track-pad-rule", "EasyEDA export", "the track-to-pad clearance from the contacts only (the electrodes, SMD pads too, forgotten)",
      (EASYEDA_PY, '"track_pad": min(required("pad_trace_clearance"), required("electrode_route_clearance")),', '"track_pad": required("pad_trace_clearance"),')),
    m("X/easyeda-rule-rounding", "EasyEDA export", "the design rules rounded to 1e-4 mil instead of floored (above our DRC's limit)",
      (EASYEDA_PY, "return _num(math.floor(float(millimetres) * MIL_PER_MM * 10000.0) / 10000.0)", "return _num(round(float(millimetres) * MIL_PER_MM, 4))")),
    m("X/easyeda-numbering", "EasyEDA export", "each placeholder reserves one number too many (element numbers no longer their ids)",
      (EASYEDA_PY, '{"dataType": data_type, "max": first})', '{"dataType": data_type, "max": first + 1})')),
    m("X/easyeda-deflate", "EasyEDA export", "the .epro2 members deflated (bytes depend on zlib)",
      (EASYEDA_PY, "                info.compress_type = ZIP_STORED\n                info.create_system = 3\n", "                info.compress_type = 8\n                info.create_system = 3\n")),
    m("X/easyeda-channel", "EasyEDA export", "the PCB components' Channel ID names the wrong schematic component",
      (EASYEDA_PY, '"Channel ID": f"$1e{index}"},', '"Channel ID": f"$1e{index + 1}"},')),
    m("X/easyeda-cutouts", "EasyEDA export", "the routed cutouts left out of the Board Outline Layer",
      (EASYEDA_PY, '        self.contours = [board["outline"]["points"], *board["outline"].get("cutouts", [])]\n', '        self.contours = [board["outline"]["points"]]\n')),
    m("X/easyeda-route", "EasyEDA export", "the HTTP route renamed (/api/export/easyeda)",
      (APP, 'EASYEDA_ROUTES = {"/api/export/easyeda-pro": "easyeda_pro_zip"}', 'EASYEDA_ROUTES = {"/api/export/easyeda": "easyeda_pro_zip"}')),
    m("X/easyeda-button", "EasyEDA export", "the web UI without its EasyEDA Pro download",
      ("web/gen.html", '            <button type="button" data-export="easyeda-pro" disabled', '            <button type="button" data-export="easyeda" disabled')),
    m("X/easyeda-compare-outline", "EasyEDA export", "the comparison tool fills the outline from the outermost crossings (cutouts no longer holes)",
      (COMPARE, "    _pairs(segments, intervals)\n", "    _pairs({k: [min(xs), max(xs)] for k, xs in segments.items()}, intervals)\n")),
)

# --------------------------------------------------------------------------
# The sensor on the part beside the stacked view (the user's request of
# 2026-11-05): Gen by Surface's second figure, its gate and its art (the
# stdlib suite), and its geometry in web/cad/drape.js (the Playwright checks:
# tools/browser/mutants.py's "cad" kind kills both drape.js mutants with
# cad_checks.py part_on_part).  Its review of 2026-11-05: the checks' reads
# and its buffers (the stdlib suite), its antialiased outlines and its framing
# of a large part (the "cad" kind: part_on_part and part_crank_fill).  Its
# second review: the figure's cursor (the stdlib suite; its mutant of the
# split's room for the registration's caption went with the caption on
# 2026-11-06), and no seam round an outline over the part (the "cad" kind).  Its
# look of 2026-11-05 (the look lab's, merged): its own lights, the tone
# mapping, the studio's single warning and fallback, the edge bands drawn
# from the front, the contact shade made and drawn in Assembled only and the
# film's face not drawn there (the stdlib suite); the film no longer a flat
# black, the contact shade drawn at all and the edge bands drawn (the "cad"
# kind: part_on_part).  The look's fix round of 2026-11-05 (its review's
# minors): a lost context's objects dropped, not disposed, when it comes back
# (the stdlib suite, and the "cad" kind: part_on_part_studio's
# INVALID_OPERATION count), the measures out of the studio's try and guarded,
# a stack without a contact footprint looked for once a drawing (the stdlib
# suite, and the "cad" kind: part_on_part_patches), the shader edits' anchors
# in the vendored three.js (the stdlib suite), and the contact shade's core
# inside the footprint's edge on an edge facing the camera (the stdlib suite,
# and the "cad" kind: part_on_part_contact's shade along the WXAI sock's stack edge).
# The user's decision of 2026-11-05 (its Exploded home the left figure's as
# it opens): the home's tilt the left's, its spin's sign, the camera's up the
# stack's normal and the arrow keys' sense the left's (the stdlib suite:
# test_surface_web; the "cad" kind kills the last three with part_on_part's
# comparison with the left figure).
# The 3D view in the same light (the user's request of 2026-11-05): the
# figure's lights, studio, tone mapping and warnings moved to web/cad/studio.js
# (the figure drawing the same pixels), whose mutants above now edit it; the
# 3D view's part in the studio, its markers unlit, the studio made once a
# renderer and again (never disposed) when a lost context comes back, its
# reads with ?probe only and a drag's diffuse material on a software
# renderer only (the stdlib suite, and tools/browser/mutants.py's "cad" kind:
# cad_checks part_view_look).
# --------------------------------------------------------------------------

DRAPE = "web/cad/drape.js"
ONPART = "web/cad/onpart.js"
STUDIO = "web/cad/studio.js"
VIEWER = "web/cad/viewer.js"
ON_PART = (
    m("M/web-on-part-gate", "2026-11-05", "styles.css: the sensor on the part not hidden outside Gen by Surface (Rectangular mode shows an empty second figure)",
      ("web/styles.css", ".stack-figure.is-on-part { display:none; }", ".stack-figure.is-on-part { display:block; }")),
    m("M/web-board-art-listener", "2026-11-05", "app.js: no answer to fpc:board-art (the sensor on the part never gets the boards' art)",
      (WEB, '  document.addEventListener("fpc:board-art", event => { if (event.detail) event.detail.result = boardArt(event.detail); });\n', "")),
    # The F/on-part mutants were expected to survive (browser behaviour, the Playwright checks') until the verification of
    # the merge of 2026-11-17: the suite kills them now, all nine by test_library's ShowcasePageTests, its pin of the
    # sources the showcase's pictures were shot from (the pictures go stale; the defect itself is the Playwright checks' to
    # see), F/on-part-mirror by test_showcase's wrap too and F/on-part-film-flat by test_surface_web's film lamp too.
    m("F/on-part-mirror", "2026-11-05", "browser: the top FPC laid on the part unmirrored (its copper side's art as if seen from outside)",
      (DRAPE, "  const bx = isTop(art) ? ox + (Rx + Rw - sx) : ox + (sx - Rx);\n", "  const bx = isTop(art) ? ox + (sx - Rx) : ox + (sx - Rx);\n")),
    m("F/on-part-texture-rows", "2026-11-05", "browser: the boards' art upside down on their sheets (the texture's rows not flipped)",
      (DRAPE, "  return [(sx - vx) / vw, 1 - (sy - vy) / vh];\n", "  return [(sx - vx) / vw, (sy - vy) / vh];\n")),
    m("M/web-on-part-probe-gate", "2026-11-05 review", "main.js: the sensor on the part compared with the map on every page, not with ?probe only",
      (CAD_MAIN, "const metrics = ON_PART_PROBE ? D.metrics(stack, plan.map, result.boards) : {};", "const metrics = D.metrics(stack, plan.map, result.boards);")),
    m("M/web-on-part-buffers", "2026-11-05 review", "onpart.js: Exploded / Assembled gives each sheet a new position attribute (its old GL buffer left to the garbage collector)",
      (ONPART, "      attribute.copyArray(view.mode === \"assembled\" ? sheet.assembled : sheet.positions);\n",
       "      geometry.setAttribute(\"position\", new THREE.BufferAttribute(view.mode === \"assembled\" ? sheet.assembled : sheet.positions, 3));\n")),
    m("F/on-part-coverage", "2026-11-05 review", "browser: the sheets' alpha test not turned into coverage (their outlines in hard steps)",
      (ONPART, "function coverage(material) {\n  material.alphaToCoverage = true;\n", "function coverage(material) {\n  return material;\n  material.alphaToCoverage = true;\n")),
    m("F/on-part-framing", "2026-11-05 review", "browser: the part framed within 1.3 times the sheets' radius again (the crank's tip runs off the pane)",
      (DRAPE, "export const PART_FRAME_SHARE = 3;\n", "export const PART_FRAME_SHARE = 1.3;\n")),
    m("M/web-on-part-cursor", "2026-11-05 review 2", "onpart.js: OrbitControls' inline cursor left at auto (no grab over the figure)",
      (ONPART, '  controls.cursorStyle = "grab";\n', "")),
    m("F/on-part-seams", "2026-11-05 review 2", "browser: the sheets' coverage alpha written as it is (the pane seen through every outline over the part)",
      (ONPART, "  Object.assign(material, {blending: THREE.CustomBlending,", "  Object.assign(material, {blending: THREE.NormalBlending,")),
    m("M/web-on-part-tone", "2026-11-05 look", "studio.js: ACES filmic tone mapping instead of Khronos PBR Neutral (the art's colours shifted; the 3D view's too)",
      (STUDIO, "  renderer.toneMapping = THREE.NeutralToneMapping;\n", "  renderer.toneMapping = THREE.ACESFilmicToneMapping;\n")),
    m("M/web-on-part-warn-once", "2026-11-05 look", "studio.js: the look's fallbacks warn on every shader compiled, not once a cause",
      (STUDIO, "    warned.add(key);\n", "")),
    m("M/web-on-part-studio-fallback", "2026-11-05 look", "studio.js: the studio made without half-float render targets (no fallback to the lights alone)",
      (STUDIO, '    if (!(extensions.has("EXT_color_buffer_float") || extensions.has("EXT_color_buffer_half_float"))) {\n', "    if (false) {\n")),
    m("M/web-on-part-bands-side", "2026-11-05 look", "onpart.js: the film's edge band drawn from both sides (its far wall over the stack)",
      (ONPART, "roughness: FILM_LOOK.roughness, side: THREE.FrontSide})", "roughness: FILM_LOOK.roughness, side: THREE.DoubleSide})")),
    m("M/web-on-part-contact-lazy", "2026-11-05 look", "onpart.js: the contact shade's footprint made on every drawing, Exploded too (34-55 ms of JS for a view not shown)",
      (ONPART, '    if (view.contact !== null || view.mode !== "assembled" || !view.sheets || !PATCHES.contact) return;\n',
       "    if (view.contact !== null || !view.sheets || !PATCHES.contact) return;\n")),
    m("M/web-on-part-contact-mode", "2026-11-05 look", "onpart.js: the contact shade drawn in Exploded too, once Assembled has made it",
      (ONPART, '    if (view.mode === "assembled" && view.contact && !view.shadeOff) contact', "    if (view.contact && !view.shadeOff) contact")),
    m("M/web-on-part-film-face", "2026-11-05 look", "onpart.js: the film's face drawn assembled, under both boards (8-17 ms a frame on SwiftShader for nothing)",
      (ONPART, '    if (film) film.children[0].visible = view.mode !== "assembled";\n', "    if (film) film.children[0].visible = true;\n")),
    m("M/web-on-part-restore-dispose", "2026-11-05 fixes", "onpart.js: the lost context's studio disposed when the context comes back (its GL objects deleted in the new one: INVALID_OPERATION)",
      (ONPART, "    look.environment = studioFor(renderer);\n    clear({lost: true});\n",
       "    look.environment?.dispose();\n    look.environment = studioFor(renderer);\n    clear({lost: true});\n")),
    m("M/web-on-part-restore-sheets", "2026-11-05 fixes", "onpart.js: the lost context's sheets and part disposed when the context comes back (INVALID_OPERATION in the new one)",
      (ONPART, "    clear({lost: true});\n", "    clear();\n")),
    m("M/web-on-part-measure-in-try", "2026-11-05 fixes", "studio.js: the studio's measure inside its build's try again (a measure that throws throws away the studio made)",
      (STUDIO, "      target = studio(renderer);\n    } catch (error) {", "      target = studio(renderer);\n      performance.measure?.(studied, {start: started});\n    } catch (error) {")),
    m("M/web-on-part-measure-unguarded", "2026-11-05 fixes", "studio.js: a measure unguarded (User Timing Level 3's options throw in an older browser, through show() and setMode())",
      (STUDIO, "  try {\n    performance.measure?.(name, {start: started});\n  } catch {\n    // No measure; nothing else lost.\n  }\n",
       "  performance.measure?.(name, {start: started});\n")),
    m("M/web-on-part-contact-none", "2026-11-05 fixes", "onpart.js: a stack without a contact footprint has it looked for again at every Assembled (35-60 ms of JS each time)",
      (ONPART, '    if (view.contact !== null || view.mode !== "assembled"', '    if (view.contact || view.mode !== "assembled"')),
    m("M/web-on-part-anchor", "2026-11-05 fixes", "onpart.js: the contact shade's anchor in three.js's text misspelt (no shade, and a warning, on every visitor's page)",
      (ONPART, '["#include <opaque_fragment>", `if ( contactStrength', '["#include <opaque_fragment >", `if ( contactStrength')),
    m("M/web-on-part-contact-inner", "2026-11-05 fixes", "onpart.js: the contact shade's core outside the footprint only again (the WXAI sock's light line between the stack's edge and its shade)",
      (ONPART, "Math.max(0, core[t] - Math.min(cover[t], inner[t]))", "Math.max(0, core[t] - cover[t])")),
    m("M/web-on-part-contact-facing", "2026-11-05 fixes", "onpart.js: the core inside the footprint on every edge, those facing away too (the part seen past them darkened, beside the wrap's knuckle)",
      (ONPART, "				core *= mix( 1.0, smoothstep( 0.0, 1e-3, dot( outward, cameraPosition.xy - vContactWorld.xy ) ), inside );\n", "")),
    m("M/web-on-part-contact-turned", "2026-11-05 fixes", "onpart.js: the core's band inside the footprint round the cells turned from the normal too (a dark frame beside the wrap's knuckle)",
      (ONPART, "  const inner = eroded(cover, width, height, Math.max(1, Math.round(CONTACT.innerMm * k)));\n  for (let t = 0; t < cover.length; t += 1) if (!Number.isFinite(lift[t])) cover[t] = 0;\n",
       "  for (let t = 0; t < cover.length; t += 1) if (!Number.isFinite(lift[t])) cover[t] = 0;\n  const inner = eroded(cover, width, height, Math.max(1, Math.round(CONTACT.innerMm * k)));\n")),
    m("M/web-on-part-home-left", "2026-11-05 alignment", "drape.js: the sensor on the part's Exploded home tilted its own way, not as the left figure opens (app.js ORBIT_HOME)",
      (DRAPE, "export const HOME_TILT_DEG = 57;\n", "export const HOME_TILT_DEG = 50;\n")),
    m("M/web-on-part-home-spin", "2026-11-05 alignment", "drape.js: the Exploded home turned the other way about the stack's normal (the spin's sign: the left figure's mirror image)",
      (DRAPE, "  return [Math.sin(spin) * Math.sin(tilt), -Math.cos(spin) * Math.sin(tilt), Math.cos(tilt)];\n",
       "  return [-Math.sin(spin) * Math.sin(tilt), -Math.cos(spin) * Math.sin(tilt), Math.cos(tilt)];\n")),
    m("M/web-on-part-camera-up", "2026-11-05 alignment", "onpart.js: the camera's up the world's y again (the left figure's roll out of reach, a drag turning about the field's y)",
      (ONPART, "  camera.up.set(...HOME_UP);\n", "  camera.up.set(0, 1, 0);\n")),
    m("M/web-on-part-keys", "2026-11-05 alignment", "onpart.js: the arrow keys turning the figure the other way from the left figure's (OrbitControls' own sense)",
      (ONPART, "    const turn = {ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1]}[event.key];\n",
       "    const turn = {ArrowLeft: [1, 0], ArrowRight: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1]}[event.key];\n")),
    m("F/on-part-film-flat", "2026-11-05 look", "browser: the film a flat unlit black again (it reads as a hole cut in the stack)",
      (ONPART, "coverage(new THREE.MeshPhysicalMaterial({color: new THREE.Color(...rgb), map, alphaTest: ALPHA_TEST, side: THREE.DoubleSide, ...film,\n"
       "    sheenColor: new THREE.Color(...sheenRGB)}))",
       "coverage(new THREE.MeshBasicMaterial({color: new THREE.Color(...rgb), map, alphaTest: ALPHA_TEST, side: THREE.DoubleSide}))")),
    m("F/on-part-contact-never", "2026-11-05 look", "browser: the contact shade never drawn (no line where the stack meets the part)",
      (ONPART, "strength: [0.85, 0.4], most: 0.85};", "strength: [0, 0], most: 0.85};")),
    m("F/on-part-bands-off", "2026-11-05 look", "browser: the layers' edge bands not drawn (each sheet a paper-thin face again)",
      (ONPART, "    if (band?.geometry) {\n", "    if (false) {\n")),
    # The 3D view in the studio's light (2026-11-05; tests/test_surface_web.py, and the "cad" kind's part_view_look).
    m("M/web-view-own-lights", "2026-11-05 view look", "viewer.js: the 3D view's old lights again (a hemisphere and a sun) in place of the studio's",
      (VIEWER, "  camera.up.set(0, 0, 1);\n  const lights = studioLights(scene, camera);\n",
       "  camera.up.set(0, 0, 1);\n  scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 1.7));\n  const sun = new THREE.DirectionalLight(0xffffff, 1.3);\n"
       "  sun.position.set(0.3, 0.6, 1);\n  camera.add(sun);\n  scene.add(camera);\n  const lights = {place() {}, turn() {}};\n")),
    m("M/web-view-tone", "2026-11-05 view look", "viewer.js: the 3D view without the tone mapping (the studio's lights clip its faces toward the key)",
      (VIEWER, "  toneMap(renderer);\n  renderer.domElement.className = \"cad-canvas\";\n", "  renderer.domElement.className = \"cad-canvas\";\n")),
    m("M/web-view-markers-lit", "2026-11-05 view look", "viewer.js: the markers tone mapped (the border, the taxels and the handles off their own colours)",
      (VIEWER, "const markerMaterial = parameters => new THREE.MeshBasicMaterial({...parameters, toneMapped: false});",
       "const markerMaterial = parameters => new THREE.MeshBasicMaterial({...parameters});")),
    m("M/web-view-studio-per-model", "2026-11-05 view look", "viewer.js: the studio made again with each model (a PMREM render target per load, the last ones never disposed)",
      (VIEWER, "    const mesh = new THREE.Mesh(geometry, partMaterial(look));\n",
       "    look.environment = studioFor(renderer);\n    const mesh = new THREE.Mesh(geometry, partMaterial(look));\n")),
    m("M/web-view-restore-dispose", "2026-11-05 view look", "viewer.js: the lost context's studio disposed when it comes back (its GL objects deleted in the new one)",
      (VIEWER, "    look.environment = studioFor(renderer);\n    if (groups.mesh)",
       "    look.environment?.dispose();\n    look.environment = studioFor(renderer);\n    if (groups.mesh)")),
    m("M/web-view-restore-none", "2026-11-05 view look", "viewer.js: the studio not made again when a lost context comes back (the part mirrors a lost render target: black)",
      (VIEWER, "    look.environment = studioFor(renderer);\n    if (groups.mesh) groups.mesh.userData.look.envMap = look.environment?.texture || null;\n", "")),
    m("M/web-view-probe-gate", "2026-11-05 view look", "viewer.js: the 3D view's reads of its pixels without ?probe too (a render and a gl.readPixels each)",
      (VIEWER, "    if (!probe || !groups.mesh) return null;\n", "    if (!groups.mesh) return null;\n")),
    m("M/web-view-drag-everywhere", "2026-11-05 view look", "viewer.js: a drag's diffuse material on a GPU too (the look's reflections gone while turning, for nothing)",
      (VIEWER, "  dragMaterial = SOFTWARE_RENDERER.test(info.renderer) ? diffuseMaterial() : null;\n", "  dragMaterial = diffuseMaterial();\n")),
    # The film's own lamp (the user's of 2026-11-05, 再调一下你说的黑色压阻膜: tests/test_surface_web.py, and the "cad"
    # kind's part_on_part with the film's satin check at discriminating levels again).
    m("M/web-on-part-film-lamp-anchor", "2026-11-05 film", "onpart.js: the film's lamp's anchor in three.js's text misspelt (the film nearly a flat black again, and a warning, on every visitor's page)",
      (ONPART, '["#include <lights_fragment_end>", `{', '["#include <lights_fragment_end >", `{')),
    m("F/on-part-film-unlit", "2026-11-05 film", "browser: the film's own lamp out (at the left figure's home it mirrors the room between the softboxes: nearly a flat black)",
      (ONPART, "const FILM_LAMP = {aim: 1.5, out: 0.3, intensity: 0.2};", "const FILM_LAMP = {aim: 1.5, out: 0.3, intensity: 0};")),
)

MUTANTS = AUDIT + ENGINE + API + EXPORT + TESTS_AND_DOCS + GOLD_FINGERS + SURFACE + MASKED_FIELD + DIAGONAL + FIELD_FIT + BORDER + EASYEDA + ON_PART


# The Library's writer (tools/library_write.py, the user's requests of 2026-11-05): the request the page sends for each
# sensor and the product rules on its proposal #1, which tests/test_library.py checks on the committed fits.
LIBRARY_WRITE = "tools/library_write.py"
LIBRARY = (
    m("S/library-unit", "2026-11-05 Library", "the Library's writer sends a unit (the page sends none: its Auto unit, the engine's guess)",
      (LIBRARY_WRITE, '    request = {"name": part["mesh"]["name"][:200], "selection"',
       '    request = {"name": part["mesh"]["name"][:200], "unit": "mm", "selection"'), killers=("test_library.",)),
    m("S/library-numbers", "2026-11-05 Library", "the Library's writer keeps integral floats (20.0, which the browser writes 20)",
      (LIBRARY_WRITE, "    if isinstance(value, float) and value.is_integer():\n        return int(value)\n",
       "    if isinstance(value, float) and value.is_integer():\n        return value\n"), killers=("test_library.",)),
    m("S/library-tails-rule", "2026-11-05 Library", "the Library's product rules let tails off the centre of the base edge through",
      (LIBRARY_WRITE, '    if bus.get("tail_position") != "centred":\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-symmetry-rule", "2026-11-05 Library", "the Library's product rules let an off-centre sensor on a symmetric face through",
      (LIBRARY_WRITE, '    if symmetry.get("face") and not symmetry.get("field"):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-round6", "2026-11-05 Library", "the Library's writer takes a base point that main.js choosePoint rounds (round6): the page would send another request",
      (LIBRARY_WRITE, "        if [round6(value) for value in point] != point:\n", "        if False:\n"), killers=("test_library.",)),
)
MUTANTS += LIBRARY
# The Library's page (2026-11-05): the site build's gate, the generator's ./?part, app.py's route.
LIBRARY_PAGE = (
    m("S/library-gate-reply", "2026-11-05 Library", "the site build publishes a Library sensor whose committed reply the engine no longer gives",
      ("tools/build_static_site.py", '    if reply != document["reply"] or not proposals or proposals[0]["build_id"] != variant["build_id"]:\n',
       '    if not proposals or proposals[0]["build_id"] != variant["build_id"]:\n'), killers=("test_library.",)),
    m("S/library-gate-request", "2026-11-05 Library", "the site build publishes a Library sensor whose fit's request the page no longer sends",
      ("tools/build_static_site.py", '    if library_write.canonical(document["request"]) != sent:\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-own-file", "2026-11-05 Library", "the user's own file keeps a Library sensor's ?part and options",
      (CAD_MAIN, "  if (!isDefault) leaveLibrary();  // the user's own file: a Library sensor's ?part and options go\n", ""), killers=("test_library.",)),
    m("S/library-route", "2026-11-05 Library", "app.py no longer serves library.html (its forwarding page since 2026-11-16)",
      (APP, '"/library.html": "library.html"}', '}'), killers=("test_library.",)),
)
MUTANTS += LIBRARY_PAGE
# The Library's tapered tips (2026-11-05): a family of parts as one card on its shelf's part.
LIBRARY_TAPERS = (
    m("S/library-family-grid", "2026-11-05 Library", "the Library's writer takes a family's card whose grid misses or adds a choice of its axes "
      "(a family's own grid until its cards of 2026-11-16)",
      (LIBRARY_WRITE, '    if sorted(record["grid"]) != sorted(keys):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-family-start", "2026-11-05 Library", "a family's parts get entries of their own in entries.json's start (each gripper's default)",
      (LIBRARY_WRITE, "        if part_id in grippers:\n            document[\"start\"].append(default)\n",
       "        document[\"start\"].append(default)\n"), killers=("test_library.",)),
    m("S/library-tip-label", "2026-11-05 Library", "a tapered tip's file note names the part's title and pitch, not the tip",
      (LIBRARY_WRITE, '    return part.get("label") or f"{part[\'title\']}, {js_string(variant[\'pitch_mm\'])} mm"\n',
       '    return f"{part[\'title\']}, {js_string(variant[\'pitch_mm\'])} mm"\n'), killers=("test_library.",)),
)
MUTANTS += LIBRARY_TAPERS
# The Library's minors, fixed on the integration of 2026-11-05 (fpc-library merged into fpc-stack-on-part): the options
# leaveLibrary puts back, ./?part=<family>, the deny-list (the writer's, which the private importer takes: a
# mutant's file is public, since the public copy's CI runs --check), the UMI shelf's one-line heading.  Since the
# shelves' one wording (the user's decision of 2026-11-05) the writer has no branch for a shelf with families, so
# S/library-shelf-family (that branch off: the long range on the UMI shelf too) is retargeted to its regression: the
# two wordings again, the long range on every shelf without a family.
LIBRARY_MINORS = (
    m("S/library-options-written-only", "2026-11-05 integration", "the generator records only the Library options it wrote, so a restored form keeps them after the user's own file",
      (CAD_MAIN, "    if (!same(control.value)) control.value = value;\n    if (!same(controlDefault(control))) changed[control.id] = control.value;\n",
       "    if (!same(control.value)) { control.value = value; changed[control.id] = control.value; }\n"), killers=("test_library.",)),
    m("S/library-family-part", "2026-11-05 integration", "the generator's ./?part takes no family id (./?part=umi-tapers opens the UMI finger with a warning)",
      (CAD_MAIN, "index.parts[id].default\n      : Object.hasOwn(index.families || {}, id) ? index.families[id].default : \"\";",
       "index.parts[id].default : \"\";"), killers=("test_library.",)),
    m("S/library-deny-list", "2026-11-05 integration", "the Library's deny-list (the writer's, which the private importer takes) lacks an xArm split mesh the test's has",
      (LIBRARY_WRITE, '    "a61abac9746d0319a6e6ab82ba27a7d16afe6f303bc2bac863449b05c27c0661": "xArm (finger_l.stl)",\n', ""), killers=("test_library.",)),
    m("S/library-shelf-family", "2026-11-05 integration", "the shelf headings in two wordings again: 'from fine 1 mm to coarse 3 mm' on a gripper's shelf (the "
      "range on the UMI finger's until its shapes of 2026-11-16)",
      (LIBRARY_WRITE, '    return f"{count} pitches, {js_string(pitches[0])} to {js_string(pitches[-1])} mm."\n',
       '    return f"{count} pitches, from fine {js_string(pitches[0])} mm to coarse {js_string(pitches[-1])} mm."\n'), killers=("test_library.",)),
)
MUTANTS += LIBRARY_MINORS
# The Library's polish of 2026-11-05 (the user's decisions of that day): a sensor's picture 3:1 in one column, so Open
# is in a 390 x 844 phone's first screen ("可压扁", it may be squashed), and one wording for every shelf heading, its
# families after the range ("最好统一", best unified).
LIBRARY_POLISH = (
    m("S/library-detail-shot", "2026-11-05 polish", "a sensor's picture 16:10 below 900 px again (the Tapered tips' Open 88 px below a 390 x 844 phone's first screen)",
      ("web/library.css", "@media (max-width:899px) { .lib-shot-detail { aspect-ratio:3 / 1; } }\n", ""), killers=("test_library.",)),
    m("S/library-shelf-families-unsaid", "2026-11-05 polish", "a shelf whose part a family's cards follow leaves them out of its heading (its pitches said: "
      "the UMI shelf's 'Six finger shapes, straight to pointed.' unsaid since 2026-11-16, its tapered tips before)",
      (LIBRARY_WRITE, "    if cards:\n        count = 1 + len(cards)\n", "    if False:\n        count = 1 + len(cards)\n"), killers=("test_library.",)),
)
MUTANTS += LIBRARY_POLISH
# The 3D views' light (2026-11-05: the user's "the new light on every 3D view"; app.js lightBoard, lightView, styles.css
# .board-light, .board-shadow): the numbers app.js copies from web/cad/studio.js (the lights and the studio, onpart.js's
# until the merge of 2026-11-05) and web/cad/onpart.js (the coverlay, the edge bands; a classic script cannot import
# them), the sweep's tints from the coverlay's, nothing on the views' 3D elements that flattens them, the veils' paths the
# outline less its cutouts; each killed by test_surface_web alone on a scratch copy (tools/browser/mutants.py's
# part_view_light mutants see the light itself).
CSS = "web/styles.css"
VIEW_LIGHT = (
    m("M/web-view-light-key", "2026-11-05 views' light", "app.js: the 3D views' key light brighter than the sensor on the part's (the two figures lit apart)",
      (WEB, "    key: {at: [-0.5, 0.65, 0.55], intensity: 1.25},\n", "    key: {at: [-0.5, 0.65, 0.55], intensity: 1.5},\n")),
    m("M/web-view-light-softbox", "2026-11-05 views' light", "app.js: the key's softbox dimmer in the 3D views' studio than in the sensor on the part's",
      (WEB, "      {at: [-0.49, 0.78, 0.39], size: [6, 4], radiance: 1.2},   // key\n", "      {at: [-0.49, 0.78, 0.39], size: [6, 4], radiance: 1},     // key\n")),
    m("M/web-view-light-band", "2026-11-05 views' light", "app.js: the walls' shade not the sensor on the part's edge bands' (BAND.shade)",
      (WEB, "  const VIEW_BAND_SHADE = 0.82;\n", "  const VIEW_BAND_SHADE = 0.9;\n")),
    m("M/web-view-light-tint", "2026-11-05 views' light", "styles.css: the sweep in Photo a white veil, not tinted toward the art's amber",
      (CSS, 'body[data-look="photo"] .look-scope svg.board-light { --sheen:#ffbc90; }', 'body[data-look="photo"] .look-scope svg.board-light { --sheen:#ffffff; }')),
    m("M/web-view-light-flatten", "2026-11-05 views' light", "styles.css: an opacity on the stacked boards' faces (each flattened into one picture, its other side lost)",
      (CSS, ".assembly-face { position:relative; width:100%; height:100%; transform-style:preserve-3d; backface-visibility:visible; }",
       ".assembly-face { position:relative; width:100%; height:100%; transform-style:preserve-3d; backface-visibility:visible; opacity:.99; }")),
    m("M/web-view-light-outline-twice", "2026-11-05 views' light", "app.js: outlineRings deaf to its selector (the cutouts' rings the outline's again: an even-odd veil of one ring twice paints nothing)",
      (WEB, "    return [...(group?.querySelectorAll(`:scope > ${selector}`) || [])].map(polygon => {\n",
       '    return [...(group?.querySelectorAll(":scope > .outline") || [])].map(polygon => {\n')),
    m("M/web-view-light-unclipped", "2026-11-05 views' light", "app.js: the light's paths over their whole view box (the veils and the shadow painted outside the board)",
      (WEB, '      const d = rings.map(ring => `M${ring.map(([x, y]) => `${round6(x)} ${round6(y)}`).join("L")}Z`).join("");\n',
       '      const d = `M${box[0]} ${box[1]}h${box[2]}v${box[3]}h${-box[2]}Z`;\n')),
)
MUTANTS += VIEW_LIGHT
# The Library's pictures (the user's request of 2026-11-05: the cards show the finger with the sensor on it):
# tools/browser/library_shots.py shoots them into web/library/shots/, the writer's pictures() reads its manifest
# (entries.json's "image"), the site build's gate refuses a picture of another fit; tests/test_library.py's fixture of
# two tiny WebPs kills each.
LIBRARY_SHOTS = (
    m("S/library-picture-other-fit", "2026-11-05 pictures", "the Library pictures a sensor with a shot of another fit (the wrong sensor pictured)",
      (LIBRARY_WRITE, '        if (shot.get("fit_sha256"), shot.get("build_id")) != (variant["fit_sha256"], variant["build_id"]):\n',
       "        if False:\n"), killers=("test_library.",)),
    m("S/library-picture-sources-error", "2026-11-05 pictures", "a picture of older figure sources refused, not a warning (the public CI, which runs no browser, fails on every change of the figure)",
      (LIBRARY_WRITE, '        if shot.get("figure_sha256") != figure:\n            older.append(identifier)\n',
       '        if shot.get("figure_sha256") != figure:\n            problems.append((identifier, f"{identifier}: {RESHOOT}"))\n'), killers=("test_library.",)),
    m("S/library-picture-bytes", "2026-11-05 pictures", "a picture whose bytes are not the manifest's taken (only its WebP header read)",
      (LIBRARY_WRITE, "            if (record.get(\"path\"), record.get(\"bytes\"), record.get(\"sha256\")) != (relative, len(data), hashlib.sha256(data).hexdigest()):\n",
       "            if False:\n"), killers=("test_library.",)),
    m("S/library-picture-alpha", "2026-11-05 pictures", "a WebP of the extended layout read as having alpha whatever its flag (a picture on an opaque background taken)",
      (LIBRARY_WRITE, '        return 1 + int.from_bytes(body[4:7], "little"), 1 + int.from_bytes(body[7:10], "little"), bool(body[0] & 0x10)\n',
       '        return 1 + int.from_bytes(body[4:7], "little"), 1 + int.from_bytes(body[7:10], "little"), True\n'), killers=("test_library.",)),
    m("S/library-image-card", "2026-11-05 pictures", "entries.json's image names the 1280 x 800 Exploded picture as the grid's card (four times the card's pixels)",
      (LIBRARY_WRITE, '"card": files["card"][0], "width": SHOT_SIZE[0]', '"card": files["exploded"][0], "width": SHOT_SIZE[0]'), killers=("test_library.",)),
    m("S/library-gate-pictures", "2026-11-05 pictures", "the site build publishes the pictures of another fit (its gate's pictures unchecked)",
      ("tools/build_static_site.py", "    if unpictured:\n        raise BuildError(f\"the library's pictures are stale", "    if False:\n        raise BuildError(f\"the library's pictures are stale"),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_SHOTS
# The Library's pictures of 2026-11-05 (the user's request: the cards show the finger and the sensor on it, the
# generator's on-part figure): the contract's card file lazily and sized on the cards, the placeholder for a picture
# that does not load, and a sensor's page's Exploded | Assembled control (named for a screen reader, Exploded on each
# page opened, the phone's page tighter with it so Open stays in the first screen).  library_checks part_pictures and
# part_first_screen see each in the browser.
LIBRARY_JS = "web/library.js"
LIBRARY_PICTURES = (
    m("S/library-picture-eager", "2026-11-05 pictures", "the cards' pictures load at once, every card's as the page opens (not lazily)",
      (LIBRARY_JS, '      loading: kind === "card" ? "lazy" : null});', "      loading: null});"), killers=("test_library.",)),
    m("S/library-picture-unsized", "2026-11-05 pictures", "a picture without its width and height (its box sized only when it arrives)",
      (LIBRARY_JS, 'el("img", {src: BASE + src, width, height, alt:', 'el("img", {src: BASE + src, alt:'), killers=("test_library.",)),
    m("S/library-picture-card-full", "2026-11-05 pictures", "the cards load the 1280 x 800 Exploded picture, not its 640 x 400 card file",
      (LIBRARY_JS, ': kind === "showcase" ? image?.card?.src : image?.exploded?.card;', ': kind === "showcase" ? image?.card?.src : image?.exploded?.src;'), killers=("test_library.",)),
    m("S/library-picture-broken", "2026-11-05 pictures", "a picture whose file does not load stays a broken image (no placeholder)",
      (LIBRARY_JS, "      shown.replaceWith(field(variant));\n      missed?.(view);\n", "      missed?.(view);\n"), killers=("test_library.",)),
    m("S/library-view-unnamed", "2026-11-05 pictures", "the Exploded | Assembled control without its legend (a screen reader hears two radios of no group)",
      (LIBRARY_JS, 'el("fieldset", {className: "lib-view"}, el("legend", {}, "View"),', 'el("fieldset", {className: "lib-view"},'), killers=("test_library.",)),
    m("S/library-view-kept", "2026-11-05 pictures", "a sensor's page opened anew keeps the view of the page before (Assembled where Exploded opens; "
      "its card's view, Exploded on every card since the user's request of 2026-11-16)",
      (LIBRARY_JS, "    state.picture = VIEWS[0][0];\n    setNote(\"\");", "    setNote(\"\");"), killers=("test_library.",)),
    m("S/library-view-phone-room", "2026-11-05 pictures", "the phone's page not tighter with the view control (the Tapered tips' Open 25 px below a 390 x 844 first screen "
      "under the header; since the window of 2026-11-15 its page's gaps alone)",
      ("web/library.css", "@media (max-width:899px) { .lib-detail:has(.lib-view) .lib-detail-body { gap:16px; } .lib-detail:has(.lib-view) .lib-info { gap:12px; } }\n", ""),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_PICTURES
# The Library's grid of 2026-11-06 (the user's requests: the grippers once each, four to a row, each card naming its
# pitches; the UMI finger's shelf alone, after the grippers' section): the shelved parts, a family's shelf, the back
# link, the columns and where they turn, the restore on Back against a back link, the history's mark, the order; each
# killed alone on a scratch copy by test_library (PageTests' grid pins); library_checks part_layout, part_grid and
# part_routes see each in the browser.
LIBRARY_GRID = (
    m("S/library-grid-shelves", "2026-11-06 grid", "every gripper on a shelf of its own again (the grippers' section empty)",
      (LIBRARY_JS, 'const SHELVED = ["umi-finray"];',
       'const SHELVED = ["umi-finray", "franka-hand", "widowx-250", "trossen-widowx-ai", "arx-x5", "i2rt-yam", "unitree-dex1", "makermods-metal"];'),
      killers=("test_library.",)),
    m("S/library-grid-family-shelf", "2026-11-06 grid", "a part a family closes gets no shelf unless SHELVED names it (its family's card unreachable)",
      (LIBRARY_JS, "const isShelved = part => SHELVED.includes(part) || familiesOf(part).length > 0;", "const isShelved = part => SHELVED.includes(part);"),
      killers=("test_library.",)),
    m("S/library-grid-back-shelf", "2026-11-06 grid", "a gripper's page's back link at #shelf-<part> (the older address, not its card; since 2026-11-15 the place "
      "its window's X closes to)",
      (LIBRARY_JS, "    state.place = placeOf(home);\n", "    state.place = `shelf-${home}`;\n"),
      killers=("test_library.",)),
    m("S/library-grid-three", "2026-11-06 grid", "the grippers three to a row (3 + 3 + 1)",
      ("web/library.css", ".lib-cards { display:grid; grid-template-columns:repeat(4,minmax(0,1fr));", ".lib-cards { display:grid; grid-template-columns:repeat(3,minmax(0,1fr));"),
      killers=("test_library.",)),
    m("S/library-grid-767", "2026-11-06 grid", "the grippers two to a row below 768 px, not 735 px (wider than the UMI shelf's cards from 735 to 767 px)",
      ("web/library.css", "@media (max-width:734px) { .lib-cards {", "@media (max-width:767px) { .lib-cards {"), killers=("test_library.",)),
    m("S/library-grid-wrong-card", "2026-11-06 grid", "a back link restores the grid with the card that opened the page focused, whichever card it names",
      (LIBRARY_JS, "(traversed || !target || target.contains(state.opener))", "(traversed || !target || true)"), killers=("test_library.",)),
    m("S/library-grid-history", "2026-11-06 grid", "Back and Forward not told from a link (the history entries unmarked)",
      (LIBRARY_JS, "const traversed = mark?.library === true;", "const traversed = false;"), killers=("test_library.",)),
    m("S/library-grid-umi-first", "2026-11-06 grid", "the UMI finger's shelf before the grippers' section again",
      (LIBRARY_JS, "      ...(parts.length ? [grippers(parts)] : []),\n      ...shelvedParts().map(part => shelf(part, familiesOf(part))), ownShelf());\n",
       "      ...shelvedParts().map(part => shelf(part, familiesOf(part))),\n      ...(parts.length ? [grippers(parts)] : []), ownShelf());\n"),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_GRID
# The pictures served by app.py (the merge of 2026-11-05 of the shots tool and the Library's display): image/webp under
# nosniff, not the host's mimetypes' guess; test_library's RouteTests kills it.
LIBRARY_SERVED = (
    m("S/library-picture-type", "2026-11-05 pictures", "app.py: the Library's pictures sent as the host's mimetypes guesses (application/octet-stream under nosniff here)",
      (APP, '                ".webp": "image/webp", ".svg": "image/svg+xml"}\n', '                ".svg": "image/svg+xml"}\n'), killers=("test_library.",)),
)
MUTANTS += LIBRARY_SERVED
# The Library's set of pictures (2026-11-05, shot once on the integration with the approved look): every sensor
# pictured, which tools/library_write.py --check wants (test_library on a copy of the Library with one shot gone), and
# each drawing centred in its picture by the shots tool (frameView balances only the axis that binds).
LIBRARY_SHOT_SET = (
    m("S/library-picture-required", "2026-11-05 pictures", "library_write --check passes a sensor with no picture (the Library's card falls back to the field's drawing unnoticed)",
      (LIBRARY_WRITE, "    unshot = [identifier for identifier, image in images.items() if image is None and identifier not in broken]\n",
       "    unshot = []\n"), killers=("test_library.",)),
    m("S/library-shot-uncentred", "2026-11-05 pictures", "the shots tool leaves each drawing where frameView put it (the UMI finger 72 px left of the card's middle)",
      ("tools/browser/library_shots.py", "    return (right - left) // 2, (bottom - top) // 2\n", "    return 0, 0\n"), killers=("test_library.",)),
)
MUTANTS += LIBRARY_SHOT_SET
# The Library's 3D view (the user's requests of 2026-11-05: the grippers drawn whole, each sensor's page a 3D view to
# turn; docs/LIBRARY_VIEW.md): the writer's checks of each record's art and a gripper's stage (pictures()), of the
# grippers' scenes (scenes()), entries.json's view and the alt text of a whole gripper, and Gen by Surface's figure as it
# was (main.js passing no stage, onpart.js's homes hook) and library.js loading the view on a sensor's page only; each
# killed alone on a scratch copy by test_library (test_surface_web for main.js and onpart.js), the writer's on the tiny
# scenes and art it builds.
LIBRARY_VIEW = (
    m("S/library-view-art-build", "2026-11-05 3D view", "an art drawn from another build (or of another sensor) taken: the wrong boards on a sensor's page",
      (LIBRARY_WRITE, '    if (record.get("build_id"), document.get("id"), document.get("build_id")) != (variant["build_id"], identifier, variant["build_id"]):\n',
       "    if False:\n"), killers=("test_library.",)),
    m("S/library-view-art-bytes", "2026-11-05 3D view", "an art file whose bytes are not the record's taken (only its document compared)",
      (LIBRARY_WRITE, '    if (record.get("bytes"), record.get("sha256")) != (len(data), hashlib.sha256(data).hexdigest()):\n', "    if False:\n"),
      killers=("test_library.",)),
    m("S/library-view-unrecorded", "2026-11-05 3D view", "a record without its art accepted once the 3D view is required (a sensor page with no 3D view after the shoot)",
      (LIBRARY_WRITE, '        elif require_view:\n            broken.append(f"no 3D view: its record names no art: {fix}")\n',
       '        elif False:\n            broken.append(f"no 3D view: its record names no art: {fix}")\n'), killers=("test_library.",)),
    # The shoot of 2026-11-06 wrote every sensor's art and each gripper's stage and set VIEW_REQUIRED.
    m("S/library-view-transition", "2026-11-06 shoot", "the 3D view no longer required after the shoot (a record without its art, or a gripper's without its stage, pictured with no 3D view: a warning, not refused)",
      (LIBRARY_WRITE, "\nVIEW_REQUIRED = True\n", "\nVIEW_REQUIRED = False\n"), killers=("test_library.",)),
    m("S/library-view-scene-hash", "2026-11-05 3D view", "a gripper's stage of another scene taken (its scene_sha256 not compared: a picture of the old scene)",
      (LIBRARY_WRITE, '    if stage.get("scene_sha256") != scene_sha256(data, rules):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-view-rules-hash", "2026-11-05 3D view", "the rules left out of scene_sha256 (a picture shot under other homes, explode or see-through taken)",
      (LIBRARY_WRITE, "             f\"{hashlib.sha256(canonical_json(rules).encode('ascii')).hexdigest()}  rules\\n\")\n", '             "")\n'),
      killers=("test_library.",)),
    m("S/library-view-older-error", "2026-11-05 3D view", "a picture of older 3D view modules refused, not a warning (the public CI, which runs no browser, fails on every change of the view)",
      (LIBRARY_WRITE, '            if shot.get("view_sha256") != view and identifier not in older:\n                older.append(identifier)\n',
       '            if shot.get("view_sha256") != view and identifier not in older:\n                problems.append((identifier, f"{identifier}: {RESHOOT}"))\n'),
      killers=("test_library.",)),
    # (Re-anchored on 2026-11-17: the rules' checks with a scene's own override over them, scene_checks(), and a hand's
    # further fingers, extras.)
    m("S/library-view-rule", "2026-11-05 3D view", "a gripper's recorded stage numbers unchecked (a stack hidden by the other finger, or the stacks touching, taken)",
      (LIBRARY_WRITE, '    found = [f"its stage breaks a rule of {SCENES_INDEX}: {message}: {fix}"\n'
                      '             for message in stage_problems(stage.get("numbers"), scene_checks(rules, own), see_through, rules.get("explode_stacks"), extras)]\n',
       "    found = []\n"),
      killers=("test_library.",)),
    # The user's decision of 2026-11-06 (one stack exploded, the sensor finger's; the near finger see-through in both
    # views, its stack assembled): the new checks of the stage's numbers and the rules' two keys.
    m("S/library-view-stacks-floor", "2026-11-06 one explode", "the exploded stack's floor in mm to the other finger's stack unchecked (a small gripper's stacks 2 mm apart taken)",
      (LIBRARY_WRITE, '             ("clearance_mm.stacks", clearance.get("stacks"), ">=", "stacks_apart_min_mm", checks.get("stacks_apart_min_mm")),\n', ""),
      killers=("test_library.",)),
    m("S/library-view-screen-apart", "2026-11-06 one explode", "the two stacks' silhouettes apart on screen unchecked (I2RT's near stack and exploded top touching in the picture taken)",
      (LIBRARY_WRITE, '             ("stacks_apart_px", numbers["stacks_apart_px"], ">=", "stacks_apart_min_px", checks.get("stacks_apart_min_px"))]\n',
       "             ]\n"), killers=("test_library.",)),
    m("S/library-view-near-seen", "2026-11-06 one explode", "the near stack's share seen unchecked (the roles swapped, or the near stack hidden, taken)",
      (LIBRARY_WRITE, '        rules.append(("near_seen", numbers["near_seen"], ">=", "near_seen_min", checks.get("near_seen_min")))\n', "        pass\n"),
      killers=("test_library.",)),
    m("S/library-view-near-seen-null", "2026-11-06 one explode", "a near_seen taken with the mate's stack exploding too (a number where the record must say null)",
      (LIBRARY_WRITE, '            found.append(f"near_seen is {numbers[\'near_seen\']}, with the mate\'s stack exploding")\n', "            pass\n"),
      killers=("test_library.",)),
    m("S/library-view-explode-rules", "2026-11-06 one explode", "scenes.json's explode_stacks and see_through_modes unchecked (no sensor stack exploding, or an unknown mode, taken)",
      (LIBRARY_WRITE, '    if not (isinstance(stacks, list) and all(isinstance(name, str) for name in stacks) and len(set(stacks)) == len(stacks)\n'
                      '            and "sensor" in stacks and set(stacks) <= set(FINGERS)):\n', "    if False:\n"),
      (LIBRARY_WRITE, '    if not (isinstance(modes, list) and modes and all(isinstance(mode, str) for mode in modes) and len(set(modes)) == len(modes)\n'
                      '            and set(modes) <= set(CAMERA_MODES)):\n', "    if False:\n"),
      killers=("test_library.",)),
    m("S/library-view-umi-stage", "2026-11-05 3D view", "a stage recorded for the UMI finger or a tapered tip taken (their fingertip scene)",
      (LIBRARY_WRITE, "        if stage is not None and scene is None:\n", "        if False:\n"), killers=("test_library.",)),
    m("S/library-view-mirror-kind", "2026-11-05 3D view", "a scene's mate kind not its matrix's determinant (a mirror pair said to carry the same board)",
      (LIBRARY_WRITE, '        elif mate["kind"] != ("turned" if determinant(mate["matrix"]) > 0 else "mirror"):\n', "        elif False:\n"),
      killers=("test_library.",)),
    m("S/library-view-mesh-hash", "2026-11-05 3D view", "a scene's bodies not checked against their files (SHA-256, bytes, triangles)",
      (LIBRARY_WRITE, '        if (body["sha256"], body["bytes"], body["triangles"]) != (digest, len(data), stl_triangles(data)):\n', "        if False:\n"),
      killers=("test_library.",)),
    m("S/library-view-part-pin", "2026-11-05 3D view", "a scene drawn about another mesh of its part taken (part_mesh_sha256 unchecked)",
      (LIBRARY_WRITE, '    if document["part_mesh_sha256"] != parts["parts"][part_id]["mesh"]["sha256"]:\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-view-denied", "2026-11-05 3D view", "the deny-list not applied to the scenes' bodies (the MakerMods body, not cleared, could be committed)",
      (LIBRARY_WRITE, "        if digest in DENIED_SHA256 or DENIED_NAME.search(mesh):\n", "        if False:\n"), killers=("test_library.",)),
    m("S/library-view-alt", "2026-11-05 3D view", "a whole gripper's picture described as 'on the part' (its alt text not its scene's words)",
      (LIBRARY_WRITE, "            \"alt\": f\"{label_text} {picture or 'on the part'}\"}", "            \"alt\": f\"{label_text} on the part\"}"),
      killers=("test_library.",)),
    m("S/library-view-entry", "2026-11-05 3D view", "entries.json's view written for a sensor whose art is stale (its problems reported, its view kept)",
      (LIBRARY_WRITE, "            broken += art_problems(identifier, variant, art, library)\n",
       '            problems += [(identifier, f"{identifier}: {message}") for message in art_problems(identifier, variant, art, library)]\n'),
      killers=("test_library.",)),
    m("M/web-on-part-stage-main", "2026-11-05 3D view", "main.js: Gen by Surface's figure made with a stage (its homes and scene no longer drape.js's alone)",
      (CAD_MAIN, "{onViewChange: renderState, onContext: onPartContext, probe: ON_PART_PROBE});",
       "{onViewChange: renderState, onContext: onPartContext, probe: ON_PART_PROBE, stage: (internals, figure) => figure});"),
      killers=("test_surface_web.",)),
    m("S/library-view-lazy", "2026-11-05 3D view", "library.js: the 3D view's module (and three.js) loaded as the page loads, on the grid too, not on a sensor's page",
      (LIBRARY_JS, "const live = {host: null, view: null, load: null,", 'const live = {host: null, view: null, load: import("./cad/library_view.js"),'),
      killers=("test_library.",)),
    m("M/web-on-part-stage-home", "2026-11-05 3D view", "onpart.js: each mode's home drape.js's whatever a stage sets (the Library's grippers at the fingertip's angles)",
      ("web/cad/onpart.js", "  const homeVector = () => new THREE.Vector3(...(view.homes?.[view.mode] || homeDirection(view.mode)));\n",
       "  const homeVector = () => new THREE.Vector3(...homeDirection(view.mode));\n"), killers=("test_surface_web.",)),
)
MUTANTS += LIBRARY_VIEW
# The looks (the user's request of 2026-11-12: every gripper coloured after photos of the real product; docs/
# LIBRARY_VIEW.md "The looks"): the writer's checks of a scene's and the rules' looks, of a shape the project drew and of
# a fingertip's record of its part's look (test_library on its tiny scenes), and the split tool's rules, its pins and
# its --check (tools/library_split.py; test_library_split on a tiny library built there).  Each killed alone when added.
LIBRARY_SPLIT = "tools/library_split.py"
LIBRARY_LOOKS = (
    m("S/library-look-name", "2026-11-12 looks", "a body's look (or the part's) that is no look of its scene taken: the stage draws no gripper",
      (LIBRARY_WRITE, "        if not (isinstance(name, str) and name in looks):\n", "        if False:\n"), killers=("test_library.",)),
    m("S/library-look-range", "2026-11-12 looks", "a look's metalness, roughness or clear coat outside 0 to 1 taken",
      (LIBRARY_WRITE, "        if key in look and not (_number(look[key]) and 0 <= look[key] <= 1):\n", "        if False:\n"), killers=("test_library.",)),
    m("S/library-look-colour", "2026-11-12 looks", "a look's colour that is not an sRGB #rrggbb taken (three.js reads a name or an upper-case hex otherwise, or black)",
      (LIBRARY_WRITE, '    if not (isinstance(look["color"], str) and LOOK_COLOR.fullmatch(look["color"])):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-look-unused", "2026-11-12 looks", "a look that nothing names kept in a scene (hashed into its pictures' record, drawn nowhere)",
      (LIBRARY_WRITE, "    for name in sorted(set(looks) - {name for name in used.values() if isinstance(name, str)}):\n", "    for name in ():\n"),
      killers=("test_library.",)),
    m("S/library-look-part-coat", "2026-11-12 looks", "a clear coat taken on the part's own look (the figure's standard material cannot draw it: the picture would not be the scene's)",
      (LIBRARY_WRITE, "    if not coat and any(key in look for key in LOOK_COAT):\n", "    if False:\n"), killers=("test_library.",)),
    m("S/library-look-own-header", "2026-11-12 looks", "any body named drawn-<name>.stl taken as the project's own drawing, whatever its header (a vendor's mesh with no NOTICE row)",
      (LIBRARY_WRITE, "    return data is None or (data[:80].startswith(OWN_HEADER) and OWN_WORDS in data[:80])\n", "    return True\n"),
      killers=("test_library.",)),
    m("S/library-look-part-hash", "2026-11-12 looks", "a fingertip's pictures of another look than the rules give its part taken (part_look_sha256 not compared)",
      (LIBRARY_WRITE, '        if shot.get("part_look_sha256") != expected:\n', "        if False:\n"), killers=("test_library.",)),
    m("S/library-look-part-gripper", "2026-11-12 looks", "the rules' part_looks naming a gripper taken (its scene's looks and the rules' disagreeing in silence)",
      (LIBRARY_WRITE, '    for key in sorted(rules["part_looks"]) if isinstance(rules.get("part_looks"), dict) else ():\n        if key not in plain | families:\n',
       '    for key in sorted(rules["part_looks"]) if isinstance(rules.get("part_looks"), dict) else ():\n        if False:\n'), killers=("test_library.",)),
    m("S/library-split-weld", "2026-11-12 looks", "the split's weld at 0.1 mm (the ARX X5's motor can and its rail beam, 0.07 mm apart, one component)",
      (LIBRARY_SPLIT, "\nWELD_MM = 0.01\n", "\nWELD_MM = 0.1\n"), killers=("test_library_split.",)),
    m("S/library-split-box-any", "2026-11-12 looks", "a box rule taking the triangles that only touch the box (a neighbour's facets coloured as the rail)",
      (LIBRARY_SPLIT, "        return {index for index, record in enumerate(records) if all(_inside(point, low, high) for point in corners(record))}\n",
       "        return {index for index, record in enumerate(records) if any(_inside(point, low, high) for point in corners(record))}\n"),
      killers=("test_library_split.",)),
    m("S/library-split-component-one", "2026-11-12 looks", "a component rule that matches none or several taken (the wrong piece, or two, in one look)",
      (LIBRARY_SPLIT, "        if len(found) != 1:\n", "        if not found:\n"), killers=("test_library_split.",)),
    m("S/library-split-untaken", "2026-11-12 looks", "triangles that no component takes dropped in silence (a hole in the gripper)",
      (LIBRARY_SPLIT, "        if left:\n", "        if False:\n"), killers=("test_library_split.",)),
    m("S/library-split-pin", "2026-11-12 looks", "the body's facets not checked against the pin (components of another body, or a changed one, split again as if they were it)",
      (LIBRARY_SPLIT, '        if entry.get("facets_sha256") != digest:\n', "        if False:\n"), killers=("test_library_split.",)),
    m("S/library-split-sorted", "2026-11-12 looks", "a component's facets in the order found (the unsplit body and its components then give other bytes)",
      (LIBRARY_SPLIT, "                data = stl(split_header(header), sorted(records[index] for index in taken))\n",
       "                data = stl(split_header(header), [records[index] for index in sorted(taken)])\n"), killers=("test_library_split.",)),
    m("S/library-split-check-scene", "2026-11-12 looks", "--check not comparing the scene (a scene edited by hand, or left behind by a changed look file, passing)",
      (LIBRARY_SPLIT, '        if (library / "scenes" / f"{part}.json").read_text(encoding="utf-8") != built["scene"]:\n', "        if False:\n"),
      killers=("test_library_split.",)),
    m("S/library-split-check-file", "2026-11-12 looks", "--check not comparing the component files' bytes",
      (LIBRARY_SPLIT, "            if not (library / path).is_file() or (library / path).read_bytes() != data:\n                said.append(f\"{path} is not what {where} gives\")\n",
       "            if not (library / path).is_file():\n                said.append(f\"{path} is not what {where} gives\")\n"), killers=("test_library_split.",)),
    m("S/library-split-base-name", "2026-11-12 looks", "a part's own look under a base look's name taken (a base name no longer the table's numbers in every scene)",
      (LIBRARY_SPLIT, "        if name in base:\n", "        if False:\n"), killers=("test_library_split.",)),
    m("S/library-split-evidence", "2026-11-12 looks", "a part's own look without its evidence taken (a base look overridden with no photo)",
      (LIBRARY_SPLIT, '        if not (isinstance(entry, dict) and isinstance(entry.get("evidence"), str) and entry["evidence"].strip()):\n',
       "        if not isinstance(entry, dict):\n"), killers=("test_library_split.",)),
    # The reviews of 2026-11-12: the header's fallback, an unsplit body of other bytes, a look with no look file.
    m("S/library-split-header-stable", "2026-11-12 looks review", "the split's own header given '; split' again when read back from the components (a body of another header: "
      "--check failing on the files just written, a second run writing them all again)",
      (LIBRARY_SPLIT, '    if text == SPLIT_HEADER or match.group(1).endswith("; split"):\n', '    if match.group(1).endswith("; split"):\n'),
      killers=("test_library_split.",)),
    m("S/library-split-unsplit-other", "2026-11-12 looks review", "an unsplit body of other bytes than the pin passed over for the components of the split before "
      "(a body made anew split as the old one and removed as a stray)",
      (LIBRARY_SPLIT, '            if digest != entry["sha256"]:\n                raise SplitError(f"{where}: {source}{\'\' if folder is library else f\' of {folder}\'} is not the file its sha256 pins "\n',
       '            if digest != entry["sha256"]:\n                continue\n            if False:\n                raise SplitError(f"{where}: {source}{\'\' if folder is library else f\' of {folder}\'} is not the file its sha256 pins "\n'),
      killers=("test_library_split.",)),
    m("S/library-split-unowned", "2026-11-12 looks review", "--check passing a scene's looks, a drawn body or a split's rows of a part that has no look file "
      "(a vendor's mesh under a drawn body's name and header in the Library with no NOTICE row)",
      (LIBRARY_SPLIT, "            return 1 if differ or loose else 0\n", "            return 1 if differ else 0\n"), killers=("test_library_split.",)),
    m("S/library-look-hint", "2026-11-12 looks review", "a look's problem sending its reader to the private scene builder, which writes no look (tools/library_split.py does)",
      (LIBRARY_WRITE, '        problems += [(part_id, f"{message}: {RELOOK}") for message in scene_look_problems(part_id, document)]\n',
       '        problems += [(part_id, f"{message}: {REBUILD}") for message in scene_look_problems(part_id, document)]\n'), killers=("test_library.",)),
)
MUTANTS += LIBRARY_LOOKS
# Gen by Surface's figure and the Library's view of a part in its look (2026-11-12: the UMI finger and its tapered tips in
# the real finger's orange TPU, where the Library's pictures had been Gen by Surface's figure byte for byte): the pieces
# of tools/browser/library_shots.py --check-generator that need no browser (the pin's check, the pixel comparison, the
# other colour, the scenes it serves).  Each killed alone by test_library when added.
LIBRARY_SHOTS_TOOL = "tools/browser/library_shots.py"
LIBRARY_FIGURE = (
    m("S/library-figure-sheets-unheld", "2026-11-12 UMI look", "a pixel the part's colour does not reach taken whatever it is (a look that tints the sheets passes --check-generator)",
      (LIBRARY_SHOTS_TOOL, '        if pixel != figure[k - 3:k + 1]:\n            counts["wrong"] += 1\n', '        if False:\n            counts["wrong"] += 1\n'),
      killers=("test_library.",)),
    m("S/library-figure-alpha-unheld", "2026-11-12 UMI look", "the view's alpha not held to the figure's (a part drawn larger, or moved, passes)",
      (LIBRARY_SHOTS_TOOL, '        if look[k] != figure[k]:\n            counts["alpha"] += 1\n', '        if False:\n            counts["alpha"] += 1\n'),
      killers=("test_library.",)),
    m("S/library-figure-other-colour", "2026-11-12 UMI look", "the other colour the look's own (no pixel is the part's: every drawn pixel held to the grey figure)",
      (LIBRARY_SHOTS_TOOL, "(int(look['color'][k:k + 2], 16) + 128) % 256", "(int(look['color'][k:k + 2], 16) + 0) % 256"), killers=("test_library.",)),
    m("S/library-figure-look-undrawn", "2026-11-12 UMI look", "a view whose part the colour does not reach at all taken (the look not drawn: nothing was compared as the part's)",
      (LIBRARY_SHOTS_TOOL, '    if counts["part"] < PART_SHARE_MIN * counts["drawn"]:\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-figure-looks-served", "2026-11-12 UMI look", "the view 'without the look' served the rules' looks all the same (the orange view compared with the grey figure)",
      (LIBRARY_SHOTS_TOOL, '    for key in library_write.RULES_OPTIONAL:\n        served["rules"].pop(key, None)\n    if given is not None:\n', "    if given is not None:\n"),
      killers=("test_library.",)),
    m("S/library-figure-pin-build", "2026-11-12 UMI look", "a pin of another fit or build taken (Gen by Surface's figure of another sensor held as this one's)",
      (LIBRARY_SHOTS_TOOL, '        elif (record.get("fit_sha256"), record.get("build_id")) != (variant["fit_sha256"], variant["build_id"]):\n', "        elif False:\n"),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_FIGURE
# The look light by default and dark on the header's toggle (the user's request of 2026-11-06, web/theme.js; its review
# of the same day): the page dark unless light is stored, a dark rule outranking more than it did under the system's
# scheme, the toggle's state unsaid, a page following the system's scheme by a color-scheme meta, another tab's clear()
# ignored; each killed alone by test_web_theme (ThemeToggleTests) on a scratch copy; theme_checks part_toggle sees the
# first, the third and the last in the browser.
THEME_JS = "web/theme.js"
THEME_TOGGLE = (
    m("M/web-theme-default-dark", "2026-11-06 theme", "theme.js: the page dark unless light is stored (a first visit, or one with cleared storage, opens dark)",
      (THEME_JS, '      return window.localStorage.getItem(THEME_KEY) === "dark" ? "dark" : "light";',
       '      return window.localStorage.getItem(THEME_KEY) === "light" ? "light" : "dark";'), killers=("test_web_theme.",)),
    m("M/web-theme-hook-specificity", "2026-11-06 theme", "library.css: a dark rule on :root[data-theme] without :where() (it outranks the light rules it did not beat under the system's scheme)",
      ("web/library.css", ':where(:root[data-theme="dark"]) .lib a.lib-card:hover {', ':root[data-theme="dark"] .lib a.lib-card:hover {'),
      killers=("test_web_theme.",)),
    m("M/web-theme-no-pressed", "2026-11-06 theme", "theme.js: the toggle's aria-pressed never set (a screen reader hears Dark mode off in dark)",
      (THEME_JS, '    button.setAttribute("aria-pressed", String(theme === "dark"));\n', ""), killers=("test_web_theme.",)),
    m("M/web-theme-system-meta", "2026-11-06 theme", "gen.html (index.html until 2026-11-16): a color-scheme meta of light and dark (a light visitor's first frame and form controls dark on a dark system)",
      ("web/gen.html", '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n',
       '    <meta name="viewport" content="width=device-width, initial-scale=1" />\n    <meta name="color-scheme" content="light dark" />\n'),
      killers=("test_web_theme.",)),
    m("M/web-theme-clear-ignored", "2026-11-06 theme", "theme.js: another tab's clear() of the storage ignored (this tab stays dark with nothing stored)",
      (THEME_JS, "    if (event.key === THEME_KEY || event.key === null) show(stored());", "    if (event.key === THEME_KEY) show(stored());"),
      killers=("test_web_theme.",)),
)
MUTANTS += THEME_TOGGLE
# A browser without Element.checkVisibility (the review of 2026-11-06: iOS and iPadOS before 17.4, where every build had
# failed in both modes): app.js's call unguarded again, and fitScene's clearance of the controls failing the build; each
# killed alone by test_surface_web (FigureControlsTests) on a scratch copy; cad_checks part_older_browser sees both in
# the browser.
OLDER_BROWSER = (
    m("M/web-check-visibility-unguarded", "2026-11-06 review", "app.js: boardDrawing calls Element.checkVisibility unguarded (every build fails where the browser lacks it)",
      (WEB, '[...svg.querySelectorAll(".outline, .view-label")].filter(rendered).map(node => {',
       '[...svg.querySelectorAll(".outline, .view-label")].filter(node => node.checkVisibility()).map(node => {'), killers=("test_surface_web.",)),
    m("M/web-fit-scene-throws", "2026-11-06 review", "app.js: an error of fitScene's clearance of the controls fails the build (no plain fit to fall back on)",
      (WEB, '    } catch (error) {\n      svg.style.paddingTop = "";\n      fit = fitWindow(svg, own);\n    }\n',
       "    } catch (error) {\n      throw error;\n    }\n"), killers=("test_surface_web.",)),
)
MUTANTS += OLDER_BROWSER
# The Library opened at an address of its own (the reviews of 2026-11-06): the grid's title painted before the sensor's
# page (theme.js's mark gone), the footer hidden for good (route()'s opened() gone); each killed alone by test_library
# (PageTests) on a scratch copy; library_checks part_routes sees both in the browser.
LIBRARY_PLACE = (
    m("S/library-place-unmarked", "2026-11-06 review", "theme.js: the Library opened at an address of its own unmarked (a frame of the grid's title over the footer before the sensor's page)",
      (THEME_JS, """  if (location.hash.length > 1 && document.querySelector('meta[name="flexitac-page"][content="library"]')) root.dataset.libPlace = "";\n""", ""),
      killers=("test_library.",)),
    m("S/library-place-kept", "2026-11-06 review", "library.js: the first route no longer clears the mark (the footer, its trademark line and its licences, hidden on every page opened at its address)",
      (LIBRARY_JS, '    if (!state.index || document.documentElement.hasAttribute("data-forward")) return;\n    opened();\n',
       '    if (!state.index || document.documentElement.hasAttribute("data-forward")) return;\n'), killers=("test_library.",)),
)
MUTANTS += LIBRARY_PLACE
# A card or a sample's tile Tabbed to that its scroller shows in part (the review of 2026-11-06): left cut, its scroller's
# focusin gone; each killed alone by test_library (PageTests) or test_samples (SampleScriptTests) on a scratch copy;
# library_checks part_layout and sample_checks part_keys see them in the browser.  S/library-row-reveal (the Library's
# row not moved to a card Tabbed to) retired with the UMI shelf's row on 2026-11-16 (its review: a grid, nothing scrolls
# sideways).
TAB_REVEAL = (
    m("M/web-sample-reveal", "2026-11-06 review", "main.js: a sample's tile Tabbed to that the palette's scroller shows in part left cut (no focusin)",
      (CAD_MAIN, '  document.querySelector("#samplePalette .sample-grid")?.addEventListener("focusin", revealTile);\n', ""),
      killers=("test_samples.",)),
)
MUTANTS += TAB_REVEAL
# A sample and the user's own file loaded with no face selected and nothing built, only the default UMI finger's (and a
# Library sensor's ?part) built at once (the user's request of 2026-11-06, "测试用的sensor,不要托进去之后直接就生成好了,
# 包括新拖进去的cad,不要直接显示哪个面被选择"): a sample's largest flat face selected and its sensor generated as it loads,
# and the user's own file's largest flat face selected as it loads; each killed alone by test_samples (SampleScriptTests)
# on a scratch copy; sample_checks part_drag sees the first and cad_checks part_one_step the second in the browser.  Its
# review: the build of the part before shown below a model loaded (its Gerber ZIPs ready), killed alone by test_samples
# on a scratch copy, sample_checks' sample_ok seeing it in the browser.
NO_AUTO = (
    m("M/web-sample-built-at-once", "2026-11-06 samples", "main.js: a sample dropped or pressed has a face selected and its sensor generated at once again",
      (CAD_MAIN, "    sampleAddress(id);\n    libraryNote();\n    faceSample();\n  } catch (error) {",
       "    sampleAddress(id);\n    libraryNote();\n    faceSample();\n    const face = cad.inspect.candidates?.flat?.[0];\n"
       "    if (face) { await autoSelect(face.seed_facet, face.preset || \"flat\"); await oneStep(); }\n  } catch (error) {"),
      killers=("test_samples.",)),
    m("M/web-file-largest-face", "2026-11-06 samples", "main.js: the user's own file has its largest flat face selected as it loads again (quick mode)",
      (CAD_MAIN, ". Click the face the sensor goes on.`);\n  }\n",
       ". Click the face the sensor goes on.`);\n    const face = reply.candidates?.flat?.[0];\n"
       "    if (quickMode() && !cad.defaultFile && face && !cad.facetMismatch) await autoSelect(face.seed_facet, face.preset || \"flat\");\n  }\n"),
      killers=("test_samples.",)),
    m("M/web-results-of-another-part", "2026-11-06 samples", "main.js: the build of the part before shown below a model loaded, its Gerber ZIPs ready (a sample dropped after the default part's build)",
      (CAD_MAIN, "  const shown = !cad.newPart && (cad.generated || cad.lastResult?.design?.template_id === SURFACE_TEMPLATE_ID);",
       "  const shown = cad.generated || cad.lastResult?.design?.template_id === SURFACE_TEMPLATE_ID;"),
      killers=("test_samples.",)),
)
MUTANTS += NO_AUTO
# The verification of 2026-11-06's small findings: the stacked card's last row square at its rounded foot, a shelf's card
# Tabbed to without room round it in the window, the phone's row of samples of two heights, the runner's default timeout
# below one run of the suite again; each killed alone on a scratch copy by the test named; cad_checks part_stack_feet,
# library_checks part_layout and sample_checks part_phones see the first three in the browser.  S/library-shelf-card-margin
# (the row's own rule) retired with the UMI shelf's row on 2026-11-16: its cards are the grid's, whose room is its own.
VERIFY_MINORS = (
    m("M/web-stack-foot-square", "2026-11-06 verification", "styles.css: the stacked card's last row square at its rounded foot (the figures' gradient's corners standing out of it)",
      (CSS, '.stack-figure.is-registration > .stacked-canvas,body[data-mode="cad"] .stack-figure.is-on-part > .stacked-canvas '
       "{ border-radius:0 0 var(--stack-foot,7px) var(--stack-foot,7px); }\n", ""), killers=("test_surface_web.",)),
    m("M/web-sample-row-heights", "2026-11-06 verification", "styles.css: the phone's row of samples of two heights again (a two-line name's tile 32 px, the others 30 px)",
      (CSS, "  .sample-grid > li { display:flex; }\n  .sample-grid .sample { min-height:34px; padding-top:3px; padding-bottom:3px; }\n", ""),
      killers=("test_samples.",)),
    m("T/doc-suite-timeout", "2026-11-06 verification", "mutation_check.py: the default --timeout 900 s again, below one run of the suite (every mutant KILLED by its timeout)",
      ("tools/mutation_check.py", "\nSUITE_TIMEOUT = 5400.0\n", "\nSUITE_TIMEOUT = 900.0\n"), killers=("test_docs_consistency.",)),
)
MUTANTS += VERIFY_MINORS
# The Library's showcase (the project owner's decision of 2026-11-12: UFACTORY's 3D model of the xArm Gripper G1 shown in
# one place, web/vendor/ufactory-g1/, by an explicit category of the writer's): its guards (tools/library_write.py
# showcase(): the folder's files and pins, its budget, its notice, the vendor's own file, what may name the folder,
# the scene's bodies), its builder (tools/library_showcase.py: the pinned source, the pinned build, the cut, the mirror)
# and its decimator (tools/mesh_decimate.py: the gate, the border, the fifteen degrees, the probes); each killed alone
# by the module named, on the tree of that day.  The two reviews of that day added four: the file under another
# header, a copy of a mesh of the folder elsewhere under web/, the deny-list anywhere under web/, and a float's **.
MESH_DECIMATE = "tools/mesh_decimate.py"
SHOWCASE_TOOL = "tools/library_showcase.py"
LIBRARY_SHOWCASE = (
    m("S/showcase-source-published", "2026-11-12 showcase", "the vendor's own file, unsplit and undecimated, no longer refused under web/ (out of the deny-list since the decision)",
      (LIBRARY_WRITE, "        if digest == SHOWCASE_SOURCE[1] or (len(data) == SHOWCASE_SOURCE[2] and hashlib.sha256(data[80:]).hexdigest() == SHOWCASE_SOURCE_TRIANGLES):\n",
       "        if False:\n"), killers=("test_library.",)),
    m("S/showcase-source-reheadered", "2026-11-12 showcase review", "the vendor's own file refused by its SHA-256 alone (the same triangles under another 80-byte header pass)",
      (LIBRARY_WRITE, "        if digest == SHOWCASE_SOURCE[1] or (len(data) == SHOWCASE_SOURCE[2] and hashlib.sha256(data[80:]).hexdigest() == SHOWCASE_SOURCE_TRIANGLES):\n",
       "        if digest == SHOWCASE_SOURCE[1]:\n"), killers=("test_library.",)),
    m("S/showcase-copy", "2026-11-12 showcase review", "a byte copy of a mesh of the vendor's folder free to lie anywhere else under web/ (as another gripper's body, a sample's part)",
      (LIBRARY_WRITE, "        if digest in places and relative != places[digest]:\n", "        if False:\n"), killers=("test_library.",)),
    m("S/showcase-denied-anywhere", "2026-11-12 showcase review", "a model of the deny-list (the vendor's file's undecimated pieces among them) refused only as a scene's body, not anywhere under web/",
      (LIBRARY_WRITE, "        if digest in DENIED_SHA256:\n            found.append(f\"web/{relative} is a vendor model of the deny-list",
       "        if False:\n            found.append(f\"web/{relative} is a vendor model of the deny-list"), killers=("test_library.",)),
    m("S/showcase-pin", "2026-11-12 showcase", "a mesh of the vendor's folder not held to its pinned SHA-256 (another model could be put there)",
      (LIBRARY_WRITE, "            if hashlib.sha256(files[name]).hexdigest() != pinned or stl_triangles(files[name]) is None:\n",
       "            if stl_triangles(files[name]) is None:\n"), killers=("test_library.",)),
    m("S/showcase-other-file", "2026-11-12 showcase", "the vendor's folder taking files beyond its twelve meshes and its notice",
      (LIBRARY_WRITE, "    for name in sorted(set(held) - set(allowed)):\n", "    for name in ():\n"), killers=("test_library.",)),
    m("S/showcase-budget", "2026-11-12 showcase", "the vendor's folder without its byte budget",
      (LIBRARY_WRITE, "    if size > SHOWCASE_VENDOR_BUDGET_BYTES:\n", "    if False:\n"), killers=("test_library.",)),
    m("S/showcase-notice-words", "2026-11-12 showcase", "the notice's wording unchecked (whose the model is, the decision, that the repository's licence does not cover it)",
      (LIBRARY_WRITE, '    found = [f"{name} does not say {words!r}" for words in SHOWCASE_WORDS if words not in folded]\n', "    found = []\n"),
      killers=("test_library.",)),
    m("S/showcase-notice-cad", "2026-11-12 showcase", "the notice free to say CAD (the page's words are 3D model)",
      (LIBRARY_WRITE, '    if re.search(r"\\bCAD\\b", text):\n        found.append(f"{name} says CAD', '    if False:\n        found.append(f"{name} says CAD'),
      killers=("test_library.",)),
    m("S/showcase-notice-owner", "2026-11-12 showcase", "a row of the notice free to claim another owner or an open licence",
      (LIBRARY_WRITE, "        if row[2].strip() != SHOWCASE_OWNER:\n", "        if False:\n"), killers=("test_library.",)),
    m("S/showcase-reference", "2026-11-12 showcase", "a part, entry, fit, sample or other scene free to name the vendor's folder",
      (LIBRARY_WRITE, '        if path.is_file() and SHOWCASE_REFERENCE.search(path.read_text(encoding="utf-8", errors="replace")):\n', "        if False:\n"),
      killers=("test_library.",)),
    m("S/showcase-reference-samples", "2026-11-12 showcase", "the samples not among the files that may not name the vendor's folder",
      (LIBRARY_WRITE, '               *sorted(path for path in (web / "samples").rglob("*") if path.suffix in (".json", ".md")),\n', ""),
      killers=("test_library.",)),
    m("S/showcase-vendor-body", "2026-11-12 showcase", "the showcase's scene free to draw a file from outside its folder as a vendor's body",
      (LIBRARY_WRITE, "        if not mesh.startswith(prefix) or name not in SHOWCASE_VENDOR_FILES:\n", "        if False:\n"), killers=("test_library.",)),
    m("S/showcase-unchecked", "2026-11-12 showcase", "scenes() dropping the showcase's problems (library_write --check and the site build no longer stopped by them)",
      (LIBRARY_WRITE, '    problems += [(None, message if message.startswith((SHOWCASE_FILE, "showcase/")) or message.endswith(REMOVE_FILE) else f"{message}: {REBUILD_SHOWCASE}")\n'
                      "                 for message in shown]\n", ""),
      killers=("test_library.",)),
    m("S/showcase-source-any", "2026-11-12 showcase", "library_showcase.py: a rebuild taking another file under the pinned name",
      (SHOWCASE_TOOL, "    if hashlib.sha256(data).hexdigest() != digest:\n", "    if False:\n"), killers=("test_library_showcase.",)),
    m("S/showcase-repin", "2026-11-12 showcase", "library_showcase.py: a build of other bytes than the pinned ones written without --repin",
      (SHOWCASE_TOOL, "    if unpinned and not repin:\n", "    if False:\n"), killers=("test_library_showcase.",)),
    m("S/showcase-uncut", "2026-11-12 showcase", "library_showcase.py: the stock finger not cut where the holder sits (the coupler the whole finger bar)",
      (SHOWCASE_TOOL, "    below = cut_below(taken(triangles, kept), CUT_Y)\n", "    below = taken(triangles, kept)\n"), killers=("test_library_showcase.",)),
    m("S/showcase-glued", "2026-11-12 showcase", "library_showcase.py: the closed file's pieces joined through any shared edge (the pad and its rubber one piece, by neither's centre)",
      (SHOWCASE_TOOL, "    for piece in pieces(triangles, None, pairs=True):\n", "    for piece in pieces(triangles, None):\n"),
      killers=("test_library_showcase.",)),
    m("S/showcase-holder-unmirrored", "2026-11-12 showcase", "library_showcase.py: the left holder drawn as the right one, not its mirror image",
      (SHOWCASE_TOOL, '    out["holder_l"] = product(out["mate"], out["holder_r"])\n', '    out["holder_l"] = out["holder_r"]\n'),
      killers=("test_library_showcase.",)),
    m("S/decimate-ungated", "2026-11-12 showcase", "mesh_decimate.py: the gate off (the collapses' result kept whatever its measured deviation)",
      (MESH_DECIMATE, "    if max(forth, back) > tolerance:\n        # No collapse at all", "    if False:\n        # No collapse at all"),
      killers=("test_mesh_decimate.",)),
    m("S/decimate-border", "2026-11-12 showcase", "mesh_decimate.py: a vertex on an open edge free to go (a cut's border moved)",
      (MESH_DECIMATE, "        if owners != 2:\n            locked[i] = locked[j] = True\n", "        if owners > 2:\n            locked[i] = locked[j] = True\n"),
      killers=("test_mesh_decimate.",)),
    m("S/decimate-turn", "2026-11-12 showcase", "mesh_decimate.py: a face free to turn more than 15 degrees from its input normal",
      (MESH_DECIMATE, "            if length == 0.0 or nx * was[0] + ny * was[1] + nz * was[2] < TURN_COSINE:\n", "            if length == 0.0:\n"),
      killers=("test_mesh_decimate.",)),
    m("S/decimate-probes", "2026-11-12 showcase", "mesh_decimate.py: the deviation measured at corners, middles and centres only (no grid inside a large triangle)",
      (MESH_DECIMATE, "        if longest > spacing:\n", "        if False:\n"), killers=("test_mesh_decimate.",)),
    m("S/decimate-pow", "2026-11-12 showcase review", "mesh_decimate.py: a probe's edge length squared with ** again (the C library's pow(): not the same float on every host)",
      (MESH_DECIMATE, "            length = math.sqrt(dx * dx + dy * dy + dz * dz)\n", "            length = math.sqrt(dx ** 2 + dy ** 2 + dz ** 2)\n"),
      killers=("test_mesh_decimate.",)),
)
MUTANTS += LIBRARY_SHOWCASE
# The showcase as built and on the page (2026-11-12, the second stage): its scene about the gripper's left finger with a
# camera of its own, no finger see-through, the shapes the project draws at their pins, its page's document
# (web/library/showcase.json, library_write.showcase_page(): its words, its placed record, its pictures and what they were
# shot from) and its card and page on library.html; each killed alone by the module named, on a scratch copy.
LIBRARY_SPLIT = "tools/library_split.py"
SHOWCASE_PAGE = (
    m("S/showcase-page-unchecked", "2026-11-12 showcase page", "showcase() without the page's problems (showcase.json, its placed record and its pictures unchecked by every gate)",
      (LIBRARY_WRITE, "    found += showcase_page(parts, library)[0]\n", ""), killers=("test_library.",)),
    m("S/showcase-page-label", "2026-11-12 showcase page", "the showcase's label free not to say original, hand-designed, pre-agent (the user's requests of 2026-11-12 and 2026-11-15)",
      (LIBRARY_WRITE, '    if isinstance(document["label"], str) and not all(words in document["label"].lower() for words in SHOWCASE_LABEL_WORDS):\n', "    if False:\n"),
      killers=("test_library.",)),
    m("S/showcase-page-placed", "2026-11-12 showcase page", "showcase.json's placed record not held to the pad's own with the showcase's scene (another face, wrap or scene drawn)",
      (LIBRARY_WRITE, '    elif document["placed"] != placed:\n', "    elif False:\n"), killers=("test_library.",)),
    m("S/showcase-page-tutorial", "2026-11-12 showcase page", "the tutorial's link free to lead anywhere (not the address the pad's notice records)",
      (LIBRARY_WRITE, """    elif not tutorial["href"].startswith("https://") or f"`{tutorial['href']}`" not in recorded:\n""", "    elif False:\n"), killers=("test_library.",)),
    m("S/showcase-page-notices", "2026-11-12 showcase page", "the sources free to link other files than the gripper's and the pad's notices",
      (LIBRARY_WRITE, '            and [item["notice"] for item in sources] == list(SHOWCASE_NOTICES)):\n', "            ):\n"), killers=("test_library.",)),
    m("S/showcase-page-folder", "2026-11-12 showcase page", "showcase.json free to name the vendor's folder elsewhere than as its notice (a mesh, a picture)",
      (LIBRARY_WRITE, "    if len(SHOWCASE_REFERENCE.findall(text)) != text.count(SHOWCASE_NOTICES[0]):\n", "    if False:\n"), killers=("test_library.",)),
    m("S/showcase-page-picture-bytes", "2026-11-12 showcase page", "a picture of the showcase not held to the bytes showcase.json names (another picture under its name)",
      (LIBRARY_WRITE, '                if (record["bytes"], record["sha256"]) != (len(data), hashlib.sha256(data).hexdigest()):\n', "                if False:\n"),
      killers=("test_library.",)),
    m("S/showcase-page-picture-stray", "2026-11-12 showcase page", "showcase/ taking files that are no picture of showcase.json",
      (LIBRARY_WRITE, "        if file.is_file() and file.relative_to(library).as_posix() not in named:\n", "        if False:\n"), killers=("test_library.",)),
    m("S/showcase-page-stale", "2026-11-12 showcase page", "the showcase's pictures taken whatever scene, rules, art or placed record they were shot from (a changed scene keeps its old pictures)",
      (LIBRARY_WRITE, "            if shot[key] != now[key]:\n", "            if False:\n"), killers=("test_library.",)),
    m("S/showcase-page-rules-hash", "2026-11-12 showcase page", "the showcase's scene hash without the rules every scene is drawn by",
      (LIBRARY_WRITE, '            "scene_sha256": scene_sha256(scene.read_bytes(), rules) if scene.is_file() and isinstance(rules, dict) else None,\n',
       '            "scene_sha256": scene_sha256(scene.read_bytes(), {}) if scene.is_file() and isinstance(rules, dict) else None,\n'), killers=("test_library.",)),
    m("S/showcase-page-older-silent", "2026-11-12 showcase page", "pictures of older figure or view sources never said (no warning to shoot the showcase again)",
      (LIBRARY_WRITE, '        older = (shot["figure_sha256"], shot["view_sha256"]) != (now["figure_sha256"], now["view_sha256"])\n', "        older = False\n"),
      killers=("test_library.",)),
    m("S/showcase-body-unpinned", "2026-11-12 showcase page", "a body of the showcase's own folder not held to its pinned SHA-256 (a mesh under a drawn shape's name and header)",
      (LIBRARY_WRITE, "        elif (library / mesh).is_file() and hashlib.sha256((library / mesh).read_bytes()).hexdigest() != SHOWCASE_BODIES[mesh]:\n", "        elif False:\n"),
      killers=("test_library.",)),
    m("S/showcase-site-older-silent", "2026-11-12 showcase page", "build_static_site.py: the showcase's pictures of older sources published without a warning",
      ("tools/build_static_site.py", "    if showcase and library_write.showcase_page(parts, source)[1]:\n", "    if False:\n"), killers=("test_library.",)),
    m("S/split-showcase-drawn-any", "2026-11-12 showcase page", "library_split.py --check: any drawn body of the showcase's scene passed, pinned or not",
      (LIBRARY_SPLIT, '                       and body["mesh"] not in library_write.SHOWCASE_BODIES})\n',
       "                       and path.relative_to(library).as_posix() != library_write.SHOWCASE_SCENE})\n"), killers=("test_library_split.",)),
    m("S/split-showcase-drawn-file", "2026-11-12 showcase page", "library_split.py --check: any drawn file of the showcase's folder passed, pinned or not",
      (LIBRARY_SPLIT, "        if file.parent.name not in owned and file.relative_to(library).as_posix() not in library_write.SHOWCASE_BODIES:\n",
       "        if file.parent.name not in owned and file.parent.name != library_write.SHOWCASE_ID:\n"), killers=("test_library_split.",)),
    m("S/showcase-part-right", "2026-11-12 showcase page", "library_showcase.py: the part the gripper's right finger again (the pad's straps toward the logo's face)",
      (SHOWCASE_TOOL, '"finger": finger, "part": product(HALF_TURN_Y, finger),', '"finger": finger, "part": finger,'), killers=("test_library_showcase.",)),
    m("S/showcase-screws-half", "2026-11-12 showcase page", "library_showcase.py: the shell's screws drawn on its right half only",
      (SHOWCASE_TOOL, '            out += [("shell-screw", product(into, shift(sign * x, y, z)), None) for sign in (1.0, -1.0)]\n',
       '            out += [("shell-screw", product(into, shift(sign * x, y, z)), None) for sign in (1.0,)]\n'), killers=("test_library_showcase.",)),
    m("S/library-showcase-entry", "2026-11-12 showcase page", "library.js: a showcase.json whose id is a sensor's or a part's taken (its page in place of theirs)",
      (LIBRARY_JS, "      state.showcase = Object.hasOwn(index.variants, showcase?.id) || Object.hasOwn(index.parts, showcase?.id) ? null : showcaseOf(showcase);\n",
       "      state.showcase = showcaseOf(showcase);\n"), killers=("test_library.",)),
    m("S/library-showcase-after", "2026-11-12 showcase page", "library.js: the showcase's card after the grippers' section (not the grid's first)",
      (LIBRARY_JS, "      ...(state.showcase ? [showcaseCard()] : []),\n      ...(parts.length ? [grippers(parts)] : []),\n",
       "      ...(parts.length ? [grippers(parts)] : []),\n      ...(state.showcase ? [showcaseCard()] : []),\n"), killers=("test_library.",)),
    m("S/library-showcase-route", "2026-11-12 showcase page", "library.js: the showcase's address not routed to its page (the grid with a note)",
      (LIBRARY_JS, "    if (state.showcase?.id === id) { showShowcase(); return; }\n", ""), killers=("test_library.",)),
    m("S/library-showcase-fit", "2026-11-12 showcase page", "library.js: the showcase's 3D view asked for as a sensor's (a variant and a part it has not)",
      (LIBRARY_JS, "      if (variant.view.placed) return live.view.show({base: BASE, id, placed: variant.view.placed, mode: state.picture});\n", ""), killers=("test_library.",)),
    m("S/library-showcase-box", "2026-11-12 showcase page", "library.css: the showcase's page's box 16:10 (3:1 in one column) again, the upright gripper small in it",
      ("web/library.css", ".lib-detail-showcase .lib-shot-detail { aspect-ratio:4 / 5; }\n", ""), killers=("test_library.",)),
)
MUTANTS += SHOWCASE_PAGE
# The showcase's fixes after its two reviews (2026-11-12): the two guards no test held (a placed record about another
# mesh, the writer's warning of older pictures), the stage's numbers held to the rules and the showcase's own bounds, a
# problem of the showcase closed by its own fixes, the extender board placed along the pad's tails, the screws' own
# black; each killed alone by the module named, on a scratch copy.
SHOWCASE_FIX = (
    m("S/showcase-page-placed-mesh", "2026-11-12 showcase fixes", "showcase.json's placed record free to be about another mesh than the UMI finger's (parts.json)",
      (LIBRARY_WRITE, '    elif (placed.get("mesh") or {}).get("sha256") != parts["parts"][UMI_FINGER]["mesh"]["sha256"]:\n', "    elif False:\n"),
      killers=("test_library.",)),
    m("S/showcase-writer-older-silent", "2026-11-12 showcase fixes", "library_write.py: the showcase's pictures of older figure or view sources never warned of",
      (LIBRARY_WRITE, "    if (library / SHOWCASE_FILE).is_file() and showcase_page(parts, library)[1]:\n", "    if False:\n"), killers=("test_library.",)),
    m("S/showcase-numbers-unheld", "2026-11-12 showcase fixes", "the showcase's stage numbers recorded only (a scene or camera that hides the pad passes every gate)",
      (LIBRARY_WRITE, "        if isinstance(rules, dict):\n            found += [f\"{name}: {problem} (the scene or its camera hides the pad",
       "        if False:\n            found += [f\"{name}: {problem} (the scene or its camera hides the pad"), killers=("test_library.",)),
    m("S/showcase-numbers-bounds", "2026-11-12 showcase fixes", "the showcase's own bounds dropped (assembled_opaque, opaque_max and near_seen unheld)",
      (LIBRARY_WRITE, '    held = [(key, "at least", checks.get(rule)) for key, rule in SHOWCASE_RULED] + list(SHOWCASE_BOUNDS)\n',
       '    held = [(key, "at least", checks.get(rule)) for key, rule in SHOWCASE_RULED]\n'), killers=("test_library.",)),
    m("S/showcase-numbers-rules", "2026-11-12 showcase fixes", "the showcase's numbers not held to the rules' checks (visible_min, clearance_mm, stacks_apart_px, card_px)",
      (LIBRARY_WRITE, '    held = [(key, "at least", checks.get(rule)) for key, rule in SHOWCASE_RULED] + list(SHOWCASE_BOUNDS)\n',
       "    held = list(SHOWCASE_BOUNDS)\n"), killers=("test_library.",)),
    m("S/showcase-shots-unsound", "2026-11-12 showcase fixes", "library_shots.py --showcase writing the pictures of a shoot whose numbers are not sound",
      ("tools/browser/library_shots.py", "    if unsound:\n", "    if False:\n"), killers=("test_library.",)),
    m("S/showcase-writer-closing", "2026-11-12 showcase fixes", "library_write.py --check closing a problem of the showcase alone with the private scene builder's fix",
      (LIBRARY_WRITE, "        if len(unscened) > len(shown):\n", "        if unscened:\n"), killers=("test_library.",)),
    m("S/showcase-board-unplaced", "2026-11-12 showcase fixes", "library_showcase.py: the extender board, its sockets and the cable stub in the part's axes, off the pad's tails",
      (SHOWCASE_TOOL, '    places = {"board": board_place(), "cable": cable_place()}\n', '    places = {"board": IDENTITY, "cable": IDENTITY}\n'),
      killers=("test_library_showcase.",)),
    m("S/showcase-screws-anodized", "2026-11-12 showcase fixes", "library_showcase.py: the shell's screws in the anodized metal again (mid grey from the logo's side)",
      (SHOWCASE_TOOL, '    "shell-screw": ("a shell screw\'s head in its well", "screw-black",\n', '    "shell-screw": ("a shell screw\'s head in its well", "anodized-black",\n'),
      killers=("test_library.", "test_library_showcase.")),
)
MUTANTS += SHOWCASE_FIX
# The verification of 2026-11-13: the art's gzip header the same on every Python, a file no tool writes closed by its
# removal alone, a refused site build leaving its folder empty, a split body of one file worded so, the showcase's
# Exploded camera; each killed alone by the module named, on a scratch copy.
VERIFY_FIX = (
    m("V/art-os-byte", "2026-11-13 verification", "library_write.art_bytes(): the gzip header's OS byte left as Python before 3.11 writes it (255)",
      (LIBRARY_WRITE, '    return data[:9] + b"\\x03" + data[10:]\n', '    return data[:9] + b"\\xff" + data[10:]\n'), killers=("test_showcase.", "test_library.")),
    m("V/remove-closing", "2026-11-13 verification", "library_write --check: a file to remove closed by the showcase's line, which says to rebuild it",
      (LIBRARY_WRITE, "        if [problem for problem in shown if not problem.endswith(REMOVE_FILE)]:\n", "        if shown:\n"), killers=("test_library.",)),
    m("V/site-refused-kept", "2026-11-13 verification", "build_static_site.py: a refused build leaving what it copied (a refused file among it) in its folder",
      ("tools/build_static_site.py", "        empty(out)\n        raise\n", "        raise\n"), killers=("test_static_site.",)),
    m("V/split-one-file", "2026-11-13 verification", "library_split.py: a split body of one file worded 'one of the 1 files' again",
      (LIBRARY_SPLIT, "        note = (SPLIT_NOTE if len(components_) > 1 else SPLIT_NOTE_ONE).format(count=len(components_), stem=stem)\n",
       "        note = SPLIT_NOTE.format(count=len(components_), stem=stem)\n"), killers=("test_library_split.",)),
)
MUTANTS += VERIFY_FIX
# The UMI pad darker in the Library's Assembled view (the user's decision of 2026-11-14, "you can do it darken"): the
# rules' part_pad checked, recorded with the part's look and held to the Assembled sheets by --check-generator, and the
# stage laying it in Assembled alone; each killed alone by test_library on a scratch copy (the stage's in the browser
# too: tools/browser/mutants.py's lib kind with library_checks.py's part_pad).
LIBRARY_STAGE = "web/cad/library_stage.js"
LIBRARY_PAD = (
    m("S/library-pad-unchecked", "2026-11-14 UMI pad", "the rules' part_pad taken whatever it is (an opacity of 0 or above 1, a colour three.js reads otherwise)",
      (LIBRARY_WRITE, "        if not (isinstance(pad, dict) and sorted(pad) == list(PAD_KEYS) and isinstance(pad[\"color\"], str)",
       "        if False and (isinstance(pad, dict) and sorted(pad) == list(PAD_KEYS) and isinstance(pad[\"color\"], str)"), killers=("test_library.",)),
    m("S/library-pad-unrecorded", "2026-11-14 UMI pad", "part_look() without the pad (a fingertip's pictures of another tint, or of none, taken as current)",
      (LIBRARY_WRITE, '        if rules.get("part_pad") is not None:\n            given["pad"] = rules["part_pad"]\n', ""), killers=("test_library.",)),
    m("S/library-figure-pad-part", "2026-11-14 UMI pad", "--check-generator's fifth comparison not holding the tint off the part's pixels (a tint over the finger passes)",
      (LIBRARY_SHOTS_TOOL, '    if counts["part"]:\n        found.append(f"the pad changes', '    if False:\n        found.append(f"the pad changes'), killers=("test_library.",)),
    m("S/library-figure-pad-exploded", "2026-11-14 UMI pad", "--check-generator's fifth comparison taking a tint drawn in Exploded (the exploded top board darkened passes)",
      (LIBRARY_SHOTS_TOOL, '    if mode != "assembled" and counts["pad"]:\n', "    if False:\n"), killers=("test_library.",)),
    m("S/library-pad-exploded", "2026-11-14 UMI pad", "library_stage.js: the pad's tint shown in Exploded too",
      (LIBRARY_STAGE, '      if (state.pad) state.pad.visible = view.mode === "assembled";\n', "      if (state.pad) state.pad.visible = true;\n"),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_PAD
# The MakerMods Metal Arm's body drawn by eye (the user's decision of 2026-11-14: "makermods, yes, you can do it by eye"):
# the split tool's prism (a convex profile drawn along an axis) and the guards on the drawing's credit.  Each killed
# alone by its killers' module on a scratch copy.
MAKERMODS_BODY = (
    m("S/split-prism-in-line", "2026-11-14 MakerMods body", "library_split.py: a prism's corner in line with its neighbours (or twice) taken (a flat sliver, a lost turn)",
      (LIBRARY_SPLIT, "            if cross <= 0:\n", "            if cross < 0:\n"), killers=("test_library_split.",)),
    m("S/split-prism-star", "2026-11-14 MakerMods body", "library_split.py: a prism's profile that goes round twice (a star) taken: caps fanned over its own folds",
      (LIBRARY_SPLIT, "        if abs(math.fsum(turns) - 2 * math.pi) > 1e-6:\n", "        if False:\n"), killers=("test_library_split.",)),
    m("S/split-prism-corners", "2026-11-14 MakerMods body", "library_split.py: a prism's profile of any number of corners taken (a look file's shape of thousands of triangles)",
      (LIBRARY_SPLIT, "        if not (isinstance(profile, list) and 3 <= len(profile) <= PRISM_CORNERS\n",
       "        if not (isinstance(profile, list) and 3 <= len(profile)\n"), killers=("test_library_split.",)),
    m("S/split-prism-axes", "2026-11-14 MakerMods body", "library_split.py: a prism about y with its profile's (z, x) read as (x, z): drawn inside out, mirrored",
      (LIBRARY_SPLIT, 'PRISM_AXES = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}\n', 'PRISM_AXES = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}\n'),
      killers=("test_library_split.",)),
    m("S/makermods-body-uncredited", "2026-11-14 MakerMods body", "NOTICE.md: a shape the project drew of the MakerMods body (its housing) not credited as the project's own drawing by eye",
      ("web/library/NOTICE.md", "`bodies/makermods-metal/drawn-housing.stl`,\n", ""), killers=("test_library.",)),
    m("S/makermods-about-model", "2026-11-14 MakerMods body", "the MakerMods scene's about no longer saying its drawn body is not MakerMods' 3D model or hardware",
      ("web/library/scenes/makermods-metal.json", "not MakerMods' 3D model or hardware", "after MakerMods' 3D model"), killers=("test_library.", "test_library_split.")),
)
MUTANTS += MAKERMODS_BODY

# The showcase's card of 2026-11-15 (the user's request: "xarm can be smaller. make only the image that can click to
# the details ... a button called details", the label and line worded again, the page keeping the sensor's size): the
# picture's link out of the Tab order, Back focusing the card's Details, and the page's line of detail checked.
SHOWCASE_CARD = (
    m("S/showcase-card-pic-tabbed", "2026-11-15 showcase card", "library.js: the showcase's picture link in the Tab order and read out, a second stop repeating Details",
      (LIBRARY_JS, '"lib-showcase-pic", href: `#${id}`, tabindex: "-1", "aria-hidden": "true"}', '"lib-showcase-pic", href: `#${id}`}'), killers=("test_library.",)),
    m("S/showcase-card-back-card", "2026-11-15 showcase card", "library.js: Back to the grid takes the showcase's card, no link and no stop, for the link that opened its page",
      (LIBRARY_JS, '      if (opener) state.opener = opener.querySelector(".lib-showcase-details") || opener;\n', '      if (opener) state.opener = opener;\n'),
      killers=("test_library.",)),
    m("S/showcase-detail-unchecked", "2026-11-15 showcase card", "library_write.py: showcase.json's line of detail free to be empty, long or of several lines",
      (LIBRARY_WRITE, '("text", 140), ("detail", 140), ', '("text", 140), '), killers=("test_library.",)),
)
MUTANTS += SHOWCASE_CARD

# The details window of 2026-11-15 (the user's request: "after we click for all cards to details, we may not jump to a new
# page. lets bump our to a large window, and if you click the "x" of right top conrner, it will close and back show
# lib"): a modal dialog over the grid, closed by its X, Escape or a press and release on its backdrop, to the grid's
# place with no new history entry (back over the window's entries, or its own replaced) and no jump, the page behind
# not scrolling (a scroll bar's width made up on its right), a sheet on a phone and on a short screen; and the review
# of 2026-11-15's (Android's Back closing and opening it for ever, a double-click closing it, the bar's room left bright,
# the facts' column narrowed, a landscape phone's cramped card, the dark sheet's frame).  Each killed alone by
# test_library on a scratch copy; library_checks.py part_window sees each in the browser.  S/library-window-arrows-unset
# (the rows' arrows not set as the grid is laid out) retired with the UMI shelf's row on 2026-11-16 (its review: a grid).
LIBRARY_WINDOW = (
    m("S/library-window-modeless", "2026-11-15 window", "library.js: the window opened with show(), not showModal() (no backdrop, the page behind not inert, "
      "the focus free to leave it, Escape not its cancel)",
      (LIBRARY_JS, "      WINDOW.showModal();\n", "      WINDOW.show();\n"), killers=("test_library.",)),
    m("S/library-window-drag-closes", "2026-11-15 window", "library.js: a release over the backdrop closes the window whatever the press began on (a turn of "
      "the 3D view dragged out of it closes it)",
      (LIBRARY_JS, "      if (pressed && event.detail < 2 && outside(event)) closeWindow();\n", "      if (event.detail < 2 && outside(event)) closeWindow();\n"),
      killers=("test_library.",)),
    m("S/library-window-jump", "2026-11-15 window", "library.js: closing a window opened at its own address sets location.hash (a new entry, and the native "
      "jump scrolls the grid under it to the place)",
      (LIBRARY_JS, '    history.replaceState(null, "", `#${state.place}`);\n    route();\n', "    location.hash = state.place;\n"), killers=("test_library.",)),
    m("S/library-window-page-scrolls", "2026-11-15 window", "library.css: the page behind the window scrolls while it is open (the wheel over the backdrop, a "
      "swipe past the window's end)",
      ("web/library.css", ":root:has(.lib-window[open]) { overflow:hidden; padding-right:var(--lib-bar,0px); }\n", ":root:has(.lib-window[open]) { padding-right:var(--lib-bar,0px); }\n"),
      killers=("test_library.",)),
    m("S/library-window-bar-always", "2026-11-15 window", "library.js: a scroll bar's width made up under the open window whether or not the bar takes room "
      "(an overlay one's: the grid narrowed by a bar's width, its cards moving, as the window opens)",
      (LIBRARY_JS, 'ROOT.style.setProperty("--lib-bar", `${Math.max(0, window.innerWidth - ROOT.clientWidth)}px`);', 'ROOT.style.setProperty("--lib-bar", "17px");'),
      killers=("test_library.",)),
    m("S/library-window-no-sheet", "2026-11-15 window", "library.css: on a phone the window a card within the gutters, not a sheet filling the screen",
      ("web/library.css", "@media (max-width:734px), (max-height:500px) { .lib-window { width:100vw; height:100%; max-height:none; margin:0; padding-top:60px; border-radius:0; box-shadow:none; }\n",
       "@media (max-width:734px), (max-height:500px) {\n"), killers=("test_library.",)),
    # The review of 2026-11-15.
    m("S/library-window-close-pushes", "2026-11-15 window review", "library.js: closing a window opened from the grid pushes the grid's place as a new entry "
      "(with Android's Back a close request while it is open, each Back closes it and the next opens it again, for ever)",
      (LIBRARY_JS, '    if (state.depth > 0) {\n      state.closing = state.place;\n      history.go(-state.depth);\n      return;\n    }\n    history.replaceState(null, "", `#${state.place}`);\n',
       '    history.pushState(null, "", `#${state.place}`);\n'), killers=("test_library.",)),
    m("S/library-window-close-twice", "2026-11-15 window review", "library.js: a close on its way asked again (a cancel the browser does not let be "
      "cancelled, then its close event: two entries back, past the grid, out of the Library)",
      (LIBRARY_JS, '    if (state.view !== "detail" || state.closing) return;\n', '    if (state.view !== "detail") return;\n'), killers=("test_library.",)),
    m("S/library-window-depth-any-visit", "2026-11-15 window review", "library.js: an entry's depth believed after a reload (the grid's entry under it another "
      "document's: the close reloads the Library at its top, the card neither in sight nor focused)",
      (LIBRARY_JS, "state.depth = mark.visit === VISIT ? mark.depth || 0 : 0;", "state.depth = mark.depth || 0;"), killers=("test_library.",)),
    m("S/library-window-pitch-unmarks", "2026-11-15 window review", "library.js: a pitch's, shape's or tip width's replaced address drops the entry's mark (Back "
      "to it from a later window counts its depth anew, one too many: its close goes back past the grid)",
      (LIBRARY_JS, '      history.replaceState(history.state, "", `#${target}`);\n', '      history.replaceState(null, "", `#${target}`);\n'), killers=("test_library.",)),
    m("S/library-window-close-address", "2026-11-15 window review", "library.js: a close come back to the grid's entry leaves its address as it was (not the "
      "window's place, as the page's back link's was)",
      (LIBRARY_JS, '      history.replaceState(mark, "", `#${closing}`);\n      id = closing;\n', ""), killers=("test_library.",)),
    m("S/library-window-close-as-back", "2026-11-15 window review", "library.js: a close come back to the grid's entry shows the grid as Back does (a window "
      "reached by Back from a place typed over it focuses that place's card, not its own: the review of 2026-11-06's fault again)",
      (LIBRARY_JS, "    showGrid(place && known ? $(place) : null, traversed && !closing);\n", "    showGrid(place && known ? $(place) : null, traversed);\n"),
      killers=("test_library.",)),
    m("S/library-window-double-click", "2026-11-15 window review", "library.js: a double-click's second click closes the window (a card double-clicked where "
      "the backdrop then lies opens it and closes it at once)",
      (LIBRARY_JS, "      if (pressed && event.detail < 2 && outside(event)) closeWindow();\n", "      if (pressed && outside(event)) closeWindow();\n"),
      killers=("test_library.",)),
    m("S/library-window-bar-gutter", "2026-11-15 window review", "library.css: the scroll bar's room kept by scrollbar-gutter (left bright beside the backdrop, "
      "100vw and the page's gutter shrunk by it, the grid moving)",
      ("web/library.css", ":root:has(.lib-window[open]) { overflow:hidden; padding-right:var(--lib-bar,0px); }\n", ":root:has(.lib-window[open]) { overflow:hidden; scrollbar-gutter:stable; }\n"),
      killers=("test_library.",)),
    m("S/library-window-seven-five", "2026-11-15 window review", "library.css: a sensor's page in the window 7 to 5 from 1280 px again (its facts' column 440 px "
      "at 1440 px, its pills stacked)",
      ("web/library.css", ".lib-detail-body { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr);", ".lib-detail-body { display:grid; grid-template-columns:minmax(0,7fr) minmax(0,5fr);"),
      killers=("test_library.",)),
    m("S/library-window-landscape", "2026-11-15 window review", "library.css: the sheet by width alone (a phone held sideways a card 306 px tall in the gutters)",
      ("web/library.css", "@media (max-width:734px), (max-height:500px) { .lib-window {", "@media (max-width:734px) { .lib-window {"), killers=("test_library.",)),
    m("S/library-window-sheet-hairline", "2026-11-15 window review", "library.css: the dark scheme's sheet keeps the window's hairline (a grey frame round the "
      "phone's screen)",
      ("web/library.css", '@media (max-width:734px), (max-height:500px) { :where(:root[data-theme="dark"]) .lib-window { box-shadow:none; } }\n', ""),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_WINDOW

# The drag hint on the Library's 3D view (the user's request of 2026-11-15: "箭头能不能做成像schetchfab一样的动画", in place
# of the turn's mark of that day, whose two mutants went with it): Sketchfab's hint drawn for the page, swaying while shown,
# hidden at the visitor's first use of the view on its page.
LIBRARY_DRAG = (
    m("S/library-drag-blocks", "2026-11-15 drag hint", "library.css: the drag hint takes the pointer (a drag begun on it does not turn the view)",
      # (The drag hint's rule by its own size: the touch panel's hint, 2026-11-26, starts with the same line.)
      ("web/library.css", "  margin:0 auto; pointer-events:none; opacity:0; transition:opacity .2s ease; --lib-hint:clamp(28px,",
       "  margin:0 auto; opacity:0; transition:opacity .2s ease; --lib-hint:clamp(28px,"), killers=("test_library.",)),
    m("S/library-drag-over-picture", "2026-11-15 drag hint", "library.css: the drag hint shown before the view is drawn (over the picture, or a placeholder)",
      ("web/library.css", "  margin:0 auto; pointer-events:none; opacity:0; transition:opacity .2s ease; --lib-hint:clamp(28px,",
       "  margin:0 auto; pointer-events:none; opacity:1; transition:opacity .2s ease; --lib-hint:clamp(28px,"), killers=("test_library.",)),
    m("S/library-drag-stays", "2026-11-15 drag hint", "library.js: a mouse's press on the view no longer hides the drag hint (only a turning key does)",
      (LIBRARY_JS, '      live.host.addEventListener("pointerdown", event => {\n        if (event.pointerType !== "touch" && event.button === 0) used();\n      });\n', ""),
      killers=("test_library.",)),
    m("S/library-drag-every-pitch", "2026-11-15 drag hint", "library.js: the drag hint shown again for each pitch, shape or tip of the page the visitor has "
      "turned already (every page drawn a page anew)",
      (LIBRARY_JS, "    if (page !== live.page) {\n      live.page = page;\n      live.used = false;\n    }\n", "    live.page = page;\n    live.used = false;\n"),
      killers=("test_library.",)),
    m("S/library-drag-window-again", "2026-11-15 drag hint", "library.js: the window opened again on the same gripper without its drag hint (rest() keeps "
      "the page)",
      (LIBRARY_JS, "    live.stage = null;\n    live.page = null;\n", "    live.stage = null;\n"), killers=("test_library.",)),
    m("S/library-drag-sways-unseen", "2026-11-15 drag hint", "library.js: the drag hint's sway never stopped once it has faded out (an animation running unseen)",
      (LIBRARY_JS, '      if (event.propertyName === "opacity" && live.used) hint.classList.add("is-gone");\n', ""), killers=("test_library.",)),
    m("S/library-drag-reduced-sways", "2026-11-15 drag hint", "library.css: the drag hint sways under prefers-reduced-motion",
      ("web/library.css", ".lib-live.is-used .lib-drag { transition:none; } .lib-stage.is-live .lib-drag { animation:none; } }",
       ".lib-live.is-used .lib-drag { transition:none; } }"), killers=("test_library.",)),
    # Its review of 2026-11-15: the hint sized by the window, a touch's press, a right click, the ink's arrows.
    m("S/library-drag-by-window", "2026-11-15 drag hint review", "library.css: the drag hint sized by the window's width again (below 900 px small and "
      "without its label on a tablet's wide 3:1 view and the showcase's tall one, full over a 900 px window's short view)",
      ("web/library.css", "@container lib-live (max-height:269px) { .lib-drag-label { display:none; } }",
       "@media (max-width:899px) { .lib-drag { --lib-hint:28px; } .lib-drag-label { display:none; } }"), killers=("test_library.",)),
    m("S/library-drag-touch-scroll", "2026-11-15 drag hint review", "library.js: a touch's press hides the drag hint (a vertical swipe that scrolls a "
      "phone's window over the view hides it for the page, the view never turned)",
      (LIBRARY_JS, '        if (event.pointerType !== "touch" && event.button === 0) used();\n', "        if (event.button === 0) used();\n"),
      killers=("test_library.",)),
    m("S/library-drag-any-button", "2026-11-15 drag hint review", "library.js: a right or middle click on the view hides the drag hint (it turns nothing)",
      (LIBRARY_JS, '        if (event.pointerType !== "touch" && event.button === 0) used();\n', '        if (event.pointerType !== "touch") used();\n'),
      killers=("test_library.",)),
    m("S/library-drag-touch-turn-unseen", "2026-11-15 drag hint review", "library.js: a touch's turn of the view leaves the drag hint swaying over it "
      "(a touch's use is its turn)",
      (LIBRARY_JS, "      if (!live.used && live.view?.info().moved) used();\n", ""), killers=("test_library.",)),
    m("S/library-drag-double-tap", "2026-11-15 drag hint review", "library.js: a touch screen's double tap (home again) leaves the drag hint",
      (LIBRARY_JS, '      live.host.addEventListener("dblclick", used);\n', ""), killers=("test_library.",)),
    m("S/library-drag-ink-arrows", "2026-11-15 drag hint review", "library.css: the drag hint's arrows the ink's at 72 % again (grey on the black bases "
      "the hint mostly lies on)",
      ("web/library.css", ".lib-drag-hand,.lib-drag-arrow { fill:", ".lib-drag-arrow { fill:rgba(29,29,31,.72); stroke:rgba(29,29,31,.72); stroke-width:1.5; "
       "stroke-linejoin:round; }\n.lib-drag-hand { fill:"), killers=("test_library.",)),
)
MUTANTS += LIBRARY_DRAG

# The Library in the same tab from the generator (the user's request of 2026-11-15: "从gen by surface跳到lib,会重开一个页面，
# 这个改掉，改成直接跳过去 不重开页面"): the header's link and step 1's file note's link without a target.
LIBRARY_SAME_TAB = (
    m("M/web-library-link-new-tab", "2026-11-15 same tab", "gen.html (index.html until 2026-11-16): the header's Library link in a new tab again (target _blank, rel noopener)",
      ("web/gen.html", '<a class="masthead-library" href="./" title=', '<a class="masthead-library" href="./" target="_blank" rel="noopener" title='),
      killers=("test_library.",)),
    m("M/web-library-note-new-tab", "2026-11-15 same tab", "main.js: step 1's file note's link to the Library in a new tab again",
      (CAD_MAIN, 'el("a", {href: `./#${cad.entry.id}`}, "Library")', 'el("a", {href: `./#${cad.entry.id}`, target: "_blank", rel: "noopener"}, "Library")'),
      killers=("test_library.",)),
)
MUTANTS += LIBRARY_SAME_TAB

# The FlexiTac team's footer (the user's request of 2026-11-15: "在我们这个flexitac gen的三个页面底部 ... 都加上flexitac team的
# 标注，类似于awesome flexitac最下面 ... 但色系和颜色要更consistent to 当前页面"): one footer on both pages, the page's palette.
TEAM_FOOTER = (
    m("M/web-footer-pages-differ", "2026-11-15 team footer", "the Library (index.html, library.html until 2026-11-16): the footer's main block not the generator's (YouTube left out of the Library's)",
      ("web/index.html", '            <li><a href="https://www.youtube.com/watch?v=HYmMbsrwWFA" target="_blank" rel="noopener noreferrer">YouTube</a></li>\n', ""),
      killers=("test_library.",)),
    m("M/web-footer-same-tab", "2026-11-15 team footer", "gen.html and index.html (index.html and library.html until 2026-11-16): the footer's GitHub link in this tab (no target, no rel), on both pages",
      ("web/gen.html", '<li><a href="https://github.com/FlexiTac/FlexiTac" target="_blank" rel="noopener noreferrer">GitHub</a></li>', '<li><a href="https://github.com/FlexiTac/FlexiTac">GitHub</a></li>'), ("web/index.html", '<li><a href="https://github.com/FlexiTac/FlexiTac" target="_blank" rel="noopener noreferrer">GitHub</a></li>', '<li><a href="https://github.com/FlexiTac/FlexiTac">GitHub</a></li>'), killers=("test_library.",)),
    m("M/web-footer-off-palette", "2026-11-15 team footer", "theme.css: the footer's links in the third grey (#86868b, 3.5:1 on the header's bar: under WCAG AA)",
      ("web/theme.css", ".site-footer a { color:var(--text-2); text-decoration:none; }", ".site-footer a { color:#86868b; text-decoration:none; }"),
      killers=("test_web_theme.",)),
    m("S/library-footer-shown-early", "2026-11-15 team footer", "library.css: the team's footer shown while a window's own address loads (only the fine print "
      "hidden with the grid's title, the footer's band painted at the page's top for a moment)",
      ("web/library.css", ":root[data-lib-place] #libHero,:root[data-lib-place] .site-footer { display:none; }",
       ":root[data-lib-place] #libHero,:root[data-lib-place] .lib-footer { display:none; }"), killers=("test_library.",)),
    m("M/web-guide-past-work-end", "2026-11-15 team footer", "main.js: the guide's scrolls past <main>'s end into the footer's room again (a step's "
      "start at the window's top: the sticky guide pushed up, its steps out of sight)",
      (CAD_MAIN, "  const by = Math.min(target.getBoundingClientRect().top - margin, workEnd() - window.innerHeight);\n",
       "  const by = target.getBoundingClientRect().top - margin;\n"), killers=("test_surface_web.",)),
    m("M/web-guide-end-is-page-end", "2026-11-15 team footer", "main.js: the guide's last step lit only at the page's end (under the footer), not at the work's",
      (CAD_MAIN, "  const atEnd = workEnd() <= window.innerHeight + 2;\n",
       "  const atEnd = window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2;\n"), killers=("test_surface_web.",)),
    m("M/web-footer-title-unbalanced", "2026-11-15 team footer review", "theme.css: the footer's headings not balanced (\"Team\" alone on the team's second "
      "line in its narrow column from 735 px and on a 320 px phone)",
      ("web/theme.css", " color:var(--text); text-wrap:balance; }\n", " color:var(--text); }\n"), killers=("test_web_theme.",)),
)
MUTANTS += TEAM_FOOTER

# The Library the first page (the user's decisions of 2026-11-15 and 2026-11-16: "我觉得之后可以让lib作为第一次点击进入时候使用的
# 界面", "是的 be first page"): index.html the Library, gen.html the generator, library.html a forwarding page, and
# web/forward.js sending the addresses of before on; each killed alone by test_library on a scratch copy.
FORWARD_JS = "web/forward.js"
FIRST_PAGE = (
    m("M/first-page-rect-stays", "2026-11-16 first page", "forward.js: ./#rect (Rectangular's address of before) no longer a generator's (the Library's note: no sensor named rect)",
      (FORWARD_JS, '  const GEN_HASHES = ["#rect", "#cad",', '  const GEN_HASHES = ["#cad",'), killers=("test_library.",)),
    m("M/first-page-part-stays", "2026-11-16 first page", "forward.js: ./?part=<id> (a Library sensor in Gen by Surface, of before) no longer a generator's (the Library opens)",
      (FORWARD_JS, '  const GEN_KEYS = ["part", "sample", "debug", "face", "edge", "set", "lang"];', '  const GEN_KEYS = ["sample", "debug", "face", "edge", "set", "lang"];'), killers=("test_library.",)),
    m("M/first-page-assign", "2026-11-16 first page", "forward.js: location.assign in place of replace (the old address an entry of its own: Back forwards again)",
      (FORWARD_JS, "    location.replace(target + location.search + location.hash);", "    location.assign(target + location.search + location.hash);"), killers=("test_library.",)),
    m("M/first-page-query-dropped", "2026-11-16 first page", "forward.js: the query dropped (./?part=<id>#rect to gen.html#rect: the default part, not the sensor)",
      (FORWARD_JS, "    location.replace(target + location.search + location.hash);", "    location.replace(target + location.hash);"), killers=("test_library.",)),
    m("M/first-page-shown", "2026-11-16 first page", "forward.js: the page not hidden while it forwards (a browser that paints the rest of it shows the Library for a moment)",
      (FORWARD_JS, '    root.style.visibility = "hidden";\n', ""), killers=("test_library.",)),
    m("M/first-page-library-forwards", "2026-11-16 first page", "forward.js: the Library sends its own addresses to ./ too (a page that reloads itself for ever)",
      (FORWARD_JS, '    const target = generator ? "gen.html" : page === "forward" ? "./" : null;', '    const target = generator ? "gen.html" : "./";'), killers=("test_library.",)),
    m("M/first-page-any-page", "2026-11-16 first page", "forward.js: any page forwards (on the generator's own page gen.html#rect sends itself on for ever)",
      (FORWARD_JS, '  if (page !== "library" && page !== "forward") return;\n', ""), killers=("test_library.",)),
    m("M/first-page-library-runs", "2026-11-16 first page", "library.js: run on a page forward.js is sending on (its route's replaceState over the old address, where a browser parses on)",
      ("web/library.js", '  if (document.documentElement.hasAttribute("data-forward")) return;\n', ""), killers=("test_library.",)),
    m("M/first-page-script-late", "2026-11-16 first page", "index.html: forward.js after theme.js (theme.js marks the Library's place on a page about to leave)",
      ("web/index.html", '    <script src="static/forward.js"></script>\n', ""),
      ("web/index.html", '    <script src="static/theme.js"></script>\n', '    <script src="static/theme.js"></script>\n    <script src="static/forward.js"></script>\n'),
      killers=("test_library.",)),
    m("M/first-page-old-modes", "2026-11-16 first page", "index.html: the Library's Rectangular at ./#rect again (a forward through the Library to gen.html#rect)",
      ("web/index.html", '<a href="gen.html#rect" title="A rectangular sensor', '<a href="./#rect" title="A rectangular sensor'), killers=("test_library.",)),
    m("M/first-page-old-open", "2026-11-16 first page", "library.js: Open in Gen by Surface at ./?part=<id> again (a forward through the Library)",
      ("web/library.js", 'el("a", {className: "lib-open", href: `gen.html?part=${encodeURIComponent(id)}`}, "Open in Gen by Surface")',
       'el("a", {className: "lib-open", href: `./?part=${encodeURIComponent(id)}`}, "Open in Gen by Surface")'), killers=("test_library.",)),
    m("M/first-page-no-gen-route", "2026-11-16 first page", "app.py: no /gen.html (the generator not served)",
      (APP, '"/gen.html": "gen.html", ', ""), killers=("test_library.",)),
    m("M/first-page-root-generator", "2026-11-16 first page", "app.py: / the generator as before (the Library not the first page under app.py)",
      (APP, 'PAGES = {"/": "index.html", "/index.html": "index.html",', 'PAGES = {"/": "gen.html", "/index.html": "index.html",'), killers=("test_library.",)),
    m("M/first-page-site-counts", "2026-11-16 first page", "build_static_site.py: the counts asked of the forwarding page too (a build with the counts refused: no GitHub card)",
      ("tools/build_static_site.py", "    if counts and name != FORWARD:\n", "    if counts:\n"), killers=("test_library.",)),
    m("M/first-page-site-no-gen", "2026-11-16 first page", "build_static_site.py: gen.html not written (the site's generator gone)",
      ("tools/build_static_site.py", 'PAGES = ("index.html", "gen.html", "library.html")', 'PAGES = ("index.html", "library.html")'), killers=("test_library.",)),
    m("S/first-page-gate-page", "2026-11-16 first page", "build_static_site.py: the Library's gate reads the request defaults from index.html (the Library: no Resolution step)",
      ("tools/build_static_site.py", 'jobs: int = 1, index: Path = WEB / "gen.html") -> dict:', 'jobs: int = 1, index: Path = WEB / "index.html") -> dict:'),
      killers=("test_library.",)),
)
MUTANTS += FIRST_PAGE

# The showcase's Design your own (the user's decisions of 2026-11-15 and 2026-11-16: "在flexitac on xarm的details 后面，多一个
# 按钮，generate sensor by yourself with cad file", its name chosen: "Design your own"); each killed alone by test_library
# on a scratch copy.
DESIGN_OWN = (
    m("M/design-own-missing", "2026-11-16 design your own", "library.js: no Design your own on the showcase's card",
      ("web/library.js", ',\n            el("a", {className: "lib-pill lib-design", href: "gen.html", "aria-label": "Design your own sensor in Gen by Surface"}, "Design your own")', ""),
      killers=("test_library.",)),
    m("M/design-own-new-tab", "2026-11-16 design your own", "library.js: Design your own in a new tab (the Library left open behind it)",
      ("web/library.js", 'el("a", {className: "lib-pill lib-design", href: "gen.html", "aria-label"', 'el("a", {className: "lib-pill lib-design", href: "gen.html", target: "_blank", rel: "noopener", "aria-label"'),
      killers=("test_library.",)),
    m("M/design-own-unnamed", "2026-11-16 design your own", "library.js: Design your own without its name for a screen reader (where it goes unsaid)",
      ("web/library.js", ', "aria-label": "Design your own sensor in Gen by Surface"}, "Design your own")', '}, "Design your own")'),
      killers=("test_library.",)),
    m("M/design-own-before-details", "2026-11-16 design your own", "library.js: Design your own before Details (the card's Tab order Design your own, then Details)",
      ("web/library.js", '            el("a", {className: "lib-pill lib-showcase-details", href: `#${id}`, "data-showcase": id, "aria-label": `Details: ${data.title}`}, "Details"),\n'
       '            el("a", {className: "lib-pill lib-design", href: "gen.html", "aria-label": "Design your own sensor in Gen by Surface"}, "Design your own")))));',
       '            el("a", {className: "lib-pill lib-design", href: "gen.html", "aria-label": "Design your own sensor in Gen by Surface"}, "Design your own"),\n'
       '            el("a", {className: "lib-pill lib-showcase-details", href: `#${id}`, "data-showcase": id, "aria-label": `Details: ${data.title}`}, "Details")))));'),
      killers=("test_library.",)),
    m("M/design-own-grey", "2026-11-16 design your own", "library.css: Design your own a grey pill as Details (not the action blue)",
      ("web/library.css", ".lib .lib-showcase .lib-design { background:var(--accent); color:#fff; }\n", ""), killers=("test_library.",)),
    m("M/design-own-open-size", "2026-11-16 design your own", "library.css: Design your own Open in Gen by Surface's size (44 px, 17 px type), not Details'",
      ("web/library.css", ".lib .lib-showcase .lib-design { background:var(--accent); color:#fff; }",
       ".lib .lib-showcase .lib-design { background:var(--accent); color:#fff; min-height:44px; font-size:17px; }"), killers=("test_library.",)),
)
MUTANTS += DESIGN_OWN

# The review of 2026-11-16 of the first page and Design your own (fixed the same day): a hash of before over the open
# Library (./#rect typed or followed from it) sent on at its hashchange, library.js's route() idle meanwhile, a Library
# shown again by the back-forward cache shown; the forwarding page never counted by app.py's rule (FORWARD_PAGE); the
# header's counts refreshed on the static site's first page too (web/counts.js, out of web/backend.js); each killed
# alone by its module on a scratch copy.
COUNTS_JS = "web/counts.js"
FIRST_PAGE_REVIEW = (
    m("M/first-page-hash-unheard", "2026-11-16 first page review", "forward.js: no hashchange listener (./#rect typed over the open Library: \"No sensor in "
      "the library is named rect.\", not Rectangular)",
      (FORWARD_JS, '  window.addEventListener("hashchange", forward);\n', ""), killers=("test_library.",)),
    m("M/first-page-route-runs", "2026-11-16 first page review", "library.js: route() at a hash forward.js is sending on (the note of an unknown sensor and a "
      "replaceState over the address on its way out)",
      ("web/library.js", '    if (!state.index || document.documentElement.hasAttribute("data-forward")) return;\n', "    if (!state.index) return;\n"),
      killers=("test_library.",)),
    m("M/first-page-cache-hidden", "2026-11-16 first page review", "forward.js: a Library shown again by the back-forward cache left hidden (Back from "
      "gen.html#rect to a blank page)",
      (FORWARD_JS, '    root.style.visibility = "";\n', ""), killers=("test_library.",)),
    m("M/first-page-forward-counted", "2026-11-16 first page review", "app.py: the forwarding page asked for counts as any page (sent as it is only while it has "
      "no GitHub card)",
      (APP, "        if not counts or name == FORWARD_PAGE:\n", "        if not counts:\n"), killers=("test_library.",)),
    m("M/counts-library-stale", "2026-11-16 first page review", "index.html: no counts.js (the site's first page keeps the build's counts, or none)",
      ("web/index.html", '    <script src="static/counts.js" defer></script>\n', ""), killers=("test_library.",)),
    m("M/counts-asked-by-app", "2026-11-16 first page review", "counts.js: asking GitHub on app.py's pages too (a host their CSP refuses: a console error)",
      (COUNTS_JS, "  if (document.querySelector('meta[name=\"flexitac-backend\"]')?.content !== \"browser\") return;\n", ""),
      killers=("test_static_site.",)),
    m("M/counts-forwarding-asks", "2026-11-16 first page review", "counts.js: a Library being sent on to gen.html asks GitHub too (the next page asks again)",
      (COUNTS_JS, '  if (document.documentElement.hasAttribute("data-forward")) return;\n', ""), killers=("test_static_site.",)),
)
MUTANTS += FIRST_PAGE_REVIEW
# The UMI finger's shapes (the user's request of 2026-11-16: "后面这三种不是重复了吗，在第一个umi 1mm点进去，config就可以选择毫米
# 数量；我在这里更多想要体现umi不同shape我们都可以fit"; the shapes chosen: concave arc, pointed, short taper): the UMI shelf one
# card per finger shape (the straight finger's, then the tapered tips' family's cards), each shape's page its card's
# axes of more than one choice and its Tip fact over the card's height; the writer's cards, their lines and the labels'
# length; from the lead's review the same day the shelf's cards in the Assembled view (SHELF_VIEW, retired with its two
# mutants by CARDS_ALIGNED below).  Each killed alone by test_library on a scratch copy.
UMI_SHAPES = (
    m("S/umi-shapes-straight-name", "2026-11-16 UMI shapes", "library.js: the UMI shelf's own card named by the gripper's title (the shelf's heading again), "
      "not by its shape, 'Straight finger'",
      (LIBRARY_JS, "    const name = shelved ? part.card || part.title : part.title;\n", "    const name = part.title;\n"), killers=("test_library.",)),
    m("S/umi-shapes-cards-dropped", "2026-11-16 UMI shapes", "library.js: a shelved part's shelf without its families' cards (the UMI shelf the straight "
      "finger alone, the tapered tips unreachable from the grid)",
      (LIBRARY_JS, "        families.flatMap(familyId => state.index.families[familyId].cards.map(shape => shapeCard(familyId, shape)))));\n",
       "        []));\n"), killers=("test_library.",)),
    m("S/umi-shapes-one-choice-axis", "2026-11-16 UMI shapes", "library.js: a shape's page shows its axes of one choice too (a Shape switch of one shape on "
      "the Convex arc, Trapezoid and Concave arc tips' pages, both on the Pointed tip's)",
      (LIBRARY_JS, "    return shape.axes.map((axis, k) => (axis.choices.length < 2 ? null : segments(axis.label, `libAxis-${axis.key}`,\n",
       "    return shape.axes.map((axis, k) => (false ? null : segments(axis.label, `libAxis-${axis.key}`,\n"), killers=("test_library.",)),
    m("S/umi-shapes-tip-height", "2026-11-16 UMI shapes", "library.js: every tip's Tip fact over the last 75 mm (the Short taper's 40 mm and the Pointed "
      "tip's 50 mm misstated)",
      (LIBRARY_JS, "mm at the tip, over the last ${shape.h_mm} mm`]] : [];\n", "mm at the tip, over the last 75 mm`]] : [];\n"), killers=("test_library.",)),
    m("S/umi-shapes-gripper-index", "2026-11-16 UMI shapes", "library.js: the grippers' cards made by map(gripperCard) (its index taken as shelved: every "
      "gripper's card but the first's without its id, its place, #gripper-<part>, lost)",
      (LIBRARY_JS, '      el("div", {className: "lib-cards"}, parts.map(part => gripperCard(part))));\n',
       '      el("div", {className: "lib-cards"}, parts.map(gripperCard)));\n'), killers=("test_library.",)),
    m("S/umi-shapes-range-split", "2026-11-16 UMI shapes", "library.js: the UMI shelf's 'straight to pointed' no unit (from 735 to 900 px its heading broke as "
      "'..., straight / to pointed.')",
      (LIBRARY_JS, '.replace(/(\\d|\\bstraight) to (\\w)/g, "$1\\u00a0to\\u00a0$2");\n', '.replace(/(\\d) to (\\d)/g, "$1\\u00a0to\\u00a0$2");\n'),
      killers=("test_library.",)),
    m("S/umi-shapes-pick-line", "2026-11-16 UMI shapes", "the writer: the Short taper's card 'Pick your tip width' though its page picks its shape too",
      (LIBRARY_WRITE, '        record["lines"] = [span, "Pick shape and width" if len(shapes) > 1 else "Pick your tip width"]\n',
       '        record["lines"] = [span, "Pick your tip width"]\n'), killers=("test_library.",)),
    m("S/umi-shapes-tip-uncarded", "2026-11-16 UMI shapes", "the writer: a family whose cards miss one of its tips, or show one twice, taken (a sensor no "
      "card of the shelf reaches)",
      (LIBRARY_WRITE, "    if sorted(shown) != sorted(members):\n", "    if False:\n"), killers=("test_library.",)),
    m("S/umi-shapes-foreign-sensor", "2026-11-16 UMI shapes", "the writer: a card whose grid names a sensor of no part of its family taken (the refusal "
      "said only by the family's count)",
      (LIBRARY_WRITE, '    if not set(record["grid"].values()) <= set(members):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/umi-shapes-card-name", "2026-11-16 UMI shapes", "the writer: a shelved part's card name left out of entries.json (the UMI shelf's own card named "
      "'UMI Fin-Ray Gripper')",
      (LIBRARY_WRITE, '            "card": part.get("card"),\n', '            "card": None,\n'), killers=("test_library.",)),
    m("S/umi-shapes-label-max", "2026-11-16 UMI shapes", "the writer: the labels at most 27 characters again ('UMI concave arc tip, 21.8 mm' and 'UMI short "
      "trapezoid, 21.8 mm', 28, refused though measured on one line)",
      (LIBRARY_WRITE, "LABEL_MAX = 28\n", "LABEL_MAX = 27\n"), killers=("test_library.",)),
)
MUTANTS += UMI_SHAPES
# The review of the UMI finger's shapes (2026-11-16, fixed the same day): the shelf a grid of three to a row (its shapes
# side by side; a row that scrolled sideways before), each card's picture framed on the fingertip, its heading's count of
# shapes one unit, a shape's page titled by its card and opened in its card's view (Assembled), and the tips' meshes
# measured against tools/library_tips.py's profiles by a stdlib test (a mutant of the private tool itself is out of the
# catalogue: two tips' meshes swapped in parts.json instead).  Each killed alone by test_library on a scratch copy;
# library_checks part_layout, part_pictures, part_family and part_window see the page's in the browser.  The user's
# request of the same day (CARDS_ALIGNED below) retired four: the shelf four to a row and a UMI page opened Exploded
# (now the wanted behaviour), the frame on the fingertip and its rule (gone).
LIBRARY_CSS = "web/library.css"
PARTS_JSON = "web/library/parts.json"
UMI_SHAPES_REVIEW = (
    m("S/umi-shapes-heading-split", "2026-11-16 UMI shapes review", "library.js: the UMI shelf's count of shapes no unit (at 390 px 'Six / finger shapes,')",
      (LIBRARY_JS, 'const keep = text => String(text).replace(/\\b(\\w+) finger shapes\\b/g, "$1\\u00a0finger\\u00a0shapes")\n    .replace(',
       "const keep = text => String(text).replace("), killers=("test_library.",)),
    m("S/umi-shapes-page-untitled", "2026-11-16 UMI shapes review", "library.js: a shape's page titled 'UMI Fin-Ray Gripper, tapered tip' (every tip's part "
      "title), not by its card",
      (LIBRARY_JS, "    const named = shape ? `${index.parts[home].title}, ${shape.title.toLowerCase()}` : part.title;\n",
       "    const named = part.title;\n"), killers=("test_library.",)),
    m("S/umi-shapes-tips-swapped", "2026-11-16 UMI shapes review", "parts.json: the 9.8 mm concave and convex arc tips' meshes swapped, each record its file's "
      "hash (the hashes alone had passed it; test_each_tip_is_cut_by_its_profile measures each outline)",
      (PARTS_JSON, '    "file": "meshes/umi-concave-tip9.8.stl",\n    "name": "umi-concave-tip9.8.stl",\n'
                   '    "sha256": "e2692fc9f689582d3455755757e04365bcad50eccea2f0bf42e3668d901a6fb0"\n',
       '    "file": "meshes/umi-convex-tip9.8.stl",\n    "name": "umi-concave-tip9.8.stl",\n'
       '    "sha256": "3314dca59dd8260caf74ccb957d0ffe3c42e7267ad34f88affd2a818c5a702cb"\n'),
      (PARTS_JSON, '    "file": "meshes/umi-convex-tip9.8.stl",\n    "name": "umi-convex-tip9.8.stl",\n'
                   '    "sha256": "3314dca59dd8260caf74ccb957d0ffe3c42e7267ad34f88affd2a818c5a702cb"\n',
       '    "file": "meshes/umi-concave-tip9.8.stl",\n    "name": "umi-convex-tip9.8.stl",\n'
       '    "sha256": "e2692fc9f689582d3455755757e04365bcad50eccea2f0bf42e3668d901a6fb0"\n'), killers=("test_library.",)),
)
MUTANTS += UMI_SHAPES_REVIEW
# The Robotiq 2F-85 (the user's request of 2026-11-16, "是不是可以加一个 robotiq的gripper card", and decision "Menagerie
# model"): MuJoCo Menagerie's robotiq_2f85 (BSD-2-Clause) the one Robotiq model under its name, the user's own 2F-85 file
# and every other Robotiq model still refused (by name, and by SHA-256 where the file is known); its scene's near finger
# see-through, its sensor on the pad's contact face, its look written from its look file.  Each killed alone by its
# killers' module on a scratch copy; library_checks part_layout, part_grid, part_pictures and part_aligned see the page's
# eighth card in the browser.
ROBOTIQ_SCENE = "web/library/scenes/robotiq-2f-85.json"
ROBOTIQ_LOOK = "tools/library_looks/robotiq-2f-85.json"
ROBOTIQ = (
    m("R/robotiq-name-denied", "2026-11-16 Robotiq 2F-85", "the writer: every Robotiq name refused again (the Menagerie's 2F-85 part, its bodies and its "
      "licence text named a vendor model of the deny-list)",
      (LIBRARY_WRITE, 'DENIED_NAME = re.compile(r"robotiq(?![ _-]?2f-?85)|2f-?85[ _-]?opened"\n',
       'DENIED_NAME = re.compile(r"robotiq|2f-?85[ _-]?opened"\n'), killers=("test_library.",)),
    m("R/robotiq-other-models", "2026-11-16 Robotiq 2F-85", "the writer: any Robotiq name taken (the 3F's ROBOTIQ_AGS-001-XXXX.stl, 'Robotiq 3-Finger', a "
      "2F-140 or a Hand-E)",
      (LIBRARY_WRITE, 'DENIED_NAME = re.compile(r"robotiq(?![ _-]?2f-?85)|2f-?85[ _-]?opened"\n',
       'DENIED_NAME = re.compile(r"2f-?85[ _-]?opened"\n'), killers=("test_library.",)),
    m("R/robotiq-opened-name", "2026-11-16 Robotiq 2F-85", "the writer: the user's own 2F-85 file taken by its name (2F85_Opened.stl)",
      (LIBRARY_WRITE, 'DENIED_NAME = re.compile(r"robotiq(?![ _-]?2f-?85)|2f-?85[ _-]?opened"\n',
       'DENIED_NAME = re.compile(r"robotiq(?![ _-]?2f-?85)"\n'), killers=("test_library.",)),
    m("R/robotiq-opened-hash", "2026-11-16 Robotiq 2F-85", "the writer: the user's own 2F-85 file off the deny-list's hashes (taken under any name)",
      (LIBRARY_WRITE, '    "b0df0eaca944c7401185ada85d22e3111b477c3484c6fa3fd915fce6d6811aaf": "Robotiq 2F-85 (2F85_Opened.stl)",\n', ""),
      killers=("test_library.",)),
    m("R/robotiq-bsd2-closed", "2026-11-16 Robotiq 2F-85", "the writer: BSD-2-Clause no open licence (the 2F-85's bodies refused, their rows naming none)",
      (LIBRARY_WRITE, 'OPEN_LICENCES = ("Apache-2.0", "MIT", "BSD-3-Clause", "BSD-2-Clause", "CERN-OHL-W-2.0")\n',
       'OPEN_LICENCES = ("Apache-2.0", "MIT", "BSD-3-Clause", "CERN-OHL-W-2.0")\n'),
      killers=("test_library.",)),
    m("R/robotiq-near-solid", "2026-11-16 Robotiq 2F-85", "the 2F-85's scene: its near finger solid (the decision of 2026-11-06 broken on one gripper; "
      "its pictures of another scene)",
      (ROBOTIQ_SCENE, ' "see_through": [\n  "mate"\n ],\n', ' "see_through": [],\n'), killers=("test_library.",)),
    m("R/robotiq-back-face", "2026-11-16 Robotiq 2F-85", "parts.json: the 2F-85's sensor on the silicone pad's back face (the seed facet the view ray's "
      "way round; its fits of another request)",
      (PARTS_JSON, '"seed_facet": 232\n', '"seed_facet": 14\n'), killers=("test_library.",)),
    m("R/robotiq-look-housing", "2026-11-16 Robotiq 2F-85", "the 2F-85's look file: the housing's black at the base look's room again (its scene no "
      "longer what the look file gives)",
      (ROBOTIQ_LOOK, '"env_intensity": 2.8,', '"env_intensity": 2.4,'), killers=("test_library_split.",)),
)
MUTANTS += ROBOTIQ
# The review of 2026-11-16 of the Robotiq 2F-85: with "robotiq" taken before "2F-85" a copy of the user's own 2F85_Opened.stl
# under another header and a 2F-85 name passed both the name and the hash; a 3D model under web/ whose path names the
# 2F-85 is now one of MENAGERIE_2F85_MODELS at its SHA-256 (showcase()'s walk of web/).  Each killed alone by
# test_library on a scratch copy.
ROBOTIQ_REVIEW = (
    m("R/robotiq-pin-unchecked", "2026-11-16 Robotiq 2F-85 review", "the writer: a model under the 2F-85's name taken at any SHA-256 (a copy of the "
      "user's own file under another header and a 2F-85 name published)",
      (LIBRARY_WRITE, "        if path.suffix.lower() in MODEL_SUFFIXES and MENAGERIE_2F85_NAME.search(relative) and MENAGERIE_2F85_MODELS.get(relative) != digest:\n",
       "        if False:\n"), killers=("test_library.",)),
    m("R/robotiq-pin-name", "2026-11-16 Robotiq 2F-85 review", "the writer: only the 2F-85's bodies' folder held (a model named robotiq_2f85 or "
      "Robotiq 2F-85 elsewhere taken at any SHA-256)",
      (LIBRARY_WRITE, 'MENAGERIE_2F85_NAME = re.compile(r"robotiq[ _-]?2f-?85", re.IGNORECASE)\n',
       'MENAGERIE_2F85_NAME = re.compile(r"bodies/robotiq-2f-85/", re.IGNORECASE)\n'), killers=("test_library.",)),
    m("R/robotiq-pin-stl-only", "2026-11-16 Robotiq 2F-85 review", "the writer: STL alone held (a 2F-85 model as OBJ, glTF or STEP taken)",
      (LIBRARY_WRITE, 'MODEL_SUFFIXES = (".stl", ".obj", ".ply", ".3mf", ".glb", ".gltf", ".step", ".stp")\n', 'MODEL_SUFFIXES = (".stl",)\n'),
      killers=("test_library.",)),
    m("R/robotiq-pin-dropped", "2026-11-16 Robotiq 2F-85 review", "the writer: the 2F-85's pad body unpinned (its file refused by the check of its own pins)",
      (LIBRARY_WRITE, '    "library/bodies/robotiq-2f-85/pad.stl": "0a16b432f97e7fbfc160e6e18c356567c31d556ab428c31bf102964559398ce4",\n', ""),
      killers=("test_library.",)),
)
MUTANTS += ROBOTIQ_REVIEW
# The UMI shelf's cards aligned with the grippers' (the user's request of 2026-11-16, with a screenshot of the live shelf:
# "图一中umicard图太大，确保你要和上面的card大小保持一致；另外你这样是重新选择了一个角度，用户需要再完成一次gripper方向的空间转换，
# 这样不好；你做成和这个finger一样的空间角度，而且可以做成exploded,这样所有card都是对齐的，大小对齐，空间朝向对齐。最上面的xarm
# gripper的空间朝向也要跟下面的这些家爪都对齐"): the shelf the grippers' grid (4 + 2), its cards and pages Exploded, the UMI
# finger and its tips at the grippers' homes (scenes.json's rules' part_homes: the camera's up its approach axis, the
# rules' camera, its explode), --check-generator holding the look and the tint at the figure's homes, and the showcase
# at the rules' camera with its own bound re-measured.  Each killed alone by its killers' module on a scratch copy;
# library_checks part_layout, part_pictures, part_aligned and part_window and showcase_checks part_page see the page's
# in the browser.  With it 8 retired: S/umi-shapes-shelf-exploded and -assembled-card-file (SHELF_VIEW and the
# Assembled card's size gone), and of the review S/umi-shapes-four-a-row, -tip-unframed, -tip-frame-lost and
# -page-exploded; S/showcase-camera-front and V/showcase-exploded-camera (the showcase's own camera gone).
LIBRARY_VIEW_JS = "web/cad/library_view.js"
CARDS_ALIGNED = (
    m("S/aligned-shelf-three", "2026-11-16 cards aligned", "library.css: the UMI shelf three to a row again (its cards 418 px wide at 1440 px, the grippers' "
      "309 px: the cards too big)",
      (LIBRARY_CSS, ".lib-cards { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:var(--lib-gap); padding:8px 0 28px; }\n",
       ".lib-cards { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:var(--lib-gap); padding:8px 0 28px; }\n"
       "@media (min-width:735px) { .lib-shelf > .lib-cards { grid-template-columns:repeat(3,minmax(0,1fr)); } }\n"), killers=("test_library.",)),
    m("S/aligned-shape-assembled", "2026-11-16 cards aligned", "library.js: a shape's card its Assembled picture again (the full file, not the grippers' "
      "Exploded card)",
      (LIBRARY_JS, '      slot(state.index.variants[shape.default], "card"),\n', '      slot(state.index.variants[shape.default], "detail", "assembled"),\n'),
      killers=("test_library.",)),
    m("S/aligned-page-assembled", "2026-11-16 cards aligned", "library.js: a UMI shelf's page opened Assembled again while its card shows it Exploded",
      (LIBRARY_JS, "    state.picture = VIEWS[0][0];\n    setNote(\"\");", "    state.picture = isShelved(homeOf(id)) ? VIEWS[1][0] : VIEWS[0][0];\n    setNote(\"\");"),
      killers=("test_library.",)),
    m("S/aligned-home-unread", "2026-11-16 cards aligned", "library_view.js: the rules' home of a part without a scene never handed to the stage (the UMI "
      "finger at Gen by Surface's angle: the eye turns it again)",
      (LIBRARY_VIEW_JS, "partLook: own?.look ?? null, partHome: own?.home ?? null", "partLook: own?.look ?? null, partHome: null"), killers=("test_library.",)),
    m("S/aligned-home-up", "2026-11-16 cards aligned", "library_stage.js: the aimed part's camera's up left the figure's (the face's normal), not its "
      "approach axis (the finger lying, not upright)",
      (LIBRARY_STAGE, "      camera.up.copy(up);\n      controls._quat.setFromUnitVectors(camera.up, new THREE.Vector3(0, 1, 0));\n      controls._quatInverse.copy(controls._quat).invert();\n"
                      "      state.aimed = ",
       "      controls._quat.setFromUnitVectors(camera.up, new THREE.Vector3(0, 1, 0));\n      controls._quatInverse.copy(controls._quat).invert();\n"
       "      state.aimed = "), killers=("test_library.",)),
    m("S/aligned-home-direction", "2026-11-16 cards aligned", "library_stage.js: the aimed part's homes the figure's directions (drape.js homeDirection), "
      "not the rules' camera about its face",
      (LIBRARY_STAGE, "      view.homes = {exploded: direction(home.camera.exploded, up, normal).toArray(), assembled: direction(home.camera.assembled, up, normal).toArray()};\n", ""),
      killers=("test_library.",)),
    m("S/aligned-explode-drape", "2026-11-16 cards aligned", "library_stage.js: the aimed part's stack at Gen by Surface's explode (the bottom FPC against "
      "the finger's face, its outline lost)",
      (LIBRARY_STAGE, "      const step = home.explode_share * stack.width_mm;\n", "      const step = old;\n"), killers=("test_library.",)),
    m("S/aligned-lamp-figure", "2026-11-16 cards aligned", "library_stage.js: the aimed part's film lit by the figure's lamp, aimed from the figure's home",
      (LIBRARY_STAGE, "          lampAt(one, new THREE.Vector3(0, 0, 1), aimed.lamp);\n", ""), killers=("test_library.",)),
    m("S/aligned-rules-home-unchecked", "2026-11-16 cards aligned", "the writer: the rules' part_homes unchecked (no unit approach, an explode out of bounds, "
      "the camera copied in, taken)",
      (LIBRARY_WRITE, '    if "part_homes" in rules:\n        homes = rules["part_homes"]\n', '    if False:\n        homes = rules["part_homes"]\n'), killers=("test_library.",)),
    m("S/aligned-home-gripper", "2026-11-16 cards aligned", "the writer: the rules' part_homes naming a gripper taken (its scene's camera and the rules' "
      "disagreeing in silence)",
      (LIBRARY_WRITE, '    for key in sorted(rules["part_homes"]) if isinstance(rules.get("part_homes"), dict) else ():\n        if key not in plain | families:\n',
       '    for key in sorted(rules["part_homes"]) if isinstance(rules.get("part_homes"), dict) else ():\n        if False:\n'), killers=("test_library.",)),
    m("S/aligned-home-unrecorded", "2026-11-16 cards aligned", "part_look() without the home (a fingertip's pictures of another home, or of the figure's, "
      "taken as current)",
      (LIBRARY_WRITE, '    if home is not None:\n        given["home"] = dict(home, camera=rules.get("camera"))\n', ""), killers=("test_library.",)),
    m("S/aligned-served-home", "2026-11-16 cards aligned", "--check-generator serving the rules without the part's home (the pictures compared with the "
      "view at the figure's homes)",
      (LIBRARY_SHOTS_TOOL, '        if given.get("home") is not None:\n            served["rules"]["part_homes"]', '        if False:\n            served["rules"]["part_homes"]'),
      killers=("test_library.",)),
    m("S/aligned-figure-home", "2026-11-16 cards aligned", "--check-generator's fourth comparison at the grippers' homes (the look held to a figure at "
      "another angle: every pixel apart)",
      (LIBRARY_SHOTS_TOOL, 'alone = twice(identifier, lambda: viewed(without(given, "pad", "home")))', 'alone = twice(identifier, lambda: viewed(without(given, "pad")))'),
      killers=("test_library.",)),
    m("S/aligned-showcase-camera", "2026-11-16 cards aligned", "library_showcase.py: the showcase's own camera again (the xArm turned another way than the "
      "grippers below it)",
      (SHOWCASE_TOOL, '        "picture": PICTURE,\n', '        "picture": PICTURE,\n        "camera": {"exploded": {"tilt_deg": 70, "elevation_deg": 40, "front": -1}, '
                      '"assembled": {"tilt_deg": 60, "elevation_deg": 20, "front": -1}},\n'), killers=("test_library_showcase.", "test_library.")),
    m("S/aligned-showcase-bound", "2026-11-16 cards aligned", "the writer: the showcase's own bound of its old camera (assembled_opaque below 0.25: the "
      "committed shoot at the grippers' homes refused)",
      (LIBRARY_WRITE, 'SHOWCASE_BOUNDS = (("assembled_opaque", "below", 0.65), ("opaque_max", "below", 0.55))\n',
       'SHOWCASE_BOUNDS = (("assembled_opaque", "below", 0.25), ("opaque_max", "below", 0.55))\n'),
      killers=("test_library.",)),
    # The review of the cards aligned (2026-11-16, fixed the same day): the showcase's near finger see-through as every
    # gripper's (drawn solid it hid its own pad whole from the grippers' homes, its card FlexiTac on one finger) and its
    # pad held to the rules' near_seen_min again, and --check-generator's look and tint held at the grippers' homes too
    # (the pictures' own; only at the figure's homes before), each killed alone by its killers' module on a scratch copy;
    # S/showcase-see-through of 2026-11-12 (the near finger see-through again) retired: it is the wanted behaviour now,
    # its reverse S/aligned-showcase-solid.
    m("S/aligned-showcase-solid", "2026-11-16 cards aligned review", "library_showcase.py: the showcase's near finger solid again (its own pad hidden "
      "whole behind it from the grippers' homes: FlexiTac on one finger of the two)",
      (SHOWCASE_TOOL, 'SEE_THROUGH = ["mate"]\n', 'SEE_THROUGH = []\n'), killers=("test_library_showcase.", "test_library.")),
    m("S/aligned-showcase-near-unheld", "2026-11-16 cards aligned review", "the writer: the showcase's near_seen and ghost_cover not held to the rules "
      "(a shoot that hides the near pad, near_seen 0.002, taken)",
      (LIBRARY_WRITE, '("card_px", "card_min_px"), ("near_seen", "near_seen_min"), ("ghost_cover", "ghost_cover_min"))\n', '("card_px", "card_min_px"))\n'),
      killers=("test_library.",)),
    m("S/aligned-showcase-opaque-unbound", "2026-11-16 cards aligned review", "the writer: the showcase's opaque_max unbounded again (a pad's layers "
      "covered whole, 0.996, taken)",
      (LIBRARY_WRITE, 'SHOWCASE_BOUNDS = (("assembled_opaque", "below", 0.65), ("opaque_max", "below", 0.55))\n', 'SHOWCASE_BOUNDS = (("assembled_opaque", "below", 0.65),)\n'),
      killers=("test_library.",)),
    m("S/aligned-witness-figure", "2026-11-16 cards aligned review", "--check-generator's witness at the grippers' homes drawn at the figure's (the rules "
      "served without the home: every pixel apart, or a fault at the grippers' homes alone unseen)",
      (LIBRARY_SHOTS_TOOL, 'aimed = twice(identifier, lambda: viewed({"home": given["home"]}))', 'aimed = twice(identifier, lambda: viewed(None))'),
      killers=("test_library.",)),
    m("S/aligned-witness-skipped", "2026-11-16 cards aligned review", "--check-generator without its sixth comparison (the look and the tint held at "
      "the figure's homes alone, which no visitor sees)",
      (LIBRARY_SHOTS_TOOL, "            if homed and other is not None:\n", "            if False:\n"), killers=("test_library.",)),
)
MUTANTS += CARDS_ALIGNED
# The UMI shelf's cards zoomed on the tip and the showcase's card Exploded (the user's decisions of 2026-11-16: "你可以show
# gripper的angle但是zoom in了，就是方向还是那个方向，但是用zoom in +exploded,那就可以tell了", of zoom 2 "你现在zoom in 的太过了，
# tactile的tail都看不到", and of the xArm card "Switch to exploded"): library_write.CARD_FRAMES (zoom 1.25 since the review
# of 2026-11-16, 1.35 before; the tip 6 % below the top) and its checks, library_shots' shoot of the card (the Exploded
# home again in a pane zoom times larger, the window on the tip) and --check's and --check-generator's use of it,
# SHOWCASE_SHOTS's card and SHOWCASE_VIEW Exploded.  Each killed alone by test_library on a scratch copy;
# library_checks part_aligned and showcase_checks part_page see the page's in the browser.  With it
# S/library-showcase-exploded of 2026-11-12 (the page opening Exploded) retired: it is the wanted behaviour now, its
# reverse S/zoom-showcase-page-assembled.  The review of 2026-11-16 added 5 (the last): the zoom of 1.35 again (the
# finger's base on the card's bottom edge), the base and the bottom unchecked, the base measured on the whole drawing,
# the card's read not held to the Exploded home's direction.
CARDS_ZOOM = (
    m("S/zoom-frames-none", "2026-11-16 cards zoomed", "the writer: no card framed on the tip (the UMI cards the whole drawing again, their five tips alike "
      "at a card's size)",
      (LIBRARY_WRITE, 'CARD_FRAMES = {"umi-finray": {"zoom": 1.25, "top": 0.06}, "umi-tapers": {"zoom": 1.25, "top": 0.06}}\n', "CARD_FRAMES = {}\n"),
      killers=("test_library.",)),
    m("S/zoom-two", "2026-11-16 cards zoomed", "the writer: the UMI cards zoomed 2 again (the tails cut at their roots: the user's 'tactile的tail都看不到')",
      (LIBRARY_WRITE, 'CARD_FRAMES = {"umi-finray": {"zoom": 1.25, "top": 0.06}, "umi-tapers": {"zoom": 1.25, "top": 0.06}}\n',
       'CARD_FRAMES = {"umi-finray": {"zoom": 2, "top": 0.06}, "umi-tapers": {"zoom": 2, "top": 0.06}}\n'), killers=("test_library.",)),
    m("S/zoom-family-ignored", "2026-11-16 cards zoomed", "the writer: a tip's card frame not its family's (the five tapered tips' cards the whole drawing)",
      (LIBRARY_WRITE, "    return CARD_FRAMES.get(part_id, CARD_FRAMES.get(family) if family else None)\n", "    return CARD_FRAMES.get(part_id)\n"),
      killers=("test_library.",)),
    m("S/zoom-record-unchecked", "2026-11-16 cards zoomed", "the writer: a record's card frame unchecked (a UMI card of the whole drawing, or a gripper's "
      "cut, taken as current)",
      (LIBRARY_WRITE, '        broken += [f"{message}: {fix}" for message in card_frame_problems(shot.get("card_frame"), card_frame(families, variant["part"]))]\n', ""),
      killers=("test_library.",)),
    m("S/zoom-tip-unchecked", "2026-11-16 cards zoomed", "the writer: the tip's place in the card's window unchecked (a tip cut by the top edge taken)",
      (LIBRARY_WRITE, '    if margins[1] != round(frame["top"] * height):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/zoom-sides-unchecked", "2026-11-16 cards zoomed", "the writer: the card's sides unchecked (a sheet's tip cut by a side taken)",
      (LIBRARY_WRITE, '    if min(margins[0], margins[2]) < CARD_SIDE_MIN * width:\n', "    if False:\n"), killers=("test_library.",)),
    m("S/zoom-window-unchecked", "2026-11-16 cards zoomed", "the writer: the card's window not held inside the drawing zoomed (a window of no render taken)",
      (LIBRARY_WRITE, '            and 0 <= window[0] <= round(frame["zoom"] * width) - width and 0 <= window[1] <= round(frame["zoom"] * height) - height):\n', "            ):\n"),
      killers=("test_library.",)),
    m("S/zoom-home-uncrossed", "2026-11-16 cards zoomed", "the writer: a card frame of a part the rules draw at no gripper's home taken (the card no zoom of "
      "the 3D view's home)",
      (LIBRARY_WRITE, "    for key in sorted(set(CARD_FRAMES) - set(rules[\"part_homes\"])) if isinstance(rules.get(\"part_homes\"), dict) else ():\n",
       "    for key in ():\n"), killers=("test_library.",)),
    m("S/zoom-render-unzoomed", "2026-11-16 cards zoomed", "library_shots: the card read at the pictures' own pane (a crop of the 1280 x 800 drawing "
      "upscaled, not a render zoom times larger)",
      (LIBRARY_SHOTS_TOOL, '            pane = [round(PANE_CSS[0] * frame["zoom"]), round(PANE_CSS[1] * frame["zoom"])]\n', "            pane = list(PANE_CSS)\n"),
      killers=("test_library.",)),
    m("S/zoom-shoot-whole", "2026-11-16 cards zoomed", "library_shots: the sensors shot with no card frame (the UMI cards the whole drawing again)",
      (LIBRARY_SHOTS_TOOL, '"card": None if scene is not None else library_write.card_frame(parts, variant["part"])})', '"card": None})'), killers=("test_library.",)),
    m("S/zoom-check-blind", "2026-11-16 cards zoomed", "library_shots --check: the card's frame not compared (a record of another frame passing)",
      (LIBRARY_SHOTS_TOOL, '                same_frame = kept.get("card_frame") == fresh.get("card_frame")\n', "                same_frame = True\n"), killers=("test_library.",)),
    m("S/zoom-generator-whole", "2026-11-16 cards zoomed", "library_shots --check-generator: the pictures shot as the rules are without the card's frame "
      "(every UMI card file differing)",
      (LIBRARY_SHOTS_TOOL, "looked = twice(identifier, lambda: viewed(given, framing)) if given else bare", "looked = twice(identifier, lambda: viewed(given)) if given else bare"),
      killers=("test_library.",)),
    m("S/zoom-top-margin", "2026-11-16 cards zoomed", "library_shots: the card's window from the tip itself (the tip on its top edge)",
      (LIBRARY_SHOTS_TOOL, '    return box[1] - round(frame["top"] * library_write.SHOT_SIZE[1])\n', "    return box[1]\n"), killers=("test_library.",)),
    m("S/zoom-left-uncentred", "2026-11-16 cards zoomed", "library_shots: the card's window at the drawing's left edge, not about its rows' drawing",
      (LIBRARY_SHOTS_TOOL, "    return min(max((band[0] + band[2] - library_write.SHOT_SIZE[0]) // 2, 0), size[0] - library_write.SHOT_SIZE[0])\n",
       "    return min(max(band[0], 0), size[0] - library_write.SHOT_SIZE[0])\n"), killers=("test_library.",)),
    m("S/zoom-showcase-card-assembled", "2026-11-16 cards zoomed", "the writer: the showcase's card the Assembled drawing again (the gripper cards Exploded)",
      (LIBRARY_WRITE, '"card": (f"showcase/{SHOWCASE_ID}.card.webp", SHOWCASE_CARD_SIZE, "exploded")}', '"card": (f"showcase/{SHOWCASE_ID}.card.webp", SHOWCASE_CARD_SIZE, "assembled")}'),
      killers=("test_library.",)),
    m("S/zoom-showcase-view-assembled", "2026-11-16 cards zoomed", "library.js: the showcase's card's view and page Assembled again",
      (LIBRARY_JS, '  const SHOWCASE_VIEW = "exploded";\n', '  const SHOWCASE_VIEW = "assembled";\n'), killers=("test_library.",)),
    m("S/zoom-showcase-page-assembled", "2026-11-16 cards zoomed", "library.js: the showcase's page opening Assembled, not the view its card shows",
      (LIBRARY_JS, "    state.picture = SHOWCASE_VIEW;\n", "    state.picture = VIEWS[1][0];\n"), killers=("test_library.",)),
    # The review of 2026-11-16 (sound with fixes): the finger's base on the card's bottom edge at 1.35, the bottom margin
    # unchecked, the direction held by a pixel likeness alone.
    m("S/zoom-base-grazing", "2026-11-16 cards zoomed", "the writer: the UMI cards zoomed 1.35 again (the finger's base on the card's bottom edge: the review)",
      (LIBRARY_WRITE, 'CARD_FRAMES = {"umi-finray": {"zoom": 1.25, "top": 0.06}, "umi-tapers": {"zoom": 1.25, "top": 0.06}}\n',
       'CARD_FRAMES = {"umi-finray": {"zoom": 1.35, "top": 0.06}, "umi-tapers": {"zoom": 1.35, "top": 0.06}}\n'), killers=("test_library.",)),
    m("S/zoom-base-unchecked", "2026-11-16 cards zoomed", "the writer: the finger's base unchecked (a card with the base on its bottom edge taken)",
      (LIBRARY_WRITE, '    if base < round(frame["top"] * height):\n', "    if False:\n"), killers=("test_library.",)),
    m("S/zoom-bottom-unchecked", "2026-11-16 cards zoomed", "the writer: the card's bottom margin unchecked (a whole drawing framed lower than the "
      "grippers' taken as the tip framing)",
      (LIBRARY_WRITE, "    if margins[3] != 0:\n", "    if False:\n"), killers=("test_library.",)),
    m("S/zoom-base-whole", "2026-11-16 cards zoomed", "library_shots: the finger's base read as the whole drawing's bottom (every card refused, the tails "
      "running off)",
      (LIBRARY_SHOTS_TOOL, "    return alpha.size[1] - alpha.crop((left, 0, right, alpha.size[1])).getbbox()[3]\n", "    return alpha.size[1] - alpha.getbbox()[3]\n"),
      killers=("test_library.",)),
    m("S/zoom-direction-unchecked", "2026-11-16 cards zoomed", "library_shots: the card's read not held to the Exploded home's direction, up and explode "
      "(a degree of elevation passing library_checks' likeness)",
      (LIBRARY_SHOTS_TOOL, '            if not homes["exploded"] or not homes["exploded"].get("home") or state.get("stage") != homes["exploded"]:\n',
       "            if False:\n"), killers=("test_library.",)),
)
MUTANTS += CARDS_ZOOM

# The LeFlexiTac (the user's request of 2026-11-16: "增加一个leflexitac的 放在最前面 ... 放在夹爪部分的最前面，就是franka gripper的
# 最前面"; LeRobot's SO-101 gripper with LeFlexiTac's jaws, its files stating no licence): the grid's first gripper, its
# scene (the rotary jaw, the static jaw the other finger, the one explode override) and the pending licence entry.  Each
# killed alone by test_library on a scratch copy.
LEFLEXITAC = (
    m("S/leflexitac-not-first", "2026-11-16 LeFlexiTac", "parts.json: the LeFlexiTac after the Robotiq 2F-85 (the grid's second card, where "
      "the user asked for it first, before the Franka Hand; the merge of 2026-11-17 put the Robotiq 2F-85 between them)",
      ("web/library/parts.json", '  "leflexitac",\n  "robotiq-2f-85",\n', '  "robotiq-2f-85",\n  "leflexitac",\n'),
      ("web/library/entries.json", '  "leflexitac",\n  "robotiq-2f-85",\n', '  "robotiq-2f-85",\n  "leflexitac",\n'), killers=("test_library.",)),
    m("S/leflexitac-pending-any-source", "2026-11-16 LeFlexiTac", "the writer: a NOTICE row that says NOASSERTION taken from any source (no "
      "licence stated, no entry pending the user's word)",
      (LIBRARY_WRITE, "        if (row[1].strip() in sources and NO_LICENCE in row[2]\n", "        if (NO_LICENCE in row[2]\n"), killers=("test_library.",)),
    m("S/leflexitac-pending-refused", "2026-11-16 LeFlexiTac", "the writer: the entry never read for a body's row (the LeFlexiTac's "
      "wrist roll refused, its scene stale)",
      (LIBRARY_WRITE, "            elif not ((pending_row(row) or permitted_row(row)) if NO_LICENCE in row[2] else",
       "            elif not (False if NO_LICENCE in row[2] else"),
      killers=("test_library.",)),
    m("S/leflexitac-pending-any-text", "2026-11-16 LeFlexiTac", "the writer: a part's NOASSERTION licence taken whatever text it names (not the "
      "entry's note)",
      (LIBRARY_WRITE, '        if licence.get("text") == entry["note"] and licence.get("source") in sources:\n',
       '        if licence.get("source") in sources:\n'), killers=("test_library.",)),
    m("S/leflexitac-recipe-key", "2026-11-16 LeFlexiTac", "the writer: a one-word id taken as a recipe key (the LeFlexiTac's scene and "
      "NOTICE.md refused for naming leflexitac)",
      (LIBRARY_WRITE, 'for part_id in parts["parts"] if "-" in part_id) + r")\\b(?!/)")', 'for part_id in parts["parts"]) + r")\\b(?!/)")'),
      killers=("test_library.",)),
    m("S/leflexitac-licence-label", "2026-11-16 LeFlexiTac", "library.js: 'Licence (NOASSERTION)' on the LeFlexiTac's page, where no licence "
      "is stated",
      (LIBRARY_JS, 'license.spdx === "NOASSERTION" ? (license.permission ? "Shared with the authors\' permission" : "Licence not stated") : '
       '`Licence (${license.spdx})`', "`Licence (${license.spdx})`"),
      killers=("test_library.",)),
    m("S/leflexitac-build-unwarned", "2026-11-16 LeFlexiTac", "the site build says nothing of a part whose files state no licence (a "
      "preview built for publishing in silence)",
      ("tools/build_static_site.py", "    pending = library_write.pending_note(parts, chosen)\n    if pending:\n",
       "    pending = library_write.pending_note(parts, chosen)\n    if False:\n"), killers=("test_library.",)),
    m("S/leflexitac-explode-rules", "2026-11-16 LeFlexiTac", "the LeFlexiTac's scene at the rules' gap share (its explode override "
      "dropped: the film less than the rules' quarter seen)",
      ("web/library/scenes/leflexitac.json", ',\n "explode": {\n  "gap_share": 0.45\n }\n}\n', "\n}\n"), killers=("test_library.",)),
    m("S/leflexitac-mate-off", "2026-11-16 LeFlexiTac", "the LeFlexiTac's other finger's sensor 3 mm off the static jaw's face (the mate's "
      "translation moved)",
      ("web/library/scenes/leflexitac.json", "    -29.842401\n", "    -26.842401\n"), killers=("test_library.",)),
    # The review of 2026-11-17: the files stating no licence refused by the site build (but for a local preview) and the
    # public export, the credit of the open part they were remodelled from required.  Each killed alone by its killers'
    # module on a scratch copy (S/leflexitac-pending-refused re-anchored on the new branch).  The importer's own recipe has
    # no mutant: the importer is private (test_library's test of it runs where it is present).
    m("S/leflexitac-build-ungated", "2026-11-17 LeFlexiTac review", "the site build never refuses the files stating no licence (only "
      "warns: the pages workflow would publish them)",
      ("tools/build_static_site.py", "    unlicensed_gate(allow_pending)\n", ""), killers=("test_static_site.",)),
    m("S/leflexitac-build-preview-always", "2026-11-17 LeFlexiTac review", "the site build's command line a local preview always (its "
      "--allow-pending-licences never needed)",
      ("tools/build_static_site.py", "                       allow_pending=args.allow_pending_licences)",
       "                       allow_pending=True)"), killers=("test_static_site.",)),
    m("S/leflexitac-export-ungated", "2026-11-17 LeFlexiTac review", "the public export writes a web/library holding files that state "
      "no licence",
      ("tools/export_public.py", "    if held:\n", "    if False:\n"), killers=("test_static_site.",)),
    m("S/leflexitac-row-uncredited", "2026-11-17 LeFlexiTac review", "the writer: a pending entry's NOTICE row taken without the "
      "credit of the part its file was remodelled from (any SO-ARM100 file named)",
      (LIBRARY_WRITE, "                and (credit is None or credit in row[2])\n", ""), killers=("test_library.",)),
    m("S/leflexitac-holder-uncredited", "2026-11-17 LeFlexiTac review", "the writer: a part's pending licence taken without the credit "
      "of the part its file was remodelled from in its holder",
      (LIBRARY_WRITE, '            if credit is None or credit in str(licence.get("holder")):\n', "            if True:\n"),
      killers=("test_library.",)),
    m("S/leflexitac-open-by-upstream", "2026-11-17 LeFlexiTac review", "the writer: a body's NOASSERTION row taken as open for the "
      "Apache-2.0 of the part it was remodelled from (from any source, no pending entry read)",
      (LIBRARY_WRITE, "            elif not ((pending_row(row) or permitted_row(row)) if NO_LICENCE in row[2] else any(licence in row[2] for licence in OPEN_LICENCES)) or",
       "            elif not (any(licence in row[2] for licence in OPEN_LICENCES) or pending_row(row) or permitted_row(row)) or"), killers=("test_library.",)),
    # The user's word of 2026-11-17 ("leflexitac, i am the author, so its ok to use it in public": a co-author's): the
    # LeFlexiTac's entry PERMITTED_LICENCES', its files still stating no licence, shared with the authors' permission
    # (recorded, dated, in the rows, the part's licence, the note and the page's link) and published; a pending entry's
    # still refused (a fixture: the same entry made pending).  S/leflexitac-pending-refused, S/leflexitac-licence-label
    # and S/leflexitac-open-by-upstream re-anchored on the new code.  Each killed alone by its killers' module.
    m("S/leflexitac-permission-undated", "2026-11-17 LeFlexiTac permission", "the writer: the permission's words without who gave it "
      "and when (the record undated)",
      (LIBRARY_WRITE, "    return f\"{SHARED} (given by {by}, {permitted})\"\n", "    return SHARED\n"),
      killers=("test_library.",)),
    m("S/leflexitac-permission-licence-unread", "2026-11-17 LeFlexiTac permission", "the writer: a part's licence taken whatever "
      "permission it says (a permitted part's saying none, a pending part's saying one: its page 'Shared with the authors' "
      "permission')",
      (LIBRARY_WRITE, '                if licence.get("permission") == words:\n', "                if True:\n"),
      killers=("test_library.",)),
    m("S/leflexitac-permission-row-unread", "2026-11-17 LeFlexiTac permission", "the writer: a NOTICE row taken whatever permission it "
      "says (a permitted entry's row without the words, a pending entry's row with them)",
      (LIBRARY_WRITE, "                and (words in row[2] if permitted else SHARED not in row[2])\n", ""), killers=("test_library.",)),
    m("S/leflexitac-permitted-refused", "2026-11-17 LeFlexiTac permission", "the site build and the public export refuse the rows of "
      "files shared with the authors' permission (the LeFlexiTac never published)",
      (LIBRARY_WRITE, "             if NO_LICENCE in row[2] and not row[0].startswith(\"licenses/\") and permitted_row(row) is None}\n",
       "             if NO_LICENCE in row[2] and not row[0].startswith(\"licenses/\")}\n"),
      killers=("test_library.", "test_static_site.")),
    m("S/leflexitac-pending-published", "2026-11-17 LeFlexiTac permission", "the site build and the public export take a pending "
      "entry's part as a permitted one's (published before its authors' word)",
      (LIBRARY_WRITE, '            if (part.get("license") or {}).get("spdx") == NO_LICENCE and permitted_licence(part["license"]) is None}\n',
       '            if (part.get("license") or {}).get("spdx") == NO_LICENCE and (permitted_licence(part["license"]) or pending_licence(part["license"])) is None}\n'),
      killers=("test_library.",)),
    m("S/leflexitac-permission-label", "2026-11-17 LeFlexiTac permission", "library.js: 'Licence not stated' on the LeFlexiTac's page, "
      "where its authors' permission is recorded",
      (LIBRARY_JS, '(license.permission ? "Shared with the authors\' permission" : "Licence not stated")', '"Licence not stated"'),
      killers=("test_library.",)),
    # The review of the permission (2026-11-17): a PERMITTED_LICENCES entry without its day and who gave it is no
    # permission (its files held, never published saying nothing of it).  Each killed alone by test_library.
    m("S/leflexitac-permission-unrecorded-taken", "2026-11-17 LeFlexiTac permission review", "the writer: a permitted entry "
      "without its day or who gave it taken as a permission (its rows and its part's licence saying none, its files published)",
      (LIBRARY_WRITE, "        if permitted and words is None:\n            continue\n", ""), killers=("test_library.",)),
    m("S/leflexitac-permission-any-day", "2026-11-17 LeFlexiTac permission review", "the writer: permission() taking any "
      "'permitted' and 'by' (not a day, an empty name, none: the record not dated or naming no one)",
      (LIBRARY_WRITE, '    if not (isinstance(permitted, str) and re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", permitted) and isinstance(by, str) and by.strip()):\n',
       "    if not permitted:\n"), killers=("test_library.",)),
)
MUTANTS += LEFLEXITAC

# The AgileX Piper (the user's request of 2026-11-17, "AgileX Piper；ALOHA 2 夹爪；…这些先并行开始做"; fpc-int-n-piper): its
# card last of the grippers, its finger menagerie agilex_piper's link7.stl on its whole inner face inside a border that
# makes the face symmetric, its scene the jaws 70 mm apart with the other finger turned, and the writer's recipe-key
# check passing an upstream model's folder (agilex_piper/, licenses/mujoco_menagerie-agilex_piper.txt).  Each killed
# alone by test_library on a scratch copy.
SCENE_PIPER = "web/library/scenes/agilex-piper.json"
AGILEX_PIPER = (
    m("S/piper-key-folder", "2026-11-17 AgileX Piper", "the writer's recipe-key check refusing an upstream model's folder again (menagerie's "
      "agilex_piper/ in the Piper's scene and NOTICE rows taken for the private recipe's key)",
      (LIBRARY_WRITE, '+ r")\\b(?!/)")\n', '+ r")\\b")\n'), killers=("test_library.",)),
    m("S/piper-key-licence", "2026-11-17 AgileX Piper", "the writer's recipe-key check refusing a key after '-' again (the Piper's licence text "
      "mujoco_menagerie-agilex_piper.txt in its NOTICE rows taken for the recipe's key)",
      (LIBRARY_WRITE, 'keys = re.compile(r"(?<![\\w-])(" + ', 'keys = re.compile(r"\\b(" + '), killers=("test_library.",)),
    m("S/piper-mate-gap", "2026-11-17 AgileX Piper", "the Piper's other finger 64 mm across the jaws, not piper.xml's 70 (each finger 35 mm "
      "at full opening)",
      (SCENE_PIPER, "    70.0\n", "    64.0\n"), killers=("test_library.",)),
    m("S/piper-border-askew", "2026-11-17 AgileX Piper", "the Piper's border one corner 1 mm wider (no longer a rectangle on the face's axes: "
      "the face inside it not symmetric, its sensors not centred)",
      (PARTS_JSON, "       -27.8112,\n       28.361064\n", "       -27.8112,\n       29.361064\n"), killers=("test_library.",)),
    # The review of 2026-11-17: the model at the newest commit to touch it, the one rail, the fingers no metal.
    m("S/piper-pin-old", "2026-11-17 AgileX Piper", "the Piper's part pinned at f3b6013 again, older than fb36886, the newest commit to touch "
      "menagerie's agilex_piper",
      (PARTS_JSON, "mujoco_menagerie/blob/fb36886b3023db08c198264e1e9956ab202c3e3b/agilex_piper/",
       "mujoco_menagerie/blob/f3b6013629c7b94f8ee93fd977b161fa8350f9bc/agilex_piper/"), killers=("test_library.",)),
    m("S/piper-scene-pin-old", "2026-11-17 AgileX Piper", "the Piper's scene saying its opening is f3b6013's piper.xml, not fb36886's",
      (SCENE_PIPER, '"source": "mujoco_menagerie fb36886, agilex_piper/piper.xml', '"source": "mujoco_menagerie f3b6013, agilex_piper/piper.xml'),
      killers=("test_library.",)),
    m("S/piper-notice-pin-old", "2026-11-17 AgileX Piper", "the Piper's rail's NOTICE row naming f3b6013 again, not the commit its body is from",
      ("web/library/NOTICE.md", "| `bodies/agilex-piper/link6-rail.stl` | mujoco_menagerie `fb36886`",
       "| `bodies/agilex-piper/link6-rail.stl` | mujoco_menagerie `f3b6013`"), killers=("test_library.",)),
    m("S/piper-two-rails", "2026-11-17 AgileX Piper", "the Piper's scene giving its cross plate two guide rails again (the body's rail is one piece)",
      (SCENE_PIPER, "the cross plate with its guide rail and end blocks", "the cross plate with its two guide rails and their end blocks"),
      killers=("test_library.",)),
    m("S/piper-finger-metal", "2026-11-17 AgileX Piper", "the Piper's fingers drawn as a metal (metalness 0.6), not the non-metal the "
      "gripper's listings give (non-slip rubber)",
      (SCENE_PIPER, '   "metalness": 0,\n', '   "metalness": 0.6,\n'), killers=("test_library.",)),
    m("S/piper-finger-print", "2026-11-17 AgileX Piper", "the Piper's finger look based on a printed black again, not rubber, its material",
      ("tools/library_looks/agilex-piper.json", '"finger-black": {"base": "rubber-black"', '"finger-black": {"base": "print-black"'),
      killers=("test_library.",)),
)
MUTANTS += AGILEX_PIPER

# The Galaxea R1 Lite (the user's request of 2026-11-17): its finger from GalaxeaManipSim abe7f51 under that repository's
# own LICENSE (Apache-2.0), its scene the open gripper, its face bordered short of the carriage's notch, its card last
# in the grid.  Each killed alone by test_library on a scratch copy.
GALAXEA_SCENE = "web/library/scenes/galaxea-r1-lite.json"
GALAXEA_R1_LITE = (
    m("S/galaxea-licence-holder", "2026-11-17 Galaxea R1 Lite", "licenses/galaxeamanipsim.txt: another holder's copyright line than the LICENSE "
      "at abe7f51 (Copyright 2025 Galaxea)",
      ("web/library/licenses/galaxeamanipsim.txt", "Copyright 2025 Galaxea\n                                 Apache License",
       "Copyright 2025 Galaxea AI\n                                 Apache License"), killers=("test_library.",)),
    m("S/galaxea-licence-readme", "2026-11-17 Galaxea R1 Lite", "NOTICE.md: GalaxeaManipSim's licence named after its README's badge (MIT), "
      "not its LICENSE file (Apache-2.0)",
      ("web/library/NOTICE.md", "`abe7f5161eeaa150e6eaffdf443af5df7f23f356`, Apache License 2.0, Copyright",
       "`abe7f5161eeaa150e6eaffdf443af5df7f23f356`, MIT License, Copyright"), killers=("test_library.",)),
    m("S/galaxea-trademark", "2026-11-17 Galaxea R1 Lite", "NOTICE.md: Galaxea and R1 Lite not named among the trademarks",
      ("web/library/NOTICE.md", 'Galaxea,\nI2RT,', 'I2RT,'), ("web/library/NOTICE.md", 'R1 Lite, Rainbow Robotics,', 'Rainbow Robotics,'), killers=("test_library.",)),
    m("S/galaxea-mirror", "2026-11-17 Galaxea R1 Lite", "the R1 Lite's scene: its other finger called the mirror image (its board the "
      "mirror-image board), where finger_link2 is finger_link1 turned",
      (GALAXEA_SCENE, '"kind": "turned"', '"kind": "mirror"'), killers=("test_library.",)),
    m("S/galaxea-half-open", "2026-11-17 Galaxea R1 Lite", "the R1 Lite's scene: the jaws half open (q 25 mm of the URDF's 50)",
      (GALAXEA_SCENE, '"q_mm": 50.0', '"q_mm": 25.0'), killers=("test_library.",)),
    m("S/galaxea-near-solid", "2026-11-17 Galaxea R1 Lite", "the R1 Lite's scene: the near finger solid (the user's rule of 2026-11-06: "
      "see-through on every gripper)",
      (GALAXEA_SCENE, '"see_through": [\n  "mate"\n ]', '"see_through": []'), killers=("test_library.",)),
    m("S/galaxea-mate-nearer", "2026-11-17 Galaxea R1 Lite", "the R1 Lite's scene: the other finger 26.9 mm nearer (the faces 73 mm apart, "
      "not the URDF's 100)",
      (GALAXEA_SCENE, "-126.906", "-100.0"), killers=("test_library.",)),
    m("S/galaxea-border-on-notch", "2026-11-17 Galaxea R1 Lite", "parts.json: the R1 Lite's border moved onto the notch (its corner at v 18 mm): "
      "a request the shipped fits are not of",
      ("web/library/parts.json", '    "border": {\n     "uv": [\n      [\n       15,\n       17.5\n      ],',
       '    "border": {\n     "uv": [\n      [\n       15,\n       18\n      ],'), killers=("test_library.",)),
    m("S/galaxea-not-last", "2026-11-17 Galaxea R1 Lite", "parts.json: the R1 Lite's card before the AgileX Piper's (the line's card "
      "last in the grid, after the merge of 2026-11-17 the Piper's next; entries.json then not the writer's)",
      ("web/library/parts.json", '  "agilex-piper",\n  "galaxea-r1-lite"', '  "galaxea-r1-lite",\n  "agilex-piper"'),
      killers=("test_library.",)),
)
MUTANTS += GALAXEA_R1_LITE

# The review of 2026-11-17 of the Galaxea R1 Lite: GalaxeaManipSim's NOTICE carried with its licence, G1 among the
# trademarks, the carriage drawn black on the sensor's finger, no material claimed for the fingers.  Each killed alone
# by test_library on a scratch copy.
GALAXEA_LOOK = "tools/library_looks/galaxea-r1-lite.json"
GALAXEA_R1_LITE_REVIEW = (
    m("S/galaxea-notice-untabled", "2026-11-17 Galaxea R1 Lite review", "NOTICE.md: GalaxeaManipSim's NOTICE carried with no row "
      "(its file neither tabled nor the project's own)",
      ("web/library/NOTICE.md", "| `licenses/galaxeamanipsim-NOTICE.txt` | GalaxeaManipSim `abe7f51`, `NOTICE` | Apache-2.0 NOTICE, Galaxea "
       "(MIT portions, Tianxing Chen) | unchanged | `b37c5fab7d2070adec53099acc19c6772a59ebd3bd8681a54401aff5aacf754e` |\n", ""),
      killers=("test_library.",)),
    m("S/galaxea-notice-unnamed", "2026-11-17 Galaxea R1 Lite review", "NOTICE.md: the finger's row names the licence alone, not the "
      "NOTICE carried beside it (a licence text tabled that no row names)",
      ("web/library/NOTICE.md", " | Apache-2.0, Galaxea, `licenses/galaxeamanipsim.txt`, its NOTICE `licenses/galaxeamanipsim-NOTICE.txt` |",
       " | Apache-2.0, Galaxea, `licenses/galaxeamanipsim.txt` |"), killers=("test_library.",)),
    m("S/galaxea-notice-unsaid", "2026-11-17 Galaxea R1 Lite review", "NOTICE.md: GalaxeaManipSim's source paragraph no longer names its "
      "NOTICE (the README's MIT put down to the badge alone)",
      ("web/library/NOTICE.md", "  metres, and its gripper link.  The repository's `NOTICE`, that portions\n",
       "  metres, and its gripper link.  The repository's notice, that portions\n"), killers=("test_library.",)),
    m("S/galaxea-trademark-g1", "2026-11-17 Galaxea R1 Lite review", "NOTICE.md: the gripper's own name, G1, not among the trademarks "
      "(NOTICE.md and its scene call it the R1 Lite's G1 gripper)",
      ("web/library/NOTICE.md", 'G1, Galaxea,', 'Galaxea,'), killers=("test_library.",)),
    m("S/galaxea-carriage-grey", "2026-11-17 Galaxea R1 Lite review", "the R1 Lite's scene: the drawn carriage in the finger's grey (the grey "
      "block at the root and the strips along the plate's slot again)",
      (GALAXEA_SCENE, '"look": "carriage-black"', '"look": "finger-grey"'), killers=("test_library.",)),
    m("S/galaxea-carriage-fillet", "2026-11-17 Galaxea R1 Lite review", "the R1 Lite's look file: the carriage's fillet between its block and "
      "bar left out of the boxes (a grey corner of it showing)",
      (GALAXEA_LOOK, ', {"box": [[-30.86, -13.58, 4.9], [-29.2, -7.36, 6.24]]}', ""), killers=("test_library.",)),
    m("S/galaxea-carriage-on-face", "2026-11-17 Galaxea R1 Lite review", "the R1 Lite's look file: the bar's box run 10 mm up the contact face, "
      "over the field's border",
      (GALAXEA_LOOK, "[-15.43, -7.36, 5.0]", "[-5.43, -7.36, 5.0]"), killers=("test_library.",)),
    m("S/galaxea-nylon", "2026-11-17 Galaxea R1 Lite review", "the R1 Lite's look file: the fingers said to be printed nylon again, which no "
      "source gives",
      (GALAXEA_LOOK, "fine grained matt finish (no page", "fine grained matt finish, a printed nylon's (no page"), killers=("test_library.",)),
)
MUTANTS += GALAXEA_R1_LITE_REVIEW

# The Seeed reBot DevArm (the user's request of 2026-11-17, the eighth gripper card): its part a modified file (the
# contact face's pockets capped), its scene at full opening with the mate turned, the actuator the project's drawing
# credited so, its source and the maker's names in NOTICE.md.  Each killed alone by test_library on a scratch copy.
REBOT_SCENE = "web/library/scenes/seeed-rebot.json"
LIBRARY_NOTICE = "web/library/NOTICE.md"
SEEED_REBOT = (
    m("S/rebot-licence-unchanged", "2026-11-17 Seeed reBot DevArm", "parts.json: the reBot's part said unchanged (the menagerie's finger, whose "
      "pockets the project capped)",
      (PARTS_JSON, '"change": "contact face\'s two pockets capped, m to mm, binary STL"', '"change": "unchanged"'), killers=("test_library.",)),
    m("S/rebot-half-open", "2026-11-17 Seeed reBot DevArm", "the reBot's scene at 40 of its 50 mm (not fully open, as the user approved every gripper)",
      (REBOT_SCENE, '  "q_mm": 50.0,\n', '  "q_mm": 40.0,\n'), killers=("test_library.",)),
    m("S/rebot-mate-mirror", "2026-11-17 Seeed reBot DevArm", "the reBot's mate called a mirror (its matrix a turn: the mirror-image board drawn where "
      "the same board is)",
      (REBOT_SCENE, '  "kind": "turned",\n', '  "kind": "mirror",\n'), killers=("test_library.",)),
    m("S/rebot-drawn-uncredited", "2026-11-17 Seeed reBot DevArm", "NOTICE.md: the reBot's drawn actuator can no more credited as the project's own "
      "drawing",
      (LIBRARY_NOTICE, "`bodies/seeed-rebot/drawn-motor-can.stl`,\n", ""), killers=("test_library.",)),
    m("S/rebot-source-unsaid", "2026-11-17 Seeed reBot DevArm", "NOTICE.md: the reBot's source (the menagerie's seeed_rebot_devarm, MIT, Seeed "
      "Studio) left out of its Sources",
      (LIBRARY_NOTICE, "- MuJoCo Menagerie at the same commit, `seeed_rebot_devarm` (MIT License,\n  Copyright (c) 2026 Seeed Studio;",
       "- MuJoCo Menagerie at the same commit, `seeed_rebot_devarm`, by Seeed Studio;"), killers=("test_library.",)),
    m("S/rebot-trademark", "2026-11-17 Seeed reBot DevArm", "NOTICE.md: Seeed and reBot left out of the trademarks",
      (LIBRARY_NOTICE, 'Seeed, SO-101,', 'SO-101,'), (LIBRARY_NOTICE, 'reBot, Robotiq,', 'Robotiq,'), killers=("test_library.",)),
    # The review of 2026-11-17: the part's modified-file note, what its capped pockets are, and Seeed's other grant.
    m("S/rebot-modified-note-gone", "2026-11-17 Seeed reBot DevArm review", "NOTICE.md: the reBot part's modified-file note loses its "
      "opening (the file no longer said to be changed from the menagerie's pla_left.STL)",
      (LIBRARY_NOTICE, "`meshes/seeed-rebot.stl` is not the upstream file (MIT License): it is the\n", ""), killers=("test_library.",)),
    m("S/rebot-pads-unsaid", "2026-11-17 Seeed reBot DevArm review", "NOTICE.md: the reBot's capped pockets no longer said to seat its "
      "silicone grip pads",
      (LIBRARY_NOTICE, "The pockets seat the gripper's silicone grip pads (30 x 9 x 2 mm\nin Seeed's bill of materials), which stand about "
       "0.15 mm proud of the face;\nwith the pads out, a laminated sensor bridges", "A laminated sensor bridges"), killers=("test_library.",)),
    m("S/rebot-cern-unsaid", "2026-11-17 Seeed reBot DevArm review", "NOTICE.md: Seeed's CERN-OHL-W-2.0 grant of the same meshes (its "
      "hardware repository) left out of the reBot's source",
      (LIBRARY_NOTICE, "Seeed Studio also\n  publishes these meshes under the CERN Open Hardware Licence Version 2,\n  Weakly Reciprocal "
       "(CERN-OHL-W-2.0), in its hardware repository,\n  `https://github.com/Seeed-Projects/reBot-DevArm` at\n  "
       "`eda479d46249e32f8ecc61ebfe8ce49f8a58c19b`\n  (`Rebot_Arm_description/RS/meshes/visual/`: `cnc7.STL`, `cnc_left.STL`\n  "
       "and `pla7_green.STL` the same files, `pla_left.STL` the same finger\n  meshed finer), and reBot-Isaacsim's "
       "`urdf/RS/UPSTREAM_LICENSE` gives that\n  licence for its copy of them.  The files here", "The files here"),
      killers=("test_library.",)),
)
MUTANTS += SEEED_REBOT

# The UFACTORY xArm Gripper's card (the user's word of 2026-11-17, "xarm原装夹爪"): the deny-list's names narrowed to its
# own (MuJoCo Menagerie's ufactory_xarm7, BSD-3-Clause), its scene at the open linkage.  Each killed alone by
# test_library on a scratch copy.  The review of 2026-11-17: S/ (the Library's), not X/ (the exporter's); the deny-list's
# mutants on its two xArm lines alone (the Robotiq line's narrowing replaces the first line at the merge); after the
# card's id or the model folder only the Library's own extensions.
XARM_SCENE = "web/library/scenes/ufactory-xarm.json"
XARM_DENY_ID = r'r"|(?!(?<![\w-])ufactory-xarm(?:-\d+(?:\.\d+)?mm)?(?=\Z|/|\.(?:stl|json(?:\.gz)?|(?:exploded|assembled)(?:\.card)?\.webp)\Z)"'
XARM_DENY_FOLDER = r'r"|(?<![\w.])ufactory_xarm7(?=/|\.txt\Z))ufactory"'
XARM_DENY_TITLE = r'r"|(?<!ufactory-)(?<!ufactory_)(?!^xarm gripper\Z)xarm", re.IGNORECASE)'
XARM_GRIPPER = (
    m("S/xarm-deny-any-suffix", "2026-11-17 xArm Gripper", "library_write: the deny-list lets any name after the card's id pass (ufactory-xarm-g1, "
      "ufactory-xarm-gripper)",
      (LIBRARY_WRITE, XARM_DENY_ID, r'r"|(?!(?<![\w-])ufactory-xarm"'), killers=("test_library.",)),
    m("S/xarm-deny-any-extension", "2026-11-17 xArm Gripper review", "library_write: the deny-list lets any name after the card's id and a '.' "
      "pass (ufactory-xarm.g1.stl), not only the Library's own extensions",
      (LIBRARY_WRITE, XARM_DENY_ID, r'r"|(?!(?<![\w-])ufactory-xarm(?:-\d+(?:\.\d+)?mm)?(?=\Z|[./])"'), killers=("test_library.",)),
    m("S/xarm-deny-folder-suffix", "2026-11-17 xArm Gripper review", "library_write: the deny-list lets Menagerie's folder name alone or with "
      "any '.' after it pass (ufactory_xarm7.g1.stl), not only '/' and its licence text's .txt",
      (LIBRARY_WRITE, XARM_DENY_FOLDER, r'r"|(?<![\w.])ufactory_xarm7(?=\Z|[./]))ufactory"'), killers=("test_library.",)),
    m("S/xarm-deny-title-prefix", "2026-11-17 xArm Gripper", "library_write: the deny-list lets a name that begins with the card's title pass "
      "(xArm Gripper G1)",
      (LIBRARY_WRITE, r'(?!^xarm gripper\Z)xarm", re.IGNORECASE)', r'(?!^xarm gripper)xarm", re.IGNORECASE)'), killers=("test_library.",)),
    m("S/xarm-deny-all", "2026-11-17 xArm Gripper", "library_write: the deny-list of before, every xarm and ufactory name (the card's own files refused)",
      (LIBRARY_WRITE, "                         " + XARM_DENY_ID + "\n                         " + XARM_DENY_FOLDER + "\n                         "
       + XARM_DENY_TITLE + "\n", '                         r"|xarm|ufactory", re.IGNORECASE)\n'), killers=("test_library.",)),
    m("S/xarm-scene-closed", "2026-11-17 xArm Gripper", "the xArm Gripper's scene with its other finger 86 mm nearer (the jaws all but closed, not "
      "hand.xml's open linkage)",
      (XARM_SCENE, "    0.0,\n    -140.93\n", "    0.0,\n    -54.93\n"), killers=("test_library.",)),
    m("S/xarm-scene-mirror", "2026-11-17 xArm Gripper", "the xArm Gripper's other finger called the mirror image (its sensor the mirror-image board), "
      "where it is the same finger turned",
      (XARM_SCENE, '  "kind": "turned",\n', '  "kind": "mirror",\n'), killers=("test_library.",)),
)
MUTANTS += XARM_GRIPPER
# The xArm Gripper's grey pad (the user's word of 2026-11-17, "xarm grey pad"): on each finger a prism of the project's own
# over the model's pad (the finger and its pad are one file, the part), in pad-grey; S/xarm-scene-closed above re-anchored
# on the mate's own matrix (the other pad's matrix holds -140.93 too).  Each killed alone by test_library on a scratch copy;
# the look file and its scene edited alike, so library_split --check (test_library_split) still passes.
XARM_LOOKS = "tools/library_looks/ufactory-xarm.json"
XARM_GREY_PAD = (
    m("S/xarm-pad-black", "2026-11-17 xArm grey pad", "the xArm Gripper's drawn pads in the finger's black (the look file and its scene alike): "
      "the pad not the light grey rubber of UFACTORY's photos",
      (XARM_LOOKS, '"pad-grey": {"base": "rubber-black", "color": "#a2a3a6",', '"pad-grey": {"base": "rubber-black", "color": "#2e2e31",'),
      (XARM_SCENE, '   "color": "#a2a3a6",\n', '   "color": "#2e2e31",\n'), killers=("test_library.",)),
    m("S/xarm-pad-mate-finger", "2026-11-17 xArm grey pad", "the other finger's drawn pad on the sensor finger (the look file and its scene alike): "
      "drawn solid through the see-through near finger, not ghosted with it",
      (XARM_LOOKS, '[0.0, 0.0, 0.0, 1.0]], "finger": "mate"}', '[0.0, 0.0, 0.0, 1.0]], "finger": "sensor"}'),
      (XARM_SCENE, '   "finger": "mate",\n', '   "finger": "sensor",\n'), killers=("test_library.",)),
    m("S/xarm-pad-notice", "2026-11-17 xArm grey pad", "NOTICE.md without the drawn pads' credit (the project's own drawing over UFACTORY's pad, "
      "unnamed)",
      ("web/library/NOTICE.md", "`bodies/ufactory-xarm/drawn-pad-sensor.stl` and\n`bodies/ufactory-xarm/drawn-pad-mate.stl` are not from the upstream model,\n",
       "These are not from the upstream model,\n"), killers=("test_library.",)),
)
MUTANTS += XARM_GREY_PAD

# The Rainbow RB-Y1 (the user's request of 2026-11-17, "AgileX Piper；ALOHA 2 夹爪；Galaxea R1 Lite；OpenArm（Enactic）；Rainbow
# RB-Y1；Seeed reBot DevArm；xarm原装夹爪；还有一个unitree的三爪也可以加上去；这些先并行开始做"): its card the grippers' last, its
# face the pad's without the top strip under the gripper's rail block, its scene the 1.2 gripper whole (the lead's decision
# of 2026-11-17: the v1.3 model's gripper stands much shorter than Rainbow Robotics' drawing; the mate turned, the near
# finger see-through, the approach its pad's tip's way), and its makers' names among NOTICE.md's trademarks.  Each killed
# alone by test_library on a scratch copy.  Retired with the v1.3 gripper (2026-11-17): S/rby1-ring-uncredited and
# S/rby1-ring-unsized, of the top ring the project drew where that gripper was open (EE_BODY closes its own top).
RBY1_SCENE = "web/library/scenes/rainbow-rby1.json"
RBY1_NOTICE_SOURCE = "the 1.2 model's gripper (`assets/EE_BODY.obj`, in `rby1m_1.2.xml`)"
RAINBOW_RBY1 = (
    m("S/rby1-strip-selected", "2026-11-17 Rainbow RB-Y1", "parts.json: the RB-Y1 pad's top strip selected again (the boards on the face within 3 mm "
      "of the gripper's rail block: the rules' clearance broken)",
      (PARTS_JSON, '       "seed_facet": 38\n      },\n      {\n       "facets": [\n        34,\n        35\n       ],\n       "mode": "subtract",\n'
                   '       "op": "facets"\n      }\n', '       "seed_facet": 38\n      }\n'), killers=("test_library.",)),
    m("S/rby1-card-not-last", "2026-11-17 Rainbow RB-Y1", "parts.json: the RB-Y1's card before the xArm Gripper's (not after it, "
      "where the merge of 2026-11-17 puts it in the grid)",
      (PARTS_JSON, '  "ufactory-xarm",\n  "rainbow-rby1"', '  "rainbow-rby1",\n  "ufactory-xarm"'), killers=("test_library.",)),
    m("S/rby1-mate-mirrored", "2026-11-17 Rainbow RB-Y1", "the RB-Y1's scene: the mate called a mirror (it is ee_finger_r1 turned: "
      "its kind not its matrix's determinant's sign)",
      (RBY1_SCENE, '"kind": "turned"', '"kind": "mirror"'), killers=("test_library.",)),
    m("S/rby1-near-solid", "2026-11-17 Rainbow RB-Y1", "the RB-Y1's scene: the near finger solid (the user's decision of 2026-11-06: see-through "
      "on every gripper)",
      (RBY1_SCENE, ' "see_through": [\n  "mate"\n ],\n', ' "see_through": [],\n'), killers=("test_library.",)),
    m("S/rby1-approach-flipped", "2026-11-17 Rainbow RB-Y1", "the RB-Y1's scene: the approach toward the gripper's housing, not the pad's tip (the "
      "gripper upside down at the homes)",
      (RBY1_SCENE, ' "approach": [\n  0.0,\n  0.0,\n  -1.0\n ],\n', ' "approach": [\n  0.0,\n  0.0,\n  1.0\n ],\n'), killers=("test_library.",)),
    m("S/rby1-trademark", "2026-11-17 Rainbow RB-Y1", "NOTICE.md: Rainbow Robotics and RB-Y1 not among the trademarks",
      ("web/library/NOTICE.md", 'Rainbow Robotics,\nRB-Y1,', 'RB-Y1,'), ("web/library/NOTICE.md", 'RB-Y1, reBot,', 'reBot,'), killers=("test_library.",)),
    # The review of 2026-11-17 (sound-with-fixes): the pad black as the photos show it, the photos not called a version's
    # gripper, the files' source the menagerie's bef9f83 (not rby1-sdk).
    m("S/rby1-pad-grey", "2026-11-17 Rainbow RB-Y1 review", "the RB-Y1's scene: the pad the model's light grey again (every maker photo shows "
      "the fingers black, their inner faces too)",
      (RBY1_SCENE, '"color": "#232325"', '"color": "#a6a8aa"'), killers=("test_library.",)),
    m("S/rby1-photos-v1.3", "2026-11-17 Rainbow RB-Y1 review", "the RB-Y1's scene: its look said to be after photos of the RB-Y1 v1.3 (no "
      "photo says which gripper it shows)",
      (RBY1_SCENE, "photos of the RB-Y1 (its product page", "photos of the RB-Y1 v1.3 (its product page"), killers=("test_library.",)),
    m("S/rby1-sdk-provenance", "2026-11-17 Rainbow RB-Y1 review", "NOTICE.md: the RB-Y1's meshes said to be derived from rby1-sdk "
      "again (they came to the menagerie at bef9f83)",
      ("web/library/NOTICE.md", "its 1.2 files came to the menagerie at `bef9f83`", "derived from Rainbow Robotics' `rby1-sdk`"),
      killers=("test_library.",)),
    # The 1.2 gripper (the lead's decision of 2026-11-17): the model's own gripper, its placement and its sources, no ring.
    m("S/rby1-mate-unturned", "2026-11-17 Rainbow RB-Y1 1.2 gripper", "the RB-Y1's scene: the mate unturned, as the 1.2 model leaves "
      "ee_finger_r2's frame (its pad facing away from the sensor finger's)",
      (RBY1_SCENE, ' "mate": {\n  "kind": "turned",\n  "matrix": [\n   [\n    -1.0,\n    0.0,\n    0.0,\n    -106.0\n   ],\n   [\n    0.0,\n    -1.0,\n',
       ' "mate": {\n  "kind": "turned",\n  "matrix": [\n   [\n    1.0,\n    0.0,\n    0.0,\n    -106.0\n   ],\n   [\n    0.0,\n    1.0,\n'),
      killers=("test_library.",)),
    m("S/rby1-housing-low", "2026-11-17 Rainbow RB-Y1 1.2 gripper", "the RB-Y1's scene: the gripper 20 mm lower than EE_BODY_R places it "
      "(its rail block through the pads' roots)",
      (RBY1_SCENE, "     1.0,\n     74.0\n", "     1.0,\n     54.0\n"), killers=("test_library.",)),
    m("S/rby1-about-v1.3", "2026-11-17 Rainbow RB-Y1 1.2 gripper", "the RB-Y1's scene: its about naming the v1.3 model's file where the "
      "1.2 model's gripper is drawn",
      (RBY1_SCENE, "rainbow_robotics_rby1/rby1m_1.2.xml (Apache-2.0", "rainbow_robotics_rby1/rby1m_1.3.xml (Apache-2.0"), killers=("test_library.",)),
    m("S/rby1-notice-v1.3", "2026-11-17 Rainbow RB-Y1 1.2 gripper", "NOTICE.md: the RB-Y1's source the v1.3 gripper EE_GR_TF again "
      "(the bodies are EE_BODY's)",
      ("web/library/NOTICE.md", RBY1_NOTICE_SOURCE, "the v1.3 model's gripper (`assets/EE_GR_TF.obj`)"), killers=("test_library.",)),
    m("S/rby1-ring-again", "2026-11-17 Rainbow RB-Y1 1.2 gripper", "the RB-Y1's look file: the project's top ring drawn again (EE_BODY "
      "closes its own top)",
      ("tools/library_looks/rainbow-rby1.json", ' "part_look": "rubber-black",\n',
       ' "part_look": "rubber-black",\n "drawn": [{"name": "top-ring", "look": "anodized-black", "draw": [{"cylinder": {"from": [-53, 0, 74], '
       '"to": [-53, 0, 89], "radius": 44, "segments": 64}}], "finger": null}],\n'), killers=("test_library.",)),
)
MUTANTS += RAINBOW_RBY1


# The OpenArm (2026-11-17, the user's request of that day: the grippers' eighth card, Enactic's OpenArm v1 gripper from
# its open model): each killed alone by test_library on a scratch copy.
OPENARM_SCENE = "web/library/scenes/enactic-openarm.json"
OPENARM = (
    m("O/openarm-trademarks", "2026-11-17 OpenArm", "NOTICE.md's trademarks without the OpenArm's maker and name (Enactic, OpenArm)",
      ("web/library/NOTICE.md", 'Enactic, Feetech,', 'Feetech,'), ("web/library/NOTICE.md", 'OpenArm, PiPER,', 'PiPER,'),
      killers=("test_library.",)),
    m("O/openarm-licence-row", "2026-11-17 OpenArm", "a body of openarm_description's tabled under HandUMI's licence text (not Enactic's)",
      ("web/library/NOTICE.md", "Apache-2.0, Enactic, Inc., `licenses/openarm_description.txt` | modified: the guide's carriage block",
       "Apache-2.0, BrikHMP18 (HandUMI), `licenses/handumi-hw.txt` | modified: the guide's carriage block"),
      killers=("test_library.",)),
    m("O/openarm-mirrored", "2026-11-17 OpenArm", "the OpenArm's other finger called the mirror image (its matrix a turn: the URDF's right finger is "
      "the same finger turned)",
      (OPENARM_SCENE, '"kind": "turned"', '"kind": "mirror"'), killers=("test_library.",)),
    m("O/openarm-half-open", "2026-11-17 OpenArm", "the OpenArm's jaws drawn short of full opening (40 of finger_joint1/2's 44 mm)",
      (OPENARM_SCENE, '"q_mm": 44.0', '"q_mm": 40.0'), killers=("test_library.",)),
    m("O/openarm-near-solid", "2026-11-17 OpenArm", "the OpenArm's near finger solid (the user's rule of 2026-11-06: the near finger see-through on "
      "every gripper)",
      (OPENARM_SCENE, '"see_through": [\n  "mate"\n ],', '"see_through": [],'), killers=("test_library.",)),
)
MUTANTS += OPENARM
# The review of the OpenArm (2026-11-17, fixed the same day): the card titled "OpenArm 1.0" (Enactic's name for it since
# OpenArm 2.0, whose gripper is another), the scene's about saying which gripper it draws and naming the looks' photo as
# openarm.dev's og:image (its hero is OpenArm 2.0's), the replica credited to Enactic's finger beside HandUMI.  Each
# killed alone by test_library on a scratch copy.  The scene builder's Collada reader refusing another unit or up axis
# (dae_frame()) is held by test_library's test_the_collada_reader_takes_only_metres_and_z_up; its mutants are out of
# the catalogue (the builder is private, and the public copy's CI runs --check), each killed alone on a scratch copy.
OPENARM_REVIEW = (
    m("O/openarm-title-unversioned", "2026-11-17 OpenArm review", "the OpenArm's card titled 'OpenArm' (Enactic's current OpenArm is 2.0, "
      "another gripper; the card draws 1.0's)",
      (PARTS_JSON, '   "title": "OpenArm 1.0",\n', '   "title": "OpenArm",\n'), killers=("test_library.",)),
    m("O/openarm-about-unversioned", "2026-11-17 OpenArm review", "the OpenArm's scene's about not saying it draws OpenArm 1.0's "
      "parallel_link gripper, not 2.0's pinch_gripper",
      (OPENARM_SCENE, "\"about\": \"OpenArm 1.0's parallel gripper (openarm_description's parallel_link end effector, the v1.0 arm's; "
                      "OpenArm 2.0's gripper is another, its pinch_gripper, not drawn here) at full opening",
       "\"about\": \"OpenArm v1 parallel gripper at full opening"), killers=("test_library.",)),
    m("O/openarm-hero-photo", "2026-11-17 OpenArm review", "the OpenArm's looks said drawn after openarm.dev's hero photo (it "
      "introduces OpenArm 2.0), not its og:image of the OpenArm 1.0",
      (OPENARM_SCENE, "openarm.dev's social-preview photo (its og:image, ogp.webp) of the bimanual OpenArm 1.0",
       "openarm.dev's hero photo of the bimanual OpenArm"), killers=("test_library.",)),
    m("O/openarm-finger-uncredited", "2026-11-17 OpenArm review", "NOTICE.md's row of the OpenArm's mesh crediting HandUMI alone (the "
      "replica is Enactic's finger.dae surface, Apache-2.0)",
      ("web/library/NOTICE.md", "`licenses/handumi-hw.txt`; the surface of Enactic's finger (openarm_description `81fe647`, `finger.dae`; "
                                "Apache-2.0, Enactic, Inc., `licenses/openarm_description.txt`) | unchanged |",
       "`licenses/handumi-hw.txt` | unchanged |"), killers=("test_library.",)),
    m("O/openarm-holder-uncredited", "2026-11-17 OpenArm review", "parts.json's OpenArm licence holder HandUMI alone (not after Enactic's "
      "finger)",
      (PARTS_JSON, '"holder": "BrikHMP18 (HandUMI hardware), after Enactic, Inc.\'s OpenArm 1.0 finger",',
       '"holder": "BrikHMP18 (HandUMI hardware)",'), killers=("test_library.",)),
)
MUTANTS += OPENARM_REVIEW
# The user's correction of 2026-11-17 ("openarm你选的面不对，我们可以只选取finger tip那个小圆弧三角的部分"): the OpenArm's
# sensor on the small flat rounded pad at its fingertip alone, its tails across the pad's root edge toward the mount, at
# 1 to 2.5 mm (3 mm leaves 3 rows on the pad's 11 mm).  Each killed alone by test_library on a scratch copy.
OPENARM_TIP = (
    m("O/openarm-face-cradle", "2026-11-17 OpenArm tip", "the OpenArm's face grown from the cradle again (seed 1509: the first build's "
      "curved face, not the fingertip pad)",
      (PARTS_JSON, '"seed_facet": 347', '"seed_facet": 1509'), killers=("test_library.",)),
    m("O/openarm-base-tip", "2026-11-17 OpenArm tip", "the OpenArm's base at the pad's rounded end (its tails out past the fingertip, not "
      "toward the mount)",
      (PARTS_JSON, "      58.82,\n", "      70,\n"), killers=("test_library.",)),
    m("O/openarm-3mm", "2026-11-17 OpenArm tip", "the OpenArm's coarsest pitch 3 mm again (3 rows of 14 taxels on the pad's 11 mm)",
      (PARTS_JSON, '     "pitch_mm": 2.5\n    }\n   ]\n  },\n  "franka-hand": {', '     "pitch_mm": 3\n    }\n   ]\n  },\n  "franka-hand": {'),
      killers=("test_library.",)),
)
MUTANTS += OPENARM_TIP

# The YUBI Gripper (the user's words of 2026-11-17, of the downloaded pad: "这个同样也只做fingertip的三角；名字不要叫genealist,
# 感觉是 yubi"): its card named YUBI, its sensor on the fingertip's face alone, CERN-OHL-W-2.0 its open licence, its rotary
# fingers drawn open short of their limit with the other finger the mirror image, NOTICE.md's terms of that licence (each
# changed body dated, the licence named for the changed files), the drawn shapes credited, the names among the
# trademarks, the licence text as published.  Each killed alone by test_library on a scratch copy.
YUBI_SCENE = "web/library/scenes/yubi-gripper.json"
YUBI_NOTICE = "web/library/NOTICE.md"
YUBI = (
    m("S/yubi-generalist", "2026-11-17 YUBI Gripper", "parts.json: the YUBI card titled Generalist again (the name the user turned down)",
      (PARTS_JSON, '"title": "YUBI Gripper",', '"title": "Generalist gripper",'), killers=("test_library.",)),
    m("S/yubi-face-whole-pad", "2026-11-17 YUBI Gripper", "parts.json: the YUBI sensor grown from the pad's arch between its screws (the earlier "
      "card's face), not the fingertip's triangle",
      (PARTS_JSON, '"seed_facet": 101', '"seed_facet": 445'), killers=("test_library.",)),
    m("S/yubi-licence-apache", "2026-11-17 YUBI Gripper", "parts.json: the YUBI pad's licence said Apache-2.0 (yubi-hw's is CERN-OHL-W-2.0)",
      (PARTS_JSON, '"spdx": "CERN-OHL-W-2.0",', '"spdx": "Apache-2.0",'), killers=("test_library.",)),
    m("S/yubi-licence-closed", "2026-11-17 YUBI Gripper", "library_write: CERN-OHL-W-2.0 no open licence (the YUBI bodies' rows refused)",
      (LIBRARY_WRITE, 'OPEN_LICENCES = ("Apache-2.0", "MIT", "BSD-3-Clause", "BSD-2-Clause", "CERN-OHL-W-2.0")\n',
       'OPEN_LICENCES = ("Apache-2.0", "MIT", "BSD-3-Clause", "BSD-2-Clause")\n'), killers=("test_library.",)),
    m("S/yubi-fully-open", "2026-11-17 YUBI Gripper", "the YUBI scene said open to its parts' limit (drawn at 11 of the 38.5 degrees they allow)",
      (YUBI_SCENE, '  "q_mm": 32.409,\n', '  "q_mm": 80.812,\n'), killers=("test_library.",)),
    m("S/yubi-mate-turned", "2026-11-17 YUBI Gripper", "the YUBI scene's mate called turned (its matrix a mirror: the same board drawn where the "
      "mirror-image board is)",
      (YUBI_SCENE, '  "kind": "mirror",\n', '  "kind": "turned",\n'), killers=("test_library.",)),
    m("S/yubi-note-undated", "2026-11-17 YUBI Gripper", "NOTICE.md: a changed YUBI body's note without the date of its change (CERN-OHL-W-2.0 "
      "section 3.3(b))",
      (YUBI_NOTICE, "mm of the upstream one both ways, written from ASCII as a binary STL, changed\nby the FlexiTac-Gen project on 2026-11-17.\n\n"
       "`bodies/yubi-gripper/bracket-dynamixel.stl`", "mm of the upstream one both ways, written from ASCII as a binary STL, changed\nby the "
       "FlexiTac-Gen project in 2026.\n\n`bodies/yubi-gripper/bracket-dynamixel.stl`"), killers=("test_library.",)),
    m("S/yubi-terms-unsaid", "2026-11-17 YUBI Gripper", "NOTICE.md: the YUBI bodies no longer said to be licensed under CERN-OHL-W-2.0 (section "
      "3.3(d)), not the repository's Apache License 2.0",
      (YUBI_NOTICE, "  licence's words, licensed under CERN-OHL-W-2.0 as its section 3.3(d)\n  requires, not under this repository's Apache License 2.0; their notes",
       "  licence's words; their notes"), killers=("test_library.",)),
    m("S/yubi-drawn-uncredited", "2026-11-17 YUBI Gripper", "NOTICE.md: the YUBI's drawn servo no more credited as the project's own drawing",
      (YUBI_NOTICE, "`bodies/yubi-gripper/drawn-servo.stl`, `drawn-camera-board.stl`,", "`drawn-camera-board.stl`,"), killers=("test_library.",)),
    m("S/yubi-trademark", "2026-11-17 YUBI Gripper", "NOTICE.md: YUBI, Toyota, DYNAMIXEL and ROBOTIS left out of the trademarks",
      (YUBI_NOTICE, ', YUBI)', ')'), (YUBI_NOTICE, 'Toyota, Trossen,', 'Trossen,'), (YUBI_NOTICE, "(DYNAMIXEL, ROBOTIS, ELP)", "(ELP)"),
      killers=("test_library.",)),
    m("S/yubi-licence-text", "2026-11-17 YUBI Gripper", "licenses/yubi-hw.txt not yubi-hw's LICENSE as published (its copyright line changed)",
      ("web/library/licenses/yubi-hw.txt", "Copyright 2026 Toyota Motor Corporation\n", "Copyright Toyota\n"), killers=("test_library.",)),
    # Its review (2026-11-17): the near finger's sensor read as a face (the least opening every pitch's rules allow), the
    # page's line in a visitor's words, the bodies' section saying it is not fully open, ELP among the trademarks.
    m("S/yubi-near-edge-on", "2026-11-17 YUBI review", "the YUBI scene's approach back at 16 degrees open (the near finger's sensor seen 3.2 "
      "degrees off edge-on at the Exploded home, a line)",
      (YUBI_SCENE, "  -0.9816271834499208,\n  0.0,\n  -0.1908089953649345\n", "  -0.9612616959415791,\n  0.0,\n  -0.27563735580562976\n"),
      killers=("test_library.",)),
    m("S/yubi-finger-code", "2026-11-17 YUBI review", "parts.json: the YUBI page's line the maker's file code again (finger pad (t30))",
      (PARTS_JSON, '  "yubi-gripper": {\n   "finger": "gripper finger pad",', '  "yubi-gripper": {\n   "finger": "finger pad (t30)",'),
      killers=("test_library.",)),
    m("S/yubi-said-full-open", "2026-11-17 YUBI review", "NOTICE.md: the bodies' section says every gripper drawn at full opening, the YUBI "
      "Gripper's exception left out",
      (YUBI_NOTICE, "degrees and the YUBI Gripper's\nrotary fingers as far as its near sensor reads as a face, as their scenes\nsay;",
       "degrees, as its scene says;"), killers=("test_library.",)),
    m("S/yubi-elp", "2026-11-17 YUBI review", "NOTICE.md: ELP, whose camera the project drew, left out of the trademarks",
      (YUBI_NOTICE, "(DYNAMIXEL, ROBOTIS, ELP)", "(DYNAMIXEL, ROBOTIS)"), killers=("test_library.",)),
)
MUTANTS += YUBI

# The hands' one mechanism (the user's requests of 2026-11-17, a sensor on every finger): a hand's further fingers (a
# scene's extra_fingers, the stage's still stacks on them) and a scene's own card override (checks: card_min_px within
# CHECKS_OVERRIDE_BOUNDS, the writer's and the shots tool's scene_checks()), each killed alone by test_library on a
# scratch copy.  They came with the Unitree Dex3-1's line (their ids keep its name; S/dex3-stage-own-tip re-anchored at
# the three hands' merge on the stage's line that leaves a further finger's own links out too) and, at that merge, the
# Allegro Hand's line (the frame and the still stacks, and the page's border checks its review added).  The Allegro Hand
# and the Unitree Dex3-1 were removed at the user's word of 2026-11-17 (their scene builders in git history at bff728c):
# the mechanism's mutants are one group here, killed with the LEAP Hand alone, and the two groups of those hands were
# retired, with each mutant of theirs whose edit was the removed hands' own text: S/dex3-scene-two-fingers (the Dex3-1's
# scene), S/allegro-links-not-own, S/allegro-thumb-solid and S/allegro-thumb-base-ghosted (the Allegro Hand's scene) and
# S/allegro-border-pieces (its border in parts.json).  The Unitree Dex3-1 is back since the user's word of 2026-11-18
# (dex3() restored from bff728c): its group is UNITREE_DEX3 below, S/dex3-scene-two-fingers re-anchored there on its
# restored scene; this group stays the mechanism's.
HAND_MECHANISM = (
    m("S/dex3-extra-unchecked", "2026-11-17 unitree dex3", "the writer: a scene's extra_fingers taken unchecked (any list, any matrix, any kind)",
      (LIBRARY_WRITE, '    if "extra_fingers" in document:\n        extra = document["extra_fingers"]\n',
       '    if False:\n        extra = document["extra_fingers"]\n'), killers=("test_library.",)),
    m("S/dex3-extra-kind", "2026-11-17 unitree dex3", "the writer: an extra finger's kind not held to its matrix's determinant (a mirror-image board "
      "called the same board)",
      (LIBRARY_WRITE, '                elif finger["kind"] != ("turned" if determinant(finger["matrix"]) > 0 else "mirror"):\n',
       '                elif False:\n'), killers=("test_library.",)),
    m("S/dex3-checks-unbounded", "2026-11-17 unitree dex3", "the writer: a scene's checks override unbounded (any key, any number: card_min_px 0 taken)",
      (LIBRARY_WRITE, '    checks = document.get("checks")\n    if "checks" in overrides and not', '    checks = document.get("checks")\n    if False and not'),
      killers=("test_library.",)),
    m("S/dex3-checks-ignored", "2026-11-17 unitree dex3", "scene_checks(): the scene's override ignored (the hand's committed pictures refused, card_px 14 "
      "under the rules' 20)",
      (LIBRARY_WRITE, "        checks.update({key: value for key, value in own.items() if key in CHECKS_OVERRIDE_BOUNDS})\n", "        pass\n"),
      killers=("test_library.",)),
    m("S/dex3-checks-any-key", "2026-11-17 unitree dex3", "scene_checks(): every key of a scene's checks taken over the rules' (clearance_min_mm 0 "
      "loosening a rule the override may not name)",
      (LIBRARY_WRITE, "        checks.update({key: value for key, value in own.items() if key in CHECKS_OVERRIDE_BOUNDS})\n", "        checks.update(own)\n"),
      killers=("test_library.",)),
    m("S/dex3-shots-rules-only", "2026-11-17 unitree dex3", "library_shots.py: a shoot held to the rules' checks alone (the hand's sensors refused "
      "where the writer takes them)",
      (LIBRARY_SHOTS_TOOL, 'broken = rule_breaches(drawn["stage"], library_write.scene_checks(rules, scene.get("checks")), scene["see_through"],',
       'broken = rule_breaches(drawn["stage"], rules.get("checks") or {}, scene["see_through"],'), killers=("test_library.",)),
    m("S/dex3-stage-no-extras", "2026-11-17 unitree dex3", "library_stage.js: a scene's further fingers never drawn (the LEAP Hand's middle and ring "
      "fingertips and their sensors gone)",
      (LIBRARY_STAGE, "      const extras = (data.extra_fingers || []).map(finger => Pmm.clone().multiply(m4(finger.matrix)).multiply(Pmm.clone().invert()));\n",
       "      const extras = [];\n"), killers=("test_library.",)),
    m("S/dex3-stage-extras-unmeasured", "2026-11-17 unitree dex3", "library_stage.js: the further fingers' stacks never measured (the exploded stack "
      "held apart from the thumb's alone)",
      (LIBRARY_STAGE, "      const copies = [[\"stack2\", mate], ...state.info.extras.map((extra, k) => [`stack${k + 3}`, extra])];\n",
       "      const copies = [[\"stack2\", mate]];\n"), killers=("test_library.",)),
    # The review of 2026-11-17 (sound-with-fixes): the checks override in a hand's scene alone, and each further stack
    # measured (its top FPC's seen share, extra_seen, held to near_seen_min; its clearance to all but its own fingertip).
    m("S/dex3-checks-any-scene", "2026-11-17 unitree dex3 review", "the writer: a two-finger gripper's scene taking the checks override (the card rule "
      "loosened on a gripper with no further finger)",
      (LIBRARY_WRITE, '    elif "checks" in overrides and "extra_fingers" not in document:\n', "    elif False:\n"), killers=("test_library.",)),
    m("S/dex3-extra-seen-unchecked", "2026-11-17 unitree dex3 review", "the writer: a hand's extra_seen never held to near_seen_min (a further stack "
      "hidden taken)",
      (LIBRARY_WRITE, '    if extras:\n        rules.append(("extra_seen", ', '    if False:\n        rules.append(("extra_seen", '), killers=("test_library.",)),
    m("S/dex3-staging-two-finger", "2026-11-17 unitree dex3 review", "the writer: a hand's record checked as a two-finger gripper's (its extra_seen "
      "refused as an unknown number, its rule never held)",
      (LIBRARY_WRITE, '        extras = len(document["extra_fingers"]) if isinstance(document.get("extra_fingers"), list) else 0\n',
       "        extras = 0\n"), killers=("test_library.",)),
    m("S/dex3-shots-no-extras", "2026-11-17 unitree dex3 review", "library_shots.py: a hand's shoot checked as a two-finger gripper's (its extra_seen "
      "refused, the writer taking it)",
      (LIBRARY_SHOTS_TOOL, 'rules.get("explode_stacks"), scene["extras"])', 'rules.get("explode_stacks"))'), killers=("test_library.",)),
    m("S/dex3-stage-own-tip", "2026-11-17 unitree dex3 review", "library_stage.js: a further stack's clearance measured to its own fingertip too "
      "(under 1 mm on every hand: every hand refused)",
      (LIBRARY_STAGE, "if (item !== own && item.extra !== k + 1) worldTriangles(item.positions, item.index, item.matrix, list);",
       "if (item.extra !== k + 1) worldTriangles(item.positions, item.index, item.matrix, list);"), killers=("test_library.",)),
    m("S/dex3-stage-extra-unseen", "2026-11-17 unitree dex3 review", "library_stage.js: a further stack's top FPC not measured in Assembled (a hand "
      "hiding its middle fingertip's sensor there taken)",
      (LIBRARY_STAGE, "              && !(further.has(label) && key === `${label}.top`)) continue;", "              ) continue;"), killers=("test_library.",)),
    m("S/dex3-stage-no-extra-seen", "2026-11-17 unitree dex3 review", "library_stage.js: a hand's numbers without extra_seen (its further stacks' "
      "seen share never recorded)",
      (LIBRARY_STAGE, "    ...(further.length ? {extra_seen: r3(Math.min(...MODES.flatMap(mode => further.map(label => measures.cover[mode][`${label}.top`].visible))))} : {})};",
       "    };"), killers=("test_library.",)),
    # The Allegro Hand's line's (2026-11-17): the further fingers framed and their stacks still, and the page's border
    # checks its review added (test_every_border_is_one_the_page_fits, on the AgileX Piper's border since the removal).
    # S/allegro-bsd2-closed (BSD-2-Clause dropped from OPEN_LICENCES) retired at the verification of the merge of
    # 2026-11-17: on the one tuple it is R/robotiq-bsd2-closed's edit.
    m("S/allegro-stage-unframed", "2026-11-17 Allegro Hand", "library_stage.js: the further fingers' parts out of the homes' frame (a hand's further "
      "fingers cut by the picture's edge; re-anchored on extra_fingers at the hands' merge)",
      (LIBRARY_STAGE, "        for (const extra of extras) sample(positions, extra.clone().multiply(P), 3000, points);\n", ""),
      killers=("test_library.",)),
    m("S/allegro-stage-exploding", "2026-11-17 Allegro Hand", "library_stage.js: the further fingers' stacks on the exploding sheets' geometry (every "
      "finger's sensor flying off its face in Exploded; re-anchored on extra_fingers at the hands' merge)",
      (LIBRARY_STAGE, "group: stackCopy(extra, true), inverse:", "group: stackCopy(extra, false), inverse:"), killers=("test_library.",)),
    m("S/allegro-border-clockwise", "2026-11-17 Allegro Hand", "the writer: a clockwise border composed (surface/border.py fits it; the page's runFit "
      "refuses it, Not fitted: E_CLIENT_BORDER, no sensor built at gen.html?part=<id>)",
      (LIBRARY_WRITE, "    if area < 0:\n", "    if False:\n"), killers=("test_library.",)),
    m("S/allegro-border-uncomposed", "2026-11-17 Allegro Hand", "the writer: compose() sends a border the page refuses (border_problem() unread)",
      (LIBRARY_WRITE, '        if problem:\n            raise LibraryError(f"border: {problem}")\n', '        if False:\n            raise LibraryError(f"border: {problem}")\n'),
      killers=("test_library.",)),
    m("S/allegro-border-exit", "2026-11-17 Allegro Hand", "the writer: a border with no edge of the page's 3 mm exit composed (runFit: the tails have no exit)",
      (LIBRARY_WRITE, "    if max(lengths) < BORDER_EXIT_MIN_MM:\n", "    if False:\n"), killers=("test_library.",)),
)
MUTANTS += HAND_MECHANISM


# The LEAP Hand (the user's request of 2026-11-17 and words of that day, "先把这几个做出来，看看每个手指都做出来的效果怎么样": a
# dexterous hand with a sensor on every finger; fpc-int-n-leap-hand): a scene's optional extra_fingers (the writer's
# check, the stage drawing each further fingertip opaque with a still stack), the hand's fingertip pad grown exactly flat
# (theta_c 1 degree: symmetric, every sensor centred), its thumb see-through, and the writer's recipe-key check passing
# menagerie's leap_hand/ folder.  Since the review that day the hand's extra_fingers are the Unitree Dex3-1 line's (one
# mechanism: each further stack measured, extra_seen and its clearance; a hand's checks override), the hand at the
# grippers' homes with card_min_px 14 (its middle and ring spread), each further finger owning its links (a body's
# finger "extra<k>"), its part the white fingertip alone.  Its copies of that line's mutants (the same patches) dropped
# at the hands' merge of 2026-11-17: the one set is HAND_MECHANISM's.  Each killed alone by test_library
# on a scratch copy.
SCENE_LEAP = "web/library/scenes/leap-hand.json"
LEAP_HAND = (
    m("S/leap-extra-optional", "2026-11-17 LEAP Hand", "extra_fingers not a key a scene may have (the LEAP Hand's scene refused, the hand "
      "undrawable)",
      (LIBRARY_WRITE, 'SCENE_OPTIONAL = ("camera", "explode", "looks", "part_look", "smooth_deg", "extra_fingers", "checks")\n',
       'SCENE_OPTIONAL = ("camera", "explode", "looks", "part_look", "smooth_deg", "checks")\n'), killers=("test_library.",)),
    m("S/leap-extra-ghosted", "2026-11-17 LEAP Hand", "the stage drawing the further fingertips as the mate's (see-through with the thumb, "
      "the rule's opaque fingers ghosted)",
      (LIBRARY_STAGE, "        extraPart.userData.finger = null;\n", '        extraPart.userData.finger = "mate";\n'), killers=("test_library.",)),
    m("S/leap-extra-bare", "2026-11-17 LEAP Hand", "the stage drawing no stack on the further fingertips (a sensor on two fingers of four)",
      (LIBRARY_STAGE, "const others = state.info.extras.map(extra => ({group: stackCopy(extra, true), inverse: extra.clone().invert()}));",
       "const others = [];"), killers=("test_library.",)),
    m("S/leap-extra-unmeasured", "2026-11-17 LEAP Hand", "the measures leaving the further fingertips out (a fingertip hiding the exploded "
      "stack would pass opaque_max)",
      (LIBRARY_STAGE, "      roles.body.push(...extraParts);\n", ""), killers=("test_library.",)),
    m("S/leap-pad-flat4", "2026-11-17 LEAP Hand", "the hand's pad grown with the flat preset's 4 degrees (a sliver of one curved side taken, "
      "the face 0.11 mm off its mirror image, the sensors no longer centred)",
      (PARTS_JSON, '       "theta_c_deg": 1\n', '       "theta_c_deg": 4\n'), killers=("test_library.",)),
    m("S/leap-thumb-solid", "2026-11-17 LEAP Hand", "the thumb drawn solid (its pad faces away from the grippers' homes: its sensor hidden)",
      (SCENE_LEAP, ' "see_through": [\n  "mate"\n ]', ' "see_through": []'), killers=("test_library.",)),
    # S/leap-key-folder (the recipe-key check refusing an upstream model's folder again) retired at the verification of
    # the merge of 2026-11-17: on the one regex it is S/piper-key-folder's edit.
    # The review of 2026-11-17 (sound-with-fixes): the hand at the grippers' homes, its card's override, its part the
    # white fingertip alone, the further stacks measured (the Dex3-1 line's mechanism).
    m("S/leap-own-camera", "2026-11-17 LEAP Hand review", "the hand's scene with its own camera again (45 degrees off the pad: its card out of "
      "line with the grippers', the user's rule of 2026-11-16)",
      (SCENE_LEAP, ' "checks": {\n', ' "camera": {\n  "exploded": {\n   "tilt_deg": 45\n  }\n },\n "checks": {\n'), killers=("test_library.",)),
    m("S/leap-part-cut", "2026-11-17 LEAP Hand review", "the part's change said as the cut at the flange's plane again (the part that took the "
      "link's six posts along, 2167 facets)",
      (PARTS_JSON, "distal.obj's object fingertip_W (the white fingertip) alone, m to mm, binary STL",
       "cut from distal.obj at its flange (y >= 13.386 mm of its file), m to mm, binary STL"), killers=("test_library.",)),
    m("S/leap-extra-own-links", "2026-11-17 LEAP Hand review", "library_stage.js: a further stack held apart from its own finger's links too "
      "(2.7 mm from its own distal link: every hand whose fingertip sits on a link refused)",
      (LIBRARY_STAGE, "if (item !== own && item.extra !== k + 1) worldTriangles(", "if (item !== own) worldTriangles("), killers=("test_library.",)),
    m("S/leap-extra-finger-any", "2026-11-17 LEAP Hand review", "the writer: a body's finger extra<k> taken past the scene's further fingers "
      "(a body owned by a finger the scene does not have)",
      (LIBRARY_WRITE, '    owners = FINGERS + tuple(f"extra{k}" for k in range(1, extras + 1))\n',
       '    owners = FINGERS + tuple(f"extra{k}" for k in range(0, extras + 2))\n'),
      killers=("test_library.",)),
)
MUTANTS += LEAP_HAND

# The Unitree Dex3-1 back in the Library (the user's word of 2026-11-18, "挺好的，这样你就可以把dex3加回去", after the
# gently curved faces of 2026-11-17): its fits made as the page makes them on its doubly curved dome (the stretch
# selection of a click, the request at the select's own 1 %: library_write.page_options(curved=True), part_options,
# stretch_problem, the job composing it), its scene the restored builder's (a sensor on its three fingertips, the middle
# one its further finger, the card's override 19 px), its notice and its trademark.  The group of its first line
# (2026-11-17) was the hands' mechanism's, HAND_MECHANISM since the hands' removal; S/dex3-scene-two-fingers, retired
# with the hand, is re-anchored here on the restored scene; the curved request composed at 0.3 % is CURVED's
# S/library-curved-unchecked (re-anchored the same day).  Each killed alone by test_library on a scratch copy.
DEX3_SCENE = "web/library/scenes/unitree-dex3.json"
UNITREE_DEX3 = (
    m("S/dex3-scene-two-fingers", "2026-11-17 unitree dex3", "scenes/unitree-dex3.json: the middle fingertip gone (a sensor on two fingers of the three)",
      (DEX3_SCENE, ' "extra_fingers": [\n', ' "extra_fingers_": [\n'), killers=("test_library.",)),
    m("S/dex3-curved-everywhere", "2026-11-18 dex3 back", "the writer: every face's request at the curved 1 % (the 98 others no longer the "
      "page's requests)",
      (LIBRARY_WRITE, "    return curved if curved_face(selection, mesh) is not None else flat\n", "    return curved\n"), killers=("test_library.",)),
    m("S/dex3-curved-options-flat", "2026-11-18 dex3 back", "page_options(curved=True): the strain limit's data-flat number kept (the curved "
      "request at 0.3 %)",
      (LIBRARY_WRITE, '    return {key: control["default"] if curved else control.get("flat", control["default"]) for key, control in found.items()\n',
       '    return {key: control.get("flat", control["default"]) for key, control in found.items()\n'), killers=("test_library.",)),
    m("S/dex3-job-flat", "2026-11-18 dex3 back", "the writer's job: every request composed at data-flat's 0.3 %, the selection never read "
      "(the Dex3-1's fits not the page's)",
      (LIBRARY_WRITE, "    request = compose(part, variant, part_options(part, data, flat, curved))\n",
       "    request = compose(part, variant, flat)\n"), killers=("test_library.",)),
    m("S/dex3-stretch-budget-any", "2026-11-18 dex3 back", "the writer: a selection's stretch_budget taken whatever it is (a click at Strict "
      "0.3 % that the page, its select at 1 %, never sends)",
      (LIBRARY_WRITE, '        if isinstance(op, dict) and "stretch_budget" in op and op["stretch_budget"] != limit:\n',
       "        if False:\n"), killers=("test_library.",)),
    m("S/dex3-override-loose", "2026-11-18 dex3 back", "scenes/unitree-dex3.json: the card override back at 14 px (the 7 mm disks' figure; "
      "its cards measure 19)",
      (DEX3_SCENE, '  "card_min_px": 19\n', '  "card_min_px": 14\n'), killers=("test_library.",)),
    m("S/dex3-notice-unmodified", "2026-11-18 dex3 back", "NOTICE.md: the fingertip's hull not said to be a modified file (BSD-3-Clause)",
      ("web/library/NOTICE.md", "`meshes/unitree-dex3.stl` is not the upstream file (BSD-3-Clause): it is\n",
       "`meshes/unitree-dex3.stl` is unitree_ros's own file: it is\n"), killers=("test_library.",)),
    m("S/dex3-trademark", "2026-11-18 dex3 back", "NOTICE.md: Dex3 left out of the trademarks",
      ("web/library/NOTICE.md", "Dex1, Dex3, Enactic,", "Dex1, Enactic,"), killers=("test_library.",)),
)
MUTANTS += UNITREE_DEX3

# The 3D view's tool menu tells the order of work (the user's request of 2026-11-17, "select a surface标注一个 1, select a
# base 标注一个 2； edit board 显示optional"): Select a surface numbered 1, Base edge 2, Edit border marked Optional, for
# the eye alone; main.js renames Edit border in its first span; the word hidden while the border is edited.  Each killed
# alone by test_surface_web on a scratch copy; cad_checks part_tool_menu sees the menu in the browser.
MENU_STEPS = (
    m("S/menu-steps-renamed-whole", "2026-11-17 menu steps", "main.js: Edit border renamed by its whole text again (the word Optional gone as the "
      "page draws the button)",
      (CAD_MAIN, '  button.querySelector(".cad-edit-border-name").textContent = cad.editing ? "Done editing" : "Edit border";\n',
       '  button.textContent = cad.editing ? "Done editing" : "Edit border";\n'), killers=("test_surface_web.",)),
    m("S/menu-steps-number-spoken", "2026-11-17 menu steps", "gen.html: Select a surface's number read out (its radio named '1Select a surface')",
      ("web/gen.html", '<span><span class="cad-tool-no" aria-hidden="true">1</span>Select a surface</span>', '<span><span class="cad-tool-no">1</span>Select a surface</span>'),
      killers=("test_surface_web.",)),
    m("S/menu-steps-word-pressed", "2026-11-17 menu steps", "theme.css: Optional left on the blue Done editing while the border is edited",
      ("web/theme.css", '.cad-edit-border[aria-pressed="true"] .cad-tool-optional { display:none; }\n', ""), killers=("test_surface_web.",)),
)
MUTANTS += MENU_STEPS

# The FlexiTac hardware's own files (the user's request of 2026-11-17: the pad's FPC Gerbers downloadable in the
# showcase's window; every sensor's window "ordering and fabrication" and its reading board, 32 x 16 below 32 x 16 lines,
# else 32 x 32; Gen's step 3 too): web/boards.js's rule and pins, the windows' rows, Gen's refresh, the bundles' tool and
# the site build's gate.  Each killed alone by test_flexitac_downloads (or the module named) on a scratch copy.
BOARDS_JS = "web/boards.js"
DOWNLOADS_TOOL = "tools/flexitac_downloads.py"
BOARDS = (
    m("B/boards-small-17", "2026-11-17 reading boards", "boards.js: the 32 x 16 board for a smaller side of 17 lines too (17 x 32 on a board of 16 sense lines)",
      (BOARDS_JS, "large <= 32 && small <= 16 ?", "large <= 32 && small <= 17 ?"), killers=("test_flexitac_downloads.",)),
    m("B/boards-large-33", "2026-11-17 reading boards", "boards.js: the 32 x 32 board for 33 lines on a side (33 x 8 offered a board it does not fit)",
      (BOARDS_JS, ': large <= 32 ? BOARDS["32x32"] : null;', ': large <= 33 ? BOARDS["32x32"] : null;'), killers=("test_flexitac_downloads.",)),
    m("B/boards-unsorted", "2026-11-17 reading boards", "boards.js: rows and columns taken as they come, not the larger and the smaller (16 x 32 on "
      "the 32 x 32 board, 32 x 16 on the 32 x 16)",
      (BOARDS_JS, "const [large, small] = [Math.max(rows, columns), Math.min(rows, columns)];", "const [large, small] = [rows, columns];"),
      killers=("test_flexitac_downloads.",)),
    m("B/boards-file-stale", "2026-11-17 reading boards", "boards.js: the 32 x 32 board's size not its bundle's (the page's '93 kB' of another file)",
      (BOARDS_JS, 'file: "FlexiTac_reading_board_32x32.zip", bytes: 92579', 'file: "FlexiTac_reading_board_32x32.zip", bytes: 92578'),
      killers=("test_flexitac_downloads.",)),
    m("B/library-rows-gone", "2026-11-17 reading boards", "library.js: a sensor's window without Ordering and fabrication and Reading board",
      (LIBRARY_JS, "            orderFacts(variant.rows, variant.columns)),\n", "            null),\n"), killers=("test_flexitac_downloads.",)),
    m("B/showcase-board-gone", "2026-11-17 reading boards", "library.js: the showcase's window without its reading board's row (the FPC Gerbers alone)",
      (LIBRARY_JS, '          board ? el("dl", {className: "lib-order"}, boardRow(board)) : null,\n', "          null,\n"), killers=("test_flexitac_downloads.",)),
    m("B/gen-board-stale", "2026-11-17 reading boards", "app.js: step 3's reading board never refreshed (the first design's board kept through every "
      "fit and edit)", ("web/app.js", "          : \"Downloads are enabled only for a valid build that matches the form.\";\n    showBoard();\n",
                        "          : \"Downloads are enabled only for a valid build that matches the form.\";\n"),
      killers=("test_flexitac_downloads.",)),
    m("B/bundle-unsorted", "2026-11-17 reading boards", "flexitac_downloads.py: a bundle's members in the order given, not by name (its bytes then hang on "
      "the order the sources were read in)", (DOWNLOADS_TOOL, "        for name in sorted(files):\n", "        for name in files:\n"),
      killers=("test_flexitac_downloads.",)),
    m("B/bundle-dated", "2026-11-17 reading boards", "flexitac_downloads.py: the bundles' members dated otherwise (the served bundles no longer re-derived)",
      (DOWNLOADS_TOOL, "ZIP_TIME = (1980, 1, 1, 0, 0, 0)\n", "ZIP_TIME = (2026, 11, 17, 0, 0, 0)\n"), killers=("test_flexitac_downloads.",)),
    m("B/members-unpinned", "2026-11-17 reading boards", "flexitac_downloads.py: a bundle's members not held to their pins (a changed Gerber ZIP named only "
      "by the bundle's own hash)", (DOWNLOADS_TOOL, '    problems = [problem for name, payload in files.items() for problem in pinned(f"{BOARDS[board][\'bundle\'][0]}: {name}", payload, wanted[name])]\n',
                                    "    problems = []\n"), killers=("test_flexitac_downloads.",)),
    m("B/budget-loose", "2026-11-17 reading boards", "flexitac_downloads.py: the reading boards' folder's budget ten times its size",
      (DOWNLOADS_TOOL, "BUDGETS = {FPC_FOLDER: 160_000, READER_FOLDER: 160_000}\n", "BUDGETS = {FPC_FOLDER: 160_000, READER_FOLDER: 1_600_000}\n"),
      killers=("test_flexitac_downloads.",)),
    m("B/site-ungated", "2026-11-17 reading boards", "build_static_site.py: the hardware's files published unchecked (a file of other bytes served)",
      ("tools/build_static_site.py", "    problems = flexitac_downloads.check(vendor=static / \"vendor\")\n", "    problems = []\n"),
      killers=("test_flexitac_downloads.",)),
    m("B/gen-guide-other", "2026-11-17 reading boards", "gen.html: step 3's Ordering and fabrication linking another address than the guide's",
      ("web/gen.html", '<div><dt>Ordering and fabrication</dt><dd><a href="https://docs.google.com/document/d/1bvz6AL7BUkhj4Dj7n9DFXTjnGIX4-ziN8-smiCKpVZU/edit?tab=t.0#heading=h.y5u4vau5vfcv"',
       '<div><dt>Ordering and fabrication</dt><dd><a href="https://docs.google.com/document/d/1bvz6AL7BUkhj4Dj7n9DFXTjnGIX4-ziN8-smiCKpVZU/"'),
      killers=("test_flexitac_downloads.",)),
    # The review of 2026-11-17: Gen's board follows the tails a Reader or connector pins sized; the board's dot never
    # starts a line and its ZIP is named in full; the showcase's board in a row; the guide linked once in step 3; the
    # notice's EasyEDA; every download boards.js names published.
    m("B/tails-lines-only", "2026-11-17 reading boards review", "boards.js: tailsBoard by the lines alone (tails sized to the 32 x 32 reader named "
      "the 32 x 16 board, the 48 x 48 reader's a board too)", (BOARDS_JS, "    if (pins[0] === rows && pins[1] === columns) {\n", "    if (true) {\n"),
      killers=("test_flexitac_downloads.",)),
    m("B/tails-pins-held", "2026-11-17 reading boards review", "boards.js: sized tails given the board their pins fit, not the one with those "
      "connectors (the 16 x 16 reader's tails on the 32 x 16 board)",
      (BOARDS_JS, "    const board = Object.values(BOARDS).find(item => item.pins.join() === sorted) || null;\n",
       "    const board = readingBoard(...pins);\n"), killers=("test_flexitac_downloads.",)),
    m("B/board-pins-other", "2026-11-17 reading boards review", "boards.js: the 32 x 16 board's connectors 16 and 16 pins (its BOM's FPC2 has 32)",
      (BOARDS_JS, "bytes: 50257, pins: Object.freeze([16, 32])}", "bytes: 50257, pins: Object.freeze([16, 16])}"), killers=("test_flexitac_downloads.",)),
    m("B/gen-pins-unread", "2026-11-17 reading boards review", "app.js: step 3's board from the rows and columns alone (the connector pins a Reader set "
      "unread)", ("web/app.js", 'boards.tailsBoard(lines(tails[0]), lines(tails[1]), pins(tails[0]), pins(tails[1]))',
                  'boards.tailsBoard(lines(tails[0]), lines(tails[1]))'), killers=("test_flexitac_downloads.",)),
    m("B/board-dot-starts", "2026-11-17 reading boards review", "library.js: the reading board's dot free to start a line (a plain space before it)",
      (LIBRARY_JS, '[el("span", {}, board.label), "\\u00a0· ",', '[el("span", {}, board.label), " · ",'), killers=("test_flexitac_downloads.",)),
    m("B/gen-dot-starts", "2026-11-17 reading boards review", "app.js: step 3's reading board's dot free to start a line",
      ("web/app.js", '"aria-label": `Reading board ${board.label}, ${size}`}, size), "\\u00a0· ",', '"aria-label": `Reading board ${board.label}, ${size}`}, size), " · ",'),
      killers=("test_flexitac_downloads.",)),
    m("B/board-zip-unnamed", "2026-11-17 reading boards review", "library.js: the reading board's ZIP link named 'ZIP, 50 kB' alone to a screen reader",
      (LIBRARY_JS, ', "aria-label": `Reading board ${board.label}, ${size}`}, size)', "}, size)"), killers=("test_flexitac_downloads.",)),
    m("B/notes-guide-twice", "2026-11-17 reading boards review", "gen.html: the Ordering notes link the guide again under the row that links it",
      ("web/gen.html", "            <summary>Why these settings</summary>\n",
       '            <summary>Why these settings</summary>\n            <p class="order-guide">Step by step: the <a href="https://docs.google.com/document/d/'
       '1bvz6AL7BUkhj4Dj7n9DFXTjnGIX4-ziN8-smiCKpVZU/edit?tab=t.0#heading=h.y5u4vau5vfcv" target="_blank" rel="noopener noreferrer">FlexiTac fabrication '
       'guide</a>.</p>\n'), killers=("test_flexitac_downloads.",)),
    m("B/notice-easyeda-pro", "2026-11-17 reading boards review", "flexitac-reader/NOTICE.md: both boards said to be EasyEDA Pro's (the 32 x 16 board's "
      "Gerbers are EasyEDA v6.5.51's)", ("web/vendor/flexitac-reader/NOTICE.md", "(the\n32 x 16 board's Gerbers are EasyEDA v6.5.51 exports of 2026-04-03,",
                                        "(the\n32 x 16 board's Gerbers are EasyEDA Pro v6.5.51 exports of 2026-04-03,"),
      killers=("test_flexitac_downloads.",)),
    m("B/hrefs-unpublished", "2026-11-17 reading boards review", "boards.js: the reading boards' downloads under a folder the site does not publish",
      (BOARDS_JS, '  const READER = "static/vendor/flexitac-reader/";\n', '  const READER = "static/vendor/flexitac-readers/";\n'),
      killers=("test_flexitac_downloads.",)),
)
MUTANTS += BOARDS

# The merge of the Library's lines (2026-11-17, fpc-int-n-final): what the merge itself decided.  The showcase's pill the
# FlexiTac fabrication guide's ordering section (the user's word of 2026-11-17), the Galaxea R1 Lite's border counter-
# clockwise (the hands' border_problem(), the page's border.js validate()), the reBot's CERN-OHL-W-2.0 text named by its
# part's row (the lead's decision).  Each killed alone by test_library on a scratch copy.
MERGE_FINAL = (
    m("S/merge-tutorial-top", "2026-11-17 merge", "showcase.json: the pill back at the guide's top (not its ordering section, Gen's step 3's)",
      ("web/library/showcase.json", '#heading=h.y5u4vau5vfcv"', '"'), killers=("test_library.",)),
    m("S/merge-tutorial-label", "2026-11-17 merge", "showcase.json: the pill's old label (the user's word: FlexiTac fabrication guide)",
      ("web/library/showcase.json", '"label": "FlexiTac fabrication guide"', '"label": "FlexiTac hardware tutorial (Gerbers)"'), killers=("test_library.",)),
    m("S/merge-galaxea-clockwise", "2026-11-17 merge", "parts.json: the Galaxea R1 Lite's border clockwise again (the page refuses it)",
      (PARTS_JSON, '      [\n       -15,\n       17.5\n      ],\n      [\n       -15,\n       -40\n      ],\n      [\n       15,\n       -40\n      ]\n',
       '      [\n       15,\n       -40\n      ],\n      [\n       -15,\n       -40\n      ],\n      [\n       -15,\n       17.5\n      ]\n'),
      killers=("test_library.",)),
    m("S/merge-rebot-cern-unnamed", "2026-11-17 merge", "NOTICE.md: the reBot part's row without Seeed's CERN-OHL-W-2.0 text (a licence text no row names)",
      (LIBRARY_NOTICE, "; also CERN-OHL-W-2.0, Seeed Studio, `licenses/seeed-rebot_devarm.txt`", ""), killers=("test_library.",)),
)
MUTANTS += MERGE_FINAL

# The verification of the merge of 2026-11-17 (pass-with-fixes): the public copy's suite read the private scene builder
# unasked (test_library's reBot test; test_static_site now asks every test's private path for exists() first).  Killed
# alone by test_static_site on a scratch copy.
MERGE_VERIFY = (
    m("S/verify-private-read", "2026-11-17 merge check", "test_library: the reBot's pin read from the private tools/library_scenes.py unasked (in the "
      "public copy, which has no such file, the suite fails, and the publish waits on it)",
      ("tests/test_library.py", "        if path.exists():\n            pinned = re.search(r'\"rebot-pla_left\"",
       "        if True:\n            pinned = re.search(r'\"rebot-pla_left\""), killers=("test_static_site.",)),
)
MUTANTS += MERGE_VERIFY


# Gently curved faces (the user's decisions of 2026-11-17, fpc-int-n-curved; docs/CAD_MODE.md "Gently curved faces"): the
# study's root causes each pinned by tests/test_surface_curved.py (a click on a dome selects one symmetric patch by
# stretch, the whole selection fitted or refused saying how much fits, the least-max-stretch chart, the lattice along an
# elongated dome, the exits on the selection's edge, the real stack).  Each killed alone by test_surface_curved on a
# scratch copy (others listed where they kill it too).  Retired with the review's fixes (2026-11-17), equivalent since:
# S/stretch-axis-from-click (the dome's axis the click's normal: the cone is re-centred on its own mean normal, so every
# click within the dome's patch gives it, and a click off it selects round itself), S/stretch-on-any-face (a Surface click
# by stretch on a planar or developable face: such a face fits whole, so the face itself comes back).
CURVED_TESTS = ("test_surface_curved.", "test_surface_fit.", "test_border.", "test_surface_chart.", "test_surface_web.", "test_library.",
                "test_surface_contract.", "test_surface_identity_guard.", "test_field_fit.")
SOLVE = "surface/solve.py"
CURVED = (
    m("S/curved-beyond-limit-fitted", "2026-11-17 curved", "a curved selection beyond the strain limit fitted anyway (not refused: a sheet "
      "stretched past the limit, no Shrink to fit)",
      (FIT, "    if stretch <= limit:\n        return\n", "    if True:\n        return\n"), killers=CURVED_TESTS),
    m("S/curved-shrink-unsaid", "2026-11-17 curved", "the refusal does not say how much fits round the click (details.shrink null: the page's "
      "line without the area)",
      (FIT, "        if fits <= limit:\n            shrink = {", "        if False:\n            shrink = {"), killers=CURVED_TESTS),
    m("S/stretch-omega-only", "2026-11-17 curved", "the stretch selection stops at the total curvature's first guess (no regula falsi on the "
      "charts: the Dex3-1's patch the centre's alone, its first guess beyond the limit)",
      (SELECT, "        if steps > STRETCH_STEPS + STRETCH_MORE or (steps > STRETCH_STEPS and within[1] >= STRETCH_NEAR * budget):\n",
       "        if True:\n"), killers=CURVED_TESTS),
    m("S/curvature-beyond-region", "2026-11-17 curved", "the total curvature smoothed over every closed vertex of the mesh, not the region's own "
      "(a box's corners raise its flat pad's to 0.76 sr: the Franka Hand's pad taken as doubly curved)",
      (SELECT, "    members = set(interior)\n", "    members = set(defect)\n    interior = sorted(defect)\n"), killers=CURVED_TESTS),
    m("S/least-stretch-off", "2026-11-17 curved", "a curved chart left as ARAP made it (its largest stretch about twice the least: the Dex3-1's "
      "dome 1.79 % against 0.82 %)",
      (SOLVE, "    if least and _max_stretch(uv, triangles, frames[0]) > BOUNDED_FROM:\n", "    if False:\n"), killers=CURVED_TESTS),
    m("S/least-stretch-everywhere", "2026-11-17 curved", "every curved chart re-solved, a nearly flat one too (the Franka Hand's pad, 0.002 %: its "
      "chart and fits changed)",
      (SOLVE, "    if least and _max_stretch(uv, triangles, frames[0]) > BOUNDED_FROM:\n", "    if least and _max_stretch(uv, triangles, frames[0]) > 0.0:\n"),
      killers=CURVED_TESTS),
    m("S/least-stretch-no-stop", "2026-11-17 curved", "the least-max-stretch rounds never stop early (always BOUNDED_ROUNDS: two to three times "
      "the time, other charts)",
      (SOLVE, "        if len(history) >= 3 and history[-3] - history[-1] < BOUNDED_STOP * history[-3]:\n            break\n",
       "        if False:\n            break\n"), killers=CURVED_TESTS),
    m("S/stretch-facet-judged", "2026-11-17 curved", "a curved chart judged by its own worst facet (the least-max-stretch chart's, not the "
      "relaxed sheet's smoothed: other patches, refusals by one sliver)",
      (CHART, '    if chart.kind == "curved":\n        return max(smoothed_strain(chart, mesh).values(), default=0.0)\n',
       '    if False:\n        return max(smoothed_strain(chart, mesh).values(), default=0.0)\n'), killers=CURVED_TESTS),
    m("S/axis-ignored", "2026-11-17 curved", "an elongated doubly curved selection keeps its arc exit's chord (the lattice across the "
      "fingertip, turned against its base)",
      (FIT, "    return principal_axes(chart)[3] > AXIS_MOMENT_RATIO\n", "    return False\n"), killers=CURVED_TESTS),
    m("S/axis-fields-turned", "2026-11-17 curved", "an elongated doubly curved selection searched with turned fields as the options allow",
      (FIT, '        searched = dict(options, rotation="none")\n', "        searched = options\n"), killers=CURVED_TESTS),
    m("S/stack-of-before", "2026-11-17 curved", "the field's stack the 0.47 mm of before (two 0.11 mm boards), not the ordered 0.2 mm boards "
      "laminated (bends of 4.7 mm passed)",
      (FIT, "STACK_THICKNESS_MM = round(2 * SINGLE_FPC_MM + FILM_MM + 2 * LAMINATE_MM, 6)\n", "STACK_THICKNESS_MM = 0.47\n"),
      killers=CURVED_TESTS),
    m("S/strain-check-facet", "2026-11-17 curved", "the map's strain checks pass on the worst single facet on the part (a sheet's smoothed "
      "stretch not what passes, the two the same)",
      (PLACE, '    record = _record(rule, limit, _strain_under(chart, mesh, frame, polygons, stretch_values(chart, mesh)), "max<=", "ratio", what)\n',
       '    record = _record(rule, limit, _strain_under(chart, mesh, frame, polygons, relaxed_strain(chart, mesh)), "max<=", "ratio", what)\n'),
      killers=CURVED_TESTS),
    m("S/tier-sent-as-text", "2026-11-17 curved", "main.js readOptions: the strain limit's tier sent as text (\"0.003\": every fit refused, "
      "E_SURFACE_REQUEST)",
      (CAD_MAIN, 'control.hasAttribute("data-number") ? Number(control.value) : control.value', "control.value"), killers=CURVED_TESTS),
    m("S/library-tier-as-text", "2026-11-17 curved", "library_write: the tier's select read as text (every Library request's strain limit "
      "\"0.003\": the fits refused)",
      (LIBRARY_WRITE, '            if "data-number" in attributes:\n', "            if False:\n"), killers=CURVED_TESTS),
    # The review of 2026-11-17's findings (fpc-int-n-curved): each killed alone by test_surface_curved.
    m("S/relaxed-ignored", "2026-11-17 curved review", "a curved chart judged by the least-max-stretch chart's stretch, not the relaxed "
      "sheet's (soft tape creeps to it: 1.2 to 1.7 x more; the 0.3 % gate leaving 0.45 % on the part)",
      (CHART, "    if chart.relaxed is None:\n        values = {f: facet_stretch(chart, f) for f in chart.facets}\n",
       "    if True:\n        values = {f: facet_stretch(chart, f) for f in chart.facets}\n"), killers=CURVED_TESTS),
    m("S/stretch-beyond-kept", "2026-11-17 curved review", "the stretch selection returns its narrowest patch beyond the limit when none within "
      "it was found (the fit refuses it, Shrink to fit selects it again: the AgileX Piper's facet 60)",
      (SELECT, "    return set(region_at(within[0]))\n", "    return set(region_at(within[0] if within[0] > 0 or beyond is None else beyond[0]))\n"),
      killers=CURVED_TESTS),
    m("S/stretch-same-patch-stops", "2026-11-17 curved review", "a trial cone that gives the patch beyond the limit again ends the search (no "
      "narrower patch of its own sought: a lat-long cap's patch far under the limit)",
      (SELECT, "        downwards = high_judged and region == region_at(high)\n",
       "        if high_judged and region == region_at(high):\n            return None\n        downwards = False\n"), killers=CURVED_TESTS),
    m("S/stretch-click-outside", "2026-11-17 curved review", "the dome's patch selected for a click it does not hold (a click on the fingertip's "
      "side or tip end selects the palmar patch, and a second click adds nothing)",
      (SELECT, "    if seed not in patch:\n        patch = _widest_within(", "    if False:\n        patch = _widest_within("), killers=CURVED_TESTS),
    m("S/face-graph-directed", "2026-11-17 curved review", "the face's graph directed as grow's (a click on a facet tighter than 4 mm not reached "
      "from the dome's centre: the AgileX Piper's facet 1008)",
      (SELECT, "                linked[other].add(facet)\n", ""), killers=CURVED_TESTS),
    m("S/face-whole-untried", "2026-11-17 curved review", "a doubly curved face within the limit whole not selected whole (a cone of it, its "
      "outline cut)",
      (SELECT, "    if total_curvature(mesh, face) <= WHOLE_FACE_SCREEN * 12 * math.pi * budget and stretch_of(face) <= budget:\n",
       "    if False:\n"), killers=CURVED_TESTS),
    m("S/outline-unfilled", "2026-11-17 curved review", "the stretch patch not filled to its convex outline (the staircase across the hull's "
      "long strips: six inner corners on the Dex3-1's patch at 0.3 %)",
      (SELECT, "    region = convex_fill(mesh, region, cos_d, allowed)\n", "    region = set(region)\n"), killers=CURVED_TESTS),
    m("S/no-fit-bend-unsaid", "2026-11-17 curved review", "a face bent tighter than the laminated field refused without saying so (a half "
      "cylinder of R 5 mm: 'no taxel field fits' alone)",
      (FIELDFIT, '        if obstacles["bends"]:\n', "        if False:\n"), killers=CURVED_TESTS),
    # The user's feedback of 2026-11-17 on the Dex3-1's dome (a lopsided selection, only its flattest part) and their
    # choice of 1 % on curved faces: each killed alone by its killers' module on a scratch copy.
    m("S/mirror-closure-off", "2026-11-17 curved symmetric", "the stretch patch not taken with its mirror image (a cone of normals on a "
      "tessellation that is not symmetric: a lopsided rim, other patches from other clicks)",
      (SELECT, "            if closed != region and len(components(mesh, closed)) == 1:\n", "            if False:\n"), killers=CURVED_TESTS),
    m("S/mirror-planes-none", "2026-11-17 curved symmetric", "no mirror plane found on any face (the Dex3-1's mid-plane unseen: symmetric "
      "only by rounding's luck)",
      (SELECT, "    cache[key] = planes\n", "    cache[key] = planes = []\n"), killers=CURVED_TESTS),
    m("S/mirror-apart-joined", "2026-11-17 curved symmetric", "a patch on one side of the plane taken with its mirror image too (two "
      "pieces, a click on the fingertip's side selecting both sides)",
      (SELECT, "            if closed != region and len(components(mesh, closed)) == 1:\n", "            if closed != region:\n"),
      killers=CURVED_TESTS),
    m("S/curved-limit-flat", "2026-11-17 curved symmetric", "main.js: the strain limit 0.3 % on every face (the user's 1 % on curved faces "
      "never in effect: the Dex3-1's dome refused)",
      (CAD_MAIN, "const strainLimit = () => doublyCurved() ? curvedLimit() : flatLimit();\n", "const strainLimit = () => flatLimit();\n"),
      killers=CURVED_TESTS),
    m("S/curved-limit-everywhere", "2026-11-17 curved symmetric", "main.js: the curved faces' 1 % sent for every face (every flat face's "
      "request another: the Library's shipped fits not taken)",
      (CAD_MAIN, "const strainLimit = () => doublyCurved() ? curvedLimit() : flatLimit();\n", "const strainLimit = () => curvedLimit();\n"),
      killers=CURVED_TESTS),
    # Re-anchored on 2026-11-18, when the Unitree Dex3-1 came back and the writer composes a doubly curved face's
    # request at 1 % as the page does (page_options(curved=True), part_options) where it had refused such a face.
    m("S/library-flat-unread", "2026-11-17 curved symmetric", "library_write: the strain limit's selected value composed for every Library "
      "part (1 %, not the 0.3 % the page sends off a doubly curved face: every request another)",
      (LIBRARY_WRITE, '    return {key: control["default"] if curved else control.get("flat", control["default"]) for key, control in found.items()\n',
       '    return {key: control["default"] for key, control in found.items()\n'), killers=CURVED_TESTS),
    m("S/library-curved-unchecked", "2026-11-17 curved symmetric", "library_write: a doubly curved Library face's request composed with "
      "0.3 % where the page sends 1 % (refused until 2026-11-18, composed at 1 % since)",
      (LIBRARY_WRITE, "    return curved if curved_face(selection, mesh) is not None else flat\n", "    return flat\n"), killers=CURVED_TESTS),
    # The independent review of the symmetric, larger selections (2026-11-17, its follow-up's findings): each killed alone
    # by its killers' module on a scratch copy.
    m("S/holes-unfilled", "2026-11-17 curved follow-up", "the stretch patch's holes left unfilled (a ring round two slivers on the Dex3-1's "
      "mid-plane by its tip end judged beyond any limit: a smaller, other patch; the review's slit before the disk check)",
      (SELECT, "            found = regions[theta] = frozenset(fill_holes(mesh, mirror_closure(mesh, smooth_outline(mesh, grown, theta_d_deg, centre, face), planes)))\n",
       "            found = regions[theta] = frozenset(mirror_closure(mesh, smooth_outline(mesh, grown, theta_d_deg, centre, face), planes))\n"),
      killers=CURVED_TESTS),
    m("S/ring-taken", "2026-11-17 curved follow-up", "a curved ring judged by its chart's stretch (the chart opens it along a seam on one "
      "side: an open mesh's hole enclosed, the selection drawn not the one fitted)",
      (SELECT, '                elif not chart_module.patch_topology(mesh, region)["disk"]:\n', "                elif False:\n"), killers=CURVED_TESTS),
    m("S/mirror-plane-unfitted", "2026-11-17 curved follow-up", "a mirror plane that fails through the face's centroid not fitted (a 4 mm2 "
      "hole on one side of a dome loses its plane: a lopsided patch)",
      (SELECT, "    for turn in (False, True):\n        point, axis = centre, normal\n", "    for turn in ():\n        point, axis = centre, normal\n"),
      killers=CURVED_TESTS),
    m("S/mirror-plane-turned-first", "2026-11-17 curved follow-up", "a fitted plane turned at once (a part drawn symmetric about a "
      "coordinate plane given a normal a tenth of a degree off it)",
      (SELECT, "    for turn in (False, True):\n        point, axis = centre, normal\n", "    for turn in (True,):\n        point, axis = centre, normal\n"),
      killers=CURVED_TESTS),
    m("S/dome-axis-off-plane", "2026-11-17 curved follow-up", "the dome's axis not laid on its mirror planes (rounding's component across "
      "them kept: a cone not symmetric to the bit)",
      (SELECT, "        if norm(laid) > 1e-9:\n            axis = _unit(laid)\n", "        if False:\n            axis = _unit(laid)\n"),
      killers=CURVED_TESTS),
    m("S/mirror-closure-late", "2026-11-17 curved follow-up", "the stretch patch taken with its mirror image only after its outline is drawn "
      "(a lopsided cone's outline drawn: other facets)",
      (SELECT, "            grown = mirror_closure(mesh, grown, planes)\n", ""), killers=CURVED_TESTS),
    m("S/sides-unmirrored", "2026-11-17 curved follow-up", "a mirror-symmetric curved selection's sides split from its first corner (the "
      "Dex3-1 dome's base end two halves at the plane: the page's auto base drawn on one)",
      (SURFACE_API, "        runs = _mirrored_runs(points, directions, limit, trace)\n", "        runs = None\n"), killers=CURVED_TESTS),
    m("S/exit-off-trace", "2026-11-17 curved follow-up", "the auto arcs turned to the principal axis only, not laid on the plane and centred "
      "(their edges farther up one long side)",
      (FIT, '    trace = next((t for t in traces if abs(t["direction"][0] * axis[0] + t["direction"][1] * axis[1]) >= near), None)\n',
       "    trace = None\n"), killers=CURVED_TESTS),
    m("S/symmetry-axis-chord", "2026-11-17 curved follow-up", "the symmetric-face rule about the exit's chord alone on a mirror-symmetric "
      "selection (a tessellation that is not symmetric: its notch on one side, no symmetric field)",
      (FIELDFIT, "    trace = mirror_axis(frame, obstacles)\n", "    trace = None\n"), killers=CURVED_TESTS),
    m("S/traces-none", "2026-11-17 curved follow-up", "no mirror plane's trace for any curved chart (the sides, the exits and the "
      "symmetric-face rule as before)",
      (SURFACE_API, "            cached = chart_module.mirror_traces(mesh, chart, select.mirror_maps(mesh, chart.facets))\n", "            cached = []\n"),
      killers=CURVED_TESTS),
    m("S/centre-off-face", "2026-11-17 curved follow-up", "the select reply's middle any facet of the selection (a filled hole's facet by "
      "the Dex3-1's tip end: the other limit selects that facet alone)",
      (SURFACE_API, "    candidates = [f for f in ordered if face is not None and f in face] or ordered\n", "    candidates = ordered\n"),
      killers=CURVED_TESTS),
    m("S/library-strict-chosen", "2026-11-17 curved follow-up", "main.js: a Library sensor's 0.3 % written into the strain limit (Strict "
      "0.3 % chosen for the user's own curved clicks on the part)",
      (CAD_MAIN, '    if (control.hasAttribute("data-flat") && Number(options[key]) === Number(control.dataset.flat)) continue;\n', ""),
      killers=CURVED_TESTS),
    # Whole board on the real stack (the lead's decision of 2026-11-18): F the laminated field's bend rule, the boards one
    # board's.  Each killed alone by test_surface_curved (WholeBoardBendTests) on a scratch copy.
    m("S/board-bends-field-rule", "2026-11-18 whole board", "under Whole board every bend tighter than the laminated field's 6.5 mm "
      "blocks the whole board again, its tails and fan-out too (the roof's creases across the face: no fit; the soft finger's "
      "face fitted nothing at side 0)",
      (FIT, "    bends = bend_segments(mesh, chart, STATIC_BEND_FACTOR * (SINGLE_FPC_MM if board else STACK_THICKNESS_MM))\n",
       "    bends = bend_segments(mesh, chart, STATIC_BEND_FACTOR * STACK_THICKNESS_MM)\n"), killers=CURVED_TESTS),
    m("S/field-bends-dropped", "2026-11-18 whole board", "under Whole board the taxel field takes one board's bend rule too (F over the "
      "roof's far crease: 326 taxels, the map's field_bend_radius failed)",
      (FIT, "    if board:\n        found[\"field_bends\"] =", "    if False:\n        found[\"field_bends\"] ="), killers=CURVED_TESTS),
    m("S/field-bends-walk-unchecked", "2026-11-18 whole board", "the masked walk lays F over a bend only the field must keep off (its "
      "candidates rejected one by one when built)",
      (FILL, "                    if field_rows is not None:\n                        # Whole board: the row's share of F",
       "                    if False:\n                        # Whole board: the row's share of F"), killers=CURVED_TESTS),
    m("S/field-bends-raster-unchecked", "2026-11-18 whole board", "the rectangle search places F over a bend only the field must keep off",
      (FIT, '    if getattr(region, "field_rows", None) is not None:\n', "    if False:\n"), killers=CURVED_TESTS),
    m("S/field-bends-built-unchecked", "2026-11-18 whole board", "a built field's F not checked against the bends only it must keep off "
      "(the search's raster and strips alone)",
      (FIT, '    if not obstacles.get("field_bends"):\n        return None\n    from .fieldfit import field_body\n',
       "    if True:\n        return None\n    from .fieldfit import field_body\n"), killers=CURVED_TESTS),
    m("S/field-bends-block-tails", "2026-11-18 whole board", "the masked search's tails kept off the bends only the taxel field must keep "
      "off (the roof's masked fields lost: the tails cross its near crease)",
      (FILL, "            if exit or kind == 3:\n", "            if exit:\n"), killers=CURVED_TESTS),
    # The review of Whole board on the real stack (2026-11-18): a bend running toward the exit.  Each killed alone by
    # test_surface_curved (WholeBoardBendTests) on a scratch copy.
    m("S/field-bends-strict-search-dropped", "2026-11-18 whole board review", "Whole board searches only with the boards across the bends "
      "only the field must keep off: the roof turned, its creases running to the exit, 132 taxels turned 10 degrees, not 182",
      (FILL, '    if obstacles.get("field_bends"):\n        # Whole board (2026-11-18): the search above',
       '    if False:\n        # Whole board (2026-11-18): the search above'), killers=CURVED_TESTS),
    m("S/field-bends-strict-search-unkept", "2026-11-18 whole board review", "the second search lets the boards across the field's bends "
      "as well and keeps F off none of them: its fields over the creases use up the realize attempts (the roofs fit nothing)",
      (FILL, '        strict["bends"] = obstacles["field_bends"]\n', ""), killers=CURVED_TESTS),
)
MUTANTS += CURVED

# The user's decision of 2026-12-15 ("parallel to the base edge by default"): Board rotation none by default, the page's
# as the engine's (the ARX X5 sample's lattice had come turned 30 degrees, the Library's own ARX X5 square).
ROTATION_DEFAULT = (
    m("S/rotation-default-auto", "2026-12-15 rotation default", "the engine's default rotation auto again: a fit that names no rotation "
      "turns the ARX X5's wedge 30 degrees for 522 taxels (424 square to its base edge)",
      (FIT, '    "rotation": "none",  # none | auto (turn up to 30 degrees against the base side when that holds more)\n',
       '    "rotation": "auto",  # none | auto (turn up to 30 degrees against the base side when that holds more)\n'),
      killers=("test_surface_fit.", "test_library.", "test_surface_web.")),
    m("S/rotation-page-auto", "2026-12-15 rotation default", "the page's Board rotation Auto first again: the page sends rotation auto "
      "untouched (the Library's requests and the default part's no longer the page's)",
      ("web/gen.html", '<option value="none">None (square)</option><option value="auto">Auto (up to \u00b130\u00b0)</option>',
       '<option value="auto">Auto (up to \u00b130\u00b0)</option><option value="none">None (square)</option>'),
      killers=("test_library.", "test_surface_web.")),
)
MUTANTS += ROTATION_DEFAULT

# The electrode slots (engine.slots, matrix.slots; the user's request of 2026-12-24): none by default, a 0.4 mm slot and
# JLCPCB's 0.3 mm copper to slots on each side, so a 1 mm electrode gap (2.0 mm pitch at fill 0.5).
SLOTS = (
    m("S/slots-no-clearance", "2026-12-24 slots", "the widest slot fills the whole electrode gap (no 0.3 mm to the copper on either side)",
      ("engine/slots.py", "    return round6(gap - 2 * COPPER_CLEARANCE_MM)\n", "    return round6(gap)\n"),
      killers=("test_slots.",)),
    m("S/slots-nonplated-clearance", "2026-12-24 slots", "the slots take JLC's 0.2 mm around non-plated slots, not the laser outline's 0.3 mm (the smallest pitch at fill 0.5 drops to 1.2 mm)",
      ("engine/slots.py", "COPPER_CLEARANCE_MM = 0.3\n", "COPPER_CLEARANCE_MM = 0.2\n"), killers=("test_slots.",)),
    m("S/slots-narrow-minimum", "2026-12-24 slots", "the narrowest slot 0.1 mm (the smallest pitch at fill 0.5 drops to 1.0 mm)",
      ("engine/slots.py", "MIN_WIDTH_MM = 0.2\n", "MIN_WIDTH_MM = 0.1\n"), killers=("test_slots.",)),
    m("S/slots-not-in-identity", "2026-12-24 slots", "a slotted design builds under the unslotted design's identity extras",
      (CORE, '        identity["slots"] = SLOT_VERSION\n', "        pass\n"), killers=("test_slots.",)),
    m("S/slots-false-kept", "2026-12-24 slots", "matrix.slots false is kept in the design (its build id moves)",
      (CORE, "    if raw is False:\n        report[\"values_normalized\"].append(",
       "    if raw is False:\n        design[\"matrix\"][\"slots\"] = False\n        report[\"values_normalized\"].append("),
      killers=("test_slots.",)),
    m("S/slots-width-ignored", "2026-12-24 slots", "a custom slot width is cut as the widest slot",
      (CORE, '        width = design["matrix"].get("slot_width_mm")\n', "        width = None\n"), killers=("test_slots.",)),
    m("S/slots-width-alone", "2026-12-24 slots", "a slot width without the slots is kept (and cuts nothing): neither the normalizer nor validation refuses it",
      (CORE, '    elif design["matrix"].get("slots") is not True:\n        errors.append(_issue("E_SLOTS_WIDTH_ALONE"',
       '    elif False:\n        errors.append(_issue("E_SLOTS_WIDTH_ALONE"'),
      (CORE, "    elif width is not None and slots is not True:\n", "    elif False:\n"), killers=("test_slots.",)),
    m("S/slots-in-margin", "2026-12-24 slots", "the active-field margin counts the electrode slots (every slotted board fails it)",
      (DRC, "    margin_edges = list(edges)  # the active-field margin: the outline and the routed cutouts, not the electrode slots\n",
       "    margin_edges = edges  # the active-field margin: the outline and the routed cutouts, not the electrode slots\n"),
      killers=("test_slots.",)),
    m("S/slots-drc-as-cutouts", "2026-12-24 slots", "the DRC measures the slots as routed cutouts (copper_to_slot measures none)",
      (DRC, '        edges += [(start, end, "slot") for start, end in polygon_edges(cutout)]\n',
       '        edges += [(start, end, "cutout") for start, end in polygon_edges(cutout)]\n'), killers=("test_slots.",)),
    m("S/slots-coverlay-sliver", "2026-12-24 slots", "a slotted board keeps a coverlay window per electrode (the slots cut the bridges into slivers)",
      ("engine/slots.py", "    merged = _merge_field_window(board, rules, axis)\n", "    merged = False\n"), killers=("test_slots.",)),
    m("S/slots-under-window", "2026-12-28 slots", "the preview draws the slots under the coverlay window (none show on the Row and Column cards)",
      (CORE, "{cutouts}{stiffener}{openings}{routes}{electrodes}{pads}{slots}", "{cutouts}{slots}{stiffener}{openings}{routes}{electrodes}{pads}"),
      killers=("test_slots.",)),
    m("S/slots-bridged-masked", "2026-12-28 slots", "a tapered field's long slots are bridged too (at uneven places, which disturb the signal)",
      (CORE, '        rectangular = design["matrix"].get("mask") is None  # a full mask is normalized away\n', "        rectangular = True\n"),
      killers=("test_slots.",)),
    m("S/slots-bridge-31", "2026-12-28 slots", "a rectangular field's slots are bridged from 31 mm, not from 4 cm",
      ("engine/slots.py", "MAX_SEGMENT_MM = 40.0\n", "MAX_SEGMENT_MM = 31.0\n"), killers=("test_slots.",)),
    m("S/slots-square-ends", "2026-12-24 slots", "the slots end square (corners a tear starts from)",
      ("engine/slots.py", "            ring = arc_polygon_rounded_rect(bounds, radius, rules.arc_step)\n",
       "            ring = arc_polygon_rounded_rect(bounds, 0.0, rules.arc_step)\n"), killers=("test_slots.",)),
    m("S/slots-fit-below-minimum", "2026-12-24 slots", "the fit takes slots at a fixed pitch below the smallest that takes them",
      (FIT, "        if pitch < lowest - 1e-9:\n", "        if False:\n"), killers=("test_slots.",)),
    m("S/slots-sent-at-default", "2026-12-24 slots", "the page sends slots none untouched (the Library's requests no longer the page's)",
      (CAD_MAIN, '    if (control.hasAttribute("data-optional") && control.tagName === "SELECT" && control.value === controlDefault(control)) continue;\n', ""),
      killers=("test_library.", "test_surface_web.")),
    m("S/slots-form-dropped", "2026-12-24 slots", "the generator's form drops a proposal's slots (the map refuses the build as another design)",
      (WEB, '      matrix.slots = true;\n', ""), killers=("test_mask_fit.",)),
    m("S/slots-form-width-always", "2026-12-24 slots", "the generator's form sends the custom slot width under Maximum",
      (WEB, '      if (value("slotWidthMode") === "custom") matrix.slot_width_mm = value("slotWidth");\n',
       '      matrix.slot_width_mm = value("slotWidth");\n'), killers=("test_mask_fit.",)),
)
MUTANTS += SLOTS


# --------------------------------------------------------------------------
# Runner.
# --------------------------------------------------------------------------

_CATALOGUE_TEST = "HandoffTests.test_every_catalogue_edit_still_applies"
_FAILURE = re.compile(r"^(FAIL|ERROR): (\S+) \(([^)\s]*)\)", re.M)
_CACHES = shutil.ignore_patterns("__pycache__", "*.pyc", ".git")


def _ignored(directory: str, names: list) -> set:
    """What the scratch copy leaves out: caches, .git and the outputs a run wrote, but outputs/.gitkeep, which is
    committed and which test_static_site's public export asks for (the review of 2026-11-06: without it the baseline
    failed in every run and each kill read as a false alarm)."""

    left_out = set(_CACHES(directory, names))
    if Path(directory) == PROJECT / "outputs":
        left_out |= {name for name in names if name != ".gitkeep"}
    return left_out


def _problems(mutant: Mutant) -> list[str]:
    """Edits that no longer apply exactly once to the project."""

    problems = []
    texts: dict[str, str] = {}
    for path, old, new in mutant.edits:
        source = PROJECT / path
        if not source.is_file():
            problems.append(f"{path} does not exist")
            continue
        text = texts.setdefault(path, source.read_text(encoding="utf-8"))
        count = text.count(old)
        if count != 1:
            problems.append(f"{path}: the old text occurs {count} times")
        else:
            texts[path] = text.replace(old, new)
    return problems


def _prepare(directory: Path, mutant: Mutant | None) -> Path:
    copy = directory / "project"
    shutil.copytree(PROJECT, copy, ignore=_ignored)
    # The CI workflow sits beside the project, at the repository root; a document test reads it.
    if WORKFLOW.is_file():
        (directory / WORKFLOW.parent.relative_to(PROJECT.parent)).mkdir(parents=True)
        shutil.copy2(WORKFLOW, directory / WORKFLOW.relative_to(PROJECT.parent))
    if mutant is not None:
        for path, old, new in mutant.edits:
            target = copy / path
            target.write_text(target.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")
    return copy


def _run_suite(copy: Path, python: str, timeout: float, mutant_id: str | None = None) -> dict:
    environment = dict(os.environ, PYTHONPATH=str(copy), PYTHONDONTWRITEBYTECODE="1")
    environment.pop("PYTHONSTARTUP", None)
    environment.pop("FPC_MUTANT", None)
    if mutant_id is not None:
        # The suite's catalogue check skips itself here: this copy carries one edit on purpose.
        environment["FPC_MUTANT"] = mutant_id
    start = time.monotonic()
    try:
        completed = subprocess.run(
            [python, "-B", "-m", "unittest", "discover", "-s", "tests"],
            cwd=copy, env=environment, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"returncode": None, "seconds": round(time.monotonic() - start, 1), "failed": [], "summary": f"timed out after {timeout:g} s"}
    output = completed.stderr
    failed = []
    for _, method, qualified in _FAILURE.findall(output):
        name = qualified if qualified.endswith("." + method) else f"{qualified}.{method}"
        if name not in failed:
            failed.append(name)
    lines = [line for line in output.splitlines() if line.startswith(("Ran ", "OK", "FAILED"))]
    return {"returncode": completed.returncode, "seconds": round(time.monotonic() - start, 1), "failed": failed, "summary": " ".join(lines[-2:])}


def _evaluate(mutant: Mutant | None, work: Path, python: str, timeout: float, keep: bool) -> dict:
    directory = Path(tempfile.mkdtemp(prefix="mutant-", dir=work))
    try:
        outcome = _run_suite(_prepare(directory, mutant), python, timeout, None if mutant is None else mutant.id)
    finally:
        if not keep:
            shutil.rmtree(directory, ignore_errors=True)
    if mutant is None:
        return {"id": "baseline", **outcome, "status": "PASSED" if outcome["returncode"] == 0 else "FAILED"}
    killed = outcome["returncode"] != 0  # a timeout (None) is a kill as well
    stray = [name for name in outcome["failed"] if mutant.killers and not name.startswith(mutant.killers)]
    # The suite's catalogue check skips itself in a mutated copy (FPC_MUTANT); if it failed there,
    # the handshake is broken and the kill says nothing about the mutant.
    stray += [name for name in outcome["failed"] if name.endswith(_CATALOGUE_TEST) and name not in stray]
    if killed and stray:
        status = "KILLED (false alarm)"
    elif killed:
        status = "KILLED" if mutant.expect == "killed" else "KILLED (expected to survive)"
    else:
        status = "SURVIVED (expected)" if mutant.expect == "survive" else "SURVIVED"
    return {
        "id": mutant.id, "origin": mutant.origin, "description": mutant.description, "expect": mutant.expect,
        "reason": mutant.reason, "status": status, **outcome,
    }


def _against_baseline(result: dict, base: dict) -> dict:
    """A kill whose failing tests all fail in the unmutated copy too says nothing about its mutant (a mutant without
    killers has no stray filter): it is reported SURVIVED (baseline failures only), never KILLED."""

    if base["status"] == "PASSED" or not result["status"].startswith("KILLED") or result["returncode"] is None:
        return result
    if result["failed"] and all(name in base["failed"] for name in result["failed"]):
        return dict(result, status="SURVIVED (baseline failures only)")
    return result


def _select(mutants: Sequence[Mutant], prefixes: Sequence[str]) -> list[Mutant]:
    if not prefixes:
        return list(mutants)
    return [mutant for mutant in mutants if any(mutant.id == prefix or mutant.id.startswith(prefix) for prefix in prefixes)]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", nargs="+", default=[], metavar="ID", help="mutant ids or id prefixes (e.g. audit/ T/doc)")
    parser.add_argument("--list", action="store_true", help="print the catalogue and exit")
    parser.add_argument("--check", action="store_true", help="only check that every edit still applies")
    parser.add_argument("--jobs", type=int, default=max(1, min(16, (os.cpu_count() or 2) // 2)), help="parallel suite runs")
    parser.add_argument("--python", default=sys.executable, help="interpreter for the suite (default: this one)")
    parser.add_argument("--timeout", type=float, default=SUITE_TIMEOUT, help=f"seconds per suite run (default {SUITE_TIMEOUT:g})")
    parser.add_argument("--work", type=Path, default=None, help="scratch directory (default: the system temp directory)")
    parser.add_argument("--keep", action="store_true", help="keep the mutated copies")
    parser.add_argument("--json", type=Path, default=None, help="write the results as JSON")
    args = parser.parse_args(argv)

    selected = _select(MUTANTS, args.only)
    if not selected:
        parser.error("no mutant matches --only")
    if args.list:
        for mutant in selected:
            flag = "" if mutant.expect == "killed" else f"  [expected to survive: {mutant.reason}]"
            print(f"{mutant.id:28s} {mutant.origin:18s} {mutant.description}{flag}")
        print(f"{len(selected)} mutants")
        return 0
    ids = [mutant.id for mutant in MUTANTS]
    duplicates = sorted({identifier for identifier in ids if ids.count(identifier) > 1})
    stale = [(mutant.id, problem) for mutant in selected for problem in _problems(mutant)]
    if duplicates or stale:
        for identifier in duplicates:
            print(f"DUPLICATE ID {identifier}")
        for identifier, problem in stale:
            print(f"STALE {identifier}: {problem}")
        return 2
    if args.check:
        print(f"all {len(selected)} mutants apply")
        return 0

    if args.work is not None:
        args.work.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="fpc-mutation-", dir=args.work))
    print(f"{len(selected)} mutants, {args.jobs} jobs, {args.python}; scratch {work}", flush=True)
    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        baseline = pool.submit(_evaluate, None, work, args.python, args.timeout, args.keep)
        futures = [pool.submit(_evaluate, mutant, work, args.python, args.timeout, args.keep) for mutant in selected]
        base = baseline.result()
        print(f"baseline: {base['status']} ({base['summary']}, {base['seconds']} s)", flush=True)
        results = []
        for future in futures:
            result = _against_baseline(future.result(), base)
            results.append(result)
            failing = ", ".join(result["failed"][:2]) + (f" (+{len(result['failed']) - 2})" if len(result["failed"]) > 2 else "")
            print(f"{result['status']:28s} {result['id']:28s} {result['seconds']:6.1f} s  {failing or result['summary']}", flush=True)
    if not args.keep:
        shutil.rmtree(work, ignore_errors=True)

    killed = [result for result in results if result["status"].startswith("KILLED") and result["status"] != "KILLED (false alarm)"]
    expected_survivors = [result for result in results if result["status"] == "SURVIVED (expected)"]
    unexpected = [result for result in results if result["status"] in ("SURVIVED", "KILLED (false alarm)", "SURVIVED (baseline failures only)")]
    scored = len(results) - len(expected_survivors)
    print()
    print(f"baseline {base['status']}; {len(killed)}/{len(results)} killed; "
          f"{len(killed)}/{scored} of the mutants expected to be killed "
          f"({100.0 * len(killed) / max(1, scored):.1f}%); {len(unexpected)} unexpected result(s); "
          f"{time.monotonic() - started:.0f} s")
    for result in expected_survivors:
        print(f"  expected survivor {result['id']}: {result['reason']}")
    for result in unexpected:
        print(f"  UNEXPECTED {result['status']} {result['id']}: {result['description']}")
    if args.json is not None:
        args.json.write_text(json.dumps({"baseline": base, "results": results}, indent=1), encoding="utf-8")
    if base["status"] != "PASSED":
        return 2
    return 1 if unexpected else 0


if __name__ == "__main__":
    raise SystemExit(main())
