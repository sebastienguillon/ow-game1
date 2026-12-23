# OW Game 1: notes for whoever works on the code

GTA-like open-world sandbox in Godot 4.8 (GDScript, Jolt, Forward+). GTA is the north star for the feel:
arcade driving with some realism, not a simulation. Keep it original: no copy of GTA's map, names or characters.
README.md explains the architecture.

## Performance target (set by the project owner, 2026-12-22)

- The game must scale to a **big map** and **a lot of activity**. Optimize everything with that in mind.
- It must be **extremely smooth at the highest settings** on this class of machine:
  Intel i7-3770 (4 cores / 8 threads, 2012), RTX 2060 Super 8 GB, 2560 × 1440 at 60 Hz,
  but with only **16 GB of RAM** (the development PC has 32).
- Weaker machines don't need full support. Don't spend effort on low-end fallbacks.

What that means in practice:

- Judge by the worst frames (p99, max, dropped frames), not by the average fps. A frame has 16.7 ms.
- The CPU's main thread is the scarce resource. In the normal look, the GPU has room to spare.
- Cost must depend on what is near the player, never on the size of the map.
- Measure before and after any change that can cost frame time. Write the numbers down in README.md.

## Rules the code follows

- **No node per crowd member or per distant car.** They are entries in arrays, drawn with MultiMesh.
  Only cars within 75 m of the player are physics bodies (`TrafficManager`); the others follow their path.
- **No world building on the main thread.** Chunks are built on worker threads (`ChunkBuilder.build`), so that code
  must not touch nodes or shared mutable state. The main thread only shows them, within `ChunkManager.budget_ms`.
- **Nothing about the map is stored**, except one zone byte per block. Everything else comes from the block's
  coordinates and a seed, and must stay deterministic.
- **Use `City.half_blocks`, `half_extent` and `coast`**, never a fixed map size: the size is an option.
- No allocation in per-tick code where it can be avoided: reuse queries, arrays and bodies (see the pools).
- Everything that moves is updated in `_physics_process` and interpolated by the engine.
  After a teleport, call `reset_physics_interpolation`.

## Test and measure

- `run_tests.cmd` runs all tests, headless and in parallel, in about 30 s.
  Part of them: `powershell -ExecutionPolicy Bypass -File tests\run_tests.ps1 -Only traffic,crowd`
- `bench.cmd` measures frame times in a real window. Options: `--bench=drive|rush|crowd`, `--vsync`, `--secs=N`
  (all of them are listed in `tests/bench.gd`). Run it alone, never next to the tests or another benchmark.
- `tests/profile.gd` (headless) times the parts of a tick and the individual functions.
- Screenshots: `play.cmd -- --shots=C:/some/folder --shot-times=3,6 --hour=18` saves them and quits.

Traps met so far:

- A window opened by a background process makes Windows flash its taskbar button for about 8 s. That causes
  25–40 ms hitches every 0.53 s, even in an empty Godot project. The benchmark's warm-up waits for it to end.
- Godot's `TIME_PHYSICS_PROCESS` monitor is the maximum of the last second, not the current tick.
- The first launch after a shader change freezes for a few seconds while the shaders compile.
- Jolt's "maximum number of jobs" warning shows up when test groups run in parallel. It didn't when a group ran alone.
- The crowd and the traffic are random in most tests. If a test fails now and then, look for the real cause.

## The realistic look (`--sample`)

A sample for the owner to judge, on the four blocks around `Game.SAMPLE_CORNER`. **Normal play must not load any of it**
(a test checks this). Other classes only ask `Realistic.on` and take materials and meshes from `Realistic`.

- Models come from `tools/blender/*.py` (Blender 5.3; people also need the MPFB add-on and its MakeHuman assets).
  Change the script and rebuild, never the `.glb`. Only CC0 sources, listed in `docs/CREDITS.md`.
- Commit the `.import` files: they hold settings that matter (compression, normal maps, no LODs on the tree,
  no compression for `sky.exr`, which would take over a minute to import).
- Axes: Blender -Y is +Z in Godot. People face -Y in Blender, cars +Y.
- glTF vertex colours are linear in Godot.
- Without a renderer (tests), meshes can't be baked from a skeleton and MultiMesh transforms read back as identity.
- The graphics card is at 13 ms of 16.7 here, so unlike in the normal look it has no room to spare.
  Dropped because of their cost: SSIL and subsurface scattering. Near people and cars cast the shadows
  of their light "far" meshes.

## Git

- Commit each finished piece of work on `master` once all tests pass, without asking (the owner's choice, 2026-12-23).
  One commit per piece. Don't commit unfinished or failing work.
- There is no remote. Ask before adding one or pushing.
