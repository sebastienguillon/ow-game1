"""Lays a finished or half finished model over the photos, through the cameras that solve.py found. The check of a car's shape.

  python overlay.py talbot1308 out.jpg side front@600,900,2400,2200 [--scale=.6] [--model=C:/some/folder/talbot1308.glb]

For every photo (or the part of it after the "@", in its pixels): the photo with the model's edges in red, and the model alone below it.
Without --model it is the one in assets/vehicles. Outline, windows, lamps and joints should lie within 1 cm, some 6 to 8 pixels at 3000 pixels of width.
Then look at photo and model side by side, at crops of the lamps, the grille and the wheels too: an overlay of the whole car hides what is wrong there.
Run it with the Python of tools/paris/.venv.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

from solve import measuring, project

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from vehicle_doors import MODELS, load      # noqa: E402

PAINT, GLASS = 0, 24
PROUD = .02             # joints and trim lie this much nearer when it comes to who hides whom, or the paint shows through them in dashes (m)
SUN = np.array([.25, .85, -.3]) / .935
# A colour for each part of tools/blender/carkit.py, to tell them apart. The paint is blue.
COLOURS = [(120, 150, 190), (40, 40, 44), (215, 215, 220), (255, 255, 230), (200, 20, 20), (170, 172, 178), (60, 50, 45), (235, 235, 225), (25, 25, 27), (110, 90, 70),
           (200, 200, 205), (30, 30, 90), (255, 150, 20), (240, 240, 250), (90, 115, 150), (205, 200, 185), (70, 70, 74), (30, 60, 170), (190, 25, 25), (235, 200, 40),
           (30, 120, 60), (235, 228, 200), (110, 170, 140), (20, 20, 22), (70, 95, 105), (245, 245, 235), (245, 245, 245), (255, 170, 60), (230, 230, 230), (20, 20, 20),
           (150, 200, 80), (30, 80, 50), (225, 120, 40), (130, 30, 45), (225, 228, 232), (150, 152, 158), (95, 100, 108), (40, 70, 220), (18, 18, 20), (200, 160, 60), (225, 208, 175), (110, 60, 30), (100, 84, 66)]


def whole(path, car):
    """Corners (in the game's axes), triangles and part of each triangle of a car on its four wheels."""
    parts = load(os.path.abspath(path)[:-len(".glb")], None)
    corners, faces, ids, count = [], [], [], 0

    def add(part, turned=(1, 1, 1), moved=(0, 0, 0), only=None):
        nonlocal count
        v, uv, tri = part
        corners.append(v * turned + moved)
        faces.append(tri + count)
        ids.append(np.full(len(tri), only) if only else np.rint(uv[tri[:, 0], 0]).astype(int))
        count += len(v)

    add(parts["body"])
    add(parts["glass"], only=GLASS)
    for name, z, half in (("wheel", -car["axle"], car["track"][0]), ("wheel_rear", car["axle"], car["track"][1])):
        for side in (1, -1):
            add(parts.get(name, parts["wheel"]), (side, 1, side), (side * half, car["r"], z))
    return np.concatenate(corners), np.concatenate(faces), np.concatenate(ids)


def drawn(model, cam, size):
    """The model through a camera, and which part each pixel shows."""
    corners, faces, ids = model
    pixels, far = project(corners, cam)
    three = corners[faces]
    normal = np.cross(three[:, 1] - three[:, 0], three[:, 2] - three[:, 0])
    long = np.linalg.norm(normal, axis=1)
    normal /= np.maximum(long, 1e-12)[:, None]
    seen = (far[faces].min(1) > .1) & (long > 1e-12) & ((normal * (three.mean(1) - cam["at"])).sum(1) < 0)
    light = .55 + .45 * np.clip(normal @ SUN, -.6, 1)
    order = np.argsort(-(far[faces].max(1) + far[faces].mean(1)) / 2 + PROUD * (ids != PAINT))
    picture, parts = Image.new("RGB", size, (250, 250, 250)), Image.new("L", size, 255)
    a, b, flat = ImageDraw.Draw(picture), ImageDraw.Draw(parts), pixels[faces]
    for k in order[seen[order]]:
        q, part = [tuple(p) for p in flat[k].tolist()], int(ids[k])
        a.polygon(q, fill=tuple(int(c * light[k]) for c in COLOURS[part]))
        b.polygon(q, fill=part)
    return picture, np.asarray(parts)


def over(photo, parts):
    edge = np.zeros(parts.shape, bool)
    edge[:, 1:] |= parts[:, 1:] != parts[:, :-1]
    edge[1:] |= parts[1:] != parts[:-1]
    out = np.asarray(photo).astype(int) * 3 // 5 + 70
    out[edge] = (255, 0, 0)
    return Image.fromarray(out.astype(np.uint8))


def main():
    options = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(words) < 3:
        sys.exit(__doc__)
    kind, out, k = words[0], words[1], float(options.get("scale", 1))
    solved = json.load(open(os.path.join(measuring(kind), "cameras.json")))
    model, pictures = whole(options.get("model", os.path.join(MODELS, kind + ".glb")), solved["car"]), []
    for view in words[2:]:
        name, _, area = view.partition("@")
        photo = Image.open(os.path.join(measuring(kind), "photos", name + ".jpg")).convert("RGB")
        x0, y0, x1, y1 = [int(v) for v in area.split(",")] if area else (0, 0, *photo.size)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, photo.width), min(y1, photo.height)
        photo = photo.crop((x0, y0, x1, y1)).resize((round((x1 - x0) * k), round((y1 - y0) * k)), Image.LANCZOS)
        cam = {n: np.array(v) for n, v in solved["cameras"][name].items()}
        cam["focal"], cam["middle"] = cam["focal"] * k, (cam["middle"] - (x0, y0)) * k
        picture, parts = drawn(model, cam, photo.size)
        pictures += [over(photo, parts), picture]
    sheet = Image.new("RGB", (max(p.width for p in pictures), sum(p.height for p in pictures)))
    y = 0
    for p in pictures:
        sheet.paste(p, (0, y))
        y += p.height
    sheet.save(out, quality=92)
    print(out, sheet.size)


if __name__ == "__main__":
    main()
