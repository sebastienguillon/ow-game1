# Fixes

- **Turns that clip the corner of a sidewalk** (measured on 2026-12-31, with a car's three tracks along every ordinary lane and turn). At 32 places one side climbs a step of more than 22 cm (up to 39), most of them on turns. The highest, in the game's x and z:
  (-4888, -5024) 39 cm, (-3243, -4225), (712, -3382), (-4876, -2589), (4716, -4503), (-1515, 3795), (5059, 936), (4616, -2769), (1016, 4284). Lead the turn around the corner (`COSTS` or `MOVED` in `tools/paris/clear_lanes.py`), or cut the corner back with a piece of roadway (`PLACES` in `across.py`).

- **A vehicle that was just asked for can be pushed aside** (seen once on 2026-12-31, and not again in some 70 more rounds). The test "every vehicle finds its place in Rue Pierre Sarrazin" (group `commands`) found the van of the PTT 0.9 m from where it was put, on its wheels, 25 ticks later.
  Not proven, but likely: a car of the traffic drove into it. `VehicleSpawner.before_player` only looks for what stands in the place, not for who is about to be there (`on_lane` keeps 4 m more clear). If it comes back, let the test name the cars around it and their speed first.

- **One of the two cars of the drive at dawn did not stand as it should** (seen once on 2026-12-31, and not again in 43 runs of the group `rendezvous`, nor in 800 rounds of letting the cars go at seven and fetching them again, nor in twenty minutes of traffic beside them). The cause is not known.
  The test "both stand on the road, and not on the street above" now names the car, its place and who drove beside it. If it comes back, start from there.

- **Houses that lie flat on the ground** (found on 2026-12-31 beside the Gare d'Austerlitz). Where a house of the survey was gone or being torn down when the laser scan was made, its walls have no height and its roof is a sheet of zinc on the ground: 2,231 of more than 100 m² have their gutter less than 1.5 m
  above the ground. The largest, in the game's x and z: (-6059, 2437), (-3986, 3981), (5003, -3028), (-231, -5240), (5585, -1903), (3053, -2709), (-4071, 4540). Some may be slabs over a car park, so look at the photos first. In `tools/paris/buildings.py` such a house could take the register's height, or that of its neighbours,
  as those do that the scan doesn't know at all. Before the Gare d'Austerlitz the game takes two of them away (`RailPlots.GONE`), because line 5 passes right above; others lie flat south of the viaduct there.

- **Straighten the white lines on the roads** (the owner's note of 2026-12-28).

## Wishes for later

- **The métro network, one can ride it** (the owner's wish, 2026-12-30: real rides, no jumps). Agreed in four steps:
  1. Trains on line 6 where it runs above the streets, seen and heard from there: done on 2026-12-30.
  2. Riding above ground: done on 2026-12-30, with the passengers. Left for later: at six stations there is no crosswalk from the strip in the middle of the boulevard, where the stairs end, so people come and go there below the viaduct, where nobody sees it (`RailStation.STREET`). And from a street far away one still sees the flat roofs that the bake put on the stations, until their chunk is loaded. A bake that leaves them out has to take `RailStation.in_the_way` out too.
  3. The rest of line 6: its tunnels and the stations below the ground. The entrances in the streets are there (`tools/paris/metro_entrances.txt`).
     Done on 2026-12-31: all fifteen stations below ground are open, and Bel-Air in its trench. They cost about 1 ms per frame while one is in them (measured the same day, in the README). The stairs of Picpus come from `ADDED` in `rails.py`: move that line to `metro_entrances.txt` with the next full bake.
     Simpler than it was: Kléber has two tracks instead of four, the Étoile two tracks with a platform each instead of a single one between two platforms, and Nation two platforms at the sides instead of an island.
     Behind both ends of the line the trains roll into a loop whose place is made up (`loops` in `rails.py`): nobody has published where those of 1984 ran.
  4. **The rest of the network: the next work in the queue** (the owner, 2026-12-31). 14 more lines with 308 stops on the map. In this order, each piece a pull request of its own:
     1. **All 15 lines worked out together: done on 2026-12-31** (`tools/paris/network.py`). 336 stations and 76 places where one line passes below another; no tunnel touches another, and 14 stations lie deeper than 20 m, most of them as in reality (Abbesses 32 m, Lamarck-Caulaincourt, Place des Fêtes, Buttes-Chaumont).
        `rails.py` takes the lines from there, one after the other. Lines that part (7 and 13) and those that go round one way (10 and 7bis) are pieces from fork to fork there, and `WAYS` says how a train runs over them.
        Invented for want of a source: who passes below whom, and the loops at the ends.
        For line 1: at Bastille its platforms lie in the open air above the end of the canal's basin (`AIR`), and Saint-Mandé lies outside the map, though the last station, Château de Vincennes, is on it again.
     2. **Stations by rule: done on 2026-12-31** (`tools/paris/stations.py`, plans in `station_plans.json`). It finds the way from the stairs in the street to the platforms by itself, clear of cellars, streets and other lines: 243 of the 302 stations that the other lines have below ground come out without a hand.
        The plans of line 6 went from the game's script into the same file. Each line's plans are added when it is built (`python stations.py 2`), because they must see those that are there already, and because some want a look first.
        Left for the lines they belong to:
        - Without any way in that fits, so by hand or through the hall of another line: Champs-Élysées–Clemenceau (1), Réaumur-Sébastopol (3), Denfert-Rochereau (4), Jussieu and Pont Marie (7), Jaurès (7bis), Madeleine (8), La Motte-Picquet and Michel-Ange–Molitor (10), Trinité (12).
        - Without stairs, because another line of the same name took them all: Nation (1), Montparnasse (12, 13), Pasteur and Sèvres-Babylone (12), Opéra (3), Louis Blanc (7), Invalides (8), Place des Fêtes (11), Gare de l'Est (4, 7), both Michel-Ange (9). They want a connection to that line's hall.
        - Without stairs in `metro_entrances.txt` within 190 m: Anatole France, Louise Michel, Pont de Levallois, Gallieni (3), Pelleport, Saint-Fargeau (3bis), Quatre Chemins, Riquet, Stalingrad, Château-Landon, Pierre Curie (7), Buttes-Chaumont (7bis), Charenton-Écoles,
          École Vétérinaire, Liberté (8), Franklin D. Roosevelt (9), Ségur, Vaneau (10), Mairie des Lilas (11), Corentin Celton, Mairie d'Issy, Lamarck-Caulaincourt, Saint-Georges, Volontaires (12), Mairie de Clichy, both Malakoffs (13), Château de Vincennes, Saint-Mandé, Les Sablons, Pont de Neuilly (1). Cluny (10) was shut in 1984: trains only passed through.
          Each needs a line in `ADDED` (`rails.py`), as Picpus has.
     3. **Line 2: done on 2026-12-31**, with the MF 67 as its train (seven lines ran it): 25 stations, four of them on the viaduct from Barbès to Jaurès, the two truss bridges over the railways, and the first connections one can walk through, to line 6 at the Étoile and at the Nation.
        Simpler than it was: Nation has two platforms at the sides instead of an island, Porte Dauphine one station instead of two halves on its loop, and at Barbès and La Chapelle the stairs lie where our boulevard has room. The old station Victor Hugo, which one saw from the train, is not there.
        Its viaduct and that of line 6 have their bowed girders now. Left for later: the frames of the windows at La Chapelle were violet, it seems, from some year between 1974 and 1984 on. The knocks of the rail joints are missing.
        The next bake of its sheets gets the viaduct at the right height (`metro.py` has the heights of today): then `RailLine.again` is empty and `RailDeck` only draws the walls of the cuttings and the bowed girders.
     4. **Line 5: done on 2026-12-31**: 20 stations, the gallery through the hall of the Gare d'Austerlitz, the viaduct over the Seine, Quai de la Rapée in its cutting, and the corridor to line 6 at the Place d'Italie.
        Simpler than it was: Place d'Italie has two platforms at the sides instead of an island, Porte de Pantin two tracks instead of three, and at the Gare de l'Est line 7 will have platforms of its own, though both shared one.
        `metro.py` had put 200 m of a second viaduct above the line's own in the Salpêtrière. The game takes it away (`RailLine.over`). A bake of those sheets with the `metro.py` of today leaves it out.
        Saint-Marcel has one of its two entrances: the stairs on the side of the Salpêtrière would end inside our vault, which lies higher than the real one because the line comes up right behind it (`RailPlots.LIDS`).
        Left for later: corridors to line 2 at Stalingrad and Jaurès, whose halls there lie below the viaduct and not in a plan of `stations.py`.
        Then the other lines of the MF 67: 3, 3bis, 7bis, 9 and 12.
     5. The MF 77 and its lines: 7, 8 and 13.
     6. The MP 59 with lines 1 and 4, and its older sister MP 55 with line 11.
     7. Line 10 with its articulated trains (MA 51).
     8. What is left of the connections: corridors between the stations of different lines, piece by piece as both sides are there.
     What is known about 1984, with the sources, is in the research folder, `Metro/` (`Notes.md`, and `Trains of the other lines.md` for who ran where). The RER is not among them: it belongs to the railway below.
     - **To measure**: frame times on the Windows PC since the corridors stay there while one rides (#26). Not worth a run of its own: the change costs a worker 30 ms a piece and the main thread 1.4 ms at most (on the Mac). Measure it together with line 2, because that one must be measured anyway: a ride through Nation, the walk down at Denfert, the platform of Barbès, and a ride from there over the bridges to Jaurès.
- **The railway, with its main stations and trains** (the owner's wish, 2026-12-30). Build Montparnasse, Saint-Lazare, the Nord, the Est, Austerlitz and the Gare de Lyon whole, with halls, platforms and signs, and let trains run that vanish beyond the edge of the map.
  - What is there: fronts and roofs of the stations (docs/LANDMARKS.md), the tracks and yards from the survey (`bake.station_tracks`), bridges over and under them (`overpasses.py`), and the tools of the métro: `RailLine` takes a line that keeps left and ends at the edge of the map (`side` in `rails.py`).
  - What is new: tracks that part and join, so a timetable for a whole station and not for one line; trains of 1984 with locomotives and carriages (BB 16500 and 25500 with their stainless steel suburban trains, Corail, the first orange TGV from the Gare de Lyon since 1981); how a train goes into the holodeck at the edge.
  - Start with one station and the line it belongs to.

- **The woman at the end of the drive at dawn, dressed as in the film** (the owner's wish, 2026-12-30). There she is blonde with long hair, in a pale ruffled top that leaves the shoulders bare and a pale yellow pleated skirt below the knee. In the game (`Sweetheart`) she is the `woman_skirt` of the crowd with its
  second look: a striped blouse in a pale beige, a brown skirt, blond hair. See the film from 8:11 to 8:20 in the research folder, `Rendez-vous/`, and the notes beside it.
  - The first step is small: colours of her own for the skirt and the blouse, for her alone and not in the crowd's list (`Wardrobe.LOOKS`). The stripes stay.
  - The right top, the pleats and the long hair need a model of her own from `tools/blender/person.py`. Look at `tests/embrace.gd` afterwards: the arms are bent by hand around these two bodies.
