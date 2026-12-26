"""The borders of the 20 arrondissements for the game: rewrites the tables in scripts/paris/paris_districts.gd.

    python tools/paris/districts.py

They come from BD TOPO (IGN, Licence Ouverte 2.0), like the buildings and streets; fetch.py downloads them. The city's own file of the
arrondissements is under the ODbL: keep it out (docs/CREDITS.md). Neighbours are simplified together, so that they keep the same border.
"""
import json
import os

import numpy as np
import shapely
from shapely.geometry import shape

import sources

GAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts", "paris", "paris_districts.gd")
FIRST, LAST = "## Made by tools/paris/districts.py, down to POLYS.\n", "\n}\n"
COARSE = 12.0              # the borders end up within 10 m of the real ones


def borders():
    """The number of each arrondissement and its outline in the game's coordinates."""
    with open(os.path.join(sources.RAW, "arrondissement_municipal.json"), encoding="utf-8") as f:
        items = json.load(f)["features"]
    items = sorted((int(f["properties"]["numero_de_l_arrondissement_municipal"]), shape(f["geometry"])) for f in items if f["properties"]["code_insee"].startswith("751"))
    if [n for n, _ in items] != list(range(1, 21)):
        raise SystemExit("20 arrondissements expected, found " + str([n for n, _ in items]))
    whole = [shapely.force_2d(g) for _, g in items]
    simple = shapely.coverage_simplify(whole, COARSE)
    out = {}
    for (n, _), g, before in zip(items, simple, whole):
        parts = shapely.get_parts(g)
        if len(parts) != 1 or len(parts[0].interiors):
            raise SystemExit("arrondissement %d is not in one piece" % n)
        print("%2d: %4d points, now %3d; at most %4.1f m off" % (n, len(shapely.get_coordinates(before)), len(parts[0].exterior.coords) - 1, shapely.hausdorff_distance(before.boundary, g.boundary, densify=.05)))
        out[n] = np.round((np.array(parts[0].exterior.coords)[:-1] - [652000, 6861800]) * [1, -1], 1) + 0.0
    return out


def main():
    rings = borders()
    text = [FIRST, "## Boxes around them (x, z, width, depth) for fast rejection.\n", "const BOUNDS := {\n"]
    for n, p in rings.items():
        text.append("\t%d: Rect2(%.1f, %.1f, %.1f, %.1f),\n" % (n, *p.min(axis=0), *np.ptp(p, axis=0)))
    text += ["}\n\n", "## Their outlines (x, z, x, z, ...).\n", "static var POLYS := {\n"]
    for n, p in rings.items():
        text.append("\t%d: PackedFloat32Array([%s]),\n" % (n, ", ".join("%.1f" % v for v in p.ravel())))
    with open(GAME, encoding="utf-8", newline="") as f:
        game = f.read()
    start = game.index(FIRST)
    end = game.index(LAST, game.index("static var POLYS", start)) + 1
    with open(GAME, "w", encoding="utf-8", newline="") as f:
        f.write(game[:start] + "".join(text) + game[end:])


if __name__ == "__main__":
    main()
