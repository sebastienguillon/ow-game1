"""Crops of photos with a grid in the photo's own pixels, to read the places of landmarks from.

  python grid.py out.png photo.jpg@x0,y0,x1,y1 [another.jpg@...] [--wide=1600] [--step=100]
Without "@..." it is the whole photo. Read places from large crops: at least 1.5 pixels of the crop for one of the photo.
Run it with the Python of tools/paris/.venv.
"""
import sys

from PIL import Image, ImageDraw, ImageFont


def crop(path, area, wide, step):
    im = Image.open(path).convert("RGB")
    x0, y0, x1, y1 = [int(v) for v in area.split(",")] if area else (0, 0, *im.size)
    k = wide / (x1 - x0)
    im = im.crop((x0, y0, x1, y1)).resize((wide, round((y1 - y0) * k)), Image.LANCZOS).convert("RGBA")
    lines = Image.new("RGBA", im.size, (0, 0, 0, 0))
    draw, font = ImageDraw.Draw(lines), ImageFont.load_default(13)
    dark = dict(font=font, stroke_width=1, stroke_fill=(0, 0, 0, 255))
    for x in range((x0 // step + 1) * step, x1, step):
        u = (x - x0) * k
        draw.line([(u, 0), (u, im.height)], fill=(255, 255, 255, 70))
        for v in (1, im.height - 16):
            draw.text((u + 2, v), str(x), fill=(0, 255, 255, 255), **dark)
    for y in range((y0 // step + 1) * step, y1, step):
        v = (y - y0) * k
        draw.line([(0, v), (wide, v)], fill=(255, 255, 255, 70))
        for u in (1, wide - 34):
            draw.text((u, v + 1), str(y), fill=(255, 255, 0, 255), **dark)
    return Image.alpha_composite(im, lines).convert("RGB")


def main():
    options = dict(a[2:].split("=") for a in sys.argv[1:] if a.startswith("--"))
    paths = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(paths) < 2:
        sys.exit(__doc__)
    wide, step = int(options.get("wide", 1600)), int(options.get("step", 100))
    crops = [crop(*(a.rsplit("@", 1) if "@" in a else (a, "")), wide, step) for a in paths[1:]]
    sheet = Image.new("RGB", (wide, sum(c.height + 6 for c in crops)), (255, 0, 255))
    y = 0
    for c in crops:
        sheet.paste(c, (0, y))
        y += c.height + 6
    sheet.save(paths[0])
    print(paths[0], sheet.size)


if __name__ == "__main__":
    main()
