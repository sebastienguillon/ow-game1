"""Headlamps that rise at night: a lid in the bonnet with a housing below it, both turning around one hinge across the car.

What a photo shows is drawn as it stands there, raised, in the car's own axes. `stow` then turns it down into the bonnet, which is how the model
holds it, and marks it (`POD` more in UV.y). The game turns whatever has the mark back up (shaders/car.gdshaderinc, Vehicle.rise). It finds the hinge in the model
(`popup` in carkit.Spec).

The lid is the skin itself, so nobody sees more of a closed lamp than its joint. Under it the body has a dark well (`well`), as deep as the
rear edge of the lid dives. What hangs lower than that stands inside the body, where nobody can look.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from family import *
import badges


DARK = 8        # mark of a lamp that stays dark at night (shaders/car.gdshaderinc)


class PopUp:
    """The lamps of one side (x > 0) of a car; `both` makes the others.
    y, z, degrees: the hinge, and how far they turn. skin: the uncut body. there, back: from the axes of the script to those of the finished car and back,
    where a script gives its body a last change of shape (`settled` in testarossa.py): the hinge and all that is drawn raised is in those of the finished car."""

    def __init__(self, y, z, degrees, skin, there=Vector, back=Vector):
        self.y, self.z, self.angle, self.skin, self.there, self.back = y, z, math.radians(degrees), skin, there, back

    def turned(self, p, angle):
        y, z, c, s = p[1] - self.y, p[2] - self.z, math.cos(angle), math.sin(angle)
        return Vector((p[0], self.y + y * c - z * s, self.z + y * s + z * c))

    def open(self, p):
        """Where a point of the closed lid (axes of the script) is when the lamps are up (axes of the finished car)."""
        return self.turned(self.there(Vector(p)), self.angle)

    def shut(self, p):
        return self.back(self.turned(p, -self.angle))

    def on(self, x, y, d=0.0):
        """The skin at a place seen from above, d metres higher."""
        return FROM_TOP.shoot(self.skin, (x, y))[0] + Vector((0, 0, d))

    def marked(self, objs):
        for o in objs:
            marks = o.data.attributes.get("badge") or o.data.attributes.new("badge", "INT", "FACE")
            for m in marks.data:
                m.value += POD
        return objs

    def under(self, objs, gap=.003):
        """Presses what would stick out through the raised lid down to `gap` metres below it."""
        for o in objs:
            for v in o.data.vertices:
                v.co.z = min(v.co.z, self.above(v.co.x, v.co.y, gap))
        return objs

    def stow(self, objs):
        """Turns down what was drawn raised."""
        for o in objs:
            for v in o.data.vertices:
                v.co = self.shut(v.co)
        return self.marked(objs)

    # --- The parts of one side ---
    def well(self, outline, depth=.10):
        """The solid that cuts the opening into the body."""
        return pocket(self.skin, FROM_TOP, outline, depth, TIRE, .05, .06, lift=0)

    def lid(self, hull, rear, front, rows=7, rise=None, folds=(), rim=.010, crisp=True):
        """The closed lid (see `panel`)."""
        objs, self.grid, self.shares = panel(self, hull, rear, front, rows, rise, folds, rim, crisp)
        self.rise = rise or (lambda x, y, t: 0)
        return self.marked(objs)

    def above(self, x, y, under=0.0):
        """The height of the raised lid over a place (axes of the finished car), or `under` metres below it."""
        def at(t):
            i = min(int(np.searchsorted(self.shares, t, "right")) - 1, len(self.shares) - 2)
            k = (t - self.shares[i]) / (self.shares[i + 1] - self.shares[i])
            a, b = (self.across(self.grid[j], x) for j in (i, i + 1))
            q = a.lerp(b, k)
            return self.open(self.on(q.x, q.y, self.rise(q.x, q.y, t) - under))
        low, high = 0.0, 1.0
        for _ in range(24):
            t = (low + high) / 2
            low, high = (t, high) if at(t).y < y else (low, t)
        return at((low + high) / 2).z

    @staticmethod
    def across(row, x):
        x = min(max(x, row[0].x), row[-1].x)
        return Vector((x, float(np.interp(x, [p.x for p in row], [p.y for p in row]))))

    def cheek(self, line, low, material=PAINT, under=.004, lean=0.0, middle=0.0, step=.045):
        """An upright wall below the lid: `line` is seen from above, with its outer face on the right of the way from its first to its last point. low: the height of its foot, a number or a function of (x, y).
        lean, middle: how far the plate between two such walls leans back (rad), and the height at which it stands where the drawing has it."""
        pts = resample([Vector(p[:2]) for p in line], step, False)
        foot = low if callable(low) else lambda x, y: low
        o = sheet([[Vector((p.x, p.y, min(foot(p.x, p.y), top - .001))), Vector((p.x, p.y, top))] for p in pts for top in (self.above(p.x, p.y, under),)], material, (0, 0, 1), "cheek")
        a, b = pts[0], pts[1]
        if o.data.polygons[0].normal.xy.dot(Vector((b.y - a.y, a.x - b.x))) < 0:
            o.data.flip_normals()
        for v in o.data.vertices:
            v.co.y -= math.tan(lean) * (v.co.z - middle)
        finish(o, 40)
        return o

    def front(self, x0, x1, y0, y1, low, holes, material=PAINT, under=.004, lean=0.0):
        """The plate that the lamps look through, from (x0, y0) to (x1, y1) seen from above, up to the lid. holes: (x, z, r). lean: how far its top lies back (rad)."""
        mid = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0))
        along = Vector((x1 - x0, y1 - y0, 0)).normalized()
        out = Vector((-along.y, along.x, 0)) * math.cos(lean) + Vector((0, 0, math.sin(lean)))
        base = max(h[1] for h in holes)
        place = badges.Place((mid.x, mid.y, base), out)
        flat = lambda x, z: ((Vector((x, mid.y + (x - mid.x) * along.y / along.x, z)) - place.at).dot(place.right), z - base)
        level = lambda x: self.above(x, place.at.y + (x - mid.x) * along.y / along.x, under)
        foot = low if callable(low) else lambda x: low
        xs = np.linspace(x0, x1, 9)
        outline = [flat(x, foot(x)) for x in xs] + [flat(x, level(x)) for x in xs[::-1]]
        return badges.plate(place, [outline] + [badges.circle(r, 28, *flat(x, z)) for x, z, r in holes], material, 0, 0)

    def lamp(self, at, r, lit, ring=TRIM, hole=.012, funnel=PAINT, rim=.006, bulge=.012, sunk=.006, flutes=13, slope=0.0, lean=0.0, plain=False):
        """A round lamp behind a hole of the radius r + rim + hole: the rolled edge of the hole, darkness, and the lamp in its ring.
        lit: it shines at night. The others (main beam) stay dark. slope, lean: how the plate around it runs (metres along the car for each metre outwards, and how far its top lies back in rad):
        the hole starts on the plate, while the lamp looks straight ahead. plain: the flutes are for close by only, and from 16 m on a plain glass behind them takes their place."""
        at, wide = Vector(at), r + rim + hole
        deep = .022 + wide * abs(slope)
        edge = turned([(0, wide), (-.004, wide - .0022), (-.012, wide - .0030), (-deep, wide - .0030)], 28, funnel, at, (0, 1, 0))
        for v in edge.data.vertices:
            v.co.y += (slope * (v.co.x - at.x) - math.tan(lean) * (v.co.z - at.z)) * min(1 + (v.co.y - at.y) / deep, 1)
        out = [edge, turned([(-deep, wide - .003), (-deep, r * .5)], 28, TIRE, at, (0, 1, 0))]
        glass = round_lamp(at - Vector((0, sunk, 0)), r, LAMP, ring, bulge, flutes, rim, frosted=False)
        if plain:
            badges.marked(6)(lambda: glass[-1:])()
            glass.append(turned([(bulge * (1 - t * t) - .0015, r * t) for t in (.99, .8, .5, 0)], 20, LAMP, at - Vector((0, sunk, 0)), (0, 1, 0)))
        return out + (glass if lit else badges.marked(DARK)(lambda: glass)())

    def light(self, corners, foot, face, lamps, level, down=.012, material=PAINT):
        """The same for traffic in the distance. corners: the lid's rear inner, rear outer, front outer and front inner corner from above. foot: how low cheeks and face reach.
        face: its place along the car, in this material. lamps: (x, z, half its size, lit). Closed, it all lies `down` metres below the skin, which is coarser there and has no opening."""
        lid = [self.on(*c, -down) for c in corners]
        up = [self.open(p) for p in lid]
        a, b, c, d = up
        c, d = (Vector((p.x, face, p.z)) for p in (c, d))
        low = [Vector((p.x, face, foot)) for p in (c, d)]
        make_ = lambda pts, look, m: sheet_of(pts, look, m)
        out = [make_([a, d, low[1]], (1, 0, 0), PAINT), make_([b, low[0], c], (-1, 0, 0), PAINT), make_([d, c, low[0], low[1]], (0, -1, 0), material)]
        for x, z, h, lit in lamps[:None if level == "far" else 1]:
            out.append(make_([Vector((x + u * h, face + .010, z + v * h)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, -1, 0), LAMP if lit else PLATE))
        top = sheet_of(lid, (0, 0, -1), PAINT)
        return self.marked([top]) + self.stow(out)


def panel(up, hull, rear, front, rows=7, rise=None, folds=(), rim=.010, crisp=True):
    """A piece of the skin with a folded edge, cut to a grid: rear and front are lines from the inner side to the outer one, seen from above, with the same number of points.
    hull: the uncut body, which gives the piece its shading. rise: how far a point lies above the skin, by its place (x, y) and its share of the way from `rear`
    to `front`. folds: shares where the grid gets a row of its own. rim: how far its edge is folded down behind, at the sides and in front, a number or a function of that share. Returns its parts, the grid and the shares of its rows."""
    shares = sorted({*[round(t, 4) for t in np.linspace(0, 1, rows).tolist()], *folds})
    grid = [[Vector(a[:2]).lerp(Vector(b[:2]), t) for a, b in zip(rear, front)] for t in shares]
    top = sheet([[up.on(*p) for p in row] for row in grid], PAINT, (0, 0, -1), "lid")
    keep_reflections(top, hull, crisp)       # while it still lies on the skin
    n, m = len(rear), len(shares)
    if rise:
        # The shading follows the folds: each corner's normal turns as much as the surface there does.
        me = top.data
        normals = [Vector(c.vector) for c in me.corner_normals]
        before = slopes_of(me)
        for i, v in enumerate(me.vertices):
            v.co.z += rise(v.co.x, v.co.y, shares[i // n])
        me.update()
        after = slopes_of(me)
        me.normals_split_custom_set([tuple((c + after[loop.vertex_index] - before[loop.vertex_index]).normalized()) for c, loop in zip(normals, me.loops)])
    ring = list(range(n)) + [k * n + n - 1 for k in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [k * n for k in range(m - 2, 0, -1)]
    edge = [top.data.vertices[i].co.copy() for i in ring]
    # The edge is rolled over by a millimetre and folded down.
    out = badges.grown([(p.x, p.y) for p in edge], .0010)
    closed = lambda line: line + line[:1]
    depth = [(rim(shares[i // n]) if callable(rim) else rim) for i in ring]
    skirt = sheet([closed(edge), closed([Vector((*q, p.z - .0010)) for p, q in zip(edge, out)]), closed([Vector((*q, p.z - d)) for p, q, d in zip(edge, out, depth)])], PAINT, (0, 0, -1), "skirt")
    mid = sum(edge, Vector()) / len(edge)
    if sum((p.center - mid).xy.dot(p.normal.xy) * p.area for p in skirt.data.polygons) < 0:
        skirt.data.flip_normals()
    finish(skirt, 50)
    return [top, skirt], grid, shares


def slopes_of(me):
    """The normal at each point, from the faces around it, weighed by their size."""
    out = [Vector() for _ in me.vertices]
    for p in me.polygons:
        for i in p.vertices:
            out[i] += p.normal * p.area
    return [n.normalized() for n in out]


def sheet_of(pts, look, material):
    """One flat face that looks against `look`."""
    o = make("sheet", pts, [list(range(len(pts)))], material)
    if o.data.polygons[0].normal.dot(Vector(look)) > 0:
        o.data.flip_normals()
    return o

