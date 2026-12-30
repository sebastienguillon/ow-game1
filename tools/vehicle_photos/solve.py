"""Works out where the cameras of several photos stood, and with them the place of every landmark on the car.

  python solve.py talbot1308        reads landmarks.py and photos/ in the car's folder "Measuring" (tools/research.py), writes cameras.json

Mark the same 20 or more landmarks in four to eight photos (grid.py helps to read their pixels). The photos may show different cars of the same version.
landmarks.py is a list of what was read, for example:

  R, RIM = .298, .183
  CAR = dict(axle=1.302,            # half the wheelbase
             r=R,                   # radius of the tyre
             track=(.7075, .695),   # half the track, front and rear
             rim=RIM,               # half the height between rt_ and rb_, as marked: 13 inches are .165 at the bead, the visible flange is about 1 cm more
             tyre=.165)             # width of the tyre
  # Where each landmark should be, to begin with: x to the right, y ahead, z up, in metres. The origin lies on the road, midway between the axles.
  # Give it for the car's right side (x > 0). x = 0 keeps a landmark in the middle of the car.
  guess = {"door_top": (.76, .63, .95), "lamp_in": (.36, 2.10, .80), "badge": (0, 2.13, .71)}
  # Per photo: from where it was taken (degrees: 0 behind the car, 90 on its right, 180 in front, 270 on its left), the focal length as a share of the picture's
  # width (phones: about .76, 1.5 or 2), how much to trust that (1 hardly, 40 firmly), and the pixels of each landmark: (on the car's right, on its left), None if hidden.
  shots = {
      "side": (105, 1.5, 1, {"door_top": ((1033, 1262), None), "hub_f": ((1539, 1599), None), "hub_r": ((953, 1515), None)}),
      "front": (180, 1.3, 1, {"lamp_in": ((1333, 1370), (1973, 1340)), "badge": ((1664, 1424), None)})}

Landmarks of the wheels need no guess: hub_f and hub_r (the hubs), rt_ and rb_ (top and bottom of the rim), gnd_ (where the tyre meets the road). They give the scale.
A side photo needs points on both sides of the car (the wheels on the far side, the far edge of the bonnet), or its camera ends up too low.
Optional names in the file:
  fixed = {"hub_f": (x, y, z)}    places that are known, wheels too if the ones above don't fit. Names like those above (hub_f, rt_r, also rtb_f or hub_rL) move with "ride",
                                  whether they are known or guessed
  soft = ("roof_edge",)           landmarks on rounded edges, which count less
  tight = {"handle": (.003, .1, .06)}   how far a landmark may lie from its guess: sideways, along the car, in height (otherwise .08, .10 and .06 m)
  loose = {"front": (5, 5)}       photos that were cropped, so that their middle is not the middle of the lens (60 is the usual firmness)
  ride = {None: 3}                also solves how high each axle stands in every photo, or in one: {"side": 1, None: 3}. Small numbers let it move further.

What to look at: the largest errors of each photo, in its pixels. More than 6 at 3000 pixels of width is a wrong point or a wrong camera. If all photos agree but one,
that one's camera is wrong and not the car. Compare the width, length and height that come out with the published ones.
Run it with the Python of tools/paris/.venv.
"""
import json
import os
import re
import runpy
import sys

import numpy as np
from PIL import Image
from scipy.optimize import least_squares

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from research import measuring      # noqa: E402

WHEEL = re.compile("(hub|rt|rb|gnd)[a-z]*_[fr]")
SPREAD = (.08, .10, .06)        # how far a landmark lies from its guess, usually (m)
PIXEL = .0015                   # an error of this share of the picture's width counts as 1


def turn(yaw, pitch, roll):
    """The camera's own axes (right, up, back) in the game's: x to the right, y up, z back."""
    cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
    back, right = np.array([sy * cp, sp, cy * cp]), np.array([cy, 0, -sy])
    up = np.cross(back, right)
    return np.stack([right * cr + up * sr, up * cr - right * sr, back])


def camera(q, wide, high):
    """q: yaw, pitch, roll, log of the focal length and of the distance, shift sideways and up, middle of the lens."""
    axes = turn(*q[:3])
    at = np.array([0, .6, 0]) + axes[2] * np.exp(q[4]) + axes[0] * q[5] + axes[1] * q[6]
    return dict(at=at, axes=axes, focal=np.exp(q[3]) * wide, middle=np.array([wide / 2 + q[7] * wide, high / 2 + q[8] * wide]))


def project(points, cam):
    """Pixels of points given in the game's axes, and how far away they are."""
    q = (points - cam["at"]) @ cam["axes"].T
    far = -q[:, 2]
    return np.stack([cam["middle"][0] + cam["focal"] * q[:, 0] / far, cam["middle"][1] - cam["focal"] * q[:, 1] / far], 1), far


def of_game(points):
    """From the car's axes (right, ahead, up) to the game's (right, up, back)."""
    p = np.asarray(points, float)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


def known_places(m):
    c = m["CAR"]
    out = {}
    for w, y, half in (("f", c["axle"], c["track"][0]), ("r", -c["axle"], c["track"][1])):
        out.update({"hub_" + w: (half + c["tyre"] * .7, y, c["r"]), "gnd_" + w: (half + c["tyre"] * .75, y, 0),
                    "rt_" + w: (half + c["tyre"] * .55, y, c["r"] + c["rim"]), "rb_" + w: (half + c["tyre"] * .55, y, c["r"] - c["rim"])})
    out.update(m.get("fixed", {}))
    return {n: p for n, p in out.items() if n not in m["guess"]}


class Shot:
    """What was marked in one photo."""

    def __init__(self, name, size, mark, m, known, numbers):
        self.name, (self.wide, self.high) = name, size
        self.yaw, self.focal, self.trust, marks = mark
        self.loose = m.get("loose", {}).get(name, (60, 60))
        ride = m.get("ride")
        self.ride = ride.get(name, ride[None]) if ride else None
        soft = m.get("soft", ())
        rows = []
        for n, sides in marks.items():
            if n not in known and n not in numbers:
                sys.exit("%s in %s has neither a guess nor a known place" % (n, name))
            for pixel, side in zip(sides, (1, -1)):
                if pixel:
                    weight = (.5, 1.5) if n.startswith("gnd_") else (1.5, 1.5) if n in known else (.4, .4) if n in soft else (1, 1)
                    axle = 0 if not WHEEL.match(n) else 1 if "_f" in n else 2
                    rows.append((n + "+-"[side < 0], numbers.get(n, -1), known.get(n, (0, 0, 0)), side, pixel, weight, axle))
        self.names = [r[0] for r in rows]
        self.number = np.array([r[1] for r in rows])
        self.known, self.side = np.array([r[2] for r in rows], float), np.array([r[3] for r in rows], float)
        self.pixels, self.weight, self.axle = np.array([r[4] for r in rows], float), np.array([r[5] for r in rows], float), np.array([r[6] for r in rows])

    def start(self, turned, distance):
        return [np.radians(self.yaw + turned), .08, 0, np.log(self.focal), np.log(distance), 0, 0, 0, 0] + ([0, 0] if self.ride else [])

    def errors(self, q, places):
        """In pixels, for every mark."""
        p = np.where(self.number[:, None] >= 0, places[self.number], self.known)
        p = p * np.stack([self.side, np.ones_like(self.side), np.ones_like(self.side)], 1)
        if self.ride:
            p[:, 2] += np.array([0, q[9], q[10]])[self.axle]
        return project(of_game(p), camera(q, self.wide, self.high))[0] - self.pixels

    def residuals(self, q, places):
        own = [(q[3] - np.log(self.focal)) * self.trust, q[7] * self.loose[0], q[8] * self.loose[1], q[2] * 10]
        return np.concatenate([(self.errors(q, places) * self.weight / (self.wide * PIXEL)).ravel(), own, q[9:] * self.ride * 10 if self.ride else []])


def solve(shots, guess, spread):
    """All cameras and landmarks at once. Returns the places and the numbers of each camera."""
    first = []
    for s in shots:         # each camera alone, with the guesses
        tries = [least_squares(s.residuals, s.start(t, d), args=(guess,), loss="soft_l1", f_scale=8, max_nfev=300) for t in (-15, 0, 15) for d in (5., 9.)]
        first.append(min(tries, key=lambda r: r.cost).x)
    marks, size = guess.size, len(first[0])

    def parts(v):
        return v[:marks].reshape(-1, 3), v[marks:].reshape(len(shots), size)

    def residuals(v):
        places, q = parts(v)
        return np.concatenate([((places - guess) / spread).ravel()] + [s.residuals(c, places) for s, c in zip(shots, q)])

    # A row depends on one landmark and one camera at most. So all landmarks can be moved at once, and all cameras: 14 tries instead of some 300.
    of_mark, of_camera = [np.repeat(np.arange(len(guess)), 3)], [np.full(marks, -1)]
    for k, s in enumerate(shots):
        rest = 4 + (2 if s.ride else 0)
        of_mark.append(np.concatenate([np.repeat(s.number, 2), np.full(rest, -1)]))
        of_camera.append(np.full(len(s.number) * 2 + rest, k))
    of_mark, of_camera = np.concatenate(of_mark), np.concatenate(of_camera)
    rows = np.arange(len(of_mark))

    def slopes(v):
        out, at, step = np.zeros((len(rows), len(v))), residuals(v), 1e-7
        for axis in range(3):
            w = v.copy()
            w[axis:marks:3] += step
            d, has = (residuals(w) - at) / step, of_mark >= 0
            out[rows[has], of_mark[has] * 3 + axis] = d[has]
        for k in range(size):
            w = v.copy()
            w[marks + k::size] += step
            d, has = (residuals(w) - at) / step, of_camera >= 0
            out[rows[has], marks + of_camera[has] * size + k] = d[has]
        return out

    v = np.concatenate([guess.ravel(), np.ravel(first)])
    for firm in (30, 6):
        v = least_squares(residuals, v, slopes, loss="soft_l1", f_scale=firm, max_nfev=400).x
    return parts(v)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = measuring(sys.argv[1])
    m = runpy.run_path(os.path.join(folder, "landmarks.py"))
    known, names = known_places(m), list(m["guess"])
    numbers = {n: k for k, n in enumerate(names)}
    guess = np.array([m["guess"][n] for n in names], float)
    spread = np.array([m.get("tight", {}).get(n) or (.002 if m["guess"][n][0] == 0 else SPREAD[0], *SPREAD[1:]) for n in names])
    shots = [Shot(n, Image.open(os.path.join(folder, "photos", n + ".jpg")).size, mark, m, known, numbers) for n, mark in m["shots"].items()]
    places, cameras = solve(shots, guess, spread)
    print("landmark        solved (right, ahead, up)   guess")
    for n, p, g in zip(names, places, guess):
        print("%-14s %7.3f %7.3f %7.3f    %7.3f %7.3f %7.3f" % (n, *p, *g))
    out = {"car": m["CAR"], "landmarks": {n: [round(float(v), 4) for v in p] for n, p in zip(names, places)}, "cameras": {}}
    for s, q in zip(shots, cameras):
        cam = camera(q, s.wide, s.high)
        out["cameras"][s.name] = {k: np.asarray(v).tolist() for k, v in cam.items()}
        e = s.errors(q, places)
        worst = np.argsort(-np.hypot(*e.T))[:7]
        eye = (cam["at"][0], -cam["at"][2], cam["at"][1])
        print("%s: camera at %.2f %.2f %.2f, focal length %.2f, usual error %.1f pixels" % (s.name, *eye, cam["focal"] / s.wide, np.median(np.hypot(*e.T))))
        print("   worst:", ", ".join("%s (%d, %d)" % (s.names[k], *e[k].round()) for k in worst))
        if s.ride:
            print("   axles stand %.3f and %.3f m higher than given" % tuple(q[9:]))
    json.dump(out, open(os.path.join(folder, "cameras.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
