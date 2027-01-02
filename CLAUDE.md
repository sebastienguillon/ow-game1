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
- **CPU simulation & O(1) startup:** any table that grows with map area (parking transforms, street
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
- **People look out for the player's car only** (`PedestrianManager._watch_out`, a quarter of them per tick). Whoever changes how they walk must respect `_pause` and `_aside` (off the path: the way back leads
  over `_home`, never straight to the next goal, or they walk along the road). A car that keeps to its lane must frighten hardly anyone. Check with `tests/reckless.gd` and `_check_wary`. In demo mode
  an AI is at the wheel, and parts of the code treat such a car as harmless: take it out first (`evict_driver`) to measure what a player does.
- **Who walks without a skeleton takes the ground's height every 3 m** (`_look_ahead`, `LOOK_AHEAD`), and walks straight from one to the next. Until 2026-12-29 it was one height per point of the path, and one in ten pieces is longer than 15 m: on a slope people hung as much as 3.6 m in the air.
  The test `_check_feet` (group `budgets`) watches them on the steepest streets.
- **Drivers swerve for the player's car** (`AIDriver._avoid`, only cars with a body). `_aside` moves the point they steer for beside the path, and is 0 otherwise, so `buses.py` still holds. Lessons: a car that
  brakes hard can't turn, and a driver who changes sides on the way crosses in front of the player. Before a bend everyone seems to head for the other lane (`SURPRISE`). Check with `tests/head_on.gd`,
  also with `--beside=-3.2` (nobody should mind), and `tests/flow.gd`, several runs each: one run scatters by 10%.
- **Everybody lets the siren through** (`Vehicle.on_call` of the player's car; `TrafficManager.siren`, `AIDriver._give_way`, `_find_side`). It uses the same `_aside` as swerving, and the alarm of `_avoid` goes first.
  Lessons: a driver who stops although other cars fill the room beside them blocks the siren for good (`gap_around`); so does one who stops just past a junction with somebody still inside it (`_followed`), or who waits for a way out that
  is full (`ParisDriver._turn_off`). Two who drive side by side need a rule for who falls back (`beside`). Whose lane shifts away from the curb must steer for the curb and not for the lane (`_widens`), or they stand half a metre too far out. Beyond 16 m from the player parked cars have no body: ask `ParisParking.room_beside`, not the physics.
  `TrafficManager._kept_free` holds the junctions on its way; whatever lets somebody into a junction must ask `holds`, and crosswalks `can_cross`. Check with `tests/siren.gd`, with and without `--quiet`, at several places:
  the same seed gives the same traffic, so both runs can be compared. `--tell` says what holds the truck up.
- No allocation in per-tick code where it can be avoided: reuse queries, arrays and bodies (see the pools).
- Everything that moves is updated in `_physics_process` and interpolated by the engine.
  After a teleport, call `reset_physics_interpolation`.

## The map is Paris in 1984

The owner's decision of 2026-12-24, after a trial. The invented city stays as an option (`--city=invented`), with its tests.
Done since: a first car that belongs there, parks, trees, cafe terraces, the area grown west to the Louvre with its churches and
palaces, the sounds of the city, the area grown east to the Marais and Canal Saint-Martin, then south to
Montparnasse, the Panthéon and the Jardin des Plantes, then north past the stations to the Batignolles and Montmartre, Gare Saint-Lazare, the
outdoor stairs, the street names of 1984, then the area grown east again to the Bastille, the Gare de Lyon, La Villette, the Buttes-Chaumont and
half of Père-Lachaise, then south again to Bercy, the Butte-aux-Cailles, Alésia and the Porte de Versailles, then west to Passy, Auteuil, Javel, the
Porte Maillot and the edge of the Bois de Boulogne, with the landmarks of the west, then north and east in one piece to Levallois, Clichy, Saint-Ouen, Aubervilliers, Pantin, Bagnolet, Montreuil and the edge of
the Bois de Vincennes, with La Villette, Charonne and the Nation, then along the southern edge from Issy over Montrouge and Gentilly to Ivry and Charenton, then the whole ring road with the two woods, the Bois de Boulogne down to the Seine and the
Bois de Vincennes with its castle, then the suburbs on the other side of the Seine and around both woods (2026-12-31): La Défense, Puteaux, Suresnes, Saint-Cloud, Sèvres and Billancourt in the west, Romainville, Montreuil,
Fontenay, Nogent and Joinville in the east. All of Paris is there and a good part of what lies around it (177 km², 19 × 10.4 km from end to end). The map is not a rectangle: its outline follows a line the owner drew,
and the holodeck fills the rest.

- `City.paris` (a `ParisMap`, or null in the invented city) switches everything. `scripts/paris/` has a version of each part that depends on
  the grid: chunks, detail, roads, drivers, traffic, people, parked cars, lights.
- **[docs/PERIOD_DETAILS.md](docs/PERIOD_DETAILS.md) lists the small things that would say 1984** (yellow headlights, prices in francs, TV aerials, post boxes...), with what is checked, where to start and what would be too late for that year.
  The list is open: whoever works on one of them adds ideas of their own, keeps its state up to date and takes every price from its table. Look there too before inventing a sign, a poster or a thing on the street.
  Real brands are fine on adverts and posters, political posters are not (the owner's decision, 2026-12-29).
- **`assets/paris/` is made by `tools/paris/bake.py`** (Python in `tools/paris/.venv`; `fetch.py` downloads the data first,
  about 5 GB, not in git). Never edit those files; change the script and bake: `bake.py` does everything in 50 minutes on an M4 Max with `BAKE_SHEETS=8`,
  `bake.py terrain` (or `buildings`, `roads`, `export`) goes on from that step, `bake.py around` only makes what lies beyond the
  area. Each step's file starts with what it does. The files are not in git: see the next point.
- **The baked map is not in git** (the owner's decision, 2026-12-30). It travels in some 320 packs as files of the releases of [ow-game1-map](https://github.com/sebastienguillon/ow-game1-map), a repository that holds nothing else, and `assets/paris.packs` names the version of each pack that belongs to the code. `tools/map_files.py` does all of it
  (its first lines say how; `tests/map_files_test.py` tests it):
  - `python tools/map_files.py get` after every pull, merge or change of branch, and in a new worktree. `play.cmd`, `demo.cmd`, `editor.cmd`, `bench.cmd` and `run_tests.cmd` do it by themselves; whoever starts Godot directly must do it (the game warns, and a check in `paris_map` fails).
    What another worktree on the same machine has is copied from there.
  - After a bake, or any script that writes into `assets/paris`: test, then `python tools/map_files.py put`, then commit `assets/paris.packs` together with the code. Without `put` nobody else gets the new files, and git says nothing. `status` says whether something is left to publish.
    `put` uploads only the packs that changed, and needs `gh` logged in. It is a kind of push: ask the owner first, as with any other.
  - `get` never overwrites what was made here and is not published. If a merge brings another version of the same pack, it stops and asks: `put --mine` or `get --theirs`.
  - A merge of two branches that changed different sheets settles itself. Where both changed the same pack, git marks a conflict in `assets/paris.packs`: keep one line of the two, run `get` (`--theirs` if your own files lie there), and make the table again with its script, as the points below say for each.
    Two lines that stand next to each other can conflict although each side changed only one of them: take the changed one of each.
- **`extent.py` says how large the map is**: `AREA`, the rectangle around it in whole sheets, and `OUTLINE`, a drawing of it in squares of 200 m. Sheets and chunks outside don't exist (`SHEETS`, `CHUNKS` in `bake.py`,
  `ParisMap.sheets()` in the game). To add a corner, draw more squares. Only a new column in the west changes the numbers of the chunks.
  `METRO` beside it is the map as it was before 2026-12-31: `network.py` lays out the lines of the métro as far as that one reaches, unless a line stands in its `WIDER`, as lines 9 and 10 do.
- The map is baked in 230 sheets of 1000 × 800 m, three at a time by default (`BAKE_SHEETS`), each with a margin of 160 m that must give the same result as in the neighbour.
  A sheet judges a face by the part it sees, so `seams.py` settles differences after the step ground. Every bake ends with `seams`, which lists what is
  left: a few harmless places (two on 2026-12-26), never a long edge. The test `_check_sheet_edges` measures the finished ground on both sides of every edge. `bake.py terrain 2_1` does one sheet only. If that changes a lane or a parked car anywhere, their numbers change and it writes all sheets again. A step starts new processes that read the scripts again:
  do not edit them while one runs. Each process does one sheet, and it must stay that way: `grounds` in `woods.py` and `pitches` in `parks.py` keep what the window of their
  first sheet held. A quicker export with ten sheets per process moved the bushes of both woods, in 400 chunks. To go on working meanwhile, bake in a copy of `assets/paris` and `tools/paris`, and bring the result back (without `.installed.json` and `.version`).
- To correct a few places after a full bake: `bake.py ground 11_2 11_5` does these sheets and then all roads (20 minutes if lanes or parked cars change their numbers). If a table that holds for the whole map changed (`GONE`,
  `SCRUBBED`, `PAVING`, the streets), delete the `whole` file of the work folder first. If only these sheets were written, export their neighbours in the east and the south too: they take over the heights of the common edge.
- `open_streets` drops hand-drawn walls too: those that the line of a street crosses, those with roadway along most of their outline, and short ones (outline under 30 m) within 3 m of a bridge. Look there first when one doesn't show up,
  and give a wall between two roadways a strip in `SCRUBBED` as its foot (the ramps at Conflans).
- After every enlargement, compare the heights of the ground (`ground_i_j.bin`) with those of the map before: whatever changed in the old part needs a reason. A rule written for new streets had laid the Pont de Bir-Hakeim 1.5 m too high.
- What lies beyond the map (`around.py`) has a `later` of its own for towers built since 1984, and cuts off peaks of the ground: the scan takes the roof of the Grande Arche for the ground, which stood behind La Défense as a white pyramid 100 m high. `bake.py around` makes it anew in three minutes, on its own.
- Two sheets work out the heights along their common edge apart. At the export each takes them over from its neighbour in the west and the north (`seams.rims` saves them after the
  step terrain, `seams.meet` applies them). Whatever puts ground of its own on an edge later (the floor under a landmark) must take them from there too (`pave`, `Everywhere`).
  Where the neighbour's nearest point lies on the other side of a wall (more than 0.6 m off), `meet` looks along its row of the same kind of ground. Two gaps in the lanes came from that.
- Chunks come and go with the player (`ParisMap.read_chunk`); `ParisAround` shows the light version of those that are not there. It draws
  a whole sheet at a time (`far_i_j.bin`), and the shaders leave out the loaded chunks (`patchwork.gdshaderinc`, a mask with a pixel per
  chunk): as 400 pieces of their own the distant chunks took 1,100 draw calls and 2 ms of the processor in a view across the city. A chunk is
  drawn exactly once; the test `_check_far_side` watches that. After a jump the player waits until the ground is loaded.
- What is far away must be simple: a pixel is 0.6 m wide at 600 m. The trees out there have a third of their leaf cards, larger and flat
  (`Look.far_crown`; saves 2 ms of the graphics card), and famous buildings lose what is smaller than a pixel (`SIMPLER` in `bake.py`).
- To enlarge the area, update `extent.py`, `WHOLE` in `around.py`, `AREA` and `DISTRICTS` in `fetch.py`, and then `GARDENS`, `PARKS`, `LATER` (built since
  1984), `OURS`, `SCRUBBED` (streets rebuilt since) and `REOPENED` (closed to cars since) in `ground.py` and `parks.py`. Compare every sheet with
  the photo: gardens in the middle of avenues, courtyards and bridges are where the survey says least. Shapely lets go of Python's lock: use threads (`on_cores`), but split huge shapes first.
  Run `fetch.py` again, then a full `bake.py`. The width of `AREA` determines the chunk numbers in every far mesh, and new street names can shift the plates on any sheet.
  Look up what the new streets were called in 1984: `THEN` in `street_things.py` has the renamed ones, `NAMELESS` those opened or named since (no plate).
  `street_things.names_picture` picks the column count for `names.png`. The shader divides the texture dimensions by the plate
  size (256 × 132). If that size changes, update `paris.gdshader` too. Reimport the texture before checking street signs.
  One picture holds 7,936 plates at most (16,384 pixels each way), so the names beyond that are in `names_2.png` (`ParisPlates` gives each chunk's material the right one).
  `plates.txt` fixes the number of every plate: add names at its end, never remove lines, or all chunks change. `names_since.py` lists what the
  city's register says about names given since 1984.
- The heights and the light of the streets have a pixel per metre in the 3 × 3 sheets around the player (`ParisMap._follow_street`) and one per 4 m beyond. That second picture and the plan for the minimap
  (33 MB of video memory for 19 × 10.4 km) are the last things that still grow with the map, with the city from afar. Graphics cards stop at 16,384 pixels: at 2 m per pixel the plan reaches 32 km.
- `overview.py` makes both pictures from the finished sheets (`overview.bin`, under a minute, every bake ends with it). Run it on its own whenever a sheet changes, a merge too: the test `_check_overview` compares them.
  It compresses the plan itself, because `Image.compress()` only works in the editor. In the exported game it fails with no more than a line in the log, and the plan took 140 MB of video memory (2026-12-27).
  So start the exported game too after a change to what is loaded at the start: the project alone does not show such faults.
- `street_list.py` lists where every street with a name lies, for the GPS (`streets.bin`, 6 s, every bake ends with it). Run it on its own whenever a sheet, a lane (`circles.py`) or a street's name changes, a merge too: the test `_check_streets` compares it
  with the map. A street is listed once per town, with its arrondissements. The towns' outlines are in `towns.json`, made by `districts.py` together with `ParisDistricts`: run that again after an enlargement.
- `map_names.py` works out where the name of each street can stand on the big map (`labels.bin`, 21 s, every bake ends with it; it needs no raw data). Run it on its own whenever `street_list.py` must run: the test `_check_map_names` compares it with the map.
  `street_at` in `map.bin` can't tell where a street is: it gives every place within 60 m the nearest name, and the name of the expressway landed in the Seine. What the plan paints as street within it can.
  A name needs a stretch that is as good as straight at the scale one looks at, so each street has several, from long to short, and the width of a street forgives a bend (without that, the boulevards lost their names from close by).
  `MapNames` picks among those in view, the largest streets first. It must stay stable while one drags the map: its grid of what is taken moves with the city, not with the window.
- The height to stand on is in `ground_i_j.bin`, one per sheet, read when the player comes near (`ParisMap.follow`). Nothing that grows with the map may
  go into `map.bin` or stay in memory without need. A chunk's number (`number_of` in `bake.py`) doesn't depend on the size of the map.
- The scan shows the ground of today. What `terrain.Levels` calls `strange` (more than 0.6 m off the ground around) is taken for a building site and
  smoothed away, but never beside a street that rises evenly (`along_streets`): on the slopes of Belleville two streets lie next to each other with 5 m in between.
  A wall in the middle of what the survey draws as one roadway is cleared away, and the ground runs down in between: give it a strip in `SCRUBBED`, 1.4 m wide, to stand on (`north_east.py`, Rue Jules Auffret).
  Never lay `PAVING` over the end of a bridge: the ground under the deck goes with it. Keep hand-drawn walls off the edges of the sheets (z = 0 at the Porte de Montreuil).
  By hand in `ground.py`: `RAMPS` (a street from a to b, with the heights of the ends if the scan has neither), `LEVELLED` (platforms built since), `RETAINING` (walls
  between two grounds that the survey lacks), `WASTE`, `CLOSED` and `SHORTER` (streets that lead below the ground), `GAPS` (new houses across a street).
- Faces are painted in an order that does not depend on how much of one a sheet sees (`nested`). Keep it so: sorting by size gave two sheets different heights.
- Over the railway yards the ground scan can follow the track bed under a road. Check the deck scan and join the two
  approaches with `RAMPS` in `ground.py`. The visible tracks use the finished ground triangles in `bake.station_tracks`.
  The metro in the open air (line 2 from Barbès to Jaurès, line 5 at Austerlitz, line 6 on the Left Bank and at Bercy) follows the 3D rail survey: `LINES` in
  `metro.py`. In its cuttings (`TRENCHES`) the walls of the ground serve as parapets. The register's heights of line 6 are up to 2 m off: compare with the scan. The station buildings are
  excluded from ordinary houses in `ground.LATER`. Keep the piers clear of turning traffic and pedestrian paths.
- `overpasses.py` puts a deck wherever a railway or the ring road passes over a street (the register's position "1"). Its heights come from the scan of the surface (`on_top`) where that
  meets the ground at both ends and is no steeper than 8%, or else from the register, corrected by the scan beside both ends: on its own the register was more than 1 m off for 113 of 419 decks.
  A slip road that is gone since and lay across a bridge goes into `GONE`, which `overpasses.py` heeds too: one of them left a step of 0.8 m on the Pont de Conflans.
  Walls that pass under a deck end 0.4 m below its top (`beneath` in `terrain.py`): with the usual parapet of 1 m they stood across the ring road above. A track that belongs to no bridge of 1984 goes into its `TOO_HIGH`. The ring road's viaducts are cut out of the halls under them (`RING_ROAD` in `ground.py`).
- `west.py` holds the tables of the west for `ground.py`: the ring road in its cutting with the covers and bridges over it (`BRIDGES`, `WALLS`, `MOUTHS`), the bridges of the Seine
  (`SEINE`), and what was rebuilt since. `VIADUCT` is where the scan took the ring road's viaduct for the ground: `overpasses.py` puts the deck there.
- `north_east.py` holds the same tables for the north and the east, from Courbevoie to the Porte de Bercy, and some that `west.py` has no need of: `GONE` (pieces of street in the register that didn't
  exist; `EMPTY`: paved, but nobody drives there), `GAPS` (houses built across a street since), `OVER` (a small street's bridge over another street: `overpasses.py` draws it, without traffic, and the street below stays the ground), and `BRIDGES` that carry the
  heights of their two ends (m above the sea) where the scan has neither. A ramp wins over a `LEVELLED` place, and that over a former quarter.
- `south.py` holds them for the southern edge, from the Porte de Brancion to the Pont de Charenton, with `SHOAL` (where the scan has the bed of the Seine or a piece of a bridge metres above its water). `south_yards.py` lists the lost
  quarters there (Ivry, the Fort d'Issy, the first Stade Charléty, the Glacière), as `north_yards.py` does for the north. `DRY` names two bridges over a street instead of water (the Poterne des
  Peupliers and Rue Pierre Masse): they are decks with a floor in `UNDER` like the bridges over a quay, or the street below would be an open cut. `ends_of_bridges` in `terrain.py` must leave them out, or it lifts that street to the deck. `woods.py` has a third: the road to the Pont de Suresnes over the Allée du Bord de l'Eau. A street that gets its cars back can show that a bridge over it was never built: its lanes then climb over the road above (`_check_lanes`). The Pont de Conflans crosses the motorway too, so its decks
  are cut out of the tarmac. `VIADUCT` holds pieces of the ring road that the register has at street level, though they are a viaduct: the ground there was a hill as high as the deck.
  Every line of its `RAMPS` is in its `SURE` too. A ramp over a railway lies metres above the ground around, so `strange` threw its heights away again without a word: the test for lanes off the ground found eight of them.
- The survey draws the ends of tunnels and what lies below a street as lines across it, and has no curbs where a crossing or a whole street was raised since 1984. Both left sidewalk across the roadway, so that cars
  drove over curbs at 2,400 places. `strips` and `plateaus` in `ground.py` carry the roadway on. Where a cover of the ring road has its kinds swapped over a longer stretch, pave it by hand (`SCRUBBED` and `PAVING` with the same outer
  edge, or a curb is left between them). The test `_check_curbs_in_lanes` counts what is left.
- The Seine has two levels, because of the dam at Suresnes: `WEIR` in `ground.py` and in `ParisMap` lists where the upper one ends, in steps along the dam. Change both. `monuments_woods.py` draws the falling water along the same line.
  What lies above the water is judged at every point (`river_of` in `classify`): with a single level for a face that reaches across the dam, a strip of the river at Longchamp became a garden.
- **The ring road is a road of its own** (`ring.py`), not made from the ground like every other street. The register has its lanes, but only roughly how high they lie. `solve` works out heights for the whole ring and its slip roads at once,
  from the scan where the road sees the sky, the register's heights where it doesn't, and the room that every bridge and arch leaves (`below`, `mouths`).
  Each piece has a level: `GROUND` (the ground itself), `DECK` (a viaduct: `Span`), `UNDER` (a tunnel or an underpass with its own floor, walls and ceiling, below the ground one walks on) or `CLOSED` (nothing there to drive on).
  Whether a tunnel is open depends on both its ends: `mouths` takes the arches from `ground.MOUTHS`, which used to be dark walls, and `opened` says which of them have a road behind them. To open or close one, add or move its line in `MOUTHS`.
  - Lanes, joints, slip roads and the gaps between two carriageways come from the same file (`rows`, `joints`, `turns`), and `roads.py` only adds them to the network. `lane_fast` in `ParisRoads` marks them: no crosswalks, no parked cars,
    no pedestrians, and drivers go as fast as the road allowed in 1984.
  - `tests/ring_check.gd` drives a box along every lane of it, in the group `paris_map`: a road below, room above, nothing across. It also compares the road with itself every
    half metre (`_feel`): the lanes take their heights from the ground, so a comparison with them shows no step. `tests/ring.gd` lets the AI drive a car around (`--way=0|1 --part=3 --of=10`; a lane's
    chain ends in the south, so the circle is put together from several). It names every bump and every place where the car gets stuck, and goes on behind it: both ways in ten parts each, seven at a time, take a minute. Drive all lanes (`--lane=0|1|2`), and the slip roads and
    motorways too (`--slips --part=3 --of=40`): the worst wedge of all lay across the A1, where the ring's own lanes never come.
  - `solve` also ties roads together that share their lanes (`side_by_side`): a slip road and the ring worked out apart lay up to 2.4 m apart where one leaves the other.
    Between two that only lie near each other, `Field` goes over from one height to the other in the gap between their lanes. Weighted by the distance to their middle lines, a narrow slip road lifted the edge of the
    wide road beside it by 0.3 m, and the leftmost lane had twenty bumps. A road has no say beyond its own end (`past`): the end of a low one
    pulled the ring's deck at the Porte de la Chapelle down onto the A1. `in_strips` cuts the triangles of decks, floors and ground along the edges of the lanes, because the change happens within a metre.
  - A tunnel is drawn as one shape (`Span`), cut back to the outer face of its arches (`gates`: only those it goes through itself, or an arch 20 m away cuts it short). `doors` are its openings. The survey's wall may stand up
    to 4 m before the arch in our tables: `fit_all` moves every opening to that wall, and `cover` works out the ceiling, which must stay under the street above.
  - All of this happens at the export (`cut`), on the finished ground of each sheet: `level_off` lifts streets that lie too low above a tunnel ("a street above a tunnel raised by") and pushes the ground that lies in it below its floor.
    `surface` knows how high every lane on the ground should be, and `smooth` gives the triangles that are more than 12 cm off that height, because heights beside a wall come from a little further away and left steps across the lanes. It looks at every metre of their sides, not at their corners alone:
    a long triangle between two carriageways left a step of 20 cm that threw the car 1 m up. Along the edge of a sheet (`edge`) every bit counts, or one of two sheets corrects a triangle and the other doesn't.
    Splinters of walls less than 6 cm wide go too: no picture, ray or box showed them, but they stopped a car dead at 80 km/h. Only the car's own contacts told (`contact_monitor` in a test).
    Where a high road runs beside a much lower one, `apart` leaves a strip of 0.7 m between them, or a triangle reaches from one to the other as a ramp across the lanes. A change there needs only a new export of the sheets with ring roads (62).
  - A viaduct takes its heights only from the stretches that lie on it (`Part`), not from whole roads: a slip road that later passes below it pulled its deck down by 6 m, and the car fell through.
  - A slip road that passes below a street beside the ring needs an arch at both ends of that street in `MOUTHS`, like the ring itself. Without them it counts as open ground and digs a slot through the street above: 15 streets
    had one in the first bake. The sign is a street that the scan has more than 3.5 m above the slip road. A single missing arch at the Porte Maillot made a tunnel of an open slip road.
  - In the register a slip road leads to the middle of the ring road, but cars change over earlier. `turned` widens the viaducts and tunnels where they do (from `ring_turns.pickle`, which `roads.py` writes), or cars hang over the edge
    or drive through the wall.
  - The cut at an opening leaves triangles a few centimetres wide that stand upright across the lanes like curtains. They stopped a car at four openings, and `cut` removes them at its end. It also levels the splinters of a slope between
    two lanes (`WEDGE`). Triangles a few millimetres wide throw a car 1.6 m up or stop it at 80 km/h, although no ray finds them, and it drives on afterwards: only "hit from 20 to 7 m/s" in `tests/ring.gd` tells. Where two openings side by side don't quite meet, `posts` closes the gap: a post 10 cm wide stood in the middle of the lane there.
  - At its ends a viaduct goes over into the height of the ground that follows, unless another road passes above or below there (`lonely`). The scan can have the ground higher than the deck: `lowered` pushes it below,
    and `overpasses.draw` leaves out walls and parapets that would stand across a lane (`driven`).
  - Houses in its way are cut out (`above_the_ground`): the survey has halls below the viaducts, which get the viaduct's height from the scan. The walls of a house above a tunnel end at its ceiling (`above_tunnels`):
    down to the scan's ground they stood in the lane where a slip road leaves the ring by the Parc des Princes.
  - An opening that stands askew leaves a wedge of the outer lane between its front and the road on the ground, which begins square to the lanes: `cut` adds it. Whether a road lies on a bridge (`bridge`) is judged by its lanes alone:
    judged by its full width, a slip road climbing beside the motorway became a viaduct.
  - Where a slip road meets an ordinary street, neither file used to care: `ring.py` ends there and `evenly.py` leaves its ground alone. Slip roads began up to 1 m above the street, and cars ran against the
    step or fell off beside it. The step roads now measures the street there (`meet_streets`, `ring_ends.pickle`), `met` lets the slip road rise from it gently, and `turned` keeps its parapets clear of cars that come from the
    street. So a change to the streets there needs the step roads before the export. Taking the step out in `evenly.py` instead only moved it a few metres.
  - A turn from a street onto a slip road takes its height from the ground until it is on the slip road's own viaduct (`onto`), and only where that is about as high as the street: the viaduct a slip road leads to can pass
    right above the turn, and at two places cars on rails jumped up 8 m and down again (the test `no turn jumps up or down`). A turn that swings out around the corner of a parapet and comes back too tight for a car is drawn by
    hand in `EASED`: the test's Fiesta got stuck in the one at the Porte Maillot.
  - Motorways end at the edge of the map. Traffic vanishes there into the pool, but the player's car in demo mode must not: it became a parked car with the camera still on it. `TrafficManager._turn_back` puts it on a lane that leads away
    (`_check_end_of_road`). A place more than 150 m from the focus is asleep: whoever puts the player's car somewhere must wake it (`process_mode`).
  - One must be able to drive all around in every lane. `turns` gives each lane of the ring a way on along it, also where the others only leave for an exit, and `without_dead_ends` in `roads.py` counts a lane that goes around in
    a circle (`CIRCLE`) as one that leads on: only the right lanes ever lead to an exit, so it had thrown out all others, 70 km of lanes, and 786 m at the Porte de Gentilly had none at all. A car driven along the lanes that exist
    never notices. `_check_ring` looks for a circle in both directions, and the step roads tells how many there are ("lanes go all around").
  - Where the register ends a viaduct a few metres too early, its embankment stands in the road below: `ON_DECK` in `ring.py`. `LANES` there has roads with fewer lanes in 1984, or with no room for as many.
  - `ring.pickle` in `raw/` is made anew when one of the tables it depends on changes.
- **Nobody gets onto the ring road on foot, and nothing grows through it** (`ring_edges.py`, the owner's request, 2026-12-28). One rule for the ring, its slip roads and the motorways, on the ground as on a viaduct: a concrete parapet along
  both edges of every carriageway, with an end only where cars leave or join. Where the two directions lie closer than `NARROW`, their parapets are one block (`between`), so there is a single kind of separator and no guard rail. A railing stands
  behind the parapet where the ground outside is about as high as the road (`fences`).
  - What the survey left between two parapets goes (`cleared`: low walls, curbs, gutters, bits of sidewalk): there is nothing but roadway. It must do every height for itself (`_clashes`) with borders the pieces share exactly, or hairlines of
    curb stand along the parapet. A tunnel's wall below may reach a hand's breadth through the road above: it ends under it.
    It leaves the lanes themselves alone (`ring.in_lane`), which `ring.cut` has made even: a triangle on the border of two roads took the lower one's height, and a lane leant over by 0.7 m. But it works right up to them, at their height (`meeting`):
    a strip of 5 cm left as it was showed as a dark slit along the lane. `floors` keeps off the lanes too, or it hangs out over them before a mouth. Stray ends shorter than 5 m are no parapet (`least` in `draw`).
  - Every mouth has a lintel of its own (`lintels`) around what is left of the survey's wall, with an upper edge that runs straight across every dip of the ground behind: the scan has the road below in places there.
  - The register's roads change their width from one metre to the next at a joint. `widths` lets both sides run into each other over 14 to 20 m, on viaducts too (but not from a viaduct to the ground: that opened a seam), and never covers the painted edge line. Whatever needs the edge of a road must ask it, not `half`.
    A line of the median less than 12 m long beside a much longer one is a stray, and a block between two roads more than 1.2 m apart in height is only the parapet of the higher one: as wide as the gap, it hung over the lane below.
  - `shored` builds one wall where holes lie less than 12 m apart: patches between the remains of the old one looked like a row of slabs.
  - `closed_to_walkers` keeps footpaths off the road and out of the places below a viaduct without room to stand: 18 km of paths ran under the viaducts, and where the deck lies right above the ground, people walked in its lanes.
    It works at the step roads (`footpaths`), the parapets at the export of the sheets with ring roads, and `Room` drops trees and lamps that reach into any deck, a railway's too (88 sheets).
  - Where two roads run side by side at different heights (a slip road above the ring beside the mouth of a tunnel), no single outline goes around both: one height for it was wrong for both, and the parapet hung in the air
    or was missing. `_clashes` finds these places, and there each road gets its own (`steps` draws one block if they are close). Whether an edge is left open is asked of what lies half a metre outside it (`goes_on`), never of the shape of the road's end.
  - `shored` closes the walls of the cuttings that `ring.cut` left in tatters (one could look under the city). It works only along the sides of a road and never where cars drive (`driven`): without that it walled up forty openings.
  - At the end of a viaduct one end of a parapet can lie right over the road below: a railing that took the ground's height there stood in the lane of the ring as a slanted sheet, and only a car driving that lane found it
    (`tests/ring_check.gd` did not). So drive all lanes and slip roads after a change here, not just the rays. Some ten gaps of a metre or two are left, beside the mouths of tunnels.
    `_jumps` leaves out whatever rises more steeply than any road: its two ends had taken their heights from two different roads. Ask `driven` for both faces of a parapet, or its tip stands 1 m from the middle of a slip road.
  - A crosswalk over a slip road is right where the slip road ends at a street. Where a single street joins it on its way to the ring road there is none (`ramps` in `roads.py`).
  - Changing `ring_edges.py` doesn't touch the lanes, so their numbers and `ring.pickle` stay. A new kind of thing in `street_things.py` that is tall needs a line in `TALL`.
  - Tests: `_check_ring_closed` (paths, trees, lamps) and the rays to both sides in `tests/ring_check.gd` ("gaps"). The masts of the ring road had never been drawn: `ParisDetail` took every kind from `PLANTS` on for a plant and scaled them to nothing.
- **Steps in ordinary streets** are taken out by `evenly.py`, at the export, after `ring.cut`. Beyond the city's border no survey says where a roadway ends, and beside the ring road the scan has slopes and the floors of cuttings: triangles up to 10 m long
  carried such a step into the lanes, and cars fell down 1 to 4 m at some 40 places. `mend` looks along all lanes and turns, works out new heights where one tilts or jumps, and replaces a strip under the lanes. It keeps the result only if the lanes are better
  for it, and says "a step left in a street" otherwise: then a table is wrong. So far that was a bridge without heights at its ends (`BRIDGES`), or a street on a deck that nobody draws (into `NOT_FOR_CARS`).
  In `terrain.py`, `along_streets` heeds the ends of tunnels, but not those of the ring road: the good streets beside it lost the scan's heights.
- `woods.py` holds the tables for both woods: their outlines, the lakes and their levels, the grounds for sports with their tint, the roads that were still open to cars in 1984 (`REOPENED`), and the bridges over the motorway in the east.
  `monuments_woods.py` has the Château de Vincennes (its bridges over the moat are `walks`), the pagoda and the dam of Suresnes. The heights in `PLACES` there are metres above the sea, not the game's: 28 m too low,
  the pagoda lay buried without a word. The step landmarks now warns ("lies below the ground"). `monuments_sport.py` has the stadiums, stands and greenhouses, with Bagatelle, the windmill and the cascade.
  `SPORT` holds the grounds by the Porte d'Auteuil: without an outline of its own, the survey made one roadway of each. `Park(yard=True)` lays them out as asphalt around lawns, courts and tracks (`grounds`).
  Below the gates of the castle the scan's ground rises from the moat like a ramp, and one fell in: `GATES` in `monuments_woods.py` puts solid floors there.
- **The zoo of Vincennes** is that of 1934 to 2008, as it was in 1984. Today's survey and scan show another one, up to 6 m deeper in places, so nothing inside its fence comes from them: `zoo.py` has the tables (measured in the IGN's photos of
  16 April 1983: the ground, paths, enclosures, rocks, houses, 593 trees), `zoo_rocks.py` builds them, and `ground.py` and `parks.py` take their ground, paths and trees from `zoo.py`. Keep the two files apart: `ground.py` imports the first one.
  - The tables count in metres from (657000, 6859000) in Lambert 93: in the game that is x = 5000 + x, z = 2800 - y.
  - An enclosure (`YARDS`) is a hole in the ground down to its moat (`pits`). Its floors belong to a landmark, `floor_triangles` puts them into the heights to stand on, and `shown` tells the plan, the colour from afar and the sound of steps what lies there.
  - Nobody may be locked in: every moat has a keeper's ramp (`out`). `tests/zoo_check.gd` walks over the whole zoo on a grid and lists places without a way back to the paths.
  - What is left of a moat between two floors and is too narrow to walk in, or out of reach of every ramp, is filled up (`floors_of`). A wedge of ground between a rock and a parapet is not: let the rock's outline reach over the parapet.
  - The rocks are sprayed concrete and hang in soft folds, as in the photos: `rounded` smooths the normals, `stains` darkens the corners where water runs down and dirt lies. Flat facets of 1.5 m looked like a low-poly model.
    The finish `ROCK` has the layer number `SPRAYED` (0.2 more than plaster), which tells `paris.gdshader` to lay the texture along the axes: with rounded normals it would be smeared. Use it for other rough shapes with rounded normals, too.
    The great rock (`great_rock`) takes its shape from the laser scan and is drawn by `rocher` in `monuments_north_east.py`.
  - **Its animals** (`ZooAnimals`): no source says which of them lived in which enclosure in 1984, so none is named after one, and the table `HERE` in `zoo_animals.py` is a guess. That script (2 s, every bake ends with it) writes for each enclosure how far every
    place is from its edge and how high it lies (`zoo.bin`). Run it on its own whenever `zoo.py` or `zoo_rocks.py` changes: the test `_check_zoo_animals` compares the heights with the finished ground.
    - They are loaded within 220 m of the zoo and let go beyond 340 m, with a worker for everything but the meshes and textures. The rest of the city pays nothing for them.
    - They have no skeletons. Every clip is a picture with a matrix per bone (`motion.py`), and `animal.gdshader` bends the bodies of a MultiMesh with it. Who stands, feeds or lies is `free`: the shader plays that clip by its own clock, and the ticks skip it. Whatever is
      added should stay on that path: with a turn in every tick for each of them, they took 0.9 ms instead of 0.4.
    - They walk in straight lines to places that they can see, with room for their whole length to turn: that is why nobody is ever stuck. Behaviour goes into the table `WAYS`, one line per kind. `tests/zoo_animals_check.gd` watches all of them for some minutes in a few seconds:
      call it with real ticks (1/60 s), because with longer ones they look around too seldom and run into each other.
    - `ZooPresent` is the Christmas present among the baboons, from the same film. It comes and goes with the animals. `_keep_clear` takes its place out of the grid of the enclosure, so nobody walks through it: use that for whatever else is put in there.
    - Water is opaque: a swimmer shows only what the clip lifts out of it.
  - **The bodies come from `tools/animals/`** (`build.py`, all kinds in 5 minutes; needs Blender and `tools/paris/.venv`), never from a file made by hand. Each kind is a table of cross-sections read off a side view (`Sweep`, `Tube`, `ball`), melted into one skin, painted by rules
    (`paint`) and moved by formulas with the feet fixed on the ground. A new kind needs a file there, a line in `KINDS`, one in `WAYS` and one in `HERE`, then an import. Look at it with `tests/animals.gd` from the side, from the front and in every clip.
    `--same` only paints and moves it anew. Whatever is thinner than a voxel (`size`) comes out ragged, such as the tips of the oryx's horns.
  `NO_CARS` in `roads.py` drops every street called Allée. The main roads of the Bois de Boulogne of that name are its exceptions (`AVENUES`): the Allée de Longchamp had stood empty.
  A two-way street narrower than 5.4 m gets a single lane, in whatever direction the register draws the piece. Along the 5 m wide roads of the woods these pieces pointed at each other, and `without_dead_ends` threw
  away whole loops (both lakes, the Route de la Tourelle): in the woods two lanes begin at 4.7 m (`settle`). After opening roads, look at them with `reach.py`: it draws the lanes over the photo, coloured by whether traffic gets there and back.
  Inside both woods the ground scan counts as right everywhere (`real` in `terrain.py`), except beside roads that dive into a tunnel: taken for building sites, the windmill's mound and the banks of the lakes had been smoothed
  away, and the windmill hung 6 m up in the air. Trees whose crown a famous building would reach into are left out at the export (`clear_of` in `bake.py`), and those on given-up pitches in `parks.trees`.
- The city's street survey ends at its border. Beyond (`suburbs` in `ground.py`) roadways and sidewalks come from the register's widths and the room between the houses (`roadside`, `roomy`), and
  the plates there name no arrondissement. A suburb's street may stop a few metres short of the border: then nobody drives through, and everyone turns into the next side street (a jam of two minutes in Clichy).
  `_joints` in `north_east.py` closes seven such gaps. After an enlargement, compare the register's streets across the border with the lanes on both sides.
- Streets drawn by hand (`OURS`) join the register's only where the ends agree to 0.1 m. `roads` in `ground.py` moves an end that lies within 1 m of the end of another street onto it: draw
  that close, or the street gets no traffic. The roundabout of the Porte Maillot stood empty because its points were whole metres.
- The expressway along the Right Bank lies up to 7 m below the streets, and the scan has nothing under the bridges. `crossings.py` gives it heights of its own (`expressway`), fills the low quays
  there (`quay_below`), and `Levels` never calls its strip `strange`.
- **Streets under the ends of bridges.** The height to stand on (`ground_i_j.bin`, `City.ground_height`) is always that of the upper level. A quay may still pass below a bridge of
  the Seine: name it in `west.UNDER_STREETS` (`west.under`), and give the piece of ground from the abutment to the river's wall in `west.UNDER`. Its lanes and turns take their height from there (`under_bridges` in `bake.py`,
  `crossings.below`), the triangles below the deck are solid, and `Vehicle.reset_upright` keeps a car down there. The test `_check_under_bridges` looks for a road and 2.6 m of room.
  Nobody walks there, and nothing that asks `ground_height` may be put there.
- Our ground has a single level. Under a railway or the ring road the street is the ground and the deck lies on top (`overpasses.py`). Where a street passes under another street or
  the end of a bridge, the upper one is the ground: the lower one stops on both sides (`CLOSED`, `SHORTER`) at a dark arch, `MOUTHS` (with a wall of its own) or `ARCHES` (in a bridge's
  wall) in `ground.py`, the street on the left of the line. Otherwise its lanes climb over the wall: the test `_check_lanes` finds those.
- **A street right through the end of a bridge** (`passages.py`, the owner's request, 2026-12-29: the Quai de la Gare under the Pont National was a dark arch before). A line in `G.UNDERPASSES` names the bridge, the streets of the register, both walls, both curbs and the ceiling.
  The survey has the walls, but as fronts of houses (`Facade`). `cut` opens the bridge's walls, `build` draws floor, curbs, walls and ceiling, and the floor takes its height from the street 0.25 m before each end (`Floor`), so the last metres of that street must be right.
  Take its lines out of `CLOSED`, `SHORTER` and `ARCHES`. The painted lines in there are apart from those of the bridge above (`low_lines` in `roads.py`), or they are laid on its deck. The lanes get their numbers anew: every sheet has to be written.
  The light's picture of the street heights (`base_map`) has the river's bank below a bridge, something between deck and street: half of the passage got the brown light of a tunnel, with a jagged edge. `light` puts the passage's own street in there.
  Paint must lie on the triangles of the floor (`ground`), not on the heights of `Floor`: 1.6 cm of difference were enough to split a dash in two.
  The test `_check_passage` looks through it and looks for lanes both ways. The survey's islands on that quay were a cycle track laid long after 1984.
- **Streets that go on below another street** (`Underpass` in `passages.py`, the owner's request, 2027-01-01: around La Défense and at Joinville they ended in painted arches with a slope of earth before them). A line in `THROUGH` of `outer_bridges.py` names the streets of the register and their widths,
  all those that meet down there in one row. Shape, sidewalks, openings, floor and ceiling follow from that and from the boulevard's pieces in `STREETS` and `WALLS`. Take the streets out of `CUT`; arches of `MOUTHS` on their lines go by themselves.
  - Beside the boulevard's walls the scan has heights between both streets, which was the slope. `even_out` works out the floor and the street before it as one even surface, held by the scan in the middle of the roadway and more than `FIRM` from the walls only.
  - The boulevard needs its walls in one piece, also right above an opening: `ground.open_streets` took short ones for walls across a street (`KEPT` in `outer_towns.py` holds them now). `passages.cut` opens them up to the ceiling.
    Where such a wall bends, its inner corner takes the height of the street below and hung down into it as a spike: `cut` lifts whatever lies within the passage.
  - A way through brings back the traffic of everything behind it: a quarter of 5 km here, whose ground no car had ever tested. Look at those lanes too. The scan was right there, but `strange` had thrown away a boulevard on a viaduct, 8 m high: into `SURE` with it, and walls on both sides.
  - **The 14 others, all over the map, are in `underways.py`** (Rue Pascal, Boulevard Exelmans, the Porte Maillot, the quay of Levallois...): a line in `PLACES` has the sidewalks, the streets and both openings, and the deck, the walls and the paving of the ramps follow from it.
    Left as dark arches: the Porte de Pantin (480 m, below the ring road and right over line 5), the garages under the slab of La Défense, the A6b and a canal quay beyond the map. Whoever opens one takes its streets out of `CLOSED`, `SHORTER`, `GONE` and `EMPTY` too.
  - Right before an opening the survey's ground is a muddle: single corners at the height of the street on top, curbs and strips of the quay across the roadway, walls whose feet hang in the air. `level_before` puts it in order and stands walls between whatever then differs in height. Whatever it may close must
    leave out the whole roadway, the gap between two carriageways too: the first version walled up half of four openings. `Underpass.draw` draws the front to both sides of an opening (`FLANK`), or one looks past the pier and below the city.
  - A piece of an outline that is cut off first and looked for afterwards (`within`) loses its last side: every passage lacked the first stretch of its walls and curbs, as a slit beside each opening. Take all sides, then leave out those of the opening.
  - A wall with roadway on both sides is taken for one across a street and opened again (`ground.open_streets`), and the slope it was to hold is back: into `KEPT` of `underways.py` with it. Where the survey's ground climbs from the lower street to the upper one (both ends of the Pont du Garigliano), it takes the wall and a plane on either side of it.
  - Take the streets out of `NOT_FOR_CARS` in `roads.py`, too, or nobody drives through: both quays at the Pont du Garigliano stayed empty.
  - Look at every opening from both ends in the game: no check of lanes, room and steps showed a slit, a fin of ground or a stripe of a crosswalk that hung from the street above (`white_lines` in `bake.py` leaves those out now).
  - Where the street on top begins right behind an opening, the scan of the bare ground slopes from one to the other, and there is no room below (-0.5 m at the Porte Maillot). The scan of the surface has the real slab there: give it a plane in `PLANES`, with a wall wherever it ends beside a lower street.
- **The edges of the slab at La Défense** beside the CNIT are in `slab.py` (the owner's request, 2027-01-01): no survey has walls there, so the ground slumped from the slab to the street, and the scan has a building of 2011 over the avenue. Each level there is a plane (`PLANES`) that ends at a wall (`WALLS`): give both, or the ground slopes again.
  - Where a landmark's outline covers open ground at two heights (the vault of the CNIT), the survey's house swallows walls and floor, and the landmark lays a single floor that slopes from one to the other. `HALL` takes such a place out of both, with a strip of the upper ground around it.
  - A sheet whose margin of 160 m touches an `Underpass` needs its step ground too, or its export stops ("was last made before underpass"): seven sheets for nine passages.
  - The same fault lay east of there at Puteaux, where three streets run side by side at three levels (`_steps` in `outer_towns.py`). It showed once traffic came back: whenever a way through opens a quarter, look at the ground of its streets for slopes that the scan has as sharp edges.
  - A ceiling lies at most `HIGHEST` above its street. What is left between it and the street above is solid.
- What the survey calls a sidewalk or a court can be a railway's gravel, a hospital's grounds or a garden: `parks.ballast` and `parks.yards` sort that out,
  and `WITH_LANES` in `ground.py` names the gardens whose paths the survey turns into lanes.
- The distant ground takes its colour from the kinds of ground really there (`tones` in `bake.py`). Change a ground tint and check it from the air:
  the loaded chunks must not stand out from those beyond.
- `outer_towns.py` holds them for the suburbs that joined on 2026-12-31, on both sides of the city. `outer_bridges.py` lists the streets there that cross others, a railway or water (worked out from the register and the scan beside their ends),
  and `west_yards.py` the works of Renault at Billancourt and on the Île Seguin. What belongs to La Défense since 1984 is in its `LATER`, houses and towers both: the works on the Grande Arche only began in 1985.
  The streets below the boulevard around La Défense lead through (`THROUGH`), those under its slab stop at dark arches. The towers and the CNIT are landmarks (`defense.py`), on the ground of the slab as the scan has it.
  Lessons from the bridges there:
  - Beside a quay that passes below a bridge no survey has the wall between the two streets, and without it the ground slopes across the lanes. `BESIDE` has these walls, read off the scan where it steps down by more than 1 m. Their ends must reach the deck, and the ground between deck and wall needs a line in
    `LOW`: the scan sees the bridge there where it fans out, and `ends_of_bridges` in `terrain.py` lifted the quay up to it.
  - Where streets fan out above a quay, the end of the bridge is a piece of its own (`WIDE`). It ends where the lower street begins that is not covered by it, never beyond the outline in the photo.
  - A bridge that nobody gave spans in `BRIDGES` of `crossings.py` gets three stone arches, and its piers stand in the streets on the quays. Give the spans in metres. `FLAT` is for arches over a quay: anything rounder is too low at its sides.
  - The floor of a street below the end of a bridge (`UNDER`) must be as high as the street on both sides of it, or cars meet a step of up to 1.7 m in the dark. Guessed from the scan it was wrong at four bridges: compare it with the finished ground right outside the deck.
  - A narrow deck (the footbridge of the Avre) sags in the smoothed scan, which takes in the water beside it. `DECK_ENDS` gives the heights of both ends.
  - The register draws roads under construction beside the ones they replace (the A186 at Montreuil, today a tram): two streets on one roadway, and cars waiting in each other's lanes. The old ones stay, the new ones go into `GONE`, by the full number of the register.
  - The register's slip roads of kind "1" get a deck in `overpasses.py`, and its parapets ran on across the bridge they lead onto: seven lanes at the Pont de Sèvres. `joins` there leaves them out where a roadway lies at the same height outside. After a bake, the walls that `across.py` lists are looked at
    before `clear_lanes.py`, which leads around some of them only: ask `across.warn` once more for the finished map.
  - A deck in `SEINE` must not reach into the junction behind it, or its parapet stands in the turns (both ends at Saint-Cloud). `LOW` must not reach beyond the deck in the middle, or it digs a trench across the street.
  - Outside the city a street within 15 m of the river belongs to the street, not to the quay: `classify` in `ground.py` had made low quays of 7 hectares of roadway.
  - A table in one of these files does nothing until `ground.py` adds it to its own: `SURE` was missing there for a day, and nothing said so.
  - The part of a deck open to cars (the last entry of its line in `SEINE`) must hold all its lanes. A turn that runs over the sidewalk of a deck above a street takes the height of that street.
  No street survey reaches there, so `metro_entrances.txt`, which comes from it, lacks the stairs of the métro beyond the city's border: each of them is a line in `ADDED` of `rails.py`.
- `former.py` rebuilds quarters that were torn down after 1984 and are in no survey: the wine warehouses of Bercy, the goods yards of Austerlitz, Tolbiac, Masséna and Javel, the car works of Javel,
  the navy's grounds at the Porte de Sèvres and the station of Auteuil. `north_yards.py` lists those of the north, hall by hall and track by track: the Batignolles, la Chapelle, Levallois (the works of the 2CV),
  Aubervilliers, Charenton and the open ground of la Villette. Add a lost quarter there, not in `former.py`.
  Its `plan` must read the whole quarter (`everywhere`), whatever window `sources.look_at` is set to: a sheet that saw only a part forgot the houses that still stand and drew sheds over them.
- **A plot that was built over since** (the ministry's offices on the Quai Branly, where the museum is today): `branly.py` holds the plot, its heights, lawns, trees and gates, `barracks.py` the houses. Nothing there comes from today's survey or scan:
  `houses` in `ground.py` drops what stands inside `WHOLE`, a line in `PLANES` gives the ground its heights, `GARDENS` with `OUTLINED` and `LAID_OUT_ANEW` makes one piece of ground of it, `Park(own=True, yard=True, lawn=…)` lays it out, and `REPLANTED` in `parks.py` drops today's trees. The next such plot needs the same lines.
- `stairs.py` draws every outdoor stairway from the step edges of the street survey (`MarcheEscalier`). In parks, where the survey ends at
  the gates, and in its gaps it follows the register's lines of kind "Escalier". The ground is never as even as the steps: it is cut out under them (`cut`),
  and small walls close the sides. One walks on a ramp through the middle of the steps: no staircase for the physics.
- Parks are laid out in `parks.py`. Small ones come from the register with a plain layout (`SMALL`); the big ones and those that look wrong are
  drawn by hand in `PARKS`. Open ground behind houses becomes lawn (`yards`), but not in the old part (`OLD_PART`).
  The Buttes-Chaumont are steeper than anything else: cut every 3 m (`CLIFFS` in `terrain.py`), rock instead of grass where it is steep. `cemetery` lays out
  Montmartre's and Père-Lachaise's, `tombs` fills them with rows of graves (three models in `street_things.py`).
  All cemeteries of a kind go through it at once: in Pantin a single piece of ground lies around several of them, and whichever came first used it up (50 hectares stayed gravel).
  What it leaves of a face goes back to the rest (the convent of Picpus lay bare around its little cemetery).
- After every enlargement, look at the drawn plan of each part (`plan` in `sheet_i_j.bin`, or the map screen zoomed in): green that is grey, or an edge as straight as a sheet's, shows there
  and not from the street. A lawn beside a road without curbs in the survey counted as roadway (5 hectares by the Lac Daumesnil): `classify` leaves out what is wider than 50 m, and in the Bois de
  Boulogne `add_curbs` parts road and lawn. `MEADOWS` in `north_east.py` lists grass that the survey calls a drive. Islands around a monument that it has as roadway or as sidewalk are in `ISLES` and `BEDS` of `ground.py`. Service roads through a garden make asphalt of it: into `GONE` with them.
- **Famous buildings**: 1,006 models in 72 scripts. **[docs/LANDMARKS.md](docs/LANDMARKS.md) lists them all** with their places, what is invented and what is left out on purpose. **[docs/LANDMARK_TOOLS.md](docs/LANDMARK_TOOLS.md) says how they are made**:
  the way of working with `lab.py` (photos, plan, scan and the model side by side, without a bake) and `street.py` (any building as one sees it from the street, its walls laid flat in metres), which script holds what, what a drawing function returns, and what the sources get wrong. Read it before adding or improving one, look for a tool
  before drawing a door or a chimney, and write the building into the list (`python tools/landmark_list.py --check`).
  - `build` returns what stands on the ground apart from the triangles: people walk under arches. Look at the survey's plan and the laser scan's heights first: both hold things of today (building sites, tents). The neighbors of a replaced house get
    a bare wall on that side (`bared` in `bake.py`). The Eiffel Tower and Tour Montparnasse have their own simple versions for afar (`SIMPLE`).
  - The step landmarks comes before the step roads: footpaths, parked cars and trees keep clear of every statue and porch. `bake.py landmarks` runs the streets again only if a plan changed. Statues, tombs and fountains are drawn up to `REACH` only.
  - The survey blurs some state sites on purpose (Matignon, the Ministry of the Interior, the bank, the police headquarters, the prison, two forts). Leave it at that: nobody looks for a way around it.
  - Two scripts work on every model after its own has drawn it: `closing.py` puts a wall where one could look into it, `night.py` says which windows are lit (its table `WAY`; a landmark without a line there stands in floodlights, with dark windows).
    The lights are finishes of their own, numbered from `night.FIRST` on, which `paris.gdshader` reads: a new finish in `bake.py` moves that number.
  - `landmark_check.py` looks at the finished map for what no picture of a single model shows: houses that stand inside one (`houses`), holes (`holes`), walls that end above the ground (`feet`), pieces in the air (`floating`), models one can look into (`inside`). Run it after a bake that changed landmarks.
  - **Famous places wear their real names, as they stood there in 1984** (the owner's decision, 2026-12-30): stores, hotels, banks, cafes and the houses on the Champs-Élysées as well as theatres and stations. A name needs a source for that year (a dated photo, or the years
    a house bore it). The invented shops in ordinary houses stay generic. docs/LANDMARKS.md says of each name what proves it. `lettering.py` draws them.
  - The parish churches are lines of sizes in `churches_parish.py` (`SIZES`, `PLACES`): halls, arms, low parts, towers and domes, read from the laser scan in the church's own axes. Only the famous fronts and domes are
    drawn one by one (`EXTRAS`). To add a church, add its line; the scan misses the tips of slender steeples.
  - Every landmark needs a name of its own (`to_build` checks): the names are those of the files they are kept in, and the second "auteuil" was never built. Two in the same place (a church with a line in `SIZES` and a script of its own)
    get a warning at the step export: "stand in the same place". They are kept until their script, one of its `USES`, a shared tool, the statues or the ground around them change: after a change in
    `make_landmark` itself, delete `raw/landmarks/NAME.pickle`.
  - **Fire stations** (`fire_stations.py`, `FireStations` in the game): their gates stand open and one drives into the garage. The first is Blanche, with the shared tools; the other nine are in `stations_*.py`,
    and each `register`s itself: its floor, the lines where that meets the street, its railings, and `level` if a plane is right instead of a surface through the survey's heights. `NAME/…` is a second floor of the same station. `build` returns the houses without the garage
    and its gateways, `walks` what else stops a car (the wall on the street, the leaves of the gate, the lintels, the ceiling). Yard and garage have one smooth floor (`PAVED`, `floor`), which the ground is cut out for and which `settle` puts
    into the heights to stand on: laid over the survey's ground, patches of that came through, and the trucks stood 8 cm deep in the garage. `fences` keeps the footpaths out of the railings, so a new station needs the step roads.
    The trucks are parking spaces that `ParisRoads.open` adds behind those of `roads.bin` (`FireStations.STATIONS`, a kind each), so they change no number. `clear` keeps the curb before a gate free, `way` names the points
    a truck passes in the yard. The test `_check_fire_stations` steers a box of the truck's size, with its wheelbase and steering lock, out of every bay.
    These scripts use each other's tools, but a landmark in `raw/landmarks` is only made anew when its own file or one of its `USES` changes: after a change to another shared one, delete the pickles of the stations that use it.
    A guess, because no picture shows it: the way into Sévigné's second court. Heights from a single old photo: the towers of Champerret.
  - **The Statue of Liberty at the Pont de Grenelle** (`liberty.py`: pedestal, letters, colours; `liberty_figure.py`: the figure, 2027-01-01) is the only statue with a shape of her own, measured in photos of her and not put together from `sculptures.py`. She is kept in `liberty.npz`, a minute's work with Blender.
    The old one stood 1.2 m beside the hole that the survey has for her pedestal, turned by 20°, with a sheet of paving sticking out of her shaft: the survey's outline gives place, size and direction of whatever stands on open ground. Narrow, shallow folds look like scratches from the ground: draw them wider and deeper than they are. A hem is a step in the cloth, not a line. Thinned out like the rest it gets teeth: `clear` in `liberty_figure.py` marks the points to keep.
    The light took the low quay around her for a tunnel, because its picture of the street heights has the street above there, and the shade was brown. `DAYLIGHT` in `ground.py` names the places where it gets the quay's own height. Only her island has that so far (FIXES.md).
  - **`again.py NAME` puts a changed statue into the finished map in 20 s**, without a bake and without the raw data, if it replaces no house. Then `overview.py`, the tests, and `map_files.py put`.
  - **Posters on hoardings** (`ParisPosters`, no bake needed): a line in `HOARDINGS` puts painted panels in front of a house, with framed posters under a lamp. The panels go into the chunk's mesh and collision when it is read (`stand_in`),
    the posters into its detail (`build`). Both ends must touch a house, and the heights are those of the finished ground. `clear_paths` moves the footpaths out of the way when the map is opened. The tests `_check_hoardings` and `_check_poster` look at every one.
    Printed black turns grey on paper that shines, and in the sun the film draws all light tones together, so that white letters vanish in clouds: `poster.gdshader` makes up for both. Joints between panels are a dark shade of the paint, because black ones look dashed.
  - **Telephone booths** (`PhoneBooths`, `PhoneModel`): `tools/paris/phones.py` puts some 4,100 of them on the finished map (`phones.bin`, 8 minutes on two cores, every bake ends with it). Run it again after every change to `roads.bin`, a sheet, or
    what stands on the sidewalks: the test `_look_at_booths` finds those that stand in the way since. A place that a film or a dated picture shows goes into its table `KNOWN`. The one of "Le Père Noël est une ordure" (`FILM`) was measured: never move it.
    `PhoneBooths.clear_paths` leads the footpath past it when the map is opened.
    - The height of the triangles is not enough: under the end of a bridge and beside a wall `ground_height` says something else, and booths stood there with a corner in the air. Both must agree (`SAME`).
    - Whoever is faster than `breaks_at` takes one along. Its static box goes one tick before the car gets there, and a body in `Layers.LOOSE` takes its place, which cars push without being pushed (their mask leaves that layer out). So nothing that a car
      knocks over can wedge or stop it. The price: squeezed between a car and a house it shot up 6 m, hence `_hold_down`. The car's bumper can touch the booth before the check sees it: ask `Vehicle.speed_before`, before the cars have their tick.
    - Footpaths come out a little different whenever the step roads runs, and some booths with them: compare what a booth stands beside, never the lists. What chance decides about one comes from its own place (`chance`) since 2026-12-31. From one sequence for all, a single place more or less
      moved a third of them all over the map; now 20 places less move 28.
    - None stands beside the ring road, a slip road or a motorway (`beside_fast`): what the survey calls a sidewalk there is the hard shoulder, or a strip behind the parapet. The nearest lane at the same height decides, so a booth on a street above or below such a road may stay.
    - `phones.py` doesn't know the métro stations, which the game itself puts on the map. `PhoneBooths.open` leaves out what stands in one (`RailBed.is_clear`), as is done with benches: two booths stood in the wall of Passy.
    - Its tubes light the inside by a formula in the shader. The three nearest have a real light for the street around them, which leaves the booths themselves out (`LAYER`).
    - The booth of the film has the bullet hole in its upper right pane, as seen from the door (the owner's wish, 2026-12-29): a mesh of its own (`_hole`), so the other booths pay nothing. `tools/bullet_hole.py` draws its picture, which holds no colours but how white, leaning and
      dense the splinters are (`phone_hole.gdshader`). `HOLE_SIDE` in `PhoneModel` is the picture's size: change both together.
    - To test crashes, stop the traffic and let go of the handbrake: a car that was just placed falls asleep and never leaves, and others drive into it.
  - The pit of the Halles (`MC.pits`) is cut out of the ground. Its floor lies below the Seine, whose water is a plane under the whole city: `ParisMap.DRY` leaves a hole in it. Whoever digs deeper than 27 m above the sea elsewhere
    sees the river there, and below 22 m `Game._check_falls` takes the player back to the street.
  - Two gardens can be a single piece of ground in the survey (the Roman arena and Square Capitan): give both the same entry in `PARKS`, or it depends on their order what one sees.
  - **Churches and towers without a model** (`BU.SPECIAL`, 219 of them) are plain blocks, which `blocks.py` reads from the scan: where the outline of what is higher than some height hardly shrinks over 3 m, there are upright walls (`WALL`,
    `KEEPS`), and what stands on them is a nave, a tower or a dome, with the roof that the scan has there on average. Until 2026-12-29 their roofs followed the scan point by point, and every dome and steeple was a bundle of blades: a scan with
    a point every 0.5 m can't draw anything slender. A turret of less than 9 m² (`LEAST`) is left out. `around.py` uses the same for the towns beyond the map.
  - Houses that the scan doesn't know (`buildings.py`): a court or a building site within the outline made slabs of them. They take the register's height, or that of their neighbours.
- Cafes are found by `cafes.py` (rules at the top); `CafeGuests` seats the people. Its `bays_of` repeats `ParisFacades.read`, because a
  terrace must stand before the right shop front: change both together. The test `_check_cafes` notices.
  Since 2026-12-31 each draws its name and color from its own place. From one sequence for all, two terraces less on the Quai Branly gave 2,000 chunks other cafes, and the whole map would have had to be published again.
  The map gets the new names with the next export of a sheet, once. Whenever a bake changes files far away from what you changed, look which fields differ (`packed.read`) before `put`.
- Coordinates: Lambert 93 in the tools; in the game x = X - 652000 (east), z = 6861800 - Y (south), y = altitude - 28.
- Look for faults of the survey after each bake, because its lines are drawn for maps, not for walking around: walls across lanes and
  bridges (`open_streets`; `roads.py` warns), treetops taken for bridges (`Levels.bare_deck`), the river bank taken for
  the street (`ends_of_bridges`). What people and cars stand on comes from the finished triangles (`settle`).
- **Footpaths go around walls** (`walks.py`, two minutes, every bake ends with it, after `clear_lanes.py` and before `lights.py` and `phones.py`). `roads.py` draws them from the plan alone, and where the survey has a gap in a wall they led straight over it: people walked up 7 m, on some 2,000
  pieces of path. Only the finished heights tell. `steep` says what a wall is: more than 0.5 m within half a metre, unless the ground goes on rising like that (the slopes of Montmartre and its stairs are none). There the path is cut, and `Around` looks for the shortest way on foot between the pieces.
  Where there is none, it ends and people turn round. Run it again on its own whenever `roads.bin` or a sheet changes, a merge too: what is right it leaves alone. The test `_check_paths` counts what is left. Before you call a cut wrong, look whether a footbridge lost its only path.
- Pieces of ground must meet exactly, or cars fall through. Whatever simplifies an outline (`outline` in `ground.py`) must give two neighbors the
  same line, so it cuts at fixed places. The test `_check_lanes` finds lanes that lie more than 0.8 m off the ground.
- The scan has no ground under water, so `base_map` in `terrain.py` carries the height of the nearest bank across a wide river and gives lakes (`G.lakes`) their own level.
  A sheet's median there drew a rectangle on the Seine where two sheets meet. Where a quay goes on beneath the edge of a deck, no wall may close the drop there: it stood across the quay.
- Heights beside walls: a smoothed height reached across a retaining wall into the street, as a bar of up to 0.9 m. `Levels.find_steps` lists the walls between two
  grounds, and `Levels.at` takes the height beside one from a place a little further away. A street that the scan has right, but `strange` throws away beside a cutting,
  goes into `SURE` in `ground.py`. Drops steeper than 52° get the stones of a wall (`DROP` in `bake.py`), because no survey has the walls along the railways.
- **What stands right across a street** goes in `across.py` (a minute, every bake ends with it, after `circles.py` and before `straight.py`, `clear_lanes.py`, `walks.py` and all that follow). The survey is a plan seen from above: the parapets of a viaduct of the ring road and the gap between its two decks lay on the
  street below, as walls and strips of sidewalk, and so did the railings of two bridges and today's planters. `open_streets` opens a wall only where the middle line of the street crosses it, so four lanes squeezed through one gap, or cars got stuck.
  `PLACES` says by hand what lies there instead (convex pieces of ground, the roadway last), `GATES` leads the turns of a junction through the whole width again. The test `_check_across` drives rays along every lane there.
  - Its last line lists every wall of the ground that still stands across a lane anywhere ("WALLS ACROSS A STREET"): look at it after a bake. `clear_lanes.py` leads lanes around most of them afterwards. It doesn't see houses.
  - `RAMPS` is for places where the ground of a street jumps (45 on 2027-01-01, in 53 pieces): the end of a bridge whose deck lies above the street, a hole or a lump of the scan. Such a piece runs evenly from the heights at its four corners, in the order of the outline, so each corner belongs on good
    ground. Give the four heights where a deck passes above or a wall stands right beside a corner. `evenly.py` left these places alone, because it keeps its own result only if all lanes are better for it.
    Don't read a corner off a picture alone, they were up to 1 m off: ask the triangles there.
    On the Avenue de Gravelle only the height to stand on had a slit, 2 to 4 m deep, right across a lane: the triangles were whole. The tests for lanes look every 1.4 m and had missed it by luck.
    A bake of other sheets makes all lanes anew and leaves these chunks with their ramps, so `follow` lays the lanes on them every time. It asks the ramp's own triangles: the height to stand on is that of the deck above at six of them.
  - It knows a finished place by the wall that is gone from the chunk, and only then lays the turns: take `roads.bin` and the chunks of these places from the same version.
  - Lanes and turns keep their numbers. Of the scripts that follow, only `stops.py` and `lights.py` had something to change (both at Bercy).
  - New ground must share every point with what lies around it. Cutting the old triangles and keeping the ones inside left slits of 8 mm, so each piece gets new triangles between the points on its rim.
- **The ways down to the Île aux Cygnes** are in `island.py` (a minute, every bake ends with it, after `across.py` and before `clear_lanes.py` and `walks.py`): the stairs at the Pont de Bir-Hakeim, and the footbridge, stairs and low terrace at the Pont de Grenelle (the owner's request, 2027-01-01).
  Both are drawn by hand on the finished map from the lines of the street survey and photos. Run it again after every change to `roads.bin`, to the sheets 4_7 and 5_6 or to either bridge, a merge too, then `overview.py`: on a map that has them already it changes nothing. It leaves the strokes of paint alone, so it can follow `straight.py` on a finished map (for a map without the statue, `again.py liberty` comes first).
  - It is the example for a place that the survey has and the bake gets wrong: `Place` has axes of its own, `cleared` is the ground that goes, `floor` and `flight` are what one sees and stands on, `gates` open the railing of a bridge, `paths` lead the crowd. What it draws are `landmark_N.bin` behind those of the bake.
  - A gate must be opened in what is solid, too, and that begins below the deck. No picture shows a railing that is solid only: the test `_check_island` lets the player walk every way, up and down.
  - Whatever cuts triangles and may run twice must ask first whether it did so before (`finished`), or there are other triangles after every run and every pack is uploaded again. Cutting along several pieces leaves splinters of 1 to 3 mm: `without` drops them.
  - Nobody of the crowd crosses the terrace below the footbridge, because the height to stand on is that of the bridge there. The player can.
- **What stands in or right beside a lane** is the business of `clear_lanes.py` (45 s, every bake ends with it, after `straight.py` and before `walks.py` and all that follow). `roads.py` lays out the lanes by the survey's plan and knows nothing of what is built later: the ends of parapets and bridges,
  piers, landmarks, and houses that a street passes under in the register. Cars on rails went through all of it, cars with a body got stuck. The script asks the finished chunks and leads the lane around along the cheapest line (`COSTS`: a wheel on a curb is better than a wall). What it can't find out by itself
  stands in tables at its top: `MOVED` by hand, `GONE`, `BEGIN`, and `GHOSTS`, walls that nobody sees.
  - A lane that leads through a house begins behind it or goes, so **lanes and turns change their numbers**: run everything that follows a new `roads.bin` again, `buses.py` too. The game can't even open the map with a `buses.bin`, `merges.bin` or `groups.bin` for other numbers ("Out of bounds" in `ParisRoads.open`).
  - A place in `MOVED` must lie on the lane as it was, within half of the way it is moved (0.5 m at most), or the script takes it for one that is done and says nothing.
  - Which turns are in each other's way is worked out anew for all of them (`agree`), by the rule of `roads.py` (`clash` in `circles.py`). Until 2026-12-31 that one measured the distance without the way north and south: `np.hypot(*d)` with three coordinates takes the third
    for the place where the result goes, and says nothing. Give it two. With all turns moved by `straight.py`, 449 pairs waited for each other for nothing that way, and 205 that touch did not.
    The map baked for 2027-01-01 still had 709 such pairs, most of them at the seven large roundabouts. The test `_check_ways_apart` counts turns that wait for others more than 3 m away.
  - The test `_check_clear_lanes` drives rays along every lane at 88 places, at the height of a bumper and down to the ground. A new ramp or a new place in `MOVED` belongs into its list.
  - What is left are turns that clip the corner of a sidewalk (`FIXES.md`). A car climbs a curb without stopping.
- **White lines run straight on** thanks to `straight.py` (10 to 20 minutes on the development PC with `BAKE_SHEETS=6`, every bake ends with it, after `across.py` and before `clear_lanes.py` and all that follow; the owner's note of 2026-12-28). `roads.py` lays lanes and paint in the middle between
  the curbs, which it measures every 2 m (`widths`, `settle`), and takes every island, bay and widened sidewalk for the curb: beside each of them all lines of the street swung out and back by up to 2 m. It also measures each street from junction to junction, so behind a crossing half of all lines
  began more than 0.3 m beside those before it.
  - `solve` looks for the way through a whole row of streets that turns least, all turns added up, and stays CLEAR of everything beside it. So a real bend costs nothing, and a swing costs twice.
    Lessons: a turn that is left to the junction must cost a little more than one in the street (`LINK`), and the way that a street has at its end must count too (`ending`), or the lines run straight through the Bastille like chords.
    What holds a line where it was (`DATA`) must be weak: with twice as much, wide streets kept half of their swing.
  - The paint goes with the lanes on both sides (`repainted`) and takes its height from the triangles of its new place. A stop line slides along itself. Dashes in the middle of a lane go.
  - It works once on a map: `roads.bin` has a mark then (`straight`), and a second run does nothing. Without that a third of the lanes moved again, by 0.1 m and more. To try other numbers, start with a `roads.bin` from the step roads, or a copy from before.
    Each chunk knows how to put its paint back (`paint_at`, `paint_was`), and a bake does so first of all (`undo`): `bake.py export 11_2` makes all lanes anew but leaves the other sheets as they are, and their lines would have gone twice the way.
    So nothing may add or take away strokes of paint after it: it stops with an error if their number has changed.
  - Lanes keep their numbers, but they lie elsewhere: run everything that follows it again. The ring road, the roundabouts of `circles.py` and the places in `MOVED`, `BEGIN` and `GATES` are none of its business.
  - Before you call a line crooked, draw its street from above, lanes and paint over the triangles of the chunk: what is left are bends, lanes that swing around an island they lead over, and pieces of 10 m inside large junctions, whose paint `roads.py` should not draw at all.
    The test `_check_straight_lines` looks at places where the lines strayed by 0.75 m and more.
- **The islands of today's bus lanes and cycle tracks are taken out** (`islands` in `ground.py`, at the ground step). They are strips of granite 0.2 to 0.9 m wide and up to 300 m long, where 1984 had a line of paint. Whatever is narrower than `NARROW` with roadway on
  both sides goes. What stays: walls, a strip between two heights (the foot of a wall: on a bridge over a railway the scan of the ground shows the tracks, so ask that of the surface as well), the tip of something wider, short round refuges, and what is drawn by hand (`by_hand`).
  - `refuges`, the last step, takes out the refuges that a lane leads over. Today's lanes leave room for them, ours share out the whole roadway again. It lays out the lanes as `roads.py` does and asks the same rule which streets cars drive in (`roads.drives`): change that one, never make a second.
  - With its islands a street also gets its full width back (Boulevard des Invalides 20 m instead of 15), with rows of parked cars on both sides. So both change all lanes and their numbers, and need a full bake.
  - Streets for buses only (`reserve_aux_bus` in the register) are ordinary streets in the game: on the Boulevard du Montparnasse the register has one between the two carriageways. Left out, each of these took the whole boulevard for itself.
  - `LANES_THEN` in `roads.py` estimates lane counts from the width available where the register counts only what the cycle tracks left. On Rue de Rivoli the register lists one lane on 11 to 16 m of roadway.
  - The test `_check_bus_lanes` checks the ground at 19 former strips and the lane counts on Rue de Rivoli and Rue de Constantine.
  - Check tight turns after changing the width of a street. On Quai du Louvre a lane ran past the entrance to Pont Neuf. Cars tried to turn back in 1.5 m and drove in circles. On Rue Choron two lanes crossed, and the turn went through oncoming traffic. `pont_neuf` and `maubeuge` in `clear_lanes.py` take room for the bends from the lanes on both sides. `_check_right_turns` checks both corners.
- Nothing may stand where a car drives: `roads.py` moves lanes and turns away from walls and houses (`aside`, at least `ASIDE`), picks the reach of a turn that stays clear
  (`around`), and moves or drops trees (`beside`, `ROOM`). Furniture that stops a car keeps its `STOPS` in `street_things.py`. The log's line "too close to a wall or a house"
  lists what is left. Turns that bend by more than `TIGHT` within 6 m are left out unless they are the only way out (`without_dead_ends`): cars got stuck in them. Streets that the edge of the map cuts off after less than `STUB` are left out, or drivers turn round there and block the junction.
- Lanes give way where a street gets narrow (`settle` in `roads.py`), and `parking` leaves out every place that a lane or a turn would touch: one car parked
  in a lane holds up the whole street. The test `_check_parking_places` watches that. It also drops places of two rows that overlap: that limit must stay
  shorter than `SPACE`, or rounding takes every other car out of a row (a third of all places, once). Yards for residents with a hairpin go into `NOT_FOR_CARS`.
- The register draws many a boulevard as two streets on one roadway. They share it (`shared` and `settle` in `roads.py`): each measures up to a border between them and not to the
  far curb, or the lanes of one lie inside those of the other. Until 2026-12-26 cars met head on along 8 km of the city that way. A street that shares its roadway for a part of its way only is marked there (`street.wide`), and has the whole width elsewhere. The test `_check_lanes_apart` watches that.
  A bus lane of today that leads nowhere for cars goes into `NOT_FOR_CARS`. A street drawn by hand must lead on: one-way by mistake, Rue Leblanc left a hairpin as the only way out of a roundabout.
- Does the traffic flow? `tests/flow.gd` drives from a place for 150 s and tells how long cars wait. Run it from some 30 places of a new area (eight at a time take 2 minutes) and compare the shares
  with an old one. Cars that stand inside junctions and wait for each other in a ring are the usual jam: `ParisDriver.IN_THE_WAY` takes one of them away when nobody looks.
  What counts is how long a car is held up on a junction, or as the first before one, but never the time at a red light (`_held_up`). Until 2026-12-28 it did count, and some 19 drivers within 150 s vanished at the moment they got green.
  To count only the time on the junction itself is not enough: around the Place de l'Étoile everybody then waited for a way out that was full, and nobody stood on a junction (`_check_waiting_place`).
  Another is a junction in two halves: with a lane of 2 m between them, one car at the lights blocks the first half. Put the piece of street into `ONE` in `roads.py`, and both become one junction.
  Lanes end at their painted line, and at some 600 junctions a turn from another street passes right there: whoever waited blocked it, and both waited for each other. `stops.py` (20 s, every bake ends with it) works out how far
  back a car must wait on each lane (`stops.bin`, `ParisRoads.lane_back`, 0 for most), and `_junction_limit` heeds it. The lines stay where they are. A car that already stands beyond its place must not wait for a grant
  (`blocks`): the others wait for it. It knows lanes by their numbers, so run it after every change to `roads.bin`. `flow.gd --at-the-line` shows the traffic without it:
  only Boulevard Macdonald was much better for it, because few of these junctions ever jammed. Start with `flow.gd --where` when cars wait: it lists the junctions that cost most time, and why.
  Until 2026-12-30 it knew the turns of the same junction only. On the Place de Dublin a short lane behind the turn led through the waiting place, and everybody there drove into the car at the lights (14 pairs in 150 s). Now it asks for every lane and turn that passes, on slip roads that end at a street too, but
  the turns of its own junction still come first, and a piece of street with room for two cars keeps it (`TWO`), or the second one stands on the junction behind (Place Edmond Rostand). When cars stand in each other at one spot (`tests/flow.gd` names it), draw the lanes there first:
  here one picture showed the cause. To compare rules, never take only the places that looked worse in the first runs: measured afresh, master was no better there.
  - **On the ring road, its slip roads and the motorways cars fall in one behind the other like the teeth of a zip** (`ParisDriver._merge_limit`). `merges.py` (8 s, every bake ends with it) finds the 283 places where two ways become one or come too close to drive side by side
    (`merges.bin`, `ParisRoads.meets`), by the finished lanes and turns alone, whatever junction they belong to: 70 of them belong to none that knows both. A way there is a lane, or the number of lanes + a turn, so run it after every change to `roads.bin`, a merge too.
    Every driver near such a place stands in `ParisTraffic.coming`, and whoever will be there later drops back behind the other. The junctions there (`ParisRoads.FREE`) ask nobody for permission any more. The test `_check_zip` (group `budgets`) sends two cars at once to some 190 of these
    meetings, `_check_meets` (group `paris_map`) looks whether the file fits the lanes.
    Lessons: a rule for a single junction can't work where the next one follows after 3 m. Where one lane only divides nobody has to fall in: the first version took 154 such places for joints. Whoever has waited (`PATIENCE`) must be let in, or the slip road fills up.
    8 of 21 collisions were new cars, set down at 8 m/s in front of one doing 70 km/h: on fast lanes they start at the road's speed now (`ParisTraffic._try_spawn`).
  - **The lights are worked out at the end** by `lights.py` (7 s, every bake ends with it): which streets of a junction have green together, for how long, and how far the clocks of neighbours are apart (`lights.bin`). `roads.py` only knows the angles
    of the streets and gives every junction a clock of its own. In a chain of junctions 10 to 20 m apart that filled the short pieces between them (Vincennes). It knows arms and junctions by their numbers, so run it after every change to
    `roads.bin`, a merge too. Its guess of how many cars take each lane follows `ParisDriver._weight`: change both. `flow.gd --old-lights` shows the traffic without it.
  - **Where cars could lock each other up between junctions, they cross all of them in one go.** Where several streets meet, the register has up to nine junctions with pieces of 2 to 7 m between them. Each kept order among its own cars only, and
    whoever waited on such a piece stood in the way at the junction behind: at the end of Rue Liard (six junctions) cars stood nose to nose. `groups.py` (10 s, every bake ends with it) finds the pieces on which cars can wait for each other in a ring
    (`in_a_ring`: 435 pieces, 117 groups) and the ways of different junctions there that cross (`groups.bin`). A driver asks for all junctions up to the next place with room at once and gets all or none (`ParisDriver._ask`), heeds the lights only at the
    first, and looks at the ways of the others (`ParisRoads.turn_beside`). It knows lanes and turns by their numbers, so run it after every change to `roads.bin`, a merge too. `flow.gd --one-by-one` shows the traffic without it.
    Everywhere else the rule does harm, because whoever has the whole way keeps others out of junctions far ahead: on Avenue Daumesnil, where no ring can form, 71 instead of 83 cars got through. Small roundabouts are left out as well (`CIRCLE`): two cars
    there are enough to wait for each other for good (Route de la Pyramide, 27% instead of 15%). One common light for all junctions of a group was worse too (16% instead of 7%), and only ignoring the lights in the middle hardly helped.
    Measure such a rule again whenever another one changes: this one had helped on Avenue Daumesnil until the four rules below came. And measure where it acts, standing beside the junctions and counting the cars that get in: most of the 32 usual places
    have no such junction, and a jam in the Bois de Boulogne that the rule can't reach looked like its fault.
  - **Two lights with less room between them than a car needs** (2,061 lanes, most 2 m long): nobody can stop there, so a driver looks at the second one before entering the first junction (`ParisDriver._red_behind`). If it will be red by then, they wait,
    but only where that costs at most a fifth of the first one's green (`ParisRoads.in_step`, `IN_STEP`). Elsewhere they ask for both at once, as in `groups.py`, and cross at red when nobody comes: at half of these places the two never fit well, whatever the clocks do.
    Until 2026-12-30 they drove past the red light into those who had green (1 car in 140 at a light, now 1 in 2,000). `tests/road_faults.gd` counts it, in `tests/flow.gd` and in the test suite: measure it with every rule for junctions, together with the shares.
    Lessons: waiting for more of the second light (`IN_STEP` 0.5) made the traffic slower. Whoever has decided to stop at amber must stick to it (`Way.halts`), or they stand on the junction. Changing where new cars start (not on short pieces, further apart on the ring road)
    changed the mean speed more than any rule: leave it alone when you compare. And a jam that comes in one run out of four (8351, 2153, without a single light) looked like the rule's fault: compare the medians, too.
  - Of several ways ahead only one belongs to all lanes of a street, the one with the same name if it is two-way. The others are for its outermost lane (`main`, `hand` in `roads.py`): cars side by side crossed each other's way at 1,650 places. On a
    roundabout the name goes all around, and with that rule cars never left it (`goes_on`). What the rule takes away can be the only way into a quarter: `reconnected` gives it back.
    The tests "traffic can get from Notre-Dame to" noticed it for two of 217 lanes that nobody reached any more.
  - A lane that leads around a hairpin only goes along with the lane beside it (`along`): a car stuck there held up the whole street at the Lac Inférieur.
  - The register draws both roadways of a divided street into one point, and who left a junction had to pass 0.6 m beside whoever waited there (360 junctions, the worst in Issy). `apart_at_ends` lets such lanes end up to 12 m sooner; the
    painted lines stay. The test `_check_lane_ends` counts what is left.
  - Small streets beside a road (service drives in the woods) make a chain of junctions out of one, with loops that cars turn in: into `NOT_FOR_CARS` with them, if they lead nowhere else.
  - A joint where nobody else crosses and that has no crosswalk is a piece of road (`ParisRoads.turn_free`, 11,609 turns): nobody waits there for a free way out. In a chain of short pieces, such as the small roundabout of the
    Route de la Pyramide, waiting at each joint let the cars through one at a time. `flow.gd --every-joint` shows the traffic without it. Tried there and no better: no lights, the side roads shut, one arm led all around. Right of way for
    those on the roundabout, as on the ring road, was much worse (28% waited for more than 30 s).
  - **Seven large roundabouts have their lanes from `circles.py`** (30 s, every bake ends with it, after `side_lanes.py` and before `stops.py`, `merges.py`, `groups.py`, `lights.py` and `buses.py`, which must follow): Étoile, Concorde, Nation, Porte Maillot, Porte de Montreuil, Porte Dauphine and Maréchal Juin.
    `roads.py` lays out and paints up to four lanes there, but its streets lead into the outer one only. The others were circles that nothing is connected with, and `without_dead_ends` left them out as islands: twelve avenues shared a single lane at the Étoile.
    Painted dashes with no lane beside them give the fault away. (The curb it looks for up to 14 m away only explains the cars that were parked in the middle of a wider roadway.) Checked and fine: Bastille, Place d'Italie, Denfert, Breteuil, Victoires.
    Another one needs a line in `CIRCLES`: its middle (or both ends of an oval's axis), both curbs, the lanes and how far apart they are painted. The test `_check_circles` has the same list and finds streets that one no longer gets to.
    `aside` lets the lanes swing around a refuge, the end of a parapet, or the edge of a cutting (Porte de Montreuil: the innermost lane hung over the ring road). Then drive all lanes: `tests/ring.gd --circle=x,z,x,z,inner,outer --lane=0|1|2` goes around once and names every bump.
    The parapets of `ring_edges.py` keep clear of the lanes of `roads.py` only, and these lie up to 2 m elsewhere: five ends of parapets stood in them. After a change there look for "WALLS BESIDE OR IN ITS LANES" in the log (`narrow`).
    Who measures the traffic here must not leave the player on foot in the middle: at Montreuil that is the ring road below, and at the Rond-Point the avenue. Drivers stop for somebody who stands there.
    - Lanes are added and taken away there, so all numbers can change. After a merge that brings another `roads.bin`, take that one, with its `map.bin` and chunks, and run all six (and `across.py`, `island.py`, `straight.py`, `clear_lanes.py` and `walks.py` right after `circles.py`), `street_list.py`, `map_names.py` and `phones.py` again (only `stops.py`, `merges.py`, `groups.py` and `lights.py` if lanes, turns and parking spaces kept their numbers).
    - Nobody on such a circle waits at a light (`free`, `ENTER` in `lights.py`), only those who come to it. With lights for everybody, the Nation got worse than with its single lane. Nobody walks across them, so the script also takes the stripes, stop lines and light posts there
      off the finished chunks and `map.bin` (`repaint`, `unlit`).
    - Cars change over to the outer lane one junction before their exit. A joint without a street does not count as one (`after` in `build`): at the Nation six entrances could not reach one exit.
    - The Rond-Point des Champs-Élysées is no roundabout: `CROSSINGS` makes one junction of its six, which had lanes of 2 to 7 m in between.
  - **Empty lanes come back with `side_lanes.py`** (four minutes, every bake ends with it, before `circles.py`). Only the outermost lanes of a street turn (`hand` in `roads.py`). Where a street ends and one can only turn, the lanes in the middle had no way on, and
    `without_dead_ends` left them out: 34 km of painted lanes without a car (Rue Scribe, Rue Auber, the Place de la République). A left turn leads into the left lane only, so where that was gone, whole streets went too (Rue Bargue, Rue Jean Goujon, Rue des Martyrs).
    `roads.py` hands these lanes over (`lost`), and the script shares out the turns of the streets around them again (`share_out`), so that hardly anybody crosses the way of the car beside. The test `_check_painted_lanes` counts the lanes at 14 places.
    - It needs a map from before `circles.py`: that one takes lanes away and adds its own. So on a finished map don't run it on its own, but go on from the step roads. After it, the same scripts follow as after `circles.py`.
      Lanes with both ends on one of its roundabouts are none of its business: a fourth one there stops `circles.py` with an error.
    - Every rule for turns can cut off a lane that had traffic. The first version did so at 55 places: a lane can lose its only way in although the street has others. The log says how many "lanes that had traffic before are cut off": there is one, at the Place du Maréchal Juin, which `circles.py` connects again.
    - A quarter of one-way streets can be a trap, because its way out belongs to the lane beside (Rue Yvonne Le Tac): `reopen` lets one more lane take it. So it does for new lanes that nobody would turn into, and for those beside them.
      At 14 more places cars side by side turn across each other that way, and near Rue Bargue two of them got stuck in ten runs.
    - Lanes that come back bring more cars to the next junction, and the jam appears there, 100 m away from anything that changed (Boulevard du Montparnasse, Rue de Sèvres). Where several lanes join fewer, all that were left over used to join the
      left one: three of the four lanes of the Place de Breteuil left it through one, beside another that was half empty. `lights.py` goes by the fullest lane of a street, so such a lane also took 7 s of green from the boulevard. `merged` shares them out evenly.
      `roads.py` still has the old rule elsewhere, and at some 400 places a lane gets clearly more cars than the one beside it. Not tried yet: the new rule for all of them.
    - A few lanes more can also change a junction's lights from "all go at once" to taking turns. On a small roundabout (`groups.CIRCLE`) cars then stop at red in the middle of it, and nobody gets out: at the end of Rue Leblanc up to 9% waited for more than 30 s,
      instead of 0.3%. So `lights.py` lets all go at once at the junctions of small roundabouts where no two streets really cross (`small_roundabouts`, 136 of them). Two lanes there stay out as well (`WORSE`): with them one run in eight still jammed.
      A guess that small roundabouts should get no lanes at all was wrong: at two of five the waiting fell from 2.0 to 0.3%. Such jams come in some runs only: two runs show nothing, take eight.
    - 160 km of other lanes are like that still: their street has traffic, but no turn leads into just this lane, and cars only appear there, out of sight. They are not empty, so nothing was done about it.
      In some streets, such as Rue Scribe behind the Place Diaghilev, that goes for all lanes, because today's place is no roadway.
    - Whoever leaves points out of a lane must look at its height too (`thinned`). Seen from above alone, 53 m of a straight lane kept its two ends, and the ground between them rose 1.2 m through it (`every lane lies on the ground`).
    - A short lane beside the ring road led over the edge of its deck, 5 m up. `STEP` refuses that. The tests "every lane lies on the ground" and "no turn jumps up or down" noticed.
    - What is left empty has another cause: dead ends for cars, roads whose other end is closed or below ground (Cours la Reine), and places where today's street is no roadway.
  - A short piece of a street that was raised to the height of its sidewalks since 1984 has no curbs in the survey, so `with_curbs` took it for a street of people on foot, and it cut the street in two (Rue de Belleville, Rue Tronchet, Avenue de la République, Rue de Bercy).
    `raised` in `ground.py` finds such pieces, and `plateaus` draws the roadway across them. Written on 2026-12-29 and tried on single sheets only: the map gets it with the next full bake. Then look at these streets, and at the Place André Honnorat, which is a garden today.
  - Four rules keep junctions free, all measured. Nobody drives onto one if the last place behind it is for somebody already on the way there (`_takes_room` in `ParisTraffic`): that halved the time cars stand on junctions. A junction is free for the others
    as soon as a car's tail is past the place where their ways meet (`_past`), not only when it has left. Who waits keeps others back only after 5 s (`THEIR_TURN`), but never where the lights change: that took 5 s of every green from those who turn left.
    And a driver looks at the next junction before the last one is left (`CLOSE` in `ParisDriver`), or it is too late to stop, but only if no car stands before that line: whoever is held up by a car must stay free to squeeze past it (`held`).
    When cars wait, compare the seconds they stand on junctions first (`tests/flow.gd`): that figure scatters less than the shares, and it showed the cause.
  - `roads.py` drops a piece of street without a word if less than 80% of it lies on roadway. The curbs of an island did that at the Carrefour des Tribunes, and nobody got onto the Allée du Bord de l'Eau: look with `reach.py` which lanes
    nobody reaches, and pave the place (`SCRUBBED` and `PAVING` in `woods.py`).
  - To let others pass a car whose way out is full sounds good and made it worse (3.3% instead of 2.1% waited for more than 30 s): the junction fills up.
  - Another is a quarter that one-way streets lead into and that nobody gets out of, because its other streets lie beyond the map: `roads.py` warns ("no way out for cars"), and `BOTH_WAYS` in `south.py` opens a street in both directions. Streets that hang together with no others and have less
    than 3 km of lanes (`ISLAND`) get no traffic at all.
- **Buses go where they fit**: `buses.py` drives one along every lane and turn of the finished map and writes `buses.bin` (`python buses.py`, 25 minutes on the development PC with `BAKE_SHEETS=3`, in up to 6 GB; every bake ends with it).
  What stands around the lanes is looked at in 12 strips from west to east (`Around`), a process for each: all at once the map with the suburbs took more than 8 GB, and the game beside it was pushed out of memory (until 2027-01-01). A way through several strips gets the least room of all, so the strips change nothing in the result.
  It knows lanes and parking spaces by their numbers: whatever changes `roads.bin` needs it again, a merge too.
  It repeats the steering of `AIDriver.drive()` and knows the sizes of the SC 10 and the PR 180: change them together. Its parking spaces stay free (`ParisParking`). A longer or wider vehicle needs a table of its own, like
  `long_reach` and `long_takes` for the articulated bus, which goes only where the shorter one goes as well.
- **The articulated bus is two boxes, not one.** `RoadUser.rear` (`RearSection`) is a road user of its own on one axle, which rolls after the joint: on rails, as a body and as an obstacle alike. Whatever asks
  where a vehicle is must ask for both (`Vehicle.overlaps`, `distance_to_body`, `furthest`; `TrafficManager._unseen`; the grid files the rear part, too). For the physics it is one body: the box of the rear part is a
  child shape that `RearView` moves, and only the front part has forces. Its model is an entry in `VehicleFactory.REARS` with its origin under its axle, and has two more objects: `bellows`, modelled around the joint and
  bent by `bellows.gdshader`, and `joint`, a stiff one from 16 m on. `tests/test_all.gd` checks it in `_check_joint` and in the minute of traffic in Paris.
  On rails its dark patch is an entry of its own in `TrafficManager.car_grounds` (`REAR` + the number of the bus).
  In flight the rear part hangs straight behind the front one. `linear_velocity` is that of the centre of mass, not of the origin: a bend worked out from it needs the difference.
- Whatever asks how close two vehicles are must respect `RoadUser.over`, by how much one is longer than a car at each end (0 for every car): gaps, junctions, crosswalks. A long one that swings out
  (`Way.sweeps`) shares a junction only with its own lane and holds it until its tail is out (`AIDriver.clearing`). In `_gap_corridor` it is three boxes, because one long box blocks the next lanes in a turn.
- **The edge of the map is a holodeck** (the owner's idea, 2026-12-27): a ring of squares as large as chunks around the map, with a floor, a wall 200 m out and a ceiling. `holodeck.py` works it out
  from the finished map (`holodeck.bin`, 27 s, every bake ends with it), for any outline: steps, corners and holes need no work. Run it on its own whenever chunks at the edge change.
  `ParisEdge` holds the data, `ChunkManager` loads the squares like chunks (`HolodeckChunk`), `Holodeck.strength` says how much of it there is (0 at 150 m from the edge, 1 at 25 m).
  - Its floor never lies below the Seine, which has two levels (`river` in `ground.py`). From 25 to 55 m above the ground the hall gives way to the suburbs again (`LOW`, `HIGH`): a flying car would rise through
    the ceiling and look down on a black roof. The flight itself ends at the edge of the map (`Flight._inside`).
  - The planks that `bake.barriers()` still puts there are only marks: they tell where one gets out, and the game leaves them out of the chunk (`ParisEdge.clear`). The test `_look_at_marks` notices if the numbers no longer fit.
  - `Layers.EDGE` stops everybody but the player and the player's car. Where a house, the river or a cutting leaves the map, a wall in `Layers.WORLD` stops the player too.
    Nothing but the player may count on ground out there: `City.ground_height` knows the floor of the ring, `City.chunk_has_land` stays false.
  - The suburbs vanish in the same tiles of 4 m in which the floor appears (`beyond.gdshaderinc`): change both together. Only merged blocks near the player use the shaders that leave out pixels
    (`paris_far_gone`, `paris_wall_far_gone`, switched by `ParisAround.dissolve`), because those cost time in the depth pass. The code is shared with the ordinary ones in `.gdshaderinc` files.
  - MSAA works with points beside the outline of a triangle, which can lie far outside when one looks along it. A test for the place alone left the outlines of vanished houses as white hairlines: ask the corners too (`inside`).
  - The city keeps its sky, whatever happens out there. A dark sky behind the houses looked like a storm. The ceiling begins to grow only when the wall stands: black tiles all over the sky looked like a fault.
- The survey draws the railing of some bridges piece by piece beside the deck. Each piece was a wall of its own down to the bed of the river: 78 stood before the arches of the Pont de la Concorde. `without_balusters` in `terrain.py` makes
  water of them, but not of a piece that touches the roadway: that left a hole at the end of the Pont de Sully. The test `_check_arches` looks through the arches. In the suburbs, where sidewalks are made up beside every
  roadway, they end with the deck of a `SEINE` bridge (in `build` of `ground.py`): those of the Pont d'Asnières and the Pont Maréchal Juin had reached down to the water like a dam.
- Bridges: the survey's lines on a deck are often missing or stop early. `BRIDGE_AXES` (`ground.py`) gives measured centre lines and `ROADWAYS` the part open to cars.
  Without an entry the ends come from the scan, and may stop before the quay's wall or run on into the street behind it: four bridges of the centre did until 2026-12-26. Look at both ends from close by.
  The survey often draws a curb across the roadway where the deck meets the street. `mouths` in `ground.py` carries the roadway on to the street, and `parents` in `terrain.py` drops
  the hairlines that are left (one stood across the Pont Saint-Michel like a sheet of metal). The test `_check_bridge_ends` drives over 97 ends: add the ends of new bridges to `BRIDGE_ENDS`.
  `LANDINGS` names the footbridges that one enters up some steps, drawn as a ramp.
  The narrow canal bridges take their height from both landings; `RISES` says how far the footbridges rise in the middle, `BELOW` which quays pass
  under a high bridge. `LOCKS` holds the canal's gates and levels, measured in the laser scan; `canal()` cuts the water into reaches (and adds the lake of the
  Buttes-Chaumont), which `crossings.py` draws.
- Only data under the Licence Ouverte (docs/CREDITS.md), never the ODbL: no OpenStreetMap, and of opendata.paris.fr only the street survey (PCRS)
  unless the page of a file says Licence Ouverte. The borders of the arrondissements (`ParisDistricts`) and of the towns come from BD TOPO through `tools/paris/districts.py`. The photos are to look at: nothing of them
  goes into the game. Facades are invented on purpose, and shop names are trades.
- The Louvre is `louvre.py`: ground plans of the survey, cut into pieces with a height, a roof and a style of front each. Its walls reach down
  to the ground wherever that is (moat, light wells).
  - Cars drive through it at two places, the guichets by the Pont du Carrousel and the Pavillon de Rohan (`louvre_parts.py`). Each is one composition with its arches centred on the roadways between the survey's curbs, and three tables in `ground.py` must agree with it: `PASSAGES` (what is open), `GATES` (the lanes) and the axes `GUICHETS` and `ROHAN`.
    Until 2026-12-30 the arches came from the pieces of the plan, and piers and jogs of the walls stood in the lanes.
  - The four ways into the Cour Carrée are in `louvre_doors.py`: each front is a straight line from end to end (`FRONTS`, measured in the survey) with its door in its middle. Wall, columns and vault come from that line, and `straighten` puts it into the ground plan, so that
    people keep clear of what is drawn. Until 2026-12-30 the vaults began at the survey's outline and the walls stood on a simplified one: one looked past the vault at the sky, and the plinths of columns had become pieces of wall. The colonnade stood 2 m too far out, and people walked in it.
    `FOOTWAYS` in `ground.py` has the same axes. The test `_check_louvre_passages` looks for gaps. Pictures that leave out what faces away from the camera show such holes, the lab's do not.
  - The bridge over the moat before it is `MOAT_BRIDGE` in `ground.py`: its parapets are measured in the photo, the survey has scraps of them only. The strip in `SCRUBBED` must reach past those scraps, or they stand in the moat as slabs, and the `RAMPS` of the
    landing must not reach beyond its walls, or the floor of the moat rises to a spike in every corner (`step` looks 2.2 m away from a wall).
  - The colonnade (`EAST`) is asked of the wall's place, not of the way it faces: short return walls that face east were taken for it and left out, which were the holes in Rue de Rivoli. The lab shows both sides of every triangle, so it never shows such a hole.
  - Where the pyramid stands today, the scan looks through its glass into the hall below: until 2026-12-30 the Cour Napoléon had a pit of 9 m with the Seine at its bottom (now flat: `PYRAMID` in `PLANES`; `LEVELLED` took its heights from the pit's own rim). Smeared paving is a steep slope: look at the heights.
    The survey calls the court a lane, so the two round gardens there are in `WITH_LANES`.
  - What is drawn from the inside only, such as a vault, throws no shadow, and the sun shone through a slit of 10 cm between wall and roof right into the gates. `passage` draws the outside, too.
- Sunlight would shine through houses, because their detailed walls have holes for windows and no floors: `ParisDetail._stop_the_sun`
  puts shadow-only walls behind them.
- Materials are numbers in UV2 (`paris.gdshader`, `paris_parts.gdshaderinc`), the same in `bake.py`: keep them in step. A finish (`FINISH` in `bake.py`) with a roughness below 0.05 is polished steel: the shader makes it a mirror (the Géode). Leave such a ball out of the height picture (`pictures`): it mirrored its own outline, with teeth.
- Triangles are cheap here (a million cost 0.3 ms); layers of leaves are not (see `leaves.gdshader`). So leaf cards are cut to
  the twig on them, and shadows come from solid shapes (`shade` in `tools/blender/tree.py`).
- A white glow around a black dot in a picture is a pixel without a valid colour: look for a negative number under `pow()`.

## The interface

- **What the player reads is in French, and looks like Paris in 1984** (the owner's decisions, 2026-12-29). [docs/INTERFACE.md](docs/INTERFACE.md) has the rule, the steps with their state, the approved mock-ups, how to write French there,
  and what stays English on purpose (debug screenshots, the log, the invented city). A new text goes in in French at once. Keep to its four styles: things from the street, the Minitel, printed paper, the métro ticket.
- What is printed takes its colours and typefaces from `Paper`. The plan itself is baked in the dark colours of a screen, and `printed` in `minimap.gdshader` gives each its ink: whoever adds a kind of ground to the plan (`tones` in `bake.py`)
  adds it to both tables there, or it gets a mixture of the others.
- What stands on the screen while one plays takes its look from `Enamel` and draws itself only when what it says has changed. Something that moves all the time is a node that turns or moves (the needle), or a shader. It keeps its size and its place,
  whatever it says. A new message goes to `Hud.tell`, what a key does right now to `Hud.show_prompt`.
- **The menus are pages of the Minitel.** `Minitel` is its screen: whatever stands there goes into cells with `put`, and `minitel.gdshader` draws them. No other letters, sizes or shades, and no Godot buttons on it. `MinitelMenu` makes numbered lines
  of it (`add_line`, `add_toggle`, `add_choice`, `add_gauge`), which work with mouse, keyboard and gamepad. A line has 38 characters, an explanation five rows of 37: `_check_pages` tells what has no room.
  - Its characters are drawn dot by dot in `tools/minitel.py` (8 × 10, in the order of Latin-1). A new one goes in there and not into a font file, then import `assets/ui/minitel_font.png`.
  - Enter and the mouse button act when they are let go. If a menu closed on the press, the player would jump with the same button.
  - Godot sends a movement of the mouse when a page appears below it. `is_mouse_moved` waits for a real one, or the menu opened with whatever line lay there. Numbers are read from the place of the key: on a French keyboard the key 1 prints &.
  - Godot's own menu actions know no button of a gamepad to choose or to go back (`ui_accept`, `ui_cancel`): `Controls` adds A and B. Until 2026-12-29 one could only move through the menus with it.
- **The métro ticket** (`MetroTicket`) is what one looks at while the main thread is blocked, so it is no Control: it hands canvas items to the renderer and asks for a picture (`RenderingServer.force_draw`).
  - Whatever makes the start or a jump longer gets a `ticket.next(share)` in `Game._ready` or `teleport` (the shares are measured times), and `MetroTicket.tell(i, count)` in its loop if it takes more than half a second. Try a cold start too, with `car_mid_cache_v1.bin` out of the way: the stripe stood still for 5 s there, while all looked well with warm files. `tell` does nothing when there is no ticket. Main thread only.
  - `force_draw` first works off all that worker threads have handed to the renderer: one picture took 5.9 s while they built the distant city. Give them work in batches (`ParisAround.start`).
  - Canvas items made by hand are interpolated between ticks, and while loading there are none: `canvas_item_set_interpolated(item, false)`, or they stand in the wrong place.
  - The engine's `delta` leaves out the time that blocked it: measure how long something has been on the screen with `Time.get_ticks_msec`.
  - Events may be thrown away only at the start (`force_process_and_drop_events`, against "not responding"). In a jump a key let go meanwhile would stay pressed.
  - Only a game that is the current scene shows it at the start, so tests and tools that make their own see nothing of it, and `--shots` puts it away at once.
  - `tools/ticket.py` draws the tickets and the engine's boot picture (`boot.png`) and prints numbers: copy them into `metro_ticket.gd` (test "the ticket lies where the script draws on it"), and import both.
- The minimap is drawn anew in every frame. Circles with smooth edges are the dearest thing one can draw there (a disc and a frame took it from 0.17 to 0.29 ms on the NUC): use the texture `_dot`, and put what never changes into a node of its own (`add_margin`).
- A font belongs into `assets/fonts/` with its `.import` file and a line in `docs/CREDITS.md`. `_check_map_names` looks whether it has every character of the map.

## Settings

- What the player can choose lives in `Settings` (static variables, saved at once) and in a line of `SettingsMenu`, below the heading it belongs to.
  The page is full. The next setting needs a second one (the key Suite of the Minitel), or a page of its own for the extras.
- Flying (`Flight`, stepped by `Vehicle` instead of its wheels) and teleporting (`Game.teleport`) are extras that the finished game may do without: `Settings.flying` and `Settings.teleporting`.
  A flight is silent (the owner's wish): `CarSounds` switches the engine off as long as `Vehicle.flight` is set, and starts it on the way down.
  It flies like a plane (the owner's request, 2026-12-31): the car goes where its nose points, `Flight.lever` sets the speed (`NOTCHES`, 0 = it hovers), and `Game` gives it `elevator` and `lever`, not `throttle` and `brake_input`. `least` and `most` in `Flight.step` are how fast it may still go down
  and up with the room that is left (`_in_time`): whatever makes it faster or steeper must leave it time to pull out, and the test `_check_flight` dives at the street at full speed. The camera tilts with the nose (`CameraRig._nose`), as it turns with the car: the player's view counts from there.
  From high up, `Game._set_focus` keeps the focus of traffic and people 60 m above the street, or the city below would empty. So the player's car can be 290 m away from `traffic.focus`:
  whatever puts distant cars to sleep must leave out the `occupied` one. After a jump the camera sees the old place for two more ticks: `teleport` waits before the ticket goes.
- **The command line** (F2), the directory (*Annuaire*) for the player: `Commands` knows what can be typed and ranks the suggestions, `CommandLine` shows them on the Minitel, `Game.run_command` acts. A new command needs an entry in `LIST`, its choices in `_choices` and a branch in
  `run_command`. New vehicles are suggested by themselves, by `VehicleFactory.DISPLAY_NAMES`: two with the same name need a `REMARKS` entry, other words for one go into `ALSO`. The test group `commands` spawns every kind in Paris.
  `VehicleSpawner` finds the room for one.
- **Finding a place by name**: `ParisPlaces` searches the landmarks (`CityMap.PLACES` and `LOCAL_PLACES`), the ring road, 812 famous buildings (`Monuments`) and 8,700 streets, for the command line (`gps`), F on the map and `--gps=`. It prepares the names once, all in one
  long text, and then asks each whole name whether it contains a word, instead of taking it apart (3 to 8 ms per letter on the NUC). Whatever has thousands of choices needs such a way of its own, not `Commands._rank`.
  Names in other languages go into `ALSO`, short forms into `SHORT`. The test `_check_places` lists what must be found first.
  `Monuments` is written by `tools/monument_names.py`, from a table of the French names of 1984 and the places in docs/LANDMARKS.md: a new landmark needs a line there. Whoever types "Danton" gets the street before the statue (`LESSER`).
- **Walls have one side for the physics.** A box whose middle lies inside a house touches none of its walls (`intersect_shape` finds nothing). A corner of a house stood through the middle of the articulated bus that way, and pushed it 1 m aside.
  Whoever looks for room with a large box also needs a ray from a place outside to its middle (`VehicleSpawner._is_free`).
- The owner's rule for the camera: the view the player sets stays until the player changes it. Whatever moves it by
  itself must be a setting that is off by default.
- The camera's distances in a car (`CameraRig.DISTANCES`, C) must fit every vehicle: a fixed near one cut off the tails of the Lincoln and the bus. `whole` works out from length and height what shows a car down to its
  rear bumper, `BEYOND` keeps the three apart for large ones, and `_check_views` tests all vehicles.
- On foot the camera looks past the player's right shoulder. With a wall there it stood behind that wall, which is solid from one side only, so nothing held it: half of all views from close to a wall below the ground were from outside until 2026-12-31. `CameraRig._keep_inside` leads it there from the player's head,
  as far as there is room. Whoever moves the camera's place must go such a way too, with a ray beside the ball: a ball that touches a wall already goes through it. `_views` and `_wander` (group `under`) look from every corridor and hall. In the player's head it doesn't draw the body (`IN_HEAD`).

## The drive at dawn (`RendezVous`)

The first piece of the game that one can win or lose (the owner's request, 2026-12-30): the way of "C'était un rendez-vous" from the tunnel before the Porte Dauphine to the Sacré-Cœur, against the clock. **It is an Easter egg: nothing in the game may announce it**,
no line in a menu, no mark on the map, no hint. The hours only decide when the two cars stand there: whoever opens a door before seven has the whole time.

- `LIMIT` is how long she waits (10 minutes, a first guess to be tuned after the owner's drives). `FilmRoute` holds what belongs to the place: the cars, the line, the gates (m along the line, radius) and the turns for the GPS. All of it in the game's coordinates and without numbers
  of lanes, so a bake leaves it alone. The test `_check_film_route` tells if streets have moved away from it.
- Whatever changes the line needs a drive along it: a car needs 1.3 m to each side of it, and only the finished walls tell (a corner of a house in Rue Norvins stood 0.6 m from it). The hilltop has no lanes to follow.
- The GPS has a fixed way for it (`GpsRouter.follow`), which it never works out anew. The way crosses itself and passes close by itself, so `keep_between` looks for the car only between the last gate and the next.
- The two cars don't appear in view, but whoever waits there and never looks away must get them too (`PATIENCE`). Without that the tunnel stayed empty for them the whole time (until 2026-12-30), and the test saw nothing wrong, because it asks for the cars as after a jump (`look_after_cars(true)`).
- The clock's pace belongs to `_keep_time`: `NEAR_TIME` within `AROUND` of the cars as long as they can be there (from 5:45 to 7:00 are 75 s otherwise), real time during the drive. Nothing else may set `minutes_per_second` meanwhile.
- **It starts below the roof right before the exit to the Porte Dauphine** (`RingRoof`), not in the long tunnel at the Porte de la Muette, 550 m before: until 2026-12-30 the cars stood in that one, and the owner looked for them in the right place.
  What settled it is the film (the owner's copy lies in the research folder, `Rendez-vous/`, with `Notes.md`: every street with its time). It fades in some 200 m before the mouth, and the wall of the exit begins right behind that. The way from here to the Étoile and
  to the Concorde agrees with the published distances to a few metres, and from the other tunnel it does not. The IGN's photo of today still shows the roof, over the northbound side alone, from one footbridge to the next. The rest of the way was compared with the film too, up to the stop.
- `RingRoof` is not baked: it goes into its chunks when they are read, like the hoardings, and `darken` puts it into the picture of the street heights, or the tunnel gets the light of an open street. That picture has a pixel per metre: an edge of what is covered must run
  through the middle of a wall at least 1.5 m thick, or one sees its steps in the light on both sides. It also closes a gap of 1.9 m in the parapet beside the cars, where two sheets of the map meet (z = -1600). A bake that draws the roof itself has to take all of this out.
- A jump onto that place in a car lands beside the two cars. On foot it ends in the Avenue du Maréchal Fayolle above: from there one gets down only by car. `--at=-5607,-1481` starts beside a car on the open road, 130 m before them. The name "Porte Dauphine" on the map lies 0.85 km away.
- The first car of a game started at `--at=` on that very place stands right before the Ferrari's door, and then one gets in at once, without the way through the door: a test has to move it.
- `FilmRoute.clear_lane` moves one lane of the ring road over by 0.75 m, when the map is opened: the hard shoulder there is too narrow for a parked car, and drivers stopped behind it.
- During the drive the clock keeps real time and few cars and people are about (`_hush`). Every way out must give that back: `_stop`, `_farewell`, `_let_go`, `finish_now`. A new way to leave (such as the jump of `Game.teleport`) must call `finish_now`.
- `Sweetheart` walks by herself and looks for a way around a parked car (`finds_way`): the player usually stops right between the stairs and where they get out. She waits for a car that moves, and stays where she is if a wall is in between.
- `Embrace` bends both people by hand with `Puppet`, like `BoardingAct`, and hands them back in the same order: bones, parent, place, and `player.teleport` last. `Puppet.lay` lays a hand flat on a back; before it, fingers stuck out like forks. Look at it with
  `tests/embrace.gd` after any change to `Puppet` or to the two models: no number tells whether it looks tender.

## Trains (`scripts/rail/`)

The métro of 1984, line by line (the owner's wishes, 2026-12-30): line 6 with its MP 73 and lines 2, 3, 3bis, 5, 7bis, 9 and 12 with their MF 67, lines 7, 8 and 13 with their MF 77, line 11 with its MP 55, lines 1 and 4 with their MP 59 and line 10 with its MA 51 run, above and below the ground. What comes next, in the agreed order, is in [FIXES.md](FIXES.md), "Wishes for later". The parts are made to serve other lines and the railway too.

- **`RailLine` is a line with its timetable**, read from `assets/paris/rails.bin`, which `tools/paris/rails.py` works out (15 s, every bake ends with it; it needs `idfm_*.geojson` from `fetch.py` and the finished ground). A place on it is how many metres it lies along its middle, `off` metres to the left.
  In the open air it follows `metro.LINES` point for point, or the wheels leave the tracks. Whatever changes the ground beside the line or `metro.py` needs `rails.py` again. A new line is an entry in `LINES` there.
  So does whatever moves lanes or footpaths (`straight.py`, `clear_lanes.py`, `walks.py`): the piers below the stations of 1903 stand wherever no lane is in their way (`piers`). With eight lines it takes one to four minutes, most of them for `network.py`.
- **No train is a node, and none ever makes a decision.** 40 slots share the round trip of 67 minutes, and the clock says where each one is (`Trains._look_up`): the network costs nothing where nobody looks. Whether a slot runs is decided inside a tunnel, by the hour (`share`), so nobody sees a train appear or vanish.
  The trains keep real time, while the game's clock runs sixty times as fast: that is why they come every 100 s in the rush hour and not every 1.7.
  - A direction (`ride`) goes from loop to loop: it begins and ends `AWAY` (155 m, `rails.py`) behind the last station, out of sight around a bend, and `turn` is the time a train stands there. Until 2026-12-31 it vanished from the platform as soon as its doors were shut.
    Where the loops of 1984 ran is published nowhere: `loops` has the radius of ours. They must lie as deep as their stations, or they come up into the street.
  - **A line that ends in a ring** (7bis behind Botzaris; `RailLine.ring`, `RINGS` in `network.py`): its points are the way to the fork, once around, and then 120 m (`TAIL`) of the way back once more. Direction 0 ends on that piece at full speed, and direction 1 starts there in the same moment, at the same place and speed: nobody turns round, and the cars keep their numbers.
    So a place behind `end` is another one before the fork (`mirror`), with left and right swapped. `real` gives the one that the ground knows, `whole` is the round trip. Whatever draws a tunnel, looks for a station or measures how far somebody is must ask one of them, or it finds a tunnel twice or not at all.
    Its stations have trains in one direction only (`serves`). `rides` says how many times the trains of a line go each way, `UnderStation.in_use` which platforms are lit.
  - **A line that parts** (7 behind Maison Blanche, 13 at La Fourche; `RailLine.fork`, `FORKS` in `network.py`): every second train goes to the other end. That way, the limb, has places of its own behind the end of the line (`limb`), from `TAIL` before the fork on, over the same points: the tracks that both ways share.
    A train goes over from one count to the other there (`GOES_OVER`), and nobody notices. `counted` gives a place on either way as one meets it on a trip from the first station: ask it before you compare two places, and `real` before you ask the ground.
    A `ride` is a direction, and 2 more for the other end. All rides of a line take the same time, with what a train waits behind its end: otherwise two meet on the tracks they share.
    Below the ground only one of the two ways is there at a time (`RailTunnel.on_limb`), the one that the player's train takes, because the tunnels of both lie in each other behind the fork. On foot one sees no further than the fork.
    An end may lie beyond the map without a station on it (the Kremlin-Bicêtre): then `lasts` is -1 for it, the trains carry their people along and come back with others, and `goes_to` still names it.
    The distances along a line jump by 100 m behind its first way, while the points jump by a kilometre: whoever works out a distance from the points of `rails.bin` by itself puts the stations of the limb somewhere else (`Stop` in `stations.py` is given them).
  - **A line whose directions have tunnels of their own for a while** (10 at Auteuil; `RailLine.eye`, `EYES` in `network.py`): the way out is part of the line itself, and the way back is its limb (`limb`), from `TAIL` before the fork to `TAIL` behind the place where both are one again. So a train on its way back goes over from one count to the other twice.
    Such a line has no second end: ask `parts` for that, and `has_limb` for places behind the end of the line. On the tracks that both share, a place alone doesn't say which count it belongs to: `counted` wants to know whether one is on the way back.
    Below the ground the limb is there whenever the ridden train goes back (`RailTunnel.on_limb`). `PASSED` in `network.py` lists the stations where one direction doesn't stop: they have one platform in use, and `served` in `stations.py` plans no stairs to the other one. `SHUT` has those where nobody stopped in 1984 (Cluny).
  - **A line that comes from behind the edge of the map in the open air** (13 at Malakoff; `RailLine.edge`, `firsts` is -1): its trains go on for 155 m beyond, where nothing is. The shaders of the trains (`ends`) push whatever lies behind the edge back along the car, so that a train comes out of the holodeck's wall car by car, and while somebody
    is aboard out there `Holodeck.away` keeps the hall from being drawn around them. Each test that looks at chunks along a line must leave out those that are not on the map.
  - At its last station everybody gets out (`RailLine.is_last`), the train leaves empty and comes in empty on the other side. `Train.empty` has a bit for each car without passengers: whatever draws or counts people in a train must ask it.
- **How deep every line lies is worked out for all fifteen at once** (`tools/paris/network.py`, 45 s; 2026-12-31; `solved` keeps the answer in `raw/` until the map or a script changes), because each crosses 5 to 11 others. Lines 6, 2, 5, 3, 3bis, 9, 12, 7bis, 8, 7, 13, 11, 4, 1 and 10 are in `rails.bin`: every line but 6 takes its path and heights from there, and not from `rails.path_of`, which knows no other line.
  - Line 6 stays as it is, and whoever crosses it below the ground passes below it. Elsewhere the younger line lies below, except where `OVER` says otherwise. Every tunnel then lies as high as the street, whatever the map has below it, the slopes (4%) and the other tunnels allow: there is exactly one such answer.
  - After a change to the map or to a line run it, and read the last lines: they come from the finished shapes and not from the rules ("WHAT IS WRONG"). Below them it says of the deepest stations what holds them down. `--search` looks for a better `OVER`, `--picture` draws the network.
  - The open data draws some pieces of a line with an end that runs back over them (line 1 went 15 m to and fro below the Châtelet, and its platforms had gaps in their walls): `unfolded` cuts such an end off. `EASED` softens a bend that is a corner there (20 m behind the Bastille, tighter than any train takes).
    Whoever adds a line looks at how sharply it turns from metre to metre before anything else.
  - The heights of the ground give all water the bed of the Seine, and the walls of canals are drawn that far down, too. Under the canal at Jaurès that looked like a ditch 27 m deep: `CANAL` leaves it out, so whoever draws a tunnel there has to take these walls out of it.
  - **The platforms of lines 1 and 4 are 92 m long and not 76** (made longer in the 1960s for trains of six cars): `LONGER` in `stations.py`, `half` of a `Way`, and in the game `RailLine.half` and `bays`. Whatever asks how far a platform reaches must ask its line, and not `RailStation.LONG`, which holds for the stations in the open air.
  - A line ends at its last station on the map, wherever it went in 1984. The loops behind the ends are made up, as for line 6. What the signs and the trains name as its end is `bound` of its `Way` (Créteil-Préfecture on line 8).
- Their cars are drawn in shared batches: `near` up to 75 m (20,000 triangles, one looks in), `far` up to 420 m, `tiny` up to 3.5 km. Within 125 m a car lies on the track with its two bogies, further away its two joints will do. Custom data: how far the doors are open (left, right), lamps and number, the turn of the wheels.
  The last car is the first one turned round, so its doors change sides. The models come from `tools/blender/mp73.py` (`--mf67` for the other old one), `mp59.py` (`--mp55` for its older sister) and `mf77.py`, which replace the numbers and parts of `mp73.py` that are theirs, their paint from `shaders/paint.gdshaderinc` (`before_film`, shared with the cars).
  `RailLine.train` says which one runs on a line, `on_tyres` whether it needs treads and guide bars (`RailBed`) and which sounds it makes (`TrainSounds`).
  The cab of the MP 59 narrows to 2.10 m from 0.4 m behind its front on (`TAPER`), which no side view shows: taken for as wide as the body, the front came out 14% too tall in every photo. Its lamps have a blue glass in front (part 30 in `train.gdshader`), and its stripes lie lower than those of the others (`belt`).
  **The sizes of a kind of train are in `TrainKind`** (`RailLine.kind`): how the cars are strung together, the doors, benches and seats, and the places to stand. Whoever draws, fills or walks about in a train asks it: until 2027-01-01 these were constants in four scripts. The MF 77 has doors that swing out before they slide (`door_out`, in both of its shaders),
  sofas along its walls (`lounge`) and a body wider in the middle (`skin`). A new kind needs a branch in `of`, a model with the names of the others' parts, and a look from inside, with people in it.
  The MA 51 (`ma51.py`) has three bodies on four bogies, two of which stand below the joints. In the game all bogies belong to the long bodies, and the short one in the middle has none. Its cars are not equally far apart (`strung` of `TrainKind`), and there is a third model, `inner`: a nose with a room for passengers behind it.
  `livery` in `train.gdshader` is the blue of a kind (`trains.gd` sets it), and `roar` of `TrainKind` how many dB louder it rolls than others.
  Two stretches where one sees the trains can lie closer together than a train is long (40 m, before the Quai de la Rapée): it is seen in both at once then (`RailLine.in_sight`). With only the one where its middle is, cars popped up in the second.
- **Only the trains near the player are asked where they are** (`Trains.awake`): a line sleeps until somebody comes near it, asked in turns every `ASLEEP` ticks. So fifteen lines must not cost more than two. Whatever goes through all trains in a tick undoes that.
  A line that is nowhere in the open air wakes up only for somebody near its stairs or in its tunnel: a test that brings a train (`bring`) from elsewhere boards one that stands still where it was, until the line's turn comes (`_check_deep_stations`).
- **What the baked map lacks goes into its chunks when they are read**, like the roof of `RingRoof`, on worker threads: `RailBed` lays ballast, sleepers, treads and guide bars, `RailCut` digs out cuttings, takes away what `metro.py` left standing on the platforms and opens the tunnels, `PassyStation` draws the station that `metro.py` never had.
  A bake that draws any of this itself has to take it out there.
  - The scan had the ground up to 2.2 m above the rails (the roofs at Saint-Jacques, slopes before every mouth). `RailCut.dig` clips the triangles of the ground out of convex pieces and closes the sides with walls. `clear` takes triangles only if all three corners lie on the same side of the line, or the deck goes with the railing.
  - `ParisMap.open` reads the rails before the roads: footpaths must keep out of the station Passy, which was a lawn.
  - Whoever climbs down into a cutting must get out again: at its open end the track leads onto the viaduct, where one drops through the deck to the street. The bed is laid in pieces of 4 m, and they must end where a cutting does (`_parted`): two cuttings had a gap of 1.5 m
    in their floor with nothing at all below it. The test `_cuttings` looks for such gaps and for steps on the way out.
  - The survey has footpaths on the floor of three cuttings, on both sides of the tracks, and others lead over the edge of what `RailCut` digs out: until 2026-12-31 people walked beside the trains at Saint-Jacques, or stood in the air at the end of the station.
    Every line of `dug` is a closed box of `RailRoom` now, and `_push_out` moves the paths of the street clear of its corners. A new cutting needs nothing more: the test `_walkers` compares each footpath near one with the finished ground.
    In a bend neighbouring boxes leave a wedge open on the outer side, wide enough for a path to end in it: they overlap there. The same wedge kept triangles of the old deck across the tracks (`_in_one` in `RailCut`).
  - The decks of the viaducts and the platforms are solid. Whatever looks for the street by a ray must not start above a viaduct.
- **The stations** (`RailStation`; Passy has its own script) are drawn into the chunks the same way, after photos and the one plan of 1906 that they all follow, with stairs from the street: up to a hall below the viaduct (`HALL`), straight to each platform (`STEPS`), or down from a house (`HOUSE`).
  `RailPen` draws in the line's own measure: x along it from the middle of the station, y from the top of the rails, z from the middle outwards, both sides at once. `add` is what one sees from afar and runs into, `add_fittings` the rest (lamps, benches, plates, posters), which lies in the chunk's detail.
  - Where the stairs of a station end and how high the street lies there is in `rails.bin` (`beside`), so that worker threads need not ask the ground. `RailRoom` keeps footpaths, parked cars and street furniture out of all that: it changes the map when it is opened, and no number. Cafes are counted by the walls of their houses, so none can go:
    one whose terrace lies in such a room becomes an ordinary shop (`without_terraces`), and `outside` drops its murmur and its guests, also those who sit just beside the box.
  - What stands in a doorway or between two gates has pointed ends for the physics (`RailPen.pointed`). A body slides along a wall only if it meets it at more than 15°: a runner stuck to the end of a gate.
  - At night a station is lit by its own lamps (`RailStation.lamps_near`, asked by `ParisMap.lamps_near`).
  - The four of line 2 (`OLDER`) have platforms, halls and stairs of the same script and everything above them from `RailCanopy`. `PLAN` says at which end the stairs are: where the survey leaves room on the strip, not always where the real ones are.
  - The rows that `RailCut.clear` gets may overlap, one for both sides of a line and one for a single side: `_in_one` gives a mask of the sides, so a triangle goes if all three corners share one. With the first row that fits alone, strips of the old deck stayed.
  - **What of the baked map stands in a line's way goes when its chunk is read**, by three tables along the line. `RailPlots.GONE` has houses with their walls, roofs and shops (a row must hold the whole outline: one that began 3 m too late left two walls of a tower standing at Stalingrad, and `OWN` in `rails.py` puts our own pier in such a place): the survey calls whatever is of stone below a viaduct a house, and those walls stood between the tracks, although no ray through a chunk's triangles found
    them (the game draws them apart: `_houses` in `trains_check.gd` looks for them). `RailDeck` replaces the pieces of viaduct that `metro.py` had up to 3.4 m too high (`RailLine.again`, worked out by `rails.py`), and `RailTruss` the plain deck over the railways of the Nord and the Est by the two truss bridges of 1902.
    A bake with the heights of today leaves nothing of the first kind (`first` in the `LINES` of `metro.py`); the other two tables stay.
    `RailDeck` also hangs the bowed girders on every ordinary span of lines 2 and 6 (`_bow`): `rails.py` finds the columns in the finished chunks (`RailLine.columns`). They leave out stations, cuttings and spans of more than 36 m. `RailBed` takes away the slanted strips that `metro.py` had on the deck instead until 2026-12-31 (`OLD_BRACES`).
    Two of its rows for line 5 are halls beside the Gare d'Austerlitz that were being torn down when the scan was made: a roof flat on the ground that ran up to the viaduct like a sail. Some 2,200 larger houses lie flat like that all over the map (FIXES.md).
  - A tunnel's mouth is 22 m deep, unless a station below ground begins sooner (`deep` in `rails.py`, Saint-Marcel): the last 11 m of its platforms lay in the mouth's bare tunnel.
    The same station lies hardly 6 m below the street. The survey's second flight of stairs there ended inside its vault, above the platform, where nobody sees it (the vault is drawn from below only) but everybody runs against it: `RailPlots.LIDS` takes such stairs away and closes the sidewalk over them.
    A lid must have every point that the ground has along its rim (`open_lids`), or cars and people fall through the slits. The one at Buttes-Chaumont covers a hole that the survey has where the stairs of the lifts' house come out.
    `clashes` in `tests/under_check.gd` names one place per room and chunk only: look again after each one that is gone.
  - Two stations of line 5 have scripts of their own, kinds of their own in `RailStation.PLAN`, and `ours` in `rails.py`. **Quai de la Rapée** (`RailQuay`) lies in a cutting beside the Seine: whatever belongs to the square has its height in the game there and not above the rails, because the rails fall along the station and the square does not.
    Its box is no `dug` line, so it opens the ground by itself: `RailQuay.clear` takes the survey's walls off the bridge over the canal and cuts the quay's wall beside it down to its parapet (`RailCut.open` takes ground out of a box and closes nothing), and `floors` keeps the paving out of the hall.
    **Gare d'Austerlitz** (`RailGallery`) is a closed box that hangs in the great hall. That is a landmark, whose walls have openings for the trains to be seen but not for the physics, and none for the door of the ticket hall: `open_hits` cuts all three out of what is solid (a chunk of `RailBed.stand_in`), `open` the door out of what one sees (`ParisAround._read_landmark`).
    The great hall has walls and windows on its inner side, too, and two of them stood across the ticket hall and the stairs: `open` takes whatever lies in one of the station's `rooms` out of the landmark. Whoever builds a station into a landmark has to look for that.
    Without that wall the sun lay on the steps, because what is drawn from the inside only throws no shadow: `_shell` is the outer side of it all, which nobody sees.
    Its lamps are on all day (`TILED` 5 and 6 in `paris.gdshader`), because no window ever let the sun in.
  - A second viaduct above a line's own (line 5 in the Salpêtrière) is `RailLine.over`: `rails.py` finds it, `RailDeck.clear` takes away what lies that high. Piers of stone that a line needs and the map lacks are `stones` of a `Way`.
  - **The bridge of line 8 over the Marne** (`RailMarne`) has places in the city and not along the line, so a new path for the line leaves it where the river and the motorway are. `RailDeck.parts` hands its pieces on, `gone` takes away the plain deck that `overpasses.py` bakes there (the 8th entry of such a row for `RailCut.clear`: what is solid goes as well).
    Its rails are pinned to the scan's heights (`metro.MARNE`, `PINNED` in `network.py`), because it falls by 4 m in 100.
    The slab at Maisons-Alfort under which its tunnel begins lies above the street (`COVER`). A house stands right behind it: its walls stay, and `lift` raises the feet of those that reached down between the tracks.
  - **The bank of line 13 in Malakoff** (`RailBank`): `rails.py` hands all of it over as cuttings with a gap at each street, so the ground goes out all along, and the walls stand where that ends. The baked map has the railway's gravel, its tracks and plain decks there.
    `gone` takes away what lies wholly within our walls, and `cut` cuts off what reaches across them (`RailCut.split`): a deck or a track that carries the railway beside us, of which `RailCut.clear` leaves every triangle alone. A piece of deck 20 m long lay across both tracks that way.
    The station on it, `RailMalakoff`, has its hall at the foot of the bank and a passage below the tracks. What carried the baked deck there stood in the passage as two walls that no picture showed: only people who ran through it found them.
  - **Bastille on line 1** (`RailBastille`) lies in a cutting of its own between two tunnels, half of it in a bend, across the Canal Saint-Martin. Three tables belong together: `AIR` in `network.py` (how high the rails lie there), `STOPS` (the middle of the platforms: the open data has it 16 m too far west)
    and `open_from` with `covered` in `rails.py` (where one sees the sky, and how high the street lies above each mouth, because both ends of the platforms lie below it).
    The map has one roof of today there, whose house stands askew to the line: `RailPlots.ASKEW` takes it in boxes that only know their outline together (`also`), and only above `low`, because the canal goes on below. `LIDS` makes the sidewalk towards the Place whole again, where flower beds and a window over the canal are today,
    and `FILLED` closes ground where the map has none. Whatever swings out in the bend has `SPARE` more room at the edge of the platform.
    Both ticket halls are made up: the real ways in come from the halls of lines 5 and 8 below the Place.
  - Low walls of today that stand right before some stairs go into `RailPlots.BARRED` (La Fourche), which closes the sidewalk over them.
  - Bel-Air (`RailTrench`) lies in an open trench in the middle of Boulevard de Picpus, which nothing on the baked map knows. `cuts` in `rails.py` gives the line there by hand, and it is dug out by 4.7 m to each side: with 4.3 m, half of the survey's own
    walls stayed along the edge, up to 3.2 m high. Its platforms stand 0.4 to 1.8 m above the street, and the rails before the Nation end higher than it, too: nothing in there may take for granted that the street is the upper one (`crest`, `BED`; the gravel lay across the passages and the sidewalk once).
    Heights of the register that are only filled in (`methode_d_acquisition_altimetrique`: "BDTopo") don't count: two of them put the rails 1.4 m too low, and only the stone foot of the wall in the photos told. The street falls by 1.7 m along the station, so whatever follows it takes its height from `rims` in `rails.bin` (`RailLine.street_over`). The house that the survey has in its place goes out of the chunk (`RailRoom.without_house`: cafes know their walls by number), and `lighten`
    writes the floor of the trench into the picture of the street heights, or it gets the light of a tunnel. No path of the map leads across its footbridge: `RailRoom` ends them all there, because they turned back in the middle of it.
  - Nothing may stand on the last steps before a stairway: `RailRoom` keeps `BEFORE` clear, of trees too.
  - The signs are cells of one picture (`tools/station_signs.py`: each line has an entry in `LINES` there, with its colours and its connections, and one in `EYES` if some of its stations see trains in one direction only; which also writes `station_signs.gd`; import the picture afterwards).
- **Riding** (`TrainRide`). Trains have no bodies. Whoever is aboard is a place in a car's own axes (`at`) and moves there among a few rectangles, so no bend, tunnel or jump of the clock can throw them out. Whoever is not is pushed off the train's side (`_touch`), and on the tracks to where there is room.
  Its tick comes after those of the player and the trains (`process_physics_priority`): an order that must stay, or the player hangs back by one tick, 30 cm at full speed.
  - In a bend the middle of a long car stands up to half a metre away from the platform. Somebody who ran against it there slipped into the gap and was pushed out on the other side, through the train (Mairie de Montreuil, until 2027-01-01). The edge of the platform holds them now (`KERB`), and an open door lets them step over.
    A test that tries the doors must not take steps as long as the doors are apart: with the MA 51 all its runners met the wall beside one.
  - A station whose `station_open` is 0 is "fermée pour travaux", and the train keeps its doors shut there. If that is the end of the line, the game goes on to the next open station by itself (`Game.skip_ahead`), so nobody is stuck in there.
  - The last car is the first one turned round. When a train goes back, the cars change their numbers and three of them their axes (`_turn_round`).
  - The camera's three views (C) are places in the car's axes, too (`CameraRig._in_train`). Beside a train its arm asks `clear_way`, because there is nothing it could run into.
  - `RailTunnel` builds the tunnels around the ridden train only, closed all around, on worker threads, and with them the hall and the corridors of the station it comes to (`FROM_TRAIN`): one looks into them through the arches on the platforms. The city above goes on being drawn. The Seine's plane is hidden in there: the rails at Bercy lie lower.
  - `Trains.skip` moves the clock of all trains at once. Whoever is aboard needs `catch_up` right after it.
- **One can drive through the tunnels** (the owner's question, 2027-01-01: "why can't I drive through?"). They had been built around somebody on foot or in a train only, and each mouth ended in a black wall for a car.
  - A mouth is the city's as far as its 22 m go (`RailCut.add_mouth`). At its end `RailTunnel` has a black board and a solid wall (`_caps`, `_gates`), and takes both away as soon as the tunnel behind them is there (`_open_mouths`). Whoever comes along the tracks within `APPROACH` of a mouth, on foot or in a car, has it built (`_comes_to_mouth`).
    A tunnel that ends for good (behind the last loop) has a wall of its own (`_end`): nobody may fall out of the world there. For a car the floor must be there where it will be in 0.8 s (`SOON`).
  - A car that somebody leaves down there would fall as soon as the tunnel goes. So it is put away with the tunnel (`Vehicle.stored`, `RailTunnel._look_after_cars`) and stands there again when they come back. Whatever goes through `traffic.cars` and expects them in the world must leave those out.
  - `Vehicle.below` says that the player's car is in a tunnel: people and drivers in the street above take no notice of it, and its lamps light up by themselves. The light of a car doesn't reach `tunnel.gdshader` and `under.gdshader`, which ask for none: both reckon with the headlamps themselves (`beam.gdshaderinc`, `RailTunnel.shine`). They are brightest right below the horizon (`core`): a floor that the light only grazes stayed dark without that. The sound of the own car goes over to the bus `Sound.TRAINS`, which has the echo.
  - Trains have no bodies. `TrainBodies` lends one to each car of a train near the player's car, in a layer of its own that only cars ask for (`Layers.TRAINS`), with a front that slants towards the other track. Where a car is caught between a train and a wall, the train runs through it (`_is_squeezed`), or the car would be shot through the wall. The camera asks `TrainRide.clear_way`, in a car as on foot: it looked out of the train that came from behind. In a car its arm gets as short as 5 cm there: a train that pushes a car sideways before it comes that close to the point the camera turns around. It does not ask for these bodies, whose slanted front lies up to 0.8 m behind the one that is drawn.
    The ends of the platforms are pointed for the physics (`POINTED` in `UnderStation`): square as they look, they stopped a car dead that came a little too wide around the bend at the Place d'Italie.
  - `Passengers` exist around a player on foot, in a train, or in a car below the ground, but not around one who drives through the street: ask `Passengers.here` there, never the player, who is not in the tree then (an error in every frame, which only a game with a window wrote into its log). On the platforms nobody minds the car yet.
  - The group `metro_drive` (`tests/metro_drive.gd`) drives in at Passy and right through a tunnel from mouth to mouth, lets a train push the car, leaves it and comes back for it. The same script drives anywhere along a line and takes pictures.
- **Houses on a slope hung into the tunnels.** The front of a house goes down to 0.7 m below the lowest street around it, on the upper side too, and at Passy a corner of one hung from the tunnel's ceiling beside the tracks (25 fronts, most along lines 6 and 5). Only what one sees goes that deep: what is solid doesn't.
  `hanging` in `rails.py` finds them, `ParisFacades.lift` makes them end above the tunnel when the chunk is read. It knows them by their numbers in the chunk's file, so run `rails.py` again after every bake. Judge each metre of a wall by the street right there: by its lower end, three walls beside low tunnels were left out. None ends higher than the street at its lower end, or one would look in below it. The group `paris_map` looks at every house over a tunnel.
  Where platforms go on into a mouth, the tunnel is wider there: ask `RailCut.half_at`, not `HALF`. At Passy the gravel ended before the walls did, and the platforms had no end towards the tunnel. `_mouths` in `trains_check.gd` looks all around in every mouth.
- **The stations below the ground** (`UnderStation`) are not in the chunks: `RailTunnel` builds one on a worker thread when the player comes near its stairs, its rooms and corridors at once and its platforms with the tunnels. In a chunk only the gate at the foot of the stairs is taken out (`open_gates`).
  `station_open` is 2 for them, and 1 in the open air: whatever asks for a platform under the sky must ask for 1.
  - Stairs that are missing in `metro_entrances.txt` (Picpus, Stalingrad, Hoche, Église de Pantin) are lines in `ADDED` in `rails.py`, for each line of the métro: `added` lets `metro_entrances.py` build them there, and `RailStairs` puts them into the street when the chunk is read, with the heights to stand on, the ironwork and room for the walkers. Once the list has such a line and the sheet with its chunk is baked again, take it out of `ADDED`. No stairs may lie in two chunks.
    Whatever skips `bake.shared` must turn its triangles towards their normals by itself: half of each wall there could only be seen from behind, which looked like a grey sheet over the steps (the group `under` counts them).
    Those of Pelleport and Saint-Fargeau are inside a house (`plumet.py`, kind "h"), which comes with them. `RailStairs.house` is what it takes: the plain house that the map has there goes first (`RailPlots`), and its box must hold that one's whole outline, which stands askew.
    On a slope their stone rim stands no higher than `HIGHEST` above the street at the top step. Two stairs whose feet look at each other from less than about 6 m leave no room for a plan (Trinité): give the station another way down, or take one out.
    They bar the way for footpaths (`RailStairs.room`): one that led across the steps at Hoche sent people down into the shaft.
  - **Where the rooms and corridors of a station lie is planned by `tools/paris/stations.py`** (2026-12-31; its first lines say how), clear of the cellars, the street, other stations and the tunnels of all lines. Its answers stand in `tools/paris/station_plans.json`, a line per station, in git: they stay as they are until somebody
    asks for others (`--again`), and one may correct a plan by hand there (`Plan.write` says what the numbers mean; those of line 6 are all by hand). `rails.py` hands the plans of the lines that run over to the game in `rails.bin`, so run it after every change to them.
    - After a change to the map, the entrances or a tunnel run `python stations.py` (50 s): it asks all plans whether they still fit. A line that goes on behind its old last station needs a new plan for that one: its corridors lay where the tunnel is now (Porte de Saint-Cloud). For a new line `python stations.py 2`, then look at the pictures (`--picture`).
    - First it tries a hall right over the tunnel at one end of the platforms, for which `network.py` keeps the room free (`FORK`, `FORK_WIDE`). Of the 302 stations below ground on the other lines it planned 243 at first. 11 have no room for any way in (Madeleine, Trinité, Jussieu, Pont Marie...): those need a plan by hand or the hall of another line. 48 have no stairs left for them,
      either because the list of entrances lacks them, or because another line of the same name took them all: these want a connection to its hall.
    - Where the stairs in the street lead down right above the end of the platforms (Bréguet-Sabin), the hall lies further out (`BELOW`) and one passes below them. Where several lines share too few stairs, `FIRST` names the line that gets them all.
    - What the script and the game must agree on: the sizes at the top of the script (`UnderStation`, `UnderSkin`, `RailTunnel`), the room for the ticket office (`has_office` and `OFFICE`), and how the shaft of open stairs looks (`Door.lifts` and `open_gates`).
  - **Corridors between two lines** are ways in the plan of one of them (`python stations.py --connect 2 6 --at Nation`; ends of the kind `LINE`). `UnderStation.open_all` lays out all stations first and then opens the walls on the other side, `Layout.linked` has the stations that one gets to on foot, `change` the way from platform to platform.
    Name the lower line first: the grid in which the way is looked for begins at the height of the first one's rooms, and the other way round it says "no way between them" (`--connect 12 4`, not `4 12`).
    Whatever asks whether somebody is inside a station, or draws one, must ask the linked ones too: `RailTunnel` builds both, and keeps a short list of what is near instead of asking all stations in every tick.
    Where three lines meet in one hall (République, the Nation), one looks through it into the corridors of the third: `Layout.beyond` has those, and they are built as well. Until then there was a black hole.
  - **A station that has no stairs left** takes those of another line (Opéra and Madeleine on line 8, four on line 7, Jussieu, Odéon, La Motte-Picquet and both Michel-Ange on line 10, the Invalides and Montparnasse on line 13, République and the Place des Fêtes on line 11, the Gare de l'Est, Réaumur-Sébastopol and Raspail on line 4, Concorde and the Nation on line 1): `python stations.py --through 8 3 --at Opéra` plans a room over its tunnel and a corridor from there to the other hall. `Layout.host` is the station whose stairs one takes: ask it for `doors`, or nobody ever comes to those platforms. The two lines must run over together.
  - Where a platform lies in a bend (Nation has a radius of 128 m), nobody may walk straight from one end to the other: they end up over the tracks. `Passengers.walk_along` puts the points of the bend in between.
  - How far the corridor at the foot of some stairs reaches is measured in the finished chunks (`all_doors`), and no further than `CORRIDOR`: until 2026-12-31 the wall of the next stairs counted for 66 of 595, up to 9 m too far. A plan looked fine then and led through somebody else's steps.
  - The way between two lines is the cheapest one first. If that can't be drawn, every pair of doors is tried, down to a width of `TIGHT` (2.40 m), and the corridor may slope by some centimetres to a height at which there is room: without that Palais-Royal had no way. What helps nowhere is a hall that its own corridors wall in
    (Hôtel de Ville on line 11): then draw the corridor first, with one of its stairs left out of the plan, and lead these stairs to the hall after it. Both fitted that way.
  - Beyond the city's border the map can have real stairs of the métro as ordinary ones outdoors, a few steps into a pit with a parapet (Château de Vincennes). Ours go in the same place, `LIDS` and `FILLED` of `RailPlots` close what is left of the pit, and a line in `PITS` of `rails.py` says that its floor is not the street.
  - `CORNERS` in `UnderStation` has points to pass on the way from the footpath to some stairs, where the straight way leads through the corner of a house (Denfert-Rochereau on line 4).
    `FOOTPATHS` beside it names the right footpath where another one is nearer: beyond the city's border the ends of a path lie far apart, and at Billancourt the way began in a court behind a house.
  - What a station looks like is a line in `LOOKS` (tiles, lamps, seats; `"2 Nation"` where two lines have the same name). `FlatPen` draws a room in its own axes, `UnderSkin` the walls, floors and vaults, with the light of the lamps worked out at every corner: `under.gdshader` asks for no light at all.
    The Nord-Sud's tiles are a vault of the part `NORD`: `under.gdshader` draws the double line around the field of each bay (4 m) by itself, in the colour of the corners, by how far up the wall a place lies. `UV2.y` of the part `SHEETS` is the colour of the bars between sheets of metal (`BARS`).
    `shades` are colours that the walls go through from one end to the other (Boulogne-Pont de Saint-Cloud). `cases` puts lit showcases in the place of the posters (Louvre), and `between` may say how high a wall's openings are and how round their corners.
    A look with `nord` gives the name in the company's tiles: such a station needs its cell in `NORD` of `tools/station_signs.py`.
    What a station looked like in 1984 is in the part "Histoire" of its page (research folder, `Metro/Station pages/pages.json`), which dates the changes, and not in the part "Quais", which describes today: until 2027-01-01 twenty stations of lines 2, 3, 5 and 12 showed tiles that had been behind sheets of metal since 1960 (`METAL`, `CLAD_BROWN`, `CLAD_GREEN`) or were orange then.
  - The heights of the stairs in the streets come from `rails.bin` (`RailLine.Door`), and a room over the tunnel must stay below the street above it (`Room.high`).
  - Whoever draws a way must keep it clear of three things that no picture of the station shows: the other ways and rooms (`crossings`: the walls beside a flight of stairs go down to its foot along the whole length), whatever the city has below its streets (`clashes`: the cellar walls of the
    pavilions at Denfert, the foundation of the Arc de Triomphe, the foot of the Tour Montparnasse, which `clear` lifts out of the vault), and the street above. Both checks are in `tests/under_check.gd` and take a few seconds.
  - `"between"` in a look puts a wall with arches between the two tracks (`draw_between`). Trains pass 0.3 m beside it, less than somebody on the tracks needs. So while a train pushes somebody there, the wall is no obstacle for a second (`RailTunnel.give_way`), and they end up on the other track.
    Whoever is still in the wall when it is about to be solid again goes on through it (`RailTunnel.is_in_wall`): whoever a train pushed aside at a walking pace stood in it for as long as that train did.
  - Pieces of a wall, a floor or a vault that meet must share their corners exactly (`flight` and `pierced` take the bend along). A wedge of 2 cm at the foot of some stairs was a hole one looks and falls through.
    A landing between a bend and a flight of stairs must be as long as the walls on its inner side need (`at_bends` in `stations.py`, which asks every plan for it): five of 0.8 m had their vault folded over itself, and one saw a slit of light in the corner.
    The wall around a gate reaches `INTO` the walls and the vault beside it, and is wider where its corridor comes at a slant (`wider` in `_draw_way`): until 2027-01-01 slits were open beside and above many gates, up to 19 cm wide at République. The test hid them itself, because the lid that it puts over the stairs was larger than the gate.
    Work out a direction from corner to corner of a wall, not over 1 m: 4 km from the middle of the map a place is only right to half a millimetre, which made a slit of 3 mm at the far end of a wall at Hoche.
  - Whoever jumps from one place below ground to another needs the floor there at once (`_be_there`), or they fall.
  - `City.ground_height` knows the street only. Whoever is below it is told by `RailTunnel.inside` (`is_below` includes the riders), which also turns off the water of the Seine, the sounds of the street (`Sound.WORLD`) and the fall into nothing (`Game._check_falls`). What asks for it between the ticks asks `finds`, too: `inside` is false
    for one more tick after a train. Until 2027-01-01 `_check_falls` put everybody back in the street who got out of a train at the 22 stations whose platforms lie below y = -6 (Concorde, Saint-Lazare). `_check_deep_stations` rides there in the whole game: the stub of `ride_check.gd` has no such rules.
    Above a corridor right below the sidewalk one is in the street: `Layout.holds` counts somebody up to 2.4 m above its floor, and with 3.2 m it got dark around whoever stood on the sidewalk at Bonne Nouvelle.
  - How dark it is in a corridor goes by how far the stairs are (the whole flight, not its foot: some corridors turn back beside it) against how far the platforms are. `_knows` walks every way in steps of 0.4 m and wants less than 0.15 from one to the next.
  - **The way from the nearest footpath to the stairs** is no footpath of the map, but made up by `UnderStation.street`. What the map has standing in it goes when the map is opened (`RailBed.lay_ways`, `RailRoom.ways`: railings get a gap, hedges, benches and booths go): the stairs of Buttes-Chaumont lay behind the
    fence of the park. Whatever puts something new on the sidewalks has to ask `RailBed.is_off_ways`.
  - Walls are drawn and solid from one side. The groups `under` (line 6), `under_2` and so on (`tests/under_check.gd`) look from inside every room and corridor for holes, run up and down every way, and run about against the walls. `tests/under.gd` walks down from the street and takes pictures.
- **The people who take it** (`Passengers`) exist around the player only. In the cars that pass by, all of them are one mesh per car (`Load`, nine for all trains, put together on a worker at the start). In the car that the player is in or stands beside, the same people
  are there one by one: those who sit with the meshes and skeletons of the cafe guests, those who stand with a `CrowdView.twin` of the crowd. Both ask `seat_of`, `stand_of` and `_stance`: whoever changes one way of drawing them must change the other, or they jump as one comes near.
  - They have no bodies, and step aside for the player. After `Trains.skip` call `skipped()`, after a jump of the player `settle()`: both put everybody where they would be by now.
  - The stairs end in the middle of the boulevards, where there are no footpaths. `RailStation.STREET` has the way on from there, drawn by hand: at five stations to the end of a crosswalk, where the crowd takes them over (`ParisPeds.enter`), elsewhere on below the viaduct, where they come and go
    unseen. Never send anybody across a roadway: drivers look out for people on crosswalks only. The group `passengers` tells when a lane, a crosswalk or the ground there has moved, and `stations` lets somebody run along all of it.
  - How far before the back of a bench somebody sits follows from how stout they are (`back_of`). With one number for all, jackets came through the backs.
  - Whoever stands closer than `LENS` to the camera is not drawn (`clear_lens`): in a full car somebody's head filled a third of the picture over the player's shoulder. `Person.show_body` does that, because `visible` belongs to whoever has the person.
  - They look where they go in every third tick only (`EVERY`) and walk straight on in between. Skeletons cost most: there are 14 at most (`IN_ALL`), and the crowd in the street does without as many (`CrowdView.allow`).
    So a step must fit the whole time until they look again. Their height was corrected within one tick and then went on changing for the others: until 2026-12-31 they bobbed on the stairs and stood up to 0.23 m above or below the platform.
  - Each of them is a place in a list that is used again. `_new` has to reset everything: the last step of whoever had the place before was left over once, and people sank through the platform while they waited their turn at the door. No picture showed it, only somebody who should have got in and never did.
- **Sound** (`TrainSounds`): the three nearest trains have a voice each. The sound comes from the part of the train that is nearest, and out of the tunnel's mouth while that part is still inside. `Sound.file` before `Sound.prepare` silences the whole game (one missing entry, and nothing else is loaded):
  so `open` is called by the game once the cars have their sounds.
- `tests/trains_check.gd` (group `trains`) pushes a car's box along both tracks through the finished chunks, looks for the track below its wheels, and watches 220 s of the rush hour. `tests/record_train.gd` records a train at a place, with its level every second.
  `tests/passengers_check.gd` (group `passengers`) watches a rush hour at Dupleix, a full car over three stations, and somebody getting to the street and back on every way. `tests/ride_check.gd` (groups `stations` and `riding`) lets 52 people run up and down all stairs, pushes them against moving trains, runs about in a car without looking and stands on the tracks. It found a cutting too short for its stairs and a wrong way back from the last station, which no picture had shown.
  To look at it: `tests/stations.gd` for a station (`--place=1310` for any other place along a line), `tests/ride.gd` for a ride by the keys (`--watch=` takes pictures at moments of the way, in a minute).

## The railway and its stations (`Railway`, `Terminus`, `RailwayGround`)

The main lines (the owner's wish, 2026-12-30), begun on 2027-01-01 with the Gare de Lyon and the orange TGV. One walks in from the forecourt, and trains come and go at three platforms. What comes next is in [FIXES.md](FIXES.md), "Wishes for later".

- **Everything comes from `tools/paris/railway.py`** (20 s, every bake ends with it; `railway.py check` lists what stands in the trains' way): `railway.bin` (ways, timetable, what changes in which chunk, people) and `station_lyon.bin` (what one sees of the station). No baked file changes: whatever the map has in the wrong place
  goes when its chunk is read (`RailwayGround.change`), on the worker. **Run it again after every change to `roads.bin`, to a sheet along the line or to the landmark, a merge too**: it knows the footpaths that it takes out by their numbers. If they don't fit, the game says so and leaves the footpaths of the map, and the group `railway` fails.
- **The station has axes of its own**: u along the tracks from its front, v across them towards Rue de Chalon, heights as the game counts them (`to` and `back` in Python, `RailwayGround.corner`, `along` and `across` in the game). Every table of `gare_de_lyon.py` is in these, read off an aerial photo of 1986. Platforms lie at 10.85, rails at 10.30, the forecourt at 10.77.
- **The building itself stays the landmark** `gare_de_lyon`. It is a shell: solid and seen from outside only. `Terminus` opens six doors in it, `gare_de_lyon.py` draws everything behind, and `RailwayGround` cuts away what was solid in there. Two walls stood across the concourse without showing in any picture, and one between the two sheds: only somebody who runs through the station finds such walls
  (`_walk` in `tests/terminus_check.gd`, which also lets a train's box run along every track).
- **Trains**: `TIMES` says when the one of each platform stops and leaves, in a round of 15 minutes of real time. Two trains take turns at a platform, because one is still on its way out while the next comes in. As in the métro, nobody decides anything, and where nobody looks it costs nothing. A departure crosses the way of the arrivals in the throat: keep three minutes between them.
  A way goes on for 260 m behind the edge of the map, and the shader pushes whatever lies there back, as with line 13.
  - Within 130 m the cars have bodies (`AnimatableBody3D`). Whoever stands on the tracks is taken up onto the platform: nobody is ever locked in or run over, and at both ends of every platform a ramp leads down and up again.
- **The wires** are `catenary.py`: supports (rows of posts with a girder, or with wires only, between them) stand in tables for the station and its throat, read off the photo of 1986, and every 54 m beyond. Whatever track passes below one hangs its wires there. Posts move off the tracks by themselves, and the people's ways bend around them (`around` in `railway_people.py`).
  - In the game a piece of wire is an instance of a strip that faces the camera (`RailwayWires`, `wire.gdshader`): never narrower than a pixel, and as transparent as it is too wide. Drawn as they are, wires of 2 cm flicker from 15 m on. The pieces lie in `railway.bin` as a MultiMesh wants them, so the game does nothing with them.
  - `WIRE` is the height of the contact wire in both `catenary.py` and `tgv.py`. The test `_wires` follows every train's way and looks for a wire there.
- **The model** (`tools/blender/tgv.py`; its skin in `tgv_lines.py`) uses the tools of `mp73.py`. The doors are plug doors: they come out of the wall and slide forwards. The train's number is drawn by figures that the shader picks (`UV.y` from 8 on), so no two trains are the same.
  In the sheds the paint mirrors the shed and not the sky (`shed.gdshaderinc`, for the panes too): under a roof the mirrored sky made a pale blue train of it, and the houses that `city_mirror` looks for made the panes of the cab look shattered. The orange was set by photos in the shade, as the cars are.
  Faces that don't share their corners are shaded flat, each by itself: `loft` joins them. `even_walls` gives the long walls the slope of their cross-section, or what they mirror makes waves around every window and door. Look at the train from above and at the cab from 5 m, not from the platform alone.
- **The trains that wait at the other platforms** are `StandingTrains`: rows of cars in `railway.bin` (`STANDING` in `railway.py`), a model of its own (`tools/blender/corail.py`: Corail carriages and the BB 7200) and the same shader. They cost a look every half second. Part numbers from 25 on are theirs, in the script and in `tgv.gdshader`. Which train stood where in 1984 is a guess.
  The locomotive was measured with two photos whose cameras were solved together (research folder, `Railway/BB 7200 and BB 22200/solve.py`).
- **Light in the halls** (`terminus.gdshader`): how much of the day gets in and how much each lamp gives is worked out in Python for every corner of the triangles (`light_at`, `pieces_of`). `IRRADIANCE` is multiplied by `AO`, `RADIANCE` isn't: the floor mirrored fifty times too much once.
  Towards the open end of the sheds the light goes over into that of the city, the moon's too, or an edge runs across the platforms there.
- **People.** The map had 364 footpaths across the station, at the height of the street and right through the trains. `railway_people.py` lays ways of its own through the doors, over the concourse and along both edges of each platform, and leaves out every piece that leads through something solid. Their heights go into the picture of the heights to stand on (`RailwayGround.settle`), so the crowd needs no rule of its own.
  The crowd fills them like every other footpath. At a train's doors `ParisPeds` lets people get in from a minute and a half after it came in until just before it leaves, and up to 42 get out of one that has just come in, one after the other. Whoever gets in is gone, and turns up elsewhere as somebody else. Nobody crosses the tracks.
- **The boards** go by the clock of the game, which runs sixty times as fast as the trains. So a train on the board leaves "at 14:32", and the next one from the same platform hours later. That is accepted: with real times one would read the same hour all day.
- All that one reads is in `tools/paris/terminus_signs.py` (two pictures; import them afterwards). The painting over the ticket windows is ours: the real one is still protected.
- To look at it: `tests/terminus.gd` (`--views=hall,concourse,heads,sheds,back,throat...`, `--train=C,-30 --film=8` for a train that comes in, `--train=C,0 --views=nose,flank,door` beside one that stands, `--own=name:u,v,h>u,v,h` from anywhere to anywhere in the station's axes).
  Tests: the group `railway`. Start it with `--fixed-fps 60`, as `run_tests` does, or it waits in real time.
- **The next station** needs a script like `gare_de_lyon.py` and a line in `railway.py`. `Terminus`, `RailwayGround` and the timetable know one station so far.

## Sound

- All sounds in `assets/sounds/` are made by the scripts in `tools/audio/` (Python in `tools/paris/.venv`): `engines.py` cuts the engines from recordings (90 s, or
  a few names), `recorded.py` the doors, starters, horns, crashes, voices and steps, `metro.py` the trains of the métro, `railway.py` those of the main lines and the murmur of their stations, `effects.py` (cars) and `city.py` (30 s) work out the rest. Recordings are downloaded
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
- The Countach's V12 (`v12`) is a real one: a Murciélago's, up to 4,300 rpm, with the lines of a V12 with two exhausts (3, 6, 9, 12, 15, 18, 24 and 36 times the cycle). Above that it is the V10 that already serves the Ferrari, counted as if twelve firings were a cycle (`v10_as_12`): a recording of an engine with
  another number of cylinders fits where all one hears is the firings. A recording as short as a rev of 0.4 s can't be followed (`crank`), however loud it is.
- The V8 of a Ferrari is two fours that fire in turn, and from behind one hears them chase each other: lines at 4, 12 and 20 times the engine cycle, and weaker ones between. A microphone above the
  engine hears all cylinders alike. Up to 2,900 rpm that left a bare note at 63 Hz with a hiss on top, and the 308 started like a toy (2026-12-27), while the balance per octave of the
  loop alone looked harmless. `Banks` puts the low speeds together from two recordings of engines in line, the second half a firing later, with the treble of the real one. Print the level of every
  multiple of the cycle: if all but one lie 25 dB down, it whistles. The V12 of the Ferrari 275 (`colombo`) can't share these loops (twelve firings, not eight) but the method: `Banks` with
  `["bmw", "racer6"]` for both rows. It has the lines of a real 250 GTO.
- A microphone in the cabin leaves nothing above 1 kHz (`MUFFLED`), and a car without treble seems silent on small speakers, whatever its level in dB(A).
  `air` fills it up from another recording, and `behind` draws every loop to the balance behind a real car: about −6 dB at 1 kHz, −9 at 2 kHz, −14 at 4 kHz.
- Pieces from different moments of a drive differ in balance: joined into a loop they pulsate. `steady` evens that out; a loop should stay within about 1 dB.
- Steps, knocks and other blows built from a few ringing tones sound like toys ("chopsticks hitting a piece of tupperware"): one note
  stuck out by 12 to 14 dB, in real steps it is 4 to 7. Look for a CC0 recording first. The Internet Archive has the film sound effects of
  the USC and Sunset Editorial collections ("Red Library", "Gold Tape", "SSE Library": steps, cars, doors, ambience), all CC0.
- **A new car needs a fitting sound profile**: pick one of the engine families in `ENGINES` (`tools/audio/engines.py`,
  5 RPM anchors each — `rolltop`, `twin500`, `cleon`, `small4`, `xc4`, `tourer4`, `coupe`, `flat4`, `inline6`, `flatv8`, `v12`, `colombo`, `velvet12`, `v8sport`,
  `landau`, `bus`, `diesel4`) or add a new family if the real engine's cylinder layout/architecture is distinct. In `VehicleFactory.PRESETS`,
  set `sound`, `loops` (= `speeds` in `engines.py`), decoupled `horn`/`door`/`starter` sets from `recorded.py`, and
  optional zero-cost per-car shaping (`pitch`, `tone`, `crackle`), plus `idle`, `redline` and `gears`. A test checks
  every loop seam, whole-turn sync, horn/door/starter presence and gear progression.
- A diesel is told by its knock, and an engine that revs without a load hardly knocks: the loops that pull must come from a car that really pulls. Measure how much the band from 1 to 5 kHz rises and falls with
  every firing, against the raw recording and a petrol car (idle 0.18 against 0.09). A telephone records nothing below 200 Hz: `THIN` and `bass` in `engines.py` take that from another recording.
- The loops of an engine play in step in one `AudioStreamSynchronized`, so each must hold whole turns of the engine at
  `REFERENCE` rpm. Four samples of the start follow the end of every loop, because the player reads a little further.
- A starter's recording catches after 0.6 s (`CRANKING` in `recorded.py`), just when the game's engine does (`Drivetrain.CRANK_TIME`): change both together.
  `gas` in a preset is how much gas the driver gives while it catches: the engine roars once before it idles. Modern starters whine at 1 to 2.6 kHz; those of the 1970s have their weight at 300 to 900 Hz.
- `Drivetrain` is for the ear. Only the player's car feels it: the pull drops for 0.24 s at each shift.
- The whine of the métro's gears (`tools/audio/metro.py`) is one loop, played faster or slower with the train. Its note goes in a straight line with the speed, so an arrival and a departure from one recording give it: follow the note, play both at an even speed, and keep only what stands out in both.
  The same recording had a hum at 700 and 1,200 Hz that did not move: the choppers of a younger train. Whatever keeps its pitch while the train brakes is no gear.
  Trains on wheels of steel have loops of their own (`_steel`), from two trains of line 7 at Jussieu. Not there yet: the knocks of the rail joints, which would have to follow the speed.
- Crashes come from changes of speed that the car's own forces don't explain (`Vehicle.knock`), not from contact reports.
- Everything in the world plays on the bus `Sound.WORLD`, except the trains (`Sound.TRAINS`): from inside a car the streets are muffled and its own sounds are not, and in a tunnel these get an echo (`Sound.in_train`). `Sound.prepare` loads all files at the start: loading one during
  play costs a frame.
- Scripts that open a window: start Godot with `--audio-driver Dummy` (before the `--`), or the owner hears them. `bench.gd` mutes itself.
  **Never open a window on the owner's main monitor** (the owner's wish, 2026-12-30). SGI73770 has three: `--screen 0` is the left one, `--screen 1` the right one, and 2 the main one in the middle. `--position` counts from the left edge of all three, so it is easy to hit the middle by mistake.
  The owner may be working meanwhile: a temporary `override.cfg` with `[display]` and `window/size/no_focus=true` keeps the window from taking the keyboard, and `--demo` from capturing the mouse (`--bench=fly` and `rush` do capture it).
  For benchmarks add `window/size/borderless=true`: with a title bar, Windows cuts a window of 2560 × 1440 down to 1,421 rows.

## Test and measure

- `run_tests.cmd` runs all tests, headless and in parallel, in about 2.5 minutes on the development PC (640 s of processor time). It starts with `tools/ensure_imports.ps1`,
  the check that `play.cmd` and `demo.cmd` make before they start the game, and stops if that fails. It fetches the map that belongs to the code first (`tools/map_files.py`, needs Python 3.9 or newer: a fresh checkout on the Mac has no other, so nothing newer may be used in it).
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
  Frames that are dropped in one run and not in the next mostly come from other programs: an empty Godot project with vsync has them too, so run one as a control. Give both versions the same user folder: Godot keeps the driver's cache of shaders in memory, and it grows with every version one has run
  (`user://vulkan`, 152 MB on the development PC against 24 MB when new).
- `tests/profile.gd` (headless) times the parts of a tick and the individual functions.
- Screenshots: `play.cmd -- --shots=C:/some/folder --shot-times=3,6 --hour=18` saves them and quits. With `--facts` each gets the strip and the `.json` of a debug screenshot.
- **Debug screenshots** (F12, `DebugShot` and `SceneFacts`) are how the owner shows a fault. They lie in the folder `OW Game 1` of the user's Pictures, the newest is the one meant. The small cross marks the middle, "Centre +" says what stands there
  and in which `landmark_N.bin` a famous building is (`aim` in the `.json` has the chunk, too). "Lambert 93" is what `tools/paris` works in. To find the script of a famous building, look for its place in the tables `PLACES` there (in Lambert 93, or the game's x and z): N says nothing, it changes with the map.
  - The `.json` beside the picture has more: `points` gives the coordinates behind 144 pixels, `cars` each car in view with its version (`near`, `mid`, `far`, `tiny`), pixel, lane and whether it waits. Pixels count from the top left corner of the picture.
  - "Again" repeats the view: add it to `--shots=… --facts --resolution 1920x1080` (the resolution before the `--`), once before and once after the correction. Buildings, streets and light are the same then, traffic and people are not.
    `--view=x,y,z,yaw,pitch,fov` holds the camera still, wherever the player is. `--car=KIND --paint=RRGGBB --drive=x,y,z,yaw` puts the player's car somewhere: with the numbers of a car in the `.json`, the one from the picture stands there again (its `at` is on
    the road, the car's own height comes on top: add 0.6 m and let it drop).
  - "Game" says which commit the picture shows. Check that before looking for a fault that may be gone since.
  - Without a window the file is saved with a black picture and right facts. Its switch is `Settings.debug_shots`, one of the extras that the finished game may do without.

Traps met so far:

- A window opened by a background process makes Windows flash its taskbar button for about 8 s. That causes
  25–40 ms hitches every 0.53 s, even in an empty Godot project. The benchmark's warm-up waits for it to end.
- Godot's `TIME_PHYSICS_PROCESS` monitor is the maximum of the last second, not the current tick.
- The first launch after a shader change freezes for a few seconds while the shaders compile.
- Jolt's "maximum number of jobs" warning shows up when test groups run in parallel. It didn't when a group ran alone.
- The crowd and the traffic are random in most tests. If a test fails now and then, look for the real cause.
- In GLSL, `%` is undefined for negative numbers (on this card it wraps as unsigned). It put the shade of half the map
  192 m from where it belongs. Use `wrap()` from the `.glsl` files, and test with negative coordinates too: downtown has them.
- A test process that ends with exit code -1073741819 has crashed inside Godot. Windows keeps a report in `%LOCALAPPDATA%/CrashDumps`, and the thread in it tells whether it was ours. On 2026-12-30 it was Godot's own sound thread, which copied the name of a bus
  that was gone, during a jump (group `paris_places`; three more runs of it passed).
- Never read a buffer back from the renderer (`MultiMesh.buffer`, `Mesh.surface_get_arrays`) on a worker thread: it waits for the main
  thread, which waits for the workers while loading. The game then hangs without an error.
- `RenderingServer.multimesh_set_physics_interpolated(…, true)` on a MultiMesh that has instances reads its buffer back too, and the frame waits 25 ms. So does a `MultiMeshInstance3D` with interpolation that comes into the scene with a full MultiMesh.
  `InstanceBatch` switches it on before there are instances. Measure what appears during play with vsync on: without it the wait was only 7 ms.
- Two `RefCounted` objects that hold each other are never freed (an animal and its enclosure: 58 MB of video memory with every visit to the zoo). Let one of them go by hand (`ZooAnimals._let_go`), and compare the video memory before and after.
- What a worker thread loads with `load()` is never let go again (Godot 4.8): a picture stayed in memory long after its chunk was gone. Load on the main thread, at the start.
- Code that runs on several threads at once must not join small arrays (`append_array([a, b, c])`) or read variables of another object in its
  loops (`f.eave`): both take a lock, and sixteen threads became slower than one. Fill arrays of the right size, in a method of the object that
  has the data (`ParisFacades.flat`). To find such places, time the same work on one thread and on all.
- Prepare occluder vertices and indices on workers, then create the `ArrayOccluder3D` in `CityChunk.show`.
  Creating several at once on workers can crash Godot 4.8 during a jump across Paris, even headless.
- Trees are the dearest thing in the distance. They come in four versions: near, far, tiny, and speck from 480 m on (`CityChunk`).
- Look at a screenshot of what you benchmark. Twice the car in the `drive` run stood still, once at the curb and once
  behind a wall in Paris, and the numbers looked fine. `drive` also needs `--demo`: `bench.cmd` adds it.

## Research

- **All research for the game lies in one folder for all machines, `ow-game1 - Research`**, and not in Git (the owner's decision, 2026-12-30): photos, notes, measurements, documents, web pages, lists of sources.
  `python tools/research.py` says where this machine finds it, and scripts ask the same file. Its README.md says what goes where. A new machine is told once: `python tools/research.py set "<folder>"`.
- Put what you find there at once, with its address, and not into a temporary folder: the photos and notes for 28 vehicles and nine fire stations lay in folders that a restart empties.
- It has no history, and every session on every machine writes there. Add files; don't delete, move or overwrite what you didn't write yourself, and look first when a name is taken. A file that several may be writing gets a name of its own.
- The folder lies on one of the Windows PCs, and the others reach it over the home network. When it can't be reached, say so and work on something else, or keep what you find in `tools/vehicle_photos/raw` and bring it over later.
- macOS takes the accents on a network drive apart: once it has listed `Vehicles`, a folder "Citroën 2CV" isn't there under the name one types, only with an e and two dots apart. Scripts ask `research.entry` for whatever can have an accent, and `research.usual` before
  they compare a name with the catalogue. On the Mac don't trust `cp -n` or `rsync --ignore-existing` there: they see no file and write over it. Wildcards such as `Citro*/Measuring` find nothing in zsh, but work in `/bin/bash`.
- It is to look at and to measure. Nothing of it goes into the game or into Git: what may go into the game stands in `docs/CREDITS.md`.
- What the scripts can download again stays where they put it (`raw/` in `tools/paris`, `tools/audio`, `tools/animals`).
- `Vehicles/` and `Fire stations/` in a checkout are the old places. The owner deletes them some day: don't write there any more.

## Two agents on the MacBook

The Mac (M4 Max, 14 cores, 36 GB) enlarges the map in one worktree, and that work has priority. It has room for a second, lighter task in a worktree of its own.
Memory is the limit: a full bake with `BAKE_SHEETS=8` takes up to 16 GB, all that was free on 2026-12-27. Nothing there protects the bake by itself:
`quietly()` in `bake.py` lowers its priority on Windows only, and the lock that lets one test run at a time is in `run_tests.ps1`. So whoever works beside the map:

- Starts every heavy command (Godot, Blender, Python) with `nice -n 19`.
- Looks for a bake or a benchmark before tests, imports or Blender, and waits until it ends: `pgrep -fil 'python.*(bake|buses)\.py|bench\.gd'`.
- Runs at most two test groups at a time.
- Runs Python scripts that read whole layers of the register or many scans one after the other, never side by side. On 2026-12-28 six of them grew to 215 GB together. macOS compressed and swapped until its
  watchdog restarted the Mac, and the restart emptied `/private/tmp`, with a finished bake in it. Copies of the map belong into `tools/paris/raw` (not in git), not into a temporary folder.
- Runs no benchmarks: they belong on the Windows PC, which has the target's graphics card.
- Leaves `tools/paris/` and `assets/paris/` alone. Two versions of the same sheet can't be merged.

## The look of the game (`Look`)

Realistic since 2026-12-23. Other classes take their materials and meshes from `Look`. The first look (plain boxes, and
low-poly compact, sports and van models) was removed the same day: commit `22f6e2720` still has it.

- Both versions of a chunk come from the same data (`City`, `StreetLayout`), so they line up and the swap is invisible.
  Whatever gets added to the detailed one and can be seen from 130 m needs its far version in `ChunkBuilder`.
- Whatever stands on a sidewalk belongs in `StreetLayout`, which keeps the walkers' strip free (a test checks it) and
  gives it a collision box.
- Shop and street names are cells of `assets/surfaces/signs.png`, made by `tools/blender/signs.py` from `sign_names.gd`.
  Rebuild it after changing a name. Keep the names generic: no real brands.
  Those of Paris are `ParisNames.SHOPS` and `signs_paris.png`. To change one, put the new name in the place of the old: chunks know a shop by its number, and `cafes.py` and `WITH_BAR` do too. No bake is needed.
  No shop is called COUSCOUS (the owner's wish, 2026-12-27).
- Street lamps light the city through a formula (`city_lamp_light` in `city_light.gdshaderinc`) that knows their
  positions: change `StreetLayout.LAMPS` in both places. The nearest ones are real lights (`StreetLamps`).
- Models come from `tools/blender/*.py` (Blender 5.3; people also need the MPFB add-on and the MakeHuman assets listed in `person.py`).
  Change the script and rebuild, never the `.glb`. Only CC0 sources, listed in `docs/CREDITS.md`.
- **A new or revised vehicle begins with [docs/VEHICLE_RESEARCH.md](docs/VEHICLE_RESEARCH.md)**: which version, which facts, which photos, how to measure them, what to check on the finished model, and the record to leave in the [research folder](#research).
  `tools/vehicle_photos/` finds photos, solves their cameras and lays a model over them (in the folder `Measuring` of the vehicle in the research folder), `tests/car_pictures.gd` takes pictures of a car from all sides. Whoever finds a new kind of fault adds a line to the list there.
- Cars: `carkit.py` holds what all car scripts share (and exports `far` and `tiny` LODs automatically via `run()`). A new model needs its own
  script, a preset in `VehicleFactory` (`model`, `seat` = the driver's hips, `lamps` = headlight distance from the
  middle; optional: `track_rear`, `sag` = how far the springs sink, `level` = 1 for no body roll, `lean` = how much narrower the cabin is than the body (0.3 m if left out), `brake`, `door_at` = where one gets in, `painted_hubs` = wheel covers in the colour of the body, `scissor_doors` = doors that swing up, `lining` = the part their inner side is made of, `recline` = how far the driver lies back), a display name in
  `VehicleFactory.DISPLAY_NAMES`, a tier and base weight in `CarDistribution.CATALOG` (see `docs/CAR_DISTRIBUTION.md`),
  an entry in `TrafficManager.POOL` (1–3 pooled), colours, and a test group. Look at the light versions too (`mid`/`detail`
  36–68 m and parked 16–68 m, `far` from 68 m, `tiny` from 105 m): what gets mangled there needs a stand-in (`far_only`). `Spec(axle=0)` makes a model with one axle, `extra` adds objects of its own. Part ids (paint, chrome, lamps...) are listed in
  `carkit.py` and `car.gdshader`: keep both in step (`VINYL`, for padded roofs and seats, takes the colour of the paint; `PLASTIC` is
  the charcoal of bumpers). A test checks that the tallest driver fits under the roof.
- A car's body collides as `VehicleFactory._hull`: its underside rises from the axles to both ends, so that a dipping nose slides over a curb. As a plain box it stopped dead at 14 cm.
  Never lower those ends. `_check_refuges` drives every car from one traffic island to the next: on a flat road alone, the old box passed.
- **Every vehicle drives in its own way.** The keys from `engine` to `damp` in a preset say how; what they mean stands above `PRESETS`. A new car needs its own: start from its nearest relative, set the place of
  the weight, the power and `top` (its real top speed) from its data, then compare it with the others in `tests/handling.gd` (all in half a minute). The test group `handling` watches the differences between the kinds.
  Real times to 100 km/h are drawn together (5.1 × √(t / 6): 6 s becomes 5, 29 s becomes 11), or the slow cars are no fun.
- `brake` must stay below 9.3 × the weaker `grip`, or the wheels lock and a keyboard can't steer. With `traction` at 0.9 and more, the BMW and the Aston Martin slid on long after the player let go.
  Drivers of the traffic turn the wheel at `STEER_AI` whatever `wheel` says, because `buses.py` counts on it.
- **The game shows a paint as the catalogue has it, in full sun.** The film (AgX) bleaches what is bright: until 2026-12-27 the Ferrari was salmon and silver was white. `before_film` in `paint.gdshaderinc` undoes that
  for `PAINT` and `VINYL`. If a car looks wrong, compare its hex with photos and correct the catalogue, never the hex to make up for the light. Who changes `Look.EXPOSURE` or `Look.CONTRAST` must change
  the shader's numbers too (a test in the group `paint` compares them).
  After a change there, look at red, orange, golden yellow (the van of the PTT), lemon, beige, green, blue, silver and white, and compare hues in numbers: a rule meant for reds caught golden yellows and beiges too, and the van turned mustard. Fixed colours (`TINTS`: ivory, the bus's green, enamels) are not corrected: they are set by eye.
- **Paint for every new or revised vehicle.** Follow [the paint rules](docs/VEHICLE_COLORS.md).
  Look up the vehicle and trim in [the full index](docs/VEHICLE_PALETTES.md), even when the research folder can't be reached.
  Reuse its researched paints in `docs/vehicle_colors.txt`. Exclude wrong trims, later colours and fleet liveries.
  How common a paint is follows from its colour (`STREET` in `tools/vehicle_colors.py`, from registrations of 1980 and 1985, with a little more colour: the owner's choice).
  A car known in one colour needs `share` rows in the catalogue (85% of the Ferraris are red, in one red only: the owner's wish, 2026-12-27). After adding cars, the test `of 100 cars` in the group `paint` tells whether the street still fits.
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
  The 205 GL of 1984 wore the rubbing strips and side lamps of 1986, and a moulding along the pillar and the roof that is in none of the photos: every line on a car needs a photo that shows it.
- Where the top of a body has an edge that wanders along the car (the raised rim beside the Golf's rear window), give `Coach` a function for `across`, so that columns follow it.
  A bumper with a deep ledge folds over itself in its corners: give `wrap` a second path (`inner`).
- Photos that all look at a corner from 45° cannot tell the width of a car from its length: four of them agreed on a tail for the 205 that was 3 to 6 cm off. Add one from the side with round wheels
  (both edges of both rims pin its camera), one from straight behind, and both rear corners of the same car.
- An open car (`lifted` in `targa.py`): `tiny` casts the shadow of the near car too, so cut its cabin open down to the floor, or no sun ever reaches the seats, and stand its seats a little behind the real ones.
  Seats, console and doors stand in each other, so their corners bake black: give the cabin its sky with `bright` (.6 at the floor matches photos from above). `_check_room` knows which car has no roof (`OPEN_CARS`).
  Without the roof one also sees what it used to hide: the rough edge of the metal where the hole for the rear window meets the room. The Porsche has a frame (`reveal` in `porsche911.py`) and a parcel shelf over it.
  Look out from the seats as well, not only in from outside. The shared `cockpit` is made to be seen through glass; `open_cabin` in both scripts adds or replaces what a look from above needs.
- Lay out a lamp that turns around a corner by the length along the skin (`around_corner` in `hatch205.py`). Through a board at 45° its far end was crowded together and its panes came out ragged.
  Its glass is straight from top to bottom while the skin bulges, so let it clear the skin (`pane`). Where a panel turns the corner within a hand's breadth, give `Coach.cols` a list with columns close together there,
  for the light versions too: without it the far 205 lost its red lamps.
- A rubber seal that faces the sky mirrors it and looks grey in `TRIM`: use `rubber=TIRE` for rear windows, and `TIRE` for the black strip below a windscreen. Rear fog lamps are `RED`, not `TAIL`, or they light up with the brakes.
- A windscreen bent like a visor (the Saab's): let the stations of the mesh follow the bend (`bent` in `saab99.py`), or its rubber comes out lumpy at the foot. Hold the bend constant beyond the lower corners, or the skin folds
  over itself there and the cut deletes the body. A line painted along a car shows its profile directly: the stripe over the bonnet of one Saab gave the height of every point.
- Look closely at wheel arches in the photos: on the Saab the edge is painted, and what looked like a black lip was the well behind it. A narrow black lip on top of a painted one also falls apart in the `mid` version.
  Few, even steps (`step=.055` in `lip`) survive there best; the same goes for small things such as door handles.
- Rubber that faces the sun is `TIRE`, not `TRIM`: the satin `TRIM` mirrors the sky and turns grey.
- What is black on one car can be painted on another of the same model. Compare several photos of the right year and trim, in dark and in pale paint, before you give a car black panels or take them away:
  the frame around the rear window of the Renault 11 was first a black plate much too wide, then painted. In all photos it is dark and 4 to 5 cm wide outside the rubber.
- Lay such a frame as a flat strip of its own over a hollow in the body (`hatch_frame` and `frame_bed` in `renault11.py`). Laid on the skin it follows every lump of it, and the paint breaks through in `mid`.
  Take its points close together only where it bends (`frame_lines`): evenly spaced they cost 5,800 triangles instead of 1,100, and `mid` stopped a step too early, at 25,300.
- `warp` moves the stations near the tail, so a half width set there ends up elsewhere. `placed` in `renault11.py` solves for the one that lands where it was measured.
  Where the body turns a corner, find points on it from around that corner (`around_corner`), not from the side and from behind: between the two the line cuts through the edge, and the paint stands before it.
- Give `dark` each material once (join the tests with `or`). Twice the same one left faces with the number of a material that no longer existed, and Blender warned that the mesh was not valid.
- A rear window that wraps around the tail (the Renault 11's) is a surface of its own: solve it from the traced edges in photos from low and from high up (`bubble` in `renault11.py`), not by laying the photos on
  the model's old skin. Let it fall evenly beyond the glass too: on a level shelf nobody can say from behind where the rubber lies, and it breaks up. `even` in `Family` keeps a wide rubber from following every facet.
- Let the cameras solve for how high the body stands on its wheels too (one number for each axle), and compare the roof with the published height. Both small Renaults stood 4 cm too low:
  no overlay of the body showed it, only the wheels sat too high in their arches. `raised` in `renault9.py` lifts the finished body, so its drawing keeps its heights.
- Whether a bumper leans forward or its skirt tapers inwards looks the same in one quarter photo. Trace its lower edge in photos from both sides and from the side: only one shape fits them all.
- Fluted lamps in a black panel need a pale plate behind the glass (`PLATE` in `renault11.py`), or the panel shows through as black stripes in the `mid` version.
- `glaze` rounds the frame of a window. Square corners (the Vantage's rear window) need a strip per side, and seen from behind a side is much shorter than along the slope of the glass.
- The glass reaches 6 mm further out than its outline, to end under the seal. Where a bonnet stands higher than the foot of the windscreen, those points landed on the bonnet: a flap of glass lay over the Horizon's, 35 cm wide, and splinters
  stood in the lower corners of the W123's screen (until 2026-12-29). `carried_on` in `coachwork.py` now lets the glass go straight on there. From straight ahead nobody sees such a flap: look at every screen from above a front quarter.
- A cut can delete the whole body, leave a piece of its tool standing (a flap 10 cm long behind the Renault 5's number plate) or leave a hole, without an error from Blender. `cut` stops the build for the first two. Usually a point of the outline misses the skin (a windscreen corner just outside the pillar or the roof), the skin folds over itself, or a slope
  starts exactly on the skin (`lift` in `pocket`). Sometimes only the order is wrong: cut the screens before the room. Apply the cuts one by one and count the open edges after each, and look for faces of the bare skin that cross each other: under the 205's nose and tail
  the lowest feature lines had changed their order of height, and with 3,000 such crossings every small new cut failed.
  If the very first cut empties the body, count the open edges of the bare hull: rows across a flat top collapse in its end panels. A dip of a millimetre there and `valley` close them (`top` in `renault4.py`). Dark patches seen through a windscreen are holes in its glass: something of the bonnet stood before it.
- Where a nose dips between bonnet and wings, or the bonnet's front edge rises towards the lamps (the 205), set `valley` on the `Coach`, or its end panel folds. If it dips below the edge of the wings (the CX), set it to `"deep"`; a rear window that is hollow from side to side needs `hollow`, or the room breaks through it. A `warp` that sweeps the corners back must start evenly along the car: with a soft start the skin turns hollow just behind the corner.
- The edge between flank and top must run evenly along a wing: 5 cm of wandering made a dent in the CX's that only showed in the light. Work out the height of the shoulder from the top (`BELT` in `cx.py`) instead of setting both by hand.
  Dark sills, ledges and strips flush with the body are painted on the pressing itself (`DARK` in `cx.py`): laid over it, the paint broke through them in the `mid` version. Keep the bevel of a mirror at 12 to 13 mm, or that version loses its ends.
- The skin under blades or slats that stand close to it (the Testarossa's sides) bakes in black spots, one per point. Give the whole hollow its light with `bright`, by a rule along its depth (`least_light` in `testarossa.py`), and leave the narrow inner side of a lip that dies out
  out of the shading (`but` in `carve`), or it draws a dent into the panel beside it.
- Painted hollows (the Vantage's lamp bowls) come out black, because the baked sky knows no light from their own walls: give their least value with `bright` in the `Spec`.
- Photos from above (one over the middle, one steep from each end) settle what side and quarter photos leave open: where a screen's foot bends, how wide the roof is, where badges and louvres sit. Cut a screen
  that ends in a bow from above (`FROM_TOP`, `SCREEN` in `targa.py`). Look out for cars built for America: they have lamps on the rear wings and other bumpers.
- A `Curve` holds its last value. The one for the GTS's screen went on level above the bonnet and lifted the whole nose: leave it where the glass ends.
  `carve` blackens whatever looks down below 45 cm; a painted hollow under a mouth needs `under=-.9`. Badges in a hollow are laid on a `Skin` of the finished body, not of the uncut one, or half of them sinks in.
- `badges.grown` folds an outline at a rounded corner that is tighter than the distance it moves: the 1308's rear window was then not cut, without an error. Move the straight sides and round them afterwards (`rear_window` in `talbot1308.py`).
  A thick bumper with a drawn-in foot folds over itself the same way where its slanted end and its corner both push points along the car: let the slant run out slowly (`bumper` there).
- In the light versions a lamp's `decal` seen from the front or from behind must end 1 cm before the flank. The flank widens towards the middle of the car, so a wider one ran along it as a coloured streak.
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
- Two side cameras of the Renault 5 were solved from points on the near side only: they stood 30 cm too low, and the windscreen came out up to 7 cm too far back. A side camera needs points on both sides
  of the car (the far wheels, the far edge of the bonnet) or the outline of the roof.
- A windscreen, the band below it and the rear edge of the bonnet are three measured lines across the car. Give each a station of its own and bend the stations along them (`lines`, `swept`, `top` in `r5.py`):
  then every surface runs straight from line to line, and pane, seal and joint can't come out rounder than they are. The corner of the skin beside the screen must be tight (1.3 cm), or its edges look curved.
  `Windscreen` in `coachwork.py` does all this for a `Coach` (`screen=`, used by eight cars; `w123.py` is a good example): give it the head and the foot of the screen, the joint of the bonnet and the outer edge of
  the pillar. Take heights and lengths of the corners from a side photo, the bows from one taken from high in front, and lay the result over both. A screen that wraps around (the Saab, the CX) needs `reach` close
  to 1 and a bonnet that begins to follow early (`ahead`). `framed_screen` is the same for cabins built from panels (GS).
- What makes a pillar look crooked is often its neighbour: the front edge of the side window and its frame must run parallel to the edge of the screen, and a drip rail follows `post`, not a line of its own.
  Joint, vents and black strip below a screen are drawn from the same lines (`between`, `across`, `band`), or they drift away from the glass towards the corners.
  A black strip there needs dark metal beneath it (`scuttle`), or the paint breaks through in `mid`. A bright strip that faces the street is `RIM`: in `CHROME` the Lincoln's looked like a row of black dashes.
- Not every dark wedge on a windscreen is a fault: cars mirror the house fronts around them. Render the car once more without shadows (`sun.shadow_enabled`) or turned: what stays with the street is a reflection.
- **How far back the edge of a roof lies can't be read from photos taken at the height of the roof**: the rear window of the Renault 25 began 3.5 cm too far back in the middle, and every overlay agreed with it, until pictures from high up (a good 1:18 model in a maker's gallery) showed a
  straight edge. Where glass and roof are both almost level, make the two surfaces meet on the measured line (`Bubble.meet` in `renault25.py`): 1 cm of difference there is a dark wedge of rubber several cm long. And look at every car from the camera of the game, 5 m up and behind it: nobody had.
- A bright line over the doors that is laid from the side climbs onto the roof where that turns too softly into the flank, and from above it has kinks. First make the edge as tight as in the photos, then lay the line.
- Look through a rear window that lies flat: the cut for the glass is 20 cm deep and the one for the cabin ends before it, so the body stood solid beside and behind the parcel shelf, with ragged edges. One more cut straight down (`below_glass` in `renault25.py`) and a shelf from wall to wall.
  Compare the area of every part before and after a change to `dark`: without TRIM in that list, a fifth of the cabin's walls took its material, which only the printed "CABIN" told.
- Where `warp` begins to sweep an end back, stations crowd together and the outline from above bends, which shows as an upright edge in the reflections on the wing. Give the flank the outline
  measured on the car and solve for the width at each station (`true` in `solara.py`). Columns of the top that follow a line on the bonnet must not run past its edge at the nose: the skin folded there and the hollow for the grille wasn't cut.
- The lower edge of a wing or a bumper corner is measured where it really is, but `Line` takes it at a station, before `warp` sweeps the end back: evaluate it at the true place (`BOTTOM` in `peugeot504.py`).
  Let the lines above it keep their order there with a share of the room (`low`), or they cross and the first cut deletes the body.
- Where the foot of the rear pillar meets the boot, compare the heights on both sides of the seam: a step of 3 cm looked like a crease behind the 504's rear window. Blend it over 10 cm (`top` in `peugeot504.py`).
- Where the flank turns around the corner of the nose beside the lamps, bend the width itself inwards over the last 8 cm (`WIDTH` and `UPPER` in `fiesta.py`) and let the folds along the side die out there.
  Left to the end panel, the corner was an edge with a zigzag in it. The recess beside such a lamp is painted on its outer side, where one looks into it (`blacken` with `PAINT`), and needs light from `bright`.
- Coloured or fluted glass is deep, but drawn as a sheet under an open sky it comes out pale: the 220 D's tail lamps were peach in the sun. `dimmed` in `carkit.py` says how much light a point gets at most (`bright` in the `Spec` can only add some).
  Light that alternates from column to column also draws flutes or ribs without any depth. In the same way `dark_wells` in `w115.py` keeps the wheel wells black; their walls are `TIRE`, because `TRIM` mirrors the sky in there.
  `dimmed` holds back the light of the sky only, not the sun. `tub` cuts wells of `TRIM`, which showed as a pale strip between tyre and lip on the Camargue: cut them with a `prism` of `TIRE` there, and blacken the inner side of the lip from 2 cm on (`flare` in `camargue.py`).
- A strip that follows a window's foot lies on the metal right beside the rubber: walk along the skin from the glass outwards (`below_glass` in `w115.py`). Laid through points at fixed heights on a boot that is about as high as the glass's foot, it wandered
  20 cm out onto the lid as a sagging line.
- The flared lip of a wheel arch is no band of even width: on the 220 D it fades into the panel halfway down and ends level with the body's lower edge (`flare` in `w115.py`: lines beside the arch, each cut off at the floor). A last row square to the arch left a step.
  The metal is folded in by 2 cm, behind that it is black.
- `PRESSED` counts as bodywork from 16 m on, not as a lamp (`LAMP_PARTS`), and a small field of it vanishes there. Put a sheet of `REFLECTOR` right behind it.
- A tail lamp that stands proud and turns the corner is one sheet per colour through inner side, face, bevel and outer side (`LAMP_AT` in `fiesta.py`): a flat lens before a dark box showed the box.
- Bright pixels along the front edge of a bonnet are slivers: where the top is almost level at the nose, the rows of the end panel through its columns lie on top of each other. Set `valley = "flat"` on the `Coach`. The upper edge of a tail needs it too: with 173 such crossings under the Renault 11's lip every new cut beside the lamps failed.
- A painted ridge narrower than 1 cm looks like a dashed line from a few metres away. Make it 1.5 cm wide and lower.
- Bright trim on upright faces (window frames, bumper strips, grille bars) is `RIM`: `CHROME` mirrors the street there and looks black. A pressing in the paint is a low `ribbon` in `PAINT` with a crown, not a `TRIM` line.
- A line drawn in side view (gutter, window frame, joint) follows the skin only as far as the flank goes. Down the windscreen pillar or up to the edge of the roof it slips over the corner:
  the BX's gutter ran across its windscreen, the Solara's pillar line across the rear window. End it before the corner, or keep it below the edge with `eaves`. A joint that starts inside a
  window's opening falls into the car. Walk along the line and compare the depth of neighbouring points: a jump is where it slips. Look at both screens from above, from all four corners.
  Body metal left under a screen shows its paint through the glass: cut it away there (`gs.py`) instead of laying a dark sheet over it, which sinks into the paint in the `mid` version.
  A drip rail stays level with the door frame where the pillar turns away under it: lay it on the flank carried on without its rounded edge (`drip` in `peugeot504.py`), not on the skin.
- A joint on the bonnet is a line in space: measure it in several photos and compare the skin's height along it. Dips of 5 mm that no outline shows bend the joint and every painted line on the wing.
  Lay joints on rounded edges as a `ribbon` 2 mm proud with a step of 12 mm: with the 1.2 mm of `seam` they sink into the facets and look dashed.
- Flush lamps (`face` in `r5.py`): one dark hollow behind lamps and grille together, the glass 4 to 5 mm below the skin, and a frame of a few tenths of a millimetre. Lamps and grille of the 205 lie on an even
  face of their own (`front_panel` in `hatch205.py`), not on the skin, whose bulges bend their edges. A plastic bumper that wraps around is a
  thin skin on a grid (`Bumper` in `r5.py`: outline from above, profile, height of the ends, hollows for lamps), not a bar with things stuck on it.
- **Every car wears its real badges** (the owner's decision, 2026-12-25; before that they were plain bars and rings): the maker's emblem, name, model and trim
  of the reference vehicle, where the photos show them, and the same name in `VehicleFactory.DISPLAY_NAMES`. They are drawn in `tools/blender/badges.py`
  (`blender --background --python tools/blender/badges.py -- - --sheet out.png` shows them all), not cut from photos. `spot` finds the place on the skin; `word`, `label` and the emblems go on it.
  Use satin `RIM` for an emblem in a grille, because mirror chrome turns black there, and `shadowed` or `label` for bright letters on pale paint. Keep badges off seams and handles.
  Where the skin bends sharply, lay a flat `label` a few millimetres proud of it, or its ends sink into the paint. Enamels are the parts `BLUE`, `RED`, `YELLOW` and `GREEN`.
  UV.y marks emblems (1) and lettering (2). From 16 to 68 m the emblems are simplified by themselves and the lettering is left out: counted with the body, it pushed
  the Lincoln one step coarser and the paint broke through its lamps. A new emblem function needs `@emblem`; a test checks that every car has its badges and keeps the emblem.
- If the `mid` version of a new car has notches that its neighbours don't have, count its triangles: the game halves them until the error passes 0.165. The Renault 4 F4 fell to 7,000 where
  other cars stop at 11,000 to 14,000, because its error lay just under the limit. A few thousand triangles less in the body (stations, columns) made it stop a step earlier. Any rebuild can tip a car that lies close to the limit: at 0.17 a narrower
  bench was enough for the van of the PTT (0.169), which then had corners in its roof.
  The CX lay at 0.161: a few triangles more for its exhaust took it to 32,000, one step too fine. It has a limit of its own now (`stray`, 0.19), and marks hold the lips of its arches (`kept` of `Family`).
- An exhaust must come out of the floor and not begin below it: until 2026-12-30 it hung in the air on 18 cars, and from low behind one saw its cut end. `tools/blender/loose.py` finds such parts. Mark the pipe as an emblem is marked
  (`badges.marked(1)(tube)`): counted with the body, it is squashed to a flat wedge from 16 m on. The same goes for small lamps: the Corniche's red ones vanished there and the clear halves of the Lauréate's plate lamps went dark.
  A number plate that hangs clear of the car, as measured, needs something to hang on: `straps` in `carkit.py`.
- The error doesn't tell when two thin sheets come through each other. The 2CV has cloth 13 mm above the metal of its roof, and fenders 1 cm thick: at 0.141 the paint stood in patches in the cloth, and the lamps had black flaps. Such a car gets a limit of its own
  (`stray` in its preset). Marks (`kept`) didn't help there: depending on which parts had them, the error went to 0.167 or down to 0.138.
- **Look at `far` and `tiny` from close by as well** (`Look.car_mesh`), from two corners: `tiny` casts the shadow of the near car, too. The 2CV's had lost its bonnet and most of its fenders until 2026-12-28.
  A body of its own, from the same curves with few points (`traffic` in `rolltop.py`, `coupe.py`, `landau.py`), is whole with as many triangles. All cars have one now: give one to every new car.
  A black wedge on such a body is often no hole but the baked shade of a single corner that stands right on a ledge: raise the corner by 2 to 3 cm. A bumper's inner edge drawn in too far folds over at its corners: draw it in by 3 cm and lay a sheet behind it.
- A car can also stop a step too early because its skin is too coarse: the CX's `mid` version had 31,000 triangles, and more stations in the body brought it down to 20,000. Try both ways.
  Count them in the imported car (`detail_mesh`), not in the `.glb`: Godot orders the points anew, and the 505 had 21,000 in the one and 33,000 in the other.
  Thin boxes in `CHROME` collapse there to black plates: `door_mirror` puts a plain core into bright housings. Cars built from panels need a body of their own for `far` and `tiny` (`traffic_body` in `gs.py`),
  because halving the panels tears holes between them.
- The other way round, a large vehicle can stop a step too early: the bus's `mid` version had 33,500 triangles instead of 25,000, because its thousands of thin strips (rubbers, joints, rails) can't be halved
  twice. The remedy is a leaner `body`: `step` in `seam` and `lip`, fewer points in rounded corners, no bevel on small boxes. But the sky's shade is baked per corner, so with fewer rows
  the dark under a gutter or behind a moulding runs down the paint: keep a row close to such places, or set `bright`.
- The `mid` version keeps a quarter of the body's triangles, whatever they are. What simplifies for nothing leaves room for what doesn't: with bumpers twice as fine as they need to be, the 504 kept its
  overriders, handles and mirror (its error fell from 0.15 to 0.06). A finer skin would do the same, but its cuts failed. Take away what nobody sees first, such as a seal under another one.
- Behind a frosted lens lay a plain sheet of the same lamp (`backing` in `peugeot504.py`). In `mid` the frosted and the clear flutes are simplified apart, and the dark hollow showed between them: the lamps turned dark at 16 m.
  Whatever changes a car, even inside, shuffles what the simplifier drops: compare the areas of all materials in `mid` before and after. New seats took the milky flutes from the lamps of the 205 and the Solara, and pushed the Volvo's sun visors up through its roof.
- What the simplifier can't halve is mostly flat-shaded: ribs in a bumper, fluted lamps, joints in short steps, grille bars with a back and sides. The Simca 1100's `mid` version had 31,800 triangles until its ribs were smooth
  (`finish(o, 60)`), its joints took steps no shorter than their bends need and its bars were front edges only: 18,600, with fewer faults. Frosted flutes belong to a lamp's material and not to `PLATE`, which is simplified with the body.
- The `top` of a `Coach` must not change its formula within reach of the windscreen's bend: the roof's rule went on beside the foot of the Simca's screen, and metal stood up in peaks at both corners. A steep fold that runs out into the
  shoulder (the edge beside its tailgate) must stop at the shoulder (`min` with its share of the width), or the edge behind the pillar jumps from one station to the next.
- Render the finished car through the solved cameras of the photos and look at photo, model and a blend of both side by side. It takes a minute and shows what outlines drawn over a photo hide, in joints, seals, lamp glass, grille bars and wheel caps.
- A crease between two walls that lie flatter than 35° to each other is shaded away, however well it is modelled: the groove along the Samba's flank could not be seen. Give each wall normals of its own faces (`crisp` in `samba.py`).
  A narrow ledge between two broad panels vanishes the same way, because the large faces decide how its corners are shaded (`crisp` in `visa.py`).
- Doors that are drawn in towards the sill (the Renault 14's): from 16 m on the simplifier lays straight faces across the hollow, and the joints vanish under the paint. Keep the rows along the doors as good as straight, and mark the lower
  pieces of the joints as emblems (`badges.marked(1)`). `tiny` bridges the hollow as well, and because it casts the near car's shadow, the doors got patches of shade in low sun: make it 1.5% narrower (`traffic` in `renault14.py`).
- Mark the characters of a number plate as lettering (`badges.marked(2)`), or the simplifier leaves a lone letter standing from 16 m on.
  The fine flutes of a lamp get `badges.marked(6)` (`VehicleFactory.CLOSE`): they are drawn close by only, over a smooth sheet of the same material that stays (`fluted` in `mulsanne.py`). Never mark a lamp as lettering: the test counts the letters of a lamp's material as lost light.
- **A body that is round everywhere** (the Ferrari 275): dark paint shows a millimetre. Put every row of its flank on the exact surface, soften the measured curves, and call `carve(…, crisp="round")`, which shades each corner by the small faces around it.
  Take the height of the edge between flank and top from the rows that were drawn (`edge` in `f275.py`): looked for anew at each station, it jumped between two places near the tail and the first cut deleted the body. A nose that is level and deep at once needs `valley = "level"`.
  Bring an outline with rounded corners inwards before it is rounded (`inside` there), or it folds.
- Glass over a headlamp gets `badges.marked(7)`: clear, without the tint of the windows. Whatever goes through the glass of a car must leave it out (`_check_windscreen`).
- A value per instance (`instance uniform`) needs an `instance_index` of its own in every shader that a mesh can carry. Without one, two materials on one mesh share the slot: the pane of an open door stayed in the opening of every car since the tax sticker was a second surface.
- Lay letters on a panel that swings outwards with less lean than the panel and clear of it at their feet, or their tops sink in (`tail` in `f275.py`).
- A flank without a crease is easier to draw as cross-sections (`SECTIONS` in `manta.py`: half width over height at 18 places) than as lines along the car: `row` turns them into the lines that `Coach` wants, and bends at both ends are taken into account.
- With a `Windscreen` the `top` of a `Coach` is also asked about places behind the bonnet's rear edge in the middle: that edge lies up to 20 cm further back at the sides. The Manta's roof rule answered there, and the wing
  had dents of 2 cm beside the cowl. Let the bonnet's rule reach back far enough, and print the skin's height along the wing: no picture showed the cause.
- The lower corners of a tail need two rear quarter photos of their own: the Manta's were 7 cm too narrow, while its sides, its lamps and its bumper fitted everywhere.
- A body in two colours (the black and white police estate) is painted on the pressing itself: `painted` in `coachwork.py`, through `paint=` of `Family.shell`, splits the faces along an outline before
  anything is cut out, so the reflections run on across the edge. The second colour needs a part id with the gloss of `PAINT` (`IVORY`, `BLACK`, or `SATIN` for satin black: `TIRE` looks grey on a bonnet and `TRIM` mirrors the sky), and `keep_reflections` and `panel_spans` in `carkit.py` must treat it as paint.
  Splitting doubles the triangles of `far` and `tiny`: give those versions outlines with few corners, and dissolve what is flat afterwards, keeping the borders between materials (`livery` and `traffic` in `renault12.py`).
  A stripe that runs from the flank onto the lid is painted from a board that stands at 45° and sees both (`QUARTER` in `manta.py`). A board that looks from above also catches a face far below that leans back a little: limit the height.
  In the light versions such a stripe is a `decal` with as few points as keep its shape (`fewer`): every n-th point of the line cut off its ends.
- Painted skirts that go on under the car need `under=-.95` in `Family`: otherwise everything that looks down is black, and the lower corners of the tail are missing.
- A nose that is a V from above needs a middle column in the light versions, too (`COACH.cols`), or a pale wedge of the floor looks out below it.
- **A livery of signs is a picture** (`tools/livery_sos.py`, `"livery"` in the preset, `ink_at` in `car.gdshader`): how much red, black and white ink lies where, laid on the part `PAINT` by position, not by UVs. So all versions of the model
  wear it and other cars pay nothing. The size and place of its bands stand in the script and in the shader: change both (a test in the group `paint` compares them). Thin letters need a pen of 8 mm or they fade from 6 m on.
- **A car that stands at one address only** goes into `ParisParking.ONE_OF_A_KIND` with its address, has weight 0 in `CarDistribution` and is in `AT_WORK`. It gets the nearest space that passes the usual checks, before its neighbours get theirs.
  A second SOS van stands at the gate of the zoo of Vincennes (the owner's wish, 2026-12-27).
- Lettering that one reads from across the street (POLICE) must not count as lettering, or it is gone from 16 m on: draw it in a function marked `@badges.emblem`.
- A joint measured in a photo lies where the ray meets the finished skin (`FROM_TOP.shoot` on the hull), not the function that describes the top: `warp` moves the skin by up to 8 cm. The Renault 12's boot joint
  came out 4 cm off that way, while two photos agreed to 3 mm once their rays were traced on the skin.
- Compare lamps in a crop of the lamp alone, photo beside model: the Renault 12's glass lay in the right place, and no overlay of the whole car showed that it was 2 cm too narrow, with tight corners and a mirror for a bowl.
  A bowl that is almost flush with the glass must still lie 1 cm behind it, or it covers part of the glass in `mid`. On white paint the lamps of `far` and `tiny` need a dark edge.
- A wheel also loses detail one step early if its error lies just under the limit (0.05 for wheels): the Renault 12's lost its nuts and slots at 16 m until rings and nuts had a few corners more.
- A dark sheet on pale paint (the bus's sign) needs a hole behind it (`peak` in `sc10.py`), or the paint breaks through in `mid`.
- **A lorry** (`jn90.py`, the fire engine): a rear wheel that differs from the front one is an object `wheel_rear` in the `.glb`, which `VehicleFactory.wheel_mesh` finds by itself. Model a vehicle that stands nose down level, and tilt it at the end
  (`tilted`). Large flat walls next to an underside need `flat_panels`, or the smooth shading of the bend creeps up the sides. `ribbon` leaves out every span longer than its `gap` (0.2 m): give a long straight joint a larger one, or it is not there.
  A joint sinks into a bulge between two of its points: add one wherever the panel bends (`bent`). The enamel `RED` turns salmon in the sun beside red paint, so whatever is sprayed in the colour of the body is `PAINT`.
  In the car tests `lorry` holds the limits for something that weighs 8 t or more and never reaches 100 km/h.
  Traffic takes whatever reaches further than `RoadUser.CAR_HALF` from its middle for a bus. The fire engine was 9 cm too long for a car: it looked for the streets of the buses, but had started where none fits.
  The ladder truck (`berliet770.py`) really is that long: `ParisTraffic._try_spawn` lets it start only on lanes where a bus can go on (`_check_ladder_starts`).
  - `flat_panels` helps only on parts that are already shaded smooth (after `carve` or `finish`): `done` softens fresh parts again. For those use `finish(o, 5)`.
  - A closed body whose outline has a hollow (the niche in the back wall of its cab) needs `body_of`: `closed_grid` in `sg2.py` lays floor and lid in strips from side to side, which lie double across the hollow, and later cuts leave walls standing without an error. Where the screen leans back,
    the room's corners must not pass behind each other from one height to the next. `cab` counts the open edges at the end and stops the build.
  - Pale or dark wedges on flat walls in `mid` came from Godot's simplifier, which merges the points of panels that meet at less than 60°. `VehicleFactory._simplified` repairs that for all vehicles: whoever changes it raises `MID_CACHE_VERSION`.
  - `tools/vehicle_doors.py` measures how far out the pane of a door lies. A mirror's arm before it or a steering wheel behind it counted as well, and a red triangle of the door's metal stood in its window: only what lies within 6 cm of the pane counts now.
- **A car with two paints** (the Espace: `SECOND`, part 42) sends only its main paint to the shader, which makes the second one of it (`SECOND_WARM` and `SECOND_COOL` in `car.gdshaderinc`: brown on warm colours, grey on cool ones). So it costs nothing per instance. A car paired otherwise needs a rule of its own there.
  Whatever asks for paint must know the part: `keep_reflections` and `panel_spans` in `carkit.py`, and `x_of` in `tools/vehicle_doors.py`, where a missing number left a wedge of paint standing in the open door. In the catalogue the kind goes into `TWO_TONE` (`tools/vehicle_colors.py`), or its paints count as liveries and are left out.
  Draw the border between the two with `painted` where it doesn't follow a line of the skin, and give both sides of it their paint that way: single faces judged by their middle stood in the wrong colour at the foot of the pillar.
- **Beacons and a siren**: `"siren"` in a preset names the horn that H switches on and off (`Game`), and `Vehicle.on_call` turns the part `BEACON` on. It adds `ON_CALL` (4) to the state of the lamps, as `HIRED` adds 2, and the vertex shader takes it off again
  before it reads the rest. Only a car with a body can be on call. A blue light must be nearly pure blue (`vec3(0, .06, 1)`): the film bleaches it to the colour of the sky otherwise.
- **Taxis** are complete models of their own that share the script of their car (`export(taxi=True)`); the sign, the permit and the taximeter are in `taxi.py`. The box and the lamps of the fares are parts 25 to 28 (`SIGN`, `FARE_A` to `FARE_C`),
  29 is the lettering, 37 is `BEACON`, 38 `SATIN`, 40 `CREAM` (pale leather: `ENAMEL` seats mirrored the street), 41 `WALNUT` (polished wood: in `CLARET` the Camargue's glowed in the sun), 42 `SECOND` (the second paint of a two-tone car, below). The state of the lamps that every car sends to its shader is 2 higher (`Vehicle.HIRED`) with a passenger. `Look.set_fare` tells the hour. A preset with `back_seat` takes passengers.
  A sign on the roof counts in the car's outline: rounded edges on small parts of it cost the 240 D's `mid` version 3 cm of its length.
- Never use `bold` for big letters with a hole (the A of TAXI): the font keeps its crossbar as an outline of its own, which shrinks away. Draw them by hand (`glyph` in `taxi.py`).
- **Headlamps are yellow, all of them** (`YELLOW` in `car.gdshaderinc`), as in France until 1993. The shader knows them by the parts `HEAD` and `LAMP` ahead of the middle of the car; behind it the same parts are the white lamp of the number plate
  (`_check_headlamps`: `tiny` needs them as well, or the car drives in the dark from 105 m on). So build white sidelights and reversing lamps from another part. Whatever shines in a colour must be dimmer far away than close by: the film bleaches it, and only close up a glow around it shows the colour.
- **The switch of the lamps** (E, `Vehicle.lamp_switch`) adds a sixteenth to the state of the lamps that the shader hears for on, and an eighth for off (`SWITCHED`): whatever is added to that number next must leave these alone. In `car.gdshaderinc` `lights_on` says how brightly the lamps shine and has the darkness in it already
  (not times `night` again), `driven` whether somebody is at the wheel. Cars on rails have no switch. Only the player turns it: a driver of the traffic and the pool put it back to automatic, so nobody else drives in the dark.
- **Headlamps that rise** (Testarossa, 308, Countach) are built with `PopUp` of `tools/blender/popup.py`: draw lamps, housing and lid raised, as in the photo, and `stow` turns them down. What turns has 32 more in its `UV.y` (`POD` in `carkit.py` and `VehicleFactory`; 40 is a main beam, which stays dark),
  and the shader turns it around the hinge that `Spec(popup=…)` puts into the `.glb`. `Vehicle.rise` says how far they are up, in steps of `LIFTED` on top of the state of the lamps; cars on rails have no such number and follow the dark (`RISE_AT`, which must enclose `Vehicle.LAMPS_UP`). `_check_popups` tests all versions. A new car with such lamps needs nothing in the game but its name in that test.
  Lessons: one photo leaves the hinge open by 2 to 4 cm, two agree on it. Lid and body must be cut from the same uncut skin, or the closed lid shows; press down what would come through it (`under`). A lid is dark in the light of the sky it has when closed or when open, whichever is worse, unless it gets
  the better of both (`shade_open_sky(popup=)`). Pods are simplified as a group of their own, or the error allowed for the body would bend a lid out of its opening. The lamps in the nose of such a car are driving lamps and stay dark.
- `AMBER`, `TAIL`, `HEAD` and `LAMP` are lamps, not colours: they light up. Never use them for a badge, a stripe or a hub (the Lauréate's red coachline glowed with the brakes). Red paint is `RED`.
  Clear fluted glass (the pale border of a headlamp, the white field of a tail lamp) is `PRESSED`, with flutes of 2 to 3 mm: `ENAMEL` looks like cream plastic there, and strips of
  white and mirror like a zebra. The bowl behind it is one smooth sheet of `LAMP`. Plain steel wheels are `STEEL`, darker than `RIM`.
  `PRESSED` before a bowl stays dark at night, so it may only be a border: over the lower half of the Estafette's lamps it left half discs. Flutes deeper than .05 mm tear the mirrored houses into blocks.
- Black bumpers and arch lips are `TRIM`; `PLASTIC` is charcoal and comes out light grey in the sun. `SLATE` is grey plastic (the J9's face). Compare in a light paint with a photo.
- **A cabin needs inner walls** (`CABIN`, facing inwards). Without them one looks from above through the windscreen and out through the far door. The SG2's were lost without an error: the cutter for its room lay 4.2 cm
  inside a skin whose corners have a radius of 3.4 cm, folded over itself, and Blender dropped its faces. Add up the area of `CABIN` in the build and stop if it is small (`sg2.py`); vans have 4 to 6 m² per side.
- Joints that were filled and painted over are faint ridges in `PAINT` (`weld` in `j9.py`): a thin dark line looks dashed from a few metres.
- From 16 m on, the simplifier can drag a corner of a pressed panel 30 cm along its edge, which leaves a dark sliver. Give the panel's sloping wall marks of its own in `UV.y`
  (3 to 5, `cornered` in `trafic.py`): it has to keep the points where marks meet. The game reads only 1 and 2.
- Small loose pieces that must stay from 16 m on, such as the slats of the Renault 17's louvres, can count as emblems (`@badges.marked(1)`, `slats` in `coupe.py`): those are simplified apart and cost the body no error.
- The simplifier drops loose pieces whole, and larger ones the higher its error climbs: at 0.15 the Horizon lost its door handles, its mirror and the white field of its tail lamp, at 0.12 only the white field. A piece that shares points
  with a large one stays (the sheets behind that lamp, in `rear` of `horizon.py`). Handles, mirror and arches keep their corners with marks (`kept`), but every marked point drives up the error of the rest: marked
  rings at the joints of the bumpers took it from 0.12 to 0.18, and the car stayed at 31,000 triangles. Print the steps with their errors before and after.
  A rounded housing (the Countach's mirrors) keeps its width only if three marks meet at its outermost point: one for the flat end, two for what lies around it (`mirrors` in `countach.py`). By the main direction of the normals they met halfway down the rounding.
- Where one part goes under another (chrome under a bumper's black end), let them overlap by 5 mm. With a hand's breadth of overlap the lower one comes out through the upper one from 16 m on.
- The opening of a wheel arch is cut 17 mm larger than the pressed lip over it (`wider` in `horizon.py`), or the body's paint shows below the lip in `mid`.
- Look at each wheel arch by itself, from the side and from a rear quarter, on photos laid flat on the car's flank (every pixel of the plane x = half width, through its solved camera). The Horizon's rear one had a hump and a torn
  black strip until 2026-12-28, though no overlay of the whole car showed it: the black filler ahead of the wheel was taken for a gap, and the opening followed the filler's outer edge instead of its inner one (`door_end`).
- Look into the wheel wells too, over the tyre and past it. Where the floor behind the seats (the last number of `room`) is lower than the arch, the well is open to the cabin and one sees the street through it, and the bench of `seats.py`
  (1.28 m wide) stands in both wells: 30 cars had that until 2026-12-28. `Family` puts wheel houses in the cabin by itself (`houses`); call `CAR.beside_wheels(parts)` after the seats, which cuts the bench to the width between them. A car that cuts its own shell takes its room from `CAR.space()`,
  and one without a `Family`, or whose rear wells begin at another depth than those in front (`REAR_WELL` in `w115.py`), uses `wheel_houses` and `beside_wheels` in `carkit.py`. If the wells are cut larger than the arch (`wider`), give all of these the larger outline, or the bench stands a few millimetres proud of the well's front wall. The test "no seat stands in a wheel well" looks past the tyre.
  Blender can delete a thin bevelled backrest instead of cutting it: make the bench narrower then (`cinquecento.py`).
  `beside_wheels` knows a bench by its material (`SEAT`, `VINYL`, `CREAM`). Until 2026-12-30 it didn't know pale leather, and those of the Mulsanne and the Camargue stood in the wells without a word.
- The cabin must be hollowed out as far as the foot of the windscreen (`y1` in the `room` of a `Family`, at most .20 behind the foot: that is how deep the opening of the screen is cut). The CX's ended half a metre too early until 2026-12-29:
  the solid body behind the lower half of the glass looked like a huge dashboard. The front wall is a single face from side to side, which leaves a lump in the middle where the screen or the nose is bowed (Saab 99, J7): set `bowed`.
  From outside it passes for a dashboard, so look out from the driver's seat as well. `_check_windscreen` measures how much of the glass is covered from there: 0 to 16%, for the CX it was 63%.
  Import a changed `.glb` before anything asks for its `mid` version, or the cache of those keeps the old shape under the new file's date (`touch` the file to get rid of it).
- Letters on a flank are made once for each side (`SIDE_R` and `SIDE_L`), never through `both`: that mirrors them, and the left side reads backwards (the Horizon's 1.5 and the CX's name until 2026-12-28).
- Compare the outline of a tailgate from the side, on the line of its joint and in the middle: the Horizon's bulged by up to 3 cm until 2026-12-28, and no picture from behind showed it. Then compare the size of the window, and how deep it lies.
  A black band around it, or black bumpers, can belong to later years only.
- A rear window that lies in a hollow of the tailgate: `sunken=` of `Family` (`hollow` and `window_frame` in `horizon.py`). Weld its frame to the edge of the metal: as a loose piece it tore in `mid` and took the door handles along.
- The columns of the end panel must meet those of the top above it (`under_lip` in `horizon.py`), or the edge between them ripples in the light.
- On a body with large flat panels the coarse skin of `far` and `tiny` lies up to 1 cm beside the true one: a `decal` across such a panel needs an offset of 14 mm instead of 6, or the paint breaks through (the Countach's vents). A line along the edge of an arch may miss that skin altogether: `feet` in `countach.py` takes the depth of the point beside it.
- A car lower than 1.1 m also tests how people sit in it. The tallest driver's hair came through the Countach's roof, although the seat already touched the floor: `recline` in the preset (rad) lets them lie back with their hands still at the wheel (`Puppet.lie_back`). The backrest must lean with them (`lean` of `cockpit`), and wheel and dash stand further ahead (`ahead`).
  Look at it cut open: a camera beside the car whose `near` reaches past the door shows seat, back, hands and wheel at once. When somebody slides across or turns to a sill as high as the seat, `BoardingAct` works out the head and the knees from seat, sill and roof: look at `tests/boarding.gd` on both sides.
- What is made for each person at the start (`Look.prepare`) should come from one instance of the model: loading it takes 39 ms on the NUC, the rest 6. Three poses from one take 0.9 s for all sixteen, two poses from two took 1.5 s.
- Close every wheel on its inner side too, with a disc that faces the middle of the car (`spin` with the radius falling to 0): one looks at it from behind and from below. Five models were open there until 2026-12-28,
  three of them with a disc that only faced outwards, and the hub of the fire engine from outside. The test `_is_open` looks through every wheel.
- A wheel under 1,680 triangles is drawn with half of them from 16 m on, one above that with a quarter, which can be an octagon (the Corniche's). A few more corners in the tyre can keep the half (28 in the Samba's: the error of the next step passes 0.05).
  A wide rear wheel answers to the same number differently: the Countach's front wheel keeps its holes with 32 corners, the rear one with 28.
- **Every vehicle has doors that open.** No model has a door of its own: `tools/vehicle_doors.py` finds the outline of the driver's door in the finished `.glb` (its joints, the side window) and writes it to `door_shapes.gd`.
  While one is open, `CarDoor` draws the car twice, without the door and with nothing else (`door.gdshaderinc`). After making or changing a model run `python tools/vehicle_doors.py <model>` (needs `tools/paris/.venv`; `--sheet out.png` draws
  the outlines), then look at `tests/doors.gd` and `tests/boarding.gd` for both sides. The group `doors` fails for a vehicle without an outline.
  - What belongs to the door but lies deeper than its lining (a ledge, an arm rest of an open car) stays behind as a bar in the air: give it a box in `PARTS`. A deeper cut for the whole door takes the seats along.
  - Where strakes hide the joint, the search ends at the first of them (the Testarossa): draw the outline by hand (`HAND`). Its door is also thicker than others: `LINING` says where the inner side lies, or one sees a dark wall in the opening.
    A red spike on an open door is a point of the outline that found no skin: is the part it lies on among the ids in `x_of`?
  - Doors that swing up (`scissor_doors`, the Countach) turn around the front upper corner of their outline, by `CarDoor.LIFT` (measured in photos with both doors open). They need room above and not beside the car. A handle hidden in a duct isn't found: give its place in `HANDLES`.
  - Buses are in `BUSES`: two leaves that fold (`pair`) or swing apart (`apart`), and a step behind them that is cut into the floor.
  - What all car shaders share is in `car.gdshaderinc`: `car.gdshader` and `car_door.gdshader` both use it. The first open door of a game compiles shaders: `Game._warm_up_doors` does that behind the curtain.
- **Most cars wear the tax sticker of 1984** (`Vignette`), but no model has it: `tools/vignette.py` draws it and finds its place on the pane in the finished `.glb`, clear of rubber and wipers (`vignette_places.gd`). After making or changing a model
  run `python tools/vignette.py <model> --sheet out.png` (needs `tools/paris/.venv`) and look at the picture. A new model needs its letter in `SERIES` there, by fiscal power and age, or a place in `NONE`; the group `budgets` fails for a car without
  either and for a sticker that no longer lies on its pane. It is part 39 of the car's shader (its `UV.y` starts at 8, because 1 to 5 mark emblems, lettering and corners), a second surface of the `glass` mesh close by and a few triangles of the body from 16 m on: whatever copies the glass must expect that surface.
- **Getting in and out** is `Boarding` (the way to the door, who is thrown out, what goes wrong) and `BoardingAct` (the act itself: tables of where hips, feet and hands are when; `Puppet` bends the limbs). It works from the car's seat, sill and
  door, so a new car needs nothing, but look at it. Nothing in there may lock the player in: where no door can be used, the old way at once is the way out. Tests that are not about doors set `game.at_once = true`.
  - The player must be able to drive from the moment they sit and to walk from the moment they stand, whatever the animation still does.
  - `Player` runs its own tick and turns the person around: `Boarding` switches that off during an act (`set_physics_process(false)`), or the robber appears on the other side of the car.
  - `Vehicle.claimed` keeps traffic and parking from taking a car away during an act, `changing` hides whoever sits in it.
  - One person is handed from one owner to the next (player, act, seat, crowd), and each time somebody can be gone, doubled or in the wrong place for a single picture. Give the bones back while the person is still in the tree
    (`BoardingAct.release`): a skeleton outside it doesn't notice that its bones move, and the player flashed up more than a metre beside the car. A light copy of the crowd is only drawn from the next tick on, a skeleton at once (`CrowdView.welcome`).
    One sees such faults with `--fixed-fps 240` and a picture of every frame. `_watch_boarding` in the tests counts them.
  - How deep somebody ducks is worked out from the path of the hips (`_find_roof`), never from where the head is: bending moves the head further in, where the roof is lower, and it snapped down at 58 m/s.
  - In a car where one lies back (`recline`), that happens only once the head is through the opening (`_leaning`). Done before the ducking, it made the head jump by half a metre: bent forward from there, a head first rises. In between one sits upright for a moment
    and sinks into the seat by what the roof lacks (`_lie_back`), or the hair comes through it. The test only sees the jump: look at `tests/boarding.gd` with the tallest person, on both sides.
- Under every car lies a dark patch (`car_ground.gdshader`, `Look.add_under_car`): without it cars seem to float.
  It lies flat at the height of the street or the sidewalk (`City.CURB_H`, written out in the shader).
- The owner dislikes rounded 1990s cars; 1970s and square 1980s shapes are welcome.
- Cars are "inspired by" real ones, never exact replicas (the owner's choice, 2026-12-23, to stay clear of copyright
  and trademark trouble). Give each a few clear differences of its own (trim, bumpers, rear lamps, wheels), but keep the face recognisable: the owner had an invented grille replaced.
  Badges, make and model are the exception: they are the real ones since 2026-12-25 (see above). That is worth another look before the game is ever published. Shop signs stay generic.
- Commit the `.import` files: they hold settings that matter (compression, normal maps, no LODs on the tree,
  no compression for `sky.exr`, which would take over a minute to import).
- **People** (`docs/PEOPLE_DISTRIBUTION.md`): a model comes with grey clothes and hair (`person.py`), a *look* dyes them (`Wardrobe`), and a *profile* says who walks where (`PeopleDistribution`).
  The game is set in 1984: skirts below the knee, no leggings, no bare midriffs, no sportswear (the owner's request, 2026-12-27). The mix of origins follows the census of 1982, quarter by quarter: change it in the
  profiles, never by adding looks. After any change to a model or a look, draw all of them with `tests/line_up.gd`: once plain, once with `--light` and once with `--far` (the copies from 22 and from 52 m on).
  - The version for afar is worked out in Blender (`crowd_lod.py`), on the points of the light copy. Godot's simplifier left out whole heads, which no picture from close by showed.
  - The clothes' picture says in its alpha channel what is dyed (`ZONES`), the light copy in that of its colours (`FAR_ZONES`): keep `person.py`, `person_cloth.gdshader` and `person_dye.gdshaderinc` in step.
    `FILM` there makes up for what the film bleaches. Colours in `Wardrobe` are written as one sees them in the sun.
  - The packs of the MakeHuman community say CC0, but some files in them say AGPL inside (`grep -ri agpl`): don't use those. A garment that stands out in a lump was fitted to a helper shape of the body: `iron`.
    A thigh that comes through a skirt is taken away (`no_legs_under`).
  - `CrowdPoses` bends the light copies into all steps of a walk with a compute shader. Pose by pose through `bake_mesh_from_current_skeleton_pose`, sixteen models took 8 s of the start.
  - Don't build into `assets/people` while Godot runs: it holds the files open.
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
- The remote `origin` is on GitHub and public. Ask before pushing.
- **The history begins on 2026-12-30** with a single commit. Everything before it, 95% of it old versions of the baked map, lies in [ow-game1-archive](https://github.com/sebastienguillon/ow-game1-archive), private and read-only (the owner's decision).
  Commits and pull requests that these files name from before that day (`22f6e2720`, `6aa14cfd9`, #1 to #138) are there. The new ones count from #1 again. Never add the archive as a remote here or push its branches: one fetch brings all 11.5 GB back.
- Commits carry the address that GitHub gives for this purpose (`...@users.noreply.github.com`), not the owner's own. Every copy has it in its settings; look at `git config user.email` in a new clone before the first commit.
- [docs/REPOSITORY_SIZE.md](docs/REPOSITORY_SIZE.md) says what keeps the repository small, and how the history was cut.
