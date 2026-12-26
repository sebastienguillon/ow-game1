# OW Game 1: notes for whoever works on the code

GTA-like open-world sandbox in Godot 4.8 (GDScript, Jolt, Forward+). GTA is the north star for the feel:
arcade driving with some realism, not a simulation. Keep it original: no copy of GTA's map, names or characters.
README.md explains the architecture.

## Performance target (set by the project owner, 2026-12-22; CPU target relaxed 2026-12-25)

- The game must scale to a **big map** and **a lot of activity**. Optimize everything with that in mind.
- Primary target: **extremely smooth at the highest settings** on a balanced **RTX 2060 Super 8 GB** machine —
  a 2019+ 6-core / 12-thread CPU (Ryzen 5 3600 / Intel i5-10400 class), RTX 2060 Super 8 GB, 2560 × 1440 at 60 Hz,
  with **16 GB of RAM** (the development PC has 32).
- Development PC floor: must still run smoothly and remain playable on the owner's current Windows machine
  (Intel i7-3770, 4 cores / 8 threads, 2012, with the RTX 2060 Super).
- Weaker GPUs don't need full support. Don't spend effort on low-end fallbacks.

What that means in practice:

- Judge by the worst frames (p99, max, dropped frames), not by the average fps. A frame has 16.7 ms.
- Both are scarce: the CPU's main thread (ticks reach 7 ms with many cars around) and the GPU (7 to 9 ms per frame).
- Cost must depend on what is near the player, never on the size of the map.
- Measure before and after any change that can cost frame time. Write the numbers down in README.md.

### Performance budgets and defaults (checked by `tests/test_all.gd --only=budgets`)

Follow these rules by default on all new features, assets, shaders, and map additions:

- **Vehicles (`tools/blender/carkit.py`):** always export via `carkit.run()`, which generates `far` (≤ 3,000 tris)
  and `tiny` (≤ 1,800 tris, used beyond 105 m and for shadow-only proxies). Keep wheels ≤ 2,800 tris (24 radial
  steps on tires/rims, bevel `seg=1` on small slots). At startup (`VehicleFactory.prepare_details`), simplified ~18k-tri (≤ 25,000)
  `mid`/`detail` meshes (body + 4 wheels + transparent glass) are generated in parallel on worker threads so parked and
  rail cars keep high visual detail up to `DETAIL_RANGE` (68 m) without adding physics bodies or scene nodes. Body, lamps and cabin are simplified apart, each up to a
  limit on the error and not to a number of triangles, or lamps, windows and grilles vanish 16 m from the player. Keep all
  MultiMesh car meshes unlifted at road `y = 0` so `car.gdshader` dust/sheen matches `Vehicle` nodes. Keep
  `TrafficManager.POOL` minimal (1–3 per preset; more are created on demand). `Fleet.close` and `Fleet.distant` carry no
  `car_ground` decals and no shadows (`Fleet.shadow` casts shadows from `tiny` up to 105 m).
- **Trees & props (`tools/blender/tree.py`):** never cast shadows from alpha-tested leaf cards; keep `shade` proxies
  ≤ 2,200 tris and `far_shade` ≤ 450 tris. In Paris detail chunks, batch trees in 3×3 cells (`ParisDetail._batch_trees`)
  with `near` → `far` → `tiny` LODs, and keep sparse prop modules (≤ 24 instances/chunk) in a single MultiMesh instead
  of splitting into 4 quadrants.
- **Textures & VRAM:** cap all `assets/surfaces/*_normal.webp.import` files at `process/size_limit=1024` (color maps
  stay full res). Load individual textures with `ResourceLoader.CACHE_MODE_IGNORE` when packing `Texture2DArray`s so
  temporary 2D textures aren't pinned in VRAM. Compress static chunk/landmark meshes with `Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES`.
- **Rendering, shadows & post-FX:** keep occlusion culling enabled (`project.godot`, inset `ArrayOccluder3D` on Paris
  chunks), 2× MSAA (`msaa_3d = 1`), 2-split sun shadows (`SHADOW_PARALLEL_2_SPLITS`, `3072`, `SHADOW_QUALITY_SOFT_LOW`),
  half-res `ENV_SSAO_QUALITY_LOW`, and Glow enabled only at dusk/night (`TimeOfDay.apply()`). Never enable shadows on
  distant `far` sheets, merged outer `around` blocks, or `ChunkDetail` / `CityChunk` / landmark instances beyond
  `Look.SHADOW_REACH`. Keep `ParisAround` far-sheet trees out of `CityChunk.specks` so they are never registered twice.
- **Shaders:** keep close-up shaders (`paris.gdshader`, `paris_wall.gdshader`) lean — put distant (>400 m) geometry on
  dedicated lightweight shaders (`paris_far.gdshader`, `paris_wall_far.gdshader`) instead of adding heavy branches to
  near shaders (extra register pressure hurts warp occupancy on RTX 2060 Super). Never call `inverse(MODEL_MATRIX)` in a
  vertex shader (use orthogonal dot-div-len2). Guard expensive fragment effects (reflections, cracks, room raycasts,
  car specular details) by view distance (`VERTEX.z`), and put `patchwork` checks first in `if/else` (never `return;` in
  Godot `vertex()`/`fragment()`).
- **CPU simulation & O(1) startup:** any table that grows with map area (footpath heights, parking transforms, street
  furniture, signals) must be spatially bucketed and computed lazily on first visibility/access, or loaded on worker
  threads in parallel. Batch MultiMesh updates through `InstanceBatch` (`multimesh_set_buffer_interpolated`), animate
  distant crowds on the GPU (`person_far.gdshader`), and stride off-camera / distant AI updates.

## Rules the code follows

- **No node per crowd member or per distant car.** They are entries in arrays, drawn with `InstanceBatch`, a MultiMesh
  without unused instances. One MultiMesh is culled and shaded as a whole, in every shadow pass too, so each unique car
  model has four shared batches: `detail` (16–68 m, simplified ~18k-tri body+wheels+transparent glass, no shadow),
  `close` (68–105 m, `far`, no shadow), `distant` (>105 m, `tiny`, no shadow), and `shadow` (0–105 m, `tiny`
  shadows-only proxy). Only cars within 58–76 m of the player (28–46 m out of view) or parked within 16 m are physics
  bodies (`TrafficManager` / `ParisParking`); the others follow their path or stand parked in the instanced batches.
- **No world building on the main thread.** Chunks are built on worker threads (`ChunkBuilder.build`), so that code
  must not touch nodes or shared mutable state. The main thread only shows them, within `ChunkManager.budget_ms`.
  The detail near the player (`ChunkDetail`) takes about 0.3 s of a core per chunk: only one is built at a time, because
  more of them slow the main thread down.
- **Nothing about the invented city is stored**, except one zone byte per block. Everything else comes from the block's
  coordinates and a seed, and must stay deterministic.
- **Use `City.half_blocks`, `half_extent` and `coast`**, never a fixed map size: the size is an option.
- No allocation in per-tick code where it can be avoided: reuse queries, arrays and bodies (see the pools).
- Everything that moves is updated in `_physics_process` and interpolated by the engine.
  After a teleport, call `reset_physics_interpolation`.

## The map is Paris in 1984

The owner's decision of 2026-12-24, after a trial. The invented city stays as an option (`--city=invented`), with its tests.
Done since: a first car that belongs there, parks, trees, cafe terraces, the area grown west to the Louvre with its churches and
palaces, the sounds of the city, the area grown east to the Marais and Canal Saint-Martin, then south to
Montparnasse, the Panthéon and the Jardin des Plantes, then north past the stations to the Batignolles and Montmartre, Gare Saint-Lazare, the
outdoor stairs, the street names of 1984, then the area grown east again to the Bastille, the Gare de Lyon, La Villette, the Buttes-Chaumont and
half of Père-Lachaise, then south again to Bercy, the Butte-aux-Cailles, Alésia and the Porte de Versailles (8 × 7.2 km, 54% of Paris).
The next landmarks to model are in the west (École militaire, Chaillot,
Grand and Petit Palais, Orsay, the lamps of the Pont Alexandre III), which are plain houses so far.

- `City.paris` (a `ParisMap`, or null in the invented city) switches everything. `scripts/paris/` has a version of each part that depends on
  the grid: chunks, detail, roads, drivers, traffic, people, parked cars, lights.
- **`assets/paris/` is made by `tools/paris/bake.py`** (Python in `tools/paris/.venv`; `fetch.py` downloads the data first,
  about 5 GB, not in git). Never edit those files; change the script and bake: `bake.py` does everything in 17 minutes on an M4 Max with `BAKE_SHEETS=8` (the 56 sheets of before took 12 there, and 25 with three at a time),
  `bake.py terrain` (or `buildings`, `roads`, `export`) goes on from that step, `bake.py around` only makes what lies beyond the
  area. Each step's file starts with what it does. A full bake can change about 700 MB in git. Commit it once per piece.
- The map is baked in 72 sheets of 1000 × 800 m, three at a time by default (`BAKE_SHEETS`), each with a margin of 160 m that must give the same result as in the neighbour.
  A sheet judges a face by the part it sees, so `seams.py` settles differences after the step ground. Every bake ends with `seams`, which lists what is
  left: a few harmless places (two on 2026-12-26), never a long edge. The test `_check_sheet_edges` measures the finished ground on both sides of every edge. `bake.py terrain 2_1` does one sheet only. If that changes a lane or a parked car anywhere, their numbers change and it writes all sheets again. A step starts new processes that read the scripts again:
  do not edit them while one runs.
- Chunks come and go with the player (`ParisMap.read_chunk`); `ParisAround` shows the light version of those that are not there. It draws
  a whole sheet at a time (`far_i_j.bin`), and the shaders leave out the loaded chunks (`patchwork.gdshaderinc`, a mask with a pixel per
  chunk): as 400 pieces of their own the distant chunks took 1,100 draw calls and 2 ms of the processor in a view across the city. A chunk is
  drawn exactly once; the test `_check_far_side` watches that. After a jump the player waits until the ground is loaded.
- What is far away must be simple: a pixel is 0.6 m wide at 600 m. The trees out there have a third of their leaf cards, larger and flat
  (`Look.far_crown`; saves 2 ms of the graphics card), and famous buildings lose what is smaller than a pixel (`SIMPLER` in `bake.py`).
- To enlarge the area, update `AREA` in `bake.py` (whole sheets), `WHOLE` in `around.py`, `AREA` and `DISTRICTS` in `fetch.py`, and then `GARDENS`, `PARKS`, `LATER` (built since
  1984), `OURS`, `SCRUBBED` (streets rebuilt since) and `REOPENED` (closed to cars since) in `ground.py` and `parks.py`. Compare every sheet with
  the photo: gardens in the middle of avenues, courtyards and bridges are where the survey says least. Shapely lets go of Python's lock: use threads (`on_cores`), but split huge shapes first.
  Run `fetch.py` again, then a full `bake.py`. The width determines the chunk numbers in every far mesh, and new street names can shift the plates on any sheet.
  Look up what the new streets were called in 1984: `THEN` in `street_things.py` has the renamed ones, `NAMELESS` those opened or named since (no plate).
  `street_things.names_picture` picks the column count for `names.png`. The shader divides the texture dimensions by the plate
  size (256 × 132). If that size changes, update `paris.gdshader` too. Reimport the texture before checking street signs.
  `plates.txt` fixes the number of every plate: add names at its end, never remove lines, or all chunks change. `names_since.py` lists what the
  city's register says about names given since 1984.
- The height to stand on is in `ground_i_j.bin`, one per sheet, read when the player comes near (`ParisMap.follow`). Nothing that grows with the map may
  go into `map.bin` or stay in memory without need. A chunk's number (`number_of` in `bake.py`) doesn't depend on the size of the map.
- The scan shows the ground of today. What `terrain.Levels` calls `strange` (more than 0.6 m off the ground around) is taken for a building site and
  smoothed away, but never beside a street that rises evenly (`along_streets`): on the slopes of Belleville two streets lie next to each other with 5 m in between.
  By hand in `ground.py`: `RAMPS` (a street from a to b, with the heights of the ends if the scan has neither), `LEVELLED` (platforms built since), `RETAINING` (walls
  between two grounds that the survey lacks), `WASTE`, `CLOSED` and `SHORTER` (streets that lead below the ground), `GAPS` (new houses across a street).
- Faces are painted in an order that does not depend on how much of one a sheet sees (`nested`). Keep it so: sorting by size gave two sheets different heights.
- Over the railway yards the ground scan can follow the track bed under a road. Check the deck scan and join the two
  approaches with `RAMPS` in `ground.py`. The visible tracks use the finished ground triangles in `bake.station_tracks`.
  The metro in the open air (line 2 from Barbès to Jaurès, line 5 at Austerlitz, line 6 on the Left Bank and at Bercy) follows the 3D rail survey: `LINES` in
  `metro.py`. In its cuttings (`TRENCHES`) the walls of the ground serve as parapets. The register's heights of line 6 are up to 2 m off: compare with the scan. The station buildings are
  excluded from ordinary houses in `ground.LATER`. Keep the piers clear of turning traffic and pedestrian paths.
- `overpasses.py` puts a deck wherever a railway or the ring road passes over a street (the register's position "1"), with its heights corrected by the scan
  beside both ends. A track that belongs to no bridge of 1984 goes into its `TOO_HIGH`. The ring road's viaducts are cut out of the halls under them (`RING_ROAD` in `ground.py`).
- Our ground has a single level. Under a railway or the ring road the street is the ground and the deck lies on top (`overpasses.py`). Where a street passes under another street or
  the end of a bridge, the upper one is the ground: the lower one stops on both sides (`CLOSED`, `SHORTER`) at a dark arch, `MOUTHS` (with a wall of its own) or `ARCHES` (in a bridge's
  wall) in `ground.py`, the street on the left of the line. Otherwise its lanes climb over the wall: the test `_check_lanes` finds those.
- What the survey calls a sidewalk or a court can be a railway's gravel, a hospital's grounds or a garden: `parks.ballast` and `parks.yards` sort that out,
  and `WITH_LANES` in `ground.py` names the gardens whose paths the survey turns into lanes.
- The distant ground takes its colour from the kinds of ground really there (`tones` in `bake.py`). Change a ground tint and check it from the air:
  the loaded chunks must not stand out from those beyond.
- `former.py` rebuilds quarters that were torn down after 1984 and are in no survey: the wine warehouses of Bercy and the goods yards of Austerlitz, Tolbiac and Masséna.
- `stairs.py` draws every outdoor stairway from the step edges of the street survey (`MarcheEscalier`). In parks, where the survey ends at
  the gates, and in its gaps it follows the register's lines of kind "Escalier". The ground is never as even as the steps: it is cut out under them (`cut`),
  and small walls close the sides. One walks on a ramp through the middle of the steps: no staircase for the physics.
- Parks are laid out in `parks.py`. Small ones come from the register with a plain layout (`SMALL`); the big ones and those that look wrong are
  drawn by hand in `PARKS`. Open ground behind houses becomes lawn (`yards`), but not in the old part (`OLD_PART`).
  The Buttes-Chaumont are steeper than anything else: cut every 3 m (`CLIFFS` in `terrain.py`), rock instead of grass where it is steep. `cemetery` lays out
  Montmartre's and Père-Lachaise's, `tombs` fills them with rows of graves (three models in `street_things.py`).
- Famous buildings: `notre_dame.py`, `churches.py`, `churches_west.py`, `louvre.py`, `palaces.py`, `towers.py`, `monuments.py`, and for the east
  `churches_east.py` and `monuments_east.py` (bridges one walks on: `walks`), for the south `monuments_south.py`. The Eiffel Tower and
  Tour Montparnasse have their own simple versions for afar (`SIMPLE`). `louvre.py` and `palaces.py` share kinds of fronts (`STYLES`) and
  roofs. `build` returns what stands on the ground apart from the triangles: people walk under arches. Look at the survey's plan and the laser scan's heights
  first; both hold things of today (building sites, tents). The neighbors of a replaced house get a bare wall on that side (`bared` in `bake.py`).
- Cafes are found by `cafes.py` (rules at the top); `CafeGuests` seats the people. Its `bays_of` repeats `ParisFacades.read`, because a
  terrace must stand before the right shop front: change both together. The test `_check_cafes` notices.
- Coordinates: Lambert 93 in the tools; in the game x = X - 652000 (east), z = 6861800 - Y (south), y = altitude - 28.
- Look for faults of the survey after each bake, because its lines are drawn for maps, not for walking around: walls across lanes and
  bridges (`open_streets`; `roads.py` warns), treetops taken for bridges (`Levels.bare_deck`), the river bank taken for
  the street (`ends_of_bridges`). What people and cars stand on comes from the finished triangles (`settle`).
- Pieces of ground must meet exactly, or cars fall through. Whatever simplifies an outline (`outline` in `ground.py`) must give two neighbors the
  same line, so it cuts at fixed places. The test `_check_lanes` finds lanes that lie more than 0.8 m off the ground.
- Heights beside walls: a smoothed height reached across a retaining wall into the street, as a bar of up to 0.9 m. `Levels.find_steps` lists the walls between two
  grounds, and `Levels.at` takes the height beside one from a place a little further away. A street that the scan has right, but `strange` throws away beside a cutting,
  goes into `SURE` in `ground.py`. Drops steeper than 52° get the stones of a wall (`DROP` in `bake.py`), because no survey has the walls along the railways.
- Nothing may stand where a car drives: `roads.py` moves lanes and turns away from walls and houses (`aside`, at least `ASIDE`), picks the reach of a turn that stays clear
  (`around`), and moves or drops trees (`beside`, `ROOM`). Furniture that stops a car keeps its `STOPS` in `street_things.py`. The log's line "too close to a wall or a house"
  lists what is left. Turns that bend by more than `TIGHT` within 6 m are left out unless they are the only way out (`without_dead_ends`): cars got stuck in them. Streets that the edge of the map cuts off after less than `STUB` are left out, or drivers turn round there and block the junction.
- Lanes give way where a street gets narrow (`settle` in `roads.py`), and `parking` leaves out every place that a lane or a turn would touch: one car parked
  in a lane holds up the whole street. The test `_check_parking_places` watches that. It also drops places of two rows that overlap: that limit must stay
  shorter than `SPACE`, or rounding takes every other car out of a row (a third of all places, once). Yards for residents with a hairpin go into `NOT_FOR_CARS`.
- Bridges: the survey's lines on a deck are often missing or stop early. `BRIDGE_AXES` (`ground.py`) gives measured centre lines and `ROADWAYS` the part open to cars.
  The narrow canal bridges take their height from both landings; `RISES` says how far the footbridges rise in the middle, `BELOW` which quays pass
  under a high bridge. `LOCKS` holds the canal's gates and levels, measured in the laser scan; `canal()` cuts the water into reaches (and adds the lake of the
  Buttes-Chaumont), which `crossings.py` draws.
- Only data under the Licence Ouverte (docs/CREDITS.md), never the ODbL: no OpenStreetMap, and of opendata.paris.fr only the street survey (PCRS)
  unless the page of a file says Licence Ouverte. The borders of the arrondissements (`ParisDistricts`) come from BD TOPO through `tools/paris/districts.py`. The photos are to look at: nothing of them
  goes into the game. Facades are invented on purpose, and shop names are trades.
- The Louvre is `louvre.py`: ground plans of the survey, cut into pieces with a height, a roof and a style of front each. Its walls reach down
  to the ground wherever that is (moat, light wells).
- Sunlight would shine through houses, because their detailed walls have holes for windows and no floors: `ParisDetail._stop_the_sun`
  puts shadow-only walls behind them.
- Materials are numbers in UV2 (`paris.gdshader`, `paris_parts.gdshaderinc`), the same in `bake.py`: keep them in step.
- Triangles are cheap here (a million cost 0.3 ms); layers of leaves are not (see `leaves.gdshader`). So leaf cards are cut to
  the twig on them, and shadows come from solid shapes (`shade` in `tools/blender/tree.py`).
- A white glow around a black dot in a picture is a pixel without a valid colour: look for a negative number under `pow()`.

## Settings

- What the player can choose lives in `Settings` (static variables, saved at once) and in a tab of `SettingsMenu`.
  Build menus from `MenuStyle`, so that mouse, keyboard and gamepad all work.
- The owner's rule for the camera: the view the player sets stays until the player changes it. Whatever moves it by
  itself must be a setting that is off by default.

## Sound

- All sounds in `assets/sounds/` are made by the scripts in `tools/audio/` (Python in `tools/paris/.venv`): `engines.py` cuts the engines from recordings (90 s, or
  a few names), `recorded.py` the doors, starters, horns, crashes, voices and steps, `effects.py` (cars) and `city.py` (30 s) work out the rest. Recordings are downloaded
  the first time. Never edit the files; change the script, run it, and let Godot import them (`--headless --import`).
- A sound that is not imported makes a car silent. That happened to all new engines after a pull (2026-12-26: "the R5 and the BX are almost silent"), so
  `ensure_imports.ps1` checks the sounds too. When something can't be heard, look for missing sounds in the game's log before you touch any level.
- Whoever works on this may not be able to hear. Check spectrograms and levels per third of an octave against real recordings,
  record a car or a place in the game (`tests/record_car.gd`, `record_city.gd`, headless), and let the owner judge.
- Levels: a car passing 10 m away is at about −25 dB (A-weighted). A full terrace next to you lies at −28, a street with only
  distant traffic at −35, a quiet quay at night at −42. Steps and birds only have to stand out where it is quiet.
- `CitySounds` finds its places in `assets/paris/sounds.bin` (`tools/paris/sounds.py`, 8 s, runs on its own once the map is baked).
  To add a variant of a sound, add a file with the next number: `Sound.pick` counts them. Recordings must be CC0 or public domain.
- The engines were worked out from the gas in the pipes until 2026-12-26 (git: 6aa14cfd9) and never lost the ring of an electric toy. Now they are cut from CC0
  recordings of the same engine or its nearest relative. To add one, put its sweeps into `SWEEPS`: moments and engine speeds read from a spectrogram, right to a tenth.
  Then draw the unrolled sound with the engine's half orders up the side: a sweep that is followed well gives straight lines on whole numbers. Lines at 0.75 of where they
  belong mean a wrong speed or a wrong number of cylinders (the "Jaguar six" was a V8: 5, 8, 11 and 13 are the lines of one side of an American one).
- A microphone in the cabin leaves nothing above 1 kHz (`MUFFLED`), and a car without treble seems silent on small speakers, whatever its level in dB(A).
  `air` fills it up from another recording, and `behind` draws every loop to the balance behind a real car: about −6 dB at 1 kHz, −9 at 2 kHz, −14 at 4 kHz.
- Pieces from different moments of a drive differ in balance: joined into a loop they pulsate. `steady` evens that out; a loop should stay within about 1 dB.
- Steps, knocks and other blows built from a few ringing tones sound like toys ("chopsticks hitting a piece of tupperware"): one note
  stuck out by 12 to 14 dB, in real steps it is 4 to 7. Look for a CC0 recording first. The Internet Archive has the film sound effects of
  the USC and Sunset Editorial collections ("Red Library", "Gold Tape", "SSE Library": steps, cars, doors, ambience), all CC0.
- **A new car needs a fitting sound profile**: pick one of the engine families in `ENGINES` (`tools/audio/engines.py`,
  5 RPM anchors each — `rolltop`, `twin500`, `cleon`, `small4`, `xc4`, `tourer4`, `coupe`, `flat4`, `inline6`, `flatv8`, `v8sport`,
  `landau`) or add a new family if the real engine's cylinder layout/architecture is distinct. In `VehicleFactory.PRESETS`,
  set `sound`, `loops` (= `speeds` in `engines.py`), decoupled `horn`/`door`/`starter` sets from `recorded.py`, and
  optional zero-cost per-car shaping (`pitch`, `tone`, `crackle`), plus `idle`, `redline` and `gears`. A test checks
  every loop seam, whole-turn sync, horn/door/starter presence and gear progression.
- The loops of an engine play in step in one `AudioStreamSynchronized`, so each must hold whole turns of the engine at
  `REFERENCE` rpm. Four samples of the start follow the end of every loop, because the player reads a little further.
- A starter's recording catches after 0.6 s (`CRANKING` in `recorded.py`), just when the game's engine does (`Drivetrain.CRANK_TIME`): change both together.
- `Drivetrain` is for the ear. Only the player's car feels it: the pull drops for 0.24 s at each shift.
- Crashes come from changes of speed that the car's own forces don't explain (`Vehicle.knock`), not from contact reports.
- Everything in the world plays on the bus `Sound.WORLD`. `Sound.prepare` loads all files at the start: loading one during
  play costs a frame.
- Scripts that open a window: start Godot with `--audio-driver Dummy` (before the `--`), or the owner hears them. `bench.gd` mutes itself.

## Test and measure

- `run_tests.cmd` runs all tests, headless and in parallel, in about 2.5 minutes on the development PC (640 s of processor time). It starts with `tools/ensure_imports.ps1`,
  the check that `play.cmd` and `demo.cmd` make before they start the game, and stops if that fails.
  The check has Godot import cars, sounds, street signs and scripts with a new `class_name` if a pull changed them (5 s; without it, whatever uses the class does not compile).
  Part of them: `powershell -ExecutionPolicy Bypass -File tests\run_tests.ps1 -Only traffic,crowd`
  Only one run at a time on a PC: a second one waits for the first, whichever worktree it starts from, and says whose it is
  (a mutex in `run_tests.ps1`). The wait counts against a time limit, so run it in the background. Two runs at once need 11 GB.
  Benchmarks, bakes, Blender and single groups started with Godot directly do not wait: check that nothing else is running.
  Another agent's Godot processes made a run take 1.5 times as long.
- The run ends with its slowest groups, and a check that took over a second says so. All cores are busy: only less work makes it faster.
  Each line of `$groups` in `run_tests.ps1` is a process, longest first. Starting one takes 4 s, so a new car joins one of the two lines of cars.
  Paris has three groups: `paris` (the game), `paris_places` (jumps to streets and landmarks) and `paris_map` (what the bake wrote, without the
  game). Whatever looks at every chunk belongs in the loop of `_test_paris_map`: reading them all takes 15 s.
- `bench.cmd` measures frame times in a real window. Options: `--bench=drive|rush|crowd`, `--vsync`, `--secs=N`
  (all of them are listed in `tests/bench.gd`). Run it alone, never next to the tests or another benchmark.
  Browsers running alongside add hitches of up to 130 ms. To compare two versions, alternate them, several runs each.
- `tests/profile.gd` (headless) times the parts of a tick and the individual functions.
- Screenshots: `play.cmd -- --shots=C:/some/folder --shot-times=3,6 --hour=18` saves them and quits.

Traps met so far:

- A window opened by a background process makes Windows flash its taskbar button for about 8 s. That causes
  25–40 ms hitches every 0.53 s, even in an empty Godot project. The benchmark's warm-up waits for it to end.
- Godot's `TIME_PHYSICS_PROCESS` monitor is the maximum of the last second, not the current tick.
- The first launch after a shader change freezes for a few seconds while the shaders compile.
- Jolt's "maximum number of jobs" warning shows up when test groups run in parallel. It didn't when a group ran alone.
- The crowd and the traffic are random in most tests. If a test fails now and then, look for the real cause.
- In GLSL, `%` is undefined for negative numbers (on this card it wraps as unsigned). It put the shade of half the map
  192 m from where it belongs. Use `wrap()` from the `.glsl` files, and test with negative coordinates too: downtown has them.
- Never read a buffer back from the renderer (`MultiMesh.buffer`, `Mesh.surface_get_arrays`) on a worker thread: it waits for the main
  thread, which waits for the workers while loading. The game then hangs without an error.
- Code that runs on several threads at once must not join small arrays (`append_array([a, b, c])`) or read variables of another object in its
  loops (`f.eave`): both take a lock, and sixteen threads became slower than one. Fill arrays of the right size, in a method of the object that
  has the data (`ParisFacades.flat`). To find such places, time the same work on one thread and on all.
- Prepare occluder vertices and indices on workers, then create the `ArrayOccluder3D` in `CityChunk.show`.
  Creating several at once on workers can crash Godot 4.8 during a jump across Paris, even headless.
- Trees are the dearest thing in the distance. They come in four versions: near, far, tiny, and speck from 480 m on (`CityChunk`).
- Look at a screenshot of what you benchmark. Twice the car in the `drive` run stood still, once at the curb and once
  behind a wall in Paris, and the numbers looked fine. `drive` also needs `--demo`: `bench.cmd` adds it.

## The look of the game (`Look`)

Realistic since 2026-12-23. Other classes take their materials and meshes from `Look`. The first look (plain boxes, and
low-poly compact, sports and van models) was removed the same day: commit `22f6e2720` still has it.

- Both versions of a chunk come from the same data (`City`, `StreetLayout`), so they line up and the swap is invisible.
  Whatever gets added to the detailed one and can be seen from 130 m needs its far version in `ChunkBuilder`.
- Whatever stands on a sidewalk belongs in `StreetLayout`, which keeps the walkers' strip free (a test checks it) and
  gives it a collision box.
- Shop and street names are cells of `assets/surfaces/signs.png`, made by `tools/blender/signs.py` from `sign_names.gd`.
  Rebuild it after changing a name. Keep the names generic: no real brands.
- Street lamps light the city through a formula (`city_lamp_light` in `city_light.gdshaderinc`) that knows their
  positions: change `StreetLayout.LAMPS` in both places. The nearest ones are real lights (`StreetLamps`).
- Models come from `tools/blender/*.py` (Blender 5.3; people also need the MPFB add-on and its MakeHuman assets).
  Change the script and rebuild, never the `.glb`. Only CC0 sources, listed in `docs/CREDITS.md`.
- Cars: `carkit.py` holds what all car scripts share (and exports `far` and `tiny` LODs automatically via `run()`). A new model needs its own
  script, a preset in `VehicleFactory` (`model`, `seat` = the driver's hips, `lamps` = headlight distance from the
  middle; optional: `sag` = how far the springs sink, `level` = 1 for no body roll), a display name in
  `VehicleFactory.DISPLAY_NAMES`, a tier and base weight in `CarDistribution.CATALOG` (see `docs/CAR_DISTRIBUTION.md`),
  an entry in `TrafficManager.POOL` (1–3 pooled), colours, and a test group. Look at the light versions too (`mid`/`detail`
  36–68 m and parked 16–68 m, `far` from 68 m, `tiny` from 105 m): what gets mangled there needs a stand-in (`far_only`). Part ids (paint, chrome, lamps...) are listed in
  `carkit.py` and `car.gdshader`: keep both in step (`VINYL`, for padded roofs and seats, takes the colour of the paint; `PLASTIC` is
  the charcoal of bumpers). A test checks that the tallest driver fits under the roof.
- **Paint for every new or revised vehicle.** Follow [the paint rules](docs/VEHICLE_COLORS.md).
  Look up the vehicle and trim in [the full index](docs/VEHICLE_PALETTES.md), even when `Vehicles/` is absent.
  Reuse its researched paints in `docs/vehicle_colors.txt`. Exclude wrong trims, later colours and fleet liveries.
  Regenerate with `python tools/vehicle_colors.py` and check with `python tools/vehicle_colors.py --check`.
  Never hand-edit the generated palettes or pick arbitrary colours in spawning code.
- Build the body of a new car with `tools/blender/coachwork.py` and `family.py` (openings, glass, arches, seats and light versions in one go; `golf1.py` is a good example): one skin through the car's feature lines
  (`Line`: height and half width along the length), with the wheel arches, panes and lamps cut into it or laid on it. Trace those lines in metres from a side photo
  first and lay the result over the photo: a car is recognised by its outline, and boxes put together never got there. Lay it over a front and a
  front quarter photo too, through a camera solved from the wheels: from the side nobody sees that a bonnet is crowned or a nose too wide. The distance
  and the height of that camera matter (how far the wheels on the other side peek out tells both): guessed ones made a roof 4 cm and a bonnet 7 cm too high.
  Then look at it from behind and from above as well: narrowing the GTS's cabin to fit a front photo pinched its rear buttresses into a hollow trough, and no overlay showed it.
  Close to a step (the shoulder under the windows) the curve through the next lines sags: put a line right above the step and others halfway up. The sides of a cabin
  bulge, from sill to roof and along the car, so print the half widths over both: the GTS's grille lay in a dish 3 cm deep, which only its bent blades gave away.
  A windscreen pillar is a strip of even width between two straight lines (the screen's edge and the side window's): measure both lines first and let the corner of the skin follow them.
  The GTS's screen was laid on a corner that bowed outwards, and the paint left over between them made a wedge.
  In the light versions a flat patch on the coarse skin lets the paint break through: use `decal`, which follows the skin's own facets. Mark small features `fine` to keep them out of there.
  Never make a car by changing the numbers of another one's body: five cars built that way all came out as the same box (rebuilt 2026-12-25).
- Behind the side windows, where the roof comes down on the haunch, draw every line of the pressing as a curve of its own: the ridge beside the rear window, the hollow at the foot of the sail panel, the edge of
  the shoulder (`RIDGE`, `HOLLOW` and `shoulder` in `v8gt.py`; `sail` sets the lines between hollow and ridge by share, not by height). The shelf below the windows carried on to the tail left a trough beside the
  Vantage's rear window, and one smooth sweep from roof to haunch lost its lines. Look at it from above and behind, and in dark paint: pale blue hides creases.
- Every side of a car needs a photo of that side. The Golf had none from behind: its rear window came out 6 cm too narrow on each side, with round corners, and the exhaust on the wrong side.
  A number plate gives the scale of such a photo (British ones are 520 × 111 mm). Check too that all parts are from the same year: it had the lamps of 1980 with the chrome bumpers of 1974.
- Where the top of a body has an edge that wanders along the car (the raised rim beside the Golf's rear window), give `Coach` a function for `across`, so that columns follow it.
  A bumper with a deep ledge folds over itself in its corners: give `wrap` a second path (`inner`).
- Photos that all look at a corner from 45° cannot tell the width of a car from its length: four of them agreed on a tail for the 205 that was 3 to 6 cm off. Add one from the side with round wheels
  (both edges of both rims pin its camera), one from straight behind, and both rear corners of the same car.
- Lay out a lamp that turns around a corner by the length along the skin (`around_corner` in `hatch205.py`). Through a board at 45° its far end was crowded together and its panes came out ragged.
  Its glass is straight from top to bottom while the skin bulges, so let it clear the skin (`pane`). Where a panel turns the corner within a hand's breadth, give `Coach.cols` a list with columns close together there,
  for the light versions too: without it the far 205 lost its red lamps.
- A rubber seal that faces the sky mirrors it and looks grey in `TRIM`: use `rubber=TIRE` for rear windows. Rear fog lamps are `RED`, not `TAIL`, or they light up with the brakes.
- `glaze` rounds the frame of a window. Square corners (the Vantage's rear window) need a strip per side, and seen from behind a side is much shorter than along the slope of the glass.
- A cut can delete the whole body, leave a piece of its tool standing (a flap 10 cm long behind the Renault 5's number plate) or leave a hole, without an error from Blender. `cut` stops the build for the first two. Usually a point of the outline misses the skin (a windscreen corner just outside the pillar or the roof), the skin folds over itself, or a slope
  starts exactly on the skin (`lift` in `pocket`). Sometimes only the order is wrong: cut the screens before the room. Apply the cuts one by one and count the open edges after each. Dark patches seen through a windscreen are holes in its glass: something of the bonnet stood before it.
- Where a nose dips between bonnet and wings, set `valley` on the `Coach`, or its end panel folds. A `warp` that sweeps the corners back must start evenly along the car: with a soft start the skin turns hollow just behind the corner.
- Painted hollows (the Vantage's lamp bowls) come out black, because the baked sky knows no light from their own walls: give their least value with `bright` in the `Spec`.
- Lamps with straight edges: use `square_lamp` (`coachwork.py`), which lays every point of rim and glass on the skin. A straight box behind the lenses cuts through them
  where the nose is raked or swept, and skewed the Renault 11's. A lamp that looks like a wedge means the nose is wrong: the BX's face had to be raked up to a sharp bonnet edge first.
  A grille's shell stands 1 to 2 cm ahead of the lamps, not 4, with its bars in a hollow of the body (`pocket`). Hollow the body behind grilles and lamps anyway:
  in the `mid` version its paint breaks through thin panels.
- The tail of a square car is straight: let the roof's crown run out evenly down the rear window (`top` in `bx.py`), bow the end panel by 1 cm and not by 7, and take the centre line
  straight to the edge instead of rounding it off. The BX's drooped and curved all around until 2026-12-26, which its side view didn't show: look from a rear quarter and from above.
  `wrap` folds rows that lie deeper than the radius of a crisp corner; sweep such a bumper with corners of its own for every row (`around_tail`).
- Measuring a car from photos: mark the same 20 or so landmarks in three to seven photos and solve all cameras together. Pin the scale with what is known (wheelbase, width over the tyres, overall width),
  and the focal length of a phone (about 0.76, 1.5 or 2 × the picture's width), or a camera drifts to infinity. What a side photo shows as the outline lies at the side of the car on the roof
  and in the middle on the bonnet: read each point at its own distance. If all photos agree but one, that one's camera is wrong, not the car.
  Side photos say nothing about width: every side view of the Renault 5 matched while its cabin was 5 cm too wide on each side. Mark the corners of the side windows, the door
  button and the bonnet's joint in the quarter photos too, and look at the outline of the far side there. The car is symmetrical: a corner of the tail marked on both sides of
  a left and a right quarter photo is seen four times, which gives its place and the depth that landmarks on one side leave open.
- Flush lamps (`face` in `r5.py`): one dark hollow behind lamps and grille together, the glass 4 to 5 mm below the skin, and a frame of a few tenths of a millimetre. A plastic bumper that wraps around is a
  thin skin on a grid (`Bumper` in `r5.py`: outline from above, profile, height of the ends, hollows for lamps), not a bar with things stuck on it.
- **Every car wears its real badges** (the owner's decision, 2026-12-25; before that they were plain bars and rings): the maker's emblem, name, model and trim
  of the reference vehicle, where the photos show them, and the same name in `VehicleFactory.DISPLAY_NAMES`. They are drawn in `tools/blender/badges.py`
  (`blender --background --python tools/blender/badges.py -- - --sheet out.png` shows them all), not cut from photos. `spot` finds the place on the skin; `word`, `label` and the emblems go on it.
  Use satin `RIM` for an emblem in a grille, because mirror chrome turns black there, and `shadowed` or `label` for bright letters on pale paint. Keep badges off seams and handles.
  Where the skin bends sharply, lay a flat `label` a few millimetres proud of it, or its ends sink into the paint. Enamels are the parts `BLUE`, `RED`, `YELLOW` and `GREEN`.
  UV.y marks emblems (1) and lettering (2). From 16 to 68 m the emblems are simplified by themselves and the lettering is left out: counted with the body, it pushed
  the Lincoln one step coarser and the paint broke through its lamps. A new emblem function needs `@emblem`; a test checks that every car has its badges and keeps the emblem.
- `AMBER`, `TAIL`, `HEAD` and `LAMP` are lamps, not colours: they light up. Never use them for a badge, a stripe or a hub (the Lauréate's red coachline glowed with the brakes). Red paint is `RED`.
- Under every car lies a dark patch (`car_ground.gdshader`, `Look.add_under_car`): without it cars seem to float.
  It lies flat at the height of the street or the sidewalk (`City.CURB_H`, written out in the shader).
- The owner dislikes rounded 1990s cars; 1970s and square 1980s shapes are welcome.
- Cars are "inspired by" real ones, never exact replicas (the owner's choice, 2026-12-23, to stay clear of copyright
  and trademark trouble). Give each a few clear differences of its own (trim, bumpers, rear lamps, wheels), but keep the face recognisable: the owner had an invented grille replaced.
  Badges, make and model are the exception: they are the real ones since 2026-12-25 (see above). That is worth another look before the game is ever published. Shop signs stay generic.
- Commit the `.import` files: they hold settings that matter (compression, normal maps, no LODs on the tree,
  no compression for `sky.exr`, which would take over a minute to import).
- Walking and running are generated by `tools/blender/gait.py` from measured human gait, with the foot on the ground
  locked to it. The clips of the animation library lunge: don't go back to them. The game sets the pace from the speed
  (`Person.move`), and a test checks that feet don't slide and hips don't bounce.
- Axes: Blender -Y is +Z in Godot. People face -Y in Blender, cars +Y.
- glTF vertex colours are linear in Godot.
- Without a renderer (tests), meshes can't be baked from a skeleton and MultiMesh transforms read back as identity.
- **Light comes from `CityLight`**, not from Godot: every material ends its `fragment()` with `CITY_LIGHT`
  or `CITY_LIGHT_MIRROR(x)` from `shaders/city_light.gdshaderinc`. A material without it (StandardMaterial3D too)
  gets a flat ambient colour. New kinds of large objects must be painted into the height map (`ChunkBuilder._picture`).
- Sun shadows reach 100 m (`Look.SHADOW_REACH`); beyond, buildings shade the city through `CityLight`'s shade map.
- Measured and dropped because of their cost: SDFGI (1.7 ms, 340 MB and the slowest frames), sun with an angular size
  (1.1 ms), blended shadow splits (0.3), Godot's sky reflections (0.5), SSIL, subsurface scattering.
  Near people and cars cast the shadows of their light "far" meshes.
- `bench.gd` has `--without=ssao,glow,shadow` to see what a part costs. Changing a shadow setting while the game
  runs makes the driver build new shaders for seconds: compare separate runs instead.

## Git

- Commit each finished piece of work on `master` once all tests pass, without asking (the owner's choice, 2026-12-23).
  One commit per piece. Don't commit unfinished or failing work.
- The remote `origin` is on GitHub. Ask before pushing.
