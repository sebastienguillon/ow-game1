# OW Game 1

An open-world sandbox prototype in the spirit of GTA: a procedural city to explore on foot or by car,
arcade driving with a bit of realism, busy traffic, crowds on the sidewalks, and a day/night cycle.
Built with Godot 4.8 (GDScript, Jolt physics). The city is generated in code.
A more realistic look is being tried out on one street corner: see [The realistic sample](#the-realistic-sample).

![Driving at sunset](docs/screenshots/02-driving-sunset.png)

## Run it

Double-click `play.cmd` in Explorer. To add options, open a terminal in this folder and type `.\play.cmd`
(PowerShell doesn't find it without the `.\`). From any other folder, use the full path.

| | |
|---|---|
| `play.cmd` | Play |
| `.\play.cmd -- --map-km=16` | Play on a 16 × 16 km map (the default is 4 × 4 km) |
| `sample.cmd` | Play on the sample street corner, with the realistic look |
| `demo.cmd` | Attract mode: the AI drives your car around |
| `editor.cmd` | Open the project in the Godot editor |
| `run_tests.cmd` | Headless tests, about 30 s |
| `bench.cmd` | Frame-time benchmark in a real window |

Godot sits in `tools/godot/`, so nothing needs installing. It is too big for git, though: in a fresh clone, download
Godot 4.8 (standard, Windows 64-bit) from godotengine.org, put `Godot_v4.8-stable_win64.exe` and
`Godot_v4.8-stable_win64_console.exe` in `tools/godot/`, and run `editor.cmd` once so that Godot indexes the project.

The very first launch can freeze for a few seconds while the graphics driver compiles the shaders. Later launches don't.

More options (after `--`): `--cars=N` and `--peds=N` (default 120 and 400), `--at=X,Z` (start there, in meters),
`--hour=21`. The full list is at the top of `scripts/game.gd`.

## Controls

Keys are bound by **position**, so on an AZERTY keyboard WASD is ZQSD. A gamepad works too:
the left stick steers, the triggers drive, and Start opens the pause menu.

| | On foot | Driving |
|---|---|---|
| W A S D / ZQSD | move | accelerate, brake/reverse, steer |
| Shift | run, then sprint if you keep holding it | |
| Space | jump | handbrake (drift) |
| F | enter the nearest vehicle (any car, including traffic) | get out |
| R | | flip your car back on its wheels |
| Mouse | look around | look around (the camera swings back behind the car) |
| T | +1 hour | +1 hour |
| Esc | pause menu: resume, fullscreen, quit | |
| F1 / F3 / F11 | help / stats / fullscreen | |

## How it works

```
scripts/
  game.gd                 Wires it together; walking and driving; command-line options
  world/city.gd           Deterministic layout: roads, zones, buildings, trees from (x, z, seed)
  world/chunk_manager.gd  Streams 200 m chunks around the player
  world/chunk_builder.gd  Builds a chunk's meshes and collision data, on worker threads
  world/city_chunk.gd     A chunk in the world: rendering and physics server objects, no nodes
  world/mesh_builder.gd   Small geometry helper (boxes, gable roofs, wheels)
  vehicles/vehicle.gd     Arcade raycast car: spring suspension, tire grip, handbrake drift
  vehicles/vehicle_factory.gd  Car presets (compact, sedan, taxi, sports, van) and low-poly bodies
  ai/ai_driver.gd         One driver: route, lane changes, 4-way stops, following distance
  ai/traffic_manager.gd   All cars around the player; which ones are physics; intersections
  ai/road_user.gd         What drivers need to know about anything on the road
  characters/             Player, crowd (pedestrian_manager.gd), the humanoid mesh
  systems/                Camera rig, time of day
  ui/                     HUD, minimap, pause menu
  realistic.gd            The realistic look (--sample): materials, meshes and light
  sample_corner.gd        What stands on the sample corner: trees, furniture, lamps, signs
shaders/                  City facades and windows, ground markings, trees, sea, cars, people, minimap
assets/                   Models and textures of the realistic look (docs/CREDITS.md)
tools/blender/            Scripts that build those models
tests/                    test_all.gd (tests), bench.gd (frame times), profile.gd (where a tick goes)
```

Key design choices:

- **Nothing about the map is stored**, except one zone byte per block. `City` computes every block from its grid
  coordinates and a seed, so a chunk that streams back in is identical. The map's size costs almost nothing.
- **Chunks are built on worker threads.** The main thread only puts finished ones in place, within about 0.8 ms
  per frame. The city is drawn out to 1 km. Collision exists only within a chunk of the player.
- **Simulation detail falls with distance.** Cars within 75 m of the player are physics bodies. The others are
  a few numbers following the same rules of the road along a path. They swap when you come close.
- **The crowd is arrays, not nodes.** Everyone is drawn as instances of one mesh. Someone hit by a car
  borrows a physics body.
- **Shaders do the detail work.** Windows, lane markings, crosswalks and the walking animation
  are computed on the graphics card. The geometry is just boxes.
- **The vehicle physics is our own code**, not Godot's VehicleBody3D: four ray-cast wheels on a rigid body.
  You can tune the feel directly in `vehicle.gd` and the presets in `vehicle_factory.gd`.

## The realistic sample

`sample.cmd` (or `play.cmd -- --sample`) shows how the game could look. Normal play doesn't use any of it.

![The sample corner](docs/screenshots/06-sample-corner.jpg)

- **Buildings**: photographed brick, plaster and concrete. On the four blocks around the crossing, windows, shop
  fronts, ledges and awnings are modelled. Farther away the same facades are drawn flat. Behind each window,
  the shader draws a furnished room.
- **People**: five models with clothes, hair, and a walk and run modelled on measured human gait. The nearest 20 at
  most have a skeleton.
  The others are light copies whose walk is stored in a texture.
- **Car**: one sedan with an interior and a driver. The other kinds of car keep their simple shape.
- **Light**: a photographed sky, daylight that knows how much sky each spot sees and bounces off sunlit walls
  (`CityLight`, made for this city of boxes), windows and cars that mirror the street, soft shadows, contact shading.

Measured on 2026-12-23 on the same PC, 2560 × 1440 window, 20 s drive starting at the corner
(`bench.cmd --sample`), one run each. "First" is the first version of the sample, before its light was rewritten:

| | Normal look | Sample, first | Sample, now |
|---|---|---|---|
| Graphics card, average per frame | 4.2 ms | 12.9 ms | 7.8 ms |
| Graphics card, 99% of frames within | 5.0 ms | 15.3 ms | 8.5 ms |
| Graphics card, longest | 5.0 ms | 23 ms | 9.3 ms |
| Processor, one tick, average | 2.1 ms | 3.3 ms | 2.8 ms |
| Frame rate without a cap | 202 fps | 72 fps | 112 fps |
| Video memory | 0.6 GB | 1.9 GB | 0.9 GB |

- At 60 Hz a frame has 16.7 ms. One frame of the 2244 took longer (17.7 ms), because of the processor.
- What takes the graphics card's time, roughly: materials and sunlight 2.7 ms, contact shading 1.6 (with the extra
  drawing it needs), shadows 1.1, glow and colours 1, leaves, hair and glass 0.6.

The models come from Blender 5.3 scripts in `tools/blender/`; the first lines of each script say how to run it.
Sources and authors: [docs/CREDITS.md](docs/CREDITS.md).

## Performance

The target is written in `CLAUDE.md`: extremely smooth at the highest settings on an i7-3770 with an
RTX 2060 Super and 16 GB of RAM. Measured on that PC (with 32 GB) on 2026-12-22: 2560 × 1440 window,
4x MSAA, frame rate uncapped, one run of 10 s each, while a browser was using almost half of the CPU.

| `bench.cmd` run | Version | Cars / people | fps | 99% of frames within | Longest | Over 13.3 ms |
|---|---|---|---|---|---|---|
| `drive` (downtown) | first version | 25 / 40 | 159 | 14.8 ms | 19.7 ms | 27 |
| | now | 120 / 400 | 179 | 10.3 ms | 32.1 ms | 8 |
| `rush` (200 km/h, streaming) | first version | 25 / 40 | 143 | 19.3 ms | 35.9 ms | 64 |
| | now | 120 / 330 | 183 | 9.5 ms | 15.5 ms | 1 |
| `crowd` | first version | 100 / 300 | 6 | | | |
| | now | 200 / 1000 | 166 | 12.8 ms | 16.3 ms | 11 |

- With vsync at 60 Hz (`bench.cmd --vsync`): 0 of 600 frames dropped.
- In the `drive` run, the frames near 30 ms had less than 14 ms of accounted work (game and graphics card).
  The rest of that time is unexplained.
- Memory: about 0.6 GB of RAM in use (1.4 GB reserved) and 0.6 GB of video memory.
- Map size: 4, 16 and 20 km maps use about the same memory and the same time per tick. Loading takes
  0.2, 0.4 and 0.8 s (headless).
- Traffic and crowd together, per tick of 16.7 ms: 1.1 ms for 100 cars and 300 people, 2.0 ms for 150 / 600,
  2.8 ms for 200 / 1000 (headless, median).
- 0–100 km/h: sports 4.3 s, sedan 5.3 s, compact 5.9 s, van 7.1 s.

The CPU's main thread is the limit, not the graphics card. At 200 cars, intersections also start to saturate:
at the end of a test, about one car in eight had been waiting for more than 5 s.

## Making the map bigger

Use `--map-km=16`, or change `City.DEFAULT_HALF_BLOCKS` (20 blocks of 100 m from the center to the coast = 4 × 4 km).
The center stays the same, and larger maps get more districts around it. Maps up to 20 × 20 km were tested.
Far from the origin, 32-bit positions lose precision: a parked car wobbles by 0.1 mm at 14 km, which is invisible.
Well beyond that, shift the world back around the player from time to time ("floating origin").

## Ideas for next steps

- Engine and tire sounds, crash sounds, radio
- Highways, curved roads, bridges and hills (needs a road graph instead of the plain grid)
- Traffic lights (they should also let more cars through), parked cars, more vehicle types
- Police and a wanted level; missions
- Interiors, a save system, a big-map view
