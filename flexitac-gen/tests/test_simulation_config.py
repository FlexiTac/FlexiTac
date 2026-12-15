"""The sensor as a simulator loads it (surface.simulation): the map's simulation document and the Library's files.

A mapped build carries ``simulation``, the ``rss-flexitac-sensor/v2`` document RoboSimStudio loads
as ``rss.flexitac(sensor="<file>")``: every mapped taxel's centre and normal, row by column, with
no entry where the design's mask keeps none, the taxel size, the face and where it came from; on a
curved face the positions are the curved ones.  ``cli.py surface fit --out`` writes it as
``<build>.sim.json``; the Library ships one per sensor, web/library/sim/<id>.json
(tools/library_sim.py), which its page links.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from surface import api, simulation  # noqa: E402

LIBRARY = ROOT / "web" / "library"


def _mapped(ident: str):
    entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
    parts = json.loads((LIBRARY / "parts.json").read_text(encoding="utf-8"))["parts"]
    variant = entries["variants"][ident]
    fit = json.loads((LIBRARY / variant["fit"]).read_text(encoding="utf-8"))
    mesh = (LIBRARY / parts[variant["part"]]["mesh"]["file"]).read_bytes()
    reply = api.fit(fit["request"], mesh)
    proposal = reply["proposals"][0]
    header = {k: fit["request"][k] for k in ("unit", "name", "selection") if k in fit["request"]}
    header.update(placement=proposal["placement"], design=proposal["design"], options=proposal["placement"]["options"])
    return variant, proposal, api.map_placement(header, mesh)


class TestTheMapsSimulationDocument(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.variant, cls.proposal, cls.mapped = _mapped("seeed-rebot-2mm")
        cls.sim = cls.mapped["simulation"]

    def test_it_names_its_format_build_and_mesh_and_no_hand(self) -> None:
        sim = self.sim
        self.assertEqual("rss-flexitac-sensor/v2", simulation.FORMAT)
        self.assertEqual(simulation.FORMAT, sim["format"])
        self.assertEqual(["format", "id", "pitch_mm", "xyz_mm", "normal", "face_xyz_mm", "source"], list(sim))
        self.assertEqual(["part", "from", "build_id", "mesh_sha256"], list(sim["source"]))
        self.assertEqual(self.mapped["build_id"], sim["source"]["build_id"])
        self.assertEqual(self.mapped["build_id"], sim["id"])
        self.assertEqual(self.mapped["mesh"]["sha256"], sim["source"]["mesh_sha256"])
        # The hand is the simulator's to state: RoboSimStudio finds it by the part.
        self.assertNotIn("mount", sim)

    def test_every_mapped_taxel_is_at_its_row_and_column(self) -> None:
        sim = self.sim
        held = simulation.taxels(sim)
        self.assertEqual(self.mapped["taxel_count"], len(held))
        for t in self.mapped["taxels"]:
            at, out = sim["xyz_mm"][t["row"] - 1][t["column"] - 1], sim["normal"][t["row"] - 1][t["column"] - 1]
            self.assertLess(math.dist(at, t["xyz_mm"]), 1e-6)
            self.assertLess(math.dist(out, t["normal"]), 1e-5)
            self.assertAlmostEqual(1.0, math.hypot(*out), places=5)
        # The taxel size is the distance between neighbours.
        for row in sim["xyz_mm"]:
            for a, b in zip(row, row[1:]):
                if a is not None and b is not None:
                    self.assertAlmostEqual(sim["pitch_mm"], math.dist(a, b), places=4)
        for above, below in zip(sim["xyz_mm"], sim["xyz_mm"][1:]):
            for a, b in zip(above, below):
                if a is not None and b is not None:
                    self.assertAlmostEqual(sim["pitch_mm"], math.dist(a, b), places=4)

    def test_the_rows_keep_the_designs_columns(self) -> None:
        matrix, sim = self.proposal["design"]["matrix"], self.sim
        self.assertEqual((matrix["rows"], matrix["rows"]), (len(sim["xyz_mm"]), len(sim["normal"])))
        self.assertEqual({matrix["columns"]}, {len(row) for grid in (sim["xyz_mm"], sim["normal"]) for row in grid})
        for (lo, hi), row, normals in zip(matrix["mask"], sim["xyz_mm"], sim["normal"]):
            self.assertEqual(list(range(lo, hi + 1)), [c for c, p in enumerate(row, start=1) if p is not None])
            self.assertEqual([p is None for p in row], [n is None for n in normals])
        self.assertGreater(len(sim["face_xyz_mm"]), 2)

    def test_its_text_has_a_taxel_row_to_a_line_and_reads_back(self) -> None:
        text = simulation.dumps(self.sim)
        self.assertEqual(self.sim, json.loads(text))
        rows = len(self.sim["xyz_mm"])
        self.assertEqual(2 * rows + len(self.sim["face_xyz_mm"]) + 17, text.count("\n"))
        self.assertIn('\n "xyz_mm": [\n  [null, ', text)
        # A string of the document's that looks like a marker stays a string, and a hand's matrices take a line a row.
        mount = {"grippers": ["a_hand"], "fingers": [{"body": "left", "T": [[0.001, 0, 0, 0], [0, 0.001, 0, 0], [0, 0, 0.001, 0], [0, 0, 0, 1]]}] * 2}
        odd = dict(self.sim, id="@@0@@", mount=mount)
        self.assertEqual(odd, json.loads(simulation.dumps(odd)))
        self.assertIn('"T": [\n  [0.001, 0, 0, 0],\n', simulation.dumps(odd))
        self.assertEqual("@@0@@", odd["id"])


class TestACurvedFace(unittest.TestCase):
    """The I2RT fingertip's face is developable, not flat: the document holds the taxels where they are."""

    def test_the_taxels_keep_their_place_on_the_curve(self) -> None:
        _, _, mapped = _mapped("i2rt-yam-2mm")
        sim = mapped["simulation"]
        held = simulation.taxels(sim)
        miss = simulation.lattice(held)[3]
        self.assertGreater(miss, 0.3)  # the flat grid nearest them misses them by 0.57 mm
        self.assertLess(miss, 1.0)
        for t in mapped["taxels"]:
            self.assertLess(math.dist(sim["xyz_mm"][t["row"] - 1][t["column"] - 1], t["xyz_mm"]), 1e-6)
        normals = {tuple(t["normal"]) for t in held}
        self.assertGreater(len(normals), 2)  # and which way each faces
        turned = max(math.degrees(math.acos(max(-1.0, min(1.0, sum(a * b for a, b in zip(held[0]["normal"], n)))))) for n in normals)
        self.assertGreater(turned, 2.0)


class TestTheCliWritesIt(unittest.TestCase):
    def test_surface_fit_out_writes_the_sim_json(self) -> None:
        fit = json.loads((LIBRARY / "fits" / "seeed-rebot-2mm.json").read_text(encoding="utf-8"))
        request = fit["request"]
        with tempfile.TemporaryDirectory() as tmp:
            ops, options, out = Path(tmp) / "ops.json", Path(tmp) / "options.json", Path(tmp) / "out"
            ops.write_text(json.dumps({"ops": request["selection"]["ops"]}))
            options.write_text(json.dumps(request["options"]))
            base = ",".join(str(v) for v in request["base"]["point_xyz"])
            run = subprocess.run(
                [sys.executable, "-B", str(ROOT / "cli.py"), "surface", "fit", str(LIBRARY / "meshes" / "seeed-rebot.stl"),
                 "--unit", "mm", "--ops", str(ops), f"--base={base}", "--options", str(options), "--out", str(out)],
                capture_output=True, text=True, timeout=600, check=False,
            )  # fmt: skip
            self.assertEqual(0, run.returncode, run.stderr[-2000:])
            files = json.loads(run.stdout)["files"]
            text = Path(files["simulation"]).read_text()
            sim = json.loads(text)
            self.assertEqual(simulation.FORMAT, sim["format"])
            self.assertEqual(simulation.dumps(sim), text)
            self.assertTrue(files["simulation"].endswith(".sim.json"))
            self.assertNotIn("simulation", json.loads(Path(files["taxel_map"]).read_text()))


class TestTheLibrarysFiles(unittest.TestCase):
    def test_every_sensor_has_its_simulation_config(self) -> None:
        entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
        for ident, variant in entries["variants"].items():
            with self.subTest(sensor=ident):
                text = (LIBRARY / "sim" / f"{ident}.json").read_text(encoding="utf-8")
                sim = json.loads(text)
                self.assertEqual(simulation.FORMAT, sim["format"])
                self.assertEqual(simulation.dumps(sim), text)
                self.assertEqual((ident, variant["part"], variant["build_id"]), (sim["id"], sim["source"]["part"], sim["source"]["build_id"]))
                self.assertEqual((variant["rows"], variant["columns"], variant["taxels"]),
                                 (len(sim["xyz_mm"]), len(sim["xyz_mm"][0]), len(simulation.taxels(sim))))  # fmt: skip
                self.assertEqual(float(variant["pitch_mm"]), sim["pitch_mm"])
                self.assertNotIn("mount", sim)

    def test_two_files_are_what_the_engine_builds_now(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import library_sim

        entries = json.loads((LIBRARY / "entries.json").read_text(encoding="utf-8"))
        parts = json.loads((LIBRARY / "parts.json").read_text(encoding="utf-8"))["parts"]
        for ident in ("seeed-rebot-2mm", "robotiq-2f-85-1mm"):
            with self.subTest(sensor=ident):
                text = library_sim.document(ident, entries["variants"][ident], parts)
                self.assertEqual(text, (LIBRARY / "sim" / f"{ident}.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
