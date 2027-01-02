"""Finds the doors that people get in by: scripts/vehicles/door_shapes.gd.

The doors of the cars are only drawn: a body is one mesh, with thin dark strips for the joints. While a door moves, the game draws
the body twice, once without the door and once nothing but the door (car_door.gdshader). This script says where a door ends. It reads
the finished models (assets/vehicles/*.glb), draws each from the side and follows the joints up from the sill and then along the window.
Where a joint is missing, or closed in a way the search can't follow, HAND has the outline.

  python tools/vehicle_doors.py                   all models (half a minute)
  python tools/vehicle_doors.py golf1 bx          only these; the others stay as they are
  python tools/vehicle_doors.py --sheet out.png   also a picture of the outlines on the cars. Look at it after a change to a model.
Run it with the Python of tools/paris/.venv (numpy, scipy, shapely, Pillow).

Axes as in the game: x to the right, y up, -z ahead. A door on the right is the mirror image of the one on the left.
"""
import json
import os
import re
import struct
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import Point, Polygon, box as rectangle
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "..", "assets", "vehicles")
FACTORY = os.path.join(HERE, "..", "scripts", "vehicles", "vehicle_factory.gd")
OUT = os.path.join(HERE, "..", "scripts", "vehicles", "door_shapes.gd")
STEP = .003             # a pixel of the side view (m)
FRAME = .030            # width of a window frame where no joint is drawn
DEEP = .045             # how thick a door is around its window, and where the cabin has no wall
# Where the inner side of a door lies (x), if it is upright and further in than others: the air for the radiators passes behind the skin of this one.
LINING = {"testarossa": -.668}
# Doors with a ledge and an arm rest of their own, which reach further in than a door is thick: boxes that turn along (x, y, z from, then to).
PARTS = {
    "testarossa": [(-.72, .46, -.53, -.595, .645, .16)],
    "camargue": [(-.90, .61, -.19, -.66, .71, .29)],
    "targa": [(-.81, .39, -.37, -.683, .808, .43), (-.71, .45, -.37, -.595, .63, .43)],
    "targa_open": [(-.81, .39, -.37, -.683, .808, .43), (-.71, .45, -.37, -.595, .63, .43)],
    "porsche911_open": [(-.72, .30, -.25, -.600, .885, .56), (-.67, .53, -.22, -.573, .75, .43)]}
# Buses have their door at the front on the right: two leaves that fold inwards, both against the front ("pair") or one to each side ("apart").
# from, to: its edges along the bus; split: where the leaves meet; button: beside the door, z and y. One gets in over a step in a well.
BUSES = {
    "sc10": {"from": -4.905, "to": -4.190, "split": -4.566, "bottom": .315, "top": 2.384, "floor": .660, "folds": "pair", "button": (-4.940, 1.175)},
    "pr180": {"from": -5.082, "to": -3.708, "split": -4.395, "bottom": .300, "top": 2.384, "floor": .650, "folds": "apart", "button": (-5.150, 1.175)}}
PARTS["pr180"] = [(-1.22, .50, -5.03, -1.09, 1.65, -3.76)]      # the rails on its leaves
GRID = (6, 8)           # points along and up at which the skin is measured
MOST = 40               # points of an outline that the shader has room for
TRIM, CABIN, TIRE, BOWL = 1, 6, 8, 10


def turned(points):
    """From the car scripts (y ahead, z up) to the game."""
    return [(-p[0], p[1]) for p in points]


# Outlines by hand, taken over from the car scripts in tools/blender.
HAND = {
    "ami8": turned([(.718, .326), (.736, .551), (.737, .653), (.727, .743), (.691, .839), (.605, .956), (.332, 1.265), (.296, 1.298), (.265, 1.319), (.190, 1.334), (-.159, 1.343),
                    (-.399, 1.334), (-.381, 1.304), (-.347, 1.202), (-.318, 1.136), (-.270, .980), (-.217, .908), (-.157, .743), (-.141, .650), (-.136, .524), (-.149, .326)]),
    "mustang_marginal": turned([(.516, .333), (.558, .520), (.559, .755), (.501, .923), (.396, .937), (.068, 1.218), (-.080, 1.246),
                                (-.528, 1.242), (-.681, 1.232), (-.704, .926), (-.727, .755), (-.713, .500), (-.699, .333)]),
    "beetle": turned([(-.356, 1.352), (-.355, 1.150), (-.354, .916), (-.350, .700), (-.348, .345), (-.340, .318), (-.315, .306), (.300, .307), (.580, .309), (.606, .318),
                      (.614, .345), (.612, .600), (.603, .860), (.592, .930), (.532, 1.000), (.475, 1.085), (.409, 1.173), (.357, 1.238), (.303, 1.280), (.236, 1.314), (.168, 1.335), (.050, 1.350),
                      (-.066, 1.355), (-.250, 1.358), (-.356, 1.355)]),
    "cinquecento": turned([(.470, .902), (.572, .840), (.592, .800), (.594, .706), (.592, .518), (.591, .420), (.572, .350), (.510, .312), (-.263, .326), (-.318, .344), (-.351, .400), (-.357, .484),
                           (-.352, .677), (-.336, .813), (-.339, .952), (-.312, 1.150), (-.290, 1.200), (-.240, 1.212), (-.160, 1.216), (.150, 1.207), (.240, 1.193), (.306, 1.160), (.392, 1.064)]),
    "estafette": turned([(1.780, .752), (1.762, 1.10), (1.722, 1.284), (1.558, 1.742), (.862, 1.746), (.855, 1.28), (.853, .757)]),
    "j7": turned([(1.012, .602), (1.015, 1.10), (1.010, 1.60), (1.006, 2.015), (1.700, 2.015), (1.770, 1.80), (1.850, 1.56), (1.950, 1.28), (2.000, 1.08), (2.025, .86), (2.030, .60), (2.020, .345),
                  (1.632, .345), (1.612, .395), (1.572, .478), (1.500, .545), (1.400, .584), (1.250, .602)]),
    "j9": turned([(1.0445, .5505), (1.979, .569), (1.986, .676), (1.993, .782), (1.994, .912), (1.991, 1.029), (1.966, 1.146), (1.914, 1.286), (1.858, 1.464), (1.784, 1.663), (1.709, 1.845), (1.663, 1.972),
                  (1.0445, 1.972)]),
    "trafic": turned([(1.4985, 1.264), (1.4950, 1.220), (1.4830, 1.080), (1.4710, .925), (1.4650, .845), (1.3700, .845), (1.2650, .832), (1.1750, .787), (1.1050, .721), (1.0580, .648), (1.0250, .582),
                      (1.0010, .505), (.9870, .443), (.3560, .434), (.3570, .592), (.3620, .930), (.3630, 1.280), (.3690, 1.500), (.3780, 1.912), (.9500, 1.917), (1.0050, 1.910), (1.0420, 1.888),
                      (1.0850, 1.847), (1.2170, 1.707), (1.3790, 1.533), (1.5180, 1.370), (1.6120, 1.266)]),
    "sg2": turned([(y - .0207 * z, z + .0207 * y) for y, z in [(1.196, 1.975), (1.185, .975), (1.28, .965), (1.40, .962), (1.50, .952), (1.60, .915), (1.68, .855), (1.735, .77), (1.785, .65), (1.815, .535),
                   (2.10, .530), (2.110, .75), (2.112, 1.0), (2.105, 1.2), (2.095, 1.28), (2.08, 1.36), (2.05, 1.46), (2.0, 1.60), (1.95, 1.745), (1.90, 1.88), (1.868, 1.968)]]),
    "jn90": turned([(1.560, 2.312), (1.512, 2.00), (1.471, 1.70), (1.446, 1.50), (1.446, 1.20), (1.441, 1.129), (1.50, 1.120), (1.60, 1.100), (1.70, 1.066), (1.80, 1.006), (1.88, .930), (1.940, .845),
                    (2.374, .845), (2.383, 1.10), (2.383, 1.50), (2.372, 1.70), (2.348, 1.90), (2.308, 2.10), (2.268, 2.245), (2.240, 2.300)]),
    "berliet770": turned([(2.142, 1.192), (2.142, 1.600), (2.150, 1.800), (2.166, 2.425), (2.190, 2.446), (2.905, 2.394), (2.935, 2.384), (2.962, 2.350), (3.120, 1.720), (3.166, 1.625), (3.176, 1.560),
                          (3.160, 1.158), (2.600, 1.177)]),
    "typeh": [(-1.584, 1.800), (-.861, 1.800), (-.852, .901), (-1.296, .898), (-1.353, .886), (-1.410, .862), (-1.485, .817), (-1.551, .751), (-1.584, .703), (-1.611, .643), (-1.749, .643), (-1.806, .655),
              (-1.878, .709), (-1.890, .724), (-1.890, .754), (-1.638, 1.594), (-1.647, 1.700), (-1.630, 1.775)],
    "countach": turned([(1.073, .778), (1.000, .701), (.911, .606), (.823, .509), (.735, .411), (.685, .358), (.360, .361), (.041, .364), (-.034, .456), (-.096, .519), (-.131, .567), (-.163, .610), (-.185, .650),
                        (-.206, .690), (-.222, .728), (-.244, .766), (-.258, .800), (-.265, .830), (-.270, .95), (-.274, 1.030), (-.240, 1.034), (.050, 1.027), (.350, 1.018), (.700, .902), (1.035, .789)]),
    # Its door takes along a panel of the plastic cladding.
    "rancho": turned([(-.4045, .381), (-.4045, 1.402), (.188, 1.405), (.287, 1.396), (.335, 1.384), (.3865, 1.352), (.506, 1.165), (.635, .991), (.669, .974), (.689, .928), (.695, .892), (.6925, .620), (.6915, .560),
                      (.6915, .480), (.6862, .381)]),
    # The blades on its door are longer than a joint and hide its lower half from the search.
    "testarossa": turned([(.850, .229), (.855, .363), (.856, .471), (.8535, .600), (.8505, .669), (.8385, .714), (.8205, .750), (.7995, .774), (.6825, .813), (.6705, .831), (.5595, .906), (.4155, .975),
                          (.2385, 1.047), (.1035, 1.083), (-.0825, 1.098), (-.3195, 1.095), (-.3375, 1.089), (-.3525, 1.068), (-.3555, 1.056), (-.3465, 1.020), (-.2895, .822), (-.2925, .798), (-.2745, .762),
                          (-.2690, .714), (-.2700, .600), (-.2700, .420), (-.2700, .229)]),
    "targa": turned([(.640, .776), (.650, .760), (.690, .716), (.716, .640), (.728, .560), (.729, .487), (.716, .390), (.702, .262), (-.232, .262), (-.290, .320), (-.352, .395), (-.401, .487), (-.434, .624),
                     (-.440, .740), (-.436, .796)]),
    # The black sill and the bright line round its windows stop the search at the belt.
    "renault25": turned([(.853, .340), (.872, .418), (.886, .515), (.892, .530), (.893, .618), (.892, .698), (.885, .778), (.870, .838), (.852, .875), (.822, .918), (.692, 1.024), (.492, 1.155), (.292, 1.280), (.243, 1.307),
                         (.195, 1.324), (.148, 1.333), (-.100, 1.334), (-.277, 1.335), (-.240, 1.128), (-.206, .933), (-.207, .893), (-.209, .818), (-.205, .738), (-.198, .638), (-.187, .530), (-.196, .515), (-.204, .438), (-.214, .340)]),
    "espace": turned([(.8370, .3700), (.8700, .5000), (.8895, .6280), (.8895, .7300), (.8860, .8200), (.8810, .9000), (.8760, .9700), (.8710, 1.0200), (.8630, 1.0660), (.7570, 1.2000), (.6860, 1.3500), (.6070, 1.5000),
                      (.5650, 1.5850), (.4800, 1.6060), (.3500, 1.6170), (.0800, 1.6250), (-.1780, 1.6250), (-.1640, 1.3000), (-.1510, 1.0660), (-.1450, .9700), (-.1400, .9000), (-.1375, .8200), (-.1320, .6400), (-.1390, .5000), (-.1430, .3700)]),
    # Its front joint runs on beside the flange of the wing, where the search loses it.
    "mini": turned([(.3480, 1.1860), (.3936, 1.1190), (.5989, .8335), (.6164, .7878), (.6194, .7788), (.6325, .7392), (.6415, .6905), (.6435, .6032), (.6415, .5149),
                     (.6345, .4265), (.6261, .3473), (.6159, .2589), (.3000, .2740), (-.2346, .2800), (-.2808, .2971), (-.3075, .3302), (-.3209, .3894), (-.3169, .6142),
                     (-.3075, .7196), (-.2948, .7587), (-.2567, .8230), (-.2534, .8491), (-.2467, 1.0011), (-.2391, 1.1030), (-.2366, 1.1381), (-.2136, 1.1738),
                     (-.1734, 1.1913), (-.1072, 1.1943)]),
    # Its door frame is black like the posts, and the search stopped at the strip below the windows.
    "rangerover": turned([(.521, .476), (.5335, .690), (.5345, .960), (.529, 1.150), (.505, 1.157), (.492, 1.190), (.300, 1.445), (.168, 1.655), (.150, 1.664), (-.640, 1.668), (-.648, 1.660), (-.575, 1.160),
                          (-.614, 1.150), (-.615, .960), (-.6165, .700), (-.619, .476)]),
    # A piece of the black sill goes along with it, and the search stopped above that.
    "a112": turned([(.604, .856), (.611, .822), (.619, .778), (.6235, .745), (.622, .690), (.618, .550), (.6155, .451), (.6230, .405), (.6230, .312), (-.3805, .312), (-.3805, .405), (-.383, .450), (-.384, .600),
                    (-.385, .745), (-.381, .790), (-.362, .835), (-.350, .870), (-.352, .950), (-.355, 1.150), (-.347, 1.250), (-.332, 1.276), (-.313, 1.289), (-.027, 1.293), (.210, 1.286), (.266, 1.276), (.312, 1.245),
                    (.380, 1.160), (.470, 1.039), (.536, .945)]),
    # The black notch that a finger reaches into lies across the rear joint.
    "a310": turned([(.590, .776), (.601, .769), (.650, .742), (.692, .693), (.719, .631), (.733, .561), (.739, .494), (.726, .436), (.706, .367), (.674, .276), (.200, .280), (-.326, .286), (-.394, .501),
                    (-.471, .617), (-.519, .717), (-.522, .745)]),
}
HAND["targa_open"], HAND["trafic_sos"] = HAND["targa"], HAND["trafic"]
# Handles that the search can't find, z and y: a lever in the duct, a small square button, the front part of an upright hollow, and a button in the upper corner.
HANDLES = {"countach": (.120, .683), "panda": (.404, .832), "rangerover": (.592, .835), "a310": (.490, .690)}
# The door ends at this z, whatever the glass does.
UNTIL = {"a310": .645, "coupe": .447, "rolltop": .190, "targa": .440, "targa_open": .440}
# HAND has only the panel below the window: the frame follows the glass.
AND_FRAME = ("targa", "targa_open", "a310")


def load(model, names=("body", "glass")):
    """The parts of a model: corners, texture coordinates, triangles. names: which ones, or None for all."""
    data = open(os.path.join(MODELS, model + ".glb"), "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    head, body = json.loads(data[20:20 + n]), data[28 + n:]
    kinds = {5123: np.uint16, 5125: np.uint32, 5126: np.float32, 5121: np.uint8}
    wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def values(i):
        a = head["accessors"][i]
        v = head["bufferViews"][a["bufferView"]]
        k = wide[a["type"]]
        return np.frombuffer(body, kinds[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    out = {}
    for node in head["nodes"]:
        if "mesh" in node and (names is None or node["name"] in names):
            p = head["meshes"][node["mesh"]]["primitives"][0]
            v, uv, tri = (values(p["attributes"]["POSITION"]).astype(float), values(p["attributes"]["TEXCOORD_0"]), values(p["indices"]).reshape(-1, 3).astype(int))
            out[node["name"]] = (v * (-1, 1, 1), uv, tri[:, ::-1]) if model in BUSES else (v, uv, tri)
    return out


def seats():
    text = open(FACTORY, encoding="utf-8").read()
    return {m: tuple(float(v) for v in s.split(",")) for m, s in re.findall(r'"model": "(\w+)"[^\n]*?"seat": Vector3\(([^)]*)\)', text)}


def pieces_of(corners, triangles):
    """Which loose piece each triangle belongs to."""
    _, same = np.unique(np.round(corners, 4), axis=0, return_inverse=True)
    f = same.ravel()[triangles]
    a, b = np.concatenate([f[:, 0], f[:, 1]]), np.concatenate([f[:, 1], f[:, 2]])
    n = f.max() + 1
    return connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False)[1][f[:, 0]]


class Side:
    """The left side of a car as a picture, the front on the left."""

    def __init__(self, model):
        parts = load(model)
        v, uv, tri = parts["body"]
        self.left, self.top = v[:, 2].min(), v[:, 1].max()
        self.w, self.h = int(np.ptp(v[:, 2]) / STEP) + 3, int(self.top / STEP) + 3
        self.faces, self.ids = v[tri], np.rint(uv[tri[:, 0], 0]).astype(int)
        dark = np.isin(self.ids, (TRIM, TIRE)) & ((self.faces[:, :, 0]).max(1) < -.3)
        self.joints = [im for im in self.strips(v, tri[dark])]
        gv, _, gt = parts["glass"]
        which = pieces_of(gv, gt)
        self.glass = gv[gt][gv[gt][:, :, 0].max(1) < -.2]
        self.panes = []
        for k in np.unique(which):
            q = gv[gt[which == k]]
            if q[:, :, 0].min() > -.25 or q[:, :, 0].max() > 0 or np.ptp(q[:, :, 1]) < .12 or np.ptp(q[:, :, 2]) < .08:
                continue
            self.panes.append(ndimage.binary_closing(np.pad(self.drawn(q), 4), iterations=2)[4:-4, 4:-4])

    def drawn(self, faces, line=0):
        im = Image.new("1", (self.w, self.h))
        d = ImageDraw.Draw(im)
        for t in faces:
            d.polygon([self.pixel(p[2], p[1]) for p in t], fill=1, outline=line)
        return np.array(im)

    def pixel(self, z, y):
        return (z - self.left) / STEP, (self.top - y) / STEP

    def place(self, column, row):
        return self.left + column * STEP, self.top - row * STEP

    def strips(self, corners, triangles):
        which = pieces_of(corners, triangles)
        for k in np.unique(which):
            q = corners[triangles[which == k]]
            tall, long_ = np.ptp(q[:, :, 1]), np.ptp(q[:, :, 2])
            area = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1).sum() / 2
            edges = sum(np.linalg.norm(q[:, i] - q[:, (i + 1) % 3], axis=1).sum() for i in range(3))
            # A strip has two long edges and as many again across: anything much wider is no joint. Mouldings are long and low.
            if tall > .12 and long_ < 4 * tall and 4 * area / edges < .0085:
                yield self.drawn(q, 1)

    def outline(self, picture):
        """A picture without hollows as a polygon."""
        rows = np.where(picture.any(1))[0]
        return Polygon([self.place(np.where(picture[r])[0][0], r) for r in rows] + [self.place(np.where(picture[r])[0][-1], r) for r in rows[::-1]]).buffer(0)

    def pane_at(self, z):
        c = int(self.pixel(z, 0)[0])
        near = [p for p in self.panes if p[:, max(c - 60, 0):c + 60].any()]
        return max(near, key=lambda p: p[:, max(c - 60, 0):c + 60].sum())


def trace(side, z):
    """The outline of the door at z: up the joints on both sides of it, then around the window at the width of a frame."""
    main = side.pane_at(z)
    belt = np.where(main.any(1))[0].max()
    column = int(side.pixel(z, 0)[0])
    joint = np.any(side.joints, 0)
    h, w = joint.shape

    def middle(row, at, way):
        """The middle of the next joint in this row."""
        found = np.where(joint[row, at:] if way > 0 else joint[row, :at][::-1])[0]
        if not len(found) or found[0] > 400:
            return np.nan
        c = at + found[0] if way > 0 else at - 1 - found[0]
        e = c
        while 0 <= e + way < w and joint[row, e + way] and abs(e - c) < 4:
            e += way
        return (c + e) / 2

    def below(way):
        """The joint below the window, as long as it hangs together: row -> column."""
        out, last, missed = {}, None, 0
        for row in range(belt + 8, h - 1):
            c = middle(row, column, way)
            if not np.isnan(c) and (last is None or abs(c - last) <= 6 + missed):
                out[row], last, missed = c, c, 0
            elif last is not None:
                missed += 1
                if missed > 25:
                    break
        return out

    def above(edge, stop):
        """The same joint beside the window."""
        row = min(edge)
        c, missed, out = edge[row], 0, {}
        for q in range(row - 1, stop, -1):
            lo = max(int(round(c)) - 7 - missed, 0)
            found = np.where(joint[q, lo:int(round(c)) + 8 + missed])[0]
            if not len(found):
                missed += 1
                if missed > 5:
                    break
                continue
            k = found + lo
            k = k[abs(k - k[np.argmin(abs(k - c))]) < 6]
            c, missed = k.mean(), 0
            out[q] = c
        return out

    front, back = below(-1), below(1)
    ends = sorted((max(front), max(back)))
    bottom = min(ends[1], ends[0] + 12)
    panes = [p for p in side.panes if min(front.values()) - 60 < np.where(p.any(0))[0].mean() < max(back.values()) + 4] or [main]
    zone = ndimage.distance_transform_edt(~np.any(panes, 0)) <= FRAME / STEP
    top = np.where(zone.any(1))[0][0]
    upper = [above(front, top - 14), above(back, top - 14)]
    sides = [[], []]
    for row in range(bottom, top - 1, -1):
        glass = np.where(zone[row])[0] if row <= belt + FRAME / STEP else []
        for k, edge in enumerate((front, back)):
            c = edge.get(row, np.nan)
            if row < belt + 8:
                c = upper[k].get(row, np.nan)
                if len(glass):
                    rim = glass[0 if k == 0 else -1]
                    if np.isnan(c):
                        c = rim if row < belt - 6 else np.nan
                    elif row < belt and abs(c - rim) >= 34:
                        c = rim
            if not np.isnan(c):
                sides[k].append(side.place(c, row))
    low = side.place(0, bottom)[1]
    sides = [[(s[0][0], low)] + [p for p in s if p[1] > low] for s in sides]
    shape = Polygon(sides[0] + sides[1][::-1]).buffer(0)
    return max(shape.geoms, key=lambda g: g.area) if shape.geom_type != "Polygon" else shape


def skin_at(faces, z, y):
    """Where rays from the left through (z, y) meet the car: x and the number of the triangle, from the outside in."""
    a, b, c = faces[:, 0], faces[:, 1], faces[:, 2]
    d = (b[:, 2] - a[:, 2]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 2] - a[:, 2])
    with np.errstate(all="ignore"):
        u = ((z - a[:, 2]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 2] - a[:, 2])) / d
        v = ((b[:, 2] - a[:, 2]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (z - a[:, 2])) / d
        k = np.where((u >= 0) & (v >= 0) & (u + v <= 1) & (abs(d) > 1e-12))[0]
    x = a[k, 0] + u[k] * (b[k, 0] - a[k, 0]) + v[k] * (c[k, 0] - a[k, 0])
    order = np.argsort(x)
    return x[order], k[order]


def rings(shape):
    parts = shape.geoms if hasattr(shape, "geoms") else [shape]
    return [p for p in parts if p.geom_type == "Polygon" and p.area > 1e-4]


def triangles(shape, inner):
    """Flat numbers: x, y and z of each corner, on the inside of the door."""
    out = []
    for p in rings(shape):
        for t in constrained_delaunay_triangles(p.segmentize(.25)).geoms:
            for z, y in list(t.exterior.coords)[:3]:
                out += [round(inner(z, y), 3), round(y, 3), round(z, 3)]
    return out


def between(lo, hi, z, y):
    """Which points of the grid lie around (z, y), and their shares."""
    u, w = np.clip((z - lo[0]) / (hi[0] - lo[0]), 0, 1) * (GRID[0] - 1), np.clip((y - lo[1]) / (hi[1] - lo[1]), 0, 1) * (GRID[1] - 1)
    i, k = min(int(u), GRID[0] - 2), min(int(w), GRID[1] - 2)
    u, w, n = u - i, w - k, k * GRID[0] + i
    return [(n, (1 - u) * (1 - w)), (n + 1, u * (1 - w)), (n + GRID[0], (1 - u) * w), (n + GRID[0] + 1, u * w)]


def fitted(lo, hi, places, x):
    """The grid that comes closest to `x` at `places`. Points outside the outline go on as those beside them."""
    rows, wanted = [], []
    for (z, y), v in zip(places, x):
        r = np.zeros(GRID[0] * GRID[1])
        for n, share in between(lo, hi, z, y):
            r[n] += share
        rows.append(r)
        wanted.append(v)
    for k in range(GRID[1]):
        for i in range(GRID[0]):
            for a, b, c in (((i - 1, k), (i, k), (i + 1, k)), ((i, k - 1), (i, k), (i, k + 1))):
                if min(a) >= 0 and c[0] < GRID[0] and c[1] < GRID[1]:
                    r = np.zeros(GRID[0] * GRID[1])
                    for p, f in ((a, 1), (b, -2), (c, 1)):
                        r[p[1] * GRID[0] + p[0]] = f * .12
                    rows.append(r)
                    wanted.append(0)
    return np.linalg.lstsq(np.array(rows), np.array(wanted), rcond=None)[0]


def door(model):
    side = Side(model)
    seat = seats()[model]
    bus = BUSES.get(model)
    if bus:
        shape = rectangle(bus["from"], bus["bottom"], bus["to"], bus["top"])
    elif model in HAND:
        shape = Polygon(HAND[model]).buffer(0)
        if model in AND_FRAME and side.panes:
            frame = unary_union([side.outline(p) for p in side.panes if p[:, :int(side.pixel(UNTIL[model], 0)[0])].sum() > .7 * p.sum()]).buffer(FRAME, join_style="mitre")
            shape = shape.union(frame).buffer(.02).buffer(-.02)
    else:
        shape = trace(side, seat[2] - .10)
    if model in UNTIL:
        shape = shape.intersection(Polygon([(-9, 0), (UNTIL[model], 0), (UNTIL[model], 9), (-9, 9)]))
    shape = shape.simplify(.0035)
    line = np.array(shape.exterior.coords)[:-1]
    if Polygon(line).exterior.is_ccw:
        line = line[::-1]
    lo, hi = line.min(0), line.max(0)

    # Loose pieces that stand out: mirrors.
    which = pieces_of(side.faces.reshape(-1, 3), np.arange(len(side.faces) * 3).reshape(-1, 3))
    n = which.max() + 1
    first, last = np.full((n, 3), 9.0), np.full((n, 3), -9.0)
    np.minimum.at(first, which, side.faces.min(1))
    np.maximum.at(last, which, side.faces.max(1))
    small = ((last - first).max(1) < .40)[which]
    out = small & ((last - first)[:, 0] > .05)[which]

    # The skin, painted parts only, so that no handle counts.
    skin = side.faces[~out & np.isin(side.ids, (0, 14, 21, 22, 23, 38, 42, TRIM, TIRE, 5, 2)) & (side.faces[:, :, 0].max(1) < -.2)]
    paint = side.faces[~out & np.isin(side.ids, (0, 14, 21, 22, 23, 38, 42)) & (side.faces[:, :, 0].max(1) < -.2)]
    middle = Point(shape.centroid.x, shape.centroid.y)

    def x_of(z, y):
        """x of the skin at a point, or at the nearest one towards the door's middle that has some."""
        for t in (0, .02, .05, .1, .15, .2, .3, .4, .5, .6, .8, 1):
            p = (z + (middle.x - z) * t, y + (middle.y - y) * t)
            x, _ = skin_at(paint, *p)
            if len(x):
                return float(x[0])
            x, pane = skin_at(skin, *p)[0], skin_at(side.glass, *p)[0]
            if len(pane):       # what lies well behind the pane is a steering wheel or a seat, and what stands before it the arm of a mirror
                x = [v for v in x if abs(v - pane[0]) < .06] or pane
            if len(x):
                return float(x[0])
        raise RuntimeError(f"{model}: no skin at {z:.2f}, {y:.2f}")

    inward = np.cross(side.faces[:, 1] - side.faces[:, 0], side.faces[:, 2] - side.faces[:, 0])[:, 0] > 0
    walls = side.faces[inward & np.isin(side.ids, (CABIN, TRIM, 14)) & (side.faces[:, :, 0].max(1) < -.2)]

    def wall_at(z, y):
        """How far behind the skin the inner wall of the cabin lies, or None."""
        at = x_of(z, y)
        x = [v for v in skin_at(walls, z, y)[0] if .012 < v - at < (.26 if model in LINING else .20)]
        return x[-1] - at if x else None

    glass = unary_union([q for q in (side.outline(p) for p in side.panes) if q.intersection(shape).area > .5 * q.area])
    belt = lo[1] if bus else glass.bounds[1] if not glass.is_empty else lo[1] + .6
    points = [(z, y) for y in np.linspace(lo[1], hi[1], GRID[1]) for z in np.linspace(lo[0], hi[0], GRID[0])]
    found = [wall_at(z, y) for z in np.linspace(lo[0] + .1, hi[0] - .1, 7) for y in np.linspace(lo[1] + .06, belt - .06, 6)]
    found = [v for v in found if v is not None]
    usual = float(np.median(found)) if found else DEEP
    places = [(z, y) for y in np.arange(lo[1] + .01, hi[1], .045) for z in np.arange(lo[0] + .01, hi[0], .045) if shape.contains(Point(z, y))]
    places += [tuple(np.array(p) * .985 + np.array([middle.x, middle.y]) * .015) for p in np.array(shape.exterior.segmentize(.06).coords)]
    skins = np.array([x_of(*p) for p in places])
    if bus:         # upright sides: what strays from the skin above and below is a lamp, a rail or the hollow behind a pane
        along = np.array([p[0] for p in places])
        usually = np.array([np.median(skins[np.abs(along - z) < .04]) for z in along])
        keep = np.abs(skins - usually) < .02
        places, skins = [p for p, k in zip(places, keep) if k], skins[keep]
    grid = [float(v) for v in fitted(lo, hi, places, skins)]
    deep = [(usual if p[1] < belt - .02 else DEEP) + .02 for p in points]
    for i, p in enumerate(points):
        if p[1] < belt - .02 and shape.contains(Point(p)):
            deep[i] = max(deep[i], (wall_at(*p) or 0) + .02)
    if model in LINING:
        deep = [LINING[model] - x if p[1] < belt - .02 else d for p, x, d in zip(points, grid, deep)]
    edge = [x_of(*(np.array(p) * .985 + np.array([middle.x, middle.y]) * .015)) for p in line]

    glass = glass.simplify(.006).intersection(shape.buffer(-.012))

    # Where the cabin has no wall behind the skin, one would look into the hollow body.
    hollow, cell = [], .03
    for z in np.arange(lo[0], hi[0], cell):
        for y in np.arange(lo[1], hi[1], cell):
            p = Point(z + cell / 2, y + cell / 2)
            if bus or not shape.contains(p) or glass.buffer(.05).contains(p):
                continue
            if wall_at(p.x, p.y) is None:
                hollow.append(Polygon([(z, y), (z + cell, y), (z + cell, y + cell), (z, y + cell)]))
    bare = unary_union(hollow).buffer(.02).buffer(-.012).intersection(shape).simplify(.01) if hollow else Polygon()
    bare = bare.intersection(rectangle(-9, 0, 9, belt - .03))
    bare = unary_union([p for p in rings(bare) if p.area > .004]) if rings(bare) else Polygon()

    # What stands out from the door and beyond its outline: the mirror. It turns along with it. One knows it by its glass.
    loose = []
    for k in np.unique(which[small & (side.faces[:, :, 0].min(1) < -.3)]):
        q = side.faces[which == k].reshape(-1, 3)
        c = q.mean(0)
        if belt - .16 < c[1] < hi[1] and lo[0] - .15 < c[2] < lo[0] + .45 * (hi[0] - lo[0]):
            loose.append((q.min(0), q.max(0), (side.ids[which == k] == BOWL).any(), x_of(*np.clip((c[2], c[1]), lo + .03, hi - .03))))
    seeds = [p for p in loose if p[2] and p[0][0] < p[3] - .06] or [p for p in loose if p[0][0] < p[3] - .10]
    box = None
    if seeds:
        a, b = np.min([p[0] for p in seeds], 0), np.max([p[1] for p in seeds], 0)
        near = [p for p in loose if (p[0] < b + .015).all() and (p[1] > a - .015).all() and p[1][1] - p[0][1] < b[1] - a[1] + .08 and p[0][0] < p[3] - .01]
        a, b = np.min([a] + [p[0] for p in near], 0), np.max([b] + [p[1] for p in near], 0)
        b[0] = min(b[0], seeds[0][3] - .004)        # the pillar beside it stays where it is
        box = (a, b)
    # The handle: a small loose piece on the panel, near the edge that opens. Vans with a sliding door have it at the front.
    grip, best = (hi[0] - .14, belt - .09), 0
    if bus:
        grip, box = bus["button"], None
    if model in ("j7", "j9"):
        grip = (np.interp(belt - .22, *zip(*sorted((q[1], q[0]) for q in line if q[0] < middle.x))) + .12, belt - .22)
    grip = HANDLES.get(model, grip)
    for k in np.unique(which[small]):
        a, b = first[k], last[k]
        z, y = (a[2] + b[2]) / 2, (a[1] + b[1]) / 2
        if model in ("j7", "j9") or model in HANDLES or bus:
            break
        if .07 < b[2] - a[2] < .30 and .012 < b[1] - a[1] < .12 and abs(z - hi[0]) < .32 and belt - .36 < y < belt + .02 and b[0] < -.3 and shape.contains(Point(z, y)):
            if a[0] < x_of(z, y) + .004 and b[2] - a[2] > best:
                grip, best = (z, y), b[2] - a[2]
    def inner(z, y):
        p = np.array([z, y]) * .985 + np.array([middle.x, middle.y]) * .015
        return x_of(*p) + sum(deep[n] * share for n, share in between(lo, hi, z, y))

    data = {"line": [round(float(v), 4) for p in line for v in p], "edge": [round(v, 3) for v in edge], "skin": [round(v, 3) for v in grid], "deep": [round(v, 3) for v in deep], "belt": round(belt, 3),
            "card": triangles(shape.buffer(-.004).intersection(rectangle(-9, 0, 9, belt - .012)), inner), "frame": triangles(shape.buffer(-.004).difference(glass).intersection(rectangle(-9, belt - .012, 9, 9)), inner),
            "bare": triangles(bare, inner), "handle": [round(float(v), 3) for v in grip]}
    if box is not None:
        data["mirror"] = [round(float(v), 3) for v in (*(box[0] - .004), *(box[1] + .004))]
    if bus:
        data.update({k: bus[k] for k in ("split", "floor", "folds")})
    if model in PARTS:
        data["parts"] = [v for part in PARTS[model] for v in part]
    return data, side, shape, glass, bare


def picture(data, side, shape, glass, bare):
    im = Image.new("RGB", (side.w, side.h), (235, 235, 235))
    d = ImageDraw.Draw(im, "RGBA")
    f = side.faces
    normal = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
    seen = np.where((normal[:, 0] < 0) & (f[:, :, 0].max(1) < .1))[0]
    shades = {0: 200, TRIM: 20, TIRE: 30, 2: 250, 5: 170, CABIN: 90}
    for i in seen[np.argsort(-f[seen][:, :, 0].mean(1))]:
        g = shades.get(side.ids[i], 140)
        g = int(g * (.55 + .45 * max(0, normal[i, 1] * .6 - normal[i, 0] * .8) / (np.linalg.norm(normal[i]) + 1e-12)))
        d.polygon([side.pixel(p[2], p[1]) for p in f[i]], fill=(g, g, g + 6, 255))
    for q, colour in ((shape, (40, 190, 40, 70)), (bare, (230, 120, 0, 110)), (glass, (40, 90, 255, 90))):
        for p in rings(q):
            d.polygon([side.pixel(*c) for c in p.exterior.coords], fill=colour, outline=(220, 0, 0, 255))
    if "mirror" in data:
        a = data["mirror"]
        d.rectangle([*side.pixel(a[2], a[4]), *side.pixel(a[5], a[1])], outline=(255, 0, 255, 255))
    x, y = side.pixel(*data["handle"])
    d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(255, 0, 0, 255), width=3)
    x = [side.pixel(*c)[0] for c in shape.exterior.coords]
    return im.crop((int(min(x)) - 70, 0, int(max(x)) + 70, side.h))


def work(model):
    try:
        data, *rest = door(model)
        return model, data, picture(data, *rest) if "--sheet" in sys.argv else None
    except Exception as e:
        return model, f"{type(e).__name__}: {e}", None


def main():
    args = sys.argv[1:]
    sheet = args.pop(args.index("--sheet") + 1) if "--sheet" in args else None
    named = [a for a in args if not a.startswith("--")]
    models = named or list(seats())
    shapes = {}
    if named and os.path.exists(OUT):
        shapes = json.loads(open(OUT, encoding="utf-8").read().split("const SHAPES := ", 1)[1])
    pictures = []
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 1)) as pool:
        for model, data, im in pool.map(work, models):
            if isinstance(data, str):
                print(f"{model}: {data}")
                continue
            shapes[model] = data
            line = np.array(data["line"]).reshape(-1, 2)
            print(f"{model:18} {len(line):3} points  z {line[:, 0].min():.2f} to {line[:, 0].max():.2f}  y {line[:, 1].min():.2f} to {line[:, 1].max():.2f}  mirror {'yes' if 'mirror' in data else 'no'}")
            if len(line) > MOST:
                raise SystemExit(f"{model}: too many points for the shader")
            pictures.append((model, im))
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("class_name DoorShapes\nextends RefCounted\n## Generated by tools/vehicle_doors.py from the car models: do not edit.\n##\n")
        f.write("## The left front door of each model. line: its outline, z and y in turn. edge: x of the skin there. skin: x of the skin on a grid of %d x %d over the\n" % GRID)
        f.write("## outline's box, from the bottom up. deep: how far in the door reaches there. belt: the foot of its window. card and frame: triangles (x, y, z) of its inside, below the window and around it.\n")
        f.write("## bare: those of the opening that have no cabin behind them. mirror: the box of what stands out from the door. parts: boxes of what stands in from it. handle: z and y of what one opens it by.\n")
        f.write("## Buses: the door at the front on the right, as a mirror image. split: where its leaves meet. folds: both to the front, or apart. floor: its height.\n\n")
        f.write("const SHAPES := {\n" + ",\n".join(f'"{m}": ' + json.dumps(shapes[m], separators=(",", ":")) for m in sorted(shapes)) + "\n}\n")
    if sheet:
        wide, tall, columns = max(im.width for _, im in pictures) + 8, max(im.height for _, im in pictures) + 16, 8
        out = Image.new("RGB", (wide * columns, tall * -(-len(pictures) // columns)), "white")
        for k, (model, im) in enumerate(pictures):
            out.paste(im, (k % columns * wide, k // columns * tall + 14))
            ImageDraw.Draw(out).text((k % columns * wide + 4, k // columns * tall + 1), model, fill="black")
        out.save(sheet)


if __name__ == "__main__":
    main()
