# Fixes

- **Telephone booths on the ring road** (noticed on 2026-12-30, by the owner too). 33 of the 3,905 stand beside a lane of the ring road, a slip road or a motorway, at its height and with no street within 14 m. 21 of them are within 6 m of the middle of
  a lane, on the hard shoulder or right behind it, where nobody can walk. One is in the covered piece before the Porte Dauphine, beside the Ferrari of the drive at dawn: (-5533, -1587). Others to look at (x, z): (-6212, -531), (-5133, -2185), (141, -5155), (2787, -5105),
  (5022, -680), (3056, 2881), (-4038, 2933).
  - `tools/paris/phones.py` never asks `lane_fast` in `roads.bin`, so to all appearances the strip beside a fast road counts as a sidewalk like any other. Leave out every place whose nearest lane at the same height is a fast one, and run the script again (8 minutes, only `phones.bin` changes).
    A booth on a street that crosses above the ring road is right where it is: compare the heights, or some twenty good ones go too.
  - Give the test `_look_at_booths` the same rule, so that they don't come back with the next bake. The booth of the film (`FILM`) must stay where it is.

- **A car gets stuck in the Rue du Général de Langle de Cary**, by the Porte de Bercy at (3424, 2990) in the game's coordinates (found on 2026-12-30, not yet looked into). The demo's car, started with `--at=3440,2994`, stood there for about 90 s in
  every run, and cars of the traffic get stuck at (3427, 2990) and (3424, 3003) too, as soon as they are near enough to have a body. On rails they pass. So something solid probably stands in the lane or in the turn at that light (turn 53721 of that day).
  `tests/flow.gd --at=3440,2994` names the places in its last lines.

- **Straighten the white lines on the roads** (the owner's note of 2026-12-28).

## Wishes for later

- **The woman at the end of the drive at dawn, dressed as in the film** (the owner's wish, 2026-12-30). There she is blonde with long hair, in a pale ruffled top that leaves the shoulders bare and a pale yellow pleated skirt below the knee. In the game (`Sweetheart`) she is the `woman_skirt` of the crowd with its
  second look: a striped blouse in a pale beige, a brown skirt, blond hair. See the film from 8:11 to 8:20 in the research folder, `Rendez-vous/`, and the notes beside it.
  - The first step is small: colours of her own for the skirt and the blouse, for her alone and not in the crowd's list (`Wardrobe.LOOKS`). The stripes stay.
  - The right top, the pleats and the long hair need a model of her own from `tools/blender/person.py`. Look at `tests/embrace.gd` afterwards: the arms are bent by hand around these two bodies.
