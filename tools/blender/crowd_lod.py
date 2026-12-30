"""The version of a person for more than 50 m away, on the same points as the light copy, so that the game needs one table of movement for both.

`targets` says for every point which other one takes its place. A triangle whose corners fall together is gone.
Godot's own simplifier left out whole heads, hands and skirts: a person is some twenty loose parts, with seams between their colours.
Here no part vanishes but crumbs, and faces, hair and outlines keep more than flat cloth.
"""
import heapq

import numpy as np

CRUMB = .0022       # parts with less cloth or hair than this (m2) are left out: buttons, single curls
FRAMES = .012       # the same for what nobody dyes on a head: with a few triangles left, spectacles became sunglasses
FINE = 5.0          # how much more an error counts on the head


def _parts(n, faces):
    up = list(range(n))

    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i

    for a, b, c in faces:
        up[root(a)] = root(b)
        up[root(c)] = root(b)
    return np.array([root(f[0]) for f in faces])


def targets(points, faces, zones, wanted, neck):
    """points: n x 3, z up. faces: m x 3. zones: m, what each face is dyed with. wanted: how many triangles may be left. neck: its height."""
    points, faces, zones = np.asarray(points, float), np.asarray(faces, int), np.asarray(zones, int)
    n = len(points)
    to = np.arange(n)
    normal = np.cross(points[faces[:, 1]] - points[faces[:, 0]], points[faces[:, 2]] - points[faces[:, 0]])
    area = np.linalg.norm(normal, axis=1) / 2
    part = _parts(n, faces)
    alive = area > 0
    for q in np.unique(part):
        its = part == q
        on_head = zones[np.flatnonzero(its)[0]] == 0 and points[np.unique(faces[its])][:, 2].min() > neck
        if area[its].sum() < (FRAMES if on_head else CRUMB):
            alive &= ~its
            to[np.unique(faces[its])] = faces[its][0, 0]

    # Quadrics: the distance to the planes around a point, and to its open edges and the borders between two dyes.
    quad = np.zeros((n, 4, 4))
    edges = {}
    for i in np.flatnonzero(alive):
        f, m = faces[i], normal[i] / (2 * area[i])
        plane = np.append(m, -m @ points[f[0]])
        weight = area[i] * (FINE if points[f][:, 2].min() > neck else 1.0)
        for v in f:
            quad[v] += np.outer(plane, plane) * weight
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            edges.setdefault((min(a, b), max(a, b)), []).append(i)
    for (a, b), its in edges.items():
        if len(its) == 2 and zones[its[0]] == zones[its[1]]:
            continue
        along = points[b] - points[a]
        for i in its:
            side = np.cross(along, normal[i])
            long = np.linalg.norm(side)
            if long > 0:
                plane = np.append(side / long, -(side / long) @ points[a])
                quad[a] += np.outer(plane, plane) * (along @ along) * 2
                quad[b] += np.outer(plane, plane) * (along @ along) * 2

    around = [set() for _ in range(n)]
    for i in np.flatnonzero(alive):
        for v in faces[i]:
            around[v].add(i)
    corners = [list(f) for f in faces]
    version = [0] * n
    heap = []

    def neighbours(v):
        return {w for i in around[v] for w in corners[i]} - {v}

    def cost(v, w):
        """Of moving v to w, or None if that would fold the cloth, pinch it or carry a dye across its border."""
        if not {zones[i] for i in around[v]} <= {zones[i] for i in around[w]}:
            return None
        if len(neighbours(v) & neighbours(w)) != sum(1 for i in around[v] if w in corners[i]):
            return None
        for i in around[v]:
            c = corners[i]
            if w in c:
                continue
            k = c.index(v)
            a, b = points[c[(k + 1) % 3]], points[c[(k + 2) % 3]]
            old, new = np.cross(a - points[v], b - points[v]), np.cross(a - points[w], b - points[w])
            if old @ new < .25 * np.linalg.norm(old) * np.linalg.norm(new) or new @ new < 1e-14:
                return None
        at = np.append(points[w], 1.0)
        gap = points[v] - points[w]
        return at @ (quad[v] + quad[w]) @ at + 1e-7 * (gap @ gap)

    def offer(v):
        for w in neighbours(v):
            c = cost(v, w)
            if c is not None:
                heapq.heappush(heap, (c, v, w, version[v], version[w]))

    for v in range(n):
        if around[v]:
            offer(v)
    left = int(alive.sum())
    while left > wanted and heap:
        _, v, w, a, b = heapq.heappop(heap)
        if not around[v] or not around[w] or version[v] != a or version[w] != b:
            continue
        near = neighbours(v)
        for i in list(around[v]):
            if w in corners[i]:
                for x in corners[i]:
                    around[x].discard(i)
                left -= 1
            else:
                corners[i][corners[i].index(v)] = w
                around[w].add(i)
        around[v] = set()
        quad[w] += quad[v]
        to[v] = w
        for x in near | {w}:
            version[x] += 1
        for x in near | {w}:
            if around[x]:
                offer(x)
    for v in range(n):
        while to[to[v]] != to[v]:
            to[v] = to[to[v]]
    return to
