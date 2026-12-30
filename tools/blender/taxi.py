"""What makes a Parisian taxi of 1984 out of a saloon: shared by peugeot504_taxi.py, peugeot505_taxi.py and w123_taxi.py.

The cars had no livery: any colour, and a sign on the roof. It stood on a dark bar in the gutters, right behind the
windscreen (a white 504 at the Gare du Nord in 1978): a white box of plastic with TAXI in red, without the word PARISIEN of
later years (the Renault 11 of a film shot in Paris in 1984), and small lamps for the fares below it: A white, B orange, C blue.
The box is lit while the taxi is free; with a passenger one of the lamps is (see car.gdshader). The number of the
permit is on the right front wing, the taximeter on the dashboard.
"""
import badges
from family import *

HALF = .190                # of the box, at its foot
LAMPS = ((.105, FARE_A, "A"), (0, FARE_B, "B"), (-.105, FARE_C, "C"))      # from the right of the car to the left: ABC from in front
# The box from its foot up: height, half length, half depth, radius of the corners.
BOX = ((0, HALF, .056, .012), (.010, HALF, .056, .012), (.022, .176, .049, .014), (.036, .161, .044, .016), (.050, .154, .042, .016), (.116, .130, .033, .016), (.130, .120, .026, .014), (.135, .104, .014, .008))


def shell_of(y0, z0):
    """The plastic box, rounded all over."""
    rows = [[Vector((x, y0 + y, z0 + h)) for x, y in rounded([(-a, -b), (a, -b), (a, b), (-a, b)], r, 3)] for h, a, b, r in BOX]
    n = len(rows[0])
    faces = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(rows) - 1) for k in range(n)]
    o = make("sign", [p for r in rows for p in r], faces + [list(reversed(range(n))), [(len(rows) - 1) * n + k for k in range(n)]], SIGN)
    solid_normals(o)
    return o


def glyph(letter, w, h, pen, x=0):
    """The outlines of a heavy T, A, X or I around (x, 0). The font of the badges loses the crossbar of its A when it is made bold."""
    a, b, q = w / 2, h / 2, pen * 1.10
    if letter == "T":
        loops = [[(-a, b), (a, b), (a, b - pen), (pen / 2, b - pen), (pen / 2, -b), (-pen / 2, -b), (-pen / 2, b - pen), (-a, b - pen)]]
    elif letter == "I":
        loops = [[(-pen / 2, b), (pen / 2, b), (pen / 2, -b), (-pen / 2, -b)]]
    elif letter == "X":
        m = b - h * (a - q) / (w - q)
        loops = [[(-a, b), (q - a, b), (0, m), (a - q, b), (a, b), (q / 2, 0), (a, -b), (a - q, -b), (0, -m), (q - a, -b), (-a, -b), (-q / 2, 0)]]
    else:
        tip, low, high = pen * .56, -h * .27, -h * .27 + pen * .85
        inner = lambda y: tip + (a - tip) * (b - y) / h - q
        peak = b - (q - tip) / (a - tip) * h
        loops = [[(-tip, b), (tip, b), (a, -b), (a - q, -b), (inner(low), low), (-inner(low), low), (q - a, -b), (-a, -b)], [(0, peak), (inner(high), high), (-inner(high), high)]]
    return [[(x + u, v) for u, v in loop] for loop in loops]


@badges.emblem
def writing(place):
    """TAXI, 68 mm high (the decree of 1980 asked for 50 to 100). An emblem, or it would be gone from 16 m on."""
    return [badges.plate(place, glyph(letter, w, .068, .0145, x), SIGN_INK, 0, .0024) for letter, w, x in (("T", .044, -.069), ("A", .054, -.017), ("X", .050, .042), ("I", .0145, .0805))]


def roof_sign(skin, y, crown, half):
    """y: where the bar runs across. crown: height of the roof there. half: how far out the gutters are."""
    bar = crown + .042
    foot = FROM_TOP.shoot(skin, (half, y))[0]
    parts = [box((0, y, bar), (2 * half - .09, .030, .024), PLASTIC)]
    parts += both([tube([(half - .055, y, bar - .002), (half - .020, y, bar - .020), (half + .006, y, foot.z + .012)], .011, RIM, 6), box((half + .004, y, foot.z + .006), (.034, .050, .016), TRIM)])
    base = bar + .016
    parts += [box((0, y, base), (HALF * 2 + .030, .124, .008), TRIM), shell_of(y, base + .004)]
    for k in SIDES:
        # The faces lean back: the letters stand on them.
        (h0, _, b0, _), (h1, _, b1, _) = BOX[4], BOX[5]
        out = Vector((0, k, (b0 - b1) / (h1 - h0)))
        parts += writing(badges.Place((0, y + k * ((b0 + b1) / 2 + .0002), base + .004 + (h0 + h1) / 2), out))
        for x, material, text in LAMPS:
            low, high, d0, d1 = base - .046, base - .003, y + k * .020, y + k * .052
            a, b = .012, .021
            ring = lambda z, w: [(x - w, d0, z), (x + w, d0, z), (x + w, d1, z), (x - w, d1, z)]
            lamp = make("fare", ring(low, a) + ring(high, b), [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], material)
            solid_normals(lamp)
            face = badges.Place((x, d1, (low + high) / 2 + .002), (0, k, 0))
            parts += [lamp, badges.plate(face, glyph("A", .023, .027, .0055), TRIM, 0, .0008) if text == "A" else badges.word(face, text, .027, TRIM, None, 0, .0008, .03, fine=1)]
    return parts


def permit(skin, y, z, number):
    """The small plate of the prefecture, screwed on the right front wing."""
    at = badges.spot(skin, SIDE_R, (y, z), True)
    return [badges.plate(at, badges.slab_of(.104, .060, .004), PLATE, 0, .0026), badges.word(at.moved(0, .015), "PARIS", .012, TRIM, .056, .0024, .0034, 0), badges.word(at.moved(0, -.010), number, .021, TRIM, .066, .0024, .0034, .04)]


def meter(y, z):
    """The taximeter, on top of the dashboard. y: its face, z: its foot."""
    face = badges.Place((.035, y - .0002, z + .036), (0, -1, 0))
    return [box((.035, y + .045, z + .034), (.165, .090, .068), TRIM), badges.plate(face, badges.slab_of(.140, .044, .003), INK, 0, .001), badges.word(face.moved(.022, 0), "8,50", .024, RED, .062, .001, .0016, .02, fine=1),
            badges.word(face.moved(-.048, 0), "A", .024, REFLECTOR, None, .001, .0016, .03, fine=1)]


def light(y, crown, half, level):
    """The sign for the light versions of a car."""
    base = crown + .058
    rows = [(0, HALF, .056), (.040, .160, .044), (.132, .122, .028)] if level == "far" else [(0, HALF, .056), (.132, .126, .030)]
    vs = [(x * a, y + s * b, base + h) for h, a, b in rows for x, s in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [[i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k] for i in range(len(rows) - 1) for k in range(4)]
    n = len(vs)
    o = make("sign", vs, fs + [[n - 4, n - 3, n - 2, n - 1]], SIGN)
    solid_normals(o)
    parts = [o]
    if level == "far":
        parts += [pipe(y, crown + .042, half - .02, .030, .030, TRIM)]
        for k in SIDES:      # the red of the letters, as a plain field
            parts.append(sheet([[(x, y + k * (.0425 - (z - .055) * .17 + .003), base + z) for x in (-.085, .085)] for z in (.066, .108)], SIGN_INK, (0, -k, 0)))
    return parts + [pipe(y, base - .024, .018, .100, .044, m, x) for x, m, _ in LAMPS[:2]]


def pipe(y, z, half, deep, high, material, x=0):
    """A box without its two ends."""
    a, b = deep / 2, high / 2
    vs = [(x + s * half, y + p, z + q) for s in (-1, 1) for p, q in ((-a, -b), (a, -b), (a, b), (-a, b))]
    o = make("pipe", vs, [[k, (k + 1) % 4, (k + 1) % 4 + 4, k + 4] for k in range(4)], material)
    if o.data.polygons[2].normal.z < 0:
        o.data.flip_normals()
    return o
