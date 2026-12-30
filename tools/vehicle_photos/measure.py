"""Measures a car in photos whose cameras solve.py has found. Places are x to the right, y ahead, z up, in metres.

  python measure.py talbot1308 cameras                         where the cameras stood
  python measure.py talbot1308 pixel side .82,-.19,.88 ...     where places on the car lie in a photo
  python measure.py talbot1308 plane side x=.82 1240,880 ...   where the rays through pixels meet a plane (x=, y= or z=)
  python measure.py talbot1308 ray side 1240,880 ... [--model=C:/some/folder/talbot1308.glb]     where they meet the finished model

What lies on the skin (joints, badges, handles) is measured with "ray": the skin is never quite where a drawing has it.
In a script of your own there is more: put tools/vehicle_photos on sys.path, then

  from measure import Photos
  car = Photos("talbot1308")
  car.point({"side": (1240, 880), "front-": (610, 905)}, near=(.8, -.2, .9))      one point seen in several photos; "-" is the car's left side
  car.edge({"front": [(400, 300), (900, 290), (1400, 310)]}, xs=(0, .2, .4), near=(1.9, .8))    a line across the car, such as the edge of a bonnet:
                                                                               y and z of it at each x, from the line traced in the photos (both halves in one)
Both also say how many pixels each photo is off.
Run it with the Python of tools/paris/.venv.
"""
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

from solve import measuring, of_game, project       # puts tools/ on sys.path, too
from research import ROOT


class Photos:
    def __init__(self, kind):
        self.solved = json.load(open(os.path.join(measuring(kind), "cameras.json")))
        self.cameras = {s: {n: np.array(v) for n, v in c.items()} for s, c in self.solved["cameras"].items()}

    def pixel(self, photo, place):
        return project(of_game([place]), self.cameras[photo])[0][0]

    def line(self, photo, pixel):
        """A ray: from where, and which way (in the car's axes)."""
        c = self.cameras[photo]
        way = np.array([(pixel[0] - c["middle"][0]) / c["focal"], -(pixel[1] - c["middle"][1]) / c["focal"], -1.0]) @ c["axes"]
        return np.array([c["at"][0], -c["at"][2], c["at"][1]]), np.array([way[0], -way[2], way[1]]) / np.linalg.norm(way)

    def plane(self, photo, pixel, axis, value):
        at, way = self.line(photo, pixel)
        k = "xyz".index(axis)
        return at + way * (value - at[k]) / way[k]

    def point(self, marks, near, x=None):
        """marks: {photo: pixel}. x: across the car, if it is known. Returns the place and the errors."""
        near = np.array(near, float)
        if x is not None:
            near[0] = x

        def errors(p):
            return {s: self.pixel(s.rstrip("-"), (-p[0] if s.endswith("-") else p[0], p[1], p[2])) - m for s, m in marks.items()}

        def residuals(p):
            return np.concatenate([*errors(p).values(), (p - near) * (3 if x is None else (3e4, 3, 3))])
        p = least_squares(residuals, near, loss="soft_l1", f_scale=6, diff_step=1e-4, x_scale=.01).x
        return p.round(3), {s: e.round(1).tolist() for s, e in errors(p).items()}

    def edge(self, lines, xs, near, spread=(.25, .2)):
        """lines: {photo: [pixel, ...]} from left to right. near: y and z of the edge, as numbers or as functions of x. Returns (x, y, z, errors) for each x."""
        out = []
        lines = {s: np.array(sorted(line), float) for s, line in lines.items()}
        for x in xs:
            start = np.array([n(x) if callable(n) else n for n in near], float)

            def errors(p):
                e = {}
                for s, line in lines.items():
                    for side in (1, -1) if x else (1,):
                        u, v = self.pixel(s, (side * x, *p))
                        if line[0, 0] - 6 <= u <= line[-1, 0] + 6:
                            e[s + "+-"[side < 0]] = v - np.interp(u, line[:, 0], line[:, 1])
                return e

            def residuals(p):
                e = list(errors(p).values())
                return np.array(e + [0] * (2 * len(lines) - len(e)) + list((p - start) / spread))
            best = min((least_squares(residuals, start + (d, 0), loss="soft_l1", f_scale=6, diff_step=1e-4, x_scale=.01) for d in (-.05, 0, .05)), key=lambda r: r.cost)
            out.append((x, *best.x.round(3), {s: round(float(e), 1) for s, e in errors(best.x).items()}))
        return out


class Skin:
    """The body and the glass of a model, to shoot rays at."""

    def __init__(self, path):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
        from vehicle_doors import load
        parts = load(os.path.abspath(path)[:-len(".glb")], None)
        three = np.concatenate([parts[n][0][parts[n][2]] for n in ("body", "glass")])
        three = np.stack([three[..., 0], -three[..., 2], three[..., 1]], -1)
        self.a, self.b, self.c = three[:, 0], three[:, 1] - three[:, 0], three[:, 2] - three[:, 0]

    def hit(self, at, way):
        """The first place on the way, or None."""
        h = np.cross(way, self.c)
        det = (self.b * h).sum(1)
        det[np.abs(det) < 1e-14] = 1e-14
        q = at - self.a
        u = (q * h).sum(1) / det
        w = np.cross(q, self.b)
        v, t = w @ way / det, (self.c * w).sum(1) / det
        on = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > .1)
        return at + way * t[on].min() if on.any() else None


def main():
    options = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
    words = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(words) < 2 or (words[1] != "cameras" and len(words) < 4):
        sys.exit(__doc__)
    kind, what, rest = words[0], words[1], words[2:]
    car = Photos(kind)

    def numbers(text):
        return [float(v) for v in text.split(",")]

    if what == "cameras":
        for s, c in car.cameras.items():
            print("%-10s at %6.2f %6.2f %6.2f  focal length %d pixels" % (s, c["at"][0], -c["at"][2], c["at"][1], c["focal"]))
    elif what == "pixel":
        for place in rest[1:]:
            print(place, "->", "%.0f,%.0f" % tuple(car.pixel(rest[0], numbers(place))))
    elif what == "plane":
        axis, value = rest[1].split("=")
        for pixel in rest[2:]:
            print(pixel, "->", "%.3f, %.3f, %.3f" % tuple(car.plane(rest[0], numbers(pixel), axis, float(value))))
    elif what == "ray":
        skin = Skin(options.get("model", str(ROOT / "assets/vehicles" / (kind + ".glb"))))
        for pixel in rest[1:]:
            place = skin.hit(*car.line(rest[0], numbers(pixel)))
            print(pixel, "->", "nothing there" if place is None else "%.3f, %.3f, %.3f" % tuple(place))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
