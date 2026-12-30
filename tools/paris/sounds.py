"""Where the sounds of the city come from (assets/paris/sounds.bin): bell towers, trees, cafes, fountains, and
the river's edge.

bake.py does this at the end of every bake.
The game plays the sounds in scripts/audio/city_sounds.gd; the bells are made by tools/audio/city.py.
"""
import os

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import box

import churches
import churches_east
import churches_west
import monuments
import monuments_south
import monuments_north_east
import monuments_fountains
import monuments_ring_south
import monuments_state
import monuments_west
import ground as G
import notre_dame
import palaces
import street_things as ST
from packed import read

# Tower, where its bells hang (in the coordinates of the script that builds it: along, across, up) and the note they strike (Hz).
BELLS = (("notre_dame", 10.1, -13.55, 50.0, 185.0), ("sulpice", 63.4, -21.4, 45.0, 208.0), ("city_hall", -33.1, 0.1, 40.0, 220.0), ("eustache", 48.0, -14.9, 44.0, 233.0),
    ("germain", 47.2, -.9, 31.0, 262.0), ("bell_tower", 0.0, 0.0, 22.0, 277.0), ("nicolas", 25.0, -14.6, 22.0, 311.0), ("severin", 21.6, -9.0, 25.0, 392.0), ("sorbonne", 0.0, 0.0, 34.0, 415.0),
    ("sacre_coeur", -55.9, 0.0, 57.0, 164.0), ("ambroise", 38.2, -14.6, 29.0, 233.0), ("croix", 45.6, 0.0, 32.0, 208.0), ("belleville", 29.9, 7.4, 26.0, 247.0), ("joseph", 39.2, 0.2, 22.0, 294.0),
    ("montrouge", 53.0, 0.0, 35.0, 220.0), ("gare", 29.4, .4, 20.0, 277.0), ("anne", 33.0, 8.4, 26.5, 247.0), ("lambert", 30.2, -.7, 21.5, 311.0),
    ("auteuil", 32.4, -1.6, 32.0, 247.0), ("esprit", 44.2, 5.8, 48.0, 175.0), ("clignancourt", -23.0, 0.0, 26.0, 247.0), ("charonne", -.6, -6.2, 13.0, 370.0), ("gentilly", 17.9, -11.0, 35.0, 208.0))
# Fountains with running water: how loud (1: the four basins of Saint-Sulpice), and how high the water falls (m above the ground).
FOUNTAINS = {"saint_michel": (1, 3), "palmier": (.7, 2), "innocents": (.8, 3), "quatre_parties": (.9, 2), "medicis": (.4, 1.5), "moliere": (.3, 1), "saisons": (.3, 1), "louvois": (.6, 3), "malraux": (.6, 3),
    "eboue": (1, 2), "hugo": (.8, 1.5), "rondpoint": (.7, 1.5), "stravinsky": (.6, 1.5), "varsovie": (1, 3), "gavarni": (.3, 1), "gaillon": (.3, 1), "cuvier": (.4, 1.5),
    **{"vosges_fountain_" + k: (.5, 1.5) for k in ("nw", "ne", "sw", "se")}}
SHORE = 14.0          # between two places on the river's edge (m)


def place_of(name, u, v, high):
    """The same turn and shift as in the build() of each script. Lambert 93, m above the sea."""
    if name == "notre_dame":
        a = notre_dame.AXIS
        return np.array([*(notre_dame.ORIGIN + u * a + v * np.array([-a[1], a[0]])), notre_dame.GROUND + high])
    for module in (churches, churches_west, churches_east, monuments_south, monuments_west, monuments_north_east, monuments_ring_south, monuments_state, palaces):
        if name in module.PLACES:
            x, y, angle, ground = module.PLACES[name][:4]
            if module is churches:
                x, y = 652000.0 + x, 6861800.0 - y
            c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
            return np.array([x + u * c - v * s, y + u * s + v * c, ground + high])
    raise KeyError(name)


def make(water, n, area, out, to_game, write, log=print):
    """water: the river; n: what the step "roads" of bake.py found. Reads the files of the finished map in the folder `out`."""
    bells = np.array([[*to_game(place_of(*b[:4])), b[4]] for b in BELLS])
    t = n["planted"]                    # place, height of the ground, height, half width, kind
    trees = np.column_stack([to_game(np.column_stack([t[:, :2], t[:, 2] + .7 * t[:, 3]])), t[:, 4]])
    here = area
    trees = trees[shapely.contains_xy(here, t[:, 0], t[:, 1])]

    guests = read(os.path.join(out, "map.bin"))["guests"].reshape(-1, 5)
    middle = to_game(np.array([[*(c["p"] + c["along"] * c["wide"] / 2 + c["out"] * c["deep"] / 2), 28.0] for c in n["cafes"]]))
    whose = cKDTree(middle[:, [0, 2]]).query(guests[:, [0, 2]])[1]
    cafes = np.array([[*guests[whose == i, :3].mean(axis=0), (whose == i).sum()] for i in range(len(middle)) if (whose == i).any()])

    edge = shapely.intersection(shapely.boundary(water), here.buffer(-2))
    shore = np.array([[*(q := line.interpolate(d).coords[0]), float(G.river(*q))] for line in shapely.get_parts(shapely.line_merge(edge)) for d in np.arange(SHORE / 2, line.length, SHORE)])
    shore = to_game(shore)

    c = np.array([*G.FOUNTAIN.centroid.coords[0], 35.3 + 3.0])
    fountains = [[*to_game(c), 1.0]]    # the last number: how loud, 0 for a drinking fountain
    for name, (loud, high) in FOUNTAINS.items():
        x, y, _, ground = monuments_fountains.PLACES[name][:4]
        fountains.append([*to_game(np.array([x, y, ground + high])), loud])
    x, y, turn, ground = monuments.PLACES["concorde"][:4]
    for a in (-63.9, 63.9):
        fountains.append([*to_game(np.array([x + a * np.cos(np.radians(turn)), y + a * np.sin(np.radians(turn)), ground + 3])), 1.0])
    for name in sorted(os.listdir(out)):
        if name.startswith("chunk_"):
            corner = np.array([int(k) * 200.0 for k in name[6:-4].split("_")])
            things = read(os.path.join(out, name))["things"].reshape(-1, 8)
            for q in things[things[:, 0] == ST.KINDS.index("wallace")]:
                fountains.append([q[1] + corner[0], q[2] + 1.2, q[3] + corner[1], 0.0])
    write("sounds.bin", {"bells": ("float", np.round(bells, 2)), "trees": ("float", np.round(trees, 1)), "cafes": ("float", np.round(cafes, 2)),
        "shore": ("float", np.round(shore, 1)), "fountains": ("float", np.round(fountains, 2))})
    log("  sounds: %d bell towers, %d trees, %d cafes, %d places at the river, %d fountains" % (len(bells), len(trees), len(cafes), len(shore), len(fountains)))
