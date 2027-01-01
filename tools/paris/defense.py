"""La Défense as it was in 1984, before the arch, for bake.py: the vault of the CNIT (1958), the slab of Esso (1963) and 25 towers of the first two generations. Of the others the register's outline and height are enough (buildings.py).

What was built or raised since is in `LATER` of outer_towns.py, and what the register dates by its last refit in `TOWERS` there. Ground plans come from the register, heights from the laser scan; that of the UAP (159 m) and of the tower Fiat (178 m) are
the published ones, because the first was raised since and the scan leaves the second out. Dark stone (Fiat), white panels with small windows (Ariane), green glass (GAN) and blue mirrors (Manhattan) are known; the other dresses are those of their
years. Local coordinates (m): u to the east, v to the north, 0 is the slab.

The vault: three shells that stand on one foot each and meet along the lines from the middle of a side to the crown. How high it is depends on the distance from the foot alone (`RISE`, read from the scan), and `RIBS` billows run from every foot to those lines.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import fronts as FR
import high_rises as HR
import lettering as LT
import mansions as HM
import monuments_west as MW
import tower_blocks as TB
from churches import between
from fronts import CREAM
from louvre import PAINT
from monuments_south import CONCRETE
from notre_dame import DARK, GLASS, IRON, UP, orient
from parish_fronts import BASALT
from towers import ALUMINIUM, BROWN, SMOKE

USES = (FR, HR, HM, MW, LT, TB)
GREEN = 17
arr = lambda *q: np.array(q, float)

# --- The CNIT ---------------------------------------------------------------------------------------------------------------------------------------------

FEET = arr((-105.0, -10.2), (88.2, -107.0), (72.8, 109.4))
RISE = arr((0, -7.5), (14, 0), (24, 6), (34, 11.8), (44, 17.2), (54, 22.2), (64, 26.4), (74, 30), (84, 33), (94, 35.4), (104, 37.2), (114, 38.4), (126, 39.2))
RIBS, BILLOW, INSET = 18, .17, 5.5
rise = lambda r: np.interp(r, *RISE.T)


def sector(i):
    """Foot, the two directions of its sides, and how far the shell reaches in a direction: to the lines half way to the other feet."""
    p, others = FEET[i], [FEET[(i + 1) % 3], FEET[(i + 2) % 3]]
    a, b = (np.arctan2(*(q - p)[::-1]) for q in others)
    b = a + (b - a + np.pi) % (2 * np.pi) - np.pi

    def reach(t):
        d = np.stack([np.cos(t), np.sin(t)], axis=-1)
        return np.min([((q - p) @ (q - p) / 2) / np.maximum(d @ (q - p), 1e-6) for q in others], axis=0)
    return p, a, b, reach


def vault(m):
    for i in range(3):
        p, a, b, reach = sector(i)
        t = np.linspace(a, b, RIBS * 4 + 1)
        k = (np.arange(len(t)) % 4) / 4
        s = np.linspace(0, 1, 23) ** .9
        far = reach(t)
        R = 2.2 + (far[:, None] - 2.2) * s[None]
        wide = R * abs(b - a) / RIBS
        q = np.stack([p[0] + R * np.cos(t)[:, None], p[1] + R * np.sin(t)[:, None], rise(R) + BILLOW * wide * (4 * k * (1 - k))[:, None]], axis=-1)
        quads = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], axis=2).reshape(-1, 4, 3)
        tri = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        size = np.linalg.norm(n, axis=1)
        tri, n = tri[size > 1e-6], n[size > 1e-6] / size[size > 1e-6][:, None]
        down = n[:, 2] < 0
        tri[down], n[down] = tri[down][:, ::-1], -n[down]
        m.add(tri, n, CONCRETE)
    for i in range(3):                                                                     # the edge of the shell and its underside as far as the glass
        F, l = between(FEET[i], FEET[(i + 1) % 3])
        x = np.linspace(-l / 2 + 2.2, l / 2 - 2.2, 49)
        top = rise(l / 2 - np.abs(x)) + .02
        thick = 1.5
        lo = top - thick
        m.quads(np.stack([F.at(np.stack([x[:-1], lo[:-1]], 1), .02), F.at(np.stack([x[1:], lo[1:]], 1), .02), F.at(np.stack([x[1:], top[1:]], 1), .02), F.at(np.stack([x[:-1], top[:-1]], 1), .02)], axis=1), np.tile(F.n, (48, 1)), PAINT)
        under = np.stack([F.at(np.stack([x[:-1], lo[:-1]], 1), .02), F.at(np.stack([x[:-1], lo[:-1]], 1), -INSET - .6), F.at(np.stack([x[1:], lo[1:]], 1), -INSET - .6), F.at(np.stack([x[1:], lo[1:]], 1), .02)], axis=1)
        n = np.cross(under[:, 1] - under[:, 0], under[:, 2] - under[:, 0])
        n /= np.linalg.norm(n, axis=1)[:, None]
        flip = n[:, 2] > 0
        under[flip], n[flip] = under[flip][:, ::-1], -n[flip]
        m.quads(under, n, CONCRETE)


def curtain(m, i):
    """The glass under one arch: panes between uprights of steel (Jean Prouvé), stepped back behind the edge."""
    F, l = between(FEET[i], FEET[(i + 1) % 3])
    x = np.linspace(-l / 2 + 11, l / 2 - 11, 61)
    line = np.stack([x, rise(l / 2 - np.abs(x)) - 1.45], 1)
    arch = Polygon([*line, (x[-1], -2.0), (x[0], -2.0)]).buffer(0)
    m.relief(F, arch, -INSET - .3, -INSET, GLASS, sides=False)
    z0, z1 = -INSET, -INSET + .22
    for k in np.arange(-22, 23) * 4.4:
        m.relief(F, arch.intersection(box(k - .11, -2, k + .11, 60)), z0, z1, ALUMINIUM)
    for y in np.arange(4.2, 40, 3.1):
        m.relief(F, arch.intersection(box(-200, y - .07, 200, y + .07)), z0, z1 - .08, ALUMINIUM)
    m.relief(F, arch.intersection(box(-200, -2, 200, .5)), z0, z1 + .1, CONCRETE)
    band = box(-26, 4.0, 26, 4.7)                                                          # the canopy over the doors
    m.relief(F, band, z0, z0 + 3.2, PAINT)
    for k in np.arange(-5, 6) * 4.4:
        m.relief(F, box(k - .9, .5, k + .9, 3.4), z0 + .02, z0 + .3, DARK, back=True)


def cnit(m, plans, site):
    vault(m)
    for i in range(3):
        curtain(m, i)
    hall = Polygon(FEET).buffer(-INSET, join_style="mitre")
    low = [Point(*p).buffer(23.0) for p in FEET]
    for i, p in enumerate(FEET):                                                          # the footings of concrete that the billows run into
        m.lathe((*p, 0), [(3.4, -8.0), (3.4, -2.6), (2.0, -1.6), (.0, -1.5)], 8, CONCRETE)
    return hall.union(Polygon(FEET).intersection(shapely.union_all(low))).buffer(0)


# --- The towers -------------------------------------------------------------------------------------------------------------------------------------------

FIRST = dict(TB.FLATS, storey=3.3, pitch=1.5, y=.8, high=1.95, holes=((0, 1.36),), deep=.06, glass=GLASS, bars=0, frame=False, shade=.25, foot=("glass", .8, 3.0, ALUMINIUM), ground=5.0, head=2.6, crown=(.9, .1, None), below=6.0)
BRONZE = dict(FIRST, wall=BROWN, glass=SMOKE, pier=(.1, .16, BROWN))
STEEL = dict(FIRST, wall=ALUMINIUM, pier=(.12, .2, ALUMINIUM))
NIGHT = dict(FIRST, wall=SMOKE, pier=(.1, .18, BROWN))
PALE = dict(FIRST, wall=PAINT, pier=(.24, .24, PAINT))
FIAT = dict(FIRST, storey=3.7, pitch=3.0, y=.7, high=2.1, holes=((0, 1.7),), deep=.05, wall=BASALT, glass=SMOKE, shade=.1, crown=(1.4, 0, None), head=5.0, foot=("wall",))
ARIANE = dict(FIRST, storey=3.45, pitch=1.9, y=.85, high=1.6, holes=((0, 1.0),), deep=.16, wall=PAINT, crown=(1.2, 0, None), head=4.5, foot=("pillars", 1.6, 5.7))
GAN = dict(FIRST, storey=3.9, wall=SMOKE, slab=(.12, .06, GREEN), pier=(.09, .12, GREEN), head=4.2)
MANHATTAN = dict(TB.MIRROR, wall=SMOKE, below=6.0, least=.8)
HOMES = dict(TB.RAILS, below=8.0, least=3.0)
WALLS = dict(TB.PLASTER, wall=PAINT, below=8.0, least=2.0)

# House in the register: (its foot above the ground of the group, its height, its dress).
GROUPS = {
    "defense_corolles": (644690.0, 6865960.0, 57.0, {"241389206": (0, 85.3, BRONZE), "241389230": (0, 85.0, STEEL), "241389955": (0, 99.7, NIGHT)}),
    "defense_vosges": (644766.0, 6866072.0, 50.2, {"241395683": (0, 127.6, PALE)}),
    "defense_reflets": (644797.0, 6865873.0, 48.4, {"241389833": (0, 93.0, BRONZE)}),
    "defense_manhattan": (644891.0, 6865799.0, 48.8, {"241621582": (0, 93.6, MANHATTAN)}),
    "defense_gan": (644997.0, 6865694.0, 37.0, {"244024370": (0, 176.7, GAN)}),
    "defense_uap": (645129.0, 6865682.0, 35.5, {"241396785": (0, 159.0, NIGHT)}),
    "defense_nobel": (645112.0, 6865490.0, 35.4, {"241396773": (0, 104.5, STEEL)}),
    "defense_neptune": (645303.0, 6865757.0, 30.5, {"241396781": (0, 110.0, PALE)}),
    "defense_pyramide": (644446.0, 6865782.0, 60.8, {"241389312": (0, 88.4, STEEL), "241389832": (0, 89.2, NIGHT)}),
    "defense_ariane": (644542.0, 6865745.0, 57.0, {"241389830": (0, 135.0, ARIANE)}),
    "defense_franklin": (644306.0, 6865713.0, 65.8, {"241390018": (0, 99.5, NIGHT), "241390019": (0, 111.6, NIGHT)}),
    "defense_boieldieu": (644192.0, 6865741.0, 63.5, {"243390919": (0, 115.0, BRONZE)}),
    "defense_fiat": (644414.0, 6866098.0, 57.5, {"241395710": (0, 176.0, FIAT)}),
    "defense_villon": (644388.0, 6865582.0, 38.3, {"241389784": (0, 105.2, HOMES)}),
    "defense_2000": (644648.0, 6865625.0, 34.4, {"318550488": (0, 118.8, HOMES), "318550489": (0, 109.3, HOMES)}),
    "defense_eve": (644950.0, 6865547.0, 34.0, {"241389960+241390042": (0, 89.6, WALLS)}),
    "defense_alsace": (644954.0, 6865873.0, 32.5, {"241389945": (0, 90.4, WALLS)}),
    "towers_charras": (645137.0, 6866325.0, 42.9, {"241397852": (0, 103.6, HOMES), "241397853": (0, 125.4, HOMES)}),
}
PLACES = {k: (x, y, 0.0, z, tuple("0000000" + i for q in t for i in q.split("+"))) for k, (x, y, z, t) in GROUPS.items()}
PLACES["defense_esso"] = (644581.0, 6865910.0, 0.0, 54.0, ())
ESSO = Polygon([(-47.6, 34.4), (56, -10), (46, -38), (-55, 12)])                          # read from the photo of 1970; Coeur Défense stands there today
PLACES["cnit"] = (644220.0, 6866130.0, 0.0, 62.0, ("0000000241395624",))


def towers(name):
    def make(m, plans, site):
        for k, (foot, top, style) in GROUPS[name][3].items():
            g = shapely.union_all([plans["0000000" + i] for i in k.split("+")]).buffer(.3, join_style="mitre").buffer(-.3, join_style="mitre")
            g = orient(max(shapely.get_parts(g), key=lambda q: q.area).simplify(.35), 1.0)
            start = len(m.p)
            TB.plain(style)(m, g, top)
            for i in range(start, len(m.p)):
                m.p[i] = m.p[i] + arr(0, 0, foot)
        return shapely.union_all(list(plans.values()))
    return make


def esso(m, plans, site):
    """The first offices of the quarter (1963 to 1993): a long slab of eleven storeys. Its front is one of those years."""
    TB.plain(dict(PALE, holes=((0, 1.4),), storey=3.6))(m, orient(ESSO, 1.0), 44.0)
    return ESSO


def build(name, homes, survey, part=0):
    return HM.sited(PLACES[name], dict(cnit=cnit, defense_esso=esso).get(name) or towers(name), homes, survey, part)
