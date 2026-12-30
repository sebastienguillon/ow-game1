"""What was left of the list, for bake.py: the seminary of Issy, the pumping station of Auteuil, and the war memorials of the towns around the city.

Ground plans from the register, heights from the laser scan, storeys and bays from photos (the seminary: a postcard of 1903). Local coordinates (m): u points out of the front, v to the left of whoever comes out of it, z up.
"""
import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box

import fronts as FR
import louvre as LV
import mansions as HM
import pedestals as PD
from churches import between, plane
from fire_stations import GATE_GREEN
from fronts import slab
from mansions import FLAT, PLAIN, block, chimneys, mansard, whole_of
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, WOOD, Frame
from hospitals import OCHRE
from monuments import ROSE
from monuments_east import BRICK
from palaces import VERDIGRIS
from town_halls import DORMERS

USES = (FR, HM, PD)
SLATE, WHITE, ROCK = 6, LV.PAINT, 28
arr = lambda *q: np.array(q, float)


# --- The seminary of Issy ----------------------------------------------------------------------------------------------------------------------------

def along(m, s0, s1, line, finishes, on_u=False):
    """A roof with the same section all along v (or u): line = (place, z) from one side to the other, a finish for each piece."""
    for (a, y), (b, z), f in zip(line[:-1], line[1:], finishes):
        n = arr(y - z, 0, b - a) * (1 if b > a or a == b and z < y else -1)
        n = n / np.hypot(n[0], n[2])
        q = arr([a, s0, y], [a, s1, y], [b, s1, z], [b, s0, z])
        if on_u:
            q, n = q[:, [1, 0, 2]], n[[1, 0, 2]]
        if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0:
            q = q[::-1]
        m.quads(q[None], np.broadcast_to(n, (1, 4, 3)), f)


def issy_seminaire(m, plans, site):
    """The seminary of Saint-Sulpice (1889 to 1896): a front of 130 m over an arcade, a wing across each end, and a pavilion with a lantern of copper in the middle. The street behind lies 2.5 m lower."""
    whole = whole_of(plans, .7)
    dorm = dict(kind="zinc", y=.55, wide=1.0, high=1.5, every=1, z=.75)
    rows = [dict(y=.35, high=3.9, wide=2.0, top="arch", fill="fine", deep=.45, frame=.22), dict(y=5.9, high=2.5, wide=1.15, sill=.2), dict(y=9.7, high=2.2, wide=1.15, sill=.2)]
    garden = dict(pitch=3.22, rows=rows, order=[(-1.0, 4.6, .55, .2, "strip")], ledges=[(4.75, .35, .28), (9.05, .22, .14), (13.0, .4, .5)], dormers=dorm)
    street = dict(pitch=3.22, rows=[dict(y=-1.2, high=2.1, wide=1.15), dict(y=2.3, high=2.5, wide=1.15), dict(y=6.1, high=2.5, wide=1.15), dict(y=9.9, high=2.3, wide=1.15), dict(y=13.6, high=1.9, wide=1.05)], ledges=[(1.5, .25, .16), (5.3, .22, .14), (9.1, .22, .14), (13.0, .22, .14), (16.8, .4, .5)])
    ends = dict(garden, rows=[dict(rows[0], y=.7, high=3.2, wide=1.3, top="seg"), *rows[1:]], order=[], quoins=.7)
    middle = dict(garden, bays=5, rows=[dict(rows[0], wide=2.3), dict(rows[1], crown="gable", wide=1.3), dict(rows[2], wide=1.3, high=2.4), dict(y=13.4, high=1.2, wide=1.1, top="seg")], ledges=[(4.75, .4, .35), (9.05, .3, .2), (12.6, .3, .2), (15.2, .45, .6)], quoins=.9,
                  dormers=[dict(kind="round", y=1.0, wide=1.1, high=1.2, only=(0, 4)), dict(kind="stone", y=.3, wide=2.4, high=3.2, only=(2,))])
    pavilion = box(-22, -10.2, 1, 9.5)
    west, east = box(-40, -62, 12, -46.4), box(-40, 46.9, -3, 59.2)
    stair, low = box(-2.9, 51, 8, 60.5), box(-16, 69.5, -2, 81)
    back = shapely.union_all([box(-22, -46.4, -9.6, -10.2), box(-22, 9.5, -9.6, 46.9)])
    kind = lambda p, n, l: garden if n[0] > .7 else ends
    block(m, whole, site, kind, 13.4, None,
          [(pavilion, 15.6, [(.35, 15.9), (1.7, 20.7), (8.2, 23.9)], lambda p, n, l: middle if n[0] > .7 else dict(middle, bays=5, rows=street["rows"], order=[], dormers=dict(kind="round", y=1.0, wide=1.1, high=1.2, every=2))),
           (west, 13.4, mansard(13.4, 2.7, .9, 2.9, 5.6), ends), (east, 13.4, mansard(13.4, 2.7, .9, 2.9, 5.6), ends),
           (stair, 13.4, mansard(13.4, 2.2, .8, .9, 3.4), ends), (low, 7.9, FLAT, dict(PLAIN, ledges=[(7.3, .4, .3)])),
           *((g, 17.2, None, street) for g in shapely.get_parts(back)),
           (box(-16, 59.2, -2, 69.5), 13.4, mansard(13.4, 2.7, .9, 2.9, 5.2), kind)], court=None, low=-3.0)
    for v0, v1 in ((-46.6, -10.0), (9.3, 47.1)):
        along(m, v0, v1, [(-1.25, 13.6), (-2.2, 16.1), (-9.6, 19.4), (-14.6, 19.2), (-15.9, 17.35)], [SLATE, LEAD, LEAD, SLATE])
    for z, w, h in ((23.0, 2.5, 2.2), (25.2, 2.1, .5)):                      # the lantern
        PD.moulded(m, box(-9 - w, -w, -9 + w, w), [(.0, z), (.0, z + h - .3), (.2, z + h - .2), (.2, z + h)], LEAD)
    for k in range(8):
        a = np.radians(22.5 + 45 * k)
        m.lathe((-9 + 1.6 * np.cos(a), 1.6 * np.sin(a), 25.7), [(.24, 0), (.24, .25), (.16, .3), (.14, 3.0), (.24, 3.2), (.24, 3.4)], 8, LEAD)
    m.lathe((-9, 0, 25.7), [(.9, 0), (.9, 3.3)], 8, DARK, flat=True)
    m.lathe((-9, 0, 29.0), [(1.95, 0), (1.95, .45), (2.2, .55), (2.2, .75), (1.75, .85), (1.75, 1.5), (1.85, 1.6), (1.6, 2.4), (1.05, 3.1), (.45, 3.5), (.4, 4.3), (.5, 4.4), (.3, 4.9), (.08, 5.6), (.05, 7.0), (0, 7.0)], 16, VERDIGRIS)
    chimneys(m, [(-9.6, v, (0, 1), 2.4) for v in (-40, -31, -22, 20, 29, 38)] + [(u, -53, (1, 0), 2.0) for u in (-28, 2)] + [(-28, 53, (1, 0), 2.0), (-8.8, 62, (0, 1), 2.0)], 18.6, 21.4)
    return whole


# --- The waterworks of Auteuil ----------------------------------------------------------------------------------------------------------------------------

def glazed(m, F, shape, z=-.45, across=.75, up=.95, sash=DARK, bar=.05):
    """A window as large as a gate: glass with a grid of iron bars."""
    x0, y0, x1, y1 = shape.bounds
    m.relief(F, shape, z - .02, z, GLASS, sides=False)
    n, k = max(round((x1 - x0) / across), 1), max(round((y1 - y0) / up), 1)
    bars = [box(x0 + (x1 - x0) * i / n - (.1 if i % 4 == 0 else bar) / 2, y0, x0 + (x1 - x0) * i / n + (.1 if i % 4 == 0 else bar) / 2, y1) for i in range(n + 1)] + [box(x0, y0 + (y1 - y0) * i / k - bar / 2, x1, y0 + (y1 - y0) * i / k + bar / 2) for i in range(k + 1)]
    m.relief(F, shapely.union_all([*bars, shape.difference(shape.buffer(-.09))]).intersection(shape), z, z + .07, sash, sides=False)


def vault(x, half, spring, rise, y0=0.0, n=14):
    """An opening with an arch that need not be a half circle."""
    a = np.linspace(0, np.pi, n)
    return Polygon([(x - half, y0), (x + half, y0), *zip(x + half * np.cos(a), spring + rise * np.sin(a))])


def works_front(m, F, half, eave, peak, arches, crown=1.5, wall=BRICK, base=1.35):
    """A gable of brick and white stone with a small one on top; arches: (x, half, spring, rise, y0)."""
    holes = [vault(*q) for q in arches]
    gable = Polygon([(-half, -1.5), (half, -1.5), (half, eave), (0, peak), (-half, eave)])
    gap = shapely.union_all(holes)
    m.relief(F, gable.difference(gap).intersection(box(-half, base, half, 99)), -.5, 0, wall)
    m.relief(F, gable.difference(gap).intersection(box(-half, -2, half, base)), -.5, .12, ROCK)
    trims = [box(-half, base - .3, half, base).difference(gap)]
    for (x, r, y, up, y0), h in zip(arches, holes):
        ring = vault(x, r + .5, y, up + .5, y - .25).difference(h)
        trims.append(ring)
        trims.append(box(x - r - .75, y - .25, x + r + .75, y + .05).difference(h))
        glazed(m, F, h)
    trims += [box(e * (half - .45) - .45, base, e * (half - .45) + .45, eave) for e in (-1, 1)]
    m.relief(F, shapely.union_all(trims).intersection(gable), 0, .14, WHITE)
    slope = Polygon([(-half - .3, eave), (0, peak), (half + .3, eave), (half + .3, eave + .55), (0, peak + .55), (-half - .3, eave + .55)])
    if crown:                                                                # the small gable on top, with a round panel
        top = peak + 1.0
        small = Polygon([(-crown, peak - crown * (peak - eave) / half), (crown, peak - crown * (peak - eave) / half), (crown, top), (0, top + crown * .4), (-crown, top)])
        m.relief(F, small, -.6, .06, wall)
        m.relief(F, shapely.union_all([box(-crown - .05, small.bounds[1], -crown + .5, top), box(crown - .5, small.bounds[1], crown + .05, top)]), .06, .2, WHITE)
        m.relief(F, Polygon([(-crown - .25, top), (0, top + crown * .4), (crown + .25, top), (crown + .25, top + .45), (0, top + crown * .4 + .45), (-crown - .25, top + .45)]), -.7, .35, WHITE)
        m.relief(F, vault(0, .55, peak + .25, .5, peak - .35).difference(vault(0, .3, peak + .25, .28, peak - .1)), .06, .2, WHITE)
        m.relief(F, vault(0, .3, peak + .25, .28, peak - .1), .06, .1, DARK, sides=False)
        slope = slope.difference(small)
    m.relief(F, slope, -.6, .35, WHITE)


def raised(m, s0, s1, mid, half, eave, light, ridge, on_u, wide=2.5, glass=GLASS, cover=LEAD):
    """The roof of a hall with a strip of windows below its ridge. light: heights of the foot and the head of that strip."""
    lo, hi = light
    along(m, s0, s1, [(mid - half - .3, eave), (mid - wide, lo), (mid - wide, hi), (mid - wide - .25, hi), (mid, ridge), (mid + wide + .25, hi), (mid + wide, hi), (mid + wide, lo), (mid + half + .3, eave)], [cover, glass, cover, cover, cover, cover, glass, cover], on_u)
    for s, e in ((s0, -1), (s1, 1)):
        F = Frame((s, mid, 0) if on_u else (mid, s, 0), (e, 0, 0) if on_u else (0, e, 0))
        m.relief(F, Polygon([(-wide, lo), (wide, lo), (wide, hi), (0, ridge), (-wide, hi)]), -.02, 0, cover, sides=False)
    for s in np.arange(min(s0, s1) + 1.0, max(s0, s1) - .3, 2.0):
        for e in (-1, 1):
            F = Frame((s, mid + e * wide, 0) if on_u else (mid + e * wide, s, 0), (0, e, 0) if on_u else (e, 0, 0))
            m.block(F, -.06, .06, lo, hi, -.02, .06, cover)


def auteuil_works(m, plans, site):
    """The repair shops of the waterworks (1898): three halls of brick and white stone with gates as large as their gables. u points along the quay to the north, v to Avenue de Versailles."""
    whole = whole_of(plans, .4)
    bay = dict(pitch=4.3, rows=[dict(y=1.3, high=1.9, wide=3.0, fill="iron", frame=.12), dict(y=4.7, high=2.9, wide=3.3, fill="iron", frame=.12)], order=[(0, 8.3, .7, .2, "strip")], ledges=[(3.9, .35, .25), (8.2, .4, .4)], finish=BRICK, trim=WHITE, base=1.0)
    arch = dict(pitch=5.2, rows=[dict(y=1.4, high=6.0, wide=2.8, top="arch", fill="iron", frame=.45, deep=.4)], order=[(0, 8.3, .7, .18, "strip")], ledges=[(1.1, .3, .18), (8.2, .4, .4)], finish=BRICK, trim=WHITE)

    def front(a, b, s, top=8.6):
        FR.front(m, arr(*a), arr(*b), s, top, -1.5, 3)
    front((-51.3, -19.9), (0, -19.9), bay)
    front((-51.3, -2.0), (-51.3, -19.9), dict(bay, order=[], rows=[]))
    front((-15.7, 11.1), (-48.1, 11.1), arch)
    front((-63.7, 19.9), (-63.7, -2.0), arch)
    front((-48.2, 11.2), (-48.2, 19.9), dict(arch, pitch=4.3))
    works_front(m, Frame((0, -12.8, 0), (1, 0, 0)), 7.1, 8.9, 11.6, [(0, 5.0, 5.4, 3.9, 0)])
    works_front(m, Frame((-15.7, 4.7, 0), (1, 0, 0)), 6.4, 8.9, 11.6, [(0, 4.6, 5.4, 3.6, 0)])
    works_front(m, Frame((-55.9, 19.9, 0), (0, 1, 0)), 7.8, 8.9, 12.0, [(0, 1.7, 8.3, 1.6, 0), (-4.7, 1.45, 5.5, 1.45, 1.5), (4.7, 1.45, 5.5, 1.45, 1.5)])
    works_front(m, Frame((-55.9, -2.0, 0), (0, -1, 0)), 7.8, 8.9, 12.0, [(0, 2.6, 5.2, 2.6, 0)], crown=0)
    F = Frame((-51.3, -12.8, 0), (-1, 0, 0))
    m.relief(F, Polygon([(-7.1, 8.5), (7.1, 8.5), (0, 11.2)]), -.3, .02, BRICK)
    raised(m, -51.3, -.4, -12.8, 7.1, 8.6, (10.4, 11.6), 12.5, True)
    raised(m, -48.0, -16.0, 4.7, 6.4, 8.6, (10.4, 11.6), 12.6, True)
    raised(m, -2.0, 19.5, -55.9, 7.8, 8.6, (10.6, 12.0), 13.3, False)
    m.block(Frame((-6, -3.9, 0), (1, 0, 0)), -2.4, 2.4, 0, 10.4, -31, 0, BRICK)  # between two halls
    slab(m, box(-37, -6.3, -6, -1.4), 10.42, LEAD)
    x0, x1, v0, v1 = -5.2, .1, -5.75, -1.45                                      # the tower beside the gate, and the chimney
    mid = (v0 + v1) / 2
    G = Frame((x1, mid, 0), (1, 0, 0))
    half, holes = (v1 - v0) / 2, [vault(0, 1.25, 6.2, 1.25, 1.5), vault(0, 1.05, 11.4, 1.05, 9.9)]
    face = Polygon([(-half, -1.5), (half, -1.5), (half, 13.4), (0, 14.1), (-half, 13.4)])
    m.relief(G, face.difference(shapely.union_all(holes)).intersection(box(-9, 1.35, 9, 99)), -.4, 0, ROSE)
    m.relief(G, box(-half, -1.5, half, 1.35), -.4, .12, ROCK)
    for h, (x, r, y, up, y0) in zip(holes, [(0, 1.25, 6.2, 1.25, 1.5), (0, 1.05, 11.4, 1.05, 9.9)]):
        glazed(m, G, h)
        m.relief(G, vault(0, r + .42, y, up + .42, y - .25).difference(h), 0, .14, WHITE)
    m.relief(G, shapely.union_all([box(-half, 1.05, half, 1.35), box(-half - .1, 8.6, half + .1, 9.0), box(-half, 9.55, half, 9.8)]), 0, .16, WHITE)
    m.relief(G, Polygon([(-half - .25, 13.3), (0, 14.0), (half + .25, 13.3), (half + .25, 13.75), (0, 14.45), (-half - .25, 13.75)]), -5.3, .3, WHITE)
    for a, b in (((x1 - .1, v1), (x0, v1)), ((x0, v1), (x0, v0)), ((x0, v0), (x1 - .1, v0))):
        E, l = between(arr(*a), arr(*b))
        m.block(E, -l / 2, l / 2, -1.5, 13.45, -.3, 0, ROSE)
    along(m, x0, x1, [(v0 - .1, 13.5), (mid, 14.2), (v1 + .1, 13.5)], [LEAD, LEAD], True)
    PD.moulded(m, box(-4.6, -6.7, -3.3, -5.4), [(0, 6), (0, 16.4), (.1, 16.5), (.1, 16.9)], BRICK)
    return whole


def auteuil_waterworks(m, plans, site):
    """The pumping station (1900): a hall with a raised roof and one with a gable, of yellow brick with bands of red. u points to Avenue de Versailles, -u to the Seine."""
    whole = whole_of(plans, .4)
    kind = dict(pitch=4.6, rows=[dict(y=1.5, high=4.3, wide=2.4, top="seg", fill="iron", frame=.35, crown="key", deep=.4)], ledges=[(1.0, .2, .1), (7.9, .3, .3)], finish=OCHRE, trim=BRICK, quoins=0, base=.9)
    for a, b in (((-26, 6.9), (-26, 10.2)), ((0, -12.8), (0, 10.1)), ((0, 10.1), (-26, 10.1)), ((-26, -12.8), (0, -12.8)), ((-40, 6.9), (-40, -12.8))):
        FR.front(m, arr(*a), arr(*b), kind, 8.3, -1.5, 5)
    hall = box(-26, -12.8, 0, 10.1)
    high = box(-20.6, -6.6, -5.2, 4.6)
    skirt(m, hall.buffer(.45, join_style="mitre"), high, 8.35, 10.3, LEAD)
    c = np.array(shapely.geometry.polygon.orient(high, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        E, l = between(a, b)
        glazed(m, E, box(-l / 2, 10.2, l / 2, 11.9), -.02, .6, 1.7)
    LV.roof(m, high, [(.6, 12.0), (5.0, 14.1)], 11.9)
    for e, v in ((-1, -12.8), (1, 6.9)):                                         # the gables of the second hall, stepped in red
        G = Frame((-33, v, 0), (0, e, 0))
        gable = Polygon([(-7, -1.5), (7, -1.5), (7, 8.3), (0, 13.0), (-7, 8.3)])
        holes = [vault(0, 1.7, 9.0, 1.7, 9.0), vault(-3.6, 1.35, 5.4, .5, 1.5), vault(3.6, 1.35, 5.4, .5, 1.5)]
        m.relief(G, gable.difference(shapely.union_all(holes)), -.4, 0, OCHRE)
        for h in holes:
            glazed(m, G, h, sash=GATE_GREEN)
        red = [holes[0].buffer(.38).difference(holes[0]).intersection(box(-9, 8.8, 9, 14)), box(-7, 8.0, 7, 8.5), *[vault(x, 1.7, 5.4, .85, 5.2).difference(vault(x, 1.35, 5.4, .5, 1)) for x in (-3.6, 3.6)], box(-7, 4.6, 7, 4.85).difference(shapely.union_all(holes))]
        for k in range(12):                                                      # steps of brick below the slopes
            y = 8.5 + k * .38
            x = 7 * (13.0 - y) / 4.7
            red += [box(x - .75, y - .38, x, y), box(-x, y - .38, -x + .75, y)] if x > .8 else []
        m.relief(G, shapely.union_all(red).intersection(gable), 0, .06, BRICK)
        m.relief(G, shapely.union_all([box(x - .22, 5.7, x + .22, 6.5) for x in (-3.6, 3.6)] + [box(-.22, 10.6, .22, 11.4)]), .06, .16, WHITE)
        m.relief(G, Polygon([(-7.6, 7.95), (0, 13.05), (7.6, 7.95), (7.6, 8.25), (0, 13.4), (-7.6, 8.25)]), -.1, .5, GATE_GREEN)
    raised(m, -12.9, 7.0, -33, 7.0, 8.4, (12.0, 12.9), 13.6, False, 1.6, cover=LEAD)
    lean = box(-43.2, -12.2, -40, 6.1)                                            # the low building on the quay
    FR.front(m, arr(-43.2, 6.1), arr(-43.2, -12.2), dict(pitch=3.0, rows=[dict(y=1.0, high=.9, wide=2.4, fill="blind", frame=.08), dict(y=2.2, high=1.0, wide=2.4, fill="iron", frame=.08)], order=[(0, 3.7, .35, .1, "strip")], ledges=[(3.5, .2, .25)], finish=OCHRE, trim=WHITE), 4.2, -1.5, 1)
    for a, b in (((-43.2, -12.2), (-40, -12.2)), ((-40, 6.1), (-43.2, 6.1))):
        FR.front(m, arr(*a), arr(*b), dict(PLAIN, finish=OCHRE, trim=WHITE, ledges=[(3.5, .2, .25)]), 4.2, -1.5, 1)
    slab(m, lean, 4.2, LEAD)
    shed = box(-25, 10.0, -19.6, 12.8)
    for a, b in (((-25, 12.8), (-25, 10)), ((-19.6, 10), (-19.6, 12.8)), ((-19.6, 12.8), (-25, 12.8))):
        FR.front(m, arr(*a), arr(*b), dict(PLAIN, finish=OCHRE, trim=BRICK, ledges=[(3.4, .25, .2)]), 3.9, -1.5, 1)
    slab(m, shed, 3.9, LEAD)
    return whole


def skirt(m, outer, inner, low, high, finish):
    """A sloping roof between two rectangles."""
    a, b = (np.array(shapely.geometry.polygon.orient(q, 1.0).normalize().exterior.coords)[:4] for q in (outer, inner))
    for i in range(4):
        j = (i + 1) % 4
        plane(m, [(*a[i], low), (*a[j], low), (*b[j], high), (*b[i], high)], finish)


#       place, direction of u, height of its ground, ids of the houses it replaces
PLACES = {
    "issy_seminaire": (646928.26, 6858589.06, -50.7, 36.5, ("0000002204245688",)),
    "auteuil_works": (646635.0, 6860905.4, 55.7, 32.57, ("0000000245160687",)),
    "auteuil_waterworks": (646645.3, 6860956.9, 145.8, 32.17, ("0000000245160732",)),
}


def build(name, homes, survey, part=None):
    return HM.sited(PLACES[name], globals()[name], homes, survey, part)
