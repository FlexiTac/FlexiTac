"""Electrode slots: laser-cut slots in the board between neighbouring electrodes (``matrix.slots``).

The original FlexiTac pad (web/vendor/flexitac-v2/geometry.json, the user's request of 2026-12-24) has a slot
between every two electrodes of both boards, so each electrode strip bends on its own; the generated boards had
none.  A design with ``matrix.slots`` true gets them on both boards (off by default, and absent from the design
and its build identity unless true, so every design without slots keeps its build id; a slotted design adds
:data:`SLOT_VERSION` to its identity as ``slots``).

The rules.  JLCPCB's flex capabilities (https://jlcpcb.com/capabilities/flex-pcb-capabilities, read 2026-12-24)
list "Copper to slots >= 0.3mm" for the laser-cut outline, with an outline tolerance of +/-0.1 mm; their
non-plated slot rule ("Minimum Non-Plated Slot: Not limited. At least 0.2 mm copper clearance") asks less.  The
slots keep the laser rule, :data:`COPPER_CLEARANCE_MM` = 0.3 mm (the user's choice of 2026-12-26), the same as the
routed cutouts (the profile's ``routing.copper_to_cutout_mm``).  The original pad has 0.2 mm (0.6 mm electrodes at
2 mm, 1.0 mm slots; its Gerbers, fpc_design/source/original_jlcpcb_gerbers, were made by JLC); its electrodes take
0.8 mm slots here.  Since JLC sets no width, the narrowest slot is :data:`MIN_WIDTH_MM` = 0.2 mm: it stays at least
0.1 mm open at the 0.1 mm outline tolerance.  So a gap of at least ``2 x 0.3 + 0.2 = 0.8`` mm takes a slot: at the
generator's default electrode fill 0.5 (electrode width = pitch / 2) the smallest pitch is 1.6 mm
(:func:`minimum_pitch`; 1.59 mm leaves a 0.795 mm gap).

The width.  By default (``matrix.slot_width_mm`` absent) each slot is the widest its gap allows: the gap less the
clearance on both sides (0.8 mm in the original pad's 1.4 mm gaps).  ``matrix.slot_width_mm`` sets one width
for every slot of both boards instead, at least :data:`MIN_WIDTH_MM`; each gap must then be at least that width
plus the clearance on both sides.

The construction.  On each board the electrodes are parallel; every two neighbours (across the field) get one
slot, centred in the gap between them.  It runs along the length the two electrodes share, ending the clearance
short of the shorter one's end (where traces leave), with full round ends (a capsule: no corner for a tear to
start from, and a laser cut follows it as a curve).  In a rectangular field a slot longer than
:data:`MAX_SEGMENT_MM` (4 cm) is split into equal pieces joined by :data:`BRIDGE_MM` bridges, which hold the strips
together (the original pad's 63 mm slots are two 31 mm pieces); every slot of a board has them at the same places.
In any other field (a masked one) no slot has a bridge, however long: the electrodes differ in length there, so the
bridges would lie at uneven places and disturb the signal (the user's decision of 2026-12-28).  Each piece is then
checked against every copper feature of the board; a piece nearer than the clearance to one is
shortened from that end, and a piece shorter than :data:`MIN_LENGTH_MM` is dropped.  The slots are appended to
``outline.cutouts`` (so every export and the outline checks take them), ``outline.electrode_slots`` counts them
(the last cutouts), and ``construction.electrode_slots`` records the rule.  The whole-board DRC checks the
copper clearance (``copper_to_slot``), the slots' width (``electrode_slot_width``) and round ends
(``electrode_slot_end_radius``); the active-field margin does not count them (they lie in the field by intent).
"""

from __future__ import annotations

import math
from typing import Any, Mapping

from .drc import _Item
from .geometry import anchored_rect, arc_polygon_rounded_rect, band_ring, rect_bounds, round6
from .layout import Rules, board_metrics

# In the build identity of a slotted design, so files of the same name have the same slots.  /3 (2026-12-28): bridges in
# rectangular fields only, over 40 mm; /2 (2026-12-26, published): 0.3 mm to the copper, every slot over 31 mm bridged;
# /1 (2026-12-24, previews only): 0.2 mm to the copper.
SLOT_VERSION = "electrode-slots/3"
# JLC's copper to slots for the laser-cut outline (see the module docstring; the original pad has 0.2 mm).
COPPER_CLEARANCE_MM = 0.3
# The narrowest slot (JLC sets no width): open by 0.1 mm at the 0.1 mm outline tolerance.
MIN_WIDTH_MM = 0.2
# The widest slot a custom width may ask for (the gap decides what a board takes).
MAX_WIDTH_MM = 10.0
# A slot shorter than this is not cut.
MIN_LENGTH_MM = 1.0
# A rectangular field's longer slots are split into pieces of at most this length joined by bridges (the user's 4 cm of
# 2026-12-28; the original pad: 63 mm slots in two pieces, a 0.87 mm bridge).
MAX_SEGMENT_MM = 40.0
BRIDGE_MM = 1.0
# A piece too near a copper feature is shortened from that end in these steps.
TRIM_STEP_MM = 0.1
_EPSILON = 1e-9


def maximum_width(gap: float) -> float:
    """The widest slot an electrode ``gap`` takes: the gap less the clearance on both sides (may be below the minimum)."""

    return round6(gap - 2 * COPPER_CLEARANCE_MM)


def slot_width(gap: float, width: float | None = None) -> float | None:
    """The width of the slot cut into an electrode ``gap``: ``width`` (a custom width) or, ``None``, the widest the gap
    allows; ``None`` when the gap takes no such slot."""

    widest = maximum_width(gap)
    chosen = widest if width is None else round6(float(width))
    if chosen < MIN_WIDTH_MM - _EPSILON or chosen > widest + _EPSILON:
        return None
    return chosen


def minimum_gap(width: float | None = None) -> float:
    """The narrowest electrode gap that takes a slot (``width``, or the narrowest one): the clearance on both sides and
    the slot."""

    return round6(2 * COPPER_CLEARANCE_MM + (MIN_WIDTH_MM if width is None else max(float(width), MIN_WIDTH_MM)))


def minimum_pitch(fill: float, electrode: Any, width: float | None = None, step: float = 0.01, highest: float = 10.0) -> float | None:
    """The smallest pitch on the ``step`` grid whose gap takes a slot (``width``, or the narrowest one), the electrode
    being ``electrode(pitch, fill)``."""

    needed = minimum_gap(width)
    count = int(round(highest / step))
    for index in range(1, count + 1):
        pitch = round(index * step, 6)
        if pitch - electrode(pitch, fill) >= needed - _EPSILON:
            return pitch
    return None


def design_gaps(design: Mapping[str, Any]) -> dict[str, float]:
    """The electrode gap on each board of a canonical design: ``{"row": pitch_y - taxel_height, "column": ...}``."""

    matrix = design["matrix"]
    return {
        "row": round6(float(matrix["pitch_y_mm"]) - float(matrix["taxel_height_mm"])),
        "column": round6(float(matrix["pitch_x_mm"]) - float(matrix["taxel_width_mm"])),
    }


def _copper_items(board: Mapping[str, Any]) -> list[_Item]:
    copper = board["layers"]["top_copper"]
    items: list[_Item] = []
    for route in copper["routes"]:
        radius = float(route["width_mm"]) / 2
        points = [list(map(float, point)) for point in route["points"]]
        segments = [(a, b) for a, b in zip(points, points[1:]) if math.dist(a, b) > 0] or [(points[0], points[0])]
        items += [_Item("route", route["net"], first=a, second=b, radius=radius) for a, b in segments]
    items += [_Item("pad", pad["net"], box=rect_bounds(pad)) for pad in copper["pads"]]
    items += [_Item("electrode", electrode["net"], box=rect_bounds(electrode)) for electrode in copper["electrodes"]]
    return items


def _capsule(axis: int, across: float, start: float, end: float, radius: float) -> _Item:
    """The slot piece from ``start`` to ``end`` along ``axis`` (its round tips there), centred at ``across``."""

    if axis == 0:  # horizontal electrodes: along x
        first, second = [start + radius, across], [end - radius, across]
    else:
        first, second = [across, start + radius], [across, end - radius]
    return _Item("slot", "", first=first, second=second, radius=radius)


def _clear_piece(axis: int, across: float, start: float, end: float, radius: float, items: list[_Item], needed: float,
                 epsilon: float):
    """``(start, end)`` of the piece shortened until every copper item is at least ``needed`` away (within the DRC's
    ``epsilon``: the slot's points are rounded to the 1e-6 mm grid), or ``None``."""

    while end - start >= max(MIN_LENGTH_MM, 2 * radius) - _EPSILON:
        piece = _capsule(axis, across, start, end, radius)
        x0, y0, x1, y1 = piece.bbox
        near = [
            item for item in items
            if item.bbox[0] < x1 + needed and item.bbox[2] > x0 - needed and item.bbox[1] < y1 + needed and item.bbox[3] > y0 - needed
        ]
        worst = min(near, key=piece.gap, default=None)
        if worst is None or piece.gap(worst) >= needed - epsilon:
            return round6(start), round6(end)
        if (worst.bbox[axis] + worst.bbox[axis + 2]) / 2 < (start + end) / 2:
            start += TRIM_STEP_MM
        else:
            end -= TRIM_STEP_MM
    return None


def add_electrode_slots(board: dict[str, Any], profile: Mapping[str, Any], width: float | None = None,
                        bridged: bool = True) -> int:
    """Cut the slots between ``board``'s neighbouring electrodes (in its canonical frame, before it is turned to its
    tail side), each ``width`` wide or (``None``) the widest its gap allows; the number cut.  ``bridged``: a rectangular
    field, whose slots over :data:`MAX_SEGMENT_MM` get bridges (false for a masked field: none).
    ``outline.electrode_slots`` and ``construction.electrode_slots`` record them."""

    rules = Rules(profile)
    copper_clearance = COPPER_CLEARANCE_MM
    electrodes = board["layers"]["top_copper"]["electrodes"]
    boxes = [rect_bounds(electrode) for electrode in electrodes]
    # Row electrodes run along x (neighbours across y), column electrodes along y.
    axis = 0 if board["role"] == "rows" else 1
    other = 1 - axis
    ordered = sorted(boxes, key=lambda box: box[other])
    items = _copper_items(board)
    rings: list[list[list[float]]] = []
    widths: list[float] = []
    for first, second in zip(ordered, ordered[1:]):
        gap = second[other] - first[other + 2]
        cut = slot_width(gap, width)
        if cut is None:
            continue
        radius = cut / 2
        across = (first[other + 2] + second[other]) / 2
        start = max(first[axis], second[axis]) + copper_clearance
        end = min(first[axis + 2], second[axis + 2]) - copper_clearance
        length = end - start
        if length < max(MIN_LENGTH_MM, cut) - _EPSILON:
            continue
        count = max(1, math.ceil((length + BRIDGE_MM) / (MAX_SEGMENT_MM + BRIDGE_MM) - _EPSILON)) if bridged else 1
        piece_length = (length - (count - 1) * BRIDGE_MM) / count
        for index in range(count):
            piece_start = start + index * (piece_length + BRIDGE_MM)
            cleared = _clear_piece(axis, across, piece_start, piece_start + piece_length, radius, items, copper_clearance, rules.epsilon)
            if cleared is None:
                continue
            low, high = cleared
            bounds = (low, across - radius, high, across + radius) if axis == 0 else (across - radius, low, across + radius, high)
            ring = arc_polygon_rounded_rect(bounds, radius, rules.arc_step)
            rings.append([[round6(x), round6(y)] for x, y in ring])
            widths.append(cut)
    if not rings:
        return 0
    merged = _merge_field_window(board, rules, axis)
    board["outline"].setdefault("cutouts", [])
    board["outline"]["cutouts"].extend(rings)
    board["outline"]["electrode_slots"] = len(rings)
    board.setdefault("construction", {})["electrode_slots"] = {
        "version": SLOT_VERSION,
        "count": len(rings),
        "width": "maximum" if width is None else "custom",
        "width_mm": [round6(min(widths)), round6(max(widths))],
        "copper_clearance_mm": round6(copper_clearance),
        "minimum_width_mm": MIN_WIDTH_MM,
        "maximum_piece_mm": MAX_SEGMENT_MM if bridged else None,
        "bridge_mm": BRIDGE_MM if bridged else None,
        "coverlay": "field_window_merged" if merged else "field_window",
    }
    board["metrics"] = board_metrics(board)
    return len(rings)


def _merge_field_window(board: dict[str, Any], rules: Rules, axis: int) -> bool:
    """One coverlay window over the whole electrode field instead of a window per electrode (the original pad's): a
    slot would otherwise cut each coverlay bridge between two electrodes into slivers.  The window is what
    engine.layout gives a field whose bridges are too narrow: the electrodes' bounds plus the coverlay expansion, or,
    when the electrodes differ in extent (a masked field), the band of their windows (engine.layout's masked field
    window).  ``axis`` is the electrodes' own axis; True when the windows were merged."""

    openings = board["layers"]["top_coverlay_openings"]
    singles = [opening for opening in openings if opening["kind"] == "sensor_electrode_opening"]
    if not singles:
        return False
    electrodes = board["layers"]["top_copper"]["electrodes"]
    grow = rules.expansion
    boxes = [rect_bounds(electrode) for electrode in electrodes]
    window: dict[str, Any] = {
        "kind": "electrode_field_opening", "net": None, "nets": [electrode["net"] for electrode in electrodes],
        "opening_for": electrodes[0]["kind"],
    }
    stack = 1 - axis
    if all(box[axis] == boxes[0][axis] and box[axis + 2] == boxes[0][axis + 2] for box in boxes):
        window.update(anchored_rect(
            min(box[0] for box in boxes) - grow, min(box[1] for box in boxes) - grow,
            max(box[2] for box in boxes) + grow, max(box[3] for box in boxes) + grow, "lower_left",
        ))
    else:
        grown = sorted(
            ((round6(x0 - grow), round6(y0 - grow), round6(x1 + grow), round6(y1 + grow)) for x0, y0, x1, y1 in boxes),
            key=lambda box: box[stack],
        )
        window.update(shape="polygon", points=band_ring(grown, stack))
    board["layers"]["top_coverlay_openings"] = [window] + [opening for opening in openings if opening["kind"] != "sensor_electrode_opening"]
    return True


def slot_rings(board: Mapping[str, Any]) -> tuple[list, list]:
    """``(routed cutouts, electrode slots)`` of a board's ``outline.cutouts`` (the slots are the last ones)."""

    cutouts = list(board["outline"].get("cutouts", []))
    count = int(board["outline"].get("electrode_slots", 0) or 0)
    return (cutouts[: len(cutouts) - count], cutouts[len(cutouts) - count:]) if count else (cutouts, [])
