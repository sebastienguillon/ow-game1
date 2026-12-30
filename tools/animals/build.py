"""Makes the animals of the zoo: assets/animals/<kind>.bin (three versions of the body, its bones and every clip) and two pictures of its skin.

    <Python of tools/paris/.venv> tools/animals/build.py [kind ...] [--draft] [--same]

--draft makes coarse pictures (a quarter of the time), --same keeps the bodies and only paints them and moves them anew.

Every kind is drawn in a file of its own from sizes read off photos (nothing of the photos goes into the game):
  species.py   what they have in common           anatomy.py   parts and how they melt into one skin
  paint.py     colours and small forms            motion.py    joints, steps and clips
  unwrap.py    runs in Blender: simplifies the skin and lays it out flat
Never edit the results; change a script and build again, then let Godot import the pictures. tests/animals.gd draws them all.
"""
import concurrent.futures
import importlib
import os
import struct
import subprocess
import sys
import time
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "assets", "animals")
WORK = os.path.join(HERE, "raw")
KINDS = ["elephant", "giraffe", "zebra", "lion", "lioness", "oryx", "okapi", "bear", "polar", "baboon", "rhino", "panda", "flamingo", "penguin", "sealion"]
BLENDER = os.environ.get("BLENDER") or next((p for p in (r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe", "/Applications/Blender.app/Contents/MacOS/Blender") if os.path.exists(p)), "blender")


def kind_of(name):
    for c in vars(importlib.import_module(FILES.get(name, name))).values():
        if isinstance(c, type) and getattr(c, "name", "") == name:
            return c
    raise SystemExit("no kind called " + name)


FILES = {"lioness": "lion", "bear": "bears", "polar": "bears", "panda": "bears", "flamingo": "birds", "penguin": "birds"}                                                     # kinds that share the file of another


def body_of(k):
    from anatomy import Body
    for q in k.parts:
        if q.name in ("ear", "wing"):                          # thinner than the net's squares it would come out in shreds
            q.b = np.maximum(q.b, .8 * k.size)
    b = Body(k.parts, k.joints, k.dents)
    b.fine = k.fine
    return b


def skin(name):
    k = kind_of(name)
    b = body_of(k)
    p, q = b.skin(k.size)
    np.savez(os.path.join(WORK, name + "_skin.npz"), points=p, squares=q, field=b.sample[0], origin=b.sample[1], size=b.sample[2])
    return len(q)


def unwrap(names):
    """All kinds in one go: Blender takes 17 s to start here."""
    args = [str(x) for n in names for x in (n, *kind_of(n).triangles)]
    r = subprocess.run([BLENDER, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.join(HERE, "unwrap.py"), "--", WORK, *args], capture_output=True, text=True, errors="replace")
    if r.returncode or r.stdout.count("UNWRAPPED") != 3 * len(names):
        raise SystemExit(r.stdout[-3000:] + r.stderr[-2000:])


def whole(body, points, triangles, uv, names):
    """Both halves with their bones: what the game draws. The left one is the right one in the mirror."""
    from paint import Skin
    p = points.copy()
    moving = p[:, 0] > 1e-6
    p[moving] = body.settle(p[moving], body.normals(p[moving]))
    p[:, 0] = np.maximum(p[:, 0], 0)
    s = Skin(body, p)
    w = s.weights(names)
    # Skin follows its neighbours a little.
    links = np.unique(np.sort(np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]]), axis=1), axis=0)
    for _ in range(2):
        total, times = w.copy() * 2, np.full(len(w), 2.0)
        for a, b in (links.T, links.T[::-1]):
            np.add.at(total, a, w[b])
            np.add.at(times, a, 1)
        w = total / times[:, None]
    mirror = np.array([names.index(n[:-2] + "_L") if n.endswith("_R") else i for i, n in enumerate(names)])
    # On the middle line, both sides pull alike.
    middle = p[:, 0] < 1e-6
    w[middle] = (w[middle] + w[middle][:, np.argsort(np.argsort(mirror))] * 0)
    both = w.copy()
    for i, j in enumerate(mirror):
        if i != j:
            both[middle, j] = w[middle, i] / 2
            both[middle, i] = w[middle, i] / 2
    left = np.zeros_like(w)
    for i, j in enumerate(mirror):
        left[:, j] += w[:, i]
    left[middle] = both[middle]
    w[middle] = both[middle]
    corner = np.column_stack([triangles.reshape(-1), np.round(uv.reshape(-1, 2) * 8192)]).astype(np.int64)
    rows, index = np.unique(corner, axis=0, return_inverse=True)
    index = index.reshape(-1, 3)
    at = rows[:, 0]
    t = uv.reshape(-1, 2)[np.unique(index.reshape(-1), return_index=True)[1]]
    n = s.n.copy()
    n[middle, 0] = 0
    n /= np.linalg.norm(n, axis=1)[:, None]
    P = np.concatenate([p[at], p[at] * [-1, 1, 1]])
    N = np.concatenate([n[at], n[at] * [-1, 1, 1]])
    T = np.concatenate([t, t])
    W = np.concatenate([w[at], left[at]])
    # Blender counts against the clock, Godot with it.
    I = np.concatenate([index[:, ::-1], index + len(at)])
    best = np.argsort(-W, axis=1)[:, :4]
    v = np.take_along_axis(W, best, axis=1)
    v = v / v.sum(1)[:, None]
    v = np.round(v * 255)
    v[:, 0] += 255 - v.sum(1)
    side = np.concatenate([np.ones(len(at)), np.zeros(len(at))])
    return P, N, T, I, best.astype(np.uint8), v.astype(np.uint8), side


def versions_of(name):
    out = []
    for i in range(3):
        with np.load(os.path.join(WORK, "%s_%d.npz" % (name, i))) as d:
            out.append((d["points"], d["triangles"], d["uv"]))
    return out


def pictures(name):
    import paint
    start = time.time()
    k = kind_of(name)
    body = body_of(k)
    with np.load(os.path.join(WORK, name + "_skin.npz")) as d:
        body.sample = (d["field"], d["origin"], float(d["size"]))
        body.points = d["points"]
    color, face = paint.sheet(k, body, versions_of(name))
    Image.fromarray(color).save(os.path.join(OUT, name + "_color.webp"), quality=92, method=4, exact=True)
    Image.fromarray(face).save(os.path.join(OUT, name + "_face.webp"), quality=94, method=4, exact=True)
    return "%-10s pictures (%.0f s)" % (name, time.time() - start)


def moves(name):
    """The bones, the clips and the three bodies of one kind."""
    import paint
    from motion import Clips
    start = time.time()
    k = kind_of(name)
    body = body_of(k)
    clips = getattr(k, "clips", Clips)(k)
    names = clips.rig.names
    rows, table, at = [], {}, 0
    for clip, (poses, stride) in clips.all().items():
        poses = np.array(poses + poses[:1]) if clip != "down" else np.array(poses)
        table[clip] = [at, len(poses) - 1, stride]
        at += len(poses)
        rows.append(poses)
    rows = np.concatenate(rows)                                # pictures, bones, 3 rows of 4
    out = {"bones": len(names), "names": " ".join(names), "clips": {c: ("float", v) for c, v in table.items()}, "rows": len(rows), "motion": rows.reshape(len(rows), -1).astype("<f2").tobytes()}
    count = []
    for i, (p, t, uv) in enumerate(versions_of(name)):
        P, N, T, I, B, W, side = whole(body, p, t, paint.on_sheet(uv, i), names)
        out["points%d" % i], out["normals%d" % i], out["uvs%d" % i], out["index%d" % i] = ("vector3", np.round(P, 4)), ("vector3", np.round(N, 3)), ("vector2", T), ("int", I.reshape(-1))
        out["bones%d" % i], out["weights%d" % i], out["side%d" % i] = B.tobytes(), W.tobytes(), side.astype(np.uint8).tobytes()
        count.append(len(I))
    data = variant(out)
    packed = struct.pack("<I", len(data)) + zlib.compress(data, 9)
    with open(os.path.join(OUT, name + ".bin"), "wb") as f:
        f.write(packed)
    return "%-10s %s triangles, %d bones, %d pictures of movement, %d KB, feet miss their place by up to %.1f cm (%.0f s)" % (name, " / ".join(map(str, count)), len(names), len(rows), len(packed) // 1024, clips.worst * 100, time.time() - start)


def variant(v):
    """Godot's own format for stored values, read by bytes_to_var() (as in tools/paris/bake.py)."""
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    if isinstance(v, dict):
        return struct.pack("<II", 27, len(v)) + b"".join(variant(k) + variant(w) for k, w in v.items())
    if isinstance(v, str):
        b = v.encode()
        return struct.pack("<II", 4, len(b)) + pad(b)
    if isinstance(v, int):
        return struct.pack("<Ii", 2, v)
    if isinstance(v, bytes):
        return struct.pack("<II", 29, len(v)) + pad(v)
    kind, a = v
    code, width, dtype = {"int": (30, 1, "<i4"), "float": (32, 1, "<f4"), "vector2": (35, 2, "<f4"), "vector3": (36, 3, "<f4")}[kind]
    a = np.asarray(a).astype(dtype).reshape(-1, width)
    return struct.pack("<II", code, len(a)) + a.tobytes()


def main():
    names = [a for a in sys.argv[1:] if a[0] != "-"] or KINDS
    if "--draft" in sys.argv:
        os.environ["DRAFT"] = "1"
    for d in (OUT, WORK):
        os.makedirs(d, exist_ok=True)
    start = time.time()
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        if "--same" not in sys.argv:
            print("skins:", list(pool.map(skin, names)), "squares, %.0f s" % (time.time() - start), flush=True)
            unwrap(names)
            print("unwrapped, %.0f s" % (time.time() - start), flush=True)
        for job in concurrent.futures.as_completed([pool.submit(step, n) for n in names for step in (pictures, moves)]):
            print(job.result(), flush=True)
    print("done in %.0f s" % (time.time() - start))


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main()
