"""The Statue of Liberty at the Pont de Grenelle, for monuments_west.py: her pedestal, and the figure of liberty_figure.py on it.

Bartholdi's model of the statue in New York, 11.5 m from her sandals to the tip of the flame, given by the Americans of Paris and unveiled in 1889. She looked at the Élysée until 1937. Since 1968, when the bridge was rebuilt, she has stood on
this plain shaft on the lower end of the Île aux Cygnes, and looks down the river towards her sister. In 1984 she had neither the gilded flame nor the marble plaque of 1986.

The sizes of the pedestal are measured in four photos, through the cameras that were solved for the statue, and agree with the survey: its outline of the base is 3.94 m wide. That outline is also where its place and its direction come from.
Local coordinates: x the way she looks, y to her left, z up from the ground. A figure with a fine shape and a colour for each point: whatever else gets one may use `tint` of the same kind (TINTED in monuments_west.py, colors() in bake.py).
"""
import functools
import os

import numpy as np
import shapely
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

import fronts
from notre_dame import STONE, UP, Frame, Model
from palaces import VERDIGRIS

UNIT = .9576                                     # m: of the measurements in the photos
TOP = 12.27 * UNIT                               # of the slab under her feet, above the ground
SLAB, THICK = 1.945 * UNIT, .255 * UNIT          # half its width; how thick it is
SHAFT = (1.90 * UNIT, 1.66 * UNIT)               # half its width at its foot and under the slab
FOOT, BASE = 2.62 * UNIT, 1.97                   # the top of the darker stones at its foot, and half their width
BENCH, SEAT = 2.73, .65 * UNIT                   # a low block all around: one sits on it
COURSES = 11
DEEP = 1.5                                       # how far it all goes on into the ground
JOINT, HOLLOW = .008, .012                       # half the width of a joint, and how deep it is
PALE, DARK = np.array([.125, .270, .225]), np.array([.034, .054, .046])              # of bronze where the rain washes it, and where it stays dry
# Halves of the stones along a side, in two ways that take turns: no joint lies above another.
BONDS = ((-1, -.72, .12, 1), (-1, -.30, .54, 1))


@functools.lru_cache(maxsize=None)
def figure():
    """Her points and normals in the axes of this file, her triangles, and for each point how bright it is and how dark its patina."""
    with np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "liberty.npz")) as q:
        turn = lambda a: a[:, [2, 0, 1]].astype(float)
        return turn(q["v"]) / 2000 + [0, 0, TOP], turn(q["n"]) / 127, np.cumsum(q["f"].ravel()).reshape(-1, 3), q["tone"] / 255                  # the numbers of the triangles are kept as steps from one to the next: a third less to store


def stones(m, half, y0, y1, cuts):
    """A course of dressed stones around the shaft, each with a narrow chamfer towards the joints. half: half the width of the shaft at a height; cuts: where the joints are, from -1 to 1 along each side."""
    for side, n in enumerate(((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))):
        F = Frame((0, 0, 0), n)
        lean = (half(y0) - half(y1)) / (y1 - y0)
        out = np.array(n, float) + UP * lean
        out /= np.linalg.norm(out)
        at = lambda u, y, z: F.at([np.clip(u * half(y), -half(y) - z, half(y) + z), y], half(y) + z)
        for a, b in zip(cuts[side % 2][:-1], cuts[side % 2][1:]):
            e = JOINT / half(y0)
            u0, u1 = a + e * (a > -1), b - e * (b < 1)
            v0, v1 = y0 + JOINT, y1 - JOINT
            face = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            rim = [(a, y0), (b, y0), (b, y1), (a, y1)]
            if a == -1:
                face[0], face[3] = (-2, v0), (-2, v1)            # over the corner: `at` stops at the edge
                rim[0], rim[3] = (-2, y0), (-2, y1)
            if b == 1:
                face[1], face[2] = (2, v0), (2, v1)
                rim[1], rim[2] = (2, y0), (2, y1)
            p, q = [at(u, y, 0) for u, y in face], [at(u, y, -HOLLOW) for u, y in rim]
            m.quads([p], [out], STONE)
            for i in range(4):
                j = (i + 1) % 4
                if (i == 1 and b == 1) or (i == 3 and a == -1):
                    continue                                     # no joint at a corner of the shaft
                c = np.array([q[i], q[j], p[j], p[i]])
                k = np.cross(c[1] - c[0], c[3] - c[0])
                m.quads([c], [k / np.linalg.norm(k)], STONE)


TABLET = [1.7216, 5.8731, .1612, 2.7233, -.767, .8208, 1.1604, 1.8747, .151]              # as in liberty_form.json: its middle, its turn, its size
# What is cut into it: the days of two revolutions. Each line with the height of its foot above the middle of the tablet, read off a photo from close by.
LINES = ("IV. JUILLET", .605), ("1776", .38), ("=", .235), ("XIV. JUILLET", -.015), ("1789", -.25)
CUT = .004                                       # The letters are laid on, flat and dark: nobody sees from the ground which it is (m).


def tablet():
    """Its middle, its axes (across, up, out of the side with the letters) and its thickness, in the axes of this file."""
    place, turn = np.array(TABLET[:3]) * UNIT, Rotation.from_rotvec(TABLET[3:6]).as_matrix().T[:, [2, 0, 1]]
    face = 1 if turn[2, 0] > 0 else -1                           # the side that looks ahead
    return place[[2, 0, 1]] + [0, 0, TOP], np.array([-turn[0] * face, -turn[1], turn[2] * face]), TABLET[8] * UNIT


def words(m):
    board, F = Model(), Frame((0, 0, 0), (0, -1, 0))
    for text, y in LINES:
        if text == "=":
            for k in (0, 1):
                board.block(F, -.09, .09, y + k * .05, y + .02 + k * .05, 0, CUT, VERDIGRIS)
        else:
            fronts.letters(board, F, text, 0, y, .14, 0, CUT, .15, VERDIGRIS, gap=.28, wide=.85)
    middle, axes, thick = tablet()
    put = lambda q: np.stack([q[..., 0], q[..., 2], -q[..., 1]], axis=-1) @ axes           # from a board that stands at y = 0
    m.add(put(np.concatenate(board.p)) + middle + axes[2] * thick / 2, put(np.concatenate(board.n)), VERDIGRIS)


def draw(m):
    """Returns the ground that she takes."""
    F = Frame((0, 0, 0), (1, 0, 0))
    m.block(F, -BENCH, BENCH, -DEEP, SEAT - .3, -BENCH, BENCH)
    stones(m, lambda y: BENCH, SEAT - .6, SEAT, [(-1, -.5, 0, .5, 1)] * 2)
    m.block(F, -BENCH, BENCH, SEAT - .05, SEAT, -BENCH, BENCH)
    low = (FOOT - SEAT) / 2
    for k in range(2):
        stones(m, lambda y: BASE, SEAT + low * k, SEAT + low * (k + 1), BONDS[::1 if k else -1])
    m.block(F, -BASE, BASE, FOOT - .05, FOOT - .002, -BASE, BASE)
    under = TOP - THICK
    half = lambda y: SHAFT[0] + (SHAFT[1] - SHAFT[0]) * (y - FOOT) / (under - FOOT)
    ys = FOOT + .864 * UNIT * np.arange(COURSES + 1)
    for k in range(COURSES):
        stones(m, half, ys[k], ys[k + 1] if k < COURSES - 1 else under + .05, BONDS[::1 if k % 2 else -1])
    m.relief(F, shapely.box(-SLAB, under, SLAB, TOP), -SLAB, SLAB, STONE, back=True)
    m.block(F, -SLAB - .015, SLAB + .015, TOP - .05, TOP + .006, -SLAB - .015, SLAB + .015)               # a strip of metal along its edge
    V, N, T, _ = figure()
    m.add(V[T], N[T], VERDIGRIS)
    words(m)
    return shapely.box(-BENCH, -BENCH, BENCH, BENCH)


def tint(c, bronze, q):
    """The colour of every corner. c: as the finish has it, bronze: which triangles are not of stone, q: the corners in the axes of this file."""
    c = c.copy()
    if bronze.any():
        V, _, _, tone = figure()
        off, which = cKDTree(V).query(q[bronze])
        bright, dark = tone[which].transpose(2, 0, 1)[..., None]
        c[bronze] = (PALE + (DARK - PALE) * dark) * bright
        # The letters are no part of the figure: whatever lies flat on the tablet without being one of its points.
        middle, axes, thick = tablet()
        on = (q[bronze] - middle) @ axes.T - [0, 0, thick / 2]
        cut = ((off > .002) & (np.abs(on) < (.6, .9, CUT + .002)).all(axis=-1)).all(axis=1)
        c[np.flatnonzero(bronze)[cut]] = DARK * .5
    q = q[~bronze]
    x, y, z = q.mean(axis=1).T
    side = np.where(np.abs(x) > np.abs(y), np.sign(x), 2 * np.sign(y))
    # Every stone is a little different. Rain has left grey runs below the slab, and the foot is brown with age.
    which = np.floor(np.where(np.abs(x) > np.abs(y), y, x) / .55) * 7.3 + np.floor((z - FOOT) / (.864 * UNIT)) * 3.1 + side * 5.7
    tone = 1.18 * (1 + .07 * np.sin(which * 12.9898)[:, None] + .05 * np.sin(q @ np.array([7.1, 5.3, 2.9])))
    shaft = (z > FOOT - .001) & (z < TOP - THICK - .001)
    tone[shaft] *= 1 - .18 * np.clip((q[shaft][..., 2] - TOP + THICK + 1.3) / 1.3, 0, 1)
    tone = np.repeat(tone[..., None], 3, axis=2)
    tone[(z < FOOT - .001) & (z > SEAT + .001)] *= (.78, .68, .56)
    tone[z <= SEAT + .001] *= (.92, .90, .86)
    tone[z >= TOP - THICK - .001] *= (.80, .72, .60)
    c[~bronze] *= tone
    return c
