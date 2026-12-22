# OW Game 1

An open-world sandbox prototype in the spirit of GTA. It has a procedural 4 × 4 km city you can explore
on foot or by car, arcade driving with a bit of realism, AI traffic, pedestrians, and a day/night cycle.
Built with Godot 4.8 (GDScript, Jolt physics). Everything is generated in code, with no imported assets.

![Driving at sunset](docs/screenshots/02-driving-sunset.png)

## Run it

| | |
|---|---|
| `play.cmd` | Play |
| `demo.cmd` | Attract mode: the AI drives your car around |
| `editor.cmd` | Open the project in the Godot editor |
| `run_tests.cmd` | Headless tests (vehicles, player, traffic, pedestrians, the full game loop) |

Godot is bundled in `tools/godot/`, so nothing needs installing.

## Controls

Keys are bound by **position**, so on an AZERTY keyboard WASD is ZQSD. A gamepad works too:
the left stick steers and the triggers drive.

| | On foot | Driving |
|---|---|---|
| W A S D / ZQSD | move | accelerate, brake/reverse, steer |
| Shift | sprint | |
| Space | jump | handbrake (drift) |
| F | enter the nearest vehicle (any car, including traffic) | get out |
| R | | flip your car back on its wheels |
| Mouse | look around | look around (the camera swings back behind the car) |
| T | +1 hour | +1 hour |
| F1 / F3 / Esc | help / stats / free the mouse | |

## How it works

```
scripts/
  world/city.gd           Deterministic layout: roads, zones, buildings, trees from (x, z, seed)
  world/chunk_manager.gd  Streams 200 m chunks around the player (collision near, skyline far)
  world/chunk_builder.gd  One mesh per chunk (one draw call), then trees and colliders when near
  world/mesh_builder.gd   Small geometry helper (boxes, gable roofs, wheels)
  vehicles/vehicle.gd     Arcade raycast car: spring suspension, tire grip, handbrake drift
  vehicles/vehicle_factory.gd  Car presets (compact, sedan, taxi, sports, van) and low-poly bodies
  ai/ai_driver.gd         Traffic AI: route on the grid, lane changes, 4-way stops, obstacle sensing
  ai/traffic_manager.gd   Spawns and despawns traffic around the player; intersection reservations
  characters/             Player, pedestrians (+ manager, ragdolls), humanoid mesh
  systems/                Camera rig, time of day
  ui/                     HUD, minimap
  game.gd                 Wires it together; walking and driving
shaders/                  City facades and windows, road markings, sea, cars, people
tests/test_all.gd         Headless test suite; debug_*.gd are diagnostics
```

Key design choices:

- **Nothing about the map is stored.** `City` computes every block from its grid coordinates and a seed.
  A chunk that streams back in is rebuilt identically. That is what makes a much bigger map cheap.
- **Detail depends on distance.** Within 400 m a chunk has collision and trees. Out to 1 km it is a
  single mesh for the skyline. Beyond that is fog. Chunk building is spread over frames (3 ms budget).
- **Shaders do the detail work.** Windows, lit windows at night, lane markings, crosswalks and stop lines
  are drawn from world coordinates. The geometry is just boxes.
- **The vehicle physics is our own code**, not Godot's VehicleBody3D: four ray-cast wheels on a rigid body.
  You can tune the feel directly in `vehicle.gd` and the presets in `vehicle_factory.gd`.

## Measured on this machine (i7-3770, RTX 2060 Super, 32 GB)

- 1600 × 900: 170–215 fps uncapped. 2560 × 1440: 160–170 fps. Both while driving downtown with 25 cars and 40 pedestrians.
- Chunk build: about 3 ms for the mesh and about 1 ms for trees and collision.
- 0–100 km/h: sports 4.2 s, sedan 5.2 s, compact 5.8 s, van 7.0 s.

The CPU is the oldest part. If you push the crowd and traffic counts (in `traffic_manager.gd`,
`pedestrian_manager.gd`), the frame rate will be limited by the CPU first.

## Making the map bigger

Set `City.HALF_BLOCKS` (now 20, which gives 4 × 4 km). At 40 the map is 8 × 8 km and still fine.
Past about 10 km from the origin, 32-bit float precision starts to show: physics jitter, then shaking.
The usual fix is a floating origin, which periodically shifts the world back around the player.
Chunks already position themselves relative to their own origin, which prepares for that.

## Ideas for next steps

- Engine and tire sounds, crash sounds, radio
- Highways, curved roads, bridges and hills (needs a road graph instead of the plain grid)
- Traffic lights, parked cars, more vehicle types
- Police and a wanted level; missions
- Interiors, a save system, a big-map view
