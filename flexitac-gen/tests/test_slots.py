"""The electrode slots (engine.slots, ``matrix.slots``; the user's request of 2026-12-24).

The original FlexiTac pad has a slot between every two electrodes; the generator cuts them on request only.  These
tests hold: no slots by default and every unslotted build id unchanged; the slots' geometry (JLC's 0.3 mm copper
to slots, the width, the round ends, the bridges, the coverlay's one field window); the width, by default the widest
each gap allows (0.8 mm in the original pad's 1.4 mm gaps, which have 1.0 mm slots) or one custom width; the smallest
pitch that takes them (1.6 mm at the default fill 0.5, the "minimum resolution"), found by building at it and one
0.01 mm step below at several fills; the fit options and their echo; the exports.
"""

from __future__ import annotations

import copy
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine import slots  # noqa: E402
from engine.core import default_design, generate_design, template_identity  # noqa: E402
from engine.geometry import bounds_of  # noqa: E402
from exporters.direct_gerber import build_exports  # noqa: E402
from surface import fit  # noqa: E402
from surface.errors import SurfaceError  # noqa: E402

LIBRARY = ROOT / "web" / "library"


def library_design(ident: str) -> dict:
    entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))["variants"]
    record = json.loads((LIBRARY / entries[ident]["fit"]).read_text(encoding="utf-8"))
    return copy.deepcopy(record["reply"]["proposals"][0]["design"]), entries[ident]["build_id"]


def rectangle(rows: int, columns: int, pitch: float, fill: float = 0.5, row_sides: str | None = None, slotted: bool = True) -> dict:
    """A generic rectangular design at ``pitch`` with the fit's electrodes (surface.fit._electrode)."""

    design = default_design("generic_matrix_v1")
    width = fit._electrode(pitch, fill)
    design["matrix"].update(rows=rows, columns=columns, pitch_x_mm=pitch, pitch_y_mm=pitch, taxel_width_mm=width, taxel_height_mm=width)
    design["connector"] = {"row_pins": None, "column_pins": None}
    if row_sides is not None:
        design["routing"]["row_sides"] = row_sides
    if slotted:
        design["matrix"]["slots"] = True
    return design


def slot_rings(board: dict) -> list:
    count = board["outline"].get("electrode_slots", 0)
    return board["outline"]["cutouts"][len(board["outline"]["cutouts"]) - count:] if count else []


class DefaultTests(unittest.TestCase):
    def test_no_slots_by_default_and_the_build_ids_hold(self) -> None:
        design, build_id = library_design("seeed-rebot-2mm")
        for value in (None, False):
            given = copy.deepcopy(design)
            if value is not None:
                given["matrix"]["slots"] = value
            result = generate_design(given)
            with self.subTest(slots=value):
                self.assertTrue(result["ok"])
                self.assertEqual(build_id, result["manifest"]["build_id"])
                self.assertNotIn("slots", result["design"]["matrix"])
                for board in result["boards"].values():
                    self.assertNotIn("electrode_slots", board["outline"])
                    self.assertNotIn("electrode_slot_width", board["verification"]["checks"])
        normalized = generate_design(dict(design, matrix=dict(design["matrix"], slots=False)))["validation"]["normalization"]
        self.assertIn({"field": "matrix.slots", "from": False, "to": None, "reason": "no slots is the default design"}, normalized["values_normalized"])

    def test_a_slotted_design_has_its_own_identity(self) -> None:
        design, build_id = library_design("seeed-rebot-2mm")
        design["matrix"]["slots"] = True
        result = generate_design(design)
        self.assertTrue(result["ok"], result["validation"]["errors"])
        self.assertNotEqual(build_id, result["manifest"]["build_id"])
        self.assertIs(result["design"]["matrix"]["slots"], True)
        self.assertEqual(slots.SLOT_VERSION, template_identity(result["design"])["slots"])

    def test_anything_but_true_or_false_is_refused(self) -> None:
        design, _ = library_design("seeed-rebot-2mm")
        for value in ("yes", 1, "true"):
            design["matrix"]["slots"] = value
            result = generate_design(design)
            with self.subTest(value=value):
                self.assertFalse(result["ok"])
                self.assertIn("E_SLOTS_TYPE", [issue["code"] for issue in result["validation"]["errors"]])


class GeometryTests(unittest.TestCase):
    def test_the_slots_keep_the_clearance_and_end_round(self) -> None:
        design, _ = library_design("seeed-rebot-2mm")
        design["matrix"]["slots"] = True
        result = generate_design(design)
        self.assertTrue(result["ok"])
        for key, board in result["boards"].items():
            checks = board["verification"]["checks"]
            with self.subTest(board=key):
                self.assertGreater(board["outline"]["electrode_slots"], 0)
                self.assertTrue(checks["copper_to_slot"]["passed"])
                self.assertEqual(slots.COPPER_CLEARANCE_MM, checks["copper_to_slot"]["required_mm"])
                self.assertAlmostEqual(0.3, checks["copper_to_slot"]["measured_mm"], places=6)
                self.assertTrue(checks["copper_to_cutout"]["passed"])  # the routed cutouts' record, apart from the slots'
                self.assertEqual(0.4, checks["electrode_slot_width"]["measured_mm"])
                self.assertTrue(checks["electrode_slot_end_radius"]["passed"])
                self.assertTrue(checks["active_field_margin"]["passed"])
                record = board["construction"]["electrode_slots"]
                self.assertEqual((slots.SLOT_VERSION, "maximum", [0.4, 0.4], 0.3),
                                 (record["version"], record["width"], record["width_mm"], record["copper_clearance_mm"]))

    def test_the_widest_slot_is_the_gap_less_both_clearances(self) -> None:
        # Fill 0.5: a gap of pitch / 2, the slot 0.6 mm narrower; no cap.
        for pitch, width in ((1.6, 0.2), (2.0, 0.4), (3.0, 0.9), (4.0, 1.4)):
            result = generate_design(rectangle(4, 4, pitch))
            with self.subTest(pitch=pitch):
                self.assertTrue(result["ok"], result["validation"]["errors"])
                for board in result["boards"].values():
                    self.assertEqual([width, width], board["construction"]["electrode_slots"]["width_mm"])

    def test_the_original_pads_electrodes_get_slots_0_3_mm_from_the_copper(self) -> None:
        # web/vendor/flexitac-v2: 0.6 mm electrodes at 2 mm (fill 0.3), 1.0 mm slots, 0.2 mm to the copper; here the
        # same 1.4 mm gaps take 0.8 mm slots, 0.3 mm from the copper (JLC's copper to slots, the user's choice of 2026-12-26).
        original = json.loads((ROOT / "web" / "vendor" / "flexitac-v2" / "geometry.json").read_text(encoding="utf-8"))
        bottom = original["boards"]["bottom"]
        widths = {round(y1 - y0, 3) for _, y0, _, y1 in bottom["slots"]}
        electrode = {round(y1 - y0, 3) for _, y0, _, y1 in bottom["electrodes"]}
        self.assertEqual(({1.0}, {0.6}), (widths, electrode))
        result = generate_design(rectangle(12, 32, 2.0, fill=0.3))
        self.assertTrue(result["ok"], result["validation"]["errors"])
        for board in result["boards"].values():
            self.assertEqual([0.8, 0.8], board["construction"]["electrode_slots"]["width_mm"])

    def test_a_slot_lies_between_two_neighbours_along_their_shared_length(self) -> None:
        result = generate_design(rectangle(6, 5, 2.0))
        self.assertTrue(result["ok"])
        for key, board in result["boards"].items():
            rings = slot_rings(board)
            electrodes = board["layers"]["top_copper"]["electrodes"]
            with self.subTest(board=key):
                self.assertEqual(len(electrodes) - 1, len(rings))  # 5 or 4 mm long strips: one piece each
                for ring in rings:
                    x0, y0, x1, y1 = bounds_of(ring)
                    self.assertAlmostEqual(0.4, min(x1 - x0, y1 - y0), places=6)

    def test_a_rectangular_fields_slots_over_4_cm_are_bridged_at_the_same_places(self) -> None:
        # Rows of 20, 21, 32 and 64 columns at 2 mm: slots of 38.8, 40.8, 62.8 and 126.8 mm (each
        # electrode reaches 0.2 mm past its last taxels, the slot ends 0.3 mm short of it).
        for columns, pieces in ((20, 1), (21, 2), (32, 2), (64, 4)):
            result = generate_design(rectangle(4, columns, 2.0))
            self.assertTrue(result["ok"], result["validation"]["errors"])
            board = next(board for board in result["boards"].values() if board["role"] == "rows")
            boxes = [(min(b[0], b[2]), max(b[0], b[2]), round(b[1], 3)) for b in map(bounds_of, slot_rings(board))]
            by_slot = {}
            for low, high, across in boxes:
                by_slot.setdefault(across, []).append((round(low, 4), round(high, 4)))
            with self.subTest(columns=columns):
                self.assertEqual([pieces] * 3, [len(slot) for slot in by_slot.values()])
                places = [sorted(slot) for slot in by_slot.values()]
                self.assertEqual([places[0]] * 3, places)
                self.assertAlmostEqual(2.0 * columns - 1.0 + 0.4 - 0.6, places[0][-1][1] - places[0][0][0], places=3)
                self.assertLessEqual(max(high - low for low, high in places[0]), 40.0 + 1e-6)
                for (_, end), (start, _) in zip(places[0], places[0][1:]):
                    self.assertAlmostEqual(slots.BRIDGE_MM, start - end, places=3)
                record = board["construction"]["electrode_slots"]
                self.assertEqual((40.0, 1.0), (record["maximum_piece_mm"], record["bridge_mm"]))

    def test_any_other_fields_slots_have_no_bridge(self) -> None:
        # The user's decision of 2026-12-28: bridges at the uneven places of a tapered field disturb the signal.
        longest = 0.0
        for ident in ("arx-x5-2mm", "umi-pointed-tip2-2mm", "agilex-piper-2mm"):
            design, _ = library_design(ident)
            self.assertIsNotNone(design["matrix"]["mask"])
            design["matrix"]["slots"] = True
            result = generate_design(design)
            self.assertTrue(result["ok"], result["validation"]["errors"])
            for key, board in result["boards"].items():
                rings = slot_rings(board)
                stack = 1 if board["role"] == "rows" else 0  # across the slots, in the board's own frame
                gaps = {round(bounds_of(ring)[stack], 3) for ring in rings}
                with self.subTest(sensor=ident, board=key):
                    self.assertEqual(len(rings), len(gaps))  # one whole slot in each gap that has one
                    record = board["construction"]["electrode_slots"]
                    self.assertEqual((None, None), (record["maximum_piece_mm"], record["bridge_mm"]))
                    longest = max([longest, *(max(x1 - x0, y1 - y0) for x0, y0, x1, y1 in map(bounds_of, rings))])
        self.assertGreater(longest, slots.MAX_SEGMENT_MM)

    def test_the_coverlay_opens_one_window_over_the_slotted_field(self) -> None:
        # At 2 mm each electrode has its own coverlay window; a slot would cut each bridge between two into slivers, so
        # a slotted board has one window over the field (the original pad's), the slots inside it.
        plain = generate_design(rectangle(6, 5, 2.0, slotted=False))
        slotted = generate_design(rectangle(6, 5, 2.0))
        for key, board in slotted["boards"].items():
            kinds = [opening["kind"] for opening in board["layers"]["top_coverlay_openings"]]
            plain_kinds = [opening["kind"] for opening in plain["boards"][key]["layers"]["top_coverlay_openings"]]
            with self.subTest(board=key):
                self.assertIn("sensor_electrode_opening", plain_kinds)
                self.assertNotIn("sensor_electrode_opening", kinds)
                self.assertEqual(1, kinds.count("electrode_field_opening"))
                self.assertEqual("field_window_merged", board["construction"]["electrode_slots"]["coverlay"])
                checks = board["verification"]["checks"]
                self.assertTrue(checks["coverlay_openings_inside_outline"]["passed"])
                self.assertTrue(checks["contact_exposure"]["passed"])

    def test_both_row_trace_constructions_take_the_slots(self) -> None:
        for sides in ("channel", "both", "left"):
            result = generate_design(rectangle(8, 6, 2.0, row_sides=sides))
            with self.subTest(row_sides=sides):
                self.assertTrue(result["ok"], result["validation"]["errors"])
                self.assertTrue(all(board["outline"]["electrode_slots"] > 0 for board in result["boards"].values()))

    def test_a_masked_field_takes_the_slots(self) -> None:
        design, _ = library_design("agilex-piper-2mm")
        self.assertIn("mask", design["matrix"])
        design["matrix"]["slots"] = True
        result = generate_design(design)
        self.assertTrue(result["ok"], result["validation"]["errors"])
        for board in result["boards"].values():
            self.assertGreater(board["outline"]["electrode_slots"], 0)
            self.assertTrue(board["verification"]["all_checks_passed"])


class WidthTests(unittest.TestCase):
    """matrix.slot_width_mm: one custom width instead of the widest each gap allows."""

    def test_a_custom_width_cuts_every_slot_that_wide(self) -> None:
        widest = generate_design(rectangle(6, 5, 2.0))
        custom = generate_design(dict(rectangle(6, 5, 2.0), matrix=dict(rectangle(6, 5, 2.0)["matrix"], slot_width_mm=0.3)))
        self.assertTrue(custom["ok"], custom["validation"]["errors"])
        self.assertNotEqual(widest["manifest"]["build_id"], custom["manifest"]["build_id"])
        self.assertEqual(0.3, custom["design"]["matrix"]["slot_width_mm"])
        for board in custom["boards"].values():
            record = board["construction"]["electrode_slots"]
            self.assertEqual(("custom", [0.3, 0.3]), (record["width"], record["width_mm"]))
            for ring in slot_rings(board):
                x0, y0, x1, y1 = bounds_of(ring)
                self.assertAlmostEqual(0.3, min(x1 - x0, y1 - y0), places=6)

    def test_null_is_the_widest(self) -> None:
        design = rectangle(6, 5, 2.0)
        widest = generate_design(design)
        design["matrix"]["slot_width_mm"] = None
        result = generate_design(design)
        self.assertEqual(widest["manifest"]["build_id"], result["manifest"]["build_id"])
        self.assertNotIn("slot_width_mm", result["design"]["matrix"])

    def test_the_maximum_of_the_gap_is_the_widest_custom_width(self) -> None:
        design = rectangle(6, 5, 2.0)
        design["matrix"]["slot_width_mm"] = 0.4
        self.assertTrue(generate_design(design)["ok"])
        design["matrix"]["slot_width_mm"] = 0.41
        result = generate_design(design)
        self.assertFalse(result["ok"])
        issue = result["validation"]["errors"][0]
        self.assertEqual(("E_SLOTS_GAP", "matrix.slot_width_mm"), (issue["code"], issue["field"]))
        self.assertIn("the widest slot 0.4 mm", issue["message"])

    def test_a_width_needs_the_slots_and_a_number_of_the_range(self) -> None:
        for slotted, width, code in ((False, 0.3, "E_SLOTS_WIDTH_ALONE"), (True, 0.1, "E_SLOTS_WIDTH"), (True, 0.19, "E_SLOTS_WIDTH"),
                                     (True, 10.5, "E_SLOTS_WIDTH"), (True, "0.3", "E_SLOTS_WIDTH"), (True, True, "E_SLOTS_WIDTH"),
                                     (True, 10**400, "E_SLOTS_WIDTH")):
            design = rectangle(6, 5, 2.0, slotted=slotted)
            design["matrix"]["slot_width_mm"] = width
            result = generate_design(design)
            with self.subTest(slots=slotted, width=width):
                self.assertFalse(result["ok"])
                self.assertEqual([code], [issue["code"] for issue in result["validation"]["errors"]])


class MinimumPitchTests(unittest.TestCase):
    """The smallest pitch that takes slots: built at it, refused one 0.01 mm step below (E_SLOTS_GAP)."""

    def test_one_point_six_millimetres_at_the_default_fill(self) -> None:
        self.assertEqual(0.3, slots.COPPER_CLEARANCE_MM)
        self.assertEqual(0.8, slots.minimum_gap())
        self.assertEqual(1.6, fit.slot_minimum_pitch(0.5))
        self.assertEqual(1.6, fit.slot_minimum_pitch(fit.DEFAULT_OPTIONS["fill"]))
        # A custom width raises it: 0.6 mm slots need a 1.2 mm gap, 2.4 mm at fill 0.5.
        self.assertEqual(1.2, slots.minimum_gap(0.6))
        self.assertEqual(2.4, fit.slot_minimum_pitch(0.5, 0.6))

    def test_built_at_the_minimum_and_refused_below_it(self) -> None:
        for fill, lowest in ((0.3, 1.15), (0.4, 1.34), (0.5, 1.6), (0.6, 2.0), (0.7, 2.67)):
            self.assertEqual(lowest, fit.slot_minimum_pitch(fill))
            at = generate_design(rectangle(4, 4, lowest, fill))
            below = generate_design(rectangle(4, 4, round(lowest - fit.PITCH_STEP_MM, 2), fill))
            with self.subTest(fill=fill, pitch=lowest):
                self.assertTrue(at["ok"], at["validation"]["errors"])
                for board in at["boards"].values():
                    self.assertTrue(board["verification"]["checks"]["copper_to_slot"]["passed"])
                    self.assertGreaterEqual(board["construction"]["electrode_slots"]["width_mm"][0], slots.MIN_WIDTH_MM)
                self.assertFalse(below["ok"])
                self.assertEqual(["E_SLOTS_GAP"], [issue["code"] for issue in below["validation"]["errors"]])

    def test_no_pitch_takes_slots_at_a_high_fill(self) -> None:
        self.assertIsNone(fit.slot_minimum_pitch(0.95))


class FitOptionTests(unittest.TestCase):
    def test_none_is_not_echoed_and_between_is(self) -> None:
        self.assertNotIn("slots", fit.parse_options({}))
        self.assertNotIn("slots", fit.parse_options({"slots": "none"}))
        self.assertEqual("between", fit.parse_options({"slots": "between"})["slots"])
        self.assertNotIn("slot_width_mm", fit.parse_options({"slots": "between"}))
        with self.assertRaises(SurfaceError):
            fit.parse_options({"slots": True})

    def test_a_fixed_pitch_below_the_minimum_is_refused(self) -> None:
        with self.assertRaises(SurfaceError) as raised:
            fit.parse_options({"slots": "between", "pitch_mm": 1.59})
        self.assertIn("at least 1.6 mm", str(raised.exception))
        self.assertEqual(1.59, fit.parse_options({"slots": "between", "pitch_mm": 1.59, "fill": 0.3})["pitch_mm"])

    def test_a_searched_objective_starts_at_the_minimum(self) -> None:
        options = fit.parse_options({"slots": "between", "objective": "max_taxels", "min_pitch_mm": 1.0})
        self.assertEqual(1.6, options["min_pitch_mm"])
        self.assertEqual(2.5, fit.parse_options({"slots": "between", "objective": "max_area", "min_pitch_mm": 2.5})["min_pitch_mm"])

    def test_the_slot_width_option(self) -> None:
        self.assertEqual(0.4, fit.parse_options({"slots": "between", "slot_width_mm": 0.4})["slot_width_mm"])
        for options in ({"slot_width_mm": 0.5}, {"slots": "none", "slot_width_mm": 0.5}, {"slots": "between", "slot_width_mm": 0.1},
                        {"slots": "between", "slot_width_mm": "0.5"}):
            with self.subTest(options=options), self.assertRaises(SurfaceError):
                fit.parse_options(options)
        # Wider than the fixed pitch's gap takes: refused with the pitch it needs; a searched objective starts there.
        with self.assertRaises(SurfaceError) as raised:
            fit.parse_options({"slots": "between", "slot_width_mm": 0.7})
        self.assertIn("at least 2.6 mm", str(raised.exception))
        self.assertIn("the widest slot 0.4 mm", str(raised.exception))
        self.assertEqual(2.6, fit.parse_options({"slots": "between", "slot_width_mm": 0.7, "objective": "max_taxels"})["min_pitch_mm"])

    def test_the_designs_of_a_slotted_fit_carry_the_slots(self) -> None:
        options = fit.parse_options({"slots": "between"})
        design = fit.design_for(4, 4, 2.0, 2.0, options, "rows_top", "default")
        self.assertIs(True, design["matrix"]["slots"])
        self.assertNotIn("slot_width_mm", design["matrix"])
        self.assertNotIn("slots", fit.design_for(4, 4, 2.0, 2.0, fit.parse_options({}), "rows_top", "default")["matrix"])
        custom = fit.design_for(4, 4, 2.0, 2.0, fit.parse_options({"slots": "between", "slot_width_mm": 0.4}), "rows_top", "default")
        self.assertEqual(0.4, custom["matrix"]["slot_width_mm"])


class PreviewTests(unittest.TestCase):
    def test_the_preview_draws_the_slots_over_the_coverlay_window(self) -> None:
        # The window over the whole field hid the slots drawn before it (the user's report of 2026-12-28: no slots on the
        # Row and Column cards, slots in the stacked view); with nothing drawn after them, they show in every view.
        masked, _ = library_design("arx-x5-2mm")
        masked["matrix"]["slots"] = True
        for name, design in (("rectangle", rectangle(6, 5, 2.0)), ("masked", masked)):
            result = generate_design(design)
            self.assertTrue(result["ok"], result["validation"]["errors"])
            for key, board in result["boards"].items():
                root = ElementTree.fromstring(board["svg"])
                drawn = [node.get("class") for node in root.find("{http://www.w3.org/2000/svg}g") if node.get("class") != "pin1-marker"]
                count = board["outline"]["electrode_slots"]
                with self.subTest(design=name, board=key):
                    self.assertGreater(count, 0)
                    self.assertEqual(["cutout"] * count, drawn[-count:])
                    self.assertEqual(len(board["outline"]["cutouts"]), drawn.count("cutout"))
                    self.assertIn("opening", drawn[:-count])


class ExportTests(unittest.TestCase):
    def test_the_outline_layer_and_the_order_notes_carry_the_slots(self) -> None:
        result = generate_design(rectangle(6, 5, 2.0))
        exports = build_exports(result)
        for key, side in (("top_fpc_gerber_zip", "top"), ("bottom_fpc_gerber_zip", "bottom")):
            board = next(board for board in result["boards"].values() if board["physical_side"] == side)
            archive = zipfile.ZipFile(io.BytesIO(exports[key]))
            outline = archive.read("Gerber_BoardOutlineLayer.GKO").decode()
            notes = archive.read("ORDER_NOTES.txt").decode()
            with self.subTest(board=side):
                self.assertEqual(1 + len(board["outline"]["cutouts"]), outline.count("D02*"))
                self.assertIn(f"Electrode slots: {board['outline']['electrode_slots']} slots between the electrodes", " ".join(notes.split()))


if __name__ == "__main__":
    unittest.main()
