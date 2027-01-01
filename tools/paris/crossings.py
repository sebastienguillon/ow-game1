"""The bridges below their decks, for bake.py: arches, piers and parapets, and the quays that go on under them.

Number and kind of the arches are those of the real bridges; the rest is drawn from a few proportions.
"""
import numpy as np
import shapely
import shapely.ops

import ground as G
import passages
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
    "PONT DE SULLY": (IRON, (1, 1.1, 1), 3.0), "R DE L'OURCQ": (BEAM, (1, 2.7, 1), 1.6),
    "PONT DE GRENELLE": (BEAM, (.8, 3.4, 1, 3.2, 1), 3.0), "PONT MIRABEAU": (IRON, (1, 2.9, 1), 4.0), "PONT DU GARIGLIANO": (BEAM, (1, 1.6, 1), 3.5), "PONT D'ISSY": (BEAM, (1, 1.3, .8, 1.3, 1), 3.0),
    "PONT DE COURBEVOIE": (BEAM, (1, 1.4, 1), 3.0), "PONT MARECHAL JUIN": (BEAM, (1,), 0), "PONT D'ASNIERES": (BEAM, (1, 1.2, 1.2, 1), 3.0),
    # Its piers keep clear of the quays below.
    "PONT DE LEVALLOIS": (BEAM, (12, 17, 18, 13, 16, 18, 20, 42, 42, 45, 45, 37.7), 1.8),
    # The same between the lanes of the motorway and of the quay.
    "PONT DE CONFLANS AVAL": (BEAM, (14.3, 23.6, 44.6, 44.6, 45.1, 14.5, 18.6, 21.5, 10.6, 21), 1.4), "PONT DE CONFLANS AMONT": (BEAM, (12.3, 18.6, 45.6, 45.6, 46.1, 17.3, 18.9, 19.1, 7.6, 20.5), 1.4),
    "PONT D'IVRY": (BEAM, (1, 1.25, 1), 3.0), "PONT DE CHARENTON": (BEAM, (1, 1.2, 1), 3.0), "PLE D'ALFORTVILLE": (IRON, (1, 2, 1), 2.0),
    "PASSERELLE D'IVRY": (IRON, (1,), 0), "PASSERELLE DE CHARENTON": (IRON, (1, 1), 2.0), "PONT DES PEUPLIERS": (STONE, (1,), 0), "PONT PIERRE MASSE": (BEAM, (1,), 0), "PONT DU BORD": (BEAM, (1,), 0),
    # In the suburbs. Metres, so that the piers stand beside the quays and the streets on them.
    "PONT DE NEUILLY": (IRON, (14.7, 92.5, 47.2, 77.4, 13.7), 2.0), "PONT DE PUTEAUX NORD": (BEAM, (1, 1), 1.6), "QUAI DU PONT DE PUTEAUX": (BEAM, (1,), 0), "PONT DE PUTEAUX SUD": (BEAM, (1, 1.05, 1), 2.0),
    "PONT DE SURESNES": (BEAM, (29.0, 48.0, 54.0, 46.0), 2.0), "PLE DE L'AVRE": (BEAM, (43.0, 48.0, 48.0, 48.0, 46.0), 2.0), "PONT DE SAINT-CLOUD": (BEAM, (16.0, 50.0, 50.2, 50.0, 14.4), 1.6),
    "PONT DE SEVRES": (BEAM, (13.6, 61.4, 61.4, 61.4, 44.8, 27.0), 1.6), "QUAI DU PONT DE S": (BEAM, (1,), 0), "VIADUC DE S": (BEAM, (1,), 0),
    "PONT DAYDE": (BEAM, (38.0, 39.7, 52.0, 51.6), 1.6), "PONT SEIBERT": (BEAM, (31.2, 31.2, 28.0, 16.4), 1.6), "PONT DE BILLANCOURT SUD": (BEAM, (1,), 0), "PONT DE BILLANCOURT": (BEAM, (1, 1.2, 1), 2.0),
    "PONT DE JOINVILLE": (STONE, (30.0, 41.5, 33.5, 33.5, 29.5), 1.5), "PLE DE CHARENTONNEAU": (BEAM, (1, 1), 1.5)}
# What bridges.py draws instead of the usual: r, the rails above the river; p, the heads of the piers.
DRESSED = {}
# Its colour, a number of FINISH in bake.py: bridges.py fills this too.
TINTS = {}
# Iron bridges whose arches at both ends are of stone, and the place of an arch that is no arch but a block of stone (Bir-Hakeim: on the Île aux Cygnes).
MIXED = ("PONT NOTRE-DAME", "PONT D'ARCOLE")
BLOCK = {"PONT DE BIR-HAKEIM": 3, "PONT DE NEUILLY": 2, "pont de Joinville": 1}
# Arches over a street on a quay, as flat as a beam: anything else is too low at its sides.
FLAT = {"PONT DE NEUILLY": (0, 4), "pont de Joinville": (4,)}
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


class Layout:
    """Where the parts of a bridge are: `spec`, `width`, the two sides over what it crosses (`sides`: lines that run the same way), `edges` (the same as far as the streets), the shares of the
    sides that its arches take (`arches`), and the height of the water (`water`). None of it depends on the lanes: bridges.py asks for the same."""

    def __init__(self, r, levels, deck, line, name, crossed=None):
        self.deck, self.line, self.name, self.levels, self.sides = deck, line, name, levels, []
        usual = (BEAM if name in G.ROADWAYS else IRON, (1,), 0) if name in G.CANAL_BRIDGES else (STONE, (1, 1, 1), 3.5)
        self.kind, spans, self.pier = next((v for k, v in BRIDGES.items() if name.upper().startswith(k)), usual)
        self.width = G.BRIDGE_WIDTHS.get(name, 16.0)
        crossed = over_what(r) if crossed is None else crossed
        sides, edges = [], []
        for s in (1, -1):
            l = line.offset_curve(s * self.width / 2)
            over = [g for g in shapely.get_parts(l.intersection(crossed.buffer(0.3))) if g.geom_type == "LineString" and g.length > (2 if name in G.CANAL_BRIDGES else 8)]
            if not over:
                return
            if name in G.BRIDGE_AXES:
                # Over an island too, and with parapets as far as the street.
                t = [l.project(shapely.Point(q)) for g in over for q in (g.coords[0], g.coords[-1])]
                sides.append(shapely.ops.substring(l, min(t), max(t)))
                edges.append(l)
            else:
                sides.append(max(over, key=lambda g: g.length))
                edges.append(sides[-1])
        if np.dot(*[np.subtract(g.coords[-1], g.coords[0]) for g in sides]) < 0:
            sides[1], edges[1] = sides[1].reverse(), edges[1].reverse()
        self.sides, self.edges = sides, edges
        self.length = (sides[0].length + sides[1].length) / 2
        if spans is None:
            spans = (1,) * (7 if self.length > 110 else 5)      # the two arms of the Pont Neuf
        p = self.pier / self.length
        room = 1 - p * (len(spans) - 1)
        t, self.arches = 0.0, []
        for v in spans:
            w = room * v / sum(spans)
            self.arches.append((t, t + w))
            t += w + p
        self.water = G.water_level(*line.interpolate(.5, normalized=True).coords[0]) if name in G.CANAL_BRIDGES else float(G.river(*line.interpolate(.5, normalized=True).coords[0]))
        if name in G.DRY:
            self.water = next(floor[0] for q, floor in G.UNDER if deck.contains(shapely.Polygon(q).centroid))

    def at(self, side, t, of=None):
        return shapely.get_coordinates((of or self.sides)[side].interpolate(float(np.clip(t, 0, 1)), normalized=True))[0]

    def z(self, q):
        """Height of the sidewalk."""
        return top_of(self.levels, q)


def over_what(r):
    return shapely.union_all([r["water"], quay_below(r), *(shapely.Polygon(q) for q, _ in G.UNDER)])


def build(r, levels, bake, out, ways):
    """ways: the lanes and turns of the cars, as a tree. The rails and the heads of the piers of the bridges in DRESSED are drawn by bridges.py."""
    stone = (.56 / 3, .545 / 3, .51 / 3, 0.0), (bake.LIMESTONE, bake.SURFACE)         # that of the landmarks
    iron = (.10, .125, .11, 1.0), (0.5, 3)                 # style PAINTED: the colour itself, and the roughness
    crossed = over_what(r)
    S = Shape()
    for deck, line, name in r["decks"]:
        L = Layout(r, levels, deck, line, name, crossed)
        if not L.sides:
            continue
        kind, pier, length, sides, arches, at, z, water = L.kind, L.pier, L.length, L.sides, L.arches, L.at, L.z, L.water
        edges = [clear_of(ways, l) for l in L.edges]
        dressed = DRESSED.get(name, "")
        metal_ = ((*bake.FINISH[TINTS[name]][1], 1.0), (bake.FINISH[TINTS[name]][0], bake.PAINTED)) if name in TINTS else iron
        color, finish = stone if kind == STONE else metal_
        base = water - 1.6
        for k, (t0, t1) in enumerate(arches):
            if k == BLOCK.get(name):
                for s in (0, 1):
                    a, b, o = at(s, t0), at(s, t1), at(s, t0) - at(1 - s, t0)
                    a, b = a + o / np.linalg.norm(o) * .03, b + o / np.linalg.norm(o) * .03
                    S.face((*a, base), (*b, base), (*b, z(b)), (*a, z(a)), np.append(o, 0), *stone)
                continue
            beam = kind == BEAM or k in FLAT.get(name, ())
            metal = kind == BEAM or kind == IRON and (t1 - t0 == max(b - a for a, b in arches) or name not in MIXED)
            color, finish = metal_ if metal else stone
            u = -np.cos(np.linspace(0, np.pi, SMOOTH + 1))
            T_ = t0 + (t1 - t0) * (u + 1) / 2
            depth = 0.75 if metal else 0.95
            deck_z = [np.array([z(at(s, q)) for q in T_]) for s in (0, 1)]
            mid_z = np.array([z((at(0, q) + at(1, q)) / 2) for q in T_])
            ceiling = np.minimum.reduce([deck_z[0], mid_z, deck_z[1]]) - depth
            crown = float(ceiling[SMOOTH // 2])
            foot = min(water + (2.6 if metal else 1.7), crown - 1.0)
            # Follow the camber of beam bridges so the girder and abutments never poke above the deck at the landings.
            low = ceiling if beam else np.minimum(foot + (crown - foot) * np.sqrt(np.maximum(1 - u ** 2, 0)) ** (1.15 if metal else 1.0), ceiling)
            if name in G.RISES:
                # A slender arch, right below a deck that rises like it.
                foot = min(foot, *(d[j] - .9 for d in deck_z for j in (0, -1)))
                low = np.minimum(foot + (crown - foot) * (1 - u ** 2), ceiling)
            for i in range(SMOOTH):
                a, b = [at(s, T_[i]) for s in (0, 1)], [at(s, T_[i + 1]) for s in (0, 1)]
                middle = (a[0] + b[1]) / 2
                # The underside, out to the faces: a gap of 3 cm showed as a bright line.
                o = (a[0] - a[1]) / np.linalg.norm(a[0] - a[1]) * 0.03
                S.face((*(a[0] + o), low[i]), (*(b[0] + o), low[i + 1]), (*(b[1] - o), low[i + 1]), (*(a[1] - o), low[i]), np.array([0, 0, -1.0]), color, finish)
                for s in (0, 1):
                    away = np.append(a[s] - middle, 0)
                    o = away / np.linalg.norm(away) * 0.03
                    q0, q1 = np.array([*a[s], 0]) + o, np.array([*b[s], 0]) + o
                    up = lambda q, h: (q[0], q[1], h)
                    if metal and not beam:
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
                o = (a - b) / np.linalg.norm(a - b) * 0.03
                a, b = a + o, b - o
                S.face((*a, base), (*b, base), (*b, low[end]), (*a, low[end]), along, *stone)
        if name in G.DRY:
            # The face goes on beside the arch: a metre was left open between it and the wall along the street.
            for s in (0, 1):
                for t, way in ((0, -1), (1, 1)):
                    d, o = at(s, 1) - at(s, 0), at(s, t) - at(1 - s, t)
                    a = at(s, t) + o / np.linalg.norm(o) * 0.03
                    b = a + d / np.linalg.norm(d) * way * 2.0
                    S.face((*a, base), (*b, base), (*b, z(b)), (*a, z(a)), np.append(o, 0), *stone)
        if name in G.outer_towns.WIDE:
            # The wall of the quay goes up to the deck towards the river, where the bridge begins, with a parapet on what is wider than the bridge.
            a, b = at(0, 1, L.edges), at(1, 1, L.edges)
            o = np.subtract(line.coords[-1], line.coords[0]) / line.length
            bank = min(below(levels, np.array([v + o * 2.0]))[0] for v in (a, (a + b) / 2, b))
            for t0, t1 in zip(np.linspace(0, 1, 9)[:-1], np.linspace(0, 1, 9)[1:]):
                p, q = a + (b - a) * t0 - o * .02, a + (b - a) * t1 - o * .02
                S.face((*p, bank - .6), (*q, bank - .6), (*q, z(q - o * .2)), (*p, z(p - o * .2)), np.append(o, 0), *stone)
            bridge = shapely.union_all([g for g, _, other in r["decks"] if other != name])
            for run in shapely.get_parts(shapely.LineString([a, b]).difference(bridge.buffer(.05))):
                p, q = (np.array(v) for v in (run.coords[0], run.coords[-1]))
                zp, zq = z(p - o * .2), z(q - o * .2)
                for u, w in ((0, 1), (-THICK, -1)):
                    S.face((*(p + o * u), zp - .3), (*(q + o * u), zq - .3), (*(q + o * u), zq + PARAPET), (*(p + o * u), zp + PARAPET), np.append(o * w, 0), *stone)
                S.face((*p, zp + PARAPET), (*q, zq + PARAPET), (*(q - o * THICK), zq + PARAPET), (*(p - o * THICK), zp + PARAPET), np.array([0, 0, 1.0]), *stone)
        for (_, t0), (t1, _) in zip(arches[:-1], arches[1:]):
            for s in (0, 1):
                a, b = at(s, t0), at(s, t1)
                m, o = (a + b) / 2, (at(s, t0) - at(1 - s, t0))
                o /= np.linalg.norm(o)
                za, zb = z(a), z(b)
                away = np.append(o, 0)
                S.face((*(a + o * .03), base), (*(b + o * .03), base), (*(b + o * .03), zb), (*(a + o * .03), za), away, *stone)
                if "p" in dressed:
                    continue
                # A cutwater, pointed, with a sloping cap.
                tip = m + o * pier * 0.62
                h = water + 3.4
                d = np.append(b - a, 0)
                S.face((*a, base), (*tip, base), (*tip, h), (*a, h), away - d / np.linalg.norm(d), *stone)
                S.face((*b, base), (*tip, base), (*tip, h), (*b, h), away + d / np.linalg.norm(d), *stone)
                S.face((*a, h), (*tip, h), (*b, h), (*m, h + 1.3), np.array([0, 0, 1.0]) + away, *stone)
        # A street under this end of the bridge: the wall between it and the river, and its parapet.
        for q, floor in G.UNDER:
            if deck.contains(shapely.Polygon(q).centroid) and name not in G.DRY:
                floor = floor[1]
                a, b = np.array(q[1]), np.array(q[2])
                o = (a + b) / 2 - (np.array(q[0]) + np.array(q[3])) / 2
                o, up = o / np.linalg.norm(o), (lambda p, h: (*p, h))
                if any(shapely.contains_xy(shapely.Polygon(more), *((a + b) / 2 + o)) for more, _ in G.UNDER):
                    continue                 # the street's floor goes on in another piece
                bank = min(below(levels, np.array([v + o * 2.0]))[0] for v in (a, (a + b) / 2, b))
                S.face(up(a, bank - .6), up(b, bank - .6), up(b, floor + PARAPET), up(a, floor + PARAPET), np.append(o, 0), *stone)
                S.face(up(a - o * .35, floor), up(b - o * .35, floor), up(b - o * .35, floor + PARAPET), up(a - o * .35, floor + PARAPET), np.append(-o, 0), *stone)
                S.face(up(a, floor + PARAPET), up(b, floor + PARAPET), up(b - o * .35, floor + PARAPET), up(a - o * .35, floor + PARAPET), np.array([0, 0, 1.0]), *stone)
        # The parapets, a little past the ends.
        for s in (0, 1):
            runs = [edges[s]]
            if "r" in dressed:                      # only what lies beyond the river: bridges.py has the rest
                t = sorted(edges[s].project(shapely.Point(q)) for q in (sides[s].coords[0], sides[s].coords[-1]))
                runs = [shapely.ops.substring(edges[s], a, b) for a, b in ((0, t[0]), (t[1], edges[s].length)) if b - a > .3]
            for run, i, n in [(q, i, max(int(q.length / 8), 2)) for q in runs for i in range(max(int(q.length / 8), 2))]:
                a, b = (shapely.get_coordinates(run.interpolate(k / n, normalized=True))[0] for k in (i, i + 1))
                o = at(s, 0.5) - at(1 - s, 0.5)
                o = o / np.linalg.norm(o)
                za, zb = z(a), z(b)
                high = PARAPET
                a0, a1, b0, b1 = a + o * 0.10, a - o * (THICK - 0.10), b + o * 0.10, b - o * (THICK - 0.10)
                S.face((*a0, za - 0.35), (*b0, zb - 0.35), (*b0, zb + high), (*a0, za + high), np.append(o, 0), *(stone if kind == STONE or "r" in dressed else metal_))
                S.face((*a1, za - 0.05), (*b1, zb - 0.05), (*b1, zb + high), (*a1, za + high), np.append(-o, 0), *(stone if kind == STONE or "r" in dressed else metal_))
                S.face((*a0, za + high), (*b0, zb + high), (*b1, zb + high), (*a1, za + high), np.array([0, 0, 1.0]), *(stone if kind == STONE or "r" in dressed else metal_))
                S.face((*a0, za - 0.35), (*b0, zb - 0.35), (*b, zb - 0.35), (*a, za - 0.35), np.array([0, 0, -1.0]), *(stone if kind == STONE or "r" in dressed else metal_))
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


def below(levels, xy, lift=T.STEP / 2):
    """Height of the ground under a bridge: that of the low quay, of the street of G.UNDER, or of a passage."""
    z = levels.at(np.full(len(xy), T.LOW), xy[:, 0], xy[:, 1]) + lift
    for q, floor in G.UNDER:
        here = shapely.contains_xy(shapely.Polygon(q).buffer(.01), xy)
        z[here] = G.floor_under(q, floor, xy[here])
    return passages.below(levels, xy, z, lift)


def expressway(r, more=0.0):
    """The roadway along the river, and `more` on both sides."""
    return shapely.union_all([l.buffer(p["largeur_de_chaussee"] / 2 + more) for l, p, _ in r["lanes"] if p["nom_collaboratif_gauche"] == G.west.EXPRESSWAY and G.under(p)])


def quay_below(r):
    """The low quays. Under the ends of the bridges the scan has nothing, or a slope: there they reach from the river to the far side of the expressway."""
    road, more = expressway(r, 1.0), []
    for deck, _, _ in r["decks"]:
        for part in shapely.get_parts(road.intersection(deck)):
            beside = [q for q in shapely.get_parts(r["low"].intersection(deck)) if q.distance(part) < 3]
            more.append(shapely.union_all([part, *beside]).convex_hull.intersection(deck).difference(r["water"]))
    return shapely.union_all([r["low"], *more])


def quays(r, levels, bake, out):
    """The low quays under the bridges, and the streets there."""
    decks = shapely.union_all([g for g, _, _ in r["decks"]])
    streets = shapely.union_all([shapely.Polygon(q) for q, _ in G.UNDER])
    low = shapely.intersection(quay_below(r), decks).difference(streets)
    fast = expressway(r)
    asphalt = (.20 / 3, .20 / 3, .21 / 3, 0.0), (bake.ASPHALT, bake.STREET)
    for under, lift, color, finish in ((low.difference(fast), T.STEP / 2, (1.25 / 3, 1.22 / 3, 1.15 / 3, 0.0), (bake.COBBLES, bake.SURFACE)), (low.intersection(fast), -T.STEP / 2, *asphalt), (streets.intersection(decks), 0, *asphalt)):
        tri = shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.segmentize(under, 6.0)))
        if not len(tri):
            continue
        c = shapely.get_coordinates(tri).reshape(-1, 4, 2)[:, :3]
        # A corner on the edge of a street belongs to the side its triangle lies on.
        inside = c + (c.mean(axis=1)[:, None] - c) * .01
        p = bake.to_game(np.column_stack([c.reshape(-1, 2), below(levels, inside.reshape(-1, 2), lift)]).reshape(-1, 3, 3))
        out.add(p, np.tile([0.0, 1.0, 0.0], (len(p), 3, 1)), color, finish, bake.chunk_of(p.mean(axis=1)[:, [0, 2]]))
