# Fixes

- **Turns that clip the corner of a sidewalk** (measured on 2026-12-31, with a car's three tracks along every ordinary lane and turn). At 32 places one side climbs a step of more than 22 cm (up to 39), most of them on turns. The highest, in the game's x and z:
  (-4888, -5024) 39 cm, (-3243, -4225), (712, -3382), (-4876, -2589), (4716, -4503), (-1515, 3795), (5059, 936), (4616, -2769), (1016, 4284). Lead the turn around the corner (`COSTS` or `MOVED` in `tools/paris/clear_lanes.py`), or cut the corner back with a piece of roadway (`PLACES` in `across.py`).

- **A piece of viaduct that leads nowhere stands in the Salpêtrière** (found on 2026-12-30): 200 m of it beside the Boulevard de l'Hôpital, from (1117, 1747) to (1206, 1570), without stairs, trains or a line at either end. It is a track of line 5, which runs below the ground there. `metro.py` takes every track inside the box of
  a `Line`, and the box of line 6 from Nationale to Bercy reaches that far, so it got a deck at the height of line 6.
  Leave out the tracks that come near none of the line's stations (in `Line.read`), or cut the box, and bake those sheets again, with their versions from afar. It needs the raw data, so it is work for the Mac.

- **A vehicle that was just asked for can be pushed aside** (seen once on 2026-12-31, and not again in some 70 more rounds). The test "every vehicle finds its place in Rue Pierre Sarrazin" (group `commands`) found the van of the PTT 0.9 m from where it was put, on its wheels, 25 ticks later.
  Not proven, but likely: a car of the traffic drove into it. `VehicleSpawner.before_player` only looks for what stands in the place, not for who is about to be there (`on_lane` keeps 4 m more clear). If it comes back, let the test name the cars around it and their speed first.

- **The islands of today's bus lanes stand in the boulevards** (found on 2026-12-31): strips of granite some 40 cm wide and 10 to 30 m long, for example in the Boulevard des Invalides (-2301, 480) and the Avenue du Général Leclerc (-934, 2098). Nobody had them in 1984, when a bus lane was a painted line.
  Parked cars stand halfway on some of them, and a few lanes lead over larger islands. Take them out in `ground.py` with the next full bake on the Mac (a rule for thin islands within a roadway would do), then `straight.py` finds more room by itself.

- **Two cars stand in each other in Rue des Écoles** (108, 449), in one run of three (found on 2026-12-31, before and after the white lines were straightened): one comes along the street, the other one out of the side street, and both go on into the same lane, which has room for one car before the next light.
  The game knows that these two ways cross, and nobody drives past a red light there. `tests/flow.gd --at=106,107` shows it.

- **A hole beside a lane of the Avenue du Tremblay** (8721, 3235), 3 m deep: the gap between the two decks of the road below. The lane was moved away from it (`MOVED` in `clear_lanes.py`), but one can drive into it. A deck or a parapet belongs there.

## Wishes for later

- **The métro network, one can ride it** (the owner's wish, 2026-12-30: real rides, no jumps). Agreed in four steps:
  1. Trains on line 6 where it runs above the streets, seen and heard from there: done on 2026-12-30.
  2. Riding above ground: done on 2026-12-30, with the passengers. Left for later: at six stations there is no crosswalk from the strip in the middle of the boulevard, where the stairs end, so people come and go there below the viaduct, where nobody sees it (`RailStation.STREET`). And from a street far away one still sees the flat roofs that the bake put on the stations, until their chunk is loaded. A bake that leaves them out has to take `RailStation.in_the_way` out too.
  3. The rest of line 6: its tunnels and the stations below the ground. The entrances in the streets are there (`tools/paris/metro_entrances.txt`).
     Done on 2026-12-31: all fifteen stations below ground are open, and Bel-Air in its trench. They cost about 1 ms per frame while one is in them (measured the same day, in the README). The stairs of Picpus come from `ADDED` in `rails.py`: move that line to `metro_entrances.txt` with the next full bake.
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
