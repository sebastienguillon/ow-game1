"""Fourth step of bake.py: who goes where. Lanes, junctions and the turns through them, crosswalks, footpaths
and parking spaces, from the center lines of the streets and the ground of ground.py.

An "arm" is a street where it meets a junction. A "turn" is a way through a junction, from one lane to another.
Everything is in Lambert 93 here; bake.py moves it to the game's coordinates.
"""
import collections
import math

import numpy as np
import shapely
from scipy import ndimage
from shapely import STRtree
from shapely.geometry import LineString, Point

import ground as G

LANE_WIDTH = 3.0
PARKED = 2.05                   # Width of a row of parked cars.
SPACE = 5.9                     # Length of a parking space.
NEAR = 16.0                     # Junctions closer than this are one.
WALK = 3.6                      # Width of a crosswalk.
CLEAR = 2.35                    # Turns that come closer than this get in each other's way.
STUB = 25.0                     # A street that ends sooner behind a junction at the edge of the map is left out: cars would turn round in the junction.
ROOM = 1.3                      # From the middle of a lane to the nearest tree,
ASIDE = 1.05                    # and to the nearest wall or house.
TIGHT = math.radians(110)       # No car turns by more than this within 6 m.
# For people on foot since the 1970s, or not a street at all.
NO_CARS = ("Rue de la Huchette", "Rue de la Harpe", "Rue Saint-Séverin", "Rue Xavier Privas", "Parvis Notre-Dame", "Port ", "PORT SAINT-BERNARD", "Square Alban Satragne", "Voie Georges",
    "quai Madeleine", "Rue du Chat qui Pêche", "Rue de la Parcheminerie", "Rue Saint-Julien", "Rue Galande", "Cour ", "Passage", "Impasse", "Allée", "Galerie", "Péristyle",
    "Rue Pierre Lescot", "Rue de la Ferronnerie", "Rue des Innocents", "Rue de la Cossonnerie", "Rue des Prêcheurs", "Rue Quincampoix", "Rue de Venise", "Rue Brisemiche", "Rue Brantôme",
    "Rue Bernard de Clairvaux", "Rue Nicolas Flamel", "Rue de la Reynie", "Rue Aubry", "Rue des Lombards", "Rue Courtalon", "Rue Sainte-Opportune", "Place Sainte-Opportune", "Rue de la Lingerie",
    "Rue de Viarmes", "Rue Baltard", "Place René Cassin", "Rue Adolphe Jullien", "Rue Clémence Royer", "Place Joachim",
    # Restricted drives through gated courtyards and the promenade in the 17th.
    "Cité des Trois Bornes", "Square du Graisivaudan", "Square de Vivarais", "Rue de la Crèche", "PROM BERNARD LAFAY")
# Ramps to the low quays and tunnels don't share the surface road's height. Drives inside the Gare de Lyon and on a quay. A way under a house for people on foot.
NOT_FOR_CARS = ("TRONROUT0000000000195207", "TRONROUT0000000230033214", "TRONROUT0000000338524318", "TRONROUT0000000000198508", "TRONROUT0000000000199337", "TRONROUT0000000000185344",
    "TRONROUT0000000256812297", "TRONROUT0000000000179873",          # yards for residents on Place Maurice Chevalier and Place Jean-Baptiste Clément, with a hairpin
    # Place André Masson, Rue des Deux Avenues where it leads under a house, and the port of Bercy.
    "TRONROUT0000000289566165", "TRONROUT0000000000205760", "TRONROUT0000000230033208", "TRONROUT0000000000201024",
    # The port of Bercy where it passes under the Pont de Tolbiac, and the way beside the tracks over Boulevard Brune.
    "TRONROUT0000000000203521", "TRONROUT0000000000206009", "TRONROUT0000000000206556", "TRONROUT0000000000205995",
    # Ways that end in a garden or before a wall: at the Parc Georges-Brassens, on Square Adanson, Place du Louvre, beside the Petit Palais, off Avenue de Marigny;
    # to an underground garage on Rue du Bouloi; between the planters of Rue Paul Cézanne and the air shafts of Rue du Général Renault; to the motorway from
    # Rue Escoffier; into the hospital on Boulevard de Port-Royal.
    "TRONROUT0000000357502610", "TRONROUT0000000000201112", "TRONROUT0000002008148476", "TRONROUT0000000000188414", "TRONROUT0000000000187418",
    "TRONROUT0000002206766360", "TRONROUT0000000000184892", "TRONROUT0000000000191067", "TRONROUT0000002292240955", "TRONROUT0000000290538187")
NO_CROSSWALKS = ("Place Charles de Gaulle", "PL CHARLES DE GAULLE")          # people get to the Arc de Triomphe through a tunnel
# The survey loses the curbs in a square or yard. Keep to the width in the register there.
KNOWN_WIDTH = ("Rue des Fossés Saint-Bernard", "Rue du Plâtre", "Cité Riverin", "Rue Charles V", "Rue du Petit Musc", "Rue Albert Thomas",
    "PONT D'AUSTERLITZ", "R JEAN FOURASTIE", "Rue de la Rosière", "Rue de Lourmel", "Rue Auguste Comte", "Rue Berthollet",
    "Quai Saint-Bernard", "Rue Soufflot", "Boulevard de Courcelles", "Avenue de Villiers", "Rue Léon Droux",
    "Rue Bossuet", "Avenue Trudaine", "Avenue d'Eylau", "Rue de Chéroy", "PONT MARIA CASARES",
    "Rue du Mont Cenis", "Rue de Saussure", "Rue Jean Oestreicher")
# On these tight turns keep going into the junction a little longer to clear the corner house.
WIDE_TURNS = {("Rue Aubriot", "Rue Sainte-Croix de la Bretonnerie"), ("Rue de Beauce", "Rue Pastourelle"),
    ("Rue du Pas de la Mule", "Rue des Tournelles"), ("Boulevard Saint-Germain", "Quai Saint-Bernard")}
STRAIGHT, RIGHT, LEFT, BACK = range(4)


class Street:
    """Part of a street between two junctions."""

    def __init__(self, line, p):
        self.line, self.p = line, p
        self.name = p["nom_voie_ban_gauche"] or p["nom_collaboratif_gauche"] or ""
        self.major = int(p["importance"]) <= 4
        self.ends = [None, None]                # junctions
        self.cut = [0.0, 0.0]                   # where the lanes stop, from either end
        self.mouth = [0.0, 0.0]                 # where the junction begins


def pieces_at(line, at):
    """Points and directions along a line."""
    p = shapely.get_coordinates(shapely.line_interpolate_point(line, at))
    d = shapely.get_coordinates(shapely.line_interpolate_point(line, np.minimum(at + 0.5, line.length))) \
        - shapely.get_coordinates(shapely.line_interpolate_point(line, np.maximum(at - 0.5, 0)))
    return p, d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]


def widths(street, tarmac):
    """Distance from the center line to the curbs on its left and right, every 2 m. tarmac: Tarmac."""
    n = max(int(street.line.length / 2), 2)
    at = np.linspace(0.0, street.line.length, n + 1)
    p, d = pieces_at(street.line, at)
    side = np.column_stack([-d[:, 1], d[:, 0]])
    out = []
    tarmac = tarmac.near(shapely.bounds(street.line.buffer(16)))
    for s in (1, -1):
        rays = shapely.linestrings(np.stack([p, p + side * s * 14.0], axis=1))
        on = shapely.intersection(rays, tarmac)
        first = np.zeros(len(p))
        for i, g in enumerate(on):
            for part in shapely.get_parts(g):
                c = shapely.get_coordinates(part)
                r = np.hypot(*(c - p[i]).T)
                if len(r) and r.min() < 1.5:
                    first[i] = max(first[i], r.max())
        # The streets drawn by hand (OURS in ground.py) say how wide they are: several share one roadway, or come out of a gate.
        known = street.p.get("ours") or street.name in KNOWN_WIDTH
        out.append(np.minimum(first, street.p["largeur_de_chaussee"] / 2) if known else first)
    street.at, street.left, street.right = at, *out


def settle(street):
    """Smooth curbs along the street, and how its width is shared out."""
    l, r = street.left, street.right
    w = l + r
    inner = slice(len(w) // 5, len(w) - len(w) // 5) if len(w) > 6 else slice(None)
    usual = float(np.median(w[inner]))
    street.width = usual
    if usual < 2.6:
        return False
    ml, mr = np.median(l[inner]), np.median(r[inner])
    street.wide = w > usual * 1.3 + 0.8                      # here a junction opens up
    # One bay or refuge does not move the curb, but where the street stays narrow for more than 10 m the lanes and the parked cars have to fit.
    steady = lambda v: ndimage.median_filter(v, 9, mode="nearest")
    good = ~street.wide & ((w > 0.6 * usual) | (steady(w) > 2.6) & (np.abs(w - steady(w)) < 0.6))
    if good.sum() < 2:
        good = np.ones(len(w), bool)
    smooth = lambda v, m: ndimage.gaussian_filter1d(np.interp(street.at, street.at[good], np.clip(v[good], np.minimum(m - 1.2, steady(v)[good]), m + 1.2)), 3, mode="nearest")
    street.l, street.r = smooth(l, ml), smooth(r, mr)
    usual = float(np.median(street.l + street.r))
    tightest = float((street.l + street.r)[inner].min())
    way, count = street.p["sens_de_circulation"], street.p["nombre_de_voies"] or 1
    both = way == "Double sens" and usual >= 5.4
    if both:
        n = int(np.clip(min(round(count / 2), (usual / 2) // 2.8, tightest / 2 // 2.5), 1, 2))
        street.lanes = [n, n]
    else:
        n = int(np.clip(min(count, (usual - 0.2) // 2.8, tightest // 2.5), 1, 4))
        street.lanes = [0, n] if way == "Sens inverse" else [n, 0]
    spare = usual - sum(street.lanes) * LANE_WIDTH
    bridge = street.p["position_par_rapport_au_sol"] != "0"
    # Rows of parked cars: right of the first direction, left of it.
    street.parking = [0, 0] if bridge else [int(spare > PARKED - 0.35), int(spare > 2 * PARKED - 0.35)]
    if way == "Sens inverse":
        street.parking.reverse()
    # The share of their width that the parked cars keep: none where the street is too narrow for them.
    street.beside = np.clip((street.l + street.r - sum(street.lanes) * 2.7) / max(sum(street.parking) * PARKED, 0.1), 0, 1)
    return True


def lane_line(street, way, k):
    """Center of lane k (0 on the right) of a direction: 0 along the line, 1 against it."""
    n0, n1 = street.lanes
    right = -street.r + street.parking[0] * PARKED * street.beside           # curb to curb, + is left
    left = street.l - street.parking[1] * PARKED * street.beside
    room = (left - right) / (n0 + n1)
    each = np.minimum(room, 3.6)
    if n0 and n1:
        # Each half of the street keeps to its own side.
        off = right + room * (k + 0.5) if way == 0 else left - room * (k + 0.5)
    else:
        middle = (left + right) / 2
        off = middle + (k - (n0 + n1 - 1) / 2) * each * (1 if way == 0 else -1)
    return off


class Tarmac:
    """The roadway in squares: what is asked of a small part of it does not have to look at the whole city."""

    def __init__(self, faces, area, side=100):
        tree, cells = STRtree(faces), [shapely.box(x, y, x + side, y + side) for x in range(int(area[0]), int(area[2]), side) for y in range(int(area[1]), int(area[3]), side)]
        parts = [shapely.union_all(shapely.intersection(faces[tree.query(c, predicate="intersects")], c), grid_size=0.01) for c in cells]
        self.tree = STRtree(np.array([p for p in parts if not p.is_empty], dtype=object))

    def near(self, box):
        """The part of the roadway in a box (x0, y0, x1, y1)."""
        b = shapely.box(*box)
        return shapely.union_all(shapely.intersection(self.tree.geometries[self.tree.query(b, predicate="intersects")], b), grid_size=0.01)


def build(r, planted, cafes, log=print):
    """planted: the trees of parks.py; cafes: the terraces of cafes.py. Footpaths go around both."""
    F, kinds = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
    x0, y0, x1, y1 = r["area"]
    squares = Tarmac(F[np.isin(kinds, (G.STREET, G.BRIDGE))], r["area"])
    tarmac = shapely.union_all(squares.tree.geometries, grid_size=0.01)
    shapely.prepare(tarmac)
    streets = []
    frame = shapely.box(x0 + 6, y0 + 6, x1 - 6, y1 - 6)              # room to turn round before the edge
    hills = shapely.Polygon(r.get("hills"))
    for line, p, curbs in r["lanes"]:
        name = p["nom_voie_ban_gauche"] or p["nom_collaboratif_gauche"] or ""
        if p["acces_vehicule_leger"] != "Libre" and line.within(hills):                     # avenues for walks and carriages
            continue
        if name == "TUNNEL HENRI IV" or p["cleabs"] in NOT_FOR_CARS:
            continue
        if p["cleabs"] == "TRONROUT0000000295218961":
            # Private drive through a carriage entrance on Rue de Courcelles.
            continue
        if name == "Rue Roger Verlomme":
            # The register cuts across the sidewalk. Follow the bend between the surveyed curbs.
            line = LineString([line.coords[0], (653568, 6862028.64), line.coords[-1]])
        if p["cleabs"] == "TRONROUT0000000000198764":
            # Rue Auguste Comte bends around the wall at the southern gate of the Luxembourg.
            line = LineString([*line.coords[:-1], (651277, 6860677.2), (651292, 6860676.5), line.coords[-1]])
        if not (curbs or line.intersection(squares.near(line.buffer(1).bounds)).length > 0.8 * line.length) or p["acces_vehicule_leger"] == "Physiquement impossible" or name.startswith(NO_CARS) or p["largeur_de_chaussee"] < 3:
            continue
        for part in shapely.get_parts(line.intersection(frame)):
            if part.length > (1.0 if line.within(frame) else STUB):
                streets.append(Street(part, p))
    G.on_cores(lambda s: widths(s, squares), streets)
    streets = [s for s in streets if s.line.length < 14 or settle(s)]
    log("  %d streets" % len(streets))

    # Junctions: ends that meet, joined when a short piece of street is all there is between them.
    key = lambda q: (round(q[0], 1), round(q[1], 1))
    parent = {}

    def find(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    count = collections.Counter(key(q) for s in streets for q in (s.line.coords[0], s.line.coords[-1]))
    long_ = []
    for s in streets:
        a, b = key(s.line.coords[0]), key(s.line.coords[-1])
        find(a), find(b)
        if s.line.length < NEAR and (count[a] > 1 and count[b] > 1 or not hasattr(s, "lanes")):
            parent[find(a)] = find(b)
        else:
            long_.append(s)
    streets = [s for s in long_ if hasattr(s, "lanes") and find(key(s.line.coords[0])) != find(key(s.line.coords[-1]))]
    junctions = {}
    for i, s in enumerate(streets):
        for e, q in enumerate((s.line.coords[0], s.line.coords[-1])):
            junctions.setdefault(find(key(q)), []).append((i, e))
    # Where does the junction begin on each arm?
    for s in streets:
        n = len(s.at)
        for e in (0, 1):
            wide = s.wide if e == 0 else s.wide[::-1]
            stop = 0
            for i in range(min(n - 1, 16)):
                if wide[i]:
                    stop = i + 1
                elif i - stop >= 2:
                    break
            s.mouth[e] = min(max(s.at[stop], 2.5), s.line.length * 0.4)
    ids = {k: i for i, k in enumerate(sorted(junctions))}
    nodes, arms = [], []
    for k in sorted(junctions):
        ends = junctions[k]
        pts = np.array([streets[i].line.coords[0 if e == 0 else -1] for i, e in ends])
        for i, e in ends:
            s = streets[i]
            s.ends[e] = ids[k]
            alone = len(ends) < 3
            x, y = s.line.coords[0 if e == 0 else -1][:2]
            dead_end = len(ends) == 1 and min(x - x0, x1 - x, y - y0, y1 - y) > 25          # cars turn before the wall
            s.cut[e] = min(s.mouth[e] + (6.0 if dead_end else 0.5 if alone else WALK + 1.6), s.line.length * 0.45)
        majors = sum(streets[i].major for i, _ in ends)
        nodes.append(dict(center=pts.mean(axis=0), ends=ends, lights=len(ends) >= 3 and majors >= 2))
    log("  %d streets between %d junctions" % (len(streets), len(nodes)))

    # Arms, and in which phase of the lights they go: with the main street or across it.
    arm_of = {}
    for j, node in enumerate(nodes):
        turn = []
        for i, e in node["ends"]:
            s = streets[i]
            at = min(s.mouth[e] + 0.8 + WALK / 2, s.line.length * 0.5)
            q, d = pieces_at(s.line, np.array([at if e == 0 else s.line.length - at]))
            q, d = q[0], d[0] * (1 if e == 0 else -1)          # away from the junction
            w = np.interp(at if e == 0 else s.line.length - at, s.at, s.l), np.interp(at if e == 0 else s.line.length - at, s.at, s.r)
            left, right = (w if e == 0 else w[::-1])
            side = np.array([-d[1], d[0]])
            turn.append((math.atan2(d[1], d[0]), streets[i].width * (2 if s.major else 1), len(arms)))
            arm_of[i, e] = len(arms)
            arms.append(dict(node=j, a=q + side * left, b=q - side * right, away=d, street=i, end=e, phase=0,
                closed=s.name in NO_CROSSWALKS, painted=s.name not in NO_CROSSWALKS and len(node["ends"]) >= 3 and (node["lights"] or s.width > 6.5)))
        if turn:
            main = max(turn, key=lambda t: t[1])[0]
            for angle, _, a in turn:
                off = abs((angle - main + math.pi / 2) % math.pi - math.pi / 2)
                arms[a]["phase"] = int(off > math.radians(42))

    # Lanes.
    lanes = []
    for i, s in enumerate(streets):
        a, b = s.cut[0], s.line.length - s.cut[1]
        at = np.linspace(a, b, max(int((b - a) / 6), 1) + 1)
        p, d = pieces_at(s.line, at)
        side = np.column_stack([-d[:, 1], d[:, 0]])
        for way in (0, 1):
            for k in range(s.lanes[way]):
                off = np.interp(at, s.at, lane_line(s, way, k))
                q = p + side * off[:, None]
                if way:
                    q = q[::-1]
                lanes.append(dict(points=q, street=i, way=way, k=k, n=s.lanes[way], start=arm_of[i, way], end=arm_of[i, 1 - way],
                    speed=13.5 if s.major and s.width > 7 else 10.5 if s.width > 5 else 8.0))
    solid = np.concatenate([F[np.isin(kinds, (G.WALL, G.HOUSE))], *(shapely.get_parts(v["fence"]) for v in r["parks"].values())])
    whole = shapely.get_type_id(solid) == 3
    whole[whole] = shapely.area(shapely.polygons(shapely.get_exterior_ring(solid[whole]))) < 900
    solid[whole] = shapely.polygons(shapely.get_exterior_ring(solid[whole]))            # nobody drives through what a wall surrounds
    solid = STRtree(solid)
    aside(lanes, solid)
    turns = []
    out_of, into = collections.defaultdict(list), collections.defaultdict(list)
    for n, lane in enumerate(lanes):
        out_of[lane["start"]].append(n)
        into[lane["end"]].append(n)
    road = tarmac.buffer(-0.5)
    shapely.prepare(road)
    for j, node in enumerate(nodes):
        here = [arm_of[e] for e in node["ends"]]
        first = len(turns)
        for a in here:
            for n in into[a]:
                p0 = lanes[n]["points"][-1]
                d0 = -arms[a]["away"]
                ways = []
                for b in here:
                    if not out_of[b] or (b == a and len(here) > 1):
                        continue
                    d1 = arms[b]["away"]
                    angle = math.degrees(math.atan2(d0[0] * d1[1] - d0[1] * d1[0], d0 @ d1))       # + is left
                    kind = BACK if b == a or abs(angle) > 155 else STRAIGHT if abs(angle) < 38 else LEFT if angle > 0 else RIGHT
                    ways.append((kind, abs(angle), b))
                # Of several ways ahead, one is straight on.
                ahead = sorted(w for w in ways if w[0] == STRAIGHT)
                if not ahead and ways:
                    ahead = [min(ways, key=lambda w: w[1])]
                me, count_ = lanes[n]["k"], lanes[n]["n"]
                for kind, angle, b in ways:
                    if kind == BACK and len(ways) > 1:
                        continue
                    if kind == LEFT and me != count_ - 1 and len(ways) > 1 or kind == RIGHT and me != 0 and len(ways) > 1:
                        continue
                    to = sorted(out_of[b], key=lambda m: lanes[m]["k"])
                    if kind == STRAIGHT:
                        to = [to[min(me, len(to) - 1)]] if me < count_ - 1 or len(to) <= count_ else to[me:]
                    else:
                        to = [to[-1] if kind == LEFT else to[0]]
                    for m in to:
                        pair = streets[arms[a]["street"]].name, streets[arms[b]["street"]].name
                        points = around(solid, road, [curve(p0, d0, lanes[m]["points"][0], arms[b]["away"], reach) for reach in ((1.65,) if pair in WIDE_TURNS else (1.0, 1.3, 0.75, 1.65, 0.5))])
                        turns.append(dict(node=j, start=n, end=m, kind=kind, points=points))
        # Leave out the ways over a sidewalk, if there is another.
        mine = turns[first:]
        del turns[first:]
        for t in mine:
            t["off"] = 1 - shapely.contains_xy(road, t["points"]).mean()
        for n in {t["start"] for t in mine}:
            these = sorted((t for t in mine if t["start"] == n), key=lambda t: t["off"])
            turns += [t for i, t in enumerate(these) if i == 0 or t["off"] < 0.25]
        # And those too tight for a car, if its lane has another way on and the street another way in.
        mine = turns[first:]
        left = list(mine)
        bend = [sharpest(np.concatenate([lanes[t["start"]]["points"][-12:, :2], t["points"], lanes[t["end"]]["points"][:12, :2]])) for t in mine]
        for i in np.argsort(bend)[::-1]:
            if bend[i] < TIGHT:
                break
            t, others = mine[i], [u for u in left if u is not mine[i]]
            if any(u["start"] == t["start"] for u in others) and any(lanes[u["end"]]["start"] == lanes[t["end"]]["start"] for u in others):
                t["tight"], left = True, others              # goes in without_dead_ends
        aside(turns[first:], solid, ends=False)
        node["turns"] = range(first, len(turns))
        for a in node["turns"]:
            turns[a]["against"] = []
        for a in node["turns"]:
            for b in range(a + 1, len(turns)):
                s, t = turns[a], turns[b]
                if s["start"] == t["start"]:
                    continue
                if s["end"] == t["end"] or np.hypot(*(s["points"][:, None] - t["points"][None]).transpose(2, 0, 1)).min() < CLEAR:
                    s["against"].append(b)
                    t["against"].append(a)
    lanes, turns = without_dead_ends(lanes, turns, nodes, r["area"], log)
    log("  %d lanes, %d turns, %d junctions with lights" % (len(lanes), len(turns), sum(n["lights"] for n in nodes)))
    for x, y, k in in_the_way(F, kinds, lanes + turns):
        log("  WARNING: %s in a lane at game position %.0f, %.0f" % (k, x - 652000, 6861800 - y))
    ways = np.array([LineString(w["points"]) for w in lanes + turns if len(w["points"]) > 1], dtype=object)
    i, j = solid.query(ways, predicate="dwithin", distance=0.75)
    tight = shapely.get_coordinates(shapely.shortest_line(ways[i], solid.geometries[j])).reshape(-1, 2, 2)[:, 0]
    log("  too close to a wall or a house: " + (", ".join(sorted({"%.0f %.0f" % (round((x - 652000) / 3) * 3, round((6861800 - y) / 3) * 3) for x, y in tight})) or "nowhere"))
    planted = beside(planted, lanes + turns, log)
    paths, links = footpaths(r, F, kinds, arms, nodes, planted[:, :2], [c["area"] for c in cafes], log)
    level = [w["points"] for w in lanes if streets[w["street"]].p["position_par_rapport_au_sol"] == "0"] + [w["points"] for w in turns]       # not on bridges
    spaces = parking(streets, arms, tarmac, shapely.union_all([d[0] for d in r["decks"]]), level, log)
    return dict(streets=streets, nodes=nodes, arms=arms, lanes=lanes, turns=turns, paths=paths, links=links, spaces=spaces, planted=planted,
        lines=lines(streets, arms, nodes, arm_of, log))


def sharpest(q, run=6.0):
    """By how much a way turns within `run` metres, at most (rad)."""
    q = shapely.get_coordinates(shapely.segmentize(LineString(q), 0.5))
    d = np.diff(q, axis=0)
    long = np.hypot(*d.T)
    d, long = d[long > 1e-6], long[long > 1e-6]
    if len(d) < 2:
        return 0.0
    s, way = np.cumsum(long), np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    return float(np.abs(way[np.minimum(np.searchsorted(s, s + run), len(s) - 1)] - way).max())


def around(solid, road, ways):
    """The first way that does not come too close to a wall or a house, or the one that stays furthest away. Not over more of a sidewalk than the usual one."""
    best, usual = None, shapely.contains_xy(road, ways[0]).mean() - 0.05
    for w in ways:
        if best is not None and shapely.contains_xy(road, w).mean() < usual:
            continue
        line = LineString(w)
        near = solid.query(line, predicate="dwithin", distance=ASIDE)
        if not len(near):
            return w
        far = shapely.distance(line, solid.geometries[near]).min() - 0.1 * shapely.length(shapely.intersection(line, solid.geometries[near])).sum()
        if best is None or far > best[0] + 0.05:
            best = far, w
    return best[1]


def aside(ways, solid, ends=True):
    """Moves the ways past the corners of houses and walls, where a car would touch them, by up to 1.6 m. ends: also their ends."""
    lines = np.array([LineString(w["points"]) for w in ways], dtype=object)
    for n in np.unique(solid.query(lines, predicate="dwithin", distance=ASIDE)[0]) if len(lines) else ():
        old = shapely.get_coordinates(shapely.segmentize(lines[n], 1.5))
        moved = np.zeros_like(old)
        free = np.ones(len(old))
        if not ends:
            free[[0, -1]] = 0
        for _ in range(12):
            q = shapely.points(old + moved)
            i, j = solid.query(q, predicate="dwithin", distance=ASIDE - 0.01)
            if not len(i):
                break
            what = solid.geometries[j]
            line = np.where(shapely.get_type_id(what) == 3, shapely.get_exterior_ring(what), what)
            foot = shapely.get_coordinates(shapely.shortest_line(q[i], line)).reshape(-1, 2, 2)[:, 1]
            off = (old + moved)[i] - foot
            far = np.hypot(*off.T) * np.where(shapely.contains(what, q[i]), -1, 1)
            push = np.where((np.abs(far) > 0.02)[:, None], off / np.where(np.abs(far) > 0.02, far, 1)[:, None] * (ASIDE - far)[:, None], 0)
            step = np.zeros_like(old)
            np.add.at(step, i, push)
            step /= np.maximum(np.bincount(i, minlength=len(old)), 1)[:, None]
            moved += step * free[:, None]
            # Its neighbours come along, or the way would have a kink.
            moved[1:-1] = np.where((np.hypot(*step[1:-1].T) > 0)[:, None], moved[1:-1], (moved[:-2] + 2 * moved[1:-1] + moved[2:]) / 4) * free[1:-1, None]
            moved /= np.maximum(np.hypot(*moved.T) / 1.6, 1.0)[:, None]
        if np.hypot(*moved.T).max() > 0.05:
            ways[n]["points"] = shapely.get_coordinates(LineString(old + moved).simplify(0.04))


def beside(planted, ways, log):
    """The trees without those that a car would hit: some stand on islands and widened sidewalks of today. A step aside is enough for most."""
    lines = np.array([LineString(w["points"]) for w in ways if len(w["points"]) > 1], dtype=object)
    find = STRtree(lines)
    at = shapely.points(planted[:, :2])
    planted, close = planted.copy(), np.unique(find.query(at, predicate="dwithin", distance=ROOM)[0])
    gone = []
    for i in close:
        q = planted[i, :2]
        line = lines[find.nearest(at[i])]
        c = shapely.get_coordinates(line.interpolate(line.project(at[i])))[0]
        away = (q - c) / max(math.dist(q, c), 1e-6)
        new = Point(c + away * (ROOM + 0.02))
        if math.dist(q, c) < ROOM - 0.5 or len(find.query(new, predicate="dwithin", distance=ROOM)):
            gone.append(i)
        else:
            planted[i, :2] = new.x, new.y
    log("  %d trees moved out of the way of cars, %d left out" % (len(close) - len(gone), len(gone)))
    return np.delete(planted, gone, axis=0)


def without_dead_ends(lanes, turns, nodes, area, log):
    """Leaves out the lanes that lead nowhere, unless they leave the map."""
    x0, y0, x1, y1 = area
    edge = np.array([min(q[0] - x0, x1 - q[0], q[1] - y0, y1 - q[1]) < 25 for q in (l["points"][-1] for l in lanes)])

    def leading_on(turns):
        good = edge.copy()
        while True:
            new = good.copy()
            for t in turns:
                new[t["start"]] |= good[t["end"]]
            if (new == good).all():
                return good
            good = new
    every = leading_on(turns)
    # The turns too tight for a car go, but not the only way out of a quarter.
    while True:
        turns_left = [t for t in turns if "tight" not in t]
        good = leading_on(turns_left)
        back = [t for t in turns if "tight" in t and not good[t["start"]] and good[t["end"]]]
        if not back:
            break
        for t in back:
            del t["tight"]
    assert (good == every).all()
    log("  %d turns too tight for a car left out" % (len(turns) - len(turns_left)))
    lane_rank, keep = np.cumsum(good) - 1, []
    for i, t in enumerate(turns):
        if good[t["start"]] and good[t["end"]] and "tight" not in t:
            keep.append(i)
    rank = {i: k for k, i in enumerate(keep)}
    out = []
    for i in keep:
        t = turns[i]
        out.append({**t, "start": int(lane_rank[t["start"]]), "end": int(lane_rank[t["end"]]), "against": [rank[a] for a in t["against"] if a in rank]})
    for n in nodes:
        n["turns"] = [rank[i] for i in n["turns"] if i in rank]
    return [l for l, ok in zip(lanes, good) if ok], out


def in_the_way(F, kinds, ways, half=1.05, least=1.0):
    """Places where a car would hit something of the ground: walls, houses, water."""
    lanes = shapely.buffer([LineString(w["points"]) for w in ways if len(w["points"]) > 1], half, cap_style="flat")
    out = []
    for kind, name in ((G.WALL, "a wall"), (G.HOUSE, "a house"), (G.WATER, "water")):
        there = F[kinds == kind]
        i, j = shapely.STRtree(there).query(lanes, predicate="intersects")
        hit = shapely.intersection(there[j], lanes[i])
        s = shapely.area(hit) > least
        out += sorted({(round(c.x), round(c.y), name) for c in shapely.centroid(hit[s])})
    return out


def curve(p0, d0, p1, d1, reach=1.0):
    """A smooth way from one lane to the next."""
    l = math.dist(p0, p1)
    # Where the two lanes would meet is the best place to turn around.
    cross = d0[0] * d1[1] - d0[1] * d1[0]
    h0 = h1 = l * 0.4
    if abs(cross) > 0.2:
        w = p1 - p0
        u, v = (w[0] * d1[1] - w[1] * d1[0]) / cross, (w[0] * d0[1] - w[1] * d0[0]) / cross
        if 0 < u < l * 1.5 and 0 < -v < l * 1.5:
            h0, h1 = u * 0.62, -v * 0.62
    t = np.linspace(0, 1, max(int(l / 1.6), 6) + 1)[:, None]
    a, b = p0 + d0 * (h0 * reach), p1 - d1 * (h1 * reach)
    return p0 * (1 - t) ** 3 + 3 * a * t * (1 - t) ** 2 + 3 * b * t ** 2 * (1 - t) + p1 * t ** 3


def joined(shapes, area, side=400):
    """The union of many shapes: square by square first, on several cores."""
    if not len(shapes):
        return shapely.Polygon()
    c = shapely.centroid(shapes)
    cell = np.unique(((shapely.get_x(c) - area[0]) // side).astype(int) * 1000 + ((shapely.get_y(c) - area[1]) // side).astype(int), return_inverse=True)[1]
    parts = G.on_cores(lambda k: shapely.union_all(shapes[cell == k], grid_size=0.01), range(cell.max() + 1))
    return shapely.union_all(parts, grid_size=0.01)


def edges(open_, walk, area, reach, tight, side=250):
    """Lines that far from the edge of what is open, where there is a sidewalk with that much room. Square by square, on several cores."""
    def work(at):
        core, more = shapely.box(at[0], at[1], at[0] + side, at[1] + side), shapely.box(at[0] - 10, at[1] - 10, at[0] + side + 10, at[1] + side + 10)
        free = shapely.intersection(open_, more).buffer(-reach, quad_segs=2)
        line = shapely.boundary(free).simplify(0.25).intersection(core)
        return shapely.get_parts(line.intersection(shapely.intersection(walk, more).buffer(-tight)))
    shapely.prepare([open_, walk])
    lines = np.concatenate(G.on_cores(work, [(x, y) for x in range(int(area[0]), int(area[2]), side) for y in range(int(area[1]), int(area[3]), side)]))
    return shapely.line_merge(shapely.union_all(lines[shapely.get_dimensions(lines) == 1]))


def around_trees(ways, trees, walk, room=0.75):
    """Ways that keep that far from the trunks, on the side where there is ground to walk on."""
    shapely.prepare(walk)
    find = STRtree(shapely.points(trees))
    out = []
    for g in ways:
        near = trees[find.query(g, predicate="dwithin", distance=room - 0.1)]
        extra = []
        for t in near:
            u = g.project(Point(t))
            a, b = (np.array(g.interpolate(min(max(u + e, 0), g.length)).coords[0]) for e in (-0.3, 0.3))
            d = (b - a) / max(math.dist(a, b), 1e-6)
            side = np.array([-d[1], d[0]])
            side *= 1 if (np.array(g.interpolate(u).coords[0]) - t) @ side >= 0 else -1
            spot = next((q for q in (t + side * room, t - side * room) if walk.contains(Point(q))), None)
            if spot is not None:
                extra.append((u, spot))
        if extra:
            c = np.array(g.coords)
            keep = zip(np.append(0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))), c)
            keep = [(u, c) for u, c in keep if all(math.dist(c, t) > room - 0.1 for t in near)]
            points = [c for _, c in sorted(keep + extra + [(u + e, np.array(g.interpolate(u + e).coords[0])) for u, _ in extra for e in (-1.5, 1.5)
                if 0 < u + e < g.length and all(abs(u + e - v) > 1.0 for v, _ in extra)], key=lambda v: v[0])]
            if len(points) < 2:
                continue
            g = LineString(points)
        out.append(g)
    return out


def footpaths(r, F, kinds, arms, nodes, trees, terraces, log):
    """Ways for people: along the walls and the water's edge, and over the crosswalks. Returns points, and links
    (from, to, arm of the crosswalk or -1)."""
    area = r["area"]
    walk = joined(F[np.isin(kinds, (G.SIDEWALK, G.LANE, G.BRIDGE_WALK, G.PATH))], area)
    open_ = shapely.union_all([walk, joined(F[np.isin(kinds, (G.STREET, G.BRIDGE))], area)])
    fences = shapely.union_all([*(v["fence"] for v in r["parks"].values()), G.FOUNTAIN]).buffer(0.05)
    open_ = open_.difference(shapely.union_all([fences, *terraces]))
    walls = shapely.union_all([joined(F[kinds == G.WALL], area).buffer(-0.04), fences, *shapely.buffer(terraces, -0.04)])
    shapely.prepare([walls, fences])
    blocked = lambda a, b: walls.intersects(LineString([a, b]))
    ways = [edges(open_, walk, area, reach, tight) for reach, tight in ((0.85, 0.25), (3.2, 1.2))]
    parts = [g for w in ways for g in shapely.get_parts(w) if g.length > 6]
    parts = around_trees(parts, trees, walk.difference(fences.buffer(0.3)))
    # The nearby road bridge breaks up the paths along the edges of this narrow footbridge.
    # Keep one continuous path between the two landings.
    parts.append(LineString(G.BRIDGE_AXES["passerelle Maria Schneider"]))
    tree = STRtree(parts)
    # Crosswalks start at the nearest path on either side.
    joints = collections.defaultdict(list)
    crossings = []
    for n, a in enumerate(arms):
        if len(nodes[a["node"]]["ends"]) < 3 and not a["painted"] or a["closed"]:
            continue
        ends = []
        for side, other in (("a", "b"), ("b", "a")):
            out_ = (a[side] - a[other]) / max(math.dist(a[side], a[other]), 0.1)
            q = next((c for c in (a[side] + out_ * e for e in (0.5, 0.0, -0.5, -1.0)) if not blocked((a[side] + a[other]) / 2, c)), a[side])          # this side of a railing
            near = tree.query(Point(q), predicate="dwithin", distance=11)
            best = min(((parts[i].distance(Point(q)), i) for i in near), default=None)
            if best is None:
                break
            at = parts[best[1]].project(Point(q))
            joints[best[1]].append(at)
            ends.append((q, shapely.get_coordinates(parts[best[1]].interpolate(at))[0]))
        if len(ends) == 2:
            crossings.append((n, ends))
    # Paths that end near each other go on into each other.
    index, points, links = {}, [], []

    def node(q):
        k = (round(q[0] * 5), round(q[1] * 5))
        if k not in index:
            index[k] = len(points)
            points.append(q)
        return index[k]
    for i, g in enumerate(parts):
        at = sorted({0.0, g.length, *joints[i], *(g.project(Point(c)) for c in g.coords)})
        q = shapely.get_coordinates(shapely.line_interpolate_point(g, at))
        n = [node(c) for c in q]
        links += [(a, b, -1) for a, b in zip(n[:-1], n[1:]) if a != b]
    for n, ends in crossings:
        (qa, pa), (qb, pb) = ends
        if blocked(qa, pa) or blocked(qb, pb) or fences.intersects(LineString([qa, qb])):
            continue
        a, b, c, d = node(pa), node(qa), node(qb), node(pb)
        links += [(u, v, k) for u, v, k in ((a, b, -1), (b, c, n), (c, d, -1)) if u != v]
    P = np.array(points)
    degree = np.bincount(np.array(links)[:, :2].ravel(), minlength=len(P))
    solid = joined(F[np.isin(kinds, (G.HOUSE, G.WATER, G.COURT))], area).buffer(-0.1)
    shapely.prepare(solid)
    loose = np.flatnonzero(degree == 1)
    t = STRtree(shapely.points(P))
    for i in loose:
        near = [j for j in t.query(Point(P[i]), predicate="dwithin", distance=5.0) if j != i and not any({i, j} == {u, v} for u, v, _ in links[-1:])]
        near.sort(key=lambda j: math.dist(P[i], P[j]))
        for j in near[:6]:
            if math.dist(P[i], P[j]) > 0.3 and not solid.intersects(LineString([P[i], P[j]])) and not blocked(P[i], P[j]):
                links.append((int(i), int(j), -1))
                break
    # Only what hangs together.
    group = np.arange(len(P))
    L = np.array(links)
    while True:
        low = np.minimum(group[L[:, 0]], group[L[:, 1]])
        new = group.copy()
        np.minimum.at(new, L[:, 0], low)
        np.minimum.at(new, L[:, 1], low)
        if (new == group).all():
            break
        group = new
    size = np.bincount(group, minlength=len(P))
    keep = size[group] > 30
    rank = np.cumsum(keep) - 1
    L = L[keep[L[:, 0]]]
    L = np.unique(np.column_stack([np.sort(rank[L[:, :2]], axis=1), L[:, 2]]), axis=0)
    log("  %d footpaths, %.1f km, %d over crosswalks" % (len(L), np.hypot(*(P[keep][L[:, 0]] - P[keep][L[:, 1]]).T).sum() / 1000, (L[:, 2] >= 0).sum()))
    return P[keep], L


def parking(streets, arms, tarmac, decks, ways, log):
    """Places of parked cars: x, y, direction x, y. Rejects spots in the way of `ways` or overlapping another parked car."""
    out = []
    shapely.prepare(decks)
    for s in streets:
        a, b = s.mouth[0] + WALK + 5, s.line.length - s.mouth[1] - WALK - 5
        n = int((b - a) / SPACE)
        if n < 1:
            continue
        at = a + (b - a - n * SPACE) / 2 + SPACE * (np.arange(n) + 0.5)
        p, d = pieces_at(s.line, at)
        side = np.column_stack([-d[:, 1], d[:, 0]])
        for k, row in enumerate(s.parking):
            if row:
                off = -np.interp(at, s.at, s.r) + PARKED / 2 if k == 0 else np.interp(at, s.at, s.l) - PARKED / 2
                q = p + side * off[:, None]
                way = 1 if s.lanes[0] and (k == 0 or not s.lanes[1]) else -1
                ok = shapely.contains_xy(tarmac, q) & shapely.contains_xy(tarmac, q + d * 2.4 + side * (0.7 if k else -0.7)) & shapely.contains_xy(tarmac, q - d * 2.4 + side * (0.7 if k else -0.7))
                if s.p["position_par_rapport_au_sol"] == "0":
                    ok &= ~shapely.contains_xy(decks, q)                  # a quay goes on below the bridge, which is the ground here
                out += np.column_stack([q, d * way])[ok].tolist()
    out = np.array(out).reshape(-1, 4)
    if not len(out):
        log("  0 parking spaces")
        return out
    long, side = out[:, 2:] * 2.3, np.column_stack([-out[:, 3], out[:, 2]]) * 0.9
    cars = shapely.polygons(np.stack([out[:, :2] + long + side, out[:, :2] - long + side, out[:, :2] - long - side, out[:, :2] + long - side], axis=1))
    hit = np.zeros(len(out), bool)
    hit[STRtree(cars).query([LineString(w) for w in ways], predicate="dwithin", distance=1.15)[1]] = True
    clear = out[~hit]
    kept = []
    grid = collections.defaultdict(list)
    cell = 10.0
    hl, hw = 2.7, 1.0                         # less than SPACE: the next car in the row stands at 5.9 m, give or take a centimetre of rounding
    for x, y, dx, dy in clear:
        gx, gy = int(math.floor(x / cell)), int(math.floor(y / cell))
        clash = False
        for ox in range(gx - 1, gx + 2):
            for oy in range(gy - 1, gy + 2):
                for j in grid.get((ox, oy), ()):
                    x2, y2, dx2, dy2 = kept[j]
                    rx, ry = x2 - x, y2 - y
                    if rx * rx + ry * ry > 42.0:
                        continue
                    dot_ff = abs(dx * dx2 + dy * dy2)
                    dot_fr = abs(dx * (-dy2) + dy * dx2)
                    if abs(rx * dx + ry * dy) >= hl + hl * dot_ff + hw * dot_fr:
                        continue
                    if abs(rx * (-dy) + ry * dx) >= hw + hl * dot_fr + hw * dot_ff:
                        continue
                    if abs(rx * dx2 + ry * dy2) >= hl + hl * dot_ff + hw * dot_fr:
                        continue
                    if abs(rx * (-dy2) + ry * dx2) >= hw + hl * dot_fr + hw * dot_ff:
                        continue
                    clash = True
                    break
                if clash:
                    break
            if clash:
                break
        if clash:
            continue
        grid[(gx, gy)].append(len(kept))
        kept.append((x, y, dx, dy))
    log("  %d parking spaces; %d in the way, %d overlapping" % (len(kept), hit.sum(), len(clear) - len(kept)))
    return np.array(kept).reshape(-1, 4)


def lines(streets, arms, nodes, arm_of, log):
    """White paint on the road, as quads (n, 4, 2): stripes to cross on, dashes between lanes."""
    out = []

    def bar(p, q, wide):
        d = (q - p) / max(math.dist(p, q), 1e-6)
        side = np.array([-d[1], d[0]]) * wide / 2
        out.append([p - side, q - side, q + side, p + side])
    zebras = []
    for a in sorted(arms, key=lambda a: -math.dist(a["a"], a["b"])):
        if not a["painted"]:
            continue
        across = a["b"] - a["a"]
        w = np.hypot(*across)
        across /= max(w, 0.1)
        # Where two of them meet on a square, only the longer one is painted.
        whole = shapely.Polygon([a["a"] - a["away"] * WALK / 2, a["b"] - a["away"] * WALK / 2, a["b"] + a["away"] * WALK / 2, a["a"] + a["away"] * WALK / 2]).buffer(-0.05)
        if zebras and shapely.area(shapely.intersection(whole, np.array(zebras, dtype=object))).max() > 1.0:
            continue
        zebras.append(whole)
        for k in range(max(int((w - 0.5) / 1.0), 1)):
            m = a["a"] + across * (0.6 + k * 1.0)
            if w - (0.6 + k) > 0.3:
                bar(m - a["away"] * WALK / 2, m + a["away"] * WALK / 2, 0.5)
    stripes = len(out)
    for i, s in enumerate(streets):
        n0, n1 = s.lanes
        if n0 + n1 < 2:
            continue
        a, b = s.cut[0], s.line.length - s.cut[1]
        rows = [(lane_line(s, 0, k) + lane_line(s, 0, k + 1)) / 2 for k in range(n0 - 1)] + [(lane_line(s, 1, k) + lane_line(s, 1, k + 1)) / 2 for k in range(n1 - 1)]
        middle = [(lane_line(s, 0, n0 - 1) + lane_line(s, 1, n1 - 1)) / 2] if n0 and n1 else []
        for off, dash, gap, wide in [(o, 3.0, 5.0, 0.12) for o in rows] + [(o, 3.0, 1.33, 0.14) for o in middle]:
            for u in np.arange(a + 1.0, b - dash, dash + gap):
                p, d = pieces_at(s.line, np.array([u, u + dash]))
                side = np.column_stack([-d[:, 1], d[:, 0]])
                q = p + side * np.interp([u, u + dash], s.at, off)[:, None]
                bar(q[0], q[1], wide)
        # Where to stop at the lights: short dashes across the lanes that arrive.
        for e in (0, 1):
            j = nodes[s.ends[e]]
            if j["lights"] and s.lanes[1 - e]:
                u = s.cut[e] - 0.4 if e == 0 else s.line.length - s.cut[e] + 0.4
                p, d = pieces_at(s.line, np.array([u]))
                side = np.array([-d[0, 1], d[0, 0]])
                c = [np.interp(u, s.at, lane_line(s, 1 - e, k)) for k in range(s.lanes[1 - e])]
                for v in np.arange(min(c) - 1.4, max(c) + 1.4, 0.8):
                    bar(p[0] + side * v, p[0] + side * (v + 0.45), 0.15)
    out = np.array(out)
    if zebras:
        at, _ = shapely.STRtree(zebras).query(shapely.polygons(out[stripes:]), predicate="intersects")
        out = np.delete(out, stripes + np.unique(at), axis=0)
    log("  %d white lines" % len(out))
    return out


def draw(n, r, where, scale, path):
    """A picture of the network over the ground."""
    from PIL import Image, ImageDraw
    G.draw(r, where, scale, path)
    im = Image.open(path).convert("RGB")
    d = ImageDraw.Draw(im)
    P = lambda q: [((x - where[0]) * scale, (where[3] - y) * scale) for x, y in np.asarray(q)[:, :2]]
    for q in n["lines"]:
        d.polygon(P(q), fill=(255, 255, 255))
    for a, b, k in n["links"]:
        d.line(P([n["paths"][a], n["paths"][b]]), fill=(0, 120, 60) if k < 0 else (255, 0, 160), width=2)
    for l in n["lanes"]:
        d.line(P(l["points"]), fill=(0, 200, 255), width=2)
        x, y = P(l["points"][-1:])[0]
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(0, 200, 255))
    for t in n["turns"]:
        d.line(P(t["points"]), fill=[(255, 255, 0), (255, 160, 0), (255, 80, 80), (200, 0, 255)][t["kind"]], width=1)
    for x, y, u, v in n["spaces"]:
        c, s = np.array([u, v]) * 2.3, np.array([-v, u]) * 0.9
        q = np.array([x, y])
        d.polygon(P([q + c + s, q + c - s, q - c - s, q - c + s]), outline=(120, 220, 255))
    im.save(path)
