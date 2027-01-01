"""Fourth step of bake.py: who goes where. Lanes, junctions and the turns through them, crosswalks, footpaths
and parking spaces, from the center lines of the streets and the ground of ground.py.

An "arm" is a street where it meets a junction. A "turn" is a way through a junction, from one lane to another.
Everything is in Lambert 93 here; bake.py moves it to the game's coordinates.
"""
import collections
import itertools
import math

import numpy as np
import shapely
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely import STRtree
from shapely.geometry import LineString, Point
from shapely.ops import substring

import fire_stations
import stations_brick                    # noqa: these add their stations to fire_stations.fences()
import stations_brigade
import stations_court
import stations_modern
import stations_royal
import stations_south
import stations_stone
import stations_yard
import ground as G
import passages
import ring

LANE_WIDTH = 3.0
PARKED = 2.05                   # Width of a row of parked cars.
SPACE = 5.9                     # Length of a parking space.
NEAR = 16.0                     # Junctions closer than this are one.
# Longer pieces that lie inside a junction as well: with 2 m of lane between two junctions, one car waiting at the lights blocks the first one.
ONE = ("TRONROUT0000000002764354", "TRONROUT0000000000198360",       # Rue Charles Schmidt at the Porte de Montmartre, Avenue Courteline at the Porte de Saint-Mandé
    "TRONROUT0000000000183533",                                       # the way from the Bois de Boulogne into the Porte Maillot, with a refuge in the middle
    "TRONROUT0000000000189935", "TRONROUT0000000000192552")           # Route des Moulins at the Route de Suresnes, Avenue de l'Hippodrome at the Avenue de Saint-Cloud
ONE += G.south.ONE + G.outer_towns.ONE
WALK = 3.6                      # Width of a crosswalk.
CLEAR = 2.35                    # Turns that come closer than this get in each other's way.
STUB = 25.0                     # A street that ends sooner behind a junction at the edge of the map is left out: cars would turn round in the junction.
CIRCLE = 10000.0                # Lanes of the ring road that together make a circle at least this long lead on, though to no exit (m).
ISLAND = 3000.0                 # Streets that hang together with no others and have fewer metres of lanes than this are left out, too.
ROOM = 1.3                      # From the middle of a lane to the nearest tree,
ASIDE = 1.05                    # and to the nearest wall or house.
AHEAD, NAMED = 38.0, 25.0       # A way that bends by less leads straight on (degrees), or by so much more if it keeps its name.
TIGHT = math.radians(110)       # No car turns by more than this within 6 m.
# For people on foot since the 1970s, or not a street at all.
NO_CARS = ("Rue de la Huchette", "Rue de la Harpe", "Rue Saint-Séverin", "Rue Xavier Privas", "Parvis Notre-Dame", "Port ", "PORT SAINT-BERNARD", "Square Alban Satragne", "Voie Georges",
    "quai Madeleine", "Rue du Chat qui Pêche", "Rue de la Parcheminerie", "Rue Saint-Julien", "Rue Galande", "Cour ", "Passage", "Impasse", "Allée", "Galerie", "Péristyle",
    "Rue Pierre Lescot", "Rue de la Ferronnerie", "Rue des Innocents", "Rue de la Cossonnerie", "Rue des Prêcheurs", "Rue Quincampoix", "Rue de Venise", "Rue Brisemiche", "Rue Brantôme",
    "Rue Bernard de Clairvaux", "Rue Nicolas Flamel", "Rue de la Reynie", "Rue Aubry", "Rue des Lombards", "Rue Courtalon", "Rue Sainte-Opportune", "Place Sainte-Opportune", "Rue de la Lingerie",
    "Rue de Viarmes", "Rue Baltard", "Place René Cassin", "Rue Adolphe Jullien", "Rue Clémence Royer", "Place Joachim",
    # Restricted drives through gated courtyards and the promenade in the 17th.
    "Cité des Trois Bornes", "Square du Graisivaudan", "Square de Vivarais", "Rue de la Crèche", "PROM BERNARD LAFAY")
AVENUES = ("Allée de Longchamp", "Allée du Bord de l'Eau", "Allée des Fortifications")            # main roads of the Bois de Boulogne, whatever their name says
# Ramps to the low quays and tunnels don't share the surface road's height. Drives inside the Gare de Lyon and on a quay. A way under a house for people on foot.
NOT_FOR_CARS = (*("TRONROUT%016d" % k for k in (190557, 190559, 2006821242, 196440, 196443, 230101696,         # the low quays at the Pont de Bir-Hakeim and at Javel
    258236869, 2101004739, 338525021, 179928, 204950,                      # Quai de la Charente, the cemetery below Rue Caulaincourt, a second lane on Place Jeanne d'Arc
    204127, 204138, 204849, 2011655233, 176979, 2341410478, 2341968729)),  # the cemetery of Valmy, today's bus station at the Porte de la Villette, a yard on Rue Charles Schmidt
    "TRONROUT0000000000195207", "TRONROUT0000000230033214", "TRONROUT0000000338524318", "TRONROUT0000000000198508", "TRONROUT0000000000199337", "TRONROUT0000000000185344",
    "TRONROUT0000000256812297", "TRONROUT0000000000179873",          # yards for residents on Place Maurice Chevalier and Place Jean-Baptiste Clément, with a hairpin
    # Place André Masson, Rue des Deux Avenues where it leads under a house, and the port of Bercy.
    "TRONROUT0000000289566165", "TRONROUT0000000000205760", "TRONROUT0000000230033208", "TRONROUT0000000000201024",
    # The port of Bercy where it passes under the Pont de Tolbiac, and the way beside the tracks over Boulevard Brune.
    "TRONROUT0000000000203521", "TRONROUT0000000000206009", "TRONROUT0000000000206556", "TRONROUT0000000000205995",
    # Ways that end in a garden or before a wall: at the Parc Georges-Brassens, on Square Adanson, Place du Louvre, beside the Petit Palais, off Avenue de Marigny;
    # to an underground garage on Rue du Bouloi; between the planters of Rue Paul Cézanne and the air shafts of Rue du Général Renault; to the motorway from
    # Rue Escoffier; into the hospital on Boulevard de Port-Royal.
    "TRONROUT0000000357502610", "TRONROUT0000000000201112", "TRONROUT0000002008148476", "TRONROUT0000000000188414", "TRONROUT0000000000187418",
    "TRONROUT0000002206766360", "TRONROUT0000000000184892", "TRONROUT0000000000191067", "TRONROUT0000002292240955", "TRONROUT0000000290538187",
    # The Quai de Bercy under the Pont National, and the roadways that end at arches on both sides of the Pont du Garigliano.
    "TRONROUT0000000000205656", "TRONROUT0000000000202227", "TRONROUT0000002276050880",
    # The outer lane of the Avenue de Neuilly toward the Porte Maillot: it only turned round into the one beside it.
    "TRONROUT0000002333972370", "TRONROUT0000002218421751",
    # Bus lanes of today on the roadway of a wider street: Boulevard Saint-Marcel, Avenue George V, Rue Bignon, Boulevard des Invalides.
    "TRONROUT0000000247512751", "TRONROUT0000000000188474", "TRONROUT0000000351733157", "TRONROUT0000000229891302")
NOT_FOR_CARS += G.south.NOT_FOR_CARS + G.outer_towns.NOT_FOR_CARS
NOT_FOR_CARS += tuple("TRONROUT%016d" % k for k in (2775372, 2775373, 2775402, 2775417, 2775424, 2775431,    # service roads inside the interchange of Bagnolet
    240162266, 199865, 2206029353, 4406144,                               # through the gates and the courts of the Château de Vincennes
    176850, 176871,                                                       # beside a slip road at the Porte de la Chapelle, on a deck over the Avenue de la Porte de la Chapelle
    245917359, 245917360, 245917361, 245917362, 245917363, 245917364, 208154,                  # two lanes on a bridge over Rue du Maréchal Leclerc, below the motorway at Charenton
    191729, 356836709,                                                    # the ramp to the garage of Square Vitruve
    176869, 177070, 203152,                                               # today's bus lanes below the junction at the Porte de la Chapelle, a drive in Boulogne that starts at a wall
    339136395, 230138261, 187806, 230138265, 187799))                     # short drives beside the Allée du Bord de l'Eau: they made four junctions within 60 m of it, and cars turned round there
NO_CROSSWALKS = ("Place Charles de Gaulle", "PL CHARLES DE GAULLE")          # people get to the Arc de Triomphe through a tunnel
# The survey loses the curbs in a square or yard. Keep to the width in the register there.
KNOWN_WIDTH = ("Rue des Fossés Saint-Bernard", "Rue du Plâtre", "Cité Riverin", "Rue Charles V", "Rue du Petit Musc", "Rue Albert Thomas",
    "PONT D'AUSTERLITZ", "R JEAN FOURASTIE", "Rue de la Rosière", "Rue de Lourmel", "Rue Auguste Comte", "Rue Berthollet",
    "Quai Saint-Bernard", "Rue Soufflot", "Boulevard de Courcelles", "Avenue de Villiers", "Rue Léon Droux",
    "Rue Bossuet", "Avenue Trudaine", "Avenue d'Eylau", "Rue de Chéroy", "PONT MARIA CASARES",
    "Rue du Mont Cenis", "Rue de Saussure", "Rue Jean Oestreicher")
# Lanes of 1984, one way: cycle tracks and bus lanes have most of these streets today, and the register counts what they left to the cars. As many as fit are laid out.
LANES_THEN = {"Rue de Rivoli": 4, "Rue de Constantine": 2}
# On these tight turns keep going into the junction a little longer to clear the corner house.
WIDE_TURNS = {("Rue Aubriot", "Rue Sainte-Croix de la Bretonnerie"), ("Rue de Beauce", "Rue Pastourelle"),
    ("Rue du Pas de la Mule", "Rue des Tournelles"), ("Boulevard Saint-Germain", "Quai Saint-Bernard"),
    ("Avenue du Président Kennedy", "PONT DE BIR-HAKEIM")}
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
        self.short = [0.0, 0.0]                 # by how much the lanes stop sooner (apart_at_ends)
        self.partner = [None, None]             # the street that shares the roadway, on the left and on the right


def on_foot(name):
    """No cars in a street of this name?"""
    return name.startswith(NO_CARS) and name not in AVENUES


def drives(line, p, curbs, squares):
    """Do cars drive along this line of the register? curbs: whether the survey has curbs beside it. squares: Tarmac. Streets that are for buses only today are ours, too: nobody had those in 1984."""
    name = p["nom_voie_ban_gauche"] or p["nom_collaboratif_gauche"] or ""
    if name == "TUNNEL HENRI IV" or on_foot(name) or p["cleabs"] in ring.MORE or p["cleabs"] in NOT_FOR_CARS or p["cleabs"] == "TRONROUT0000000295218961":          # the last one: a private drive through a carriage entrance on Rue de Courcelles
        return False
    if p["acces_vehicule_leger"] == "Physiquement impossible" or (p["largeur_de_chaussee"] or 0) < 3:
        return False
    return bool(curbs) or line.intersection(passages.tarmac(squares.near(line.buffer(1).bounds), p)).length > 0.8 * line.length


def pieces_at(line, at):
    """Points and directions along a line."""
    p = shapely.get_coordinates(shapely.line_interpolate_point(line, at))
    d = shapely.get_coordinates(shapely.line_interpolate_point(line, np.minimum(at + 0.5, line.length))) \
        - shapely.get_coordinates(shapely.line_interpolate_point(line, np.maximum(at - 0.5, 0)))
    return p, d / np.maximum(np.hypot(*d.T), 1e-6)[:, None]


def widths(street, tarmac, lines, streets):
    """Distance from the center line to the curbs on its left and right, every 2 m. tarmac: Tarmac; lines: STRtree of all streets.

    The register draws many a boulevard as two streets on one roadway. Then each has the part on its side of a border between them (`border`), or their lanes lie inside each other."""
    n = max(int(street.line.length / 2), 2)
    at = np.linspace(0.0, street.line.length, n + 1)
    p, d = pieces_at(street.line, at)
    side = np.column_stack([-d[:, 1], d[:, 0]])
    out = []
    tarmac = passages.tarmac(tarmac.near(shapely.bounds(street.line.buffer(16))), street.p)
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
    street.border = [None, None] if known else [shared(street, p, d, side * s, reach, lines, streets) for s, reach in ((1, out[0]), (-1, out[1]))]


def shared(street, p, d, side, reach, lines, streets):
    """How far a street reaches to one side where another one runs beside it on the same roadway: (that street, distances) or None. Without another street, the curb."""
    rays = shapely.linestrings(np.stack([p, p + side * reach[:, None]], axis=1))
    i, j = lines.query(rays, predicate="intersects")
    border, most, partner = np.full(len(p), np.inf), 0, None
    for k in np.unique(j):
        o = streets[k]
        if o is street or o.p["position_par_rapport_au_sol"] != street.p["position_par_rapport_au_sol"] or G.west.under(o.p) != G.west.under(street.p):
            continue
        mine = i[j == k]
        meet = shapely.centroid(shapely.intersection(rays[mine], o.line))
        mine, meet = mine[~shapely.is_empty(meet)], meet[~shapely.is_empty(meet)]
        at = shapely.line_locate_point(o.line, meet)
        q, e = pieces_at(o.line, at)
        away, along = ((q - p[mine]) * side[mine]).sum(1), (e * d[mine]).sum(1)
        ok = (away > 1.8) & (np.abs(along) > 0.94)
        if ok.sum() < 3:
            continue
        a, b = (max(float(s.p["largeur_de_chaussee"]), 3.0) for s in (street, o))
        np.minimum.at(border, mine[ok], away[ok] * np.clip(a / (a + b), 0.35, 0.65))
        if ok.sum() > most:
            most, partner = ok.sum(), o
    return partner and (partner, np.minimum(border, reach))


def settle(street):
    """Smooth curbs along the street, and how its width is shared out. An island or a bay still pushes all lanes aside: straight.py takes that out on the finished map."""
    l, r = street.left, street.right
    w = l + r
    inner = slice(len(w) // 5, len(w) - len(w) // 5) if len(w) > 6 else slice(None)
    usual = float(np.median(w[inner]))
    street.width = usual
    if usual < 2.6:
        return False
    ml, mr = np.median(l[inner]), np.median(r[inner])
    street.wide = w > usual * 1.3 + 0.8                      # here a junction opens up
    # Two streets on one roadway, for most of the way: each keeps to its part.
    parts = [l, r]
    for k, b in enumerate(street.border):
        if b and (b[1] < parts[k] - 0.3)[inner].mean() > 0.4:
            parts[k], street.partner[k] = b[1], b[0]
        elif b:
            street.wide |= b[1] < parts[k] - 0.3             # for a part of the way only: there the far curb is not its own
    if any(street.partner):
        whole, enough = usual, 5.4 if street.p["sens_de_circulation"] == "Double sens" and usual >= 5.4 else 2.7
        w = parts[0] + parts[1]
        usual = float(np.median(w[inner]))
        if usual >= enough:
            (l, r), street.width = parts, usual
            street.wide |= w < 0.6 * usual                   # they part, or come together
            ml, mr = np.median(l[inner]), np.median(r[inner])
        else:
            w, usual, street.partner = l + r, whole, [None, None]
    # One bay or refuge does not move the curb, but where the street stays narrow for more than 10 m the lanes and the parked cars have to fit.
    steady = lambda v: ndimage.median_filter(v, 9, mode="nearest")
    good = ~street.wide & ((w > 0.6 * usual) | (steady(w) > 2.6) & (np.abs(w - steady(w)) < 0.6))
    if good.sum() < 2:
        good = np.ones(len(w), bool)
    smooth = lambda v, m: ndimage.gaussian_filter1d(np.interp(street.at, street.at[good], np.clip(v[good], np.minimum(m - 1.2, steady(v)[good]), m + 1.2)), 3, mode="nearest")
    street.l, street.r = smooth(l, ml), smooth(r, mr)
    usual = float(np.median(street.l + street.r))
    tightest = float((street.l + street.r)[inner].min())
    way, count = street.p["sens_de_circulation"], max(street.p["nombre_de_voies"] or 1, LANES_THEN.get(street.name, 0))
    # In the woods most roads are 5 m wide and nobody parks. One way each, piece by piece as the register happens to draw them, they led nowhere: the roads around both lakes had no cars at all.
    both = way == "Double sens" and usual >= (4.7 if G.woods.BOTH.contains(shapely.Point(street.line.centroid)) else 5.4)
    if both:
        n = int(np.clip(min(round(count / 2), (usual / 2) // 2.8, tightest / 2 // 2.5), 1, 2))
        street.lanes = [n, n]
    else:
        n = int(np.clip(min(count, (usual - 0.2) // 2.8, tightest // 2.5), 1, 4))
        street.lanes = [0, n] if way == "Sens inverse" else [n, 0]
    spare = usual - sum(street.lanes) * LANE_WIDTH
    bridge = street.p["position_par_rapport_au_sol"] != "0"
    # Rows of parked cars: right of the first direction, left of it. None in the middle of a roadway.
    curb = [k for k in ((1, 0) if way == "Sens inverse" else (0, 1)) if not street.partner[1 - k]]
    street.parking = [0, 0]
    for k, needs in zip(curb, (PARKED, 2 * PARKED)):
        street.parking[k] = int(not bridge and spare > needs - 0.35)
    # The share of their width that the parked cars keep: none where the street is too narrow for them.
    del street.border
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


def build(r, planted, cafes, log=print, closed=shapely.Polygon(), standing=shapely.Polygon()):
    """planted: the trees of parks.py; cafes: the terraces of cafes.py. Footpaths go around both. closed: where nobody walks (ring_edges.py). standing: the ground plans
    of the landmarks: cars keep clear of a monument as they do of a wall."""
    F, kinds = np.array(r["faces"], dtype=object), np.asarray(r["kinds"])
    # Without the ring road: it lies in its cutting beside the ends of the bridges over it.
    squares = Tarmac(shapely.difference(F[np.isin(kinds, (G.STREET, G.BRIDGE))], shapely.union_all(r["dug"]).buffer(.6)) if len(r["dug"]) else F[np.isin(kinds, (G.STREET, G.BRIDGE))], r["area"])
    tarmac = shapely.union_all(squares.tree.geometries, grid_size=0.01)
    shapely.prepare(tarmac)
    streets = []
    frame = r["outline"].buffer(-6, join_style="mitre")              # room to turn round before the edge
    hills = shapely.Polygon(r.get("hills"))
    for line, p, curbs in r["lanes"]:
        name = p["nom_voie_ban_gauche"] or p["nom_collaboratif_gauche"] or ""
        if p["acces_vehicule_leger"] != "Libre" and line.within(hills):                     # avenues for walks and carriages
            continue
        if p["cleabs"] in G.south.BOTH_WAYS + G.outer_towns.BOTH_WAYS:
            p = {**p, "sens_de_circulation": "Double sens"}
        if name == "Rue Roger Verlomme":
            # The register cuts across the sidewalk. Follow the bend between the surveyed curbs.
            line = LineString([line.coords[0], (653568, 6862028.64), line.coords[-1]])
        if p["cleabs"] == "TRONROUT0000000000198764":
            # Rue Auguste Comte bends around the wall at the southern gate of the Luxembourg.
            line = LineString([*line.coords[:-1], (651277, 6860677.2), (651292, 6860676.5), line.coords[-1]])
        if p["cleabs"] == "TRONROUT0000000000182760":
            # Porte Maillot: the register has the turn to the north right on the edge of the bridge over the ring road.
            line = LineString([line.coords[0], (647302.5, 6864656.0), (647313.5, 6864652.8), line.coords[-1]])
        if not drives(line, p, curbs, squares):
            continue
        for part in shapely.get_parts(line.intersection(frame)):
            if part.length > (1.0 if line.within(frame) else STUB) and not ring.on_it(part):
                streets.append(Street(part, p))
    lines_ = STRtree([s.line for s in streets])
    G.on_cores(lambda s: widths(s, squares, lines_, streets), streets)
    streets = [s for s in streets if s.line.length < 14 or settle(s)]
    log("  %d streets, %d of them beside another one on the same roadway" % (len(streets), sum(any(s.partner) for s in streets)))
    key = lambda q: (round(q[0], 1), round(q[1], 1))
    fast = ring.network(frame, {key(s.line.coords[e]) for s in streets for e in (0, -1)})
    streets += fast
    log("  %d roads of the ring road and its slip roads, %.1f km" % (len(fast), sum(s.line.length for s in fast) / 1000))

    # Junctions: ends that meet, joined when a short piece of street is all there is between them.
    knots = lambda s: getattr(s, "knots", None) or (key(s.line.coords[0]), key(s.line.coords[-1]))
    parent = {}

    def find(k):
        parent.setdefault(k, k)
        while parent[k] != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k
    count = collections.Counter(q for s in streets for q in knots(s))
    long_ = []
    for s in streets:
        a, b = knots(s)
        find(a), find(b)
        if not hasattr(s, "fast") and (s.line.length < NEAR or s.p["cleabs"] in ONE) and (count[a] > 1 and count[b] > 1 or not hasattr(s, "lanes")):
            parent[find(a)] = find(b)
        else:
            long_.append(s)
    streets = [s for s in long_ if hasattr(s, "lanes") and find(knots(s)[0]) != find(knots(s)[1])]
    junctions = {}
    for i, s in enumerate(streets):
        for e, q in enumerate(knots(s)):
            junctions.setdefault(find(q), []).append((i, e))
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
            dead_end = len(ends) == 1 and not shapely.dwithin(r["outline"].boundary, shapely.Point(x, y), 25)          # cars turn before the wall
            s.cut[e] = min(s.mouth[e] + (6.0 if dead_end else 0.5 if alone else WALK + 1.6), s.line.length * 0.45)
        majors = sum(streets[i].major for i, _ in ends)
        free = all(hasattr(streets[i], "fast") for i, _ in ends)
        nodes.append(dict(center=pts.mean(axis=0), ends=ends, lights=2 if free else int(len(ends) >= 3 and majors >= 2)))            # 2: nobody stops there, slip roads give way
        if free:
            for (i, e), far in zip(ends, ring.cuts([(streets[i], e) for i, e in ends])):
                streets[i].cut[e] = streets[i].mouth[e] = far
        else:
            for i, e in ends:
                if hasattr(streets[i], "fast"):               # as wide as the street it meets
                    s = streets[i]
                    across = max((t.width if hasattr(t, "fast") else float(t.l[-f] + t.r[-f]) for t, f in ((streets[k], f) for k, f in ends) if t is not s), default=6.0)
                    s.mouth[e] = min(max(across / 2, 3.0), 12.0, s.line.length * .4)
                    s.cut[e] = min(s.mouth[e] + (.5 if len(ends) < 3 else WALK + 1.6), s.line.length * .45)
    for s in fast:                                       # short pieces between two junctions
        if sum(s.cut) > s.line.length - 3:
            s.cut = [c * max(s.line.length - 3, .4 * s.line.length) / sum(s.cut) for c in s.cut]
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
                closed=s.name in NO_CROSSWALKS or node["lights"] == 2, painted=s.name not in NO_CROSSWALKS and node["lights"] != 2 and len(node["ends"]) >= 3 and (node["lights"] or s.width > 6.5)))
        # Where a single street joins a slip road or leaves it, nobody crosses the slip road: it leads straight on to the ring road.
        ramps = [arm_of[i, e] for i, e in node["ends"] if hasattr(streets[i], "fast")]
        if len(ramps) > 1 and len(node["ends"]) - len(ramps) == 1:
            for a in ramps:
                arms[a].update(closed=True, painted=False)
        if turn:
            main = max(turn, key=lambda t: t[1])[0]
            for angle, _, a in turn:
                off = abs((angle - main + math.pi / 2) % math.pi - math.pi / 2)
                arms[a]["phase"] = int(off > math.radians(42))

    # Lanes.
    apart_at_ends(streets, nodes, log)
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
                lanes.append(dict(points=q, street=i, way=way, k=k, n=s.lanes[way], start=arm_of[i, way], end=arm_of[i, 1 - way], under=G.under(s.p),
                    speed=s.speed if hasattr(s, "fast") else 13.5 if s.major and s.width > 7 else 10.5 if s.width > 5 else 8.0,
                    **({"pieces": s.pieces} if hasattr(s, "fast") else {})))
    walls, gates = np.isin(kinds, (G.WALL, G.HOUSE)), passages.over_openings()
    open_f = F.copy()                                                                    # without the walls that a street passes under
    over = walls & shapely.intersects(F, gates)
    open_f[over] = shapely.difference(F[over], gates)
    solid = np.concatenate([shapely.get_parts(open_f[walls]), *(shapely.get_parts(v["fence"]) for v in r["parks"].values()), shapely.get_parts(standing)])
    whole = shapely.get_type_id(solid) == 3
    whole[whole] = shapely.area(shapely.polygons(shapely.get_exterior_ring(solid[whole]))) < 900
    solid[whole] = shapely.polygons(shapely.get_exterior_ring(solid[whole]))            # nobody drives through what a wall surrounds
    solid = STRtree(solid)
    aside([l for l in lanes if "pieces" not in l], solid)
    # Their ends may belong to the junction: (all of the lane, but what the turns take at its start and at its end).
    given = {}
    for n, lane in enumerate(lanes):
        s = streets[lane["street"]]
        if not hasattr(s, "fast") and any(s.short):
            line, a, b = LineString(lane["points"]), s.short[lane["way"]], s.short[1 - lane["way"]]
            part = min(1.0, max(line.length - 2.0, 0) / (a + b))
            given[n] = [shapely.get_coordinates(shapely.segmentize(substring(line, *w), 1.0)) for w in ((0, a * part), (a * part, line.length - b * part), (line.length - b * part, line.length))]
    turns = []
    out_of, into = collections.defaultdict(list), collections.defaultdict(list)
    for n, lane in enumerate(lanes):
        out_of[lane["start"]].append(n)
        into[lane["end"]].append(n)
    road = shapely.union_all([tarmac, ring.tarmac(r["area"]), passages.roadways()]).buffer(-0.5)
    shapely.prepare(road)
    along = set()
    for j, node in enumerate(nodes):
        here = [arm_of[e] for e in node["ends"]]
        first, spares = len(turns), []
        if node["lights"] == 2:
            coming = [([*sorted(into[a], key=lambda n: lanes[n]["k"])], streets[arms[a]["street"]]) for a in here if into[a]]
            going = [([*sorted(out_of[a], key=lambda n: lanes[n]["k"])], streets[arms[a]["street"]]) for a in here if out_of[a]]
            way = lambda n, k: (q := lanes[n]["points"], (q[k + 1] - q[k] if k == 0 else q[-1] - q[-2]))[1]
            end = lambda n, k: (lambda q, d: (q[k], d / max(np.hypot(*d), 1e-6)))(lanes[n]["points"], way(n, k))
            pick = lambda some, k: [(ns, s, np.mean([end(n, k)[0] for n in ns], axis=0), end(ns[0], k)[1]) for ns, s in some]
            for n, m, yields in ring.turns(pick(coming, -1), pick(going, 0)):
                (p0, d0), (p1, d1), on = end(n, -1), end(m, 0), [*lanes[n]["pieces"], *lanes[m]["pieces"]]
                turns.append(dict(node=j, start=n, end=m, kind=RIGHT if yields else STRAIGHT, points=curve(p0, d0, p1, d1), pieces=on))
            node["turns"] = range(first, len(turns))
            for a in node["turns"]:
                turns[a]["against"] = [b for b in node["turns"] if b != a and turns[b]["end"] == turns[a]["end"] and turns[b]["start"] != turns[a]["start"]]
            continue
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
                    ahead = AHEAD + (NAMED if goes_on(streets[arms[a]["street"]], streets[arms[b]["street"]]) else 0)
                    ways.append((BACK if b == a or abs(angle) > 155 else STRAIGHT if abs(angle) < ahead else LEFT if angle > 0 else RIGHT, angle, b))
                # One of several ways ahead belongs to all lanes. The others are for the leftmost or the rightmost one only: cars side by side crossed each other's way once.
                main = min((w for w in ways if w[0] == STRAIGHT), key=lambda w: abs(w[1]) - NAMED * goes_on(streets[arms[a]["street"]], streets[arms[w[2]]["street"]]), default=None)
                me, count_ = lanes[n]["k"], lanes[n]["n"]
                for way in ways:
                    kind, angle, b = way
                    if kind == BACK and len(ways) > 1:
                        continue
                    hand = way is not main and (kind if main is None or kind == BACK else LEFT if angle > main[1] else RIGHT)
                    spare = hand == LEFT and me != count_ - 1 and len(ways) > 1 or hand == RIGHT and me != 0 and len(ways) > 1
                    if spare and kind != STRAIGHT:
                        continue
                    to = sorted(out_of[b], key=lambda m: lanes[m]["k"])
                    facing = [to[min(me, len(to) - 1)]] if me < count_ - 1 or len(to) <= count_ else to[me:]
                    chosen = facing if way is main or spare else [to[-1] if hand == LEFT else to[0]]
                    for m in sorted({*chosen, *facing}) if kind == STRAIGHT else chosen:
                        pair = streets[arms[a]["street"]].name, streets[arms[b]["street"]].name
                        points = around(solid, road, [curve(p0, d0, lanes[m]["points"][0], arms[b]["away"], reach) for reach in ((1.65,) if pair in WIDE_TURNS else (1.0, 1.3, 0.75, 1.65, 0.5))])
                        (spares if spare or m not in chosen else turns).append(dict(node=j, start=n, end=m, kind=kind, points=points))
        # Leave out the ways over a sidewalk, if there is another.
        mine = turns[first:]
        del turns[first:]
        for t in mine:
            t["off"] = 1 - shapely.contains_xy(road, t["points"]).mean()
        for n in {t["start"] for t in mine}:
            these = sorted((t for t in mine if t["start"] == n), key=lambda t: t["off"])
            turns += [t for i, t in enumerate(these) if i == 0 or t["off"] < 0.25]
        # But every slip road of the ring road keeps a way in: the survey draws the curbs of today there.
        fed = {lanes[t["end"]]["street"] for t in turns[first:]}
        for i in {lanes[t["end"]]["street"] for t in mine} - fed:
            if hasattr(streets[i], "fast"):
                turns.append(min((t for t in mine if lanes[t["end"]]["street"] == i), key=lambda t: t["off"]))
        # A lane that leads around a hairpin only goes where the lane beside it goes: a car stuck there holds up the whole street.
        bends = lambda t: sharpest(np.concatenate([lanes[t["start"]]["points"][-12:, :2], t["points"], lanes[t["end"]]["points"][:12, :2]]))
        mine = turns[first:]
        bend = {id(t): bends(t) for t in mine}
        for n in sorted({t["start"] for t in mine}):
            me, a = lanes[n]["k"], lanes[n]["end"]
            easy = [t for t in mine if lanes[t["start"]]["end"] == a and t["kind"] != BACK and bend[id(t)] < TIGHT]
            if not easy or any(t["start"] == n for t in easy):
                continue
            mate = min((lanes[t["start"]]["k"] for t in easy), key=lambda k: abs(k - me))
            for t in easy:
                if lanes[t["start"]]["k"] == mate:
                    b = lanes[t["end"]]["start"]
                    to = sorted(out_of[b], key=lambda m: lanes[m]["k"])
                    m = to[int(np.clip(to.index(t["end"]) + me - mate, 0, len(to) - 1))]
                    points = around(solid, road, [curve(lanes[n]["points"][-1], -arms[a]["away"], lanes[m]["points"][0], arms[b]["away"], reach) for reach in (1.0, 1.3, 0.75)])
                    more = dict(node=j, start=n, end=m, kind=t["kind"], points=points, off=1 - shapely.contains_xy(road, points).mean())
                    if bends(more) < TIGHT and more["off"] < t["off"] + 0.25:
                        turns.append(more)
                        along.add(n)
        # And those too tight for a car, if its lane has another way on and the street another way in.
        mine = turns[first:]
        left = list(mine)
        bend = [bends(t) for t in mine]
        for i in np.argsort(bend)[::-1]:
            if bend[i] < TIGHT:
                break
            t, others = mine[i], [u for u in left if u is not mine[i]]
            if any(u["start"] == t["start"] for u in others) and any(lanes[u["end"]]["start"] == lanes[t["end"]]["start"] for u in others):
                t["tight"], left = True, others              # goes in without_dead_ends
                if t["start"] in along:
                    t["spare"] = True
        # What the rule for the lanes leaves out may be the only way into a quarter: without_dead_ends decides.
        turns += [t for t in spares if 1 - shapely.contains_xy(road, t["points"]).mean() < 0.25 and bends(t) < TIGHT and t.setdefault("spare", True)]
        aside(turns[first:], solid, ends=False)
        node["turns"] = range(first, len(turns))
        for a in node["turns"]:
            t = turns[a]
            t["against"] = []
            if t["start"] in given and len(given[t["start"]][2]) > 1:
                t["points"] = np.concatenate([given[t["start"]][2][:-1], t["points"]])
            if t["end"] in given and len(given[t["end"]][0]) > 1:
                t["points"] = np.concatenate([t["points"], given[t["end"]][0][1:]])
        for a in node["turns"]:
            for b in range(a + 1, len(turns)):
                s, t = turns[a], turns[b]
                if s["start"] == t["start"]:
                    continue
                apart, clear = np.hypot(*(s["points"][:, None] - t["points"][None]).transpose(2, 0, 1)), CLEAR
                if lanes[s["start"]]["end"] == lanes[t["start"]]["end"]:                # the lanes of a narrow street lie closer together than that
                    clear = min(clear, apart[0, 0] - .15)
                if lanes[s["end"]]["start"] == lanes[t["end"]]["start"]:
                    clear = min(clear, apart[-1, -1] - .15)
                if s["end"] == t["end"] or apart.min() < clear:
                    s["against"].append(b)
                    t["against"].append(a)
    for n, parts in given.items():
        lanes[n]["points"] = parts[1]
    lanes, turns, lost = without_dead_ends(lanes, turns, nodes, r["outline"], log)
    log("  %d lanes, %d turns, %d junctions with lights" % (len(lanes), len(turns), sum(n["lights"] for n in nodes)))
    ring.ease(lanes, turns, log)
    ring.keep(lanes, turns)
    usual = [w for w in lanes + turns if "pieces" not in w]
    for x, y, k in in_the_way(open_f, kinds, usual):
        log("  WARNING: %s in a lane at game position %.0f, %.0f" % (k, x - 652000, 6861800 - y))
    open_ = ring.in_the_open([w for w in lanes + turns if "pieces" in w])
    walls = STRtree(F[(kinds == G.WALL) | (kinds == G.HOUSE)])
    i, j = walls.query(open_, predicate="dwithin", distance=1.0)
    spots = shapely.get_coordinates(shapely.shortest_line(np.array(open_, dtype=object)[i], walls.geometries[j])).reshape(-1, 2, 2)[:, 0]
    spots = spots[~shapely.contains_xy(ring.held().buffer(2.5), spots)] if len(spots) else spots
    log("  the ring road too close to a wall or a house: " + (", ".join(sorted({"%.0f %.0f" % (round((x - 652000) / 5) * 5, round((6861800 - y) / 5) * 5) for x, y in spots})) or "nowhere"))
    ways = np.array([LineString(w["points"]) for w in usual if len(w["points"]) > 1], dtype=object)
    i, j = solid.query(ways, predicate="dwithin", distance=0.75)
    tight = shapely.get_coordinates(shapely.shortest_line(ways[i], solid.geometries[j])).reshape(-1, 2, 2)[:, 0]
    log("  %d lanes led around a hairpin only and go with the lane beside now" % len(along))
    log("  too close to a wall or a house: " + (", ".join(sorted({"%.0f %.0f" % (round((x - 652000) / 3) * 3, round((6861800 - y) / 3) * 3) for x, y in tight})) or "nowhere"))
    planted = beside(planted, usual + [dict(points=shapely.get_coordinates(l)) for l in open_], log)
    paths, links = footpaths(r, F, kinds, arms, nodes, planted[:, :2], [c["area"] for c in cafes], log, closed.union(standing))
    level = [w["points"] for w in usual if "street" not in w or streets[w["street"]].p["position_par_rapport_au_sol"] == "0"] + [shapely.get_coordinates(l) for l in open_]       # not on bridges
    over = shapely.union_all([*(d[0] for d in r["decks"]), passages.decks()])
    spaces = parking(streets, arms, tarmac, over, level, standing, log)
    marks, low_marks = lines([s for s in streets if not hasattr(s, "fast")], arms, nodes, arm_of, over, log)
    for s in streets:
        s.partner = [bool(o) for o in s.partner]             # to save them
    return dict(streets=streets, nodes=nodes, arms=arms, lanes=lanes, turns=turns, lost=lost, paths=paths, links=links, spaces=spaces, planted=planted,
        lines=marks, low_lines=low_marks, ring_lines=ring.lines(streets, lanes, turns))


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
    """The first way that does not come too close to a wall or a house, or the one that stays furthest away. Not over more of a sidewalk than the usual one.
    If all of them hit something, it may be a fountain in the middle of a small square: some more lead around it, on its right first."""
    best, usual = None, shapely.contains_xy(road, ways[0]).mean() - 0.05

    def bowed():
        w = ways[0]
        d = np.gradient(w, axis=0)
        side = np.column_stack([d[:, 1], -d[:, 0]]) / np.maximum(np.hypot(*d.T), 1e-6)[:, None]
        t = shapely.line_locate_point(LineString(w), shapely.points(w), normalized=True)
        for far in (2.0, 3.5, 5.0, 7.0, 9.0):
            for s in (1, -1):
                yield w + side * (s * far * np.sin(math.pi * t) ** 2)[:, None]
    for k, w in enumerate(itertools.chain(ways, bowed())):
        if k == len(ways) and best[0] > .6:
            break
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


def apart_at_ends(streets, nodes, log):
    """The register draws both roadways of a divided street into a single point. The lanes that lead away passed less than 1 m from the ends of those that arrive, and whoever waited there held up
    all others. They end sooner now, where a car has room beside them (`short`), and what lies between belongs to the junction, where cars wait for each other. The painted lines stay."""
    near, step, moved, never = 2.1, .5, set(), 0
    for j, node in enumerate(nodes):
        ends = [(streets[i], e) for i, e in node["ends"] if not hasattr(streets[i], "fast")]
        if len(ends) < 2:
            continue
        ways, away = [], []
        for s, e in ends:
            u = s.cut[e] + np.arange(0, max(min(20.0, s.line.length - sum(s.cut)), step) + .01, step)
            u = u if e == 0 else s.line.length - u
            q, d = pieces_at(s.line, u)
            side = np.column_stack([-d[:, 1], d[:, 0]])
            away.append(d[0] if e == 0 else -d[0])
            ways.append([q + side * np.interp(u, s.at, lane_line(s, way, k))[:, None] for way in (0, 1) for k in range(s.lanes[way])])
        for a, b in itertools.combinations(range(len(ends)), 2):
            if away[a] @ away[b] < .5:
                continue                                       # not side by side
            for p, q in itertools.product(ways[a], ways[b]):
                if math.dist(p[0], q[0]) > 30:
                    continue
                for (s, e), here, there in ((ends[a], p, q), (ends[b], q, p)):
                    close = shapely.distance(shapely.points(here), LineString(there)) < near
                    if not close[:9].any():
                        continue
                    k = int(np.argmax(close))
                    while k < len(close) and close[k:k + 3].any():
                        k += 1
                    if k == 41:                                # side by side all along
                        never += 1
                        continue
                    s.short[e] = max(s.short[e], min(k * step, 12.0, max(s.line.length - sum(s.cut) - s.short[1 - e] - 2.5, 0)))
                    moved.add(j)
    log("  lanes end up to %.1f m sooner at %d junctions, where two streets run into each other; %d stay too close to one of the other street" % (max(max(s.short) for s in streets if not hasattr(s, "fast")), len(moved), never))


def goes_on(s, t):
    """Whether street s goes on as t under the same name. A roundabout has one name all around, too, but nobody goes straight on by circling there: its pieces are one-way."""
    return s.name == t.name != "" and (all(s.lanes) or all(t.lanes))


def reconnected(lanes, turns, log):
    """The turns that stay, with those of the spare ones that are the only way from the city into a street or back."""
    size, arm = len(lanes), np.unique([l["end"] for l in lanes], return_inverse=True)[1]
    pairs = lambda some: np.array([(t["start"], t["end"]) for t in some]).reshape(-1, 2)
    graph = lambda p: coo_matrix((np.ones(len(p)), p.T), (size, size)).tocsr()

    def spread(g, seeds):
        seen, new = np.zeros(size, bool), np.asarray(seeds)
        while len(new):
            seen[new] = True
            new = np.unique(g[new].indices)
            new = new[~seen[new]]
        return seen
    left = [t for t in turns if "tight" not in t and "spare" not in t]
    _, group = connected_components(graph(pairs(left)), True, "strong")
    home = np.flatnonzero(group == np.bincount(group).argmax())[:1]
    back = 0
    for way in (1, -1):                                              # there, and back again
        while True:
            left, spare = [t for t in turns if "tight" not in t and "spare" not in t], [t for t in turns if "spare" in t]
            some = pairs(left + spare)[:, ::way]
            now, could = spread(graph(some[:len(left)]), home), spread(graph(some), home)
            missing = np.flatnonzero(could & ~np.isin(arm, arm[now]))
            if not len(missing):
                break
            useful = spread(graph(some[:, ::-1]), missing)           # everything that leads there
            chosen = {}
            for t, (a, b) in zip(spare, some[len(left):]):
                if now[a] and not now[b] and useful[b]:
                    chosen.setdefault(b, t)
            for t in chosen.values():
                t.pop("tight", 0), t.pop("spare", 0)
            back += len(chosen)
    log("  %d turns from a lane that should not take them stay, as the only way" % back)
    return left


def without_dead_ends(lanes, turns, nodes, outline, log):
    """Leaves out the lanes that lead nowhere, unless they leave the map or go around in a circle on the ring road. (lanes, turns, the lanes left out: side_lanes.py finds a way on for some.)"""
    edge = shapely.dwithin(outline.boundary, shapely.points([l["points"][-1][:2] for l in lanes]), 25)
    long, fast = np.array([LineString(l["points"]).length for l in lanes]), np.array(["pieces" in l for l in lanes])
    on = np.array([(t["start"], t["end"]) for t in turns if fast[t["start"]] and fast[t["end"]]]).reshape(-1, 2)
    _, circle = connected_components(coo_matrix((np.ones(len(on)), on.T), (len(lanes), len(lanes))), True, "strong")
    round_ = np.bincount(circle, long)[circle] > CIRCLE                      # only its right lanes ever lead to an exit
    log("  %d lanes go all around on the ring road, in %d circles" % (round_.sum(), len(set(circle[round_]))))

    def leading_on(turns):
        good = edge | round_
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
        turns_left = [t for t in turns if "tight" not in t and "spare" not in t]
        good = leading_on(turns_left)
        back = [t for t in turns if ("tight" in t or "spare" in t) and not good[t["start"]] and good[t["end"]]]
        if not back:
            break
        for t in back:
            t.pop("tight", 0), t.pop("spare", 0)
    assert (good == every).all()
    turns_left = reconnected(lanes, turns, log)
    # Where one-way streets lead into a quarter that nobody gets out of, all cars collect.
    size, ends = len(lanes), np.array([(t["start"], t["end"]) for t in turns_left]).reshape(-1, 2)
    count, group = connected_components(coo_matrix((np.ones(len(ends)), ends.T), (size, size)), True, "strong")
    way_in, way_on = np.zeros(count, bool), np.bincount(ends[:, 0], minlength=size) == 0
    across = group[ends[:, 0]] != group[ends[:, 1]]
    way_out = np.zeros(count, bool)
    way_out[group[way_on]] = way_out[group[ends[across, 0]]] = way_in[group[ends[across, 1]]] = True
    for k in np.nonzero(way_in & ~way_out)[0]:
        x, y = lanes[np.nonzero(group == k)[0][0]]["points"][0][:2]
        if good[np.nonzero(group == k)[0][0]] and not round_[np.nonzero(group == k)[0][0]]:
            log("  WARNING: no way out for cars at game position %.0f, %.0f (%d lanes)" % (x - 652000, 6861800 - y, (group == k).sum()))
    log("  %d turns too tight for a car left out" % sum("tight" in t for t in turns))
    # What the edge of the map cuts off from all the rest: cars would drive up and down there, and no route leads to it. A motorway may cross a corner of the map.
    _, group = connected_components(coo_matrix((np.ones(len(ends)), ends.T), (size, size)), False)
    alone = good & (np.bincount(group, long)[group] < np.where(fast, STUB, ISLAND))
    good &= ~alone
    log("  %d lanes cut off from all the rest left out (%.1f km)" % (alone.sum(), sum(LineString(lanes[i]["points"]).length for i in np.nonzero(alone)[0]) / 1000))
    lane_rank, keep = np.cumsum(good) - 1, []
    for i, t in enumerate(turns):
        if good[t["start"]] and good[t["end"]] and "tight" not in t and "spare" not in t:
            keep.append(i)
    rank = {i: k for k, i in enumerate(keep)}
    out = []
    for i in keep:
        t = turns[i]
        out.append({**t, "start": int(lane_rank[t["start"]]), "end": int(lane_rank[t["end"]]), "against": [rank[a] for a in t["against"] if a in rank]})
    for n in nodes:
        n["turns"] = [rank[i] for i in n["turns"] if i in rank]
    return [l for l, ok in zip(lanes, good) if ok], out, [l for l, ok in zip(lanes, good) if not ok and "pieces" not in l]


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


def footpaths(r, F, kinds, arms, nodes, trees, terraces, log, closed):
    """Ways for people: along the walls and the water's edge, and over the crosswalks. Returns points, and links
    (from, to, arm of the crosswalk or -1)."""
    area = r["area"]
    walk = joined(F[np.isin(kinds, (G.SIDEWALK, G.LANE, G.BRIDGE_WALK, G.PATH))], area)
    open_ = shapely.union_all([walk, joined(F[np.isin(kinds, (G.STREET, G.BRIDGE))], area)])
    fences = shapely.union_all([*(v["fence"] for v in r["parks"].values()), G.FOUNTAIN, *fire_stations.fences()]).buffer(0.05).union(closed)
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
        if blocked(points[a], points[b]) or blocked(points[c], points[d]):          # `node` moves a place by up to 14 cm, and that led around the end of a railing right through it
            continue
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


def parking(streets, arms, tarmac, decks, ways, standing, log):
    """Places of parked cars: x, y, direction x, y. Rejects spots in the way of `ways`, overlapping another parked car, or in a monument (`standing`)."""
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
    hit[STRtree(cars).query(shapely.get_parts(standing), predicate="dwithin", distance=.2)[1]] = True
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


def lines(streets, arms, nodes, arm_of, decks, log):
    """White paint on the road, as quads (n, 4, 2): stripes to cross on, dashes between lanes. None under the bridges, but those in the passages through one apart."""
    out, low = [], []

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
    rank = {id(s): i for i, s in enumerate(streets)}
    for i, s in enumerate(streets):
        n0, n1 = s.lanes
        # Between two streets on one roadway, painted once.
        between = [(e, o) for e, o in ((s.l, s.partner[0]), (-s.r, s.partner[1])) if o and (rank.get(id(o), -1) > i or s not in o.partner)]
        if n0 + n1 < 2 and not between:
            continue
        a, b = s.cut[0], s.line.length - s.cut[1]
        first = len(out)
        rows = [(lane_line(s, 0, k) + lane_line(s, 0, k + 1)) / 2 for k in range(n0 - 1)] + [(lane_line(s, 1, k) + lane_line(s, 1, k + 1)) / 2 for k in range(n1 - 1)]
        middle = [(lane_line(s, 0, n0 - 1) + lane_line(s, 1, n1 - 1)) / 2] if n0 and n1 else []
        for off, dash, gap, wide in [(o, 3.0, 5.0, 0.12) for o in rows] + [(o, 3.0, 1.33, 0.14) for o in middle + [e for e, _ in between]]:
            for u in np.arange(a + 1.0, b - dash, dash + gap):
                p, d = pieces_at(s.line, np.array([u, u + dash]))
                side = np.column_stack([-d[:, 1], d[:, 0]])
                q = p + side * np.interp([u, u + dash], s.at, off)[:, None]
                bar(q[0], q[1], wide)
        if G.under(s.p):
            inside = shapely.union_all([v.road for v in passages.of(s.p)])
            low += [q for q in out[first:] if inside.contains(shapely.multipoints(q))]
            out[first:] = [q for q in out[first:] if not decks.intersects(shapely.multipoints(q))]
        # Where to stop at the lights: short dashes across the lanes that arrive.
        for e in (0, 1):
            j = nodes[s.ends[e]]
            if j["lights"] == 1 and s.lanes[1 - e]:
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
    log("  %d white lines" % (len(out) + len(low)))
    return out, np.array(low).reshape(-1, 4, 2)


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
