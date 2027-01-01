"""What is far away. Beyond the area: the next kilometre of the city in a light version, then roofs up to the horizon.
A step of bake.py: `bake.py around`. The area itself has such a light version too, for the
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
import north_east
import parks as PK
import sources
import terrain as T
import west
from extent import AREA, AROUND

TILE = 500
WHOLE = (AREA[0] - 1000, AREA[1] - 1000, AREA[2] + 1000, AREA[3] + 1100)          # The rectangle around it, in whole squares of TILE.


def fringe(outline):
    """What there are houses and trees of: the map and the next kilometre."""
    return outline.buffer(AROUND, join_style="mitre")


class Heights:
    """Like ground.Heights, of the whole city and with one pixel per meter."""
    scale = 1

    def __init__(self):
        self.x0, self.y1 = WHOLE[0], WHOLE[3]
        self.ground, self.top = (np.where(np.isnan(h), G.river_of(WHOLE, 1), h) for h in (sources.heights(kind, WHOLE, per_meter=1) for kind in ("MNT", "MNS")))
    at = G.Heights.at


# Towers out there that the register gives no date, and that came after 1984: west of the Grande Arche, those of the Société Générale and what stands around them.
LATER = {"BATIMENT%016d" % n for n in (241393477, 241393478, 241393479, 318526745, 201793137)}
KEPT = "BATIMENT0000000240613704"          # One of the Tours Nuages of 1977. The register says 2001.
TOWER = 55          # From this height on (m) one sees from afar that a building doesn't belong into 1984.


def later(p):
    """Whether a building outside the map must not be there yet. A low one of today is no trouble: nobody gets near."""
    return p["cleabs"] in LATER or p["cleabs"] in G.LATER or (p["hauteur"] or 0) >= TOWER and BU.year_of(p) > 1984 and p["cleabs"] != KEPT


def homes(inside):
    """The buildings outside the map, without sheds."""
    near, out = fringe(inside), []
    shapely.prepare([inside, near])
    for g, p in sources.layer("batiment"):
        if p["construction_legere"] or not p["altitude_minimale_sol"] or later(p):
            continue
        for poly in g["coordinates"]:
            q = shapely.simplify(Polygon([c[:2] for c in poly[0]], [[c[:2] for c in r] for r in poly[1:] if Polygon([c[:2] for c in r]).area > 30]).buffer(0), 0.35)
            for q in shapely.get_parts(q):
                c = q.representative_point()
                if q.geom_type == "Polygon" and q.area > 22 and not inside.contains(c) and near.contains(c):
                    out.append((q, p))
    return out


def build(outline, log):
    """outline: that of the map, whatever its shape."""
    sources.look_at(WHOLE)
    h = Heights()
    H = homes(outline)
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
    ground, kinds, banks = land(WHOLE, h, outline)
    log("  %d triangles of ground around, %d walls of banks" % (len(ground), len(banks)))
    trees = green(outline, h, P, log)
    return dict(buildings=B, roof=roof, roof_of=tri_of, plain=plain, plain_of=own[party], wall_a=np.column_stack([a[w], base[own[w]]]), wall_b=np.column_stack([b[w], base[own[w]]]),
        wall_of=own[w], wall_street=street[w], ground=ground, ground_kind=kinds, banks=banks, trees=trees)


def roofs(B, lines, h):
    """Light roofs: a steep edge along the free sides (lines: those of each building, or None), then nearly flat.
    Returns the triangles, and the building of each."""
    tris, tri_of = [], []
    for k, home in enumerate(B):
        g, line = home["poly"], lines[k]
        if line is None or home["roof"] == BU.FLAT and not home["special"]:
            pieces, far = [g], 0
        else:
            far = home["shape"][-1][0] if home["special"] else 0.35 * math.sqrt(g.area)
            pieces = [g]
            inner = shapely.simplify(g.difference(line.buffer(max(far / 2, .5) if home["special"] else 1.5, quad_segs=1, cap_style="flat", join_style="mitre")), 0.3)
            if inner.area > 5:
                pieces = [shapely.difference(g, inner), inner]
        t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(np.array(pieces, dtype=object)))).reshape(-1, 4, 2)[:, :3]
        z = np.full(t.shape[:2], home["eave"])
        if home["special"]:
            z += np.interp(shapely.distance(shapely.points(t.reshape(-1, 2)), shapely.boundary(g)).reshape(t.shape[:2]), *zip(*home["shape"]))
        elif far:
            steep = min(home["rise"] * 0.8, 3.0)
            q = shapely.distance(shapely.points(t.reshape(-1, 2)), line).reshape(t.shape[:2])
            z += np.interp(q, [0, 1.5, max(far, 1.6)], [0, steep, home["rise"]])
        tris.append(np.dstack([t, z]))
        tri_of += [k] * len(t)
        if home["special"]:
            tris.append(home["blocks"])
            tri_of += [k] * len(home["blocks"])
    return np.concatenate(tris), np.array(tri_of)


def land(area, h, without=None):
    """The ground in triangles of up to 25 m, with the river cut out of it: of an area, or of what is left of it without another one (then
    with the water of the canal, which crossings.py draws inside the area). Returns the triangles, their kinds, and the walls of the banks."""
    water = shapely.union_all([Polygon([q[:2] for q in poly[0]], [[q[:2] for q in r] for r in poly[1:]]).buffer(0)
        for g, p in sources.layer("surface_hydrographique") if p["nature"] in ("Ecoulement naturel", "Canal") and p["position_par_rapport_au_sol"] == "0"
        for poly in g["coordinates"]]).simplify(0.5)
    inner = without or Polygon()
    frame = fringe(without) if without else box(*area)
    shapely.prepare([inner, frame])
    dry = frame.difference(shapely.union_all([water, G.lake().simplify(.5), inner]))
    smooth = T.ndimage.percentile_filter(h.ground[::2 * h.scale, ::2 * h.scale], 70, size=5)       # 2 m per pixel: the street, not the quays below it
    if without:
        # The scan takes the roof of the Grande Arche for the ground: a peak of 100 m. No hill out there is that steep.
        wide = T.ndimage.grey_opening(smooth, size=(75, 75))
        peak = T.ndimage.binary_dilation(smooth > wide + 40, iterations=30)                # with its foot, 60 m around
        smooth = np.where(peak & (smooth > wide + 2), wide, smooth)
    level = lambda q: T.ndimage.map_coordinates(smooth, [(h.y1 - q[:, 1]) / 2 - 0.5, (q[:, 0] - h.x0) / 2 - 0.5], order=1, mode="nearest")
    shapely.prepare(dry)
    cells = [box(x, y, x + 25, y + 25) for x in range(area[0], area[2], 25) for y in range(area[1], area[3], 25)]
    cells = shapely.intersection(np.array(cells, dtype=object), dry)
    t = shapely.get_parts(shapely.constrained_delaunay_triangles(cells[shapely.area(cells) > 0.5]))
    c = shapely.get_coordinates(t).reshape(-1, 4, 2)[:, :3]
    pos = np.dstack([c, level(c.reshape(-1, 2)).reshape(-1, 3)])
    parks = [Polygon([q[:2] for q in poly[0]]).buffer(0) for g, p in sources.layer("zone_de_vegetation") if p["nature"] != "Haie" for poly in g["coordinates"]]
    parks += [shapely.force_2d(shapely.geometry.shape(g)).buffer(0) for g, p in sources.layer("zone_d_activite_ou_d_interet")
        if p["nature"] == "Hippodrome" or p["nature_detaillee"] in ("Parc", "Square", "Jardin public", "Jardin botanique")]
    parks = shapely.union_all(parks).buffer(6).buffer(-6)
    shapely.prepare(parks)
    kind = np.where(shapely.contains_xy(parks, *c.mean(axis=1).T), G.GARDEN, G.STREET)

    if without:
        for reach, z in G.canal()[0]:
            q = T.flat(reach.simplify(.5).intersection(frame).difference(inner))
            c = shapely.get_coordinates(shapely.constrained_delaunay_triangles(shapely.segmentize(q, 50))).reshape(-1, 4, 2)[:, :3]
            pos = np.concatenate([pos, np.dstack([c, np.full(c.shape[:2], z)])])
            kind = np.append(kind, np.full(len(c), G.WATER))
    banks = []
    for ring in shapely.get_rings(shapely.orient_polygons(shapely.get_parts(shapely.segmentize(water, 25)))):
        q = shapely.get_coordinates(ring)
        for u, v in zip(q[:-1], q[1:]):
            m = (u + v) / 2
            if not (area[0] <= m[0] < area[2] and area[1] <= m[1] < area[3]) or without and (shapely.contains_xy(inner, *m) or not shapely.contains_xy(frame, *m)):
                continue
            z = level(np.array([u, v]))
            bed = float(G.river(*m)) - 1.5
            banks.append([(*u, bed), (*v, bed), (*v, z[1] + 0.9), (*u, z[0] + 0.9)])
    return pos, kind, np.array(banks).reshape(-1, 4, 3)


def green(outline, h, P, log):
    """The trees that the laser scan shows in the register's woods and rows of trees: as from parks.trees()."""
    wood = np.array([p.buffer(1.0) for p in PK.register("zone_de_vegetation", ("Bois", "For", "Haie"), shapely.box(*WHOLE)) for p in shapely.get_parts(p)], dtype=object)
    wood = np.array([q for g in wood for q in shapely.get_parts(g)], dtype=object)
    s, here = [], fringe(outline).difference(outline)
    shapely.prepare(here)
    for x in range(WHOLE[0], WHOLE[2], 500):
        for y in range(WHOLE[1], WHOLE[3], 500):
            if not here.intersects(box(x, y, x + 500, y + 500)):
                continue
            tile = (x - 20, y - 20, x + 520, y + 520)
            mine = wood[shapely.intersects(wood, box(*tile))]
            if len(mine):
                q = PK.crowns(np.nan_to_num(sources.heights("MNH", tile)).clip(0, 40), tile, G.paint(mine, range(len(mine)), tile) >= 0, 4.0)
                s.append(q[(q[:, 0] >= x) & (q[:, 0] < x + 500) & (q[:, 1] >= y) & (q[:, 1] < y + 500)])
    s = np.concatenate(s)
    s = s[shapely.contains_xy(here, s[:, 0], s[:, 1])]
    hit = np.unique(STRtree(P).query(shapely.points(s[:, :2]), predicate="dwithin", distance=2.0)[0])
    s = np.delete(s, hit, axis=0)
    z = h.at(h.ground, s)
    dry = z > G.river(s[:, 0], s[:, 1]) + 1.5
    s, z = s[dry], z[dry]
    tall = np.clip(s[:, 2] * 1.04, 4.0, 24.0)
    kind, wide = PK.sizes(s[:, :2], tall)
    log("  %d trees around" % len(s))
    return np.column_stack([s[:, :2], z, tall, wide, kind])


# --- The horizon ----------------------------------------------------------------------------------

def rest(x, y):
    """Height of the roofs far away: the hills around the basin."""
    hills = (((651829, 6865388), 84, 420), ((654900, 6864300), 62, 800), ((653900, 6858800), 22, 700), ((648300, 6863900), 22, 900), ((643800, 6863800), 105, 900),
        ((643500, 6856500), 110, 2600), ((657500, 6856000), 40, 2500))
    z = np.full(np.shape(x), 49.0)
    for (cx, cy), high, wide in hills:
        z = z + high * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * wide ** 2))
    return z


def horizon(outline, log):
    """The roofs of the rest of the city as one surface, from the fringe up to where the haze takes over.
    Returns triangles, normals and colours (Lambert 93); alpha 1: roofs, 0: a plain colour."""
    beyond = np.array([800, 2000, 3500, 5500, 8500])
    steps = [np.concatenate([lo - beyond[::-1], np.arange(lo, hi + 1, 250), hi + beyond]).astype(float) for lo, hi in ((WHOLE[0], WHOLE[2]), (WHOLE[1], WHOLE[3]))]
    X, Y = np.meshgrid(*steps)
    near = fringe(outline)
    shapely.prepare(near)
    cells = shapely.box(X[:-1, :-1], Y[:-1, :-1], X[1:, 1:], Y[1:, 1:]).ravel()
    cells = cells[~shapely.within(cells, near)]
    across = shapely.intersects(cells, near)
    cells[across] = shapely.difference(cells[across], near)
    q = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(cells[shapely.area(cells) > 1]))).reshape(-1, 4, 2)[:, :3]
    q[shapely.is_ccw(shapely.linearrings(q)) == False] = q[shapely.is_ccw(shapely.linearrings(q)) == False][:, ::-1]
    tri = np.dstack([q, rest(q[..., 0], q[..., 1])])
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    log("  %d triangles of horizon" % len(tri))
    return tri, np.repeat(n[:, None], 3, axis=1), np.tile([.3, .3, .3, 1.0], (len(tri), 1))
