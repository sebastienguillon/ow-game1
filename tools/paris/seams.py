"""Makes neighbouring sheets agree on the ground they share. A sheet judges a face by what it can see of it: where a street has no curbs in the
survey for a while, one sheet still finds the street and the other only a sidewalk that goes on for blocks. On the common edge that gave
strips of another surface and steps of 14 cm across the road. bake.py settles this after the step ground, before anything has a height.
"""
import numpy as np
import shapely
from shapely.geometry import LineString

import ground as G

# Which of two answers counts: the one that took evidence, rather than what is left when there is none.
FIRST = (G.HOUSE, G.WATER, G.BRIDGE, G.BRIDGE_WALK, G.STREET, G.QUAY, G.WALL, G.LANE, G.GARDEN, G.SIDEWALK, G.COURT)


def disputed(a, b, edge):
    """Where two sheets differ along their edge: [(surface, kind in a, kind in b)]."""
    F, kinds = [], []
    for r in (a, b):
        f, k = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
        s = shapely.dwithin(f, edge, .02) & (k >= G.HOUSE)
        F.append(f[s])
        kinds.append(k[s])
    i, j = shapely.STRtree(F[1]).query(F[0], predicate="intersects")
    s = kinds[0][i] != kinds[1][j]
    out = []
    for m, n in zip(i[s], j[s]):
        for g in shapely.get_parts(shapely.intersection(F[0][m], F[1][n], grid_size=G.SNAP)):
            if g.geom_type == "Polygon" and 2 * g.area / g.length > .15 and g.intersection(edge).length > .5:
                out.append((g, int(kinds[0][m]), int(kinds[1][n])))
    return out


def give(r, g, kind):
    """This surface gets another kind."""
    F, kinds = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
    cut = np.flatnonzero(shapely.intersects(F, g) & (kinds != kind))
    cut = cut[shapely.area(shapely.intersection(F[cut], g)) > .01]
    faces, new = [], []
    for k in cut:
        for part, its in ((shapely.difference(F[k], g, grid_size=G.SNAP), kinds[k]), (shapely.intersection(F[k], g, grid_size=G.SNAP), kind)):
            for q in shapely.get_parts(part):
                if q.geom_type == "Polygon" and q.area > .02:
                    faces.append(q)
                    new.append(its)
    r["faces"] = [*np.delete(F, cut), *faces]
    r["kinds"] = np.concatenate([np.delete(kinds, cut), np.array(new, int)]).astype(kinds.dtype)


def seen_whole(r, g):
    """Whether the face around this surface ends within what the sheet can see."""
    F = np.array(r["faces"], dtype=object)
    face = F[shapely.contains(F, g.point_on_surface())]
    return len(face) == 1 and face[0].boundary.intersection(shapely.box(*r["area"]).exterior).length < .5


def verdicts(a, b, edge):
    """What to change so that both see the same: [(0 for a or 1 for b, surface, kind)]. The sheet that sees the whole face is right."""
    out = []
    for g, ka, kb in disputed(a, b, edge):
        # A house is drawn as a whole by the sheet it belongs to: the ground below it does not matter.
        if ka not in FIRST[1:] or kb not in FIRST[1:]:
            continue
        whole = [seen_whole(r, g) for r in (a, b)]
        kind = min(ka, kb, key=FIRST.index) if whole[0] == whole[1] else (ka, kb)[whole.index(True)]
        out.append((int(kind == ka), g, kind))
    return out


def edge_between(core, other):
    """The line between two cores (x0, y0, x1, y1), or None."""
    line = shapely.intersection(shapely.box(*core), shapely.box(*other))
    return line if line.geom_type == "LineString" else None
