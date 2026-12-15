"""The sensor as a simulator loads it: ``rss-flexitac-sensor/v2``.

A mapped build (:func:`surface.place.map_route`) states every taxel on the part.  This is that
sensor as a simulator needs it and nothing more, on a flat face or a curved one, in the part's
millimetres (the STL's frame):

- ``pitch_mm``: the taxel size.  An FPC does not stretch, so it is the same along a curved face.
- ``xyz_mm`` and ``normal``: ``rows x cols x 3``, each taxel's centre and its outward unit normal;
  ``null`` where the readout has a line and the face no taxel (the design's mask).  ``[r][c]`` is
  the readout's row ``r + 1``, column ``c + 1``, so a frame read off the real sensor and a
  simulated one line up entry for entry.  Row 1 is the row furthest from the tails, at the end
  of the face opposite the base edge: the fingertip when the base edge is at the finger's root.
  A centre is on the part's mesh and its normal is that of the facet it lies on: one normal over
  a facet, stepping at a facet's edge.
- ``face_xyz_mm``: the selected face's outline.
- ``source``: the part it was fitted to (a Library id, when it was), the build id (the
  manufactured FPC's) and the part mesh's SHA-256.

The row and column counts, the columns each row keeps and how flat the face is are read off the
two arrays (:func:`lattice`: the flat grid nearest the taxels and how far they miss it, 0.57 mm on
the I2RT fingertip's developable face).  A simulator decides by that miss how to lay the film:
RoboSimStudio lays a sensor within 1 mm of flat as a flat film, and one further from flat as a
curved film, each taxel where this file puts it and facing its own normal (on rigid fingers).

The format is RoboSimStudio's own (``robosimstudio_materials/flexitac/gen.py``), which reads this
file as it is (``rss.flexitac(sensor="<file>")``) and ships the Library's designs in it, the same
taxels with the hand written in: ``mount``, the robot hand the sensor is on and the part's place on
each of its two fingers.  That is the simulator's to state, a hand being its model: a file written here names no
hand, RoboSimStudio finds the one that carries the part by ``source`` (the part, the mesh's
SHA-256), and a robot whose hand does not carry it is refused.  A file is one sensor on one face: a
hand takes several, one to a face of its fingers.

``rss-flexitac-sensor/v1``, written here until 2026-11-28, held the flat grid alone (its origin
and steps, the row spans, ``flat_within_mm``); RoboSimStudio still reads one whose
``flat_within_mm`` is 1 mm or less, and refuses one beyond it: the curve is not in a v1 file, and
the sensor has to be saved again.
"""

from __future__ import annotations

import json
import math
from typing import Any, Mapping, Sequence

FORMAT = "rss-flexitac-sensor/v2"
LOAD = 'rss.flexitac(sensor="<this file>")'


def _solve3(m: Sequence[Sequence[float]], v: Sequence[float]) -> list:
    """``m x = v`` for a 3 x 3 ``m`` (Gaussian elimination with partial pivoting)."""
    a = [list(map(float, row)) + [float(b)] for row, b in zip(m, v)]
    for col in range(3):
        pivot = max(range(col, 3), key=lambda r: abs(a[r][col]))
        if abs(a[pivot][col]) < 1e-12:
            raise ValueError("the taxel grid is degenerate (fewer than two rows or two columns of taxels)")
        a[col], a[pivot] = a[pivot], a[col]
        for r in range(3):
            if r != col:
                f = a[r][col] / a[col][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [a[i][3] / a[i][i] for i in range(3)]


def lattice(taxels: Sequence[Mapping[str, Any]]) -> tuple:
    """``(origin, row_step, col_step, miss)`` [mm]: ``xyz ~ origin + (row - 1) row_step + (column - 1) col_step``.

    The flat grid nearest the taxels, by least squares over every one; ``miss`` is the worst taxel's
    distance from it (0 on a flat face).
    """
    rows = [float(t["row"]) - 1.0 for t in taxels]
    cols = [float(t["column"]) - 1.0 for t in taxels]
    n = float(len(taxels))
    sr, sc = sum(rows), sum(cols)
    m = [[n, sr, sc], [sr, sum(r * r for r in rows), sum(r * c for r, c in zip(rows, cols))],
         [sc, sum(r * c for r, c in zip(rows, cols)), sum(c * c for c in cols)]]  # fmt: skip
    coef = []
    for k in range(3):
        x = [float(t["xyz_mm"][k]) for t in taxels]
        coef.append(_solve3(m, [sum(x), sum(r * v for r, v in zip(rows, x)), sum(c * v for c, v in zip(cols, x))]))
    origin = [coef[k][0] for k in range(3)]
    row_step = [coef[k][1] for k in range(3)]
    col_step = [coef[k][2] for k in range(3)]
    miss = 0.0
    for t, r, c in zip(taxels, rows, cols):
        p = [origin[k] + r * row_step[k] + c * col_step[k] for k in range(3)]
        miss = max(miss, math.dist(p, [float(x) for x in t["xyz_mm"]]))
    return origin, row_step, col_step, miss


def _tidy(x: float, digits: int) -> float:
    return round(float(x), digits) + 0.0  # no -0.0


def sensor_config(
    mapped: Mapping[str, Any],
    design: Mapping[str, Any],
    face_xyz: Sequence[Sequence[float]] = (),
    *,
    ident: str = "",
    part: str = "",
    source: str = "",
) -> dict:
    """The ``rss-flexitac-sensor/v2`` document of a mapped build.

    ``mapped`` is :func:`surface.place.map_route`'s result (its taxels and mesh), ``design`` the
    build's design (its matrix), ``face_xyz`` the selected face's outline [mm, the STL's frame].
    ``ident`` names it (the build id when empty); ``part`` is the Library part it was fitted to,
    when it was.  Positions are kept to a nanometre and normals to six decimals, the outline to a
    tenth of a micrometre.  A grid of one row or one column, or one whose taxels are not square,
    has none (``ValueError``).
    """
    matrix = design["matrix"]
    R, C = int(matrix["rows"]), int(matrix["columns"])
    pitch = float(matrix["pitch_x_mm"])
    if abs(pitch - float(matrix.get("pitch_y_mm", pitch))) > 1e-9:
        raise ValueError("the taxels are not square (one pitch_mm states their size)")
    taxels = mapped["taxels"]
    lattice(taxels)  # refuses a degenerate grid
    xyz: list = [[None] * C for _ in range(R)]
    normal: list = [[None] * C for _ in range(R)]
    for t in taxels:
        r, c = int(t["row"]) - 1, int(t["column"]) - 1
        n = [float(x) for x in t["normal"]]
        length = math.sqrt(sum(x * x for x in n)) or 1.0
        xyz[r][c] = [_tidy(x, 6) for x in t["xyz_mm"]]
        normal[r][c] = [_tidy(x / length, 6) for x in n]
    build_id = str(mapped["build_id"])
    # The outline as a fit's reply states it (selection.outline_xyz, six decimals), then to a tenth of a micrometre:
    # the same numbers whether a file is made from the map or from the fit.
    face = [[_tidy(_tidy(c, 6), 4) for c in p] for p in face_xyz]
    return {
        "format": FORMAT,
        "id": ident or build_id,
        "pitch_mm": pitch,
        "xyz_mm": xyz,
        "normal": normal,
        **({"face_xyz_mm": face} if face else {}),
        "source": {
            "part": part,
            "from": source or f"FlexiTac-Gen build {build_id}",
            "build_id": build_id,
            "mesh_sha256": str(mapped["mesh"]["sha256"]),
        },
    }


def taxels(document: Mapping[str, Any]) -> list:
    """The taxels a document holds, row by row: ``{"row", "column", "xyz_mm", "normal"}``, 1-based."""
    return [
        {"row": r, "column": c, "xyz_mm": p, "normal": document["normal"][r - 1][c - 1]}
        for r, row in enumerate(document["xyz_mm"], start=1)
        for c, p in enumerate(row, start=1)
        if p is not None
    ]


def dumps(document: Mapping[str, Any]) -> str:
    """``document`` as its file's text: one taxel row, one outline vertex and one matrix row to a line.

    The text RoboSimStudio writes for the same sensor (its ``gen.dumps``), so a file is the same
    whichever of the two wrote it.
    """
    doc = dict(document)
    blocks: dict = {}
    mark = "@@"
    while mark in json.dumps(doc):  # a marker no string of the document holds
        mark += "@"

    def block(rows: Sequence[Any]) -> str:
        key = f"{mark}{len(blocks)}{mark}"
        blocks[f'"{key}"'] = "[\n" + ",\n".join("  " + json.dumps(row) for row in rows) + "\n ]"
        return key

    for name in ("xyz_mm", "normal", "face_xyz_mm"):
        if name in doc:
            doc[name] = block(doc[name])
    if doc.get("mount"):  # a file RoboSimStudio put on a hand
        doc["mount"] = dict(doc["mount"], fingers=[dict(f, T=block(f["T"])) for f in doc["mount"]["fingers"]])
    text = json.dumps(doc, indent=1)
    for key, body in blocks.items():
        text = text.replace(key, body)
    return text + "\n"
