"""The metro network of 1984 as a whole: where all fifteen lines run, and how deep, so that no tunnel leads through another. rails.py takes a line from here.

    python network.py            under a minute: works it out and lists who passes below whom, the deepest stations and whatever doesn't fit
    python network.py --picture out.png      draws it from above, in the colour of how deep it lies
    python network.py --search   a minute more: looks for a better OVER, after the map or a line has changed

The open data (Île-de-France Mobilités) says where the lines run and when each piece was opened, but not how high. What is known about 1984:
- line 6 is there already, with stations drawn by hand (rails.py): it stays as it is, and whoever crosses it below the ground passes under it, because above it there is no room;
- where a line comes out into the open air, metro.py has its heights (PINNED);
- elsewhere the younger line passes below the older one: it was dug when the other was there. OVER lists the places where that is wrong.
Beyond that every tunnel lies as high as it can: DEEP below the street, below whatever the map has under it (the ring road, quays, cellars, the stairs of the stations), no steeper than STEEP, level in its stations,
and with room for the tunnels it crosses. Each of these rules says "at most as high as that place, plus so much", so there is one highest answer to all of them, and `solve` finds it by applying them until nothing
sinks any more. If two rules contradict each other, lines sink without end: `solve` stops there and says where.

A line can part (13 at La Fourche, 7 at Maison Blanche), go round one way (7bis), or have a tunnel for each direction for a while (10 at Auteuil). So it is made of pieces from fork to fork, which share the point where they meet, and a train's way is a list of stations (WAYS).
"""
import hashlib
import inspect
import itertools
import math
import os
import pickle
import sys
import time

import numpy as np
import shapely
import shapely.ops
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, box, shape

import extent
import metro
import packed
import rails
import sources
from stations import LONGER
from walks import Ground

UNTIL = "1984-12-31"
ALSO = ((657200, 6860400, 658900, 6861100),)     # The trains serve what lies in these boxes, too: Bérault, 150 m from the edge of extent.METRO, between two stations within it (Lambert 93).
STEP = 5.0                  # From point to point (m).
DEEP, STEEP = rails.DEEP, rails.STEEP
RUNNING, STATION = 4.05, 7.8        # Half the width of a tunnel and of a station, with their walls (m),
CROWN, VAULT = 4.45, 5.9            # and how far they reach above the rails, with their masonry.
BELOW = 1.0                         # What a tunnel needs below its rails,
EARTH = .5                          # and what is left between two of them.
ROOMS = 8.1                         # Over the tunnel at the end of a station lies a room from which the stairs lead to both platforms (UnderStation.FORK): up to here above the rails,
FORK = (38.0, 60.0)                 # and from here to there from the middle of the station (m; further out where the platforms are LONGER),
FORK_WIDE = 7.5                     # and it is wider than the tunnel: half of it (m).
WIDE = 1.0                          # Tunnels side by side have so much between them.
FALLS = 90.0                        # Nobody digs deeper than that (m): rules that contradict each other.
LOOP = 60.0                         # The radius of the loop behind the last station.

# A train's way: line, name, the stations it has to pass. The first and the last are its ends in 1984, or the last ones on the map if they lie beyond it.
WAYS = (
    ("1", "", ("Château de Vincennes", "Pont de Neuilly")),
    ("2", "", ("Porte Dauphine", "Nation")),
    ("3", "", ("Pont de Levallois", "Gallieni")),
    ("3bis", "", ("Gambetta", "Porte des Lilas")),
    ("4", "", ("Porte de Clignancourt", "Porte d'Orléans")),
    ("5", "", ("Église de Pantin", "Place d'Italie")),
    ("7", "Ivry", ("Fort d'Aubervilliers", "Mairie d'Ivry")),
    ("7", "Kremlin", ("Fort d'Aubervilliers", "Le Kremlin-Bicêtre")),
    ("7bis", "", ("Louis Blanc", "Botzaris", "Place des Fêtes", "Pré Saint-Gervais", "Danube", "Botzaris")),
    ("8", "", ("Balard", "Créteil–Préfecture")),
    ("9", "", ("Pont de Sèvres", "Mairie de Montreuil")),
    ("10", "Boulogne", ("Gare d'Austerlitz", "Javel - André Citroën", "Église d'Auteuil", "Porte d'Auteuil", "Boulogne - Pont de Saint-Cloud")),
    ("10", "Austerlitz", ("Boulogne - Pont de Saint-Cloud", "Michel Ange-Molitor", "Mirabeau", "Javel - André Citroën", "Gare d'Austerlitz")),
    ("11", "", ("Châtelet", "Mairie des Lilas")),
    ("12", "", ("Porte de la Chapelle", "Mairie d'Issy")),
    ("13", "Saint-Denis", ("Châtillon-Montrouge", "Basilique de Saint-Denis")),
    ("13", "Asnières", ("Châtillon-Montrouge", "Gabriel Péri")),
)
LINES = tuple(dict.fromkeys(way[0] for way in WAYS))
PINNED = {"2": metro.LINES[:1], "5": metro.LINES[1:3], "8": (metro.MARNE,), "13": (metro.MALAKOFF,)}
# Where a line doesn't end in a loop behind its last station here but goes on under the sky, to behind the edge of the map: that piece of it.
EDGES = {"13": metro.MALAKOFF}
# Who passes above although it is younger: (the upper line, the lower one, a station near the place).
# Most of them were found with --search: they keep stations shallow. At the Étoile one of two lines must lie deep, because both pass below line 6.
OVER = (("7", "4", "Châtelet"), ("11", "4", "Châtelet"), ("11", "2", "Belleville"), ("7", "4", "Gare de l'Est"), ("8", "5", "Bastille"), ("8", "1", "Reuilly-Diderot"), ("9", "2", "Nation"),
        ("13", "2", "Place de Clichy"), ("4", "3", "Réaumur Sébastopol"), ("12", "4", "Rennes"), ("2", "1", "Charles De Gaulle-Étoile"))
# Where a line sees the sky and metro.py knows nothing of it: line, the middle of that piece (x and z in the game), half its length (m), and the height of the rails (m above the sea). Bastille: the platforms of line 1 lie right above
# the end of the canal's basin, whose water is at 27. They reach on below the street in the east.
AIR = (("1", (1679.41, 286.87), 56.0, 32.2),)
STOPS = {("1", "Bastille"): (1688.91, 289.98)}         # The open data has the middle of these platforms 16 m too far to the west, in the bend (photos: the awnings begin behind it).
# The open data turns the same bend in a few corners, one of them as tight as 20 m: the cars stood half a metre beside their track. Line, place, how far around it the bend is softened, and over how many metres (m).
EASED = (("1", (1642.0, 264.0), 30.0, 9.0),)
# Lines that really lie side by side, but whose drawing for maps is too close for that: line, station, and by how much they move there (m to the east and to the south).
MOVED = (("7", "Gare de l'Est", (-.5, -4.0)), ("5", "Gare de l'Est", (.5, 2.0)))
# Where a line goes around a ring in one direction, both ends of the ring lie on the tracks that lead there for a while: line, the last station before it, how far behind its middle they part (m), and from where on, along
# the ring from both of its ends, the open data is right again, and whether the trains go around against its order. A train goes over from one end of the timetable to the other on that piece (RailLine.ring), and
# nobody may see the fork from the platform.
RINGS = {"7bis": ("Botzaris", 150.0, (400.0, 395.0), True)}
TIGHT = 50.0                        # The radius of the bends there.
# Where a line parts for good, its trains go to one end and to the other in turns (RailLine.limb). The open data has the fork at La Fourche in the middle of the platforms, so the tracks go straight on from there, and that behind
# Maison Blanche right before the platforms of the Porte d'Italie, so ours lies further back: line, a station before the fork, how far it moves on (m), and for each branch a station and from where on along it the open data is
# right again. The first one is that with more stations: it belongs to the line itself, and the other one is its limb. They may lie in each other's way behind the fork: only one of them is ever there.
FORKS = {"7": ("Tolbiac", -150.0, (("Porte d'Ivry", 0.0), ("Porte d'Italie", 0.0))), "13": ("Liège", 135.0, (("Brochant", 255.0), ("Guy Môquet", 255.0)))}
# Where each direction of a line has a tunnel of its own for a while, and both come together again behind that: a station before they part, one on the way out, and one on the way back. The line itself goes the way out, and the way
# back is its limb (RailLine.eye). The open data has both forks right as they are.
EYES = {"10": ("Mirabeau", "Église d'Auteuil", "Chardon Lagache")}
# Stations where the trains of one direction only stop: that direction. On a ring it is always 0. At Mirabeau the tracks to Boulogne climb through the station, and there is no platform beside them.
PASSED = {("10", "Mirabeau"): 1, ("10", "Église d'Auteuil"): 0, ("10", "Michel Ange-Auteuil"): 0, ("10", "Porte d'Auteuil"): 0, ("10", "Chardon Lagache"): 1, ("10", "Michel Ange-Molitor"): 1}
SHUT = {("10", "Cluny-La Sorbonne")}      # From 1939 to 1988: no train stopped there.
WIDER = {"9", "10"}                   # These lines go on to the edge of the map, and not only to that of extent.METRO.
HIDDEN = 150.0                      # Between two pieces in the open air less than this apart (m) the line runs in the open air as well.
FULL, FADE = 65.0, 130.0            # That far from the station they move all the way, and beyond that ever less.
BED = -2.4                          # Water has this height in the ground, or less: the bed of the Seine.
CANAL = 14.0                        # Where the banks are higher than this (in the game), it is a canal, and its bed lies
LOCK = 6.0                          # so far below them.


class Piece:
    """From one end or fork of a line to the next. at: the numbers of its points in the network, s: how far along each lies (m). loops: which of its two ends go on into a loop."""

    def __init__(self, line, at, s, loops):
        self.line, self.at, self.s, self.loops = line, at, s, loops


class Station:
    def __init__(self, line, name, at, piece, s):
        self.line, self.name, self.at, self.piece, self.s = line, name, at, piece, s          # at: the number of the nearest point

    @property
    def only(self):
        """The direction whose trains alone stop here, or None."""
        return PASSED.get((self.line, self.name), 0 if self.piece.at[0] == self.piece.at[-1] else None)


def the_map(line=None):
    """The part of the map whose stations the trains of a line serve: extent.METRO, or all of it."""
    x0, _, _, y1 = extent.AREA
    return shapely.union_all([box(x0 + i * 200, y1 - (j + 1) * 200, x0 + (i + 1) * 200, y1 - j * 200) for j, row in enumerate(extent.OUTLINE if line in WIDER else extent.METRO) for i, c in enumerate(row) if c == "#"] + [box(*q) for q in ALSO])


def unfolded(c):
    """Without an end that runs back over the line itself: a piece of line 1 goes on to the middle of the Châtelet and then back by 37 m. Trains went to and fro there."""
    c = c[np.append(True, np.hypot(*np.diff(c, axis=0).T) > .01)]
    d = np.diff(c, axis=0)
    d /= np.hypot(*d.T)[:, None]
    back = np.nonzero((d[1:] * d[:-1]).sum(axis=1) < -.99)[0] + 1
    for k in back[::-1]:
        c = c[:k + 1] if k > len(c) / 2 else c[k:]
    return c


def data_of(line, land):
    """The pieces of a line from end or fork to the next (points, and whether each end is one of the line), what was opened when (geometries, years) and its stations {name: Point}. What lies beyond the last station on the map is left out."""
    parts, years = [], []
    for f in rails.features("idfm_lines.geojson"):
        p = f["properties"]
        if p["mode"] == "METRO" and p["indice_lig"] == line and (p["date_mes"] or "9999")[:10] <= UNTIL:
            for g in shapely.get_parts(shape(f["geometry"])):
                parts.append(unfolded(np.column_stack(sources.L93.forward(*np.radians(shapely.get_coordinates(g)).T))))
                years.append(int(p["date_mes"][:4]))
    lines = [LineString(c) for c in parts]
    stations = {}
    for f in rails.features("idfm_stations.geojson"):
        p = f["properties"]
        q = Point(p["x"], p["y"])
        if p["mode"] == "METRO" and p["indice_lig"] == line and (line, p["nom_gares"]) not in SHUT and min(l.distance(q) for l in lines) < 25:
            x, z = STOPS.get((line, p["nom_gares"]), (q.x - 652000, 6861800 - q.y))
            stations[p["nom_gares"]] = Point(652000 + x, 6861800 - z)
    on_it = {name for name, q in stations.items() if land.contains(q)}
    # Ends so close to each other are one.
    ends = np.array([c[k] for c in parts for k in (0, -1)])
    number = np.full(len(ends), -1)
    for i in range(len(ends)):
        if number[i] < 0:
            number[(np.hypot(*(ends - ends[i]).T) < 3.0) & (number < 0)] = i
    chains = []
    for i, c in enumerate(parts):
        c = c.copy()
        a, b = number[2 * i], number[2 * i + 1]
        c[0], c[-1] = ends[a], ends[b]
        chains.append((a, b, c))
    while True:
        # Two pieces that meet where no third one does are one piece, and what has no station on the map goes.
        many = {}
        for k, (a, b, _) in enumerate(chains):
            many.setdefault(a, []).append(k)
            many.setdefault(b, []).append(k)
        pair = next(((n, ks) for n, ks in many.items() if len(ks) == 2 and ks[0] != ks[1]), None)
        if pair:
            n, (i, j) = pair
            (a, b, c), (d, e, f) = chains[i], chains[j]
            if a == n:
                a, b, c = b, a, c[::-1]
            if e == n:
                d, e, f = e, d, f[::-1]
            chains = [q for k, q in enumerate(chains) if k not in (i, j)] + [(a, e, np.vstack([c, f[1:]]))]
            continue
        loose = lambda n: len(many[n]) == 1
        out = []
        for a, b, c in chains:
            g = LineString(c)
            there = sorted(g.project(q) for name, q in stations.items() if name in on_it and g.distance(q) < 25)
            if (loose(a) or loose(b)) and not there:
                continue
            lo = there[0] if loose(a) else 0
            hi = there[-1] if loose(b) else g.length
            out.append((a, b, shapely.get_coordinates(shapely.ops.substring(g, lo, hi)) if lo > .01 or hi < g.length - .01 else c))
        if len(out) == len(chains):
            return [(a, b, c, loose(a), loose(b)) for a, b, c in out], lines, np.array(years), {name: stations[name] for name in on_it}
        chains = out


def bent(start, h, q):
    """From a place on in the direction h (rad) around a bend, until it heads for the first point of q."""
    bend = [start]
    while True:
        left = (math.atan2(*(q[0] - bend[-1])[::-1]) - h + math.pi) % (2 * math.pi) - math.pi
        if abs(left) < .08:
            return bend
        h += math.copysign(4 / TIGHT, left)
        bend.append(bend[-1] + 4 * np.array([math.cos(h), math.sin(h)]))


def softened(c):
    """Not from a straight line into a bend in an instant. The ends stay."""
    s = rails.long_of(c)
    at = np.linspace(0, s[-1], int(s[-1] / 2) + 1)
    soft = np.exp(-(np.subtract.outer(at, at) / 10) ** 2 / 2)
    fine = np.column_stack([np.interp(at, s, c[:, k]) for k in range(2)])
    w = np.clip(np.minimum(at, s[-1] - at) / 30, 0, 1)[:, None]
    return fine * (1 - w) + w * (soft / soft.sum(axis=1)[:, None] @ fine)


def forked(chains, stations, before, on, ways):
    """The pieces of a line that parts (what data_of returns): the one before the fork, which goes on straight for so long (m) or ends sooner, and then the branches in the order of `ways`. All of them run away from the first station or the fork."""
    left = list(chains)
    near = lambda name: left.pop(min(range(len(left)), key=lambda k: LineString(left[k][2]).distance(stations[name])))
    trunk = near(before)
    n, = (n for n in trunk[:2] if sum(n in q[:2] for q in chains) == 3)
    away = lambda q, at: q if q[0] == at else (q[1], q[0], q[2][::-1], q[4], q[3])
    a, b, c, *loose = away(trunk, trunk[1] if trunk[0] == n else trunk[0])
    way = LineString(c)
    d = c[-1] - way.interpolate(way.length - 15).coords[0]
    d /= np.hypot(*d)
    end, shared = c[-1] + d * on, None
    if on < 0:
        part = lambda *q: shapely.get_coordinates(shapely.ops.substring(way, *q))
        c, shared = part(0, way.length + on), part(way.length + on, way.length)
    out = [(a, b, np.vstack([c, end]) if on > 0 else c, *loose)]
    for name, right in ways:
        a, b, c, *loose = away(near(name), n)
        c = c if shared is None else np.vstack([shared, c[1:]])
        if right:
            q = c[np.searchsorted(rails.long_of(c), right):]
            k = int(np.searchsorted(rails.long_of(q), 60))              # softened as far as it has to be
            c = np.vstack([softened(np.vstack([bent(end, math.atan2(d[1], d[0]), q), q[:k + 1]])), q[k + 1:]])
        out.append((a, b, c, *loose))
    return out


def eyed(chains, stations, before, there, back):
    """The pieces of a line whose directions have tunnels of their own for a while (what data_of returns): the one before the fork, the way out, the way back, and the one behind, all of them away from the first station."""
    near = lambda name: min(chains, key=lambda q: LineString(q[2]).distance(stations[name]))
    away = lambda q, n: q if q[0] == n else (q[1], q[0], q[2][::-1], q[4], q[3])
    trunk, out, home = map(near, (before, there, back))
    far, = (q for q in chains if not any(q is p for p in (trunk, out, home)))
    fork, = {*trunk[:2]} & {*out[:2]}
    joint, = {*far[:2]} & {*out[:2]}
    return [away(trunk, trunk[0] if trunk[1] == fork else trunk[1]), away(out, fork), away(home, fork), away(far, joint)]


def parted(chains, station, reach, right, turned):
    """The pieces of a line with a ring (what data_of returns): the piece before the ring goes on straight to where its two ends part, `reach` behind the station, and they bend away from there.
    The ring comes last, as the trains go around it (`turned`: against the order of the data)."""
    ring, = (q for q in chains if q[0] == q[1])
    a, b, c, *loose = next(q for q in chains if q[0] != q[1] and ring[0] in q[:2])
    back = a == ring[0]
    c = c[::-1] if back else c
    way = LineString(c)
    d = c[-1] - way.interpolate(way.length - 15).coords[0]
    d /= np.hypot(*d)
    c = np.vstack([c, c[-1] + d * (reach - way.length + way.project(station))])
    out = [q for q in chains if q[2] is not ring[2] and q[:2] != (a, b)] + [(a, b, c[::-1] if back else c, *loose)]
    ends = []
    for q, far in ((ring[2], right[0]), (ring[2][::-1], right[1])):
        q = q[np.searchsorted(rails.long_of(q), far):]
        ends.append((bent(c[-1], math.atan2(d[1], d[0]), q), q))
    middle = ends[0][1][:len(ends[0][1]) + len(ends[1][1]) - len(ring[2])]
    c = softened(np.vstack([ends[0][0], middle, ends[1][0][::-1]]))
    return out + [(ring[0], ring[1], c[::-1] if turned else c, *ring[3:])]


def street_at(ground, q):
    """The height of the street at places in the game (x, z). All water has the bed of the Seine there: over a canal it is its own bed."""
    h = ground.at(q)
    wet = np.flatnonzero(h < BED)
    if len(wet):
        around = [np.array([math.cos(a), math.sin(a)]) * r for r in (12, 24, 36) for a in np.arange(12) * math.pi / 6]
        banks = np.array([ground.at(q[wet] + d) for d in around])
        banks[banks < BED] = np.nan
        bank = np.nanmedian(np.vstack([banks, np.where(np.isnan(banks).all(axis=0), BED, np.nan)]), axis=0)
        h[wet] = np.where(bank > CANAL, bank - LOCK, h[wet])
    return h


def to_the_edge(c, part):
    """The points c, going on behind their last one along a piece in the open air: from its end that lies nearest to them to the other one."""
    if part.tracks is None:
        part.read()
    t, = part.tracks
    u = t.path.project(Point(c[-1]))
    on = np.column_stack([t.x, t.y])
    near = t.path.distance(Point(c[-1]))
    if near > 30:
        raise SystemExit("the line doesn't meet its piece in the open air: %.0f m" % near)
    inwards = t.path.project(Point(c[-2])) > u
    return np.vstack([c, on[t.s < u - 1][::-1] if inwards else on[t.s > u + 1]])


def loop(c, radius, more=0.0):
    """The points c, going on behind their last one: straight for the other half of a train (so much longer than most), and then around a bend."""
    d = c[-1] - c[-2]
    d /= np.hypot(*d)
    straight = rails.STRAIGHT + more
    angle = np.linspace(0, (rails.BEYOND - straight) / abs(radius), 24)
    ahead, aside = straight + abs(radius) * np.sin(angle), radius * (1 - np.cos(angle))
    return np.vstack([c, c[-1] + ahead[:, None] * d + aside[:, None] * np.array([-d[1], d[0]])])


class Network:
    """xy: all points (Lambert 93). line: the number of their line in LINES, year: when it was opened there. level: whether a point lies in a station, fork: whether the room for its stairs may lie above it, looped: whether it
    lies behind an end of the line. pin: the height of the rails where it is known, or NAN. street: that of the ground above, cap: the highest that the rails may have, z: the one they get (all m above the sea)."""

    def __init__(self, folder, six=None):
        self.ground, self.folder, self.land, self.lands = Ground(folder), folder, the_map(), {line: the_map(line) for line in WIDER}
        self.pieces, self.stations, self.notes = [], [], []
        points, self.line, self.year, self.pin, self.looped = [], [], [], [], []
        count = 0
        taken = []                                           # what the ends of other lines have to keep clear of
        data = {line: data_of(line, self.lands.get(line, self.land)) for line in LINES}
        everything = [LineString(c) for chains, *_ in data.values() for _, _, c, _, _ in chains]
        six = six or packed.read(os.path.join(folder, "rails.bin"))["6"]
        for n, line in enumerate(LINES):
            chains, lines, years, stations = data[line]
            if line in RINGS:
                chains = parted(chains, stations[RINGS[line][0]], *RINGS[line][1:])
            if line in EYES:
                chains = eyed(chains, stations, *EYES[line])
            if line in FORKS:
                chains = forked(chains, stations, *FORKS[line])
            tree, forks = shapely.STRtree(lines), {}
            for a, b, c, loose_a, loose_b in chains:
                own = LineString(c)
                for end, is_loose in ((0, loose_a), (1, loose_b)):
                    if is_loose:
                        c = c[::-1] if end == 0 else c
                        if line in EDGES and EDGES[line].box.contains(Point(c[-1])):
                            c = to_the_edge(c, EDGES[line])
                            c = c[::-1] if end == 0 else c
                            continue
                        # To the side where fewer others are.
                        others = shapely.union_all([g for g in everything if not g.equals(own)] + taken)
                        ways = [loop(c, r, LONGER.get(line, 0)) for r in (LOOP, -LOOP)]
                        near = [others.intersection(LineString(w[len(c) - 1:]).buffer(12)).length for w in ways]
                        c = ways[int(near[1] < near[0])]
                        taken.append(LineString(c[-20:]))
                        c = c[::-1] if end == 0 else c
                c = rails.filled(rails.rounded(c))
                for (x, z), reach, over in (q[1:] for q in EASED if q[0] == line):
                    k = np.clip((reach + 20 - np.hypot(c[:, 0] - 652000 - x, 6861800 - c[:, 1] - z)) / 20, 0, 1)[:, None]
                    s = rails.long_of(c)
                    soft = np.exp(-(np.subtract.outer(s, s) / over) ** 2 / 2) * np.gradient(s)
                    c = c + k * k * (3 - 2 * k) * (soft / soft.sum(axis=1)[:, None] @ c - c)
                for name, by in ((name, by) for l, name, by in MOVED if l == line):
                    k = np.clip((FULL + FADE - np.hypot(c[:, 0] - stations[name].x, c[:, 1] - stations[name].y)) / FADE, 0, 1)
                    c = c + (k * k * (3 - 2 * k))[:, None] * [by[0], -by[1]]
                pin = np.full(len(c), np.nan)
                for (x, z), reach, high in (q[1:] for q in AIR if q[0] == line):
                    pin[np.hypot(c[:, 0] - 652000 - x, 6861800 - c[:, 1] - z) < reach] = high
                if line in PINNED:
                    c, known = self.pinned(c, PINNED[line])
                    pin = np.where(np.isnan(known), pin, known)
                at = np.arange(count, count + len(c))
                # The pieces of a fork share its point.
                for k, key in ((0, a), (-1, b)):
                    if key in forks:
                        at[k] = forks[key]
                    elif not (loose_a if k == 0 else loose_b):
                        forks[key] = at[k]
                points.append(c)
                count += len(c)
                self.line.append(np.full(len(c), n))
                q = shapely.points(c)
                self.year.append(years[tree.nearest(q)])
                self.pin.append(pin)
                s = rails.long_of(c)
                u = shapely.line_locate_point(own, q)
                self.looped.append((shapely.distance(own, q) > 4) & ((u < .5) & loose_a | (u > own.length - .5) & loose_b))
                self.pieces.append(Piece(line, at, s, (loose_a, loose_b)))
                g = LineString(c)
                for name, q in stations.items():
                    if g.distance(q) < 25 and not any(t.line == line and t.name == name for t in self.stations):
                        u = g.project(q)
                        self.stations.append(Station(line, name, at[int(np.argmin(np.abs(s - u)))], self.pieces[-1], u))
        c = np.reshape(six["x"], (-1, 3)).astype(float)
        self.pieces.append(Piece("6", np.arange(count, count + len(c)), np.array(six["s"], float), (True, True)))
        points.append(np.column_stack([c[:, 0] + 652000, 6861800 - c[:, 2]]))
        self.line.append(np.full(len(c), len(LINES)))
        self.year.append(np.full(len(c), 0))
        self.pin.append(c[:, 1] + 28)
        s = self.pieces[-1].s
        self.looped.append((s < six["stop_at"][0] - 48) | (s > six["stop_at"][-1] + 48))
        for name, u in zip(six["stops"].split("\n"), six["stop_at"]):
            self.stations.append(Station("6", name, count + int(np.argmin(np.abs(s - u))), self.pieces[-1], u))
        self.xy, self.line, self.year, self.pin, self.looped = np.vstack(points), *map(np.concatenate, (self.line, self.year, self.pin, self.looped))
        # A fork's point belongs to all of its pieces: the others that lay there go.
        used, where = np.unique(np.concatenate([p.at for p in self.pieces]), return_inverse=True)
        for p, at in zip(self.pieces, np.split(where, np.cumsum([len(p.at) for p in self.pieces])[:-1])):
            p.at = at
        for t in self.stations:
            t.at = t.piece.at[int(np.argmin(np.abs(t.piece.s - t.s)))]
        self.xy, self.line, self.year, self.pin, self.looped = (a[used] for a in (self.xy, self.line, self.year, self.pin, self.looped))
        self.names = (*LINES, "6")
        self.level, self.fork = np.zeros(len(self.xy), bool), np.zeros(len(self.xy), bool)
        tree = cKDTree(self.xy)
        for t in self.stations:
            for reach, what in ((rails.LEVEL, self.level), (FORK[1], self.fork)):
                near = np.array(tree.query_ball_point(self.xy[t.at], reach + LONGER.get(t.line, 0)))
                near = near[self.line[near] == self.line[t.at]]
                what[near] = True
        self.fork &= ~self.looped
        self.half, self.crown = np.where(self.level, STATION, RUNNING), np.where(self.level, VAULT, CROWN)

    def pinned(self, c, lines):
        """Pulls the points c onto the tracks in the open air that metro.py draws, and says how high they are there."""
        pin, s = np.full(len(c), np.nan), rails.long_of(c)
        pull, known = np.zeros_like(c), np.zeros(len(c), bool)
        for part in lines:
            if part.tracks is None:
                part.read()
            for t in part.tracks:
                q = shapely.points(c)
                u = shapely.line_locate_point(t.path, q)
                on = (shapely.distance(t.path, q) < 30) & (u > 0) & (u < t.long)
                if on.sum() * STEP < t.long / 2:
                    continue                                 # Another line passes through the same box.
                pull[on] = np.column_stack([np.interp(u[on], t.s, t.x), np.interp(u[on], t.s, t.y)]) - c[on]
                pin[on] = np.interp(u[on], t.s, t.z)
                known |= on
        if known.any():
            i = np.flatnonzero(known)
            for a, b in zip(i, i[1:]):
                if b - a > 1 and s[b] - s[a] < HIDDEN:
                    # The register leaves out what lies below a roof: line 5 in the Gare d'Austerlitz.
                    for q in (pin, *pull.T):
                        q[a:b + 1] = np.interp(s[a:b + 1], s[[a, b]], q[[a, b]])
                    known[a:b] = True
            i = np.flatnonzero(known)
            next_ = i[np.abs(s[:, None] - s[i][None]).argmin(axis=1)]
            w = np.clip(1 - np.abs(s - s[next_]) / rails.OVER, 0, 1)
            c = c + pull[next_] * (w * w * (3 - 2 * w))[:, None]
        return c, pin

    def beside(self, wide):
        """All points moved to the left of their line by so much."""
        out = np.zeros_like(self.xy)
        for p in self.pieces:
            c = self.xy[p.at]
            left = np.column_stack([-np.gradient(c[:, 1]), np.gradient(c[:, 0])])
            left[np.hypot(*left.T) < 1e-6] = (1, 0)
            out[p.at] = c + left / np.hypot(*left.T)[:, None] * np.broadcast_to(wide, len(self.xy))[p.at][:, None]
        return out

    def caps(self):
        """How high the rails may lie: DEEP below the street, and below everything solid that the map has under it."""
        at = lambda q: street_at(self.ground, np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28
        across = np.array([at(self.beside(np.where(self.fork, np.maximum(self.half, FORK_WIDE), self.half) * k)) for k in (-1, -.5, 0, .5, 1)])
        there = shapely.contains_xy(self.land, *self.xy.T)
        for line, land in self.lands.items():
            mine = self.line == self.names.index(line)
            there[mine] = shapely.contains_xy(land, *self.xy[mine].T)
        across[:, ~there] = np.nan
        with np.errstate(all="ignore"):
            self.street, low = across[2], np.min(across, axis=0)
        for p in self.pieces:
            # Behind the ends of the lines and beyond the edge the street of the last place on the map counts.
            s, known = p.s, ~np.isnan(low[p.at]) & ~self.looped[p.at]
            for a in (self.street, low):
                a[p.at] = np.interp(s, s[known], a[p.at][known])
        self.cap = low - DEEP
        self.why = np.zeros(len(low), int)                   # 0: the street, 1: something solid, 2 + n: the line n, 99: a slope or the level of a station
        tree = cKDTree(self.xy)
        keys = {(int(math.floor((x - 652000) / 200)) + i, int(math.floor((6861800 - y) / 200)) + j) for x, y in self.xy[::8] for i in (-1, 0, 1) for j in (-1, 0, 1)}
        found = []

        def look(v, i, move, whose):
            """v: points in the game, i: the triangles between them. Only what lies below the ground near a line counts."""
            if not len(i):
                return
            v = v.reshape(-1, 3) + move
            lo, hi = v.min(axis=0), v.max(axis=0)
            middle = np.array([(lo[0] + hi[0]) / 2 + 652000, 6861800 - (lo[2] + hi[2]) / 2])
            near = tree.query_ball_point(middle, math.hypot(hi[0] - lo[0], hi[2] - lo[2]) / 2 + STATION + 1)
            if not near:
                return
            p = v[i.reshape(-1, 3)]
            p = p[(p[:, :, 1].min(axis=1) + 28 < np.max(self.street[near]) + 3) & (np.ptp(p[:, :, 1], axis=1) < 70)]          # not the planks that mark the edge of the map (bake.barriers)
            if not len(p):
                return
            q = np.concatenate([p, (p + np.roll(p, 1, axis=1)) / 2, p.mean(axis=1, keepdims=True)], axis=1).reshape(-1, 3)
            q = q[q[:, 1] < 60]
            e = np.column_stack([q[:, 0] + 652000, 6861800 - q[:, 2]])
            d, i = tree.query(e, distance_upper_bound=STATION + 1)
            on = np.isfinite(d)
            on[on] = d[on] < self.half[i[on]] + .5
            q, e, i = q[on], e[on], i[on]
            if len(q):
                h, street = q[:, 1] + 28, np.maximum(at(e), self.street[i])
                # The walls and the bed of a canal are drawn as far down as those of the Seine: whoever draws the tunnels takes them out there.
                on = (h < at(e) - 1.5) & ~((h < 28 + BED + .3) & (street > 28 + CANAL - LOCK))
                found.append(np.column_stack([i[on], h[on], np.full(on.sum(), whose)]))
        for x, z in sorted(keys):
            path = os.path.join(self.folder, "chunk_%d_%d.bin" % (x, z))
            if os.path.exists(path):
                d = packed.read(path)
                corner = np.array([x * 200, 0, z * 200])
                look(d["v"], d["i"], corner, 0)
                look(d["hit"], np.arange(len(d["hit"]) // 3), corner, 0)
        k = 0
        while os.path.exists(path := os.path.join(self.folder, "landmark_%d.bin" % k)):
            d = packed.read(path)
            look(d["v"], d["i"], d["origin"], k + 1)
            k += 1
        self.solid = np.vstack(found)
        i, h = self.solid[:, 0].astype(int), self.solid[:, 1]
        under = np.full(len(low), np.inf)
        np.minimum.at(under, i, h)
        under -= self.crown + EARTH
        self.why[under < self.cap] = 1
        self.cap = np.minimum(self.cap, under)

    def pairs(self):
        """Which points of two lines are so close to each other that one must pass below: (upper, lower, how much lower)."""
        a, b = cKDTree(self.xy).query_pairs(2 * STATION + WIDE, output_type="ndarray").T
        on = (self.line[a] != self.line[b]) & (np.hypot(*(self.xy[a] - self.xy[b]).T) < self.half[a] + self.half[b] + WIDE)
        a, b = a[on], b[on]
        # Older ones above, line 6 (the year 0) above all.
        swap = (self.year[a] > self.year[b]) | (self.year[a] == self.year[b]) & (self.line[a] > self.line[b])
        for upper, lower, name in OVER:
            u, l = self.names.index(upper), self.names.index(lower)
            near = np.min([np.hypot(*(self.xy[a] - self.xy[t.at]).T) for t in self.stations if t.name == name and t.line in (upper, lower)], axis=0) < 250
            swap[near & (self.line[a] == l) & (self.line[b] == u)] = True
            swap[near & (self.line[a] == u) & (self.line[b] == l)] = False
        # Whose height is known lets the other one pass below.
        known = ~np.isnan(self.pin)
        swap = np.where(known[a] != known[b], known[b], swap)
        a, b = np.where(swap, b, a), np.where(swap, a, b)
        # What runs in the open air has the street between itself and the others.
        on = ~(self.pin[a] > self.street[a] - 5)
        a, b = a[on], b[on]
        need = np.where(self.fork[b], ROOMS, self.crown[b]) + BELOW + EARTH
        return a, b, need

    def solve(self):
        """The highest rails that keep all rules."""
        self.caps()
        return self.settle()

    def settle(self):
        a, b, need = self.pairs()
        self.crossed = a, b, need
        fixed = ~np.isnan(self.pin)
        z = np.where(fixed, self.pin, self.cap)
        costs = []
        for p in self.pieces:
            level = self.level[p.at]
            rise = np.abs(np.diff(self.pin[p.at]))               # What is known is right, however steep it is.
            costs.append(np.append(0, np.cumsum(np.where(np.isnan(rise), np.diff(p.s) * np.where(level[1:] & level[:-1], 0, STEEP), rise))))
            # Beside the open air the line is on its way up: there the street doesn't count.
            for k in np.flatnonzero(fixed[p.at] & ~np.roll(fixed[p.at], 1) | fixed[p.at] & ~np.roll(fixed[p.at], -1)):
                z[p.at] = np.where(fixed[p.at], z[p.at], np.maximum(z[p.at], self.pin[p.at[k]] - np.abs(costs[-1] - costs[-1][k])))
        for turn in range(400):
            before = z.copy()
            for p, cost in zip(self.pieces, costs):
                h = z[p.at]
                h = np.minimum(np.minimum.accumulate(h - cost) + cost, (np.minimum.accumulate((h + cost)[::-1])[::-1] - cost))
                np.minimum.at(z, p.at, h)
            np.minimum.at(z, b, z[a] - need)
            if fixed.any():
                self.against = np.flatnonzero(fixed & (z < self.pin - .05))
                z[fixed] = self.pin[fixed]
            if (z < self.street - FALLS).any():
                worst = np.argmin(z - self.street)
                raise SystemExit("the rules contradict each other at %s" % self.where(worst))
            if np.abs(z - before).max() < 1e-3:
                break
        else:
            self.notes.append("not settled after %d turns" % turn)
        self.turns, self.z, self.costs = turn, z, costs
        return self

    def smooth(self):
        """No kinks where a slope begins. What is known stays, and so do the ends of the pieces, where others go on."""
        z = self.z.copy()
        for p in self.pieces:
            if p.line == "6":
                continue
            h, fixed = self.z[p.at], ~np.isnan(self.pin[p.at])
            w = np.exp(-(np.subtract.outer(p.s, p.s) / rails.BENDS) ** 2 / 2)
            soft = np.where(fixed, h, w @ h / w.sum(axis=1))
            for k, ends in ((0, p.loops[0]), (-1, p.loops[1])):
                if not ends:
                    # The others that go on from this fork have the same height there.
                    soft += (h[k] - soft[k]) * np.exp(-(np.abs(p.s - p.s[k]) / 40) ** 2)
            z[p.at] = np.where(fixed, h, soft)
        self.z = z
        return self

    def faults(self):
        """What is wrong with the finished network, whatever `solve` may think of it: tunnels that touch, slopes that are too steep, rails too close to the street. It asks the shapes, not the rules."""
        out = []
        a, b = cKDTree(self.xy).query_pairs(2 * STATION, output_type="ndarray").T
        on = (self.line[a] != self.line[b]) & (np.hypot(*(self.xy[a] - self.xy[b]).T) < self.half[a] + self.half[b])
        a, b = a[on], b[on]
        room = np.maximum(self.z[a] - self.z[b] - self.crown[b], self.z[b] - self.z[a] - self.crown[a])        # from the vault of the lower one to the rails of the upper one
        bad = np.flatnonzero(room < BELOW)
        for key in np.unique(self.line[a[bad]] * 100 + self.line[b[bad]]):
            k = bad[self.line[a[bad]] * 100 + self.line[b[bad]] == key]
            k = k[np.argmin(room[k])]
            out.append("lines %s and %s have only %.1f m between them: %s" % (self.names[key // 100], self.names[key % 100], room[k], self.where(a[k])))
        for p in self.pieces:
            fixed = ~np.isnan(self.pin[p.at])
            steep = np.abs(np.diff(self.z[p.at])) / np.maximum(np.diff(p.s), .5)
            steep[fixed[1:] & fixed[:-1]] = 0
            k = int(np.argmax(steep))
            if steep[k] > STEEP + .005:
                out.append("a slope of %.1f%%: %s" % (steep[k] * 100, self.where(p.at[k])))
        for t in self.stations:
            at = t.piece.at[np.abs(t.piece.s - t.s) < 38 + LONGER.get(t.line, 0)]
            if t.line != "6" and np.ptp(self.z[at]) > .35 and np.isnan(self.pin[at]).any():
                out.append("%s on line %s isn't level: %.2f m from end to end" % (t.name, t.line, np.ptp(self.z[at])))
            if np.isnan(self.pin[t.at]) and self.street[t.at] - self.z[t.at] < VAULT + EARTH:
                out.append("%s on line %s lies only %.1f m below the street" % (t.name, t.line, self.street[t.at] - self.z[t.at]))
        return out

    def where(self, i):
        t = min((t for t in self.stations if t.line == self.names[self.line[i]]), key=lambda t: np.hypot(*(self.xy[t.at] - self.xy[i])))
        x, y = self.xy[i] - [652000, 6861800]
        return "line %s, %.0f m from %s (%.0f, %.0f)" % (t.line, np.hypot(*(self.xy[t.at] - self.xy[i])), t.name, x, -y)

    def because(self, i):
        """Why the rails lie as deep as they do at a point: the chain of rules that hold them down, back to a street, something solid or a height that is known."""
        a, b, need = self.crossed
        out, seen = [], set()
        while len(out) < 12:
            seen.add(i)
            if not np.isnan(self.pin[i]):
                return out + ["whose height is known"]
            over = np.flatnonzero((b == i) & (np.abs(self.z[b] - self.z[a] + need) < .02))
            if len(over):
                i = a[over[0]]
                out.append("below line %s" % self.names[self.line[i]])
                continue
            if self.z[i] > self.cap[i] - .02:
                x, y = self.xy[i] - [652000, 6861800]
                return out + [("something %.1f m below the street" % (self.street[i] - self.cap[i] - self.crown[i] - EARTH) if self.why[i] else "the street, %.1f m lower than here" % (self.street[i] - self.cap[i] - DEEP) if self.street[i] - self.cap[i] > DEEP + 1 else "the street")
                              + " at %.0f, %.0f" % (x, -y)]
            # Held down by a neighbour: go on along the line to the place that does it.
            for p, cost in zip(self.pieces, self.costs):
                k = np.flatnonzero(p.at == i)
                if len(k):
                    held = np.flatnonzero(np.abs(self.z[p.at] + np.abs(cost - cost[k[0]]) - self.z[i]) < .02)
                    ends = [j for j in held if p.at[j] not in seen and (self.z[p.at[j]] > self.cap[p.at[j]] - .02 or not np.isnan(self.pin[p.at[j]]) or np.any((b == p.at[j]) & (np.abs(self.z[b] - self.z[a] + need) < .02)))]
                    if ends:
                        j = min(ends, key=lambda j: abs(p.s[j] - p.s[k[0]]))
                        out.append("%.0f m along" % abs(p.s[j] - p.s[k[0]]))
                        i = p.at[j]
                        break
            else:
                return out + ["?"]
        return out

    def crossings(self):
        """Where two lines pass over each other, or side by side: a list of (upper line, lower line, number of a point of the lower one in the middle, how long (m), depth of both below the street)."""
        a, b, _ = self.crossed
        out = []
        key = self.line[a] * 100 + self.line[b]
        for k in np.unique(key):
            of = np.flatnonzero(key == k)
            i = np.unique(b[of])
            # Points of the lower line less than 60 m apart belong together.
            groups = np.split(i, np.flatnonzero((np.diff(i) > 12) | (np.hypot(*np.diff(self.xy[i], axis=0).T) > 60)) + 1)
            for g in groups:
                m = g[len(g) // 2]
                u = a[of][np.isin(b[of], g)]
                u = u[np.argmin(np.hypot(*(self.xy[u] - self.xy[m]).T))]
                out.append((self.names[k // 100], self.names[k % 100], m, len(g) * STEP, self.street[u] - self.z[u], self.street[m] - self.z[m]))
        return out


def search(net, least=8, seconds=50):
    """Looks for the places where the older line should pass below after all: a better OVER. It turns two lines around, or two pairs of them near each other, and keeps what makes the stations shallower by `least` metres
    in all (those below 16 m count three times)."""
    global OVER
    at = np.array([t.at for t in net.stations])

    def cost(over):
        global OVER
        OVER = tuple(over)
        try:
            net.settle()
        except SystemExit:
            return math.inf
        d = (net.street - net.z)[at]
        return np.clip(d - DEEP, 0, None).sum() + 2 * np.clip(d - 16, 0, None).sum() + 1e4 * len(net.against)

    def turned(over, new):
        """`over` with the lines of `new` the other way round there."""
        rest = [q for q in over if not (q[2] == new[2] and set(q[:2]) == set(new[:2]))]
        return rest if len(rest) < len(over) else [*over, new]
    got, start = [], time.time()
    best = cost(got)
    while time.time() - start < seconds:
        cost(got)
        places = []
        for upper, lower, m, *_, low in net.crossings():
            t = min((t for t in net.stations if t.line in (upper, lower)), key=lambda t: np.hypot(*(net.xy[t.at] - net.xy[m])))
            if upper != "6" and low > 14 and np.hypot(*(net.xy[t.at] - net.xy[m])) < 240:
                places.append(((lower, upper, t.name), net.xy[m]))
        tries = [(cost(turned(got, a)) + least, turned(got, a)) for a, _ in places]
        for (a, p), (b, q) in itertools.combinations(places, 2):
            if np.hypot(*(p - q)) < 260:
                both = turned(turned(got, a), b)
                tries.append((cost(both) + 2 * least, both))
        value, new = min(tries, key=lambda q: q[0])
        if value >= best:
            break
        got, best = new, cost(new)
        print("  %4.0f with %s" % (best, got[-1]), flush=True)
    OVER = tuple(got)
    net.settle()
    print("OVER = (%s)" % ", ".join("(\"%s\", \"%s\", \"%s\")" % q for q in got))


def solved(folder, six=None):
    """The solved network, without the ground and what is solid. It is kept in raw/ until the map or one of the scripts changes: working it out takes 40 s. six: line 6, if rails.py has just made it."""
    key = hashlib.sha1()
    for name in ("network.py", "metro.py", "extent.py", "walks.py", "metro_entrances.py", "metro_entrances.txt"):
        with open(os.path.join(os.path.dirname(sources.RAW), name), "rb") as f:
            key.update(f.read())
    # Of rails.py only what is used here, and line 6.
    key.update(repr([getattr(rails, name) for name in ("DEEP", "STEEP", "LEVEL", "BENDS", "OVER", "FILL", "BEYOND", "STRAIGHT")] + [LONGER]).encode())
    for what in (rails.features, rails.long_of, rails.rounded, rails.filled):
        key.update(inspect.getsource(what).encode())
    six = six or packed.read(os.path.join(folder, "rails.bin"))["6"]
    key.update(np.asarray(six["x"], np.float32).tobytes())
    for e in sorted(os.scandir(folder), key=lambda e: e.name):
        if e.name.startswith(("chunk_", "landmark_", "ground_")):
            key.update(("%s %d %d" % (e.name, e.stat().st_size, e.stat().st_mtime_ns)).encode())
    path = os.path.join(sources.RAW, "network.pickle")
    if os.path.exists(path):
        with open(path, "rb") as f:
            known, net = pickle.load(f)
        if known == key.hexdigest():
            return net
    net = Network(folder, six).solve()
    net.smooth()
    net.ground, net.solid = None, None
    with open(path, "wb") as f:
        pickle.dump((key.hexdigest(), net), f)
    return net


def report(net):
    deep = net.street - net.z
    print("\n%d points, %d stations of %d lines, settled after %d turns" % (len(net.xy), len(net.stations), len(net.names), net.turns))
    for n, line in enumerate(net.names):
        long = sum(p.s[-1] - sum(p.loops) * rails.BEYOND for p in net.pieces if p.line == line) / 1000
        mine = [t for t in net.stations if t.line == line]
        below = sorted(((deep[t.at], t.name) for t in mine), reverse=True)
        print("  line %-4s %5.1f km, %2d stations, on average %.1f m below the street; deepest: %s" % (line, long, len(mine), np.mean([d for d, _ in below]), ", ".join("%s %.0f" % (n, d) for d, n in below[:4])))
    many = net.crossings()
    print("\n%d places where one line passes below another:" % len(many))
    for u, l, m, long, high, low in sorted(many, key=lambda q: -q[5]):
        print("  %-4s below %-4s %5.1f m and %5.1f m below the street, for %4.0f m: %s" % (l, u, low, high, long, net.where(m)))
    print("\nWhy the deepest stations lie so deep:")
    for t in sorted(net.stations, key=lambda t: -deep[t.at])[:24]:
        print("  %-4s %-28s %4.1f m: %s" % (t.line, t.name, deep[t.at], ", ".join(net.because(t.at))))
    wrong = net.faults()
    print("\nWHAT IS WRONG:" if wrong else "\nNo tunnel touches another, no slope is steeper than %.0f%%, and all stations are level." % (STEEP * 100))
    for one in wrong:
        print("  " + one)
    for note in net.notes:
        print("  " + note)


def picture(net, path):
    """The network from above, in the colour of how deep it lies."""
    from PIL import Image, ImageDraw, ImageFont
    k, twice = .105, 2
    (x0, _), (_, y1) = net.xy.min(axis=0) - 400, net.xy.max(axis=0) + 400
    x1, y0 = net.xy[:, 0].max() + 400, net.xy[:, 1].min() - 400
    at = lambda c: [tuple(q) for q in np.column_stack([(c[:, 0] - x0) * k, (y1 - c[:, 1]) * k]) * twice]
    im = Image.new("RGB", (int((x1 - x0) * k) * twice, int((y1 - y0) * k) * twice), "#f4efe2")
    d = ImageDraw.Draw(im)
    for g in shapely.get_parts(net.land):
        d.polygon(at(shapely.get_coordinates(g.exterior)), fill="#e6decb")
    steps = [(-99, "#2f9e58", "in the open air, or just below the street"), (10.5, "#e0a100", "10 to 15 m"), (15, "#dd6b20", "15 to 20 m"), (20, "#b3261e", "20 to 32 m")]
    deep = net.street - net.z
    for from_, colour, _ in steps:
        for p in net.pieces:
            c, h = net.xy[p.at], deep[p.at]
            for i in np.flatnonzero((np.maximum(h[1:], h[:-1]) >= from_)):
                d.line(at(c[i:i + 2]), fill=colour, width=4 * twice)
    for t in net.stations:
        (x, y), = at(net.xy[t.at][None])
        r = 3.2 * twice
        d.ellipse((x - r, y - r, x + r, y + r), fill="white", outline="#222", width=twice)
    try:
        font = ImageFont.truetype("Arial Bold.ttf", 15 * twice)
    except OSError:
        font = ImageFont.load_default(15 * twice)
    for t in sorted(net.stations, key=lambda t: -deep[t.at])[:9]:
        (x, y), = at(net.xy[t.at][None])
        d.text((x + 7 * twice, y - 9 * twice), "%s %.0f m" % (t.name.replace("Charles De Gaulle-", ""), deep[t.at]), font=font, fill="#222", stroke_width=3 * twice, stroke_fill="#f4efe2")
    for n, (_, colour, text) in enumerate(steps):
        y = im.height - (len(steps) - n) * 26 * twice - 10 * twice
        d.line((20 * twice, y, 60 * twice, y), fill=colour, width=6 * twice)
        d.text((70 * twice, y - 9 * twice), text, font=font, fill="#222")
    im.resize((im.width // twice, im.height // twice), Image.LANCZOS).save(path)


if __name__ == "__main__":
    start = time.time()
    net = Network(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "paris")).solve()
    if "--search" in sys.argv:
        search(net)
    net.smooth()
    report(net)
    if "--picture" in sys.argv:
        picture(net, sys.argv[sys.argv.index("--picture") + 1])
    print("  %.1f s" % (time.time() - start))
