"""Works out the pictures on the animals' skins: for every pixel, the place on the body that it shows, its colour from the rules of the kind (`Species.paint`), and the light it gets.

One sheet of 1280 x 1024 pixels per kind holds all versions: near (1024 wide), far (256) and tiny (128). A second one of the same size says which way the skin faces there, in the animal's own space and not along the skin,
so that all versions shine alike whatever their triangles; its alpha is how much sky the place sees.
"""
import os

import numpy as np
from scipy.ndimage import distance_transform_edt

from anatomy import melt, noise, rough, slope, step

SHEET = (1280, 1024)
ROOM = [(0, 0, 1024), (1024, 0, 256), (1024, 256, 128)]
if os.environ.get("DRAFT"):                                    # quarter the pixels, to try things out
    SHEET, ROOM = (640, 512), [(x // 2, y // 2, n // 2) for x, y, n in ROOM]


class Skin:
    """Places on the body, for the rules of a kind: p (x, y, z), f (forwards), n (which way the skin faces), and where they lie on the parts."""

    def __init__(self, body, p):
        self.body, self.p, self.f, self.y = body, p, -p[:, 2], p[:, 1]
        d, self.table = body.field(p, each=True)
        self.n = body.normals(p)
        self.number = {}
        dist = np.stack([t[0] for t in self.table])
        blur = np.array([max(.006, .3 * q.k) for q in body.parts])[:, None]
        w = np.exp(-np.maximum(dist - dist.min(0), 0) / blur)
        self.shares = w / w.sum(0)

    def share(self, *tints):
        """How much of the skin here belongs to the parts with these tints (0 to 1)."""
        return sum(self.shares[i] for i, q in enumerate(self.body.parts) if q.tint in tints) + np.zeros(len(self.p))

    def along(self, tint):
        """Where along a part (in rows of its table), and where across it (-1 at the back or below, 1 at the front or on top)."""
        i = next(i for i, q in enumerate(self.body.parts) if q.tint == tint or q.name == tint)
        return self.table[i][1], self.table[i][2]

    def eye(self, c, iris, gaze=50, pupil=15, ring=36, rim="1a110c", wide=1.35, white=None):
        """Paints the eyes onto the colours c: which way they look (degrees from straight ahead), how large pupil and iris are (degrees), and the dark rim around them (in radii of the ball). Gives the colours and how much the skin there shines."""
        ball = next(q for q in self.body.parts if q.name == "eye")
        at, r = ball.c.mean(0), ball.a.mean()
        d = (self.p - at) / r
        far = np.linalg.norm(d, axis=1)
        a = np.radians(gaze)
        turn = np.degrees(np.arccos(np.clip(d @ [np.sin(a), 0, -np.cos(a)] / np.maximum(far, 1e-6), -1, 1)))
        c = mix(c, rgb(rim), step(wide, wide - .3, far))
        eye = self.share("eye")
        inner = mix(rgb("0a0706"), rgb(iris) * (.75 + .35 * step(pupil, ring, turn))[:, None], step(pupil - 2, pupil + 2, turn))
        c = mix(c, mix(inner, rgb(white or rim), step(ring - 3, ring + 3, turn)), eye)
        return c, eye * .6 + (1 - eye) * step(wide, wide - .3, far) * .3

    def weights(self, names):
        """How much each bone moves these points: a table (points, bones) for points with x >= 0."""
        number = {n: i for i, n in enumerate(names)}
        out = np.zeros((len(self.p), len(names)))
        for i, q in enumerate(self.body.parts):
            for bone, w in q.bones_at(self.table[i][1]).items():
                j = number.get(bone, number.get(bone + "_R"))
                out[:, j] += self.shares[i] * w
        return out / out.sum(1)[:, None]


def places(points, triangles, uv, size):
    """The point of the skin under every pixel of a square picture, which way its triangle faces, and which pixels show any."""
    at, up = np.full((size, size, 3), np.nan), np.zeros((size, size, 3))
    face = np.cross(points[triangles[:, 1]] - points[triangles[:, 0]], points[triangles[:, 2]] - points[triangles[:, 0]])
    corner_up = np.zeros_like(points)
    for i in range(3):
        np.add.at(corner_up, triangles[:, i], face)
    corner_up /= np.maximum(np.linalg.norm(corner_up, axis=1), 1e-12)[:, None]
    c = uv * size - .5
    c[..., 1] = size - 1 - c[..., 1]
    p = points[triangles]
    for q, corner, w in zip(c, p, corner_up[triangles]):
        lo = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0)
        hi = np.minimum(np.ceil(q.max(0)).astype(int) + 2, size)
        if (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        a, b, d = q
        det = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        u = ((x - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (y - a[1])) / det
        v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
        slack = .7 / max(1.0, abs(det) ** .5)
        inside = (u > -slack) & (v > -slack) & (u + v < 1 + slack)
        u, v = u[inside], v[inside]
        at[y[inside], x[inside]] = corner[0] + (corner[1] - corner[0]) * u[:, None] + (corner[2] - corner[0]) * v[:, None]
        up[y[inside], x[inside]] = w[0] + (w[1] - w[0]) * u[:, None] + (w[2] - w[0]) * v[:, None]
    return at, up, ~np.isnan(at[..., 0])


def sky(body, p, n, reach):
    """How open a place is: 1 in the open, less in folds and between the legs."""
    out, total = np.zeros(len(p)), 0
    for i, r in enumerate((.12, .3, .6, 1.0)):
        r = r * reach
        d = body.quick(p + n * r)
        w = .8 ** i
        out += w * np.clip(1 - d / r, 0, 1)
        total += w
    return np.clip(1 - out / total * 1.15, .12, 1)


def on_sheet(uv, i):
    x0, y0, size = ROOM[i]
    w = uv.copy()
    w[..., 0] = (x0 + uv[..., 0] * size) / SHEET[0]
    w[..., 1] = (y0 + (1 - uv[..., 1]) * size) / SHEET[1]
    return w


def sheet(kind, body, versions):
    """versions: (points, triangles, uv) from near to tiny. Gives both pictures."""
    color = np.zeros((SHEET[1], SHEET[0], 4), np.uint8)
    face = np.zeros((SHEET[1], SHEET[0], 4), np.uint8)
    color[..., :3], face[..., :] = 128, (128, 255, 128, 255)
    for (points, triangles, uv), (x0, y0, size) in zip(versions, ROOM):
        at, up, on = places(points, triangles, uv, size)
        p = body.settle(at[on], up[on] / np.maximum(np.linalg.norm(up[on], axis=1), 1e-9)[:, None])
        p[:, 0] = np.maximum(p[:, 0], 0)
        s = Skin(body, p)
        s.size = size
        rgb, gloss, relief = kind.paint(s)
        n = s.n
        if relief is not None:                                  # small forms: wrinkles, folds, hair
            g = slope(relief, p, body.fine)
            g -= n * np.einsum("ij,ij->i", g, n)[:, None]
            n = n - g
            n /= np.linalg.norm(n, axis=1)[:, None]
        light = sky(body, p, s.n, kind.shade)
        c = np.concatenate([before_film(np.clip(rgb, 0, 1)), np.clip(gloss, 0, 1)[:, None]], axis=1)
        d = np.concatenate([n * .5 + .5, light[:, None]], axis=1)
        _, (iy, ix) = distance_transform_edt(~on, return_indices=True)
        for picture, v in ((color, c), (face, d)):
            q = np.zeros((size, size, 4))
            q[on] = v
            picture[y0:y0 + size, x0:x0 + size] = np.round(q[iy, ix] * 255)
    return color, face


def before_film(c):
    """Colours as in a photo, turned into those that look so in full sun, once the film of the game's camera has bleached them (car.gdshaderinc has the same sum). The shader's FILM belongs to it."""
    a = np.array([[.5708, .1306, .0891], [.3776, .8430, .1874], [.0516, .0264, .7235]])
    b = np.array([[2.1145, -.3705, -.1659], [-1.0274, 1.5529, -.2547], [-.0871, -.1824, 1.4206]])
    x = np.clip(c ** 2.2 @ a, 1e-4, .95)
    return np.clip(np.maximum((.4902 * x / (1 - x)) ** (1 / 1.3) @ b, 0) / 1.45 * .95, 0, 1) ** (1 / 2.2)


def mix(a, b, t):
    t = np.asarray(t)[:, None] if np.ndim(t) else t
    return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def rgb(text):
    """A colour as in a photo, from 'c8b090'."""
    return np.array([int(text[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


__all__ = ["Skin", "sheet", "mix", "rgb", "noise", "rough", "step", "melt", "np"]
