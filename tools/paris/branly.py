"""The offices of the ministry on the Quai Branly as they were in 1984, for ground.py, parks.py and barracks.py: the plot, how high it lies, the lawns and the trees of its courts.
barracks.py builds the houses. All of it made way for the museum of 2006 and its garden, whose hills are up to 1.3 m high: nothing in here comes from today's register or laser scan, apart from
the outline of the plot, which is still that of the 1950s, and the heights of the ground along it.

Measured in the IGN's aerial photos of 1950 to 1965 and of 1965 to 1980, and in a view from the Eiffel Tower of 1983 through its solved camera (Fortepan 50004; heights within about 0.5 m, places within 1 m).
What the ground of the courts was made of is only partly to be seen, because their houses throw shadows on it: the lawns of the middle court and in the north are there, those of the narrow courts are a guess.

Coordinates in the tables: u along the rows of houses (to the east by north), v towards the river (m).
"""
import numpy as np
import shapely
from scipy.interpolate import RBFInterpolator
from shapely.geometry import Point, Polygon

ORIGIN, TURN = np.array([648460.0, 6862540.0]), 26.0                    # Lambert 93; degrees from the east
_c, _s = np.cos(np.radians(TURN)), np.sin(np.radians(TURN))
there = lambda q: [(ORIGIN[0] + u * _c - v * _s, ORIGIN[1] + u * _s + v * _c) for u, v in q]
rect = lambda u0, v0, u1, v1: there([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

PLOT = [(-98.7, 35.9), (-66.7, -55.7), (49.9, -56.0), (128.4, -72.6), (143.9, 55.0), (104.3, 58.4), (62.3, 60.0), (43.6, 59.6), (4.7, 57.0), (-39.4, 50.4), (-79.4, 41.8)]
OUTLINE = there(PLOT)                                                  # for ground.GARDENS
WHOLE = Polygon(OUTLINE)
LATER = {"TRONROUT0000002007059253"}                                   # the lane along the garden of the museum

# Metres above the sea, on the pavements around it.
_edge = np.array(((-99, 36, 32.1), (-73, 44, 32.13), (-46, 50, 31.98), (-18, 55, 31.94), (10, 58, 32.02), (38, 60, 32.11), (80, 60, 32.14), (108, 59, 32.24), (144, 55, 32.3), (138, 0, 32.3), (129, -73, 31.9),
    (102, -68, 31.74), (61, -58, 31.53), (33, -57, 31.54), (5, -57, 31.56), (-37, -57, 31.66), (-66, -57, 31.85), (-85, -6, 31.95)))
_between = RBFInterpolator(np.array(there(_edge[:, :2])) - ORIGIN, _edge[:, 2], kernel="linear", smoothing=1.0)


def height(x, y):
    """The level ground of the plot, as ground.PLANES wants it."""
    return _between(np.column_stack([np.ravel(x), np.ravel(y)]) - ORIGIN).reshape(np.shape(x))


# The rest of the plot is paved with setts.
LAWNS = [rect(*q) for q in (
    (8.8, -5.0, 28.4, 31.0), (8.4, -38.0, 15.4, -11.0), (18.8, -38.0, 28.4, -11.0),                                              # the middle court, and the one south of it with a path through it
    (-71.0, 23.6, -41.6, 28.4), (-34.4, 23.6, -5.2, 28.4), (-71.0, 4.4, -41.6, 8.6), (-34.4, 4.4, -5.2, 8.6), (-61.0, -17.6, -41.6, -11.0), (-34.4, -17.6, -5.6, -11.0),          # between the rows of the west
    (41.6, 23.4, 70.6, 27.8), (41.6, 4.4, 70.6, 8.6), (42.0, -18.4, 70.6, -11.0), (78.4, -18.4, 112.8, -12.2),                       # and of the east
    (82.0, -6.0, 87.0, 25.0), (99.0, -6.0, 106.0, 25.0),                                                                       # under the chestnuts
    (122.8, -50.0, 130.0, -13.0), (51.0, -56.0, 106.0, -54.0))]
LAWNS += [there(q) for q in (
    ((-95.4, 33.6), (-82.4, 37.6), (-82.4, -2.0), (-83.4, -2.0)),                                                              # along the drive from the quay
    ((-71.0, 42.8), (-8.0, 42.8), (-8.0, 62.0), (-71.0, 62.0)), ((46.0, 50.0), (70.0, 47.0), (70.0, 64.0), (46.0, 64.0)), ((79.0, 43.0), (105.6, 43.0), (105.6, 64.0), (79.0, 64.0)),          # up to the railings on the quay
    ((62.0, -56.6), (106.0, -55.8), (106.0, -72.0), (62.0, -62.0)))]

# The openings in the railings around it: u, v, how wide. That there were gates here is to be seen from the drives behind them; the railings themselves are a guess.
GATES = ((-77.4, 42.2, 5.5), (10.5, 57.4, 5.0), (27.5, 58.5, 5.0), (74.5, 59.5, 5.5), (14.0, -56.0, 5.0), (114.8, -69.7, 5.5))


def gates():
    """The same as a shape, for parks.PARKS."""
    return shapely.union_all([Point(*there([(u, v)])[0]).buffer(wide / 2) for u, v, wide in GATES])


# u, v, how tall (m).
TREES = ((10, 3, 12.6), (10, 10, 13.0), (10, 17, 12.2), (10, 24, 12.8), (26, 3, 12.9), (26, 10, 12.3), (26, 17, 13.1), (26, 24, 12.5),              # two rows in the middle court
    (10.4, -16, 12.4), (10.4, -26, 12.8), (11, -36, 11.8), (24, -12.5, 12.6), (25, -22, 13.0), (25, -32, 12.2),
    (84, -4, 11.8), (84.6, 3, 12.6), (84, 11, 12.2), (84.6, 19, 11.9), (92, -5, 12.4), (92.6, 4, 12.9), (92, 12, 12.0), (102, -4, 12.3), (101.6, 5, 12.7), (102, 13, 12.1), (102, 21, 11.6),          # chestnuts
    (-52, -14, 8.8), (-44, -14.3, 9.4), (-30, -14, 9.8), (-21, -13.7, 9.2), (-12, -14.2, 9.6), (-10, 6.6, 9.0), (-16, 6.3, 8.2),
    (-12, 50, 16.6), (-78.5, 30, 13.2), (45.8, -54.6, 13.0), (-50, 45.4, 9.6), (-30, 47.6, 10.4), (57, 51, 10.8), (66, 51.6, 10.2), (90, 50, 10.6), (98.6, 50, 11.0),
    (104, -15.4, 9.4), (111, -15.8, 9.0), (126, -19, 11.2), (127, -31, 10.8), (126.4, -42, 10.2), (75, -58.6, 8.8), (92, -60, 9.4), (-88, 26, 10.6), (-85, 10, 10.0))


def trees():
    """x, y, how tall (m), as zoo.trees()."""
    q = np.array(TREES, float)
    return np.column_stack([there(q[:, :2]), q[:, 2]])
