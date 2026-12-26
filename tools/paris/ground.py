"""First step of bake.py: the ground as closed surfaces, from the survey's lines.

Curbs, walls, quays and house outlines are cut at their crossings and closed into faces. Each face
then gets a kind (street, sidewalk, bridge, garden...). Coordinates are Lambert 93.
"""
import math
import os
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import shapely
from scipy import ndimage
from scipy.interpolate import griddata
from scipy.spatial import cKDTree
from shapely import STRtree
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import polygonize, split

import former
import sources

STREET, SIDEWALK, COURT, GARDEN, QUAY, WALL, WATER, BRIDGE, BRIDGE_WALK, CURB, GUTTER, LANE, PATH, LAWN = range(14)     # LAWN: grass down by the river
HOUSE = -2                 # a building stands on this face
RIVER = 27.0               # level of the Seine (m above the sea)
LOW_QUAY = RIVER + 3.3     # The low quays are at 28 to 29.5 m; some of the streets above them go down to 30.5.
SNAP = 0.01                # all points lie on this grid (m)


# Put up since 1984: a hut of the works on Notre-Dame, the pyramids in the Louvre's court, pavilions in the garden of Les Halles,
# a hall in the court of the Luxembourg.
LATER = {"BATIMENT" + n for n in ("0000002496152967", "0000002496153230", "0000000245184969", "0000000253248239", "0000000253248246", "0000000253248248",
    "0000000000161046", "0000000000161047", "0000000000161050", "0000000000161052", "0000002496153273", "0000002496153264", "0000002496153218",
    # The museum on the Quai Branly, and a hall at the tower.
    "0000000241925528", "0000000241925489", "0000000223272047", "0000000223272048", "0000000327844126", "0000000241925166", "0000000000162704",
    # The tower and the arch: towers.py builds them, and the ground goes on below.
    "0000000000162158", "0000000000162159", "0000000000162160", "0000000000162164", "0000000000162699", "0000000000157326",
    # The glass pavilion on the new pedestrian plaza at République.
    "0000000356564055",
    # The hotel and roof garden over the tracks at the Gare de l'Est.
    "0000002496153750",
    # The glass dome of 2003 over the way down to the metro before the Gare Saint-Lazare, and a kiosk beside it.
    "0000000316908475", "0000002496154689",
    # The elevated stations on line 6 with their stairs, and those on line 2. They stand on columns above the street.
    *("%016d" % n for n in (162710, 162713, 163895, 165212, 165797, 165834, 166464, 170098, 170894, 171566, 171689, 171692, 171693, 172282, 241908381, 241908382, 240742996, 240742997, 240742998, 240743000,
        241912692, 241912730, 241912739, 241916201, 241916202, 241916471, 241916487, 241921198, 241921292, 241922741, 241923946, 253237190)),
    "0000000000153606", "0000000054036085", "0000000245175510", "0000000227879916", "0000000000154031")}
# The same in the east, by their numbers alone: from, to.
LATER |= {"BATIMENT%016d" % n for a, b in (
    # The Opéra Bastille. The station of the line to Vincennes stood there until 1984 (monuments_east.py builds it).
    (348734558, 348734562), (240742030, 240742049), (240741946, 240741951), (240741953, 240741954), (240741958, 240741960), (240742222, 240742222), (240742028, 240742028),
    (240742020, 240742022), (2496152857, 2496152857), (164895, 164895), (2496152818, 2496152818), (2496152821, 2496152821), (2496152902, 2496152902),
    # The viaduct of that line: monuments_east.py builds it, and the ground goes on below. The police building over Avenue Daumesnil.
    (240742120, 240742120), (240741799, 240741799), (240741753, 240741753), (240743532, 240743532), (240742404, 240742404), (240742402, 240742402), (240742514, 240742514),
    (240742809, 240742809), (240743047, 240743047), (167791, 167792), (2496152921, 2496152921),
    # The seat of the communists on Place du Colonel Fabien and the Rotonde de la Villette, for the same reason.
    (253250460, 253250460), (155751, 155751), (154008, 154008), (154011, 154011),
    # The glass hall of the Gare de Lyon, and the ministry of finance.
    (356564051, 356564051), (240743036, 240743036), (240743082, 240743082), (240743084, 240743085), (240743087, 240743090), (240743094, 240743094), (240743100, 240743100),
    (240742421, 240742421), (240742432, 240742441), (240742447, 240742451), (240743033, 240743033), (240743035, 240743035), (240743083, 240743083), (240743086, 240743086), (240743095, 240743095), (240742454, 240742454), (240742468, 240742468), (240743069, 240743069), (253244019, 253244019),
    # What was put up around the ministry and the Palais omnisports.
    (356563503, 356563503), (240742424, 240742424), (240742426, 240742426), (240742428, 240742428), (240742442, 240742443), (240742445, 240742446), (240743093, 240743093), (253244020, 253244020),
    # The new block beside Rue Gerty Archimède.
    (2011655088, 2011655088), (2011655097, 2011655097), (2011655112, 2011655112), (2011655114, 2011655114), (2011655123, 2011655123), (2011655150, 2011655151), (2011655159, 2011655160),
    (2011655162, 2011655162), (2011655172, 2011655172),
    # What spans a street: Rue Proudhon at Place Lachambeaudie, Rue Fernand Holweck, and the tower over Avenue Edison, which monuments_south.py builds.
    (240739691, 240739692), (241900093, 241900093), (241908051, 241908051),
    # The halls for music at La Villette.
    (240772000, 240772000), (240771655, 240771657), (240771659, 240771659), (240771892, 240771893), (356564653, 356564653), (240772007, 240772007), (240771845, 240771845)) for n in range(a, b + 1)}
FOUNTAIN = Point(651076.0, 6861409.4).buffer(11.4)          # on the Place Saint-Sulpice: palaces.py builds it, people walk around it


# --- The streets of 1984 where they were rebuilt since ---------------------------------------------
# Through the Louvre a straight road led from gate to gate; the roundabout came in 1993. The street between the Tuileries
# and the Louvre was level; today it dives into a tunnel.
A0, A1 = np.array([651099.5, 6862468.0]), np.array([651217.0, 6862697.0])          # the middle of the road through the Louvre
ALONG = (A1 - A0) / np.hypot(*(A1 - A0))
ACROSS = np.array([ALONG[1], -ALONG[0]])
L0, L1 = np.array([650992.8, 6862849.0]), np.array([650854.6, 6862520.7])          # Avenue du General Lemonnier
at_carrousel = lambda along, across: tuple(np.round(A0 + ALONG * along + ACROSS * across, 2))
at_lemonnier = lambda along, across: tuple(np.round(L0 + (L1 - L0) / np.hypot(*(L1 - L0)) * along + np.array([(L1 - L0)[1], -(L1 - L0)[0]]) / np.hypot(*(L1 - L0)) * across, 2))
END = float(np.hypot(*(A1 - A0)))
# The ways through the buildings: from, to, width.
PASSAGES = [((651080, 6862446.5), (651091, 6862475), 6.2), ((651089.5, 6862443), (651101.5, 6862472), 6.2), ((651101, 6862440), (651111.5, 6862469.5), 6.0),
    ((651200.8, 6862697), (651216.5, 6862729), 4.7), ((651208.5, 6862692.5), (651224, 6862724.5), 4.7), ((651216.5, 6862688.5), (651232, 6862720.5), 4.7), ((651225.5, 6862686), (651240, 6862717), 4.7)]
REBUILT = ("Place du Carrousel", "Avenue du Général Lemonnier", "Place de la Bastille")            # these streets of the register...
GATES = [[p[0], p[1]] for p in PASSAGES]
OURS = [                                                                  # ...are replaced with: name, points, lanes, width, both ways?
    ("Place du Carrousel", [(651219.9, 6862735.1), *GATES[3][::-1], at_carrousel(END - 45, -6.4)], 1, 4.5, False),
    ("Place du Carrousel", [(651232.6, 6862728.9), *GATES[5][::-1], at_carrousel(END - 45, -6.4)], 1, 4.5, False),
    ("Place du Carrousel", [at_carrousel(END - 45, -6.4), at_carrousel(45, -6.4)], 3, 10.0, False),
    ("Place du Carrousel", [at_carrousel(45, -6.4), *GATES[0][::-1], (651079.3, 6862440.9)], 1, 5.0, False),
    ("Place du Carrousel", [at_carrousel(45, -6.4), *GATES[1][::-1], (651088.9, 6862437.6)], 1, 5.0, False),
    ("Place du Carrousel", [(651100.3, 6862433.5), *GATES[2], at_carrousel(45, 6.4)], 1, 5.0, False),
    ("Place du Carrousel", [at_carrousel(45, 6.4), at_carrousel(END - 45, 6.4)], 2, 10.0, False),
    ("Place du Carrousel", [at_carrousel(END - 45, 6.4), *GATES[6], (651241.7, 6862724.4)], 1, 4.5, False),
    ("Avenue du Général Lemonnier", [tuple(L0), tuple(L1)], 2, 10.0, True)]
# There the survey does not count; the outlines of streets and sidewalks do.
SCRUBBED = [Polygon([at_carrousel(3, -40), at_carrousel(3, -16.5), at_carrousel(3, 16.5), at_carrousel(3, 60), at_carrousel(END / 2, 85), at_carrousel(END - 4, 17.5), at_carrousel(END - 2, -20), at_carrousel(END / 2, -45)]),
    Polygon([at_lemonnier(28, -13), at_lemonnier(344, -13), at_lemonnier(344, 13), at_lemonnier(28, 13)])]
PAVING = [Polygon([at_carrousel(3, -15.5), at_carrousel(3, 15.5), at_carrousel(30, 11.6), at_carrousel(END - 30, 11.6), at_carrousel(END - 2, 16.0), at_carrousel(END - 2, -16.5), at_carrousel(END - 30, -11.6), at_carrousel(30, -11.6)])
        .difference(Polygon([at_carrousel(38, -1.2), at_carrousel(38, 1.2), at_carrousel(END - 38, 1.2), at_carrousel(END - 38, -1.2)])),
    Polygon([at_lemonnier(28, -5.5), at_lemonnier(330, -5.5), at_lemonnier(345, -9), at_lemonnier(345, 9), at_lemonnier(330, 5.5), at_lemonnier(28, 5.5)])]
# Around the Arc de Triomphe, where the survey has the tunnel below it.
SCRUBBED.append(Point(648292.4, 6863980.6).buffer(82, 12))
PAVING.append(SCRUBBED[-1].difference(Point(648292.4, 6863980.6).buffer(45.5, 12)))
# Streets for cars in 1984 that are closed, and without curbs in the survey, today.
REOPENED = ("AV GUSTAVE EIFFEL", "AV OCTAVE GREARD", "AV SILVESTRE DE SACY", "PL DE LA REPUBLIQUE")
# The bridge and the crossroads on both sides of it.
PAVING += [Polygon([(648016.8, 6862492.2), (648001.4, 6862477.0), (647988.0, 6862484.1), (647980.5, 6862491.8), (648002.2, 6862513.1), (648009.7, 6862505.5)]),
    Polygon([(648123.5, 6862383.7), (648108.2, 6862368.8), (648113.5, 6862362.0), (648119.6, 6862353.8), (648123.2, 6862346.0), (648125.2, 6862339.5), (648126.0, 6862334.0),
        (648164.0, 6862372.5), (648151.0, 6862368.0), (648141.0, 6862370.3), (648132.0, 6862375.6)]),
    # Below the metro's viaduct, from one roadway of the Pont de Bir-Hakeim to the other.
    Polygon([(647648.8, 6862078.0), (647666.0, 6862089.2), (647669.8, 6862083.3), (647652.6, 6862072.1)])]
WIDTHS = {"PONT DE LA CONCORDE": (3, 9.0)}                               # where the register is wrong: lanes, width of a roadway


# Place de la République before pedestrianisation. Traffic ran anticlockwise around the two
# gardens, with a second, smaller circuit around the statue between Rue du Temple and its faubourg.
REPUBLIQUE = (653332.5, 6863240.9)
TEMPLE, FAUBOURG = (653298.7, 6863223.1), (653370.8, 6863267.1)


def at_republique(u, v):
    """Along the square towards Boulevard Voltaire, and across it towards the barracks."""
    x, y = REPUBLIQUE
    return x + .740 * u + .673 * v, y - .673 * u + .740 * v


def round_statue(begin, end, radius=21.0):
    """Join the two straight approaches to the circle on their tangents."""
    x, y = REPUBLIQUE

    def tangent(p, side):
        return math.atan2(p[1] - y, p[0] - x) + side * math.acos(radius / math.dist(p, REPUBLIQUE))
    start = tangent(begin, 1)
    sweep = (tangent(end, -1) - start) % math.tau
    arc = [(x + radius * math.cos(a), y + radius * math.sin(a)) for a in np.linspace(start, start + sweep, 17)]
    return [begin, *arc, end]


OURS += [("Place de la République", round_statue(a, b), 3, 10.0, False) for a, b in ((TEMPLE, FAUBOURG), (FAUBOURG, TEMPLE))]
SCRUBBED.append(Polygon([at_republique(u, v) for u, v in ((-106, -36), (117, -36), (117, 47), (-106, 47))]))

# Place de la Bastille before 2020, when the paving around the column was joined to the port: the traffic runs all around it, anticlockwise.
COLUMN = (653708.7, 6861643.0)
bastille = lambda *q: [(652000 + x, 6861800 - z) for x, z in q]


def round_column(begin, end, n=9):
    """The arc between two places, anticlockwise."""
    (a, r), (b, s) = [(math.atan2(y - COLUMN[1], x - COLUMN[0]), math.dist((x, y), COLUMN)) for x, y in (begin, end)]
    t = np.linspace(0, 1, n)
    return [begin, *((COLUMN[0] + (r + (s - r) * u) * math.cos(a + (b - a) % math.tau * u), COLUMN[1] + (r + (s - r) * u) * math.sin(a + (b - a) % math.tau * u)) for u in t[1:-1]), end]


# In the west Boulevard Henri IV comes in and Boulevard Bourdon goes out, in the east Rue de Lyon comes in.
_west, _henri, _in, _lyon, _east = bastille((1666.5, 157.2), (1656.4, 182.3), (1678.7, 189.0), (1742.0, 187.0), (1753.9, 150.6))
OURS += [("Place de la Bastille", line, lanes, width, False) for line, lanes, width in (
    (round_column(_west, _in, 5), 4, 14.0), (round_column(_in, _lyon), 4, 14.0), ([_lyon, *bastille((1748.9, 165.4)), _east], 4, 14.0),
    ([_east, *bastille((1754.1, 143.3), (1754.0, 140.5))], 4, 14.0), (bastille((1754.0, 140.5), (1753.4, 138.3), (1750.8, 132.4), (1746.5, 125.0), (1743.7, 121.2)), 4, 14.0),
    (bastille((1743.7, 121.2), (1738.7, 117.5), (1735.8, 115.5), (1732.3, 113.9), (1729.6, 113.2), (1715.9, 110.1), (1702.6, 109.4)), 4, 14.0),
    (bastille((1702.6, 109.4), (1698.9, 110.3), (1693.0, 112.4), (1687.7, 115.2), (1683.0, 118.5), (1679.6, 121.6), (1676.6, 125.4), (1674.4, 129.3), (1672.0, 135.4), (1668.9, 145.8)), 4, 14.0),
    ([*bastille((1668.9, 145.8)), _west], 4, 14.0), ([_west, *bastille((1663.8, 165.8), (1661.9, 170.2)), _henri], 2, 8.0), ([_henri, _in], 3, 10.0),
    (bastille((1741.8, 272.1), (1734.6, 248.1), (1731.9, 238.3), (1731.0, 234.4), (1730.6, 229.2), (1731.0, 222.6), (1731.8, 218.3)) + [_lyon], 4, 12.0),
    (bastille((1754.0, 140.5), (1775.8, 141.2)), 3, 9.0), (bastille((1775.8, 141.2), (1781.4, 140.9), (1786.3, 141.3), (1791.2, 142.1)), 3, 9.0))]
# The forecourt of the port between its two curbs, cut off at the outer edge of the circle; and the refuges that stand in our lanes.
_port = Polygon(bastille((1683.4, 142.6), (1673.9, 172.9), (1670.4, 180.2), (1640.0, 221.5), (1640.0, 240.0), (1724.0, 240.0), (1724.9, 214.7), (1733.8, 186.6), (1742.4, 159.2), (1742.4, 142.0)))
_refuges = shapely.union_all([LineString(bastille(*q)).buffer(w) for w, *q in ((2.6, (1662.5, 167.5), (1667.2, 157.5)), (2.8, (1744.5, 162.5), (1750.0, 151.0)), (4.2, (1711.0, 113.5), (1731.0, 119.0)))])
_scrubbed = Point(COLUMN).buffer(34, 16).union(Point(COLUMN).buffer(57, 16).intersection(_port)).union(_refuges)
_walk = _port.buffer(-1, join_style="mitre").difference(Point(COLUMN).buffer(53, 32)).buffer(-3).buffer(3)
SCRUBBED += shapely.get_parts(shapely.set_precision(_scrubbed, SNAP)).tolist()
PAVING += shapely.get_parts(shapely.set_precision(_scrubbed.difference(shapely.union_all([_walk, Point(COLUMN).buffer(30, 16)])), SNAP)).tolist()

# Rue Arthur Rozier passes over Rue de Crimée. We have one level there (see terrain.Levels), and no curbs across the lower street.
SCRUBBED.append(Polygon([(655322.7, 6864441.8), (655330.6, 6864431.0), (655328.0, 6864421.6), (655320.2, 6864432.2)]))
PAVING.append(SCRUBBED[-1])
# Planters, islands and walls that stand in our lanes: around a point, or along a line. And streets that lead through a house: Avenue Edison, Rue Fernand Holweck.
for _g in (*(LineString(former.here(*q)).buffer(w, cap_style="flat") for w, *q in ((1.6, (883, 1760.5), (911, 1747.4)), (5.0, (809, 2747.8), (880, 2712.8)), (2.6, (-2333, 2168.6), (-2323.5, 2177)))),
        *(Point(652000 + x, 6861800 - z).buffer(w, 8) for x, z, w in (
        (326.0, 1744.3, 4.8), (1874.6, 1359.6, 3.0), (1871.5, 1355.5, 2.4), (1892.0, 1343.2, 2.6), (603.0, 3074.5, 2.5), (2083.3, 1974.0, 3.0), (2092.7, 1989.5, 3.0), (2126, 2045, 3.4), (2146, 2062, 3.4), (2190, 2139, 3.4)))):
    SCRUBBED.append(shapely.set_precision(_g, SNAP))
    PAVING.append(SCRUBBED[-1])
# The ring road between the exhibition halls at the Porte de Versailles, which reach under it: overpasses.py draws it.
RING_ROAD = [((647595.0, 6859132.5), (647791.0, 6858999.0), 28.0), ((647791.0, 6858999.0), (647930.0, 6858902.0), 28.0)]

# Place des Vosges: Rue de Birague and Rue de Béarn run under the pavilions.
VOSGES = [((653423.4, 6861830.0), (653430.8, 6861856.0), 6.4), ((653464.2, 6861982.0), (653471.0, 6862007.0), 6.4)]
# On Île Saint-Louis Rue de Bretonvilliers runs under the hôtel.
BRETONVILLIERS = ((652958.5, 6861386.0), (652966.4, 6861401.9), 5.4)
# In the east some of the new blocks of flats stand across a street: Rue Pierre-Jean Jouve, Rue Bouvier, Cité Beauharnais twice, Rue Georges et Maï Politzer.
# We leave a gap there.
GAPS = [((654950.9, 6865585.9), (654965.3, 6865589.9), 7.0), ((654986.2, 6861599.3), (654982.4, 6861611.9), 6.0), ((655196.7, 6861683.2), (655209.5, 6861687.2), 7.4),
    ((655237.0, 6861695.6), (655249.6, 6861699.7), 7.4), ((655275.3, 6860491.4), (655283.5, 6860479.2), 8.2)]
# And where a street goes through a house: Rue Garancière, Rue de l'Exposition, Rue de Budapest.
GAPS += [(*former.here(a, b), w) for a, b, w in (((-730.2, 551.8), (-729.8, 558.5), 6.4), ((-3175.4, -459.0), (-3171.7, -450.0), 4.6), ((-1308.4, -2391.5), (-1305.7, -2381.5), 7.2))]
GATEWAYS = VOSGES + [BRETONVILLIERS]
for a, b, width in GATEWAYS:
    SCRUBBED.append(LineString([a, b]).buffer(width / 2, cap_style="flat"))
    PAVING.append(LineString([a, b]).buffer(2.0, cap_style="flat"))
GATEWAYS += GAPS


# And those for people only, into the Cour Carree.
FOOTWAYS = [((651440, 6862373), (651452, 6862410), 4.6), ((651500, 6862546), (651490, 6862515), 4.6), ((651556, 6862432), (651520, 6862445), 4.6), ((651383, 6862493), (651421, 6862480), 4.6)]
# Cobbled like a lane: the Louvre's courts, and what lies beside the road through them.
COBBLED = [Polygon([(651187, 6862497), (651372, 6862430), (651405, 6862530), (651390, 6862556), (651240, 6862622), (651212, 6862630), (651165, 6862600)]),
    Polygon([(651394, 6862426), (651506, 6862385), (651548, 6862499), (651434, 6862540)])]
# The same without a line around it in the survey: around the Invalides.
COBBLED_ANEW = [Polygon([(649466, 6862225), (649498, 6862247), (649545, 6862255), (649620, 6862255), (649668, 6862242), (649698, 6862222), (649700, 6862100), (649466, 6862112)]),
    Polygon([(649598, 6861864), (649700, 6861864), (649700, 6861768), (649598, 6861768)])]
COBBLED += COBBLED_ANEW
# The stone bridge over the moat to the door in the middle of the colonnade, which the scan leaves out: from, to, width, and the heights at both ends
# where the scan does not have them.
RAMPS = [((651566.5, 6862428.3), (651516.5, 6862445.6), 8.8), ((651554.0, 6862432.6), (651548.5, 6862434.5), 25.0),
    # Over the tracks behind Gare de l'Est, the ground scan falls to the rails. Carry the roads between
    # their level approaches, with room on both sides for the sidewalks and the terrain smoothing.
    ((653076.6, 6864704.1), (653209.4, 6864793.2), 44.0),     # Rue de l'Aqueduc
    ((653014.0, 6864622.9), (653199.3, 6864695.5), 46.0),    # Rue La Fayette
    # Boulevard des Batignolles spans the Saint-Lazare tracks. Carry each carriageway at its own level
    # and let the two strips overlap under the central promenade.
    ((650164.3, 6864877.1), (650220.1, 6864893.0), 30.0),
    ((650156.6, 6864904.0), (650212.4, 6864919.9), 30.0),
    # North of the boulevard, from the Saint-Lazare cutting to the Petite Ceinture.
    ((650084.8, 6865025.7), (650125.6, 6865041.4), 25.0),    # Rue des Dames
    ((650029.7, 6865109.9), (650065.9, 6865134.2), 25.0),    # Rue la Condamine
    ((649940.3, 6865323.1), (649906.9, 6865294.0), 28.0),    # Rue Legendre
    ((649763.8, 6865536.1), (649713.2, 6865484.8), 36.0),    # Rue Cardinet
    ((649196.1, 6865529.6), (649213.0, 6865509.0), 31.0),    # Rue de Tocqueville
    # Pont Caulaincourt spans the old quarry at the entrance to the cemetery.
    ((650922.5, 6865250.4), (651047.0, 6865370.3), 34.0),
    # On Boulevard de la Chapelle the laser sometimes sees the elevated metro above the road.
    # Join the landings of each carriageway separately across the two railway yards.
    ((652815.1, 6865118.3), (652941.2, 6865129.9), 33.0),
    ((652942.1, 6865106.6), (652803.2, 6865092.7), 33.0),
    ((653305.8, 6865108.3), (653247.8, 6865109.3), 32.0),
    ((653260.4, 6865131.2), (653313.8, 6865130.3), 32.0),
    ((652938.8, 6865172.6), (652830.5, 6865182.1), 27.0),    # Rue de Jessaint
    ((652928.3, 6865313.2), (652850.0, 6865311.6), 26.0),    # Rue Jean-François Lépine
    ((652916.6, 6865620.6), (652841.8, 6865610.7), 25.0),    # Rue Doudeauville
    ((652803.6, 6865786.5), (652911.4, 6865780.4), 33.0),    # Rue Ordener
    ((653387.3, 6865287.5), (653299.0, 6865322.0), 29.0),    # Rue du Département
    ((653400.0, 6865729.4), (653583.5, 6865714.5), 33.0),    # Rue Riquet
    ((654977.0, 6864901.1), (654940.5, 6864948.8), 17.0),    # Rue de Crimée over the Petite Ceinture
    # A slab as high as the tracks has covered half of Rue de Bercy since the Eighties. Below it the street goes on to the station.
    ((653946.2, 6860671.0), (654053.8, 6860582.3), 32.0, (33.7, 34.0)),
    ((654053.8, 6860582.3), (654157.8, 6860493.3), 32.0, (34.0, 33.3)),
    ((654157.8, 6860493.3), (654239.8, 6860421.1), 32.0, (33.3, 32.7)),
    # The way down to the tunnel on Quai de la Rapée, which we do not have: as high as the street beside it.
    ((653829.0, 6860510.0), (653887.0, 6860445.0), 25.0, (35.5, 32.8))]
here = former.here                                                       # places as in the game: east, south
RAMPS += [(*here(a, b), *more) for a, b, *more in (
    # Rue de Tolbiac: over the tracks, and down to the river on its embankment.
    ((2143, 2757.3), (2253, 2668), 20.0, (42.85, 44.0)), ((2253, 2668), (2462, 2497), 20.0, (44.0, 36.0)),
    ((1856, 2038.5), (1808.5, 2074), 44.0),                       # Boulevard Vincent-Auriol, on both sides of the metro
    ((3587, 2665.5), (3529, 2684.5), 44.0),                       # Boulevard Poniatowski
    ((3326, 3135), (3384, 3113), 34.0),                           # Rue Escoffier, over the way to the motorway
    # Over the Petite Ceinture: Rue Brancion, Rue Didot, Rue des Plantes, Avenue Jean Moulin.
    ((-3257.8, 2721.8), (-3249.2, 2684.2), 20.0), ((-2359.7, 3030.7), (-2330.3, 3001.3), 18.0), ((-1951.6, 3126.3), (-1974.4, 3160.7), 20.0), ((-1796.4, 3190.4), (-1829.6, 3213.6), 30.0),
    ((2752, 2259.5), (2782, 2234), 24.0),                         # Rue Joseph Kessel, where the park of Bercy goes on below it today
    # The Quai de Bercy, where it comes out of its last tunnel and goes on by the water.
    ((2956, 2700), (2988, 2750), 22.0),
    # The Quai d'Austerlitz has been raised for the Pont Charles de Gaulle (1996). Before, it was as high as the lane that has stayed beside it.
    ((1522, 1334.2), (1586, 1408.2), 46.0, (33.75, 33.8)), ((1595, 1400.3), (1674, 1490.3), 22.0, (33.8, 33.8)), ((1590.5, 1374), (1626.5, 1415), 6.0, (33.8, 33.8)))]
# Blocks on a platform of their own, which we do not have: both sides of the new offices beside Rue de Bercy.
LEVELLED = [Polygon([(652000 + x, 6861800 - z) for x, z in ((1835, 1237), (1935, 1152), (1962, 1174), (1983, 1193), (2026, 1230), (2062, 1261), (2113, 1304), (2118, 1325), (2056, 1372), (1998, 1394), (1940, 1366), (1896, 1322))])]
# The Palais omnisports; the ways down to the tunnels of the Quai de Bercy and of the Avenue du Maine, which we do not have; the bridge
# of the Place des Insurgés de Varsovie, as wide as the ring road below it is.
LEVELLED += [Polygon(here((2384, 1874), (2342, 1870), (2322, 1851), (2304, 1828), (2299, 1812), (2306, 1745), (2368, 1695), (2437, 1702), (2452, 1710), (2470, 1732), (2476, 1752), (2470, 1816), (2398, 1874))).buffer(17, 2)]
LEVELLED += [LineString(here(*line)).buffer(wide, cap_style="flat") for wide, line in (
    (14.5, ((2093, 1629), (2137, 1690), (2181, 1747), (2187, 1756))), (14.5, ((2217, 1792), (2222.5, 1799.5), (2283, 1878), (2296, 1896))),
    (14.5, ((2545, 2200), (2590, 2257), (2638, 2314.5), (2644, 2322))), (14.5, ((2671, 2353), (2676.5, 2360.5), (2715, 2408), (2745, 2444))), (14.5, ((2835, 2552), (2885, 2614), (2931.5, 2670), (2937, 2677))),
    (11.5, ((-1771, 1598), (-1768.5, 1606), (-1747.5, 1686), (-1735, 1730))))]
# Beside the Gare d'Austerlitz: the raised street of today, with the ramp to its bridge over the platforms.
LEVELLED.append(Polygon(here((1438, 1508), (1462, 1508), (1497, 1572), (1507, 1590), (1524, 1618), (1550, 1650), (1530, 1662), (1508, 1662), (1482, 1650), (1470, 1630), (1455, 1626), (1430, 1633), (1430, 1598), (1462, 1585), (1470, 1575), (1448, 1535))))
INSURGES = Point(*here((-3938, 2964))).buffer(50, 12)
# Rue du Chevaleret below the end of today's bridge of Rue des Grands Moulins.
PLANES = [(INSURGES, lambda x, y: 57.85 - .009 * (y - here((0, 2964))[0][1])),
    (Polygon(here((2245, 2980), (2245.4, 2984), (2248.6, 2995.8), (2250.4, 3003), (2256, 3003.5), (2262, 2999), (2258, 2980))), lambda x, y: np.full(x.shape, 34.25))]
# The metro of line 6 comes out of the ground between walls, which metro.py draws.
LEVELLED += [LineString(here(a, b)).buffer(6.5, cap_style="flat") for a, b in (((-2573, 1020), (-2504, 1154)), ((-545, 2440), (-245, 2567.5)), ((1035, 2468.6), (1124, 2424.5)), ((2251, 1731), (2340, 1658.5)))]
# A landing of today between two walls at the end of the Pont National: one saw the river through it, under the deck.
LEVELLED.append(Polygon(here((3079.6, 2934.4), (3085.3, 2929.6), (3088.3, 2933.8), (3092.4, 2938.5), (3097.4, 2948.6), (3096, 2950), (3085.8, 2941.2))))
SCRUBBED.append(LEVELLED[-1])
PAVING.append(LEVELLED[-1])
# Walls that the survey does not have between two grounds: the forecourt of the Gare de Lyon lies up to 5 m above Rue de Bercy.
RETAINING = [LineString([(652000 + x, 6861800 - z) for x, z in line]) for line in (
    ((1889, 1049), (1900, 1067), (1912, 1083), (1925, 1100), (1934, 1112), (1938, 1120), (1947, 1129), (1956.5, 1118)),
    ((-426.3, -3588.3), (-426.95, -3582), (-427.9, -3574), (-428.2, -3563.5), (-421, -3559.5), (-414, -3553.5), (-412.8, -3547.5), (-406, -3544.5)),  # Place Marcel-Aymé
    ((-428.2, -3563.5), (-430.4, -3557.5), (-430, -3553), (-426, -3550), (-419.5, -3546.8), (-414.6, -3547.6), (-412.8, -3547.5)))]
RETAINING += former.WALLS
# Rue Pascal and Rue Broca pass under Boulevard de Port-Royal: here they end at the arch, which overpasses.py draws. The street lies to the left of
# the line; then the width and height of the arch, and the height of the street.
# Rue du Chevaleret ends in the same way below Rue de Tolbiac, and Rue de Rambouillet below the tracks of the Gare de Lyon.
MOUTHS = [(LineString(here(a, b)), *more) for a, b, *more in (((213.5, 1912.1), (230, 1914.8), 8.0, 4.3, 35.2), ((217.5, 1953.4), (201.0, 1951.0), 8.0, 4.3, 35.3),
    ((77, 1886.8), (95, 1890.8), 6.4, 4.2, 36.2), ((80, 1928.5), (64, 1925.1), 6.4, 4.2, 36.8),
    ((2143.3, 2744.7), (2153.7, 2736.8), 6.6, 4.4, 36.2), ((2164.3, 2753.8), (2153.7, 2763), 6.6, 4.4, 36.1), ((2438.5, 1237.7), (2447.5, 1253.3), 6.4, 4.2, 33.4))]
RETAINING += [m[0] for m in MOUTHS]
RETAINING += [LineString(here(*line)) for line in (
    ((1989, 1805), (1992.3, 1812), (1995.8, 1820.4), (2005, 1833), (2014.2, 1846.6), (2023, 1859.5), (2033.4, 1872.2), (2036, 1875.5)),   # between the Quai d'Austerlitz and its port
    ((3011.3, 2763.2), (3076.9, 2876.6), (3082, 2883.6)),                                                                    # the Quai de Bercy, below the yards
    ((3262, 2419), (3274, 2433), (3293, 2455.5), (3302, 2468.5), (3301, 2477), (3299.5, 2484.5), (3295, 2492), (3287, 2500)),            # the end of Rue Baron Le Roy
    ((2244.5, 2987), (2248, 2996), (2249.8, 3002)))]                                                                    # Rue des Grands Moulins, 7 m above Rue du Chevaleret
# The quays pass under the ends of the Pont National: arches in its walls.
_edge = lambda x, side: (x, 3026.6 - .7237 * (x - 2885.5) + .3 if side < 0 else 3058.2 - .7237 * (x - 2908.3) - .3)          # .3 m inside the deck
ARCHES = [(LineString(here(*[_edge(x + side * d, side) for d in (4, -4)])), *more) for x, side, *more in (
    (2892.4, -1, 11.0, 5.4, 31.95), (2919.0, 1, 11.0, 5.4, 32.05), (3076.4, -1, 8.0, 5.4, 31.9), (3068.6, -1, 8.0, 5.4, 31.9), (3098.0, 1, 8.0, 5.4, 32.0), (3090.2, 1, 8.0, 5.4, 32.0), (3076.3, 1, 8.0, 5.4, 31.35))]
# Where it lies in a cutting: at Pasteur, Saint-Jacques, Corvisart, Place d'Italie and Bercy. Its middle line and half the width.
# The first end is as high as the street, the other is the mouth of a tunnel.
_cuts = ([((-2504, 1154), (-2453, 1254), 4.9)], [((-553, 2436.5), (-615, 2410), 4.9), ((-614, 2410.5), (-698.5, 2374.5), 8.0)],
    [((374, 2717), (456, 2680), 4.9)], [((1033, 2469.6), (948, 2511.3), 4.9)], [((2342, 1657), (2424.5, 1593.5), 4.9)])
TRENCHES = [shapely.union_all([LineString(here(a, b)).buffer(w, cap_style="flat") for a, b, w in v]) for v in _cuts]
RETAINING += [shapely.line_merge(g.exterior.difference(shapely.Point(here(v[0][0])[0]).buffer(v[0][2]))) for g, v in zip(TRENCHES, _cuts)]
RETAINING.append(LineString(here((-1655.5, -2665), (-1650, -2681), (-1640, -2700), (-1632, -2713.5), (-1628, -2717.5), (-1622, -2718.7), (-1611, -2722), (-1605, -2724), (-1598, -2723.5),
    (-1592, -2720.5), (-1586, -2718), (-1581, -2714), (-1577, -2712), (-1570, -2710), (-1563, -2706), (-1550, -2700), (-1540, -2695), (-1530, -2690), (-1525.5, -2685))))      # Place de l'Europe, above the tracks
# Streets that rise beside a cutting: the scan is right there, though most of the ground around is lower (terrain.Levels.strange). A line and how far to both sides:
# Cours la Reine, Boulevard de l'Yser, Quai de la Rapée.
SURE = [(LineString(here(a, b)), w) for a, b, w in (((-1989, -1139), (-1885, -1089), 5.5), ((-4262, -3426), (-4171, -3513), 4.0), ((1696, 1172), (1775, 1251), 5.0))]
RETAINED = shapely.union_all([line.buffer(.4, cap_style="flat", join_style="mitre") for line in RETAINING])
SCRUBBED.append(LineString([(649529, 6865592), (649653, 6865733)]).buffer(10))  # Pont Mère Teresa
# The register's roadway on Place Marcel-Aymé reaches over the wall to the lower part.
SCRUBBED.append(Polygon([(652000 + x, 6861800 - z) for x, z in ((-426.3, -3588.3), (-426.95, -3582), (-427.9, -3574), (-428.2, -3563.5), (-429.6, -3559.7), (-432.5, -3560.5), (-434, -3563.5), (-431.2, -3590))]).difference(RETAINED))

# Between Rue Julien Lacroix and Rue de Pali-Kao, where the old houses were gone and the Parc de Belleville was not there yet: grass.
WASTE = Polygon([(652000 + x, 6861800 - z) for x, z in ((2748, -1842), (2716, -1793), (2724, -1776), (2750, -1779), (2783, -1751), (2800, -1768), (2810, -1779), (2783, -1804), (2761, -1828))]).difference(
    shapely.union_all([LineString([(652000 + x, 6861800 - z) for x, z in line]) for line in (((2815, -1773), (2783, -1804.7), (2761, -1828), (2748.4, -1842.5), (2716.4, -1793)),
        ((2705.8, -1767.8), (2724, -1776.5), (2750, -1779.5), (2791, -1744)))]).buffer(4.5))
SCRUBBED.append(WASTE)
SCRUBBED += former.QUARTERS.values()
COBBLED += [g for k, g in former.QUARTERS.items() if k not in former.YARDS]

CORES = int(os.environ.get("BAKE_CORES", 6))                              # bake.py makes several sheets at a time, with fewer threads each
TUNNELS = box(651880, 6862440, 652260, 6862860)                          # the streets below Les Halles


def snap(g):
    return shapely.set_precision(g, SNAP)


class Heights:
    """The ground from the laser scan. deck: also with the bridges, but without the cars on them."""

    scale = 2                    # pixels per meter
    patches = None               # what level() and ramp() change: [(x0, y0, x1, y1, ground, deck)]

    def __init__(self, area, as_scanned=False):
        self.x0, self.y1 = area[0], area[3]
        self.ground = np.nan_to_num(sources.heights("MNT", area), nan=RIVER)
        top = np.nan_to_num(sources.heights("MNS", area), nan=RIVER)
        self.top = top
        low = ndimage.percentile_filter(top[::2, ::2], 30, size=7)
        self.deck = ndimage.zoom(ndimage.gaussian_filter(low, 2.0), 2, order=1, grid_mode=True, mode="nearest")
        if as_scanned:
            return
        if Heights.patches is None:
            # Each on its own, whole: the area may hold only a part of it. One can lie on another.
            Heights.patches = []
            for g, change in [(g, lambda h, g=g, f=f: h.plane(g, f)) for g, f in map(former.plane, former.QUARTERS)] + [(g, lambda h, g=g, f=f: h.plane(g, f)) for g, f in PLANES] + [(g, lambda h, g=g: h.level(g)) for g in SCRUBBED[1:2] + LEVELLED] + [(LineString([a, b]).buffer(w), lambda h, a=a, b=b, w=w, ends=ends: h.ramp(np.array(a), np.array(b), w, *ends)) for a, b, w, *ends in RAMPS] + [(g.buffer(3), lambda h, g=g: h.step(g)) for g in RETAINING]:
                x0, y0, x1, y1 = (int(v) for v in g.buffer(6).bounds)
                around = (x0 - 30, y0 - 30, x1 + 30 + (x1 - x0) % 2, y1 + 30 + (y1 - y0) % 2)
                h = Heights(around, True)
                h.change(around)
                change(h)
                s = slice((h.y1 - y1) * 2, (h.y1 - y0) * 2), slice(60, 60 + (x1 - x0) * 2)
                Heights.patches.append((x0, y0, x1, y1, h.ground[s], h.deck[s]))
        self.change(area)

    def change(self, area):
        """Puts the patches in."""
        for x0, y0, x1, y1, ground, deck in Heights.patches:
            u0, v0, u1, v1 = max(x0, area[0]), max(y0, area[1]), min(x1, area[2]), min(y1, area[3])
            if u0 < u1 and v0 < v1:
                to, of = [(slice((t - v1) * 2, (t - v0) * 2), slice((u0 - l) * 2, (u1 - l) * 2)) for t, l in ((self.y1, self.x0), (y1, x0))]
                self.ground[to], self.deck[to] = ground[of], deck[of]

    def plane(self, g, height):
        """The ground inside a polygon is flat."""
        x0, y0, x1, y1 = (int(v) for v in g.buffer(1).bounds)
        X, Y = np.meshgrid(np.arange(x0 + .25, x1, .5), np.arange(y1 - .25, y0, -.5))
        inside = shapely.contains_xy(g, X, Y)
        for raster in (self.ground, self.deck):
            raster[(self.y1 - y1) * 2:(self.y1 - y0) * 2, (x0 - self.x0) * 2:(x1 - self.x0) * 2][inside] = height(X, Y)[inside]

    def ramp(self, a, b, w, ends=None):
        """The ground rises evenly from a to b. ends: the heights there, if not those of the scan."""
        d = b - a
        x0, y0, x1, y1 = (int(v) for v in LineString([a, b]).buffer(w).bounds)
        c, r = slice((x0 - self.x0) * 2, (x1 - self.x0) * 2), slice((self.y1 - y1) * 2, (self.y1 - y0) * 2)
        if min(c.start, r.start) < 0 or c.stop > self.ground.shape[1] or r.stop > self.ground.shape[0]:
            return
        q = np.stack(np.meshgrid(np.arange(x0 + .25, x1, .5), np.arange(y1 - .25, y0, -.5)), axis=-1) - a
        along = q @ d / (d @ d)
        on = (along >= 0) & (along <= 1) & (np.abs(q @ np.array([d[1], -d[0]])) <= w / 2 * np.hypot(*d))
        ends = ends or self.at(self.ground, np.array([a - d * .03, b + d * .03]))
        for raster in (self.ground, self.deck):
            raster[r, c][on] = ends[0] + (ends[1] - ends[0]) * along[on]

    def step(self, line, wide=2.2):
        """The ground on both sides goes on level up to a wall, where the scan has a slope a few pixels wide."""
        x0, y0, x1, y1 = (int(v) for v in line.buffer(wide + 2).bounds)
        c, r = slice((x0 - self.x0) * 2, (x1 - self.x0) * 2), slice((self.y1 - y1) * 2, (self.y1 - y0) * 2)
        X, Y = np.meshgrid(np.arange(x0 + .25, x1, .5), np.arange(y1 - .25, y0, -.5))
        near = shapely.contains_xy(line.buffer(wide, cap_style="flat"), X, Y)
        q = np.column_stack([X[near], Y[near]])
        foot = shapely.get_coordinates(shapely.line_interpolate_point(line, shapely.line_locate_point(line, shapely.points(q))))
        away = q - foot
        away *= (wide / np.maximum(np.hypot(*away.T), 1e-3))[:, None]
        for raster in (self.ground, self.deck):
            raster[r, c][near] = self.at(raster, foot + away)

    def level(self, g):
        """The ground inside a polygon as if it had never been dug: from edge to edge."""
        x0, y0, x1, y1 = (int(v) for v in g.buffer(4).bounds)
        c, r = slice((x0 - self.x0) * 2, (x1 - self.x0) * 2), slice((self.y1 - y1) * 2, (self.y1 - y0) * 2)
        if min(c.start, r.start) < 0 or c.stop > self.ground.shape[1] or r.stop > self.ground.shape[0]:
            return
        X, Y = np.meshgrid(np.arange(x0 + .25, x1, .5), np.arange(y1 - .25, y0, -.5))
        inside = shapely.contains_xy(g, X, Y)
        edge = ndimage.binary_dilation(inside, iterations=3) & ~inside
        for a in (self.ground, self.deck):
            part = a[r, c]
            steady = ndimage.median_filter(part, 9)
            part[inside] = griddata((X[edge], Y[edge]), steady[edge], (X[inside], Y[inside]), method="linear", fill_value=float(np.median(steady[edge])))

    def at(self, raster, xy):
        c = np.clip(((xy[:, 0] - self.x0) * self.scale).astype(int), 0, raster.shape[1] - 1)
        r = np.clip(((self.y1 - xy[:, 1]) * self.scale).astype(int), 0, raster.shape[0] - 1)
        return raster[r, c]


def houses(area, survey):
    """The buildings: [(Polygon, properties)], with their street sides moved onto the surveyed facades."""
    frame = box(*area)
    lines = [LineString(p) for p, _ in survey["Facade"] if len(p) > 1]
    tree = STRtree(lines)
    raw = []
    for g, p in sources.layer("batiment"):
        if p["cleabs"] in LATER or former.gone(shapely.force_2d(shapely.geometry.shape(g)), p):
            continue
        for poly in g["coordinates"]:
            rings = [np.round(np.array([q[:2] for q in r], float), 2) for r in poly]
            if len(rings[0]) >= 4:
                raw.append((rings, p))
    corners = np.unique(np.concatenate([r for rings, _ in raw for r in rings]), axis=0)
    points = shapely.points(corners)
    near, dist = tree.query_nearest(points, max_distance=2.2, return_distance=True, all_matches=False)
    moved = corners.copy()
    # A corner belongs on the corner of the facade line if there is one close by, else on the line.
    picked = np.array(lines, dtype=object)[near[1]]
    on_line = shapely.line_interpolate_point(picked, shapely.line_locate_point(picked, points[near[0]]))
    moved[near[0]] = shapely.get_coordinates(on_line)
    turn = _corners(survey["Facade"])
    if len(turn):
        d, i = cKDTree(turn).query(corners, distance_upper_bound=1.6)
        ok = np.isfinite(d)
        moved[ok] = turn[i[ok]]
    lookup = {(a[0], a[1]): b for a, b in zip(corners, moved)}
    out = []
    for rings, p in raw:
        new = [np.array([lookup[(x, y)] for x, y in r]) for r in rings]
        poly = Polygon(new[0], new[1:])
        if not poly.is_valid or poly.area < 1.0:
            poly = Polygon(rings[0], rings[1:]).buffer(0)
        poly = snap(poly)
        for part in getattr(poly, "geoms", [poly]):
            if part.geom_type == "Polygon" and part.area > 2.0:
                out.append((part, p))
    return clean([h for h in out if h[0].intersects(frame)]) + [(snap(g), p) for g, p in former.homes() if g.intersects(frame)]


def without_huts(homes):
    """Without kiosks, sheds and pedestals: free-standing things too small for a house. Our own street furniture takes their place."""
    p = np.array([g for g, _ in homes], dtype=object)
    tree = shapely.STRtree(p)
    a, b = tree.query(p, predicate="dwithin", distance=0.5)
    near = set(a[a != b].tolist())
    return [h for i, h in enumerate(homes) if i in near or h[0].area > (10 if h[1]["nature"] in ("Eglise", "Chapelle", "Monument", "Tour, donjon") else 30)]


def with_passages(homes):
    """The openings through which streets lead under houses. What spans them has to be modelled."""
    ways = shapely.union_all([LineString([a, b]).buffer(w / 2, cap_style="flat") for a, b, w in PASSAGES + FOOTWAYS + GATEWAYS + RING_ROAD])
    out = []
    for g, p in homes:
        cut = snap(g.difference(ways)) if g.intersects(ways) else g
        out += [(q, p) for q in shapely.get_parts(cut) if q.geom_type == "Polygon" and q.area > 2]
    return out


def clean(homes, tolerance=0.5):
    """The same footprints without overlaps, slits and tiny corners. Neighbours share their party wall exactly."""
    net = shapely.union_all([g.boundary for g, _ in homes], grid_size=SNAP)
    pieces = np.array([f for f in polygonize(net) if f.area > 0.001], dtype=object)
    polys = np.array([g for g, _ in homes], dtype=object)
    owner = np.full(len(pieces), -1)
    a, b = STRtree(polys).query(shapely.point_on_surface(pieces), predicate="within")
    # Where two overlap, the bigger one wins.
    order = np.argsort(shapely.area(polys[b]))
    owner[a[order]] = b[order]
    # Slits between two houses go to the house they share the longest wall with.
    thin = 2 * shapely.area(pieces) / shapely.length(pieces) < 0.35
    loose = np.flatnonzero(thin | (shapely.area(pieces) < 2.0))
    i, j = STRtree(pieces).query(pieces[loose], predicate="touches")
    shared = shapely.length(shapely.intersection(shapely.boundary(pieces[loose[i]]), shapely.boundary(pieces[j])))
    best = {}
    for k, o, l in zip(loose[i], j, shared):
        if owner[o] >= 0 and not (thin[o] and len(best) and o in best) and l > best.get(k, (0.3, 0))[0]:
            best[k] = (l, owner[o])
    for k, (_, o) in best.items():
        owner[k] = o
    pieces, owner = pieces[owner >= 0], owner[owner >= 0]
    whole, who = [], []
    for o in np.unique(owner):
        for part in shapely.get_parts(shapely.union_all(pieces[owner == o], grid_size=SNAP)):
            if part.geom_type == "Polygon" and part.area > 3.0:
                whole.append(part)
                who.append(o)
    whole = shapely.coverage_simplify(np.array(whole, dtype=object), tolerance)
    return [(shapely.set_precision(g, SNAP), homes[o][1]) for g, o in zip(whole, who) if g.is_valid and g.area > 3.0]


def _corners(facades):
    """Where the facade lines turn by more than 25 degrees."""
    out = []
    for p, _ in facades:
        if len(p) > 2:
            a = np.diff(p, axis=0)
            l = np.hypot(a[:, 0], a[:, 1])
            for k in range(len(a) - 1):
                if l[k] > 0.8 and l[k + 1] > 0.8 and np.dot(a[k], a[k + 1]) < 0.9 * l[k] * l[k + 1]:
                    out.append(p[k + 1])
    return np.array(out).reshape(-1, 2)


def close_gaps(lines, others, reach):
    """Joins loose ends of the curb lines to the nearest line or house, up to `reach` away.

    Ends that point at each other go first: that is a curb with a piece missing."""
    ends = {}
    for k, l in enumerate(lines):
        c = np.asarray(l.coords)
        if math.dist(c[0], c[-1]) > 0.01:
            for q, before in ((c[0], c[1]), (c[-1], c[-2])):
                ends.setdefault((round(q[0], 2), round(q[1], 2)), []).append((k, q, before))
    everything = np.array(list(lines) + list(others), dtype=object)
    tree = STRtree(everything)
    loose = []
    for (k, q, before), in (v for v in ends.values() if len(v) == 1):
        pt = Point(q)
        if not any(j != k for j in tree.query(pt, predicate="dwithin", distance=0.03)):
            d = q - before
            loose.append((k, q, d / max(np.hypot(*d), 1e-6)))
    extra, done = [], set()
    if not loose:
        return extra
    at = np.array([q for _, q, _ in loose])
    pairs = []
    for i, j in cKDTree(at).query_pairs(reach * 1.6):
        gap = at[j] - at[i]
        l = np.hypot(*gap)
        if l > 0.02 and np.dot(gap / l, loose[i][2]) > 0.55 and np.dot(-gap / l, loose[j][2]) > 0.55:
            pairs.append((l, i, j))
    for l, i, j in sorted(pairs):
        if i not in done and j not in done:
            done |= {i, j}
            extra.append(LineString([at[i], at[j]]))
    for i, (k, q, d) in enumerate(loose):
        if i in done:
            continue
        pt, best = Point(q), None
        for j in tree.query(pt, predicate="dwithin", distance=reach):
            l = everything[j]
            if j == k:
                # Its own line: only the far end, to close a loop.
                c = l.coords
                far = c[-1] if math.dist(c[0], q) < 0.02 else c[0]
                to, dist = Point(far), math.dist(far, q)
                if l.length < 3 * dist:
                    continue
            else:
                to = l.interpolate(l.project(pt)) if l.geom_type == "LineString" else shapely.shortest_line(pt, l).coords[1]
                to = Point(to)
                dist = to.distance(pt)
            # Going on in the same direction is more likely than turning back.
            turn = np.dot((np.array(to.coords[0]) - q) / max(dist, 1e-6), d)
            cost = dist * (1.6 - 0.6 * turn)
            if dist <= reach and (best is None or cost < best[0]):
                best = (cost, to)
        if best and best[1].distance(pt) > 0.005:
            extra.append(LineString([pt, best[1]]))
    return extra


# Real widths of the bridges, parapet to parapet (m); the laser scan is too vague at the water's edge.
BRIDGE_WIDTHS = {"PONT D'AUSTERLITZ": 30.0, "PONT AU CHANGE": 30.0, "PONT NEUF": 20.5, "PONT NOTRE-DAME": 20.0, "PONT LOUIS-PHILIPPE": 15.2,
    "PONT SAINT-LOUIS": 16.0, "PETIT PONT CARDINAL LUSTIGER": 20.0, "PONT AU DOUBLE": 20.0, "PONT SAINT-MICHEL": 30.0,
    "PONT DE L'ARCHEVECHE": 11.0, "PONT D'ARCOLE": 20.0, "PONT DE LA TOURNELLE": 23.0, "PONT MARIE": 22.6,
    "PONT DE SULLY": 20.0, "PONT DES ARTS": 11.0, "PONT DU CARROUSEL": 33.0, "PONT ROYAL": 17.0,
    "PLE LEOPOLD SEDAR SENGHOR": 6.0, "PONT DE LA CONCORDE": 35.4, "PONT ALEXANDRE III": 40.4, "PONT DES INVALIDES": 18.0, "PONT DE L'ALMA": 42.2,
    "PLE DEBILLY": 8.0, "Pont d'Iéna": 35.6, "PONT DE BIR-HAKEIM": 25.2, "PONT DE BERCY": 41.3, "PONT DE TOLBIAC": 20.6, "PONT NATIONAL": 39.0}


# Bridges whose ends the scan does not tell, or whose curbs the survey has only in parts: the middle line from street to street, and the
# roadways to the left (-) and to the right of it, all from the curbs and parapets that the survey does have.
BRIDGE_AXES = {
    "PONT D'AUSTERLITZ": ((653406.0, 6860673.1), (653540.0, 6860787.0)),
    "PONT LOUIS-PHILIPPE": ((652600.6, 6861682.8), (652654.9, 6861770.3)),
    "PONT DE SULLY": ((652818.0, 6861241.2), (652955.3, 6861304.6)),
    "PONT DE LA TOURNELLE": ((652735.2, 6861423.8), (652671.5, 6861317.2)),
    "PONT DE L'ARCHEVECHE": ((652430.1, 6861501.8), (652405.2, 6861444.7)), "PONT DE LA CONCORDE": ((650049.4, 6862741.9), (650119.2, 6862882.9)),
    "PONT ALEXANDRE III": ((649645.3, 6862911.6), (649634.0, 6862780.2)), "PONT DES INVALIDES": ((649410.0, 6862761.4), (649407.0, 6862910.9)),
    "PONT DE L'ALMA": ((648770.0, 6862898.6), (648777.6, 6862758.3)), "Pont d'Iéna": ((648006.7, 6862484.3), (648115.9, 6862376.2)),
    "PONT DE BIR-HAKEIM": ((647657.4, 6862083.6), (647793.0, 6861872.6)),
    # Bercy with the metro in the middle, on arches of its own. The Pont National with the tracks of the Petite Ceinture beside the street.
    "PONT DE BERCY": ((654051.9, 6859906.4), (654182.3, 6860012.3)), "PONT DE TOLBIAC": ((654489.6, 6859325.0), (654632.8, 6859442.0)), "PONT NATIONAL": ((654896.9, 6858757.6), (655093.8, 6858900.1))}
SULLY_NORTH = ((653045.0, 6861346.1), (653125.7, 6861380.4))   # the second arm, from the island to the Right Bank
ROADWAYS = {"PONT D'AUSTERLITZ": ((-10.0, 10.0),),
    "PONT DE LA TOURNELLE": ((-7.4, 7.4),), "PONT DE SULLY": ((-5.9, 5.9),), "PONT LOUIS-PHILIPPE": ((-4.8, 4.8),),
    "PONT DE L'ARCHEVECHE": ((-2.6, 2.6),), "PONT DE LA CONCORDE": ((-10.45, 10.45),), "PONT ALEXANDRE III": ((-9.95, 9.95),), "PONT DES INVALIDES": ((-6.9, 6.9),),
    "PONT DE L'ALMA": ((-14.9, -1.0), (1.0, 14.9)), "Pont d'Iéna": ((-10.65, 10.65),), "PONT DE BIR-HAKEIM": ((-10.25, -4.35), (4.55, 10.25)),
    "PONT DE BERCY": ((-15.3, -4.7), (4.1, 15.7)), "PONT DE TOLBIAC": ((-6.0, 6.0),), "PONT NATIONAL": ((-14.3, -3.1),)}

# Canal Saint-Martin and the Bassin de l'Arsenal. The lock chambers are narrower than the usual 8 m
# test for a bridge. Use the surveyed approaches and include both landings even on the short spans.
# Names are keys in the modern register. They do not appear on the signs.
CANAL_BRIDGES = {
    # Two crossings at the lock between the Bassin de l'Arsenal and the Seine.
    "PONT MORLAND": (20.0, (653459.0, 6860988.8), (653486.3, 6860956.6)),
    "VOI MAZAS": (20.0, (653412.4, 6860955.1), (653440.0, 6860902.9)),
    "PONT MARIA CASARES": (9.0, (653483.6, 6864349.4), (653465.1, 6864360.7)),
    "pont Hélène Duc": (8.5, (653357.7, 6863870.0), (653339.5, 6863851.2)),
    "pont bernadette lafont": (9.5, (653457.2, 6863610.9), (653478.5, 6863620.8)),
    "PLE ARLETTY": (3.0, (653333.1, 6863868.1), (653356.0, 6863879.6)),
    "passerelle Michèle Morgan": (3.0, (653285.0, 6863947.7), (653312.9, 6863961.2)),
    "PLE EMMANUELLE RIVA": (3.0, (653402.6, 6863706.9), (653437.2, 6863723.4)),
    "passerelle Maria Schneider": (3.0, (653464.5, 6863605.1), (653484.0, 6863614.9)),
    "passerelle Jane Birkin": (3.0, (653517.8, 6863488.1), (653542.9, 6863500.3)),
    "passerelle Jim Morrison": (3.5, (653530.9, 6861213.2), (653589.0, 6861195.3)),
    # From Jaurès on: the low lift bridge of Rue de Crimée, Rue de l'Ourcq high above the quays, and two footbridges.
    "pont Maria Pacôme": (18.0, (653607.0, 6864612.6), (653625.5, 6864597.4)),
    "R DE CRIMEE": (7.5, (654487.0, 6865559.0), (654498.5, 6865543.5)),
    "R DE L'OURCQ": (12.6, (654727.0, 6865767.0), (654771.0, 6865708.5)),
    "passerelle de la Moselle": (3.5, (654141.0, 6865355.7), (654203.0, 6865271.6)),
    "passerelle de Crimée": (2.6, (654491.1, 6865571.2), (654512.4, 6865542.6))}
# Those without a name in the register, by where their line starts.
UNNAMED = {(654146, 6865349): "passerelle de la Moselle", (654497, 6865564): "passerelle de Crimée"}
# How far the footbridges rise in the middle, so that boats pass (m).
RISES = {"PLE ARLETTY": 3.0, "passerelle Michèle Morgan": 3.2, "PLE EMMANUELLE RIVA": 3.6, "passerelle Maria Schneider": 2.6, "passerelle Jane Birkin": 3.2,
    "passerelle de la Moselle": 5.4, "passerelle de Crimée": 4.0}
# The quays pass below the bridge of Rue de l'Ourcq. There they are drawn like the low quays of the river, and are for people only.
BELOW = [Polygon([(654751.7, 6865756.9), (654740.3, 6865748.3), (654721.0, 6865734.0), (654713.0, 6865744.6), (654731.0, 6865758.0), (654736.0, 6865762.0), (654757.0, 6865777.6), (654765.0, 6865767.0)]),
    Polygon([(654733.0, 6865718.0), (654752.4, 6865732.5), (654758.0, 6865736.6), (654777.0, 6865750.9), (654784.0, 6865741.5), (654770.0, 6865731.0), (654761.3, 6865724.5), (654740.0, 6865708.6)])]
CLOSED = {((654700, 6865737), (654768, 6865788)), ((654728, 6865692), (654799, 6865746)),          # the first and the last point of these streets
    ((653635, 6864588), (653692, 6864675)), ((653692, 6864675), (653752, 6864780)),       # the low side of Quai de Jemmapes
    ((654105, 6860532), (654230, 6860438)), ((654230, 6860438), (654260, 6860413)), ((654105, 6860532), (653952, 6860674)), ((653952, 6860674), (653938, 6860695))}   # Allée de Bercy, on the slab
CLOSED |= {tuple(here(*pair)) for pair in (
    # The Quai de Bercy on its way to the tunnels, and on to the motorway. The lanes beside it stay.
    ((2051, 1578), (2176, 1751)), ((2185, 1743), (2041, 1543)), ((2217, 1804), (2323, 1955)), ((2354, 1979), (2228, 1795)), ((2509, 2182), (2632, 2319)), ((2643, 2310), (2497, 2152)), ((2671, 2365), (2739, 2448)),
    ((2797, 2498), (2681, 2356)), ((2739, 2448), (2927, 2673)), ((2936, 2667), (2836, 2545)), ((2957, 2710), (2978, 2741)), ((2998, 2756), (2965, 2705)), ((2978, 2741), (3098, 2937)), ((3010, 2817), (2978, 2741)),
    ((3098, 2937), (3184, 3012)), ((3098, 2937), (3114, 2970)), ((3190, 3006), (3096, 2921)), ((3379, 2955), (3262, 2977)), ((2985, 2682), (3000, 2738)), ((2986, 2667), (2985, 2682)),
    # Rue David Bowie on its ramp beside the Gare d'Austerlitz, and Rue Gerty Archimède.
    ((1271, 1417), (1534, 1638)), ((3029, 2165), (3088, 2118)), ((3088, 2118), (3103, 2093)), ((3103, 2093), (3088, 2118)),
    # The Avenue du Maine in the same way, and what is left of Rue Watt.
    ((-1711, 1794), (-1765, 1605)), ((-1772, 1606), (-1716, 1813)), ((2344, 3152), (2376, 3136)),
    # Rue du Chevaleret under Rue de Tolbiac, the Quai d'Ivry under the Pont National, and the new bridge of Rue des Grands Moulins.
    ((2148, 2738), (2161, 2763)), ((2923, 3061), (2908, 3039)), ((2276, 2980), (2251, 2994)))}
# The slip roads of the ring road, and the drives between the halls of the Parc des expositions.
SLIPS = shapely.box(647500, 6858400, 648700, 6858900).union(shapely.box(654850, 6858400, 655700, 6859020))
FAIR = Polygon(here((-4480, 2560), (-4283, 2430), (-4200, 2425), (-3962, 2600), (-3962, 2950), (-3995, 2985), (-4128, 3095), (-4185, 3150), (-4330, 3130), (-4480, 3130)))
# Streets that stop before the mouth of a tunnel, by their point there: m.
SHORTER = {(653835, 6860513): 14.0, (653826, 6860505): 14.0}
SHORTER |= {tuple(here(p)[0]): m for p, m in (((2908, 3039), 24.0), ((3096, 2921), 38.0), ((2432, 1252), 13.0), ((-1842, 1316), 8.0), ((2251, 2994), 5.0), ((-3295, -1114), 9.0))}
BRIDGE_WIDTHS.update({name: width for name, (width, _, _) in CANAL_BRIDGES.items()})
BRIDGE_AXES.update({name: (a, b) for name, (_, a, b) in CANAL_BRIDGES.items()})
ROADWAYS.update({"PONT MORLAND": ((-6.0, 6.0),), "VOI MAZAS": ((-7.5, 7.5),),
    "PONT MARIA CASARES": ((-2.8, 2.8),), "pont Hélène Duc": ((-2.8, 2.8),), "pont bernadette lafont": ((-3.5, 3.5),),
    "pont Maria Pacôme": ((-6.2, 6.2),), "R DE CRIMEE": ((-2.4, 2.4),), "R DE L'OURCQ": ((-4.2, 4.2),)})


def roadways(line, name):
    """The roadways of a bridge from ROADWAYS."""
    (x0, y0), (x1, y1) = line.coords
    nx, ny = (y0 - y1) / line.length, (x1 - x0) / line.length
    return shapely.union_all([Polygon([(x0 + nx * a, y0 + ny * a), (x1 + nx * a, y1 + ny * a), (x1 + nx * b, y1 + ny * b), (x0 + nx * b, y0 + ny * b)]) for a, b in ROADWAYS[name]])


def the_water(kinds=("Ecoulement naturel", "Canal")):
    return shapely.union_all([Polygon([q[:2] for q in poly[0]], [[q[:2] for q in r] for r in poly[1:]]).buffer(0)
        for g, p in sources.layer("surface_hydrographique") if p["nature"] in kinds and p["position_par_rapport_au_sol"] == "0"
        for poly in g["coordinates"]])


HILLS = "Parc des Buttes Chaumont"      # the park in the old quarries: a lake, and an island of rock 30 m high in it
LAKE = 58.0


def lake():
    """The one of the Buttes-Chaumont, with the hole of its island."""
    return shapely.union_all([shapely.force_2d(shapely.geometry.shape(g)).buffer(0) for g, p in sources.layer("surface_hydrographique")
        if p["cpx_toponyme_de_plan_d_eau"] == "Plan d'Eau du Parc des Buttes-Chaumont" and p["position_par_rapport_au_sol"] == "0"]).buffer(0)


# The locks of the canal: the middle of the gate that holds the water back, the way up the canal, and the level above it (from the laser
# scan). The port at the Bastille and the tunnel behind it hold one level up to the lock at the Temple.
LOCKS = [((653483.5, 6860973.5), (55, 50), 29.8), ((653553.7, 6863449.0), (-8, 16), 34.8), ((653320.0, 6863913.0), (-8, 16), 40.3),
    ((653501.6, 6864406.0), (9, 16), 46.1), ((653854.6, 6865014.0), (9, 16), 51.8)]


def water_level(x, y):
    """Of the canal."""
    return next((high for (a, b), (u, v), high in reversed(LOCKS) if (x - a) * u + (y - b) * v > 0), RIVER)


def canal():
    """All water above the Seine: the canal's beyond the first lock, from gate to gate, and the lake: [(Polygon, level)].
    And the gates: [(left, right, level below, level above)]."""
    water, gates, low = the_water(("Canal",)), [], RIVER
    cuts = []
    for middle, (u, v), high in LOCKS:
        side = np.array([-v, u]) / math.hypot(u, v)
        for part in shapely.get_parts(LineString([middle - 14 * side, middle + 14 * side]).intersection(water)):
            if part.distance(Point(middle)) < .5 and part.length > 2:
                a, b = np.array(part.coords[0]), np.array(part.coords[-1])
                gates.append((a, b, low, high))
                cuts.append(LineString([a - .5 * side * np.sign((b - a) @ side), b + .5 * side * np.sign((b - a) @ side)]))
        low = high
    reaches = [g for g in shapely.get_parts(water) if g.geom_type == "Polygon"]
    for cut in cuts:
        reaches = [q for g in reaches for q in (split(g, cut).geoms if g.intersects(cut) else [g])]
    reaches = [(g, water_level(*g.representative_point().coords[0])) for g in reaches]
    return [(g, z) for g, z in reaches if z > RIVER] + [(g, LAKE) for g in shapely.get_parts(lake()) if not g.is_empty], gates


# Gardens of the register that are parts of others, or did not exist in 1984. The big ones have an entry in parks.PARKS.
OTHER_GARDENS = ("Jardins des Champs-Élysées", "Jardin du Luxembourg", "Jardin du Carrousel", "Domaine National du Palais-Royal", "Jardin Nelson Mandela", "Jardin de la Place Jean-Paul II", "Allée Sonia Rykiel",
    "Jardin Anne Frank", "Jardin des Rosiers-Joseph Migneret", "Jardin du Clos des Blancs Manteaux Francesca Dandolo", "Jardin Arnaud Beltrame", "Jardin Berthe Weill",
    "Jardin Atlantique", "Jardin Marielle Franco", "Parc Clichy Batignolles-Martin Luther King",
    "Parc de la Villette", "Parc de Belleville", "Jardin de Reuilly - Paul Pernin", "Jardin d'Éole", "Square Marcel Mouloudji", "Jardin Luc Hoffmann", "Jardin Truillot",
    "Jardin Martha Desrumaux", "Jardin Charlotte Valandrey", "Jardin de la Folie Titon", "Jardin Damia", "Jardin Pierre-Joseph Redouté", "Jardin de la Gare de Reuilly-Julien Lauprêtre",
    "Jardin May-Picqueray", "Square Philippe Farine", "Jardin Toussaint Louverture", "Jardin des Couronnes", "Jardin Gabriële Buffet", "Jardin Jane Avril",
    "Jardin Louise Talbot et Augustin Avrial", "Jardin Hérold", "Square Édith Girard", "Square Idir",
    "Jardin de la Mémoire du Génocide des Tutsis au Rwanda", "Jardin Françoise Héritier", "Jardin Marie-Thérèse Auffray", "Jardin Cherifa")


def small_gardens(area):
    """The public gardens of the register that nobody has drawn by hand: name -> outline."""
    known = shapely.union_all([Polygon(g).buffer(.5) for g in GARDENS.values()])
    found, out = [], {}
    for g, p in sources.layer("zone_d_activite_ou_d_interet"):
        if p["nature"] == "Espace public" and (p["nature_detaillee"] in ("Parc", "Square", "Jardin public", "Jardin botanique") or p["toponyme"] in ("Esplanade des Invalides", "Esplanade Gaston Monnerville")) and p["toponyme"] not in OTHER_GARDENS:
            found.append((shapely.force_2d(shapely.geometry.shape(g)).buffer(0), p["toponyme"]))
    for g, name in sorted(found, key=lambda v: v[0].area):               # the big ones go around the small ones
        for q in shapely.get_parts(g.difference(known)) if not former.AREA.contains(g.representative_point()) else ():
            if q.area > 250 and q.area > .2 * g.area and q.intersects(box(*area)) and q.buffer(-4).area > 0:
                out[name if name not in out else "%s %d" % (name, len(out))] = list(snap(q.simplify(.15)).exterior.coords)
        known = known.union(g.buffer(.5))
    return out


def learn(whole):
    """Adds the gardens and streets of prepare() to those drawn by hand."""
    GARDENS.update(whole["gardens"])
    PAVING.extend(g for g in whole["paving"] if g not in PAVING)


def prepare(area, log=print):
    """What is worked out once for the whole map, before its sheets: the streets [(line, properties, whether they have curbs)] and the bridges."""
    sources.look_at(area)
    streets = [(l, p) for l, p in roads() if l.intersects(box(*area))]
    ok = with_curbs(streets, sources.survey())
    decks = bridges(the_water())
    log("  %d streets, %d with curbs; bridges: %s" % (len(streets), sum(ok), ", ".join(name for _, _, name in decks)))
    gardens = small_gardens(area)
    log("  %d small gardens" % len(gardens))
    # The open station yards at Saint-Lazare, Nord, Est and Lyon. The survey groups tracks in pairs.
    railways = former.tracks()
    yards = box(649150, 6864210, 653700, 6866200).union(box(653950, 6860100, 655100, 6860780))
    # In the south with all their sidings: Montparnasse, Austerlitz, Lyon with Bercy, and the line to Sceaux.
    more = shapely.union_all([box(648650, 6858400, 649900, 6860060), box(653440, 6859650, 653900, 6860330), box(654280, 6859060, 655760, 6860330), box(651040, 6858400, 651340, 6859440)])
    belt = box(647400, 6858400, 650300, 6859700)                  # the Petite Ceinture, where it is not in a tunnel
    for g, p in sources.layer("troncon_de_voie_ferree"):
        if p["position_par_rapport_au_sol"] != "0":
            continue
        line, used = shapely.force_2d(shapely.geometry.shape(g)), p["etat_de_l_objet"] == "En service"
        if used and (p["nature"] == "Voie ferrée principale" and line.intersects(yards) or p["nature"] in ("Voie ferrée principale", "LGV", "Voie de service") and line.intersects(more)) or p["nature"] == "Sans objet" and line.intersects(belt.union(more)):
            railways.append((line, p["nombre_de_voies"] or 1))
    return dict(streets=[(l, p, bool(c)) for (l, p), c in zip(streets, ok)], decks=decks, gardens=gardens, paving=reopened(), railways=railways)


def bridges(water):
    """The bridges' decks: [(Polygon, center line, name)], from bank to bank, over the low quays too."""
    pieces = {}
    for l, p in roads(0.0, True):
        name = (p["nom_collaboratif_gauche"] or "").strip()
        if name in BRIDGE_WIDTHS and l.intersection(water).length > (0 if name in CANAL_BRIDGES else 8):
            pieces.setdefault(name, []).append(l)
    out = []
    for name, axis in BRIDGE_AXES.items():
        if not pieces.pop(name, None):
            continue
        for span in (axis, SULLY_NORTH) if name == "PONT DE SULLY" else (axis,):
            line = LineString(span)
            out.append((snap(line.buffer(BRIDGE_WIDTHS[name] / 2, cap_style="flat")), line, name))
    for name, lines in pieces.items():
        # Pont Neuf is two bridges, with the tip of the island in between.
        over = shapely.union_all(lines).intersection(water.buffer(3))          # the branches at the ends do not count
        for group in shapely.get_parts(shapely.union_all([l.buffer(max(4, BRIDGE_WIDTHS[name] / 2 - 2)) for l in shapely.get_parts(over)])):
            c = shapely.get_coordinates(over.intersection(group))
            if len(c) < 2 or np.hypot(*np.ptp(c, axis=0)) < 8:
                continue
            far = np.unravel_index(np.argmax(np.hypot(*(c[:, None] - c[None]).transpose(2, 0, 1))), (len(c), len(c)))
            a, b = c[far[0]], c[far[1]]
            d = (b - a) / math.dist(a, b)
            n = np.array([-d[1], d[0]])
            middle = (a + b) / 2
            lines_ = [l for l in shapely.get_parts(shapely.line_merge(shapely.union_all(shapely.get_parts(over.intersection(group))))) if l.length > 0.6 * math.dist(a, b)]
            if len(lines_) > 1:
                # Two roadways side by side: along them, and halfway between the outer ones.
                l = max(lines_, key=lambda l: l.length)
                d = (lambda v: v / np.hypot(*v) * np.sign(v @ d))(np.array(l.coords[-1]) - l.coords[0])
                n = np.array([-d[1], d[0]])
                side, along = [np.array([(np.array(l.interpolate(.5, True).coords[0]) - middle) @ n for l in lines_]), (c - middle) @ d]
                middle = middle + n * (side.min() + side.max()) / 2 + d * (along.min() + along.max()) / 2
            half = int(math.dist(a, b) / 2 + 100)
            h = Heights(tuple(int(v) for v in (middle[0] - half, middle[1] - half, middle[0] + half, middle[1] + half)))

            def end(off, sign):
                """Along the bridge until the ground comes up to the deck: at the wall of the bank."""
                v = np.arange(4, math.dist(a, b) / 2 + 40, 0.25)
                q = middle + n * off + d * sign * v[:, None]
                down = h.at(h.deck, q) - h.at(h.ground, q) < 2.2
                return q[np.argmax(down)] if down.any() else q[-1]
            offs = np.linspace(-0.5, 0.5, 5) * BRIDGE_WIDTHS[name]
            ends = [np.array([end(o, s) for o in offs]) for s in (-1, 1)]
            for e in ends:
                # A straight end, square or slanted as the bank is.
                k = np.polyfit(offs, (e - middle) @ d, 1)
                e[:] = middle + n * offs[:, None] + d * np.polyval(k, offs)[:, None]
            poly = Polygon([ends[0][0], ends[0][-1], ends[1][-1], ends[1][0]])
            out.append((snap(poly), LineString([ends[0][2], ends[1][2]]), name))
    return out


def build(area, whole, log=print):
    """whole: from prepare()."""
    t0 = time.time()
    tell = lambda *a: log("  %5.1f s" % (time.time() - t0), *a)
    frame = box(*area)
    sources.look_at(area)
    survey = sources.survey()
    h = Heights(area)
    tell("heights")
    homes = with_passages(without_huts(houses(area, survey)))
    built = shapely.union_all([g for g, p in homes if not p["construction_legere"]], grid_size=SNAP)
    tell(len(homes), "buildings")

    scrubbed = shapely.union_all(SCRUBBED + [Polygon(GARDENS[k]) for k in LAID_OUT_ANEW])

    def lines_of(kind):
        out = [q for p, _ in survey.get(kind, []) if len(p) > 1 for q in shapely.get_parts(shapely.intersection(LineString(p), frame)) if q.geom_type == "LineString"]
        return [q for l in out for q in (shapely.get_parts(l.difference(scrubbed)) if l.intersects(scrubbed) else [l]) if q.length > 0.05]
    curbs = []
    for l in above_ground(lines_of("LimiteVoirie"), homes):
        c = l.coords
        # Tree pits and other small loops are not part of the street's shape.
        if math.dist(c[0], c[-1]) < 0.05 and Polygon(c).area < 5.0 if len(c) > 3 else l.length < 0.6:
            continue
        curbs.append(l.simplify(0.03))
    walls = [l.simplify(0.02) for l in lines_of("Mur")]
    quays = [l.simplify(0.05) for l in lines_of("QuaiFluvioMaritime")]
    rings = [LineString(r.coords) for g in shapely.get_parts(built) for r in [g.exterior, *g.interiors]]
    extra = close_gaps(curbs, walls + rings, 6.0)
    tell(len(curbs), "curbs,", len(walls), "walls,", len(extra), "gaps closed")

    water = the_water().intersection(frame)
    low = low_quays(water, h, area)
    # In the scan the ground rises to the street over some meters below the ends of the bridges.
    crossed = shapely.union_all([water, low_quays(water, h, area, RIVER + 4.5)]).buffer(2.5)
    decks = [(g.intersection(frame) if name in BRIDGE_AXES else max(shapely.get_parts(g.intersection(crossed)), key=lambda q: q.area), line, name) for g, line, name in whole["decks"] if g.intersects(crossed)]
    tell(len(decks), "bridges")
    ours = SCRUBBED + COBBLED_ANEW + [q for g in PAVING for q in (Polygon(g.exterior), *(Polygon(i) for i in g.interiors))] + [Polygon(GARDENS[k]) for k in (*OUTLINED, *whole["gardens"])]
    outline = [frame.exterior, built.boundary, water.boundary, lake().boundary.intersection(frame), Polygon(PAVED).exterior, RETAINED.boundary.intersection(frame)] + [g.exterior for g, _, _ in decks]
    # On these bridges our own curbs take the place of the survey's.
    known = shapely.union_all([g for g, _, name in decks if name in ROADWAYS])
    outline += [roadways(l, name).boundary.intersection(g) for g, l, name in decks if name in ROADWAYS]
    outline += [g.exterior.intersection(frame) for g in ours if g.intersects(frame)] + [LineString(c) for c in CUTS]
    survey_lines = [q for l in curbs + walls + quays + extra for q in (shapely.get_parts(l.difference(known)) if l.intersects(known) else [l]) if q.length > 0.02]
    net = shapely.union_all([snap(l) for l in survey_lines + outline], grid_size=SNAP)
    lanes = [(l, p, ok and not down_by_the_river(l.intersection(frame), p, low)) for l, p, ok in whole["streets"] if l.intersects(frame)]
    faces = [f for f in polygonize(net) if f.area > 0.02]
    railways = [(l, count) for l, count in whole["railways"] if l.intersects(frame)]
    r = dict(area=area, survey=survey, extra=extra, homes=homes, built=built, water=water, h=h, decks=decks, lanes=lanes, low=low, railways=railways)
    kinds = classify(faces, r)
    tell(len(faces), "faces")
    # Where the survey has no curb, sidewalk and street are still one: part them by the width of the street.
    cut = add_curbs(faces, kinds, r, curbs + extra)
    net = shapely.union_all([net] + [snap(g.boundary) for g in cut], grid_size=SNAP)
    faces = [f for f in polygonize(net) if f.area > 0.02]
    kinds = classify(faces, r, cut)
    tell(len(faces), "faces with", len(cut), "sidewalks made up")
    faces, kinds = river_edge(faces, kinds, r)
    tell(len(faces), "faces with the low quays")
    r.update(faces=faces, kinds=open_streets(np.array(faces, dtype=object), kinds, r))
    return r


def above_ground(curbs, homes):
    """The survey also has the curbs of the streets below Les Halles. They run through houses, and so do lines that go on from them."""
    L = np.array(curbs, dtype=object)
    near = np.flatnonzero(shapely.intersects(L, TUNNELS))
    H = np.array([g.buffer(-0.5) for g, p in homes if not p["construction_legere"] and g.intersects(TUNNELS)], dtype=object)
    if not len(near) or not len(H):
        return curbs
    i, j = STRtree(L[near]).query(H, predicate="intersects")
    below = np.bincount(j, shapely.length(shapely.intersection(L[near[j]], H[i])), len(near)) > 1.0
    ends = [{tuple(np.round(l.coords[q], 1)) for q in (0, -1)} for l in L[near]]
    while True:
        known = set().union(*(e for e, b in zip(ends, below) if b))
        more = np.array([b or not known.isdisjoint(e) for e, b in zip(ends, below)])
        if (more == below).all():
            return list(np.delete(L, near[below]))
        below = more


def edges(polygons):
    """Every side of the polygons as a line, and the number of its polygon."""
    ring, of = shapely.get_rings(polygons, return_index=True)
    p, at = shapely.get_coordinates(ring, return_index=True)
    same = at[1:] == at[:-1]
    return shapely.linestrings(np.stack([p[:-1][same], p[1:][same]], axis=1)), of[at[:-1][same]]


def open_streets(F, kinds, r):
    """No wall stands across a street, on its roadway or before a bridge."""
    kinds = kinds.copy()
    roads = np.array([l for l, p, _ in r["lanes"] if (p.get("position_par_rapport_au_sol") or "0") in ("0", "1")], dtype=object)
    walls = np.flatnonzero((kinds == WALL) & (shapely.area(F) < 40))
    W = F[walls]
    crossed = np.zeros(len(W), bool)
    i, j = STRtree(roads).query(W, predicate="intersects")
    thick = 2 * shapely.area(W) / shapely.length(W)          # the parapets of some bridges are 6 cm wide
    crossed[i[shapely.length(shapely.intersection(W[i], roads[j])) > np.minimum(0.15, thick[i] * .7)]] = True

    mine, of = edges(W)

    def beside(those):
        """The share of each wall's outline that touches them."""
        its = edges(F[np.isin(kinds, those)])[0]
        i, j = STRtree(its).query(mine, predicate="dwithin", distance=0.06)
        part = shapely.length(shapely.intersection(mine[i], shapely.buffer(its[j], 0.06, quad_segs=2)))
        part = np.minimum(np.bincount(i, part, len(mine)), shapely.length(mine))
        return np.bincount(of, part, len(W)) / shapely.length(W)
    road = beside((STREET, BRIDGE))
    walk = beside((SIDEWALK, COURT, LANE, BRIDGE_WALK))
    bridges = shapely.union_all([g for g, _, _ in r["decks"]])
    mouth = (shapely.distance(W, bridges) < 3.0) & (shapely.length(W) < 30.0)      # not the parapets of the quays
    open_ = crossed | (road > 0.7) | mouth & (road + walk > 0.8)
    on = shapely.within(shapely.point_on_surface(W), bridges)
    drive = crossed | (road >= walk)
    kinds[walls[open_]] = np.where(on, np.where(drive, BRIDGE, BRIDGE_WALK), np.where(drive, STREET, SIDEWALK))[open_]
    quay_landings(F, kinds)
    return kinds


def quay_landings(F, kinds):
    """Keep the sidewalk, parapet and low bank separate at the bends on Île Saint-Louis."""
    # The strips below the parapet of Quai d'Orléans. The scan can join them to the top of the wall.
    kinds[(kinds == SIDEWALK) & shapely.contains_xy(F, 652611.1, 6861475.05)] = QUAY
    for x, y in ((652611.11, 6861474.65), (652600, 6861475.25)):
        kinds[(kinds == WALL) & shapely.contains_xy(F, x, y)] = QUAY
    # The tip of the quay wall in the outside lane where Pont de Sully meets Boulevard Henri IV.
    kinds[(kinds == WALL) & shapely.contains_xy(F, 652957.3, 6861301.6)] = STREET


def on_cores(work, those):
    """[work(a) for a in those] on several cores: shapely lets the others run while it calculates."""
    with ThreadPoolExecutor(CORES) as pool:
        return list(pool.map(work, those))


def outline(mask, area):
    """The pixels of a mask (50 cm) as smooth polygons."""

    def rows(first):
        out = []
        for i in first + np.flatnonzero(mask[first:first + 100].any(axis=1)):
            edge = np.flatnonzero(np.diff(np.concatenate([[0], mask[i].astype(np.int8), [0]])))
            y = area[3] - i * 0.5
            out += [box(area[0] + a * 0.5, y - 0.5, area[0] + b * 0.5, y) for a, b in zip(edge[::2], edge[1::2])]
        return shapely.union_all(out, grid_size=0.1)
    shape = shapely.union_all(on_cores(rows, range(0, len(mask), 100)), grid_size=0.1).buffer(0.6).buffer(-1.2).buffer(0.6)
    # Simplified between fixed lines every 100 m, so that it comes out the same in neighbouring sheets.
    pieces = [q for ring in shapely.get_rings(shapely.get_parts(shape)) for q in between_lines(ring)]
    faces = np.array(list(polygonize(shapely.union_all(shapely.simplify(pieces, 0.9), grid_size=SNAP))) or [Polygon()], dtype=object)
    out = shapely.union_all(faces[shapely.area(shapely.intersection(faces, shape)) > 0.5 * shapely.area(faces)])
    if abs(out.area - shape.area) > 0.05 * shape.area + 100:
        raise ValueError("an outline lost its shape: %.0f m2 instead of %.0f" % (out.area, shape.area))
    return out


def between_lines(ring, step=100):
    """The ring's pieces between the lines every `step` m from north to south and from west to east."""
    p = shapely.get_coordinates(ring)[:-1]
    p = np.roll(p, -np.lexsort(p.T)[0], axis=0)
    p = np.vstack([p, p[:1]])
    tile = np.floor(p / step)
    pieces, first = [], 0
    points = []
    for k in np.flatnonzero((tile[1:] != tile[:-1]).any(axis=1)):
        a, b = p[k], p[k + 1]
        cuts = sorted((step * max(tile[k, i], tile[k + 1, i]) - a[i]) / (b[i] - a[i]) for i in (0, 1) if tile[k, i] != tile[k + 1, i])
        points += list(p[first:k + 1])
        first = k + 1
        for t in cuts:
            points.append(np.round(a + (b - a) * t, 2))
            pieces.append(points)
            points = [points[-1]]
    pieces.append(points + list(p[first:]))
    if len(pieces) > 1:
        pieces[0] = pieces.pop() + pieces[0][1:]
    return [q for q in (LineString(v) for v in pieces if len(v) > 1) if q.length > 0]


def by_the_water(water, area):
    """Two masks: within 25 m of the water, and the water."""
    parts = shapely.get_parts(water)
    islands = [Polygon(ring) for g in parts for ring in g.interiors]            # painted over the water around them
    label = paint(np.array([*parts, *islands], dtype=object), range(len(parts) + len(islands)), area)
    wet = (label >= 0) & (label < len(parts))
    return ndimage.distance_transform_edt(~wet) < 50, wet


def low_quays(water, h, area, highest=LOW_QUAY):
    """The banks down by the river, from the laser scan."""
    bank, wet = by_the_water(water, area)
    low = outline(bank & ~wet & (h.ground < highest), area)
    low = shapely.union_all([*(g for g in shapely.get_parts(low) if g.area > 25), *(g for g in BELOW if g.within(box(*area)))])
    return low.union(low.buffer(2.0).intersection(water.buffer(2.0)))             # down to the water


def surfaces(g):
    """Without the lines and points that cutting can leave behind."""
    return MultiPolygon([q for q in shapely.get_parts(shapely.get_parts(g)) if q.geom_type == "Polygon"])


def river_edge(faces, kinds, r):
    """Tells the low quays by the water from the street above, where the survey has no line between them, and puts a
    parapet along every edge that people could fall from."""
    h, area, water = r["h"], r["area"], r["water"]
    low, bank = r["low"], by_the_water(water, area)[0]
    drop = ndimage.maximum_filter(h.ground, 9) - ndimage.minimum_filter(h.ground, 9)
    steep = outline(ndimage.binary_dilation(bank & (drop > 2.2), iterations=2), area)
    # Not the sidewalk along the houses, where the street itself is as low as a quay.
    F = np.array(faces, dtype=object)
    street = shapely.union_all(F[(np.asarray(kinds) == STREET) & shapely.intersects(F, low)])
    parts = shapely.get_parts(shapely.difference(low, street, grid_size=SNAP))
    at_houses = shapely.length(shapely.intersection(shapely.boundary(parts), shapely.buffer(r["built"], 0.6)))
    low = shapely.union_all(parts[(at_houses < 5.0) | (shapely.distance(parts, water) < 1.0)], grid_size=SNAP)
    # Where a bank rises to the street without a line in the survey: its upper part is sidewalk.
    faces, kinds = list(faces), list(kinds)
    for i in [i for i, k in enumerate(kinds) if k == QUAY and faces[i].area > 40]:
        parts = np.array([q for q in shapely.get_parts(shapely.difference(faces[i], low, grid_size=SNAP)) if q.geom_type == "Polygon" and q.area > 20 and 2 * q.area / q.length > 1.0], dtype=object)
        if len(parts):
            up = parts[levels(parts, shapely.area(parts), area, h.ground, np.zeros(len(parts))) > LOW_QUAY + 1.2]
            if len(up):
                rest = [q for q in shapely.get_parts(shapely.difference(faces[i], shapely.union_all(up), grid_size=SNAP)) if q.geom_type == "Polygon" and q.area > 0.02] or [Polygon()]
                faces[i] = rest[0]
                faces += [*rest[1:], *up]
                kinds += [QUAY] * (len(rest) - 1) + [SIDEWALK] * len(up)
    F, kinds = np.array(faces, dtype=object), np.array(kinds)
    under = shapely.union_all([low, water, *F[kinds == QUAY]], grid_size=SNAP)
    edge = under.buffer(0.45, join_style="mitre", mitre_limit=2).intersection(steep)
    keep_off = [g.buffer(0.3) for g, _, _ in r["decks"]] + [g.buffer(0.7) for g in F[(kinds == WALL) & (shapely.intersects(F, steep)) & ~shapely.intersects(F, low)]]
    edge = edge.difference(shapely.union_all(keep_off))
    shapely.prepare(low), shapely.prepare(edge)
    open_ = np.isin(kinds, (SIDEWALK, COURT, GARDEN, LANE))
    touched = (open_ | (kinds == WALL)) & (shapely.intersects(F, low) | open_ & shapely.intersects(F, edge))
    out, out_kinds = list(F[~touched]), list(kinds[~touched])

    def put(g, kind):
        for q in shapely.get_parts(shapely.get_parts(g)):
            if q.geom_type == "Polygon" and q.area > 0.02:
                out.append(q)
                out_kinds.append(kind)
    for f, k in zip(F[touched], kinds[touched]):
        put(shapely.intersection(f, low, grid_size=SNAP), QUAY)
        f = surfaces(shapely.difference(f, low, grid_size=SNAP))
        if k != WALL:
            put(shapely.intersection(f, edge, grid_size=SNAP), WALL)
            f = shapely.difference(f, edge, grid_size=SNAP)
        put(f, k)
    return out, np.array(out_kinds)


def roads(min_width=2.5, walks=False):
    """Center lines of the streets that cars used in 1984, tunnels aside: [(LineString, properties)].

    Many of them are closed to cars today. Everything wide enough to drive counts as a street here."""
    out, like = [], {}
    corner = lambda g, k: tuple(round(v) for v in g["coordinates"][k][:2])
    for g, p in sources.layer("troncon_de_route"):
        name = p["nom_voie_ban_gauche"]
        if name == "Place de la République":
            like[name] = p
            a, b = [np.array(q[:2]) - REPUBLIQUE for q in (g["coordinates"][0], g["coordinates"][-1])]
            sense = "Sens direct" if a[0] * b[1] > a[1] * b[0] else "Sens inverse"
            p = {**p, "nombre_de_voies": 4, "largeur_de_chaussee": 13.0, "sens_de_circulation": sense, "acces_vehicule_leger": "Libre", "ours": True}
        elif p["nom_collaboratif_gauche"] in WIDTHS:
            lanes, width = WIDTHS[p["nom_collaboratif_gauche"]]
            p = {**p, "nombre_de_voies": lanes, "largeur_de_chaussee": width}
        elif p["nom_collaboratif_gauche"] in REOPENED:
            p = {**p, "acces_vehicule_leger": "Libre", "ours": True}
        # New bridges: over the tracks at Pont Cardinet, and over the Seine between the stations of Austerlitz and Lyon.
        if name == "Rue Mère Teresa" or p["nom_collaboratif_gauche"] == "PONT CHARLES DE GAULLE" or (corner(g, 0), corner(g, -1)) in CLOSED:
            continue
        if p["position_par_rapport_au_sol"] in ("0", "1", "2"):
            line = LineString([q[:2] for q in g["coordinates"]])
            if former.closed(line, name) or p["nature"] == "Bretelle" and line.intersects(SLIPS) or p["acces_vehicule_leger"] != "Libre" and line.within(FAIR):
                continue
        if corner(g, 0) in UNNAMED:
            p = {**p, "nom_collaboratif_gauche": UNNAMED[corner(g, 0)]}
        if name in REBUILT:
            like[name] = p
            continue
        if p["nature"].startswith(("Route", "Rond", "Bretelle") + (("Sentier",) if walks else ())) and not p["fictif"]:
            if p["position_par_rapport_au_sol"] in ("0", "1", "2") and (p["largeur_de_chaussee"] or 0) >= min_width:
                line = LineString([q[:2] for q in g["coordinates"]])
                a, b = (SHORTER.get(corner(g, k), 0.0) for k in (0, -1))
                out.append((shapely.ops.substring(line, a, line.length - b) if a or b else line, p))
    for name, points, lanes, width, both in OURS:
        out.append((LineString(points), {**like[name], "nombre_de_voies": lanes, "largeur_de_chaussee": width, "sens_de_circulation": "Double sens" if both else "Sens direct",
            "acces_vehicule_leger": "Libre", "importance": "4", "position_par_rapport_au_sol": "0", "ours": True}))
    return out


def reopened():
    """The roadways of those streets, and others without traffic."""
    lines = [l.buffer(p["largeur_de_chaussee"] / 2) for l, p in roads() if p["nom_collaboratif_gauche"] in REOPENED]
    # A lane from the Boulevard de Bercy to the quay, over what covers a tunnel today; Avenue du Général Lemonnier, which crossed the Tuileries; Avenue de Marigny and
    # Avenue Dutuit and Avenue Edward Tuck, where they cross the edge of a garden.
    lines += [l.buffer(min(p["largeur_de_chaussee"] / 2, 3.5), cap_style="flat") for l, p in roads() if p["cleabs"] in ("TRONROUT0000000000201001", "TRONROUT0000002203013996", "TRONROUT0000000000187407", "TRONROUT0000000000188404", "TRONROUT0000002274751056")]
    # The ring road, between the end of its viaduct and its tunnel, and the outer half of the Quai de Bercy: nobody drives there but the player.
    ring = [LineString([q[:2] for q in g["coordinates"]]) for g, p in sources.layer("troncon_de_route") if p["nature"] == "Type autoroutier" and p["position_par_rapport_au_sol"] == "0"]
    lines += [l.buffer(5.7, cap_style="flat") for l in ring if l.within(SLIPS)]
    lines.append(LineString(here((2966, 2722), (2978, 2741), (3046, 2855), (3098, 2937), (3112, 2952))).buffer(3.6, cap_style="flat"))
    return [snap(g.simplify(.1)) for g in shapely.get_parts(shapely.union_all(lines).difference(INSURGES.union(LineString(BRIDGE_AXES["PONT NATIONAL"]).buffer(BRIDGE_WIDTHS["PONT NATIONAL"] / 2, cap_style="flat"))))]


def down_by_the_river(l, p, low):
    """The service roads of the low quays; only the Voie Pompidou was a street for cars there."""
    return p["acces_vehicule_leger"] != "Libre" and p["nom_voie_ban_gauche"] not in (None, "Voie Georges Pompidou") and l.intersection(low.buffer(1.0)).length > 0.5 * l.length


def with_curbs(streets, survey):
    """False for the streets that belong to people on foot, level from wall to wall."""
    lines = np.array([l for l, _ in streets], dtype=object)
    curbs = np.array([LineString(q) for q, _ in survey["LimiteVoirie"] if len(q) > 1], dtype=object)
    around = shapely.buffer(lines, [max(6.5, (p["largeur_de_chaussee"] or 0) / 2 + 2.5) for _, p in streets], cap_style="flat")
    a, b = STRtree(curbs).query(around, predicate="intersects")
    shapely.prepare(around)
    length = np.bincount(a, shapely.length(shapely.intersection(curbs[b], around[a])), len(lines))
    need = np.array([0.6 if p["acces_vehicule_leger"] == "Libre" else 1.1 for _, p in streets])
    main = np.array([bool(p.get("ours")) or p["acces_vehicule_leger"] == "Libre" and int(p["importance"]) <= 4 and (p["largeur_de_chaussee"] or 0) >= 9 for _, p in streets])
    return main | (length > need * shapely.length(lines))


def add_curbs(faces, kinds, r, curbs):
    """Sidewalks for the street faces that reach the houses or the river: what lies beyond the width of the street."""
    solid = STRtree(shapely.buffer(np.concatenate([shapely.get_parts(r["built"]), shapely.get_parts(r["water"])]), 0.1))
    beside = lambda line: shapely.length(shapely.intersection(line, shapely.union_all(solid.geometries[solid.query(line)])))
    road = shapely.union_all([l.buffer(max(p["largeur_de_chaussee"], 3.0) / 2 + 0.4) for l, p, ok in r["lanes"] if ok])
    road = road.buffer(4).buffer(-4)                   # round corners at the crossings
    tree = STRtree(np.array(curbs, dtype=object))
    tree.query(road), solid.query(road)                # builds them, before several cores ask

    def walk(job):
        f, part = job
        part = part.buffer(0.97, join_style="mitre", mitre_limit=2).intersection(f)
        if part.is_empty or beside(part.boundary) < 1.5:
            return None
        return part.difference(shapely.clip_by_rect(road, *part.buffer(1.0).bounds)).simplify(0.05)
    jobs = []
    for f in (f for f, k in zip(faces, kinds) if k == STREET):
        if beside(f.boundary) >= 5:
            lines = shapely.union_all(tree.geometries[tree.query(f, predicate="intersects")])
            rest = f.difference(road).difference(lines.buffer(0.35, quad_segs=2))
            for part in shapely.get_parts(rest.buffer(-0.6)):
                if not part.is_empty:
                    # Only the piece of the street around it: the streets of a whole quarter are one face.
                    jobs.append((shapely.clip_by_rect(f, *part.buffer(3.0).bounds), part))
    return [g for g in on_cores(walk, jobs) if g is not None and not g.is_empty]


def paint(F, order, area, scale=2):
    """A picture of the area with the number of the face at every pixel."""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = area
    im = Image.new("I", ((x1 - x0) * scale, (y1 - y0) * scale), -1)
    d = ImageDraw.Draw(im)
    for k in order:
        if shapely.is_empty(F[k]):
            continue
        c = shapely.get_coordinates(shapely.get_exterior_ring(F[k]))
        d.polygon(((c - (x0, y1)) * (scale, -scale)).ravel().tolist(), fill=int(k))
    return np.array(im)


def nested(F, kinds=None):
    """In which order to paint faces: the ones in the holes of others after those. Houses come after what lies beside them. This must not depend on
    how large a face is: two sheets see different parts of it, and would give the pixels along a house to different faces."""
    rings = np.flatnonzero(shapely.get_num_interior_rings(F) > 0)
    around = np.array([shapely.polygons(shapely.get_exterior_ring(F[k])) for k in rings], dtype=object)
    depth = np.zeros(len(F), int)
    if len(rings):
        a, b = STRtree(around).query(shapely.point_on_surface(F), predicate="within")
        np.add.at(depth, a[rings[b] != a], 1)
    kinds = np.zeros(len(F), int) if kinds is None else np.asarray(kinds)
    low = np.round(shapely.bounds(F)[:, :2], 1)
    return np.lexsort((low[:, 1], low[:, 0], kinds, kinds == HOUSE, depth))


def levels(F, size, area, raster, fallback):
    """The middle height of each face."""
    label = paint(F, nested(F), area)
    out = np.array(ndimage.median(raster, label, np.arange(len(F))))
    seen = np.bincount(label[label >= 0], minlength=len(F)) > 3
    return np.where(seen, out, fallback)


def classify(faces, r, cut=()):
    """What each face is, in this order of certainty. cut: sidewalks that the survey does not have."""
    n = len(faces)
    survey, water, h = r["survey"], r["water"], r["h"]
    F = np.array(faces, dtype=object)
    tree = STRtree(F)
    kinds = np.full(n, -1)
    inside = shapely.point_on_surface(F)
    xy = shapely.get_coordinates(inside)
    area = shapely.area(F)
    # Thickness of a face: long thin ones between two lines of a wall are the wall itself.
    thick = 2 * area / np.maximum(shapely.length(F), 0.01)

    solid = np.array([g for g, p in r["homes"] if not p["construction_legere"]], dtype=object)
    kinds[STRtree(solid).query(inside, predicate="within")[0]] = HOUSE
    ground = levels(F, area, r["area"], h.ground, h.at(h.ground, xy))
    wet = shapely.within(inside, water)
    on_bridge = np.zeros(n, bool)
    if r["decks"]:
        on_bridge[STRtree([g for g, _, _ in r["decks"]]).query(inside, predicate="within")[0]] = True
    kinds[wet & (ground < RIVER + 0.9) & ~on_bridge] = WATER
    # Above the locks the canal rises several metres above the Seine.
    high = wet & (ground >= RIVER + 0.9) & ~on_bridge
    if high.any():
        kinds[high & shapely.within(inside, the_water(("Canal",)))] = WATER
    kinds[shapely.within(inside, lake())] = WATER
    made = np.zeros(n, bool)
    if len(cut):
        made[STRtree(list(cut)).query(inside, predicate="within")[0]] = True

    # Streets: center lines run along the middle of these faces for much of their length.
    L = np.array([l for l, _, _ in r["lanes"]] or [LineString()], dtype=object)
    line, face = tree.query(L, predicate="intersects")
    used = np.unique(face)
    inner = np.empty(n, dtype=object)
    inner[used] = shapely.buffer(F[used], -1.0, quad_segs=1)
    length = shapely.length(shapely.intersection(inner[face], L[line]))
    curbed = np.array([ok for _, _, ok in r["lanes"]] or [False])[line]
    with_curbs = np.bincount(face[curbed], length[curbed], n)
    without = np.bincount(face[~curbed], length[~curbed], n)
    half = 0.5 * shapely.length(F)
    free = (kinds == -1) & ~made
    kinds[free & (with_curbs > 0.2 * half) & (with_curbs > 3.0) & (with_curbs > 0.5 * without)] = STREET
    # Crossroads that hang together with the edge of a whole quay, and those between the arms of a wide street.
    wide = np.array([ok and p["largeur_de_chaussee"] >= 6.5 for _, p, ok in r["lanes"]] or [False])[line]
    main = np.bincount(face[wide], length[wide], n)
    kinds[(kinds == -1) & ~made & ((main > 40.0) & (main > 0.08 * half) | (main >= 10.0) & (thick >= 6.0) & (area < 1000.0))] = STREET
    kinds[(kinds == -1) & ~made & (without > 0.2 * half) & (without > 3.0)] = LANE
    kinds[on_bridge & (kinds == STREET)] = BRIDGE
    kinds[on_bridge & (kinds != BRIDGE)] = BRIDGE_WALK
    for g, l, name in r["decks"]:
        if name in ROADWAYS:
            kinds[shapely.within(inside, g)] = BRIDGE_WALK
            kinds[shapely.within(inside, g) & shapely.within(inside, roadways(l, name))] = BRIDGE

    walls = np.array([LineString(p) for p, _ in survey["Mur"] if len(p) > 1], dtype=object)
    wall_tree = STRtree(walls)
    wall_tree.query(Point(0, 0))                       # builds it, before several cores ask

    def is_wall(k):
        ring = F[k].exterior
        near = wall_tree.query(ring, predicate="dwithin", distance=0.05)
        return len(near) > 0 and shapely.union_all(walls[near]).buffer(0.06).intersection(ring).length > 0.6 * ring.length
    thin = np.flatnonzero((thick < 0.75) & (kinds == -1) & ~made)
    kinds[thin[np.array(on_cores(is_wall, thin), bool)]] = WALL
    # Faces that touch a street or its sidewalks belong to the open city; the rest are courts.
    a, b = tree.query(F, predicate="touches")
    shared = shapely.length(shapely.intersection(shapely.boundary(F[a]), shapely.boundary(F[b])))
    ok = shared > 0.3
    a, b, shared = a[ok], b[ok], shared[ok]
    # The parapet of a bridge, where the survey has it beside the bridge: no walls in the river.
    if on_bridge.any():
        s = np.isin(kinds[b], (WATER, BRIDGE, BRIDGE_WALK))
        beside = np.bincount(a[s], shared[s], n) > 0.7 * shapely.length(F)
        kinds[(kinds == WALL) & beside & (shapely.distance(F, shapely.union_all([g for g, _, _ in r["decks"]])) < 3.0)] = WATER
    # The low quays: down by the water.
    low = np.isin(kinds, (-1, LANE, STREET)) & (ground < LOW_QUAY) & ~wet
    by_river = np.zeros(n, bool)
    by_river[low] = shapely.distance(F[low], water) < 15.0            # some avenues lie just as low, beyond the street above the quay
    low &= by_river | (kinds != STREET)
    quay = np.zeros(n, bool)
    quay[b[kinds[a] == WATER]] = True
    quay[b[np.isin(kinds[a], (BRIDGE_WALK, BRIDGE)) & by_river[b]]] = True
    for _ in range(4):
        quay &= low
        quay[b[quay[a]]] = True
    kinds[quay & low] = QUAY
    open_ = np.isin(kinds, (STREET, LANE)) | made
    for _ in range(3):
        reach = np.zeros(n, bool)
        reach[b[open_[a]]] = True
        open_ |= reach & (kinds == -1)
    kinds[(kinds == -1) & open_] = SIDEWALK
    kinds[kinds == -1] = COURT
    for name in LAID_OUT_ANEW:
        kinds[(kinds != HOUSE) & shapely.within(inside, Polygon(GARDENS[name]))] = COURT
    paving = shapely.union_all(PAVING)
    kinds[(kinds != HOUSE) & shapely.within(inside, paving)] = STREET
    kinds[(kinds != HOUSE) & ~shapely.within(inside, paving) & shapely.within(inside, shapely.union_all(SCRUBBED))] = SIDEWALK
    kinds[(kinds == SIDEWALK) & shapely.within(inside, shapely.union_all([former.QUARTERS[k] for k in former.YARDS]))] = COURT
    kinds[(kinds != HOUSE) & shapely.within(inside, shapely.union_all(TRENCHES))] = COURT
    kinds[np.isin(kinds, (COURT, SIDEWALK)) & shapely.within(inside, shapely.union_all(COBBLED))] = LANE
    for name, g in GARDENS.items():
        g = Polygon(g)
        kinds[np.isin(kinds, (COURT, SIDEWALK, LANE) if name in WITH_LANES else (COURT,) if name.startswith("breteuil_n") else (COURT, SIDEWALK)) & shapely.within(inside, g) & (area > 12) & (thick > 0.8)] = GARDEN
    kinds[np.isin(kinds, (COURT, GARDEN)) & shapely.within(inside, Polygon(PAVED))] = SIDEWALK
    # The stone apron at the end of the canal in Square Frédérick Lemaître.
    kinds[(kinds == COURT) & shapely.within(inside, box(653574, 6863398, 653582, 6863403))] = SIDEWALK
    # In 1984 the square in front of Notre-Dame was open and flat.
    kinds[np.isin(kinds, (COURT, WALL, HOUSE)) & shapely.within(inside, Polygon(PARVIS))] = SIDEWALK
    kinds[(kinds != HOUSE) & shapely.within(inside, RETAINED)] = WALL
    # Slivers left over from the cutting go with their biggest neighbour.
    first = {}
    for i, j, l in sorted(zip(a, b, shared), key=lambda v: v[2]):
        if kinds[j] != HOUSE:
            first[i] = j
    for k in np.flatnonzero((thick < 0.12) & (kinds != WALL) & (kinds != HOUSE)):
        if k in first:
            kinds[k] = kinds[first[k]]
    return kinds


PARVIS = [(652143, 6861732), (652237, 6861690), (652217, 6861652), (652203, 6861613), (652190, 6861622), (652160, 6861640), (652132, 6861683), (652123, 6861693)]
# Stone all around Notre-Dame, without a line in the survey.
PAVED = [(652211, 6861645), (652241, 6861629), (652244, 6861633), (652281, 6861613), (652298, 6861604), (652327, 6861592), (652342, 6861591), (652355, 6861597), (652363, 6861605), (652367, 6861620), (652364, 6861631), (652385, 6861660), (652246, 6861713)]
# Parks and squares with lawns: rough outlines, the faces inside them count. See parks.py for what is in them.
GARDENS = {
    "republique_west": [at_republique(u, v) for u, v in ((-97, -21), (-39, -21), (-33, 0), (-39, 27), (-97, 27))],
    "republique_east": [at_republique(u, v) for u, v in ((39, -21), (111, -21), (111, 27), (39, 27), (33, 0))],
    "notre_dame": [(652258, 6861590), (652290, 6861520), (652440, 6861470), (652470, 6861500), (652440, 6861600), (652375, 6861632), (652372, 6861590), (652262, 6861612)],
    "viviani": [(652062, 6861492), (652150, 6861492), (652165, 6861560), (652130, 6861592), (652085, 6861590), (652060, 6861560)],
    "cluny": [(651800, 6861372), (651915, 6861330), (651925, 6861420), (651800, 6861455)],
    "vert_galant": [(651535, 6862085), (651590, 6862075), (651625, 6862110), (651560, 6862170)],
    "saint_jacques": [(652150, 6862150), (652225, 6862130), (652260, 6862235), (652155, 6862235)],
    "luxembourg": [(651012, 6860990), (651012, 6861160), (651022, 6861180), (651113, 6861202), (651113, 6861137), (651195, 6861117), (651195, 6861165), (651296, 6861165), (651318, 6861148), (651318, 6861080),
        (651395, 6861080), (651414, 6861080), (651414, 6861222), (651420, 6861222), (651440, 6861212), (651505, 6861165), (651570, 6861050), (651592, 6860990),
        (651584, 6860954), (651581, 6860932), (651551, 6860851), (651486, 6860874), (651479, 6860874), (651473, 6860872), (651467, 6860867), (651463, 6860860), (651455, 6860727),
        (651498, 6860713), (651476, 6860652), (651389, 6860683), (651379, 6860683), (651377, 6860693), (651367, 6860696), (651320, 6860699), (651313, 6860695), (651311, 6860687),
        (651049, 6860699), (651036, 6860706), (651010, 6860748)],
    "tuileries": [(650590, 6863045), (650702, 6862989), (650792, 6862944), (650860, 6862911), (650944, 6862869), at_lemonnier(20, 14.5), at_lemonnier(300, 14.5), (650846, 6862553), (650779, 6862584), (650590, 6862674)],
    "carrousel_north": [(650991, 6862782), (650944, 6862683), (651024, 6862648), (651080, 6862648), (651100, 6862638), (651120, 6862648), (651150, 6862690), (651130, 6862716), (651080, 6862741)],
    "carrousel_south": [(650935, 6862669), (650897, 6862590), (650910, 6862571), (650990, 6862540), (651055, 6862530), (651075, 6862515), (651085, 6862536), (651068, 6862572), (651030, 6862598), (651012, 6862635)],
    "palais_royal": [(651335, 6862852), (651440, 6862852), (651500, 6863010), (651360, 6863010)],
    "halles": [(651752, 6862826), (651800, 6862802), (651868, 6862774), (651915, 6862766), (651985, 6862768), (652048, 6862720), (652020, 6862592), (651972, 6862600), (651925, 6862614), (651905, 6862640),
        (651848, 6862661), (651790, 6862686), (651768, 6862700), (651822, 6862725), (651828, 6862765), (651800, 6862785), (651752, 6862796)],
    "oratoire_west": [(651428, 6862601), (651440, 6862602), (651494, 6862580), (651497, 6862558), (651490, 6862549), (651425, 6862574)],
    "oratoire_east": [(651517, 6862560), (651528, 6862561), (651552, 6862546), (651540, 6862538), (651518, 6862545)],
    "colonnade_north": [(651582, 6862536), (651604, 6862527), (651577, 6862441), (651560, 6862446), (651573, 6862480), (651583, 6862520)],
    "colonnade_south": [(651553, 6862420), (651566, 6862417), (651536, 6862332), (651490, 6862351), (651491, 6862358), (651521, 6862351)],
    "infante_west": [(651346, 6862367), (651364, 6862403), (651424, 6862383), (651414, 6862353)],
    "infante_east": [(651450, 6862374), (651487, 6862362), (651486, 6862346), (651446, 6862353)],
    "laurent_prache": [(651102, 6861789), (651108, 6861803), (651140, 6861797), (651136, 6861783), (651121, 6861780)],
    "desruelles": [(651118, 6861746), (651121, 6861738), (651160, 6861724), (651214, 6861707), (651222, 6861745), (651206, 6861734), (651160, 6861742), (651130, 6861749)],
    "ecoles": [(651925, 6861210), (651980, 6861210), (651980, 6861250), (651925, 6861250)],
    "ile_de_france": [(652440, 6861490), (652490, 6861480), (652490, 6861560), (652450, 6861560)],
    "tino_rossi": [(652408, 6861362), (652530, 6861362), (652530, 6861455), (652408, 6861455)],
    "invalides_front": [(649489, 6862224), (649676, 6862215), (649676, 6862130), (649481, 6862131)],
    # The middle of the Avenue de Breteuil.
    "breteuil_north": [(649512, 6861670), (649554, 6861670), (649541, 6861512), (649510, 6861512)],
    "breteuil_nave": [(649508, 6861500), (649540, 6861500), (649534, 6861404), (649500, 6861404)],
    "breteuil_narrow": [(649492, 6861362), (649526, 6861362), (649512, 6861200), (649482, 6861200)],
    "breteuil_south": [(649485, 6861186), (649507.5, 6861184), (649501, 6861086.7), (649477.7, 6861088)],
    "foch_north": [(647560, 6863903), (647750, 6863930), (647900, 6863949), (648030, 6863967), (648075, 6863968), (648040, 6863983), (648005, 6863993), (647900, 6863983), (647750, 6863957), (647560, 6863927)],
    "foch_south": [(647560, 6863856), (647750, 6863885), (647900, 6863907), (648010, 6863924), (648060, 6863932), (648035, 6863905), (648018, 6863893), (647900, 6863873), (647720, 6863846), (647560, 6863820)]}
OUTLINED = ("tuileries", "carrousel_north", "carrousel_south", "halles", "oratoire_west", "oratoire_east", "colonnade_north", "colonnade_south", "infante_west", "infante_east",
    "laurent_prache", "desruelles", "invalides_front", "breteuil_south", "foch_north", "foch_south", "republique_west", "republique_east")       # exactly so, the survey has no line there
WITH_LANES = ("invalides_front", HILLS, "Parc Georges Brassens", "Parc de la Hauteur", "Jardin de l'Abondance")   # their paths make lanes of them in the survey
LAID_OUT_ANEW = ("halles",)                                                   # and nothing that the survey has in it counts
# Between the Luxembourg garden and the Senate.
CUTS = [[(651113, 6861202), (651113, 6861137), (651195, 6861117), (651195, 6861165), (651296, 6861165), (651318, 6861148), (651322, 6861080)], [(651405, 6861085), (651414, 6861085), (651414, 6861226)]]
# Separate the upper sidewalk of Quai d'Orléans from the low bank it joins at its ends.
CUTS += [[(652586, 6861510), (652590, 6861510)], [(652655, 6861458), (652655, 6861461)]]


COLORS = {-2: (205, 190, 175), STREET: (70, 70, 80), SIDEWALK: (240, 220, 120), COURT: (225, 235, 225), GARDEN: (90, 170, 80),
    QUAY: (190, 120, 60), WALL: (200, 0, 200), LANE: (150, 110, 90), WATER: (90, 150, 230), BRIDGE: (170, 60, 60), BRIDGE_WALK: (250, 140, 140), PATH: (225, 205, 150), LAWN: (60, 140, 60)}


def draw(r, where, scale, path):
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = where
    size = (int((x1 - x0) * scale), int((y1 - y0) * scale))
    im = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(im)
    to = lambda c: [((x - x0) * scale, (y1 - y) * scale) for x, y in c]
    view = box(*where)
    for f, k in zip(r["faces"], r["kinds"]):
        if f.intersects(view):
            for part in shapely.get_parts(shapely.constrained_delaunay_triangles(f)):
                d.polygon(to(part.exterior.coords), fill=COLORS[k])
    for f in r["faces"]:
        for ring in [f.exterior, *f.interiors]:
            d.line(to(ring.coords), fill=(0, 0, 0))
    for l, p, ok in r["lanes"]:
        d.line(to(l.coords), fill=(255, 0, 0) if ok else (0, 160, 0), width=1)
    im.save(path)
