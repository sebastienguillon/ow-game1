# OW Game 1

An open-world sandbox prototype set in Paris in 1984. Explore the city at street level, on foot or by car, from the
Eiffel Tower to Père-Lachaise and from Montmartre to the Porte de Versailles. The game combines arcade driving with busy traffic, crowds on the sidewalks and a day/night
cycle. Built with Godot 4.8 (GDScript, Jolt physics).

![Quai Saint-Michel](docs/screenshots/05-paris.jpg)

Climb through [Square Willette](docs/screenshots/37-square-willette.jpg) to [Sacré-Cœur](docs/screenshots/33-sacre-coeur.jpg),
walk past the windmills of [Place Blanche](docs/screenshots/34-place-blanche.jpg) and [Rue Lepic](docs/screenshots/35-le-radet.jpg),
or drive under [Métro line 2 at Barbès](docs/screenshots/36-barbes.jpg).

In the east, circle the column at the [Bastille](docs/screenshots/38-bastille.jpg), pass the clock tower of the [Gare de Lyon](docs/screenshots/39-gare-de-lyon.jpg)
and the [Rotonde de la Villette](docs/screenshots/40-rotonde.jpg), cross the [lift bridge of Rue de Crimée](docs/screenshots/41-crimee.jpg) and walk through the
[Buttes-Chaumont](docs/screenshots/42-buttes-chaumont.jpg) and [Père-Lachaise](docs/screenshots/43-pere-lachaise.jpg).

In the south, meet the lion of [Place Denfert-Rochereau](docs/screenshots/44-denfert-rochereau.jpg), walk through the court of the [Salpêtrière](docs/screenshots/45-salpetriere.jpg)
and between the [wine warehouses of Bercy](docs/screenshots/46-bercy.jpg), follow [Métro line 6](docs/screenshots/47-metro-line-6.jpg) down Boulevard Vincent-Auriol and look over
the [Pont National](docs/screenshots/48-pont-national.jpg), the [railway yards of Austerlitz and Tolbiac](docs/screenshots/49-tolbiac.jpg) and the
[Palais omnisports](docs/screenshots/50-palais-omnisports.jpg).

In the north, visit the [Palais Garnier](docs/screenshots/29-palais-garnier.jpg),
[Parc Monceau](docs/screenshots/30-parc-monceau.jpg), [Gare du Nord](docs/screenshots/31-gare-du-nord.jpg)
and [Gare de l’Est](docs/screenshots/32-gare-de-l-est.jpg).

On the Left Bank, see [Place du Panthéon](docs/screenshots/25-pantheon.jpg), [the Jardin du Luxembourg](docs/screenshots/26-luxembourg.jpg),
[Montparnasse](docs/screenshots/27-montparnasse.jpg) and [the Jardin des Plantes](docs/screenshots/28-jardin-des-plantes.jpg).

More pictures include [Place de la République](docs/screenshots/22-republique.jpg), [Place des Vosges](docs/screenshots/23-place-des-vosges.jpg),
[the Eiffel Tower](docs/screenshots/18-eiffel-tower.jpg), [the Arc de Triomphe](docs/screenshots/19-arc-de-triomphe.jpg),
[the Pont Alexandre III](docs/screenshots/20-pont-alexandre.jpg), [the Place de la Concorde](docs/screenshots/21-concorde.jpg), [the Louvre](docs/screenshots/13-louvre.jpg), [its square court](docs/screenshots/14-square-court.jpg), [the Institut](docs/screenshots/15-institut.jpg), [the columns of the Palais-Royal](docs/screenshots/16-palais-royal.jpg), [Saint-Sulpice](docs/screenshots/17-saint-sulpice.jpg), [Notre-Dame](docs/screenshots/06-notre-dame.jpg), [Rue Saint-Jacques at night](docs/screenshots/07-paris-night.jpg),
[from above](docs/screenshots/08-paris-from-above.jpg), [a terrace](docs/screenshots/10-terrace.jpg),
[a terrace at night](docs/screenshots/11-terrace-night.jpg), [a park](docs/screenshots/12-park.jpg),
[the small French four-door](docs/screenshots/09-rolltop.jpg).

## Run it

Double-click `play.cmd` in Explorer. Both `play.cmd` and `demo.cmd` check for missing or changed vehicle models and Paris street signs, then import them if needed.
To add options, open a terminal in this folder and type `.\play.cmd`
(PowerShell doesn't find it without the `.\`). From any other folder, use the full path.

| | |
|---|---|
| `play.cmd` | Play with the Venetian Red Ford Fiesta Mk1 |
| `.\play.cmd -- --car=peugeot504` | Start with the Blanc Alaska Peugeot 504 GL |
| `.\play.cmd -- --car=gs` | Start with the Blanc Meije Citroën GS 1220 Club |
| `.\play.cmd -- --car=solara` | Start with the Bleu Ming Talbot Solara |
| `.\play.cmd -- --city=invented` | Play in the invented city (see below) |
| `demo.cmd` | Attract mode: the AI drives your car around |
| `editor.cmd` | Open the project in the Godot editor |
| `run_tests.cmd` | Headless tests, about 2.5 minutes; waits if another worktree is running them |
| `bench.cmd` | Frame-time benchmark in a real window |

Godot sits in `tools/godot/`, so nothing needs installing. It is too big for git, though: in a fresh clone, download
Godot 4.8 (standard, Windows 64-bit) from godotengine.org, put `Godot_v4.8-stable_win64.exe` and
`Godot_v4.8-stable_win64_console.exe` in `tools/godot/`, and run `editor.cmd` once so that Godot indexes the project.

Loading takes about 10 seconds. The very first launch can freeze for a few seconds more, while the graphics driver
compiles the shaders.

Use `.\play.cmd -- --car=w123` to choose a starter. The Fiesta remains the default.
These vehicles also appear in traffic and parked at the curb.

| Vehicle | Starter option |
|---|---|
| Mercedes-Benz W123 230 E | `--car=w123` |
| Peugeot J7 panel van | `--car=j7` |
| Renault 5 TL (three doors) | `--car=renault5` |
| Renault 9 GTL | `--car=renault9` |
| Renault 11 GTL | `--car=renault11` |
| Saab 99 GL | `--car=saab99` |
| Volkswagen Golf Mk I CL | `--car=golf1` |
| Renault 5 Lauréate TL (five doors) | `--car=laureate` |
| BMW 320 (E21) | `--car=e21` |
| Ferrari 308 GTS Quattrovalvole | `--car=targa` |
| Citroën BX 14 RE | `--car=bx` |
| Fiat 500 L | `--car=cinquecento` |
| Aston Martin V8 Vantage | `--car=v8gt` |
| Peugeot 205 GL | `--car=hatch205` |
| Peugeot 504 GL | `--car=peugeot504` |

Each car has a script named after its starter option. Run it with Blender to build the model again, for example
`blender --background --python tools/blender/golf1.py -- assets/vehicles`. Both Renault 5s come from
`tools/blender/r5.py`: run that one for the three-door and `laureate.py` for the five-door. Run the Godot editor once
afterwards to import all three detail levels. The bodies are built with the tools in `tools/blender/coachwork.py` and
`tools/blender/family.py`, except that of the 504, which has its own. The GTS and Vantage are rare in traffic.

### Vehicle paint colours

When adding a car, follow the [paint rules](docs/VEHICLE_COLORS.md) and find its entry in the
[vehicle index and per-model paint tables](docs/VEHICLE_PALETTES.md). These cover future vehicles too,
including all the models whose photographs are kept outside Git.

The starter car, moving traffic and parked cars use per-model palettes from
[`docs/vehicle_colors.txt`](docs/vehicle_colors.txt). The catalogue records paint names, available codes,
evidence dates through December 1984 and numbered sources. Each photo sheet covers the wider model range.
Only shades marked **In game** are selected for the modelled version. A restriction on a paint row excludes
it from the game. Fixed fleet liveries are kept separate, including the fictional yellow taxi.
The rolltop, coupé and landau borrow period palettes from the 2CV, Renault 15/17 and Lincoln respectively.

Open `Vehicles/Color-palettes.html` to search by vehicle, paint name, code or hex value. For a particular
starter shade, use `.\play.cmd -- --car=gs --paint=90bca8` or `.\play.cmd -- --car=gs "--paint=Vert Argenté"`.
Use hex to distinguish shades with the same name. Unlisted colours fall back to the first eligible paint.
The sRGB values are visual estimates. Each vehicle renders one body colour. Finish and accent information
on the sheets is for reference.

After editing the catalogue, run `python tools/vehicle_colors.py` to rebuild the Godot constants.
When the local, Git-ignored photo collection is present, this also updates the searchable index and
each model's `colors.html` and `colors.json`. Read-only folders use model-named files in `Vehicles/_Color palettes`.
Run `python tools/vehicle_colors.py --check` to detect missing or stale outputs without writing.

More options (after `--`): `--cars=N` and `--peds=N` (default 120 and 400), `--at=X,Z` (start there, in meters),
`--gps=X,Z` (or a Paris landmark name such as `--gps="Tour Eiffel"`), `--hour=21`. The full list is at the top of `scripts/game.gd`.

## The map: Paris, 1984

The playable city covers **8 × 7.2 km** (57.6 km², more than half of Paris). From Notre-Dame you can cross the Île Saint-Louis, drive east through
the Marais and pass under both pavilions of Place des Vosges. Farther north, the streets around the monument at République
lead to the bridges and locks of the Canal Saint-Martin. The Trocadéro and the Étoile mark the west of the map.
On the Left Bank, climb Rue Soufflot to the Panthéon, walk south through the Jardin du Luxembourg towards the
Observatoire, or follow Boulevard du Montparnasse west towards the tower. Pont d'Austerlitz crosses the Seine
beside the Jardin des Plantes.

Head north from the Louvre along Avenue de l’Opéra to the Palais Garnier, and on to the two courts of Gare Saint-Lazare. Farther west, the gates beside the
Rotonde de Chartres lead into Parc Monceau. Follow the boulevards east through Pigalle to Gare du Nord and
Gare de l’Est, cross the railway tracks on Rue La Fayette and head for Pont Eugène-Varlin on the Canal Saint-Martin.

From Place de Clichy, head past the red windmill at Place Blanche and follow Rue Lepic uphill to Le Radet.
For the view over Paris, climb the steps of Square Willette or Rue Foyatier beside it to the arches of Sacré-Cœur. To the east, the elevated
Métro follows Boulevard de la Chapelle above the railway yards. To the west, the paths of Square des Batignolles
wind around a pond beside the tracks.

In the east, traffic circles the Colonne de Juillet at the Bastille, where the old station of the line to Vincennes still stands and
the opera does not. Its disused viaduct runs along Avenue Daumesnil, past the clock tower of the Gare de Lyon. The Canal Saint-Martin comes
out of its tunnel at République and climbs from lock to lock to the Rotonde at La Villette, where Métro line 2 passes above it. Uphill
from there lie the Buttes-Chaumont, with a temple on a rock in the lake and two bridges that lead to it, and Belleville. The western half
of the Père-Lachaise cemetery closes the map.

In the south, Avenue Denfert-Rochereau leads past the Observatoire to the lion on Place Denfert-Rochereau and on to the church at Alésia. Métro line 6 crosses
the Left Bank there: on its viaduct from Bir-Hakeim to Pasteur, in cuttings and on arches from Saint-Jacques to Corvisart, and again up to the Pont de Bercy.
East of Place d'Italie, Rue de Tolbiac crosses the yards of the Gare d'Austerlitz and the Seine. On the other bank stand the wine warehouses of Bercy, under
their plane trees, and the sports hall that opened in February 1984. In the west the map ends at the exhibition halls of the Porte de Versailles.

Press **M** on foot or while driving to pause and open the [city map](docs/screenshots/24-city-map.jpg).
North stays at the top. The yellow arrow shows your position and heading, and the blue dot marks your parked car.
Click any point or landmark (or press **Enter** at the map center) to set a GPS destination; right-click, click the
active pin again, or press **Backspace** / **Delete** to clear it. Routes follow Paris one-way streets, roundabouts
and legal turns (and right-hand grid streets in the invented city), draw on both the city map and the minimap, show
turn-by-turn prompts above the minimap, and reroute automatically off-course.
Scroll to zoom at the pointer or press **+** and **−** to zoom around your position. Drag or use the arrow keys
to pan. **Home** shows the whole city again. Press **M** or **Esc** to resume.

Start at any of these places with `godot --path . -- --at=X,Z` or `.\play.cmd -- --at=X,Z` on Windows.

| | |
|---|---|
| Notre-Dame | `--at=106,107` (the default) |
| Eiffel Tower | `--at=-3830,-525` |
| Arc de Triomphe | `--at=-3650,-2150` |
| Place de la Concorde | `--at=-1870,-1240` |
| Invalides | `--at=-2440,-560` |
| The Louvre's square court | `--at=-520,-660` |
| Place des Vosges | `--at=1443,-103 --yaw=165` |
| Place de la République | `--at=1301,-1396 --yaw=-35` |
| Canal Saint-Martin | `--at=1452,-1820 --yaw=-37` |
| Rue Soufflot, facing the Panthéon | `--at=-120,873 --yaw=-109` |
| Jardin du Luxembourg | `--at=-650,899 --yaw=3` |
| Tour Montparnasse | `--at=-1790,1240 --yaw=-166` |
| Jardin des Plantes | `--at=1194,1211 --yaw=110` |
| Palais Garnier | `--at=-972,-1739 --yaw=11` |
| Gare Saint-Lazare | `--at=-1552,-2378 --yaw=10` |
| Parc Monceau | `--at=-2666,-2856 --yaw=8` |
| Place Pigalle | `--at=-610,-3086 --yaw=-20` |
| Gare du Nord | `--at=676,-2821 --yaw=-18` |
| Gare de l’Est | `--at=931,-2432 --yaw=-22` |
| Place Blanche | `--at=-971,-3282 --yaw=-9` |
| Le Radet | `--at=-593,-3652 --yaw=44` |
| Square Willette | `--at=-146,-3329 --yaw=6` |
| Rue Foyatier | `--at=-216,-3357 --yaw=4` |
| Sacré-Cœur | `--at=-172,-3528 --yaw=4` |
| Boulevard de la Chapelle | `--at=435,-3255 --yaw=-96` |
| Place de la Bastille | `--at=1624,195 --yaw=-66` |
| Gare de Lyon | `--at=1860,1037 --yaw=-125` |
| Avenue Daumesnil, beside the viaduct | `--at=2259,936 --yaw=-51` |
| Place du Colonel-Fabien | `--at=1946,-2623 --yaw=126` |
| Métro Jaurès and the Rotonde de la Villette | `--at=1848,-3087 --yaw=30` |
| The lift bridge of Rue de Crimée | `--at=2520,-3718 --yaw=32` |
| Buttes-Chaumont | `--at=2733,-2702 --yaw=4` |
| Belleville | `--at=3218,-2183 --yaw=4` |
| Notre-Dame-de-la-Croix | `--at=2857,-1470 --yaw=-68` |
| Père-Lachaise | `--at=3165,-588 --yaw=-71` |
| The Observatoire | `--at=-760,1979 --yaw=-96` |
| Place Denfert-Rochereau | `--at=-1021,2242 --yaw=-58` |
| Saint-Pierre de Montrouge, at Alésia | `--at=-1381,2909 --yaw=12` |
| Place d’Italie | `--at=603,2333 --yaw=177` |
| Sainte-Anne de la Butte-aux-Cailles | `--at=241,3116 --yaw=-122` |
| The chapel of the Salpêtrière | `--at=1439,1701 --yaw=107` |
| Avenue Edison | `--at=900,2703 --yaw=116` |
| Notre-Dame de la Gare | `--at=1681,2788 --yaw=58` |
| Rue de Tolbiac, above the railway yards | `--at=2227,2678 --yaw=-53` |
| Palais omnisports de Bercy | `--at=2313,1714 --yaw=-133` |
| The wine warehouses of Bercy | `--at=2766,2355 --yaw=-116` |
| Notre-Dame de Bercy | `--at=3012,2003 --yaw=-153` |
| Pont National | `--at=3069,2938 --yaw=108` |
| Saint-Lambert de Vaugirard | `--at=-3498,1665 --yaw=7` |
| The horse market in Rue Brancion | `--at=-3199,2557 --yaw=104` |
| Porte de Versailles | `--at=-4197,2428 --yaw=-12` |

- **Streets and buildings** follow modern public surveys of Paris, including the curbs, bridges, hills, trees and building
  outlines. The game approximates 1984 with period street names and changes to selected routes. A straight road leads
  through the Louvre, and at République traffic circles the statue and the two gardens.
- The railway yards and elevated Métro are scenery. Cars and pedestrians can cross the yards on the road bridges. Three other crossings,
  Rue de Bellefond at Rue Pierre Semard, Rue du Rocher at Rue de Madrid and Rue Arthur Rozier at Rue de Crimée, meet at a single level in the game.
- The east shows what stood there in 1984 as far as the surveys allow. The opera, the finance ministry at Bercy and the gardens laid out since
  are gone. What stood there before is in none of the surveys, so most of those blocks are open yards.
- In the south, the wine warehouses of Bercy and the goods yards of Austerlitz and Tolbiac are back. They were torn down later and are in no survey, so
  their sheds and tracks are invented on the ground they covered. The streets and towers built over the yards since are gone, and so is the park of Bercy.
  The Pont de Bercy has its width of today.
- Street plates carry the names of 1984. Streets that opened or got their name later have no plate.
- **Outdoor stairs** are where the city's survey has them, step by step, from Montmartre to the slopes of Passy. In the parks, which the survey
  leaves out, and where it has gaps, they follow the footpaths that are marked as stairs.
- The parks follow the survey's footpaths. Hand-drawn lawns, flower beds and pools fill the space between them,
  from the Champ de Mars to Square Louis XIII and the long formal garden at the Jardin des Plantes.
- About 6,200 cafés have a terrace where the sidewalk leaves enough room for people to pass.
  The terraces can seat over 72,000 guests. They fill up in the morning and empty after midnight.
- **Modelled one by one**: Notre-Dame with the spire and the lead roof it had in 1984, the Eiffel Tower, the Arc de Triomphe, the obelisk
  and the fountains of Place de la Concorde, the Madeleine, the dome of the Invalides, the front of the Palais Bourbon, the pylons of the Pont
  Alexandre III with their winged horses, the column of Place Vendôme, the Louvre with its courts and the triumphal arch before it, the Institut, the Luxembourg, the Palais-Royal with its arcades, the round corn exchange, the city hall, the town hall by the Louvre, the
  towers of the Conciergerie, Tour Saint-Jacques, the Panthéon, Tour Montparnasse, the fountain of Place Saint-Sulpice, the Monument à la République,
  the two entrance pavilions of Place des Vosges, the arch over Rue de Bretonvilliers, the Palais Garnier, Gare Saint-Lazare, Gare du Nord, Gare de l’Est,
  the Rotonde de Chartres and the Naumachie in Parc Monceau, two Montmartre windmills, the bridges with their arches, the Colonne de Juillet, the old station of the Bastille and its
  viaduct, the Gare de Lyon, the Observatoire, the lion and the two pavilions of Place Denfert-Rochereau, the sports hall at Bercy, the hall of the horse market in Rue Brancion, the tower over Avenue Edison, the Rotonde de la Villette, the glass dome at Place du Colonel-Fabien, the lift bridge of Rue de Crimée, the temple and the
  bridges of the Buttes-Chaumont, the town hall of the 19th arrondissement, three lines of the Métro in the open air, and twenty
  churches: Saint-Pierre de Montrouge, Saint-Lambert de Vaugirard, Sainte-Anne de la Butte-aux-Cailles, Notre-Dame de la Gare,
  Notre-Dame de Bercy, the chapel of the Salpêtrière, Notre-Dame-de-la-Croix, Saint-Ambroise, Saint-Jean-Baptiste-de-Belleville, Saint-Joseph-des-Nations, Sacré-Cœur, Sainte-Chapelle, Saint-Germain-des-Prés, Saint-Sulpice, Saint-Eustache, Saint-Germain-l'Auxerrois, Saint-Séverin,
  Saint-Julien-le-Pauvre, the Sorbonne's chapel and that of the Institut.
- **Invented**: every other facade. The game builds it in the style of its street and time, never as the house really
  looks. Shops, traffic lights, lamps and furniture stand where they would, but not exactly where they stood.
- Beyond the edge you see 1 km more of the real city on every side, and roofs up to the horizon, but you can't go there.

### The invented city

The game's first map is still there: a city by the sea made entirely by the code, 4 × 4 km or more, with downtown, suburbs
and factories. Start it with `.\play.cmd -- --city=invented`, and add `--map-km=16` for a larger one.
Pictures: [driving](docs/screenshots/02-driving.jpg), [on foot](docs/screenshots/01-on-foot.jpg),
[a suburb by the sea](docs/screenshots/03-suburb.jpg), [at night](docs/screenshots/04-night.jpg).

## Controls

Movement keys are bound by **position**, so on an AZERTY keyboard WASD is ZQSD. The map key is **M** on both layouts.
On a gamepad the left stick steers, the triggers drive, the right stick looks around (click it to center the view),
and Start opens the pause menu.

| | On foot | Driving |
|---|---|---|
| W A S D / ZQSD | move | accelerate, brake/reverse, steer |
| Shift | run, then sprint if you keep holding it | |
| Space | jump | handbrake (drift) |
| F | enter the nearest vehicle (any car, including traffic) | get out |
| R | | flip your car back on its wheels |
| H | | horn (on a gamepad: click the left stick) |
| Mouse | look around | look around; the view stays where you put it and turns with the car |
| C | | put the view back behind the car |
| T | +1 hour | +1 hour |
| M | pause and open the city map / GPS | pause and open the city map / GPS |
| Esc | pause menu: resume, settings, fullscreen, quit | |
| F1 / F3 / F11 | help / stats / fullscreen | |

## Settings

Esc, then Settings. Changes take effect at once and are kept in `%APPDATA%\Godot\app_userdata\OW Game 1\settings.cfg`.

| Tab | Setting | Default | |
|---|---|---|---|
| Camera | Auto-center while driving | off | On: the view swings back behind the car 1.5 s after you stop moving it |
| Sound | Volume | 80 | Of everything you hear, 0 to 100 |

## How it works

```
scripts/
  game.gd                 Wires it together; walking and driving; command-line options
  world/city.gd           Deterministic layout: roads, zones, buildings, trees from (x, z, seed)
  world/chunk_manager.gd  Streams 200 m chunks around the player, and their detail close by
  world/chunk_builder.gd  Builds a chunk's simple mesh and collision data, on worker threads
  world/chunk_detail.gd   The detailed version of a chunk, for when the player is near
  world/city_chunk.gd     A chunk in the world: rendering and physics server objects, no nodes
  world/street_layout.gd  Where lamps, signs, benches, park paths and containers stand
  world/facade_builder.gd, house_builder.gd, ground_builder.gd   Detailed buildings and ground
  world/city_light.gd     Daylight: how much sky and sunlit wall every spot of the city sees
  world/street_lamps.gd   Lamp light at night
  world/mesh_builder.gd   Small geometry helper
  vehicles/vehicle.gd     Arcade raycast car: spring suspension, tire grip, handbrake drift
  vehicles/vehicle_factory.gd  Car presets: size, engine, grip, gears
  vehicles/drivetrain.gd  Engine speed and gears of a car
  audio/                  What you hear: a voice per car, which cars get one, the city (city_sounds.gd), volume
  ai/ai_driver.gd         One driver: route, lane changes, 4-way stops, following distance, backing up when stuck
  ai/traffic_manager.gd   All cars around the player; which ones are physics; intersections
  ai/road_user.gd         What drivers need to know about anything on the road
  characters/             Player, crowd (pedestrian_manager.gd), lifelike people (person.gd, crowd_view.gd)
  paris/                  The map of Paris: reads assets/paris, builds its facades, traffic, lights, people and cafe guests
  systems/                Camera rig, time of day, GPS router, saved settings
  ui/                     HUD, turn-by-turn GPS card, minimap, full city map, pause menu, settings menu
  look.gd                 The look of the game: materials, models and light
shaders/                  City facades and windows, ground markings, trees, sea, cars, people, minimap
assets/                   Models, textures and sounds (docs/CREDITS.md)
tools/blender/            Scripts that build the models and textures
tools/audio/              Scripts that make the sounds
tools/paris/              Scripts that turn public survey data into assets/paris/
tests/                    test_all.gd (tests), bench.gd (frame times), profile.gd (where a tick goes),
                          record_car.gd and record_city.gd (what a car or a place sounds like)
```

Key design choices:

- **Paris is stored, the invented city is not.** The files in `assets/paris/` hold streets, outlines and heights; the game builds
  the facades from them. The invented city has only one zone byte per block. `City` computes every block from its grid
  coordinates and a seed, so a chunk that streams back in is identical. The map's size costs almost nothing.
- **Chunks are built on worker threads.** The main thread only puts finished ones in place, within about 0.8 ms
  per frame. The city is drawn out to 1 km. Collision exists only within a chunk of the player.
- **Paris has a light version of itself**, always loaded. It combines the ground, roofs, walls and trees of 1,440 chunks in 72 large pieces. It
  fills the view while detailed chunks stream in. Tour Montparnasse keeps its curved profile in the distance with
  536 triangles instead of 5,972. The map loader releases each sheet's temporary images as it assembles the city map.
- **The ground to stand on** is stored every 50 cm, 6.4 MB for each of the 72 pieces. Only the sheets within 450 m of the player are in memory; a
  worker thread reads them ahead.
- **Simulation detail falls with distance.** Cars within 75 m of the player are physics bodies. The others are
  a few numbers following the same rules of the road along a path. They swap when you come close.
- **The crowd is arrays, not nodes.** Everyone is drawn as instances of a few meshes. Someone hit by a car
  borrows a physics body.
- **Detail only where you can see it.** Far away, a chunk is one mesh of one or two thousand triangles, and shaders draw
  its windows and bricks. Within 130 m of you it is swapped for modelled facades, houses, trees and street furniture
  (20,000 to 110,000 triangles). Lane markings, crosswalks and the walk of distant people come from shaders too.
- **The vehicle physics is our own code**, not Godot's VehicleBody3D: four ray-cast wheels on a rigid body.
  You can tune the feel directly in `vehicle.gd` and the presets in `vehicle_factory.gd`.

## The look

- **Buildings**: photographed brick, plaster and concrete, with modelled windows, shop fronts, ledges and awnings.
  Behind each window, the shader draws a furnished room. Suburbs have wooden and brick houses with porches, garages and
  lawns; factory districts have steel halls and containers; parks have paths, benches and a fountain or flower bed.
- **People**: five models with clothes, hair, and a walk and run modelled on measured human gait. The nearest 20 at
  most have a skeleton. The others are light copies whose walk is stored in a texture.
- **Cars**: You start beside a Ford Fiesta Mk1 1.1 L. The Peugeot 504 GL, Citroën GS 1220 Club and Talbot Solara 1.6 GLS
  also appear in traffic and can be selected at launch. The most common car is a small French
  four-door with a cloth roof and soft suspension that lets it lean in corners. There's also a sharp-edged
  coupé from the early 1970s and a long American luxury sedan that doubles as a taxi. All have interiors,
  drivers and a choice of paint colours.
- **Light**: a photographed sky, daylight that knows how much sky each spot sees and bounces off sunlit walls
  (`CityLight`, made for this city of boxes), windows and cars that mirror the street, soft shadows, contact shading.
  At night every street lamp in the city gives light. The ones nearest to you also cast shadows.

The models come from Blender 5.3 scripts in `tools/blender/`; the first lines of each script say how to run it.
Sources and authors: [docs/CREDITS.md](docs/CREDITS.md).

## The sound

- **The engines are cut from recordings of real ones**, all CC0, of the same engine where there is one, or of the nearest relative: a Renault with the
  Cléon block for the R5, R9 and R11, a Peugeot 404 for the 504 and the J7, a 2CV, a Fiat 500, a Beetle for the GS (four cylinders face to face, cooled by air),
  a BMW 320, a Ferrari V8, and American V8s for the Town Car. `tools/audio/engines.py` follows the crank through each recording, turns the sweeps into
  loops of a steady speed, and gives all of them the balance one hears behind a car. There are 12 engines with 9 loops each.
- **Doors, starters, horns, skids and crashes are recordings too** (`recorded.py`). `effects.py` works out what is left: rolling tires,
  wind, scraping, and the pops of an exhaust.
- **Cars have an engine speed and gears**, worked out from how they move (`Drivetrain`). You hear the shifts, and in your
  own car you feel them. Lifting off the throttle sounds different from pulling.
- **Only the 12 nearest cars within about 70 m have a voice**, plus your own. Buildings in between muffle them, and the
  pitch drops as they drive past. A driver stuck behind you honks after a few seconds.
- **The city changes with the place and the hour.** Terraces murmur while guests sit there, cups clink, and at the tables next
  to you someone says a sentence in French. Blackbirds sing at dawn and at dusk, sparrows chirp by day, swifts race over the
  roofs in the evening, and at night all of them are silent. Leaves rustle in the wind, the river laps at the quays, fountains
  splash. Traffic too far away to be heard car by car is a rumble from where most of it drives.
- **Bells ring in fourteen real towers**, from Notre-Dame to Sacré-Cœur, and the sound takes its time to reach you. An hour lasts
  a minute here, so they strike only at 9:00, 15:00, 18:00, 21:00 and midnight, and ring out at noon and at 19:00.
- **Steps** sound different on stone, on the gravel of the parks and on grass. People cry out when a car comes at them, and
  whoever loses a car to you calls "Au voleur !".
- **The voices, footsteps, sparrows and pigeons are recordings**, all in the public domain; the voices are volunteers acting old
  French comedies ([docs/CREDITS.md](docs/CREDITS.md)). Everything else in the city is generated.

## Performance

The target is written in `CLAUDE.md`: extremely smooth at the highest settings on a balanced
RTX 2060 Super (8 GB) PC with 16 GB of RAM (2019+ 6-core/12-thread CPU such as Ryzen 5 3600 /
i5-10400), while remaining smooth and playable on the owner's development PC (2012 i7-3770 with an
RTX 2060 Super, 2560 × 1440 at 60 Hz). At 60 Hz, a frame has 16.7 ms.

The invented city (measured on the i7-3770 + RTX 2060 Super, 2026-12-23, 2560 × 1440, 4× MSAA): **as you play it, with vsync at 60 Hz, 0 of 900 frames dropped** in a 15 s drive.

To see how much room is left, the other runs don't wait for the screen:

| `bench.cmd` run | Cars / people | fps | 99% of frames within | Longest frame | Graphics card: average, longest | One tick: average, longest |
|---|---|---|---|---|---|---|
| `drive` (AI at the wheel) | 120 / 400 | 123 | 13.6 ms | 14.9 ms | 6.9, 9.3 ms | 3.2, 6.6 ms |
| `drive --hour=22` | 120 / 400 | 99 | 16.5 ms | 19.2 ms | 8.5, 11.3 ms | 3.8, 8.8 ms |
| `rush` (200 km/h, streaming) | 120 / 360 | 120 | 13.7 ms | 16.6 ms | 7.1, 9.2 ms | 3.3, 7.4 ms |
| `crowd` | 200 / 1000 | 93 | 17.9 ms | 20.4 ms | 8.7, 11.3 ms | 5.3, 11.2 ms |

- Memory: 0.9 GB of RAM in use (2.0 GB reserved) and 1.0 GB of video memory.
- What limits the frame rate is the processor's main thread as much as the graphics card. The slowest frames come
  when many cars and people are close by.
- Map size: 4, 16 and 20 km maps use about the same memory and the same time per tick (measured on 2026-12-22,
  before the city got its textures and models).
- 0–100 km/h: 5.8 s (coupé), 6.5 s (Solara), 7.4 s (the American four-door), 9.1 s (the small French one).

At 200 cars, intersections start to saturate: at the end of a test, about one car in eight had been waiting for
more than 5 s.

Paris at 5 × 3.2 km before the optimization pass (measured on the evening of 2026-12-24, 4× MSAA, with other programs open). With vsync at 60 Hz,
six drives of 20 s in different places dropped 0, 0, 1, 6, 16 and 16 of 1200 frames. In such a drive the graphics card rarely needs more
than 15 ms, so the late frames probably come from the processor; how many of them are due to the other programs is not known.

| Paris (before, 2026-12-24) | Cars / people | fps | 99% of frames within | Graphics card: average, 99% | One tick: average, 99% |
|---|---|---|---|---|---|
| `drive` from Notre-Dame | 120 / 400 | 81 | 18.5 ms | 10.7, 12.6 ms | 4.7, 7.6 ms |
| `drive` on the Champs-Élysées | 120 / 400 | 71 | 21.5 ms | 12.2, 14.7 ms | 5.0, 8.7 ms |
| `drive --hour=22` | 120 / 400 | 89 | 17.0 ms | 9.8, 11.6 ms | 4.4, 7.1 ms |
| `rush` (200 km/h over the roofs) | 120 / 303 | 83 | 17.9 ms | 10.5, 13.8 ms | 3.3, 6.1 ms |
| `crowd` | 200 / 1000 | 83 | 28.6 ms | 8.4, 10.1 ms | 7.4, 13.6 ms |

After the 2026-12-25 engine, shader, simulation, 3D model, and 19.2 km² expansion pass on the full **6 × 3.2 km (19.2 km²)**
map (2× MSAA, occlusion culling, 2-split shadows, merged outer blocks with `far_crown` trees, dedicated lightweight far shaders,
smart detail batching with 3-level detail tree LODs and distance-gated shadows, bulk MultiMesh uploads, GPU-driven walk cycles,
lazy footpath heights and parking transforms, lighter tree/car meshes; 1.26–1.34 GB VRAM, ~555 MB static RAM). With vsync at
60 Hz, **0 of 1200 frames dropped** at both Notre-Dame (`gpu` avg 7.02 ms, max 7.53 ms; `tick` avg 2.19 ms, p99 4.27 ms) and on
the Champs-Élysées (`gpu` avg 8.74 ms, max 9.18 ms; `tick` avg 2.44 ms, p99 4.47 ms):

| Paris 19.2 km² (after, 2026-12-25) | Cars / people | fps | 99% of frames within | Graphics card: average, 99% | One tick: average, 99% |
|---|---|---|---|---|---|
| `drive` from Notre-Dame | 120 / 400 | 116 | 13.7 ms | 6.8, 8.5 ms | 2.7, 5.0 ms |
| `drive` on the Champs-Élysées | 120 / 400 | 97 | 16.7 ms | 8.4, 9.7 ms | 3.4, 6.9 ms |
| `drive` at Place de la République | 120 / 400 | 118 | 13.3 ms | 6.7, 8.7 ms | 2.9, 5.4 ms |
| `drive --hour=22` | 120 / 400 | 96 | 15.1 ms | 8.6, 10.4 ms | 2.8, 4.9 ms |
| `rush` (200 km/h over the roofs) | 120 / 259 | 128 | 12.7 ms | 6.2, 7.6 ms | 2.4, 5.4 ms |
| `crowd` | 200 / 1000 | 119 | 14.0 ms | 6.7, 8.0 ms | 3.8, 6.3 ms |

On the full 19.2 km² map (nearly 5× the original 4 km² area), even the `crowd` stress run (200 cars, 1000 pedestrians) runs at
119 fps with p99 14.0 ms on the 2012 i7-3770 (down from 28.6 ms before), `rush` hits 128 fps (p99 12.7 ms), Champs-Élysées GPU
p99 dropped from 14.7 ms to 9.7 ms, and video memory dropped from ~1.70 GB to 1.26–1.28 GB day (1.34 GB night).

The sounds, added earlier, make no measurable difference: switched on and off in turns within one drive, a frame took 12.7 ms
with them and 12.9 ms without, and a tick 3.5 ms both times. They are mixed on a thread of their own, which keeps about
6% of one core busy, and took 10 MB of memory. With engines cut from recordings (2026-12-26) as many loops play as before and choosing them takes 0.29 ms of a
tick with 200 cars around; the sounds of the cars now take 39 MB.
Those of the city, measured the same way, make none either: 13.7 ms a frame both times, 0.1 ms of a tick, and 18 MB of memory.

Loading the full 19.2 km² map takes about 9.6–10.5 s (down from ~14.1 s before the expansion pass), using ~555 MB of static RAM
and 1.26–1.28 GB of video memory (1.34 GB at night).

### Eastern expansion

On 2026-12-25 an Apple M4 Max ran two alternating pairs of `drive` benchmarks from Notre-Dame at 1600 × 900
with Metal, 120 cars and 400 pedestrians. Each run measured 10 seconds after a 6-second warm-up with vsync off.
Each pair of numbers below gives the two runs in order.

| Playable area | Load time | 99% of frames within | Longest frame | Video memory |
|---|---|---|---|---|
| 16 km² | 4.29 / 4.17 s | 11.10 / 10.10 ms | 11.79 / 139.40 ms | 1,607 / 1,607 MiB |
| 19.2 km² | 4.78 / 4.55 s | 9.58 / 10.47 ms | 16.10 / 11.30 ms | 1,686 / 1,654 MiB |

Loading took about 0.4 seconds longer on average. Frame times varied with traffic and the route the driver took.
Godot reported resources still in use at shutdown on the second run of each map.

### Seven additional vehicles and revised 504

The NUC (Pentium Gold 7505, Intel UHD, Vulkan) ran `--demo --car=peugeot504 --bench=drive --secs=20 --warmup=9`
at 1280 × 720 with 120 cars and 400 pedestrians. Both captures showed a moving car. These are single runs on
different streets, so the timings include route differences. They do not predict performance on the RTX 2060 Super.

| Version | Mean frame | Frame p99 | Longest frame | Tick p99 | Longest tick | Video memory |
|---|---:|---:|---:|---:|---:|---:|
| Before (`09cc0c0`) | 40.01 ms | 61.44 ms | 62.58 ms | 5.27 ms | 8.07 ms | 1,142 MiB |
| With the additional vehicles | 33.37 ms | 41.93 ms | 46.15 ms | 3.87 ms | 5.20 ms | 1,176 MiB |

The startup pool holds 25 cars across 22 traffic presets. Across the eight updated models, the largest
wheel has 2,526 triangles, the largest `far` mesh has 2,900 and the largest `tiny` mesh has 1,598.

### Revised Renault 5s, 205, BX, GTS and Vantage

The same NUC ran `--demo --car=v8gt --bench=drive --secs=14 --warmup=9` at 1280 × 720 with 120 cars
and 400 pedestrians. Both captures showed the car moving on Rue Saint-Jacques. Traffic varied between
the two runs, with the Vantage at 44 km/h in the first capture and 13 km/h in the second.

| Version | Mean frame | Frame p99 | Longest frame | Tick p99 | Longest tick | Video memory |
|---|---:|---:|---:|---:|---:|---:|
| Before (`d3a305e`) | 35.41 ms | 47.00 ms | 50.14 ms | 4.23 ms | 6.26 ms | 1,171 MiB |
| Six revised models | 33.44 ms | 41.83 ms | 45.47 ms | 4.36 ms | 5.18 ms | 1,179 MiB |

### The same six cars, built again as one skin

The bodies are now one surface each, drawn through lines traced from side photos (`tools/blender/coachwork.py`).
Triangles, before (`9fcd866`) and after. "Near" is the body, the glass and four wheels:

| Car | Near | `far` | `tiny` |
|---|---:|---:|---:|
| Renault 5 TL | 61,029 → 49,754 | 2,391 → 2,723 | 1,480 → 1,542 |
| Renault 5 Lauréate | 63,501 → 52,850 | 2,423 → 2,723 | 1,472 → 1,544 |
| Peugeot 205 GL | 63,131 → 55,167 | 2,860 → 2,822 | 1,386 → 1,589 |
| Citroën BX 14 RE | 58,077 → 52,926 | 2,716 → 2,699 | 1,297 → 1,572 |
| Aston Martin V8 Vantage | 64,410 → 61,660 | 2,298 → 2,866 | 1,609 → 1,556 |
| Ferrari 308 GTS | 60,458 → 59,118 | 2,084 → 2,948 | 1,568 → 1,725 |

The NUC ran `--bench=rush --secs=14 --warmup=9` at 1280 × 720, alternating the old and the new models twice (only the
six `.glb` files changed). Both runs with the new models averaged about 1 ms (3%) more per frame. The two runs with the
old ones lie as far apart, so the cost is somewhere between nothing and that. It was not measured on the RTX 2060 Super.
The nose and the engine lid of the GTS, the bonnet of the Vantage and the tail of the BX were corrected after this run. The table above has
their present counts, at most 4% away from the measured ones, so it was not repeated.

| Models | Mean frame | Frame p99 | Longest frame | Tick p99 | Video memory |
|---|---:|---:|---:|---:|---:|
| Before | 35.28 / 34.13 ms | 51.00 / 45.53 ms | 54.16 / 46.53 ms | 4.18 / 4.17 ms | 1,164 / 1,164 MiB |
| After | 35.81 / 35.66 ms | 49.61 / 50.33 ms | 51.95 / 52.58 ms | 4.61 / 4.47 ms | 1,162 / 1,162 MiB |

### The other eight, built the same way

The W123, J7, Renault 9 and 11, Saab, Golf, BMW and Fiat 500 now have a body of their own each, drawn from three to seven
photos through cameras solved from landmarks. Triangles, before (`d117e30`) and after:

| Car | Near | `far` | `tiny` |
|---|---:|---:|---:|
| Mercedes-Benz W123 | 65,007 → 72,546 | 2,560 → 2,902 | 1,614 → 1,640 |
| Peugeot J7 | 43,811 → 61,867 | 2,268 → 2,896 | 1,097 → 1,527 |
| Renault 9 GTL | 49,760 → 52,816 | 2,282 → 2,508 | 1,102 → 1,400 |
| Renault 11 GTL | 53,302 → 53,798 | 2,245 → 2,952 | 1,107 → 1,613 |
| Saab 99 GL | 56,182 → 60,543 | 2,245 → 2,781 | 1,165 → 1,513 |
| Volkswagen Golf Mk I | 54,252 → 57,606 | 2,243 → 2,716 | 1,155 → 1,488 |
| BMW 320 (E21) | 65,339 → 75,676 | 2,820 → 2,963 | 1,370 → 1,763 |
| Fiat 500 L | 50,797 → 58,870 | 2,879 → 2,878 | 1,378 → 1,612 |

The same alternating `rush` runs on the NUC show no measurable cost: the average frame was a little shorter with the new
models in both pairs, the slowest frames went either way, and two runs of the same version differ by more. It was not measured on the RTX 2060 Super.

| Models | Mean frame | Frame p99 | Longest frame | Tick p99 | Video memory |
|---|---:|---:|---:|---:|---:|
| Before | 39.20 / 34.67 ms | 53.55 / 45.72 ms | 57.58 / 47.10 ms | 4.76 / 4.28 ms | 1,162 / 1,161 MiB |
| After | 36.66 / 34.30 ms | 57.02 / 44.00 ms | 67.64 / 46.34 ms | 4.61 / 4.57 ms | 1,164 / 1,164 MiB |

### Both Renault 5s once more

Measured again in ten photos at once: lamps flush in the face, new bumpers, tail and air vents, a cabin 5 cm narrower on each side.
Triangles, before (`53c0ede`) and after:

| Car | Near | `far` | `tiny` |
|---|---:|---:|---:|
| Renault 5 TL | 50,580 → 67,873 | 2,723 → 2,663 | 1,542 → 1,455 |
| Renault 5 Lauréate | 55,922 → 70,401 | 2,723 → 2,657 | 1,544 → 1,459 |

### The Aston Martin V8 Vantage once more

A new body from measured lines: a boot lid without a slot, the sail panel with its ridge, hollow and shoulder, a square rear window,
round lamps in bowls and the stepped grille. Triangles, before (`53c0ede`) and after: near 64,899 → 71,431, `far` 2,866 → 2,917, `tiny` 1,556 → 1,738.

Two alternating pairs of `rush` runs on the NUC (1280 × 720) with the old and the new models of both Renault 5s and the Aston show no
measurable cost: the average went up in one pair and down in the other. The apron got 510 more triangles after these runs. It was not measured on the RTX 2060 Super.

| Models | Mean frame | Frame p99 | Longest frame | Tick p99 | Video memory |
|---|---:|---:|---:|---:|---:|
| Before | 36.95 / 38.13 ms | 48.40 / 52.15 ms | 50.92 / 54.15 ms | 5.72 / 6.01 ms | 1,540 / 1,540 MB |
| After | 37.12 / 37.33 ms | 49.69 / 49.33 ms | 52.57 / 56.23 ms | 5.88 / 5.92 ms | 1,543 / 1,543 MB |

### The Golf's tail once more

Four photos from behind, solved together, gave what the first body only guessed: a rear window 6 cm wider on each side at its foot with tight corners,
raised edges beside it, a sharp crease under it, and the wide lamps, badges and exhaust in their places. Both bumpers are the grey plastic ones that every Golf
had since August 1978. Triangles, before (`986c0bc`) and after: near 60,046 → 62,894, `far` 2,716 → 2,706, `tiny` 1,488 → 1,449.
Three alternating pairs of `rush` runs (1280 × 720, development PC) show no difference beyond the drift from run to run, which got slower as the PC warmed up:

| Golf | Median frame | Frame p99 | Median graphics card | Tick p99 | Triangles drawn |
|---|---:|---:|---:|---:|---:|
| Before | 49.98 / 54.06 / 58.80 ms | 64.81 / 127.50 / 73.57 ms | 48.19 / 52.93 / 57.61 ms | 7.13 / 8.34 / 7.86 ms | 4.03 M |
| After | 53.37 / 55.04 / 58.51 ms | 69.81 / 70.16 / 75.20 ms | 51.91 / 53.18 / 55.82 ms | 7.67 / 7.53 / 7.83 ms | 4.03 M |

The second run before had two pauses of 0.5 and 2.7 s from outside the game.

### The Peugeot 205's tail

Seven photos solved together (from straight behind, both rear corners, the side) showed what was wrong: the tail was 4 to 5 cm too wide on each side, the sill of the rear
window 9 cm too high, and the lamps were squeezed around too sharp a corner. Now the window reaches down to where it belongs with a thin black rubber, the lamps are
laid out around the corner with their amber, red and clear fields, and the slatted panel, lock, badges, bumper with its slanted ends, fog lamps, wiper, filler cap and
the rear doors sit where the photos have them. The roof came down by 13 mm. The Golf's rear window got the same matt rubber.
Triangles, before (`0f5d29f`) and after: near 56,309 → 54,773, `far` 2,822 → 3,000, `tiny` 1,589 → 1,665.

60 cars of this model and nothing else (1280 × 720, development PC, median of six rounds in changing order), graphics card:

| Peugeot 205 | Near body | Near glass | `far` | `tiny` |
|---|---:|---:|---:|---:|
| Before | 13.35 ms | 1.29 ms | 3.74 ms | 3.19 ms |
| After | 13.02 ms | 1.30 ms | 3.66 ms | 3.15 ms |

Four pairs of `rush` runs, two in each order, scatter by more than they differ, because the crowd and the traffic are random:

| Models | Median frame | Frame p99 | Tick p99 |
|---|---:|---:|---:|
| Before | 49.69 / 49.33 / 51.68 / 50.47 ms | 62.26 / 65.63 / 64.27 / 68.18 ms | 7.61 / 7.49 / 7.30 / 7.18 ms |
| After | 49.90 / 52.81 / 50.02 / 51.25 ms | 67.80 / 69.21 / 68.75 / 66.58 ms | 7.28 / 7.36 / 7.18 / 7.30 ms |

### Full city map

The map uses the same Paris texture as the minimap. Opening it pauses the simulation. Its markers and labels
redraw when the view changes. The two alternating pairs of `drive` runs below used the same M4 Max and settings
as above, with the full map closed during driving.

| Version | 99% of frames within | Longest frame | Video memory |
|---|---|---|---|
| Before | 10.92 / 11.53 ms | 14.30 / 16.77 ms | 1,686 / 1,686 MiB |
| With the map | 10.51 / 10.74 ms | 49.03 / 19.79 ms | 1,686 / 1,686 MiB |

The 49 ms frame included 44 ms of GPU time. That spike did not recur in the second run.
Godot again reported resources still in use at shutdown on the second run of both versions.

### Southern expansion

The 800 m extension adds 120 chunks. On 2026-12-25, three alternating pairs of `drive` runs from Notre-Dame
compared the optimized 19.2 km² city with the 24 km² city. Two more drives started on Rue Soufflot
(`--at=-145,865 --yaw=-109`). Each used Godot 4.8 on an Apple M4 Max with Metal at 1600 × 900, vsync off,
120 cars and 400 pedestrians. Each run measured 10 seconds after a 6-second warm-up.

| Start and area | Load (s) | Frame p99 (ms) | Longest frame (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|
| Notre-Dame, 19.2 km² | 6.92 / 4.28 / 4.27 | 9.87 / 13.60 / 8.03 | 15.65 / 22.14 / 63.42 | 511 | 1,334 |
| Notre-Dame, 24 km² | 4.83 / 4.71 / 4.75 | 13.20 / 13.12 / 9.25 | 22.59 / 19.19 / 15.03 | 587 / 589 / 588 | 1,398 |
| Rue Soufflot, 24 km² | 4.85 / 4.72 | 9.32 / 7.54 | 34.27 / 29.23 | 584 | 1,398 |

Screenshots confirmed that the car moved in every run. The first 19.2 km² drive turned onto Quai du Marché Neuf.
The other Notre-Dame drives followed Rue de la Cité. Median load time grew by 0.47 s. On Rue Soufflot, the
99th percentile was 4.22 / 5.26 ms for GPU time and 1.38 / 1.81 ms for a physics tick. Both maps occasionally
exceeded 16.7 ms per frame and Godot reported resources still in use at shutdown on some runs of both versions.

### Northern expansion

The new strip adds 800 m across the full width of Paris, or 120 chunks. On 2026-12-25, two alternating pairs
of `drive` runs started at Notre-Dame, one pair on Avenue de l’Opéra (`--at=-972,-1739`) and one extra drive
at Gare du Nord (`--at=674,-2830`). Each used Godot 4.8 on an Apple M4 Max with Metal at 1600 × 900,
vsync off, 120 cars and 400 pedestrians. Each run measured 10 seconds after a 6-second warm-up.

| Start and area | Load (s) | Frame p99 (ms) | Longest frame (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|
| Notre-Dame, 24 km² | 4.67 / 4.77 | 12.74 / 13.41 | 24.82 / 20.03 | 589 / 588 | 1,398 |
| Notre-Dame, 28.8 km² | 5.01 / 5.00 | 12.59 / 12.10 | 20.51 / 20.52 | 657 | 1,466 |
| Avenue de l’Opéra, 24 km² | 4.79 | 12.06 | 20.27 | 583 | 1,398 |
| Avenue de l’Opéra, 28.8 km² | 4.89 | 12.32 | 19.73 | 654 | 1,466 |
| Gare du Nord, 28.8 km² | 5.00 | 14.57 | 23.97 | 652 | 1,434 |

Screenshots confirmed that the car moved in all seven runs. From Notre-Dame it followed Rue de la Cité on
the smaller map and turned onto Quai du Marché Neuf on the larger one. Both Avenue de l’Opéra runs followed
the same street. At Notre-Dame, loading took 0.29 s longer on average and video memory grew by 68 MiB.
Both versions had occasional frames above 16.7 ms and Godot reported resources still in use at shutdown
on the second 24 km² Notre-Dame run and the 28.8 km² drives from Gare du Nord and Avenue de l’Opéra.

### Montmartre expansion

The climb to Sacré-Cœur adds another 800 m across the north of the map. On 2026-12-25, two alternating
pairs of `drive` runs from Notre-Dame compared the previous map with the 33.6 km² city. An additional pair
started on Avenue de l’Opéra (`--at=-972,-1739`). The two drives in the new districts started on
Rue du Cardinal Dubois (`--at=-170,-3499`) and Boulevard de la Chapelle (`--at=435,-3255`).
Godot 4.8 ran on an Apple M4 Max using Metal at 1600 × 900 with vsync off, 120 cars and 400 pedestrians.
Each run measured 10 seconds after a 6-second warm-up.

| Start and area | Load (s) | Frame p99 (ms) | Longest frame (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|
| Notre-Dame, 28.8 km² | 5.48 / 4.86 | 9.83 / 10.45 | 34.63 / 10.85 | 658 / 661 | 1,466 |
| Notre-Dame, 33.6 km² | 5.64 / 5.49 | 10.66 / 10.63 | 11.10 / 11.06 | 732 | 1,631 |
| Avenue de l’Opéra, 28.8 km² | 4.98 | 10.31 | 10.72 | 653 | 1,466 |
| Avenue de l’Opéra, 33.6 km² | 5.42 | 10.59 | 10.96 | 728 | 1,631 |
| Rue du Cardinal Dubois, 33.6 km² | 5.70 | 10.43 | 10.58 | 742 | 1,663 |
| Boulevard de la Chapelle, 33.6 km² | 5.46 | 10.49 | 10.76 | 733 | 1,631 |

From Notre-Dame the car followed Rue de la Cité on the smaller map and turned onto Quai du Marché Neuf
on the larger one. Loading took 0.39 s longer on average and video memory increased by 165 MiB.
Screenshots confirmed that the car moved in all eight runs and followed the same street in both
Avenue de l’Opéra runs. On that route the 99th percentile increased by 0.28 ms. Godot reported
resources still in use at shutdown on the second 28.8 km² Notre-Dame run, both 33.6 km² Notre-Dame
runs and the 33.6 km² Avenue de l’Opéra run.

### The 33.6 km² city on Windows

On 2026-12-25 the RTX 2060 Super machine with the i7-3770 compared the 19.2 km² city (commit 09cc0c0b3) with the
33.6 km² one (801c6b547), alternating: `drive` with 120 cars and 400 pedestrians, 2560 × 1421. Other programs used 8 to 24% of
the processor. Values of several runs are separated by slashes.

| Start and area | Load (s) | Frame p99 (ms) | Longest frame (ms) | GPU p99 (ms) | Tick p99 (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|---|---|
| Notre-Dame, 19.2 km² | 10.5 / 9.8 / 10.7 | 13.45 / 13.77 / 12.04 | 19.91 / 63.99 / 18.57 | 8.52 / 8.65 / 8.06 | 5.21 / 5.42 / 4.33 | 564 / 559 / 565 | 1,327 / 1,313 / 1,327 |
| Notre-Dame, 33.6 km² | 12.6 / 11.8 / 12.0 | 13.76 / 12.76 / 11.97 | 17.64 / 19.20 / 13.69 | 9.53 / 8.84 / 8.81 | 4.40 / 4.43 / 4.13 | 786 / 785 / 784 | 1,654 / 1,646 / 1,645 |
| Montmartre, 33.6 km² | 12.1 | 12.31 | 14.43 | 8.64 | 4.50 | 792 | 1,677 |
| Boulevard de la Chapelle, 33.6 km² | 11.5 | 11.76 | 13.51 | 7.85 | 4.70 | 783 | 1,655 |
| Gare du Nord, 33.6 km² | 12.7 | 13.12 | 14.93 | 9.08 | 4.78 | 779 | 1,648 |
| Rue Soufflot, 33.6 km² | 12.5 | 12.06 | 13.83 | 8.45 | 4.15 | 780 | 1,650 |

With vsync at 60 Hz neither city dropped a frame from Notre-Dame (two runs of 1,200 frames each). The new districts dropped 2 of
about 7,200 frames, both in one of two runs on Boulevard de la Chapelle: a physics tick of 13 ms, 8 ms of it for the cars. `rush` had a
99th percentile of 12.62 / 10.85 ms on the small map and 12.28 ms on the large one; two more runs on the large map were
disturbed (single frames of 172 and 395 ms, and the window changed its size). So the larger map costs about 2 s of loading, 220 MiB of memory and 330 MiB of
video memory, but no frame time that can be told from the spread between runs.

### What the larger map keeps in video memory

Between 28.8 and 33.6 km² the reported video memory jumps by 197 MiB from Notre-Dame, but only 71 MiB of that is in use (`RENDER_TEXTURE_MEM_USED`
and `RENDER_BUFFER_MEM_USED`, Apple M4 Max, the same in two runs each): the driver reserves memory in large blocks. What grows with the map:

| MiB | 28.8 km² | 33.6 km² |
|---|---|---|
| Street name plates (`names.png`) | 92.1 | 110.0 |
| Heights and street light (`City.paris.street`) | 109.9 | 128.2 |
| Plan (`City.paris.plan`) | 27.5 | 32.0 |
| All buffers, with the city from afar | 480.5 | 508.5 |

The plates were not compressed. With S3TC they take 52.9 MiB and are still sharp from 2 m away.

### Gare Saint-Lazare, outdoor stairs and the names of 1984

The station has 70,507 triangles, the 304 flights of steps on the whole map have 4,257 steps and 49,384 triangles. Two alternating pairs of `drive`
per place compared the city before (801c6b547) and after, on an Apple M4 Max at 1600 × 900 with vsync off, 120 cars and 400 pedestrians,
10 seconds after a 6-second warm-up. Docker and a browser were running.

| Start and version | Load (s) | Frame p99 (ms) | Longest frame (ms) | GPU p99 (ms) | Tick p99 (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|---|---|
| Notre-Dame, before | 5.46 / 5.52 | 11.74 / 13.43 | 25.66 / 24.75 | 5.01 / 4.40 | 1.48 / 1.49 | 734 | 1,631 |
| Notre-Dame, after | 5.26 / 5.32 | 12.37 / 13.29 | 18.43 / 18.57 | 4.70 / 4.74 | 1.46 / 1.53 | 736 | 1,546 |
| Rue du Cardinal Dubois, before | 5.79 / 5.97 | 12.34 / 9.97 | 56.40 / 18.93 | 5.20 / 7.83 | 1.60 / 1.59 | 740 / 768 | 1,663 |
| Rue du Cardinal Dubois, after | 5.61 / 5.51 | 11.19 / 9.77 | 16.78 / 14.98 | 5.94 / 6.84 | 1.47 / 1.49 | 743 / 741 | 1,546 |
| Rue Saint-Lazare, before | 5.88 / 5.94 | 10.97 / 12.15 | 16.88 / 46.41 | 6.81 / 5.45 | 1.80 / 1.53 | 726 | 1,631 |
| Rue Saint-Lazare, after | 5.84 / 6.04 | 10.19 / 12.33 | 19.42 / 18.63 | 6.92 / 6.51 | 1.46 / 1.61 | 729 | 1,546 |

The differences in frame time are within the spread between runs. Video memory falls by 85 to 117 MiB. Screenshots of one more run per place confirmed that
the car moves. This version has not been measured on Windows.

### Loading the city from afar on all cores

The light version of the city was built on all threads, but no faster than on one: 3.4 s for 42 sheets, 152 landmarks and the
kilometre around them. The threads waited for each other, because the code made thousands of small arrays (`append_array([a, b, c, d])`) and
read variables of another object in its loops, for which Godot takes a lock each time. `ParisFacades` now fills whole arrays itself, and the
result is the same to the last number. Apple M4 Max, 33.6 km², from the start of the engine to the third frame, three alternating pairs:

| Version | Building the city from afar | Start to third frame |
|---|---|---|
| Before | 3.4 s | 5.76 / 5.76 / 6.08 s |
| After | 0.35 s | 2.71 / 2.72 / 2.76 s |

### Eastern Paris to Père-Lachaise

Two more kilometres in the east, 280 chunks. On 2026-12-25, three alternating pairs of `drive` from Notre-Dame compared the 33.6 km² city (88acf53be) with the
44.8 km² one, and two drives each started in four new places (Bastille `--at=1624,195`, Jaurès `--at=1848,-3087`, Belleville `--at=3218,-2183` and
Père-Lachaise `--at=3165,-588`). Apple M4 Max with Metal at 1600 × 900, vsync off, 120 cars and 400 pedestrians, 10 seconds after a 6-second warm-up. Docker and a
browser were running.

| Start and area | Load (s) | Frame p99 (ms) | Longest frame (ms) | GPU p99 (ms) | Tick p99 (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|---|---|
| Notre-Dame, 33.6 km² | 2.42 / 2.38 / 2.38 | 10.29 / 10.16 / 9.82 | 17.46 / 52.16 / 20.49 | 4.80 / 4.41 / 4.43 | 1.97 / 1.80 / 1.87 | 735 | 1,546 |
| Notre-Dame, 44.8 km² | 2.78 / 2.56 / 2.56 | 9.75 / 9.85 / 10.24 | 18.57 / 18.57 / 65.95 | 4.23 / 4.31 / 4.48 | 1.78 / 1.78 / 1.72 | 544 | 1,721 |
| Bastille | 2.56 / 2.59 | 9.12 / 8.74 | 18.52 / 18.71 | 4.52 / 4.55 | 1.70 / 1.74 | 567 | 1,721 |
| Jaurès | 2.55 / 2.58 | 10.03 / 8.66 | 21.58 / 17.53 | 4.63 / 4.89 | 1.76 / 1.70 | 558 | 1,721 |
| Belleville | 2.57 / 2.65 | 10.14 / 10.12 | 24.35 / 17.22 | 4.43 / 5.65 | 1.85 / 1.80 | 545 / 543 | 1,753 |
| Père-Lachaise | 2.51 / 2.64 | 8.41 / 7.76 | 17.65 / 17.40 | 5.67 / 5.64 | 1.98 / 1.96 | 548 / 550 | 1,721 |

A frame and a tick take as long as before. Loading takes about 0.2 s longer. The memory shrinks by 190 MiB although the map grew by a third, because the heights to
stand on are now read sheet by sheet around the player: they took 6.4 MB for every sheet of the map. Of the video memory, 153 MiB more are in use: the street name plates
grew from 53 to 67 MiB, the heights and street light from 128 to 171, the plan from 32 to 43, and the buffers from 520 to 600. This version has not been measured on Windows.

Parked cars no longer stand where a lane or a turn needs the room: 2,843 places of 53,387 are gone. In a first version of this map one of them, at the Bastille, held up a whole street.

### Southern Paris to the Porte de Versailles

Two more rows of sheets in the south, 320 chunks. On 2026-12-26, three alternating pairs of `drive` from Notre-Dame compared the 44.8 km² city (a7f5c965a) with the
57.6 km² one, and two drives each started in four new places (Denfert `--at=-994,2278`, Place d'Italie `--at=560,2480`, Bercy `--at=2313,1714` and
Porte de Versailles `--at=-4150,2421`). Apple M4 Max with Metal at 1600 × 900, vsync off, 120 cars and 400 pedestrians, 10 seconds after a 6-second warm-up. A virtual machine
was running beside it.

| Start and area | Load (s) | Frame p99 (ms) | Longest frame (ms) | GPU p99 (ms) | Tick p99 (ms) | Static memory (MiB) | Video memory (MiB) |
|---|---|---|---|---|---|---|---|
| Notre-Dame, 44.8 km² | 2.88 / 2.63 / 2.61 | 10.02 / 9.89 / 10.13 | 15.85 / 15.05 / 15.15 | 5.20 / 5.43 / 4.68 | 1.58 / 1.86 / 1.83 | 548 / 559 / 557 | 1,785 |
| Notre-Dame, 57.6 km² | 3.08 / 2.85 / 2.83 | 9.84 / 10.36 / 9.52 | 15.83 / 18.01 / 18.62 | 5.32 / 4.97 / 5.02 | 1.82 / 1.78 / 1.84 | 637 | 1,860 |
| Denfert | 2.86 / 2.82 | 10.00 / 9.18 | 16.13 / 18.10 | 6.68 / 6.71 | 2.02 / 2.02 | 658 | 1,860 |
| Place d'Italie | 2.93 / 2.88 | 10.02 / 10.16 | 19.51 / 24.73 | 4.59 / 4.12 | 1.87 / 1.80 | 657 / 656 | 1,860 |
| Bercy | 2.73 / 2.72 | 11.54 / 10.47 | 20.33 / 22.86 | 4.24 / 4.07 | 1.90 / 1.88 | 642 / 643 | 1,860 |
| Porte de Versailles | 2.78 / 2.74 | 10.02 / 10.05 | 17.01 / 16.83 | 3.73 / 3.53 | 1.91 / 1.87 | 629 / 628 | 1,860 |

A frame and a tick take as long as before. Loading takes about 0.2 s longer, and the game needs about 80 MiB more of either memory. `assets/paris` grew from 586 to 717 MiB.
This version has not been measured on Windows.

A box as large as a car went along every lane and turn of the city and touched something in about 500 places: trees, walls, the corners of houses, café tables. 22 are left, where it
grazes something. Lanes and turns now keep away from walls and houses, trees and furniture make room, and 329 turns are gone that were tighter than any car can drive: at one of them, on
Boulevard de Bercy, cars left the road and blocked it for up to 98 s. In five drives of 150 s from there the longest stop is now 21 s. Beside retaining walls the ground no longer rises in a bar across
the street, which was up to 0.9 m high.

### Extended car detail radius

Parked and on-rail cars now keep high visual detail (simplified ~11.5k-tri body + 4 round wheels + full transparent
reflective glass, generated in parallel on worker threads at startup) out to **68 m** (up from 16 m for parked cars
and 36 m for physics vehicles) without adding physics bodies or scene nodes. Instanced car meshes stay unlifted at
road `y = 0` so `car.gdshader` paint/dust matches `Vehicle` nodes, and shadows use a dedicated `tiny` shadows-only
proxy batch up to 105 m. Measured on the 28.8 km² Paris map (i7-3770 + RTX 2060 Super, 15–20 s after 9 s warm-up):

| Run (RTX 2060 Super) | Resolution | fps | Frame p99 (ms) | GPU avg / p99 (ms) | Render CPU avg (ms) | Primitives | Video memory |
|---|---|---:|---:|---:|---:|---:|---:|
| Baseline `drive` (16 m / 36 m) | 2560 × 1387 | 120 | 14.86 | 5.67 / 7.05 | 2.42 | 3.71 M | 1,413 MB |
| Prototype: 48.8k full instanced @ 68 m | 2560 × 1387 | 119 | 14.28 | 6.67 / 8.67 | 2.28 | 5.15 M | 1,439 MB |
| Final: ~11.5k mid-detail instanced @ 68 m | 2560 × 1387 | 113 | 16.05 | 5.98 / 7.57 | 2.42 | 4.09 M | 1,425 MB |
| Final `drive` (`--resolution 2560x1440`) | 2560 × 1421 | 111 | 15.11 | 6.98 / 8.85 | 2.35 | 3.88 M | 1,448 MB |
| Final `crowd` (200 cars / 1,000 peds) | 2560 × 1421 | 86 | 33.14 | 6.82 / 8.82 | 2.63 | 4.55 M | 1,448 MB |

In a 20 s VSync drive at 2560 × 1421 (60 Hz), 1 of 1,201 frames dropped due to an isolated 22.5 ms CPU/OS tick hitch
while GPU time remained 6.8 ms (avg 7.59 ms, max 9.10 ms).

The simplifier used to stop at the first version of at least 6,200 triangles, however far that strayed from the car. On the
bodies made of one skin it went too far: the W123 lost its face, and the BMW, the GTS and the J7 their rear lamps.
`VehicleFactory._simplify_body` now simplifies the body, the lamps and the cabin apart, each up to a limit on the error. The cars
have 18,400 triangles on average there instead of 13,300 (at most 24,320, the W123), and a test compares their lamps and
outline with the full model. Making them takes 1.06 s instead of 0.72 s at the start on the NUC (Pentium Gold 7505, Intel UHD).

The NUC ran `--demo --bench=drive --secs=15` at 1924 × 1050, alternating the old and the new meshes twice. The mean frame
does not differ. The slowest 1% were 1.5 to 8 ms longer with the new meshes, in different traffic each time, so a small cost
there cannot be ruled out. It was not measured on the RTX 2060 Super.

| Meshes at 16–68 m | Mean frame | Frame p99 | GPU mean | Tick p99 | Video memory |
|---|---:|---:|---:|---:|---:|
| Before | 59.23 / 61.13 ms | 70.14 / 72.07 ms | 57.44 / 59.30 ms | 5.69 / 6.23 ms | 1,626 / 1,626 MB |
| After | 61.27 / 59.53 ms | 78.23 / 73.57 ms | 59.43 / 57.71 ms | 7.04 / 6.02 ms | 1,625 / 1,619 MB |

## Making the invented city bigger

Use `--city=invented --map-km=16`, or change `City.DEFAULT_HALF_BLOCKS` (20 blocks of 100 m from the center to the coast = 4 × 4 km).
The center stays the same, and larger maps get more districts around it. Maps up to 20 × 20 km were tested.
Far from the origin, 32-bit positions lose precision: a parked car wobbles by 0.1 mm at 14 km, which is invisible.
Well beyond that, shift the world back around the player from time to time ("floating origin").

## Ideas for next steps

- A radio in the cars; street musicians, markets, the metro under its gratings
- In the invented city: highways, curved roads, bridges and hills, traffic lights and parked cars, as Paris has them
- The rest of Paris; more kinds of car
- Police and a wanted level; missions
- Interiors, a save system
