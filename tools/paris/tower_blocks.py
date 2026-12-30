"""The towers of flats and offices of 1960 to 1983 for bake.py, as long as they are no more than towers: Masséna, the Rue Dunois, the Place des Fêtes, Saint-Blaise, the Porte de la Chapelle and so on, with the hospital
Bichat, the Mirabeau and the north of the Front de Seine. The famous ones have a file of their own (high_rises.py).

`GROUPS` has a line per tower: its house in the register, how far its foot lies above the ground of the group, its height and its dress. Ground plans and heights come from the register, the dresses from photos where there are
any: Masséna, Chéops, Saint-Blaise, Place des Fêtes, Porte de la Chapelle, Boucry, Paris Seine, the Tour de Mars and Évasion 2000, Mirabeau, Bichat, Maine-Montparnasse II, the Cité Michelet. The others are invented after
their neighbours of the same years. `LATER` lists towers that were built after 1984: workshops stand in their place. Local coordinates (m): u to the east, v to the north.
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
from monuments_south import CONCRETE
from monuments_west import shell
from notre_dame import DARK, GLASS, STONE, UP, Frame, orient
from palaces import FLAT
from towers import ALUMINIUM, BROWN, SMOKE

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
    def make(m, g, top):
        s = style(g) if callable(style) and not isinstance(style, dict) else style
        shell(m, [(g, top, FLAT, dressed(m, s))])
        boxes(m, g, top)
    return make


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


# --- What stands where ----------------------------------------------------------------------------------------------------------------------------------
# house in the register: (its foot above the ground of the group, its height, its dress)

long_ = ends(RAILS, BLIND)
SLABS = ends(LOGGIA, BLIND)
GROUPS = {
    "towers_massena": (653225, 6858000, 56.0, {
        "241911333": (.4, 102.7, HOLLEY), "241911331": (0, 102.0, HOLLEY), "241911332": (.1, 88.0, HOLLEY), "241911614": (0, 95.0, CHECKS), "241911645": (1.1, 95.0, HOLLEY), "241911613": (-1.0, 64.4, SLABS)}),
    "towers_ivry": (653500, 6858120, 58.0, {
        "241911615": (0, 92.0, ends(HOLLEY, CHECKS)), "241911644": (.7, 102.3, ends(CHECKS, BLIND)), "241911698": (1.9, 97.6, CHECKS), "000174815": (1.0, 102.0, HOLLEY), "000174810": (1.0, 95.0, ends(HOLLEY, BLIND))}),
    "towers_cheops": (653500, 6859470, 40.0, {"241916342": (-.2, 95.0, cheops), "241916335": (.4, 84.9, cheops), "241916336": (1.2, 76.5, cheops)}),
    "towers_dunois": (653420, 6859410, 42.3, {
        "241916000": (0, 75.9, RAILS), "241915900": (0, 59.5, ends(GRID, BLIND)), "241915901": (1.6, 57.7, ends(GRID, BLIND)), "241915899": (.7, 51.1, ends(GRID, BLIND)), "241915904": (2.2, 49.4, ends(GRID, BLIND)),
        "316904429": (8.5, 58.0, PLASTER)}),
    "towers_nationale": (653260, 6859150, 47.0, {
        "241915708": (0, 67.6, PLASTER_OCHRE), "241915866": (-1.0, 67.3, PLASTER_OCHRE), "241915717": (5.3, 63.3, PLASTER), "241911782": (3.6, 53.9, PLASTER)}),
    "towers_chateau": (652845, 6859078, 58.1, {"241908237": (0, 61.0, long_), "241909212": (0, 60.0, long_)}),
    "tower_clisson": (653347, 6858755, 55.0, {"253244697": (0, 67.0, dict(BLIND, panel=(1.0, CONCRETE), wall=CONCRETE)), "253244752": (0, 56.0, PLASTER)}),
    "towers_glaciere": (652188, 6859419, 37.0, {"241909238": (1.8, 66.4, long_), "241909324": (-.4, 71.0, ends(BANDS, BLIND))}),
    "tower_tolbiac": (652207, 6858078, 48.1, {"241909844": (0, 54.4, RAILS)}),
    "tower_choisy": (652932, 6858441, 56.7, {"241911106": (0, 70.8, SLABS)}),
    "tower_italie": (652767, 6858037, 52.6, {"000175190": (0, 98.0, dict(NICHES, wall=CREAM, apron=(.72, (BROWN, CREAM))))}),
    "towers_vitruve": (656590, 6862283, 67.0, {"240764392": (-1.0, 98.0, NICHES), "240765164": (1.1, 85.1, NICHES)}),
    "tower_vitruve": (656621, 6862120, 57.0, {"240765138": (0, 91.6, NICHES)}),
    "towers_fetes": (655605, 6864376, 113.0, {
        "240770926": (0, 76.7, STRIPES), "240770927": (0, 66.0, STRIPES), "240770763": (-.2, 54.2, STRIPES_BLUE), "309676053": (-.3, 54.4, STRIPES_BLUE)}),
    "towers_compans": (655490, 6864430, 108.5, {"240770895": (.3, 58.2, PLASTER_OCHRE), "240770390": (-.2, 55.4, PLASTER_OCHRE), "240770930": (0, 56.8, STRIPES), "253252200": (-6.5, 58.9, long_)}),
    "tower_belleville": (655811, 6863613, 114.3, {"240763829": (0, 60.2, SLABS)}),
    "tower_borrego": (656337, 6863933, 116.3, {"240766395": (0, 55.0, PLASTER)}),
    "towers_sabliere": (653017, 6866613, 43.9, {"245211511": (.1, 78.0, PLASTER), "245211295": (-.1, 76.0, PLASTER_GREY)}),
    "tower_boucry": (653288, 6866256, 42.3, {"245211605": (0, 84.0, boucry)}),
    "tower_tristan": (653096, 6866311, 47.0, {"245211603": (0, 54.0, PLASTER)}),
    "tower_paris_seine": (654382, 6865590, 51.0, {"245181761": (0, 84.6, paris_seine)}),
    "tower_riquet": (654354, 6865975, 49.0, {"245182099": (0, 77.5, PLASTER)}),
    "tower_jaures": (654847, 6865277, 53.6, {"240768909": (0, 79.7, ends(RAILS, BLIND))}),
    "towers_michelet_w": (654170, 6866360, 45.5, {"245178856": (.7, 54.4, WHITE), "245178854": (-.5, 53.7, WHITE), "245178857": (0, 53.5, WHITE), "245178859": (.1, 53.3, WHITE), "245178730": (.6, 53.5, WHITE), "245178706": (.9, 53.1, WHITE)}),
    "towers_michelet_e": (654355, 6866340, 45.4, {
        "245178860": (-.4, 54.1, WHITE), "245178835": (-.4, 53.6, WHITE), "245178881": (-.4, 53.1, WHITE), "245178892": (-.4, 53.1, WHITE), "245178705": (.6, 52.6, WHITE), "245178729": (.6, 52.9, WHITE), "245178852": (-.4, 52.8, WHITE)}),
    "tower_villette": (655115, 6867024, 40.0, {"245744478": (0, 115.6, ends(dict(BANDS, edge=1.6, storey=3.05), dict(BLIND, wall=PAINT, panel=(lambda x, y: np.abs(x) > 2.7, PAINT))))}),
    "towers_quatre_chemins": (654965, 6867211, 43.0, {"245743508": (.5, 55.5, PLASTER_OCHRE), "245743580": (0, 55.0, PLASTER_OCHRE)}),
    "tower_mars": (647649, 6861544, 31.9, {"000164555": (0, 95.6, mars)}),
    "tower_evasion": (647700, 6861460, 31.9, {"000164554": (0, 96.0, evasion)}),
    "tower_panorama": (647596, 6861526, 31.9, {"000164556": (0, 95.1, evasion)}),
    "blocks_grenelle": (647678, 6861440, 31.9, {"000165249": (0, 54.1, SLABS), "000164561": (-.9, 53.8, PLASTER)}),
    "tower_bagnolet": (657169, 6862754, 72.0, {"245949591": (0, 77.3, MULLIONS)}),
    "hotel_bagnolet": (657184, 6862853, 72.2, {"245949283": (0, 64.7, dict(BANDS, wall=CREAM, deep=.2, storey=2.8))}),
    "towers_procession": (649417, 6859650, 56.4, {"253238927": (-.4, 89.0, ends(RAILS, PLASTER)), "253238943": (.1, 68.0, dict(BLIND, panel=(1.0, CREAM))), "241901368": (.4, 78.0, PLASTER)}),
    "towers_alleray": (649550, 6859451, 57.5, {"241900336": (.5, 56.0, ends(RAILS, PLASTER)), "241901634": (-.9, 54.0, ends(RAILS, PLASTER)), "241901220": (.4, 54.0, ends(RAILS, PLASTER))}),
    "tower_falguiere": (649288, 6859934, 52.8, {"241901491": (0, 53.0, ends(BANDS, PLASTER))}),
    "towers_vaugirard": (649664, 6860100, 55.4, {"241922515": (0, 57.0, MULLIONS), "309682621": (0, 57.0, PLASTER)}),
    "towers_vanves": (649366, 6858835, 63.0, {"241903836": (0, 63.6, ends(RAILS, BLIND)), "241903940": (0, 61.5, ends(RAILS, BLIND))}),
    "tower_lacretelle": (648155, 6859468, 49.4, {"241903281": (0, 70.1, MULLIONS)}),
    "tower_mirabeau": (647107, 6860985, 29.2, {"241918654": (0, 66.5, mirabeau)}),
    "tower_convention": (646914, 6860747, 31.0, {"241916770": (0, 69.6, TERRACES)}),
    "tower_maine": (650194, 6860126, 62.0, {"241928117+241928118": (0, 66.1, MAINE)}),
    "tower_levallois": (648476, 6866106, 34.0, {"240299160": (0, 84.0, SLABS)}),
    "towers_levallois": (648398, 6865947, 34.2, {
        "240290894": (0, 53.5, long_), "240290950": (.5, 53.6, long_), "240290935": (0, 53.8, SLABS), "242976338": (1.8, 55.0, PLASTER), "242976340": (1.8, 53.9, PLASTER)}),
    "towers_boulogne": (645660, 6857700, 90.0, {"240621560": (0, 75.0, TERRACES), "240621558": (0, 50.1, TERRACES), "240621572": (-.5, 41.6, TERRACES)}),
    "crescent_boulogne": (645641, 6857812, 82.0, {"240621563": (0, 56.6, TERRACES)}),
    "tower_charenton": (656580, 6857850, 35.1, {"334846030": (0, 71.3, PLASTER), "334846031": (4.0, 44.5, PLASTER)}),
    "towers_rapee": (653820, 6860700, 34.0, {"240741708": (0, 58.4, RAILS), "240741699": (-1.0, 58.2, ends(RAILS, BLIND)), "240741701": (0, 57.2, ends(RAILS, BLIND)), "240741703": (0, 57.0, SLABS), "240741704": (0, 56.9, SLABS)}),
    "towers_gamma": (653950, 6860560, 34.0, {"245529180": (0, 57.8, MULLIONS), "245529179": (0, 57.4, MULLIONS), "245529181": (0, 57.3, MULLIONS), "240742349": (0, 57.2, OFFICES)}),
    "towers_charolais": (654875, 6860845, 37.8, {"240743147": (0, 57.3, PLASTER), "240743157": (0, 56.5, PLASTER)}),
    "tower_essor": (655919, 6865934, 55.8, {"246474980": (0, 75.8, dict(MULLIONS, wall=PAINT, pier=(.3, .25, PAINT), crown=(.8, .2, PAINT)))}),
    "blocks_essor": (655946, 6865900, 52.0, {"246475001": (1.3, 49.7, TERRACES), "246474985": (-.1, 43.8, TERRACES), "246474999": (-2.4, 45.5, TERRACES)}),
    "tower_cambronne": (649130, 6860767, 32.4, {"241922495": (0, 60.7, PLASTER)}),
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
        for k, (foot, top, dress) in GROUPS[name][3].items():
            g = shapely.union_all([plans["0000000" + i] for i in k.split("+")]).buffer(.15, join_style="mitre").buffer(-.15, join_style="mitre")
            smooth = g.buffer(-.7, join_style="mitre").buffer(.7, join_style="mitre")    # without the walls between two balconies
            g = max(shapely.get_parts(smooth if smooth.area > .8 * g.area else g), key=lambda q: q.area)
            start = len(m.p)
            (dress if getattr(dress, "__name__", "") in OWN else plain(dress))(m, g, top)
            for i in range(start, len(m.p)):
                m.p[i] = m.p[i] + arr(0, 0, foot)
            if name == "hotel_bagnolet":
                LT.on_roof(m, g, top + .8, "archivo", "NOVOTEL", 2.6, (180, 0), HR.BLUE, foot=1.3, inset=1.2, gap=.16)      # the hotel of 1973
        return shapely.union_all(list(plans.values()))
    return make


OWN = ("cheops", "boucry", "paris_seine", "mars", "evasion", "mirabeau")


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
