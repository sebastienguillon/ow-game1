"""What is far away. Beyond the area: the next kilometre of the city in a light version, then roofs up to the horizon with
the landmarks that stand out of it. A step of bake.py: `bake.py around`. The area itself has such a light version too, for the
chunks that the game has not loaded: roofs() and land() are used for both.

Walls are written like those of the area (see bake.py export), so the game draws the same facades on them.
"""
import math

import numpy as np
import shapely
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box

import buildings as BU
import ground as G
import parks as PK
import sources
import terrain as T

WHOLE = (649600, 6860000, 653600, 6864000)
TILE = 500
STREET_LEVEL = 36.0
LANDMARKS = {"eiffel": (48.85837, 2.29448), "montparnasse": (48.84213, 2.32196), "sacre_coeur": (48.88670, 2.34310), "invalides": (48.85500, 2.31255)}


class Heights:
    def __init__(self):
        self.x0, self.y1 = WHOLE[0], WHOLE[3]
        self.ground = np.nan_to_num(sources.heights("MNT", WHOLE), nan=G.RIVER)
        self.top = np.nan_to_num(sources.heights("MNS", WHOLE), nan=G.RIVER)
    at = G.Heights.at


def homes(area):
    """The buildings outside the area, without sheds."""
    inside, out = box(*area), []
    for g, p in sources.layer("batiment"):
        if p["construction_legere"] or not p["altitude_minimale_sol"]:
            continue
        for poly in g["coordinates"]:
            q = shapely.simplify(Polygon([c[:2] for c in poly[0]], [[c[:2] for c in r] for r in poly[1:] if Polygon([c[:2] for c in r]).area > 30]).buffer(0), 0.35)
            for q in shapely.get_parts(q):
                c = q.representative_point()
                if q.geom_type == "Polygon" and q.area > 22 and not inside.contains(c) and box(*WHOLE).contains(c):
                    out.append((q, p))
    return out


def build(area, bake, log):
    h = Heights()
    H = homes(area)
    B = BU.describe(H, {"h": h}, log)
    log("  %d buildings around" % len(B))
    P = np.array([b["poly"] for b in B], dtype=object)
    tree = STRtree(P)
    eave = np.array([b["eave"] for b in B])
    F = shapely.orient_polygons(P)
    ring, of = shapely.get_rings(F, return_index=True)
    pts, at = shapely.get_coordinates(ring, return_index=True)
    same = at[1:] == at[:-1]
    a, b, own = pts[:-1][same], pts[1:][same], of[at[:-1][same]]
    d = b - a
    l = np.hypot(*d.T)
    ok = l > 0.3
    a, b, d, own, l = a[ok], b[ok], d[ok], own[ok], l[ok]
    out = np.column_stack([d[:, 1], -d[:, 0]]) / l[:, None]
    probe = shapely.points((a + b) / 2 + out * 0.5)
    i, j = tree.query(probe, predicate="within")
    keep = j != own[i]
    beside = np.full(len(a), -1)
    beside[i[keep]] = j[keep]
    free = beside < 0
    # On a street when nothing stands across within 7 m.
    near = tree.query(shapely.linestrings(np.stack([(a + b) / 2 + out * 1.0, (a + b) / 2 + out * 9.0], axis=1)), predicate="intersects")[0]
    street = free.copy()
    street[near] = False
    base = np.array([b_["low"] for b_ in B], float)
    lines = {}
    for k in np.flatnonzero(free):
        lines.setdefault(own[k], []).append(LineString([a[k], b[k]]))
    roof, tri_of = roofs(B, [shapely.union_all(lines[k]) if k in lines else None for k in range(len(B))], h)
    log("  %d triangles of roofs around" % len(roof))
    # Walls towards lower neighbours are plain.
    party = np.flatnonzero(~free & (eave[own] > eave[beside] + 0.6))
    plain = np.stack([np.column_stack([q[party], z]) for q, z in ((a, eave[beside[party]]), (b, eave[beside[party]]), (b, eave[own[party]]), (a, eave[own[party]]))], axis=1)
    w = np.flatnonzero(free)
    for home in B:
        home["base"] = float(home["low"])
        tall = home["eave"] - home["base"]
        home["first"] = min(BU.GROUND_FLOOR[home["style"]], tall)
        home["floors"] = max(int(round((tall - home["first"]) / BU.FLOOR[home["style"]])), 0)
        home["each"] = (tall - home["first"]) / home["floors"] if home["floors"] else BU.FLOOR[home["style"]]
    ground, kinds, banks = land(area, h, False, log)
    here = dict(zip(("ground", "ground_kind", "banks"), land(area, h, True, log)))
    trees = green(area, h, P, log)
    return dict(buildings=B, roof=roof, roof_of=tri_of, plain=plain, plain_of=own[party], wall_a=np.column_stack([a[w], base[own[w]]]), wall_b=np.column_stack([b[w], base[own[w]]]),
        wall_of=own[w], wall_street=street[w], ground=ground, ground_kind=kinds, banks=banks, trees=trees, here=here)


def roofs(B, lines, h):
    """Light roofs: a steep edge along the free sides (lines: those of each building, or None), then nearly flat.
    Returns the triangles, and the building of each."""
    tris, tri_of = [], []
    for k, home in enumerate(B):
        g, line = home["poly"], lines[k]
        if line is None or home["roof"] == BU.FLAT and not home["special"]:
            pieces, far = [g], 0
        else:
            far = 0.35 * math.sqrt(g.area)
            pieces = [g]
            inner = shapely.simplify(g.difference(line.buffer(1.5, quad_segs=1, cap_style="flat", join_style="mitre")), 0.3)
            if inner.area > 5:
                pieces = [shapely.difference(g, inner), inner]
        t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(pieces, dtype=object)))).reshape(-1, 4, 2)[:, :3]
        z = np.full(t.shape[:2], home["eave"])
        if home["special"]:
            z = np.maximum(h.at(h.top, t.reshape(-1, 2)).reshape(t.shape[:2]), home["low"] + 3)
        elif far:
            steep = min(home["rise"] * 0.8, 3.0)
            q = shapely.distance(shapely.points(t.reshape(-1, 2)), line).reshape(t.shape[:2])
            z += np.interp(q, [0, 1.5, max(far, 1.6)], [0, steep, home["rise"]])
        tris.append(np.dstack([t, z]))
        tri_of += [k] * len(t)
    return np.concatenate(tris), np.array(tri_of)


def land(area, h, inside, log):
    """The ground in triangles of up to 25 m, with the river cut out of it: of the area, or of all the rest."""
    water = shapely.union_all([Polygon([q[:2] for q in poly[0]], [[q[:2] for q in r] for r in poly[1:]]).buffer(0)
        for g, p in sources.layer("surface_hydrographique") if p["nature"] in ("Ecoulement naturel", "Canal") and p["position_par_rapport_au_sol"] == "0"
        for poly in g["coordinates"]]).intersection(box(*WHOLE)).simplify(0.5)
    dry = box(*area).difference(water) if inside else box(*WHOLE).difference(shapely.union_all([water, box(*area)]))
    smooth = T.ndimage.percentile_filter(h.ground[::4, ::4], 70, size=5)       # 2 m per pixel: the street, not the quays below it
    level = lambda q: T.ndimage.map_coordinates(smooth, [(WHOLE[3] - q[:, 1]) / 2 - 0.5, (q[:, 0] - WHOLE[0]) / 2 - 0.5], order=1, mode="nearest")
    shapely.prepare(dry)
    cells = [box(x, y, x + 25, y + 25) for x in range(WHOLE[0], WHOLE[2], 25) for y in range(WHOLE[1], WHOLE[3], 25)]
    cells = shapely.intersection(np.array(cells, dtype=object), dry)
    t = shapely.get_parts(shapely.constrained_delaunay_triangles(cells[shapely.area(cells) > 0.5]))
    c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]
    pos = np.dstack([c, level(c.reshape(-1, 2)).reshape(-1, 3)])
    parks = [Polygon([q[:2] for q in poly[0]]).buffer(0) for g, p in sources.layer("zone_de_vegetation") if p["nature"] != "Haie" for poly in g["coordinates"]]
    parks = shapely.union_all(parks).buffer(6).buffer(-6)
    shapely.prepare(parks)
    kind = np.where(shapely.contains_xy(parks, *c.mean(axis=1).T), G.GARDEN, G.STREET)

    banks = []
    for ring in shapely.get_rings(shapely.orient_polygons(shapely.get_parts(shapely.segmentize(water, 25)))):
        q = shapely.get_coordinates(ring)
        for u, v in zip(q[:-1], q[1:]):
            m = (u + v) / 2
            if (area[0] < m[0] < area[2] and area[1] < m[1] < area[3]) != inside or not (WHOLE[0] + 1 < m[0] < WHOLE[2] - 1 and WHOLE[1] + 1 < m[1] < WHOLE[3] - 1):
                continue
            z = level(np.array([u, v]))
            banks.append([(*u, G.RIVER - 1.5), (*v, G.RIVER - 1.5), (*v, z[1] + 0.9), (*u, z[0] + 0.9)])
    log("  %d triangles of ground %s, %d walls of banks" % (len(pos), "in the area" if inside else "around", len(banks)))
    return pos, kind, np.array(banks)


def green(area, h, P, log):
    """The trees that the laser scan shows in the register's woods and rows of trees: as from parks.trees()."""
    wood = np.array([p.buffer(1.0) for p in PK.register("zone_de_vegetation", ("Bois", "For", "Haie"), shapely.box(*WHOLE)) for p in shapely.get_parts(p)], dtype=object)
    wood = np.array([q for g in wood for q in shapely.get_parts(g)], dtype=object)
    allowed = G.paint(wood, range(len(wood)), WHOLE) >= 0
    s = PK.crowns(np.nan_to_num(sources.heights("MNH", WHOLE)).clip(0, 40).astype(np.float32), WHOLE, allowed, 4.0)
    s = s[~((s[:, 0] > area[0]) & (s[:, 0] < area[2]) & (s[:, 1] > area[1]) & (s[:, 1] < area[3]))]
    hit = np.unique(STRtree(P).query(shapely.points(s[:, :2]), predicate="dwithin", distance=2.0)[0])
    s = np.delete(s, hit, axis=0)
    z = h.at(h.ground, s)
    s, z = s[z > G.RIVER + 1.5], z[z > G.RIVER + 1.5]
    tall = np.clip(s[:, 2] * 1.04, 4.0, 24.0)
    kind, wide = PK.sizes(s[:, :2], tall)
    log("  %d trees around" % len(s))
    return np.column_stack([s[:, :2], z, tall, wide, kind])


# --- The horizon ----------------------------------------------------------------------------------

def rest(x, y):
    """Height of the roofs far away: the hills around the basin."""
    hills = (("sacre_coeur", 84, 420), ((654900, 6864300), 62, 800), ((653900, 6858800), 22, 700), ((648300, 6863900), 22, 900), ((643800, 6863800), 105, 900),
        ((643500, 6856500), 110, 2600), ((657500, 6856000), 40, 2500))
    z = np.full(np.shape(x), 49.0)
    for at, high, wide in hills:
        cx, cy = PLACES[at] if isinstance(at, str) else at
        z = z + high * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * wide ** 2))
    return z


PLACES = {k: tuple(float(v) for v in sources.L93.forward(math.radians(lon), math.radians(lat))) for k, (lat, lon) in LANDMARKS.items()}


def horizon(log):
    """The roofs of the rest of the city as one surface, up to where the haze takes over, and what stands out of them.
    Returns triangles, normals and colours (Lambert 93); alpha 1: roofs, 0: a plain colour."""
    import notre_dame as ND
    steps = np.concatenate([-np.array([15000, 12000, 10000, 8500, 7300]), np.arange(-6500, 6501, 250), [7300, 8500, 10000, 12000, 15000]]).astype(float)
    cx, cy = (WHOLE[0] + WHOLE[2]) / 2, (WHOLE[1] + WHOLE[3]) / 2
    X, Y = np.meshgrid(cx + steps, cy + steps)
    Q = np.dstack([X, Y, rest(X, Y)])
    q = np.stack([Q[:-1, :-1], Q[:-1, 1:], Q[1:, 1:], Q[1:, :-1]], axis=2).reshape(-1, 4, 3)
    m = q.mean(axis=1)
    half = (WHOLE[2] - WHOLE[0]) / 2
    q = q[~((abs(m[:, 0] - cx) < half) & (abs(m[:, 1] - cy) < half))]
    tri = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    P, N, C = [tri], [np.repeat(n[:, None], 3, axis=1)], [np.tile([.3, .3, .3, 1.0], (len(tri), 1))]

    def place(name, model, color, z=None):
        x, y = PLACES[name]
        p = np.concatenate(model.p) + [x, y, STREET_LEVEL if z is None else z]
        P.append(p)
        N.append(np.concatenate(model.n))
        C.append(np.tile([*color, 0.0], (len(p), 1)))
    # The tower of 1889: four legs that join, three platforms.
    m = ND.Model()
    half = lambda z: np.interp(z, [0, 20, 57, 85, 115, 150, 200, 276, 300], [62, 51, 34.5, 26, 19.5, 14.0, 9.3, 5.2, 4.0])
    leg = lambda z: np.interp(z, [0, 57, 115, 150, 180], [25, 15.5, 11.5, 10.5, 9.0])
    turn = np.pi / 4
    levels_ = [0, 10, 20, 32, 44, 57, 72, 85, 100, 115, 135, 150, 170]
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z0, z1 in zip(levels_[:-1], levels_[1:]):
                def ring(z):
                    o, i = half(z), max(half(z) - leg(z), 0)
                    return np.array([(sx * o, sy * o, z), (sx * i, sy * o, z), (sx * i, sy * i, z), (sx * o, sy * i, z)])
                a, b = ring(z0), ring(z1)
                for k in range(4):
                    e = (k + 1) % 4
                    f = np.array([a[k], a[e], b[e], b[k]])
                    n = np.cross(f[1] - f[0], f[3] - f[0])
                    n /= max(np.linalg.norm(n), 1e-6)
                    mid = f.mean(axis=0) - (a.mean(axis=0) + b.mean(axis=0)) / 2
                    m.quads([f], [n if n @ mid > 0 else -n], 0)
    r2 = np.sqrt(2)
    m.lathe((0, 0, 0), [(half(z) * r2, z) for z in (170, 200, 235, 276)] + [(8.5, 276), (8.5, 281), (4, 282), (3, 296), (.8, 300), (.6, 320), (0, 321)], 4, 0, True, turn)
    for z, o, t in ((57, 37, 6), (115, 21.5, 5)):
        m.lathe((0, 0, 0), [(o * r2, z - t), (o * r2, z), (0, z)], 4, 0, True, turn)
    F = [ND.Frame((0, 0, 0), d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    for f in F:
        arch = Polygon([(-38, 38), *[(37 * math.cos(a), 12 + 37 * math.sin(a)) for a in np.linspace(math.pi * .85, math.pi * .15, 13)], (38, 38), (36, 51), (-36, 51)]).buffer(0)
        m.relief(f, arch, 40, 42, back=True)
    place("eiffel", m, (.10, .072, .05))
    m = ND.Model()
    m.lathe((0, 0, 0), [(1, 0), (1, 210), (0, 210)], 12, 0, False, np.pi / 12, (32, 17))
    m.p[-1] = m.p[-1] @ np.array([[.80, .60, 0], [-.60, .80, 0], [0, 0, 1]])
    m.n[-1] = m.n[-1] @ np.array([[.80, .60, 0], [-.60, .80, 0], [0, 0, 1]])
    place("montparnasse", m, (.045, .04, .038))
    dome = lambda r, z, high: [(r, z), (r, z + high * .3), (r * 1.08, z + high * .31), (r * .99, z + high * .42), (r * .86, z + high * .56), (r * .62, z + high * .70), (r * .3, z + high * .80), (r * .16, z + high * .83), (r * .16, z + high * .92), (0, z + high)]
    m = ND.Model()
    m.lathe((0, 0, 0), [(24, -15), (24, 24), (12, 26)], 4, 0, True, turn, (1.3, 1.6))
    m.lathe((0, 0, 0), dome(11, 25, 58), 12)
    for x in (-15, 15):
        for y in (-16, 16):
            m.lathe((x, y, 0), dome(4.5, 22, 26), 8)
    m.lathe((0, 34, 0), [(5, 0), (5, 62), (5.6, 62), (5, 66), (2, 80), (0, 91)], 8)
    place("sacre_coeur", m, (.62, .60, .56), 126.0)
    m = ND.Model()
    m.lathe((0, 0, 0), [(32, 0), (32, 30), (15, 32)], 4, 0, True, turn)
    m.lathe((0, 0, 0), dome(14, 30, 77), 14)
    place("invalides", m, (.16, .13, .07))
    p, n, c = np.concatenate(P), np.concatenate(N), np.concatenate(C)
    log("  %d triangles of horizon" % len(p), {k: (round(x - 652000), round(6861800 - y)) for k, (x, y) in PLACES.items()})
    return p, n, c
