# To do

Planned features for OW Game 1. Tick an item once it is on `master`.

## Ability to fly (behind a flag, will probably be disabled in final game)

- [x] **Ability to fly.** Add a button to toggle flight mode. When in flight mode, the player can fly the vehicle using the arrow keys.
      The vehicle will fly at a constant speed of 100 km/h. The player can also change the height of the vehicle using the up and down arrow keys.

## Teleportation (behind a flag, will probably be disabled in final game)

- [x] **Ability to teleport.** Make it an option on the map to teleport to a random location rather than add a GPS destination.

## Camera

- [x] **Selectable vehicle camera distances.** Add a set of third-person chase camera presets (near, medium, far) that the
      player cycles through with one key while driving, as with C in GTA. The chosen preset stays active until the player changes it.
      X puts the camera back behind the car, which C did before.

## Vehicles

- [x] **Animated vehicle entry and exit.** Give vehicles working doors and matching character animations: walk to the door, open it,
      get in or out, close it.
- [ ] **The Ferrari Testarossa** (put off by the owner on 2026-12-30, the last of seven cars asked for together). Its research is done and nothing is built yet. It is the European car as shown in Paris in October 1984:
      Type F110 coupé, one mirror high on the driver's pillar, wheels with a single central nut. Photos, notes and the two cars delivered in Paris (56697 and 61337) are in the [research folder](CLAUDE.md#research), the paints in
      [docs/vehicle_colors.txt](docs/vehicle_colors.txt), still without a preset. Steps: [docs/VEHICLE_RESEARCH.md](docs/VEHICLE_RESEARCH.md).
      Start from `countach.py` for the low wide body with the engine behind the seats, and from its preset. The engine is a flat twelve: try the sound `v12` first. No more common on the street than the Countach (`exotic`), tax sticker of series F.
      Open: whether its headlamps rise at night. Those of the Countach and the 308 GTS don't yet, so do all three or none.

## Pedestrians

- [ ] **Solid pedestrians.** Add collision between the player and the crowd, so that the player can no longer walk through
      people on the street. Keep to the rule of no physics node per crowd member.

## World

- [x] **Holodeck-style world boundary.** Replace the red and white road barriers at the edge of the playable area with a smooth visual
      transition: the city gradually dissolves into a glowing grid on black, like the holodeck of Star Trek: The Next Generation.
      Decided on 2026-12-27: the grid begins where the barriers stood and ends 200 m further at a wall. Only the player gets in. The distant city stays
      visible from afar and falls apart as the player comes near.
- [ ] **Fictitious land before the holodeck.** Once the map has its final edge, a little beyond the Périphérique, put 100 to 200 m of invented flat
      land between the city and the grid: playing fields, lawns, allotments, rows of poplars, roads that run on.

- [ ] **Period details.** The small things that say 1984: prices in francs, TV aerials, signs of tabacs and pharmacies, number plates (yellow headlights are done),
      post boxes, bus stops and more. The open list is in [docs/PERIOD_DETAILS.md](docs/PERIOD_DETAILS.md): add your own ideas to it.

## Interface

- [x] **The interface as Paris, 1984.** The map is a printed plan, all texts are in French, while driving one sees plates, signs and dials, the menus are a Minitel, and one looks at a yellow métro ticket
      while the city loads (done on 2026-12-29). How it works and the open ideas are in [docs/INTERFACE.md](docs/INTERFACE.md).
- [ ] **A speedometer of its own for each car.** For later, after the round one: the turning drum of the CX, the small dial of the 2CV, the strip of the Lincoln in mph.
      The list to start from is in [docs/INTERFACE.md](docs/INTERFACE.md).

- [x] **The new monuments in the GPS search.** All famous places of [docs/LANDMARKS.md](docs/LANDMARKS.md) can be found by name since 2026-12-30 (command line `gps`, F on the map, `--gps=`).
      Their French names stand in `tools/monument_names.py`, which writes `scripts/ui/monuments.gd`.

## Gameplay

- [ ] **Open-world game structure.** Turn the free-roam sandbox into a full open-world game, with a core gameplay loop, missions,
      side activities and player progression. The scope and design are still to be defined.
      The first piece is there since 2026-12-30: a drive against the clock at dawn, along the way of "C'était un rendez-vous" (README.md, "The rendezvous at dawn").
- [x] **The two cars of "C'était un rendez-vous".** The Ferrari 275 GTB that one hears in the film and the Mercedes-Benz 450 SEL 6.9 that was driven wait at the start (`FilmRoute.CARS`), since 2026-12-30.
- [ ] **Ducks on the ponds.** (The owner's note of 2026-12-28.)

## Performance

- [ ] **Dropped frames with nothing else running on the PC** (put off by the owner on 2026-12-30, until the PC is free for long enough). Close the browsers, T3 Code's other threads and whatever else runs, then repeat the ten runs with vsync from README.md ("970 famous buildings"):
      twice 12 seconds each at Notre-Dame, the Madeleine, the Champs-Élysées, the ring road and over the roofs, with the empty Godot window as a control. That takes about ten minutes. With other programs running, four of the ten runs dropped 12 to 23 of some 720 frames,
      mostly in bursts. If bursts are left without them, the cause is in the game. Left or right monitor only (CLAUDE.md, "Sound", the last point).
