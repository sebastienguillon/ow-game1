"""The lines of the TGV Sud-Est of 1981, without Blender: how wide and how high its skin is at each place. tgv.py builds the train on them.

Measured on 2027-01-01 in five photos (research folder, Railway/Gare de Lyon and TGV): all cameras were solved together from 34 points of the nose, the published width of 2.81 m, the length of the
cars (22.15 and 21.845 m) and the rails. In the three photos of trains in service all points agree to about 1 cm; the two museum pieces were painted again, with other stripes.
Here y is how far a place lies in front of the tip of the nose (so it is negative all along the train), x half the width, z the height above the rails (m).
"""
import numpy as np

HALF = 1.407
MOTOR, END, PITCH = 22.15, 21.845, 18.7
BOGIE_AT = 3.145               # from the end of a car to its bogie, on both sides of the joint behind the car that pulls
PIVOTS = (MOTOR - BOGIE_AT - 14.0, MOTOR - BOGIE_AT)   # of that one, from the tip of its nose: its nose reaches 5 m ahead
# From the foot of the skirts up to the middle of the roof (half width, height).
SECTION = np.array([(1.13, .33), (1.31, .60), (1.392, .83), (1.404, 1.08), (1.407, 1.35), (1.407, 1.58), (1.401, 2.45), (1.388, 2.65), (1.345, 2.95), (1.297, 3.17), (1.268, 3.26), (1.225, 3.34), (1.165, 3.395), (.95, 3.437), (.5, 3.475), (0, 3.485)])
WALL = SECTION[:11]
# The stripes: white from here to there, the dark band with the windows, a white line.
WHITE, BAND, LINE, ORANGE = (1.08, 1.575), (1.575, 2.605), (2.605, 2.70), 3.255


def smooth(points, bend=None):
    """A curve through points (monotone where they are), as a function."""
    p = np.array(points, float)
    p = p[np.argsort(p[:, 0])]
    x, y = p.T
    d = np.diff(y) / np.diff(x)
    m = np.r_[d[0], (d[1:] + d[:-1]) / 2, d[-1]]
    for i in range(1, len(x) - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else np.sign(d[i]) * min(abs(m[i]), 3 * abs(d[i]), 3 * abs(d[i - 1]))

    def at(t):
        t = np.asarray(t, float)
        k = np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2)
        h = x[k + 1] - x[k]
        s = (t - x[k]) / h
        out = y[k] * (1 + 2 * s) * (1 - s) ** 2 + y[k + 1] * s * s * (3 - 2 * s) + h * (m[k] * s * (1 - s) ** 2 - m[k + 1] * s * s * (1 - s))
        return np.where(t < x[0], y[0] + m[0] * (t - x[0]), np.where(t > x[-1], y[-1] + m[-1] * (t - x[-1]), out))
    return at


# The nose, along the train.
CAB = -3.73                    # here it joins the straight body, with a seam
SEAM = -1.40                   # and here is the one before the lamps
# Its widest part,
width = smooth([(-CAB, HALF), (2.9, 1.392), (2.1, 1.338), (1.40, 1.245), (1.0, 1.145), (.66, 1.018), (.40, .865), (.2, .69)])
# the crease between its flank and its top,
crease_x = smooth([(-CAB, 1.388), (2.9, 1.358), (2.1, 1.292), (1.40, 1.185), (1.0, 1.085), (.585, .967), (.35, .83), (.15, .62)])
crease_z = smooth([(-CAB, 2.647), (3.2, 2.535), (2.6, 2.37), (2.0, 2.165), (1.40, 1.906), (1.0, 1.70), (.585, 1.468), (.3, 1.33), (.1, 1.25)])
# the middle of its top,
ridge = smooth([(4.2, 3.60), (3.6, 3.33), (3.0, 3.0), (2.45, 2.70), (1.9, 2.445), (1.4, 2.185), (.859, 1.885), (.478, 1.632), (.303, 1.515), (.0, 1.309)])
# and the front of its lower half, seen from above: how far it lies behind the tip at this half width.
front = smooth([(0, .0), (.25, .008), (.5, .05), (.70, .135), (.85, .27), (.95, .43), (1.0, .60)])
HOOD = (1.468, .828)           # the seam of the cover in front of the coupling, at the flank: its upper and lower end
HOOD_FOOT = (-.707, .828)      # its lower end (y, z)
LIP = 1.31                     # the edge over the grille


def flank(y, z):
    """Half the width of the nose at a place on its flank."""
    t = -np.asarray(y, float)
    z = np.asarray(z, float)
    w, cx, cz = width(t), crease_x(t), crease_z(t)
    up = np.clip((z - 1.25) / np.maximum(cz - 1.25, .05), 0, None)
    down = np.clip((1.25 - z) / .42, 0, None)
    x = w - (w - cx) * up ** 2 - np.where(down < 1, .045 * down ** 2, .045 + (down - 1) * .30)
    k = np.clip((t - 2.6) / (-CAB - 2.6), 0, 1)
    k = k * k * (3 - 2 * k)
    return x + (half(z) - x) * k         # it runs into the straight body


def top(x, y):
    """The height of its top."""
    t = -np.asarray(y, float)
    cz = crease_z(t)
    return cz + (ridge(t) - cz) * (1 - np.minimum(np.abs(x) / crease_x(t), 1.0) ** 2.2)


def half(z):
    """Half the width of the straight body."""
    return np.interp(z, WALL[:, 1], WALL[:, 0])


def lip(x):
    """The edge above the grille: level in front, and it climbs to the seam at both sides."""
    return 1.305 + .163 * np.clip((np.abs(x) - .78) / .187, 0, 1) ** 1.6


def chin(x):
    """The lower edge of the cover."""
    return .86 - .032 * np.clip(np.abs(x) / .967, 0, 1) ** 2


# The lens of a headlamp, as seen from above (x, y), and its two lamps.
LENS = [(1.065, -1.115), (.985, -.775), (.955, -.745), (.285, -.435), (.245, -.465), (.262, -.815), (.30, -.84), (.94, -1.155), (1.0, -1.17)]
LAMPS = ((.905, -.93, .10), (.655, -.78, .125))
SLATS = (-.17, .20, -.835, -.43)
# The band of glass around the cab: its lower and upper edge as seen from above, from the middle to the side (x, how far behind the tip, height).
FOOT = np.array([(0, 2.50, 2.705), (.155, 2.52, 2.705), (.60, 2.66, 2.70), (1.0, 2.90, 2.69), (1.22, 3.20, 2.675), (1.34, 3.52, 2.655), (1.39, 3.80, 2.64), (1.384, 4.85, 2.63)])
HEAD = np.array([(0, 3.27, 3.18), (.155, 3.285, 3.18), (.60, 3.42, 3.182), (1.0, 3.72, 3.187), (1.15, 3.95, 3.19), (1.25, 4.25, 3.195), (1.292, 4.60, 3.197), (1.292, 4.82, 3.20)])
