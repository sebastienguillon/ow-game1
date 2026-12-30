"""The churches of the 19th century in the east for bake.py: Saint-Ambroise, Notre-Dame-de-la-Croix, Saint-Joseph-des-Nations and
Saint-Jean-Baptiste de Belleville.

All four are a cross with aisles and one or two steeples at the front, so one function draws them from a list of sizes. These come from the
survey's plans and the laser scan (which misses the tips of the steeples: their heights are the published ones).
Local coordinates (m) as in churches_west.py: u from the crossing to the front, v to its left, w up.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import palaces as PA
from churches import SLATE, opening, plane, ring_of, round_top, side, tent
from churches_west import cross, flyer, tower
from notre_dame import DARK, GLASS, LEAD, STONE, UP, WOOD, Frame, disc, gable, pointed, rose, wall, window
from palaces import VERDIGRIS


def split(ring, shape):
    """The same outline with corners where it meets the edge of a shape."""
    out = [ring[0]]
    for a, b in zip(ring[:-1], ring[1:]):
        cuts = shapely.get_coordinates(LineString([a, b]).intersection(shape.boundary))
        out += sorted((c for c in cuts if min(np.hypot(*(c - a)), np.hypot(*(c - b))) > .2), key=lambda c: np.hypot(*(c - a))) + [b]
    return np.array([p for i, p in enumerate(out) if i == 0 or np.hypot(*(p - out[i - 1])) > .02])


def low_roofs(m, ring, inner, low, high, finish):
    """One roof over all the aisles: it rises from their outer walls to the walls of the nave, the choir and the transept."""
    for g in shapely.get_parts(shapely.segmentize(Polygon(ring).difference(inner), 2.5)):
        if g.geom_type != "Polygon" or g.area < 1:
            continue
        for t in shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]:
            at = shapely.points(t)
            out, up = shapely.distance(at, LineString(ring)), shapely.distance(at, inner)
            plane(m, np.column_stack([t, np.where(up < .05, high, low + (high - low) * out / np.maximum(out + up, .1))]), finish)


def light(m, F, w, high, x, y, round_, count=2, deep=.5, z=0.0):
    """A window with a round or a pointed top. Returns its hole."""
    if round_:
        return opening(m, F, z, round_top(w, high, x, y), deep)
    return window(m, F, z, w, high * .66, high, x, y, count if w > 1.6 else 1, deep, .22)


def door(m, F, w, high, x, round_, z=0.0, deep=1.0, lintel=True):
    """Arches in one another, carved ones, around two leaves of wood. Returns its hole."""
    shape = lambda k: round_top(w + k, high + k * .5, x, 0) if round_ else pointed(w + k, high * .58, high + k * .6, x, 0)
    for k, step in ((1.5, .0), (.75, -deep * .5)):
        m.relief(F, shape(k).difference(shape(k - .75)), z + step - .3, z + step + (.22 if k > 1 else 0))
    m.relief(F, shape(0), z - deep, z - deep + .02, WOOD, sides=False)
    if lintel:
        m.relief(F, shape(0).intersection(box(x - w, high * .58, x + w, high * 2)), z - deep, z - deep + .16)
        m.buds(F.at([[x + q * w * .22, high * .7] for q in (-1, 0, 1)], z - deep + .2), (w * .08, w * .08, high * .07))
    m.block(F, x - .06, x + .06, 0, high * .58, z - deep, z - deep + .1, DARK)
    for e in (-1, 1):
        for k in (.55, 1.25):
            m.lathe(F.at([x + e * (w / 2 + k * .5 + .02), 0], z - .28 + k * .2), [(.2, 0), (.2, .3), (.12, .45), (.12, high * .5), (.2, high * .55), (.24, high * .58)], 6)
    return shape(0)


def steeple(m, u, v, r, walls, tip, round_, finish, belfry, low=-1.5, bells=(2, 7.0), waist=0.0, openings=0):
    """A square tower and its pointed roof. belfry: where its high windows begin; waist: height of an eight-sided storey between the two;
    openings: how many rows of holes a carved spire has on each of its sides."""
    count, high = bells
    gap = 2 * r / (count + .6)

    def holes(k):
        out = []
        for i in range(count):
            x = (i - (count - 1) / 2) * gap
            out.append(round_top(gap * .56, high, x, belfry) if round_ else pointed(gap * .56, high * .72, high, x, belfry, 5))
        if belfry > 20:
            out += [round_top(.9, 3.0, x, belfry - 7.5) for x in (-1.1, 1.1)]
        return out

    def more(T, w, k):
        # Louvres in the windows of the bells, and pillars between them.
        for i in range(count):
            x = (i - (count - 1) / 2) * gap
            for y in np.arange(belfry + .7, belfry + high * .78, .95):
                m.block(T, x - gap * .28, x + gap * .28, y, y + .28, -.62, -.3, LEAD)
        for i in range(count + 1):
            m.lathe(T.at([(i - count / 2) * gap, belfry - .3], .1), [(.3, 0), (.18, .35), (.16, high * .68), (.34, high * .76)], 6)
        for e in (-1, 1):
            m.block(T, e * (w - .75) - .75, e * (w - .75) + .75, low, belfry * .55, 0, 1.0)
            m.strip(T, e * (w - .75) - .75, e * (w - .75) + .75, [(1.0, belfry * .55), (.3, belfry * .55 + 1.6)])
    tower(m, u, v, r, low, walls, holes, ((belfry - 9.4, .45, .3), (belfry - 1.2, .5, .35), (walls - .9, .9, .55)), .7, .3, more)
    q, eight, turn = r * np.sqrt(2), r * 1.04, np.pi / 8
    m.lathe((u, v, walls), [(q + .3, 0), (q + .1, .25), (0, .5)], 4, LEAD if finish != STONE else STONE, True, np.pi / 4)
    foot = walls + waist
    if waist:
        m.lathe((u, v, 0), [(eight, walls), (eight, foot - .6), (eight + .35, foot - .2), (eight + .35, foot)], 8, STONE, True, turn)
    # Corner turrets, and a gable with a window on every side of the spire.
    for a in (45, 135, 225, 315):
        d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) * (q - 1.05)
        m.pinnacle((u + d[0], v + d[1], walls + .2), 1.35, (tip - walls) * (.34 if waist else .3))
    for k in range(4):
        n = np.array([np.cos(k * np.pi / 2), np.sin(k * np.pi / 2), 0])
        T = Frame(np.array([u, v, 0]) + n * (eight * np.cos(turn) + .12), n)
        if waist:
            m.relief(T, round_top(1.5, waist * .72, 0, walls + .5) if round_ else pointed(1.5, waist * .5, waist * .75, 0, walls + .5, 4), 0, .06, DARK)
        w = r * .42
        m.relief(T, box(-w, foot, w, foot + 2.6).union(Polygon([(-w - .2, foot + 2.6), (w + .2, foot + 2.6), (0, foot + 2.6 + w * 2.3)])), -r * .6, .05)
        m.relief(T, pointed(w * 1.1, 1.9, 3.1, 0, foot + .4, 4), .05, .1, DARK, sides=False)
        m.buds(T.at([0, foot + 2.9 + w * 2.3], -.1), (.2, .2, .4))
    m.lathe((u, v, 0), [(eight + .1, foot), (eight - .1, foot + .35), (.14, tip - 1.2)], 8, finish, True, turn)
    for i in range(openings):
        t = .06 + .80 * i / openings
        for k in range(8):
            a = turn + (k + .5) * np.pi / 4
            out = lambda q: (eight - .1 + (.14 - eight + .1) * q) * np.cos(np.pi / 8)
            n = np.array([np.cos(a), np.sin(a), 0])
            side = np.array([-n[1], n[0], 0])
            y = lambda q: foot + .35 + (tip - 1.2 - foot - .35) * q
            step = .62 * .80 / openings
            w = out(t) * np.tan(np.pi / 8)
            p = lambda e, q: np.array([u, v, 0]) + n * (out(q) + .03) + side * e * w + UP * y(q)
            slope = n + UP * (eight / (tip - foot))
            for e in ((-.42, .42) if w > .9 else (0,)):                                          # lancets below, a round one above them
                z = .26 if w > .9 else .42
                m.quads(np.array([[p(e - z, t), p(e + z, t), p(e + z, t + step * .62), p(e - z, t + step * .62)], [p(e - z, t + step * .62), p(e + z, t + step * .62), p(e, t + step), p(e, t + step)]]), np.array([slope, slope]) / np.linalg.norm(slope), DARK)
    if finish == STONE:
        # The edges of the stone spires carry leaves.
        for a in turn + np.arange(8) * np.pi / 4:
            d = np.array([np.cos(a), np.sin(a), 0])
            m.buds_along(np.array([u, v, foot + 1.2]) + d * (eight - .15), np.array([u, v, tip - 2.0]) + d * .15, 1.5, (.17, .17, .26))
    m.lathe((u, v, tip - 1.6), [(.24, 0), (.36, .3), (.12, .6), (.05, .8), (.04, 3.0), (0, 3.05)], 6, LEAD)
    m.block(Frame((u, v, 0), (1, 0, 0)), -.5, .5, tip + .5, tip + .6, -.05, .05, LEAD)


def end_of_arm(m, far, s, t, high, ridge, round_, low):
    """The gable of the transept: a rose over three windows."""
    F = Frame((0, far, 0), (0, s, 0))
    r = min(t * .5, 2.9)
    y = high - r - .4
    eye = disc(0, y, r, 8)
    m.relief(F, eye, -.6, -.58, GLASS, sides=False)
    m.relief(F, eye.difference(rose(0, y, r * .98, 8)), -.58, -.32)
    m.relief(F, disc(0, y, r + .35, 8).difference(eye), 0, .22)
    sill, tall = low * .62, y - r - 1.4 - low * .62
    holes = [eye] + ([light(m, F, 1.35, tall, x, sill, round_, 1) for x in (-2.1, 0, 2.1)] if tall > 1.8 else [])
    holes.append(door(m, F, 1.9, min(low * .5, 4.4), 0, round_, 0, .7, False))
    wall(m, F, 0, box(-t, -1.5, t, high).union(Polygon([(-t, high), (t, high), (0, ridge + .3)])), holes, .6)
    gable(m, F, 0, high, t + .3, ridge - high + .9, .3, .4, .5, .8, .7)
    m.ledge(F, -t, t, high - .1, .5, 0, .35)
    m.ledge(F, -t, t, low * .55, .4, 0, .25)
    for e in (-1, 1):
        m.block(F, e * (t - .5) - .65, e * (t - .5) + .65, -1.5, high - 1.5, -.3, .95)
        m.pinnacle(F.at([e * (t - .5), high - 1.7], .3), 1.25, 5.4)


def parish(m, plans, h, back, front, arm, low, roof, high, ridge, towers, round_=True, finish=STONE, cover=SLATE, aisles=(2.0, 4.6, 2.6),
           lights_=(1.7, 5.0), pitch=5.0, body=None, sacristy=None, flyers=True, doors=(3.0, 6.4), eye=2.8, nave=SLATE):
    """h: half width of the nave; back, front: where its round end begins, and the front; arm: half width of the transept and its ends (inside the nave if there is none);
    low, roof: walls of the aisles, and how high their roofs reach; high, ridge: the same for the nave;
    towers: arguments of steeple(); aisles: width, height and sill of their windows; lights_: width and height of those above;
    body: a box in which the plan counts as the church with its aisles; sacristy: [(box, height of its walls, of its ridge)] behind it; nave: what covers its roof."""
    t, v0, v1 = arm
    plan = shapely.union_all(list(plans.values())).buffer(.4, join_style="mitre").buffer(-.35, join_style="mitre")
    whole = plan.intersection(body or box(-200, -60, 60, 60)).intersection(box(-200, -60, front - .05, 60))
    # The towers stand on their own ground.
    whole = whole.difference(shapely.union_all([box(u - r + .15, v - r + .15, u + r - .15, v + r - .15) for u, v, r, *_ in towers]))
    ring = ring_of(max(shapely.get_parts(whole.buffer(-.3).buffer(.3, join_style="mitre")), key=lambda q: q.area), 1.1)
    hits = [box(u - r, v - r, u + r, v + r).buffer(.05) for u, v, r, *_ in towers]
    ring = split(ring, shapely.union_all(hits))
    inside = lambda p: any(g.contains(Point(p)) for g in hits)
    ends = lambda p: v1 > h and abs(p[0]) < t + .1 and (p[1] < v0 + 1.6 or p[1] > v1 - 1.6)
    at_front = lambda p: p[0] > front - .9
    outer = dict(top=low, pitch=pitch, win=(aisles[0], aisles[1] * .66, aisles[1]), sill=aisles[2], arched=round_, butt=(.8, .8, low - .7, 0 if round_ else 3.4),
        ledges=((1.2, .3, .2), (low - .5, .5, .35)))
    upper = dict(top=high, pitch=pitch, low=low - .6, win=(lights_[0], lights_[1] * .66, lights_[1]), sill=high - lights_[1] - 1.3, arched=round_, butt=(.6, .3, high - 1.2, 0),
        ledges=((high - .6, .6, .4),))
    cross(m, ring, h, back, front, arm, outer, roof, upper, ridge, lambda p: at_front(p) or ends(p) or inside(p), 7 if round_ else 5, finish=nave, aisles=False)
    low_roofs(m, ring, shapely.union_all([box(back, -h, front, h), Point(back, 0).buffer(h, quad_segs=6), box(-t, v0, t, v1)]), low, roof, cover)
    for s, far in ((-1, v0), (1, v1)):
        if v1 > h:
            end_of_arm(m, far, s, t, high, ridge, round_, low)
        if flyers:
            # Low walls over the roofs of the aisles, from the piers to the nave.
            for a, b in ((t + pitch, front - 5), (back, -t - pitch * .8)):
                n = max(int(round((b - a) / pitch)), 1)
                for u in np.linspace(a, b, n + 1):
                    if not any(abs(u - q[0]) < q[2] + .6 and s * q[1] > 0 for q in towers):
                        flyer(m, (u, 0), (0, s), h, h + 5.2, roof + 2.6, roof + .1, low + .2, .26, 0)
    # The front: a door with a rose above it, a smaller door before each aisle.
    F = Frame((front, 0, 0), (1, 0, 0))
    broad = [min(max((abs(v) for u, v in ring if u > front - 3 and v * s > 0), default=h), 30) for s in (-1, 1)]
    middle = [q for q in towers if abs(q[1]) < 1.5]
    if not middle:
        w = min([h, *(abs(q[1]) - q[2] for q in towers if q[0] + q[2] > front - 2)])
        holes = [door(m, F, *doors, 0, round_, 0, 1.1)]
        y = high - eye - 1.0
        q = disc(0, y, eye, 10)
        m.relief(F, q, -.62, -.6, GLASS, sides=False)
        m.relief(F, q.difference(rose(0, y, eye * .98, 10)), -.6, -.32)
        m.relief(F, disc(0, y, eye + .4, 10).difference(q), 0, .25)
        holes.append(q)
        n = int(w * 2 / 1.7)
        sill = doors[1] + 1.9
        if y - eye - sill > 2.4:
            holes += [light(m, F, .95, y - eye - sill - .8, (i - (n - 1) / 2) * 1.6, sill, round_, 1) for i in range(n)]
        wall(m, F, 0, box(-w, -1.5, w, high).union(Polygon([(-w, high), (w, high), (0, ridge + .3)])), holes, .6)
        gable(m, F, 0, high, w + .2, ridge - high + 1.0, .3, .4, .55, .8, .8)
        for y in (doors[1] + 1.2, high - .1):
            m.ledge(F, -w, w, y, .5, 0, .35)
        for e in (-1, 1):
            if w > h - .5:
                m.block(F, e * w - .7, e * w + .7, -1.5, high - 1.0, -.3, .9)
                m.pinnacle(F.at([e * w, high - 1.2], .3), 1.3, 6.0)
        m.block(F, -.09, .09, ridge + .8, ridge + 3.0, -.1, .1)
        m.block(F, -.65, .65, ridge + 2.0, ridge + 2.2, -.1, .1)
    else:
        w = middle[0][2]
    for s, wide in zip((-1, 1), broad):
        x0, x1 = sorted((s * w, s * wide))
        if x1 - x0 < 2.5 or any(q[0] + q[2] > front - 2 and abs(q[1]) > 1.5 for q in towers):
            continue
        x = (x0 + x1) / 2
        holes = [door(m, F, 2.0, min(4.6, low * .5), x, round_, 0, .7), light(m, F, 1.7, min(low * .34, 4.6), x, low * .58, round_)]
        wall(m, F, 0, box(x0, -1.5, x1, low), holes, .6)
        top = roof + 1.2 if s * v0 < 0 else roof + 1.2
        m.relief(F, Polygon([(x0, low), (x1, low), (x0 if s > 0 else x1, top)]), -.5, 0)
        m.ledge(F, x0, x1, low - .5, .5, 0, .35)
        m.ledge(F, x0, x1, low * .52, .4, 0, .25)
        m.block(F, s * wide - s * .6 - .6, s * wide - s * .6 + .6, -1.5, low - .3, -.3, .9)
        m.pinnacle(F.at([s * wide - s * .6, low - .5], .2), 1.1, 5.0)
    for q in towers:
        steeple(m, *q[:5], round_, finish, *q[5:])
        if q[0] + q[2] > front - 2:
            T = Frame((q[0] + q[2], q[1], 0), (1, 0, 0))
            first = q is middle[0] if middle else False
            size = doors if first else (2.2, min(5.2, low * .6))
            k = door(m, T, *size, 0, round_, 1.05 if first else .35, 1.0)
            m.relief(T, k.buffer(1.3, join_style="mitre").intersection(box(-9, -1.5, 9, 40)).difference(k), -.2, 1.05 if first else .35)
            if first:
                gable(m, T, 0, doors[1] + .4, doors[0] * .5 + 1.5, doors[0] * .5 + 2.6, 1.1, .8, .5, .7)
                y = doors[1] + doors[0] * .5 + 6.4
                m.relief(T, disc(0, y, eye, 10), 0, .04, GLASS, sides=False)
                m.relief(T, disc(0, y, eye + .4, 10).difference(rose(0, y, eye * .98, 10)), 0, .22)
    for where, walls, top in sacristy or ():
        part = plan.intersection(where)
        if part.is_empty:
            continue
        part = max(shapely.get_parts(part), key=lambda q: q.area)
        r = ring_of(part, 1.0)
        for a, b in zip(r[:-1], r[1:]):
            side(m, a, b, walls, 4.2, win=(1.2, 1.8, 2.8), sill=1.6, arched=round_, ledges=((walls - .4, .4, .3),))
        x0, y0, x1, y1 = part.bounds
        PA.LV.roof(m, part, [(min(x1 - x0, y1 - y0) / 2, top)], walls)
    return plan


def ambroise(m, plans):
    """Ballu's church of 1868 on Boulevard Voltaire, white, with two stone spires beside the front."""
    return parish(m, plans, 6.2, -31.0, 48.2, (6.0, -17.6, 18.8), 10.6, 13.2, 20.6, 27.4,
        [(38.2, -14.6, 4.0, 37.0, 67.0, 25.0), (38.0, 15.0, 4.0, 37.0, 67.0, 25.0)], doors=(3.6, 6.6))


def croix(m, plans):
    """Notre-Dame-de-la-Croix, 1880: long and tall over the stairs of Ménilmontant, with a single steeple of 78 m."""
    out = parish(m, plans, 6.1, -18.5, 50.8, (6.4, -19.4, 19.6), 13.4, 15.4, 24.6, 30.6,
        [(45.6, 0.0, 5.3, 38.5, 78.0, 27.5, -1.5, (2, 8.4), 5.0)], cover=VERDIGRIS, finish=SLATE, aisles=(2.2, 6.4, 3.4), lights_=(1.9, 5.6),
        body=box(-34.0, -40, 60, 40), doors=(3.8, 7.4), eye=2.7)
    # The chapel of the Virgin behind the choir, as tall as a church of its own.
    ring = [(-34, -6.1), (-41.3, -6.1), *[(-41.3 + 6.1 * np.cos(a), 6.1 * np.sin(a)) for a in np.radians(np.linspace(270, 90, 8))], (-34, 6.1)]
    for a, b in zip(ring[1:], ring[:-1]):
        side(m, a, b, 17.4, 4.6, win=(1.9, 4.0, 6.0), sill=8.0, arched=True, butt=(.8, .8, 16.0, 0), ledges=((16.8, .6, .4), (7.0, .4, .25)))
    tent(m, (-41.3, 0), (-24.5, 0), 6.5, 17.5, 19.6, VERDIGRIS)
    for a, b in zip(ring[1:-2], ring[2:-1]):
        PA.LV.plane(m, [(*a, 17.5), (*b, 17.5), (-41.3, 0, 19.6)], VERDIGRIS)
    return out


def belleville(m, plans):
    """Saint-Jean-Baptiste, 1859, by Lassus, who restored Notre-Dame: a small cathedral of the 13th century with two spires."""
    return parish(m, plans, 5.0, -12.8, 32.6, (5.3, -13.6, 13.8), 8.8, 10.8, 19.4, 26.2,
        [(29.9, -7.5, 3.9, 32.0, 57.0, 21.5, -1.5, (2, 7.2)), (29.9, 7.4, 3.9, 32.0, 57.0, 21.5, -1.5, (2, 7.2))], round_=False, aisles=(2.4, 4.0, 2.6), lights_=(2.3, 5.4),
        body=box(-26.4, -40, 60, 40), sacristy=[(box(-37, -15, -26.4, 15), 7.6, 11.0)], doors=(3.0, 6.0), eye=2.4)


def joseph(m, plans):
    """Saint-Joseph-des-Nations, 1874, by Ballu: a tower over the door on Rue Saint-Maur."""
    return parish(m, plans, 5.3, -29.2, 43.0, (5.6, -16.6, 15.8), 7.8, 9.4, 15.2, 21.0,
        [(39.2, 0.2, 4.1, 27.5, 56.0, 18.6, -1.5, (2, 6.2))], finish=SLATE, aisles=(1.7, 3.4, 2.2), lights_=(1.6, 3.8), pitch=5.1,
        body=box(-34.0, -40, 60, 40), sacristy=[(box(-50, -20, -34.0, 20), 7.0, 10.4)], doors=(2.8, 5.4), eye=1.9)


#        the crossing (Lambert 93), direction of u (degrees from the east), level of its ground (m above the sea), its ground plans in the survey
PLACES = {
    "ambroise": (654229.59, 6862549.37, -144.6, 38.8, tuple("0000000240757%d" % k for k in (199, 200, 201, 202, 203, 204, 205))),
    "croix": (655072.23, 6863352.08, -158.8, 63.5, ("0000000240763581", "0000000240763582", "0000000240763583", "0000000240763584", "0000000240763585", "0000000253251798", "0000000253251814", "0000000290021613")),
    "belleville": (655209.12, 6864131.71, -85.7, 98.4, ("0000000240770812", "0000000253252178", "0000000253252179", "0000000253252188", "0000000253252195")),
    "joseph": (654035.90, 6863398.53, 33.7, 47.1, ("0000000240755306", "0000000240758852"))}


def build(name, homes, survey, part=0):
    return PA.placed(PLACES[name], globals()[name], homes, survey, part)
