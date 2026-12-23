"""Draws the names of shops, streets and avenues into one picture, signs.png.

  blender --background --python tools/blender/signs.py -- <dir with the fonts> <scripts/world/sign_names.gd> <out .png>

The lists come from sign_names.gd (or paris_names.gd, which has only shops). Every cell is 512 x 64 pixels and holds the distance to the
edge of the letters: 0.5 on the edge, brighter inside. Letters stay sharp however close you stand.

Fonts, all free (SIL Open Font License), from github.com/google/fonts: see FONTS.
"""
import os, re, sys
import bpy
import numpy as np

FONTS_DIR, LISTS, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
# file, how wide the letters are drawn, extra weight
FONTS = [("BebasNeue-Regular", 1.0), ("Lobster-Regular", 1.0), ("AbrilFatface-Regular", 1.0), ("FjallaOne-Regular", 1.1), ("AlfaSlabOne-Regular", .92),
         ("Limelight-Regular", 1.0), ("Righteous-Regular", 1.0), ("OleoScript-Bold", 1.0), ("Oswald", 1.05), ("PlayfairDisplaySC-Bold", 1.0)]
STREET = "FjallaOne-Regular"
W, H, COLUMNS, ROWS = 512, 64, 4, 32
OVER = 4               # drawn this much larger first
REACH = 6.0            # pixels from the edge to full black or white
LOWER = ("Lobster-Regular", "OleoScript-Bold")        # scripts are unreadable in capitals


def names():
    src = open(LISTS, encoding="utf8").read()
    lists = []
    for which in ("SHOPS", "STREETS"):
        body = re.search(r"const %s := \[(.*?)\]" % which, src, re.S)
        lists.append(re.findall(r'"([^"]+)"', body.group(1)) if body else [])
    count = re.search(r"const AVENUES := (\d+)", src)
    count = int(count.group(1)) if count else 0
    end = lambda n: "TH" if n % 100 in (11, 12, 13) else {1: "ST", 2: "ND", 3: "RD"}.get(n % 10, "TH")
    return lists[0], lists[1] + ["%d%s AVE" % (n, end(n)) for n in range(1, count + 1)]


fonts = {}


def outline(text, font):
    """Triangles of the text, as an array (n, 3, 2), around the origin."""
    if font not in fonts:
        fonts[font] = bpy.data.fonts.load(os.path.join(FONTS_DIR, font + ".ttf"))
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.font, c.resolution_u = text, fonts[font], 6
    o = bpy.data.objects.new("t", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    me.calc_loop_triangles()
    v = np.array([p.co[:2] for p in me.vertices], np.float32)
    t = np.array([q.vertices[:] for q in me.loop_triangles], int)
    bpy.data.objects.remove(o)
    return v[t]


def cell(text, font, stretch):
    tri = outline(text.title() if font in LOWER else text, font)
    lo, hi = tri.min((0, 1)), tri.max((0, 1))
    size = (hi - lo) * (stretch, 1)
    k = min((W - 24) / size[0], (H - 18) / size[1])
    at = ((tri - (lo + hi) / 2) * (stretch * k, k) + (W / 2, H / 2)) * OVER
    big = np.zeros((H * OVER, W * OVER), bool)
    for a, b, c in at:
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
        x0, y0 = max(x0, 0), max(y0, 0)
        y, x = np.mgrid[y0:min(y1, H * OVER), x0:min(x1, W * OVER)] + .5
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-6:
            continue
        u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
        v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
        big[y0:min(y1, H * OVER), x0:min(x1, W * OVER)] |= (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001)
    return big


def distance(inside):
    """Distance to the other side of the edge, in large pixels, up to the reach."""
    r = int(REACH * OVER)
    far = float(r + 1)
    d = np.full(inside.shape, far, np.float32)
    # Exact along rows first, then the best over the columns nearby.
    row = np.where(inside, 0.0, far).astype(np.float32)
    for i in range(1, row.shape[1]):
        row[:, i] = np.minimum(row[:, i], row[:, i - 1] + 1)
    for i in range(row.shape[1] - 2, -1, -1):
        row[:, i] = np.minimum(row[:, i], row[:, i + 1] + 1)
    row = np.minimum(row, far) ** 2
    pad = np.pad(row, ((r, r), (0, 0)), constant_values=far ** 2)
    for k in range(-r, r + 1):
        d = np.minimum(d, np.sqrt(pad[r + k:r + k + row.shape[0]] + k * k))
    return d


bpy.ops.wm.read_homefile(use_empty=True)
shops, roads = names()
assert len(shops) + len(roads) <= COLUMNS * ROWS, (len(shops), len(roads))
sheet = np.zeros((ROWS * H, COLUMNS * W), np.float32)
for i, text in enumerate(shops + roads):
    font, stretch = FONTS[(i * 7) % len(FONTS)] if i < len(shops) else (STREET, 1.0)
    big = cell(text, font, stretch)
    d = (distance(~big) - distance(big)) / OVER           # positive inside
    d = np.clip(.5 + d / (2 * REACH), 0, 1).reshape(H, OVER, W, OVER).mean((1, 3))
    y = (ROWS - 1 - i // COLUMNS) * H                       # rows of the picture go up
    sheet[y:y + H, (i % COLUMNS) * W:(i % COLUMNS + 1) * W] = d
px = np.ones((sheet.shape[0], sheet.shape[1], 4), np.float32)
px[..., :3] = sheet[..., None]
img = bpy.data.images.new("signs", sheet.shape[1], sheet.shape[0])
img.colorspace_settings.name = "Non-Color"
img.pixels.foreach_set(px.ravel())
s = bpy.context.scene.render.image_settings
s.file_format, s.color_mode, s.color_depth, s.compression = "PNG", "BW", "8", 95
bpy.context.scene.view_settings.view_transform = "Raw"
img.filepath_raw = OUT
img.file_format = "PNG"
img.save_render(OUT)
print("DONE", len(shops), "shops,", len(roads), "roads,", os.path.getsize(OUT) // 1024, "KB")
