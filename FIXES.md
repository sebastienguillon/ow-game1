# Fixes

- **Telephone booths on the ring road** (noticed on 2026-12-30, by the owner too). 33 of the 3,905 stand beside a lane of the ring road, a slip road or a motorway, at its height and with no street within 14 m. 21 of them are within 6 m of the middle of
  a lane, on the hard shoulder or right behind it, where nobody can walk. One is in the covered piece before the Porte Dauphine, beside the Ferrari of the drive at dawn: (-5533, -1587). Others to look at (x, z): (-6212, -531), (-5133, -2185), (141, -5155), (2787, -5105),
  (5022, -680), (3056, 2881), (-4038, 2933).
  - `tools/paris/phones.py` never asks `lane_fast` in `roads.bin`, so to all appearances the strip beside a fast road counts as a sidewalk like any other. Leave out every place whose nearest lane at the same height is a fast one, and run the script again (8 minutes, only `phones.bin` changes).
    A booth on a street that crosses above the ring road is right where it is: compare the heights, or some twenty good ones go too.
  - Give the test `_look_at_booths` the same rule, so that they don't come back with the next bake. The booth of the film (`FILM`) must stay where it is.

- **Lanes that lead through a house or a wall** (found on 2026-12-30 with rays along every lane, not looked into). A car on rails passes, one with a body stops there. In the game's x and z:
  - through a house, or a passage below one that isn't open: (182, -2108), (683, -3838), (1055, -4419), (2452, -3930), (2588, -3462), (3624, -2441), (4468, -114);
  - through a wall of the ground: (-6586, 791), (-5593, 2119), (-5037, -5217), (-5035, -2845), (350, 4781), (362, 4757), (4607, -2528), (4990, -1373). `tools/paris/across.py` lists these at its end (it misses the second), and has the tools to open them, if the street really leads on there.

- **Steps in ordinary streets** (found on 2026-12-30, not looked into), up to 1.4 m high, in the lanes themselves: (477, 4682) at the end of a bridge's deck, (8527, 4025), (746, 4346), (1061, -5043), (3902, 3967), (4994, -1020), (4040, 3752), (5087, -1046), (-2600, 2925), (3796, 3901), (1938, -5175).
  `evenly.py` should have taken them out: look in the log of the bake for "a step left in a street".

- **A piece of viaduct that leads nowhere stands in the Salpêtrière** (found on 2026-12-30): 200 m of it beside the Boulevard de l'Hôpital, from (1117, 1747) to (1206, 1570), without stairs, trains or a line at either end. It is a track of line 5, which runs below the ground there. `metro.py` takes every track inside the box of
  a `Line`, and the box of line 6 from Nationale to Bercy reaches that far, so it got a deck at the height of line 6.
  Leave out the tracks that come near none of the line's stations (in `Line.read`), or cut the box, and bake those sheets again, with their versions from afar. It needs the raw data, so it is work for the Mac.

- **Straighten the white lines on the roads** (the owner's note of 2026-12-28).

## Wishes for later

- **The métro network, one can ride it** (the owner's wish, 2026-12-30: real rides, no jumps). Agreed in four steps:
  1. Trains on line 6 where it runs above the streets, seen and heard from there: done on 2026-12-30.
  2. Riding above ground: done on 2026-12-30, with the passengers. Left for later: at six stations there is no crosswalk from the strip in the middle of the boulevard, where the stairs end, so people come and go there below the viaduct, where nobody sees it (`RailStation.STREET`). And from a street far away one still sees the flat roofs that the bake put on the stations, until their chunk is loaded. A bake that leaves them out has to take `RailStation.in_the_way` out too.
  3. The rest of line 6: its tunnels and the stations below the ground. The entrances in the streets are there (`tools/paris/metro_entrances.txt`). Bel-Air, in the open air, is still in the tunnel for `rails.py` and has a model of its own.
     Fourteen of the sixteen stations below ground are open since 2026-12-31. Their frame times are still to be measured on the Windows PC with the RTX 2060 Super. Picpus is missing (its stairs are not on the map), and so is Bel-Air.
     Simpler than it was: Kléber has two tracks instead of four, the Étoile two tracks with a platform each instead of a single one between two platforms, and Nation two platforms at the sides instead of an island.
     Behind both ends of the line the trains roll into a loop whose place is made up (`loops` in `rails.py`): nobody has published where those of 1984 ran.
  4. The other lines with the same tools, then the connections between them. In 1984 there were 15 lines with 194 km, of which 176 km and some 260 stations lie on the map. Lines 2 and 5 have viaducts in `metro.py` already: they only need an entry in `rails.LINES` and their own trains
     (MF 67). What is known about 1984, with the sources, is in the research folder, `Metro/`.
- **The railway, with its main stations and trains** (the owner's wish, 2026-12-30). Build Montparnasse, Saint-Lazare, the Nord, the Est, Austerlitz and the Gare de Lyon whole, with halls, platforms and signs, and let trains run that vanish beyond the edge of the map.
  - What is there: fronts and roofs of the stations (docs/LANDMARKS.md), the tracks and yards from the survey (`bake.station_tracks`), bridges over and under them (`overpasses.py`), and the tools of the métro: `RailLine` takes a line that keeps left and ends at the edge of the map (`side` in `rails.py`).
  - What is new: tracks that part and join, so a timetable for a whole station and not for one line; trains of 1984 with locomotives and carriages (BB 16500 and 25500 with their stainless steel suburban trains, Corail, the first orange TGV from the Gare de Lyon since 1981); how a train goes into the holodeck at the edge.
  - Start with one station and the line it belongs to.

- **The woman at the end of the drive at dawn, dressed as in the film** (the owner's wish, 2026-12-30). There she is blonde with long hair, in a pale ruffled top that leaves the shoulders bare and a pale yellow pleated skirt below the knee. In the game (`Sweetheart`) she is the `woman_skirt` of the crowd with its
  second look: a striped blouse in a pale beige, a brown skirt, blond hair. See the film from 8:11 to 8:20 in the research folder, `Rendez-vous/`, and the notes beside it.
  - The first step is small: colours of her own for the skirt and the blouse, for her alone and not in the crowd's list (`Wardrobe.LOOKS`). The stripes stay.
  - The right top, the pleats and the long hair need a model of her own from `tools/blender/person.py`. Look at `tests/embrace.gd` afterwards: the arms are bent by hand around these two bodies.
