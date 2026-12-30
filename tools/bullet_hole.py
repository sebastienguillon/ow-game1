"""Draws assets/street/bullet_hole.png: the bullet hole in the telephone booth of "Le Père Noël est une ordure" (scripts/paris/phone_model.gd, shaders/phone_hole.gdshader).

    tools/paris/.venv/Scripts/python tools/bullet_hole.py [out.png]

As in the film: a small round hole, white and crushed around it, then a star of splinters as wide as a head, and a few long cracks that run through the pane.
It is no picture with colours. Red: how white the glass is there. Green and blue: which way a splinter leans, so that each catches the light by itself. Alpha: how much of the view it hides.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import Voronoi

SIZE = 1024
FINE = 3                                  # drawn so much larger, then reduced
SIDE = .74                                # of the picture on the pane (m), as PhoneModel.HOLE_SIDE
MIDDLE = (-.035, .045)                    # of the hole, from the middle of the picture (m, up)
HOLE = .0055                              # its radius (m)

rng = np.random.default_rng(1982)
W = SIZE * FINE
layers = {k: Image.new("L", (W, W), v) for k, v in (("white", 0), ("lean_x", 128), ("lean_y", 128), ("hides", 0))}
draws = {k: ImageDraw.Draw(v) for k, v in layers.items()}


def px(p):
    """Metres from the hole (y up) to pixels."""
    return [((x + MIDDLE[0] + SIDE / 2) * W / SIDE, (SIDE / 2 - y - MIDDLE[1]) * W / SIDE) for x, y in p]


def paint(kind, points, white, hides, lean=None, wide=0.):
    lean = rng.uniform(-1, 1, 2) if lean is None else lean
    for k, v in (("white", white), ("lean_x", .5 + .5 * lean[0]), ("lean_y", .5 + .5 * lean[1]), ("hides", hides)):
        v = int(np.clip(v, 0, 1) * 255)
        if kind == "face":
            draws[k].polygon(px(points), fill=v)
        else:
            draws[k].line(px(points), fill=v, width=max(int(round(wide * W / SIDE)), 1), joint="curve")


def polar(r, a):
    return np.array([r * math.cos(a), r * math.sin(a)])


# How far the star reaches in every direction: long and short points beside each other.
turns = np.linspace(0, math.tau, 73)[:-1]
reach = .100 + .012 * np.sin(turns * 2 + 1.) + rng.uniform(-.028, .028, len(turns))


def star(a):
    return np.interp(a % math.tau, np.append(turns, math.tau), np.append(reach, reach[0]))


def crack(r, a, long, wide, turn=0., fork=.0, hides=.6):
    """Runs outwards with small bends, gets thinner, and may split."""
    p, way = polar(r, a), a + rng.uniform(-.25, .25)
    steps = max(int(long / .006), 2)
    for i in range(steps):
        way += rng.normal(0, .10) + turn
        q = p + polar(long / steps, way)
        left = 1 - i / steps
        paint("line", [p, q], rng.uniform(.55, 1.), hides * (.45 + .55 * left), wide=max(wide * left, .00035))
        if rng.random() < fork:
            crack(np.hypot(*q), math.atan2(q[1], q[0]), long * left * rng.uniform(.25, .5), wide * left * .7, 0., 0., hides)
        p = q


# The long cracks first, under the star: outwards, and around in pieces of rings.
for a in np.arange(11) / 11 * math.tau + rng.uniform(-.2, .2, 11):
    crack(star(a) * .8, a, rng.uniform(.10, .36), .0011, rng.uniform(-.012, .012), .03, .55)
for r in (.135, .175, .215, .25):
    for _ in range(4):
        a, far = rng.uniform(0, math.tau), rng.uniform(.4, 1.3)
        t = np.linspace(a, a + far, 40)
        paint("line", [polar(r * (1 + .05 * math.sin(3 * s + r * 90)) + .004 * (s - a), s) for s in t], .7, .38, wide=.0006)

# The points of the star.
for a in rng.uniform(0, math.tau, 170):
    crack(star(a) * rng.uniform(.75, 1.), a, rng.uniform(.008, .045), rng.uniform(.0008, .0022), 0., .22, .8)

# The splinters: cells that grow with the distance from the hole and are longer outwards than across.
n = 5200
u, a = rng.uniform(math.log(.008), math.log(.140), n), rng.uniform(0, math.tau, n)
long = 2.1
sites = np.concatenate([np.column_stack([u / long, a + k * math.tau]) for k in (-1, 0, 1)])
cells = Voronoi(sites)
for i in range(n, 2 * n):
    region = cells.regions[cells.point_region[i]]
    if -1 in region or not region:
        continue
    r, way = math.exp(u[i - n]), a[i - n]
    if r > star(way) or r > star(way) * .5 and rng.random() < .3:
        continue
    corners = [polar(math.exp(min(v[0] * long, -1.7)), v[1]) for v in cells.vertices[region]]
    near = 1 - r / star(way)
    glint = rng.random() ** 3
    paint("face", corners, .30 + .45 * near + .5 * glint, .03 + .75 * near ** 1.1 + .55 * glint * (1 - near), rng.normal(0, .45, 2))
    for p, q in zip(corners, corners[1:] + corners[:1]):
        if rng.random() < .55:
            paint("line", [p, q], rng.uniform(.55, 1.), .35 + .5 * near + .25 * rng.random(), wide=.0005 + .0009 * rng.random() ** 2)

# Threads across them, so that no two splinters look alike.
for _ in range(520):
    a = rng.uniform(0, math.tau)
    crack(star(a) * rng.uniform(.25, .95), a + rng.normal(0, .1), rng.uniform(.010, .035), rng.uniform(.0006, .0016), rng.normal(0, .10), .15, .75)

# Crushed to powder around the hole, in fine rays.
for a in rng.uniform(0, math.tau, 900):
    r0, r1 = HOLE * rng.uniform(1., 2.), rng.uniform(.012, .034)
    paint("line", [polar(r0, a), polar(r1, a + rng.normal(0, .03))], rng.uniform(.5, .95), rng.uniform(.6, .95), rng.normal(0, .4, 2), .0005)
ring = [polar(1, t) for t in np.linspace(0, math.tau, 60)]
paint("face", [HOLE * 1.45 * p for p in ring], .85, .95, (0, 0))
# In the film it is dark in there.
paint("face", [HOLE * p for p in ring], .0, .88, (0, 0))

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "street", "bullet_hole.png")
Image.merge("RGBA", [layers[k].resize((SIZE, SIZE), Image.LANCZOS) for k in ("white", "lean_x", "lean_y", "hides")]).save(out, optimize=True)
