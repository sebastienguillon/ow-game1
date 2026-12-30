"""The statues of figures.npz for the landmark scripts. sculptor.py carves them, sculptures.py lists them: riders, kings, saints, women in gowns, men in coats, angels, lions, horses.

`put` sets one on a drawing board (Frame): it looks out of the board, x is the viewer's right. Its size is given as that of a person: `high` is how tall somebody would be who stands upright (a rider with high=2.5 is a rider for
whom 2.5 m is standing height; his horse comes along). Three versions: whole (4,500 triangles, riders 11,700) for squares, "light" (1,100) for house fronts, "tiny" (a third of that) for rows of them high up, "mote" (a tenth) for friezes.
"""
import functools
import math
import os

import numpy as np

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures.npz")
TALL = 1.72                                          # what `high` stands for in the file
CHURCH = ("saint", "bishop", "thinker", "king", "saint_woman", "saint", "queen", "thinker")
CROWNED = ("king", "king_b", "king_c")
GOWNS = ("gown_rest", "gown_step", "gown_raise", "nymph_urn")
COATS = ("coat_stand", "coat_wig", "coat_wide", "thinker", "coat_point")
SEATED = ("seated_gown", "seated_raise", "seated_robe")
TOWN = ("gown_rest", "thinker", "gown_step", "saint", "nymph_urn")
KINDS = dict(robe=COATS, queen=GOWNS, coat=COATS, seated=SEATED, church=CHURCH, crowned=CROWNED, town=TOWN)


@functools.lru_cache(maxsize=None)
def _file():
    with np.load(FILE) as q:
        return {k: q[k] for k in q.files}


@functools.lru_cache(maxsize=None)
def shape(name, version="whole"):
    """Triangles (n, 3, 3) and a normal for each corner."""
    data = _file()
    if name + "/v" not in data:
        raise KeyError("no statue called %s: see sculptures.py" % name)
    if version in ("tiny", "mote"):
        return _fewer(name, 1.0 if version == "tiny" else 1.9)
    a, b = ("v", "f") if version == "whole" else ("w", "g")
    return _corners(data[name + "/" + a].astype(float) / 1000, data[name + "/" + b].astype(int))


def _corners(v, f):
    p = v[f]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    total = np.zeros_like(v)
    for k in range(3):
        np.add.at(total, f[:, k], n)
    total /= np.maximum(np.linalg.norm(total, axis=1), 1e-12)[:, None]
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    soft = total[f]
    hard = (soft * n[:, None]).sum(axis=2) < .45     # across a sharp edge the corner keeps its own side
    soft[hard] = np.repeat(n[:, None], 3, axis=1)[hard]
    return p, soft


def _fewer(name, coarse=1.0):
    """The light version with its points gathered in a coarse grid."""
    data = _file()
    v, f = data[name + "/w"].astype(float) / 1000, data[name + "/g"].astype(int)
    cell = np.array([.085, .10, .085]) * coarse * (1 if np.ptp(v[:, 1]) < 2.6 else 1.6)
    _, i, many = np.unique(np.floor(v / cell).astype(int), axis=0, return_inverse=True, return_counts=True)
    i = i.ravel()
    q = np.column_stack([np.bincount(i, v[:, k]) for k in range(3)]) / many[:, None]
    f = i[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    f = f[np.unique(np.sort(f, axis=1), axis=0, return_index=True)[1]]
    return _corners(q, f)


def size(name, high):
    """Width, height and depth."""
    p, _ = shape(name, "light")
    return np.ptp(p.reshape(-1, 3), axis=0) * high / TALL


def put(m, F, name, x, y, z, high, finish=0, turn=0.0, flip=False, version="whole", nod=0.0, tilt=0.0, behind=None, flat=1.0):
    """turn: degrees by which it looks to the viewer's right, flip: mirrored, nod: it leans forward, tilt: to the viewer's right. In a relief: `flat`, how much of its depth is left, and `behind`, how far from the
    board (m) what lies deeper is left out."""
    p, n = shape(name, version)
    if behind is not None:                           # in a relief nobody stands on a slab of their own
        on = p[..., 1].max(axis=1) > (.05 if "river" not in name else .12)
        p, n = p[on], n[on]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    if nod:
        c, s = math.cos(math.radians(nod)), math.sin(math.radians(nod))
        R = R @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if tilt:
        c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        R = R @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    if flip:
        R = R @ np.diag([-1.0, 1, 1])
    q, k = p @ R.T * (high / TALL), n @ R.T
    if flip:
        q, k = q[:, ::-1], k[:, ::-1]
    if flat != 1.0:
        q, k = q * [1, 1, flat], k * [flat, flat, 1]
        k = k / np.maximum(np.linalg.norm(k, axis=2, keepdims=True), 1e-9)
    if behind is not None:
        seen = q[..., 2].max(axis=1) + z > behind
        q, k = q[seen], k[seen]
    put_ = lambda a: a[..., :1] * F.r + a[..., 1:2] * np.array([0, 0, 1.0]) + a[..., 2:3] * F.n
    m.add(F.at([x, y], z) + put_(q), put_(k), finish)


# --- Reliefs and pediments ------------------------------------------------------------------------------------------------------

# who walks along a frieze: name, by how much they turn, how much room they take (in heights of a person)
MARCH = (("coat_point", 40, .42), ("soldier", 25, .40), ("gown_step", 50, .40), ("youth", 30, .42), ("horse_walk", 78, .92), ("groom", 30, .55), ("thinker", 35, .38), ("sabre", 20, .42), ("gown_rest", 40, .36), ("hercules", 25, .42),
         ("push", 40, .42), ("nymph_urn", 30, .38), ("coat_wide", 45, .40), ("ride_robe", 72, .95), ("gown_raise", 30, .40), ("marshal", 30, .40))
BATTLE = (("ride_louis14", 70, 1.0), ("soldier", 35, .42), ("sabre", 30, .5), ("horse_rear", 72, .85), ("groom", 20, .6), ("ride_marshal", 76, 1.0), ("youth", 40, .45), ("mourn_crouch", 30, .5), ("genius", 25, .6), ("ride_louis13", 74, 1.0),
          ("hercules", 35, .45), ("push", 40, .45), ("mourn_bend", 40, .4))
FABLE = (("seated_gown", 25, .55), ("youth", 25, .42), ("gown_raise", 20, .42), ("nymph_urn", 35, .42), ("genius", 20, .62), ("gown_step", 40, .42), ("mourn_kneel", 35, .45), ("hercules", 20, .42), ("seated_nude", 30, .6), ("caryatid", 15, .45),
         ("thinker", 30, .40), ("nymph_globe", 15, .45), ("gown_rest", 35, .38), ("groom", 20, .55))
CASTS = dict(march=MARCH, battle=BATTLE, fable=FABLE)


def relief(m, F, x0, x1, y0, y1, finish=0, luck=0, cast="march", out=0.0, version=None, flat=.8, crowd=1.0):
    """A long relief full of people, from x0 to x1: figures that stand out of the board by half. More than one row where there is room for it (cast="battle")."""
    row, high = CASTS[cast], y1 - y0
    r = np.random.default_rng(luck)
    version = version or ("tiny" if high > 2.6 else "mote")
    way = 1 if luck % 2 else -1
    rows = ((.70, .24, -.05), (.74, .0, .02)) if cast == "battle" else ((.95, .0, .0),)
    for fill, up, z in rows:
        x, k = x0 + .16 * high * fill, int(r.integers(len(row)))
        while x < x1 - .14 * high * fill:
            name, turn, wide = row[k % len(row)]
            k += int(r.integers(1, 4))
            tall = size(name, TALL)[1]
            rides = tall > 2.05 and name not in ("groom", "sabre")
            u = high * (.97 - up if rides else fill) / tall if rides or tall > 1.95 or fill > .9 and tall > 1.3 else high * fill / 1.8
            wide = wide * u * 1.75 * crowd
            if x + wide * .5 > x1:
                break
            put(m, F, name, x + wide / 2, y0 + up * high, out + z * high, u * TALL, finish, turn=way * turn * r.uniform(.8, 1.2), flip=way < 0, version=version, behind=0.0 if out < .3 * high else None, flat=flat)
            x += wide * r.uniform(.86, 1.0)


STANDING, SITTING, KNEELING = ("gown_raise", "youth", "gown_rest", "thinker", "nymph_urn", "hercules", "gown_step", "soldier"), ("seated_gown", "seated_nude", "seated_robe", "seated_raise"), ("mourn_kneel", "kneel_spread", "mourn_crouch")


def pediment(m, F, half, y, room, finish=0, luck=0, out=0.0, middle=("gown_raise",), version="light", crowd=1.0, unit=None):
    """People in a gable: `room(x)` is how high one may be at x, `y` what they stand on. The middle one stands, those beside get smaller by sitting, kneeling and lying down, never by shrinking."""
    first = middle[0]
    tall = size(first, TALL)[1]
    u = unit or room(0) * .96 / tall                                   # metres for a metre of the figure
    put(m, F, first, 0, y, out, u * TALL, finish, version=version, behind=0.0)
    for s in (-1, 1):
        x, k = size(first, u * TALL)[0] * .42, luck + (3 if s > 0 else 0)
        while x < half:
            free = lambda q, w: room(x + w * u) * .97 / u >= q
            name, turn, wide = None, 0, .5
            if len(middle) > 1 and x < u * .9:
                name, wide = middle[1 + (s > 0) % (len(middle) - 1)], .6
            elif free(1.78, .62):
                name, wide = STANDING[k % len(STANDING)], .62
                if size(name, TALL)[1] > 1.8 and not free(size(name, TALL)[1], .62):
                    name = "thinker" if k % 2 else "gown_rest"
            elif free(1.42, .75):
                name, turn, wide = SITTING[k % len(SITTING)], 38, .75
                if name == "seated_raise" and not free(1.55, .75):
                    name = "seated_gown"
            elif free(1.12, .7):
                name, turn, wide = KNEELING[k % len(KNEELING)], 45, .70
            elif free(.62, 1.0) and free(1.0, .55):
                name, wide = ("river", "river_woman")[k % 2], 1.75
            elif free(.36, 1.2):
                name, wide = "lie_robe", 1.7
            if name is None:
                break
            c = x + wide * u / 2 * crowd
            put(m, F, name, s * c, y, out, u * TALL, finish, turn=-s * turn, flip=s < 0, version=version, behind=0.0)
            x += wide * u * crowd
            k += 1
            if wide > 1.5:
                break


def one(kind, luck=0):
    """The name of a statue of a kind, always the same for the same number."""
    row = KINDS.get(kind)
    return kind if row is None else row[int(luck) % len(row)]


def chance(*numbers):
    """A number that depends on a place."""
    return int(abs(sum(float(n) * k for n, k in zip(numbers, (7.13, 3.77, 11.9, 5.31)))) * 10)


def who(module):
    """Whose statues stand on the buildings of a script."""
    return getattr(module, "PEOPLE", "church" if module.__name__.startswith(("churches", "notre_dame")) else "town")
