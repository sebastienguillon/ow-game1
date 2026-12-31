"""Lays photos flat on a plane of the car, with a grid in metres: lines that lie in or near that plane can be read off right away.

  python flat.py talbot1308 out.jpg side@x=.79@-2.3,.2,2.1,1.0 fl-@x=.79@-2.3,.2,2.1,1.0 [--scale=600] [--step=.1]

A piece is photo@axis=value@from,from,to,to in metres. The plane x=... shows y (nose to the right) and z, y=... shows x and z (as seen from behind), z=... shows y and x.
"fl-" takes the car's left side from the photo fl, mirrored, so that it can be compared with the right one.
A plane may lean: x=.688/-.264/.927 is .688 at the height .927 and moves by -.264 m per metre further up (side windows), and z=.88/0/0/-.09/1.0 changes along the picture instead
(a bonnet that falls by 9 cm per metre, .88 high at y = 1.0). All pieces of a picture come one below the other.
What stands out from the plane or lies behind it is shifted: ask measure.py for its place in two photos. The cameras come from solve.py. Run it with the Python of tools/paris/.venv.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates

from measure import Photos
from solve import measuring


def flat(car, folder, piece, scale, step):
    photo, plane, area = piece.split("@")
    axis, value = plane.split("=")
    u0, v0, u1, v1 = map(float, area.split(","))
    left = photo.endswith("-")
    photo, (value, up, up_from, on, on_from) = photo.rstrip("-"), ([float(v) for v in value.split("/")] + [0] * 4)[:5]
    at = lambda u, v: value + up * (v - up_from) + on * (u - on_from)
    picture = np.asarray(Image.open("%s/photos/%s.jpg" % (folder, photo)).convert("RGB"), float)
    w, h = round((u1 - u0) * scale), round((v1 - v0) * scale)
    # The picture of a plane is a homography: four corners settle it.
    order = {"x": lambda u, v: (at(u, v), u, v), "y": lambda u, v: (u, at(u, v), v), "z": lambda u, v: (v, u, at(u, v))}[axis]
    corners, rows = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], []
    for u, v in corners:
        x, y, z = order(u, v)
        p, q = car.pixel(photo, (-x if left else x, y, z))
        rows += [[u, v, 1, 0, 0, 0, -p * u, -p * v, -p], [0, 0, 0, u, v, 1, -q * u, -q * v, -q]]
    m = np.linalg.svd(np.array(rows))[2][-1].reshape(3, 3)
    u, v = np.meshgrid(u0 + (np.arange(w) + .5) / scale, v1 - (np.arange(h) + .5) / scale)
    p, q, r = (m[i, 0] * u + m[i, 1] * v + m[i, 2] for i in range(3))
    out = np.stack([map_coordinates(picture[..., c], [q / r, p / r], order=1, cval=0) for c in range(3)], -1)
    im = Image.fromarray(out.clip(0, 255).astype("uint8")).convert("RGBA")
    lines = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw, font = ImageDraw.Draw(lines), ImageFont.load_default(13)
    dark = dict(font=font, stroke_width=1, stroke_fill=(0, 0, 0, 255))
    for k in range(int(np.ceil(u0 / step)), int(u1 / step) + 1):
        a = (k * step - u0) * scale
        draw.line([(a, 0), (a, h)], fill=(255, 255, 255, 80))
        draw.text((a + 2, 1), "%.4g" % (k * step), fill=(0, 255, 255, 255), **dark)
        draw.text((a + 2, h - 16), "%.4g" % (k * step), fill=(0, 255, 255, 255), **dark)
    for k in range(int(np.ceil(v0 / step)), int(v1 / step) + 1):
        b = (v1 - k * step) * scale
        draw.line([(0, b), (w, b)], fill=(255, 255, 255, 80))
        draw.text((1, b + 1), "%.4g" % (k * step), fill=(255, 255, 0, 255), **dark)
        draw.text((w - 32, b + 1), "%.4g" % (k * step), fill=(255, 255, 0, 255), **dark)
    draw.text((40, 16), piece, fill=(255, 120, 120, 255), **dark)
    return Image.alpha_composite(im, lines).convert("RGB")


def main():
    options = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--"))
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(words) < 3:
        sys.exit(__doc__)
    car = Photos(words[0])
    pieces = [flat(car, measuring(words[0]), p, float(options.get("scale", 600)), float(options.get("step", .1))) for p in words[2:]]
    sheet, y = Image.new("RGB", (max(p.width for p in pieces), sum(p.height + 6 for p in pieces)), (255, 0, 255)), 0
    for p in pieces:
        sheet.paste(p, (0, y))
        y += p.height + 6
    sheet.save(words[1], quality=92)
    print(words[1], sheet.size)


if __name__ == "__main__":
    main()
