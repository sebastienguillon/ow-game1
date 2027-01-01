"""Where the trains run and when: assets/paris/rails.bin, for Trains (scripts/rail/).

    python rails.py              a few seconds; every bake ends with it

So far lines 6 and 2 of the metro. A line is one path from end to end, in the middle between its two tracks, with the height of the rails:
- in the open air the one that metro.py draws the viaducts along, point for point, or the wheels would leave the rails;
- in the tunnels the line of Île-de-France Mobilités (a point every 25 to 60 m, drawn for maps), led over into the other and rounded. Nobody publishes the
  heights there: the tunnels lie DEEP below the street, so that a hall fits between them and the stairs in the sidewalk, and their stations are level.
For each direction there is a timetable: where the middle of a train is after so many seconds, with the stops. The game only looks it up, so a train costs the same
wherever it is, and every train of a line does the same as the one before it.

That holds for line 6, which was there first. Every other line takes its path and its heights below the ground from network.py, which knows all of them (`from_network`).

Where a line leaves the open air there is a mouth: `front` looks for the place where the street lies level above it again. From there on RailBed draws a tunnel of DEPTH metres
with a black end, in which the trains vanish. It also digs out the floor of the cuttings (`dug`): the scan has the roofs of the station at Saint-Jacques for the ground there, up
to 2.2 m above the rails, and slopes before every mouth. One open cutting is on no list of metro.py and in no other file of the map: Bel-Air (`Way.cuts`), a trench in the middle
of a boulevard, whose points are given by hand. The cuttings at both ends of line 2 have no walls on the map either (`Way.walled`). `trench` tells the game how high the street lies on both sides of these.

`doors` are the stairs in the sidewalks (metro_entrances.py) around each station below the ground, measured on the finished map: Door.row in stations.py says what each number is. `plans` are the rooms and corridors from there
to the platforms (station_plans.json, stations.py), which scripts/rail/under_station.gd draws.

To add a line, add it to LINES. A railway would keep left (`side`), and may end at the edge of the map.
"""
import json
import math
import os
import time

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point

import metro
import metro_entrances as ME
import packed
import plumet
import sources
import stations
from walks import Ground

STEP = .5                   # The timetable has a line for each so many seconds.
FILL = 5.0                  # From point to point in the tunnels (m).
OVER = 120.0                # So much room has one path to go over into the other (m).
DEEP = 8.4                  # How far the rails lie below the street in a tunnel (m): the stairs in the sidewalk go down 3.3 m, and the tunnel below their hall needs 5,
BEYOND = 200.0               # The path goes on so far behind the last station (m),
AWAY = 155.0                 # and a train rolls so far away from it (its middle): out of sight behind the bend, until it comes back on the other track.
STEEP = .04                 # and the steepest slope on the way there.
STRAIGHT = 48.0              # Behind the last station the loop begins so far from its middle (m).
FOUNDATION = .7            # So far below the street the walls of a house begin (ParisFacades.FOUNDATION, m).
LEVEL = 45.0                # In a station below the ground they are level so far from its middle (m),
BENDS = 5.0                 # and go over into a slope along so many metres.
DEPTH = 22.0                # How far one sees into a tunnel (m), if no station begins sooner:
PLATFORM = 38.0             # half as long as one (RailStation.LONG).
ROOM = 4.2                  # From the rails to the street above a mouth, at least (m).
HALF, WIDE = 4.3, 7.9       # What is dug out of a cutting: from its middle to the side, and where there are platforms (m).
ASKEW = 3.0                 # A line that crosses the edge of the map does so at a slant: what belongs to it begins so far before its middle gets there (m).
TRENCH = 4.7                # Of a trench drawn by hand: the walls that the survey has along it today go, too.
BESIDE = (30, 90)           # Around each end of a station in the open air the game wants to know how high the street lies: from here to there, from its middle (m),
ASIDE = (-6, 0, 6)          # and so far to the left of the line.
REACH = 190.0               # Stairs further away than this belong to another line's station of the same name (m).
ALONG = 48.7                # The wide part of a cutting reaches so far from the middle of the platforms: their stairs end there, below the house (m).
# Stairs in the sidewalk that metro_entrances.txt lacks, as lines of that file: the game puts them into the street when it reads the map (scripts/rail/rail_stairs.gd). Once the list has them and their
# sheet is baked again, they go from here. Picpus: the low wall that the street survey has around them, with the knobs of Guimard's two lamps.
# For each line, as in that list. Those of line 5 are measured in the IGN's photo from above; the one of Église de Pantin near Rue Delizy is left out, because it would lie in two chunks.
# The one of Stalingrad is on the strip below the viaduct of line 2, between two of its columns, where the open data has stairs of its own.
PITS = {"Buttes-Chaumont": .02, "Château de Vincennes": .12}     # Here the game lays a lid over a pit beside the stairs (RailPlots.LIDS): what lies so much lower than their first step is not the street (m).
ADDED = {"6": ("g;656062.37;6860710.42;171.3;5.29;6.00;Picpus",),
         "5": ("d;656178.00;6865862.90;199.5;3.00;5.50;Hoche", "d;656182.60;6865843.90;199.5;3.00;5.50;Hoche",
               "d;656981.60;6866088.80;198.5;2.75;5.00;Église de Pantin", "d;656990.40;6866090.00;198.5;2.75;5.00;Église de Pantin", "d;656992.20;6866066.80;199.0;4.50;5.60;Église de Pantin",
               "d;653612.47;6865093.98;-6.0;2.75;5.50;Stalingrad"),
         "3": ("d;647589.30;6866031.50;-62.0;2.70;5.50;Anatole France", "d;647789.10;6865640.50;-59.0;2.70;5.50;Louise Michel",
               # Those of Louise Michel are inside a house at the corner of Rue Anatole France, and those of Gallieni in the shopping centre: ours are in the sidewalk close by.
               "d;647203.90;6866681.10;-60.4;2.70;5.50;Pont de Levallois", "m;657206.00;6862904.50;180.0;2.70;5.50;Gallieni"),
         "3bis": tuple(map(plumet.stairs, plumet.HOUSES)),
         # Beside the park's fence. The map has their first steps, which the street survey saw, with a pit before the house that holds the lifts: RailPlots.LIDS takes both away.
         "7bis": ("d;654622.90;6864409.36;59.5;3.90;5.50;Buttes-Chaumont",),
         # For Franklin D. Roosevelt the survey has their wall, as a U in the sidewalk; its top is white in the photos, like those of the four that the list has. The others lie beyond the city's border, each at the corner of one of
         # its real entrances, where the register's sidewalk leaves room. One each, because a hall lies at one end of the platforms only, and a second one would lead nowhere: only the two of Billancourt share an end.
         "9": ("s;649353.85;6863381.01;143.4;4.30;5.20;Franklin Delano Roosevelt", "d;643476.22;6859119.35;24.6;2.70;5.50;Pont de Sèvres", "d;643941.00;6859288.00;25.0;2.70;5.50;Billancourt", "d;643927.84;6859319.18;24.8;2.70;5.50;Billancourt",
               "d;644428.65;6859515.64;-155.8;2.70;5.50;Marcel Sembat", "d;657734.19;6861921.40;-165.5;2.70;5.50;Robespierre", "d;658430.13;6862107.52;14.8;2.70;5.50;Croix de Chavaux", "d;659035.41;6862597.75;-100.7;2.70;5.50;Mairie de Montreuil"),
         # Read off the IGN's photo of today, 43 pixels to a metre: the survey ends at the city's border. The northern ones of Charenton-Écoles stand 1.9 m further down than in truth, and the southern ones of Maisons-Alfort 1.8 m
         # further from the edge of the map, because no stairs may lie in two chunks.
         "8": ("d;656451.22;6858609.33;137.7;3.10;5.50;Liberté", "d;656300.21;6858757.72;-43.6;2.80;5.50;Liberté", "d;656865.94;6858198.80;-45.0;2.80;5.50;Charenton-Écoles", "d;656946.20;6858092.90;-48.5;2.60;5.50;Charenton-Écoles",
               "m;657575.32;6857362.86;-25.0;3.00;5.30;École Vétérinaire de Maisons-Alfort", "m;657591.40;6857327.20;-27.0;3.00;5.50;École Vétérinaire de Maisons-Alfort"),
         # Quatre-Chemins and Pierre Curie read off the photo of today (the stations have had no others). The way down at Riquet lies in the house at the corner of Rue Riquet, and the old one of Château-Landon was before the wall of the
         # railway, where the map has no level sidewalk: ours are in the sidewalk close by.
         "7": ("m;655460.75;6867258.20;50.3;3.40;6.50;Aubervilliers Pantin - Quatre Chemins", "m;655412.80;6867255.30;126.0;2.90;6.00;Aubervilliers Pantin - Quatre Chemins", "n;654102.40;6865540.10;-128.5;2.70;5.50;Riquet",
               "n;653226.00;6864519.00;252.0;2.70;5.50;Château-Landon", "d;654247.90;6857501.20;210.0;2.50;5.50;Pierre et Marie Curie", "d;654288.40;6857485.50;-56.8;2.50;5.50;Pierre et Marie Curie"),
         # That of Mairie de Clichy read off the photo of today, 3.6 m further down the avenue, because no stairs may lie in two chunks. Plateau de Vanves has its hall in the square house above it: ours are in the sidewalk before that.
         "13": ("m;649168.30;6867194.60;116.7;2.20;5.30;Mairie de Clichy", "m;648508.50;6858278.80;50.8;2.70;5.50;Malakoff - Plateau de Vanves"),
         # Montparnasse, Saint-Georges, Lamarck and Sèvres-Babylone have their walls in the survey, and Trinité has its second way down today. Those of Volontaires are inside a house, and those of the others lie below younger roofs and
         # squares: ours are in the sidewalk close by.
         "12": ("d;650435.60;6860623.10;-25.7;2.30;5.50;Montparnasse-Bienvenüe", "d;650420.10;6860578.80;51.9;3.35;5.25;Montparnasse-Bienvenüe",
                "n;651401.16;6864457.34;-43.4;2.90;5.50;Saint-Georges", "n;651508.80;6865741.84;-117.0;3.40;5.00;Lamarck-Caulaincourt", "n;650584.45;6861480.44;91.8;5.30;5.50;Sèvres-Babylone",
                "n;651119.62;6864243.60;-6.2;2.20;5.50;Trinité-d'Estienne d'Orves", "n;649206.30;6860368.16;177.0;2.20;5.30;Volontaires", "n;649518.35;6860551.29;-60.5;2.70;5.50;Pasteur",
                "d;647078.73;6858814.81;-50.0;2.70;5.50;Corentin Celton", "d;646633.37;6858486.50;-154.1;2.70;5.50;Mairie d'Issy"),
         # At the corner where the photo of today has such stairs, but 12 m further east and 5 m from the curb: there the vault of the station lies right below the steps, with no room for a corridor above it.
         "11": ("d;657194.00;6864562.50;197.5;2.30;5.50;Mairie des Lilas",),
         # Beyond the city's border on both sides. Those of Vincennes lie where they really do: the map has their first steps there, as of any stairs outdoors, in a pit with a parapet, which RailPlots.LIDS takes away.
         # The others are in the sidewalks beside the entrances of today, where the register's sidewalk leaves room for them.
         "1": ("d;658900.09;6860617.96;130.5;3.20;5.50;Château de Vincennes", "d;658011.35;6860752.47;-8.2;2.70;5.50;Bérault", "d;658015.00;6860774.00;-7.9;2.70;5.50;Bérault",
               "d;657428.62;6860836.46;172.0;2.70;5.50;Saint-Mandé", "d;657458.00;6860854.00;171.7;2.70;5.50;Saint-Mandé", "d;646584.66;6864839.35;153.7;2.70;5.50;Les Sablons",
               "d;646553.56;6864816.13;-26.4;2.70;5.50;Les Sablons", "d;645744.57;6865272.19;153.6;2.70;5.50;Pont de Neuilly", "d;645715.25;6865217.34;153.7;2.70;5.50;Pont de Neuilly"),
         "10": ("d;649186.59;6861006.49;-44.9;2.67;5.30;Ségur", "d;649169.34;6860997.70;-44.8;2.68;5.20;Ségur", "d;650180.21;6861189.38;38.0;2.70;5.50;Vaneau", "d;650163.86;6861153.52;-141.7;2.70;5.50;Vaneau",
                "d;643411.50;6860375.50;127.0;3.40;5.50;Boulogne - Pont de Saint-Cloud", "d;643385.72;6860338.10;82.8;2.70;5.50;Boulogne - Pont de Saint-Cloud",
                "d;644141.30;6860475.00;-70.0;2.70;5.50;Boulogne - Jean Jaurès", "d;644119.94;6860496.78;109.8;2.70;5.50;Boulogne - Jean Jaurès")}
HIGHEST = 1.2                       # The stone around such stairs follows the highest ground beside it, but no further up than that (m): Lamarck-Caulaincourt lies at the foot of a terrace.
RIMS = (-8.1, -6, -5, 5, 6, 8.1)    # Beside a trench the game wants to know how high the street lies: so far to the left of the line (m).


class Way:
    """name: as the open data calls it. track: metro.LINES with its pieces in the open air. side: where a train runs, seen in its direction (-1: on the right),
    apart: from the middle of the line to that of a track (m). long: a train, over its couplings (m). fast: its top speed (m/s). pull, brake: m/s². lean: the most
    it takes in a bend (m/s²). stay: the time in a station. turn: the time from leaving the last station until it arrives there again on the other track (s).
    moved: stations below the ground that lie so far further along than the open data says (m), clear of a mouth. deep: those that lie so far below the street (m), if DEEP leaves no room between
    their vault and the foot of the stairs.
    loops: the radius of the bend that begins behind the first station and behind the last (m), positive for one to the left as one goes there. Those of 1984 were loops under the squares, which nobody has published.
    ours: stations in the open air that the game draws and not metro.py: the middle of the platforms (x and z in the game), so far before the first piece of `track` that the rails
    lie level (m), half the width of what is dug out, and how far that reaches before and behind the middle (m).
    cuts: trenches that metro.py doesn't know, each a list of points by hand: x, z and the height of the rails, all in the game. They begin and end below the street, at the mouths.
    open_from: the same for a line that network.py lays out: only where one sees the sky (from x and z to x and z in the game). If its platforms reach further than that, the mouth of the tunnel lies at their end. `covered` has the
    height of both mouths.
    train: which model runs there (Trains.KINDS), slots: how many of them share the way there and back in the rush hour, a multiple of 4. drawn: its path is made here, and not in network.py.
    walled: the map has no walls around the cuttings before its mouths. piers: its stations above the streets stand on stone (scripts/rail/rail_canopy.gd).
    stones: where a pier of stone stands below the viaduct and not a pair of columns (x and z in the game).
    covered: mouths (1 towards the end of the line, -1 towards its beginning) where the street lies high enough on one side only: there the tunnel goes on through what is dug out, below a slab of concrete
    that the game draws (scripts/rail/rail_marne.gd). So high above the rails is the street at its front (m).
    bound: what the signs name as its end (as the open data calls it), if that is not the last station on the map: beyond it, or on a ring (network.RINGS) until one gets there.
    other: the same for the other end of a line that parts (network.FORKS), origin: for its first station.
    streets: for a line that comes from behind the edge of the map under the sky (network.EDGES): from where to where a street passes below its bank (x and z in the game, twice), in the order of the line."""

    def __init__(self, name, start, track, side=-1, apart=1.775, long=75.4, fast=19.0, pull=1.1, brake=1.0, lean=.85, stay=18.0, turn=150.0, moved=(), deep=(), loops=(60, 60), ours=(), cuts=(), train="mp73", slots=40,
                 drawn=False, walled=False, piers=False, stones=(), covered=(), bound="", other="", origin="", streets=(), open_from=()):
        self.streets, self.open_from = streets, open_from
        self.covered = dict(covered)
        self.name, self.start, self.track, self.side, self.apart, self.long = name, start, track, side, apart, long
        self.loops, self.cuts, self.train, self.slots, self.drawn, self.walled, self.piers, self.stones = loops, cuts, train, slots, drawn, walled, piers, stones
        self.origin, self.other, self.bound, self.fast, self.pull, self.brake, self.lean, self.stay, self.turn, self.moved, self.deep, self.ours = origin, other, bound, fast, pull, brake, lean, stay, turn, dict(moved), dict(deep), dict(ours)


LINES = {
    # The MP 73: 75 m, on rubber tyres. Its line begins at the Étoile. There and back it takes 70 minutes.
    "6": Way("METRO 6", "Charles De Gaulle-Étoile", metro.LINES[3:6], drawn=True, moved={"Pasteur": 78.0, "Picpus": 12.0}, deep={"Pasteur": 11.6},
             ours={"Passy": (-4394.86, -364.67, 48.0, 7.7, ALONG, ALONG), "Bel-Air": (4030.55, 1488.04, 0.0, 8.0, 39.4, 64.6)},
             # Bel-Air, after BD TOPO's tracks. Its measured points have the rails at 21.6 on both sides of the platforms, and so do the photos: the wall towards the street stands on 1 to 2 m of stone. Those at
             # 20.2 between them are only filled in, as the file says itself (methode_d_acquisition_altimetrique). Before the platforms the slope is as steep as the line has it anywhere.
             cuts=[[(3995.00, 1624.90, 17.90), (4006.58, 1581.41, 19.66), (4018.84, 1532.94, 21.60), (4030.55, 1488.04, 21.60), (4042.16, 1442.91, 21.45), (4053.38, 1397.27, 19.37),
                    (4076.80, 1306.23, 15.20), (4089.66, 1253.79, 12.70)]]),
    # The MF 67 on its steel wheels, which has less grip. Barbès is one of `ours` only because the line leaves the register's track there by more than the rest of this script allows.
    "2": Way("METRO 2", "Porte Dauphine", metro.LINES[:1], fast=18.0, pull=1.0, brake=.95, stay=21.0, train="mf67", slots=44, walled=True, piers=True, ours={"Barbès-Rochechouart": (376.2, -3262.0)}),
    "5": Way("METRO 5", "Place d'Italie", metro.LINES[1:3], fast=18.0, pull=1.0, brake=.95, stay=20.0, train="mf67", slots=44, walled=True, stones=[(1180.1, 1620.87)],
             # Its station in the hall of the Gare d'Austerlitz is a box that hangs in there (scripts/rail/rail_gallery.gd), the other one lies in a cutting beside the Seine (rail_quay.gd).
             ours={"Gare d'Austerlitz": (1436.5, 1356.0), "Quai de la Rapée": (1467.6, 898.5, 0.0, 7.9, 57.9, 41.0)}),
    # Below the ground from end to end. The two half stations of the Porte de Champerret and the four tracks of Gallieni are ordinary stations here.
    "3": Way("METRO 3", "Pont de Levallois", (), fast=18.0, pull=1.0, brake=.95, stay=20.0, train="mf67", slots=40),
    # Cut off from line 3 in 1971, with trains of three cars. Its first and last trains wait for a while behind each end.
    "3bis": Way("METRO 3bis", "Porte des Lilas", (), long=45.82, fast=18.0, pull=1.0, brake=.95, stay=20.0, train="mf67", slots=4),
    # From end to end, through Boulogne and Montreuil. The long stations and those in two halves (République, Rue Montmartre...) are ordinary ones here, as is Pont de Sèvres with its three tracks.
    "9": Way("METRO 9", "Mairie de Montreuil", (), fast=18.0, pull=1.0, brake=.95, stay=20.0, train="mf67", slots=60),
    # Of the Nord-Sud company, a rival with stations of its own look. Its ends lie on the map.
    # Its trains go around the ring behind Botzaris in one direction only, and have four cars.
    "7bis": Way("METRO 7bis", "Louis Blanc", (), long=60.61, fast=18.0, pull=1.0, brake=.95, stay=20.0, train="mf67", slots=8, bound="Pré Saint-Gervais"),
    "12": Way("METRO 12", "Porte de la Chapelle", (), fast=18.0, pull=1.0, brake=.95, stay=20.0, train="mf67", slots=44),
    # The MF 77, white and new. It goes on to Créteil, which lies beyond the map: ours turns behind the last station that is on it, and says Créteil all the same.
    "8": Way("METRO 8", "Balard", (metro.MARNE,), long=77.4, fast=19.0, pull=1.1, brake=1.0, stay=20.0, train="mf77", slots=48, walled=True, covered={1: 4.6}, bound="Créteil-Préfecture"),
    # Its fork lies behind Maison Blanche, and all of the way to the Kremlin-Bicêtre beyond the map: every second train is gone for some minutes there. The Fort d'Aubervilliers lies beyond it, too.
    # From behind the edge of the map, where Châtillon lies, over the bank at Malakoff and into its tunnel; behind La Fourche every second train goes to the Porte de Saint-Ouen and on to Saint-Denis, the others to Clichy and
    # Gennevilliers. Its station in the open air is drawn by scripts/rail/rail_malakoff.gd, the bank by rail_bank.gd.
    "13": Way("METRO 13", "Malakoff - Rue Étienne Dolet", (metro.MALAKOFF,), long=77.4, fast=19.0, pull=1.1, brake=1.0, stay=20.0, train="mf77", slots=48, walled=True, bound="Gabriel Péri", other="Basilique de Saint-Denis",
              origin="Châtillon-Montrouge", ours={"Malakoff - Rue Étienne Dolet": (-3618.7, 4317.6, 0.0, 7.9, 42.0, 42.0)},
              streets=(((-3346.4, 4718.8), (-3365.2, 4692.9)), ((-3459.8, 4556.6), (-3467.9, 4545.1)), ((-3585.8, 4367.8), (-3595.7, 4352.7)), ((-3730.6, 4070.3), (-3733.8, 4055.6)), ((-3741.0, 3886.4), (-3738.1, 3863.5)))),
    "7": Way("METRO 7", "Aubervilliers Pantin - Quatre Chemins", (), long=77.4, fast=19.0, pull=1.1, brake=1.0, stay=20.0, train="mf77", slots=48, origin="Fort d'Aubervilliers", bound="Mairie d'Ivry", other="Le Kremlin-Bicêtre"),
    # The MP 55, the first train on tyres, with four cars.
    "11": Way("METRO 11", "Mairie des Lilas", (), long=60.61, stay=20.0, train="mp55", slots=16),
    # The MP 59 with six cars, which are all its platforms hold: they are longer than those of any other line but 1.
    "4": Way("METRO 4", "Porte de Clignancourt", (), long=90.19, stay=20.0, train="mp59", slots=36),
    # The oldest one, with the same trains. It comes up at the Bastille, over the canal (scripts/rail/rail_bastille.gd).
    "1": Way("METRO 1", "Château de Vincennes", (), long=90.19, stay=20.0, train="mp59", slots=44, ours={"Bastille": (1688.91, 289.98, 0.0, 7.9, 60.0, 46.05)}, open_from=(((1707.15, 295.96), (1638.03, 258.55)),), covered={-1: 4.6, 1: 6.3}),
    # The MA 51, three bodies on four bogies and two of these in a train. Behind Mirabeau each direction has a tunnel of its own, as far as Boulogne.
    "10": Way("METRO 10", "Gare d'Austerlitz", (), long=73.58, fast=18.5, pull=1.0, brake=1.0, stay=20.0, train="ma51", slots=28),
}
for name, way in LINES.items():
    way.half = PLATFORM + stations.LONGER.get(name, 0.0)
# As the signs had it in 1984, where the open data writes something else.
NAMES = {"Malakoff - Rue Étienne Dolet": "Malakoff-Rue Étienne Dolet", "Malakoff - Plateau de Vanves": "Malakoff-Plateau de Vanves", "Champs-Élysées – Clemenceau": "Champs-Élysées-Clemenceau", "Basilique de Saint-Denis": "Saint-Denis-Basilique",
         "Louvre-Rivoli": "Louvre", "Saint-Mandé": "Saint-Mandé-Tourelle",
         # Until April 1985, like the railway station before it.
         "Gare d'Austerlitz": "Gare d'Orléans-Austerlitz", "Boulogne - Pont de Saint-Cloud": "Boulogne-Pont de Saint-Cloud", "Boulogne - Jean Jaurès": "Boulogne-Jean Jaurès", "Javel - André Citroën": "Javel-André Citroën", "Chardon Lagache": "Chardon-Lagache",
         "Aubervilliers Pantin - Quatre Chemins": "Aubervilliers-Pantin-Quatre Chemins", "Pierre et Marie Curie": "Pierre Curie", "Palais Royal - Musée du Louvre": "Palais-Royal", "Richard Lenoir": "Richard-Lenoir", "Campo Formio": "Campo-Formio", "La Motte Picquet-Grenelle": "La Motte-Picquet-Grenelle", "Charles De Gaulle-Étoile": "Charles de Gaulle-Étoile",
         "Pereire-Levallois": "Pereire", "Quatre Septembre": "Quatre-Septembre", "Réaumur Sébastopol": "Réaumur-Sébastopol", "Rue Saint-Maur": "Saint-Maur",
         "Michel Ange-Auteuil": "Michel-Ange-Auteuil", "Michel Ange-Molitor": "Michel-Ange-Molitor", "Chaussée d'Antin - La Fayette": "Chaussée d'Antin", "Grands Boulevards": "Rue Montmartre", "Rue des Boulets": "Boulets-Montreuil",
         "Montparnasse Bienvenüe": "Montparnasse-Bienvenüe", "Trinité d'Estienne d'Orves": "Trinité", "Assemblée Nationale": "Chambre des Députés",
         "Pré Saint-Gervais": "Pré-Saint-Gervais", "Ledru Rollin": "Ledru-Rollin", "La Tour Maubourg": "La Tour-Maubourg", "Faidherbe Chaligny": "Faidherbe-Chaligny", "École Vétérinaire de Maisons-Alfort": "Maisons-Alfort-École vétérinaire"}


def features(name):
    with open(os.path.join(sources.RAW, name), encoding="utf-8") as f:
        return json.load(f)["features"]


def long_of(c):
    return np.append(0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T)))


def on_the_map(way):
    """The line of the open data from its start to its end, and its stations: (name, x, y)."""
    parts = []
    for f in features("idfm_lines.geojson"):
        if f["properties"]["res_com"] == way.name:
            g = shapely.geometry.shape(f["geometry"])
            parts += [LineString(np.column_stack(sources.L93.forward(*np.radians(shapely.get_coordinates(p)).T))) for p in shapely.get_parts(g)]
    # The pieces between two stations meet to a few centimetres.
    line = shapely.line_merge(shapely.set_precision(shapely.MultiLineString(parts), .5))
    if line.geom_type != "LineString":
        raise SystemExit("%s: its pieces don't make one line but %d" % (way.name, len(line.geoms)))
    stations = [(p["nom_gares"], p["x"], p["y"]) for p in (f["properties"] for f in features("idfm_stations.geojson")) if p["res_com"] == way.name]
    first = next(Point(x, y) for name, x, y in stations if name == way.start)
    c = shapely.get_coordinates(line)
    return (c[::-1] if line.project(first) > line.length / 2 else c), stations


def rounded(c):
    """Cuts the corners twice (Chaikin). The ends stay."""
    for _ in range(3):
        a, b = c[:-1], c[1:]
        c = np.vstack([c[:1], np.stack([a * .75 + b * .25, a * .25 + b * .75], axis=1).reshape(-1, 2), c[-1:]])
    return c


def by_hand(points):
    """A trench: its few points as a smooth line (x, y, height of the rails above the sea)."""
    c = np.array([(652000 + x, 6861800 - z, h + 28) for x, z, h in points])
    s = long_of(c)
    at = np.linspace(0, s[-1], int(s[-1] / 2) + 1)
    soft = np.exp(-(np.subtract.outer(at, at) / 9) ** 2 / 2)
    ends = c[[0, -1]]
    c = soft / soft.sum(axis=1)[:, None] @ np.column_stack([np.interp(at, s, c[:, k]) for k in range(3)])
    # Near its ends the mean is that of one side: they stay where they were, and what lies 24 m beside them is right again.
    return np.vstack([ends[:1], c[12:-12:6], ends[1:]])


def filled(c):
    s = long_of(c)
    at = np.linspace(0, s[-1], max(int(np.ceil(s[-1] / FILL)), 1) + 1)
    return np.column_stack([np.interp(at, s, c[:, k]) for k in range(2)])


def front(c, s, end, way, ground):
    """Where the street begins to lie level above the rails, from the end of the open air on, and how high above them: (m along the line, m). way: 1 towards its end."""
    left = np.column_stack([-np.gradient(c[:, 1], s), np.gradient(c[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]

    def high(at):
        q = np.array([[np.interp(at, s, c[:, k]) + off * np.interp(at, s, left[:, k]) for k in range(2)] for off in (-4, -2, 0, 2, 4)])
        return ground.at(np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28 - np.interp(at, s, c[:, 2])
    for d in np.arange(0, 45, .5):
        h = np.array([high(end + way * (d + k)) for k in (0, .5, 1, 1.5, 2)])
        if h.min() > ROOM and np.ptp(h, axis=0).max() < .5 and np.ptp(h) < 1.2:
            return end + way * d, float(np.median(h))
    raise SystemExit("the tunnel at %.0f m has no street above it" % end)


def path_of(way, ground):
    """The points of the whole line (x, y, height of the rails above the sea), where one can see its trains (m along it), its stations, its mouths (place, 1 if the tunnel lies
    towards the end of the line or else -1, how far one sees in, height of the street, where metro.py ends) and what is dug out (from, to, half the width)."""
    flat, stations = on_the_map(way)
    # The middle of a train stands at the ends of the line: carry them on, straight for its other half and then around the loop.
    for end, next_, radius in ((0, 1, way.loops[0]), (-1, -2, way.loops[1])):
        d = flat[end] - flat[next_]
        d /= np.hypot(*d)
        angle = np.linspace(0, (BEYOND - STRAIGHT) / abs(radius), 24)
        ahead = STRAIGHT + abs(radius) * np.sin(angle)
        aside = radius * (1 - np.cos(angle))
        more = flat[end] + ahead[:, None] * d + aside[:, None] * np.array([-d[1], d[0]])
        flat = np.vstack([more[::-1], flat] if end == 0 else [flat, more])
    line = LineString(flat)
    stations = [(name, *line.interpolate(line.project(Point(x, y)) + way.moved[name]).coords[0]) if name in way.moved else (name, x, y) for name, x, y in stations]
    pieces = []
    for part in way.track:
        if part.tracks is None:
            part.read()
        for t in part.tracks:
            c = np.column_stack([t.x, t.y, t.z])
            if max(line.distance(Point(q)) for q in c) > 30:
                continue                                     # Another line passes through the same box: line 5 at Saint-Marcel.
            a, b = line.project(Point(c[0])), line.project(Point(c[-1]))
            pieces.append((a, b, c) if a < b else (b, a, c[::-1]))
    for c in map(by_hand, way.cuts):
        pieces.append((line.project(Point(c[0])), line.project(Point(c[-1])), c))
    pieces.sort(key=lambda p: p[0])
    s = long_of(flat)
    out, high, from_ = [], [], 0.0
    ends = [(None, None)] + [(p, p) for p in pieces] + [(None, None)]
    for (before, _), (after, _) in zip(ends, ends[1:]):
        a, b = before[1] if before else 0.0, after[0] if after else line.length
        # The tunnel from a to b, pulled over to the ends of what is drawn.
        at = np.unique(np.concatenate([[a, b], s[(s > a) & (s < b)]]))
        q = np.column_stack([np.interp(at, s, flat[:, k]) for k in range(2)])
        for piece, end, d in ((before, 0, at - a), (after, -1, b - at)):
            if piece:
                w = np.clip(1 - d / OVER, 0, 1)
                q += (piece[2][-1 if end == 0 else 0, :2] - q[end])[None] * (w * w * (3 - 2 * w))[:, None]
        q = filled(rounded(q))
        lead = long_of(q)
        # As deep as usual, but no steeper than a train can climb from the mouths.
        z = ground.at(np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28
        here = LineString(q)
        halts = [here.project(Point(x, y)) for _, x, y in stations if here.distance(Point(x, y)) < 30 and 0 < here.project(Point(x, y)) < here.length]
        if not before or not after:
            # The loops lie as deep as their stations, whatever the street above them does.
            z[(lead < min(halts) - LEVEL) if not before else (lead > max(halts) + LEVEL)] = np.nan
        z = np.interp(lead, lead[~np.isnan(z)], z[~np.isnan(z)]) - DEEP
        soft = np.exp(-(np.subtract.outer(lead, lead) / 60) ** 2 / 2)
        z = soft @ z / soft.sum(axis=1)
        # From place to place it may rise and fall by STEEP for each metre between them, but not for those in a station.
        low = [(here.project(Point(x, y)), way.deep[name]) for name, x, y in stations if name in way.deep and here.distance(Point(x, y)) < 30 and 0 < here.project(Point(x, y)) < here.length]
        slopes = lambda at: at - sum(np.clip(at - p + LEVEL, 0, 2 * LEVEL) for p in halts)
        free = slopes(lead)
        for p, deep in low:
            z = np.minimum(z, np.interp(p, lead, z) + DEEP - deep + STEEP * np.abs(free - np.interp(p, lead, free)))
        z = (z[None] + STEEP * np.abs(free[:, None] - free[None])).min(axis=1)
        if before:
            z = np.clip(z, before[2][-1, 2] - STEEP * (free - free[0]), before[2][-1, 2] + STEEP * (free - free[0]))
        if after:
            level = max((q[2] for q in way.ours.values()), default=0) if not before else 0
            far = np.maximum(free[-1] - free - level, 0)
            z = np.clip(z, after[2][0, 2] - STEEP * far, after[2][0, 2] + STEEP * far)
        soft = np.exp(-(np.subtract.outer(lead, lead) / BENDS) ** 2 / 2)
        soft[[0, -1]] = 0
        soft[0, 0] = soft[-1, -1] = 1
        z = soft @ z / soft.sum(axis=1)
        out.append(np.column_stack([q, z])[1 if before else 0:-1 if after else None])
        if after:
            out.append(after[2])
    return in_the_open(way, out, stations, ground)


def from_network(name, way, net, ground):
    """The same for a line that network.py has laid out: its tunnels as they are there, and in the open air every point of metro.py. The ring that it may end in follows the piece that leads there.
    Of a line that parts it is the way to the first of its two ends (network.FORKS), and the way to the other one comes last: what path_of returns, from TAIL before the fork on, or None.
    The same goes for a line whose directions have tunnels of their own for a while (network.EYES): what comes last is the way back from TAIL before the fork to TAIL behind the place where both are one again."""
    import network
    those = [p for p in net.pieces if p.line == name]
    p, fork, limb = those[0], None, None
    if name in network.EYES:
        p, main, limb, far = those
        fork = p.s[-1]
        joint = fork + main.s[-1]
        back, on = p.s > fork - TAIL, far.s[1:] < TAIL + 1
        mine = [(t, t.s + begin) for t in net.stations for piece, begin in ((p, 0), (main, fork), (far, joint)) if t.piece is piece]
        start = p.s[back][0]
        limb = type(p)(name, np.concatenate([p.at[back], limb.at[1:], far.at[1:][on]]), np.concatenate([p.s[back], fork + limb.s[1:], fork + limb.s[-1] + far.s[1:][on]]) - start, limb.loops), [(t, t.s + fork - start) for t in net.stations if t.piece is limb]
        p = type(p)(name, np.concatenate([p.at, main.at[1:], far.at[1:]]), np.concatenate([p.s, fork + main.s[1:], joint + far.s[1:]]), (True, True))
    elif name in network.FORKS:
        p, main, limb = those
        fork = p.s[-1]
        back = p.s > fork - TAIL
        limb = type(p)(name, np.append(p.at[back], limb.at[1:]), np.append(p.s[back], fork + limb.s[1:]) - p.s[back][0], limb.loops), [(t, t.s + fork - p.s[back][0]) for t in net.stations if t.piece is limb]
        p = type(p)(name, np.append(p.at, main.at[1:]), np.append(p.s, fork + main.s[1:]), (True, True))
        mine = [(t, t.s + (fork if t.piece is main else 0)) for t in net.stations if t.line == name and t.piece in (those[0], main)]
    elif len(those) > 1:
        ring, = (q for q in those if q.at[0] == q.at[-1])
        p, = (q for q in those if q is not ring)
        if p.at[-1] != ring.at[0]:
            raise SystemExit("%s doesn't end at its ring" % way.name)
        fork = p.s[-1]
        p = type(p)(name, np.append(p.at, ring.at[1:]), np.append(p.s, fork + ring.s[1:]), p.loops)
        mine = [(t, t.s + (fork if t.piece is ring else 0)) for t in net.stations if t.line == name]
    else:
        mine = [(t, t.s) for t in net.stations if t.line == name]
    if min(mine, key=lambda q: q[1])[0].name != way.start:
        raise SystemExit("%s doesn't begin at %s" % (way.name, way.start))
    only = {NAMES.get(t.name, t.name): t.only for t, _ in mine if t.only is not None}
    whole = laid(way, p, mine, net, ground)
    if limb:
        # Its stretches in the open air are a little longer or shorter than network.py has them: where the fork lies along the finished line, or everybody in the train jumps there by as much (4.5 cm on line 13).
        fork = float(whole[1][np.argmin(np.hypot(*(whole[0][:, :2] - net.xy[main.at[0]]).T))])
    return whole, fork, only, limb and laid(way, *limb, net, ground)


def laid(way, p, mine, net, ground):
    """What path_of returns, for a piece of the network with its stations [(station, how far along)]."""
    xy, z, s = net.xy[p.at], net.z[p.at], p.s
    line, out, done = LineString(xy), [], 0.0
    tracks = []
    for part in way.track:
        if part.tracks is None:
            part.read()
        for t in part.tracks:
            c = np.column_stack([t.x, t.y, t.z])
            a, b = line.project(Point(c[0])), line.project(Point(c[-1]))
            if max(line.distance(Point(q)) for q in c) < 2:
                tracks.append((a, b, c) if a < b else (b, a, c[::-1]))
    for ends in way.open_from:
        a, b = (line.project(Point(652000 + x, 6861800 - y)) for x, y in ends)
        at = np.unique(np.concatenate([[a, b], s[(s > a + .5) & (s < b - .5)]]))
        tracks.append((a, b, np.column_stack([np.interp(at, s, q) for q in (xy[:, 0], xy[:, 1], z)])))
    tracks.sort(key=lambda q: q[0])
    for k in range(len(tracks) - 1, 0, -1):
        # The register leaves out what lies in a hall: line 5 in the Gare d'Austerlitz.
        (a, b, c), (d, e, f) = tracks[k - 1:k + 1]
        if any(b < line.project(Point(652000 + x, 6861800 - z)) < d for x, z, *_ in way.ours.values()):
            on = (s > b + .5) & (s < d - .5)
            tracks[k - 1:k + 1] = [(a, e, np.vstack([c, np.column_stack([xy[on], z[on]]), f]))]
    z = z.copy()
    for a, b, c in tracks:
        # network.py has a point every few metres: its heights go over into the exact ones at the mouths.
        for at, high, on in ((a, c[0, 2], (s < a) & (s > a - 60)), (b, c[-1, 2], (s > b) & (s < b + 60))):
            w = 1 - np.abs(s[on] - at) / 60
            z[on] += (high - np.interp(at, p.s, net.z[p.at])) * w * w * (3 - 2 * w)
    for a, b, c in tracks:
        on = (s >= done) & (s < a - .5)
        out += [np.column_stack([xy[on], z[on]]), c]
        done = b + .5
    on = s >= done                                           # the very first point too, or a line without tracks in the open air begins 5 m later than its fork was measured from
    out.append(np.column_stack([xy[on], z[on]]))
    return in_the_open(way, out, [(t.name, *(np.interp(at, s, xy[:, k]) for k in (0, 1))) for t, at in mine], ground)


def edge_of(line, land):
    """How far along a line that begins beyond the map its edge is (m)."""
    at = np.arange(0, line.length, .1)
    return float(at[np.argmax(shapely.contains(land, shapely.line_interpolate_point(line, at)))])


def in_the_open(way, out, stations, ground):
    """What path_of returns, from the pieces of a line, a tunnel and then one in the open air in turns, and its stations (name, x, y)."""
    c = np.vstack(out)
    s = long_of(c)
    done, open_air = 0, []
    for k, part in enumerate(out):
        if k % 2:
            open_air.append((s[done], s[done + len(part) - 1]))
        done += len(part)
    whole = LineString(c[:, :2])
    # In the open air the platforms are where metro.py has drawn them.
    middles = {name: np.array([652000 + x, 6861800 - z]) for name, (x, z, *_) in way.ours.items()}
    for part in way.track:
        for t in part.tracks:
            for a, b in t.stations:
                q = t.at([(a + b) / 2], 0, 0)[0, :2]
                middles[min(stations, key=lambda p: np.hypot(p[1] - q[0], p[2] - q[1]))[0]] = q
    stops = sorted((whole.project(Point(middles.get(name, (x, y)))), NAMES.get(name, name), name in middles) for name, x, y in stations)
    mouths, dug, seen, trench = [], [], [], []
    wide = {NAMES.get(name, name): q[3:] for name, q in way.ours.items()}
    cut = [Point(c[0]) for c in map(by_hand, way.cuts)] + [Point(652000 + x, 6861800 - z) for (x, z), _ in way.open_from]

    def deep(at, w):
        return min([DEPTH] + [(p - at) * w - way.half for p, name, is_open in stops if not is_open and (p - at) * w > way.half])
    for a, b in open_air:
        ends = []
        if a < .5:
            # It comes from behind the edge of the map, on a bank, and streets pass below it. There are no walls in the survey and none of its heights are right: the ground is dug out all along.
            import network
            edge = edge_of(whole, network.the_map()) - ASKEW
            at, street = front(c, s, b, 1, ground)
            mouths.append((at, 1, deep(at, 1), street, b))
            trench.append((edge, at))
            place = lambda q: whole.project(Point(652000 + q[0], 6861800 - q[1]))
            gaps = [tuple(map(place, pair)) for pair in way.streets]
            (p, (room, before, beyond)), = [(p, wide[name]) for p, name, is_open in stops if is_open and a < p < b]
            for u, v in zip([edge] + [q[1] for q in gaps], [q[0] for q in gaps] + [at]):
                cuts = sorted({u, v, *(w for w in (p - before, p + beyond) if u + .5 < w < v - .5)})
                dug += [(e, f, room if p - before < (e + f) / 2 < p + beyond else TRENCH) for e, f in zip(cuts, cuts[1:])]
            seen.append((edge, at + deep(at, 1)))
            continue
        if any(abs(whole.project(p) - a) < 1 for p in cut):
            # A trench is dug out from mouth to mouth, wider at its platforms.
            p, (room, before, beyond) = next((p, wide[name]) for p, name, _ in stops if a < p < b)
            sees = []
            for end, w in ((a, -1), (b, 1)):
                at, street = front(c, s, end, w, ground) if not way.open_from else (end, 0.0)
                ends.append(at)
                if way.open_from:                              # The platforms go on below the street, and so does the daylight as far as the mouths are concerned.
                    at, street = (max if w > 0 else min)(at, p + w * (way.half + .05)), way.covered[w]
                mouths.append((at, w, deep(at, w), street, end))
                sees.append(at + w * deep(at, w))
            lo, hi = max(p - before, ends[0]), min(p + beyond, ends[1])
            dug += [(e, f, k) for e, f, k in ((ends[0], lo, TRENCH), (lo, hi, room), (hi, ends[1], TRENCH)) if f - e > .01]
            trench.append((ends[0], ends[1]))
            seen.append(tuple(sees))
            continue
        for end, w in ((a, -1), (b, 1)):
            at, street = front(c, s, end, w, ground)
            last = at
            if w in way.covered:
                at, street = end + 2 * w, way.covered[w]
            mouths.append((at, w, deep(at, w), street, end))
            ends.append(at)
            # From the mouth back to where the ground falls away below the viaduct.
            back = np.arange(0, 180, 1.0)
            q = np.column_stack([np.interp(at - w * back, s, c[:, k]) for k in range(3)])
            low = np.flatnonzero(ground.at(np.column_stack([q[:, 0] - 652000, 6861800 - q[:, 1]])) + 28 - q[:, 2] < -.3)
            to = at - w * (back[low[0]] if len(low) else back[-1])
            for p, name, _ in stops:
                if way.walled and len(way.ours.get(name, ())) > 2 and min(at, to) - 60 < p < max(at, to) + 60:
                    to = min(to, p - wide[name][1]) if w > 0 else max(to, p + wide[name][2])     # The map has the gravel for the ground there, and a slope beside it.
            if way.walled:
                trench.append((min(at, to), max(at, to)))
            elif any(min(at, to) < p < at + 80 for p, name, _ in stops if name in way.ours):
                to -= 8 * w                                  # The lawn goes on under the first metres of the viaduct.
            # Platforms on the way take more room.
            half = TRENCH if way.walled else HALF
            cuts = [(min(last, to), max(last, to), half)]
            for p, name, _ in ((p, name, is_open) for p, name, is_open in stops if is_open and min(at, to) - 20 < p < max(at, to) + 20):
                room, before, beyond = wide.get(name, (WIDE, ALONG, ALONG))
                lo, hi = max(p - before, min(at, to)), min(p + beyond, max(at, to))
                cuts = [(u, v, h) for u, v, h in ((cuts[0][0], lo, half), (lo, hi, room), (hi, cuts[0][1], half)) if v - u > .5]
            dug += cuts
        seen.append((ends[0] - deep(ends[0], -1), ends[1] + deep(ends[1], 1)))
    return c, s, seen, stops, mouths, dug, trench


def anew(way, c, s, open_air, OUT, log):
    """The baked map can have a viaduct at another height than metro.py has it now: then the game takes that piece away and draws it anew (scripts/rail/rail_deck.gd), until the next bake. `again`: from, to, and 1 if it is a ramp
    between walls. `posts`: the columns there, how far along and the height of both feet, on the right and on the left. `columns`: how far along each pair of the whole viaduct stands. `over`: from where to where another one hangs above
    the line, which nobody draws any more: before 2026-12-31 metro.py had line 5 go on in the air above its cutting in the Salpêtrière, 10 to 20 m too high."""
    x = np.column_stack([c[:, 0] - 652000, 6861800 - c[:, 1]])
    left = np.column_stack([np.gradient(x[:, 1], s), -np.gradient(x[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]
    again, posts, columns, over = [], [], [], []
    if way.streets:
        open_air = []                                          # It lies on a bank: what looks like columns there belongs to the decks of overpasses.py.

    def pairs(hits):
        """The columns among the corners of what is solid: .72 m wide, 3.15 m to both sides."""
        feet = hits[np.abs(np.abs(np.abs(hits[:, 1]) - 3.15) - .36) < .03]
        feet = feet[np.argsort(feet[:, 0])]
        return [g for g in np.split(feet, np.flatnonzero(np.diff(feet[:, 0]) > 2) + 1) if len(g) and np.ptp(g[:, 0]) < 1.2]
    for a, b in open_air:
        at = np.arange(a, b, 1.0)
        on = np.column_stack([np.interp(at, s, x[:, k]) for k in (0, 1)])
        side = np.column_stack([np.interp(at, s, left[:, k]) for k in (0, 1)])
        tree = cKDTree(on)

        def along(v):
            """Of points in the game close to the line: how far along, how far to the left and how high above the rails."""
            d, i = tree.query(v[:, [0, 2]], distance_upper_bound=5.0)
            v, i = v[np.isfinite(d)], i[np.isfinite(d)]
            d = v[:, [0, 2]] - on[i]
            u = at[i] + d[:, 0] * -side[i, 1] + d[:, 1] * side[i, 0]
            return np.column_stack([u, (d * side[i]).sum(axis=1), v[:, 1] + 28 - np.interp(u, s, c[:, 2]), v[:, 1]])
        deck, hits = [], []
        for key in sorted(set(map(tuple, np.floor(np.concatenate([on + d for d in ((-5, -5), (-5, 5), (5, -5), (5, 5))])[::4] / 200).astype(int)))):
            path = os.path.join(OUT, "chunk_%d_%d.bin" % key)
            if os.path.exists(path):
                d = packed.read(path)
                corner = np.array([key[0] * 200, 0, key[1] * 200])
                deck.append(along(d["v"].reshape(-1, 3)[np.unique(d["i"][int(d["ground"]) * 3:])] + corner))
                hits.append(along(d["hit"].reshape(-1, 3) + corner))
        deck, hits = np.vstack(deck), np.vstack(hits)
        high = deck[(np.abs(np.abs(deck[:, 1]) - 4.25) < .03) & (deck[:, 2] > 4) & (deck[:, 2] < 30)]
        for g in np.split(high[np.argsort(high[:, 0])], np.flatnonzero(np.diff(np.sort(high[:, 0])) > 26) + 1):
            if len(g) > 8:
                over.append((g[:, 0].min() - 2, g[:, 0].max() + 2))
                log("    another viaduct hangs above it from %.0f to %.0f, %.0f to %.0f m high: the game takes it away" % (*over[-1], g[:, 2].min(), g[:, 2].max()))
        # Nor do the columns of that one count.
        tall = np.unique(np.round(hits[(hits[:, 2] > 3) & (np.abs(np.abs(np.abs(hits[:, 1]) - 3.15) - .36) < .03), 0], 1))
        if len(tall):
            hits = hits[np.abs(hits[:, 0][:, None] - tall[None]).min(axis=1) > .3]
        # The edges of its deck lie 4.25 m to both sides, the upper ones .16 m below the rails and the lower ones .96 m below those.
        deck = deck[(np.abs(np.abs(deck[:, 1]) - 4.25) < .03) & (np.abs(deck[:, 2]) < 7)]
        places, off = [], []
        for p in np.unique(np.round(deck[:, 0])):
            h = deck[np.abs(deck[:, 0] - p) < .6, 2]
            top = h[(np.abs(h[:, None] - h[None] - .96) < .015).any(axis=1)] + .16
            if len(top):
                places.append(p)
                off.append(np.abs(top).min())
        places, off = np.array(places), np.array(off)
        wrong = off > .05
        for k in np.flatnonzero(wrong & ~np.append(False, wrong[:-1])):
            n = k + int(np.argmin(np.append(wrong[k:], False)))
            if n - k < 3:
                continue                                       # not the deck, but something else that begins or ends there
            lo, hi = places[max(k - 1, 0)], places[min(n, len(places) - 1)]
            cuts = [lo, hi]
            for part in way.track:
                for t in part.tracks:
                    cuts += [p for q in t.ramps for p in (LineString(c[:, :2]).project(Point(t.at([w], 0, 0)[0, :2])) for w in q) if lo < p < hi]
            cuts = sorted(cuts)
            for u, v in zip(cuts, cuts[1:]):
                if v - u < .5:
                    continue
                m = (u + v) / 2
                q = [Point(np.interp(m, s, c[:, 0]), np.interp(m, s, c[:, 1])), None]
                ramp = any(t.path.distance(q[0]) < 2 and any(r[0] < t.path.project(q[0]) < r[1] for r in t.ramps) for part in way.track for t in part.tracks)
                again.append((u, v, float(ramp)))
                log("    the viaduct lies up to %.1f m off its rails from %.0f to %.0f: the game draws it anew" % (off[k:n].max(), u, v))
            for g in pairs(hits[(hits[:, 0] > lo) & (hits[:, 0] < hi)]):
                posts.append(((g[:, 0].min() + g[:, 0].max()) / 2, *(g[np.sign(g[:, 1]) == w, 3].min() + .65 for w in (-1, 1))))
        columns += [(g[:, 0].min() + g[:, 0].max()) / 2 for g in pairs(hits)]
    stones = [LineString(c[:, :2]).project(Point(652000 + x, 6861800 - z)) for x, z in way.stones]
    return {"again": ("vector3", again), "posts": ("vector3", posts), "columns": ("float", sorted(columns + stones)), "over": ("vector2", over), "stones": ("float", stones)}


def beside(c, s, stops, ground):
    """The height of the street above the rails around the ends of each station in the open air, every metre: for its first end and its last, along each of ASIDE. The stairs
    of scripts/rail/rail_station.gd end there. No ground at all (the river): 99 m below."""
    left = np.column_stack([-np.gradient(c[:, 1], s), np.gradient(c[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]
    out = []
    for at, _, is_open in stops:
        if is_open:
            for way in (-1, 1):
                p = np.clip(at + way * np.arange(BESIDE[0], BESIDE[1] + 1), 0, s[-1])
                for off in ASIDE:
                    q = np.array([np.interp(p, s, c[:, k]) + off * np.interp(p, s, left[:, k]) for k in range(2)])
                    h = ground.at(np.column_stack([q[0] - 652000, 6861800 - q[1]])) + 28 - np.interp(p, s, c[:, 2])
                    out.append(np.where(np.isnan(h), -99, h))
    return np.ravel(out)


PIERS = (-19.0, 0.0, 19.0)   # A station of 1903 stands on stone at these places (m from its middle), if there is room for it in the street:
PIER = ((4.2, 7.6), 2.2, 1.4)           # from where to where beside the middle of the line, how wide, and how wide at least.
CORNER = 36.9               # Those under its corners stand here, half as long as HALF_PIER,
CORNERS = ((4.2, 8.5), 2.4, 1.2)        # and carry the tall ones between the platforms and the stairs.
HALF_PIER = 1.2
CLEAR = (1.5, .7, .3)       # So far they keep from the middle of a lane, from that of a footpath, and from the walls of houses,
OWN = 8.0                   # but not from those that stand closer to the line than this (m).


def piers(c, s, stops, OUT, ground):
    """The stone that the stations of 1903 stand on, wherever no lane, footpath or house is in its way. For each: the station, how far along from its middle, its inner and its outer side (m to the left), the height of the street above
    the rails, and 1 for one under a corner."""
    roads = packed.read(os.path.join(OUT, "roads.bin"))
    x = np.column_stack([c[:, 0] - 652000, c[:, 2] - 28, 6861800 - c[:, 1]])
    left = np.column_stack([np.gradient(x[:, 2], s), -np.gradient(x[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]
    walk = roads["walk"].reshape(-1, 2)
    links = roads["links"].reshape(-1, 3)
    out = []
    for n, (at, _, is_open) in enumerate(stops):
        if not is_open:
            continue
        u = np.arange(at - 60, at + 60, .25)
        on = np.column_stack([np.interp(u, s, x[:, k]) for k in range(3)])
        side = np.column_stack([np.interp(u, s, left[:, k]) for k in (0, 1)])
        tree = cKDTree(on[:, [0, 2]])

        def beside_it(a, b, high):
            """Points every half a metre between those of a and b, as (how far along, how far to the left)."""
            near = np.hypot(*(a[:, [0, 2]] - on[len(on) // 2, [0, 2]]).T) < 90
            parts = [np.linspace(p, q, 2 + int(np.hypot(*(q - p)[[0, 2]]) * 2)) for p, q in zip(a[near], b[near])]
            if not parts:
                return np.zeros((0, 2))
            v = np.vstack(parts)
            d, i = tree.query(v[:, [0, 2]], distance_upper_bound=14.0)
            keep = np.isfinite(d)
            if high:
                keep &= np.abs(v[:, 1] + 8 - on[np.minimum(i, len(on) - 1), 1]) < 5          # a lane of the street below, or of one beside it
            v, i = v[keep], i[keep]
            return np.column_stack([u[i] - at, ((v[:, [0, 2]] - on[i][:, [0, 2]]) * side[i]).sum(axis=1)])
        taken = []
        for kind in ("lane", "turn"):
            points, first = roads[kind + "_points"].reshape(-1, 3), roads[kind + "_at"]
            inner = np.ones(len(points) - 1, bool)
            inner[first[1:-1] - 1] = False
            taken.append((beside_it(points[:-1][inner], points[1:][inner], True), CLEAR[0]))
        flat = np.column_stack([walk[:, 0], np.zeros(len(walk)), walk[:, 1]])
        taken.append((beside_it(flat[links[:, 0]], flat[links[:, 1]], False), CLEAR[1]))
        walls = []
        for key in {(int((on[i, 0] + a) // 200), int((on[i, 2] + b) // 200)) for i in range(0, len(on), 40) for a in (-12, 12) for b in (-12, 12)}:
            path = os.path.join(OUT, "chunk_%d_%d.bin" % key)
            if os.path.exists(path):
                walls.append(packed.read(path)["walls"].reshape(-1, 8)[:, :6] + np.array([key[0] * 200, 0, key[1] * 200] * 2))
        walls = np.vstack(walls)
        walls = beside_it(walls[:, :3], walls[:, 3:], False)
        # What stands so close is a house in the way, which the game takes out (RailPlots.GONE), and mostly this very pier.
        taken.append((walls[np.abs(walls[:, 1]) > OWN], CLEAR[2]))

        def fits(way, p, room, wide, least):
            """The outermost piece of `room` that is free beside the line at p, or None."""
            busy = np.concatenate([np.column_stack([q[np.abs(q[:, 0] - p) < HALF_PIER + more, 1] * way] * 2) + (-more, more) for q, more in taken])
            for far in np.arange(room[1], room[0] + least - .001, -.1):
                near = max(room[0], far - wide)
                if not ((busy[:, 1] > near) & (busy[:, 0] < far)).any():
                    return near, far
            return None

        def add(way, p, room, kind):
            q = np.array([np.interp(at + p, u, on[:, k]) for k in range(3)]) + way * np.interp(at + p, u, side[:, 0]) * np.array([sum(room) / 2, 0, 0]) + way * np.interp(at + p, u, side[:, 1]) * np.array([0, 0, sum(room) / 2])
            low = float(ground.at(q[None, [0, 2]])[0])
            if not np.isnan(low):
                out.append((n, p, way * room[0], way * room[1], low - q[1], kind))
        for way in (-1, 1):
            for p in PIERS:
                for off in (0, 1.5, -1.5, 3, -3, 4.5, -4.5):
                    room = fits(way, p + off, *PIER)
                    if room:
                        add(way, p + off, room, 0)
                        break
            for p in (-CORNER, CORNER):
                room = fits(way, p, *CORNERS)
                if room:
                    add(way, p, room, 1)
    return np.ravel(out)


def hanging(x, s, open_air, stops, mouths, half, OUT):
    """The walls of houses that reach down into the tunnel. A house on a slope has one floor on the ground for all of it, so that on its upper side the walls go on below the street: at Passy a corner of one hung from the ceiling
    beside the tracks. Only the eye meets them: what is solid ends below the street (ParisFacades.solid). For each: the two numbers of its chunk, its own number there, and the height below which nothing of it may be."""
    step = np.hypot(*np.diff(x[:, [0, 2]], axis=0).T)
    u = np.arange(s[0], s[-1], 1.0)
    i = np.clip(np.searchsorted(s, u, side="right") - 1, 0, len(step) - 1)
    below = np.abs(step[i] / np.diff(s)[i] - 1) < .2             # no track leads from the end of a line to its limb
    for a, b in open_air:
        below &= ~((u > a) & (u < b))
    wide = np.zeros(len(u), bool)                               # as wide as a station
    for at, _, is_open in stops:
        wide |= (np.abs(u - at) < half) & (is_open != 1)
    for at, way, deep, *_ in np.reshape(mouths, (-1, 5)):
        inside = ((u - at) * way > .5) & ((u - at) * way < deep)
        below |= inside
        wide |= inside & any(is_open == 1 and abs(at - q) < half + 6 for q, _, is_open in stops)
    u, wide = u[below], wide[below]
    line = np.column_stack([np.interp(u, s, x[:, k]) for k in range(3)])
    tree = cKDTree(line[:, [0, 2]])
    out = []
    for i, j in sorted({(int(a), int(b)) for w in (-8, 8) for v in (-8, 8) for a, b in np.unique(np.floor((line[:, [0, 2]] + (w, v)) / 200), axis=0)}):
        path = os.path.join(OUT, "chunk_%d_%d.bin" % (i, j))
        if not os.path.exists(path):
            continue
        d = packed.read(path)
        walls, homes = np.reshape(d["walls"], (-1, 8)), np.reshape(d["homes"], (-1, 12))
        if not len(walls):
            continue
        a, b = walls[:, :3] + (i * 200, 0, j * 200), walls[:, 3:6] + (i * 200, 0, j * 200)
        ground = np.minimum(a[:, 1], b[:, 1])
        foot = np.minimum(ground, homes[walls[:, 7].astype(int), 0]) - FOUNDATION
        long = np.hypot(*(b - a)[:, [0, 2]].T)
        count = np.ceil(long / .5).astype(int) + 1
        which = np.repeat(np.arange(len(walls)), count)
        share = np.concatenate([np.linspace(0, 1, n) for n in count])[:, None]
        places = (a[which] + (b - a)[which] * share)[:, [0, 2]]
        street = (a[which] + (b - a)[which] * share)[:, 1]
        high = np.full(len(walls), -1e6)
        for n, near in enumerate(tree.query_ball_point(places, stations.VAULT[0])):
            if near:
                away = np.hypot(*(line[near][:, [0, 2]] - places[n]).T)
                k = int(away.argmin())
                w, spring, rise = stations.VAULT if wide[near[k]] else stations.TUNNEL
                if away[k] < w:
                    top = line[near[k], 1] + spring + rise * math.sqrt(1 - (away[k] / w) ** 2)
                    if foot[which[n]] < top < street[n]:
                        high[which[n]] = max(high[which[n]], top)
        for n in np.flatnonzero(high > -1e6):
            out.append((i, j, n, min(high[n] + .2, ground[n])))          # never above the street at its lower end: there one would look in below it
    return out


def rims(c, s, trench, ground):
    """How high the street lies beside the trenches: for each the place it begins at and how many rows it has, then a row for every metre with the height in the game at each of RIMS."""
    left = np.column_stack([-np.gradient(c[:, 1], s), np.gradient(c[:, 0], s)])
    left /= np.hypot(*left.T)[:, None]
    out = []
    for a, b in trench:
        p = np.minimum(np.arange(a, b + 1), b)
        rows = []
        for off in RIMS:
            q = np.array([np.interp(p, s, c[:, k]) + off * np.interp(p, s, left[:, k]) for k in range(2)])
            h = ground.at(np.column_stack([q[0] - 652000, 6861800 - q[1]]))
            there = ~np.isnan(h)
            rows.append(np.interp(p, p[there], h[there]))
        out += [[a, len(p)], np.column_stack(rows).ravel()]
    return np.concatenate(out) if out else np.zeros(0)


def added(ground):
    """The ADDED stairs, as bake.py would build them on this ground: metro_entrances.Works of each, and what rails.bin has about them, for each line. A row of numbers for each: how many triangles, triangles to
    collide with and things; the four corners of the hole (x, z), and those of the slope one walks on as far as one sees the sky (x, y, z); then what the house over it takes, if there is one (plumet.plot)."""
    works, new = [], {}
    for line, those in ADDED.items():
        mine, new[line] = added_to(those, ground)
        works += mine
    return works, new


def house(name, street, bake, out):
    """One of Plumet's station houses, and the walls around the stairs in it, lit all day (TILED 5 and 6 in paris.gdshader)."""
    p, n, f = plumet.draw(name, bake)
    turned = lambda n: np.stack([n[..., 0], n[..., 2], -n[..., 1]], axis=-1)
    color = np.array([(*(v / 3 if q[2] == bake.SURFACE else v for v in q[1]), .4 / 255) for q in map(bake.FINISH.__getitem__, range(len(bake.FINISH)))])
    uv2 = np.array([(q[0], q[2]) for q in map(bake.FINISH.__getitem__, range(len(bake.FINISH)))], float)
    p = bake.to_game(p + [0, 0, street])
    out.add(p, turned(n) if n.ndim == 3 else np.repeat(turned(n)[:, None], 3, axis=1), color[f], uv2[f], bake.chunk_of(p.mean(axis=1)[:, [0, 2]]))
    q, n, up = plumet.inside(name)
    p, n, up = bake.quads(bake.to_game(q + [0, 0, street])), np.repeat(turned(n), 2, axis=0), np.repeat(up, 2)
    for which, kind, tint in ((~up, 5, (.66, .655, .61, 1.0)), (up, 6, (.55, .54, .50, 1.0))):
        out.add(p[which], np.repeat(n[which][:, None], 3, axis=1), tint, (kind, ME.TILED), bake.chunk_of(p[which].mean(axis=1)[:, [0, 2]]))


def added_to(those, ground):
    import bake
    works, rows, p, n, c, u, hit, things = [], [], [], [], [], [], [], []
    for e in map(ME.Entrance, those):
        at = lambda q: ground.at(np.column_stack([np.array(q)[:, 0] - 652000, 6861800 - np.array(q)[:, 1]])) + 28
        around = at(shapely.get_coordinates(shapely.segmentize(e.plan.buffer(.30, join_style="mitre").exterior, .8)))
        street = float(np.nanmedian(at([e.xy(x, -.1) for x in np.linspace(-e.inner, e.inner, 5)])))
        around = around[~(around < street - PITS.get(e.station, 99.0))]
        w = ME.Works(e, street, float(np.nanmin(around)), min(float(np.nanmax(around)), street + HIGHEST))
        out = bake.Triangles()
        ramps, leads, solid = ME.build([w], bake, out)
        housed = e.station in plumet.HOUSES
        if housed:
            house(e.station, w.street, bake, out)
        v, normal, colour, uv, _ = out.join()
        back = np.einsum("ij,ij->i", np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), normal[:, 0]) > 0
        v[back] = v[back][:, ::-1]                                            # one sees a triangle from the side its normal points to, as in bake.shared; its corners share normal and colour
        for mine, its in zip((p, n, c, u), (v, normal, colour, uv)):
            mine.append(its.reshape(-1, its.shape[-1]) if its.ndim == 3 else np.repeat(its, 3, axis=0))
        solid = bake.quads(bake.to_game(solid))
        hit.append(np.concatenate([bake.quads(bake.to_game(np.concatenate([ramps, leads])))[:, ::-1], solid, solid[:, ::-1]]).reshape(-1, 3))
        if housed:
            stops = bake.to_game(plumet.stops(e.station) + [0, 0, w.street])
            hit[-1] = np.concatenate([hit[-1], stops.reshape(-1, 3), stops[:, ::-1].reshape(-1, 3)])
        kinds = np.array([(bake.ST.KINDS.index(kind), *row) for kind, row in w.rows], float)
        kinds[:, 1:4] = bake.to_game(kinds[:, 1:4])
        things.append(kinds)
        corners = np.array([e.xy(x, y) for x, y in ((e.wide / 2, 0), (e.wide / 2, e.long), (-e.wide / 2, e.long), (-e.wide / 2, 0))]) - [652000, 6861800]
        if len(set(map(tuple, np.floor(corners / 200)))) > 1:
            print("  WARNING: the stairs of %s lie in two chunks" % e.station)
        plot = np.zeros(5)
        if housed:
            front, back, half = plumet.plot(e.station)
            plot = np.array([front[0] - 652000, 6861800 - front[1], back[0] - 652000, 6861800 - back[1], half])
        rows.append([len(p[-1]) // 3, len(hit[-1]) // 3, len(kinds), *(corners * [1, -1]).ravel(), *bake.to_game(w.slope).ravel(), *plot])
        works.append(w)
    join = lambda a, width: np.concatenate(a) if a else np.zeros((0, width))
    return works, {"added": ("float", np.ravel(rows)), "added_v": ("vector3", np.round(join(p, 3), 4)), "added_n": ("vector3", np.round(join(n, 3), 4)), "added_c": ("color", join(c, 4)), "added_u": ("vector2", join(u, 2)),
        "added_hit": ("vector3", np.round(join(hit, 3), 4)), "added_things": ("float", np.round(join(things, 8), 4))}


def doors(c, s, stops, OUT, more):
    """The stairs in the sidewalks around the stations of a line below the ground, as (number of the station, stations.Door). more: the works of `added`."""
    at = np.column_stack([np.interp([q[0] for q in stops], s, c[:, 0]) - 652000, 6861800 - np.interp([q[0] for q in stops], s, c[:, 1])])

    def nearest(x, z):
        far = np.hypot(*(at - [x, z]).T)
        i = int(np.argmin(far))
        return i if not stops[i][2] and far[i] < REACH else -1
    found = stations.all_doors(OUT, more, lambda x, z: nearest(x, z) >= 0)
    return sorted(((nearest(d.top[0], d.top[2]), d) for d in found), key=lambda q: q[0])


def bends(c, s, step=1.0):
    """How tight the line is every `step` metres: 1 / radius, seen over 20 m, because its points are as far apart."""
    at = np.arange(0, s[-1] + step, step)
    q = np.column_stack([np.interp(at, s, c[:, k]) for k in range(2)])
    k = int(12 / step)
    way = np.unwrap(np.arctan2(*(np.roll(q, -k, axis=0) - np.roll(q, k, axis=0)).T))
    turn = np.abs(np.roll(way, -k) - np.roll(way, k)) / (2 * k * step)
    turn[:2 * k + 1] = turn[-2 * k - 1:] = 0
    return at, turn


BEHIND = 46.0               # The middle of a train that waits behind the edge of the map is so far from the end of the tracks (m).


def timetable(way, c, s, stops, before=AWAY, beyond=AWAY):
    """One direction, from the loop behind its first stop to the loop behind its last (so far before and beyond them): where the middle of the train is every STEP seconds and how fast, and when it arrives and leaves at each stop."""
    at, turn = bends(c, s)
    step = at[1]
    limit = np.minimum(way.fast, np.sqrt(way.lean / np.maximum(turn, 1e-5)))
    # Its ends are 37 m away: the whole train must be out of a bend.
    half = int(way.long / 2 / step)
    limit = -np.array([(-limit)[max(i - half, 0):i + half + 1].max() for i in range(len(limit))])
    ticks, times, where = [], [], []
    clock = 0.0
    halts = [stops[0][0] - before] + [q[0] for q in stops] + [stops[-1][0] + beyond]
    for i, (a, b) in enumerate(zip(halts, halts[1:])):
        stay = way.stay if i else 0.0
        k = np.arange(int(round(a / step)), int(round(b / step)) + 1)
        room = np.linspace(0, b - a, len(k))
        d = room[1]
        v2 = limit[k] ** 2
        v2[0] = v2[-1] = 0
        for j in range(1, len(k)):
            v2[j] = min(v2[j], v2[j - 1] + 2 * way.pull * max(1 - v2[j - 1] / 700, .25) * d)       # The faster it runs, the less its motors pull.
        for j in range(len(k) - 2, -1, -1):
            v2[j] = min(v2[j], v2[j + 1] + 2 * way.brake * d)
        v = np.sqrt(v2)
        t = clock + stay + np.append(0, np.cumsum(2 * d / (v[1:] + v[:-1])))
        if i:
            ticks.append((clock, t[0]))
        times += [[clock], t]
        where += [[a], a + room]
        clock = t[-1]
    times, where = np.concatenate(times), np.concatenate(where)
    # Nobody opens the throttle in an instant.
    fine = np.arange(0, times[-1] + STEP, .1)
    p = np.interp(fine, times, where)
    w = np.exp(-(np.arange(-15, 16) * .1 / .45) ** 2 / 2)
    p = np.convolve(np.pad(p, 15, mode="edge"), w / w.sum(), mode="valid")
    v = np.gradient(p, .1)
    return p[::5], v[::5], np.array(ticks)


GOES_OVER = 47.0             # So far behind the end of a ring, on the tracks that lead there, the middle of a train goes over from one direction to the other (m): then all of it is on them,
TAIL = 120.0                # and the line goes on for so long behind that end, over its own points, or half of the train would have none.


def around(way, c, s, stops, fork, only):
    """The timetable of a line that ends in a ring: from its first station to the `fork`, around the ring, and back. The way back lies behind the end of the ring as a copy of the way there, so a place p on it is the place fork + s[-1] - p of the
    line, too. At one of these places (GOES_OVER) direction 0 ends and 1 begins, at full speed. What `timetable` returns, for both of them; 1 has its places on the line itself. Where a train doesn't stop, it leaves as soon as it comes, right after the stop before."""
    k = int(np.searchsorted(s, fork))
    whole = np.vstack([c, c[k - 1::-1]])
    end = fork + s[-1]
    s_whole = np.append(s, end - s[k - 1::-1])
    there = [q[0] for q in stops if only.get(q[1], 0) == 0]
    back = [q[0] for q in stops if q[0] < fork and only.get(q[1], 1) == 1][::-1]
    where, speed, ticks = timetable(way, whole, s_whole, [(p,) for p in there] + [(end - p,) for p in back])
    over = int(np.argmin(np.abs(where - s[-1] - GOES_OVER)))
    halts = np.full((2, len(stops), 2), -1e6)
    at = {q[0]: i for i, q in enumerate(stops)}
    halts[0, [at[p] for p in there]] = ticks[:len(there)]
    halts[1, [at[p] for p in back]] = ticks[len(there):] - over * STEP
    for row in (halts[0], halts[1, ::-1]):
        for i in range(1, len(row)):
            if row[i, 0] < 0:
                row[i] = row[i - 1, 1]                # in the order of the trip, so that the game finds the next stop by halves
    return (where[:over + 1], speed[:over + 1], halts[0]), (where[over:] - end + s[-1], speed[over:], halts[1][::-1])


GAP = 100.0                 # The limb of a line that parts lies so far behind its end, along the line (m).


def turned(ride, end):
    """A timetable that was worked out from the far end, as one of the line itself: where the train is, how fast, and the stops in the order of the line."""
    return end - ride[0], ride[1], ride[2][::-1]


def by_turns(way, c, s, stops, fork, limb):
    """The timetables of a line that parts, from its first station to both of its ends and back (there, back, there, back), and where its limb begins, on the way to the other end. limb: what laid returns for it. The stops are those
    of the whole line: of its first way, and then of the limb. Where a train doesn't come, it leaves as soon as it arrives, right after the stop before, so that the game finds the next one by halves."""
    d, u, _, more, *_ = limb
    start = fork - float(u[np.argmin(np.hypot(*(d[:, :2] - [np.interp(fork, s, c[:, k]) for k in (0, 1)]).T))])
    trunk, before = sum(q[0] < fork for q in stops), s < start - .01
    ways = ((c, s, stops, [*range(len(stops))]),
            (np.vstack([c[before], d]), np.append(s[before], u + start), stops[:trunk] + [(q[0] + start, *q[1:]) for q in more], [*range(trunk), *range(len(stops), len(stops) + len(more))]))
    out = []
    for path, at, those, number in ways:
        far = max(AWAY, fork + 90 - those[-1][0])                               # all of the train has to be behind the fork
        near = those[0][0] - BEHIND if way.streets else AWAY                    # and behind the edge of the map, where a line comes from there
        rides = (timetable(way, path, at, those, before=near, beyond=far), turned(timetable(way, path[::-1], at[-1] - at[::-1], [(at[-1] - q[0],) for q in those[::-1]], before=far, beyond=near), at[-1]))
        for (where, speed, ticks), step in zip(rides, (1, -1)):
            halts = np.full((len(stops) + len(more), 2), -1e6)
            halts[number] = ticks
            for i in range(1, len(halts)):
                i = i if step == 1 else len(halts) - 1 - i
                if halts[i, 0] < 0:
                    halts[i] = halts[i - step, 1]
            out.append((where, speed, halts))
    return out, start


def each_its_own(way, c, s, stops, fork, limb, joint, only):
    """The timetables of a line whose directions have tunnels of their own from the `fork` to the `joint` (x and y of it in Lambert 93): there, and back along its limb (what laid returns for it). Also where the limb begins on the way
    back, where the joint lies on the line itself and on the limb, and how many of the stops of the line come before those of the limb. The way back has its places as one would count them on that way from the first station."""
    d, u, _, more, *_ = limb
    near = lambda q, c, s: float(s[np.argmin(np.hypot(*(c[:, :2] - q).T))])
    start = fork - near([np.interp(fork, s, c[:, k]) for k in (0, 1)], d, u)
    here, there = near(joint, c, s), near(joint, d, u)
    shift = here - (start + there)
    trunk, before, after = sum(q[0] < fork for q in stops), s < start - .01, s - shift > start + u[-1] + .01
    path, at = np.vstack([c[before], d, c[after]]), np.concatenate([s[before], u + start, s[after] - shift])
    count, n = len(stops), len(more)
    there_ = [i for i, q in enumerate(stops) if only.get(q[1], 0) == 0]
    back = [i for i, q in enumerate(stops) if only.get(q[1], 1) == 1 and (q[0] < fork or q[0] > here)]
    number = lambda i: i if i < trunk else i + n                    # in the order of the game: those before the fork, those of the limb, and then all others
    first = timetable(way, c, s, [stops[i] for i in there_])
    halts = sorted([(stops[i][0] - (shift if i >= trunk else 0), number(i)) for i in back] + [(q[0] + start, trunk + k) for k, q in enumerate(more)])
    second = turned(timetable(way, path[::-1], at[-1] - at[::-1], [(at[-1] - p,) for p, _ in halts[::-1]]), at[-1])
    out = []
    for (where, speed, ticks), numbers, step in ((first, [number(i) for i in there_], 1), (second, [i for _, i in halts], -1)):
        all_ = np.full((count + n, 2), -1e6)
        all_[numbers] = ticks
        for i in range(1, len(all_)):
            i = i if step == 1 else len(all_) - 1 - i
            if all_[i, 0] < 0:
                all_[i] = all_[i - step, 1]
        out.append((where, speed, all_))
    return out, start, here, there, trunk


def make(OUT, write, log=print):
    ground = Ground(OUT)
    everything = {"lines": " ".join(LINES)}
    more, new = added(ground)
    net, those = None, {}
    for name, way in LINES.items():
        fork, only, limb = None, {}, None
        if way.drawn:
            c, s, open_air, stops, mouths, dug, trench = path_of(way, ground)
        else:
            import network                                      # it needs this file
            if net is None:
                net = network.solved(OUT, {key: value[1] if isinstance(value, tuple) else value for key, value in everything["6"].items()})
            (c, s, open_air, stops, mouths, dug, trench), fork, only, limb = from_network(name, way, net, ground)
        sources.look_at(None)
        trunk = len(stops)                                      # the stops of a limb come behind so many of the line itself
        if limb:
            if name in network.EYES:
                rides, start, *joint, trunk = each_its_own(way, c, s, stops, fork, limb, net.xy[[p for p in net.pieces if p.line == name][1].at[-1]], only)
            else:
                rides, start = by_turns(way, c, s, stops, fork, limb)
            base = s[-1] + GAP
            c, s = np.vstack([c, limb[0]]), np.append(s, limb[1] + base)
            # Of each of these, which numbers say how far along something lies.
            open_air, stops, mouths, dug, trench = ([*a[:k_], *(tuple(v + base if k in places else v for k, v in enumerate(q)) for q in b), *a[k_:]]
                                                    for a, b, places, k_ in zip((open_air, stops, mouths, dug, trench), limb[2:], ((0, 1), (0,), (0, 4), (0, 1), (0, 1)), (len(open_air), trunk, len(mouths), len(dug), len(trench))))
        elif fork:
            rides = around(way, c, s, stops, fork, only)
            rides = rides[0], turned(rides[1], s[-1])
        else:
            rides = timetable(way, c, s, stops), turned(timetable(way, c[::-1], s[-1] - s[::-1], [(s[-1] - q[0],) for q in stops[::-1]]), s[-1])
        entrances = doors(c, s, stops, OUT, more)
        x = np.round(np.column_stack([c[:, 0] - 652000, c[:, 2] - 28, 6861800 - c[:, 1]]), 3)
        those[name] = x, [q[0] for q in stops], [q[1] for q in stops], [d for _, d in entrances], s
        # What the way through the loop takes is part of the time at the end of the line.
        last = rides[1 if fork and not limb else 0]
        turn = way.turn - rides[0][2][0, 0] - (len(last[0]) * STEP - last[2][:, 1].max())
        ring = (fork, s[-1]) if fork and not limb else ()
        everything[name] = {"x": ("vector3", x), "s": ("float", s), "open": ("vector2", open_air),
            "stops": "\n".join(q[1] for q in stops), "stop_at": ("float", [q[0] for q in stops]), "stop_open": ("int", [int(q[2]) for q in stops]),
            "doors": ("float", np.ravel([(i, *d.row()) for i, d in entrances])), "mouths": ("float", np.ravel(mouths)), "dug": ("vector3", dug), "beside": ("float", beside(c, s, stops, ground)), "trench": ("float", rims(c, s, trench, ground)),
            "shape": ("float", [way.side, way.apart, way.long, STEP, way.stay, turn, way.slots, way.half]), "train": way.train, "bound": NAMES.get(way.bound, way.bound), "other": NAMES.get(way.other, way.other), "origin": NAMES.get(way.origin, way.origin),
            **anew(way, c, s, open_air, OUT, log), "piers": ("float", piers(c, s, stops, OUT, ground) if way.piers else []),
            "hanging": ("float", np.ravel(hanging(x, s, open_air, stops, mouths, way.half, OUT))),
            **{key + what: (kind, part) for key, ride in zip(("there", "back", "there_2", "back_2"), rides) for what, kind, part in zip(("", "_speed", "_stops"), ("float", "float", "vector2"), ride)}}
        everything[name].update(new.get(name, {}))
        if limb and name in network.EYES:
            here, there = joint
            everything[name]["limb"] = ("float", (fork, base, base - start, 0.0, here, base + there))
            log("    each direction has a tunnel of its own from %.0f to %.0f: %.0f m there, %.0f m back" % (fork, here, here - fork, start + there - fork))
        elif limb:
            # Both ways take the same time, or their trains would meet on the piece that they share: whoever has less far to go waits longer.
            wait = turn + STEP * (sum(len(q[0]) for q in rides[:2]) - sum(len(q[0]) for q in rides[2:]))
            if wait < 0:
                raise SystemExit("%s: the way to its limb takes longer than the other one" % way.name)
            everything[name]["limb"] = ("float", (fork, base, base - start, wait))
            log("    it parts at %.0f: every second train goes to %s, and waits %.0f s behind it" % (fork, [q[1] for q in stops if q[0] > base][-1] if stops[-1][0] > base else way.other, wait))
        elif fork:
            tail = np.flatnonzero((s < fork) & (s > fork - TAIL))[::-1]
            everything[name].update(ring=("float", ring), x=("vector3", np.vstack([x, x[tail]])), s=("float", np.append(s, sum(ring) - s[tail])))
            log("    around a ring of %.0f m from %.0f on, where only one direction stops at %s" % (s[-1] - fork, fork, ", ".join(only)))
        there, back = rides[:2]
        climb = np.abs(np.diff(c[:, 2]) / np.maximum(np.diff(s), .01)) * (np.diff(s) < 50)      # Between the end of a line and its limb there is no track.
        log("  line %s: %.1f km, %d stations, %.1f km in the open air, %.0f and %.0f minutes, up to %.0f km/h, no steeper than %.1f%%"
            % (name, s[-1] / 1000, len(stops), sum(b - a - 2 * DEPTH for a, b in open_air) / 1000, *((q[2].max() - q[2][q[2] > 0].min()) / 60 for q in (there, back)), there[1].max() * 3.6, climb.max() * 100))
        log("    %d stairs in the sidewalks lead to %d stations below the ground" % (len(entrances), len({i for i, _ in entrances})))
        log("    mouths: " + ", ".join("%.1f (street %.1f m above)" % (q[0], q[3]) for q in mouths) + "; dug: " + ", ".join("%.0f-%.0f by %.1f" % tuple(q) for q in dug))
    for name, (plans, rooms) in stations.rows(those).items():
        everything[name].update(plans=("float", plans), rooms=" ".join(rooms))
    write("rails.bin", everything)


if __name__ == "__main__":
    import bake
    start = time.time()
    make(bake.OUT, bake.write)
    print("  %.0f KB, %.1f s" % (bake.written() / 1e3, time.time() - start))
