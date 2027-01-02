"""What the family cars share: openings and windows, door handles, round lamps, seats and dashboard, and the light versions.

Each car has a script of its own with its feature lines, traced in metres from photos. A `Family` holds those numbers;
the functions here turn them into parts with the tools of `coachwork.py`.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coachwork import *
from seats import seats, steering


class Family:
    """coach: the skin. arches: outlines of the front and the rear arch, from the front foot to the rear foot.
    glass: side windows. screen, backlight: outlines in front and rear view. room: (y0, y1, floor, shelf).
    lips: the materials of the folded edges of the arches; None where a car makes its own. foot: height where they end, above a black sill. seal, bright: widths of the rubber and of the metal trim on it, for the side windows and for the screens (a third one: for the rear screen).
    rubber: the material of the seal around the rear screen (see glaze), or a pair for the windscreen and the rear screen. even: smooths the rear one (see glaze).
    houses: how thick the walls of the rear wells are inside the cabin (see `wheel_houses`). The bench must be cut to fit between them: `beside_wheels`.
    sunken(skin): for a rear window that lies in a hollow of the body: the outline of the hollow from behind, the middle of its seal, and the Skin that glass and seal lie on. The car makes
    the painted frame between them itself. `backlight` is then only what the light versions show.
    under: how far down a face must look to be black (see carve). bowed: the cabin's front wall follows the bow of the windscreen (see `Coach.room`). kept: the lips of the arches stay round from 16 m on (see `lip`)."""

    def __init__(self, coach, arches, glass, screen, backlight, room, inner=.46, sill=None, seal=(.018, .026), bright=(None, None),
                 round_glass=.02, round_screen=.05, lip=(.006, .032), lips=(PAINT, PAINT), foot=0, rubber=TRIM, even=0, houses=.022, sunken=None, under=-.6, bowed=False, kept=False, screen_behind=None):
        self.coach, self.arches, self.glass, self.screen, self.backlight, self.room = coach, arches, glass, screen, backlight, room
        self.inner, self.sill, self.seal, self.bright, self.even, self.houses, self.sunken, self.under = inner, sill, seal, bright, even, houses, sunken, under
        self.bowed, self.kept, self.screen_behind = bowed, kept, screen_behind
        self.round_glass, self.round_screen, self.lip, self.lips, self.foot, self.rubber = round_glass, round_screen, lip, lips, foot, rubber if isinstance(rubber, tuple) else (TRIM, rubber)

    def shell(self, parts, panes, more=None, dark=(), paint=None):
        """The pressing with all its openings glazed. more(skin): further cutters.
        dark: pairs of a material and a test(centre, normal, highest z) that says which faces get it. paint(hull): gives it a second colour (see `painted`)."""
        hull = self.coach.hull()
        skin = Skin(hull)
        cuts = [self.space()]
        for a in self.arches:
            cuts += tub(a, self.inner)
        sides = [rounded(line, self.round_glass) for line in self.glass]
        for line in sides:
            cuts += hole(line)
        screens = [(FROM_FRONT, rounded(self.screen, self.round_screen)), (FROM_BACK, rounded(self.backlight, self.round_screen))]
        base = [behind(hull, self.screen_behind) if self.screen_behind else skin, skin]
        if self.sunken:
            edge, seat, base[1] = self.sunken(skin)
            cuts += [pocket(base[0], FROM_FRONT, screens[0][1], .20, TRIM, .09), pocket(skin, FROM_BACK, edge, .24, CABIN, .09)]
            screens[1] = FROM_BACK, seat
        else:
            cuts += [pocket(u, f, line, .20, TRIM, .09) for (f, line), u in zip(screens, base)]
        cuts += more(skin) if more else []
        for material, test in dark:
            blacken(hull, test, material)
        if paint:
            paint(hull)
        carve(hull, cuts, self.sill, self.under)
        parts.append(hull)
        clear, right = [], []
        for line in sides:
            g, seal = glaze(skin, SIDE_R, line, self.seal[0], self.bright[0])
            clear.append(g)
            right += seal
        for k, (f, line), under in zip((1, -1), screens, base):
            g, seal = glaze(under, f, line, self.seal[k], self.bright[k], .12, rubber=self.rubber[0 if k == 1 else 1], even=self.even if k == -1 else 0)
            panes.append(g)
            parts += seal
        panes += both(clear)
        right += [lip(skin, [p for p in a if p[1] >= self.foot], rise=self.lip[0], width=self.lip[1], material=m, kept=self.kept) for a, m in zip(self.arches, self.lips) if m is not None]
        parts += both(right)
        return skin

    def space(self, arch=None):
        """What hollows out the cabin: it leaves the wheel houses standing. arch: the opening of the rear wells, where a car cuts them larger than its arches."""
        y0, y1, floor, shelf = self.room
        room = self.coach.room(y0, y1, floor, shelf=shelf, close=True, bowed=self.bowed)
        if self.houses:
            cut(room, wheel_houses(arch or self.arches[1], self.inner, CABIN, self.houses))
        return room

    def beside_wheels(self, parts, arch=None):
        """Cuts the bench to the width between the wheel houses. arch: as in `space`, or the bench stands a few millimetres proud of the well's front wall."""
        beside_wheels(parts, arch or self.arches[1], self.inner, self.houses + .004)

    def light(self, level, stations):
        return light(self.coach, level, stations, self.arches, self.glass if level == "far" else self.glass[:2],
                     ((FROM_FRONT, self.screen), (FROM_BACK, self.backlight)), self.inner + .01, self.sill)


def eaves(coach, path, gap=.030):
    """A line in side view, kept below the edge where the flank turns into the roof, so that a drip rail does not climb over it."""
    return [Vector((p[0], min(p[1], coach.rim(p[0]) - gap))) for p in path]


def lines(skin, frame, *paths, width=.0045, n=5):
    return [seam(skin, frame, p, width, n=n) for p in paths]


def pull(skin, y, z, length=.20, height=.034, grip=CHROME, cup=TRIM, inlay=TRIM):
    """A bright pull handle in front of a shallow dark recess, with its push button at the front end."""
    h = length / 2
    out = [patch("cup", skin, SIDE_R, rounded([(y - h * .62, z - height * .85), (y + h * .52, z - height * .85), (y + h * .56, z + height * .7), (y - h * .66, z + height * .7)], .014),
                 cup, .0015, .03)] if cup is not None else []
    at, nor = SIDE_R.shoot(skin, (y, z))[:2]
    out += [box(at + nor * .020, (.014, length, height * .62), grip, .006, 2)]
    if inlay is not None:
        out.append(box(at + nor * .0265, (.004, length * .62, height * .30), inlay, .0015, 1))
    for k in SIDES:
        out.append(box(at + nor * .009 + Vector((0, k * h * .86, 0)), (.026, length * .13, height * .72), grip, .006, 2))
    return out


def flap(skin, y, z, w=.150, h=.052, lid=TRIM, cup=TRIM):
    """A flat pull flap in a rectangular recess."""
    line = rounded([(y - w / 2, z - h / 2), (y + w / 2, z - h / 2), (y + w / 2, z + h / 2), (y - w / 2, z + h / 2)], .007)
    at, nor = SIDE_R.shoot(skin, (y, z + h * .18))[:2]
    return [patch("cup", skin, SIDE_R, line, cup, .002, .04), box(at + nor * .006, (.012, w * .94, h * .56), lid, .005, 2)]


def lock(skin, y, z, r=.011, frame=SIDE_R, material=CHROME):
    at, nor, _ = frame.shoot(skin, (y, z))
    return turned([(-.002, r), (.003, r * .92), (.005, r * .4), (.004, 0)], 14, material, at, nor)


def cap(skin, frame, spot, r, ring=PAINT, middle=PAINT):
    """A round filler cap."""
    at, nor, _ = frame.shoot(skin, spot)
    return [turned([(-.004, r), (.005, r), (.008, r * .9), (.005, r * .84)], 28, ring, at, nor), turned([(.004, r * .84), (.010, r * .74), (.012, 0)], 28, middle, at, nor)]


def round_headlamp(at, r):
    """A headlamp with a pressed glass lens, reflector and bulb. The rim is centred on `at`."""
    import badges
    x, y, z = at
    front = (0, 1, 0)
    n = 32
    out = [turned([(-.040, r + .0010), (-.0030, r + .0010), (-.0008, r + .0004), (.0012, r - .0016), (.0026, r - .0042), (.0010, r - .0058)], n, PRESSED, at, front),
           turned([(-.0480 + .0440 * (q / (r - .005)) ** 2, q) for q in ((r - .005) * k for k in (1, .92, .82, .70, .57, .43, .28, .14, 0))], n, LAMP, at, front),
           turned([(-.044, .0125), (-.026, .0120), (-.020, .0085), (-.018, 0)], 12, LAMP, at, front)]
    finish(out[1], 80)
    for k in range(-5, 6):
        u = k * .0110
        half = math.sqrt((r - .006) ** 2 - u * u)
        lo, hi = (-half, half) if k % 2 == 0 else (-half, -.10 * r - .06 * abs(u))
        grid = []
        for v in np.linspace(lo, hi, 5):
            d = .0030 + .0105 * (1 - (u * u + v * v) / (r * r))
            grid.append([Vector((x + u - .0006, y + d, z + v)), Vector((x + u + .0006, y + d, z + v))])
        out.append(badges.marked(2)(sheet)(grid, PRESSED, (0, -1, 0)))
    return out


def round_lamp(at, r, lens=LAMP, ring=CHROME, bulge=.020, flutes=11, rim=.010, look=(0, 1, 0), frosted=True):
    """A round lamp: bright ring and a fluted, domed glass. `at` is the middle of the glass's edge."""
    at, look = Vector(at), Vector(look).normalized()
    side = look.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(look)
    out = [turned([(-.040, r + rim * .8), (-.004, r + rim), (.004, r + rim * .7), (.006, r + rim * .2), (.002, r - .002)], 32, ring, at, look)]
    cols, rows, grid = flutes * 2, 8, []
    for i in range(cols + 1):
        u = math.sin((i / cols - .5) * math.pi)
        half = math.sqrt(max(0, 1 - u * u))
        row = []
        for k in range(rows + 1):
            v = (2 * k / rows - 1) * half
            d = bulge * (1 - (u * u + v * v)) + (.0011 * (i % 2) if 0 < k < rows else 0)
            row.append(at + side * (u * r) + up * (v * r) + look * d)
        grid.append(row)
    glass = sheet(grid[1:-1], lens, -look)
    finish(glass, 6)
    if frosted:
        frost(glass, rows)
    return out + [glass]


def ring(outer, inner, material, steps):
    """A frame between two outlines with the same number of points. steps: (share from the outer (0) to the inner (1), y) from the back
    round the face to the back; y may be a function of the point."""
    n, vs = len(outer), []
    for t, y in steps:
        for a, b in zip(outer, inner):
            p = Vector(a[:2]).lerp(Vector(b[:2]), t)
            vs.append((p.x, y(p) if callable(y) else y, p.y))
    fs = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(steps) - 1) for i in range(n)]
    o = make("ring", vs, fs, material)
    ahead = 1 if sum(v[1] for v in vs) > 0 else -1
    front = [p for p in o.data.polygons if abs(p.normal.y) > .7]
    if sum(p.normal.y * p.area for p in front) * ahead < 0:
        o.data.flip_normals()
    return o


def between(outline, z):
    """The extent in x of an outline at the height z."""
    xs = []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        if min(a[1], b[1]) <= z < max(a[1], b[1]):
            xs.append(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]))
    return (min(xs), max(xs)) if len(xs) > 1 else None


def cabin(parts, seat, spokes, foot, scuttle, half, rear=-.80, shelf=None, pod=.235, pleats=5, bench=0):
    """Seats, steering wheel and dashboard. foot: y of the dashboard's face. scuttle: height of its top. half: its half width.
    shelf: (y, height, length) of the ledge below the rear window. bench: how far the rear bench is moved along the car (a long wheelbase: < 0)."""
    x, y, z = seat
    seats(parts, seat, pleats, bench)
    steering(parts, seat, spokes)
    parts += [box((0, foot + .19, scuttle - .115), (half * 2, .40, .20), CABIN, .040, 3), box((-x, foot + .02, scuttle + .018), (pod * 2, .22, .090), TRIM, .026, 3),
              box((-x, foot - .092, scuttle + .016), (pod * 1.75, .006, .058), INK, .004, 1), box((.20, foot - .013, scuttle - .115), (.56, .012, .020), RIM, .004, 1),
              box((0, foot + .02, scuttle - .28), (.24, .16, .24), CABIN, .020, 2), box((0, -.32, .300), (half * 1.98, 2.1, .02), CABIN)]
    for i in range(3):
        parts.append(turned([(0, .036), (.003, .036), (.004, .030), (.002, 0)], 18, RIM if i == 1 else TRIM, (-x + (i - 1) * .125, foot - .094, scuttle + .016), (0, -1, 0)))
    if shelf:
        parts.append(box((0, shelf[0], shelf[1]), (half * 1.80, shelf[2], .024), CABIN, .008, 1))


def looking_glass(skin_y, z, foot=(0, .19), aerial=None):
    """The mirror inside: glass at (y, z), its foot on the roof or the screen."""
    y = skin_y
    return [box((0, y, z), (.21, .030, .062), TRIM, .012, 3), box((0, y - .0155, z), (.19, .003, .048), REFLECTOR, .002, 1), tube([(0, y + .006, z + .02), (foot[0], y + .05, foot[1])], .008, TRIM)]


def door_mirror(at, size, material, arm=None, turn=-.16, sides=SIDES, bevel=.016, seg=3):
    """A mirror on the door: housing, glass and arm. at, size: of the right-hand one. seg: facets of its rounded edges."""
    x, y, z = at
    w, d, h = size
    out = []
    for s in sides:
        new = [box((x, y, z), (w, d, h), material, bevel, seg, rot=(0, 0, turn)), box((x - .003, y - d / 2 - .001, z), (w * .86, .004, h * .82), REFLECTOR, .002, 1, rot=(0, 0, turn))]
        if material == CHROME:
            # In the simplified version the housing may collapse, and only the back of the glass was left, as a black plate: a plain core stays.
            new.append(box((x, y, z), (w * .90, d * .80, h * .86), REFLECTOR, 0, rot=(0, 0, turn)))
        if arm:
            new.append(tube([arm, (x - w * .30, y, z - h * .30)], .013, material, 8))
        if s < 0:
            for o in new:
                old = o
                m = mirrored([o])[0]
                bpy.data.objects.remove(old)
                out.append(m)
        else:
            out += new
    return out
