# Fixes

- **Turns that clip the corner of a sidewalk** (measured on 2026-12-31, with a car's three tracks along every ordinary lane and turn). At 32 places one side climbs a step of more than 22 cm (up to 39), most of them on turns. The highest, in the game's x and z:
  (-4888, -5024) 39 cm, (-3243, -4225), (712, -3382), (-4876, -2589), (4716, -4503), (-1515, 3795), (5059, 936), (4616, -2769), (1016, 4284). Lead the turn around the corner (`COSTS` or `MOVED` in `tools/paris/clear_lanes.py`), or cut the corner back with a piece of roadway (`PLACES` in `across.py`).

- **A vehicle that was just asked for can be pushed aside** (seen once on 2026-12-31, and not again in some 70 more rounds). The test "every vehicle finds its place in Rue Pierre Sarrazin" (group `commands`) found the van of the PTT 0.9 m from where it was put, on its wheels, 25 ticks later.
  Not proven, but likely: a car of the traffic drove into it. `VehicleSpawner.before_player` only looks for what stands in the place, not for who is about to be there (`on_lane` keeps 4 m more clear). If it comes back, let the test name the cars around it and their speed first.

- **The islands of today's bus lanes stand in the boulevards** (found on 2026-12-31): strips of granite some 40 cm wide and 10 to 30 m long, for example in the Boulevard des Invalides (-2301, 480) and the Avenue du Général Leclerc (-934, 2098). Nobody had them in 1984, when a bus lane was a painted line.
  Parked cars stand halfway on some of them, and a few lanes lead over larger islands. Take them out in `ground.py` with the next full bake on the Mac (a rule for thin islands within a roadway would do), then `straight.py` finds more room by itself.

- **Two cars stand in each other in Rue des Écoles** (108, 449), in one run of three (found on 2026-12-31, before and after the white lines were straightened): one comes along the street, the other one out of the side street, and both go on into the same lane, which has room for one car before the next light.
  The game knows that these two ways cross, and nobody drives past a red light there. `tests/flow.gd --at=106,107` shows it.

- **Traffic jams around the Avenue Watteau in Nogent** (junctions at (9201, 2433), (9428, 2179) and (9486, 2411), with lanes of 1.6 to 7 m between them) and at the Place du Pont de Billancourt (-7170, 3190) (measured on 2027-01-01). From (9300, 2200) 3.8% of the cars waited for more than 30 s before the white lines were straightened
  (six runs) and 6.2% after (seven runs); at Billancourt it was 7.2 and 6.6%. Chance alone makes such a difference in about one case of three. Nothing was found in the lanes, the lights or the right of way there. Start with `tests/flow.gd --where --at=9300,2200`, eight runs or more.

- **A hole beside a lane of the Avenue du Tremblay** (8721, 3235), 3 m deep: the gap between the two decks of the road below. The lane was moved away from it (`MOVED` in `clear_lanes.py`), but one can drive into it. A deck or a parapet belongs there.

- **One of the two cars of the drive at dawn did not stand as it should** (seen once on 2026-12-31, and not again in 43 runs of the group `rendezvous`, nor in 800 rounds of letting the cars go at seven and fetching them again, nor in twenty minutes of traffic beside them). The cause is not known.
  The test "both stand on the road, and not on the street above" now names the car, its place and who drove beside it. If it comes back, start from there.

- **Houses that lie flat on the ground** (found on 2026-12-31 beside the Gare d'Austerlitz). Where a house of the survey was gone or being torn down when the laser scan was made, its walls have no height and its roof is a sheet of zinc on the ground: 2,231 of more than 100 m² have their gutter less than 1.5 m
  above the ground. The largest, in the game's x and z: (-6059, 2437), (-3986, 3981), (5003, -3028), (-231, -5240), (5585, -1903), (3053, -2709), (-4071, 4540). Some may be slabs over a car park, so look at the photos first. In `tools/paris/buildings.py` such a house could take the register's height, or that of its neighbours,
  as those do that the scan doesn't know at all. Before the Gare d'Austerlitz the game takes two of them away (`RailPlots.GONE`), because line 5 passes right above; others lie flat south of the viaduct there.

- **Brown shade on the low quays** (found on 2027-01-01 below the Pont de Grenelle). The light knows one height of the street per metre, and along the river that is often the street above and not the low quay. Whatever lies more than 3 m below it counts as covered (`city_covered` in `city_light.gdshaderinc`),
  so shade down there is lit like the inside of a tunnel: 34 hectares in 435 places, a few of them real tunnels. A wall that stands along the edge of such a place gets brown and grey stripes, as at the foot of the Île aux Cygnes on both sides. The largest, in the game's x and z: (6282, 4238), (-2894, -971), (-2889, -1102), (-8343, 420), (-4891, 658), (6210, 4118), (-5350, 1237), (-4102, -334), (-2229, -984), (-1793, -879).
  Only the Île aux Cygnes beside the Statue of Liberty is mended: `DAYLIGHT` in `tools/paris/ground.py` gives the light the quay's own height there, and `light` in `again.py` does the same for the finished map. For all of them a rule is better than a table: low ground with nothing above it. It changes most sheets along the river, so most of the map has to be uploaded again.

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
        `rails.py` takes the lines from there, one after the other. Lines that part (7 and 13) and those that go round one way (10) are pieces from fork to fork there, and `WAYS` says how a train runs over them. The ring of 7bis runs already (`RINGS`).
        Invented for want of a source: who passes below whom, and the loops at the ends.
        For line 1: at Bastille its platforms lie in the open air above the end of the canal's basin (`AIR`), and Saint-Mandé lies outside the map, though the last station, Château de Vincennes, is on it again.
     2. **Stations by rule: done on 2026-12-31** (`tools/paris/stations.py`, plans in `station_plans.json`). It finds the way from the stairs in the street to the platforms by itself, clear of cellars, streets and other lines: 243 of the 302 stations that the other lines have below ground come out without a hand.
        The plans of line 6 went from the game's script into the same file. Each line's plans are added when it is built (`python stations.py 2`), because they must see those that are there already, and because some want a look first.
        Left for the lines they belong to:
        - Without any way in that fits, so by hand or through the hall of another line: Champs-Élysées–Clemenceau (1), Denfert-Rochereau (4), Réaumur-Sébastopol (4: line 3 has the stairs now), La Motte-Picquet and Michel-Ange–Molitor (10).
        - Without stairs, because another line of the same name took them all: Nation (1), Gare de l'Est (4), both Michel-Ange (10: line 9 has the stairs now). They want a connection to that line's hall (`python stations.py --through 8 3 --at Opéra`).
        - Without stairs in `metro_entrances.txt` within 190 m: Ségur, Vaneau (10), Château de Vincennes, Saint-Mandé, Les Sablons, Pont de Neuilly (1). Cluny (10) was shut in 1984: trains only passed through.
          Each needs a line in `ADDED` (`rails.py`), as Picpus has.
     3. **Line 2: done on 2026-12-31**, with the MF 67 as its train (seven lines ran it): 25 stations, four of them on the viaduct from Barbès to Jaurès, the two truss bridges over the railways, and the first connections one can walk through, to line 6 at the Étoile and at the Nation.
        Simpler than it was: Nation has two platforms at the sides instead of an island, Porte Dauphine one station instead of two halves on its loop, and at Barbès and La Chapelle the stairs lie where our boulevard has room. The old station Victor Hugo, which one saw from the train, is not there.
        Its viaduct and that of line 6 have their bowed girders now. Left for later: the frames of the windows at La Chapelle were violet, it seems, from some year between 1974 and 1984 on. The knocks of the rail joints are missing.
        The next bake of its sheets gets the viaduct at the right height (`metro.py` has the heights of today): then `RailLine.again` is empty and `RailDeck` only draws the walls of the cuttings and the bowed girders.
     4. **Line 5: done on 2026-12-31**: 20 stations, the gallery through the hall of the Gare d'Austerlitz, the viaduct over the Seine, Quai de la Rapée in its cutting, and the corridor to line 6 at the Place d'Italie.
        Simpler than it was: Place d'Italie has two platforms at the sides instead of an island, Porte de Pantin two tracks instead of three, and at the Gare de l'Est line 7 has platforms of its own, though both shared one.
        `metro.py` had put 200 m of a second viaduct above the line's own in the Salpêtrière. The game takes it away (`RailLine.over`). A bake of those sheets with the `metro.py` of today leaves it out.
        Saint-Marcel has one of its two entrances: the stairs on the side of the Salpêtrière would end inside our vault, which lies higher than the real one because the line comes up right behind it (`RailPlots.LIDS`).
        Left for later: corridors to line 2 at Stalingrad and Jaurès, whose halls there lie below the viaduct and not in a plan of `stations.py`.
        **Line 3: done on 2026-12-31**: 25 stations, all below the ground, with corridors to line 2 at Villiers and Père Lachaise and to line 5 at République.
        Simpler than it was: Porte de Champerret has one station instead of two halves with an island each, Gallieni two tracks and platforms at the sides instead of four and two islands, Gambetta is as long as the others (it was joined with Martin Nadaud in 1969, 196 m in all), and Villiers is no higher than usual.
        The platforms of Anatole France, Porte de Bagnolet and Gallieni were 105 m long, ours are 76.
        **Line 3bis: done on 2026-12-31**, with trains of three cars (`long` of a `Way` says how many) and the two station houses of Charles Plumet (`tools/paris/plumet.py`), which a bake could draw as landmarks one day.
        Simpler than it was: Gambetta has platforms at the sides instead of an island, and the lifts of Pelleport and Saint-Fargeau don't run.
        **Lines 9 and 12: done on 2026-12-31**: 31 and 28 stations, all below the ground, line 12 in what is left to see of the Nord-Sud company. Ten stairs that the list of entrances lacks are lines in `ADDED`.
        Simpler than it was: Porte de Saint-Cloud has two tracks instead of four, and Porte de la Chapelle a platform at each side instead of one in the middle, and at Lamarck-Caulaincourt and Abbesses one takes the stairs, because no lift runs.
        No way from line 9 to line 2 at the Nation or to line 3 at République was found: one gets there through the halls of the lines between them. The third stairs at Montparnasse, by the Rue du Départ, wait for line 4 (650460.20;6860610.80;154.3;2.30;5.60): the plan of line 12 ran into them.
        **Line 7bis: done on 2026-12-31**, with trains of four cars: 8 stations, and the ring behind Botzaris that trains go around one way only (`RailLine.ring`). Line 10 needs the same at Auteuil.
        Simpler than it was: Louis Blanc, Place des Fêtes and Pré-Saint-Gervais have platforms at the sides instead of an island, Danube the same instead of one along the wall in the middle, and the lifts of Buttes-Chaumont don't run.
        Left for later: corridors at Jaurès to lines 2 and 5, (at Louis Blanc one gets to line 7 through the hall). The track of the shuttle from Pré-Saint-Gervais to the Porte des Lilas, without trains since 1939, is not there.
     5. The MF 77 and its lines: 7, 8 and 13.
        **The train and line 8: done on 2027-01-01**: 32 stations, and the bridge of 1970 over the Marne (`RailMarne`). `overpasses.py` still bakes a plain deck there, up to 1.8 m too high, and the game takes it away: a bake could leave it out one day, and `RailMarne.gone` with it.
        Simpler than it was: Lourmel, Balard and Maisons-Alfort have two tracks instead of three, Porte de Charenton two instead of four, and from Richelieu-Drouot to Strasbourg-Saint-Denis there is no wall between the tracks: lines 8 and 9 share a double tunnel there, one beside or above the other, ours lie apart.
        No way was found from line 8 to line 3 at République, to line 5 at the Bastille, and to line 9 at Rue Montmartre, Bonne Nouvelle and Strasbourg-Saint-Denis. The line ends at the edge of the map, two stations before the end of 1984 (Créteil-Préfecture): behind Maisons-Alfort its loop is made up.
        **Line 7: done on 2027-01-01**: 31 stations, and the fork behind Maison Blanche, from where every second train goes to the Kremlin-Bicêtre beyond the map (`RailLine.limb`).
        Simpler than it was: Porte de la Villette and Château-Landon have two platforms with a wall in between instead of two halves apart, Porte d'Ivry two tracks instead of three, and at the Gare de l'Est and at Louis Blanc it has platforms of its own, though it shared them with lines 5 and 7bis.
        No corridor yet to line 7bis and 5 from platform to platform: one walks through the hall of those lines there anyway.
        **Line 13: done on 2027-01-01**: 22 stations, the bank beside the railway at Malakoff with its five bridges (`RailBank`), the station on it (`RailMalakoff`), and the trains that come from behind the edge of the map (`RailLine.edge`).
        Simpler than it was: Liège and the Invalides have one station instead of two halves, La Fourche one level instead of two, and the platforms of the Invalides wear a guess: nobody says which colour Andreu and Motte gave them.
        Missing: the ceramic pictures of Liège (1982), the copies of Rodin's statues at Varenne, and the lift and the second way in at Mairie de Clichy. The stairs there and at Plateau de Vanves are lines in `ADDED`. The real way into that one is a square house above it, which the map has as an ordinary one: ours are in the sidewalk before it.
        No way was found to line 2 at the Place de Clichy, and none straight to line 3 at Saint-Lazare: one goes through the hall of line 12. Duroc waits for line 10.
        The next bake of its sheets could leave out the railway's gravel and the plain decks along the bank (`RailBank.gone`, `RailBank.cut`).
     6. The MP 59 with lines 1 and 4, and its older sister MP 55 with line 11.
        **The trains and line 11: done on 2027-01-01** (`tools/blender/mp59.py` builds both): 13 stations, all below the ground.
        Simpler than it was: Châtelet and Porte des Lilas have two tracks instead of three, and the platforms of Mairie des Lilas are as wide as elsewhere. Nobody says what Arts et Métiers, Goncourt, Rambuteau and the Place des Fêtes looked like before they were changed later: they have the tiles of their neighbours.
        The stairs at Mairie des Lilas are a line in `ADDED`, 12 m from where the photo of today has them: the station lies so close below the street that no corridor fits over its vault. Its second stairs, on the island before the Rue du Garde-Chasse, are missing for the same reason.
        No way was found to line 1 at the Hôtel de Ville: the hall of line 11 is walled in by its own corridors. It needs another plan (`--again`), and the groups `under_11` and `under_1` after that.
        **Line 4: done on 2027-01-01**: 26 stations, all below the ground, with platforms of 92 m for trains of six cars (`LONGER` in `stations.py`, `RailLine.half`).
        Simpler than it was: the Porte d'Orléans has two tracks instead of three, with platforms at the sides instead of islands with columns. The tall round shafts of steel with the stairs at both ends of Cité and Saint-Michel, the high hall at the end of the Gare du Nord and the lifts are missing.
        Nobody says which colour Andreu and Motte gave the Gare du Nord (ours is orange), or what colour the seats had at the stations with white tiles. Two photos of 2009 on Wikimedia Commons show the first ("Metro de Paris - Ligne 4 - Gare du Nord 01.jpg").
        At Denfert-Rochereau the corridor to line 6 is 164 m long, because only the far end of the station has room for a hall. At Strasbourg-Saint-Denis the plan uses stairs that `stations.py` by itself would give to line 9: `--again` there loses them.
        No way was found to line 10 at Odéon yet, because that line doesn't run.
        **Line 1: done on 2027-01-01**: 23 stations, with Bastille in the open over the canal (`RailBastille`).
        Simpler than it was: Porte Maillot and Porte de Vincennes are one station instead of two halves, and the platform at Vincennes from which the trains left was white with red lamps. Nobody says what the Étoile, Champs-Élysées-Clemenceau, the Gare de Lyon, Reuilly-Diderot and the Nation looked like: they have white tiles.
        The stairs of the five stations beyond the city's border are lines in `ADDED`. Only those of Vincennes stand where they really are; the others are in the sidewalk beside them.
        At the Bastille one changes to lines 5 and 8 through the street. In truth all three meet in a hall below the Place, where a part of the fortress stands.
     7. Line 10 with its articulated trains (MA 51).
     8. What is left of the connections: corridors between the stations of different lines, piece by piece as both sides are there.
     9. Line 9 to its real ends. It stops at the Porte de Saint-Cloud and the Porte de Montreuil, because `network.py` lays out the lines on the smaller map of before (`extent.METRO`). Marcel Sembat, Billancourt, Pont de Sèvres, Robespierre, Croix de Chavaux and Mairie de Montreuil are on the larger one.
        All six need lines in `ADDED` for their stairs, as those of line 1 beyond the city's border.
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
