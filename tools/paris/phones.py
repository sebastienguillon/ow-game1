"""Where the telephone booths of 1984 stand (assets/paris/phones.bin, drawn by scripts/paris/phone_booths.gd).

    python phones.py places    downloads the places of phone_places.txt again (10 s)
    python phones.py           places the booths on the finished map (8 minutes on two cores; every bake ends with it)

No list of the booths of that time has survived in the open: the city's list of kiosks is under the ODbL and doesn't tell booths apart, and OpenStreetMap is out of
the question here. What is known goes into KNOWN: booths in films, in photos of the PTT and in dated pictures. The others stand where the PTT put them first:
at metro stations, railway stations, post offices, town halls, hospitals, markets and squares, whose places come from BD TOPO (phone_places.txt).
Then the gaps along the streets are filled until nobody has far to walk.

Every one of them is put on a sidewalk 40 to 95 cm from the curb, square to it, clear of footpaths, trees, lamps, crossings, gates and parked cars, and never beside the ring road, its slip roads or
a motorway (beside_fast). What chance decides about a booth comes from its own place, so a change to the map moves the booths there and not a third of all. All of that is read from the finished map,
so run this again after every bake and after every change to roads.bin.
"""
import concurrent.futures
import functools
import json
import os
import re
import sys
import time

import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.spatial import cKDTree

from packed import read, save, variant

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "paris")
SCRIPTS = os.path.join(HERE, "..", "..", "scripts", "paris")
PLACES = os.path.join(HERE, "phone_places.txt")
ORIGIN = (652000.0, 6861800.0)

BLUE, GREY = 0, 1             # the telephone in it, as in PhoneModel: for calls within the city, or for all of France

# Booths that films and photos show, in the game's coordinates (x, z). The first is exact: in "Le Père Noël est une ordure" (1982) it stands on the tip of the strip between avenue Montaigne
# and its side lane, across from the hoarding with the poster (ParisPosters). Its place was measured in the film: 3.7 m further along than the corner of the hoarding and 10.4 m out from it, where our
# map has that strip within 10 cm. It is 15 cm further from the side lane, so that it stands behind the curb. The door faces the side lane.
FILM = (-2870.97, -1424.21, 0.6556)          # x, z, yaw
# The others are right to a few metres: they get the nearest place that is free. PTT: photos of its own collection; "later": in photos taken after 1984.
KNOWN = (        # x, z, telephone, how many, where
    (672.0, -1580.0, BLUE, 1, "2 rue Sainte-Apolline (the same film)"),
    (-3191.7, -1928.2, GREY, 1, "Champs-Élysées (PTT, 1976)"),
    (709.2, -196.4, GREY, 1, "Place Baudoyer (PTT, February 1975)"),
    (-285.9, -516.7, GREY, 1, "Quai du Louvre and rue de l'Arbre-Sec (PTT)"),
    (-561.0, 3813.9, GREY, 4, "Cité Universitaire (four of them, PTT, June 1980)"),
    (-1591.3, -3187.0, BLUE, 1, "34 boulevard des Batignolles (1981)"),
    (684.2, 463.7, BLUE, 1, "Pont de la Tournelle (\"Le Battant\", 1983)"),
    (1182.8, 2419.3, GREY, 1, "Boulevard Vincent-Auriol and rue Nationale (\"Peur sur la ville\", 1975)"),
    (-269.0, -5367.8, GREY, 1, "Marché Biron, Saint-Ouen (1984)"),
    (-107.5, 1314.6, BLUE, 1, "Rue Érasme (later)"),
    (1375.7, 2721.3, BLUE, 1, "Boulevard Vincent-Auriol, its southern end (later)"),
)

CHUNK = 200
PX = .25                      # m per pixel of the drawings below
EDGE = 8.0                    # of the neighbours that is drawn too
HALF = .505                   # of a booth
CURB = (.92, 1.45)            # its middle from the curb, nearest and furthest
AT = 1.05                     # the best distance
PAVED = .92                   # of the sidewalk around its middle
NEXT = 1.30                   # from one to the next in a row
MOST = 4                      # in a row
THINGS = {"lantern": 1.35, "mast": 1.35, "candelabra": 1.35, "signal": 1.35, "highway": 1.6, "bench": 1.7, "morris": 2.3, "kiosk": 3.3, "books": 2.2, "books_shut": 2.2, "wallace": 2.0,
    "cafe": 1.7, "planter": 1.5, "menu": 1.5, "shrub": 1.3, "tree_grate": .9}
TREE, WALL, LANE, CROSSING = 1.3, 1.25, 2.1, 3.0          # and how far it stays from these. WALL holds for footpaths, too: people walk up to 0.35 m beside those
STEEP = .11                   # the most that the ground may rise from corner to corner (m)
SAME = .10                    # so close the height to stand on must be: otherwise there is a wall beside the booth, or a bridge above it
SUNK = .03                    # so deep the sidewalk may lie over the foot of a booth at its highest corner
LEVEL = 2.5                   # a road further above or below than this passes over or under the place, and not beside it (m)
AROUND = 40.0                 # so far away one looks for the nearest road


# --- The places -----------------------------------------------------------------------------------

# Opened since 1984, or with another purpose then.
SINCE = """Bibliothèque François Mitterrand;Cour Saint-Émilion;Olympiades;Pont Cardinet;Serge Gainsbourg;Romainville-Carnot;Montreuil-Hôpital;la Dhuys;Coteaux Beauclair;Pont de Bondy (Sgp);
Mairie de Montrouge;Bobigny-Pantin-Raymond Queneau;Gare Rosa Parks;Haussmann-Saint-Lazare;Magenta;Saint-Michel - Notre-Dame;Esplanade de la Défense;la Défense;la Défense (Grande Arche);la Défense Grande Arche;
Nanterre la Folie;Nanterre-la-Folie;Terminal Jules Verne;Théophile Sueur;Gare Vaugirard Montparnasse 3;Funiculaire Gare Basse;Funiculaire Gare Haute;Porte de Clichy*;Neuilly-Porte Maillot*;
Pont du Garigliano - Hôpital Européen Georges Pompidou;Hôpital Européen Georges Pompidou;Institut Mutualiste Montsouris;Hôpital Robert Debré;Halle Pajol;Halle Freyssinet;Aura Paris Plaisance;
Issy Rer;Cluny-la Sorbonne;Boulainvilliers;Avenue du Président Kennedy - Maison de Radio-France"""
WFS = "https://data.geopf.fr/wfs/ows"
ASK = (("equipement_de_transport", "nature IN ('Station de métro','Gare voyageurs uniquement','Gare voyageurs et fret')"), ("zone_d_activite_ou_d_interet", "nature = 'Poste'"),
    ("zone_d_activite_ou_d_interet", "nature IN ('Mairie','Hôpital','Marché')"), ("zone_d_activite_ou_d_interet", "nature = 'Espace public' AND nature_detaillee IN ('Place','Square','Esplanade','Parvis')"))


def fetch_places():
    """Writes phone_places.txt: what it is, its middle (Lambert 93), its size (m) and its name."""
    import urllib.parse
    import urllib.request

    from extent import AREA, CHUNKS
    from extent import square as square_of
    corners = {tuple(np.floor(np.array(square_of(*c)[:2]) / CHUNK).astype(int)) for c in CHUNKS}

    def ask(what):
        layer, which = what
        found = []
        while True:
            q = {"SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "OUTPUTFORMAT": "application/json", "SRSNAME": "EPSG:2154", "TYPENAMES": "BDTOPO_V3:" + layer, "SORTBY": "cleabs",
                "COUNT": 1000, "STARTINDEX": len(found), "CQL_FILTER": "BBOX(geometrie,%d,%d,%d,%d,'EPSG:2154') AND " % AREA + which}
            request = urllib.request.Request(WFS + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "map-data-fetch/1.0"})
            page = json.loads(urllib.request.urlopen(request, timeout=100).read())["features"]
            found += page
            if len(page) < 1000:
                return found
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        found = [f for part in pool.map(ask, ASK) for f in part]
    since, rows = {n.strip() for n in SINCE.split(";")}, set()
    for f in found:
        p, g = f["properties"], f["geometry"]
        name, nature, more = p["toponyme"] or "", p["nature"], p.get("nature_detaillee") or ""
        kind = {"Station de métro": "metro", "Poste": "post", "Mairie": "town_hall", "Hôpital": "hospital", "Marché": "market"}.get(nature, "station" if nature.startswith("Gare") else "square")
        if name in since or name + "*" in since and kind == "station" or "nnexe" in name or "uartier" in name and kind == "town_hall" or kind == "hospital" and "Hôpital" not in name:
            continue
        points = np.concatenate([np.array(ring, float)[:, :2] for part in g["coordinates"] for ring in part[:1]]) if "Polygon" in g["type"] else np.array(g["coordinates"], float).reshape(1, -1)[:, :2]
        low, high = points.min(axis=0), points.max(axis=0)
        x, y = (low + high) / 2
        if (int(x // CHUNK), int(y // CHUNK)) in corners:
            rows.add((kind if kind != "square" else more.lower(), int(round(x)), int(round(y)), int(round((high - low).max())), name))
    with open(PLACES, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Made by \"python phones.py places\" from BD TOPO (IGN, Licence Ouverte): what it is; x; y (Lambert 93); size (m); name\n")
        f.writelines(";".join(map(str, r)) + "\n" for r in sorted(rows))
    print("%d places" % len(rows))


def places():
    out = []
    with open(PLACES, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                kind, x, y, size, name = line.rstrip("\n").split(";", 4)
                out.append((kind, float(x) - ORIGIN[0], ORIGIN[1] - float(y), float(size), name))
    return out


# --- What stands where ----------------------------------------------------------------------------

class Whole:
    """What holds for the whole map, filed by chunk. Each process makes it once."""

    def __init__(self):
        self.kinds = street_things()
        m = read(os.path.join(OUT, "map.bin"))
        self.chunks = {tuple(k) for k in m["chunks"].reshape(-1, 2).tolist()}
        self.corner, self.sheet = np.array([m["x"], m["z"]]), m["sheet"]
        r = read(os.path.join(OUT, "roads.bin"))
        walk = r["walk"].reshape(-1, 2)
        links = r["links"].reshape(-1, 3)
        self.links = filed(np.stack([walk[links[:, 0]], walk[links[:, 1]]], axis=1))
        ways = []
        for at, points in ((r["lane_at"], r["lane_points"]), (r["turn_at"], r["turn_points"])):
            p = points.reshape(-1, 3)[:, [0, 2]]
            last = np.zeros(len(p), bool)
            last[at[1:] - 1] = True
            on = np.flatnonzero(~last[:-1])
            ways.append(np.stack([p[on], p[on + 1]], axis=1))
        self.ways = filed(np.concatenate(ways))
        ends = np.concatenate([r["arm_a"].reshape(-1, 3), r["arm_b"].reshape(-1, 3)])[:, [0, 2]]
        self.crossings = filed(np.stack([ends, ends], axis=1))
        s, w = r["spaces"].reshape(-1, 3)[:, [0, 2]], r["space_ways"].reshape(-1, 2)
        self.spaces = filed(np.stack([s - w * 2.1, s + w * 2.1], axis=1))
        # The gates of the fire stations and the hoardings are written in the scripts of the game.
        number = r"(-?[\d.]+)"
        text = open(os.path.join(SCRIPTS, "fire_stations.gd"), encoding="utf-8").read()
        gates = [(float(m[0]), float(m[2]), float(m[3])) for m in re.findall(r"\[Vector3\(%s, %s, %s\), %s\]" % ((number,) * 4), text)]
        self.gates = np.array(gates).reshape(-1, 3)
        ways = [np.array(re.findall(r"Vector2\(%s, %s\)" % (number, number), m), float) for m in re.findall(r"\"way\": \[(.*?)\]", text)]
        self.trucks = [w for w in ways if len(w)]
        text = open(os.path.join(SCRIPTS, "paris_posters.gd"), encoding="utf-8").read()
        self.boards = [np.array(re.findall(r"Vector3\(%s, %s, %s\)" % ((number,) * 3), m), float)[:, [0, 2]] for m in re.findall(r"\"line\": \[(.*?)\]", text)]
        # Famous buildings: their triangles, where they are no higher than a booth above their foot.
        self.landmarks = {}
        for name in sorted(os.listdir(OUT)):
            if name.startswith("landmark_"):
                d = read(os.path.join(OUT, name))
                if d["reach"][0] > 0:           # its version for afar
                    continue
                t = d["v"].reshape(-1, 3)[d["i"]].reshape(-1, 3, 3) + d["origin"]
                for k, own in split(t[..., [0, 2]]).items():
                    self.landmarks.setdefault(k, []).append(t[own].astype("f4"))


def split(shapes):
    """The numbers of the shapes (n, points, 2) that touch each chunk and its edge."""
    low, high = np.floor((shapes.min(axis=1) - EDGE) / CHUNK).astype(int), np.floor((shapes.max(axis=1) + EDGE) / CHUNK).astype(int)
    out = {}
    many = (high - low).max(axis=1) > 1
    for dx in (0, 1):
        for dz in (0, 1):
            k = low + (dx, dz)
            on = np.flatnonzero((k <= high).all(axis=1) & ~many)
            order = on[np.lexsort((k[on, 1], k[on, 0]))]
            at = np.flatnonzero(np.any(np.diff(k[order], axis=0), axis=1)) + 1 if len(order) else []
            for part in np.split(order, at):
                if len(part):
                    out.setdefault(tuple(k[part[0]].tolist()), []).append(part)
    for i in np.flatnonzero(many):
        for x in range(low[i, 0], high[i, 0] + 1):
            for z in range(low[i, 1], high[i, 1] + 1):
                out.setdefault((x, z), []).append(np.array([i]))
    return {k: np.concatenate(v) for k, v in out.items()}


def filed(lines):
    return {k: lines[v].astype("f4") for k, v in split(lines).items()}


@functools.lru_cache(1)
def whole():
    return Whole()


@functools.lru_cache(48)
def chunk(x, z):
    """Its ground and what stands on it, in world coordinates."""
    d = read(os.path.join(OUT, "chunk_%d_%d.bin" % (x, z)))
    shift = np.array([x * CHUNK, 0.0, z * CHUNK])
    i = d["i"].reshape(-1, 3)[:d["ground"]]
    look = np.column_stack([d["u"].reshape(-1, 2), d["c"].reshape(-1, 4)[:, 0]])[i[:, 0]]
    ground = d["v"].reshape(-1, 3)[i] + shift
    asphalt, plain = look[:, 0] == 6, look[:, 1] == 0
    side = asphalt & plain & (np.abs(look[:, 2] - .35 / 3) < .003)
    street = asphalt & (look[:, 1] == 1) | (look[:, 0] == 4) & (np.abs(look[:, 2] - .95 / 3) > .001) | (look[:, 0] == 5)
    walls, trees, things, rails = (d[k].reshape(-1, n) for k, n in (("walls", 8), ("trees", 6), ("things", 8), ("rails", 7)))
    return dict(side=ground[side], street=ground[street], walls=walls[:, [0, 2, 3, 5]].reshape(-1, 2, 2) + shift[[0, 2]], trees=trees[:, [0, 2]] + shift[[0, 2]],
        things=np.column_stack([things[:, 0], things[:, 1] + shift[0], things[:, 3] + shift[2]]), rails=rails[:, [0, 2, 3, 5]].reshape(-1, 2, 2) + shift[[0, 2]],
        hit=d["hit"].reshape(-1, 3, 3) + shift)


@functools.lru_cache(6)
def sheet(i, j):
    w, h = whole().sheet
    path = os.path.join(OUT, "ground_%d_%d.bin" % (i, j))
    return np.frombuffer(read(path)["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1) if os.path.exists(path) else None


def standing(p):
    """The height that people and cars stand on at these places, as ParisMap.ground_height has it. Under the end of a bridge that is the street above."""
    u = (p - whole().corner) * 2 - .5
    size = whole().sheet * 2
    of = np.floor(u / size).astype(int)
    out = np.full(len(p), np.nan)
    for k in np.unique(of, axis=0):
        if sheet(*k) is None:       # beyond the map
            continue
        on = (of == k).all(axis=1)
        q = u[on] - k * size
        i = np.floor(q).astype(int)
        f, g = q - i, sheet(*k)
        x, z = i.T
        out[on] = ((g[z, x] * (1 - f[:, 0]) + g[z, x + 1] * f[:, 0]) * (1 - f[:, 1]) + (g[z + 1, x] * (1 - f[:, 0]) + g[z + 1, x + 1] * f[:, 0]) * f[:, 1]) * .01
    return out


def street_things():
    """The kinds of street furniture, as the game numbers them."""
    text = open(os.path.join(SCRIPTS, "paris_detail.gd"), encoding="utf-8").read()
    return re.findall(r"\"(\w+)\"", re.search(r"const KINDS := \[(.*?)\]", text, re.S)[1])


def height(x, z):
    """Of the sidewalk there."""
    t = chunk(int(x // CHUNK), int(z // CHUNK))["side"]
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    k = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
    k[np.abs(k) < 1e-9] = 1e-9
    u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / k
    v = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / k
    i = np.argmax(np.minimum(np.minimum(u, v), 1 - u - v))
    return u[i] * a[i, 1] + v[i] * b[i, 1] + (1 - u[i] - v[i]) * c[i, 1]


def find(key):
    """The places in a chunk where a booth can stand, one every 3 m along the curbs: x, y, z, the way to the curb (x, z), how far that is, and how many more fit into a row on either side."""
    w = whole()
    corner = np.array(key) * CHUNK - EDGE
    n = int(round((CHUNK + 2 * EDGE) / PX))
    at = lambda p: (np.asarray(p, float) - corner) / PX - .5
    near = [chunk(x, z) for x in range(key[0] - 1, key[0] + 2) for z in range(key[1] - 1, key[1] + 2) if (x, z) in w.chunks]

    def inside(p):
        """Which of these shapes (n, points, 2) lie here."""
        return ((p.max(axis=1) > corner - 4) & (p.min(axis=1) < corner + CHUNK + 2 * EDGE + 4)).all(axis=1) if len(p) else np.zeros(0, bool)

    def drawn(mode, shapes, line=False):
        image = Image.new(mode, (n, n), 0)
        draw = ImageDraw.Draw(image)
        for k, p in enumerate(at(shapes).reshape(len(shapes), -1).tolist() if len(shapes) else []):
            if line:
                draw.line(p, 1)
            else:
                draw.polygon(p, fill=k + 1 if mode == "I" else 1)
        return np.asarray(image)
    ground = np.concatenate([c["side"] for c in near])
    ground = ground[inside(ground[..., [0, 2]])]
    if not len(ground):
        return np.zeros((0, 8))
    number = drawn("I", ground[..., [0, 2]])
    good = ndimage.distance_transform_edt(number > 0, sampling=PX) >= PAVED
    if not good.any():
        return np.zeros((0, 8))
    street = np.concatenate([c["street"] for c in near])[..., [0, 2]]
    curb, (row, col) = ndimage.distance_transform_edt(drawn("L", street[inside(street)]) == 0, sampling=PX, return_indices=True)
    # What must stay clear: lines, then single places.
    empty = np.zeros((0, 2, 2))
    solid = [c["hit"] for c in near if len(c["hit"])] + w.landmarks.get(key, [])
    solid = [t[:, [a, b]][..., [0, 2]] for t in solid for a, b in ((0, 1), (1, 2), (2, 0))]
    chain = lambda p: np.stack([p[:-1], p[1:]], axis=1)
    for reach, p in ((WALL, solid + [w.links.get(key, empty)] + [chain(b) for b in w.boards] + [c[k] for c in near for k in ("walls", "rails") if len(c[k])]),
            (LANE, [w.ways.get(key, empty), w.spaces.get(key, empty)] + [chain(t) for t in w.trucks])):
        p = np.concatenate(p)
        p = p[inside(p)]
        # Many a famous building has thousands of edges within a pixel: each line once.
        q = np.clip(np.round(at(p)).astype(np.int64) + 256, 0, 2047).reshape(-1, 4)
        p = p[np.unique(q @ np.array([1 << 33, 1 << 22, 1 << 11, 1]), return_index=True)[1]]
        if len(p):
            good &= ndimage.distance_transform_edt(drawn("L", p, True) == 0, sampling=PX) >= reach
    spots = [(x, z, CROSSING) for x, z in w.crossings.get(key, empty)[:, 0]] + [(x, z, r + 1) for x, z, r in w.gates]
    for c in near:
        spots += [(x, z, TREE) for x, z in c["trees"]] + [(x, z, THINGS[w.kinds[int(k)]]) for k, x, z in c["things"] if w.kinds[int(k)] in THINGS]
    free = Image.new("L", (n, n), 1)
    draw = ImageDraw.Draw(free)
    for x, z, r in spots:
        (x, z), r = at((x, z)), r / PX
        if -40 < x < n + 40 and -40 < z < n + 40:
            draw.ellipse((x - r, z - r, x + r, z + r), fill=0)
    good &= np.asarray(free) > 0
    # The best one of each square of 3 m.
    m, size = int(EDGE / PX), int(3.0 / PX)
    z, x = np.nonzero((good & (curb >= CURB[0]) & (curb <= CURB[1]))[m:-m, m:-m])
    if not len(z):
        return np.zeros((0, 8))
    cell = z // size * 1000 + x // size
    z, x = z + m, x + m
    order = np.lexsort((np.abs(curb[z, x] - AT), cell))
    first = order[np.concatenate([[True], np.diff(cell[order]) > 0])]
    z, x = z[first], x[first]
    # The picture is up to 20 cm wrong: one booth stood 1.9 m from the middle of a lane. So measure that again.
    ways = w.ways.get(key, empty)
    if len(ways):
        far = shapely.STRtree(shapely.linestrings(ways)).query_nearest(shapely.points(np.column_stack([x, z]) * PX + .5 * PX + corner), return_distance=True, all_matches=False)[1]
        z, x = z[far > LANE - .15], x[far > LANE - .15]
        if not len(z):
            return np.zeros((0, 8))
    # The way to the curb, in the middle of what the pixels around say.
    way = np.zeros((len(z), 2))
    for dz in range(-3, 4):
        for dx in range(-3, 4):
            a, b = z + dz, x + dx
            v = np.column_stack([col[a, b] - b, row[a, b] - a]).astype(float)
            way += v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    length = np.linalg.norm(way, axis=1)
    way /= np.maximum(length, 1e-6)[:, None]
    along = np.column_stack([-way[:, 1], way[:, 0]])
    p = np.column_stack([x, z]) * PX + .5 * PX + corner
    pixel = lambda q: tuple(np.clip(np.floor((q - corner) / PX).astype(int), 0, n - 1).T[::-1])

    def high(q):
        """The sidewalk at these places, from the plane of the triangle there."""
        k = number[pixel(q)]
        t = ground[np.maximum(k, 1) - 1]
        up = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        up[np.abs(up[:, 1]) < 1e-6, 1] = 1e-6
        return np.where(k > 0, t[:, 0, 1] - ((q[:, 0] - t[:, 0, 0]) * up[:, 0] + (q[:, 1] - t[:, 0, 2]) * up[:, 2]) / up[:, 1], 1e3)

    def stands(q):
        """How high a booth stands there, and whether the ground is level enough."""
        five = [q] + [q + (way * a + along * b) * HALF for a in (-1, 1) for b in (-1, 1)]
        y = np.array([high(k) for k in five])
        level = np.ptp(y, axis=0) < STEEP
        some = np.flatnonzero(level)
        level[some] = (np.abs(y[:, some] - [standing(k[some]) for k in five]) < SAME).all(axis=0)
        return np.maximum(y[0], y.max(axis=0) - SUNK), level
    y, ok = stands(p)
    ok &= length > 44.0                                   # not in a corner
    more = []
    for s in (-1, 1):
        room, fits = np.zeros(len(p), int), ok.copy()
        for k in range(1, MOST):
            q = p + along * NEXT * s * k
            fits &= good[pixel(q)] & (np.abs(curb[pixel(q)] - curb[z, x]) < .3) & stands(q)[1]
            room += fits
        more.append(room)
    return np.column_stack([p[:, 0], y, p[:, 1], way, curb[z, x], *more])[ok]


def beside_fast(p):
    """Which of these places (x, y, z) have the ring road, a slip road or a motorway as the nearest road at their height. What the survey calls a sidewalk there is the hard shoulder,
    or a strip behind the parapet: nobody gets there on foot. On a street that passes above or below such a road a booth is fine."""
    r = read(os.path.join(OUT, "roads.bin"))
    points, at = r["lane_points"].reshape(-1, 3), r["lane_at"]
    lane = np.repeat(np.arange(len(at) - 1), np.diff(at))
    on = np.flatnonzero(lane[:-1] == lane[1:])
    fast = np.frombuffer(bytes(r["lane_fast"]), np.uint8)[lane[on]] > 0

    def nearest(p, own):
        a, way = points[own], points[own + 1] - points[own]
        flat = p[:, [0, 2]]
        i, j = shapely.STRtree(shapely.linestrings(np.stack([a, a + way], axis=1)[..., [0, 2]])).query(shapely.points(flat), predicate="dwithin", distance=AROUND)
        a, way = a[j], way[j]
        t = np.clip(((flat[i] - a[:, [0, 2]]) * way[:, [0, 2]]).sum(axis=1) / np.maximum((way[:, [0, 2]] ** 2).sum(axis=1), 1e-9), 0, 1)
        q = a + way * t[:, None]
        level = np.abs(q[:, 1] - p[i, 1]) < LEVEL
        gap = np.full(len(p), np.inf)
        np.minimum.at(gap, i[level], np.hypot(*(flat[i] - q[:, [0, 2]])[level].T))
        return gap
    gap = nearest(p, on[fast])
    some = np.flatnonzero(gap < np.inf)
    out = np.zeros(len(p), bool)
    out[some] = gap[some] < nearest(p[some], on[~fast])
    return out


# --- Which of them --------------------------------------------------------------------------------

APART = 45.0                  # between two places, at least (m)
# How far apart those are that fill the gaps: in the middle of Paris, in the other arrondissements, in the towns around it.
GAPS = (120.0, 155.0, 250.0)
FAR_CALLS = {"station": .9, "post": .5}          # how many of them have the grey telephone; elsewhere a quarter
REACH = {"metro": 70.0, "station": 110.0, "post": 70.0, "town_hall": 90.0, "hospital": 110.0, "market": 80.0, "place": 60.0, "square": 60.0, "esplanade": 80.0, "parvis": 60.0}


def chance(x, z):
    """Three numbers from 0 to 1 for each place, which depend on nothing but the place."""
    n = (np.round(np.atleast_1d(x) * 4).astype(np.int64) + 100000 << 20 | np.round(np.atleast_1d(z) * 4).astype(np.int64) + 100000).astype(np.uint64)
    out = []
    for k in (1984, 1985, 1986):          # splitmix64
        v = n * np.uint64(3) + np.uint64(k * 0x9E3779B97F4A7C15 % 2 ** 64)
        v = (v ^ v >> np.uint64(30)) * np.uint64(0xBF58476D1CE4E5B9)
        v = (v ^ v >> np.uint64(27)) * np.uint64(0x94D049BB133111EB)
        out.append((v ^ v >> np.uint64(31)) / 2.0 ** 64)
    return np.stack(out, axis=1)


def choose(c, log):
    """c: the rows of find(). Returns x, y, z, yaw and telephone of every booth."""
    luck = chance(c[:, 0], c[:, 2])          # whether a place is taken, which way the door leads, which telephone
    tree = cKDTree(c[:, [0, 2]])
    out, spots, count = [], [], {}
    taken = np.zeros(len(c), bool)

    def stand(i, why, many=1, kind=None):
        """Puts a row there. The door of a single one leads along the street or away from it, those of a row away from it."""
        x, y, z, wx, wz = c[i, :5]
        left, right = c[i, 6:8].astype(int)
        turn = luck[i, 1]
        front = (-wx, -wz) if many > 1 or turn > .8 else (-wz, wx) if turn < .4 else (wz, -wx)
        if kind is None:
            kind = GREY if luck[i, 2] < FAR_CALLS.get(why, .25) else BLUE
        right = min(right, many - 1)
        for k in range(-min(left, many - 1 - right), right + 1):
            q = x - wz * NEXT * k, z + wx * NEXT * k
            out.append((q[0], y if k == 0 else height(*q), q[1], np.arctan2(front[0], front[1]), kind))
            count[why] = count.get(why, 0) + 1
        spots.append((x, z))
        taken[tree.query_ball_point((x, z), APART)] = True

    def near(x, z, reach, from_=0.0, many=1):
        """The best place around: near enough, but not nearer than from_, and with room for a row."""
        i = np.array(tree.query_ball_point((x, z), reach), int)
        i = i[~taken[i]]
        if not len(i):
            return None
        d = np.abs(np.hypot(c[i, 0] - x, c[i, 2] - z) - from_)
        return i[np.argmin(d + 15.0 * np.maximum(many - 1 - c[i, 6] - c[i, 7], 0))]

    x, z, yaw = FILM
    out.append((x, height(x, z), z, yaw, BLUE))
    spots.append((x, z))
    count["film"] = 1
    taken[tree.query_ball_point((x, z), 60.0)] = True
    for x, z, kind, many, why in KNOWN:
        i = near(x, z, 80.0, many=many)
        if i is None:
            log("  no room for the booth at %s" % why)
        else:
            stand(i, "known", many, kind)
            if np.hypot(c[i, 0] - x, c[i, 2] - z) > 30:
                log("  the booth at %s stands %.0f m away" % (why, np.hypot(c[i, 0] - x, c[i, 2] - z)))
    order = ("station", "metro", "post", "town_hall", "place", "hospital", "market", "esplanade", "parvis", "square")
    sites = sorted(places(), key=lambda p: order.index(p[0]))
    missed = 0
    for what, x, z, size, name in sites:
        reach = REACH[what] + size * .5
        many = MOST if what == "station" else 2 if what == "post" or what in ("place", "esplanade") and size > 110 or chance(x, z)[0, 0] < {"metro": .35, "town_hall": .5, "hospital": .5, "market": .5}.get(what, 0.0) else 1
        i = near(x, z, reach, size * .35, many)
        if i is not None:
            stand(i, what, many)
        else:
            missed += not taken[tree.query_ball_point((x, z), reach)].any()
    log("  %d of %d places have no room for a booth" % (missed, len(sites)))
    # The gaps, in any order, but the same one every time.
    towns = json.load(open(os.path.join(HERE, "towns.json"), encoding="utf-8"))
    paris = shapely.Polygon(towns["Paris"])
    shapely.prepare(paris)
    within = shapely.contains_xy(paris, c[:, 0], c[:, 2])
    middle = np.hypot(c[:, 0] - 100.0, c[:, 2] + 700.0) < 3200.0
    gap = np.where(within, np.where(middle, GAPS[0], GAPS[1]), GAPS[2])
    roads = read(os.path.join(OUT, "roads.bin"))
    p = roads["lane_points"].reshape(-1, 3)[:, [0, 2]]
    busy = np.array([len(q) for q in cKDTree(p[::2]).query_ball_point(c[:, [0, 2]], 22.0)])           # wide streets and corners first
    score = luck[:, 0] + np.minimum(busy / 30.0, 1.0)
    placed = np.array(spots)
    grid = {}
    cell = lambda q: (int(q[0] // 125), int(q[1] // 125))
    for s in placed:
        grid.setdefault(cell(s), []).append(tuple(s))
    for i in np.argsort(-score):
        if taken[i]:
            continue
        x, z, g = c[i, 0], c[i, 2], gap[i]
        a, b = cell((x, z))
        if any((x - q[0]) ** 2 + (z - q[1]) ** 2 < g * g for da in (-2, -1, 0, 1, 2) for db in (-2, -1, 0, 1, 2) for q in grid.get((a + da, b + db), ())):
            continue
        stand(i, "street")
        grid.setdefault((a, b), []).append((x, z))
    log("  telephone booths: %d in %d places, %d in Paris (%s)" % (len(out), len(spots), shapely.contains_xy(paris, *np.array(out)[:, [0, 2]].T).sum(),
        ", ".join("%s %d" % q for q in sorted(count.items(), key=lambda q: -q[1]))))
    return np.array(out)


def make(out, write, log=print):
    keys = sorted(whole().chunks)
    with concurrent.futures.ProcessPoolExecutor(int(os.environ.get("BAKE_SHEETS", 3))) as pool:
        rows = np.concatenate(list(pool.map(find, keys, chunksize=60)))
    fast = beside_fast(rows[:, :3])
    log("  %d of %d places left out: they lie beside the ring road, a slip road or a motorway" % (fast.sum(), len(rows)))
    rows = rows[~fast]
    booths = choose(rows, log)
    # By chunk, so that the game finds them.
    k = np.floor(booths[:, [0, 2]] / CHUNK).astype(int)
    booths = booths[np.lexsort((booths[:, 0], k[:, 0], k[:, 1]))]
    write("phones.bin", {"booths": ("float", np.round(booths, 3))})
    return rows, booths


if __name__ == "__main__":
    if sys.argv[1:] == ["places"]:
        fetch_places()
    else:
        t0 = time.time()
        make(OUT, lambda name, value: print("  %s: %d kB" % (name, save(os.path.join(OUT, name), variant(value)) / 1000)))
        print("  %.1f s" % (time.time() - t0))
