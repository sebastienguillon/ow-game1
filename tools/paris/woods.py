"""The Bois de Boulogne and the Bois de Vincennes as they were in 1984: tables for ground.py and parks.py.

Both end where the city ends: their edges are the border of the 16th and the 12th arrondissement in the register, and lines drawn by hand where the wood meets the town.
Places are written as in the game: x to the east, z to the south (m).
"""
import functools
import math

import shapely
from shapely.geometry import LineString, Polygon, box

import sources
import west

here = lambda *q: [(652000 + x, 6861800 - z) for x, z in q]


@functools.cache
def _district(number):
    for g, p in sources.layer("arrondissement_municipal"):
        if p["code_insee"] == "751%02d" % number:
            return shapely.force_2d(shapely.geometry.shape(g)).buffer(0).simplify(.5)


@functools.cache
def _places():
    """The register's places by name: [(outline, properties)]."""
    out = {}
    for g, p in sources.layer("zone_d_activite_ou_d_interet"):
        if p["toponyme"]:
            out.setdefault(p["toponyme"], []).append(shapely.force_2d(shapely.geometry.shape(g)).buffer(0))
    return out


def place(name):
    return shapely.union_all(_places()[name])


def _ring(g):
    """The outline of the largest piece, as a list of points."""
    return list(max(shapely.get_parts(shapely.set_precision(g, .01)), key=shapely.area).exterior.coords)


# --- Bois de Boulogne -----------------------------------------------------------------------------
# From the Porte Maillot along the villas of the east to its lakes, around the racecourse, and along the motorway to the round square at Boulogne.
_east = Polygon(here((-6580, -2950), (-6380, -2935), (-6160, -2903), (-5800, -2832), (-5440, -2768), (-5000, -2672), (-4880, -2648), (-4870, -2600), (-4990, -2480), (-5020, -2400), (-5110, -2290),
    (-5240, -2080), (-5290, -2060), (-5330, -1960), (-5330, -1900), (-5400, -1850), (-5470, -1745), (-5580, -1560), (-5690, -1330), (-5800, -1180), (-5870, -1110), (-5940, -1010), (-5930, -900),
    (-5990, -700), (-6080, -460), (-6220, -490), (-6400, -500), (-6580, -500)))
_west = Polygon(here((-6581, -2440), (-6579, -505), (-6225, -495), (-6205, -430), (-6480, 560), (-6480, 640), (-7560, 640), (-7700, 760), (-9200, 760), (-9200, -3400), (-6581, -3400)))
AUTEUIL = _ring(place("Hippodrome d'Auteuil").simplify(.5))
BOULOGNE = _ring(_east.union(_west.intersection(_district(16)).buffer(.01)).difference(Polygon(AUTEUIL).buffer(.2, join_style="mitre")))

# --- Bois de Vincennes ----------------------------------------------------------------------------
_daumesnil = Polygon(here((4692, 2290), (4760, 2330), (4860, 2342), (4918, 2358), (5080, 2349), (5200, 2320), (5333, 2262), (5440, 2205), (5555, 2150), (5780, 2060), (5780, 3402), (5690, 3404), (5690, 3380), (4593, 3380), (4593, 3212),
    (4475, 3105), (4385, 3003), (4300, 2909), (4232, 2840), (4250, 2765), (4240, 2690), (4215, 2590), (4240, 2500), (4285, 2425), (4375, 2385), (4445, 2350), (4500, 2310), (4560, 2262), (4640, 2262)))
_saint_mande = Polygon(here((5392, 1290), (5470, 1240), (5530, 1245), (5612, 1290), (5660, 1345), (5700, 1420), (5780, 1452), (5780, 2060), (5555, 2150), (5535, 1990), (5510, 1880), (5500, 1760), (5487, 1650), (5455, 1590), (5415, 1520), (5398, 1420)))
BARRACKS = ("Fort Neuf de Vincennes", "Garde Républicaine-Quartier Carnot")          # their yards are paved
VINCENNES = _ring(shapely.union_all([_daumesnil, _saint_mande, box(657770, 6856000, 662000, 6861200).intersection(_district(12))]).buffer(.01).difference(shapely.union_all([place(n) for n in BARRACKS])))

# The motorway to the east crosses the wood in a cutting, below the Route de la Pyramide, the Avenue de Gravelle and the Avenue du Tremblay. The same tables as for the ring road in west.py.
OPEN, DUG = box(659600, 6857350, 661300, 6858950), Polygon()
BRIDGES = [(*here(a, b), w) for a, b, w in (((7974, 4127.8), (8060, 4155.2), 16.0), ((8719.5, 3300), (8706.2, 3189), 30.0))]
_walls = [
    ([(8433.4, 3795.1), (8438.4, 3800.2), (8448.4, 3811.2), (8453.4, 3816.2)], [(8438.4, 3800.2, 9.6, 48.6), (8448.4, 3811.2, 9.6, 48.4)]),
    ([(8402.7, 3862.2), (8398.1, 3856.8), (8387.3, 3844.9), (8382.8, 3839.4)], [(8398.1, 3856.8, 9.6, 49.3), (8387.3, 3844.9, 9.6, 49.4)]),
    ([(7976.4, 4120.2), (7994.4, 4125.9), (8012.0, 4131.5), (8033.9, 4138.5), (8054.0, 4144.9), (8062.4, 4147.6)], [(7994.4, 4125.9, 9.6, 55.2), (8012.0, 4131.5, 9.6, 55.5), (8033.9, 4138.5, 9.6, 56.0), (8054.0, 4144.9, 9.6, 55.6)]),
    ([(8057.6, 4162.8), (8039.5, 4157.1), (8018.7, 4150.4), (7996.4, 4143.3), (7977.9, 4137.4), (7971.6, 4135.4)], [(8039.5, 4157.1, 9.6, 55.3), (8018.7, 4150.4, 9.6, 55.2), (7996.4, 4143.3, 9.6, 55.1), (7977.9, 4137.4, 9.6, 54.9)]),
    ([(8701.6, 3301.7), (8697.5, 3266.4), (8695.1, 3246.2), (8690.5, 3206.7), (8688.6, 3190.7)], [(8697.5, 3266.4, 9.6, 46.7), (8695.1, 3246.2, 9.6, 46.4), (8690.5, 3206.7, 5.6, 48.6)]),
    ([(8718.4, 3187.3), (8719.0, 3192.7), (8722.7, 3224.1), (8725.0, 3243.2), (8731.4, 3298.3)], [(8719.0, 3192.7, 5.6, 47.3), (8722.7, 3224.1, 9.6, 46.2), (8725.0, 3243.2, 9.6, 46.4)])]
WALLS, MOUTHS = west.walls_of(_walls)
# The bridge of the Avenue du Tremblay: today's survey has a slanting wall across its sidewalk with a hole behind it, 8 m deep.
SCRUBBED = [Polygon(here((8719.0, 3228.6), (8722.8, 3228.6), (8722.9, 3229.6), (8723.1, 3230.8), (8723.5, 3234.1), (8724.1, 3239.0), (8724.3, 3240.5), (8720.4, 3240.5)))]
PAVING = [Polygon(here((8719.0, 3228.6), (8720.6, 3228.6), (8722.1, 3240.5), (8720.4, 3240.5)))]
# Carrefour des Tribunes: the survey's curbs make an island across the roadway that leads north along the Seine. Nobody got onto the Allée du Bord de l'Eau there.
SCRUBBED.append(Polygon(here((-8542.0, -955.5), (-8526.2, -955.5), (-8523.8, -953.2), (-8521.4, -946.3), (-8518.0, -943.2), (-8515.0, -940.8), (-8516.0, -938.5), (-8521.2, -940.8), (-8542.0, -943.5))))
PAVING.append(Polygon(here((-8542.0, -955.5), (-8526.2, -955.5), (-8525.6, -951.0), (-8524.1, -946.5), (-8521.2, -940.8), (-8542.0, -943.5))))
# On its way to the Pont de Suresnes the road crosses the Allée du Bord de l'Eau, which had cars in 1984: a deck over a street, as in south.py, with the floor of the street below it.
SEINE = {"pont du Bord de l'Eau": (26.0, *here((-8384.3, -1400.9), (-8358.8, -1389.4)), ((-9.2, 8.7),))}
DRY = {"pont du Bord de l'Eau"}
UNDER = [(here((-8371.7, -1409.5), (-8359.4, -1403.9), (-8370.1, -1380.1), (-8382.4, -1385.7)), 29.87)]
UNDER_STREETS = ("TRONROUT0000000230138256",)
# The edges of the moat around the Château de Vincennes, in the axes of the castle (monuments_woods.py), with gaps where its bridges begin. Its inner side is that of the castle's walls.
CASTLE = (658509.5, 6860442.7, -7.5)
_moat = (((97.0, 215.0), (-16.0, 215.4), (-16.6, 49.0), (-50.3, 47.0), (-50.9, -53.0), (-16.2, -53.4), (-16.3, -173.8), (93.4, -174.6)), ((98.4, -174.6), (207.6, -175.2), (209.4, -75.0), (210.4, 13.6)),
    ((210.6, 19.6), (211.4, 100.0), (212.8, 214.5), (102.6, 214.8)), ((10.6, 51.0), (26.0, 51.6), (53.3, 53.2), (53.3, 1.2)), ((53.4, -4.4), (53.6, -53.4), (35.4, -53.4)))
_c, _s = math.cos(math.radians(CASTLE[2])), math.sin(math.radians(CASTLE[2]))
WALLS += [LineString([(CASTLE[0] + u * _c - v * _s, CASTLE[1] + u * _s + v * _c) for u, v in line]) for line in _moat]

GARDENS = {"Hippodrome d'Auteuil": AUTEUIL, "Bois de Boulogne": BOULOGNE, "Bois de Vincennes": VINCENNES}
BOTH = shapely.union_all([Polygon(g) for g in GARDENS.values()])
YARDS = shapely.union_all([place(n) for n in BARRACKS])                             # no gardens, though they lie in them

# --- The grounds for sports by the Porte d'Auteuil --------------------------------------------------
# The survey has no curbs in them, and made a single drive of each. All but the garden of the greenhouses are asphalt around courts, pools and pitches.
_roland, _east_of_it = place("Stade Roland Garros"), box(645038, 6860860, 645290, 6861140)
_serres = (place("Jardin des Serres d'Auteuil") | _roland & _east_of_it).buffer(3, join_style="mitre").buffer(-3, join_style="mitre") - box(645030, 6860870, 645043, 6860950)
SPORT = {"Jardin des Serres d'Auteuil": _ring(_serres.simplify(.5)), "Stade Roland Garros": _ring((_roland - _serres.buffer(.2, join_style="mitre")).buffer(-1).buffer(1).simplify(.5)),
    **{n: _ring(place(n).simplify(.5)) for n in ("Stade Jean Bouin", "Stade du Parc des Princes", "Centre Sportif Géo André", "Piscine Molitor")}}
AROUND_THEM = Polygon(here((-7600, 645), (-6590, 645), (-6590, 940), (-6640, 1000), (-6700, 1270), (-6700, 1560), (-6800, 1700), (-6925, 1690), (-6945, 1270), (-6870, 940), (-7000, 925), (-7600, 690)))          # sidewalk, where the survey has a drive


def _oval(x, z, turn, straight, radius):
    """The outline of a running track around a point, in the axes of the ground."""
    q = LineString([(-straight / 2, 0), (straight / 2, 0)]).buffer(radius, 24)
    return shapely.affinity.translate(shapely.affinity.rotate(q, turn, origin=(0, 0)), *here((x, z))[0])


LEVELLED = [Polygon(here((-6822, 838), (-6738, 838), (-6738, 926), (-6822, 926)))]          # a court of 2019, 4 m below the ground

# Two streets of Boulogne that pass through an arch under a house, as in ground.GAPS.
GAPS = [(*here(a, b), 7.0) for a, b in (((-6845, 1855), (-6824, 1841.5)), ((-6760, 2008.5), (-6738.5, 1995.5)))]

# Rugby was played at Jean Bouin within a running track until its stadium of today was built. Beyond the lawn: (outline, tint), as in grounds().
LAWN = [_oval(-6810.5, 1182.6, 16.5, 84.4, 33.0), _oval(-6885, 1590.5, 93.0, 42, 12.0)]
TRACKS = [_oval(-6810.5, 1182.6, 16.5, 84.4, 40.0) - LAWN[0], _oval(-6885, 1590.5, 93.0, 42, 16.5) - LAWN[1]]

# The waters, by a point of theirs, and their level from the laser scan (m above the sea).
_waters = (((-6529, -277), 49.9), ((-7110, -2161), 30.4), ((-7186, -1822), 34.7), ((-7147, -1929), 34.3), ((-7211, -1877), 34.5), ((-7037, -1829), 37.8), ((-7235, -1699), 37.05), ((-7745, -1342), 28.3),
    ((-7562, -1018), 39.5), ((-7695, -1080), 31.0), ((-8363, -1149), 27.9), ((-8273, -1432), 28.0), ((-8605, -617), 27.9), ((-8471, -60), 27.85), ((-6424, 87), 53.75),
    ((8123, 2091), 53.6), ((9007, 2092), 59.9), ((7591, 3924), 67.2), ((7984, 3410), 50.6), ((7089, 1814), 44.35), ((7086, 1941), 47.0), ((6636, 2323), 50.1), ((8183, 3508), 52.2), ((8303, 3561), 51.5))
LAKES = [(here(q)[0], z) for q, z in _waters]

# Built since: the halls of the sports institute, the zoo, the courts of Roland-Garros in the west and in the greenhouses, the Stade Jean-Bouin.
LATER = (316904609, 316904608, 341506979, 240738904, 240754213, 240754413, 356563551, 356563550, 2496154073, 2496154072, 2496154107, 322416619)

# Closed to cars since, most of them in the years after 2000. Their narrow pieces (under 5 m) were paths then too.
REOPENED = ("RTE DE SURESNES", "CHE DE CEINTURE DU LAC INFERIEUR", "RTE DE SEVRES A NEUILLY", "AV DE SAINT-CLOUD", "RTE DES TRIBUNES", "RTE DE LA SEINE A LA BUTTE MORTEMART", "RTE DE LA GRANDE CASCADE",
    "RTE DE LA VIERGE AUX BERCEAUX", "RTE DE BOULOGNE A PASSY", "RTE D'AUTEUIL AUX LACS", "RTE DE LA PORTE SAINT-JAMES",
    "RTE DE LA TOURELLE", "AV DES MINIMES", "RTE CIRCULAIRE", "RTE DU GRAND MARECHAL", "RTE DE CEINTURE DU LAC DAUMESNIL", "RTE DU PESAGE", "RTE DE LA CASCADE", "RTE RONDE DES MINIMES")


def reopened(p):
    return p["nom_collaboratif_gauche"] in REOPENED and (p["largeur_de_chaussee"] or 0) >= 5


# What people do sports on, and the tint its gravel takes: red clay, the cinders of a running track, sand for horses, the dark cinders of the trotters at Vincennes, the concrete of the old
# velodrome. Pitches are lawn, and so are the courses of Longchamp and Auteuil.
CLAY, TRACK, SAND, CINDERS, CONCRETE, POOL = (2.5, 1.0, .7), (2.1, .85, .62), (2.2, 1.9, 1.5), (.62, .56, .58), (2.9, 2.8, 2.7), (.45, 1.5, 2.6)
_tints = {"Terrain de tennis": CLAY, "Carrière équestre": SAND, "Stade d'athlétisme": TRACK, "Piste de vélodrome": CONCRETE, "Bassin de natation": POOL}


@functools.cache
def grounds():
    """The grounds for sports in both woods: [(outline, tint)]."""
    out, there = [(g, TRACK) for g in TRACKS], shapely.union_all([BOTH, *map(Polygon, SPORT.values())])
    for g, p in sources.layer("terrain_de_sport"):
        g = shapely.force_2d(shapely.geometry.shape(g)).buffer(0)
        tint = _tints.get(p["nature"], _tints.get(p["nature_detaillee"]))
        if p["nature_detaillee"] == "Piste d'hippodrome" and g.centroid.x > 652000:
            tint = CINDERS
        if tint and g.area > 100 and g.representative_point().within(there):
            out += [(q, tint) for q in shapely.get_parts(shapely.set_precision(g.simplify(.15), .01)) if q.area > 100]
    return sorted(out, key=lambda v: v[0].area)                # a pitch within a track counts first
