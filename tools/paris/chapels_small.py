"""The small chapels for bake.py: those of convents, hospitals and schools, and a few small modern churches. Each is an ordinary building of the register, mostly in a court, that was a plain block before.

As in churches_parish.py a chapel is a line of sizes in SIZES, read from the laser scan in its own axes: u along its longer side, v to the left of that, heights in metres above the ground around it
(the `ground` in PLACES). `front_of` makes the gable with the door, `modern` a low hall of the 1960s. Those that photos show well are drawn one by one.
"""
import math

import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import LineString, Point, Polygon, box

import churches_parish as CP
import church_fronts as Q
import churches_more as CY
import churches_quarters as CZ
import churches_small as CX
import figures
import fronts as FR
import louvre as LV
import palaces as PA
import parish_fronts as PF
from churches import BLUE, SLATE, TILE, between, plane, round_top, tent
from churches_east import light
from churches_parish import CLASSIC, GOTHIC, MODERN, ROMAN, church
from churches_west import TRAVERTINE
from monuments import limb, steps
from monuments_east import BRICK
from monuments_south import CONCRETE, TURF
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, pointed, wall
from palaces import VERDIGRIS
from towers import BROWN, SMOKE

OCHRE, WHITE, CLAY, UMBER = 45, 10, 11, 46

G = dict(GOTHIC, pitch=4.4, low=(1.4, 4.0), high=(1.4, 4.8), butt=(.7, .6), tip=0)
R = dict(ROMAN, pitch=4.2, low=(1.2, 2.8), high=(1.3, 3.6), butt=(.7, .25))
C = dict(CLASSIC, pitch=4.6, low=(1.4, 3.0), high=(1.5, 4.0), butt=(.7, .14))
M = dict(MODERN, arch=True, pitch=3.0, low=(.7, 2.6), high=(.8, 3.6), butt=(.4, .12))


# --- Tools ----------------------------------------------------------------------------------------------------------------------------------------------------

def front_of(door=(1.9, 3.3), above="rose", r=1.0, n=3, size=(.75, 2.6), hood=None, bell=None, corners=True, leaf=WOOD, up=0.0, saint=None, low=(), out=.25, eye=0.0, cross=True, band=True, words=None):
    """The front of a chapel: a gable with a door. above: what lets in the light over it: "rose" (a round window), "three" (n tall windows), "one" (a large one) or "none"; hood: "gable" or "round", over the
    door; bell: (half width, height) of a bell in an arch on the tip; up: steps before the door; saint: the luck of a statue over the door; low: [(x, width, height)] of side doors; eye: the radius of a small
    round window in the gable; words: over the door."""
    def draw(m, F, w, high, ridge, st, finish):
        trim, arch = CP.TRIMS.get(finish, finish), st["arch"]
        dw, dh = min(door[0], w * 1.1), door[1]
        holes = [CP.leaves(m, F, dw, dh, 0, up, 0, .5, arch, leaf)]
        head = up + dh + .55
        if hood:
            CP.hood(m, F, 0, head, dw * .5 + .8, .9 if hood == "gable" else .7, .55, kind=hood, finish=trim, thick=.3, crest=False)
            for e in (-1, 1):
                m.block(F, e * (dw / 2 + .55) - .2, e * (dw / 2 + .55) + .2, up, head, 0, .4, trim)
            head += 1.1
        for x, a, b in low:
            holes.append(CX.FR_door(m, F, x, a, up, b, trim, leaf, 0, .35, .15))
        if words:
            FR.letters(m, F, words, 0, head + .3, .32, 0, .05, .06, BROWN)
            head += .8
        if saint is not None:
            Q.niche(m, F, 0, head + .6, 0, 1.5, saint, trim)
            head += 2.6
        slope = (ridge - high) / w
        if above == "rose":
            y = max(head + r + .5, high - r * .2)
            y = min(y, ridge - r * math.hypot(1, slope) - .6)
            if y - r > head:
                holes.append(CY.rose_window(m, F, 0, y, r, trim, 6 if r < 1.3 else 8, .35))
        elif above == "three":
            wide, tall = size
            sill = head + .5
            for i in range(n):
                x = (i - (n - 1) / 2) * wide * 1.75
                t = min(tall + (.7 if n % 2 and i == n // 2 else 0), ridge - abs(x) * slope - 1.2 - sill)
                if t > wide * 1.2:
                    holes.append(light(m, F, wide, t, x, sill, arch, 1, .4))
        elif above == "one":
            wide, tall = size
            tall = min(tall, ridge - wide * .5 * slope - 1.0 - head - .4)
            holes.append(Q.bay(m, F, wide, tall * .6 if not arch else 0, tall, 0, head + .4, 3 if wide > 2.2 else 2, 0, .45, "ringed", trim, .22, round_=arch))
        if eye:
            y = ridge - eye * math.hypot(1, slope) - .7
            holes.append(CY.rose_window(m, F, 0, y, eye, trim, 5, .3))
        shape = Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, high), (0, ridge + .15), (-w, high)])
        wall(m, F, 0, shape, holes, .5, finish)
        for e in (-1, 1):
            Q.coping(m, F, (e * (w + .3), high - .1), (0, ridge + .3), 0, .55, .3, trim, high=.4)
            if corners:
                m.block(F, *sorted((e * w, e * (w - .7))), CP.FOOT, high - .4, 0, out, trim if finish in CP.TRIMS else finish)
                m.block(F, *sorted((e * (w + .1), e * (w - .85))), high - .4, high - .05, -.2, out + .1, trim)
        if band:
            under = shapely.union_all(holes).intersection(box(-99, high - .5, 99, high - .1))
            if under.is_empty:
                m.ledge(F, -w, w, high - .3, .3, 0, .2, trim)
            m.block(F, -w, -dw / 2 - .65, CP.FOOT, .7, 0, .12, finish), m.block(F, dw / 2 + .65, w, CP.FOOT, .7, 0, .12, finish)
        if up:
            steps(m, F, -dw * .9, dw * .9, up * 2.0 + .3, .0, 0, up, max(int(round(up / .16)), 1))
        if bell:
            CX.bell_gable(m, F, 0, ridge + .3, *bell, trim)
        elif cross:
            CP.cross_on(m, *F.at([0, 0], -.2)[:2], ridge + .5, 1.5)
    return draw


def turret(m, u, v, r, foot, top, tip, finish=SLATE, sides=4):
    """A small bell turret on a ridge."""
    CZ.lantern(m, u, v, r, foot, tip, finish) if sides == 8 else CX.belfry(m, u, v, r, foot, top, (1, r * .9, (top - foot) * .55, foot + (top - foot) * .3), finish=finish, corner=0)
    if sides != 8:
        CX.slate_spire(m, u, v, r, top, tip, lucarnes=False, flare=.25)


def modern(tops, door, a=0.0, finish=CONCRETE, glass=GLASS, kind="slits", wide=3.2, roof=LEAD, trim=None, cross=2.4, inner=(), step=2.4, fronts=()):
    """A hall of the 1960s: flat roofs, bare walls. tops: [(a piece of the plan or None for the rest, height, finish of its roof)]; door: (u, v), the wall nearest to it gets the entrance; kind: "slits" (tall
    narrow windows), "band" (a row of windows below the roof), "claustra" or "bare"; inner: pieces of plan that stay open."""
    def draw(m, plans):
        whole = shapely.union_all(list(plans.values())).buffer(.2, join_style="mitre").buffer(-.2, join_style="mitre")
        left, parts, trim_ = whole, [], finish if trim is None else trim
        for where, high, *own in tops:
            piece = left if where is None else left.intersection(where)
            left = left.difference(piece.buffer(.01))
            parts.append((piece, high, None, None))
            LV.flat(m, piece, high - .25, own[0] if own else roof)
        best = [None, 1.5]

        def side(p, q, under, top, n):
            F, l = between(p, q)
            foot, holes = CP.FOOT if under is None else under, []
            for way, own in fronts:
                if under is None and np.dot(n[:2], way) > .9 and l > 4:
                    return wall(m, F, 0, box(-l / 2, foot, l / 2, top), own(m, F, l, top), .35, finish)
            x = float(np.dot([*door, 0] - F.o, F.r))
            near = abs(float(np.dot(np.array([*door, 0]) - F.o, F.n)))
            here = under is None and near < best[1] and abs(x) < l / 2 - .3
            if here:
                w = min(wide, l - .8)
                x = min(max(x, -l / 2 + w / 2 + .3), l / 2 - w / 2 - .3)
                holes.append(FR_glass(m, F, x, w, 0, min(2.6, top - .8), trim_))
                m.block(F, x - w / 2 - .5, x + w / 2 + .5, min(2.6, top - .8) + .1, min(2.6, top - .8) + .3, 0, 1.3, trim_)
                m.block(F, x - w / 2 - .5, x + w / 2 + .5, min(2.6, top - .8) + .02, min(2.6, top - .8) + .1, 0, 1.3, DARK)
                if cross and top > 4.4:
                    k = l / 2 - .9 if l > w + 4 else 0
                    m.block(F, k - .07, k + .07, top - .7 - cross, top - .7, .1, .24, IRON), m.block(F, k - cross * .3, k + cross * .3, top - .7 - cross * .32, top - .7 - cross * .32 + .14, .1, .24, IRON)
            base = foot + .4 if under is not None else .9
            room = top - .8 - base
            if l > 2.5 and room > .8:
                n_ = max(int(l / step), 1)
                for i in range(n_):
                    c = -l / 2 + (i + .5) * l / n_
                    if here and abs(c - x) < wide / 2 + .8:
                        continue
                    if kind == "slits":
                        for d in (-.32, .32):
                            k = box(c + d - .14, base, c + d + .14, base + room)
                            m.relief(F, k, -.35, -.33, glass, sides=False)
                            holes.append(k)
                    elif kind == "band":
                        k = box(c - l / n_ / 2 + .12, top - 1.5, c + l / n_ / 2 - .12, top - .6)
                        m.relief(F, k, -.3, -.28, glass, sides=False)
                        holes.append(k)
                    elif kind == "claustra" and l > 4:
                        holes.append(Q.claustra(m, F, c, base, min(l / n_ - .8, 2.4), min(room, 4.8), 0, trim_))
            wall(m, F, 0, box(-l / 2, foot, l / 2, top), holes, .35, finish)
            m.block(F, -l / 2 - .06, l / 2 + .06, top - .35, top, -.3, .1, trim_)
        shell(m, [(g, h, None, side) for g, h, _, _ in parts], .1)
        for g, h, _, _ in parts:                                                                       # the rim seen from above
            LV.flat(m, g.difference(g.buffer(-.3, join_style="mitre")), h, trim_)
        return CP.with_front(m, whole, whole)
    return draw


def FR_glass(m, F, x, w, y, h, finish=CONCRETE):
    """Glass doors in a thin frame. Returns the hole."""
    q = box(x - w / 2, y, x + w / 2, y + h)
    m.relief(F, q, -.3, -.28, GLASS, sides=False)
    n = max(int(round(w / 1.1)), 1)
    for i in range(n + 1):
        k = x - w / 2 + i * w / n
        m.block(F, max(k - .04, x - w / 2), min(k + .04, x + w / 2), y, y + h, -.28, -.2, IRON)
    m.block(F, x - w / 2, x + w / 2, y + 2.05, y + 2.13, -.28, -.2, IRON)
    m.relief(F, q.buffer(.1, join_style="mitre").difference(q), -.1, .06, finish)
    return q


def sheet(m, pieces, finish, thick=.25):
    """A roof of flat pieces, [(u, v, z), …] each, counterclockwise from above, of any outline, with its lower side."""
    for c in pieces:
        c = np.array(c, float)
        high = {(round(x, 6), round(y, 6)): z for x, y, z in c}
        for t in shapely.get_parts(shapely.constrained_delaunay_triangles(Polygon(c[:, :2]))):
            q = np.array([(x, y, high[round(x, 6), round(y, 6)]) for x, y in t.exterior.coords[:3]])
            n = np.cross(q[1] - q[0], q[2] - q[0])
            if n[2] < 0:
                q, n = q[::-1], -n
            n = n / np.linalg.norm(n)
            m.add(q[None], np.repeat(n[None, None], 3, 1), finish)
            m.add(q[None, ::-1] - [0, 0, thick], np.repeat(-n[None, None], 3, 1), finish)


# --- Fronts drawn after photos ---------------------------------------------------------------------------------------------------------------------------------------

def pane(m, F, x, y, w, h, trim=STONE, n=2, arch=False, deep=.35, wide=.16):
    """A window in its frame. Returns the hole."""
    return PF.pane(m, F, round_top(w, h, x, y) if arch else box(x - w / 2, y, x + w / 2, y + h), 0, deep, wide, trim, n, .9, out=.06)


def end_wall(m, F, w, high, ridge, holes, finish, trim=STONE, corner=.7, out=.25, cross=True, deep=.5, leaves_=0.0):
    """The wall of a gable around its holes, with the stones on its slopes."""
    wall(m, F, 0, Polygon([(-w, CP.FOOT), (w, CP.FOOT), (w, high), (0, ridge + .15), (-w, high)]), holes, deep, finish)
    for e in (-1, 1):
        Q.coping(m, F, (e * (w + .3), high - .1), (0, ridge + .3), 0, .55, .3, trim, leaves_, .4)
        if corner:
            m.block(F, *sorted((e * w, e * (w - corner))), CP.FOOT, high - .4, 0, out, trim)
            m.block(F, *sorted((e * (w + .1), e * (w - corner - .15))), high - .4, high - .05, -.2, out + .1, trim)
    if cross:
        CX.cross_of_stone(m, F, 0, ridge + .4, 1.4, -.2, trim)


def porch(m, F, x, y, half, rise, out, posts="column", finish=STONE, cover=SLATE, r=.2, shut=True):
    """A small roof with a gable before a door: y its eaves; posts: "column", "wood", "bracket"."""
    front = Polygon([(x - half, y), (x + half, y), (x, y + rise)])
    if shut:
        m.relief(F, front, out - .3, out - .05, finish)
    for e in (-1, 1):
        q = [F.at([x + e * (half + .25), y - .15 * rise / half], z) for z in (out + .15, -.1)] + [F.at([x, y + rise + .12], z) for z in (-.1, out + .15)]
        plane(m, q, cover)
        plane(m, [p - [0, 0, .12] for p in q][::-1], cover)
        a, b = np.array([x + e * (half + .25), y - .15 * rise / half]), np.array([x, y + rise + .12])
        m.quads(np.stack([F.at(a - [0, .16], out + .16), F.at(b - [0, .16], out + .16), F.at(b, out + .16), F.at(a, out + .16)])[::e or 1][None], F.n[None], finish)
        k = x + e * (half - .28)
        if posts == "column":
            CP.pillar(m, F.at([k, 0], out - .35), r, y - .3, finish, "corinthian", False)
        elif posts == "wood":
            m.block(F, k - .09, k + .09, 0, y - .1, out - .4, out - .2, finish)
        else:
            m.quads(np.stack([F.at([k - .08, y - 1.2], .02), F.at([k + .08, y - 1.2], .02), F.at([k + .08, y - .1], out - .15), F.at([k - .08, y - .1], out - .15)])[None], F.n[None], finish)
        m.block(F, k - .16, k + .16, y - .3, y, 0, out - .06, finish)
    m.block(F, x - half, x + half, y - .3, y, out - .5, out - .06, finish)


def spire_of_stone(m, u, v, r, mid, tip, openings, finish=STONE, foot=None, front=None, turrets=2.8, below=None):
    """A square tower with a slender spire of stone between four small ones."""
    CX.belfry(m, u, v, r, CP.FOOT if foot is None else foot, mid, openings, finish, front=front, corner=.5, below=below)
    Q.pierced(m, u, v, r * .92, mid, tip, 8, ((.2, .3, .07), (.45, .3, .05)), finish)
    for a in (-1, 1):
        for b in (-1, 1):
            CZ.pyramid(m, u + a * r * .82, v + b * r * .82, r * .2, mid, mid + turrets, finish)
    CP.cross_on(m, u, v, tip - .3, 1.3)


def simon(m, F, w, high, ridge, st, finish):
    """Croix-Saint-Simon, 1911: a Romanesque portal above a double stairway."""
    f = 2.9
    holes = [Q.lunette(m, F, 0, 2.2, f, 2.5, 0, STONE, .5, luck=4, columns_=True)]
    m.relief(F, CX.arch_ring(4.4, 6.0, 0, f, .45), 0, .3, STONE)
    for e in (-1, 1):
        holes.append(light(m, F, .85, 2.0, e * 5.6, f + .5, True, 1))
        m.relief(F, CX.arch_ring(2.5, 4.3, e * 5.6, f, .35), 0, .2, STONE)
        figures.relief(m, F, e * 5.6 - .8, e * 5.6 + .8, f + 3.0, f + 3.7, STONE, 3 + e)
        m.block(F, e * 3.3 - .4, e * 3.3 + .4, CP.FOOT, 9.4, 0, .5, STONE)
        m.ledge(F, e * 3.3 - .5, e * 3.3 + .5, 9.2, .4, .3, .35, STONE)
    end_wall(m, F, w, high, ridge, holes, finish, cross=False, corner=.9, out=.5)
    m.ledge(F, -w, w, 2.4, .35, 0, .25, STONE)
    Q.niche(m, F, 0, 9.4, .1, 1.7, 2, STONE)
    CX.bell_gable(m, F, 0, ridge + .1, 1.3, 3.4)
    # The stairway: a landing on two arches, with steps down to both sides.
    m.block(F, -2.4, 2.4, CP.FOOT, f, 0, 3.0, STONE)
    for e in (-1, 1):
        m.relief(F, round_top(1.7, 2.1, e * 1.15, 0), 3.0, 3.02, DARK)
        m.relief(F, CX.arch_ring(1.7, 2.1, e * 1.15, 0, .25), 3.0, 3.08, STONE)
        n = 17
        for i in range(n):
            a, b = e * (2.4 + i * .3), e * (2.4 + (i + 1) * .3)
            m.block(F, min(a, b), max(a, b), CP.FOOT, f * (1 - (i + 1) / (n + 1)), 1.4, 3.0, STONE)
        CZ.balusters(m, F.at([e * 2.4, f], 2.9), F.at([e * (2.4 + n * .3), .1], 2.9))
        CZ.balusters(m, F.at([e * 2.4, f], 1.5), F.at([e * (2.4 + n * .3), .1], 1.5))
    CZ.balusters(m, F.at([-2.4, f], 2.9), F.at([2.4, f], 2.9))


def dieu(m, F, w, high, ridge, st, finish):
    """Saint-Jean-de-Dieu, 1892: a wheel of glass between saints in a great arch, a porch on two columns."""
    holes = [CP.leaves(m, F, 1.9, 3.3, 0, 0, 0, .6, True, CLAY), CY.rose_window(m, F, 0, 12.7, 1.75, STONE, 8, .4), CY.rose_window(m, F, 0, 18.4, .5, STONE, 5, .3)]
    porch(m, F, 0, 3.5, 1.95, 1.7, 2.1)
    holes += [light(m, F, .6, 1.4, x, y, True, 1) for x, y in ((3.2, 2.8), (4.7, 4.0), (-3.2, 2.8))]
    m.relief(F, CX.arch_ring(6.4, 7.6, 0, 8.6, .4), 0, .28, STONE)
    m.ledge(F, -w, w, 8.0, .35, 0, .25, STONE)
    for e in (-1, 1):
        figures.put(m, F, figures.one("church", 5 + e), e * 2.3, 9.0, .25, 1.75, STONE)
        m.block(F, e * 2.3 - .35, e * 2.3 + .35, 8.6, 9.0, 0, .5, STONE)
    end_wall(m, F, w, high, ridge, holes, finish, corner=1.1, out=.6)


def boucicaut(m, F, w, high, ridge, st, finish):
    """The hospital's chapel, 1897: bricks between white stones, a bell on the tip."""
    f = .7
    d = CP.leaves(m, F, 1.7, 3.0, 0, f, .5, .9, True, WOOD)
    m.relief(F, box(-1.75, CP.FOOT, 1.75, 5.3).difference(d), 0, .5, STONE)
    q = CX.arch_ring(2.1, 1.35, 0, f + 3.2, .3)
    m.relief(F, q, .5, .62, STONE)
    porch(m, F, 0, 5.3, 1.9, 1.0, .75, None, STONE, TILE)
    big = round_top(4.0, 3.0, 0, 5.9)
    m.relief(F, big.buffer(.35).intersection(box(-9, 5.9, 9, 99)).difference(big), 0, .14, STONE)
    end_wall(m, F, w, high, ridge, [big, d], STONE, cross=False, corner=.8)
    m.relief(F, big, -.3, -.12, finish)
    CX.bell_gable(m, F, 0, ridge + .1, .75, 2.4)
    steps(m, F, -1.7, 1.7, 1.9, .5, 0, f, 4)


def enfant(m, F, w, high, ridge, st, finish):
    """The chapel of the catechisms, Rue Las Cases, 1881."""
    holes = [CX.FR_door(m, F, 0, 2.5, .3, 3.5, STONE, CLAY, 0, .5, .3)]
    holes += [pane(m, F, e * x, 1.4, 1.1, 2.9, STONE, 2) for e in (-1, 1) for x in (2.9, 5.3)] + [pane(m, F, e * 5.4, 6.2, 1.0, 1.9, STONE, 2) for e in (-1, 1)]
    holes.append(Q.bay(m, F, 3.0, 3.6, 5.8, 0, 5.9, 2, 0, .55, "ringed", STONE, .35, hood=.5))
    for y in (4.5, 5.4):
        m.ledge(F, -w, w, y, .3, 0, .25, STONE)
    Q.tracery(m, F, -1.7, 1.7, 4.6, .8, .1, STONE)
    end_wall(m, F, w, high, ridge, holes, finish, corner=0, cross=False)
    for e in (-1, 1):
        Q.pier(m, F, e * (w - .1), .45, 0, high + .2, .7, STONE, 2.6)
        Q.pier(m, F, e * 4.0, .35, 5.4, ridge - 4.0 * (ridge - high) / w + .8, .5, STONE, 2.2)
        for i in range(1, 6):                                                                          # blocks on the slope like steps
            x = w * (1 - i / 6.2)
            y = ridge - x * (ridge - high) / w
            m.block(F, *sorted((e * (x - .22), e * (x + .22))), y + .2, y + .85, -.35, .2, STONE)
    m.buds(F.at([0, ridge + 1.0], -.1), .5, STONE)


def joseph(m, F, w, high, ridge, st, finish):
    """Saint-Joseph's hospital: a low porch with an arcade, five steps of slender arches in the gable behind it, and a bell on that."""
    holes = [light(m, F, 1.0, 2.3, x, 5.6, True, 1) for x in (-3.0, -1.5, 0, 1.5, 3.0)] + [Q.lunette(m, F, 0, 2.4, 0, 3.0, 0, STONE, .4, luck=7)]
    end_wall(m, F, w, high, ridge, holes, finish)
    m.ledge(F, -w, w, 5.0, .3, 0, .25, STONE)
    m.relief(F, box(-.8, 11.0, .8, 12.6).difference(disc(0, 11.8, .55)), 0, .12, STONE)


def joseph_gable(m):
    G = Frame((-16.6, 0, 0), (-1, 0, 0))
    for x, y, h in ((0, 17.6, 3.4), (1.5, 16.6, 2.9), (3.0, 15.0, 2.4), (5.0, 11.4, 2.4)):
        for e in ((-1, 1) if x else (1,)):
            q = round_top(.75, h, e * x, y)
            m.relief(G, q, .02, .05, DARK, sides=False)
            m.relief(G, q.buffer(.2, join_style="mitre").difference(q), .02, .16, STONE)
    CX.bell_gable(m, G, 0, 22.7, 1.25, 4.4)
    for e in (-1, 1):
        Q.pier(m, G, e * 6.4, .5, 10.0, 16.2, .4, STONE, 2.8)


def lagache(m, F, w, high, ridge, st, finish):
    holes = [CP.leaves(m, F, 1.9, 3.2, 0, 0, 0, .5, True), Q.bay(m, F, 2.2, 0, 3.6, 0, 9.2, 2, 0, .45, "ringed", STONE, .25, round_=True)]
    m.relief(F, disc(0, 16.6, .75), 0, .06, 40)
    m.relief(F, disc(0, 16.6, .95).difference(disc(0, 16.6, .75)), 0, .14, STONE)
    PF.dial(m, F, 0, 16.6, .72, .07, IRON)
    end_wall(m, F, w, high, ridge, holes, finish, cross=False)
    m.lathe(F.at([0, ridge - .4], -.5), [(.8, 0), (.8, 1.0), (.95, 1.1), (.6, 1.2), (.55, 2.7), (.85, 2.9), (.8, 3.1), (.45, 3.7), (.1, 4.1), (.04, 5.0)], 8, VERDIGRIS, flat=True)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.relief(Frame(F.at([0, ridge - .4], -.5) + d * .54, d), round_top(.26, 1.0, 0, 1.4, 3), 0, .03, DARK, sides=False)


def fondary(m, F, w, high, ridge, st, finish):
    """Notre-Dame-de-Grâce, Rue Fondary, 1930s: rough stones, a wheel of glass, a square tower at the corner."""
    holes = [Q.lunette(m, F, 0, 2.5, .15, 2.2, 0, STONE, .45, luck=9), CY.rose_window(m, F, 0, 8.1, 1.35, STONE, 8, .35)]
    holes += [light(m, F, .42, 1.4, x, 4.7, True, 1) for x in (-1.9, -.95, 0, .95, 1.9)] + [light(m, F, .35, 1.3, x, 1.2, True, 1) for x in (-3.6, 3.0)]
    end_wall(m, F, w, high, ridge, holes, finish, corner=0)
    m.ledge(F, -w, w, high - .2, .25, 0, .15, STONE)


def fondary_tower(m, u, v, r):
    F = Frame((u + r, v, 0), (1, 0, 0))
    d = CP.leaves(m, F, 1.0, 2.3, 0, .15, 0, .28, True)
    CX.belfry(m, u, v, r, CP.FOOT, 14.2, (3, .5, 1.5, 11.7), 28, front={0: [d]}, corner=0)
    Q.niche(m, F, 0, 5.0, 0, 1.4, 3, STONE)
    CZ.pyramid(m, u, v, r, 14.2, 15.4, SLATE, .35)
    CP.cross_on(m, u, v, 15.3, 1.2)


def soult(m, F, w, high, ridge, st, finish):
    """Notre-Dame-de-la-Paix, Rue de Picpus, 1841: plaster, a portico on two columns, a clock in the pediment."""
    holes = [CX.FR_door(m, F, 0, 2.0, .35, 3.6, STONE, SMOKE, 0, .8, .3), pane(m, F, 0, 8.1, 1.5, 1.1, STONE, 3)] + [pane(m, F, e * 4.3, 1.8, 1.1, 2.7, STONE, 2) for e in (-1, 1)]
    wall(m, F, 0, box(-w, CP.FOOT, w, high), holes, .6, finish)
    for e in (-1, 1):
        CP.pillar(m, F.at([e * 1.7, .35], 1.6), .3, 5.3, STONE, "doric", False)
        Q.pilaster(m, F, e * 1.7, .35, 5.65, .3, .25, STONE, "doric")
        Q.pilaster(m, F, e * (w - .6), 0, 11.0, .45, .2, STONE, "doric")
        Q.pilaster(m, F, e * 3.1, 7.0, 11.0, .3, .15, STONE, "doric")
        CP.swag(m, F, e * 1.6, 9.6, .5, .4, .1, STONE)
    m.block(F, -2.2, 2.2, 0, .35, 0, 2.2, STONE)
    CP.beam_on(m, F, -2.1, 2.1, 5.65, 6.6, 1.95, STONE, "plain", z_back=-.1)
    CP.hood(m, F, 0, 6.6, 2.3, .9, 1.95, "round", STONE, 2.0, False)
    m.block(F, -w - .1, w + .1, 11.0, 11.5, -.2, .3, STONE)
    m.block(F, -w - .2, w + .2, high - .5, high, -.2, .55, STONE)
    CP.hood(m, F, 0, high, w + .2, ridge - high + .2, .45, "gable", STONE, .8, False)
    m.relief(F, disc(0, high + 1.55, .85), .1, .3, 40)
    m.relief(F, disc(0, high + 1.55, 1.1).difference(disc(0, high + 1.55, .85)), .1, .42, STONE)
    PF.dial(m, F, 0, high + 1.55, .8, .31, IRON)
    at = F.at([0, 0], -2.0)
    m.block(Frame((at[0], at[1], 0), F.n), -1.3, 1.3, high, ridge + 1.0, -1.3, 1.3, TRAVERTINE)
    LV.flat(m, box(at[0] - 1.3, at[1] - 1.3, at[0] + 1.3, at[1] + 1.3), ridge + 1.0, VERDIGRIS)
    m.lathe((at[0], at[1], ridge + 1.0), [(1.15, 0), (1.15, .3), (.85, .35), (.85, 2.2), (1.1, 2.4), (1.05, 2.6), (.75, 3.3), (.3, 3.8), (.25, 4.4), (.05, 4.8), (.04, 6.0)], 8, VERDIGRIS, flat=True)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        m.relief(Frame(np.array([at[0], at[1], ridge + 1.0]) + d * .8, d), round_top(.4, 1.4, 0, .5, 3), 0, .03, DARK, sides=False)


def martyr(m, F, w, high, ridge, st, finish):
    """Rue Yvonne-le-Tac, 1887: two tall lancets and a flower above a bare wall. The street lies 2 m above the court."""
    holes = [light(m, F, 1.35, 6.4, e * 1.05, 5.6, False, 2) for e in (-1, 1)] + [CY.rose_window(m, F, 0, 13.4, 1.15, STONE, 6, .35)]
    holes += [light(m, F, .45, 1.6, e * 3.9, y, False, 1) for e in (-1, 1) for y in (5.6, 10.0)]
    m.ledge(F, -w, w, 5.0, .35, 0, .3, STONE)
    m.ledge(F, -w, w, 3.9, .3, 0, .2, STONE)
    end_wall(m, F, w, high, ridge, holes, finish, corner=0)
    m.relief(F, disc(0, 17.6, .3), .02, .05, DARK, sides=False)


def martyr_tower(m):
    CX.belfry(m, 5.4, -6.9, 1.7, 13.0, 21.0, (2, .6, 2.0, 18.4), STONE, corner=.35)
    CX.slate_spire(m, 5.4, -6.9, 1.8, 21.0, 25.4, lucarnes=False, flare=.4)


def visited(m):
    """Eight small gables around the foot of the dome, and the wall below them."""
    m.lathe((-11.2, -2.9, 0), [(4.9, CP.FOOT), (4.9, 14.2)], 8, STONE, flat=True)
    for k in range(8):
        a = math.pi * (k + .5) / 4
        d = np.array([math.cos(a), math.sin(a), 0])
        G = Frame(np.array([-11.2, -2.9, 0]) + d * 4.7, d)
        h = light(m, G, 1.1, 2.8, 0, 16.0, True, 1, z=.35)
        CX.slab(m, G, Polygon([(-1.7, 15.0), (1.7, 15.0), (1.7, 19.4), (0, 21.8), (-1.7, 19.4)]), [h], .4, STONE, .35, 1.4)
        m.buds(G.at([0, 22.1], .2), .3, STONE)


def sava(m, F, w, high, ridge, st, finish):
    """Rue du Simplon, a chapel of 1896."""
    arch = Q.lunette(m, F, 0, 1.7, .4, 2.3, 0, STONE, .35, luck=6)
    holes = [arch] + [light(m, F, .85, h, x, 6.3, True, 1) for x, h in ((-1.3, 2.7), (0, 3.4), (1.3, 2.7))] + [pane(m, F, e * 3.3, 1.5, .9, 1.7, STONE, 2) for e in (-1, 1)]
    m.relief(F, CX.arch_ring(4.3, 4.9, 0, 6.0, .4), 0, .22, STONE)
    porch(m, F, 0, 4.1, 1.5, 1.3, .7, "bracket", shut=False)
    m.ledge(F, -w, w, 5.6, .3, 0, .2, STONE), m.ledge(F, -w, w, 9.0, .25, 0, .15, STONE)
    end_wall(m, F, w, high, ridge, holes, finish, cross=False, corner=.8, out=.35)
    Q.bumps(m, F, (-w + .8, high - .5), (0, ridge - .5)), Q.bumps(m, F, (0, ridge - .5), (w - .8, high - .5))
    for e in (-1, 1):
        m.block(F, e * (w - .4) - .5, e * (w - .4) + .5, high - .2, high + 1.5, -.7, .4, STONE)
        CZ.pyramid(m, *F.at([e * (w - .4), 0], -.15)[:2], .62, high + 1.5, high + 2.3, STONE)
    CX.bell_gable(m, F, 0, ridge + .1, .8, 3.0)
    steps(m, F, -1.3, 1.3, 1.2, 0, 0, .4, 3)


def sava_house(m):
    """The parsonage beside it, with a slate roof and a wooden hood over its door."""
    p = Polygon([(-5.9, 1.3), (11.55, 1.3), (11.55, 8.7), (-5.9, 8.7)])
    s = dict(bays=4, rows=[dict(y=1.3, high=2.1, wide=1.1, fill="iron", top="seg", crown="key", only=(1, 2, 3)), dict(y=.2, high=2.9, wide=1.4, fill="door", only=(0,))], ledges=[(.9, .25, .1), (4.4, .4, .4)],
             dormers=dict(kind="stone", y=.5, wide=1.1, high=1.7, only=(1, 2), z=.1))

    def side(a, b, under, top, n):
        F, l = FR.front(m, a, b, s if n[0] > .9 else dict(rows=[dict(y=1.2, high=1.9, wide=1.1)], pitch=4.0) if n[1] > .5 or n[0] < -.5 else dict(rows=[]), top)[:2]
        if n[0] > .9:
            porch(m, F, -l / 2 + l / 8, 3.5, 1.1, .8, 1.1, "bracket", WOOD, shut=False)
    shell(m, [(p, 4.6, None, side)], .12)
    LV.roof(m, p, [(1.1, 7.2), (3.4, 8.2)], 4.6)


def corpus(m, F, w, high, ridge, st, finish):
    """Avenue de Friedland, 1874: rows of round arches, the way in at the right."""
    holes = [Q.lunette(m, F, 2.75, 2.0, 0, 2.4, 0, STONE, .35)]
    holes += [light(m, F, .75, 1.9, x, 2.6, True, 1) for x in (-3.4, -2.4, -.9, .1)]
    for c in (-2.7, 0, 2.7):
        holes += [light(m, F, .62, h, c + d, 6.2, True, 1) for d, h in ((-.78, 3.0), (0, 3.6), (.78, 3.0))]
        m.relief(F, CX.arch_ring(2.4, 4.6, c, 5.9, .25), 0, .15, STONE)
    holes += [light(m, F, .6, 2.0, x, 12.0, True, 1) for x in (-.9, 0, .9)]
    for y in (2.1, 5.2, 11.2):
        m.ledge(F, -w, w, y, .3, 0, .2, STONE)
    FR.letters(m, F, "EGLISE DU SAINT SACREMENT", 2.75, 2.45, .16, .02, .04, .03, BROWN)
    end_wall(m, F, w, high, ridge, holes, finish, corner=.6)


def bineau(m, F, w, high, ridge, st, finish):
    """The English chapel of Neuilly, 1878."""
    holes = [Q.gate(m, F, 0, 1.7, 2.6, 4.2, 2, 3, 0, .5), Q.bay(m, F, 2.7, 2.6, 4.6, 0, 7.4, 3, 0, .5, "ringed", STONE, .3, hood=.4)]
    end_wall(m, F, w, high, ridge, holes, finish, leaves_=1.2)
    for e in (-1, 1):
        Q.coping(m, F, (e * 2.4, 4.4), (0, 7.1), .1, .4, .5, STONE, .8)
        m.block(F, e * 2.2 - .28, e * 2.2 + .28, 0, 4.6, 0, .6, STONE)
        CZ.pyramid(m, *F.at([e * 2.2, 0], .3)[:2], .3, 4.6, 6.0, STONE)
        m.block(F, e * (w - .1) - .4, e * (w - .1) + .4, CP.FOOT, high - 1.2, 0, .8, STONE)
    m.relief(F, disc(0, 5.6, .5).difference(disc(0, 5.6, .34)), 0, .2, STONE)
    steps(m, F, -2.4, 2.4, 1.6, 0, 0, .5, 3)


def alfort(m, F, w, high, ridge, st, finish):
    """Alfortville, 1930s: yellow bricks, the bell in a pointed top on the gable."""
    holes = [CP.leaves(m, F, 1.6, 2.5, 0, .1, .35, 1.0, False, IRON)] + [light(m, F, .7, 2.2, e * x, 1.4, True, 1) for e in (-1, 1) for x in (2.9, 4.1)]
    end_wall(m, F, w, high, ridge, holes, finish, finish, corner=0, cross=False)
    top = Polygon([(-1.3, CP.FOOT), (1.3, CP.FOOT), (1.3, 7.4), (.95, 8.0), (.95, 9.6), (0, 12.4), (-.95, 9.6), (-.95, 8.0), (-1.3, 7.4)])
    slot = round_top(.7, 1.7, 0, 7.9)
    CX.slab(m, F, top, [holes[0], slot], .4, finish, .35, 1.6)
    PF.louvred(m, F, slot, .35, .4, IRON, .3, .12, STONE)
    q = Polygon([(-2.0, 2.9), (2.0, 2.9), (0, 4.9)]).union(box(-2.0, 2.6, 2.0, 2.9)).difference(holes[0].buffer(.05))
    m.relief(F, q, .3, .75, CONCRETE)
    Q.niche(m, F, 0, 5.0, .35, 1.9, 1, STONE, "madonna", roof=False)
    m.block(F, -.06, .06, 3.0, 4.4, .75, .85, CLAY), m.block(F, -.4, .4, 3.8, 3.92, .75, .85, CLAY)
    CP.cross_on(m, *F.at([0, 0], -.4)[:2], 12.2, 1.2)


# --- Halls that are not churches in shape -----------------------------------------------------------------------------------------------------------------------------

def tilted(faces, door=None, finish=CONCRETE, roof=LEAD, kind="slits", wide=3.0, step=2.6, rim=.35, trim=None, dressed=None, extra=None, tall=6.0, sill=.9):
    """A hall under a roof of sloping pieces: faces = [[(u, v, height), …] counterclockwise]. An edge that belongs to one piece only stands on a wall. kind as in `modern`, or "none";
    door: (u, v), beside the wall that gets it; dressed: a function (m, F, l, a, b, n) for a wall of its own, which returns its holes, or None."""
    def draw(m, plans):
        shape = shapely.union_all([Polygon([p[:2] for p in f]).buffer(.01) for f in faces]).buffer(-.01)
        count = {}
        key = lambda p: (round(p[0], 2), round(p[1], 2))
        for f in faces:
            for a, b in zip(f, f[1:] + f[:1]):
                count[frozenset((key(a), key(b)))] = count.get(frozenset((key(a), key(b))), 0) + 1
        edges = [(np.array(a, float), np.array(b, float)) for f in faces for a, b in zip(f, f[1:] + f[:1]) if count[frozenset((key(a), key(b)))] == 1]
        sheet(m, faces, roof, .02)
        near = min(edges, key=lambda e: LineString([e[0][:2], e[1][:2]]).distance(Point(door))) if door else None
        white = finish if trim is None else trim
        for a, b in edges:
            F, l = between(a[:2], b[:2])
            if l < .15:
                continue
            level = lambda x: a[2] + (b[2] - a[2]) * (x / l + .5)
            holes = dressed(m, F, l, a, b, F.n) if dressed else None
            if holes is None:
                holes = []
                gone = None
                if near is not None and near[0] is a:
                    x = min(max(float(np.dot([*door, 0] - F.o, F.r)), -l / 2 + wide / 2 + .3), l / 2 - wide / 2 - .3) if l > wide + .6 else 0
                    w = min(wide, l - .6)
                    h = min(2.6, level(x) - .7)
                    holes.append(FR_glass(m, F, x, w, 0, h, white))
                    m.block(F, x - w / 2 - .5, x + w / 2 + .5, h + .08, h + .28, 0, 1.3, white)
                    gone = (x - w / 2 - .6, x + w / 2 + .6)
                n = int(l / step)
                for i in range(n if kind != "none" and l > 2.5 else 0):
                    c = -l / 2 + (i + .5) * l / n
                    room = min(level(c - .8), level(c + .8)) - sill - .9
                    if room < .7 or (gone and gone[0] < c < gone[1]):
                        continue
                    if kind == "band":
                        t = min(level(c - l / n / 2), level(c + l / n / 2)) - .55
                        holes.append(box(c - l / n / 2 + .1, max(t - 1.3, sill), c + l / n / 2 - .1, t))
                        m.relief(F, holes[-1], -.3, -.28, GLASS, sides=False)
                    elif kind == "claustra":
                        holes.append(Q.claustra(m, F, c, sill, min(l / n - .8, 2.4), min(room, tall), 0, white))
                    else:
                        for d in (-.35, .35):
                            holes.append(box(c + d - .15, sill, c + d + .15, sill + min(room, tall)))
                            m.relief(F, holes[-1], -.35, -.33, GLASS, sides=False)
            wall(m, F, 0, Polygon([(-l / 2, CP.FOOT), (l / 2, CP.FOOT), (l / 2, b[2]), (-l / 2, a[2])]), holes, .35, finish)
            o = F.n * .12
            q = lambda p, d, e: np.array([p[0], p[1], p[2] + d]) + o * e
            m.quads(np.stack([[q(a, -rim, 1), q(b, -rim, 1), q(b, .06, 1), q(a, .06, 1)], [q(a, .06, 1), q(b, .06, 1), q(b, .06, -2), q(a, .06, -2)]]), np.stack([F.n, UP]), white)
        if extra:
            extra(m)
        return CP.with_front(m, shape, shape)
    return draw


def marie_street(m, F, l, top):
    """The Mariavites, Rue de Paradis: a door with a pediment in a low white wall."""
    d = CX.FR_door(m, F, 0, 1.9, .3, 2.7, STONE, WOOD, 0, .5, .45)
    CP.hood(m, F, 0, 3.75, 1.75, .85, .35, "gable", STONE, .35, False)
    m.block(F, -1.55, 1.55, 3.2, 3.75, 0, .22, STONE)
    FR.letters(m, F, "EGLISE SAINTE MARIE", 0, 3.38, .2, .22, .02, .03, BROWN)
    holes = [d]
    for e in (-1, 1):
        q = box(e * 2.6 - .3, 1.3, e * 2.6 + .3, 2.3)
        m.relief(F, q.buffer(.14, join_style="mitre").difference(q), 0, .08, STONE)
        holes.append(q), m.relief(F, q, -.15, -.13, GLASS, sides=False)
    m.block(F, 2.56, 2.64, 2.8, 3.9, .03, .1, IRON), m.block(F, 2.34, 2.86, 3.45, 3.53, .03, .1, IRON)
    m.ledge(F, -l / 2, l / 2, top - .3, .3, 0, .25, STONE)
    return holes


def copts_street(m, F, l, top):
    """Rue de Bagnolet's side street: five wide arches of an old workshop, the terrace of the church above."""
    n, holes = 5, []
    for i in range(n):
        c = -l / 2 + (i + .5) * l / n
        q = round_top(2.3, .75, c, 3.3).union(box(c - 1.15, .1, c + 1.15, 3.31)).intersection(box(c - 2, 0, c + 2, 4.0))
        m.relief(F, q, -.5, -.48, GLASS, sides=False)
        FR.grille(m, F, c - 1.1, c + 1.1, .15, 3.1, -.2, .16, False)
        holes.append(q)
    for i in range(n + 1):
        x = min(max(-l / 2 + i * l / n, -l / 2 + .35), l / 2 - .35)
        Q.pilaster(m, F, x, 0, 4.6, .34, .28, STONE, "doric")
    m.ledge(F, -l / 2, l / 2, 4.6, .6, 0, .45, STONE)
    m.block(F, -l / 2, l / 2, 5.2, 5.7, -.3, .12, STONE)
    FR.railing(m, F, -l / 2 + .2, l / 2 - .2, 5.7, 1.6, -.2, .1, True, False)
    return holes


def foyer(m, plans):
    """Saint-Yves in the Cité du Souvenir, 1926: a small gable of bricks at the foot of a tall house."""
    whole = shapely.union_all(list(plans.values()))
    mid = box(-3.3, 1.7, 3.3, 6.3)
    F = Frame((0, 6.35, 0), (0, 1, 0))

    def side(a, b, under, top, n):
        G, l = between(a, b)
        holes = []
        if under is None and l > 3 and n[1] < .9:
            holes = [light(m, G, .55, 1.6, x, 1.4, True, 1) for x in np.arange(-l / 2 + 1.2, l / 2 - 1.0, 1.7)]
        if under is None and n[1] > .9 and l < 5 and np.mean([a[0], b[0]]) < -3:
            holes = [CX.FR_door(m, G, 0, 1.6, .9, 2.2, STONE)]
        wall(m, G, 0, box(-l / 2, CP.FOOT if under is None else under, l / 2, top), holes, .35, OCHRE)
        m.block(G, -l / 2 - .05, l / 2 + .05, top - .3, top, -.3, .12, STONE)
    rest = whole.difference(mid)
    shell(m, [(rest, 3.9, None, side), (mid, 6.2, None, lambda a, b, under, top, n: None if n[1] > .9 else side(a, b, under, top, n))], .1)
    LV.flat(m, rest, 3.85)
    tent(m, (0, 1.7), (0, 6.3), 3.5, 6.2, 8.3, TILE)
    holes = [light(m, F, .75, h, x, 2.6, True, 1) for x, h in ((-1.05, 1.7), (0, 2.3), (1.05, 1.7))] + [CY.rose_window(m, F, 0, 6.6, .5, STONE, 5, .3)]
    end_wall(m, F, 3.3, 6.2, 8.4, holes, OCHRE, corner=0)
    m.block(F, -1.7, 1.7, 2.1, 2.4, 0, .2, STONE)
    for x0, x1, z in ((3.4, 7.2, 1.8), (-7.0, -3.4, .9)):                                              # the hoods of concrete
        m.block(F, x0, x1, 3.0, 3.7, -.1, z, CONCRETE)
        FR.slab(m, under_board(F, x0, x1, -.1, z), 3.0, CONCRETE, False), LV.flat(m, under_board(F, x0, x1, -.1, z), 3.7)
    for x in (3.7, 6.9):
        m.block(F, x - .2, x + .2, 0, 3.0, 1.3, 1.7, CONCRETE)
    steps(m, F, 4.2, 6.6, 1.5, 0, 0, .9, 5)
    return CP.with_front(m, whole, whole)


def under_board(F, x0, x1, z0, z1):
    return Polygon([F.at([x, 0], z)[:2] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]).buffer(0)


def seraphin(m, plans):
    """A church of dark boards in a garden, 1933 and 1974, with a blue onion."""
    whole = shapely.union_all(list(plans.values()))

    def side(a, b, under, top, n):
        F, l = between(a, b)
        long = l > 6
        holes = [box(x - .3, 1.0, x + .3, 2.5) for x in (np.arange(-l / 2 + 1.6, l / 2 - 1, 2.6) if long else ())]
        if n[0] > .9:
            holes = [CX.FR_door(m, F, 0, 1.4, 0, 2.2, WOOD)]
        else:
            for q in holes:
                m.relief(F, q, -.2, -.18, GLASS, sides=False), m.relief(F, q.buffer(.1, join_style="mitre").difference(q), 0, .06, WOOD)
        wall(m, F, 0, box(-l / 2, CP.FOOT, l / 2, top), holes, .2, WOOD)
        for x in np.arange(-l / 2, l / 2 + .01, .32):
            if not any(q.bounds[0] - .1 < x < q.bounds[2] + .1 for q in holes):
                m.block(F, x - .025, x + .025, 0, top, 0, .04, WOOD)
    shell(m, [(whole, 3.8, None, side)], .1)
    tent(m, (1.0, 0), (8.7, 0), 3.9, 3.8, 5.7, SMOKE), tent(m, (1.0, 0), (-6.6, 0), 3.9, 3.8, 5.7, SMOKE, 3.0)
    CP.gable_top(m, Frame((8.6, 0, 0), (1, 0, 0)), 3.6, 3.8, 5.6, WOOD)
    at = (-2.0, 0)
    m.lathe((*at, 5.2), [(.55, 0), (.5, 1.5), (.6, 1.6)], 12, TRAVERTINE)
    m.lathe((*at, 6.8), [(.45, 0), (.85, .35), (1.0, .8), (.9, 1.25), (.55, 1.7), (.2, 2.1), (.06, 2.5)], 14, BLUE)
    CP.cross_on(m, *at, 9.2, 1.5)
    return CP.with_front(m, whole, whole)


def vanves(m, plans):
    """Saint-François-d'Assise, Vanves: low halls of dark bricks, an eight-sided one with a slate roof, and a square tower for the bell."""
    whole = shapely.union_all([g for g in plans.values() if g.area > 100]).buffer(.05)
    eight = Polygon([(-1.6, -8.6), (1.6, -11.8), (6.0, -11.8), (9.8, -7.8), (9.8, -1.4), (7.2, 1.0), (1.4, 1.0), (-1.6, -2.4)])
    rest = whole.difference(eight.buffer(.01))

    def side(a, b, under, top, n):
        F, l = between(a, b)
        c, holes = (a + b) / 2, []
        if under is None and l > 2.2:
            k = max(int(l / 2.4), 1)
            for i in range(k):
                x = -l / 2 + (i + .5) * l / k
                holes.append(box(x - .7, .5 if n[1] > .4 else 1.4, x + .7, top - .9))
                m.relief(F, holes[-1], -.4, -.38, DARK, sides=False)
                m.block(F, x - .04, x + .04, .5, top - .9, -.38, -.3, IRON)
        wall(m, F, 0, box(-l / 2, CP.FOOT if under is None else under, l / 2, top), holes, .4, UMBER)
        m.block(F, -l / 2 - .05, l / 2 + .05, top - .3, top, -.3, .1, UMBER)
    shell(m, [(rest, 4.4, None, side), (eight, 4.8, None, side)], .1)
    LV.flat(m, rest, 4.2)
    LV.roof(m, eight, [(2.4, 7.8)], 4.8)
    top = eight.buffer(-2.45, join_style="mitre")
    LV.flat(m, top, 7.85)
    ring = top.buffer(-.7, join_style="mitre").exterior
    for k in range(16):
        p = ring.interpolate(k / 16, normalized=True)
        m.block(Frame((p.x, p.y, 0), (1, 0, 0)), -.35, .35, 7.8, 8.2, -.35, .35, 40), LV.flat(m, box(p.x - .35, p.y - .35, p.x + .35, p.y + .35), 8.2, 40)
    t = np.array([-4.75, 2.55])
    d = np.array([math.cos(math.radians(135)), math.sin(math.radians(135))])
    r = 1.45
    for k in range(4):
        n = np.array([math.cos(math.radians(135 + 90 * k)), math.sin(math.radians(135 + 90 * k)), 0])
        F = Frame((t[0] + n[0] * r, t[1] + n[1] * r, 0), n)
        q = box(-.75, 8.0, .75, 10.0)
        holes = [q] + ([CX.FR_door(m, F, 0, 1.5, 0, 2.5, UMBER, WOOD)] if k == 0 else [])
        PF.louvred(m, F, q, 0, .5, LEAD, .33, .12, UMBER)
        wall(m, F, 0, box(-r, CP.FOOT, r, 11.2), holes, .3, UMBER)
        m.block(F, -r - .05, r + .05, 10.9, 11.2, -.3, .06, CONCRETE)
    square = Polygon([t + r * (a * d + b * np.array([-d[1], d[0]])) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    LV.flat(m, square, 11.1)
    return CP.with_front(m, whole.union(square), whole)


def pauvres(m):
    """The band of glass and the bell of Notre-Dame-des-Pauvres, and the eaves of its roof all around."""
    for a, b in (((-9.0, -12.2), (-8.0, -12.2)), ((-9.0, -11.0), (-8.0, -11.0))):
        m.block(Frame(((a[0] + b[0]) / 2, a[1], 0), (0, -1 if a[1] < -12 else 1, 0)), -.5, .5, CP.FOOT, 14.0, -.12, .12, CONCRETE)
        m.block(Frame(((a[0] + b[0]) / 2, a[1], 0), (0, 1 if a[1] < -12 else -1, 0)), -.5, .5, CP.FOOT, 14.0, -.12, .12, CONCRETE)
    for y in (9.6, 12.4, 13.8):
        CZ.plate(m, box(-9.0, -12.2, -8.0, -11.0), y, y + .2, CONCRETE)
    PF.bell(m, (-8.5, -11.6, 12.2), .42)
    CP.cross_on(m, -8.5, -11.6, 13.9, 2.2)
    e = [(-15.0, -11.6, 5.9), (-15.0, 3.8, 5.9), (14.8, 5.4, 8.7), (14.8, -12.8, 8.7)][::-1]
    CZ_roof(m, e, .35, CONCRETE)


def CZ_roof(m, corners, thick, finish, top=None):
    """A flat, tilted slab with its edges, seen from all sides. corners counterclockwise from above."""
    c = np.array(corners, float)
    if Polygon(c[:, :2]).exterior.is_ccw is False:
        c = c[::-1]
    plane(m, c, finish if top is None else top)
    low = c - [0, 0, thick]
    m.quads(low[::-1][None] if len(c) == 4 else low[:3][::-1][None], -UP[None], finish)
    for a, b, p, q in zip(low, np.roll(low, -1, 0), c, np.roll(c, -1, 0)):
        d = (b - a)[:2] / max(np.hypot(*(b - a)[:2]), 1e-6)
        m.quads(np.stack([a, b, q, p])[None], np.array([[d[1], -d[0], 0]]), finish)


def pauvres_walls(m, F, l, a, b, n):
    if n[0] < -.9:                                                                                       # the front: rough stones, a wide door, glass above
        d = CX.FR_door(m, F, 0, 3.6, .3, 2.4, CONCRETE, WOOD, 0, .4, .2)
        holes = [d]
        for i in range(7):
            c = -l / 2 + (i + .5) * l / 7
            q = box(c - l / 14 + .1, 3.7, c + l / 14 - .1, 5.3)
            holes.append(q), m.relief(F, q, -.3, -.28, SMOKE, sides=False)
        m.block(F, -l / 2, l / 2, 3.3, 3.6, -.1, .5, CONCRETE)
        CZ.rough(m, F, box(-l / 2, -1, l / 2, 3.2), holes, 28, 3, (.4, .7), (.6, 1.3))
        FR.letters(m, F, "NOTRE DAME", -4.4, 2.3, .4, .13, .08, .1, IRON), FR.letters(m, F, "DES PAUVRES", -4.4, 1.6, .4, .13, .08, .1, IRON)
        steps(m, F, -4, 4, .9, 0, 0, .3, 2)
        return holes
    return None


def valmy(m, plans):
    """Notre-Dame-de-Valmy, Charenton: a tent of zinc that sweeps up into two tips, with a mast between them."""
    eave = 3.4
    left = [(6.5, 8.2), (-1.0, 8.4), (-9.2, 8.2), (-9.6, 2.0), (-9.4, -5.4), (-3.0, -6.4), (1.6, -8.2)]
    right = [(4.2, -8.2), (9.0, -8.4), (13.0, -7.6), (13.2, 0.5), (13.0, 8.2), (6.5, 8.2)]
    tips = ((3.7, -5.9, 12.6), (6.3, -6.3, 14.8))
    n = 9
    for ring, tip in ((left, tips[0]), (right, tips[1])):
        rows = []
        for u, v in ring:
            t = np.linspace(0, 1, n)[:, None]
            p = np.array([[u, v]]) * (1 - t) + np.array([tip[:2]]) * t
            rows.append(np.hstack([p, eave + (tip[2] - eave) * t ** 2.7]))
        rows = np.array(rows)
        for a, b in zip(rows[:-1], rows[1:]):
            for i in range(n - 1):
                for q in ((a[i], b[i], b[i + 1]), (a[i], b[i + 1], a[i + 1])):
                    if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) > 1e-3:
                        plane(m, list(q), LEAD)
                        k = np.array(q)[::-1] - [0, 0, .12]
                        c = np.cross(k[1] - k[0], k[2] - k[0])
                        if c[2] > 0:
                            k, c = k[::-1], -c
                        m.add(k[None], np.repeat((c / np.linalg.norm(c))[None, None], 3, 1), WOOD)
        for a, b in zip(rows[:-1, 0], rows[1:, 0]):                                                     # the edge of the eaves
            G, l = between(b[:2], a[:2])
            s = 1 if np.dot(G.n[:2], G.o[:2] - [2, 0]) > 0 else -1
            if s < 0:
                G, l = between(a[:2], b[:2])
            m.block(G, -l / 2, l / 2, eave - .3, eave + .02, -.1, .02, LEAD)
        for k in range(0, len(ring)):                                                                   # seams
            for i in range(n - 1):
                a, b = rows[k][i], rows[k][i + 1]
                limb(m, [a + [0, 0, .04], b + [0, 0, .04]], [.05, .05], LEAD, 4)
    # The glass between the two sails.
    t = np.linspace(0, 1, n)
    for i in range(n - 1):
        f = lambda tip, s: np.array([6.5 + (tip[0] - 6.5) * s, 8.2 + (tip[1] - 8.2) * s, eave + (tip[2] - eave) * s ** 2.7])
        a, b, c, d = f(tips[0], t[i]), f(tips[0], t[i + 1]), f(tips[1], t[i + 1]), f(tips[1], t[i])
        for q in ([a, d, c], [a, c, b]):
            if np.linalg.norm(np.cross(np.array(q[1]) - q[0], np.array(q[2]) - q[0])) > 1e-3:
                plane(m, q, GLASS)
    body = Polygon([(-7.6, 6.6), (-7.6, -4.2), (-2.6, -5.0), (-1.6, -6.4), (8.6, -6.4), (11.6, -6.0), (11.6, 6.6)])

    def side(a, b, under, top, k):
        F, l = between(a, b)
        holes = []
        if k[1] < -.9 and l > 8:                                                                        # the front, below the tips
            holes = [CX.FR_door(m, F, -1.6, 1.9, 0, 2.6, TRAVERTINE, WOOD, 0, .6, .5), Q.claustra(m, F, 1.8, .1, 3.4, 3.4, 0, CONCRETE, .5)]
        elif l > 4:
            holes = [Q.claustra(m, F, x, .9, 1.4, 2.0, 0, CONCRETE, .5) for x in (-l / 4, l / 4)]
        wall(m, F, 0, box(-l / 2, CP.FOOT, l / 2, top), holes, .3, TRAVERTINE)
    shell(m, [(body, 3.45, None, side)], .1)
    F = Frame((5.0, -6.4, 0), (0, -1, 0))                                                               # the pointed window over the door
    q = Polygon([(-1.6, 3.4), (1.7, 3.4), (1.1, 11.0), (-1.1, 10.2)])
    m.relief(F, q, -.1, 0, GLASS)
    for y in np.arange(4.6, 10.5, .8):
        m.block(F, -1.35, 1.35, y, y + .07, 0, .08, CONCRETE)
    limb(m, [(5.0, -7.0, CP.FOOT), (5.0, -7.0, 17.6)], [.11, .06], IRON, 6)
    m.block(Frame((5.0, -7.0, 0), (0, -1, 0)), -.7, .7, 16.4, 16.55, -.05, .05, IRON), m.block(Frame((5.0, -7.0, 0), (0, 1, 0)), -.7, .7, 16.4, 16.55, -.05, .05, IRON)
    return CP.with_front(m, body, body)


def armenians(m, plans):
    """Sainte-Marie-Mère-de-Dieu, Issy, 1975: a wall of slate that leans back, cut by a strip of pale stone with the steps to the door."""
    whole = Polygon([(-11.4, -5.4), (11.5, -5.4), (9.3, 3.0), (-9.2, 3.9)])
    F = Frame((0, -5.4, 0), (0, -1, 0))
    base, top, back = 2.3, 11.0, 1.7
    lean = lambda x, y, z=0.0: F.at([x, y], z - back * (y - base) / (top - base))
    l0, l1, r0, r1 = -11.4, -9.7, 11.5, 9.0
    edge = lambda y, s: (l0 + (l1 - l0) * (y - base) / (top - base)) if s < 0 else (r0 + (r1 - r0) * (y - base) / (top - base))
    n = np.cross(lean(1, base) - lean(0, base), lean(0, top) - lean(0, base))
    n = n / np.linalg.norm(n)

    def sheet_(q, finish, z=0.0):
        tri = shapely.constrained_delaunay_triangles(q)
        for g in shapely.get_parts(tri):
            c = np.array(g.exterior.coords)[:3]
            if np.cross([*(c[1] - c[0]), 0], [*(c[2] - c[0]), 0])[2] < 0:
                c = c[::-1]
            m.add(np.array([lean(x, y, z) for x, y in c])[None], np.repeat(n[None, None], 3, 1), finish)
    slabs = [Polygon([(edge(base, -1), base), (-6.2, base), (-6.2, top), (edge(top, -1), top)]), Polygon([(-3.1, base), (edge(base, 1), base), (edge(top, 1), top), (-3.1, top)])]
    glass = [box(x - .3, 4.4, x + .3, 6.4) for x in (-1.4, -.2, 1.0, 2.2, 3.4, 4.6, 5.8, 9.4)] + [box(x - .28, y, x + .28, y + h) for x, y, h in ((-9.0, 4.4, 2.0), (-7.3, 4.0, 2.2), (-7.3, 7.0, .7), (-9.0, 7.0, 2.2), (-8.4, 9.1, 1.2), (-7.3, 8.6, 1.9))]
    for q in slabs:
        sheet_(q.difference(shapely.union_all(glass)), SLATE)
    for g in glass:
        sheet_(g, GLASS, -.12)
        sheet_(g.buffer(.07, join_style="mitre").difference(g), IRON, .05)

    f, b0, b1, t0, t1 = -5.4 + back, (-9.2, 3.9), (9.3, 3.0), (l1 + .8, 3.9), (r1 - .8, 3.0)
    wall(m, Frame((0, -4.2, 0), (0, -1, 0)), 0, box(l0 + .3, CP.FOOT, r0 - .4, base), [], .3, OCHRE)
    for p, q, t, u in (((r0, -5.4), b1, t1, (r1, f)), (b0, (l0, -5.4), (l1, f), t0)):                    # the sides lean inwards too
        G, l = between(np.array(p, float), np.array(q, float))
        wall(m, G, 0, box(-l / 2, CP.FOOT, l / 2, base), [], .3, CONCRETE)
        c = np.array([(*p, base), (*q, base), (*t, top), (*u, top)])
        k = np.cross(c[1] - c[0], c[3] - c[0])
        m.quads(c[None], (k / np.linalg.norm(k))[None], SLATE)
    G, l = between(np.array(b1, float), np.array(b0, float))
    wall(m, G, 0, Polygon([(-l / 2, CP.FOOT), (l / 2, CP.FOOT), (l / 2, base), (l / 2 - 1.1, top), (-l / 2 + 1.1, top), (-l / 2, base)]), [box(x - .5, y, x + .5, y + 1.5) for x in (-5.6, -2.8, 0, 2.8, 5.6) for y in (4.2, 7.6)], .3, CONCRETE)
    m.relief(G, box(-6.4, 4.0, 6.4, 9.4), -.35, -.33, GLASS, sides=False)
    LV.flat(m, Polygon([(l1, f), (r1, f), t1, t0]), top - .02, 40)
    FR.slab(m, box(-11.2, -5.4, 11.3, -4.1), base, CONCRETE, False)
    m.block(F, l0, r0, base - .25, base + .02, -.3, .05, IRON)
    # The strip of stone, its cross, and the steps.
    s = box(-6.2, 0, -3.1, top + .5)
    d = box(-5.8, 3.0, -3.5, 5.4)
    G = Frame((0, -5.4 + .9, 0), (0, -1, 0))
    wall(m, G, 0, s, [d], .5, TRAVERTINE)
    m.relief(G, d, -.4, -.38, GLASS, sides=False)
    for x in (-5.8, -4.65, -3.5):
        m.block(G, x - .05, x + .05, 3.0, 5.4, -.38, -.28, IRON)
    m.relief(G, shapely.union_all([box(-4.75, 6.9, -4.55, 9.9), box(-5.35, 8.75, -3.95, 8.95), *[disc(x, y, .2) for x, y in ((-4.65, 9.95), (-4.65, 6.85), (-5.4, 8.85), (-3.9, 8.85))]]), 0, .15, STONE)
    FR.letters(m, G, "SAINTE MARIE MERE DE DIEU", -4.65, 5.8, .17, 0, .03, .03, CLAY)
    steps(m, F, -5.8, -3.5, 1.4, -.9, 0, 3.0, 16)
    for x in (-6.0, -3.3):
        m.block(F, x - .2, x + .2, CP.FOOT, 1.2, -.9, 1.4, TRAVERTINE)
    return CP.with_front(m, whole, whole)


def evangelicals(m, plans):
    """A flat house of the Armenian Protestants with a green dome."""
    whole = shapely.union_all(list(plans.values()))

    def side(a, b, under, top, n):
        F, l = between(a, b)
        holes = []
        if n[1] < -.9:
            holes = [CP.leaves(m, F, 2.2, 3.2, 0, .3, 0, .5, True)] + [light(m, F, 1.1, 7.4, x, 5.0, True, 2) for x in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0)]
            holes += [pane(m, F, x, 1.0, 1.4, 2.0) for x in (-5.4, 5.4)]
            m.ledge(F, -l / 2, l / 2, 4.2, .35, 0, .25, STONE)
            porch(m, F, 0, 3.6, 1.8, 1.0, 1.6)
        elif l > 6:
            holes = [pane(m, F, x, y, 1.3, 1.6, n=2) for x in np.linspace(-l / 2 + 2, l / 2 - 2, 4) for y in (1.2, 4.6, 8.0, 11.2)]
        wall(m, F, 0, box(-l / 2, CP.FOOT, l / 2, top), holes, .4, TRAVERTINE)
        m.ledge(F, -l / 2, l / 2, top - .5, .5, 0, .35, STONE)
    shell(m, [(whole, 14.0, None, side)], .12)
    LV.flat(m, whole, 13.7)
    CP.dome(m, .6, 0.0, 2.6, 13.6, 15.8, 18.4, 20.0, cover=VERDIGRIS, finish=TRAVERTINE, bays=8, sides=16)
    return CP.with_front(m, whole, whole)


def clichy_street(m, F, l, a, b, n):
    """The long side of Notre-Dame-Auxiliatrice: tall slots that grow with the roof."""
    if l < 12:
        return None
    holes = []
    for x in np.arange(-l / 2 + 1.6, l / 2 - 1.2, 1.5):
        t = a[2] + (b[2] - a[2]) * (x / l + .5) - 1.3
        if abs(x) < 2.6 and n[1] > .3:
            continue
        holes.append(box(x - .22, 1.2, x + .22, t)), m.relief(F, holes[-1], -.4, -.38, GLASS, sides=False)
    if n[1] > .3:
        holes.append(FR_glass(m, F, 0, 3.6, 0, 2.7, CONCRETE))
        m.block(F, -2.6, 2.6, 2.9, 3.2, 0, 1.8, CONCRETE)
    return holes


def clichy_tower(m):
    p = Polygon([(-13.6, -9.4), (-12.2, -9.4), (-12.2, -5.2), (-13.6, -5.2)])
    CZ.plate(m, p, CP.FOOT, 19.6, CONCRETE)
    F = Frame((-13.6, -7.3, 0), (-1, 0, 0))
    m.block(F, -.12, .12, 11.0, 18.0, 0, .2, IRON), m.block(F, -1.1, 1.1, 15.6, 15.85, 0, .2, IRON)


def reine(m):
    """The bell tower of Sainte-Reine, of rough stones."""
    u, v, r, top = -.9, -5.9, 1.45, 17.0
    for k in range(4):
        n = np.array([math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), 0])
        F = Frame((u + n[0] * r, v + n[1] * r, 0), n)
        q = box(-.7, 13.6, .7, 15.8)
        wall(m, F, 0, box(-r, CP.FOOT, r, top), [q], .3, 28)
        PF.louvred(m, F, q, 0, .4, CONCRETE, .4, .12, STONE)
        m.block(F, -r - .1, r + .1, top - .4, top, -.3, .15, STONE)
    LV.flat(m, box(u - r, v - r, u + r, v + r), top - .1)
    CP.cross_on(m, u, v, top, 2.2)


def bruno(m, plans):
    """Saint-Bruno, Issy: a square hall under two crossing tile roofs."""
    whole = shapely.union_all(list(plans.values()))
    main = whole.intersection(box(-8.9, -7.8, 8.7, 7.8)).buffer(-.2, join_style="mitre").buffer(.2, join_style="mitre")
    x0, y0, x1, y1 = main.bounds
    c = ((x0 + x1) / 2, (y0 + y1) / 2)

    def side(a, b, under, top, n):
        F, l = between(a, b)
        holes = []
        if n[0] > .9 and l > 5:
            holes = [CP.leaves(m, F, 1.9, 2.8, 0, .1, 0, .4, True)]
        k = max(int(l / 3.2), 1) if l > 2.6 else 0
        for i in range(k):
            x = -l / 2 + (i + .5) * l / k
            if not holes or abs(x) > 2 or n[0] <= .9:
                holes.append(light(m, F, .9, 2.4, x, 1.6, True, 1))
        wall(m, F, 0, box(-l / 2, CP.FOOT, l / 2, top), holes, .4, TRAVERTINE)
        m.block(F, -l / 2, l / 2, CP.FOOT, .6, 0, .1, 28)
    shell(m, [(main, 5.2, None, side)], .12)
    h = min(x1 - x0, y1 - y0) / 2
    for a, half, r in (((x1, c[1]), (y1 - y0) / 2, 10.4), ((x0, c[1]), (y1 - y0) / 2, 10.4), ((c[0], y1), 4.4, 9.2), ((c[0], y0), 4.4, 9.2)):
        tent(m, c, a, half + .4, 5.2, r, TILE)
    for a, n, half, r in (((x1, c[1]), (1, 0, 0), (y1 - y0) / 2, 10.4), ((x0, c[1]), (-1, 0, 0), (y1 - y0) / 2, 10.4), ((c[0], y1), (0, 1, 0), 4.4, 9.2), ((c[0], y0), (0, -1, 0), 4.4, 9.2)):
        G = Frame((*a, 0), n)
        CP.gable_top(m, G, half, 5.2, r, TRAVERTINE)
        m.relief(G, disc(0, 7.0, .7), .02, .05, GLASS, sides=False), m.relief(G, disc(0, 7.0, .9).difference(disc(0, 7.0, .7)), .02, .12, STONE)
    m.lathe((*c, 9.8), [(1.0, 0), (1.0, 1.6), (1.25, 1.7), (.1, 3.8)], 8, SLATE, flat=True)
    CP.cross_on(m, *c, 13.4, 1.4)
    return CP.with_front(m, whole.union(main), whole)


def franciscans(m, plans):
    """The convent of the Franciscans, Rue Marie-Rose, 1936: red bricks, groups of three tall pointed windows between piers, a tower beside the corner."""
    whole = shapely.union_all(list(plans.values())).buffer(.1, join_style="mitre").buffer(-.1, join_style="mitre")
    tower = box(20.7, -3.6, 24.6, 1.4)
    long = whole.intersection(box(-99, 1.4, 99, 99))
    wing = whole.intersection(box(-99, -99, -15.4, 1.4))
    rest = whole.difference(shapely.union_all([tower, long, wing]))

    def chapel(a, b, under, top, n):
        F, l = between(a, b)
        foot, holes, k = CP.FOOT if under is None else under, [], max(int(round(l / 4.2)), 1)
        street = n[1] > .3 or n[0] > .9
        for i in range(k if l > 2.4 else 0):
            c = -l / 2 + (i + .5) * l / k
            for d, h in ((-.95, 6.8), (0, 7.5), (.95, 6.8)):
                q = None if under is not None and not street and under >= 9.6 else pointed(.66, h - .6, h, c + d, 6.2) if under is None or street else pointed(.66, 3.6, 4.2, c + d, 10.0)
                if q is not None:
                    holes.append(q)
                    m.relief(F, q, -.42, -.4, GLASS, sides=False)
                    for y in np.arange(q.bounds[1] + .7, q.bounds[3] - .4, .9):
                        m.block(F, c + d - .33, c + d + .33, y, y + .05, -.4, -.34, IRON)
            holes += [pane(m, F, c + d, 15.7, .9, 1.4, BRICK) for d in (-.8, .8)]
            if under is None:
                holes += [pane(m, F, c + d, 2.0, .8, 1.5, BRICK) for d in (-.8, .8)]
            m.relief(F, shapely.union_all([shapely.affinity.rotate(box(c + d - .28, 14.2, c + d + .28, 14.76), 45) for d in (-1.2, -.4, .4, 1.2)]), 0, .1, UMBER)
        if under is None and street:
            for i in range(k + 1):
                x = min(max(-l / 2 + i * l / k, -l / 2 + .4), l / 2 - .4)
                m.block(F, x - .4, x + .4, CP.FOOT, 13.2, 0, .45, BRICK), m.block(F, x - .3, x + .3, 13.2, 14.0, 0, .25, BRICK)
            m.block(F, -l / 2, l / 2, CP.FOOT, 1.2, 0, .5, STONE)
        wall(m, F, 0, box(-l / 2, foot, l / 2, top), holes, .5, BRICK)
        if top > 15:
            m.ledge(F, -l / 2, l / 2, 15.1, .3, 0, .25, BRICK), m.ledge(F, -l / 2, l / 2, top - .5, .5, 0, .4, UMBER)
            for i in range(k if l > 6 else 0):                                                          # dormers with gables of brick
                c = -l / 2 + (i + .5) * l / k
                q = pane(m, F, c, top + .5, .9, 1.4, BRICK)
                CX.slab(m, F, Polygon([(c - .9, top - .1), (c + .9, top - .1), (c + .9, top + 2.0), (c, top + 3.0), (c - .9, top + 2.0)]), [q], .3, BRICK, .05, 1.9)

    def low(a, b, under, top, n):
        F, l = between(a, b)
        holes = [CP.leaves(m, F, 2.4, 3.6, 0, 0, 0, .5, False)] if n[0] > .9 and l > 5 else [pane(m, F, x, 1.4, 1.1, 1.8, BRICK) for x in np.arange(-l / 2 + 1.8, l / 2 - 1.2, 3.4)] if l > 3 else []
        wall(m, F, 0, box(-l / 2, CP.FOOT if under is None else under, l / 2, top), holes, .4, BRICK)
        m.block(F, -l / 2 - .05, l / 2 + .05, top - .3, top, -.3, .12, STONE)

    def house(a, b, under, top, n):
        F, l = between(a, b)
        holes = [pane(m, F, x, y, 1.1, 1.7, BRICK) for x in np.arange(-l / 2 + 1.7, l / 2 - 1.2, 3.1) for y in (1.4, 4.8, 8.2, 11.6, 15.0) if under is None or y > under + .4] if l > 3 else []
        wall(m, F, 0, box(-l / 2, CP.FOOT if under is None else under, l / 2, top), holes, .4, BRICK)
        m.ledge(F, -l / 2, l / 2, top - .5, .5, 0, .35, UMBER)

    def high(a, b, under, top, n):
        F, l = between(a, b)
        holes = [light(m, F, .55, 1.5, d, 23.6, True, 1) for d in (-1.1, 0, 1.1)] + [light(m, F, .5, 1.4, 0, y, True, 1) for y in (4.0, 8.0, 12.0, 16.0, 20.0) if (under or 0) < y - .5]
        wall(m, F, 0, box(-l / 2, CP.FOOT if under is None else under, l / 2, top), holes, .4, BRICK)
        m.ledge(F, -l / 2, l / 2, 22.8, .3, 0, .2, UMBER)
    shell(m, [(tower, 26.6, None, high), (long, 18.6, None, chapel), (wing, 20.0, None, house), (rest, 6.4, None, low)], .12)
    LV.roof(m, long, [(2.0, 22.6), (5.2, 24.4)], 18.6), LV.roof(m, wing, [(1.6, 23.0), (4.0, 25.0)], 20.0), LV.flat(m, rest, 6.1)
    LV.roof(m, tower.buffer(.7, join_style="mitre"), [(2.6, 28.4)], 26.6)
    FR.slab(m, tower.buffer(.7, join_style="mitre").difference(tower), 26.6, WOOD, False)
    CP.cross_on(m, 22.6, -1.1, 28.2, 1.6)
    return CP.with_front(m, whole, whole)


def auteuil(m, plans):
    """Sainte-Bernadette, Rue d'Auteuil, 1937: a hall of red bricks behind a court, and on the street a frame of bricks as high as the houses, with nothing in it but the sky. The street lies 3 m above the hall."""
    hall_ = next(g for g in plans.values() if g.area > 300)
    wings = [g for g in plans.values() if g.area <= 300]
    nave = box(-22.4, -5.8, 18.6, 6.2)
    low = hall_.difference(nave)

    def side(a, b, under, top, n):
        F, l = between(a, b)
        holes, foot = [], CP.FOOT if under is None else under
        if n[0] < -.9 and l > 10:                                                                       # the front, over the court
            holes = [CP.leaves(m, F, 3.4, 2.7, 0, .6, 0, .5, False), Q.bay(m, F, 5.6, 1.4, 4.2, 0, 4.4, 5, 0, .5, "lights", BRICK, .35, round_=True)]
            m.block(F, -3.4, 3.4, 3.6, 4.0, 0, 1.4, CONCRETE)
            m.relief(F, CX.arch_ring(5.6, 4.2, 0, 4.4, .7, .35), 0, .25, BRICK)
            m.block(F, -.09, .09, top, top + 2.2, -.3, -.12, IRON), m.block(F, -.6, .6, top + 1.3, top + 1.48, -.3, -.12, IRON)
        elif l > 8:
            k = int(l / 4.0)
            for i in range(k):
                c = -l / 2 + (i + .5) * l / k
                holes.append(Q.claustra(m, F, c, foot + .8 if under is not None else 1.4, 2.2, 3.0, 0, CONCRETE, .75))
                m.block(F, c + l / k / 2 - .25, c + l / k / 2 + .25, foot, top - .5, 0, .2, BRICK)
        wall(m, F, 0, box(-l / 2, foot, l / 2, top), holes, .4, BRICK)
        m.block(F, -l / 2 - .05, l / 2 + .05, top - .35, top, -.3, .12, CONCRETE)
    shell(m, [(nave, 11.4, None, side), (low, 6.6, None, side)], .12)
    LV.flat(m, nave, 11.1), LV.flat(m, low, 6.4)
    for g in wings:
        inner = 1 if g.centroid.y < 0 else -1

        def flank_(a, b, under, top, n, inner=inner):
            F, l = between(a, b)
            holes = [pane(m, F, x, y, 1.1, 1.7, BRICK) for x in np.arange(-l / 2 + 1.5, l / 2 - 1, 2.9) for y in (1.4, 4.4)] if n[1] * inner > .8 else []
            wall(m, F, 0, box(-l / 2, CP.FOOT, l / 2, top), holes, .4, BRICK)
            m.block(F, -l / 2 - .05, l / 2 + .05, top - .3, top, -.3, .1, CONCRETE)
        shell(m, [(g, 7.0, None, flank_)], .12)
        LV.flat(m, g, 6.8)
    # The frame.
    top = 20.4
    for n in ((-1, 0, 0), (1, 0, 0)):
        F = Frame((-36.75 + n[0] * .55, .4, 0), n)
        shape = box(-7.8, CP.FOOT, 7.8, top)
        gaps = [box(-1.75, CP.FOOT - 1, 1.75, 18.0), box(-6.3, 7.6, -3.3, 18.0), box(3.3, 7.6, 6.3, 18.0)]
        holes = [CX.FR_door(m, F, e * 6.5, .9, 3.0, 2.2, BRICK, WOOD) for e in (-1, 1)] + [pane(m, F, e * x, 4.1, .85, 1.5, STONE, 2) for e in (-1, 1) for x in (3.4, 4.9)] if n[0] < 0 else []
        wall(m, F, 0, shape.difference(shapely.union_all(gaps)), holes, .35, BRICK)
        for y in (6.6, 7.0, 7.4):
            m.block(F, -7.8, -1.75, y, y + .2, 0, .12, BRICK), m.block(F, 1.75, 7.8, y, y + .2, 0, .12, BRICK)
        for e in (-1, 1):
            for i in range(4):
                m.block(F, e * 2.5 - .85 - i * .09, e * 2.5 + .85 + i * .09, 9.4 - i * .5, 9.65 - i * .5, 0, .12 + i * .05, BRICK)
    for g in ((-1.75, CP.FOOT, 18.0), (-6.3, 7.6, 18.0), (3.3, 7.6, 18.0)):                              # the inner sides of the openings
        x0, y0, y1 = g
        x1 = 1.75 if x0 == -1.75 else x0 + 3.0
        for x, s in ((x0, 1), (x1, -1)):
            H = Frame((-36.75, .4 - x, 0), (0, -s, 0))
            m.relief(H, box(-.55, y0, .55, y1), -.02, 0, BRICK, sides=False)
        FR.slab(m, box(-37.3, .4 - x1, -36.2, .4 - x0), y1, BRICK, False)
        if y0 > 0:
            LV.flat(m, box(-37.3, .4 - x1, -36.2, .4 - x0), y0, BRICK)
    LV.flat(m, box(-37.3, -7.4, -36.2, 8.2), top, BRICK)
    for v, s in ((-7.4, -1), (8.2, 1)):
        m.relief(Frame((-36.75, v, 0), (0, s, 0)), box(-.55, CP.FOOT, .55, top), -.02, 0, BRICK, sides=False)
    F = Frame((-37.3, .4, 0), (-1, 0, 0))
    m.block(F, -.08, .08, 18.9, 22.2, 0, .12, IRON), m.block(F, -.7, .7, 21.0, 21.16, 0, .12, IRON)
    for e in (-1, 1):                                                                                    # the gate stands open
        FR.grille(m, Frame((-35.2, .4 + e * 1.7, 0), (0, -e, 0)), -.95, .95, 3.0, 2.6, 0, .16, False)
    whole = shapely.union_all([hall_, *wings, *[under_board(F, a, b, -1.1, 0) for a, b in ((-7.8, -1.75), (1.75, 7.8))]])
    return CP.with_front(m, whole, whole)


def anges(m):
    """102 bis Rue de Vaugirard, 1906: the chapel hides behind a plain white house."""
    p = Polygon([(9.75, -6.6), (13.2, -6.9), (14.7, 4.3), (10.3, 4.45)])

    def side(a, b, under, top, n):
        F, l = between(a, b)
        holes = []
        if n[0] > .8:
            holes = [CX.FR_door(m, F, .8, 1.5, .1, 2.9, STONE, TRAVERTINE, 0, .3, .25)] + [pane(m, F, x, 3.4, 1.1, 2.3, STONE, 3) for x in (-4.6, -2.4, 4.4)]
            holes += [pane(m, F, x, 8.6, 1.0, 1.4, STONE, 2) for x in (-1.2, .6, 2.4)]
            for x in (-4.0, -2.0, 0, 2.0, 4.0):
                m.relief(F, box(x - .5, 12.4, x + .5, 14.4).buffer(.12, join_style="mitre").difference(box(x - .5, 12.4, x + .5, 14.4)), 0, .1, STONE)
            holes.append(pane(m, F, -4.0, 12.4, 1.0, 2.0, STONE, 2))
            for y, o in ((6.6, .3), (11.2, .35), (15.4, .45)):
                m.ledge(F, -l / 2, l / 2, y, .4, 0, o, STONE)
            m.block(F, .7, .9, 4.4, 6.4, 0, .12, IRON), m.block(F, .2, 1.4, 5.5, 5.66, 0, .12, IRON)
        wall(m, F, 0, box(-l / 2, CP.FOOT if under is None else under, l / 2, top), holes, .35, TRAVERTINE)
        m.block(F, -l / 2 - .05, l / 2 + .05, top - .4, top, -.3, .2, STONE)
    shell(m, [(p, 17.6, None, side)], .12)
    LV.flat(m, p, 17.4)


def reille_tower(m, u, v, r):
    """The slender tower before Sainte-Jeanne-d'Arc, Avenue Reille, with a deep pointed porch at its foot."""
    F = Frame((u - r, v, 0), (-1, 0, 0))
    d = Q.gate(m, F, 0, 1.6, 2.4, 3.9, 3, 5, 0, .2)
    holes = [d] + [light(m, F, .6, 2.2, x, 7.4, False, 1) for x in (-.95, 0, .95)] + [light(m, F, .5, 1.8, x, 12.4, False, 1) for x in (-.7, .7)]
    spire_of_stone(m, u, v, r, 23.6, 36.5, (2, .85, 5.2, 17.2), front={2: holes}, turrets=4.2)
    m.ledge(F, -r, r, 6.2, .3, 0, .25, STONE), m.ledge(F, -r, r, 11.2, .3, 0, .25, STONE)


def reille(m):
    """The slopes of the front behind the tower, and the parapet around the roof."""
    F = Frame((-21.3, 0, 0), (-1, 0, 0))
    for e in (-1, 1):
        m.relief(F, Polygon([(e * 2.4, 13.5), (e * 8.2, 13.5), (e * 2.4, 17.4)]), -.4, 0, STONE)
        Q.coping(m, F, (e * 8.4, 13.5), (e * 2.4, 17.5), 0, .4, .2, STONE)
    ring = [(12.4, -8.2), (16.6, -6.4), (19.4, -2.7), (19.4, 2.7), (16.6, 6.4), (12.4, 8.2)]
    for a, b in zip([(-21.0, -8.2)] + ring, ring + [(-21.0, 8.2)]):
        G, l = between(np.array(a, float), np.array(b, float))
        Q.tracery(m, G, -l / 2, l / 2, 13.6, .95, -.1, STONE, 1.1 if l > 10 else .8)


def sauveur_tower(m):
    """The bell tower on the front of Saint-Sauveur, which was wrapped up when the scan was made."""
    CX.belfry(m, -25.0, .3, 1.75, 13.0, 25.2, (2, .7, 2.8, 20.8), STONE, corner=.4)
    CX.slate_spire(m, -25.0, .3, 1.6, 25.2, 32.6, lucarnes=False, flare=.4)


def bineau_tower(m, u, v, r):
    spire_of_stone(m, u, v, r, 17.8, 28.0, (2, .6, 3.8, 13.0), turrets=3.0)


def malakoff(m, F, w, high, ridge, st, finish):
    """The chapel of a school, on two floors: a wheel of glass, three small windows below it."""
    holes = [CY.rose_window(m, F, 0, 12.0, 1.7, STONE, 8, .4)] + [pane(m, F, x, 5.6, .6, 1.5, STONE, 1) for x in (-1.6, 0, 1.6)] + [light(m, F, .55, 2.0, x, 17.0, False, 1) for x in (-.45, .45)]
    holes.append(CP.leaves(m, F, 1.6, 2.7, 0, 0, 0, .4, False))
    end_wall(m, F, w, high, ridge, holes, finish, corner=.6)


# --- The sizes ----------------------------------------------------------------------------------------------------------------------------------------------------

MEDIATOR = [(11.9, 14.5, 10.4), (-1.0, 14.5, 7.0), (-15.6, 14.5, 4.4), (-13.8, 13.9, 4.5), (-11.6, .9, 4.6), (-7.9, -6.0, 4.8), (0.0, -14.4, 4.8), (3.0, -13.9, 4.6), (9.6, -2.0, 6.2), (15.2, 7.6, 9.4)]   # the edge of a roof like a tent

SIZES = {
    "claude_bernard_chapel": dict(naves=[(-18.0, 10.6, -.1, 5.4, 14.6, 16.6, "h", "g")], blocks=[(box(10.6, -3.0, 15.8, 3.0), 11.6, None)], low=[(None, 5.2, 6.6)], style=dict(R, high=(1.6, 7.0)), finish=OCHRE, cover=TILE),
    "bon_secours_armees": dict(naves=[(-8.8, 14.2, .1, 7.1, 15.2, 22.4, "a", "g")], low=[(None, 6.2, None)], style=dict(G, high=(1.6, 7.4))),
    "janson_chapel": dict(naves=[(-11.0, 9.0, -.4, 5.1, 9.6, 13.8, "g", "g"), (8.6, 8.8, -.2, 2.9, 8.4, 11.2, "x", "a")], low=[(None, 6.0, None)], style=R, cover=LEAD),
    "bon_secours_plantes": dict(naves=[(-17.0, 18.0, -1.0, 5.6, 16.6, 21.2, "g", "g")], arms=[(-9.4, 5.4, -8.4, 8.0, 16.6, 21.0, "g", "g")], low=[(None, 11.6, None)], style=dict(R, high=(1.5, 5.6)), cover=TILE, finish=OCHRE),
    "bonne_delivrance": dict(naves=[(-11.4, 11.6, 0.0, 4.3, 11.2, 15.8, "h", "h")], low=[(None, 10.0, None)], style=dict(G, high=(1.3, 5.6))),
    "paix_soult": dict(naves=[(-19.4, 2.0, 2.2, 6.0, 12.6, 15.4, "f", "x")], arms=[(6.8, 5.2, -8.8, 14.4, 13.2, 16.8, "h", "h")], rounds=[(12.2, 2.2, 4.3, 9.4, 12.0)], low=[(box(-30, -12, 3, -3.5), 9.4, 11.0), (None, 5.6, None)],
        front=-1, style=dict(C, high=(1.2, 3.0), low=(1.2, 2.4)), finish=TRAVERTINE, cover=VERDIGRIS, face=soult, aisle_doors=False),
    "lys_blomet": dict(naves=[(-17.6, 16.6, -2.1, 6.1, 10.6, 15.4, "h", "g")], low=[(None, 10.6, None)], style=dict(C, high=(1.5, 5.0)), cover=TILE),
    "grace_fondary": dict(naves=[(-12.0, 18.8, 0.0, 5.3, 6.8, 11.8, "x", "f"), (-15.2, -12.0, .3, 3.4, 6.8, 10.8, "a", "x")], arms=[(-6.7, 4.4, -8.0, 8.2, 6.8, 12.4, "g", "g")], low=[(None, 6.0, None)], style=R, finish=28,
        towers=[("drawn", 17.45, 5.0, 1.75, fondary_tower)], face=fondary, aisle_doors=False),
    "charles_simon": dict(naves=[(-14.2, 6.2, 1.1, 8.4, 8.6, 14.6, "f", "g"), (6.2, 11.0, .6, 7.0, 7.6, 12.0, "x", "h")], low=[(None, 7.4, None)], rounds=[(-12.2, -8.0, 1.5, 8.6, 11.6)], front=-1, style=R, cover=TILE,
        face=simon, aisle_doors=False),
    "joseph_cluny": dict(naves=[(-19.4, 13.2, 0.0, 4.2, 16.4, 23.4, "f", "a")], arms=[(5.2, 3.4, -8.6, 8.6, 16.4, 22.8, "g", "g")], low=[(None, 9.6, 12.4)], front=-1, style=dict(G, low=(1.5, 3.8), high=(1.7, 4.2), fly=(3.9, 9.0), tips=1.8),
        face=front_of((2.4, 4.6), "rose", r=2.0, hood="gable"), extra=lambda m: Q.fleche(m, -16.4, 0, 1.0, 23.0, 26.4, 33.0, SLATE)),
    "louis_alfort": dict(naves=[(-12.4, 12.6, -.5, 5.4, 4.2, 7.8, "f", "g")], low=[(None, 3.6, None)], front=-1, style=dict(M, low=(.8, 1.8), high=(.8, 1.8)), finish=OCHRE, face=alfort, aisle_doors=False),
    "marc_malakoff": dict(naves=[(-16.0, 16.2, 0.0, 6.2, 4.9, 8.6, "f", "g")], low=[(None, 3.8, None)], front=-1, style=M, cover=TILE, finish=TRAVERTINE, face=front_of((1.8, 2.7), "three", size=(.5, 1.8)), aisle_doors=False),
    "paul_plaisance": dict(naves=[(-14.2, 9.8, 0.0, 4.8, 7.2, 10.2, "h", "g")], low=[(None, 6.4, None)], style=R, cover=TILE, finish=TRAVERTINE),
    "pierre_stsulpice": dict(naves=[(-14.4, 14.4, 0.0, 5.0, 16.2, 21.4, "h", "h")], low=[(None, 12.0, None)], style=dict(C, high=(1.7, 8.0)), cover=LEAD),
    "remi_vingts": dict(naves=[(-7.8, 4.6, 0.0, 3.8, 9.4, 13.6, "x", "a")], low=[(None, 8.0, None)], style=dict(C, pitch=4.0, high=(1.5, 4.2))),
    "sauveur_issy": dict(naves=[(-26.8, 18.2, .3, 7.1, 11.4, 19.4, "f", "g"), (18.2, 22.8, .3, 4.6, 11.4, 17.8, "x", "a")], arms=[(16.7, 3.8, -10.6, 9.2, 13.0, 18.6, "g", "g")], low=[(None, 6.0, None)], front=-1, style=dict(R, high=(1.5, 4.6)),
        face=front_of((2.2, 4.0), "three", size=(1.2, 3.6), cross=False), extra=sauveur_tower, aisle_doors=False),
    "jeanne_reille": dict(naves=[(-17.5, 12.6, 0.0, 3.9, 15.4, 19.6, "h", "h")], low=[(Polygon([(-21.3, -8.2), (12.4, -8.2), (16.6, -6.4), (19.4, -2.7), (19.4, 2.7), (16.6, 6.4), (12.4, 8.2), (-21.3, 8.2)]), 13.6, None), (None, 4.4, None)],
        towers=[("drawn", -22.0, .2, 2.5, reille_tower)], front=-1, style=dict(G, pitch=5.4, low=(2.4, 7.6), high=(.1, .1), base=.8), extra=reille),
    "conflans_chapel": dict(naves=[(-7.6, 13.4, -3.6, 4.5, 14.4, 20.0, "a", "x")], arms=[(5.0, 4.3, -13.2, 8.0, 14.0, 19.2, "g", "g")], low=[(None, 11.4, 13.0)], style=dict(G, high=(1.5, 6.2), tips=1.6)),
    "jesus_enfant": dict(naves=[(-10.4, 10.2, -.2, 7.2, 9.0, 16.0, "h", "f")], low=[(None, 7.6, None)], style=dict(R, high=(1.4, 4.6)), face=enfant, aisle_doors=False),
    "boucicaut_chapel": dict(naves=[(-5.4, 4.6, 0.0, 3.4, 8.2, 11.2, "f", "g")], arms=[(.4, 3.0, -6.7, 6.5, 5.4, 8.2, "g", "g")], low=[(None, 5.0, None)], front=-1, style=dict(R, low=(.9, 2.2), high=(.9, 2.2)), cover=TILE, finish=BRICK, face=boucicaut, aisle_doors=False),
    "vincent_hopital": dict(naves=[(-9.7, 9.4, 0.0, 5.7, 13.4, 21.2, "x", "h")], low=[(None, 5.0, None)], style=dict(C, high=(1.6, 5.4)), finish=TRAVERTINE),
    "chardon_lagache": dict(naves=[(-11.6, 9.0, -.2, 4.7, 15.0, 21.0, "f", "g")], low=[(None, 6.2, None)], front=-1, style=dict(R, high=(1.4, 5.4)), face=lagache, aisle_doors=False),
    "joseph_hopital": dict(naves=[(-16.6, 14.4, 0.0, 6.6, 15.8, 22.8, "g", "g"), (14.4, 16.4, 0.0, 4.9, 11.6, 17.6, "x", "a"), (-20.4, -16.6, 0.0, 4.9, 10.8, 16.0, "f", "x")], arms=[(10.8, 2.8, -9.4, 9.4, 9.6, 12.6, "g", "g")],
        low=[(None, 7.0, None)], front=-1, style=dict(R, high=(1.6, 5.6)), face=joseph, extra=joseph_gable, aisle_doors=False),
    "france_malakoff": dict(naves=[(-11.0, 6.2, -1.3, 4.4, 16.0, 21.6, "f", "a")], low=[(None, 15.0, None)], front=-1, style=dict(G, high=(1.5, 6.6), low=(1.4, 5.0), butt=(.6, .4)), face=malakoff, aisle_doors=False),
    "blomet_chapel": dict(naves=[(-.8, 12.0, .7, 4.0, 18.0, 23.6, "x", "a")], blocks=[(box(-17.6, -7.4, -.8, 4.7), 21.6, None)], low=[(None, 6.0, None)], style=dict(R, high=(1.3, 8.0))),
    "dominicaines_charles": dict(naves=[(-14.2, 10.4, 0.0, 4.2, 11.4, 16.0, "f", "a")], low=[(None, 5.0, None)], front=-1, style=dict(G, high=(1.3, 5.4)), face=front_of((1.8, 3.4), "three", size=(.8, 3.6), eye=.8), aisle_doors=False),
    "auxiliatrices": dict(naves=[(-10.4, 5.2, .1, 4.4, 12.6, 14.8, "g", "x"), (5.2, 11.2, .1, 3.9, 11.4, 14.2, "x", "f")], arms=[(-2.6, 4.4, -7.7, 7.7, 12.6, 14.8, "g", "g")], low=[(None, 10.8, None)],
        domes=[(-2.4, .1, 4.6, 13.0, 17.4, 21.6, 23.6, dict(bays=12, cover=LEAD, finish=TRAVERTINE))], blocks=[(box(-2.4 + a - 1.3, .1 + b - 1.3, -2.4 + a + 1.3, .1 + b + 1.3), 16.6, None) for a in (-4.6, 4.6) for b in (-4.6, 4.6)],
        style=dict(R, arcade=True, high=(1.2, 3.2), low=(1.1, 2.8), butt=(.6, .14)), finish=OCHRE, cover=TILE, face=front_of((2.0, 3.6), "three", size=(.8, 3.0)), aisle_doors=False),
    "jean_dieu": dict(naves=[(-8.8, 11.4, 0.0, 6.6, 14.8, 21.6, "f", "x")], low=[(None, 3.4, None)], front=-1, style=dict(R, high=(1.5, 5.8)), face=dieu, aisle_doors=False),
    "clos_sacre": dict(naves=[(-12.0, -3.0, 1.2, 4.7, 5.2, 8.0, "h", "h"), (-3.0, 12.0, 1.4, 4.7, 3.8, 6.4, "x", "g")], low=[(None, 3.4, None)], style=R, cover=TILE, finish=TRAVERTINE),
    "corpus_christi": dict(naves=[(-15.2, 10.6, 0.0, 4.5, 13.0, 18.0, "f", "a")], arms=[(2.3, 2.8, -6.8, 7.0, 13.0, 16.8, "g", "g")], low=[(None, 6.0, None)], front=-1, style=dict(R, high=(1.3, 5.6)), face=corpus, aisle_doors=False),
    "marie_reparatrice": dict(naves=[(-12.2, 10.8, -1.6, 5.2, 11.4, 13.8, "x", "h")], low=[(None, 6.2, 7.6)], style=R, cover=LEAD),
    "visitation": dict(naves=[(-6.2, 8.0, -2.0, 4.6, 12.8, 17.2, "x", "g")], domes=[(-11.2, -2.9, 4.9, 14.0, 20.4, 28.0, 30.4, dict(bays=8, cover=LEAD))], low=[(None, 10.6, None)], style=dict(C, high=(1.6, 5.4)), extra=visited),
    "grace_hospital": dict(naves=[(-4.6, 7.6, -.2, 4.5, 13.4, 18.2, "g", "x")], low=[(box(-9, -4, -4.6, 4), 9.6, 11.4), (None, 8.4, 11.0)], style=dict(R, high=(1.3, 3.4))),
    "charite_malar": dict(naves=[(-11.6, 11.8, .6, 4.5, 11.8, 16.6, "f", "g")], low=[(box(-20, -20, -3.9, 20), 11.4, 13.4), (None, 10.8, None)], towers=[(4.5, -5.3, 1.8, 16.4, 20.6, "tent", 12.4, BRICK, TILE, dict(bells=(1, 2.6)))], front=-1,
        style=dict(R, high=(1.3, 5.0), low=(1.2, 4.0)), cover=TILE, finish=BRICK, face=front_of((2.0, 3.6), "three", size=(.8, 3.6), hood="round", saint=1), aisle_doors=False),
    "lalique": dict(naves=[(-11.6, 7.0, .3, 3.3, 9.8, 13.8, "f", "g")], low=[(None, 8.0, None)], rounds=[(12.0, -1.9, 1.0, 6.0, 8.2)], front=-1, style=dict(G, high=(1.1, 5.0)), face=front_of((1.6, 3.0), "three", size=(.8, 3.8)), aisle_doors=False),
    "assomption_violet": dict(naves=[(-18.6, 9.4, .3, 5.4, 13.6, 20.6, "f", "g"), (9.4, 12.2, 0.0, 3.8, 12.6, 19.0, "x", "a")], low=[(None, 5.0, None)], front=-1, style=dict(R, high=(1.5, 5.6)), face=front_of((2.4, 4.2), "rose", r=1.7, saint=5), aisle_doors=False),
    "annonciation_honore": dict(naves=[(-21.6, 14.0, -1.2, 6.8, 19.4, 25.4, "f", "a")], low=[(None, 12.4, None)], front=-1, style=dict(R, high=(1.4, 4.4), low=(1.3, 4.4)), face=front_of((2.6, 4.8), "one", size=(4.2, 8.4), hood="gable")),
    "martyrium": dict(naves=[(-7.8, 8.6, .2, 5.3, 14.4, 19.6, "x", "f")], low=[(None, 11.0, None)], style=dict(G, high=(1.6, 6.4), tips=2.0), face=martyr, extra=martyr_tower, aisle_doors=False),
    "benoit_priory": dict(naves=[(-10.4, 10.4, 0.0, 4.4, 11.0, 15.8, "h", "f")], low=[(None, 9.0, None)], style=dict(R, high=(1.2, 4.4)), face=front_of((1.8, 3.4), "three", size=(.7, 3.6), saint=2), aisle_doors=False),
    "adventiste_neuilly": dict(naves=[(-14.8, 15.2, -1.0, 4.5, 10.4, 14.6, "g", "f")], towers=[("drawn", 10.0, 5.2, 1.7, bineau_tower)], low=[(None, 6.4, 7.6)], style=dict(G, high=(1.1, 2.2), low=(1.1, 2.6)),
        cover=TILE, face=bineau, aisle_doors=False),
    "roumaine_ribera": dict(naves=[(-6.4, 6.4, 1.0, 3.2, 9.6, 11.4, "h", "h")], low=[(None, 5.0, None)], style=dict(C, high=(1.0, 1.8), low=(1.0, 1.8), butt=(0, 0)), finish=TRAVERTINE),
    "nazareth_lecourbe": dict(naves=[(-14.4, 14.4, -.1, 5.5, 6.2, 8.8, "f", "x")], low=[(None, 5.0, None)], front=-1, style=M, cover=TILE, face=front_of((2.2, 3.0), "three", size=(.7, 2.0)), aisle_doors=False),
    "sava": dict(naves=[(-10.6, 11.6, -3.6, 4.9, 10.4, 14.2, "g", "f")], low=[(None, 5.0, None)], style=dict(R, high=(1.3, 4.6)), cover=TILE, face=sava, extra=sava_house, alone=box(-5.9, 1.3, 11.55, 8.7), aisle_doors=False),
    "genevieve_auteuil": dict(naves=[(-13.8, 14.0, -.9, 5.0, 11.6, 16.2, "f", "g")], low=[(box(0, 3, 20, 12), 8.8, None), (None, 6.4, 7.6)], front=-1, style=R, face=front_of((2.2, 3.8), "rose", r=1.6)),
    "presentation": dict(naves=[(-7.8, 8.0, 0.0, 4.5, 8.4, 11.4, "g", "f")], low=[(None, 6.0, None)], style=dict(R, high=(1.1, 2.6)), cover=TILE, finish=TRAVERTINE, face=front_of((1.7, 3.0), "three", size=(.7, 2.0)), aisle_doors=False),
    "croix_thouin": dict(naves=[(-2.6, 6.8, 1.2, 4.6, 9.6, 13.6, "g", "f")], low=[(None, 5.0, None)], style=dict(R, high=(1.2, 3.6)), face=front_of((2.0, 3.8), "rose", r=1.3, hood="gable"), aisle_doors=False),
    "belleville_low": modern([(box(-4.2, -10.6, 6.0, -1.0), 3.8), (None, 6.2)], (-7.6, 7.4)),
    "pierre_paul_tissandier": modern([(box(-20, -10.4, 20, 5.2), 10.0, WHITE), (None, 6.0)], (0, -9.6), finish=TRAVERTINE, step=3.4),
    "yves_foyer": foyer,
    "velankany": modern([(box(-7.2, -8.2, 10.4, 17.0), 2.9, TURF), (None, 4.0)], (0, -16.3), kind="band", cross=1.6),
    "coreenne": modern([(None, 9.0)], (0, -4.6), finish=STONE, kind="slits"),
    "coptes": modern([(box(-11.0, -10.0, 9.4, 2.4), 13.0), (None, 7.2)], (99, 99), finish=TRAVERTINE, kind="slits", step=3.0, fronts=(((-1, 0), copts_street),)),
    "benoit_issy": modern([(None, 4.2)], (0, -11.2), kind="band", cross=0),
    "francois_vanves": vanves,
    "deux_moulins": modern([(None, 7.2)], (-9.6, 9.0), kind="slits", step=2.0),
    "seraphin": seraphin,
    "valmy": valmy,
    "armenienne_issy": armenians,
    "evangelique_issy": evangelicals,
    "bruno_issy": bruno,
    "francois_rose": franciscans,
    "bernadette_auteuil": auteuil,
    "mariavite": modern([(box(4.6, -9, 20, 9), 5.4), (None, 5.0, GLASS)], (99, 99), finish=TRAVERTINE, kind="bare", cross=0, fronts=(((1, 0), marie_street),)),
    "anges_vaugirard": dict(naves=[(-12.6, 9.7, .3, 4.7, 17.0, 22.0, "a", "h")], arms=[(-5.2, 3.4, -7.0, 7.0, 17.0, 21.6, "g", "g")], low=[(None, 13.0, None)], style=dict(R, high=(1.5, 5.0)), finish=TRAVERTINE, cover=LEAD, extra=anges,
        alone=Polygon([(9.75, -6.6), (13.2, -6.9), (14.7, 4.3), (10.3, 4.45)])),
    "pauvres_issy": tilted([[(-12.6, -10.1, 5.6), (12.3, -11.2, 8.3), (12.3, 4.2, 8.3), (2.7, 3.4, 7.2), (-12.6, 2.5, 5.6)], [(2.7, 3.4, 3.6), (10.0, 4.1, 3.6), (9.4, 11.0, 3.6), (4.2, 10.0, 3.6), (2.5, 8.0, 3.6)]],
        dressed=pauvres_walls, extra=pauvres, kind="slits", finish=TRAVERTINE, trim=CONCRETE),
    "loriettes": tilted([[(-9.0, -9.6, 6.9), (7.6, -9.6, 8.8), (9.7, 4.4, 9.1), (-4.2, 6.7, 7.4), (-4.0, 9.0, 7.4), (-9.4, 9.0, 6.9)]], (0, -9.6), TRAVERTINE, 40),
    "joseph_raymond": tilted([[(-12.6, -6.6, 7.0), (12.5, -6.6, 7.0), (12.4, 6.5, 8.5), (-12.6, 6.6, 8.5)]], (-8.0, -6.6), kind="band", step=3.4),
    "christ_mediateur": tilted([[(12.6, 12.0, 11.2), *e] for e in zip(MEDIATOR, MEDIATOR[1:] + MEDIATOR[:1])], (3.0, 14.5), CONCRETE, roof=LEAD, step=3.0),
    "auxiliatrice_clichy": tilted([[(-12.8, -5.7, 12.6), (-12.3, -9.2, 12.8), (-10.9, -10.6, 12.4)], [(-12.8, -5.7, 12.6), (-10.9, -10.6, 12.4), (8.6, -8.0, 6.4)], [(-12.8, -5.7, 12.6), (8.6, -8.0, 6.4), (11.2, -10.5, 5.2)], [(-12.8, -5.7, 12.6), (11.2, -10.5, 5.2), (12.4, -10.2, 4.8)],
        [(-12.8, -5.7, 12.6), (12.4, -10.2, 4.8), (12.8, 0.0, 4.2)], [(-12.8, -5.7, 12.6), (12.8, 0.0, 4.2), (10.9, 5.0, 4.6)], [(-12.8, -5.7, 12.6), (10.9, 5.0, 4.6), (4.8, 10.6, 5.8)]], None, OCHRE, SLATE, dressed=clichy_street, extra=clichy_tower, trim=CONCRETE),
    "reine_levallois": tilted([[(-4.4, -4.6, 7.4), (-1.6, -7.2, 10.4), (.2, 7.2, 11.2), (-2.4, 6.7, 9.0)], [(-1.6, -7.2, 10.4), (9.8, -7.1, 9.8), (11.8, -1.6, 9.9), (.2, 7.2, 11.2)]], (10.8, -4.4), TRAVERTINE, step=3.6, kind="claustra", extra=reine),
}
PLACES = {                                                                              # Lambert 93: the middle, the direction of u, the height of the ground, the houses it replaces
    "claude_bernard_chapel": (645459.0, 6860417.9, -80.5, 38.1, ("0000000245157251",)),  # Aumônerie Catholique Claude Bernard la Fontaine
    "bon_secours_armees": (650624.7, 6860849.1, 16.3, 42.5, ("0000000241929516",)),  # Aumônerie Catholique aux Armées-Chapelle du Bon Secours
    "janson_chapel": (647232.1, 6862978.8, -33.5, 58.7, ("0000000245168761",)),  # Aumônerie des Lycées Janson de Sailly et Eugène Delacroix
    "belleville_low": (654479.6, 6863856.7, 21.4, 62.1, ("0000000240759129",)),  # Chapelle Notre-Dame de Belleville
    "bon_secours_plantes": (650008.5, 6858795.7, -37.7, 64.5, ("0000000241904155",)),  # Chapelle Notre-Dame de Bon Secours
    "valmy": (656110.6, 6858784.3, -53.4, 50.5, ("0000000334848422",)),  # Chapelle Notre-Dame de Valmy
    "bonne_delivrance": (645970.2, 6865786.4, -37.7, 31.2, ("0000000240289494",)),  # Chapelle Notre-Dame de la Bonne Délivrance
    "paix_soult": (655764.5, 6860633.7, 0.0, 50.2, ("0000000240746274",)),  # Chapelle Notre-Dame de la Paix
    "anges_vaugirard": (650356.0, 6860903.7, -59.0, 41.3, ("0000000241929518",)),  # Chapelle Notre-Dame des Anges
    "lys_blomet": (649271.7, 6860608.3, -66.2, 37.4, ("0000000241922046",)),  # Chapelle Notre-Dame du Lys
    "grace_fondary": (647988.8, 6861182.5, 59.5, 33.2, ("0000000241923292",)),  # Chapelle Notre-Dame-de-Grâce
    "charles_simon": (656546.5, 6861727.3, -60.4, 56.5, ("0000000240752675",)),  # Chapelle Saint-Charles de la Croix Saint-Simon
    "joseph_cluny": (651412.6, 6859662.4, -17.9, 55.6, ("0000000241913624",)),  # Chapelle Saint-Joseph de Cluny
    "louis_alfort": (656987.1, 6857349.4, 89.1, 32.9, ("0000000324098076",)),  # Chapelle Saint-Louis
    "marc_malakoff": (648054.7, 6857371.1, 32.6, 75.4, ("0000000240209027",)),  # Chapelle Saint-Marc
    "paul_plaisance": (650257.4, 6858454.7, 68.2, 66.7, ("0000000241914094",)),  # Chapelle Saint-Paul
    "pierre_paul_tissandier": (653503.6, 6866805.9, 32.7, 43.0, ("0000000245211543",)),  # Chapelle Saint-Pierre Saint-Paul
    "pierre_stsulpice": (650906.5, 6860773.0, -56.4, 43.3, ("0000000241929523",)),  # Chapelle Saint-Pierre du Lycée Saint-Sulpice
    "remi_vingts": (653889.7, 6861438.7, 63.8, 35.0, ("0000000240742052",)),  # Chapelle Saint-Rémi
    "sauveur_issy": (647003.5, 6858965.8, -47.2, 31.2, ("0000000240628655",)),  # Chapelle Saint-Sauveur
    "yves_foyer": (651031.0, 6858591.3, -8.9, 70.3, ("0000000309682177",)),  # Chapelle Saint-Yves
    "bernadette_auteuil": (646340.1, 6861126.4, 87.8, 38.0, ("0000000245162642", "0000000245162640", "0000000245162641",)),  # Chapelle Sainte-Bernadette
    "velankany": (656905.9, 6860860.9, -8.0, 52.6, ("0000000240750395",)),  # Chapelle Sainte-Bernadette et Notre-Dame de Velankany
    "jeanne_reille": (651493.2, 6858586.9, 90.0, 54.2, ("0000000253234432",)),  # Chapelle Sainte-Jeanne d'Arc
    "conflans_chapel": (656356.9, 6858086.6, 137.6, 48.4, ("0000000334848415",)),  # Chapelle de Conflans
    "jesus_enfant": (649986.6, 6862319.6, 63.8, 33.5, ("0000000241927655",)),  # Chapelle de Jésus-Enfant
    "boucicaut_chapel": (647454.3, 6860383.9, 58.5, 31.9, ("0000000241916990",)),  # Chapelle de l'Ancien Hôpital Boucicaut
    "vincent_hopital": (651211.9, 6859952.4, -34.2, 59.8, ("0000002006610571",)),  # Chapelle de l'Ancien Hôpital Saint-Vincent de Paul
    "chardon_lagache": (646363.5, 6860940.8, -82.3, 38.8, ("0000000245160773",)),  # Chapelle de l'Hôpital Chardon-Lagache
    "joseph_hopital": (649483.8, 6859075.3, -45.0, 62.9, ("0000000241901523",)),  # Chapelle de l'Hôpital Saint-Joseph
    "france_malakoff": (648078.9, 6857811.8, -40.8, 67.3, ("0000000240209470",)),  # Chapelle de l'École Notre-Dame de France
    "blomet_chapel": (648334.7, 6860188.9, -49.4, 35.8, ("0000000241920855",)),  # Chapelle de la Clinique Blomet
    "dominicaines_charles": (648406.4, 6859995.3, 36.6, 38.4, ("0000000241903368",)),  # Chapelle des Dominicaines Maison Saint-Charles
    "loriettes": (657432.9, 6863656.3, 58.5, 93.2, ("0000000245951199",)),  # Chapelle des Loriettes
    "auxiliatrices": (650096.2, 6860939.5, -58.7, 40.4, ("0000000241929514",)),  # Chapelle des Sœurs Auxiliatrices
    "jean_dieu": (648202.5, 6860170.5, -47.1, 34.3, ("0000000241920874",)),  # Chapelle du Centre Saint-Jean de Dieu
    "christ_mediateur": (646709.3, 6861688.6, -83.1, 35.4, ("0000000245162137",)),  # Chapelle du Christ Médiateur
    "clos_sacre": (647366.2, 6857319.9, -66.0, 78.7, ("0000000240206109",)),  # Chapelle du Clos-Sacré-Cœur
    "corpus_christi": (648803.0, 6864020.7, -83.9, 49.0, ("0000000245166028",)),  # Chapelle du Corpus Christi
    "marie_reparatrice": (645889.8, 6860868.7, -29.1, 38.7, ("0000002004485762",)),  # Chapelle du Couvent Marie-Réparatrice
    "visitation": (651250.8, 6860043.7, 52.4, 56.6, ("0000000241930862", "0000000241930852",)),  # Chapelle du Monastère de la Visitation
    "grace_hospital": (651711.7, 6860318.1, 64.1, 54.4, ("0000000253232419",)),  # Chapelle du Val-de-Grâce
    "coreenne": (651101.8, 6860132.6, 44.1, 52.0, ("0000000241929531",)),  # Communauté Catholique Coréenne de Paris
    "charite_malar": (649052.9, 6862313.6, 16.7, 32.0, ("0000000241927840",)),  # Compagnie des Filles de la Charité de Saint-Vincent de Paul
    "lalique": (650580.6, 6860635.0, -29.0, 47.5, ("0000000241928970",)),  # Congrégation Notre-Dame de Fidélité-Chapelle Lalique
    "assomption_violet": (648057.1, 6860915.3, -31.2, 33.8, ("0000000241920866",)),  # Congrégation des Petites Sœurs de l'Assomption
    "annonciation_honore": (648947.1, 6864227.1, 46.8, 44.3, ("0000000245164532",)),  # Couvent des Dominicains de l'Annonciation
    "francois_rose": (650830.5, 6858669.4, -44.6, 67.7, ("0000000241915132",)),  # Couvent des Franciscains Saint-François
    "martyrium": (651611.1, 6865091.1, 78.9, 78.9, ("0000000245181591",)),  # Crypte du Martyrium de Saint-Denis
    "benoit_priory": (651757.3, 6865477.7, -16.6, 123.9, ("0000000245181610",)),  # Prieuré Saint-Benoît
    "adventiste_neuilly": (647058.4, 6865478.3, 28.5, 33.2, ("0000000240291171",)),  # Église Adventiste de Neuilly
    "armenienne_issy": (646224.9, 6858260.0, 46.5, 35.1, ("0000000240625957",)),  # Église Apostolique Arménienne Sainte-Marie Mère de Dieu
    "roumaine_ribera": (646382.8, 6861571.4, 35.2, 38.3, ("0000000245162657",)),  # Église Gréco-Catholique Roumaine Saint-Georges
    "auxiliatrice_clichy": (649709.2, 6867015.1, -6.0, 32.0, ("0000000240294753",)),  # Église Notre-Dame Auxiliatrice
    "nazareth_lecourbe": (647421.0, 6859825.6, -52.8, 31.8, ("0000000241899988",)),  # Église Notre-Dame de Nazareth
    "coptes": (655529.9, 6863635.5, 79.7, 101.4, ("0000000240763849",)),  # Église Notre-Dame des Coptes
    "pauvres_issy": (646259.6, 6858815.5, -70.0, 29.6, ("0000000240626155",)),  # Église Notre-Dame des Pauvres
    "benoit_issy": (647231.0, 6858991.5, 42.9, 33.4, ("0000000240630578",)),  # Église Saint-Benoît
    "bruno_issy": (645879.6, 6857890.8, -66.0, 85.1, ("0000000240620404",)),  # Église Saint-Bruno
    "francois_vanves": (648242.9, 6858490.7, -43.9, 63.2, ("0000000240630827", "0000000240630825",)),  # Église Saint-François d'Assise
    "deux_moulins": (653077.1, 6859173.9, -63.4, 52.6, ("0000000241916378",)),  # Église Saint-Jean des Deux Moulins
    "joseph_raymond": (649300.3, 6857385.3, 65.0, 73.2, ("0000000240211815",)),  # Église Saint-Joseph Saint-Raymond
    "sava": (652340.4, 6866162.3, 67.1, 49.2, ("0000000245210823",)),  # Église Saint-Sava
    "seraphin": (648957.1, 6860512.1, -69.2, 36.4, ("0000000241919925",)),  # Église Saint-Séraphin de Sarov
    "genevieve_auteuil": (645790.3, 6860418.6, -26.7, 39.2, ("0000000245157255",)),  # Église Sainte-Geneviève d'Auteuil
    "reine_levallois": (648223.0, 6866705.2, 19.5, 30.4, ("0000000240299715",)),  # Église Sainte-Reine
    "mariavite": (652222.5, 6863719.0, 89.1, 36.2, ("0000000245194950",)),  # Église Vieille Catholique Mariavite Sainte-Marie
    "presentation": (648159.5, 6859347.0, 42.4, 56.0, ("0000000241903372",)),  # Église de la Présentation au Temple de la très Sainte-Mère de Dieu
    "evangelique_issy": (645970.5, 6858197.8, 17.2, 34.1, ("0000000240625243",)),  # Église Évangélique Arménienne
    "croix_thouin": (652208.7, 6860750.1, -66.3, 57.1, ("0000000241931986",)),  # Éparchie Sainte-Croix de Paris des Arméniens Catholiques de France
}
SLOPES = {}


def build(name, homes, survey, part=0):
    CP.FOOT = SLOPES.get(name, -2.6)
    size = SIZES[name]
    return PA.placed(PLACES[name], size if callable(size) else lambda m, plans: church(m, plans, **size), homes, survey, part)


USES = (CP, Q, CX, CY, PF, figures, FR)
