"""How the famous buildings look at night. A monument stands in floodlights and nobody is in: that is what the shader does with everything it draws as a landmark (`flood` in paris.gdshader).
A block of flats, a cafe or a station has no floodlights, but lights behind its windows. `WAY` says which building is what.

The alpha of a landmark's colours is a number that tells the shader what a triangle is: FLOODED, PLAIN, or glass with a light behind it (from 10 on). `lit(...)` picks the windows and gives them finishes
of their own, one for each kind of glass and number (`finish_of`, `finishes`): so the glass looks by day as it did. Which windows are lit doesn't change from night to night.

A window is what is made of the same glass in one plane without a gap of more than GAP. Where that is larger than a room (the wall of a station), each room is lit or dark: ROOM. A pane longer than LARGEST
(a band of windows, a curtain wall) goes to the shader as it is, and that lights rooms behind it: it needs to know how many (`share`), and which storey a band belongs to."""
import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

FLOODED, PLAIN = 7, 8                       # 255ths, the alpha of the colours of a landmark
LAMPS = 10                                  # to 13: a lamp, a brighter one, a curtain, a tube
WALLS = 14                                  # to 16: a pane higher than a storey, with few, some or most rooms lit
BANDS, STOREYS = 20, 40                     # to 139: a band of windows, 40 numbers for its storey, with few, some or most rooms lit
FIRST, CODES = 53, 130                      # the finishes from here on
GAP, ROOM, LARGEST = .16, (4.2, 3.1), 6.5   # m

# Floodlights or not, and how many windows are lit: above, and below 4.5 m (shops, halls).
DARK_ = (False, 0.0, 0.0)
HOME, HOTEL, OFFICE, SCHOOL, WORKS = (False, .36, .3), (False, .42, .9), (False, .10, .5), (False, .12, .2), (False, .03, .06)
STORE, STAGE, STATION, SQUARE = (True, .06, 1.0), (True, .25, .95), (True, .85, .9), (True, .16, .1)
WAY = {
    # By script.
    "tower_blocks": HOME, "front_de_seine": HOME, "high_rises": HOME, "pioneers": HOME, "cite_universitaire": HOME, "former": WORKS, "warehouses": WORKS, "outskirts": WORKS, "hospitals": (False, .22, .3), "latin": (True, .05, .05),
    "famous_cafes": (False, .3, 1.0), "champs_elysees": (False, .2, 1.0), "monuments_trades": STORE, "stores": STORE, "playhouses": STAGE, "monuments_theatres": STAGE, "monuments_squares": SQUARE,
    "monuments_modern": OFFICE, "barracks": OFFICE, "monuments_ring_south": HOME, "chapels_small": DARK_, "fire_stations": (False, .5, .8), "stations_brick": (False, .5, .8), "stations_stone": (False, .5, .8), "stations_modern": (False, .5, .8),
    "stations_yard": (False, .5, .8), "stations_south": (False, .5, .8), "stations_court": (False, .5, .8), "stations_royal": (False, .5, .8), "stations_brigade": (False, .5, .8), "zoo_rocks": DARK_, "metro_roofs": DARK_, "defense": OFFICE,
    # By name: these go first.
    "montparnasse": (False, .14, .8), "gare_du_nord": STATION, "gare_de_l_est": STATION, "gare_saint_lazare": STATION, "gare_de_lyon": STATION, "austerlitz": STATION, "montparnasse_station": (False, .6, .9),
    "montparnasse_wings": HOME, "orsay": (True, 0.0, 0.0), "radio": (True, .3, .5), "unesco": OFFICE, "hotel_nikko": HOTEL, "seine_chimney": DARK_, "fabien": OFFICE, "mairie_19": (True, .0, .0),
    "hilton": HOTEL, "sheraton": HOTEL, "sofitel": HOTEL, "plm": HOTEL, "mercuriales": OFFICE, "palaissports": (False, 0.0, .8), "expo": (False, 0.0, .4), "expiatoire": (True, 0.0, 0.0),
    "grand_hotel": (True, .4, 1.0), "lutetia": (True, .4, 1.0), "george5": (True, .4, 1.0), "plaza": (True, .4, 1.0), "ritz": (True, .4, 1.0), "temple": (False, 0.0, .3), "saint_quentin": (False, .0, .3), "blutefin": DARK_,
    **{"opera_" + k: (False, .24, .9) for k in ("north_east", "east", "south_east", "south", "south_west")}, "refuge": HOME, "laroche": (False, .3, .3), "cite_entree": SCHOOL, "smokestack_north": DARK_, "smokestack_south": DARK_,
    "cnit": (True, 0.0, .3), "defense_villon": HOME, "defense_2000": HOME, "defense_eve": HOME, "defense_alsace": HOME, "towers_charras": HOME,
    "drouot": OFFICE, "lyon_railway": OFFICE, "cdc": OFFICE, "prefpolice": (True, .2, .3), "hoteldieu": (True, .25, .3), "louislegrand": SCHOOL, "henri4": SCHOOL, "medecine": SCHOOL,
}


def way(name, module):
    return WAY.get(name) or WAY.get(module.split(".")[-1]) or (True, 0.0, 0.0)


def seed_of(name, module):
    return FLOODED if way(name, module)[0] else PLAIN


def finish_of(kind, code):
    """kind: which of the panes, code: 10 to 139."""
    return FIRST + kind * CODES + code - LAMPS


def finishes(panes, table):
    """What FINISH in bake.py needs of them."""
    return {int(finish_of(k, c)): table[f] for k, f in enumerate(panes) for c in range(LAMPS, LAMPS + CODES)}


def code_of(finish, name, module):
    """The alpha of the colours of a finish, in 255ths."""
    return (finish - FIRST) % CODES + LAMPS if finish >= FIRST else seed_of(name, module)


def windows(p, n):
    """The number of its window for each triangle, from 0 on. p, n: (N, 3, 3), upright panes only."""
    m = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])                          # not n: on a round tower that is smoothed, and differs between the two triangles of a pane
    m *= np.where((m * n.mean(axis=1)).sum(axis=1) < 0, -1.0, 1.0)[:, None]
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    t = np.column_stack([-m[:, 1], m[:, 0]])
    t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    # The middle of its longest side is the same for both triangles of a pane.
    side = np.roll(p, -1, axis=1) - p
    k = np.argmax(np.round((side ** 2).sum(axis=2), 3), axis=1)
    c = (p + side / 2)[np.arange(len(p)), k]
    lo, hi = p.min(axis=1) - GAP / 2, p.max(axis=1) + GAP / 2
    # In plan a pane is a short line: those that touch in plan, and in height, and look the same way belong together.
    tree = shapely.STRtree(shapely.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1]))
    a, b = tree.query(tree.geometries, predicate="intersects")
    s = (a < b)
    a, b = a[s], b[s]
    s = (lo[a, 2] < hi[b, 2]) & (lo[b, 2] < hi[a, 2]) & ((m[a] * m[b]).sum(axis=1) > .97)
    s &= np.abs(((c[a] - c[b]) * m[a]).sum(axis=1)) < .3
    return connected_components(coo_matrix((np.ones(s.sum()), (a[s], b[s])), shape=(len(p), len(p))), directed=False)[1], t, c


def lit(name, module, p, n, finish, panes, low):
    """The finishes with some windows lit. panes: the finishes that are glass, low: the height of the ground (m above the sea)."""
    _, above, below = way(name, module)
    if not above and not below:
        return finish
    s = np.flatnonzero(np.isin(finish, panes) & (np.abs(n[:, :, 2].mean(axis=1)) < .2))          # no skylights, no domes
    if not len(s):
        return finish
    of, t, c = windows(p[s].astype(float), n[s].astype(float))
    along = (c[:, :2] * t).sum(axis=1)
    k = int(of.max()) + 1
    span = lambda v, lo, hi: (np.minimum.reduceat(lo[o], first), np.maximum.reduceat(hi[o], first))
    o = np.argsort(of, kind="stable")
    first = np.searchsorted(of[o], np.arange(k))
    u = (p[s][..., :2] * t[:, None]).sum(axis=2)
    u0, u1 = span(None, u.min(axis=1), u.max(axis=1))
    z0, z1 = span(None, p[s][..., 2].min(axis=1), p[s][..., 2].max(axis=1))
    middle = np.column_stack([np.add.reduceat(c[o], first)[:, j] / np.bincount(of, minlength=k) for j in range(3)])
    wide = (u1 - u0 > ROOM[0]) | (z1 - z0 > ROOM[1] + .6)
    # One number for each window, or for each room behind a large one.
    cell = np.column_stack([np.where(wide[of], np.floor(along / ROOM[0]) * 7.0, middle[of, 0] * 3.0), np.where(wide[of], np.round(t[:, 0] * 8) * 13.0, middle[of, 1] * 3.0), np.where(wide[of], np.floor((c[:, 2] - low) / ROOM[1]) * 5.0, middle[of, 2] * 3.0)])
    v = np.sin(np.round(cell, 0) @ [12.9898, 78.233, 37.719]) * 43758.5453
    v = v - np.floor(v)
    much = np.where(c[:, 2] - low < 4.5, below, above)
    q = p[s].astype(float)
    size = q.max(axis=1) - q.min(axis=1)
    large = np.linalg.norm(size, axis=1) > LARGEST
    code = np.where(name in ("montparnasse", "mercuriales"), 3, np.floor(v / np.maximum(much, 1e-6) * 997).astype(int) % 4) + LAMPS
    share = (much > .2).astype(int) + (much > .6)
    storey = (np.round(q[..., 2].min(axis=1) * 5).astype(int) * 7 + np.round((c * n[s].mean(axis=1)).sum(axis=1)).astype(int) * 11) % STOREYS
    code = np.where(large, np.where(size[:, 2] > 4.4, WALLS + share, BANDS + STOREYS * share + storey), code)
    on = np.where(large, much > .05, v < much)
    out = finish.astype(int)
    kind = np.argmax(finish[s][:, None] == np.array(panes)[None], axis=1)
    out[s[on]] = finish_of(kind[on], code[on])
    return out
