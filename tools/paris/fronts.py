"""Fronts of buildings from a few lines of numbers, for the landmark scripts: storeys of windows, orders of columns, ledges, rough stone, bricks,
niches with statues, balconies, dormers, chimneys, and the walls and roofs around a ground plan.

A front is a dict (see `front` for what may be in it). All lengths in metres, heights above the ground of the building. x runs along the wall, seen from outside
from left to right, with 0 in its middle.
"""
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, box

import figures
import louvre as LV
from churches import SLATE, between, column, pediment, plane, round_top
from louvre import PAINT
from notre_dame import DARK, GLASS, IRON, LEAD, STONE, UP, WOOD, Frame, disc, wall


NEON, GLOW, CREAM = 42, 43, 44         # tubes of red light, panes that shine yellow at night, and pale yellow plaster


def segment(w, high, rise, x, y, n=6):
    """A window with a flat curved top."""
    a = np.linspace(1, -1, n + 1)
    return Polygon([(x - w / 2, y), (x + w / 2, y), *[(x + w / 2 * q, y + high - rise * q * q) for q in a]])


def shape_of(w, high, top, x, y):
    if top == "arch":
        return round_top(w, high, x, y, 5)
    if top == "seg":
        return segment(w, high, w * .16, x, y)
    if top == "eye":
        return shapely.affinity.scale(Point(x, y + high / 2).buffer(1, quad_segs=4), w / 2, high / 2)
    if top == "point":
        from notre_dame import pointed
        return pointed(w, high - w * .8, high, x, y, 5)
    return box(x - w / 2, y, x + w / 2, y + high)


def flat_quads(m, F, boxes, z, finish):
    """Rectangles that lie flat on the board: for bars and frames."""
    if len(boxes):
        q = np.array([[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in boxes], float)
        m.quads(F.at(q, np.full(q.shape[:2], z)), np.tile(F.n, (len(q), 1)), finish)


def filling(m, F, hole, x, y, w, high, kind, z, deep, bars=PAINT, glass=GLASS):
    """What closes an opening, `deep` behind the wall."""
    back = z - deep
    if kind == "open":                              # one looks into the dark
        m.relief(F, hole, back - .6, back - .58, DARK, sides=False)
        m.relief(F, hole.buffer(.03, join_style="mitre").difference(hole), back - .6, z - .3, STONE, front=False)              # and nowhere past it
        return
    if kind in ("blind", "niche"):
        m.relief(F, hole, back, back + .02, STONE, sides=False)
        return
    if kind in ("door", "gate"):
        m.relief(F, hole, back - .02, back, WOOD if kind == "door" else IRON, sides=False)
        q = []
        for e in (-1, 1):
            c = x + e * w * .25
            for y0, y1 in ((.06, .30), (.34, .62), (.66, .82)):
                q += [(c - w * .19, y + high * y0, c + w * .19, y + high * y1)]
        shapes = shapely.union_all([box(*b) for b in q]).intersection(hole.buffer(-.1))
        m.relief(F, shapes, back, back + .05, WOOD if kind == "door" else IRON)
        flat_quads(m, F, [(x - .03, y, x + .03, y + high * .9)], back + .012, DARK)
        return
    m.relief(F, hole, back - .02, back, glass, sides=False)
    b, d = [], .055
    if kind == "cross":                              # bars of stone
        q = shapely.union_all([box(x - .11, y, x + .11, y + high), box(x - w / 2, y + high * .62, x + w / 2, y + high * .62 + .2)]).intersection(hole)
        m.relief(F, q, back, back + min(deep * .7, .3))
        b = [(x + e * w * .25 - .025, y, x + e * w * .25 + .025, y + high) for e in (-1, 1)] + [(x - w / 2, y + high * k - .02, x + w / 2, y + high * k + .02) for k in (.2, .4, .8)]
    elif kind in ("win", "fine"):                    # two leaves, and panes in them
        n = max(int(round(high / (.62 if kind == "fine" else .95))), 2)
        b = [(x + e * w / 2 - d, y, x + e * w / 2 + d, y + high) for e in (-1, 1)] + [(x - d, y, x + d, y + high)]
        b += [(x - w / 2, y + k * high / n - .025, x + w / 2, y + k * high / n + .025) for k in range(1, n)] + [(x - w / 2, y, x + w / 2, y + .14)]
    elif kind == "iron":                             # large panes in thin iron: shops, halls, studios
        n, k_ = max(int(round(w / 1.1)), 1), max(int(round(high / 1.5)), 1)
        b = [(x - w / 2 + k * w / n - .03, y, x - w / 2 + k * w / n + .03, y + high) for k in range(n + 1)] + [(x - w / 2, y + k * high / k_ - .03, x + w / 2, y + k * high / k_ + .03) for k in range(k_ + 1)]
        bars = IRON
    elif kind == "shop":
        b = [(x - w / 2, y, x + w / 2, y + .45), (x - w / 2, y + high * .8, x + w / 2, y + high * .8 + .07), (x - .035, y, x + .035, y + high)]
        bars = IRON
    if hole.area < w * high * .97 and b:             # under an arch bars stop at the edge
        got = shapely.intersection([box(*q) for q in b], hole)
        b = [g.bounds for g in got if not g.is_empty and g.area > .002]
    flat_quads(m, F, b, back + .03, bars)


def crown(m, F, kind, x, y, w, z=0.0, finish=STONE):
    """What stands above a window: "flat" a shelf, "gable", "round" a curved gable, "key" a keystone, "mask" a carved one, "wreath" carving."""
    if kind == "key":
        m.relief(F, Polygon([(x - .13, y - .45), (x + .13, y - .45), (x + .2, y + .12), (x - .2, y + .12)]), z, z + .16, finish)
        return
    if kind == "mask":
        m.buds(F.at([x, y - .05], z + .1), (.24, .22, .34), finish)
        return
    if kind == "wreath":
        m.buds(F.at([[x - w * .3, y + .28], [x, y + .36], [x + w * .3, y + .28]], z + .06), (.32, .16, .24), finish)
        return
    LV.head(m, F, kind, x, y, w, z)


def railing(m, F, x0, x1, y, high=.95, z=.0, out=.35, ends=True, slab=True, finish=IRON):
    """A balcony: thin iron bars on a slab of stone. Seen from both sides."""
    if slab:
        m.block(F, x0 - .06, x1 + .06, y - .18, y, z, z + out + .08)
        for x in (x0 + .12, x1 - .12) if x1 - x0 < 6 else np.linspace(x0 + .2, x1 - .2, int((x1 - x0) / 3.2) + 1):
            m.relief(F, Polygon([(x - .1, y - .62), (x + .1, y - .62), (x + .1, y - .18), (x - .1, y - .18)]), z, z + out * .7)
    k = max(int((x1 - x0) / .17), 2)
    x = np.linspace(x0, x1, k + 1)
    b = [(q - .014, y, q + .014, y + high) for q in x] + [(x0, y + high - .05, x1, y + high), (x0, y + .08, x1, y + .12), (x0, y + high * .72, x1, y + high * .72 + .03)]
    q = np.array([[(a, b_), (c, b_), (c, d), (a, d)] for a, b_, c, d in b], float)
    p = F.at(q, np.full(q.shape[:2], z + out))
    m.quads(p, np.tile(F.n, (len(q), 1)), finish)
    m.quads(p[:, ::-1], np.tile(-F.n, (len(q), 1)), finish)
    if ends and out > .15:
        for e in (x0, x1):
            G = F.cut(e)
            c = np.array([[(0, y + high - .05), (out, y + high - .05), (out, y + high), (0, y + high)], *([(t, y), (t + .028, y), (t + .028, y + high), (t, y + high)] for t in np.arange(.08, out - .05, .16))])
            c = c + [z, 0]
            p = G.at(c, np.zeros(c.shape[:2]))
            m.quads(p, np.tile(G.n, (len(c), 1)), finish)
            m.quads(p[:, ::-1], np.tile(-G.n, (len(c), 1)), finish)


def niche(m, F, x, y, w, high, z=0.0, luck=0, canopy=True, finish=STONE, body=True):
    """A statue before a shallow niche, on a bracket. Returns the hole."""
    hole = round_top(w, high, x, y, 4)
    m.relief(F, hole, z - .42, z - .4, finish, sides=False)
    m.relief(F, hole.buffer(.12).difference(hole).intersection(box(x - w, y, x + w, y + high + 1)), z, z + .1, finish)
    m.lathe(F.at([x, y - .75], z - .02), [(.05, 0), (.22, .25), (.30, .5), (.42, .62), (.42, .78)], 8, finish)
    if body:
        figure(m, F, x, y + .03, z - .02, high * .82, luck=luck)
    if canopy:
        m.ledge(F, x - w * .62, x + w * .62, y + high + .1, .22, z, .26, finish)
    return hole


def figure(m, F, x, y, z, high, kind="robe", finish=STONE, luck=0, whole=False, **more):
    """A statue that stands (or sits) at x, y, z on a board and looks out of it: a name from sculptures.py or a kind from figures.py. `whole` for those one walks up to."""
    figures.put(m, F, figures.one(kind, luck), x, y, z, high, finish, flip=more.pop("flip", luck % 3 == 1 and kind in figures.KINDS), version="whole" if whole else "light", **more)


# --- One front --------------------------------------------------------------------------------------------------------------------------

def front(m, a, b, s, top, low=-1.5, luck=0, gates=(), z=0.0, bays=None, skip=()):
    """A wall from a to b, seen from its right side. Returns its board, its length and the middles of its bays. s, the kind of front, may have:
      pitch    how wide a bay is, or `bays`, how many
      rows     storeys of openings: dict(y, high, wide, top="flat"|"arch"|"seg"|"eye"|"point", fill="win"|"fine"|"cross"|"iron"|"shop"|"door"|"open"|"blind", crown=…, frame=.18, sill=True,
               rail=0|1 (a balcony for each window)|2 (one all along), shutters=a finish, every=1, start=0, only=[bays], deep=.36, twin=False)
      between  what stands between the bays: dict(kind="niche"|"disc"|"panel"|"statue", y, high, wide, ends=False)
      order    pillars between the bays: (from, to, width, how far out, kind): "flat", "two", "round" (columns), "rounds" (two), "strip" (no capital), "rough" (blocks)
      ledges   (height, thickness, how far out)
      rough    courses of rough stone: (from, to, height of a course)
      quoins   how wide the stones at both ends of the wall are: with bricks between them
      chains   a frame of stone around each window, from ledge to ledge
      finish, trim   what the wall and what its frames are made of
      rail     a balustrade on top: its height
      dormers  one or several, `inner` leaves out both ends: dict(kind="stone"|"round"|"zinc"|"tall"|"eye"|"armour", y, wide, high, every=1, start=0, z=-.15)
    gates: (x, width, height, fill) of doors, which take the place of whatever would touch them. skip: numbers of bays without openings."""
    F, l = between(a, b)
    if l < .25:
        return F, l, []
    if z:
        F = F.moved(z=z)
    finish, trim = s.get("finish", STONE), s.get("trim", STONE)
    pitch = s.get("pitch", 4.0)
    n = bays if bays is not None else s.get("bays") or (int(round(l / pitch)) if l > pitch * .62 else 0)
    step = l / max(n, 1)
    xs = [-l / 2 + (i + .5) * step for i in range(n)]
    holes, ways = [], []
    for x, w, high, fill in gates:
        q = round_top(w, high, x, low, 8) if high > w else box(x - w / 2, low, x + w / 2, high)
        ways.append(q)
        if fill != "open":
            filling(m, F, q.intersection(box(x - w, 0, x + w, high + 1)), x, 0, w, high, fill, 0, .55)
        m.relief(F, q.buffer(.38, join_style="mitre").difference(q).intersection(box(x - w, 0, x + w, high + 1)), 0, .14, trim)
        crown(m, F, "key", x, high + .3, w, 0, trim)
    holes += ways
    stop = shapely.union_all(ways).buffer(.45) if ways else None
    free = lambda q: stop is None or not stop.intersects(q)
    ledges = [q for q in s.get("ledges", ()) if q[0] + q[1] <= top + .35]
    levels = sorted([low, *(y + t for y, t, _ in ledges), top])
    chains = []
    for k, r in enumerate(s.get("rows", ())):
        y, high, wide = r["y"], r["high"], r["wide"]
        if y + high > top - .3 or y + high < low:
            continue
        kind = r.get("top", "flat")
        for i, x in enumerate(xs):
            if i in skip or (i - r.get("start", 0)) % r.get("every", 1) or "only" in r and i not in r["only"] and i - n not in r["only"]:
                continue
            w = min(wide, step - .5)
            if w < .5:
                continue
            for q in ((x - w * .62, x + w * .62) if r.get("twin") else (x,)):
                hole = shape_of(w, high, kind, q, y)
                if not free(hole):
                    continue
                holes.append(hole)
                filling(m, F, hole, q, y, w, high, r.get("fill", "win"), 0, r.get("deep", .36), r.get("bars", PAINT))
                e = r.get("frame", .18)
                if e:
                    ring = hole.buffer(e, join_style="mitre").difference(hole).intersection(box(q - w * 2, y if kind != "eye" else y - 1, q + w * 2, y + high + 2))
                    m.relief(F, ring, 0, .07, trim)
                if r.get("sill", True) and kind != "eye" and r.get("fill") not in ("door", "open") and y > .5:
                    m.block(F, q - w / 2 - .22, q + w / 2 + .22, y - .2, y, 0, .18, trim)
                if r.get("shutters") is not None:                # two leaves, folded back against the wall
                    flat_quads(m, F, [(q - w * 1.0 - .06, y, q - w * .5 - .06, y + high), (q + w * .5 + .06, y, q + w * 1.0 + .06, y + high)], .05, r["shutters"])
                c = r.get("crown")
                if c:
                    crown(m, F, ("gable", "round")[(i + luck) % 2] if c == "both" else c, q, y + high + (.2 if c in ("flat", "gable", "round", "both") else 0), w, 0, trim)
                if r.get("rail") == 1:
                    railing(m, F, q - w / 2 - .15, q + w / 2 + .15, y, .95, 0, r.get("out", .3))
                if s.get("chains"):
                    lo, hi = max(v for v in levels if v <= y + .01), min(v for v in levels if v >= y + high - .01)
                    chains.append(box(q - w / 2 - s["chains"], max(lo, low), q + w / 2 + s["chains"], hi))
        if r.get("rail") == 2 and n:
            railing(m, F, -l / 2 + .1, l / 2 - .1, y - .02, .95, 0, r.get("out", .7))
    for r in s.get("between", ()):
        for i in range(0 if r.get("ends") else 1, n + 1 if r.get("ends") else n):
            x = min(max(-l / 2 + i * step, -l / 2 + r["wide"]), l / 2 - r["wide"])
            y, high, w = r["y"], r["high"], r["wide"]
            if y + high > top - .2 or not free(box(x - w / 2, y, x + w / 2, y + high)):
                continue
            if r["kind"] == "niche":
                holes.append(niche(m, F, x, y, w, high, 0, i + luck, r.get("canopy", True), trim))
            elif r["kind"] == "statue":
                m.block(F, x - .4, x + .4, y - .5, y, 0, .75, trim)
                figure(m, F, x, y, .38, high, luck=i + luck)
            elif r["kind"] == "disc":
                q = disc(x, y + high / 2, w / 2, 4)
                m.relief(F, q.difference(disc(x, y + high / 2, w * .36, 4)), 0, .12, trim)
                m.buds(F.at([x, y + high / 2], .04), (w * .24, w * .24, w * .3), trim)
            else:
                q = box(x - w / 2, y, x + w / 2, y + high)
                m.relief(F, q.difference(q.buffer(-.09)), 0, .07, trim)
    solid = box(-l / 2 - .02, low, l / 2 + .02, top)
    cut = shapely.union_all(holes) if holes else None
    bare = solid.difference(cut) if cut is not None else solid
    if finish != trim and (s.get("quoins") or chains):
        stones = list(chains)
        if s.get("quoins") and l > 2.2:
            for k, y in enumerate(np.arange(max(low, -1.5), top, .42)):
                w = s["quoins"] * (1 if k % 2 else .62)
                stones += [box(-l / 2, y, -l / 2 + w, y + .42), box(l / 2 - w, y, l / 2, y + .42)]
        base = [box(-l / 2 - .1, low, l / 2 + .1, s["base"])] if s.get("base") else []
        stones = shapely.union_all([*stones, *base]).intersection(bare)
        m.relief(F, stones, -.36, .04, trim)
        m.relief(F, bare.difference(stones), -.36, 0, finish)
    else:
        m.relief(F, bare, -.36, 0, finish)
    for y0, y1, h in s.get("rough", ()):
        rows_ = [box(-l / 2, y + .03, l / 2, min(y + h, y1) - .03) for y in np.arange(y0, y1 - .2, h)]
        for q in shapely.intersection(rows_, bare):
            m.relief(F, q, 0, .06, trim)
    for y0, y1, w, out, kind in s.get("order", ()):
        if y1 > top + .05 or y1 < low + 1:
            continue
        for i in range(n + 1 if n else 0):
            x = min(max(-l / 2 + i * step, -l / 2 + w / 2), l / 2 - w / 2)
            two = kind in ("two", "rounds") and 0 < i < n
            for q in ((x - w * .8, x + w * .8) if two else (x,)):
                if not free(box(q - w / 2, y0, q + w / 2, y1)):
                    continue
                if kind in ("round", "rounds"):
                    m.block(F, q - w * .75, q + w * .75, y0, y0 + w * .5, 0, out + w * .75, trim)
                    column(m, F.at([q, y0 + w * .5], out), w / 2, y1 - y0 - w * .5, trim)
                elif kind == "strip":
                    m.block(F, q - w / 2, q + w / 2, y0, y1, 0, out, trim)
                elif kind == "rough":
                    for k, y in enumerate(np.arange(y0, y1 - .15, .5)):
                        e = w / 2 if k % 2 else w * .36
                        m.block(F, max(q - e, -l / 2), min(q + e, l / 2), y, min(y + .46, y1), 0, out, trim)
                else:
                    LV.pilaster(m, F, q, w, y0, y1, out)
        if kind in ("round", "rounds") and n:        # their beam
            m.block(F, -l / 2 - .05, l / 2 + .05, y1, y1 + w * .7, 0, out + w * .55, trim)
    for y, thick, out in ledges:
        line = LineString([(-l / 2 - out * .4, y + thick / 2), (l / 2 + out * .4, y + thick / 2)])
        for q in shapely.get_parts(line.difference(stop) if stop is not None else line):
            m.ledge(F, q.bounds[0], q.bounds[2], y, thick, 0, out, trim)
    if s.get("rail"):
        LV.balustrade(m, F, -l / 2, l / 2, top, s["rail"], -.05, step if n else 4.0)
    if s.get("dormers") and n:
        kinds = s["dormers"] if isinstance(s["dormers"], (list, tuple)) else (s["dormers"],)
        for r, i, x in ((r, i, x) for r in kinds for i, x in enumerate(xs)):
            if r.get("inner") and not 0 < i < n - 1:             # two of them would meet at the corner of the roof
                continue
            if not (i - r.get("start", 0)) % r.get("every", 1) and ("only" not in r or i in r["only"] or i - n in r["only"]):
                dormer(m, F, x, top + r.get("y", .2), r.get("wide", 1.1), r.get("high", 1.9), r.get("kind", "stone"), r.get("z", -.15), i + luck, trim)
    return F, l, xs


def dormer(m, F, x, y, w=1.1, high=1.9, kind="stone", z=-.15, luck=0, finish=STONE, deep=3.2):
    """A window on the roof. "stone" with a gable, "round" with a curved one, "tall" of the Renaissance with niches and scrolls, "zinc" plain, "eye" round,
    "armour" as at the Invalides."""
    if kind == "armour":                             # a round window that looks out of a suit of armour, with flags on both sides
        body = Polygon([(x - w * .75, y - .3), (x + w * .75, y - .3), (x + w * .95, y + high * .35), (x + w * .62, y + high * .9), (x + w * .3, y + high), (x - w * .3, y + high), (x - w * .62, y + high * .9), (x - w * .95, y + high * .35)])
        hole = shape_of(w, w * 1.3, "eye", x, y + .15)
        m.relief(F, body, z - 2.2, z, finish)
        m.relief(F, hole, z, z + .02, GLASS, sides=False)
        m.relief(F, hole.buffer(.14).difference(hole), z, z + .12, finish)
        m.buds(F.at([[x, y + high + .28], [x, y + high + .75], [x - w * .8, y + .35], [x + w * .8, y + .35], [x - w * .72, y + high * .72], [x + w * .72, y + high * .72]], z - .1),
            np.array([[.26, .26, .36], [.1, .3, .22], [.34, .25, .4], [.34, .25, .4], [.3, .24, .3], [.3, .24, .3]]), finish)
        return
    e = {"stone": .32, "round": .32, "tall": .55, "zinc": .16, "eye": .3}[kind]
    skin = LEAD if kind in ("zinc", "eye") else finish
    if kind == "eye":
        ring = disc(x, y + w * .7, w / 2 + e, 5)
        m.relief(F, ring, z - deep, z, skin)
        m.relief(F, disc(x, y + w * .7, w / 2, 5), z, z + .02, GLASS, sides=False)
        m.relief(F, ring.difference(disc(x, y + w * .7, w / 2, 5)), z, z + .12, skin)
        return
    body = high + (.35 if kind != "zinc" else .15)
    m.relief(F, box(x - w / 2 - e, y - .4, x + w / 2 + e, y + body), z - deep, z, skin)
    hole = shape_of(w, high, "arch" if kind in ("round", "tall") else "flat", x, y)
    m.relief(F, hole, z, z + .02, GLASS, sides=False)
    flat_quads(m, F, [(x - .04, y, x + .04, y + high - .02), *((x - w / 2, y + high * k - .025, x + w / 2, y + high * k + .025) for k in (.33, .66))], z + .03, PAINT)
    m.relief(F, hole.buffer(.12, join_style="mitre").difference(hole).intersection(box(x - w, y, x + w, y + high + 1)), z, z + .09, skin)
    half = w / 2 + e + .14
    if kind == "zinc":
        m.relief(F, box(x - half, y + body, x + half, y + body + .16), z - deep, z + .16, LEAD)
        return
    if kind == "round":
        q = np.linspace(-1, 1, 9)
        t = Polygon([(x + half * k, y + body + .18 + half * .55 * (1 - k * k)) for k in q])
    else:
        t = Polygon([(x - half, y + body + .18), (x + half, y + body + .18), (x, y + body + .18 + half * .8)])
    m.block(F, x - half, x + half, y + body, y + body + .2, z - deep, z + .2, finish)
    m.relief(F, t, z - deep, z + .05, finish)
    m.relief(F, t.difference(t.buffer(-.13, join_style="mitre")), z + .05, z + .22, finish)
    if kind == "tall":
        for k in (-1, 1):
            m.lathe(F.at([x + k * (w / 2 + .3), y], z + .16), [(.13, 0), (.10, .15), (.09, high - .1), (.15, high + .15)], 6, finish)
            m.lathe(F.at([x + k * half * .92, y + body + .2], z - .1), [(.13, 0), (.13, .3), (.2, .35), (.02, 1.1)], 6, finish)
        top = y + body + .18 + half * .8
        m.lathe(F.at([x, top - .15], z - .1), [(.15, 0), (.2, .3), (.05, .5), (.12, .75), (.01, 1.2)], 6, finish)


def chimney(m, u, v, along, wide, low, top, thick=.8, pots=True, finish=STONE):
    """A stack on a roof, standing across `along`."""
    d = np.array(along, float) / np.hypot(*along)
    F = Frame((u, v, 0), (*d, 0))
    m.relief(F, box(-wide / 2, low, wide / 2, top), -thick / 2, thick / 2, finish, back=True)
    m.relief(F, box(-wide / 2 - .14, top, wide / 2 + .14, top + .28), -thick / 2 - .14, thick / 2 + .14, finish, back=True)
    if pots:
        from louvre import CLAY
        for x in np.arange(-wide / 2 + .35, wide / 2 - .2, .55):
            m.lathe(F.at([x, top + .28], 0.0), [(.13, 0), (.10, .6)], 5, CLAY)


def crest(m, a, b, y, high=.9, step=.6, finish=LEAD):
    """An iron ridge ornament."""
    F, l = between(a, b)
    if l < .8:
        return
    x = np.arange(-l / 2 + step / 2, l / 2, step)
    q = np.array([[(c, d), (e, d), (e, g), (c, g)] for c, d, e, g in [(-l / 2, y + high * .45, l / 2, y + high * .45 + .07), (-l / 2, y, l / 2, y + .1), *((t - .035, y, t + .035, y + high) for t in x)]], float)
    p = F.at(q, np.zeros(q.shape[:2]))
    m.quads(p, np.tile(F.n, (len(q), 1)), finish)
    m.quads(p[:, ::-1], np.tile(-F.n, (len(q), 1)), finish)


def gallery(m, a, b, storeys, top, deep=3.6, pitch=4.5, thick=.8, low=-1.5, ledges=(), order=(), inside=None, rail=1.0, n=None, finish=STONE, inner=STONE, ends=(True, True), key=True, wide_ends=0.0):
    """Arcades one can look (and walk) into, along the wall from a to b, seen from its right side. storeys: (floor, width of an arch, height of its top above the floor), from
    below; a negative height makes openings with flat tops. inside: the kind of front of the wall behind them, False for none. Returns the ground they take, and what of it their pillars stand on."""
    F, l = between(a, b)
    n = n or max(int(round((l - 2 * wide_ends) / pitch)), 1)
    step = (l - 2 * wide_ends) / n
    xs = [-l / 2 + wide_ends + (i + .5) * step for i in range(n)]
    holes = []
    for k, (y, w, high) in enumerate(storeys):
        d = 0 if k else 1.5                          # those on the ground go down into it
        holes += [round_top(w, high + d, x, y - d, 6) if high > 0 else box(x - w / 2, y - d, x + w / 2, y - high) for x in xs]
    m.relief(F, box(-l / 2, low, l / 2, top).difference(shapely.union_all(holes)), -thick, 0, finish, back=True)
    for k, (y, w, high) in enumerate(storeys):
        for x in xs:
            if high > 0:
                q = round_top(w, high, x, y, 6)
                m.relief(F, q.buffer(.22).difference(q).intersection(box(x - w, y + high - w / 2, x + w, y + high + 1)), 0, .07, finish)
                m.block(F, x - w / 2 - .3, x - w / 2 + .04, y + high - w / 2 - .22, y + high - w / 2, 0, .1, finish)
                m.block(F, x + w / 2 - .04, x + w / 2 + .3, y + high - w / 2 - .22, y + high - w / 2, 0, .1, finish)
                if key:
                    crown(m, F, "key", x, y + high + .24, w, 0, finish)
            if k and rail:
                LV.balustrade(m, F, x - w / 2, x + w / 2, y, rail, -.15, w)
        roof_ = storeys[k + 1][0] - .35 if k + 1 < len(storeys) else top - .9
        q = np.array([[-l / 2, roof_], [l / 2, roof_], [l / 2, roof_], [-l / 2, roof_]])
        m.quads([F.at(q, np.array([-deep, -deep, -thick, -thick]))], [-UP], finish)
        if k:
            q[:, 1] = y
            m.quads([F.at(q, np.array([-thick, -thick, -deep, -deep]))], [UP], finish)
    for y, t, out in ledges:
        m.ledge(F, -l / 2 - out * .4, l / 2 + out * .4, y, t, 0, out, finish)
    for y0, y1, w, out, kind in order:
        for i in range(n + 1):
            x = min(max(-l / 2 + wide_ends + i * step, -l / 2 + w / 2), l / 2 - w / 2)
            for q in ((x - w * .75, x + w * .75) if kind in ("two", "rounds") and 0 < i < n else (x,)):
                if kind in ("round", "rounds"):
                    column(m, F.at([q, y0], out), w / 2, y1 - y0, finish)
                else:
                    LV.pilaster(m, F, q, w, y0, y1, out)
    back = -F.n[:2] * deep
    if inside is False:
        pass
    elif inside:
        front(m, np.array(a) + back, np.array(b) + back, inside, top - .8, low)
    else:
        wall(m, F.moved(z=-deep), 0, box(-l / 2, low, l / 2, top - .8), [], .2, inner)
    for x, on, way in ((-l / 2, ends[0], 1), (l / 2, ends[1], -1)):
        if on:
            q = F.at(np.array([[x, low], [x, low], [x, top], [x, top]]), np.array([-deep, -thick, -thick, -deep]))
            m.quads([q], [F.r * way], finish)
    area = Polygon(F.at(np.array([[-l / 2, 0], [l / 2, 0], [l / 2, 0], [-l / 2, 0]]), np.array([0, 0, -deep, -deep]))[:, :2]).buffer(0)
    w = storeys[0][1]
    edges = [-l / 2, *[v for x in xs for v in (x - w / 2, x + w / 2)], l / 2]
    piers = [Polygon(F.at(np.array([[x0, 0], [x1, 0], [x1, 0], [x0, 0]]), np.array([0, 0, -thick, -thick]))[:, :2]).buffer(0) for x0, x1 in zip(edges[::2], edges[1::2]) if x1 - x0 > .05]
    return area, piers


# --- Walls around a ground plan ------------------------------------------------------------------------------------------------------------

def walls(m, choose, low=-1.5, bare=5.0, gates=()):
    """For monuments_west.shell: choose(middle, direction, length) gives the kind of front, or None for no wall. gates: (place, width, height, fill) wherever they are."""
    def draw(a, b, over, top, n):
        l = float(np.hypot(*(b - a)))
        s = choose((a + b) / 2, n, l)
        if not s:
            return
        if over is not None and top - over < bare:
            F, l = between(a, b)
            wall(m, F, 0, box(-l / 2, over, l / 2, top), [], .3, s.get("finish", STONE))
            m.ledge(F, -l / 2, l / 2, top - .6, .6, 0, .3, s.get("trim", STONE))
            return
        d = (b - a) / max(l, .01)
        mine = [(float((np.array(p) - (a + b) / 2) @ d), w, h, fill) for p, w, h, fill in gates if abs((np.array(p) - a) @ n) < 1.2 and w / 2 < (np.array(p) - a) @ d < l - w / 2] if over is None else ()
        front(m, a, b, s, top, low if over is None else over, len(m.p), mine)
    return draw


def mansard(eave, high=4.2, deep=1.6, top=1.4, wide=5.0):
    """The roof steps of a French roof: steep below, flat above."""
    return [(.35, eave + .25), (.35 + deep, eave + .25 + high), (wide, eave + .25 + high + top)]


def steep(m, shape, eave, top, inset, crown=.9, finish=SLATE, bulge=((0, 0), (1, 1)), over=.35):
    """A tall roof over a pavilion with a flat top. bulge: (share of inset, share of the height)."""
    from monuments_south import bars
    ring = lambda t: np.array(shapely.geometry.polygon.orient(shape.buffer(over - (inset + over) * t, join_style="mitre", mitre_limit=4), 1.0).exterior.coords)[:-1]
    rings = [(ring(t), eave + (top - eave) * h) for t, h in bulge]
    first = rings[0][0]
    rings = [(np.array([r[np.argmin(np.hypot(*(r - q).T))] for q in first]), h) for r, h in rings]
    n = len(first)
    for (p, h0), (q, h1) in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            plane(m, [(*p[i], h0), (*p[j], h0), (*q[j], h1), (*q[i], h1)], finish)
        a, b = np.column_stack([p, np.full(n, h0 + .04)]), np.column_stack([q, np.full(n, h1 + .04)])
        bars(m, a, b, .12, LEAD)
    last, h = rings[-1]
    LV.flat(m, Polygon(last), h)
    if crown:
        for i in range(n):
            crest(m, last[i], last[(i + 1) % n], h, crown)
    return last


def dial(m, F, x, y, r, z=0.0, rim=None, finish=STONE):
    """A clock."""
    from churches import GOLD
    m.relief(F, disc(x, y, r, 8), z, z + .06, finish)
    m.relief(F, disc(x, y, r * 1.16, 8).difference(disc(x, y, r, 8)), z, z + .16, GOLD if rim is None else rim)
    q = [LineString([(x + r * .78 * np.sin(k), y + r * .78 * np.cos(k)), (x + r * .93 * np.sin(k), y + r * .93 * np.cos(k))]).buffer(r * .035, quad_segs=1) for k in np.arange(12) * np.pi / 6]
    q += [LineString([(x, y), (x + r * l * np.sin(k), y + r * l * np.cos(k))]).buffer(r * .04, quad_segs=1) for k, l in ((1.0, .5), (3.6, .78))]
    m.relief(F, shapely.union_all(q), z + .06, z + .09, DARK, sides=False)


# The strokes of capital letters on a field of 4 x 6: corners as pairs of digits, strokes parted by blanks.
STROKES = {"A": "002640 0232", "B": "00063645443303 334241 413000", "C": "45361605011030 3041", "D": "0006264442 422000", "E": "46060040 0333", "F": "460600 0333", "G": "453616050110304143 4323", "H": "0006 4046 0343", "I": "0006",
    "J": "4641301001", "K": "0006 460240 ", "L": "060040", "M": "0006234640", "N": "00064046", "O": "100105163645413010", "P": "00063645443303", "Q": "100105163645413010 2240", "R": "00063645443303 2340", "S": "453616050413334241301001",
    "T": "0646 2620", "U": "060110304146", "V": "062046", "W": "0610233046", "X": "0046 0640", "Y": "062346 2320", "Z": "06460040", "'": "1614", "-": "1333", ".": "0001", "1": "052620 1030", "2": "05163645440040", "0": "100105163645413010",
    "8": "13040516364544331302011030414233", "9": "4333130405163645413010", "4": "3036 360242", "3": "0516364544334241301001",
    "6": "4536160501103041423303", "7": "064620", "5": "460603334241301001"}


def letters(m, F, text, x, y, high, z=0.0, out=.12, thick=.13, finish=STONE, gap=.42, down=False, back=False, wide=1.0):
    """A line of capitals with its middle at x and its foot at y; `down`: one below the other. thick: of the strokes, as a share of the height."""
    k = high / 6
    w = [0 if c in "I'." else 4 for c in text.replace(" ", "o")]
    step = [(q + gap * 6 * .62) * k * wide for q in w]
    at = x - (sum(step) - gap * 6 * .62 * k * wide) / 2
    for i, c in enumerate(text):
        x0, y0 = (x - w[i] * k * wide / 2, y - i * high * 1.28) if down else (at, y)
        at += step[i] * (.7 if c == " " else 1)
        lines = [LineString([(x0 + int(q[j]) * k * wide, y0 + int(q[j + 1]) * k) for j in range(0, len(q), 2)]) for q in STROKES.get(c, "").split()]
        if lines:
            m.relief(F, shapely.union_all([l.buffer(high * thick / 2, quad_segs=2) for l in lines]), z, z + out, finish, back=back)


def quad(*corners):
    return shapely.geometry.polygon.orient(Polygon(corners), 1.0)


def trophy(m, F, x, y, z, high=3.0, finish=STONE):
    """A pile of arms on a roof: a cuirass with its helmet between shields, flags and spears."""
    k = high / 3.0
    m.block(F, x - 1.1 * k, x + 1.1 * k, y, y + .35 * k, z - .7 * k, z + .7 * k, finish)
    at = lambda dx, dy, dz=0: F.at([x + dx * k, y + dy * k], z + dz * k)
    m.buds(np.array([at(0, 1.15), at(0, 1.6, .05), at(0, 2.2), at(0, 2.6, -.1), at(-.75, .7, .1), at(.75, .7, .1)]), np.array([[.5, .4, .6], [.62, .42, .35], [.27, .3, .3], [.1, .4, .3], [.6, .35, .4], [.6, .35, .4]]) * k, finish)
    for e in (-1, 1):
        m.relief(F.moved(z=z), shapely.affinity.rotate(shapely.affinity.scale(Point(x + e * 1.05 * k, y + 1.05 * k).buffer(1, quad_segs=3), .5 * k, .8 * k), -e * 25), -.1 * k, .22 * k, finish, back=True)
        for a, l in ((28, 2.3), (48, 2.0), (66, 1.6)):
            t = np.radians(a) * e
            p, q = np.array([x, y + .5 * k]), np.array([x + np.sin(t) * l * k, y + .5 * k + np.cos(t) * l * k])
            m.relief(F.moved(z=z - .25 * k), LineString([p, q]).buffer(.07 * k, quad_segs=1), -.07 * k, .07 * k, finish, back=True)
            d = (q - p) / np.hypot(*(q - p))
            s = np.array([d[1], -d[0]]) * e
            m.relief(F.moved(z=z - .3 * k), Polygon([q - d * .1 * k, q - d * 1.1 * k, q - d * 1.0 * k + s * .55 * k, q - d * .25 * k + s * .45 * k]), -.06 * k, .1 * k, finish, back=True)


def slab(m, shape, y, finish=STONE, up=True):
    """A flat piece of floor, roof or ceiling at height y."""
    for g in shapely.get_parts(shape):
        if g.geom_type == "Polygon" and g.area > .01:
            t = shapely.get_coordinates(shapely.get_parts(shapely.constrained_delaunay_triangles(g))).reshape(-1, 4, 2)[:, :3]
            m.add(np.concatenate([t, np.full((len(t), 3, 1), y)], axis=2), np.tile(UP if up else -UP, (len(t), 1)), finish)


class raised:
    """with raised(m, h): whatever is drawn stands h higher. For the parts of a building on a slope."""
    def __init__(self, m, h):
        self.m, self.h = m, h

    def __enter__(self):
        self.start = len(self.m.p)

    def __exit__(self, *_):
        for k in range(self.start, len(self.m.p)):
            self.m.p[k] = self.m.p[k] + UP * self.h


def grille(m, F, x0, x1, y, high, z=0.0, step=.16, gold=True):
    """A tall iron fence of straight bars with points."""
    x = np.arange(x0 + step / 2, x1, step)
    q = [(a - .018, y, a + .018, y + high) for a in x] + [(x0, y + h, x1, y + h + .06) for h in (.25, high - .35)]
    flat_quads(m, F, q, z, IRON)
    m.quads(F.at(np.array([[(c, b), (a, b), (a, d), (c, d)] for a, b, c, d in q], float), np.full((len(q), 4), z - .02)), np.tile(-F.n, (len(q), 1)), IRON)
    if gold:
        from churches import GOLD
        m.buds(F.at(np.column_stack([x, np.full(len(x), y + high + .06)]), np.full(len(x), z)), (.035, .035, .13), GOLD)


def gable_roof(m, a, b, half, eave, ridge, finish=SLATE, over=.4):
    """A roof with a straight ridge from a to b, half wide on both sides, without its gables."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.hypot(*(b - a))
    n = np.array([-d[1], d[0]])
    drop = (ridge - eave) * over / half
    for s in (-1, 1):
        plane(m, [(*(a + n * s * (half + over)), eave - drop), (*(b + n * s * (half + over)), eave - drop), (*b, ridge), (*a, ridge)], finish)


def portico(m, F, x0, x1, n, y0, y1, out, r=.45, beam=1.8, high=3.0, back=.8, rail=False):
    """n columns before a wall that carry a beam and, if high, a gable. out: how far the columns stand before the board."""
    c, half = (x0 + x1) / 2, (x1 - x0) / 2
    for x in np.linspace(x0 + r * 1.5, x1 - r * 1.5, n):
        column(m, F.at([x, y0], out), r, y1 - y0)
    m.block(F, x0, x1, y1, y1 + beam, -.1, out + r * .9)
    m.ledge(F, x0 - .1, x1 + .1, y1 + beam * .38, .2, out + r * .9, .12)
    m.ledge(F, x0 - .4, x1 + .4, y1 + beam - .45, .45, out + r * .9, .5)
    for e, x in ((-1, x0), (1, x1)):
        G = Frame(F.at([x, 0], out / 2), F.r * e)
        w = out / 2 + r * .9
        m.ledge(G, -w, w, y1 + beam - .45, .45, 0, .5)
    slab(m, Polygon(F.at(np.array([[x0, 0], [x1, 0], [x1, 0], [x0, 0]]), np.array([0, 0, out, out]))[:, :2]).buffer(0), F.o[2] + y1, STONE, up=False) if hasattr(F, "o") else None
    if high:
        pediment(m, F, c, y1 + beam, half + .4, high, out + r * .9, out + back)
