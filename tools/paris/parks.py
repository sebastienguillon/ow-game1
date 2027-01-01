"""The green parts of Paris for bake.py: how the parks are laid out, their railings, shrubs and flower beds, and every
tree with its real place and height, from the street survey and the laser scan.

The survey stops at the gates of the parks. Their paths come from the register's footpaths; what those leave open (where
gravel ends and lawn begins, flower beds) is drawn by hand below, in Lambert 93.
"""
import functools
import math

import numpy as np
import shapely
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon

import branly
import former
import ground as G
import north_east
import south
import sources
import outer_towns
import passages
import terrain as T
import west
import zoo

SLENDER, ROUND, PLANE = range(3)          # the trees of tools/blender/tree.py, as in ParisChunks.TREES
TALL = {SLENDER: 6.9, ROUND: 11.0, PLANE: 15.0}      # their height (m)
WIDE = {SLENDER: 2.05, ROUND: 3.6, PLANE: 4.3}       # and the half width of their crowns


class Park:
    """walk: width of the sidewalk around it, where the survey has none (0: it ends at its outline); way: width of its paths; rail: height of its
    railings, 0 without; ways: more paths; gravel, lawn: open places, and lawns in them; beds: lines of flowers; paved:
    what is sidewalk, court: what is a courtyard; line: where the park ends, if that is further from the street;
    tracks: width of the register's gravel roads in it, if they count; avenues: with all its roads that are closed to cars;
    yard: a ground for sports or the courts of offices, all paved but its lawns, courts and tracks; own: with no path of the register, which has those of today;
    gates: openings in its railings, where no line of `ways` leads through."""

    def __init__(self, walk=3.0, way=3.2, rail=1.5, ways=(), gravel=(), lawn=(), beds=(), court=(), paved=(), line=(), tracks=0, avenues=False, yard=False, own=False, gates=Polygon()):
        self.walk, self.way, self.rail, self.ways, self.gravel, self.lawn, self.beds = walk, way, rail, ways, gravel, lawn, beds
        self.court, self.paved, self.line, self.tracks, self.avenues, self.yard, self.own, self.gates = court, paved, line, tracks, avenues, yard, own, gates


def ring(x, y, r, n=20):
    return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)]


def semicircle(center, radius, turn):
    x, y = center
    return [(x + radius * math.cos(a), y + radius * math.sin(a)) for a in np.radians(np.linspace(turn - 90, turn + 90, 17))]


def band(width, *points):
    """An alley: the outline of a line that wide."""
    return list(LineString(points).buffer(width / 2, cap_style="flat").exterior.coords)


def square(origin, turn):
    """Outlines of rectangles (from a to b along an axis, from s to t across it, to the left) in Lambert 93."""
    (x, y), c, d = origin, math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return lambda a, b, s, t: [(x + u * c - v * d, y + u * d + v * c) for u, v in ((a, s), (b, s), (b, t), (a, t))]


tilted = lambda x, y, w, h, turn: square((x, y), turn)(-w / 2, w / 2, -h / 2, h / 2)
MARS = square((648237.8, 6862255.5), -45.0)                  # from the tower towards the school
INVALIDES = square((649622.0, 6862742.0), -94.7)             # from the bridge towards the dome
LUX = lambda *q: [(651400 + x / 6.818, 6861220 - y / 6.818) for x, y in q]
# The octagonal pool and the lawns along the axis from the Palais du Luxembourg to the Observatoire.
LUX_POOL = square((651359.5, 6860968), -2.7)
LUX_LAWNS = [LUX_POOL(-23, 23, 46, 83), semicircle(LUX_POOL(-41, 41, 0, 0)[0], 27, 177.3), semicircle(LUX_POOL(-41, 41, 0, 0)[1], 27, -2.7),
    [*LUX_POOL(-22, 22, -96, -44)[2:], *semicircle(LUX_POOL(0, 0, -96, 0)[0], 22, -92.7)]]
OBSERVATOIRE = square((651326, 6860336), -2.8)
PLANTES = square((652829, 6860465), 20.8)                  # from the Grande Galerie to the Seine
PLANTES_BEDS = [PLANTES(a, b, -19, -2) for a, b in ((19, 48), (52, 69), (73, 98))]
MONCEAU = lambda *q: [(649000 + x, 6864000 + y) for x, y in q]
WILLETTE = lambda *q: [(651800 + x, 6865100 + y) for x, y in q]
BATIGNOLLES = lambda *q: [(649800 + x, 6865400 + y) for x, y in q]
HERE = former.here
LOUIS = square((653447.6, 6861918.2), -14.7)
BASINS = LOUIS(-27, 27, -27, 27)
PARKS = {                                 # the names of ground.GARDENS
    # Square Willette in 1984. Paired flights and switchbacks climb from Place Saint-Pierre to the
    # fountain terrace. The cross paths leave two long lawns between the flights.
    "Square Louise Michel": Park(walk=0, way=3.6, rail=1.3,
        gravel=[WILLETTE((20, 42), (76, 44), (83, 55), (82, 71), (69, 81), (30, 79), (19, 70)),
            ring(651850, 6865179, 10), band(9, *WILLETTE((54, 31), (52, 53))),
            band(24, *WILLETTE((49, 80), (39, 160))), band(5, *WILLETTE((29, 122), (61, 127))),
            WILLETTE((14, 154), (57, 155), (62, 165), (54, 183), (16, 181)),
            band(17, *WILLETTE((37, 178), (34, 196)))],
        lawn=[WILLETTE((41, 96), (55, 98), (51, 123), (37, 121)), WILLETTE((36, 126), (50, 128), (46, 155), (32, 153))],
        beds=[WILLETTE((42, 97), (54, 99)), WILLETTE((38, 120), (50, 122)),
            WILLETTE((37, 127), (49, 129)), WILLETTE((33, 152), (45, 154))]),
    "Square René le Gall": Park(walk=0, way=3.2, rail=1.2),
    # Sand in the Roman arena (its walls and seats are in monuments_left_bank.py).
    "Square des Arènes de Lutèce": Park(walk=0, way=2.8, rail=1.2, gravel=[ring(652504, 6860752, 24.4, 32)]),
    # The circuit runs from the pond to the playground along the railway.
    "Square des Batignolles": Park(walk=0, way=3.2, rail=1.5,
        gravel=[BATIGNOLLES((30, 68), (33, 83), (45, 87), (54, 81), (50, 66), (38, 58)),
            ring(649818, 6865554, 8), ring(649884, 6865426, 8), ring(649921, 6865441, 7)],
        beds=[BATIGNOLLES((60, 86), (69, 82), (82, 72)), BATIGNOLLES((88, 104), (94, 103), (103, 99))]),
    # Parc Georges-Brassens, laid out from 1983 on where the slaughterhouses of Vaugirard had been. From the gate with the two bulls to the round
    # garden, with woods on the hill in the west and the hall of the horse market in the east.
    "Parc Georges Brassens": Park(walk=0, way=3.6, rail=1.5,
        ways=[HERE((-3617, 2589), (-3590, 2560), (-3567, 2540), (-3530, 2532), (-3487, 2531), (-3470, 2520), (-3450, 2500))],
        gravel=[HERE((-3366, 2380), (-3320, 2398), (-3322, 2446), (-3340, 2462), (-3380, 2462), (-3372, 2424)), ring(*HERE((-3358, 2492))[0], 46, 40), ring(*HERE((-3444, 2367))[0], 13), ring(*HERE((-3488, 2438))[0], 13),
            ring(*HERE((-3452, 2578))[0], 17), ring(*HERE((-3306, 2590))[0], 9), ring(*HERE((-3280, 2522))[0], 8),
            HERE((-3276, 2622), (-3227, 2500), (-3204, 2508), (-3230, 2574), (-3224, 2600), (-3240, 2640))],
        lawn=[ring(*HERE((-3358, 2492))[0], 38, 40), *(ring(*HERE((x, z))[0], 3.4, 8) for x, z in ((-3357, 2412), (-3354, 2428), (-3352, 2444), (-3336, 2416), (-3334, 2432), (-3332, 2446)))],
        beds=[ring(*HERE((-3358, 2492))[0], 36.5, 40), ring(*HERE((-3358, 2492))[0], 14, 24)]),
    # Parc Monceau. Wide gravel avenues meet below the rotunda. The narrower circuit runs past the Naumachie.
    "Parc Monceau": Park(walk=0, way=3.0, rail=1.8, tracks=5.0,
        ways=[MONCEAU((112, 489), (145, 509)), MONCEAU((526, 622), (559, 634)), MONCEAU((377, 487), (390, 454)),
            MONCEAU((277, 473), (273, 457))],
        gravel=[band(13, *MONCEAU((116, 491), (145, 509), (251, 577), (281, 593), (303, 601), (326, 605), (421, 611), (485, 615), (526, 622), (554, 632))),
            band(9, *MONCEAU((389, 458), (378, 487), (366, 513), (352, 544), (342, 584), (339, 606), (334, 657))),
            ring(649330, 6864686, 20, 32), ring(649339, 6864606, 13), ring(649485, 6864615, 10),
            MONCEAU((105, 583), (109, 596), (119, 606), (129, 608), (149, 604), (137, 576), (132, 557), (121, 561), (110, 568))],
        lawn=[ring(649126, 6864582, 8)],
        beds=[MONCEAU((292, 606), (305, 612), (319, 615), (327, 621), (329, 637)),
            MONCEAU((350, 623), (355, 619), (362, 618)), MONCEAU((385, 620), (394, 622), (398, 625)), MONCEAU((429, 604), (446, 605), (465, 606), (474, 605)),
            MONCEAU((444, 631), (451, 641), (462, 650), (472, 654))]),
    # Jardin des Plantes. The forecourt opens onto the long parterres. Behind the first row of trees is the École de botanique.
    "Jardin des Plantes": Park(walk=0, way=3.0, rail=1.2,
        gravel=[PLANTES(-49, 16, -47, 42), PLANTES(11, 505, -24, 4), PLANTES(245, 490, 3, 18), PLANTES(487, 521, -28, 27),
            PLANTES(10, 492, -46, -40), PLANTES(10, 492, 18, 24), PLANTES(100, 110, -44, 75), PLANTES(236, 248, -28, 31), PLANTES(314, 326, -24, 21),
            PLANTES(110, 286, 61, 66), *(PLANTES(a, a + 2, 43, 82) for a in range(121, 280, 9))],
        lawn=[*PLANTES_BEDS, *(PLANTES(a, b, s, s + 6) for a, b in ((112, 170), (177, 235), (329, 362), (368, 401)) for s in (-19, -8)),
            *(PLANTES(a, b, s, t) for a, b in ((251, 273), (278, 287), (292, 312)) for s, t in ((-18, -2), (3, 13))),
            *(PLANTES(a, a + 12, s, s + 12) for a in range(414, 480, 15) for s in (-15, 2))],
        beds=[*([*lawn, lawn[0]] for lawn in PLANTES_BEDS), *(PLANTES(a, b, s, s)[::2] for a, b in ((113, 169), (178, 234)) for s in (-16, -5))]),
    # Square Louis XIII. Two broad alleys cross between four lawns with a basin in each.
    "Square Louis XIII": Park(walk=0, way=3.5, rail=1.5,
        gravel=[LOUIS(-58, 58, -6, 6), LOUIS(-6, 6, -58, 58), ring(653447.6, 6861918.2, 14),
            *(band(2.5, *LOUIS(-40, 40, v, -v)[::2]) for v in (-40, 40)), *(ring(x, y, 5.6) for x, y in BASINS)]),
    **{name: Park(walk=0, way=4.5, rail=0,
        ways=[[G.at_republique(a, 3), G.at_republique(b, 3)], [G.at_republique(u, -25), G.at_republique(u, 31)]],
        gravel=[ring(*G.at_republique(u, 3), 9)], beds=[ring(*G.at_republique(u, 3), 10)])
        for name, a, b, u in (("republique_west", -100, -29, -66), ("republique_east", 29, 114, 73))},
    "notre_dame": Park(ways=[[(652228, 6861611), (652247, 6861602), (652273, 6861589), (652292, 6861573), (652310, 6861566), (652332, 6861563), (652363, 6861553)]],
        gravel=[[(652386, 6861609), (652439, 6861587), (652429, 6861565), (652376, 6861585)]], lawn=[ring(652407, 6861587, 7.0)], beds=[ring(652407, 6861587, 6.4)]),
    "viviani": Park(walk=3.6, gravel=[ring(652136.3, 6861555.7, 13.5)], lawn=[ring(652136.3, 6861555.7, 7.0)], beds=[ring(652136.3, 6861555.7, 6.4), ring(652136.3, 6861555.7, 5.6)]),
    "cluny": Park(rail=1.8, ways=[[(651871, 6861428), (651862, 6861411), (651862, 6861399), (651875, 6861392), (651894, 6861380), (651917, 6861375)], [(651862, 6861411), (651848, 6861417), (651836, 6861426)]],
        gravel=[ring(651862, 6861409, 9.0), ring(651836, 6861426, 4.5)], court=[[(651848, 6861362), (651884, 6861352), (651882, 6861340), (651843, 6861342)]],
        paved=[[(651780, 6861373), (651791, 6861373), (651814, 6861358), (651827.5, 6861349.6), (651840, 6861342.4), (651853, 6861340.4), (651852, 6861315), (651780, 6861315)]]),
    "vert_galant": Park(walk=0, rail=0),
    "saint_jacques": Park(walk=4.6, gravel=[[(652236.8, 6862187.4), (652246.4, 6862200), (652258, 6862200), (652257.5, 6862177), (652250.6, 6862167), (652246.4, 6862159), (652242, 6862162), (652243.7, 6862174), (652235.4, 6862178)]]),
    "luxembourg": Park(way=3.8, rail=2.2, line=[(651400 + x, 6861000 + y) for x, y in ((14, 214), (38, 207.5), (48, 203), (56.8, 199.5), (62.7, 195.9), (73.4, 187.4), (78.4, 182.3),
            (86.6, 172.8), (91.3, 166), (95.6, 159.6), (115.2, 124), (156.8, 49.2), (158.6, 45.5), (170.4, 23.3), (171.8, 21.6), (177, 9.3), (180.5, -2))],
        ways=[[(651008, 6860983), (651105, 6860980), (651280, 6860972)], [(651451, 6860965), (651468, 6860953), (651560, 6860949), (651593, 6860948)],
            [(651387, 6860681), (651391, 6860795)], [(651328, 6860686), (651334, 6860810)], [(651364, 6860686), (651370, 6860810)]],
        gravel=[[(651113, 6861137), (651195, 6861117), (651195, 6861165), (651296, 6861165), (651318, 6861148), (651318, 6861080), (651405, 6861085), (651401, 6860995), (651110, 6860995)],
            LUX_POOL(-55, 55, -166, 102), LUX_POOL(-251, -53, -53, 34), LUX_POOL(53, 150, -73, 45), LUX_POOL(-23, 23, -268, -162),
            band(10, (651015, 6860983), (651262, 6860973)), band(10, (651441, 6860964), (651555, 6860949)),
            LUX((0, 100), (345, 100), (330, 700), (300, 960), (440, 960), (440, 1080), (500, 1115), (490, 1500), (0, 1500)), LUX((498, 1115), (815, 1225), (800, 1500), (485, 1500)),
            LUX((965, 965), (1080, 1180), (1165, 1345), (1080, 1330), (1010, 1300), (1055, 1170))],
        lawn=[*LUX_LAWNS, LUX_POOL(-14, 14, -254, -166), [(651301, 6861088), (651314, 6861088), (651314, 6861119), (651301, 6861119)],
            [(651301, 6861125), (651312, 6861125), (651312, 6861150), (651301, 6861150)], LUX((145, 140), (270, 140), (270, 235), (145, 235)), LUX((145, 315), (265, 315), (265, 390), (145, 390)), LUX((132, 535), (270, 535), (270, 712), (132, 712)),
            LUX((125, 740), (242, 740), (242, 890), (215, 950), (170, 1000), (122, 1000))],
        beds=[*([*lawn, lawn[0]] for lawn in LUX_LAWNS), LUX((132, 535), (270, 535), (270, 712), (132, 712), (132, 535)), LUX((125, 1000), (122, 740), (242, 740), (242, 890), (215, 950), (170, 1000), (125, 1000))]),
    # South of rue Auguste-Comte the twin alleys continue to the Fontaine des Quatre-Parties-du-Monde.
    "Esplanade Gaston Monnerville": Park(walk=0, way=4.2, rail=0, gravel=[OBSERVATOIRE(-20, 24, 150, 330)], lawn=[OBSERVATOIRE(-11, 15, 163, 315)]),
    "Jardin des Grands Explorateurs": Park(walk=0, way=4.2, rail=0, gravel=[OBSERVATOIRE(-20, 24, -45, 138), ring(651326, 6860336, 26, 32)],
        lawn=[OBSERVATOIRE(-11, 15, 25, 122)], beds=[OBSERVATOIRE(u, u, 26, 121)[::2] for u in (-10, 14)]),
    # Under the trees in the west and along both terraces there is gravel, round the big basin there are lawns.
    "tuileries": Park(walk=0, way=5.0, rail=1.8, ways=[[(650755, 6862839), (650873, 6862781)], [(650905, 6862818), (650888, 6862773), (650864, 6862722)], [(650693, 6862720), (650814, 6862662)],
            [(650855, 6862705), (650829, 6862653), (650806, 6862603)],
            [(650880, 6862707), (650955, 6862671)], [(650842, 6862595), (650868, 6862530)], [(650846, 6862852), (650872, 6862915)], [(650940, 6862826), (650975, 6862842)]],
        gravel=[band(22, (650580, 6862851), (650796, 6862747), (650955, 6862671)), band(15, (650846, 6862852), (650796, 6862747), (650742, 6862634)), ring(650796, 6862748, 45, 48), ring(650888, 6862773, 16.5), ring(650829, 6862653, 16.5),
            [(650580, 6863045), (650700, 6862985), (650775, 6862945), (650772, 6862893), (650735, 6862826), (650700, 6862760), (650655, 6862672), (650580, 6862690)],
            [(650702, 6862995), (650950, 6862872), (650972, 6862830), (650935, 6862822), (650850, 6862860), (650775, 6862893), (650760, 6862940)],
            [(650580, 6862670), (650779, 6862580), (650846, 6862550), (650885, 6862572), (650880, 6862590), (650848, 6862588), (650800, 6862605), (650745, 6862640), (650655, 6862685), (650580, 6862715)]],
        lawn=[[(650604, 6862858), (650652, 6862882), (650644, 6862898), (650604, 6862899)]]),
    "carrousel_north": Park(walk=0, way=4.5, rail=0, ways=[[(651036, 6862764), (650983, 6862660)], [(651082, 6862743), (651046, 6862645)]]),
    "carrousel_south": Park(walk=0, way=4.5, rail=0, ways=[[(650976, 6862655), (650928, 6862560)], [(651012, 6862638), (650984, 6862540)]]),
    **{name: Park(walk=0, way=2.6, rail=1.0, own=True, ways=[[(x + r * math.cos(a), y + r * math.sin(a)) for r in (15, out + 1)] for a in np.radians([24.5, 114.5, 204.5, 294.5])],
        gravel=[ring(x, y, 18, 32)], lawn=[ring(x, y, 15, 32)], beds=[ring(x, y, 13.8, 32), ring(x, y, 5, 16)]) for name, x, y, out in (("napoleon_west", 651237.9, 6862548.6, 28.5), ("napoleon_east", 651312.2, 6862520.1, 30.5))},
    "palais_royal": Park(walk=0, rail=0, gravel=[[(651330, 6862845), (651445, 6862845), (651510, 6863015), (651350, 6863015)]],
        lawn=[[(651396, 6862897), (651409, 6862892), (651421, 6862943), (651408, 6862948)]], beds=[[(651396, 6862897), (651409, 6862892), (651421, 6862943), (651408, 6862948), (651396, 6862897)]]),
    "halles": Park(walk=0, way=6.0, rail=0, ways=[[(651826, 6862728), (651980, 6862667), (652030, 6862655)], [(651945, 6862764), (651908, 6862636)], [(652002, 6862760), (651980, 6862600)], [(651760, 6862812), (651840, 6862775), (651905, 6862755)],
            [(651790, 6862690), (651865, 6862680), (651975, 6862625)]], gravel=[band(24, (651985, 6862768), (651985, 6862598))]),
    **{k: Park(walk=0, rail=1.2, gravel=[]) for k in ("oratoire_west", "oratoire_east", "colonnade_north", "colonnade_south", "infante_west", "infante_east")},
    "laurent_prache": Park(walk=0, way=2.6, rail=1.2, ways=[[(651103, 6861791), (651118, 6861789), (651131, 6861800)]]),
    "desruelles": Park(walk=0, way=2.8, rail=1.2, ways=[[(651117, 6861742), (651160, 6861731), (651205, 6861724), (651216, 6861704)]]),
    "ecoles": Park(walk=2.0, rail=0),
    "ile_de_france": Park(walk=2.5),
    "tino_rossi": Park(walk=2.5, rail=0),
    # West of the Tuileries' basin: gravel with sunken lawns, more lawns between the trees.
    "Jardin des Tuileries": Park(walk=0, way=5.0, rail=1.2, gravel=[[(650200, 6862640), (650600, 6862640), (650600, 6863090), (650200, 6863090)]],
        lawn=[[(650383, 6863017), (650430, 6863022), (650441, 6863005), (650420, 6862992), (650400, 6862990)], [(650330, 6862905), (650385, 6862897), (650365, 6862862), (650345, 6862875)], [(650287, 6862927), (650340, 6862860), (650268, 6862885)],
            *(tilted(x, y, 36, 34, -25.7) for x, y in ((650510, 6862932), (650566, 6862908), (650468, 6862866), (650525, 6862841), (650497, 6862985), (650553, 6862958), (650500, 6862795), (650556, 6862770)))]),
    # Lawns in the middle, wide alleys on both sides, gardens with winding paths beyond, and gravel below the trees near the school.
    "Champ de Mars": Park(way=3.4, rail=0, tracks=5.0, gravel=[MARS(66, 800, -40, 40), MARS(-66, 66, -66, 66), *(MARS(575, 830, s, s + 88) for s in (-128, 40))],
        lawn=[MARS(a, b, -20, 20) for a, b in ((92, 186), (198, 302), (392, 520), (535, 660), (675, 792))], paved=[MARS(-110, 66, -36, 36)]),
    "Jardins du Trocadéro": Park(way=3.0, rail=0, tracks=5.0, paved=[[(647778, 6862622), (647869, 6862706), (647992, 6862588), (647980, 6862556), (647935, 6862512), (647905, 6862498)]]),
    "Esplanade des Invalides": Park(walk=2.5, way=4.0, rail=0, gravel=[[(649440, 6862250), (649760, 6862250), (649760, 6862780), (649440, 6862780)]], lawn=[INVALIDES(a, b, s, s + 31) for a, b in ((22, 100), (108, 172), (210, 292), (306, 404)) for s in (-42, 11)]),
    "invalides_front": Park(walk=0, way=6.0, rail=0, ways=[[(649582, 6862236), q] for q in ((649480, 6862143), (649518, 6862128), (649578, 6862128), (649637, 6862122), (649682, 6862126))]),
    G.HILLS: Park(walk=4.0, way=2.6, rail=1.2, avenues=True),
    "porte_maillot": Park(walk=0, way=3.4, rail=0, ways=west.MAILLOT_WAYS, gravel=[ring(*west.MAILLOT, 15)], lawn=[ring(*west.MAILLOT, 10)], beds=[ring(*west.MAILLOT, 9), ring(*west.MAILLOT, 7)]),
    "Bois de Boulogne": Park(walk=2.5, way=2.8, rail=0, tracks=4.5, avenues=True),
    "Bois de Vincennes": Park(walk=2.5, way=2.8, rail=0, tracks=4.5, avenues=True, gravel=[band(w, *q) for w, q in north_east.FAIR] + zoo.forecourts()),
    "Hippodrome d'Auteuil": Park(walk=2.5, way=2.8, rail=1.1),
    **{k: Park(walk=0, rail=0, lawn=[g.exterior.coords for g in G.woods.LAWN if g.within(Polygon(q))], yard=True) for k, q in G.woods.SPORT.items()},
    "Jardin des Serres d'Auteuil": Park(walk=0, way=3.0, rail=0, avenues=True),
    "Parc Montsouris": Park(walk=0, way=3.0, rail=1.5, avenues=True),
    "Parc Suzanne Lenglen": Park(walk=0, way=2.6, rail=0, avenues=True),
    **{k: Park(walk=0, way=3.0, rail=0) for k in ("foch_north", "foch_south", "foch_west_north", "foch_west_south", "heliport", "cite_air", "breteuil_north", "breteuil_nave", "breteuil_narrow")},
    "breteuil_south": Park(walk=0, rail=0, gravel=[ring(649493, 6861134, 15.5, 32)], lawn=[ring(649493, 6861134, 11.0, 32)]),
    # Islands around monuments (ground.ISLES, BEDS): lawns, some with a border of gravel. Before the École Militaire gravel with two square lawns. The circle of the Nation as it was before 2019:
    # a ring of gravel around the lawn with the flowers, with four ways out.
    **{k: Park(walk=0, rail=0, own=True) for k in (*G.ISLES, *G.BEDS)},
    "breteuil_place": Park(walk=0, rail=0, own=True, gravel=[G.ISLES["breteuil_place"]], lawn=[ring(649483.1, 6861024.1, 14.2, 32)]),
    "parade": Park(walk=0, rail=0, own=True, gravel=[G.ISLES["parade"]], lawn=[[(648000 + x + a, 6861000 + y + b) for a, b in ((17.4, 0), (0, 17.4), (-17.4, 0), (0, -17.4))] for x, y in ((848.9, 718.0), (782.9, 651.2))]),
    "nation": Park(walk=0, rail=0, own=True, way=5, gravel=[ring(655668.5, 6861100.5, 33.0, 40)], lawn=[ring(655668.5, 6861100.5, 24.0, 40)],
        ways=[HERE((3668.5 + 30 * a, 699.5 + 30 * b), (3669.6 + 46 * a, 703.4 + 46 * b)) for a, b in ((-1, -.12), (.32, -.95), (1, .08), (-.12, 1))],
        beds=[[(655668.5 + 16.5 * math.cos(a), 6861100.5 + 16.5 * math.sin(a)) for a in np.linspace(q + .25, q + 1.32, 7)] for q in np.arange(4) * math.pi / 2]),
    "vauban": Park(walk=0, rail=0, own=True, gravel=[G.ISLES["vauban"]], lawn=[HERE((-2466, 80), (-2449, 80), (-2445.8, 84), (-2446.2, 105.5), (-2449.2, 108.6), (-2466.5, 108.6), (-2469.4, 105.5), (-2469.2, 84))]),
    "vauban_west": Park(walk=0, rail=0, own=True, gravel=[G.ISLES["vauban_west"]], lawn=[HERE((-2514.2, 54.3), (-2494.5, 56.6), (-2509, 77.5))]),
    "vauban_east": Park(walk=0, rail=0, own=True, gravel=[G.ISLES["vauban_east"]], lawn=[HERE((-2411.2, 64), (-2395.3, 65.4), (-2404.6, 85.5))]),
    "franklin": Park(walk=0, rail=0, own=True, way=3.4, ways=[HERE((-4365, -862), (-4354, -847))]),
    **{k: Park(walk=0, way=4.0, rail=0, tracks=5.0) for k in ("Carré Ledoyen", "Carré Marigny", "Carré de l'Élysée", "Jardin des Ambassadeurs - Line Renaud", "Carré du Rond-Point")},
    "Grand Carré du Battoir": Park(walk=0, way=4.0, rail=0, tracks=5.0, paved=[[(649638, 6863262), (649714, 6863262), (649702, 6863008), (649618, 6863008)], [(649400, 6863200), (649422, 6863200), (649422, 6863040), (649400, 6863040)]]),
    # Behind the houses. The school's courtyards are gravel, but for two lawns in the big one and the hedges of another;
    # the main one of the Invalides has cobbles.
    "yards": Park(walk=0, rail=0, court=[[(649530, 6862112), (649606, 6862112), (649606, 6861995), (649530, 6861995)],
        [(650405, 6864197), (650631, 6864235), (650628, 6864171), (650427, 6864127)],        # and the two courts before Gare Saint-Lazare
        # The exhibition halls, the station of Bercy, the wholesalers beside the ring road and the prison.
        G.FAIR.exterior.coords, *(former.here(*q) for q in (((2625, 1650), (2700, 1655), (2850, 1690), (3060, 1870), (3110, 1990), (3000, 2010), (2925, 1958), (2850, 1900), (2690, 1795), (2640, 1765)),
            ((3270, 2700), (3420, 2650), (3640, 2700), (3640, 2990), (3330, 2990)), ((-310, 2188), (-88, 2188), (-105, 2250), (-300, 2322))))],
        gravel=[[(649030, 6861800), (649260, 6861620), (649235, 6861590), (648925, 6861290), (648740, 6861470)],
            [(654940, 6860490), (655150, 6860510), (655160, 6860320), (654950, 6860360)]],       # and the goods yard of Reuilly
        lawn=[*(list(LineString(l).buffer(13).exterior.coords) for l in ([(648919, 6861600), (648941, 6861578)], [(648896, 6861577), (648919, 6861555)])), tilted(649057, 6861607, 52, 52, -45)])}
PARKS["zoo"] = Park(walk=0, way=2.8, rail=2.2, gravel=zoo.gravel(), ways=zoo.WAYS, own=True, gates=zoo.gates())
PARKS["branly"] = Park(walk=0, rail=1.9, own=True, yard=True, lawn=branly.LAWNS, gates=branly.gates())          # the courts of a ministry: setts with lawns in them
# The two squares are a single piece of ground in the survey: whichever is drawn last must look the same.
PARKS["Square Capitan"] = PARKS["Square des Arènes de Lutèce"]
SMALL = Park(walk=0, way=2.8, rail=1.2)              # all those of the register that are not in the list


def a_way_in(outline, streets):
    """For gardens without a path in the register: from the street to the middle, and a round place there."""
    c = outline.representative_point()
    gate = shapely.shortest_line(outline.exterior, streets).coords[0]
    d = np.array(gate) - c.coords[0]
    return LineString([c, np.array(gate) + d / max(np.hypot(*d), .1) * 2])


# --- The ground -----------------------------------------------------------------------------------

OLD_PART = shapely.box(650580, 6861000, 653600, 6863000)


def register(kind, natures, box, more=False):
    """Objects of the register in that box: lines or polygons. more: with what is known about them."""
    out = []
    for g, p in sources.layer(kind):
        if str(p["nature"]).startswith(natures):
            q = shapely.force_2d(shapely.geometry.shape(g))
            if q.intersects(box):
                q = q if q.geom_type.endswith("LineString") else q.buffer(0)
                out.append((q, p) if more else q)
    return out


def crossings(lines, fence, room):
    """Where paths come through a fence or a wall, with that much room to both sides. Not where they run along it."""
    through = [q for l in lines for q in shapely.get_parts(l.intersection(fence)) if q.length < 3 * room]
    return shapely.union_all([q.buffer(room) for q in through])


# The cemeteries of 1804, 1824 and 1825: which faces of the survey they are, how much wider than in the register their avenues
# are, how narrow the narrowest, whether their wall is missing in the survey.
CEMETERIES = {"Cimetière de Montmartre": ((G.LANE,), 1.0, 4.0, False), "Cimetière du Père Lachaise": ((G.LANE, G.SIDEWALK, G.COURT), .6, 2.6, True),
    "Cimetière du Montparnasse": ((G.LANE, G.SIDEWALK, G.COURT), .6, 2.6, True),
    # Those of the villages around the old city, and in the suburbs some whose name the register does not know.
    **{k: ((G.LANE, G.SIDEWALK, G.COURT), .6, 2.6, True) for k in ("Cimetière de Passy", "Cimetière d'Auteuil", "Cimetière de Grenelle", "Cimetière de Vaugirard", None, "Cimetière de Belleville",
        "Cimetière de Charonne", "Cimetière de Bercy", "Cimetière de Picpus", "Cimetière Parisien des Batignolles", "Cimetière Parisien de Pantin", "Cimetière Sud", "Cimetière Valmy", "Cimetière de Saint-Mandé",
        "Cimetière Nord de Saint-Mandé", "Cimetière de Montrouge", "Cimetière de Gentilly", "Cimetière du Kremlin-Bicêtre", "Cimetière Parisien d'Ivry", "Ancien Cimetière Parisien", "Cimetière Ancien de Charenton")}}


# Paved places in the cemeteries that the register does not have: the end of the main avenue before the Monument aux Morts.
FORECOURTS = [Polygon([(655354.6, 6862484.8), (655377.4, 6862497.6), (655382.9, 6862485.3), (655358.4, 6862476.2)])]


def cemetery(how, g, F, kinds, gone, put, r):
    """Paved avenues, gravel paths and the divisions between them, where trees and tombs stand. The survey has none of it.
    Returns what is left of the faces outside: [(surface, kind)]."""
    those, more, least, walled = how
    # The bridge of Rue Caulaincourt leads across the one of Montmartre.
    roads = [l.buffer(16 if q.get("nom_voie_ban_gauche") == "Rue Caulaincourt" else max(least, (q["largeur_de_chaussee"] or 0) / 2 + more)) for l, q in register("troncon_de_route", "Route", g, True)] + FORECOURTS
    if walled:
        g = g.difference(shapely.union_all([Polygon(q) for q in G.GARDENS.values()]))
    plots = g.buffer(-2).difference(shapely.union_all(roads))
    trails = register("troncon_de_route", ("Sentier", "Escalier"), g)
    paths = shapely.union_all([l.buffer(1.7) for l in trails])
    r["cemetery_paths"] = shapely.union_all([r.get("cemetery_paths", Polygon()), paths])
    r["cemeteries"].append(plots.difference(paths))
    wall = Polygon()
    if walled:
        # Along the edge, unless the survey has a wall or a house there. Gates where streets and paths come in.
        solid = shapely.union_all(F[np.isin(kinds, (G.WALL, G.HOUSE)) & shapely.dwithin(F, g.boundary, 8)]).buffer(8)
        gates = shapely.union_all([l.buffer(3.5) for l in register("troncon_de_route", ("Route", "Sentier", "Escalier"), g.boundary)])
        wall = shapely.set_precision(g.boundary.buffer(.2).difference(shapely.union_all([solid, gates])), G.SNAP)
    left = []
    for k in np.flatnonzero(np.isin(kinds, those) & ~gone & shapely.intersects(F, plots)):
        inside = T.flat(shapely.intersection(F[k], plots, grid_size=G.SNAP))
        rest = T.flat(shapely.difference(F[k], inside, grid_size=G.SNAP))
        gone[k] = True
        if walled:
            put(shapely.intersection(rest, wall, grid_size=G.SNAP), G.WALL)
            rest = T.flat(shapely.difference(rest, wall, grid_size=G.SNAP))
            put(shapely.intersection(rest, g, grid_size=G.SNAP), G.LANE)
            left += [(q, kinds[k]) for q in shapely.get_parts(T.flat(shapely.difference(rest, g, grid_size=G.SNAP))) if q.area > .05]
        else:
            put(rest, G.LANE)
        put(shapely.intersection(inside, paths, grid_size=G.SNAP), G.PATH)
        put(shapely.difference(inside, paths, grid_size=G.SNAP), G.GARDEN)
    return left


def tombs(r, levels, stems, put, height):
    """Rows of tombs in the divisions of the cemeteries: modules of 4.4 x 2 m. Returns the walls around them: quads in Lambert 93, counterclockwise from outside."""
    walls, area, count = [], r["area"], 0
    for whole in r["cemeteries"]:
        for plot in shapely.get_parts(whole.buffer(-.7)):
            if plot.area < 40:
                continue
            c = np.array(shapely.minimum_rotated_rectangle(plot).exterior.coords)
            i = int(np.argmax(np.hypot(*(c[1:3] - c[:2]).T)))
            u = (c[i + 1] - c[i]) / math.dist(c[i], c[i + 1])
            v, o = np.array([-u[1], u[0]]), c.mean(axis=0)
            s, t = (c - o) @ u, (c - o) @ v
            a, b = np.meshgrid(np.arange(s.min() + 2.4, s.max() - 2, 4.5), np.arange(t.min() + 1.2, t.max() - .9, 2.75))
            if not a.size:
                continue                             # too narrow for a single row
            q = o + a[..., None] * u + b[..., None] * v
            shapely.prepare(plot)
            ok = np.all([shapely.contains_xy(plot, *np.moveaxis(q + e * 2.2 * u + f * v, -1, 0)) for e in (-1, 0, 1) for f in (-1, 1)], axis=0)
            luck = lambda m: (np.sin(q[..., 0] * 12.9898 * m + q[..., 1] * 78.233) * 43758.5453) % 1
            ok &= luck(1) > .05
            flat = q.reshape(-1, 2)
            away = np.array([[abs((stems.data[j] - p) @ u) > 2.6 or abs((stems.data[j] - p) @ v) > 1.35 for j in near] == [True] * len(near) for p, near in zip(flat, stems.query_ball_point(flat, 3.0))]).reshape(ok.shape)
            free = looked_up(levels.kind, area, flat).reshape(ok.shape) == G.GARDEN
            inside = (flat[:, 0] > area[0] + 3) & (flat[:, 0] < area[2] - 3) & (flat[:, 1] > area[1] + 3) & (flat[:, 1] < area[3] - 3)
            ok &= away & free & inside.reshape(ok.shape)
            shore = plot.boundary
            for j, i in zip(*np.nonzero(ok)):
                p = q[j, i]
                ends = [height(p + e * 2.0 * u) for e in (-1, 1)]
                if abs(ends[1] - ends[0]) > 1.4:
                    continue
                grand = luck(3)[j, i] < (.75 if shore.distance(Point(p)) < 2.4 else .28)
                kind = "graves_b" if grand else "graves_c" if luck(5)[j, i] < .4 else "graves"
                way = v if j % 2 else -v
                put(kind, p, way, 0, float(int(luck(7)[j, i] * 4)), z=sum(ends) / 2)
                count += 1
                k = [p - 2.2 * u - v, p + 2.2 * u - v, p + 2.2 * u + v, p - 2.2 * u + v]
                z = [ends[0], ends[1], ends[1], ends[0]]
                for m in range(4):
                    if m == 1 and i + 1 < ok.shape[1] and ok[j, i + 1] or m == 3 and i and ok[j, i - 1]:
                        continue                     # the next one stands there
                    n = (m + 1) % 4
                    walls.append([(*k[m], z[m] - .5), (*k[n], z[n] - .5), (*k[n], z[n] + 1.5), (*k[m], z[m] + 1.5)])
    return np.array(walls, float).reshape(-1, 4, 3), count


def modules(graves):
    """The places (4.4 x 2 m) of rows of tombs: (x, y, z, which way they look, luck) each."""
    g = np.array([row[:4] for row in graves], float)
    way = np.column_stack([np.cos(g[:, 3]), np.sin(g[:, 3])])
    row = np.column_stack([-way[:, 1], way[:, 0]]) * 2.2
    return shapely.polygons(np.stack([g[:, :2] + a * way + b * row for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], axis=1))


def without(walls, gone):
    """The walls around the tombs, but for those of the graves that a famous one took the place of."""
    if not len(gone) or not len(walls):
        return walls
    middle = shapely.points(walls[:, :2, :2].mean(axis=1))
    return walls[~shapely.intersects(shapely.union_all(modules(gone).tolist()).buffer(.05), middle)]


def ballast(F, kinds, r):
    """The beds of the railways: gravel wherever there are tracks, apart from the streets that cross them and their sidewalks."""
    r["ballast"] = Polygon()
    if not r.get("railways"):
        return F, kinds
    beds = shapely.union_all([l.buffer(14) for l, _ in r["railways"]]).buffer(-9)
    streets = shapely.union_all(F[np.isin(kinds, (G.STREET, G.BRIDGE))], grid_size=G.SNAP).buffer(5)
    decks = [LineString([a, b]).buffer(w / 2 + 3, cap_style="flat") for a, b, w, *_ in G.RAMPS]
    r["ballast"] = beds = shapely.set_precision(T.flat(beds.difference(shapely.union_all([streets, *decks]))).simplify(.2), G.SNAP)
    out, out_kinds = [], []
    mine = np.isin(kinds, (G.SIDEWALK, G.COURT, G.LANE)) & shapely.intersects(F, beds)
    for f, k in zip(F[mine], kinds[mine]):
        for g, kind in ((shapely.intersection(f, beds, grid_size=G.SNAP), G.PATH), (shapely.difference(f, beds, grid_size=G.SNAP), k)):
            for q in shapely.get_parts(T.flat(g)):
                if q.geom_type == "Polygon" and q.area > .05:
                    out.append(q)
                    out_kinds.append(kind)
    if not out:
        return F, kinds
    more = np.empty(len(out), dtype=object)
    more[:] = out
    return np.concatenate([F[~mine], more]), np.concatenate([kinds[~mine], out_kinds]).astype(kinds.dtype)


def lay_out(faces, kinds, r):
    """Cuts the parks out of the ground's faces: sidewalks, gravel and lawns. Fills r["parks"] for the rest of this file."""
    F, kinds = ballast(np.array(faces, dtype=object), np.asarray(kinds), r)
    frame = shapely.box(*r["area"])
    trails, tracks = register("troncon_de_route", "Sentier", frame), register("troncon_de_route", ("Route empierrée", "Chemin"), frame)
    out, out_kinds, gone, laid = [], [], np.zeros(len(F), bool), {}
    r["tinted"] = []                           # [(outline, tint)] of gravel with a colour of its own

    def put(g, kind):
        got = []
        for q in shapely.get_parts(shapely.get_parts(g)):
            if q.geom_type == "Polygon" and q.area > 0.05:
                out.append(q)
                out_kinds.append(kind)
                got.append(q)
        return got
    for name, outline in G.GARDENS.items():
        park, outline = PARKS.get(name, SMALL), Polygon(outline)
        low = name == "vert_galant"
        mine = np.flatnonzero((kinds == (G.QUAY if low else G.GARDEN)) & shapely.intersects(F, outline))
        if name in ("Esplanade Gaston Monnerville", "Champ de Mars") or name in G.woods.GARDENS:       # The whole of the Luxembourg touches its northern edge, the parade ground the Champ-de-Mars, and the zoo lies in the Bois de Vincennes.
            mine = mine[~gone[mine]]
        if name == "zoo" or name in G.ISLES:       # and not the strips of the wood that touch its fence from outside, nor the garden beside an island
            mine = mine[shapely.area(shapely.intersection(F[mine], outline)) > .5 * shapely.area(F[mine])]
        if low:
            mine = mine[shapely.area(F[mine]) > 200]
        if not len(mine):
            continue
        # With the frames of flower beds, which the survey draws as low walls and slabs.
        near = np.flatnonzero(shapely.dwithin(F, outline, 25))
        touching = near[np.isin(kinds[near], (G.SIDEWALK,)) & (2 * shapely.area(F[near]) / shapely.length(F[near]) < 1.2)]
        around = shapely.union_all(F[mine]).buffer(.03)
        mine = np.concatenate([mine, touching[shapely.length(shapely.intersection(shapely.boundary(F[touching]), around)) > .6 * shapely.length(F[touching])]])
        street = shapely.union_all(F[near][np.isin(kinds[near], (G.STREET, G.BRIDGE))], grid_size=G.SNAP)
        whole = shapely.union_all(F[mine], grid_size=G.SNAP)
        lines = [l for l in trails if l.intersects(whole) and not park.own] + [LineString(w) for w in park.ways]
        if name == "Square Louise Michel":
            # The register distinguishes the flights of steps from the paths between them.
            lines += register("troncon_de_route", "Escalier", whole)
        gravel = [l.buffer(park.way / 2, cap_style="flat") for l in lines] + [Polygon(g) for g in park.gravel]
        if name not in PARKS and not street.is_empty and not any(l.crosses(outline.exterior) for l in lines):
            lines.append(a_way_in(outline, street))
            gravel += [lines[-1].buffer(park.way / 2, cap_style="flat"), Point(lines[-1].coords[0]).buffer(.2 * math.sqrt(outline.area))]
        avenues = []
        if park.avenues:
            # Its bridges are no paths on the ground.
            above = [l for l, p in register("troncon_de_route", "Sentier", whole, True) if p["position_par_rapport_au_sol"] != "0"]
            lines = [l for l in lines if not any(l.equals(q) for q in above)] + register("troncon_de_route", "Escalier", whole)
            avenues = [(l, (p["largeur_de_chaussee"] or 4.5) / 2 + .3) for l, p in register("troncon_de_route", ("Route", "Chemin"), whole, True) if p["acces_vehicule_leger"] != "Libre" and l.within(outline.buffer(3))]
            gravel = [l.buffer(park.way / 2) for l in lines] + [l.buffer(w) for l, w in avenues]
        if park.tracks:
            alleys = [l for l in tracks if l.intersects(whole)]
            gravel += [l.buffer(park.tracks / 2) for l in alleys]
            if park.rail:                      # Open the gates where gravel avenues meet the street too.
                lines += alleys
        gravel = shapely.union_all(gravel).difference(shapely.union_all([Polygon(g) for g in park.lawn]))
        # Gates: no wall stands across a path.
        for k in near[(kinds[near] == G.WALL) & shapely.intersects(F[near], gravel) & shapely.dwithin(F[near], whole, .05)]:
            opened = T.flat(shapely.intersection(F[k], crossings(lines, F[k].buffer(.2), park.way / 2).union(crossings([l for l, _ in avenues], F[k].buffer(.2), 3.0)), grid_size=G.SNAP))
            if opened.area > .1:
                gone[k] = True
                put(opened, G.PATH)
                put(shapely.difference(F[k], opened, grid_size=G.SNAP), G.WALL)
        walk = T.flat(shapely.intersection(whole, shapely.union_all([street.buffer(park.walk) if park.walk else Polygon(), *[Polygon(g) for g in park.paved]]), grid_size=G.SNAP))
        if park.line:
            cut = LineString(park.line).buffer(.12, cap_style="flat")
            parts = shapely.get_parts(T.flat(shapely.difference(whole, cut, grid_size=G.SNAP)))
            by_street = (shapely.area(shapely.intersection(parts, street.buffer(.5))) > .5) & (shapely.area(parts) < 4000)
            walk = T.flat(shapely.union_all([walk, shapely.intersection(whole, cut), *parts[by_street | (shapely.area(parts) < 12)]], grid_size=G.SNAP))
        court = T.flat(shapely.intersection(whole, shapely.union_all([Polygon(g) for g in park.court]), grid_size=G.SNAP))
        inside = T.flat(shapely.difference(whole, shapely.union_all([walk, court]), grid_size=G.SNAP))
        lawn = T.flat(shapely.difference(inside, gravel, grid_size=G.SNAP))
        lawn = T.flat(shapely.intersection(lawn.buffer(-.5).buffer(.5), lawn, grid_size=G.SNAP))       # no slivers
        gravel = T.flat(shapely.difference(inside, lawn, grid_size=G.SNAP))
        if park.yard:
            lawn = T.flat(shapely.intersection(inside, shapely.union_all([Polygon(g) for g in park.lawn]), grid_size=G.SNAP))
            gravel, court = Polygon(), T.flat(shapely.difference(inside, lawn, grid_size=G.SNAP))
        if name in (*G.woods.GARDENS, *G.woods.SPORT):             # tennis courts, running tracks and the like
            sports = [(g, tint) for g, tint in G.woods.grounds() if g.intersects(whole)]
            r["tinted"] += sports
            ground = T.flat(shapely.intersection(inside, shapely.union_all([g for g, _ in sports]), grid_size=G.SNAP))
            lawn, gravel = (T.flat(shapely.difference(g, ground, grid_size=G.SNAP)) for g in (lawn, gravel))
            put(ground, G.PATH)
            if park.yard:
                court = T.flat(shapely.difference(inside, shapely.union_all([lawn, ground]), grid_size=G.SNAP))
        gone[mine] = True
        put(walk, G.SIDEWALK), put(court, G.COURT), put(gravel, G.PATH), put(lawn, G.LAWN if low else G.GARDEN)
        if name == "zoo":                          # its enclosures are holes in the lawn
            r["tinted"] += zoo.TINTED
            lawn = T.flat(shapely.difference(lawn, zoo.taken(), grid_size=G.SNAP))
        laid[name] = dict(inside=inside, lawn=lawn, gravel=gravel, walk=walk, lines=lines, whole=whole, avenues=avenues)
    r["cemeteries"] = []
    # All of a kind at once: a face can only be laid out once, and in Pantin a single one lies around several cemeteries.
    alike = {}
    for g, p in register("cimetiere", "Civil", frame, True):
        if p["toponyme"] in CEMETERIES:
            alike.setdefault(CEMETERIES[p["toponyme"]], []).append(g)
    for how, all_ in alike.items():
        left = cemetery(how, shapely.union_all(all_, grid_size=G.SNAP), F, kinds, gone, put, r)
        if left:                     # There may be gardens in it: the convent of Picpus lay bare around its little cemetery.
            more = np.empty(len(left), dtype=object)
            more[:] = [g for g, _ in left]
            F, kinds, gone = np.concatenate([F, more]), np.concatenate([kinds, [k for _, k in left]]).astype(kinds.dtype), np.concatenate([gone, np.zeros(len(left), bool)])
    # The gardens behind the houses: lawn, with a gravel path along the edge. Not in the squares, and not in the old part, where all is drawn by hand.
    squares = [g for g, p in register("zone_d_activite_ou_d_interet", "Espace public", frame, True) if p["nature_detaillee"] in ("Place", "Esplanade", "Parvis", "Carrefour", "Rond-point", "Promenade", "Terrasse")
        and p["toponyme"] not in north_east.OTHER_GARDENS + south.OTHER_GARDENS + outer_towns.OTHER_GARDENS]
    away = shapely.union_all([OLD_PART, *G.SCRUBBED, *G.PAVED, *(Polygon(g) for g in PARKS["yards"].court), *(g.buffer(4) for g in squares), *(Polygon(g).buffer(2) for g in G.GARDENS.values())]).union(shapely.union_all(F[np.isin(kinds, (G.STREET, G.BRIDGE))], grid_size=G.SNAP).buffer(13)).difference(G.WASTE)
    away = away.union(r["ballast"])
    open_ = np.isin(kinds, (G.SIDEWALK, G.COURT)) & ~gone
    yards = shapely.union_all(F[open_], grid_size=G.SNAP).difference(away)
    # Hospitals and blocks of flats among trees: their drives make one single lane of all the ground around them. Garden is what has trees, between the drives.
    # Only what stands near counts, so that two sheets agree.
    estates = (kinds == G.LANE) & ~gone & (shapely.area(F) > 4000)
    if estates.any():
        woods = shapely.union_all([g.buffer(14) for g in register("zone_de_vegetation", ("Bois", "For", "Haie"), frame)]).buffer(-4)
        woods = woods.union(shapely.union_all(north_east.MEADOWS + south.MEADOWS + outer_towns.MEADOWS))
        drives = shapely.union_all([l.buffer(1.7 if p["nature"] in ("Sentier", "Escalier") else (p["largeur_de_chaussee"] or 4) / 2 + 1) for l, p, _ in r["lanes"]])
        open_ |= estates
        yards = yards.union(shapely.union_all(F[estates], grid_size=G.SNAP).intersection(woods).difference(shapely.union_all([away, drives, *G.COBBLED])))
    yards = yards.buffer(-5).buffer(5)
    yards = shapely.set_precision(shapely.union_all([g.simplify(.3) for g in shapely.get_parts(yards) if g.area > 500]), G.SNAP)
    if not yards.is_empty:
        bare, lawns = (shapely.union_all([Polygon(g) for g in v]) for v in (PARKS["yards"].gravel, PARKS["yards"].lawn))
        green = shapely.set_precision(T.flat(yards.buffer(-2.2).difference(bare.difference(lawns))), G.SNAP)
        path = shapely.difference(yards, green, grid_size=G.SNAP)
        lawn, gravel = [], []
        for k in np.flatnonzero(open_ & shapely.intersects(F, yards)):
            gone[k] = True
            put(shapely.difference(F[k], yards, grid_size=G.SNAP), kinds[k])
            lawn += put(shapely.intersection(F[k], green, grid_size=G.SNAP), G.GARDEN)
            gravel += put(shapely.intersection(F[k], path, grid_size=G.SNAP), G.PATH)
        laid["yards"] = dict(inside=yards, lawn=shapely.union_all(lawn), gravel=shapely.union_all(gravel), walk=Polygon(), lines=[], whole=yards)
    W = np.array([f for f, k in zip([*F[~gone], *out], [*kinds[~gone], *out_kinds]) if k == G.WALL], dtype=object)
    for name, v in laid.items():
        # Low walls between the inside and the sidewalk: railings stand on them.
        edge = shapely.boundary(v["inside"]).buffer(.05)
        park = PARKS.get(name, SMALL)
        low = W[shapely.intersects(W, edge)] if park.rail else W[:0]
        v["base"] = base = shapely.union_all(low[shapely.dwithin(low, v["walk"], .05)], grid_size=G.SNAP)
        # Railings: where the inside meets the sidewalk, or a low wall along it. Gates where paths come out.
        v["fence"] = Polygon()
        if park.rail:
            gates = crossings(v["lines"], shapely.boundary(v["inside"]).buffer(.3), park.way / 2 + .1).union(park.gates)
            if park.avenues:
                gates = gates.union(crossings([l for l, _ in v["avenues"]], shapely.boundary(v["inside"]).buffer(.3), 3.2))
            line = shapely.boundary(v["inside"])
            v["fence"] = (line.intersection(shapely.union_all([v["walk"], base]).buffer(.06)) if park.walk else line.intersection(frame.buffer(-3))).difference(gates)
            if name not in PARKS or name in ("Jardin des Plantes", "Parc Monceau", "Square Louise Michel", "Square des Batignolles", G.HILLS):
                near = F[shapely.dwithin(F, v["inside"], 1.0) & (kinds == G.HOUSE)]
                v["fence"] = v["fence"].difference(shapely.union_all(near).buffer(.8))
            v["fence"] = v["fence"].difference(passages.ways_through())
    r["parks"] = laid
    r["pools"] = [p for g in register("surface_hydrographique", "R", frame) for p in shapely.get_parts(g)
        if any(p.intersection(v["whole"]).area > .5 * p.area for n, v in laid.items() if n not in ("viviani", "zoo", "napoleon_west", "napoleon_east"))]      # Viviani's is from 1995, those by the pyramid from 1988, the zoo has its own
    if "Square Louis XIII" in laid:
        r["pools"] += [Point(c).buffer(3.6, quad_segs=8) for c in BASINS]
    if "Square Louise Michel" in laid:
        # The curved basin sits at the foot of the retaining wall, below the upper promenade.
        r["pools"].append(Polygon(WILLETTE((24, 166), (24, 163), (32, 162), (40, 162), (50, 164), (50, 167), (40, 166), (32, 165))))
    return list(F[~gone]) + out, np.concatenate([kinds[~gone], np.array(out_kinds, int)])


# --- Trees ----------------------------------------------------------------------------------------

def looked_up(raster, area, xy):
    c = np.clip(((xy[:, 0] - area[0]) * 2).astype(int), 0, raster.shape[1] - 1)
    r = np.clip(((area[3] - xy[:, 1]) * 2).astype(int), 0, raster.shape[0] - 1)
    return raster[r, c]


def crowns(h, area, allowed, least=3.2, apart=.16):
    """The tops of the trees in the laser scan: x, y, height. h: height of what stands on the ground, 50 cm per pixel. apart: how far, with their height."""
    s = ndimage.gaussian_filter(h, 1.6)
    top = (s == ndimage.maximum_filter(s, 9)) & (s > least) & allowed
    j, i = np.nonzero(top)
    order = np.argsort(-s[j, i])
    j, i = j[order], i[order]
    q = np.column_stack([area[0] + (i + .5) / 2, area[3] - (j + .5) / 2])
    z = s[j, i]
    tree, gone, keep = cKDTree(q), np.zeros(len(q), bool), []
    for a in range(len(q)):
        if not gone[a]:
            keep.append(a)
            gone[tree.query_ball_point(q[a], 1.6 + apart * z[a])] = True
    return np.column_stack([q[keep], z[keep]])


def sizes(q, tall):
    """The kind of each tree, and the half width of its crown: big ones leave room for their neighbours."""
    d = cKDTree(q).query(q, k=3)[0][:, 1:].mean(axis=1) if len(q) > 2 else np.full(len(q), 9.0)
    luck = (np.sin(q[:, 0] * 12.9898 + q[:, 1] * 78.233) * 43758.5453) % 1
    kind = np.where(tall < 8.3, SLENDER, np.where(tall < 11.5 + 2.5 * luck, ROUND, PLANE))
    wide = np.array([WIDE[k] for k in range(3)])[kind] * tall / np.array([TALL[k] for k in range(3)])[kind]
    return kind, np.clip(np.minimum(wide, d * .62), wide * .62, wide * 1.1)


# Building sites around the cathedral while it was scanned: huts, tents, scaffolding and cranes.
SITES = [[(652226, 6861640), (652258, 6861600), (652262, 6861588), (652244, 6861606), (652224, 6861612)], [(652244, 6861626), (652262, 6861608), (652244, 6861598), (652232, 6861606)],
    [(652288, 6861605), (652326, 6861590), (652345, 6861592), (652362, 6861570), (652345, 6861562), (652300, 6861568)], [(652366, 6861608), (652440, 6861582), (652432, 6861562), (652374, 6861582), (652364, 6861585)],
    [(652366, 6861545), (652408, 6861530), (652404, 6861518), (652362, 6861530)], [(652310, 6861566), (652345, 6861552), (652340, 6861540), (652306, 6861552)]]


REPLANTED = former.AREA.union(branly.WHOLE)               # no tree of today: these places have trees of their own


@functools.cache
def pitches():
    """Some courts and pitches of 1984 were given up since, and trees and shrubs grow there."""
    return shapely.union_all([Polygon(g.exterior).buffer(1.0) for g, tint in G.woods.grounds() if tint in (G.woods.CLAY, G.woods.TRACK)])


def napoleon_trees():
    """Those around the two gardens of the Cour Napoleon, which made way for the pyramid: x, y, how tall."""
    return np.array([(x + r * math.cos(a), y + r * math.sin(a), 11.0 + (i * 7 % 5) * .7) for x, y, r in ((651237.9, 6862548.6, 23.6), (651312.2, 6862520.1, 24.8))
        for i, a in enumerate(np.radians([24.5 + 90 * k + d for k in range(4) for d in (17, 36, 55, 73)]))])


def trees(r, levels, log):
    """Every tree: x, y, height of its foot (the export gives it the ground's), how tall it is, half width of the crown, kind."""
    area = r["area"]
    h = np.nan_to_num(sources.heights("MNH", area)).clip(0, 40).astype(np.float32)
    kind_at = levels.kind
    survey = np.array([q[0][:2] for q, _ in r["survey"].get("Arbre", [])], float).reshape(-1, 2)              # none in the middle of a wood
    survey = survey[(survey[:, 0] > area[0]) & (survey[:, 0] < area[2]) & (survey[:, 1] > area[1]) & (survey[:, 1] < area[3])]
    kind = looked_up(kind_at, area, survey)
    survey = survey[~np.isin(kind, (G.HOUSE, G.WATER, G.STREET, G.BRIDGE)) & ~shapely.contains_xy(REPLANTED, *survey.T)]
    twice = cKDTree(survey).query_pairs(1.0, output_type="ndarray")          # the survey has some trees twice
    survey = np.delete(survey, np.unique(twice[:, 1]), axis=0)
    # A street tree is as tall as the scan sees it, away from the houses. Those planted since stand in for older ones.
    free = np.where(ndimage.binary_dilation(kind_at == G.HOUSE, iterations=2), 0, h)
    tall = looked_up(ndimage.maximum_filter(ndimage.gaussian_filter(free, 1.2), 7), area, survey)
    near = cKDTree(survey).query(survey, k=min(12, len(survey)))[1] if len(survey) > 1 else np.zeros((len(survey), 1), int)
    usual = np.median(np.where(tall[near] > 4, tall[near], np.nan_to_num(np.nanmedian(np.where(tall > 4, tall, np.nan)))), axis=1)
    tall = np.where(tall < np.maximum(4.0, usual * .55), usual * .85, tall)
    tall = np.clip(tall, 5.0, 21.0)
    # Parks and courtyards: what the scan shows.
    wood = register("zone_de_vegetation", ("Bois", "For", "Haie"), shapely.box(*area))
    wood = G.paint(np.array([p for g in wood for p in shapely.get_parts(g.buffer(1.5))], dtype=object), range(sum(shapely.get_num_geometries(g.buffer(1.5)) for g in wood)), area) >= 0
    open_ = np.isin(kind_at, (G.GARDEN, G.PATH, G.LAWN)) | (kind_at == G.COURT) & wood
    open_ &= ~ndimage.binary_dilation(kind_at == G.HOUSE, iterations=4)
    # Every tree of a wood would be too many. The big ones stand for those around them.
    deep = G.paint(np.array([Polygon(g) for g in G.woods.GARDENS.values()], dtype=object), range(len(G.woods.GARDENS)), area) >= 0
    found = np.concatenate([crowns(h, area, open_ & ~deep), crowns(h, area, open_ & deep, 4.5, .42)])
    sites = shapely.union_all([Polygon(s).buffer(0) for s in SITES]).union(REPLANTED)
    found = found[~shapely.contains_xy(sites, found[:, 0], found[:, 1])]
    found = found[cKDTree(survey).query(found[:, :2])[0] > np.maximum(3.0, found[:, 2] * .2)]
    q = np.concatenate([survey, found[:, :2]])
    tall = np.concatenate([tall, np.clip(found[:, 2] * 1.04, 3.2, 24.0)])
    # Of the zoo's trees of today only the tall ones are old enough, where nothing stood in 1983.
    young = shapely.contains_xy(zoo.WHOLE, *q.T) & ((tall < 13) | shapely.contains_xy(zoo.taken(), *q.T))
    q, tall = q[~young], tall[~young]
    survey = survey[~young[:len(survey)]]
    old = np.concatenate([former.trees(), zoo.trees(), napoleon_trees(), branly.trees()])
    old = old[shapely.contains_xy(shapely.box(*area), *old[:, :2].T)]
    q, tall = np.concatenate([q, old[:, :2]]), np.concatenate([tall, old[:, 2]])
    pools = shapely.union_all(r["pools"]).buffer(1.0)
    paths = shapely.union_all([l.buffer(1.2) for v in r["parks"].values() for l in v["lines"]] + [l.buffer(w - .2) for v in r["parks"].values() for l, w in v.get("avenues", ())])       # room to walk
    if "cemetery_paths" in r:
        paths = paths.union(r["cemetery_paths"])
    ok = ~shapely.contains_xy(pools.union(pitches()), *q.T)
    ok[len(survey):] &= ~shapely.contains_xy(paths, *q[len(survey):].T)
    q, tall = q[ok], tall[ok]
    kind = looked_up(kind_at, area, q)
    z = levels.at(np.where(np.isin(kind, (G.QUAY, G.LAWN)), T.LOW, T.UPPER), q[:, 0], q[:, 1]) + T.STEP / 2
    shape, wide = sizes(q, tall)
    log("  %d trees: %d in the streets, %d found in parks and courts; %d slender, %d round, %d plane trees" % (len(q), len(survey), len(found), *np.bincount(shape, minlength=3)))
    return np.column_stack([q, z, tall, wide, shape])


# --- What stands on the ground --------------------------------------------------------------------

def spread(shape, gap, rng):
    """Places at least `gap` apart, all over a shape."""
    if shape.is_empty:
        return np.zeros((0, 2))
    x0, y0, x1, y1 = shape.bounds
    i, j = np.meshgrid(np.arange(int((x1 - x0) / gap) + 1), np.arange(int((y1 - y0) / gap / .87) + 1))
    q = np.column_stack([(x0 + (i + j % 2 * .5) * gap).ravel(), (y0 + j * gap * .87).ravel()]) + rng.uniform(-.2, .2, (i.size, 2)) * gap
    return q[shapely.contains_xy(shape, *q.T)]


def along(line, gap):
    n = max(int(line.length / gap), 1)
    return shapely.get_coordinates(shapely.line_interpolate_point(line, (np.arange(n) + .5) * line.length / n))


def furnish(r, levels, planted, put, height, log):
    """Shrubs, flowers and benches in the parks. Returns their railings: a, b (x, y, height of the foot), height."""
    area, rng = r["area"], np.random.default_rng(1984)
    h = np.nan_to_num(sources.heights("MNH", area))
    stems = cKDTree(planted[:, :2])
    pools = shapely.union_all(r["pools"])
    rails, count = [], {"shrub": 0, "flowers": 0, "bench": 0}

    def plant(what, q, size):
        put(what, q, (math.cos(size * 99), math.sin(size * 99)), 0.0, float(rng.integers(0, 6)), size)
        count[what] += 1
    for name, v in r["parks"].items():
        park = PARKS.get(name, SMALL)
        beds = [LineString(b) for b in park.beds]
        lawn = v["lawn"].difference(pools.buffer(.8).union(pitches())).difference(shapely.union_all(beds).buffer(.8) if beds else Polygon())
        fence = v["fence"]
        if park.rail:
            middle = v["base"].buffer(-.1)
            for l in shapely.get_parts(shapely.line_merge(fence)):
                if l.geom_type != "LineString" or l.length < .8:
                    continue
                foot = []
                for q in shapely.get_coordinates(shapely.segmentize(l.simplify(.12), 6.0)):
                    on_wall = not middle.is_empty and middle.distance(Point(q)) < .4
                    if on_wall:
                        q = np.array(shapely.shortest_line(middle, Point(q)).coords[0])
                    foot.append((q, height(q) + (T.BASE if on_wall else 0), park.rail - (T.BASE if on_wall else 0)))
                rails += [(*a, za, *b, zb, min(ha, hb)) for (a, za, ha), (b, zb, hb) in zip(foot[:-1], foot[1:]) if math.dist(a, b) > .05]
            # A hedge behind them.
            for l in shapely.get_parts(shapely.line_merge(fence.buffer(1.0, cap_style="flat").boundary.intersection(lawn))):
                if l.geom_type == "LineString" and l.length > 1:
                    for q in along(l, 1.0):
                        plant("shrub", q, rng.uniform(1.0, 1.35))
        # Shrubs where the scan has something low, and here and there under the trees.
        inner = lawn.buffer(-.9).difference(fence.buffer(2.0) if park.rail else Polygon())
        q = spread(inner, 1.35, rng)
        if len(q):
            up = looked_up(h, area, q)
            wild = name in ("notre_dame", "viviani", "cluny", "saint_jacques", "luxembourg", "laurent_prache", "desruelles", "halles", "Parc Monceau") or name not in PARKS
            clump = np.sin(q[:, 0] * .43 + 1.3 * np.sin(q[:, 1] * .31)) * np.sin(q[:, 1] * .39 + 1.1 * np.sin(q[:, 0] * .27)) > .72
            away = stems.query(q)[0] > .7
            s = away & ((up > .5) & (up < 3.0) & (rng.random(len(q)) < .8) | wild & clump & (up > 4))
            if park.own:                      # the scan has today's
                s, up = away & clump & (rng.random(len(q)) < .5), np.full(len(q), 9.0)
            for p, t in zip(q[s], up[s]):
                plant("shrub", p, np.clip(t, .8, 1.9) if t < 3 else rng.uniform(.8, 1.4))
        for b in beds:
            for q in along(b, .48):
                plant("flowers", q, rng.uniform(.85, 1.2))
        # Benches beside the paths, facing them.
        green = v["lawn"].buffer(-.3)
        for l, half in [*((l, park.way / 2) for l in v["lines"]), *v.get("avenues", ())]:
            for n, u in enumerate(np.arange(6, l.length - 4, 11)):
                a, b = (np.array(l.interpolate(u + e).coords[0][:2]) for e in (-.5, .5))
                side = np.array([-(b - a)[1], (b - a)[0]]) / max(math.dist(a, b), 1e-6) * (1 if n % 2 else -1)
                q = (a + b) / 2 + side * (half - .05 + .45)
                if v["gravel"].contains(Point((a + b) / 2)) and green.contains(Point(q + side * .3)) and stems.query(q)[0] > 1.3 and not pools.buffer(2).contains(Point(q)):
                    put("bench", q, -side, 1.2)
                    count["bench"] += 1
    r["tombs"], n = tombs(r, levels, stems, put, height)
    log("  parks: %d shrubs, %d flowers, %d benches, %.0f m of railings, %d rows of tombs" % (count["shrub"], count["flowers"], count["bench"], sum(math.dist(q[:2], q[3:5]) for q in rails), n))
    return np.array(rails, float).reshape(-1, 7)
