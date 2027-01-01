# How the famous buildings are made

[LANDMARKS.md](LANDMARKS.md) lists what stands. This page is for whoever adds a building or improves one: the way of working, which script holds what, and the traps met while making a thousand of them.
All scripts lie in `tools/paris/`, `python` is `tools/paris/.venv/bin/python`.

## The way of working

1. **Look at the place.** `lab.py plan` lays the register's outlines over the photo from above and the laser scan, and prints corners and heights. `lab.py photos` and `lab.py photo` show pictures from Wikimedia Commons:
   they are there to look at, nothing of them goes into the game. The search there is often busy: `"Category:..."` works then. Thumbnails exist in a few widths only (500, 960), and it refuses quick calls.
   **`street.py` shows any building from the street**, also those that nobody ever photographed for its own sake: from several sides (`views`), its walls laid flat in metres, to count storeys and bays (`faces`, `face`), or everything around a place (`around`, to find a statue).
   They are pictures of today: compare with older ones before you believe a colour or a window.
2. **Is it from before 1985?** The register's dates are often missing. `lab.py before` lays today's outlines over IGN's aerial photos of 1950-65, 1965-80 and
   2000-05 (their picture of 1980 is blank over Paris). Do that for every house without a date whose number begins with 0000002: the hospital of the 2020s behind Lariboisière had been drawn as a part of it, and the
   Fondation Avicenne stood on the plan of a new house 120 m away. A new building comes with a pit in the laser scan, up to 9 m deep: into `LEVELLED` or `PLANES` in `ground.py` with it. What came later goes into `LATER` in `ground.py`
   (nothing stands there), or gets a neutral building like the ones around.
3. **Write a line or a function** in the script it belongs to: `PLACES` has `name: (X, Y, angle, ground, (ids,))` in Lambert 93, the height of the ground above the sea and the ends of the houses' numbers in the register. All ids of
   a name are replaced by the model. Houses that share an id must be drawn by one function.
4. **Draw it without a bake**: `lab.py view OUT.png NAME 35:20:60 ...` (turn, height of the eye, metres across), `row` for many small ones side by side, `spots` for places on the photo. Always look from behind and from above too.
   Compare with the photo part by part: how many bays, how many storeys, where the door is.
5. **Add the script to `to_build()`** in `bake.py` if it is new. The lab knows only what is listed there.
6. **Bake**: `bake.py landmarks` makes those whose script changed. If the plan of any of them changed, it goes on with the streets by itself (a new statue is in the way of a footpath), otherwise it writes the sheets only.
   The landmarks come before the streets for that reason: `raw/landmarks/NAME.box.pickle` holds each plan.
7. **Look for faults on the map**: `landmark_check.py houses`, `holes`, `feet` and `inside` list them (a few minutes each; its first lines say how to read them), and `heights` compares every model with the laser scan in 10 s. Then look at the place in the game, by day and at night: the lab shows a model alone and in daylight.
8. **Write it into LANDMARKS.md** and run `python tools/landmark_list.py --check`.

A landmark is kept until something it depends on changes: its own file, the shared tools that every one uses (`notre_dame`, `churches`, `churches_west`, `palaces`, `towers`, `figures`, `closing`, `night`), whatever its module lists in `USES`, the statues,
the finishes, or the houses and the ground around it. So a script that uses the tools of another one needs it in `USES`. A bridge asks the ground of its sheet: after a change there delete `raw/landmarks/bridge_*.pickle`.

## What a drawing function returns

- It gets `(m, plans)`, or `(m, plans, site)` for buildings between neighbours (`mansions.sited`), draws into `m`, and **returns the plan that nobody can walk through**. From that alone comes the physics: a wall 14 m high around it.
  Whatever people should walk on or bump into besides (steps, bridges, floors, low walls) comes from the module's `walks(name)`. An arch one can pass must be left out of the plan.
- `churches_parish.with_front` works the plan out for churches: whatever is closed at the height of a chest is solid, so porches stay open between their pillars.
- Under the houses it replaces the survey has no ground: the bake paves there (`bare` in `bake.py`), and nowhere else. A sheet of paving under every plan stood out of the slopes beside statues until 2026-12-30. Where the survey itself has a hole for a pedestal (the Statue of Liberty), its edge tells the size and the direction: the model must cover it, and `STEEP` keeps paving out of it. A hole in the ground is a polygon in `monuments_centre.PITS` (Lambert 93), with its floor and walls in `walks` (the crater of the Halles, the memorial of the
  Déportation) or, where nobody gets in, in the model alone (the lower niche of the monument Aux Morts, which the hill behind had filled with lawn).
- `REACH` in a module: its models are drawn whole up to 260 m, simplified up to `REACH`, and not at all beyond. For everything small (statues, tombs, fountains). Without it a building is seen from anywhere.
- `TINTED` names models with a colour of their own for each corner (`{name: function(colours, finishes, corners)}`): the patina of the Statue of Liberty and the stones of her pedestal.
- `AGAINST` names models that cover the whole wall of an ordinary house behind them, which loses its windows there (the fountain of Saint-Michel).
- A park's basin under a fountain with a model isn't drawn (`pools` in `bake.py`). New fountains need a line in `FOUNTAINS` in `sounds.py`, or they are silent.
- Trees whose crown touches a model are dropped. Paths, parked cars and street furniture keep clear of its plan.

## Which script holds what

**Tools**

| Script | For |
|---|---|
| `fronts.py` | Fronts of stone and brick from a dict: storeys, bays, orders, ledges, niches, balconies, dormers, chimneys, letters (with digits), gates, clocks |
| `lettering.py` | Names in real typefaces: `word` on a wall, `bent` around a corner, `stand` and `on_roof` on a frame of iron, `on_edge` on the valance of an awning. `fronts.letters` is for plain capitals in stone |
| `mansions.py` | A whole building from its ground plan: `block` finds the neighbours' walls and the courts, `immeuble` is the usual house of Paris, `mansard` and `hip` its roofs |
| `high_rises.py` | `grid`: fronts of equal windows with 20 triangles each. Leave out a key that you don't need (`pier`, `apron`), `None` fails. `least=99` is a wall without windows |
| `churches_parish.py` | Churches from a line of sizes (`SIZES`), with the parts for fronts, towers, domes and porches |
| `church_fronts.py`, `parish_fronts.py` | Fronts and towers of single churches, which `SIZES` asks for by name. The heights in `parish_fronts.py` count from the street and those in `SIZES` from the ground of the church |
| `tower_blocks.py` | Towers. `dress` takes a different look for each side (`looks`) or for parts of one wall from left to right (`[(2.0, look), (None, look)]`), `turned` moves bays from storey to storey, `decks` lays balconies around, `STEPS` has roofs at several heights, `waisted` and `lifted` (`front_de_seine.py`) put a tower on a waist |
| `chapels_small.py` | Chapels in courts: `front_of` (a gable with a door), `modern` (a low hall of the 1960s), `tilted` (folded roofs), `porch` |
| `pedestals.py` | What statues, fountains and tombs stand on: mouldings, basins, jets, bowls, railings, chains, rocks, vases, masks, and `bust`: head and shoulders cut from any statue whose arms hang down |
| `liberty_figure.py`, `liberty.py` | A single famous statue, measured in photos of her: `liberty_figure.py` sculpts her from tubes, traced folds and the body of `sculptor.py` (needs Blender), and writes her points with a colour each to `liberty.npz`. The next one of that kind can go the same way |
| `again.py` | Puts a changed statue or monument into the finished map in 20 s, without a bake and without the raw data: `python again.py liberty`. Only where it replaces no house. Then run `overview.py` |
| `island.py` | Stairs, terraces and a footbridge drawn by hand on the finished map, with ground, walls, heights to stand on and footpaths: the two ends of the Île aux Cygnes. `Place` can do others |
| `pajol_station.py` | The 1984 Total petrol station at 1 rue Pajol / Place de la Chapelle (*Tchao Pantin*), drawn on the finished map (and called at the end of `bake.py`), replacing the 2005 CROUS Pajol building (`227996552`) |
| `sculptor.py`, `sculptures.py`, `figures.py` | The statues. `sculptures.py` says how each stands and what it wears, `sculptor.py` carves them in Blender into `figures.npz`, `figures.put` sets one up. A change there makes all landmarks anew |

**Buildings**

| Where | Scripts |
|---|---|
| Churches | `churches.py` (its `PLACES` are in the game's x and z), `churches_west/east.py`, `chapels.py` (those that no line of sizes can describe), `churches_small/more/quarters/suburbs.py`, `temples.py` |
| Palaces, ministries, mansions | `louvre.py`, `louvre_parts.py` (its two gates for cars, the street front and the gables of the square court), `louvre_doors.py` (the four ways into that court with the fronts they go through), `palaces.py`, `ministries.py`, `barracks.py` (rows of offices under hip roofs), `monuments_state.py`, `marais.py`, `latin.py`, `town_halls.py`, `town_halls_more.py` |
| Museums, stages, hospitals, schools | `museums.py`, `monuments_theatres.py`, `playhouses.py`, `hospitals.py`, `cite_universitaire.py`, `fire_stations.py` and `stations_*.py` |
| Shops, cafes, industry | `stores.py`, `famous_cafes.py` (`TERRACES`: the tables in front, for `cafes.py`), `champs_elysees.py`, `warehouses.py`, `monuments_trades.py` |
| The 20th century | `pioneers.py` (Guimard to Le Corbusier), `high_rises.py`, `monuments_modern.py`, `tower_blocks.py`: `GROUPS` has a line per tower, `LATER` those built after 1984; `front_de_seine.py`, `defense.py` (the CNIT and the towers of La Défense) |
| Outdoors | `monuments_statues.py`, `monuments_fountains.py`, `monuments_squares.py`, `monuments_gardens.py`, `monuments_tombs.py`, `memorials.py`, `war_memorials.py`, `small_sights.py`, `outskirts.py` |
| By quarter | `monuments*.py`, `villette.py` (east, south, west, north and east, southern edge, the middle, Left Bank, both woods, sports) |
| Bridges | `bridges.py`: rails, cornices, pier heads, statues, lamps, a line in `STYLE` each. The decks and arches are in `crossings.py`, which leaves out what stands in its `DRESSED` |
| Entrances of the métro | `metro_entrances.py` reads `metro_entrances.txt` (a line each), with `metro_ironwork.py` (instanced railings) and `metro_roofs.py` (Guimard's glass roofs). One walks down to a closed gate |

## Drawing

- A board (`Frame`) has x to the right of whoever looks at it, y up and z towards them. In local coordinates u is the axis that PLACES turns, v lies 90° to its left. On a board that faces +u, x is v; facing −u, x is −v; facing +v,
  x is −u; facing −v, x is u. Most mirrored fronts came from there.
- Finishes are numbers (`FINISH` in `bake.py`, 0 to 52 without a gap). **`RUBBLE` (28) is masonry of rough stone, `ROCK` (52) the zoo's sprayed concrete.** `NEON` and `GLOW` shine at night. From 53 on they belong to `night.py`.
- Two faces in the same plane flicker: keep them 2 cm apart.
- **A triangle has one side only, and the tools leave out the backs.** Don't add any by hand: `closing.py` looks at every finished model from all around, from above and from below, and closes what shows its back there
  (a front that rises above the roof behind it, an open belfry, the underside of eaves). It costs 1% more triangles. Bridges and the zoo are left out, they are open where nobody gets to. The picture of `lab.py view` shows both sides of everything, so
  a hole doesn't show there, only in the game.
- **Models stand on one level, the ground doesn't.** `closing.feet` carries every wall that ends less than 2.1 m above the ground down into it. What hangs higher is taken for an arch or a house on stilts,
  unless the wall goes on more than 0.7 m below the model's own level (the fourth number in `PLACES`): then it was to end in the ground. So on a slope draw walls to 1 m or more below zero.
  What is lower than 1.6 m (a railing, a bench, a plinth) is only carried down if it ends more than 0.2 m below that level.
- **Take the fourth number from the finished map**, beside the monument and not from the scan at its place: that has its steps or its plinth. Twenty statues stood up to 1.4 m above their lawn that way, or 1.7 m in it.
  Pieces that stand by themselves on other ground need a height of their own (the guns before the Invalides). `landmark_check.py floating` finds both.
- **At night** a landmark stands in floodlights and is empty: right for a church, wrong for a block of flats. `night.py` says in its table `WAY` which building has none, and how many windows are lit, by script or by name.
  It picks panes of `GLASS`, `SMOKE` and `PANE`: a window drawn in `DARK` stays dark. A pane longer than 6.5 m is lit room by room in the shader. A new house that people live or work in needs its line there.
- `x` as the end of a nave or an arm (`churches_parish.church`) is for one that ends within another part or against a house: a bare wall, no gable with a coping.
- `churches.plane` takes three or four corners, no more. A shape with a pointed or crossed outline needs `.buffer(0)`.
- A chimney, a railing or a clock is in the tools already: look there before drawing one. Letters exist in `fronts.py` with digits, those in `pedestals.py` and `monuments_centre.py` have none.
- **A name** needs a source for 1984 and a line in [LANDMARKS.md](LANDMARKS.md#names-on-the-buildings), which says whether its letters are proven too. White letters on a roof vanish before a pale sky: give them a colour or a dark board behind. Two signs back to back on one roof
  need that board, or neither can be read. `fronts.NEON` and `GLOW` are tubes that shine at night.
- Every model gets simpler versions from 400 m, 1.1 km and 3.2 km on (`SIMPLER` in `bake.py`), statues one from 260 m on. The last one is never unloaded and seen from all over the city, so it is the one that grows with the list: count its triangles
  after adding many buildings (1.4 million for 700 of them).
- A single building should stay under 100,000 triangles. The heaviest are the Olympiades (436,000), the Orgues de Flandre (226,000) and the Galaxie (201,000).
- Import `churches_parish` before `church_fronts` and `churches_quarters` in a script of your own: they ask for each other.

## What the sources get wrong

- **The scan** misses slender steeples, crosses, masts and the tips of turrets, has trees and building sites, and shows today's roofs. Under a building and beside a bridge its ground is only guessed.
- **The register** has heights to the eaves for some houses and to the ridge for others, splits one church into five buildings and joins two others. The last six digits of two ids can be the same: write more.
- **The photos of the survey hide some state sites on purpose** (Matignon, the Ministry of the Interior, the bank, the police headquarters, the prison, two forts). We leave it at that: what stands on the street is drawn after ordinary photos,
  and what one could not see from there is not looked for. The Fort Neuf de Vincennes and the Fort de Vanves stay ordinary buildings.
- **Names in photos** can be of the wrong building: compare with the plan. Many churches were cleaned, repainted or lost their railings since 1984, and most glass and steel in front of a museum came later.
- **The survey's houses in the way.** It counts balconies, lifts and marquees as houses of their own: `replace_houses` in `bake.py` drops whatever is thinner than 1.8 m and stands right before a model (a slab 18 m high hid the front of the
  Châtelet). `landmark_check.py houses` lists the ordinary houses that stand inside a model after a bake. Most were built after 1984: into `LATER` of `ground.py` or one of its tables.
- What is invented for want of a picture stands under "What is invented" in LANDMARKS.md. Add yours there.
