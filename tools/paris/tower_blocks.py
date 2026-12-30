"""The towers of flats and offices of 1960 to 1983 for bake.py, as long as they are no more than towers: Masséna, the Rue Dunois, the Place des Fêtes, Saint-Blaise, the Porte de la Chapelle and so on, with the hospital
Bichat, the Mirabeau and the north of the Front de Seine. The famous ones have a file of their own (high_rises.py).

`GROUPS` has a line per tower: its house in the register, how far its foot lies above the ground of the group, its height and its dress. Ground plans come from the register, heights from the laser scan (the edge of the roof), and `STEPS` holds the towers
whose roof lies at several heights. The dresses follow photos and pictures taken from the street (`street.py`). Only these are invented after their neighbours of the same years, because no picture shows them or they have been clad anew since: Borrego,
Belleville, Compans, Villette, Quatre-Chemins, two of Levallois, two of Boulogne, Pyrénées, Lacretelle, the crescent of Malakoff and the low blocks of Grenelle. `LATER` lists towers that were built after 1984: workshops stand in their place. Local coordinates (m): u to the east, v to the north.
"""
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Point, Polygon, box

import fronts as FR
import high_rises as HR
import lettering as LT
import mansions as HM
import monuments_west as MW
from churches import between
from fronts import CREAM
from high_rises import LOGGIA, OFFICE, PLANT, Board, dressed, grid, long_ends, plate, raised, rect, tower, under
from hospitals import OCHRE
from louvre import CLAY, PAINT
from monuments import ROSE
from monuments_east import BRICK
from monuments_south import CONCRETE
from monuments_west import shell
from notre_dame import DARK, GLASS, IRON, STONE, UP, Frame, orient
from palaces import FLAT
from monuments_sport import REDCLAY
from monuments_woods import DAUB
from towers import ALUMINIUM, BROWN, SMOKE
from parish_fronts import BASALT

USES = (FR, HR, HM, MW, LT)
CANVAS = 27
arr = lambda *q: np.array(q, float)
FLATS = dict(storey=2.83, pitch=2.95, y=.95, high=1.4, holes=((0, 1.4),), deep=.18, wall=CREAM, glass=SMOKE, sash=PAINT, bars=1, frame=False, shade=.35, ground=4.6, foot=("wall",), head=1.1, crown=(1.0, 0, None), below=4.0)

# --- The dresses ----------------------------------------------------------------------------------------------------------------------------------------

HOLLEY = dict(FLATS, wall=CONCRETE, holes=((0, 2.5),), apron=(.8, PAINT), edge=1.2, bars=2, foot=("pillars", 2.2, 5.9))                         # Masséna: rows of white windows in a frame of concrete
CHECKS = dict(FLATS, holes=((-.75, 1.3), (.75, 1.3)), wall=PAINT, bars=0, panel=(.45, (PAINT, CREAM)), panel_at=.02, edge=.8, foot=("pillars", 2.2, 5.9))
BLIND = dict(FLATS, pitch=5.2, holes=((0, .8),), bars=0, shade=0, panel=(lambda x, y: np.abs(x) > 2.7, CREAM), panel_at=0)
RAILS = dict(FLATS, pitch=5.4, y=.2, high=2.2, holes=((-1.35, 2.5), (1.35, 2.5)), deep=.12, slab=(.24, .95, CREAM), balcony=(.95, .95, PAINT, .96), foot=("glass",))          # balconies all along
TERRACES = dict(RAILS, wall=PAINT, slab=(.24, .95, PAINT), balcony=(.95, .95, BROWN, .94))
BANDS = dict(FLATS, pitch=3.1, y=.98, high=1.55, holes=((0, 3.06),), deep=.75, wall=PAINT, sash=ALUMINIUM, bars=2, head=1.4, foot=("glass", .8, 3.1, CONCRETE))      # Chéops: white bands, dark ones between
NICHES = dict(FLATS, pitch=2.85, holes=((0, 1.45),), deep=.34, apron=(.72, (CREAM, ROSE, CREAM)), slab=(.12, .05, CREAM), ground=5.6, foot=("wall", CONCRETE))          # Saint-Blaise
STRIPES = dict(FLATS, pitch=3.0, holes=((0, 1.75),), deep=.1, wall=PAINT, apron=(1.36, (CLAY, BROWN)), pier=(.62, .22, PAINT), crown=(1.2, .1, BROWN), foot=("glass",), edge=.4)     # Place des Fêtes
STRIPES_BLUE = dict(STRIPES, apron=(1.36, (ALUMINIUM, SMOKE, ALUMINIUM)), crown=(1.2, 0, PAINT))
PLASTER = dict(FLATS, pitch=3.3, holes=((0, 1.3),))
PLASTER_GREY = dict(PLASTER, wall=CONCRETE)
PLASTER_OCHRE = dict(PLASTER, wall=OCHRE, apron=(.8, (OCHRE, CREAM)))
FINS = dict(FLATS, storey=2.9, pitch=2.72, y=.6, high=2.1, holes=((0, 1.4),), deep=.25, wall=PAINT, apron=(.75, SMOKE), pier=(.62, .75, PAINT), shade=.2, foot=("glass", .3, 2.72, PAINT), bars=0)      # Paris Seine
GRID = dict(FLATS, storey=2.95, pitch=2.6, y=.75, high=1.75, holes=((0, 2.1),), deep=.3, wall=PAINT, apron=(.6, (SMOKE, BROWN, SMOKE)), bars=1, foot=("pillars", 1.6, 5.2))                 # Rue Dunois
WHITE = dict(FLATS, pitch=5.0, y=.95, high=1.6, holes=((-1.35, 1.5), (1.0, 2.4)), deep=.5, wall=PAINT, bars=0, slab=(.9, .3, PAINT), shade=.3)                                          # Cité Michelet: long white balconies
MARS = dict(FLATS, storey=2.9, pitch=2.9, y=.95, high=1.6, holes=((0, 2.82),), deep=.14, wall=BROWN, sash=ALUMINIUM, bars=2, shade=.5, ground=0.0, head=1.6, crown=(.6, 0, None))
OFFICES = dict(OFFICE, storey=3.4, wall=SMOKE, glass=GLASS, pier=(.12, .22, ALUMINIUM), frame=False, below=4.0, crown=(1.0, .1, ALUMINIUM), head=2.4)
MULLIONS = dict(FLATS, storey=3.3, pitch=1.5, y=.8, high=1.9, holes=((0, 1.2),), deep=.12, wall=BROWN, glass=GLASS, bars=0, pier=(.22, .4, CONCRETE), shade=.15, foot=("glass", .5, 3.0, CONCRETE), head=2.2, crown=(.8, .2, CONCRETE))
MAINE = dict(FLATS, storey=3.35, pitch=3.45, y=.42, high=2.6, holes=((-1.12, 1.0), (.55, 2.2)), deep=.07, wall=ALUMINIUM, glass=GLASS, sash=ALUMINIUM, bars=0, slab=(.42, .1, ALUMINIUM), panel=(.1, (PAINT, CANVAS)), panel_at=-.04, shade=.4,
             ground=5.2, foot=("glass", .8, 3.45, ALUMINIUM), head=1.2, crown=(.9, .1, ALUMINIUM))
MIRABEAU = dict(FLATS, storey=3.3, pitch=1.75, y=.16, high=1.95, holes=((0, 1.5),), deep=.04, wall=BROWN, glass=GLASS, bars=0, slab=(.24, .55, PAINT), shade=.35, shades=CREAM, foot=("glass", 1.2, 3.5, CONCRETE), head=1.5, crown=(.7, .5, PAINT))
WORKSHOP = dict(FLATS, storey=4.4, pitch=4.6, y=1.3, high=2.2, holes=((0, 3.6),), deep=.12, wall=OCHRE, bars=5, shade=0, ground=0.0, head=.5, crown=(.4, .08, CONCRETE))


WAYS = {q: i * 45 for i, q in enumerate(("E", "NE", "N", "NW", "W", "SW", "S", "SE"))}


def turned(rest, **by):
    """A dress by the way a wall looks: turned(BLIND, NE=RAILS, SW=PLASTER)."""
    def of(p, n, l):
        a = np.degrees(np.arctan2(n[1], n[0]))
        q = max(by, key=lambda k: np.cos(np.radians(a - WAYS[k])))
        return by[q] if np.cos(np.radians(a - WAYS[q])) > .75 else rest
    return lambda g: of


def dress(m, style):
    """dressed() that also knows a list [(width in m or None, dress)...] for the parts of one wall from left to right; those without a width share what is left."""
    def draw(a, b, over, top, n):
        a, b = np.asarray(a, float), np.asarray(b, float)
        l = float(np.hypot(*(b - a)))
        s = style((a + b) / 2, n, l) if callable(style) else style
        if s is None:
            return
        if isinstance(s, dict):
            grid(m, a, b, over, top, s)
            return
        wide, open_ = sum(w for w, _ in s if w), sum(w is None for w, _ in s)
        if wide > l - 1.2 * open_:                                                   # a short piece of wall has no room for all of them
            grid(m, a, b, over, top, next(q for w, q in s if (w is None) == bool(open_)) if l > 6 else s[0][1])
            return
        t = np.cumsum([0] + [w or (l - wide) / open_ for w, _ in s]) / l
        for i, (_, q) in enumerate(s):
            grid(m, a + (b - a) * t[i], a + (b - a) * t[i + 1], over, top, q)
    return draw


def looks(*ways):
    """Says which walls look one of these ways, or that they are longer than so many metres."""
    def of(n, l):
        a = np.arctan2(n[1], n[0])
        return any(l > q if isinstance(q, (int, float)) else np.cos(a - np.radians(WAYS[q])) > .8 for q in ways)
    return of


def decks(where, back, rest, out=1.3, high=.95, finish=PAINT, slab=None, walls=0.0, base=4.6, storey=2.83, head=1.0, cheeks=None, rail=None, fine=.5, wall=PAINT, last=None):
    """A tower with balconies that run along whole sides. where: looks(...) for those sides; back: the wall behind them, rest: all others (or a function of the plan); high, finish: the parapet; slab: another finish for the floors;
    walls: a wall between two flats every so many metres; cheeks: (width, finish) of blind walls that close the balconies at their ends; rail: (finish) for two thin bars instead of a parapet; last: how high the parapet of the roof is."""
    def make(m, g, top):
        g = orient(g.simplify(fine), 1.0)
        c = np.array(g.exterior.coords)
        strips, ends_ = [], []
        for a, b in zip(c[:-1], c[1:]):
            F, l = between(a, b)
            q = shapely.LineString([a, b])
            if where(F.n[:2], l):
                strips.append(q.buffer(out, cap_style="square", join_style="mitre"))
            elif l > 1:
                ends_.append(q)
        core = g.difference(shapely.union_all(strips)).buffer(-.4, join_style="mitre").buffer(.4, join_style="mitre")
        core = max(shapely.get_parts(core), key=lambda q: q.area)
        band = g.difference(core.buffer(.01)).buffer(-.05).buffer(.05, join_style="mitre")
        parts = [(core, top, None, dress(m, lambda p, n, l: (back if where(n, l) or g.exterior.distance(Point(*p)) > out * .6 else rest(g)(p, n, l) if callable(rest) else rest)))]
        if cheeks:
            side = band.intersection(shapely.union_all(ends_).buffer(cheeks[0], cap_style="flat"))
            band = band.difference(side.buffer(.01))
            for q in shapely.get_parts(side):
                if q.geom_type == "Polygon" and q.area > .1:
                    plate(m, q, -4.0, top + .8, cheeks[1])
        shell(m, parts)
        for q, *_ in parts:
            HR.LV.flat(m, q, top)
        edge = band.intersection(g.exterior.buffer(.14, join_style="mitre")).buffer(0)
        n = max(int(round((top - head - base) / storey)), 1)
        h = (top - head - base) / n
        for i in range(n + 1):
            y = base + i * h
            plate(m, band, y - .22, y, slab or finish)
            if i < n:
                if rail:
                    thin = band.intersection(g.exterior.buffer(.06, join_style="mitre"))
                    for z in (.12, .5, .94):
                        plate(m, thin, y + z, y + z + .05, rail)
                else:
                    plate(m, edge, y, y + high, finish)
        plate(m, edge, y, last if last is not None and last > y else top + .5, finish)
        if walls:
            for a, b in zip(c[:-1], c[1:]):
                F, l = between(a, b)
                k = int(round(l / walls))
                if where(F.n[:2], l) and k > 1:
                    for x in (np.arange(1, k) / k - .5) * l:
                        m.block(F, x - .09, x + .09, base, top - .4, -out, -.16, wall)
        boxes(m, core, top)
    make.alone = True
    return make


def ends(long_, short):
    """A dress for the two long sides of a tower, another for its ends."""
    return lambda g: long_ends(g, long_, short)


def waisted(g, y0, y1, inset, m, finish, foot=DARK):
    """Under a tower that stands on a waist: a plinth, and the slanted underside from there out to the walls. g: its plan, y0 to y1: the slant."""
    g = orient(g, 1.0)
    c = np.array(g.exterior.coords)[:-1]
    mid = np.array(g.centroid.coords[0])
    size = np.ptp(c @ np.stack([axis_of(g), np.array([-axis_of(g)[1], axis_of(g)[0]])]).T, axis=0)
    a = axis_of(g)
    T = np.stack([a, [-a[1], a[0]]])
    inner = ((c - mid) @ T.T * (1 - 2 * inset / size)) @ T + mid
    for p, q, r, s in zip(c, np.roll(c, -1, 0), np.roll(inner, -1, 0), inner):
        F, l = between(p, q)
        n = F.n * (y1 - y0) - UP * inset
        n /= np.linalg.norm(n)
        m.quads(arr([(*s, y0), (*r, y0), (*q, y1), (*p, y1)]), n[None], finish)
    shell(m, [(Polygon(inner), y0, None, lambda a, b, over, top, n: grid(m, a, b, over, top, dict(FLATS, wall=foot, least=999, crown=None)))])


def axis_of(g):
    """The direction of the longer side of a plan."""
    e = np.array(g.minimum_rotated_rectangle.exterior.coords)
    d = np.diff(e, axis=0)[:2]
    l = np.hypot(*d.T)
    return d[l.argmax()] / l.max()


def boxes(m, g, top):
    """The machines of the lifts on a flat roof."""
    a, c = axis_of(g), np.array(g.representative_point().coords[0])
    size = np.sqrt(g.area)
    for along, across, off, high in ((size * .42, size * .24, 0, 3.2), (size * .16, size * .14, size * .34, 1.9)):
        q = rect(c + a * off, along, across, np.degrees(np.arctan2(a[1], a[0])))
        if g.buffer(-1.5).contains(q):
            shell(m, [(q, top + high, FLAT, dressed(m, PLANT))])


def plain(style):
    def make(m, g, top, steps=()):
        s = style(g) if callable(style) and not isinstance(style, dict) else style
        parts = parts_of(g, top, steps)
        shell(m, [(q, t, FLAT, dress(m, s)) for q, t in parts])
        boxes(m, *max(parts, key=lambda q: q[1]))
    return make


def parts_of(g, top, steps):
    """The parts of a block with a line in STEPS: [(plan, height)]."""
    if not steps:
        return [(g, top)]
    parts = [(max(shapely.get_parts(g.intersection(Polygon(q).buffer(0))), key=lambda p: p.area), t) for t, q in steps]
    return [(orient(q, 1.0), t) for q, t in parts if q.area > 20]


def cheops(m, g, top):
    """Rue Dunois: white bands with dark ones between them, blind grey walls at the corners that end in horns, and a white blade up the middle of the long sides."""
    a = axis_of(g)
    tall = dict(BANDS, wall=CONCRETE, least=999)
    shell(m, [(g, top, FLAT, dressed(m, lambda p, n, l: BANDS if abs(n @ a) < .5 and l > 12 else tall if l < 9 else dict(BANDS, wall=PAINT, edge=2.2)))])
    boxes(m, g, top)
    e = orient(g.minimum_rotated_rectangle, 1.0)
    c = np.array(e.exterior.coords)
    for p, q in zip(c[:-1], c[1:]):
        F, l = between(p, q)
        if abs(F.n[:2] @ a) < .5:                                                    # a long side
            m.block(F, -1.9, 1.9, -1.0, top * .985, -1.0, .75, PAINT)
        else:
            for w in (-1, 1):
                horn = Polygon(arr((0, -1), (2.6, -1), (2.6, top - 9), (3.1, top - 4), (4.4, top + 3.4), (2.4, top + 1.2), (0, top + 1.0)) * arr(w, 1) + arr(w * (l / 2 - 2.9), 0))
                m.relief(F, horn, -1.6, -.1, CONCRETE, back=True)


def boucry(m, g, top):
    """The Tour Boucry: every storey has a white balcony all around, whose front swells from bay to bay."""
    g = orient(g.simplify(1.2), 1.0)
    inner = g.buffer(-1.6, join_style="mitre")
    BASE, n = 5.4, 27
    h = (top - 1.2 - BASE) / n
    back = dict(FLATS, storey=h, pitch=2.4, y=.1, high=2.25, holes=((0, 2.0),), deep=.06, wall=BROWN, bars=1, ground=BASE, foot=("glass", .4, 4.8, PAINT), crown=None, head=1.2)
    shell(m, [(inner, top, None, dressed(m, back))])
    c = np.array(g.exterior.coords)
    waves, posts = [], []
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        k = max(int(round(l / 4.8)), 1)
        t = np.linspace(0, 1, k * 3 + 1)[:-1]
        out = .62 * np.sin(np.pi * ((t * k) % 1)) ** .7
        d = b - a
        waves.append(a + d * t[:, None] + F.n[:2] * (out - .5)[:, None])
        posts += [(a + d * (i / k), F) for i in range(k)]
    ring = Polygon(np.concatenate(waves)).buffer(0)
    slab = ring.difference(inner.buffer(.05))
    hole = ring.buffer(-.16)
    for i in range(n + 1):
        y = BASE + i * h
        plate(m, slab, y - .2, y, PAINT)
        plate(m, ring.difference(hole), y, y + (.95 if i < n else 1.5), PAINT)
    for p, F in posts:                                                               # the walls between two balconies
        m.block(Frame((*(p - F.n[:2] * .9), 0), F.n), -.08, .08, BASE, top - 1.0, -.8, .55, PAINT)
    HR.LV.flat(m, inner, top)
    boxes(m, inner, top)


def paris_seine(m, g, top):
    """The Tour Paris Seine: white blades from the ground to the roof, dark glass between them, and one storey low down that is dark all around."""
    shell(m, [(g, top, FLAT, dressed(m, FINS))])
    y = 4.6 + 7 * 2.9
    c = np.array(orient(g.simplify(.3), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        Board(m, F).bar(-l / 2, l / 2, y, y + 2.5, 0, .5, DARK, caps=True)
    boxes(m, g, top)


def mars(m, g, top):
    """The Tour de Mars: two towers in one, brown bands and rows of glass, on a dark waist."""
    LOW, g = 13.0, g.simplify(.5)
    raised(m, g, LOW, top, MARS, soffit=BROWN)
    waisted(g, 9.0, LOW, 4.5, m, BROWN, BROWN)
    boxes(m, g, top)


def evasion(m, g, top):
    """The Tour Évasion 2000: blind white walls at the corners, loggias in the middle of its ends, rows of windows along its sides, on a waist."""
    LOW, g, a = 10.0, g.simplify(.4), axis_of(g)
    rows = dict(MARS, wall=PAINT, holes=((0, 2.0),), edge=2.4, bars=1, apron=(.85, ALUMINIUM))
    loggias = dict(MARS, wall=CONCRETE, holes=((0, 2.7),), y=.9, high=1.75, deep=1.0, bars=1)
    raised(m, g, LOW, top, lambda p, n, l: rows if abs(n @ a) < .5 else loggias if l > 7.5 else dict(rows, least=999), soffit=PAINT)
    waisted(g, 5.5, LOW, 3.5, m, PAINT, CONCRETE)
    boxes(m, g, top)


def panorama(m, g, top):
    """The Tour Panorama: fine brown slats between narrow columns of dark windows, which are never quite alike, a parapet with gaps, and at both ends two white blades with the pale green landings between them."""
    LOW, g, a = 11.6, g.simplify(.5), axis_of(g)
    rows = dict(FLATS, storey=2.83, pitch=2.62, holes=((0, 1.3),), y=.18, high=2.35, deep=.16, wall=BROWN, glass=SMOKE, bars=1, sash=ALUMINIUM, frame=False, panel=(.16, (ALUMINIUM, CONCRETE)), panel_at=.02, shade=.3, ground=0.0, head=.4, crown=None,
        slab=(.1, .07, ALUMINIUM))
    landings = dict(rows, pitch=3.4, holes=((0, 3.0),), y=1.2, high=1.0, wall=MW.RESEDA, panel=(0, PAINT), bars=2, slab=(.1, .02, MW.RESEDA), edge=.1, head=3.6)
    ends = [(None, rows), (.5, dict(rows, least=999)), (1.3, dict(rows, least=999)), (3.4, landings), (1.3, dict(rows, least=999)), (None, rows)]
    c = np.array(orient(g, 1.0).exterior.coords)
    draw = dress(m, lambda p, n, l: ends if abs(n @ a) > .5 and l > 14 else rows)
    HR.LV.flat(m, g, top)
    under(m, g, LOW, CONCRETE)
    for p, q in zip(c[:-1], c[1:]):
        F, l = between(p, q)
        draw(p, q, LOW, top, F.n[:2])
        if l < 5:
            continue
        for t in np.linspace(-l / 2 + .6, l / 2 - .6, max(int(l / 2.62), 2)):                 # posts, and a beam over the gaps between them
            m.block(F, t - .6, t + .6, top, top + .8, -.25, -.02, BROWN)
        m.block(F, -l / 2, l / 2, top + .8, top + 1.15, -.27, .0, BROWN)
        if abs(F.n[:2] @ a) > .5 and l > 14:
            x = -l / 2 + (l - 6.5) / 2 + .5
            for k in (x, x + 4.7):
                m.block(F, k, k + 1.3, LOW - .4, top + 1.6, -.3, .55, PAINT)
    waisted(g, 6.8, LOW, 3.0, m, CONCRETE, DARK)
    boxes(m, g, top)


def mirabeau(m, g, top):
    """The Mirabeau: three wings that meet in a curve, brown walls behind rows of tilted panes in white frames."""
    g = max(shapely.get_parts(g.buffer(5).buffer(-5)), key=lambda q: q.area)
    core = g.intersection(Point(*g.centroid.coords[0]).buffer(17))
    shell(m, [(g.difference(core.buffer(.01)), top - 3.5, FLAT, dressed(m, MIRABEAU)), (core, top + 2.2, FLAT, dressed(m, dict(MIRABEAU, crown=(1.0, .1, BROWN))))])


def bichat(m, plans, site):
    """The hospital Bichat, 1980: four wings around a core, dark ribs from top to bottom, on slanted feet above a base with white bands."""
    g = plans["0000000245189797"].simplify(.5)
    low = shapely.union_all([plans[k] for k in ("0000000245189837", "0000000245189838", "0000000246487448")]).buffer(.4, join_style="mitre").buffer(-.4, join_style="mitre")
    yards = shapely.union_all([plans[k] for k in ("0000000253251524", "0000000253251527", "0000000253251526")])
    BASE, TOP = 22.0, 63.0
    band = dict(FLATS, storey=4.0, pitch=2.4, y=1.5, high=1.5, holes=((0, 2.36),), deep=.2, wall=PAINT, bars=1, sash=ALUMINIUM, ground=2.0, foot=("wall", CLAY), head=1.2)
    ribs = dict(FLATS, storey=3.5, pitch=1.5, y=1.0, high=1.7, holes=((0, 1.0),), deep=.2, wall=BROWN, bars=0, shade=.2, pier=(.34, .45, CONCRETE), ground=0.0, head=1.5, crown=(.8, .4, CONCRETE))
    dark = dict(ribs, pier=(.34, .45, BROWN), crown=(.8, .4, BROWN))
    c = np.array(g.centroid.coords[0])
    core = g.intersection(Point(*c).buffer(21))
    wings = [q for q in shapely.get_parts(g.difference(core.buffer(.02))) if q.area > 60]
    whole = shapely.union_all([low.buffer(.1), g]).buffer(0)
    shell(m, [(whole.difference(core.buffer(-1.5)), BASE - 3.4, FLAT, dressed(m, band)), *((q, 5.5, FLAT, dressed(m, dict(band, ground=0.0))) for q in shapely.get_parts(yards.difference(whole.buffer(.05))) if q.area > 30)])
    for i, q in enumerate(sorted(wings, key=lambda q: -np.array(q.centroid.coords[0])[1])):
        raised(m, q, BASE, TOP, dark if i % 2 else ribs, soffit=CONCRETE)
        waisted(q.minimum_rotated_rectangle, BASE - 3.4, BASE, 3.0, m, CONCRETE, DARK)
    shell(m, [(core, TOP + 5.0, FLAT, dressed(m, dict(ribs, ground=BASE - 3.5)))])
    boxes(m, core, TOP + 5.0)
    return shapely.union_all([g, low, yards])


# --- Dresses after pictures from the street ---------------------------------------------------------------------------------------------------------------

BARE = dict(FLATS, wall=CREAM, least=999)
GABLE = dict(FLATS, wall=PAINT, least=999)
ROWS = dict(FLATS, wall=CREAM, holes=((0, 2.62),), bars=2, y=1.0, high=1.35, deep=.14, edge=.5, foot=("pillars", 2.2, 5.9))                      # Avenue de Choisy: white windows side by side, cream bands
CHEQUERED = dict(ROWS, holes=((-.75, 1.3), (.75, 1.3)), bars=0, panel=(.3, (BROWN, CONCRETE, CREAM)), panel_at=.02)
ROWS_SHOPS = dict(ROWS, edge=2.8, foot=("glass", .6, 4.0, CREAM))
PIERS = dict(FLATS, storey=2.72, pitch=2.25, y=1.0, high=1.55, holes=((0, 1.36),), deep=.12, wall=BROWN, glass=SMOKE, bars=1, pier=(.85, .55, CREAM), shade=.35, shades=ROSE, foot=("glass", .6, 4.5, CREAM),
             head=1.0, crown=None, least=1.2)                                                                                                    # the Novotel of Bagnolet: ribs of pale stone, that end above the roof
WHITE_RIBS = dict(FLATS, storey=3.3, pitch=1.5, y=.75, high=2.35, holes=((0, 1.42),), deep=.05, wall=ALUMINIUM, glass=GLASS, bars=0, frame=False, pier=(.2, .42, PAINT), shade=.12, foot=("glass", .8, 3.0, PAINT), head=1.4, crown=(.7, .42, PAINT))
MIRROR = dict(FLATS, storey=3.3, pitch=1.5, y=.08, high=3.14, holes=((0, 1.42),), deep=.02, wall=BROWN, glass=GLASS, bars=0, frame=False, shade=.3, shades=OCHRE, foot=("glass", .8, 3.0, BROWN), head=.6, crown=(.8, 0, BROWN))
DARK_RIBS = dict(FLATS, storey=3.3, pitch=1.6, y=.85, high=1.75, holes=((-.12, .95),), deep=.12, wall=SMOKE, glass=GLASS, bars=0, frame=False, pier=(.16, .35, ALUMINIUM), shade=.25, foot=("glass", .8, 3.2, CREAM), head=1.2, crown=(2.2, .1, CREAM))
PUNCHED = dict(FLATS, storey=3.3, pitch=2.3, y=.75, high=1.85, holes=((0, 1.3),), deep=.32, wall=PAINT, glass=GLASS, bars=0, shade=.2, foot=("glass", .8, 4.6, PAINT), head=3.4, crown=(.3, 0, None))
FRAMES = dict(FLATS, storey=3.3, pitch=3.0, y=.62, high=2.3, holes=((0, 2.25),), deep=.55, wall=CREAM, glass=SMOKE, bars=1, sash=BROWN, apron=(.5, BROWN), pier=(.5, .18, CREAM), foot=("pillars", 1.6, 6.0), head=1.6, crown=(1.1, .1, CREAM))     # Quai de la Rapée: a cage of pale concrete
PRECAST = dict(FLATS, storey=2.83, pitch=2.7, y=.42, high=2.0, holes=((0, 2.1),), deep=.42, wall=PAINT, bars=1, shade=.45, foot=("pillars", 1.8, 5.4), head=1.2)                      # Rue de la Procession: deep square windows
CURTAIN = dict(FLATS, storey=3.35, pitch=1.6, y=1.0, high=2.3, holes=((0, 1.56),), deep=.03, wall=SMOKE, glass=GLASS, bars=0, frame=False, slab=(.1, .05, ALUMINIUM), pier=(.06, .05, ALUMINIUM), shade=.1, foot=("glass", .5, 3.2, ALUMINIUM), head=.4, crown=None)
SCREENS = dict(CURTAIN, slab=(.5, .75, SMOKE))
CLAD = dict(FLATS, pitch=3.0, holes=((0, 1.55),), wall=PAINT, deep=.16, edge=.4)                                                                 # Porte de Vanves, Rue d'Alleray: white walls with coloured panels in some of the columns
CLAD_CLAY = dict(CLAD, apron=(1.36, REDCLAY), edge=0)
CLAD_OCHRE = dict(CLAD, apron=(1.36, OCHRE), edge=0)
PILASTERS = dict(FLATS, pitch=2.85, y=.95, high=1.4, holes=((0, 2.0),), deep=.15, wall=PAINT, bars=1, apron=(1.36, CREAM), pier=(.55, .2, PAINT), shade=.5, foot=("pillars", 2.0, 5.7), crown=(1.0, .1, PAINT))      # Rue Falguière
PILASTERS_OCHRE = dict(PILASTERS, apron=(1.36, OCHRE))
FALGUIERE = [(6.0, PILASTERS), (3.0, PILASTERS_OCHRE), (None, PILASTERS), (6.0, PILASTERS_OCHRE), (6.0, PILASTERS)]
SMALL = dict(FLATS, pitch=2.95, holes=((0, 1.2),), y=1.0, high=1.25, wall=PAINT, bars=1, deep=.12)
SMALL_GREY = dict(SMALL, wall=CONCRETE, pitch=2.6)
CREAMS = dict(FLATS, pitch=3.0, holes=((0, 1.35),), y=1.0, high=1.35, deep=.12)
LONG_ROWS = dict(FLATS, pitch=3.0, y=1.05, high=1.35, holes=((0, 2.94),), deep=.2, wall=PAINT, sash=PAINT, bars=1, shade=.35, edge=.3)
LONG_ROWS_CREAM = dict(LONG_ROWS, wall=CREAM)
SLITS = dict(FLATS, pitch=2.4, y=.02, high=2.78, holes=((0, .75),), deep=.12, wall=PAINT, bars=0, frame=False, shade=0, panel=(.4, PAINT), panel_at=0)
BEHIND = dict(FLATS, pitch=2.9, y=.1, high=2.2, holes=((0, 2.5),), deep=.08, wall=CREAM, bars=2, shade=.3, foot=("glass", .5, 5.6), crown=None, head=1.0)          # the wall behind long balconies
BEHIND_DARK = dict(BEHIND, wall=BROWN)
PILLARED = dict(FLATS, pitch=3.8, y=1.0, high=1.5, holes=((0, 2.5),), deep=.1, wall=CREAM, bars=2, apron=(1.36, ALUMINIUM), pier=(1.1, .35, CREAM), foot=("pillars", 1.8, 5.7))      # Rue de Tolbiac: strips of windows and grey-blue panels between cream piers
ROUND = dict(FLATS, pitch=2.6, y=.1, high=2.2, holes=((0, 2.4),), deep=.1, wall=PAINT, bars=1, slab=(.2, .9, CREAM), balcony=(.95, .9, CREAM, .99), least=2.0)
SHIFTED = dict(RAILS, wall=PAINT, slab=(.24, .95, PAINT), pitch=8.0, holes=((-2.6, 2.3), (0, 2.3), (2.6, 2.3)), balcony=(.95, .95, CONCRETE, .84, 0, lambda x, y: np.ones(len(x), bool)), foot=("wall", STONE), ground=9.0)
PAIRS = dict(FLATS, pitch=3.3, holes=((-.62, 1.15), (.62, 1.15)), y=1.0, high=1.35, deep=.1, wall=CREAM, bars=0, slab=(.22, .06, CONCRETE))
RIQUET = [(2.0, dict(BARE, wall=ROSE)), (None, dict(CLAD, wall=PAINT, pitch=2.4, apron=(1.36, (DAUB, PAINT)), edge=0))]
YELLOWS = dict(CLAD, balcony=(.95, 1.1, DAUB, .9), y=.1, high=2.2, edge=0)


def nationale(wall, rail, bars=ROSE):
    """Boulevard Vincent-Auriol: loggias with light rails between broad blind corners, a joint around the walls at every third storey, and on two sides a field of upright bars between the loggias."""
    def make(m, g, top):
        room = dict(FLATS, wall=wall, pitch=3.7, y=.1, high=2.5, holes=((0, 3.4),), deep=1.2, bars=2, shade=.12, balcony=(1.0, .05, rail, .93), foot=("wall",), head=1.2)
        small = dict(FLATS, wall=wall, pitch=2.4, holes=((0, 1.3),), head=1.2)
        field = dict(FLATS, wall=bars, least=999, head=1.2)
        bare = dict(FLATS, wall=wall, least=999)
        long_side = [(3.9, bare), (None, room), (1.5, dict(small, wall=DARK, holes=((0, .2),))), (3.0, small), (3.9, bare)]
        short = [(3.9, bare), (None, room), (2.6, field), (None, room), (3.9, bare)]
        shell(m, [(g, top, FLAT, dress(m, lambda p, n, l: long_side if l > 23 else short))])
        c = np.array(orient(g.simplify(.3), 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            F, l = between(a, b)
            B = Board(m, F)
            for y in np.arange(4.6 + 2.83 * 3, top - 3, 2.83 * 3):
                for x0, x1 in ((-l / 2, -l / 2 + 3.9), (l / 2 - 3.9, l / 2)):
                    B.flat(x0, x1, y, y + .07, .012, DARK)
            if l < 23:                                                               # the upright bars
                for x in np.arange(-1.2, 1.21, .3):
                    B.bar(x - .05, x + .05, 5.0, top - 1.2, 0, .12, PAINT)
        boxes(m, g, top)
    make.alone = True
    return make


def dunois(m, g, top):
    """Rue Dunois: loggias over the whole width, a white band before every second storey and a thin rail before the others, in a frame of posts that goes on above the roof. The ends are blind but for one column of loggias."""
    S = (top - 1.0 - 5.2) / round((top - 6.2) / 2.85)
    room = dict(FLATS, storey=S, wall=PAINT, pitch=2.78, y=.06, high=S - .28, holes=((0, 2.7),), deep=1.35, bars=2, shade=.12, ground=5.2, head=1.0, foot=("pillars", 1.6, 5.56), crown=None)
    strip = dict(room, pitch=2.3, holes=((0, 2.2),), foot=("wall",), balcony=(.95, .05, PAINT, .98))
    bare = dict(FLATS, wall=PAINT, least=999, crown=None)
    shell(m, [(g, top, FLAT, dress(m, lambda p, n, l: room if l > 25 else [(None, bare), (4.6, strip), (None, bare)] if l > 12 else bare))])
    c = np.array(orient(g.simplify(.6), 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        B = Board(m, F)
        if l < 25:
            continue
        y = 5.2 + np.arange(round((top - 6.2) / S)) * S
        B.bar(-l / 2, l / 2, y[::2] - .1, y[::2] + .9, 0, .16, PAINT)
        for z in (.35, .62, .9):
            B.bar(-l / 2, l / 2, y[1::2] + z, y[1::2] + z + .04, .06, .1, IRON)
        k = int(round(l / 5.56))
        for i in range(2 * k + 1):
            x, w = (i / (2 * k) - .5) * (l - .5), .09 if i % 2 else .24
            m.block(F, x - w, x + w, 0 if w > .2 else 5.0, top + 1.7, 0, .42, PAINT)
        for z in (top - .35, top + 1.3):
            m.block(F, -l / 2, l / 2, z, z + .45, 0, .42, PAINT)
        for x in (-l / 2 + .25, l / 2 - .25):                                        # the frame turns the corner
            m.relief(Frame(F.at([x, 0], .21), F.n), box(-.24, top, .24, top + 1.7), -.6, .2, PAINT, back=True)
    boxes(m, g, top)


def chateau(m, g, top):
    """Rue du Château-des-Rentiers: white bands and rows of windows between blades of concrete that rise above the roof with slanted heads."""
    a = axis_of(g)
    rows = dict(LONG_ROWS, wall=PAINT, foot=("pillars", 2.0, 7.8), edge=0)
    panels = dict(FLATS, wall=ALUMINIUM, pitch=1.4, y=1.0, high=1.35, holes=((0, 1.2),), panel=(lambda x, y: (np.round(y / 2.83).astype(int) % 3) != 0, ALUMINIUM), panel_at=0, bars=0)
    grey = dict(FLATS, wall=CONCRETE, least=999)
    shell(m, [(g, top, FLAT, dress(m, lambda p, n, l: rows if abs(n @ a) < .5 and l > 3 else [(None, panels), (4.6, grey), (None, panels)] if l > 9 else grey))])
    c = np.array(orient(g.minimum_rotated_rectangle, 1.0).exterior.coords)
    for p, q in zip(c[:-1], c[1:]):
        F, l = between(p, q)
        if abs(F.n[:2] @ a) > .5:
            continue
        for x in np.linspace(-l / 2 + .2, l / 2 - .2, int(round(l / 7.8)) + 1):
            W = Frame(F.at([x, 0], 0), F.r)
            s = 1 if np.dot(W.r, F.n) > 0 else -1
            m.relief(W, Polygon([(-s * 2.2, 0), (s * 1.5, 0), (s * 1.5, top + .6), (-s * 1.0, top + 2.6), (-s * 2.2, top + 2.6)]), -.17, .17, CONCRETE, back=True)
    e = np.array(g.centroid.coords[0]) + a * (-1 if a[1] < 0 else 1) * (np.ptp(np.array(g.exterior.coords) @ a) / 2 - 3.0)
    shell(m, [(rect(e, 5.0, 5.0, np.degrees(np.arctan2(a[1], a[0]))), top + 5.6, FLAT, dressed(m, grey))])
    boxes(m, g, top)


def clisson(m, g, top):
    """Rue Clisson: three blocks of dark glass with round corners on top of each other, a white band and a dark gap between them."""
    g = HR.rounded(g.simplify(.6), 2.2, 4)
    glass = dict(FLATS, storey=3.1, pitch=1.55, y=.95, high=1.7, holes=((0, 1.5),), deep=.03, wall=BROWN, glass=GLASS, bars=0, frame=False, shade=.2, least=.4, ground=0.0, head=.5, crown=None, below=.1)
    low = dict(glass, ground=4.4, foot=("glass", .4, 3.1, CONCRETE), below=4.0)
    cuts = [(None, 25.4), (27.0, 47.6), (49.2, top)]
    shell(m, [(g, 25.4, FLAT, dressed(m, low))])
    for y0, y1 in cuts[1:]:
        shell(m, [(g.buffer(-1.3), y0 + .3, None, lambda a, b, over, t, n, y=y0: grid(m, a, b, y - 2.0, t, dict(FLATS, wall=DARK, least=999, crown=None)))])
        raised(m, g, y0, y1, glass, soffit=PAINT)
        plate(m, g.buffer(.12), y0 - .1, y0 + .55, PAINT)
    boxes(m, g, top)


def glaciere(m, g, top):
    """Rue de la Glacière: a slab on slanted legs, with thin blue rails on one side and rows of windows and cream panels on the other."""
    LOW, g = 7.4, g.simplify(.6)
    a = axis_of(g)
    front = decks(looks("NE"), BEHIND, turned(BARE, SW=dict(LONG_ROWS_CREAM, panel=(.35, CREAM), panel_at=0, edge=.4)), base=LOW + .4, rail=CANVAS, slab=CREAM, fine=.6)
    start = len(m.p)
    front(m, g, top)
    kept = [i for i in range(start, len(m.p))]
    for i in kept:                                                                   # nothing of the walls below the first floor
        ok = m.p[i][..., 2].max(axis=1) > LOW + .1
        m.p[i], m.n[i], m.f[i] = m.p[i][ok], m.n[i][ok], m.f[i][ok]
        m.p[i][..., 2] = np.maximum(m.p[i][..., 2], LOW)
    under(m, g, LOW, CREAM)
    mid, t = np.array(g.centroid.coords[0]), np.array([-a[1], a[0]])
    size = [np.ptp(np.array(g.exterior.coords) @ q) for q in (a, t)]
    shell(m, [(rect(mid, size[0] * .5, size[1] * .45, np.degrees(np.arctan2(a[1], a[0]))), LOW, None, dressed(m, dict(FLATS, wall=CONCRETE, least=999, crown=None)))])
    for i in range(5):
        for e in (-1, 1):
            p = mid + a * (i / 4 - .5) * (size[0] - 3.4)
            HR.pole(m, (*(p + t * e * size[1] * .16), 0), (*(p + t * e * size[1] * .42), LOW), .55, CONCRETE, 4)


def gallieni(m, g, top):
    """The Gallieni: a skin of blue-green glass in a fine net, sunshades on the south, and an open frame on the roof with panes in it."""
    CROWN = 6.0
    g = g.simplify(.5)
    shell(m, [(g, top - CROWN, FLAT, dress(m, lambda p, n, l: SCREENS if n[1] < -.9 else CURTAIN))])
    c = np.array(orient(g.minimum_rotated_rectangle, 1.0).exterior.coords)
    for p, q in zip(c[:-1], c[1:]):
        F, l = between(p, q)
        k = max(int(round(l / 8.0)), 1)
        for x in (np.arange(k + 1) / k - .5) * (l - .4):
            m.block(F, x - .2, x + .2, top - CROWN, top, -.4, 0, PAINT)
        m.block(F, -l / 2, l / 2, top - .5, top, -.4, 0, PAINT)
        m.relief(F, box(-l / 2 + .2, top - CROWN + .2, l / 2 - .2, top - .5), -.3, -.24, SMOKE, back=True)
    shell(m, [(rect(g.centroid.coords[0], 22, 9, np.degrees(np.arctan2(*axis_of(g)[::-1]))), top - 1.5, FLAT, dressed(m, PLANT))])


def novotel(m, g, top):
    """The Novotel of Bagnolet, 1973: three hollow fronts of pale ribs, whose heads stand above the roof one by one, between blind ends of dark tiles."""
    g = g.buffer(1.0).buffer(-1.0).simplify(.15)
    c = np.array(orient(g, 1.0).exterior.coords)
    blind = dict(FLATS, wall=BASALT, least=999, crown=(.6, 0, None))
    hollow = shapely.MultiPoint(c).convex_hull.exterior
    on = lambda p: hollow.distance(Point(*p)) < .35                                    # what lies on the hull is an end, what lies behind it a front
    shell(m, [(g, top, FLAT, dress(m, lambda p, n, l: blind if on(p) else dict(PIERS, pitch=min(2.25, l * .99))))])
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        if l > 1.2 and not on((a + b) / 2):
            k = max(int(round(l / min(2.25, l * .99))), 1)
            x = np.clip((np.arange(k + 1) / k - .5) * l, -l / 2 + .42, l / 2 - .42)
            Board(m, F).bar(x - .42, x + .42, top - .1, top + .9, -.5, .55, CREAM)
    boxes(m, g, top)


def waves(m, g, top, steps=()):
    """The crescent of Boulogne: walls between the flats that swell and draw in like a sail, with cream balconies between them."""
    g = g.simplify(.5)
    room = dict(FLATS, wall=CREAM, pitch=3.6, y=.1, high=2.2, holes=((0, 3.3),), deep=.7, bars=2, balcony=(.95, .6, (CREAM), .97), shade=.25)
    parts, whole = parts_of(g, top, steps), g.buffer(-.4)
    shell(m, [(q, t, FLAT, dress(m, lambda p, n, l: room if l > 5 else dict(FLATS, wall=PAINT, least=999))) for q, t in parts])
    for q, top in parts:
        y = np.linspace(0, top + 1.5, 30)
        out = 1.0 + .75 * np.sin(y / top * np.pi * 2.2 + .6)
        c = np.array(orient(q, 1.0).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            F, l = between(a, b)
            if l < 5 or whole.contains(Point(*((a + b) / 2 + F.n[:2]))):                # the seam between two parts
                continue
            for x in np.linspace(-l / 2 + .2, l / 2 - .2, max(int(round(l / 7.2)), 1) + 1):
                W = Frame(F.at([x, 0], 0), F.r)
                s = 1 if np.dot(W.r, F.n) > 0 else -1
                m.relief(W, Polygon([(-s * .8, 0), *zip(s * out, y), (-s * .8, top + 1.5)]).buffer(0), -.2, .2, PAINT, back=True)
    boxes(m, *max(parts, key=lambda q: q[1]))


def essor(m, g, top):
    """The Essor 93 at Pantin: a fine net of pale panels, and above a dark gap a crown that leans out, with slots in it."""
    g = g.buffer(-1.5, join_style="mitre").buffer(1.5, join_style="mitre").simplify(.6)
    net = dict(FLATS, storey=3.35, pitch=1.5, y=1.1, high=1.6, holes=((0, 1.25),), deep=.04, wall=PAINT, glass=SMOKE, bars=0, frame=False, slab=(.1, .06, ALUMINIUM), pier=(.12, .1, ALUMINIUM), shade=.5, shades=PAINT, foot=("glass", .8, 4.5, PAINT), head=.4, crown=None)
    GAP, CROWN = top - 7.6, top - 5.2
    shell(m, [(g, GAP, FLAT, dressed(m, net))])
    shell(m, [(g.buffer(-.9, join_style="mitre"), top - .4, FLAT, lambda a, b, over, t, n: grid(m, a, b, GAP - 1, t, dict(FLATS, wall=DARK, least=999, crown=None)))])
    c = np.array(orient(g, 1.0).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        F, l = between(a, b)
        m.strip(F, -l / 2 - .5, l / 2 + .5, [(-.9, CROWN), (.25, CROWN), (1.0, top), (.6, top), (-.1, CROWN + .6)], CONCRETE)
        for x in (np.arange(int(l / 3.2)) - (int(l / 3.2) - 1) / 2) * 3.2:
            m.quads(arr([F.at([x - .55, CROWN + .9], .43), F.at([x + .55, CROWN + .9], .43), F.at([x + .55, top - .7], .93), F.at([x - .55, top - .7], .93)]), arr(F.n), DARK)
    boxes(m, g, top - .4)


def ilot27(m, g, top):
    """Fabre, Perrottet, Chemetov and Devillers, 1979 to 1981, for the AUA: walls of red brick with small square windows, white frames two storeys high hung before them, and a white trellis along the roof."""
    g = g.buffer(-1.2, join_style="mitre").buffer(1.2, join_style="mitre").simplify(.5)
    H = (top - 1.0 - 5.6) / round((top - 6.6) / 2.8)
    brick = dict(FLATS, storey=H, pitch=3.1, y=.95, high=1.25, holes=((0, 1.15),), deep=.14, wall=BRICK, bars=1, shade=.3, ground=5.6, foot=("pillars", 2.0, 6.2), head=1.0, crown=(.5, .05, PAINT))
    shell(m, [(g, top, FLAT, dressed(m, brick))])
    c = np.array(orient(g, 1.0).exterior.coords)
    n = int(round((top - 6.6) / H))
    for i, (a, b) in enumerate(zip(c[:-1], c[1:])):
        F, l = between(a, b)
        if l < 9:
            continue
        B = Board(m, F)
        y = 5.6 + (n - 3) * H                                                         # one storey of paler tiles
        B.flat(-l / 2, l / 2, y - .08, y + .9, .02, REDCLAY)
        for z in (top + .5, top + 2.0):
            m.block(F, -l / 2, l / 2, z, z + .18, -.5, -.3, PAINT)
        for x in np.linspace(-l / 2 + .2, l / 2 - .2, max(int(round(l / 3.1)), 1) + 1):
            m.block(F, x - .09, x + .09, top, top + 2.1, -.5, -.32, PAINT)
        k = max(int(l / 13), 1)
        for j, x in enumerate((np.arange(k) - (k - 1) / 2) * l / k):
            for q in range(1 + (i + j) % 2, n - 4, 3):
                y, w, h = 5.6 + q * H, 2.3, 2 * H - .3
                m.relief(F, box(x - w, y, x + w, y + h).difference(shapely.union_all([box(x + u - .98, y + v + .18, x + u + .98, y + v + H - .32) for u in (-1.12, 1.12) for v in (0, H)])), 0, .85, PAINT)
                m.relief(F, box(x - w + .1, y + .1, x + w - .1, y + h - .1), .02, .06, SMOKE, sides=False)
    boxes(m, g, top)


for q in (dunois, chateau, essor, ilot27, clisson, glaciere, gallieni, novotel, waves):
    q.alone = True


# --- What stands where ----------------------------------------------------------------------------------------------------------------------------------
# house in the register: (its foot above the ground of the group, its height, its dress)

long_ = ends(RAILS, BLIND)
SLABS = ends(LOGGIA, BLIND)
# Blocks whose roof climbs in steps, cut into parts with straight lines after the laser scan: {the first building: ((height above its foot, corners in metres from the middle of the group), ...)}.
STEPS = {
    "316904429": ((46.4, ((-352.7, 52.9), (-344.6, 56.5), (-340.9, 49.0), (-340.0, 49.4), (-339.0, 47.2), (-350.4, 41.3), (-351.8, 44.8), (-349.4, 46.5))),
        (57.1, ((-350.4, 41.3), (-334.7, 49.2), (-330.9, 41.3), (-328.8, 42.0), (-324.9, 33.7), (-327.1, 32.7), (-323.0, 25.0), (-325.3, 23.7), (-321.9, 16.6), (-331.1, 11.9), (-334.7, 18.9), (-338.4, 17.2), (-342.8, 25.2), (-337.8, 27.7), (-341.8, 35.4), (-346.5, 33.2)))),
    "241909844": ((49.6, ((-0.1, -3.2), (0.5, 3.1), (6.8, 2.5), (7.0, 4.7), (18.6, 3.7), (18.4, 1.7), (21.3, 1.5), (21.7, 2.0), (27.2, -1.9), (24.1, -6.1), (26.0, -7.4), (19.3, -16.7), (17.6, -15.5), (15.9, -17.8), (16.3, -18.8), (10.0, -21.4), (7.9, -16.0), (5.4, -17.2), (1.1, -6.4), (3.4, -5.4), (2.7, -3.4))),
        (55.0, ((-26.0, 0.8), (-22.6, 5.6), (-24.8, 7.0), (-18.1, 16.6), (-16.7, 15.6), (-14.9, 18.1), (-15.4, 19.1), (-8.9, 21.7), (-6.6, 16.5), (-4.8, 17.4), (-0.2, 6.9), (-1.8, 6.1), (-0.6, 3.2), (0.5, 3.1), (-0.1, -3.2), (-5.3, -2.8), (-5.8, -5.3), (-17.2, -4.3), (-17.0, -2.4), (-20.0, -2.0), (-20.6, -3.0)))),
    "240621560": ((72.3, ((-16.8, -23.9), (-11.6, -9.5), (-3.3, -12.1), (-8.1, -24.1), (-11.0, -23.2), (-11.8, -25.6))),
        (75.0, ((-53.4, -40.5), (-51.6, -32.8), (-34.4, -39.3), (-35.8, -43.3), (-37.0, -42.9), (-38.0, -45.5), (-39.9, -45.0), (-41.4, -49.3), (-44.1, -48.5), (-44.7, -50.0), (-50.1, -48.2), (-49.9, -47.6), (-51.9, -47.0), (-51.6, -41.9))),
        (77.8, ((-63.6, -12.2), (-62.4, -6.2), (-63.3, -5.6), (-59.3, 6.3), (-47.9, 2.8), (-48.3, 1.4), (-42.9, -0.4), (-43.1, -1.4), (-37.7, -3.2), (-38.0, -4.3), (-27.3, -8.0), (-26.8, -6.9), (-21.5, -8.7), (-21.1, -7.6), (-15.6, -9.6), (-15.2, -8.4), (-11.6, -9.5), (-18.4, -27.1), (-25.7, -24.7), (-26.0, -25.4), (-29.2, -24.2), (-29.5, -25.1), (-46.6, -19.2), (-46.4, -18.7), (-57.2, -14.0))),
        (77.8, ((-51.6, -32.8), (-50.2, -24.8), (-31.6, -31.3), (-34.4, -39.3))),
        (83.2, ((-50.2, -24.8), (-49.9, -23.2), (-48.3, -23.7), (-46.6, -19.2), (-29.5, -25.1), (-31.6, -31.3)))),
    "240621572": ((40.6, ((24.3, 46.3), (30.2, 61.7), (44.0, 57.5), (43.3, 51.2), (41.8, 46.6), (46.3, 44.9), (40.9, 28.8), (42.0, 28.4), (40.8, 24.7), (26.3, 29.7), (27.7, 35.1), (24.4, 36.2), (26.1, 45.8))),
        (43.3, ((24.2, 21.7), (26.3, 29.7), (40.8, 24.7), (39.4, 20.2), (40.5, 19.9), (39.7, 17.7))),
        (45.9, ((20.3, 14.0), (24.2, 21.7), (39.7, 17.7), (39.5, 17.2), (40.9, 16.6), (39.0, 11.1), (40.2, 10.8), (39.6, 8.9))),
        (48.7, ((15.4, 4.1), (20.3, 14.0), (39.6, 8.9), (38.3, 5.3), (36.3, 5.9), (34.6, 0.7), (29.5, 2.4), (28.6, -0.3)))),
    "240621563": ((44.8, ((15.8, -28.8), (20.8, -13.5), (26.6, -15.4), (27.3, -13.2), (35.3, -16.0), (30.7, -30.0), (25.5, -28.2), (24.7, -30.6), (22.0, -29.7), (21.6, -30.7))),
        (44.8, ((-10.0, 43.0), (-9.6, 44.1), (-8.4, 43.8), (-6.6, 49.1), (-5.7, 48.9), (-4.8, 51.5), (-2.6, 50.8), (-1.6, 53.4), (5.2, 51.4), (6.6, 55.0), (14.9, 52.3), (14.5, 50.8), (18.2, 49.4), (17.3, 46.7), (20.0, 45.7), (17.2, 37.5), (12.8, 38.9), (11.9, 36.7))),
        (50.4, ((-20.7, 27.1), (-20.0, 29.3), (-18.9, 29.1), (-17.0, 34.6), (-13.2, 33.4), (-10.0, 43.0), (3.5, 39.1), (0.9, 31.5), (-0.6, 31.9), (-1.4, 29.3), (-2.4, 29.7), (-3.4, 26.8), (-4.5, 27.2), (-7.0, 19.5))),
        (52.9, ((-26.9, 16.7), (-25.0, 22.1), (-23.9, 21.7), (-22.2, 27.0), (-20.9, 26.6), (-20.7, 27.1), (-7.0, 19.5), (-9.7, 11.1), (-8.6, 10.7), (-8.9, 9.7), (-25.1, 15.5), (-24.9, 16.0))),
        (56.0, ((-10.3, -46.9), (-8.7, -42.1), (4.9, -46.5), (2.3, -54.2), (-9.9, -49.9), (-9.1, -47.3))),
        (58.8, ((-8.7, -42.1), (-4.9, -30.8), (9.9, -36.2), (6.3, -46.6), (5.0, -46.2), (4.9, -46.5))),
        (61.5, ((-26.7, 10.7), (-25.1, 15.5), (-8.9, 9.7), (-10.9, 3.7), (-9.8, 3.3), (-11.0, -0.4), (-5.4, -2.2), (-6.2, -4.5), (5.0, -8.2), (4.4, -9.5), (15.1, -12.9), (15.5, -11.7), (20.8, -13.5), (15.8, -28.8), (12.8, -27.8), (9.9, -36.2), (-4.9, -30.8), (-2.2, -22.8), (-16.6, -17.6), (-14.5, -11.6), (-19.5, -9.8), (-15.9, 1.0), (-23.4, 3.4), (-21.7, 8.9)))),
    "246475001": ((44.8, ((14.2, 109.2), (19.9, 117.2), (32.3, 108.7), (26.7, 100.5))),
        (49.9, ((-24.5, 90.1), (-18.3, 91.2), (-18.5, 92.7), (-3.3, 95.1), (-3.1, 94.1), (2.8, 95.0), (2.9, 94.5), (6.2, 94.9), (8.1, 97.7), (7.4, 98.3), (14.2, 107.9), (13.7, 108.5), (14.2, 109.2), (26.7, 100.5), (26.0, 99.6), (25.5, 100.1), (22.0, 95.4), (23.0, 89.0), (28.9, 84.5), (20.7, 72.7), (10.2, 80.7), (10.6, 81.4), (8.2, 83.2), (4.9, 82.9), (4.9, 82.1), (-0.8, 81.2), (-0.8, 80.1), (-16.1, 77.8), (-16.4, 79.3), (-22.7, 78.4)))),
    "241922495": ((57.6, ((-20.5, -0.6), (-10.7, 4.2), (-7.1, -4.1), (-16.6, -8.8))),
        (62.3, ((-3.2, -2.7), (13.7, 5.7), (15.9, 1.2), (15.2, -4.5), (1.6, -11.3), (-2.0, -3.2), (-2.8, -3.6))),
        (64.5, ((-10.7, 4.2), (-6.5, 6.2), (-7.5, 8.1), (1.0, 11.9), (3.1, 7.7), (8.1, 9.9), (9.9, 6.5), (12.6, 8.0), (13.7, 5.7), (-3.2, -2.7), (-3.4, -2.3), (-7.1, -4.1)))),
    "240215233": ((50.8, ((-29.2, -10.5), (-25.2, -5.3), (-12.8, -16.7), (-16.1, -20.4), (-28.7, -11.7), (-28.3, -11.2))),
        (56.2, ((-25.2, -5.3), (-17.6, 1.6), (-16.9, 0.6), (-14.9, 2.0), (-6.4, -10.8), (-9.7, -13.4), (-12.8, -16.7))),
        (61.5, ((-14.9, 2.0), (-7.3, 7.0), (-7.9, 8.1), (-4.2, 9.9), (2.3, 12.1), (7.2, -3.7), (4.6, -4.5), (-3.0, -8.3), (-6.4, -10.8))),
        (70.3, ((2.3, 12.1), (7.7, 14.0), (8.0, 12.7), (19.3, 14.3), (19.2, 15.7), (22.0, 15.7), (22.0, 16.3), (28.7, 16.1), (28.7, 7.9), (28.3, 7.9), (28.1, 5.9), (27.0, 6.0), (26.4, -1.0), (21.0, -0.9), (12.6, -2.0), (7.2, -3.7)))),
}


GROUPS = {
    "towers_massena": (653225, 6858000, 56.0, {
        "241911333": (.4, 98.0, HOLLEY), "241911331": (0, 97.3, HOLLEY), "241911332": (.1, 88.0, HOLLEY), "241911614": (0, 92.7, CHECKS), "241911645": (1.1, 90.5, HOLLEY), "241911613": (-1.0, 65.6, SLABS)}),
    "towers_ivry": (653500, 6858120, 58.0, {
        "241911615": (0, 91.0, CHEQUERED), "241911644": (.7, 92.2, CHEQUERED), "241911698": (1.9, 97.6, ROWS_SHOPS), "000174815": (1.0, 96.2, ROWS), "000174810": (1.0, 90.8, ROWS)}),
    "towers_cheops": (653500, 6859470, 40.0, {"241916342": (-.2, 97.9, cheops), "241916335": (.4, 86.5, cheops), "241916336": (1.2, 77.7, cheops)}),
    "towers_dunois": (653420, 6859410, 42.3, {
        "241916000": (0, 75.9, RAILS), "241915900": (0, 59.5, dunois), "241915901": (1.6, 57.7, dunois), "241915899": (.7, 51.1, dunois), "241915904": (2.2, 49.4, ends(dict(SMALL, pitch=4.1, holes=((0, 1.7),), bars=1), GABLE)),
        "316904429": (8.5, 58.0, PLASTER)}),
    "towers_nationale": (653260, 6859150, 47.0, {
        "241915708": (0, 69.8, nationale(CREAM, PAINT)), "241915866": (-1.0, 71.5, nationale(CREAM, PAINT)), "241915717": (5.3, 65.6, nationale(CONCRETE, CANVAS, CONCRETE)), "241911782": (3.6, 53.9, PLASTER)}),
    "towers_chateau": (652845, 6859078, 58.1, {"241908237": (0, 61.0, chateau), "241909212": (0, 61.9, chateau)}),
    "tower_clisson": (653347, 6858755, 55.0, {"253244697": (0, 70.3, dict(BLIND, panel=(1.0, CONCRETE), wall=CONCRETE)), "253244752": (0, 65.1, clisson)}),
    "towers_glaciere": (652188, 6859419, 37.0, {"241909238": (1.8, 66.4, glaciere), "241909324": (-.4, 74.5, decks(looks("W", "S", "E"), BEHIND, GABLE, finish=CREAM, last=74.6))}),
    "tower_tolbiac": (652207, 6858078, 48.1, {"241909844": (0, 54.4, lambda g: lambda p, n, l: PILLARED if l > 9 else GABLE if l > 4 else ROUND)}),
    "tower_choisy": (652932, 6858441, 56.7, {"241911106": (0, 70.8, decks(looks("E", "W"), BEHIND, dict(BARE, wall=CONCRETE), base=13.0, walls=7.5, head=3.2))}),
    "tower_italie": (652767, 6858037, 52.6, {"000175190": (0, 98.0, decks(looks("E", "N", "W", "S"), BEHIND_DARK, BARE, finish=CONCRETE, head=5.4, last=102.0))}),
    "towers_vitruve": (656590, 6862283, 67.0, {"240764392": (-1.0, 98.0, NICHES), "240765164": (1.1, 85.1, NICHES)}),
    "tower_vitruve": (656621, 6862120, 57.0, {"240765138": (0, 91.6, NICHES)}),
    "towers_fetes": (655605, 6864376, 113.0, {
        "240770926": (0, 76.7, STRIPES), "240770927": (0, 66.0, STRIPES), "240770763": (-.2, 54.2, STRIPES_BLUE), "309676053": (-.3, 53.2, STRIPES_BLUE)}),
    "towers_compans": (655490, 6864430, 108.5, {"240770895": (.3, 58.2, PLASTER_OCHRE), "240770390": (-.2, 55.4, PLASTER_OCHRE), "240770930": (0, 56.8, STRIPES), "253252200": (-6.5, 58.9, long_)}),
    "tower_belleville": (655811, 6863613, 114.3, {"240763829": (0, 60.2, SLABS)}),
    "tower_borrego": (656337, 6863933, 116.3, {"240766395": (0, 55.0, PLASTER)}),
    "towers_sabliere": (653017, 6866613, 43.9, {"245211511": (.1, 78.0, SMALL), "245211295": (-.1, 76.0, SMALL_GREY)}),
    "tower_boucry": (653288, 6866256, 42.3, {"245211605": (0, 88.9, boucry)}),
    "tower_tristan": (653096, 6866311, 47.0, {"245211603": (0, 54.0, turned(LONG_ROWS_CREAM, N=dict(LONG_ROWS_CREAM, balcony=(.95, .9, CREAM, .97, 0, lambda x, y: x < -3)), S=CREAMS))}),
    "tower_paris_seine": (654382, 6865590, 51.0, {"245181761": (0, 86.7, paris_seine)}),
    "tower_riquet": (654354, 6865975, 49.0, {"245182099": (0, 77.5, turned(dict(BARE, wall=ROSE), SW=RIQUET, NE=RIQUET))}),
    "tower_jaures": (654847, 6865277, 53.6, {"240768909": (0, 79.7, ends(SHIFTED, dict(BLIND, wall=PAINT, panel=(1.0, PAINT), foot=("wall", STONE))))}),
    "towers_michelet_w": (654170, 6866360, 45.5, {"245178856": (.7, 54.4, WHITE), "245178854": (-.5, 53.0, WHITE), "245178857": (0, 52.4, WHITE), "245178859": (.1, 52.2, WHITE), "245178730": (.6, 52.4, WHITE), "245178706": (.9, 53.1, WHITE)}),
    "towers_michelet_e": (654355, 6866340, 45.4, {
        "245178860": (-.4, 52.9, WHITE), "245178835": (-.4, 52.4, WHITE), "245178881": (-.4, 52.9, WHITE), "245178892": (-.4, 52.9, WHITE), "245178705": (.6, 52.6, WHITE), "245178729": (.6, 52.9, WHITE), "245178852": (-.4, 52.8, WHITE)}),
    "tower_villette": (655115, 6867024, 40.0, {"245744478": (0, 115.6, ends(dict(BANDS, edge=1.6, storey=3.05), dict(BLIND, wall=PAINT, panel=(lambda x, y: np.abs(x) > 2.7, PAINT))))}),
    "towers_quatre_chemins": (654965, 6867211, 43.0, {"245743508": (.5, 55.5, PLASTER_OCHRE), "245743580": (0, 55.0, PLASTER_OCHRE)}),
    "tower_mars": (647649, 6861544, 31.9, {"000164555": (0, 95.6, mars)}),
    "tower_evasion": (647700, 6861460, 31.9, {"000164554": (0, 96.0, evasion)}),
    "tower_panorama": (647596, 6861526, 31.9, {"000164556": (0, 95.1, panorama)}),
    "blocks_grenelle": (647678, 6861440, 31.9, {"000165249": (0, 54.1, SLABS), "000164561": (-.9, 53.8, PLASTER)}),
    "tower_bagnolet": (657169, 6862754, 72.0, {"245949591": (0, 77.3, gallieni)}),
    "hotel_bagnolet": (657184, 6862853, 72.2, {"245949283": (0, 64.7, novotel)}),
    "towers_procession": (649417, 6859650, 56.4, {"253238927": (-.4, 89.0, ends([(None, dict(RAILS, wall=PAINT, slab=(.24, .95, PAINT))), (3.4, GABLE)], dict(SMALL, edge=2.5))), "253238943": (.1, 68.0, dict(BLIND, wall=PAINT, panel=(1.0, PAINT))), "241901368": (.4, 78.0, turned(PRECAST, NE=GABLE))}),
    "towers_alleray": (649550, 6859451, 57.5, {"241900336": (.5, 56.0, ends([(4.5, YELLOWS), (None, CLAD), (6.0, CLAD_CLAY)], CLAD)), "241901634": (-.9, 54.0, turned(CLAD_CLAY, SW=GABLE)), "241901220": (.4, 54.0, turned(CLAD, SW=CLAD_CLAY, NE=CLAD_OCHRE))}),
    "tower_falguiere": (649288, 6859934, 52.8, {"241901491": (0, 53.0, turned(PILASTERS, NE=FALGUIERE, SW=FALGUIERE, SE=[(8.0, GABLE), (None, PILASTERS)]))}),
    "towers_vaugirard": (649664, 6860100, 55.4, {"241922515": (0, 57.0, decks(looks("S", "SE"), BEHIND, turned(BARE, N=CREAMS, NW=CREAMS), walls=6.5)), "309682621": (0, 36.2, turned(GABLE, SE=dict(RAILS, wall=PAINT, slab=(.24, .95, PAINT), balcony=(.95, .95, BROWN, .94)), NW=SMALL))}),
    "towers_vanves": (649366, 6858835, 63.0, {"241903836": (0, 62.3, turned(GABLE, E=LONG_ROWS, W=LONG_ROWS, N=SLITS)), "241903940": (0, 61.5, turned(BARE, E=[(4.0, BARE), (None, CREAMS)], W=[(None, LONG_ROWS_CREAM), (5.5, BARE)]))}),
    "tower_lacretelle": (648155, 6859468, 49.4, {"241903281": (0, 68.8, MULLIONS)}),
    "tower_mirabeau": (647107, 6860985, 29.2, {"241918654": (0, 72.9, mirabeau)}),
    "tower_convention": (646914, 6860747, 31.0, {"241916770": (0, 69.6, decks(looks("NW", "SE"), BEHIND_DARK, GABLE, out=1.5, fine=1.3, cheeks=(.5, PAINT), last=70.6))}),
    "tower_maine": (650194, 6860126, 62.0, {"241928117+241928118": (0, 64.7, MAINE)}),
    "tower_levallois": (648476, 6866106, 34.0, {"240299160": (0, 84.0, SLABS)}),
    "towers_levallois": (648398, 6865947, 34.2, {
        "240290894": (0, 53.5, long_), "240290950": (.5, 53.6, long_), "240290935": (0, 53.8, SLABS), "242976338": (1.8, 53.9, PLASTER), "242976340": (1.8, 53.9, PLASTER)}),
    "towers_boulogne": (645660, 6857700, 90.0, {"240621560": (0, 75.0, TERRACES), "240621558": (0, 50.1, TERRACES), "240621572": (-.5, 41.6, TERRACES)}),
    "crescent_boulogne": (645641, 6857812, 82.0, {"240621563": (0, 56.6, waves)}),
    "tower_charenton": (656580, 6857850, 35.1, {"334846030": (0, 71.3, turned([(None, CREAMS), (3.6, BARE), (None, CREAMS)], N=BARE)), "334846031": (4.0, 44.5, turned(CREAMS, S=BARE))}),
    "towers_rapee": (653820, 6860700, 34.0, {"240741708": (0, 58.4, CURTAIN), "240741699": (-1.0, 58.2, WHITE_RIBS), "240741701": (0, 57.2, MIRROR), "240741703": (0, 57.0, FRAMES), "240741704": (0, 56.9, FRAMES)}),
    "towers_gamma": (653950, 6860560, 34.0, {"245529180": (0, 57.8, DARK_RIBS), "245529179": (0, 57.4, dict(DARK_RIBS, crown=(.6, .1, ALUMINIUM))), "245529181": (0, 57.3, PUNCHED), "240742349": (0, 57.2, OFFICES)}),
    "towers_charolais": (654875, 6860845, 37.8, {"240743147": (0, 57.3, PLASTER), "240743157": (0, 56.5, turned(SMALL, E=dict(SHIFTED, foot=("glass",), ground=4.6, pitch=11.4, balcony=(.95, .95, PAINT, .62, 0, lambda x, y: np.ones(len(x), bool))), W=dict(SHIFTED, foot=("glass",), ground=4.6)))}),
    "tower_essor": (655919, 6865934, 55.8, {"246474980": (0, 75.8, essor)}),
    "blocks_essor": (655946, 6865900, 52.0, {"246475001": (1.3, 49.7, turned(PAIRS, S=dict(BARE, wall=STONE), SE=dict(BARE, wall=STONE), N=dict(BARE, wall=STONE))), "246474985": (-.1, 43.8, ilot27), "246474999": (-2.4, 45.5, ilot27)}),
    "tower_cambronne": (649130, 6860767, 32.4, {"241922495": (0, 60.7, dict(CLAD, pitch=2.9, holes=((0, 2.1),), y=.9, high=1.5, glass=GLASS, apron=(1.36, SMOKE), pier=(.6, .2, PAINT)))}),
    "crescent_malakoff": (649130, 6858160, 67.0, {"240215233": (0, 60.3, ends(LOGGIA, LOGGIA))}),
    "tower_pyrenees": (655897, 6861915, 65.7, {"240747721": (0, 58.2, PLASTER)}),
}

# Built since 1984: the house in the register, a ground plan of before (None: a hall in its place) and the height and dress of that.
LATER = {
    "later_sequana": (646335, 6859511, 31.8, "0000000241621481", None, 9.5, WORKSHOP),
    "later_ivry": (654897, 6858696, 33.6, "0000002496155142", None, 6.0, WORKSHOP),
    "later_duo": (654662, 6858518, 40.2, "0000000343047944", None, 6.0, WORKSHOP),
    "later_clichy": (649967, 6866828, 33.3, "0000002205929928", None, 5.5, WORKSHOP),
    "later_orion": (657118, 6861771, 59.7, "0000000246176699", None, 16.5, PLASTER),
    "later_plaza": (648422, 6865908, 33.9, "0000000348420460", ((-26, 12), (-4, 31), (36, -17), (14, -36)), 55.0, dict(MULLIONS, wall=PAINT, pier=(.2, .15, PAINT), crown=(.8, .1, PAINT))),
}

PLACES = {k: (x, y, 0.0, z, tuple("0000000" + i for q in t for i in q.split("+"))) for k, (x, y, z, t) in GROUPS.items()}
PLACES["hospital_bichat"] = (651068.0, 6866820.0, 0.0, 44.5, tuple("0000000" + k for k in ("245189797", "245189837", "245189838", "246487448", "253251524", "253251527", "253251526")))
PLACES |= {k: (x, y, 0.0, z, (i,)) for k, (x, y, z, i, *_) in LATER.items()}


def group(name):
    def make(m, plans, site):
        for k, (foot, top, style) in GROUPS[name][3].items():
            g = shapely.union_all([plans["0000000" + i] for i in k.split("+")]).buffer(.15, join_style="mitre").buffer(-.15, join_style="mitre")
            smooth = g.buffer(-.7, join_style="mitre").buffer(.7, join_style="mitre")    # without the walls between two balconies
            g = max(shapely.get_parts(smooth if smooth.area > .8 * g.area else g), key=lambda q: q.area)
            start = len(m.p)
            make_ = style if getattr(style, "alone", False) or getattr(style, "__name__", "") in OWN else plain(style)
            make_(m, g, top, **({"steps": STEPS[k]} if k in STEPS else {}))
            for i in range(start, len(m.p)):
                m.p[i] = m.p[i] + arr(0, 0, foot)
            if name == "hotel_bagnolet":
                LT.on_roof(m, g, top + .8, "archivo", "NOVOTEL", 2.6, (180, 0), HR.BLUE, foot=1.3, inset=1.2, gap=.16)      # the hotel of 1973
        return shapely.union_all(list(plans.values()))
    return make


OWN = ("cheops", "boucry", "paris_seine", "mars", "evasion", "panorama", "mirabeau")


def later(name):
    def make(m, plans, site):
        *_, i, plan, top, dress = LATER[name]
        g = plans[i]
        if plan:
            g = Polygon(plan)
        elif g.area < .85 * g.minimum_rotated_rectangle.area:
            g = shapely.affinity.scale(g.minimum_rotated_rectangle, .8, .62).intersection(g.buffer(2)).buffer(0)
            g = max(shapely.get_parts(g), key=lambda q: q.area)
        g = orient(g.simplify(.4), 1.0)
        shell(m, [(g, top, FLAT, dressed(m, dress))])
        return g
    return make


def build(name, homes, survey, part=0):
    make = bichat if name == "hospital_bichat" else later(name) if name in LATER else group(name)
    return HM.sited(PLACES[name], make, homes, survey, part)
