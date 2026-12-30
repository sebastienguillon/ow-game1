"""Pictures from the street of any building, from Panoramax, the open collection of the IGN, the towns and many volunteers: https://panoramax.fr. To look at and to measure only, nothing of them goes into the game.

    python tools/paris/street.py views OUT.jpg COUNT ID|X,Z,HEIGHT[,WIDTH]    a building from COUNT sides: the outline of the register is drawn over it, so one sees which house is meant
    python tools/paris/street.py faces OUT.jpg ID [ID...]                    the four sides of a tower, each laid flat in metres: count storeys and bays there. A line every 10 m, from the ground up
    python tools/paris/street.py face OUT.jpg X0,Z0 X1,Z1 LOW HIGH [SKIP]    any wall in the same way: from its left end to its right one, as one stands before it, in the game's coordinates;
                                                                             LOW and HIGH: metres above the ground there. SKIP: leave out so many of the best pictures

    python tools/paris/street.py around OUT.jpg X,Z [COUNT]                  everything one sees from the COUNT pictures nearest to a place, with the degrees of the compass and an arrow towards it: to find something
                                                                             small, whose directions from two pictures tell where it stands

ID is the end of a house's number in the register, with "@X,Z" behind it if it isn't one of `tower_blocks.GROUPS`: 241911333 or 241911333@1230,3800. X and Z are the game's coordinates. `python` is tools/paris/.venv/bin/python.

Only pictures that see all around count, because one knows where they look. Which of them really sees the building is worked out with the laser scan. They are taken 2 to 3 m above the street, their places are right to some 2 m
and their compass to some degrees: a wall can lie a metre or two beside its line. What they show is today: look for the state of 1984.
"""
import io
import json
import sys

import numpy as np
import shapely
from PIL import Image, ImageDraw

import sources
from lab import fetched, font, register

EYE = 2.5
FAR = 230


class Place:
    """The surroundings of a building: the scan's heights and the pictures taken there."""

    def __init__(self, x, y, r=FAR):
        self.box = box = (int(x - r) - 5, int(y - r) - 5, int(x + r) + 5, int(y + r) + 5)
        self.ground = np.nan_to_num(sources.heights("MNT", box))
        self.top = self.ground + np.nan_to_num(sources.heights("MNH", box))
        lon, lat = np.degrees(sources.L93.inverse(np.array([x, x - r, x + r]), np.array([y, y - r, y + r])))
        self.pictures = []
        for k in range(4):                                                   # in quarters: an answer holds so many pictures and no more
            a, b = (lon[1], lon[0]) if k % 2 else (lon[0], lon[2])
            c, d = (lat[1], lat[0]) if k // 2 else (lat[0], lat[2])
            said = json.loads(fetched("https://api.panoramax.xyz/api/search?limit=800&bbox=%.6f,%.6f,%.6f,%.6f" % (a, c, b, d), 1.2, "lock-street"))
            for f in said["features"]:
                q = f["properties"]
                if (q.get("pers:interior_orientation") or {}).get("field_of_view") != 360 or q.get("view:azimuth") is None:
                    continue
                at = np.array(sources.L93.forward(*np.radians(f["geometry"]["coordinates"][:2])))
                if box[0] < at[0] < box[2] and box[1] < at[1] < box[3]:
                    self.pictures.append(dict(at=at, z=self.look(self.ground, at[None])[0] + EYE, turn=float(q["view:azimuth"]), year=(q.get("datetime") or "")[:4], open="etalab" in (q.get("license") or ""), url=f["assets"]["hd"]["href"], small=f["assets"]["sd"]["href"],
                                              wide=int((q.get("exif") or {}).get("Exif.Photo.PixelXDimension") or 5760)))

    def look(self, field, at):
        row, col = ((self.box[3] - at[:, 1]) * 2).astype(int), ((at[:, 0] - self.box[0]) * 2).astype(int)
        return field[row.clip(0, field.shape[0] - 1), col.clip(0, field.shape[1] - 1)]

    def sees(self, p, points):
        """Which share of these points (n, 3) one sees from a picture."""
        t = np.linspace(.03, .97, 90)[:, None]
        n = 0
        for q in points:
            d = np.hypot(*(q[:2] - p["at"]))
            way = p["at"] + (q[:2] - p["at"]) * t
            z = p["z"] + (q[2] - p["z"]) * t[:, 0]
            n += (self.look(self.top, way) < z + .3)[t[:, 0] * d < d - 3].all()
        return n / len(points)


def pixels(p, points, url="url"):
    """What a picture shows at these points (..., 3)."""
    if url + " pic" not in p:
        p[url + " pic"] = np.asarray(Image.open(io.BytesIO(fetched(p[url], .2, "lock-pictures"))).convert("RGB"))
    pic = p[url + " pic"]
    h, w = pic.shape[:2]
    d = points - np.array([*p["at"], p["z"]])
    side = np.degrees(np.arctan2(d[..., 0], d[..., 1])) - p["turn"]
    up = np.degrees(np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1])))
    c, r = ((side + 180) % 360) / 360 * w - .5, (90 - up) / 180 * h - .5
    c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int).clip(0, h - 2)
    a, b = (c - c0)[..., None], (r - r0)[..., None].clip(0, 1)
    get = lambda i, j: pic[i, j % w].astype(float)
    return ((get(r0, c0) * (1 - a) + get(r0, c0 + 1) * a) * (1 - b) + (get(r0 + 1, c0) * (1 - a) + get(r0 + 1, c0 + 1) * a) * b).astype(np.uint8)


def clear(best, points, tries=9):
    """The best of these pictures again, now that their small versions tell how many leaves stand before the building: the scan has no trees. points: a grid on it (n, 3), or a function of the picture that gives one."""
    best = sorted(best, key=lambda p: -p["score"])[:tries]
    for p in best:
        c = pixels(p, points(p) if callable(points) else points, "small").astype(float)
        light = c.mean(axis=-1)
        leaves = (c[..., 1] > c[..., 0] * 1.04) & (c[..., 1] > c[..., 2] * 1.1) | (light < 38)
        p["score"] *= (1 - leaves.mean()) ** 3 * (.5 if light.mean() < 60 else 1)
    return sorted(best, key=lambda p: -p["score"])


def house(name):
    """Outline, foot and top (m above the sea) of a house, and its surroundings."""
    name, _, at = name.partition("@")
    if at:
        x, z = (float(q) for q in at.split(","))
        x, y = 652000 + x, 6861800 - z
    else:
        import churches_parish  # noqa: F401  (it wants to be the first)
        import tower_blocks
        x, y = next(g[:2] for g in tower_blocks.GROUPS.values() if any(name in k for k in g[3]))
    homes = register((int(x) - 150, int(y) - 150, int(x) + 150, int(y) + 150))
    g = next(g for k, (g, _) in homes.items() if k.endswith(name))
    c = np.array(g.centroid.coords[0])
    place = Place(*c)
    ring = np.array(max(shapely.get_parts(g), key=lambda q: q.area).exterior.coords)
    around = place.look(place.ground, np.array([shapely.LineString(ring).offset_curve(0).interpolate(t, normalized=True).coords[0] for t in np.arange(20) / 20]))
    v, u = np.mgrid[ring[:, 1].min():ring[:, 1].max():1.0, ring[:, 0].min():ring[:, 0].max():1.0]
    inside = np.stack([u.ravel(), v.ravel()], axis=1)[shapely.contains_xy(g, u.ravel(), v.ravel())]
    return g, float(np.median(around)), float(np.percentile(place.look(place.top, inside), 80)), place


def framed(p, middle, foot, top, wide, outline=None, high=820):
    """A picture as a camera with a shifting lens sees it: upright stays upright."""
    d = middle - p["at"]
    far = np.hypot(*d)
    d = d / far
    side = np.array([d[1], -d[0]])
    if outline is not None:                                                  # the near edge of the roof stands higher in the picture
        top = p["z"] + max((outline[2] - p["z"]) * far / max((q - p["at"]) @ d, far / 2) for q in outline[0]) + 2
    s = high / (top - foot)
    w = int(wide * s)
    v, u = np.mgrid[:high, :w]
    at = np.empty((high, w, 3))
    at[..., :2] = middle + ((u - w / 2) / s)[..., None] * side
    at[..., 2] = top - v / s
    im = Image.fromarray(pixels(p, at))
    if outline is not None:
        draw = ImageDraw.Draw(im)
        for z in outline[1:]:
            line = []
            for q in outline[0]:
                r = q - p["at"]
                k = far / max(r @ d, .5)
                line.append(((r @ side) * k * s + w / 2, (top - p["z"] - (z - p["z"]) * k) * s))
            draw.line(line, fill=(255, 230, 0), width=1)
    ImageDraw.Draw(im).text((5, 4), "%s, %.0f m away, from %s%s" % (p["year"], far, "N NE E SE S SW W NW".split()[int(np.degrees(np.arctan2(*-d)) % 360 / 45 + .5) % 8], "" if p["open"] else " (CC BY-SA)"), fill=(255, 255, 255), font=font(17),
                            stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def sheet(ims, out, across=1700):
    rows, row = [], []
    for im in ims:
        if row and sum(q.width + 6 for q in row) + im.width > across:
            rows.append(row)
            row = []
        row.append(im)
    rows += [row] if row else []
    full = Image.new("RGB", (max(sum(q.width + 6 for q in r) for r in rows), sum(max(q.height for q in r) + 6 for r in rows)))
    y = 0
    for r in rows:
        x = 0
        for q in r:
            full.paste(q, (x, y))
            x += q.width + 6
        y += max(q.height for q in r) + 6
    full.save(out, quality=88)


def views(out, count, what):
    if "," in what and "@" not in what:
        x, z, tall, *wide = (float(q) for q in what.split(","))
        c = np.array([652000 + x, 6861800 - z])
        place = Place(*c, 150)
        foot = float(place.look(place.ground, c[None])[0])
        top, g = foot + tall, shapely.Point(c).buffer((wide or [tall])[0] / 2, quad_segs=1)
        ring = None
    else:
        g, foot, top, place = house(what)
        c, ring = np.array(g.centroid.coords[0]), np.array(max(shapely.get_parts(g), key=lambda q: q.area).exterior.coords)
    tall, wide = top - foot, np.sqrt(4 * shapely.minimum_bounding_circle(g).area / np.pi)
    ends = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]
    best = []
    for p in place.pictures:
        d = np.hypot(*(p["at"] - c))
        if d < wide / 2 + 3 or g.contains(shapely.Point(p["at"])):
            continue
        near = min(ends, key=lambda q: np.hypot(*(q - p["at"])))
        seen = place.sees(p, [np.array([*(c + (q - c) * .9), foot + tall * k]) for q in ends if np.hypot(*(q - p["at"])) < d + 2 for k in (.3, .6, .95)] + [np.array([*near, foot + tall * .15])])
        p["score"] = seen * np.exp(-np.log(d / max(.9 * tall, .8 * wide, 12)) ** 2 / .8) * (1 if p["open"] else .85) * (1 if p["wide"] > 6000 else .8)
        best.append(p)
    turns = {}
    for p in sorted(best, key=lambda p: -p["score"]):                        # the best few of every direction
        turns.setdefault(int(np.degrees(np.arctan2(*(p["at"] - c))) % 360 // 45), []).append(p)
    k = np.stack(np.meshgrid(np.linspace(-.35, .35, 24), np.linspace(.12, .95, 40)), axis=-1)

    def across(p):
        d = (c - p["at"]) / np.hypot(*(c - p["at"]))
        return np.concatenate([c + k[..., :1] * wide * [d[1], -d[0]], foot + k[..., 1:] * tall], axis=-1)
    best = sorted((p for few in turns.values() if few[0]["score"] > .04 for p in clear(few, across, 5)), key=lambda p: -p["score"])
    chosen = []
    for p in best:
        turn = lambda q: np.degrees(np.arctan2(*(q["at"] - c)))
        if p["score"] > .04 and all(abs((turn(p) - turn(q) + 180) % 360 - 180) > min(50, 200 / int(count)) for q in chosen):
            chosen.append(p)
            if len(chosen) == int(count):
                break
    print(what, len(place.pictures), "pictures all around;", ["%.2f" % p["score"] for p in chosen], "foot %.1f, top %.1f m above the sea" % (foot, top))
    ims = [framed(p, c, foot - .06 * tall - 1, top + .12 * tall + 1, wide * 1.35 + 4, ring is not None and (ring, foot, top) or None) for p in chosen]
    if ims:
        sheet(ims, out)


def around(out, at, count=2):
    x, z = (float(q) for q in at.split(","))
    c = np.array([652000 + x, 6861800 - z])
    place = Place(*c, 90)
    ims, w, h = [], 1900, 560
    for p in sorted(place.pictures, key=lambda p: np.hypot(*(p["at"] - c)))[:int(count)]:
        to = np.degrees(np.arctan2(*(c - p["at"])))
        v, u = np.mgrid[:h, :w]
        side, up = np.radians(to + (u / w - .5) * 240), np.radians(42 - v / w * 240)
        d = np.stack([np.sin(side) * np.cos(up), np.cos(side) * np.cos(up), np.sin(up)], axis=-1)
        im = Image.fromarray(pixels(p, np.array([*p["at"], p["z"]]) + d))
        draw = ImageDraw.Draw(im)
        for k in range(int(to) - 120, int(to) + 121):
            if k % 10 == 0:
                i = (k - to + 120) / 240 * w
                draw.line([(i, h - 12), (i, h)], fill=(255, 230, 0), width=2)
                draw.text((i, h - 14), "%d" % (k % 360), fill=(255, 230, 0), font=font(13), anchor="mb", stroke_width=2, stroke_fill=(0, 0, 0))
        draw.line([(w / 2, 0), (w / 2, 26)], fill=(255, 0, 120), width=3)
        draw.text((5, 4), "%s, from %.1f,%.1f, %.0f m away" % (p["year"], p["at"][0] - 652000, 6861800 - p["at"][1], np.hypot(*(p["at"] - c))), fill=(255, 255, 255), font=font(17), stroke_width=2, stroke_fill=(0, 0, 0))
        ims.append(im)
    if ims:
        sheet(ims, out, 1000)


def flat(place, a, b, foot, top, scale, skip=0, margin=2.0):
    """The wall from a to b (left to right for who stands before it), laid flat."""
    l = np.hypot(*(b - a))
    along = (b - a) / l
    out = np.array([along[1], -along[0]])
    test = [np.array([*(a + along * l * k + out * .5), foot + (top - foot) * h]) for k in (.1, .5, .9) for h in (.15, .5, .95)]
    best = []
    for p in place.pictures:
        r = p["at"] - (a + b) / 2
        d = np.hypot(*r)
        if r @ out < 4 or r @ out / d < .3:
            continue
        p["score"] = place.sees(p, test) * (r @ out / d) ** .7 / (1 + (d / max(top - foot, l, 15)) ** 2) * (1 if p["wide"] > 6000 else .8)
        best.append(p)
    best = [p for p in best if p["score"] > .03]
    k = np.stack(np.meshgrid(np.linspace(.04, .96, 24), np.linspace(.1, .96, 40)), axis=-1)
    best = clear(best, np.concatenate([a + k[..., :1] * l * along, foot + k[..., 1:] * (top - foot)], axis=-1), 10 + 2 * skip)[skip:skip + 1]
    if not best:
        return None
    p = best[0]
    w, h = int((l + 2 * margin) * scale), int((top - foot + 2 * margin) * scale)
    v, u = np.mgrid[:h, :w]
    at = np.empty((h, w, 3))
    at[..., :2] = a + ((u + .5) / scale - margin)[..., None] * along
    at[..., 2] = top + margin - (v + .5) / scale
    im = Image.fromarray(pixels(p, at))
    draw = ImageDraw.Draw(im)
    for k in range(0, int(top - foot) + 1, 10 if top - foot > 25 else 2):
        y = (top + margin - foot - k) * scale
        draw.line([(0, y), (14, y)], fill=(255, 230, 0), width=2)
        draw.line([(w - 14, y), (w, y)], fill=(255, 230, 0), width=2)
        draw.text((16, y), "%d" % k, fill=(255, 230, 0), font=font(13), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))
    for k in range(0, int(l) + 1, 10 if l > 25 else 2):
        draw.line([((k + margin) * scale, h - 14), ((k + margin) * scale, h)], fill=(255, 230, 0), width=2)
    face = "N NE E SE S SW W NW".split()[int(np.degrees(np.arctan2(*out)) % 360 / 45 + .5) % 8]
    draw.text((5, 4), "%s side, %.1f m, %s, %.0f m away" % (face, l, p["year"], np.hypot(*(p["at"] - (a + b) / 2))), fill=(255, 255, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def faces(out, *names):
    ims = []
    for name in names:
        g, foot, top, place = house(name)
        ring = np.array(shapely.geometry.polygon.orient(g.minimum_rotated_rectangle, -1.0).exterior.coords)
        print(name, "%.1f to %.1f m above the sea, sides" % (foot, top), " ".join("%.1f" % np.hypot(*d) for d in np.diff(ring, axis=0)))
        for b, a in zip(ring[:-1], ring[1:]):
            im = flat(place, a, b, foot, top, 11)
            if im:
                ImageDraw.Draw(im).text((5, 22), name, fill=(255, 255, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0))
                ims.append(im)
    if ims:
        sheet(ims, out, 2000)


def face(out, a, b, low, high, skip=0):
    a, b = (np.array([652000 + float(q.split(",")[0]), 6861800 - float(q.split(",")[1])]) for q in (a, b))
    c = (a + b) / 2
    place = Place(*c, 150)
    n = np.array([(b - a)[1], -(b - a)[0]]) / np.hypot(*(b - a))
    foot = float(place.look(place.ground, (c + n * 3)[None])[0])
    im = flat(place, a, b, foot + float(low), foot + float(high), min(1500 / np.hypot(*(b - a)), 1100 / (float(high) - float(low))), int(skip))
    if im is None:
        sys.exit("no picture sees it")
    im.save(out, quality=90)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
