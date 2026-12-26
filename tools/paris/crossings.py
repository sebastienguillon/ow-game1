"""The bridges below their decks, for bake.py: arches, piers and parapets, and the quays that go on under them.

Number and kind of the arches are those of the real bridges; the rest is drawn from a few proportions.
"""
import numpy as np
import shapely
import shapely.ops

import ground as G
import terrain as T

STONE, IRON, BEAM = range(3)
#        kind, spans of the arches relative to each other, width of a pier (m)
BRIDGES = {
    "PONT D'AUSTERLITZ": (STONE, (1, 1, 1, 1, 1), 3.5), "PONT DE BERCY": (STONE, (1, 1, 1, 1, 1), 4.0),
    "PONT DE TOLBIAC": (STONE, (29, 32, 35, 32, 29), 3.5), "PONT NATIONAL": (STONE, (1.1, 1, 1, 1, 1), 4.0),
    "PONT NEUF": (STONE, None, 4.2), "PONT AU CHANGE": (STONE, (1, 1, 1), 3.6), "PONT NOTRE-DAME": (IRON, (1, 2.5, 1), 4.0),
    "PONT D'ARCOLE": (IRON, (1,), 0), "PONT LOUIS-PHILIPPE": (STONE, (1, 1.07, 1), 4.0), "PONT SAINT-LOUIS": (BEAM, (1,), 0),
    "PONT SAINT-MICHEL": (STONE, (1, 1, 1), 3.2), "PETIT PONT": (STONE, (1,), 0), "PONT AU DOUBLE": (IRON, (1,), 0),
    "PONT DE L'ARCHEVECHE": (STONE, (1, 1.13, 1), 2.8), "PONT DE LA TOURNELLE": (STONE, (1, 4, 1), 4.0), "PONT MARIE": (STONE, (1, 1, 1, 1, 1), 4.0),
    "PONT DES ARTS": (IRON, (1,) * 7, 2.6), "PONT DU CARROUSEL": (STONE, (1, 1, 1), 4.0), "PONT ROYAL": (STONE, (1, 1.12, 1.2, 1.12, 1), 4.2),
    "PLE LEOPOLD": (IRON, (1, 1.6, 1), 2.0), "PONT DE LA CONCORDE": (STONE, (1, 1.14, 1.24, 1.14, 1), 3.5), "PONT ALEXANDRE": (IRON, (1,), 0),
    "PONT DES INVALIDES": (STONE, (1, 1.06, 1.06, 1), 4.0), "PONT DE L'ALMA": (BEAM, (1, 3.5), 5.0), "PLE DEBILLY": (IRON, (1, 3.4, 1), 3.0),
    "PONT D'IÉNA": (STONE, (1, 1, 1, 1, 1), 3.0), "PONT DE BIR": (IRON, (28, 50, 27, 25, 24, 42, 24), 3.5),
    "PONT DE SULLY": (IRON, (1, 1.1, 1), 3.0), "R DE L'OURCQ": (BEAM, (1, 2.7, 1), 1.6)}
SMOOTH = 14                     # pieces of an arch
PARAPET, THICK = 1.0, 0.36


class Shape:
    """Four-sided faces with a finish."""

    def __init__(self):
        self.q, self.n, self.c, self.u = [], [], [], []

    def face(self, a, b, c, d, out, color, uv2):
        """out: roughly the way it faces."""
        q = np.array([a, b, c, d], float)
        n = np.cross(q[2] - q[0], q[3] - q[1])
        l = np.linalg.norm(n)
        if l < 1e-6:
            return
        n /= l
        self.q.append(q)
        self.n.append(n if n @ out >= 0 else -n)
        self.c.append(color)
        self.u.append(uv2)


def clear_of(ways, edge, most=5.0):
    """A parapet without the first metres at either end, where they would stand in the way of a turning car."""
    ends = [0.0, 0.0]
    for k in (0, 1):
        l = edge.reverse() if k else edge
        for cut in np.arange(0, most + .1, .5):
            if not len(ways.query(shapely.ops.substring(l, cut, cut + 2.0), predicate="dwithin", distance=1.05)):
                ends[k] = cut                # if there is none, a street passes below
                break
    return shapely.ops.substring(edge, ends[0], edge.length - ends[1]) if any(ends) else edge


def build(r, levels, bake, out, ways):
    """ways: the lanes and turns of the cars, as a tree."""
    stone = (.62 / 3, .61 / 3, .59 / 3, 0.0), (bake.LIMESTONE, bake.SURFACE)
    iron = (.10, .125, .11, 1.0), (0.5, 3)                 # style PAINTED: the colour itself, and the roughness
    crossed = shapely.union_all([r["water"], r["low"]])
    S = Shape()
    for deck, line, name in r["decks"]:
        usual = (BEAM if name in G.ROADWAYS else IRON, (1,), 0) if name in G.CANAL_BRIDGES else (STONE, (1, 1, 1), 3.5)
        spec = next((v for k, v in BRIDGES.items() if name.upper().startswith(k)), usual)
        width = G.BRIDGE_WIDTHS.get(name, 16.0)
        kind, spans, pier = spec
        sides, edges = [], []
        for s in (1, -1):
            l = line.offset_curve(s * width / 2)
            over = [g for g in shapely.get_parts(l.intersection(crossed.buffer(0.3))) if g.geom_type == "LineString" and g.length > (2 if name in G.CANAL_BRIDGES else 8)]
            if not over:
                break
            if name in G.BRIDGE_AXES:
                # Over an island too, and with parapets as far as the street.
                t = [l.project(shapely.Point(q)) for g in over for q in (g.coords[0], g.coords[-1])]
                sides.append(shapely.ops.substring(l, min(t), max(t)))
                edges.append(l)
            else:
                sides.append(max(over, key=lambda g: g.length))
                edges.append(sides[-1])
        if len(sides) < 2:
            continue
        if np.dot(*[np.subtract(g.coords[-1], g.coords[0]) for g in sides]) < 0:
            sides[1], edges[1] = sides[1].reverse(), edges[1].reverse()
        edges = [clear_of(ways, l) for l in edges]
        length = (sides[0].length + sides[1].length) / 2
        if spans is None:
            spans = (1,) * (7 if length > 110 else 5)      # the two arms of the Pont Neuf
        z = lambda q: top_of(levels, q)

        def at(side, t, of=sides):
            return shapely.get_coordinates(of[side].interpolate(float(np.clip(t, 0, 1)), normalized=True))[0]
        p = pier / length
        room = 1 - p * (len(spans) - 1)
        t, arches = 0.0, []
        for v in spans:
            w = room * v / sum(spans)
            arches.append((t, t + w))
            t += w + p
        color, finish = stone if kind == STONE else iron
        water = G.water_level(*line.interpolate(.5, True).coords[0]) if name in G.CANAL_BRIDGES else G.RIVER
        base = water - 1.6
        for k, (t0, t1) in enumerate(arches):
            metal = kind != STONE and (kind == BEAM or t1 - t0 == max(b - a for a, b in arches))
            color, finish = iron if metal else stone
            u = -np.cos(np.linspace(0, np.pi, SMOOTH + 1))
            T_ = t0 + (t1 - t0) * (u + 1) / 2
            depth = 0.75 if metal else 0.95
            deck_z = [np.array([z(at(s, q)) for q in T_]) for s in (0, 1)]
            mid_z = np.array([z((at(0, q) + at(1, q)) / 2) for q in T_])
            ceiling = np.minimum.reduce([deck_z[0], mid_z, deck_z[1]]) - depth
            crown = float(ceiling[SMOOTH // 2])
            foot = min(water + (2.6 if metal else 1.7), crown - 1.0)
            # Follow the camber of beam bridges so the girder and abutments never poke above the deck at the landings.
            low = ceiling if kind == BEAM else np.minimum(foot + (crown - foot) * np.sqrt(np.maximum(1 - u ** 2, 0)) ** (1.15 if metal else 1.0), ceiling)
            if name in G.RISES:
                # A slender arch, right below a deck that rises like it.
                foot = min(foot, *(d[j] - .9 for d in deck_z for j in (0, -1)))
                low = np.minimum(foot + (crown - foot) * (1 - u ** 2), ceiling)
            for i in range(SMOOTH):
                a, b = [at(s, T_[i]) for s in (0, 1)], [at(s, T_[i + 1]) for s in (0, 1)]
                middle = (a[0] + b[1]) / 2
                # The underside.
                S.face((*a[0], low[i]), (*b[0], low[i + 1]), (*b[1], low[i + 1]), (*a[1], low[i]), np.array([0, 0, -1.0]), color, finish)
                for s in (0, 1):
                    away = np.append(a[s] - middle, 0)
                    o = away / np.linalg.norm(away) * 0.03
                    q0, q1 = np.array([*a[s], 0]) + o, np.array([*b[s], 0]) + o
                    up = lambda q, h: (q[0], q[1], h)
                    if metal and kind != BEAM:
                        # An iron arch: the rib, the edge of the deck, posts between them.
                        S.face(up(q0, low[i]), up(q1, low[i + 1]), up(q1, low[i + 1] + 0.7), up(q0, low[i] + 0.7), away, color, finish)
                        S.face(up(q0, deck_z[s][i] - 0.7), up(q1, deck_z[s][i + 1] - 0.7), up(q1, deck_z[s][i + 1]), up(q0, deck_z[s][i]), away, color, finish)
                        n = max(int(np.hypot(*(q1 - q0)[:2]) / 1.6), 1)
                        for j in range(n):
                            f = (j + 0.5) / n
                            c, d = q0 + (q1 - q0) * f, (q1 - q0) / np.linalg.norm(q1 - q0) * 0.09
                            lo, hi = low[i] + (low[i + 1] - low[i]) * f + 0.6, deck_z[s][i] - 0.6
                            if hi - lo > 0.1:
                                S.face(up(c - d, lo), up(c + d, lo), up(c + d, hi), up(c - d, hi), away, color, finish)
                    else:
                        S.face(up(q0, low[i]), up(q1, low[i + 1]), up(q1, deck_z[s][i + 1]), up(q0, deck_z[s][i]), away, color, finish)
            # Sides of the piers and the abutments, under the arch.
            for (q, end), way in (((t0, 0), 1), ((t1, -1), -1)):
                a, b = at(0, q), at(1, q)
                along = np.append(at(0, t1) - at(0, t0), 0) * way
                S.face((*a, base), (*b, base), (*b, low[end]), (*a, low[end]), along, *stone)
        for (_, t0), (t1, _) in zip(arches[:-1], arches[1:]):
            for s in (0, 1):
                a, b = at(s, t0), at(s, t1)
                m, o = (a + b) / 2, (at(s, t0) - at(1 - s, t0))
                o /= np.linalg.norm(o)
                za, zb = z(a), z(b)
                away = np.append(o, 0)
                S.face((*(a + o * .03), base), (*(b + o * .03), base), (*(b + o * .03), zb), (*(a + o * .03), za), away, *stone)
                # A cutwater, pointed, with a sloping cap.
                tip = m + o * pier * 0.62
                h = water + 3.4
                d = np.append(b - a, 0)
                S.face((*a, base), (*tip, base), (*tip, h), (*a, h), away - d / np.linalg.norm(d), *stone)
                S.face((*b, base), (*tip, base), (*tip, h), (*b, h), away + d / np.linalg.norm(d), *stone)
                S.face((*a, h), (*tip, h), (*b, h), (*m, h + 1.3), np.array([0, 0, 1.0]) + away, *stone)
        # The parapets, a little past the ends.
        for s in (0, 1):
            n = max(int(edges[s].length / 8), 2)
            for i in range(n):
                a, b = at(s, i / n, edges), at(s, (i + 1) / n, edges)
                o = at(s, 0.5) - at(1 - s, 0.5)
                o = o / np.linalg.norm(o)
                za, zb = z(a), z(b)
                high = PARAPET
                a0, a1, b0, b1 = a + o * 0.10, a - o * (THICK - 0.10), b + o * 0.10, b - o * (THICK - 0.10)
                S.face((*a0, za - 0.35), (*b0, zb - 0.35), (*b0, zb + high), (*a0, za + high), np.append(o, 0), *(stone if kind == STONE else iron))
                S.face((*a1, za - 0.05), (*b1, zb - 0.05), (*b1, zb + high), (*a1, za + high), np.append(-o, 0), *(stone if kind == STONE else iron))
                S.face((*a0, za + high), (*b0, zb + high), (*b1, zb + high), (*a1, za + high), np.array([0, 0, 1.0]), *(stone if kind == STONE else iron))
                S.face((*a0, za - 0.35), (*b0, zb - 0.35), (*b, zb - 0.35), (*a, za - 0.35), np.array([0, 0, -1.0]), *(stone if kind == STONE else iron))
    if S.q:
        q, n = bake.to_game(np.array(S.q)), np.array(S.n)
        n = np.column_stack([n[:, 0], n[:, 2], -n[:, 1]])
        chunk = bake.chunk_of(q.mean(axis=1)[:, [0, 2]])
        out.add(bake.quads(q), np.repeat(np.repeat(n, 2, axis=0)[:, None], 3, axis=1), 0, 0, np.repeat(chunk, 2, axis=0))
        out.c[-1], out.u[-1] = np.repeat(np.array(S.c), 2, axis=0), np.repeat(np.array(S.u), 2, axis=0)
    quays(r, levels, bake, out)
    return len(S.q) * 2


def top_of(levels, q):
    """Height of the sidewalk of a bridge."""
    x, y = np.array([q[0]]), np.array([q[1]])
    z, base = levels.at(np.array([T.DECK]), x, y)[0], levels.at(np.array([T.UPPER]), x, y)[0]
    t = np.clip((abs(z - base) - 0.35) / 0.4, 0, 1)
    return float(base + (z - base) * t + T.STEP / 2)


def canal_water(area, bake, out):
    """The water of the canal above its first lock, and the gates that hold it back."""
    frame = shapely.box(*area)
    reaches, gates = G.canal()
    for a, b, low, high in gates:
        if not (area[0] <= (a + b)[0] / 2 < area[2] and area[1] <= (a + b)[1] / 2 < area[3]):
            continue
        q = bake.to_game(np.array([[(*a, low), (*b, low), (*b, high), (*a, high)]]))
        normal = np.array([b[1] - a[1], 0., b[0] - a[0]]) / np.linalg.norm(b - a)
        out.add(bake.quads(q), np.tile(normal, (2, 3, 1)), (.055, .045, .032, 0.0), (.6, bake.PAINTED), bake.chunk_of(q.mean(axis=1)[:, [0, 2]]).repeat(2, axis=0))
    for reach, level in reaches:
        reach = T.flat(reach.intersection(frame))
        if reach.is_empty:
            continue
        t = shapely.constrained_delaunay_triangles(shapely.segmentize(reach, 12))
        c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]
        p = bake.to_game(np.dstack([c, np.full(c.shape[:2], level)]))
        out.add(p, np.tile([0.0, 1.0, 0.0], (len(p), 3, 1)), (.008, .030, .035, 0.0), (.06, bake.PAINTED), bake.chunk_of(p.mean(axis=1)[:, [0, 2]]))


def quays(r, levels, bake, out):
    """The low quays under the bridges."""
    under = shapely.intersection(r["low"], shapely.union_all([g for g, _, _ in r["decks"]]))
    tri = shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(under, 6.0)))
    if not len(tri):
        return
    c = shapely.get_coordinates(tri).reshape(-1, 4, 2)[:, :3]
    xy = c.reshape(-1, 2)
    p = bake.to_game(np.column_stack([xy, levels.at(np.full(len(xy), T.LOW), xy[:, 0], xy[:, 1]) + T.STEP / 2]).reshape(-1, 3, 3))
    out.add(p, np.tile([0.0, 1.0, 0.0], (len(p), 3, 1)), (1.25 / 3, 1.22 / 3, 1.15 / 3, 0.0), (bake.COBBLES, bake.SURFACE), bake.chunk_of(p.mean(axis=1)[:, [0, 2]]))
