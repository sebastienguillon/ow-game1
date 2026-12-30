"""Draws the lanes of the finished network over the photo, coloured by whether traffic gets there from Notre-Dame and back:

    python reach.py out.png X Z HALF PIXELS        a square around a place of the game, HALF metres to each side

Green: both. Blue: cars get in, but not out. Red: they get out, but nobody comes. Yellow: neither. Turns are white, and each lane has a dot at its end.
Red and blue are usual where one-way streets leave the map. Inside it they mean a street that the register closes or draws the wrong way round, and a road
of the photo without any lane was dropped: `roads.py` says why (`NO_CARS`, `NOT_FOR_CARS`, `without_dead_ends`).
"""
import collections
import os
import pickle
import sys

import numpy as np
from PIL import Image, ImageDraw

import sources

COLOURS = {(True, True): (90, 255, 90), (True, False): (90, 150, 255), (False, True): (255, 80, 80), (False, False): (255, 240, 60)}
HOME = (652106, 6861693)


def reached(network):
    """(lanes that cars get to from Notre-Dame, lanes from which they get there), by their numbers."""
    after, before = collections.defaultdict(list), collections.defaultdict(list)
    for t in network["turns"]:
        after[t["start"]].append(t["end"])
        before[t["end"]].append(t["start"])
    first = min(range(len(network["lanes"])), key=lambda k: np.hypot(*(np.asarray(network["lanes"][k]["points"])[0, :2] - HOME)))
    out = []
    for ways in (after, before):
        seen, todo = {first}, [first]
        while todo:
            new = [k for k in ways[todo.pop()] if k not in seen]
            seen.update(new)
            todo += new
        out.append(seen)
    return out


def photo(x, y, half, pixels):
    """The photo of a square around a place (Lambert 93), darkened."""
    out, scale = Image.new("RGB", (pixels, pixels), (40, 40, 40)), pixels / (2 * half)
    for name in os.listdir(sources.RAW):
        if name.startswith("photo_") and name.endswith(".jpg"):
            a, b = map(int, name[6:-4].split("_"))
            if a < x + half and a + 1000 > x - half and b < y + half and b + 1000 > y - half:
                side = int(1000 * scale)
                out.paste(Image.open(os.path.join(sources.RAW, name)).resize((side, side)), (int((a - x + half) * scale), int((y + half - b - 1000) * scale)))
    return out.point(lambda v: v * .55)


def main(path, x, z, half, pixels):
    x, y, half, pixels = 652000 + float(x), 6861800 - float(z), float(half), int(pixels)
    with open(os.path.join(sources.RAW, "roads.pickle"), "rb") as f:
        network = pickle.load(f)
    there, back = reached(network)
    out, scale = photo(x, y, half, pixels), pixels / (2 * half)
    pen = ImageDraw.Draw(out)

    def line(way, colour, width):
        q = np.asarray(way["points"])[:, :2]
        if (np.abs(q - [x, y]).max(axis=1) < half).any():
            q = [((a - x + half) * scale, (y + half - b) * scale) for a, b in q]
            pen.line(q, fill=colour, width=width)
            return q[-1]
    for k, lane in enumerate(network["lanes"]):
        colour = COLOURS[k in there, k in back]
        end = line(lane, colour, 2)
        if end:
            pen.ellipse([end[0] - 3, end[1] - 3, end[0] + 3, end[1] + 3], fill=colour)
    for turn in network["turns"]:
        line(turn, (255, 255, 255), 1)
    out.save(path)


if __name__ == "__main__":
    main(*sys.argv[1:])
