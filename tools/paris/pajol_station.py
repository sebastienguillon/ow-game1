"""The 1984 Total petrol station at 1 rue Pajol / Place de la Chapelle (18e), famous from Claude Berri's
*Tchao Pantin* (1983), replacing the post-2005 CROUS Pajol student residence (BATIMENT0000000227996552).

    python tools/paris/pajol_station.py          (10 s; updates the finished map idempotently; run overview.py afterwards)

Like island.py, this script works directly on the finished map files (chunk_5_-17.bin, chunk_5_-18.bin,
far_10_2.bin, sheet_10_2.bin, ground_10_2.bin, map.bin, roads.bin, landmark_N.bin) and is also invoked
at the end of bake.py (while north_east.LATER excludes 227996552 on any future full bake).

Local coordinates (u, v, z): u east of game x = 1092.0, v north of game z = -3398.0 (Lambert 93 653092, 6865198),
z up from the local forecourt level (game y ~ 24.45 m, 52.45 m above sea level).
Verified December 1984 French retail fuel prices (docs/PERIOD_DETAILS.md):
  SUPER 5,65 F · ORDINAIRE 5,25 F · GAZOLE 4,13 F
"""
import glob
import math
import os
import sys
import zlib

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon

import extent
import lettering as LT
import packed
import sources
from across import cut, normals

CHUNK = extent.CHUNK
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "paris")
CENTER = np.array([1092.0, -3398.0], float)                 # game (x, z)
ORIGIN = np.array([1092.25, 0.25, -3398.25], float)         # fractional .25 marks our own landmark files
L93_ORIGIN = np.array([652000.0, 6861800.0, 28.0], float)
SHEET = (10, 2)
NEAR, FAR = (0.0, 420.0), (420.0, 2200.0)
UP = 256
PLAIN = (8 + .4) / 255                                      # no monument floodlights (night.py)

# Surface layers and styles of shaders/paris.gdshader.
LIMESTONE, PLASTER, ZINC, SLATE, COBBLES, GRANITE, ASPHALT, CONCRETE, GRASS, GRAVEL, BRICK, PAVING = range(12)
SURFACE, STREET, PAINTED, LAMPGLASS = 0, 1, 3, 11

# Finishes: (surface layer OR roughness/emission, linear tint/colour, style).
# For LAMPGLASS with UV2.x >= 0.6: albedo = colour by day, emit = colour * night * UV2.x at night.
FINISH = {
    "concrete":    (CONCRETE, (.62, .61, .58), SURFACE),
    "apron":       (ASPHALT,  (.26, .26, .27), SURFACE),
    "curb":        (GRANITE,  (.75, .75, .75), SURFACE),
    "plaster":     (PLASTER,  (.56, .55, .52), SURFACE),
    "plinth":      (CONCRETE, (.36, .36, .35), SURFACE),
    "zinc":        (ZINC,     (.36, .38, .40), SURFACE),
    "white":       (.52, (.64, .64, .62), PAINTED),
    "offwhite":    (.62, (.54, .54, .51), PAINTED),
    "red":         (.38, (.66, .022, .026), PAINTED),
    "orange":      (.40, (.78, .17, .012), PAINTED),
    "blue":        (.42, (.014, .055, .24), PAINTED),
    "yellow":      (.42, (.72, .42, .012), PAINTED),
    "iron":        (.48, (.024, .026, .028), PAINTED),
    "steel":       (.16, (.40, .42, .44), PAINTED),
    "glass":       (.18, (.020, .030, .038), PAINTED),
    "dark":        (.90, (.014, .014, .016), PAINTED),
    # Night-glowing finishes (LAMPGLASS): stark cool-white *Tchao Pantin* fluorescent oasis.
    "fluor":       (2.9,  (.78, .88, .96), LAMPGLASS),      # canopy fluorescent tubes & interior office strip
    "fascia_glow": (0.85, (.68, .72, .75), LAMPGLASS),      # softly backlit white TOTAL fascia & totem box
    "red_glow":    (1.45, (.72, .008, .010), LAMPGLASS),    # illuminated deep-red TOTAL letters & 24H/24 panel
    "glass_block": (1.40, (.34, .52, .49), LAMPGLASS),      # iconic translucent carreaux de verre
    "office_glow": (1.45, (.66, .74, .68), LAMPGLASS),      # bright lit attendant's boutique interior
    "dial_glow":   (1.65, (.70, .68, .60), LAMPGLASS),      # illuminated fuel-pump counters & 1984 franc prices
    "bay_glow":    (0.80, (.50, .55, .52), LAMPGLASS),      # soft interior glow in garage bay transoms
}

# Verified December 1984 French retail fuel prices (docs/PERIOD_DETAILS.md [1][23]).
PRICES_1984 = (
    ("SUPER",     "5,65 F", "red"),
    ("ORDINAIRE", "5,25 F", "blue"),
    ("GAZOLE",    "4,13 F", "orange"),
)

# Post-2005 CROUS Pajol footprint (BATIMENT0000000227996552) in local (u, v).
CROUS_UV = [
    (-0.5, -14.4), (5.9, -9.5), (10.0, 7.8), (0.1, 10.2), (-2.9, 10.6),
    (-5.2, -1.6), (-14.3, -1.6), (-13.9, -13.8),
]
CROUS_POLY = Polygon(CROUS_UV)

# Canopy placement: angled +17 deg to align with Rue Pajol and the south-east corner chamfer.
CANOPY_AT = (-1.2, -6.8)
CANOPY_DEG = 17.0


# --- Geometry builder (local u=east, v=north, z=up -> game x=cx+u, y=z, z=cz-v) ------------------

class Builder:
    """Draws the Total petrol station into triangle lists (drawn + solid collision)."""

    def __init__(self, base_y):
        self.base_y = base_y
        self.drawn = []                                     # (tris (N,3,3), norms (N,3,3), finish, fine_only)
        self.solid = []                                     # collision triangles in local (u, v, y_game)

    def to_game(self, pts):
        p = np.asarray(pts, float)
        return np.stack([CENTER[0] + p[..., 0], p[..., 2], CENTER[1] - p[..., 1]], axis=-1)

    def add_tris(self, tris, finish, solid=False, fine=False, normals_arr=None):
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        size = np.linalg.norm(n, axis=1)
        ok = size > 1e-7
        if not ok.any():
            return
        t, n = t[ok], n[ok] / size[ok][:, None]
        if finish is not None:
            nn = np.repeat(n[:, None], 3, axis=1) if normals_arr is None else np.asarray(normals_arr, float)[ok]
            self.drawn.append((t, nn, finish, fine))
        if solid:
            self.solid.append(t)

    def quad(self, p0, p1, p2, p3, finish, solid=False, fine=False, both=False):
        t = np.array([[p0, p1, p2], [p0, p2, p3]], float)
        self.add_tris(t, finish, solid=solid, fine=fine)
        if both:
            self.add_tris(t[:, ::-1], finish, solid=solid, fine=fine)

    def flat_poly(self, poly, z, finish, solid=False, under=False, fine=False):
        """Horizontal polygon (in local u, v) at height z (scalar or callable(uv))."""
        zfn = z if callable(z) else (lambda q, h=float(z): np.full(len(q), h))
        for part in shapely.get_parts(poly):
            if part.area < 1e-5:
                continue
            for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(part)):
                c = np.array(tri.exterior.coords)[:3]
                a, b = c[1] - c[0], c[2] - c[0]
                ccw = (a[0] * b[1] - a[1] * b[0]) > 0
                if ccw == under:
                    c = c[::-1]
                zs = zfn(c)
                pts = np.column_stack([c, zs])
                self.add_tris(pts[None], finish, solid=solid, fine=fine)

    def prism(self, poly, z0, z1, finish, top=None, under=None, solid=False, fine=False):
        """Extruded vertical prism from z0 to z1 (CCW exterior walls facing outward)."""
        poly = shapely.geometry.polygon.orient(poly, 1.0)
        for part in shapely.get_parts(poly):
            if part.area < 1e-5:
                continue
            coords = np.array(part.exterior.coords)
            for a, b in zip(coords[:-1], coords[1:]):
                if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-5:
                    continue
                self.quad((*a, z0), (*b, z0), (*b, z1), (*a, z1), finish, solid=solid, fine=fine)
        if top is not False:
            self.flat_poly(poly, z1, finish if top is None else top, solid=solid, fine=fine)
        if under is not None and under is not False:
            self.flat_poly(poly, z0, under, solid=solid, under=True, fine=fine)

    def box_uv(self, u0, v0, u1, v1, z0, z1, finish, top=None, under=None, solid=False, fine=False):
        self.prism(shapely.box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1)), z0, z1, finish, top=top, under=under, solid=solid, fine=fine)

    def rot_box(self, cx, cy, deg, x0, y0, x1, y1, z0, z1, finish, top=None, under=None, solid=False, fine=False):
        p = affinity.rotate(shapely.box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), deg, origin=(0, 0))
        p = affinity.translate(p, cx, cy)
        self.prism(p, z0, z1, finish, top=top, under=under, solid=solid, fine=fine)

    def cylinder(self, u, v, r, z0, z1, finish, sides=10, cap_top=True, cap_bot=False, solid=False, fine=False):
        a = np.linspace(0.0, math.tau, sides, endpoint=False)
        ring = np.column_stack([u + r * np.cos(a), v + r * np.sin(a)])
        for i in range(sides):
            j = (i + 1) % sides
            self.quad((*ring[i], z0), (*ring[j], z0), (*ring[j], z1), (*ring[i], z1), finish, solid=solid, fine=fine)
        if cap_top:
            self.flat_poly(Polygon(ring), z1, finish, solid=solid, fine=fine)
        if cap_bot:
            self.flat_poly(Polygon(ring), z0, finish, solid=solid, under=True, fine=fine)

    def tube(self, pts, r, finish, sides=6, fine=True):
        """3D polyline tube in local (u, v, z) for fuel hoses & steel crash hoops."""
        pts = np.asarray(pts, float)
        rings = []
        prev_u = None
        for i, p in enumerate(pts):
            t = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            t = t / max(np.linalg.norm(t), 1e-9)
            ref = np.array([0.0, 0.0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
            u_ax = np.cross(t, ref) if prev_u is None else prev_u - t * float(np.dot(prev_u, t))
            if np.linalg.norm(u_ax) < 1e-6:
                u_ax = np.cross(t, ref)
            u_ax = u_ax / np.linalg.norm(u_ax)
            v_ax = np.cross(t, u_ax)
            prev_u = u_ax
            ang = np.linspace(0.0, math.tau, sides, endpoint=False)
            rings.append(p[None] + r * (np.cos(ang)[:, None] * u_ax[None] + np.sin(ang)[:, None] * v_ax[None]))
        for r0, r1 in zip(rings[:-1], rings[1:]):
            for k in range(sides):
                kn = (k + 1) % sides
                self.quad(r0[k], r0[kn], r1[kn], r1[k], finish, fine=fine)

    def wall_relief(self, origin, right, out_n, shape2d, z_in, z_out, finish, fine=False, sides=True):
        """Extrude a 2D Shapely shape (x along `right`, y up) along outward normal `out_n`."""
        o = np.asarray(origin, float)
        r = np.asarray(right, float)
        n = np.asarray(out_n, float)
        up = np.array([0.0, 0.0, 1.0])
        def pt(x, y, d):
            return o + r * x + up * y + n * d
        for part in shapely.get_parts(shape2d):
            if part.area < 1e-6:
                continue
            part = shapely.geometry.polygon.orient(part, 1.0)
            # Front face at z_out (facing +n).
            for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(part)):
                c = np.array(tri.exterior.coords)[:3]
                if not part.contains(Point(c.mean(axis=0))):
                    continue
                a, b = c[1] - c[0], c[2] - c[0]
                if a[0] * b[1] - a[1] * b[0] < 0:
                    c = c[::-1]
                p3 = np.array([pt(x, y, z_out) for x, y in c])
                self.add_tris(p3[None], finish, fine=fine)
            if sides and abs(z_out - z_in) > 1e-4:
                for ring in (part.exterior, *part.interiors):
                    rc = np.array(ring.coords)
                    for a, b in zip(rc[:-1], rc[1:]):
                        if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-5:
                            continue
                        self.quad(pt(a[0], a[1], z_in), pt(b[0], b[1], z_in), pt(b[0], b[1], z_out), pt(a[0], a[1], z_out), finish, fine=fine)

    def wall_text(self, origin, right, out_n, font_name, text, x, y, high, z_in, z_out, finish, wide=1.0, gap=0.04, fit=None, fine=True):
        """Real-typeface raised lettering on any vertical wall or fascia."""
        if fit:
            wide = min(wide, wide * fit / max(LT.length(font_name, text, high, wide, gap), 1e-4))
        g = LT.shape(font_name, text, x, y, high, wide, gap)
        self.wall_relief(origin, right, out_n, g, z_in, z_out, finish, fine=fine, sides=(z_out - z_in) > 0.015)

    def wall_panel(self, origin, right, out_n, x0, y0, x1, y1, z0, z1, finish, fine=False, sides=True):
        self.wall_relief(origin, right, out_n, shapely.box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)), z0, z1, finish, fine=fine, sides=sides)


def _rot2(x, y, deg, cx=0.0, cy=0.0):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return cx + c * x - s * y, cy + s * x + c * y


# --- Build the 1984 Total Petrol Station ----------------------------------------------------------

def build_station(ground_fn):
    """Constructs the complete 1984 *Tchao Pantin* Total petrol station geometry, floor & collision."""
    # Sample flat forecourt reference height cleanly matched to surrounding sidewalks (~24.45 m game y).
    y0 = float(ground_fn(np.array([[0.0, -5.0]]))[0])
    b = Builder(y0)
    Z_FOOT = y0 - 0.65

    # --- 1. Forecourt concrete slab & flush driveway ramps (bateaux) -----------------------------
    # Main lot footprint (strictly clear of neighbors 176428, 176427, 176426).
    lot_poly = Polygon([
        (-14.2, -13.8), (-0.5, -14.3), (5.9, -9.6), (9.9, 7.6),
        (-2.8, 10.6), (-14.2, 10.6),
    ])
    # South drive-in apron from Place de la Chapelle (cuts granite curb smoothly from v=-20.0 to v=-13.8).
    south_apron = Polygon([
        (-10.8, -20.1), (-1.4, -20.1), (-1.2, -13.6), (-11.0, -13.6),
    ])
    # East drive-out apron onto Rue Pajol (angled ~17 deg E of N, cuts granite curb smoothly).
    east_apron = Polygon([
        (6.4, -6.5), (10.7, -7.2), (13.3, 1.9), (8.4, 2.6),
    ])
    cleared_poly = shapely.union_all([lot_poly, south_apron, east_apron]).buffer(0.02)

    # Smooth height function over the entire cleared area:
    # Flat y0 across the lot, ramping gently down across the outer 2.4 m of each driveway apron
    # to meet the exact surrounding street asphalt elevation with zero curb snag!
    y_south_road = float(ground_fn(np.array([[-6.0, -20.8]]))[0])
    y_east_road_s = float(ground_fn(np.array([[11.5, -7.0]]))[0])
    y_east_road_n = float(ground_fn(np.array([[14.0, 2.0]]))[0])

    def floor_y(uv):
        q = np.asarray(uv, float).reshape(-1, 2)
        u, v = q[:, 0], q[:, 1]
        # Gentle base slope matching real Rue Pajol downward slope toward north-east.
        y = y0 - 0.004 * np.clip(u, -14.0, 10.0) - 0.007 * np.clip(v + 5.0, -10.0, 16.0)
        # Smooth south driveway ramp (v = -17.5 down to -20.1).
        t_s = np.clip((-17.4 - v) / 2.6, 0.0, 1.0)
        s_mask = (u > -11.2) & (u < -1.0) & (v < -17.4)
        y = np.where(s_mask, y * (1.0 - t_s) + y_south_road * t_s, y)
        # Smooth east driveway ramp across Rue Pajol curb (line from (8.8,-6.8) to (11.2, 2.2)).
        curb_u = 8.8 + (v + 6.8) * (11.2 - 8.8) / 9.0
        t_e = np.clip((u - (curb_u - 0.6)) / 2.5, 0.0, 1.0)
        e_road = np.interp(v, (-7.0, 2.0), (y_east_road_s, y_east_road_n))
        e_mask = (v > -7.4) & (v < 2.8) & (u > curb_u - 0.6)
        y = np.where(e_mask, y * (1.0 - t_e) + e_road * t_e, y)
        return y

    # Subdivide the forecourt & aprons into 2 m cells so curved ramps triangulate smoothly.
    def add_ground_patch(poly, finish):
        x0, y0_, x1, y1_ = poly.bounds
        for gx in np.arange(math.floor(x0), math.ceil(x1), 2.0):
            for gy in np.arange(math.floor(y0_), math.ceil(y1_), 2.0):
                cell = poly.intersection(shapely.box(gx, gy, gx + 2.0, gy + 2.0))
                if not cell.is_empty and cell.area > 1e-4:
                    b.flat_poly(cell, floor_y, finish, solid=True)

    add_ground_patch(lot_poly, "concrete")
    add_ground_patch(south_apron.difference(lot_poly), "apron")
    add_ground_patch(east_apron.difference(lot_poly), "apron")

    # Subtle dark concrete expansion joints across the open forecourt (drawn +1.2 cm above slab).
    for jv in (-11.0, -7.5, -4.0, -0.5):
        strip = shapely.box(-13.6, jv - 0.03, 5.2, jv + 0.03).intersection(lot_poly.buffer(-0.25))
        if not strip.is_empty:
            b.flat_poly(strip, lambda q: floor_y(q) + 0.012, "plinth", fine=True)
    for ju in (-9.5, -5.0, -0.5, 4.0):
        strip = shapely.box(ju - 0.03, -13.6, ju + 0.03, 5.0).intersection(lot_poly.buffer(-0.25))
        if not strip.is_empty:
            b.flat_poly(strip, lambda q: floor_y(q) + 0.012, "plinth", fine=True)

    # Low protective concrete perimeter curb along the west boundary (against 176428) and corner splay.
    b.box_uv(-14.15, -13.7, -13.75, 0.2, Z_FOOT, y0 + 0.28, "curb", solid=True)

    # --- 2. Single-storey L-shaped Station Building ----------------------------------------------
    # 2A. West / NW Service & Lubrication Wing (u = -14.0..-5.8, v = +0.4..+10.2, height 4.15 m)
    H_SERV = 4.15
    serv_poly = Polygon([(-14.0, 0.4), (-5.8, 0.4), (-5.8, 10.2), (-14.0, 10.2)])
    b.prism(serv_poly, Z_FOOT, y0 + H_SERV, "plaster", top="zinc", solid=True)
    # Dark plinth around service wing & roof parapet coping.
    b.prism(serv_poly.buffer(0.03, join_style="mitre"), Z_FOOT, y0 + 0.38, "plinth", top=False)
    b.prism(serv_poly.buffer(0.06, join_style="mitre"), y0 + H_SERV - 0.14, y0 + H_SERV + 0.06, "zinc", top=False)
    # Continuous 1982 TOTAL tri-color ribbon along the south-facing service wing wall (u = -14.0..-5.8, v = 0.4).
    sw_o = np.array([-9.9, 0.4, y0])
    sw_r = np.array([1.0, 0.0, 0.0])
    sw_n = np.array([0.0, -1.0, 0.0])
    b.wall_panel(sw_o, sw_r, sw_n, -4.1, 3.40, 4.1, 4.02, 0.0, 0.05, "white")
    b.wall_panel(sw_o, sw_r, sw_n, -4.1, 3.28, 4.1, 3.40, 0.0, 0.06, "red")
    b.wall_panel(sw_o, sw_r, sw_n, -4.1, 3.18, 4.1, 3.28, 0.0, 0.06, "orange")
    b.wall_panel(sw_o, sw_r, sw_n, -4.1, 3.08, 4.1, 3.18, 0.0, 0.06, "blue")
    b.wall_text(sw_o, sw_r, sw_n, "archivo", "LAVAGE  GRAISSAGE  VIDANGE", 0.0, 3.55, 0.30, 0.05, 0.08, "blue", fit=7.4, fine=True)
    # Two wide overhead sectional garage doors on the south face of the service wing!
    for gx in (-2.05, 1.85):
        # Recessed bay frame
        b.wall_panel(sw_o, sw_r, sw_n, gx - 1.52, 0.0, gx + 1.52, 2.98, 0.0, 0.07, "iron", fine=True)
        b.wall_panel(sw_o, sw_r, sw_n, gx - 1.42, 0.0, gx + 1.42, 2.88, 0.02, 0.05, "blue")
        # Horizontal sectional door rib seams + upper lit glass transom row
        for ry in (0.55, 1.10, 1.65, 2.20):
            b.wall_panel(sw_o, sw_r, sw_n, gx - 1.40, ry - 0.02, gx + 1.40, ry + 0.02, 0.05, 0.08, "iron", fine=True)
        for pxi in range(4):
            px0 = gx - 1.32 + pxi * 0.67
            b.wall_panel(sw_o, sw_r, sw_n, px0, 2.28, px0 + 0.58, 2.78, 0.05, 0.075, "bay_glow", fine=True)
        # Overhead exterior light fixture above each garage bay
        b.wall_panel(sw_o, sw_r, sw_n, gx - 0.55, 2.98, gx + 0.55, 3.06, 0.04, 0.22, "iron", fine=True)
        b.wall_panel(sw_o, sw_r, sw_n, gx - 0.50, 2.95, gx + 0.50, 2.98, 0.06, 0.18, "fluor", fine=True)

    # 2B. North Rear Storage & Air/Water Wing (angled cleanly along the north party wall)
    H_REAR = 3.90
    rear_poly = Polygon([(-5.8, 6.4), (8.6, 4.4), (9.3, 7.4), (-2.8, 10.2), (-5.8, 10.2)])
    b.prism(rear_poly, Z_FOOT, y0 + H_REAR, "plaster", top="zinc", solid=True)
    b.prism(rear_poly.buffer(0.03, join_style="mitre"), Z_FOOT, y0 + 0.36, "plinth", top=False)
    b.prism(rear_poly.buffer(0.06, join_style="mitre"), y0 + H_REAR - 0.12, y0 + H_REAR + 0.06, "zinc", top=False)
    # South-facing wall of the north wing (facing the forecourt: from (-0.6, 5.68) to (8.6, 4.4))
    p_ra, p_rb = np.array([-0.6, 5.68]), np.array([8.6, 4.40])
    d_r = p_rb - p_ra
    l_r = float(np.hypot(*d_r))
    rw_r = np.array([d_r[0] / l_r, d_r[1] / l_r, 0.0])
    rw_n = np.array([d_r[1] / l_r, -d_r[0] / l_r, 0.0])     # outward toward south-south-east
    rw_o = np.array([(p_ra[0] + p_rb[0]) / 2, (p_ra[1] + p_rb[1]) / 2, y0])
    b.wall_panel(rw_o, rw_r, rw_n, -l_r / 2, 3.22, l_r / 2, 3.78, 0.0, 0.05, "white")
    b.wall_panel(rw_o, rw_r, rw_n, -l_r / 2, 3.12, l_r / 2, 3.22, 0.0, 0.06, "red")
    b.wall_panel(rw_o, rw_r, rw_n, -l_r / 2, 3.03, l_r / 2, 3.12, 0.0, 0.06, "orange")
    b.wall_panel(rw_o, rw_r, rw_n, -l_r / 2, 2.94, l_r / 2, 3.03, 0.0, 0.06, "blue")
    b.wall_text(rw_o, rw_r, rw_n, "archivo", "AIR  EAU  GONFLAGE", 1.8, 3.36, 0.26, 0.05, 0.08, "blue", fit=4.4, fine=True)
    # Recessed dark service door + third garage/tyre bay + classic AIR/EAU air-compressor cabinet!
    b.wall_panel(rw_o, rw_r, rw_n, -3.4, 0.0, -2.2, 2.25, 0.0, 0.06, "iron", fine=True)
    b.wall_panel(rw_o, rw_r, rw_n, -3.3, 0.04, -2.3, 2.18, 0.04, 0.07, "blue", fine=True)
    b.wall_panel(rw_o, rw_r, rw_n, -3.15, 1.35, -2.45, 2.02, 0.07, 0.09, "bay_glow", fine=True)
    # Tyre/service roll-up door
    b.wall_panel(rw_o, rw_r, rw_n, -1.3, 0.0, 1.5, 2.75, 0.0, 0.06, "iron", fine=True)
    b.wall_panel(rw_o, rw_r, rw_n, -1.2, 0.02, 1.4, 2.66, 0.02, 0.05, "offwhite")
    for ry in np.arange(0.35, 2.5, 0.35):
        b.wall_panel(rw_o, rw_r, rw_n, -1.18, ry, 1.38, ry + 0.03, 0.05, 0.07, "iron", fine=True)
    # Free-standing AIR / EAU inflating pedestal against the east end of the rear wing
    air_u, air_v = (p_ra + d_r * 0.78) + rw_n[:2] * 0.48
    b.box_uv(air_u - 0.24, air_v - 0.22, air_u + 0.24, air_v + 0.22, Z_FOOT, y0 + 1.28, "blue", top="white", solid=True, fine=True)
    b.cylinder(air_u, air_v, 0.22, y0 + 1.28, y0 + 1.52, "white", sides=12, fine=True)
    b.wall_panel(np.array([air_u, air_v, y0]), rw_r, rw_n, -0.14, 1.28, 0.14, 1.50, 0.22, 0.25, "dial_glow", fine=True)
    # Exterior fluorescent wall sconce above the rear service bay & door
    for sx in (-2.8, 0.1):
        b.wall_panel(rw_o, rw_r, rw_n, sx - 0.50, 2.80, sx + 0.50, 2.88, 0.04, 0.20, "iron", fine=True)
        b.wall_panel(rw_o, rw_r, rw_n, sx - 0.46, 2.77, sx + 0.46, 2.80, 0.06, 0.16, "fluor", fine=True)

    # --- 3. Iconic *Tchao Pantin* Glass-Block Office (*Bureau / Boutique*) -----------------------
    # Projects into the heart of the forecourt (u = -5.8..-0.6, v = +0.2..+6.4, height 3.80 m).
    H_OFF = 3.80
    off_poly = Polygon([(-5.8, 0.2), (-0.6, 0.2), (-0.6, 6.4), (-5.8, 6.4)])
    # Draw low masonry base wall (0..0.90 m), top fascia band (3.22..3.80 m), roof slab, and
    # solid corner piers — leaving wide recessed bays for the glass-block walls & glazed boutique!
    b.prism(off_poly, Z_FOOT, y0 + 0.90, "plaster", top="concrete", solid=True)
    b.prism(off_poly.buffer(0.03, join_style="mitre"), Z_FOOT, y0 + 0.36, "plinth", top=False)
    b.prism(off_poly.buffer(0.18, join_style="mitre"), y0 + 3.22, y0 + H_OFF, "white", top="zinc", under="offwhite", solid=True)
    # Corner structural piers & interior solid back walls (collision box = entire office footprint).
    b.prism(off_poly, y0 + 0.90, y0 + 3.22, None, top=False, solid=True)   # invisible collision core
    for pu, pv in ((-5.62, 0.38), (-3.15, 0.38), (-0.78, 0.38), (-0.78, 3.30), (-0.78, 6.22)):
        b.box_uv(pu - 0.18, pv - 0.18, pu + 0.18, pv + 0.18, y0 + 0.88, y0 + 3.25, "plaster")
    # Recessed glowing interior boutique room behind the glazed front & side windows!
    # Interior back & left walls + glowing cool-white ceiling + attendant's counter + oil-can shelves + stove!
    b.box_uv(-5.65, 5.75, -1.0, 6.25, y0 + 0.85, y0 + 3.25, "office_glow")   # lit interior back wall
    b.box_uv(-5.70, 0.55, -5.35, 5.85, y0 + 0.85, y0 + 3.25, "office_glow")  # lit interior west wall
    b.flat_poly(shapely.box(-5.6, 0.4, -0.8, 6.1), y0 + 3.18, "fluor", under=True)  # lit office ceiling
    # Attendant's wooden/metal night-shift counter facing south & east + little *réchaud* coffee hotplate!
    b.box_uv(-4.7, 2.2, -2.0, 2.85, y0 + 0.0, y0 + 1.05, "blue", top="white", fine=True)
    b.box_uv(-2.8, 2.35, -2.35, 2.75, y0 + 1.05, y0 + 1.18, "steel", fine=True)  # réchaud stove
    b.cylinder(-2.58, 2.55, 0.08, y0 + 1.18, y0 + 1.38, "red", sides=8, fine=True)  # coffee pot
    # Rows of colourful 1980s Total oil cans on interior display shelving!
    b.box_uv(-5.25, 3.6, -4.85, 5.5, y0 + 0.4, y0 + 2.3, "iron", fine=True)
    for shelf_z, col in ((1.15, "red"), (1.55, "yellow"), (1.95, "blue")):
        for ci in range(6):
            b.box_uv(-5.0, 3.72 + ci * 0.28, -4.78, 3.92 + ci * 0.28, y0 + shelf_z, y0 + shelf_z + 0.26, col, fine=True)

    # Helper to draw a realistic grid of translucent glass blocks (*carreaux de verre*) on a wall!
    def glass_block_wall(origin, right, out_n, x0, x1, y_lo, y_hi, z_face=0.0):
        # Glowing translucent glass-block backing plane
        b.wall_panel(origin, right, out_n, x0, y_lo, x1, y_hi, z_face - 0.06, z_face - 0.02, "glass_block", sides=False)
        # Outer dark frame
        b.wall_panel(origin, right, out_n, x0 - 0.04, y_lo, x0 + 0.03, y_hi, z_face - 0.06, z_face + 0.03, "iron", fine=True)
        b.wall_panel(origin, right, out_n, x1 - 0.03, y_lo, x1 + 0.04, y_hi, z_face - 0.06, z_face + 0.03, "iron", fine=True)
        b.wall_panel(origin, right, out_n, x0 - 0.04, y_lo - 0.03, x1 + 0.04, y_lo + 0.03, z_face - 0.06, z_face + 0.03, "iron", fine=True)
        b.wall_panel(origin, right, out_n, x0 - 0.04, y_hi - 0.03, x1 + 0.04, y_hi + 0.03, z_face - 0.06, z_face + 0.03, "iron", fine=True)
        # Crisp 0.26 m square concrete mortar grid separating each luminous glass block!
        nx = max(int(round((x1 - x0) / 0.26)), 2)
        ny = max(int(round((y_hi - y_lo) / 0.26)), 2)
        for i in range(1, nx):
            gx = x0 + i * (x1 - x0) / nx
            b.wall_panel(origin, right, out_n, gx - 0.015, y_lo, gx + 0.015, y_hi, z_face - 0.02, z_face + 0.01, "offwhite", fine=True, sides=False)
        for j in range(1, ny):
            gy = y_lo + j * (y_hi - y_lo) / ny
            b.wall_panel(origin, right, out_n, x0, gy - 0.015, x1, gy + 0.015, z_face - 0.02, z_face + 0.01, "offwhite", fine=True, sides=False)

    # South front of the office (v = 0.2, facing the canopy & Place de la Chapelle):
    # Left half: iconic *carreaux de verre* glass-block bay; Right half: clear glazed boutique window + aluminium door!
    off_s_o = np.array([-3.2, 0.2, y0])
    off_s_r = np.array([1.0, 0.0, 0.0])
    off_s_n = np.array([0.0, -1.0, 0.0])
    glass_block_wall(off_s_o, off_s_r, off_s_n, -2.25, -0.15, 0.92, 3.18, 0.0)
    # Right half: glazed boutique window + glass/aluminium attendant entrance door (clear view to counter!)
    b.wall_panel(off_s_o, off_s_r, off_s_n, 0.22, 0.0, 1.15, 2.30, -0.05, 0.02, "iron", fine=True)   # door surround
    b.wall_panel(off_s_o, off_s_r, off_s_n, 0.28, 0.06, 1.09, 2.24, -0.02, 0.01, "steel", fine=True)  # aluminium stile
    b.wall_panel(off_s_o, off_s_r, off_s_n, 0.36, 0.95, 1.01, 2.15, 0.01, 0.025, "office_glow", fine=True, sides=False)
    b.wall_panel(off_s_o, off_s_r, off_s_n, 0.36, 0.14, 1.01, 0.85, 0.01, 0.03, "blue", fine=True)
    b.wall_panel(off_s_o, off_s_r, off_s_n, 0.90, 0.95, 0.96, 1.25, 0.03, 0.07, "steel", fine=True)   # pull handle
    # Upper transom & adjacent boutique window frame (left open above counter so interior shows!)
    for mx in (0.20, 1.17, 2.22):
        b.wall_panel(off_s_o, off_s_r, off_s_n, mx - 0.035, 0.90, mx + 0.035, 3.20, -0.04, 0.03, "steel", fine=True)
    b.wall_panel(off_s_o, off_s_r, off_s_n, 0.20, 2.28, 2.24, 2.36, -0.04, 0.03, "steel", fine=True)
    # Office fascia trim + CAISSE lettering
    b.wall_panel(off_s_o, off_s_r, off_s_n, -2.78, 3.24, 2.78, 3.36, 0.18, 0.21, "red")
    b.wall_panel(off_s_o, off_s_r, off_s_n, -2.78, 3.36, 2.78, 3.45, 0.18, 0.21, "orange")
    b.wall_text(off_s_o, off_s_r, off_s_n, "archivo", "CAISSE  ·  BOUTIQUE", 0.0, 3.50, 0.22, 0.18, 0.21, "blue", fit=4.4, fine=True)

    # East wall of the office (u = -0.6, facing Rue Pajol & the pumps): TWO huge iconic glass-block bays!
    off_e_o = np.array([-0.6, 3.3, y0])
    off_e_r = np.array([0.0, 1.0, 0.0])
    off_e_n = np.array([1.0, 0.0, 0.0])
    glass_block_wall(off_e_o, off_e_r, off_e_n, -2.85, -0.22, 0.92, 3.18, 0.0)
    glass_block_wall(off_e_o, off_e_r, off_e_n, 0.22, 2.75, 0.92, 3.18, 0.0)
    b.wall_panel(off_e_o, off_e_r, off_e_n, -3.28, 3.24, 3.28, 3.36, 0.18, 0.21, "red")
    b.wall_panel(off_e_o, off_e_r, off_e_n, -3.28, 3.36, 3.28, 3.45, 0.18, 0.21, "orange")

    # --- 4. Cantilevered Forecourt Canopy (*Auvent TOTAL*) & Stark Fluorescent Underside ---------
    cx, cy = CANOPY_AT
    deg = CANOPY_DEG
    rad = math.radians(deg)
    ux, uy = math.cos(rad), math.sin(rad)           # canopy local +X (along island, ~ENE)
    vx, vy = -uy, ux                                # canopy local +Y (across island, ~NNW)
    HALF_L, HALF_W = 5.65, 3.05                     # 11.3 m x 6.1 m canopy
    SOFFIT = y0 + 4.05                              # 4.05 m clearance (clears buses & fire trucks)
    FASCIA_TOP = y0 + 4.92                          # 0.87 m deep 1982 TOTAL fascia

    # Canopy roof box (backlit white enamel fascia, flat zinc roof, clean bright soffit ceiling).
    b.rot_box(cx, cy, deg, -HALF_L, -HALF_W, HALF_L, HALF_W, SOFFIT, FASCIA_TOP, "fascia_glow", top="zinc", under="white", solid=True)
    # Dark narrow drip edge & roof parapet rim around canopy top & bottom.
    b.rot_box(cx, cy, deg, -HALF_L - 0.03, -HALF_W - 0.03, HALF_L + 0.03, HALF_W + 0.03, FASCIA_TOP - 0.05, FASCIA_TOP + 0.05, "iron", top=False)
    b.rot_box(cx, cy, deg, -HALF_L - 0.02, -HALF_W - 0.02, HALF_L + 0.02, HALF_W + 0.02, SOFFIT - 0.03, SOFFIT + 0.03, "iron", top=False)

    # 1982 TOTAL fascia graphics & bold red TOTAL lettering on all 4 sides!
    # Faces: (local origin on face, local right vec, outward normal vec, half-span, draw_word)
    faces = [
        ((cx + vx * (-HALF_W), cy + vy * (-HALF_W)), (ux, uy), (-vx, -vy), HALF_L, True),   # South (Place de la Chapelle)
        ((cx + vx * (+HALF_W), cy + vy * (+HALF_W)), (-ux, -uy), (vx, vy), HALF_L, True),   # North (toward office)
        ((cx + ux * (+HALF_L), cy + uy * (+HALF_L)), (vx, vy), (ux, uy), HALF_W, True),     # East (Rue Pajol)
        ((cx + ux * (-HALF_L), cy + uy * (-HALF_L)), (-vx, -vy), (-ux, -uy), HALF_W, True), # West (Place de la Chapelle approach)
    ]
    for (fo_u, fo_v), (rx, ry), (nx, ny), hspan, show_word in faces:
        fo = np.array([fo_u, fo_v, SOFFIT])
        fr = np.array([rx, ry, 0.0])
        fn = np.array([nx, ny, 0.0])
        # Iconic 1982 TOTAL lower tri-color ribbon bands (blue, orange, red) wrapping cleanly all around!
        b.wall_panel(fo, fr, fn, -hspan, 0.03, hspan, 0.13, 0.0, 0.025, "blue")
        b.wall_panel(fo, fr, fn, -hspan, 0.13, hspan, 0.22, 0.0, 0.025, "orange")
        b.wall_panel(fo, fr, fn, -hspan, 0.22, hspan, 0.31, 0.0, 0.025, "red")
        # Diagonal 1982 graphic slash accents flanking the bold red TOTAL wordmark!
        if show_word:
            w_h = 0.44 if hspan > 4.0 else 0.38
            b.wall_text(fo, fr, fn, "archivo", "TOTAL", 0.0, 0.36, w_h, 0.0, 0.04, "red_glow", wide=1.08, gap=0.10, fit=hspan * 1.15, fine=False)
            for sgn in (-1.0, 1.0):
                sx = sgn * (2.65 if hspan > 4.0 else 1.85)
                for k, col in enumerate(("blue", "orange", "red")):
                    dx = sx + sgn * k * 0.20
                    slash = Polygon([(dx - 0.06, 0.31), (dx + 0.07, 0.31), (dx + 0.23, 0.80), (dx + 0.10, 0.80)])
                    b.wall_relief(fo, fr, fn, slash, 0.0, 0.028, col, fine=True, sides=False)

    # Stark cool-white fluorescent ceiling light banks under the canopy (*Tchao Pantin* signature!).
    for ly in (-1.35, 1.35):
        for lx in (-4.0, -2.0, 0.0, 2.0, 4.0):
            # Recessed dark fixture frame + glowing cool-white fluorescent diffuser panel
            b.rot_box(cx, cy, deg, lx - 0.72, ly - 0.18, lx + 0.72, ly + 0.18, SOFFIT - 0.06, SOFFIT + 0.01, "iron", top=False, under="fluor", fine=True)

    # Two stout clad structural steel canopy columns grounded solidly onto the central pump island!
    for col_x in (-3.25, 3.25):
        b.rot_box(cx, cy, deg, col_x - 0.22, -0.22, col_x + 0.22, 0.22, Z_FOOT, SOFFIT + 0.04, "white", top=False, solid=True)
        # Red & blue TOTAL band wraps near top and bottom of each column
        b.rot_box(cx, cy, deg, col_x - 0.24, -0.24, col_x + 0.24, 0.24, y0 + 0.18, y0 + 0.85, "red", top=False)
        b.rot_box(cx, cy, deg, col_x - 0.235, -0.235, col_x + 0.235, 0.235, y0 + 3.45, y0 + 3.72, "red", top=False, fine=True)
        b.rot_box(cx, cy, deg, col_x - 0.235, -0.235, col_x + 0.235, 0.235, y0 + 3.72, y0 + 3.85, "orange", top=False, fine=True)
        b.rot_box(cx, cy, deg, col_x - 0.235, -0.235, col_x + 0.235, 0.235, y0 + 3.85, y0 + 3.98, "blue", top=False, fine=True)

    # --- 5. Raised Concrete Pump Island, Crash Hoops, 3 Mechanical-Reel Fuel Pumps & Oil Rack ----
    ISL_H = 0.18
    # Rounded-end concrete pump island (8.6 m long x 1.32 m wide, cleanly centered under canopy).
    isl_line = LineString([_rot2(-3.65, 0.0, deg, cx, cy), _rot2(3.65, 0.0, deg, cx, cy)])
    isl_poly = isl_line.buffer(0.66, quad_segs=6)
    b.prism(isl_poly, Z_FOOT, y0 + ISL_H, "curb", top="concrete", solid=True)
    # Yellow-and-black painted safety band at the two rounded tips of the island.
    for end_x in (-3.85, 3.85):
        tip = Point(*_rot2(end_x, 0.0, deg, cx, cy)).buffer(0.675, quad_segs=5).intersection(isl_poly.buffer(0.015))
        b.prism(tip, y0 + 0.02, y0 + ISL_H - 0.01, "yellow", top=False, fine=True)
    # Tubular red-and-white French steel protective crash hoops at both ends of the island!
    for sgn in (-1.0, 1.0):
        hx = sgn * 4.08
        hoop = []
        for hy, hz in ((-0.46, 0.12), (-0.46, 0.72), (-0.34, 0.86), (0.34, 0.86), (0.46, 0.72), (0.46, 0.12)):
            pu, pv = _rot2(hx, hy, deg, cx, cy)
            hoop.append((pu, pv, y0 + hz))
        b.tube(hoop, 0.042, "red", sides=6, fine=True)

    # Three iconic 1980s mechanical-reel Total fuel pumps along the island (SUPER, ORDINAIRE, GAZOLE)!
    pump_y = y0 + ISL_H
    for px, (grade, price, cap_col) in zip((-1.75, 0.0, 1.75), PRICES_1984):
        # Solid lower plinth + white steel body + color-coded top header + stainless side bezel
        b.rot_box(cx, cy, deg, px - 0.40, -0.25, px + 0.40, 0.25, pump_y - 0.02, pump_y + 0.12, "iron", solid=True)
        b.rot_box(cx, cy, deg, px - 0.38, -0.23, px + 0.38, 0.23, pump_y + 0.12, pump_y + 1.38, "white", top="white", solid=True)
        b.rot_box(cx, cy, deg, px - 0.39, -0.24, px + 0.39, 0.24, pump_y + 1.38, pump_y + 1.56, cap_col, top=cap_col)
        # Front & back (both drive-through lanes!) pump faces: red/orange/blue bands + lit mechanical dial!
        for face_sgn in (-1.0, 1.0):
            fu, fv = _rot2(px, face_sgn * 0.235, deg, cx, cy)
            po = np.array([fu, fv, pump_y])
            pr = np.array([ux * (-face_sgn), uy * (-face_sgn), 0.0])
            pn = np.array([vx * face_sgn, vy * face_sgn, 0.0])
            # Lower 1982 TOTAL tri-color stripes on the pump skirt
            b.wall_panel(po, pr, pn, -0.35, 0.18, 0.35, 0.27, 0.0, 0.015, "blue", fine=True, sides=False)
            b.wall_panel(po, pr, pn, -0.35, 0.27, 0.35, 0.35, 0.0, 0.015, "orange", fine=True, sides=False)
            b.wall_panel(po, pr, pn, -0.35, 0.35, 0.35, 0.44, 0.0, 0.015, "red", fine=True, sides=False)
            # Dark recessed mechanical counter surround + glowing backlit white price/litre register strips!
            b.wall_panel(po, pr, pn, -0.30, 0.78, 0.30, 1.28, 0.0, 0.016, "dark", fine=True, sides=False)
            b.wall_panel(po, pr, pn, -0.24, 1.09, 0.24, 1.21, 0.016, 0.022, "dial_glow", fine=True, sides=False)  # FRANCS
            b.wall_panel(po, pr, pn, -0.24, 0.94, 0.24, 1.05, 0.016, 0.022, "dial_glow", fine=True, sides=False)  # LITRES
            b.wall_panel(po, pr, pn, -0.18, 0.82, 0.18, 0.90, 0.016, 0.022, "dial_glow", fine=True, sides=False)  # PRIX/L
        # Draped black rubber fuel hose & aluminum pistol nozzle on the right side of each pump!
        hose_pts = []
        for hx, hy, hz in ((0.39, 0.04, 1.18), (0.50, 0.06, 0.98), (0.53, 0.04, 0.56), (0.48, 0.00, 0.24), (0.42, -0.05, 0.52), (0.41, -0.04, 0.96)):
            hu, hv = _rot2(px + hx, hy, deg, cx, cy)
            hose_pts.append((hu, hv, pump_y + hz))
        b.tube(hose_pts, 0.019, "iron", sides=6, fine=True)
        # Stainless nozzle & side holster
        b.rot_box(cx, cy, deg, px + 0.38, -0.09, px + 0.45, 0.01, pump_y + 0.92, pump_y + 1.12, "steel", fine=True)

    # Island oil-can display rack beside the west canopy column (x = -2.70)
    b.rot_box(cx, cy, deg, -2.92, -0.22, -2.48, 0.22, pump_y, pump_y + 1.05, "iron", fine=True)
    for rz, rcol in ((0.18, "red"), (0.48, "yellow"), (0.78, "blue")):
        b.rot_box(cx, cy, deg, -2.88, -0.18, -2.52, 0.18, pump_y + rz, pump_y + rz + 0.20, rcol, fine=True)

    # --- 6. Illuminated Corner Price Totem (1984 Verified French Franc Prices!) ------------------
    # Placed cleanly at the Place de la Chapelle / Rue Pajol corner chamfer, clear of both driveways
    # and angled face-on toward approaching Place de la Chapelle / Boulevard de la Chapelle traffic!
    tx, ty = 5.0, -13.0
    tdeg = 32.0                                             # wide face looks SSE toward Place de la Chapelle
    trad = math.radians(tdeg)
    tux, tuy = math.cos(trad), math.sin(trad)               # totem width axis
    tvx, tvy = -tuy, tux                                    # totem thickness / face normal axis
    ty0 = float(floor_y(np.array([[tx, ty]]))[0])

    # Two stout dark-steel pylon legs + concrete plinth
    b.rot_box(tx, ty, tdeg, -0.82, -0.26, 0.82, 0.26, Z_FOOT, ty0 + 0.20, "curb", top="concrete", solid=True)
    for lx in (-0.54, 0.54):
        b.rot_box(tx, ty, tdeg, lx - 0.09, -0.10, lx + 0.09, 0.10, ty0 + 0.15, ty0 + 1.25, "iron", solid=True)
    # Main illuminated totem monolith (1.56 m wide x 0.34 m deep, z = 1.15..4.75 m)
    b.rot_box(tx, ty, tdeg, -0.78, -0.17, 0.78, 0.17, ty0 + 1.15, ty0 + 1.62, "red_glow", solid=True)     # 24H / 24
    b.rot_box(tx, ty, tdeg, -0.78, -0.17, 0.78, 0.17, ty0 + 1.62, ty0 + 3.55, "blue", solid=True)         # Price board
    b.rot_box(tx, ty, tdeg, -0.78, -0.17, 0.78, 0.17, ty0 + 3.55, ty0 + 4.72, "fascia_glow", top="iron", solid=True)  # TOTAL header
    # Side vertical metal trim frame around totem
    for lx in (-0.80, 0.80):
        b.rot_box(tx, ty, tdeg, lx - 0.03, -0.19, lx + 0.03, 0.19, ty0 + 1.14, ty0 + 4.75, "iron", fine=True)

    # Both faces of the double-sided price totem!
    for sgn in (-1.0, 1.0):
        fo = np.array([tx + tvx * (0.175 * sgn), ty + tvy * (0.175 * sgn), ty0])
        fr = np.array([tux * (-sgn), tuy * (-sgn), 0.0])
        fn = np.array([tvx * sgn, tvy * sgn, 0.0])
        # Top backlit TOTAL header + 1982 tri-color stripes
        b.wall_panel(fo, fr, fn, -0.74, 3.60, 0.74, 3.70, 0.0, 0.02, "blue", sides=False)
        b.wall_panel(fo, fr, fn, -0.74, 3.70, 0.74, 3.79, 0.0, 0.02, "orange", sides=False)
        b.wall_panel(fo, fr, fn, -0.74, 3.79, 0.74, 3.88, 0.0, 0.02, "red", sides=False)
        b.wall_text(fo, fr, fn, "archivo", "TOTAL", 0.0, 4.02, 0.42, 0.0, 0.035, "red_glow", wide=1.02, gap=0.06, fit=1.34, fine=False)
        # Three verified December 1984 French retail fuel price strips!
        for row_i, (grade, price, tag_col) in enumerate(PRICES_1984):
            ry = 2.98 - row_i * 0.60
            # Recessed dark price slot + coloured grade badge on left + illuminated franc price on right
            b.wall_panel(fo, fr, fn, -0.70, ry - 0.04, 0.70, ry + 0.46, 0.0, 0.015, "dark", fine=True, sides=False)
            b.wall_panel(fo, fr, fn, -0.68, ry, -0.04, ry + 0.42, 0.015, 0.025, tag_col, fine=True, sides=False)
            b.wall_text(fo, fr, fn, "archivo", grade, -0.36, ry + 0.13, 0.145, 0.025, 0.04, "dial_glow", fit=0.58, fine=True)
            b.wall_text(fo, fr, fn, "archivo", price, 0.34, ry + 0.10, 0.21, 0.016, 0.038, "dial_glow", fit=0.64, fine=True)
        # Bottom illuminated 24H / 24 night-shift sign
        b.wall_text(fo, fr, fn, "archivo", "24H / 24", 0.0, 1.27, 0.22, 0.0, 0.035, "dial_glow", fit=1.22, fine=True)

    # Footprint of roofed/tall elements (for far_10_2.bin CityLight height map & sheet_10_2.bin minimap).
    roof_heights = [
        (serv_poly, H_SERV),
        (rear_poly, H_REAR),
        (off_poly, H_OFF),
        (affinity.translate(affinity.rotate(shapely.box(-HALF_L, -HALF_W, HALF_L, HALF_W), deg, origin=(0, 0)), cx, cy), FASCIA_TOP - y0),
    ]
    # Canopy night SpotLight3D downlights (x, y, z, strength) in game coords!
    canopy_lamps = []
    for lx in (-3.2, 0.0, 3.2):
        lu, lv = _rot2(lx, 0.0, deg, cx, cy)
        canopy_lamps.append([CENTER[0] + lu, SOFFIT - 0.12, CENTER[1] - lv, 1.75])

    return b, cleared_poly, floor_y, roof_heights, np.array(canopy_lamps, float)


# --- Mesh packing (identical binary schema to tools/paris/bake.py & island.py) -------------------

def _fine(a, per=256):
    return np.round(np.asarray(a) * per) / per


def _shared(p, n, color, uv2):
    """Deduplicate triangle corners into indexed vertex arrays."""
    m = len(p)
    flat = np.column_stack([
        p.reshape(-1, 3),
        n.reshape(-1, 3),
        np.repeat(color, 3, axis=0) if color.ndim == 2 else color.reshape(-1, 4),
        np.repeat(uv2, 3, axis=0) if uv2.ndim == 2 else uv2.reshape(-1, 2),
    ])
    key = np.round(flat * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64)
    _, first, index = np.unique(key, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)
    rank = np.empty(len(order), int)
    rank[order] = np.arange(len(order))
    row = flat[first[order]]
    return row[:, :3], np.round(row[:, 3:6], 3), np.round(row[:, 6:10], 3), row[:, 10:], rank[index.ravel()]


def _mesh_table(mesh, per=512):
    p, n, c, u, idx = mesh
    return {"v": ("vector3", _fine(p, per)), "n": ("vector3", n), "c": ("color", c), "u": ("vector2", u), "i": ("int", idx)}


def _build_mesh(b, fine=True):
    ts, ns, cs, us = [], [], [], []
    for tris, norms, fin, is_fine in b.drawn:
        if is_fine and not fine:
            continue
        surf, tint, style = FINISH[fin]
        # Convert local (u, v, z_game) -> game (x, y, z) relative to ORIGIN.
        # In Godot (cull_back), front faces are clockwise from outside: outward normal is (v2 - v0) x (v1 - v0),
        # so CCW local triangles (with outward (p1 - p0) x (p2 - p0)) reverse index order [:, ::-1].
        gt = b.to_game(tris)[:, ::-1] - ORIGIN
        gn = np.stack([norms[..., 0], norms[..., 2], -norms[..., 1]], axis=-1)[:, ::-1]
        ts.append(gt)
        ns.append(gn)
        col = [*(np.array(tint) / (3.0 if style == SURFACE else 1.0)), PLAIN]
        cs.append(np.tile(col, (len(gt), 1)))
        us.append(np.tile([surf, style], (len(gt), 1)))
    return _shared(*map(np.concatenate, (ts, ns, cs, us)))


# --- Finished-map patching (chunks, far, ground, sheet, map, roads, landmarks) -------------------

class Files:
    def __init__(self, out):
        self.out, self.read, self.changed = out, {}, set()

    def __call__(self, name, change=True):
        if name not in self.read:
            self.read[name] = packed.read(os.path.join(self.out, name), kinds=True)
        if change:
            self.changed.add(name)
        return self.read[name]


def _origins(out):
    found = {}
    for path in glob.glob(os.path.join(out, "landmark_*.bin")):
        with open(path, "rb") as f:
            head = zlib.decompressobj().decompress(f.read(2000)[4:], 44)
        assert head[16:22] == b"origin", path
        found[int(os.path.basename(path)[9:-4])] = np.frombuffer(head, "<f4", 3, 32)
    return found


def _to_local_uv(xz):
    q = np.asarray(xz, float).reshape(-1, 2)
    return np.column_stack([q[:, 0] - CENTER[0], CENTER[1] - q[:, 1]])


def _touching(tris, shape_uv):
    q = _to_local_uv(tris[:, :, [0, 2]].reshape(-1, 2)).reshape(-1, 3, 2)
    return shapely.intersects(shape_uv, shapely.convex_hull(shapely.multipoints(q)))


def _without(tris, shape_uv):
    """Clip ground/hit triangles cleanly out of `shape_uv` (using across.cut, matching island.py)."""
    for piece in shapely.get_parts(shapely.constrained_delaunay_triangles(shape_uv.simplify(0.01))):
        s = _touching(tris, piece.buffer(-0.001))
        if s.any():
            c = np.array(piece.exterior.coords)[:3]
            ring = np.column_stack([CENTER[0] + c[:, 0], CENTER[1] - c[:, 1]])
            tris = np.concatenate([tris[~s], cut(tris[s], ring)])
    left = np.flatnonzero(_touching(tris, shape_uv.buffer(-0.002)))
    if len(left):
        flat = shapely.convex_hull(shapely.multipoints(_to_local_uv(tris[left][:, :, [0, 2]].reshape(-1, 2)).reshape(-1, 3, 2)))
        size = lambda f: np.where(shapely.area(flat) > 1e-7, shapely.area(f), shapely.length(f))
        inside = np.zeros(len(tris), bool)
        inside[left] = size(shapely.intersection(flat, shape_uv.buffer(-0.002))) > 0.5 * size(flat)
        tris = tris[~inside]
    return tris[normals(tris)[1] > 2e-4]


def _crous_homes(walls, homes, origin_xz):
    """Identify the post-2005 CROUS Pajol building (`227996552`) cleanly without touching any 1984 neighbor."""
    if not len(walls):
        return set()
    mid_xz = np.column_stack([(walls[:, 0] + walls[:, 3]) * 0.5 + origin_xz[0], (walls[:, 2] + walls[:, 5]) * 0.5 + origin_xz[1]])
    mid_uv = _to_local_uv(mid_xz)
    in_crous = shapely.contains_xy(CROUS_POLY.buffer(0.20), mid_uv[:, 0], mid_uv[:, 1])
    bad = set()
    for hi in set(walls[in_crous, 7].astype(int).tolist()):
        # CROUS Pajol is >= 8 m tall (eave - base ~ 11.76 m) and >= 50% of its walls lie on CROUS_POLY.
        # Neighbor 176426 to the north is only 3.13 m tall and lies north of CROUS_POLY.
        h_mask = walls[:, 7].astype(int) == hi
        if homes[hi, 1] - homes[hi, 0] > 6.0 and (in_crous & h_mask).sum() >= 0.5 * h_mask.sum():
            bad.add(hi)
    return bad


def _repack_chunk_mesh(d, corner, new_ground, new_other):
    flat = np.concatenate([new_ground, new_other]).reshape(-1, 12)
    flat[:, :3] = np.round((flat[:, :3] - corner) * UP) / UP
    key = np.round(flat * [1000, 1000, 1000, 100, 100, 100, 500, 500, 500, 255, 10, 10]).astype(np.int64)
    _, first, number = np.unique(key, axis=0, return_index=True, return_inverse=True)
    order = np.argsort(first)
    rank = np.empty(len(order), int)
    rank[order] = np.arange(len(order))
    kept = flat[first[order]]
    d["v"] = ("vector3", kept[:, :3])
    d["n"] = ("vector3", np.round(kept[:, 3:6], 3))
    d["c"] = ("color", np.round(kept[:, 6:10], 3))
    d["u"] = ("vector2", kept[:, 10:])
    d["i"] = ("int", rank[number.ravel()])
    d["ground"] = len(new_ground)


def make(out, write, log=print):
    files, at = Files(out), _origins(out)
    w, h = extent.SHEET
    x0 = extent.AREA[0] - L93_ORIGIN[0] + SHEET[0] * w
    z0 = L93_ORIGIN[1] - extent.AREA[3] + SHEET[1] * h

    # Read ground_10_2.bin heights around the corner to fit our smooth forecourt & curb ramps!
    gd = files("ground_%d_%d.bin" % SHEET)
    ggrid = np.frombuffer(gd["ground"], "<i2").reshape(h * 2 + 1, w * 2 + 1).copy()

    def sample_ground(uv):
        q = np.asarray(uv, float).reshape(-1, 2)
        gx, gz = CENTER[0] + q[:, 0], CENTER[1] - q[:, 1]
        col = np.clip(np.round((gx - x0) * 2).astype(int), 0, w * 2)
        row = np.clip(np.round((gz - z0) * 2).astype(int), 0, h * 2)
        return ggrid[row, col] * 0.01

    b, cleared_poly, floor_y, roof_heights, canopy_lamps = build_station(sample_ground)

    # 1. Write near & far landmark_N.bin files (overwriting our own .25 origin if re-run).
    mine = sorted(k for k, o in at.items() if np.allclose(o, ORIGIN, atol=0.01))
    for fine, reach in ((True, NEAR), (False, FAR)):
        k = mine.pop(0) if mine else max(at) + 1
        at[k] = ORIGIN
        m = _build_mesh(b, fine=fine)
        files.read["landmark_%d.bin" % k] = {"origin": ("vector3", [ORIGIN]), "reach": ("float", reach), **_mesh_table(m, 512)}
        files.changed.add("landmark_%d.bin" % k)
        log("  pajol_station: landmark_%d.bin, %d triangles from %d to %d m" % (k, len(m[4]) // 3, *reach))

    # 2. Patch chunk_5_-18.bin and chunk_5_-17.bin:
    #    - Remove CROUS Pajol building walls, roofs, chimneys, cafes if present
    #    - Cut old ground & hit triangles inside `cleared_poly`
    #    - Insert our solid forecourt floor, ramps, building, columns, island & totem collision triangles
    solid_game = b.to_game(np.concatenate(b.solid))
    solid_game = solid_game[:, ::-1]                        # clockwise from outside (Godot collision convention)
    solid_chunk = np.floor(solid_game.mean(axis=1)[:, [0, 2]] / CHUNK).astype(int)
    around_hit = cleared_poly.buffer(0.05)

    for cj in (-18, -17):
        name = "chunk_5_%d.bin" % cj
        d, corner = files(name), np.array([5 * CHUNK, 0.0, cj * CHUNK], float)
        v, n, c, u = (d[k][1].reshape(-1, w_).astype(float) for k, w_ in (("v", 3), ("n", 3), ("c", 4), ("u", 2)))
        rows = np.column_stack([v + corner, n, c, u])
        index = d["i"][1].reshape(-1, 3)
        g_cnt = int(d["ground"])
        gt, bt = rows[index[:g_cnt]], rows[index[g_cnt:]]

        # Remove CROUS Pajol walls & roof/wall triangles (only in chunk_5_-17 where home[0] lives).
        walls = d["walls"][1].reshape(-1, 8)
        homes = d["homes"][1].reshape(-1, 12)
        bad_homes = _crous_homes(walls, homes, (corner[0], corner[2]))
        removed_walls = 0
        if bad_homes:
            keep_w = ~np.isin(walls[:, 7].astype(int), list(bad_homes))
            removed_walls = int((~keep_w).sum())
            old_to_new = np.full(len(walls), -1, int)
            old_to_new[keep_w] = np.arange(keep_w.sum())
            d["walls"] = ("float", walls[keep_w].ravel())
            cafes = d["cafes"][1].reshape(-1, 6) if len(d["cafes"][1]) else np.zeros((0, 6))
            if len(cafes):
                mapped = old_to_new[cafes[:, 0].astype(int)]
                cafes = cafes[mapped >= 0].copy()
                cafes[:, 0] = mapped[mapped >= 0]
                d["cafes"] = ("float", cafes.ravel())
        # Drop any non-ground building triangles inside CROUS_POLY (roofs/plain walls of 227996552).
        b_keep = np.ones(len(bt), bool)
        if len(bt):
            bc_uv = _to_local_uv(bt[:, :, [0, 2]].mean(axis=1))
            b_keep = ~shapely.contains_xy(CROUS_POLY.buffer(0.20), bc_uv[:, 0], bc_uv[:, 1])
        new_bt = bt[b_keep]

        # Cut old ground inside cleared_poly (idempotent: only cuts if interior triangles still exist).
        new_gt = gt
        if _touching(new_gt, cleared_poly.buffer(-0.03)).any():
            near = _touching(new_gt, cleared_poly)
            new_gt = np.concatenate([new_gt[~near], _without(new_gt[near], cleared_poly)])

        if len(new_gt) != len(gt) or len(new_bt) != len(bt):
            _repack_chunk_mesh(d, corner, new_gt, new_bt)

        # Update static hit triangles: remove any inside around_hit (ours from prior run + old curbs), add ours.
        hit = d["hit"][1].reshape(-1, 3, 3).astype(float) + corner
        in_hit = shapely.contains_xy(around_hit, *_to_local_uv(hit[:, :, [0, 2]].reshape(-1, 2)).T).reshape(-1, 3).all(axis=1)
        hit = hit[~in_hit]
        if _touching(hit, cleared_poly.buffer(-0.03)).any():
            touch = _touching(hit, cleared_poly)
            hit = np.concatenate([hit[~touch], _without(hit[touch], cleared_poly)])
            in_hit2 = shapely.contains_xy(around_hit, *_to_local_uv(hit[:, :, [0, 2]].reshape(-1, 2)).T).reshape(-1, 3).all(axis=1)
            hit = hit[~in_hit2]
        mine_hit = solid_game[(solid_chunk == (5, cj)).all(axis=1)]
        d["hit"] = ("vector3", _fine(np.concatenate([hit, mine_hit]) - corner))

        # Remove any chimney pots inside CROUS_POLY (if any).
        pots = d["pots"][1].reshape(-1, 3)
        if len(pots):
            p_uv = _to_local_uv(pots[:, [0, 2]] + (corner[0], corner[2]))
            d["pots"] = ("vector3", pots[~shapely.contains_xy(CROUS_POLY.buffer(0.25), p_uv[:, 0], p_uv[:, 1])])
        # Remove street name plates that hung on the demolished CROUS walls and any lamp blocking the driveway aprons.
        things = d["things"][1].reshape(-1, 8)
        removed_things = 0
        if len(things):
            t_uv = _to_local_uv(things[:, [1, 3]] + (corner[0], corner[2]))
            drop_t = shapely.contains_xy(cleared_poly.buffer(0.45), t_uv[:, 0], t_uv[:, 1])
            if drop_t.any():
                removed_things = int(drop_t.sum())
                d["things"] = ("float", things[~drop_t].ravel())
        log("  %s: -%d walls, -%d bldg tris, -%d things, ground %d->%d, +%d solid hit tris" % (
            name, removed_walls, int((~b_keep).sum()), removed_things, len(gt), len(new_gt), len(mine_hit)))

    # 3. Patch far_10_2.bin: remove CROUS Pajol far walls/roofs & update 1 m/px CityLight height pictures!
    far = files("far_%d_%d.bin" % SHEET)
    forig = far["origin"][1].astype(float)
    fwalls = far["walls"][1].reshape(-1, 8)
    fhomes = far["homes"][1].reshape(-1, 12)
    fbad = _crous_homes(fwalls, fhomes, (forig[0], forig[2]))
    if fbad:
        keep_fw = ~np.isin(fwalls[:, 7].astype(int), list(fbad))
        far["walls"] = ("float", fwalls[keep_fw].ravel())
        far["wall_of"] = ("int", far["wall_of"][1][keep_fw])
        log("  far_10_2.bin: removed %d far walls of CROUS Pajol" % int((~keep_fw).sum()))
    fv = far["v"][1].reshape(-1, 3).astype(float) + forig
    fi = far["i"][1].reshape(-1, 3)
    ft = fv[fi]
    fc_uv = _to_local_uv(ft[:, :, [0, 2]].mean(axis=1))
    f_drop = shapely.contains_xy(CROUS_POLY.buffer(0.25), fc_uv[:, 0], fc_uv[:, 1]) & (ft[:, :, 1].max(axis=1) > 25.3)
    if f_drop.any():
        kept_i = fi[~f_drop]
        used, inv = np.unique(kept_i, return_inverse=True)
        for key, width in (("v", 3), ("n", 3), ("c", 4), ("u", 2)):
            far[key] = (far[key][0], far[key][1].reshape(-1, width)[used])
        far["of"] = ("float", far["of"][1][used])
        far["i"] = ("int", inv.reshape(-1))
        log("  far_10_2.bin: removed %d far roof/wall tris of CROUS Pajol" % int(f_drop.sum()))

    # 4. Update ground_10_2.bin (0.5 m heights), sheet_10_2.bin (1 m street height, night glow, 2 m minimap plan),
    #    and far_10_2.bin pictures (1 m CityLight height/color map).
    u_min, v_min, u_max, v_max = cleared_poly.buffer(1.0).bounds
    # 4A. ground_10_2.bin (0.5 m grid)
    c0, c1 = int((CENTER[0] + u_min - x0) * 2) - 1, int((CENTER[0] + u_max - x0) * 2) + 2
    r0, r1 = int((CENTER[1] - v_max - z0) * 2) - 1, int((CENTER[1] - v_min - z0) * 2) + 2
    cc, rr = np.meshgrid(np.arange(c0, c1), np.arange(r0, r1))
    q_uv = np.column_stack([x0 + cc.ravel() * 0.5 - CENTER[0], CENTER[1] - (z0 + rr.ravel() * 0.5)])
    on_g = shapely.contains_xy(cleared_poly.buffer(0.15), q_uv[:, 0], q_uv[:, 1])
    if on_g.any():
        sub = ggrid[r0:r1, c0:c1]
        sub.ravel()[on_g] = np.round(floor_y(q_uv[on_g]) * 100).astype(np.int16)
        gd["ground"] = ggrid.tobytes()
        log("  ground_10_2.bin: stamped %d forecourt/apron heights" % int(on_g.sum()))

    # 4B. sheet_10_2.bin (1 m street height + night canopy pool light) & far_10_2.bin pictures (1 m)
    sh = files("sheet_%d_%d.bin" % SHEET)
    street = np.frombuffer(sh["street"], "<f2").reshape(h, w, 2).copy()
    plan_img = np.frombuffer(sh["plan"], np.uint8).reshape(h // 2, w // 2, 3).copy()
    pictures = np.frombuffer(far["pictures"], np.uint8).reshape(-1, CHUNK, CHUNK, 4).copy()

    sc0, sc1 = int(CENTER[0] + u_min - x0) - 2, int(CENTER[0] + u_max - x0) + 3
    sr0, sr1 = int(CENTER[1] - v_max - z0) - 2, int(CENTER[1] - v_min - z0) + 3
    scc, srr = np.meshgrid(np.arange(sc0, sc1), np.arange(sr0, sr1))
    sq_uv = np.column_stack([x0 + scc.ravel() + 0.5 - CENTER[0], CENTER[1] - (z0 + srr.ravel() + 0.5)])
    on_s = shapely.contains_xy(cleared_poly.buffer(0.2), sq_uv[:, 0], sq_uv[:, 1])
    # Update street[..., 0] ground height over the cleared station lot
    st_h = street[sr0:sr1, sc0:sc1, 0].astype(np.float32)
    st_h.ravel()[on_s] = floor_y(sq_uv[on_s])
    street[sr0:sr1, sc0:sc1, 0] = st_h.astype(np.float16)
    # Boost night lamp glow (street[..., 1]) in a bright pool underneath & around the fluorescent canopy!
    st_l = street[sr0:sr1, sc0:sc1, 1].astype(np.float32)
    du = sq_uv[:, 0] - CANOPY_AT[0]
    dv = sq_uv[:, 1] - CANOPY_AT[1]
    d2 = du * du + dv * dv
    pool = 0.85 * np.exp(-d2 / 55.0)
    st_l.ravel()[:] = np.maximum(st_l.ravel(), pool)
    street[sr0:sr1, sc0:sc1, 1] = st_l.astype(np.float16)
    sh["street"] = street.tobytes()

    # Update far_10_2.bin CityLight height/color pictures (replaces 26 m CROUS shadow with 4-5 m station!)
    pic_h = np.zeros(len(sq_uv), np.uint8)
    pic_col = np.tile(np.array([102, 102, 102], np.uint8), (len(sq_uv), 1))
    for poly, h_m in roof_heights:
        m = shapely.contains_xy(poly, sq_uv[:, 0], sq_uv[:, 1])
        pic_h[m] = np.maximum(pic_h[m], int(round(h_m)))
        pic_col[m] = np.array([122, 120, 115], np.uint8)
    rows_g, cols_g = srr.ravel()[on_s], scc.ravel()[on_s]
    for k, number in enumerate(far["numbers"][1].tolist()):
        ca = cols_g + int(x0) - (number % 1000 - 500) * CHUNK
        cb = rows_g + int(z0) - (number // 1000 - 500) * CHUNK
        ok = (ca >= 0) & (ca < CHUNK) & (cb >= 0) & (cb < CHUNK)
        if ok.any():
            pictures[k][cb[ok], ca[ok], 0] = pic_h[on_s][ok]
            pictures[k][cb[ok], ca[ok], 1:] = pic_col[on_s][ok]
    far["pictures"] = pictures.tobytes()

    # Update sheet_10_2.bin minimap plan (2 m/px: open forecourt grey + landmark warm ochre)
    pc0, pc1 = sc0 // 2, (sc1 + 1) // 2
    pr0, pr1 = sr0 // 2, (sr1 + 1) // 2
    pcc, prr = np.meshgrid(np.arange(pc0, pc1), np.arange(pr0, pr1))
    pq_uv = np.column_stack([x0 + (pcc.ravel() + 0.5) * 2.0 - CENTER[0], CENTER[1] - (z0 + (prr.ravel() + 0.5) * 2.0)])
    on_p = shapely.contains_xy(cleared_poly, pq_uv[:, 0], pq_uv[:, 1])
    sub_plan = plan_img[pr0:pr1, pc0:pc1].reshape(-1, 3)
    sub_plan[on_p] = (128, 130, 136)
    roofed = shapely.union_all([p for p, _ in roof_heights])
    on_r = shapely.contains_xy(roofed, pq_uv[:, 0], pq_uv[:, 1])
    sub_plan[on_r] = (158, 128, 88)                          # standard landmark tone of bake.plan()
    plan_img[pr0:pr1, pc0:pc1] = sub_plan.reshape(pr1 - pr0, pc1 - pc0, 3)
    sh["plan"] = plan_img.tobytes()

    # 5. Trim the dead-end NW court footpath inside our west service wing (keep street sidewalks intact!).
    rd = files("roads.bin", change=False)
    walk = rd["walk"][1].reshape(-1, 2).astype(float)
    links = rd["links"][1].reshape(-1, 3)
    w_uv = _to_local_uv(walk)
    in_bldg = shapely.contains_xy(shapely.box(-14.6, -1.2, -0.4, 11.4), w_uv[:, 0], w_uv[:, 1])
    if in_bldg.any():
        keep_l = ~(in_bldg[links[:, 0]] | in_bldg[links[:, 1]])
        if not keep_l.all():
            links2 = links[keep_l]
            used_w = np.zeros(len(walk), bool)
            used_w[links2[:, :2]] = True
            remap = np.cumsum(used_w) - 1
            rd["walk"] = ("vector2", np.round(walk[used_w], 2))
            rd["links"] = ("int", np.column_stack([remap[links2[:, :2]], links2[:, 2]]))
            files.changed.add("roads.bin")
            log("  roads.bin: trimmed %d footpath links inside station building" % int((~keep_l).sum()))

    # 6. Update map.bin: add 3 real canopy SpotLight3D downlights (idempotent) + landmark count!
    mp = files("map.bin")
    lamps = mp["lamps"][1].reshape(-1, 4).astype(float)
    # Remove any prior canopy lamps right inside the canopy footprint so re-runs never duplicate them.
    l_uv = _to_local_uv(lamps[:, [0, 2]])
    keep_lamp = ~shapely.contains_xy(shapely.box(-12.0, -13.0, 8.0, 3.0), l_uv[:, 0], l_uv[:, 1])
    lamps = np.vstack([lamps[keep_lamp], canopy_lamps])
    mp["lamps"] = ("float", np.round(lamps, 2).ravel())
    mp["landmarks"] = max(int(mp["landmarks"]), max(at) + 1)

    for name in sorted(files.changed):
        write(name, files.read[name])
    log("  pajol_station: %d files written" % len(files.changed))


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else OUT
    make(out_dir, lambda name, value: packed.save(os.path.join(out_dir, name), packed.variant(value)))
