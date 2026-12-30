"""A workbench for famous buildings: looks at a place, at photos of it, and at its model, without baking anything.

    python tools/paris/lab.py plan OUT.png X Z HALF [ANGLE] [ID...]     photo and laser scan with the register's outlines, turned by ANGLE; prints corners and heights
    python tools/paris/lab.py before OUT.png X Z HALF [ID...]            IGN's aerial photos of 1950-65, 1965-80 and 2000-05 with the outlines of today: what was there in 1984? To look at only
    python tools/paris/lab.py photos OUT.jpg COUNT "words" ["words"...]  thumbnails from Wikimedia Commons, to look at (nothing of them goes into the game).
                                                                         "Category:..." lists one: that works when the search is busy
    python tools/paris/lab.py photo OUT.jpg "TITLE" WIDTH [L T R B]        one of them, larger, or a part of it (shares from 0 to 1)
    python tools/paris/lab.py view OUT.png NAME VIEW [VIEW...]            the model, drawn by Blender. VIEW: turn:height:size[:u:v:w], in local coordinates;
                                                                         turn 0 looks at the side that faces along u. size: metres across the picture
    python tools/paris/lab.py row OUT.png NAME[:turn[:height[:size]]] ...   small models side by side, a picture each
    python tools/paris/lab.py spots OUT.png HALF NAME:X:Z ...              small places on the photo from above, with the heights of the scan

X, Z are the game's coordinates (docs/LANDMARKS.md). ANGLE is that of PLACES: degrees from the east to the local axis u. `python` is tools/paris/.venv/bin/python.
"""
import io
import json
import math
import os
import pickle
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.error
import urllib.request

import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont

import sources
from churches import rotate_plan

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = next((f for f in ("/System/Library/Fonts/Helvetica.ttc", "C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists(f)), None)
font = lambda size: ImageFont.truetype(FONT, size) if FONT else ImageFont.load_default()


def register(box):
    """The buildings of the register in a box: {end of the name: (outline, properties)}."""
    sources.look_at(box)
    out = {}
    for g, q in sources.layer("batiment"):
        out[q["cleabs"][-16:]] = shapely.union_all([shapely.Polygon([c[:2] for c in part[0]], [[c[:2] for c in hole] for hole in part[1:]]) for part in g["coordinates"]]), q
    return out


def homes_near(x, y, r):
    """The buildings that the bake knows there, as make_landmarks hands them on."""
    with open(os.path.join(sources.RAW, "homes.pickle"), "rb") as f:
        homes = pickle.load(f)
    near = shapely.Point(x, y).buffer(r)
    return [h for h in homes if h[0].intersects(near)]


def plan(out, x, z, half, angle=0.0, *ids):
    X, Y, half, a = 652000 + float(x), 6861800 - float(z), float(half), np.radians(float(angle))
    turn = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])                    # to local
    local = lambda q: rotate_plan(np.asarray(q, float) - [X, Y], turn)
    r = int(half * 1.5) + 2
    area = (int(X) - r, int(Y) - r, int(X) + r, int(Y) + r)
    ground, tall = sources.heights("MNT", area), sources.heights("MNH", area)
    px = 900
    s = px / (2 * half)
    v, u = np.mgrid[:px, :px]
    at = np.stack([(u + .5) / s - half, half - (v + .5) / s], axis=-1) @ turn + [X, Y]
    row, col = ((area[3] - at[..., 1]) * 2).astype(int), ((at[..., 0] - area[0]) * 2).astype(int)
    G, H = np.nan_to_num(ground)[row, col], np.nan_to_num(tall)[row, col]
    base = float(np.median(np.nan_to_num(ground)[tall < 1])) if (tall < 1).any() else float(np.nanmedian(ground))
    # The photo.
    pic = np.zeros((px, px, 3), np.uint8)
    for f in os.listdir(sources.RAW):
        if f.startswith("photo_") and f.endswith(".jpg"):
            i, j = (int(q) for q in f[6:-4].split("_"))
            if i < area[2] and i + 1000 > area[0] and j < area[3] and j + 1000 > area[1]:
                with Image.open(os.path.join(sources.RAW, f)) as p:
                    k = p.width / 1000
                    x0, y0 = max(int((area[0] - i) * k), 0), max(int((j + 1000 - area[3]) * k), 0)
                    crop = np.asarray(p.crop((x0, y0, min(int((area[2] - i) * k), p.width), min(int((j + 1000 - area[1]) * k), p.height))).convert("RGB"))
                c, r_ = ((at[..., 0] - i) * k).astype(int) - x0, ((j + 1000 - at[..., 1]) * k).astype(int) - y0
                ok = (c >= 0) & (r_ >= 0) & (c < crop.shape[1]) & (r_ < crop.shape[0])
                pic[ok] = crop[r_[ok], c[ok]]
    top = H + G - base
    shade = np.clip(top / max(np.percentile(top, 99.5), 5), 0, 1)
    gy, gx = np.gradient(top)
    light = np.clip(.75 + (gx + gy) * .25, .35, 1.15)
    import colorsys
    lut = np.array([colorsys.hsv_to_rgb(.66 * (1 - t), .75, .95) for t in np.linspace(0, 1, 256)])
    scan = np.where(H[..., None] > 1, lut[(shade * 255).astype(int)] * light[..., None], .25 + .1 * light[..., None])
    scan = (np.clip(scan, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray(np.concatenate([pic, scan], axis=1))
    d = ImageDraw.Draw(im)
    put = lambda q, k=0: [((a_ + half) * s + k * px, (half - b_) * s) for a_, b_ in q]
    homes = register(area)
    said = []
    for k, (g, q) in sorted(homes.items(), key=lambda e: -e[1][0].area):
        g = shapely.transform(g, local)
        if not g.intersects(shapely.box(-half, -half, half, half)):
            continue
        wanted = any(k.endswith(i) for i in ids)
        for part in shapely.get_parts(g):
            for ring in (part.exterior, *part.interiors):
                for side in (0, 1):
                    d.line(put(ring.coords, side), fill=(255, 40, 40) if wanted else (255, 230, 60), width=2 if wanted or not ids else 1)
        c = g.representative_point()
        d.text(put([(c.x, c.y)])[0], k[-6:].lstrip("0"), fill=(255, 255, 255), font=font(15), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0))
        if wanted or not ids and g.area > 60 and c.distance(shapely.Point(0, 0)) < half:
            in_ = shapely.contains_xy(g, *(np.stack([(u + .5) / s - half, half - (v + .5) / s])).reshape(2, -1)).reshape(px, px)
            hs = np.percentile(top[in_], (10, 50, 90, 99)) if in_.any() else [0] * 4
            simple = shapely.get_parts(g.simplify(.6))
            said.append("%s %s, %.0f m2, register %s m high, %s floors; roofs at %s m (10, 50, 90, 99%%)" % (k, q.get("nature"), g.area, q.get("hauteur"), q.get("nombre_d_etages"), " ".join("%.1f" % h for h in hs)))
            if wanted:                                                                     # how high the street lies around it
                line = shapely.transform(max(simple, key=lambda p: p.area).exterior.buffer(4).exterior, lambda q: q @ turn + [X, Y])
                at_ = np.array([line.interpolate(t, normalized=True).coords[0] for t in np.arange(16) / 16])
                near = local(at_)
                z = np.nan_to_num(ground)[((area[3] - at_[:, 1]) * 2).astype(int).clip(0, ground.shape[0] - 1), ((at_[:, 0] - area[0]) * 2).astype(int).clip(0, ground.shape[1] - 1)]
                said.append("   street at " + " ".join("%.0f,%.0f: %.1f" % (a_, b_, c_) for (a_, b_), c_ in zip(near, z)))
            if wanted or len(homes) < 12:
                said += ["   " + " ".join("%.1f,%.1f" % tuple(c) for c in ring.coords[:-1]) for part in simple for ring in (part.exterior, *part.interiors)]
    step = next(t for t in (5, 10, 20, 50) if half / t < 9)
    for t in np.arange(-(half // step) * step, half, step):
        for side in (0, 1):
            d.line(put([(t, -half), (t, half)], side), fill=(120, 200, 255) if t else (255, 0, 255), width=1)
            d.line(put([(-half, t), (half, t)], side), fill=(120, 200, 255) if t else (255, 0, 255), width=1)
            d.text(put([(t, -half)], side)[0], "%d" % t, fill=(255, 255, 255), font=font(13), anchor="mb", stroke_width=2, stroke_fill=(0, 0, 0))
            d.text(np.add(put([(-half, t)], side)[0], (3, 0)).tolist(), "%d" % t, fill=(255, 255, 255), font=font(13), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0))
    # How high the scan has it, between the lines.
    for a_ in np.arange(-half + step / 2, half, step):
        for b_ in np.arange(-half + step / 2, half, step):
            i, j = int((half - b_) * s), int((a_ + half) * s)
            w = max(int(s * .8), 1)
            here = top[max(i - w, 0):i + w, max(j - w, 0):j + w]
            if H[i, j] > 1:
                d.text((j + px, i), "%.1f" % np.median(here), fill=(0, 0, 0), font=font(12), anchor="mm")
    im.save(out)
    print("middle %.2f, %.2f, ground %.2f m above the sea, u points %.1f degrees from the east" % (X, Y, base, float(angle)))
    print("\n".join(said))


def before(out, x, z, half, *ids):
    X, Y, half, px = 652000 + float(x), 6861800 - float(z), float(half), 700
    x0, y1 = X - half, Y + half
    homes = {k: g for k, (g, _) in register((int(x0) - 1, int(Y - half) - 1, int(X + half) + 1, int(y1) + 1)).items()}
    im = Image.new("RGB", (3 * px, px))
    d = ImageDraw.Draw(im)
    for i, years in enumerate((".1950-1965", ".1965-1980", "2000-2005")):
        url = "https://data.geopf.fr/wms-r/wms?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=ORTHOIMAGERY.ORTHOPHOTOS%s&STYLES=&CRS=EPSG:2154&BBOX=%.2f,%.2f,%.2f,%.2f&WIDTH=%d&HEIGHT=%d&FORMAT=image/png" % (
            years, x0, Y - half, X + half, y1, px, px)
        im.paste(Image.open(io.BytesIO(fetched(url))).convert("RGB"), (i * px, 0))
        for k, g in homes.items():
            wanted = any(k.endswith(q) for q in ids)
            for part in shapely.get_parts(g):
                line = [((a - x0) / (2 * half) * px, (y1 - b) / (2 * half) * px) for a, b, *_ in part.exterior.coords]
                for (a, b), (c, e) in zip(line[:-1], line[1:]):
                    if min(a, c) >= 0 and max(a, c) < px:                                     # not over into the next photo
                        d.line([(a + i * px, b), (c + i * px, e)], fill=(255, 40, 40) if wanted else (255, 230, 60), width=2 if wanted else 1)
        d.text((i * px + 8, 8), years.strip("."), fill=(255, 255, 255), font=font(22), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(out)


def spots(out, half, *places):
    """A contact sheet of small places, NAME:x:z each: the photo from above, and beside it how high the scan has it. A cross marks the place, a line every 5 m."""
    half, px = float(half), 480
    s = px / (2 * half)
    cells = []
    for place in places:
        name, x, z = place.split(":")
        X, Y = 652000 + float(x), 6861800 - float(z)
        r = int(half) + 3
        area = (int(X) - r, int(Y) - r, int(X) + r, int(Y) + r)
        ground, tall = sources.heights("MNT", area), sources.heights("MNH", area)
        v, u = np.mgrid[:px, :px]
        a, b = X + (u + .5) / s - half, Y + half - (v + .5) / s
        pic = np.zeros((px, px, 3), np.uint8)
        for f in os.listdir(sources.RAW):
            if f.startswith("photo_") and f.endswith(".jpg"):
                i, j = (int(q) for q in f[6:-4].split("_"))
                f = os.path.join(sources.RAW, f)
                if i < area[2] and i + 1000 > area[0] and j < area[3] and j + 1000 > area[1]:
                    with Image.open(f) as p:
                        k = p.width / 1000
                        x0, y0 = max(int((area[0] - i) * k), 0), max(int((j + 1000 - area[3]) * k), 0)
                        crop = np.asarray(p.crop((x0, y0, min(int((area[2] - i) * k), p.width), min(int((j + 1000 - area[1]) * k), p.height))).convert("RGB"))
                    c, w = ((a - i) * k).astype(int) - x0, ((j + 1000 - b) * k).astype(int) - y0
                    ok = (c >= 0) & (w >= 0) & (c < crop.shape[1]) & (w < crop.shape[0])
                    pic[ok] = crop[w[ok], c[ok]]
        row, col = ((area[3] - b) * 2).astype(int), ((a - area[0]) * 2).astype(int)
        H = np.nan_to_num(tall)[row, col]
        shade = (np.clip(H / 12, 0, 1) * 255).astype(np.uint8)
        im = Image.fromarray(pic)
        small = Image.fromarray(np.stack([shade, shade, 255 - shade // 2], axis=-1)).resize((px // 4, px // 4))
        im.paste(small, (px - px // 4, 0))
        d = ImageDraw.Draw(im)
        for t in np.arange(-(half // 5) * 5, half, 5):
            d.line([((t + half) * s, px - 8), ((t + half) * s, px)], fill=(255, 255, 0), width=2)
            d.line([(0, (t + half) * s), (8, (t + half) * s)], fill=(255, 255, 0), width=2)
        for o in (0,):
            c = o + half * s
            d.line([(c - 9, half * s), (c + 9, half * s)], fill=(255, 0, 90), width=2)
            d.line([(c, half * s - 9), (c, half * s + 9)], fill=(255, 0, 90), width=2)
        near = np.hypot(a - X, b - Y) < min(half, 8)
        k = np.argmax(np.where(near, H, -1))
        base = float(np.nanmedian(ground[r * 2 - 10:r * 2 + 10, r * 2 - 10:r * 2 + 10]))
        d.text((4, 3), "%s  %.1f" % (name, base), fill=(255, 255, 255), font=font(16), stroke_width=2, stroke_fill=(0, 0, 0))
        print("%-14s %.1f, %.1f  ground %.2f, highest within 8 m: %.1f m at %+.1f, %+.1f (east, north)" % (name, X, Y, base, H.ravel()[k], a.ravel()[k] - X, b.ravel()[k] - Y))
        cells.append(im)
    across = 4
    sheet = Image.new("RGB", (across * (px + 6), -(-len(cells) // across) * (px + 6)))
    for i, im in enumerate(cells):
        sheet.paste(im, (i % across * (px + 6), i // across * (px + 6)))
    sheet.save(out)


AGENT = {"User-Agent": "landmark-lab/1.0 (python-urllib)"}


def fetched(url, pause=.7, queue="lock"):
    """What the archive answers, kept on disk so that nothing is asked twice; one request at a time, and as slowly as it wishes. queue: an archive that has nothing to do with the others gets its own."""
    import fcntl
    import hashlib
    where = os.path.join(sources.RAW, "commons")
    os.makedirs(where, exist_ok=True)
    kept = os.path.join(where, hashlib.sha1(url.encode()).hexdigest())
    if os.path.exists(kept):
        with open(kept, "rb") as f:
            return f.read()
    with open(os.path.join(where, queue), "w") as turn:
        fcntl.flock(turn, fcntl.LOCK_EX)
        for k in range(5):
            time.sleep(pause)
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                    said = r.read()
            except urllib.error.HTTPError as e:
                if e.code != 429 or k == 4:
                    raise
                time.sleep(min(int(e.headers.get("Retry-After") or 15), 90))
                continue
            if said[:200].count(b'"error"') and k < 4:
                time.sleep(4 * (k + 1))
                continue
            break
    if b'"error"' not in said[:200]:
        with open(kept, "wb") as f:
            f.write(said)
    return said


def photos(out, count, *words):
    """The first pictures Commons finds for each of these words."""
    tiles = []
    for w in words:
        ask = {"action": "query", "format": "json", "gsrlimit": int(count), "prop": "imageinfo", "iiprop": "url|size", "iiurlwidth": 960}            # one of the sizes the archive keeps ready: others are refused with 429 after a few
        if w.startswith("Category:"):
            ask.update(generator="categorymembers", gcmtitle=w, gcmtype="file", gcmlimit=int(count))
        else:
            ask.update(generator="search", gsrsearch=w + " filetype:bitmap", gsrnamespace=6)
        said = json.loads(fetched("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(ask)))
        if "error" in said:
            print(w, said["error"].get("info"))
        pages = said.get("query", {}).get("pages", {})
        print("%s: %d" % (w, len(pages)))
        for p in sorted((p for p in pages.values() if "imageinfo" in p), key=lambda p: p.get("index", 0)):
            tiles.append((p["title"][5:], p["imageinfo"][0]["thumburl"]))

    def fetch(t):
        try:
            return Image.open(io.BytesIO(fetched(t[1], .15))).convert("RGB")
        except OSError as e:
            print("  ", t[0], e)
    found = [(t[0], p) for t in tiles if (p := fetch(t))]
    # In rows of the same height.
    wide, high, rows, row = 1700, 330, [], []
    for t, p in found:
        p = p.resize((max(int(p.width * high / p.height), 1), high))
        if sum(q.width for _, q in row) + p.width > wide and row:
            rows.append(row)
            row = []
        row.append((t, p))
    rows += [row] if row else []
    if not rows:
        print("nothing found: fewer words help")
        return
    im = Image.new("RGB", (wide, len(rows) * (high + 16)))
    d = ImageDraw.Draw(im)
    for j, row in enumerate(rows):
        x = 0
        for t, p in row:
            im.paste(p, (x, j * (high + 16) + 16))
            d.text((x + 2, j * (high + 16) + 1), t[:p.width // 7], fill=(255, 255, 255), font=font(12))
            x += p.width + 4
    im.save(out, quality=88)
    print(len(found), "pictures")


def photo(out, title, wide=1600, *part):
    """One picture of Commons in a size of its own; part: left, top, right, bottom as shares of it."""
    ask = {"action": "query", "format": "json", "titles": "File:" + title.removeprefix("File:"), "prop": "imageinfo", "iiprop": "url|size", "iiurlwidth": int(wide)}
    info = next(iter(json.loads(fetched("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(ask)))["query"]["pages"].values()))["imageinfo"][0]
    im = Image.open(io.BytesIO(fetched(info["thumburl"]))).convert("RGB")
    if part:
        im = im.crop(tuple(int(float(p) * s) for p, s in zip(part, im.size * 2)))
    im.save(out, quality=90)
    print(info["width"], info["height"], "->", im.size)


def model(name):
    """Triangles of a landmark in its local coordinates, as make_landmark gets them, with a colour each."""
    import bake as K
    module = next(m for m, k in K.to_build() if k == name)
    K.ND.Model.people = K.figures.who(module)
    if module is K.ND:
        x, y, angle, ground = *K.ND.ORIGIN, math.degrees(math.atan2(*K.ND.AXIS[::-1])), K.ND.GROUND
    elif module is K.LV:
        x, y, angle, ground = *module.O, 0, module.GROUND
    else:
        x, y, angle, ground = module.PLACES[name][:4]
    if module is K.CH:
        x, y = 652000 + x, 6861800 - y
    at = K.MIDDLE.get(name) or (x, y)
    homes = homes_near(*at, 350)
    survey = {k: g for k, (g, _) in register((int(at[0]) - 350, int(at[1]) - 350, int(at[0]) + 350, int(at[1]) + 350)).items()}
    if module is K.ND:
        p, n, f, _ = module.build()
        there, gone = module.outline(), []
    elif module is K.LV:
        ground_at = K.Everywhere()
        p, n, f, _, there, _ = module.build(lambda q: ground_at.at(np.zeros(len(q), int), q[:, 0], q[:, 1]))
        gone = [i for i, (g, _) in enumerate(homes) if g.intersection(there.buffer(1)).area > .4 * g.area]
    else:
        p, n, f, there, gone = module.build(name, homes) if module is K.CH else module.build(name, homes, survey)
    a = np.radians(angle)
    back = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    p, n = (p - [x, y, ground]) @ back.T, n @ back.T
    mean = {**K.MIDDLE_COLOR, K.SLATE: (.105, .11, .125), K.ZINC: (.42, .43, .44), K.CONCRETE: (.40, .39, .37)}
    color = np.array([np.multiply(c, mean.get(s, (.4, .4, .4)) if style == K.SURFACE else 1) for s, c, style in (K.FINISH[k] for k in range(len(K.FINISH)))])
    rough = np.array([.9 if K.FINISH[k][2] == K.SURFACE else K.FINISH[k][0] for k in range(len(K.FINISH))])
    plan_ = shapely.transform(there, lambda q: rotate_plan(q - [x, y], back[:2, :2]))
    others = [shapely.transform(g, lambda q: rotate_plan(q - [x, y], back[:2, :2])) for i, (g, _) in enumerate(homes) if i not in gone and g.distance(there) < 60]
    print("%s: %d triangles, %.1f m high, replaces %d houses" % (name, len(p), p[..., 2].max(), len(gone)))
    return dict(p=p.astype(np.float32), n=n.astype(np.float32), c=color[f].astype(np.float32), r=rough[f].astype(np.float32), stands=plan_, others=others)


def view(out, name, *views, size=None, across=None):
    m = model(name) if isinstance(name, str) else name
    with tempfile.TemporaryDirectory() as t:
        np.savez(os.path.join(t, "m.npz"), **{k: m[k] for k in "pncr"})
        size = size or ((1000, 700) if len(views) > 1 else (1500, 1000))
        with open(os.path.join(t, "views.json"), "w") as f:
            json.dump(dict(size=size, views=[[float(q) for q in v.split(":")] for v in views]), f)
        r = subprocess.run(["blender", "--background", "--factory-startup", "--python", os.path.join(HERE, "lab_blender.py"), "--", t], capture_output=True, text=True)
        ims = [os.path.join(t, "%d.png" % i) for i in range(len(views))]
        if not all(os.path.exists(i) for i in ims):
            sys.exit(r.stdout[-3000:] + r.stderr[-3000:])
        ims = [Image.open(i).convert("RGB") for i in ims]
        across = across or (1 if len(ims) == 1 else 2)
        sheet = Image.new("RGB", (size[0] * across, size[1] * ((len(ims) + across - 1) // across)))
        for i, im in enumerate(ims):
            sheet.paste(im, (i % across * size[0], i // across * size[1]))
        sheet.save(out)


def row(out, *names):
    """Several small models in one picture, each seen from a front corner. NAME or NAME:turn[:height[:size]]."""
    parts, views = [], []
    for k, name in enumerate(names):
        name, *more = name.split(":")
        m = model(name)
        q = m["p"].reshape(-1, 3)
        low, high = q.min(axis=0), q.max(axis=0)
        low[2] = max(low[2], -.5)
        turn, up, size = (float(v) for v in (*more, *(35, 14, 0)[len(more):]))
        size = size or max((high - low)[2] * 1.12 * 1.25, (high - low)[:2].max() * 1.3)
        middle = (low + high) / 2
        views.append("%f:%f:%f:%f:%f:%f" % (turn, up, size, middle[0] + 90 * k, middle[1], middle[2]))
        parts.append({**m, "p": m["p"] + [90 * k, 0, 0]})
        print("%-20s %6d triangles, %.1f m high, %.1f x %.1f" % (name, len(m["p"]), high[2], *(high - low)[:2]))
    view(out, {k: np.concatenate([p[k] for p in parts]) for k in "pncr"}, *views, size=(480, 560), across=min(len(names), 5))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
