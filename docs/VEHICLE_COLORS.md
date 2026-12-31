# Vehicle colour rules for Paris in 1984

**Start with the [vehicle list and paint tables](VEHICLE_PALETTES.md).** Find the exact model, read its
notes and use only the paints that fit the version being built. The index includes every vehicle from
`Vehicles/` in the [research folder](../CLAUDE.md#research) and lists the original game designs separately.

The [paint catalogue](vehicle_colors.txt) is the source of truth for both the game and the index.
It contains the research, including colours for vehicles that have no mesh yet. A checkout without any
photos has everything needed to choose a palette, build it and test it.

Everything else about a vehicle (version, facts, photos, shape) is in the [research guide](VEHICLE_RESEARCH.md).

## Choose colours for the model

1. **Identify the car.** Match generation, body, facelift, trim and production period. Prefer French
   specifications for Paris. Check the market notes before using an export colour. Keep the original
   Renault 5 separate from the Supercinq, and the Talbot 1308 GT hatchback separate from the Solara saloon.
2. **Use the calendar cutoff of 31 December 1984.** Include earlier colours on older cars that could
   still be on the road. A later model year qualifies only when a dated source establishes that customers
   could already buy it. The Supercinq launch in October 1984 qualifies. Its May 1985 revisions do not.
3. **Start with the car's own candidates.** A future vehicle has a blank game kind. Its table can span
   several trims and years. Review every row before assigning a kind. Keep evidence for incompatible
   shades and put the reason in the restriction field. This keeps them available for other variants.
4. **Use documented customer finishes.** Standard and optional paints qualify. Restrict a special-edition
   finish to the matching edition. Exclude custom repaints, one-off commissions, race graphics and
   unverified colours. When the exact trim chart is missing, record what the evidence supports and
   what remains uncertain. Omit doubtful combinations.
5. **Preserve each scheme.** Keep police, postal, ambulance, fire and transit liveries out of civilian
   traffic. A paired finish needs the matching accent panels: the Espace has them (`TWO_TONE` in `tools/vehicle_colors.py`,
   part `SECOND` of its model), and the shader pairs brown or grey with the paint. Keep any other pairing
   reference-only until its model and the shader support it. The postal van,
   the police car and the bus have a dedicated fixed finish (`FLEET` in `tools/vehicle_colors.py`).
   The taxis of Paris had none: each shares the record of its ordinary car and wears any of its paints.
6. **Let the street decide how common a paint is.** The generator sorts every paint into one of ten colours and makes it as common as that
   colour was around 1984 (`STREET` in `tools/vehicle_colors.py`, with the figures behind it). A new car needs nothing for this. The index shows the result for each paint.
   A car known in one colour gets `share` rows: 85% of the Ferrari 308s are red, all in Rosso Corsa. Look for production figures or owners' counts, and say in the notes where the numbers come from.

## Examples from the catalogue

| Vehicle | Application |
|---|---|
| [Renault 5](VEHICLE_PALETTES.md#renault-5) | The three-door TL and the five-door Lauréate share a record. Sable, Rouge 733 and Cendre belong to the Lauréate series of late 1984. |
| [Ford Fiesta](VEHICLE_PALETTES.md#ford-fiesta-first-gen) | The pre-facelift 1.1 L starts in Venetian Red. Plain Cardinal Red stays on the sheet for later cars. |
| [Citroën GS](VEHICLE_PALETTES.md#citroën-gs) | The early 1220 Club can use Vert Argenté AC527. Orange Ténéré was restricted to the GSpécial in 1974. |
| [Renault 16](VEHICLE_PALETTES.md#renault-16) | Choose the year-appropriate code for Gris métallisé. Codes 602 and 616 share one sRGB estimate and must not double its spawn probability. |
| [Renault Espace](VEHICLE_PALETTES.md#renault-espace) | Match Atlas, Cannelle and Cornaline with brown roof and sills, and Yucca, Islande and Titane with grey. Cannelle and Islande require TSE trim. |
| [SAVIEM SC 10](VEHICLE_PALETTES.md#saviem-sc-10) | Select the RATP scheme for the standard or restyled body. The upper and lower colours belong together. |

## Add a vehicle to the game

1. Locate the vehicle record in [vehicle_colors.txt](vehicle_colors.txt). Some variants share a photo folder.
   Keep the folder name stable. Set the blank game kind to the new `VehicleFactory.KINDS` identifier.
   Document the modelled version in the scope and notes. Assign a different kind for a distinct preset.
   Two presets can share one research record: list both kinds with a comma (`renault5,laureate`). A paint
   then goes to both. To give it to one of them, write `<kind> only` as its restriction (`laureate only`).
2. Review restrictions against the selected trim. Put the preferred default first among eligible paints.
   A car chosen with `--car` wears that shade unless a listed name or hex value is requested. The random
   car at the start, traffic and parked cars sample the same palette. Each eligible hex value must occur only once per kind.
3. Use `VehicleFactory.starter_color`, `default_color` or `random_color` as appropriate. Preserve the
   selected paint when changing detail levels or reusing a pooled vehicle. Do not create a second list
   in the mesh, shader, player or traffic code. A fleet-only vehicle needs explicit livery selection
   before it can be enabled. Never remove its fleet marker to get around an empty palette.
4. Regenerate and verify the project files from the repository root.

   ```powershell
   python tools/vehicle_colors.py
   python tools/vehicle_colors.py --check
   powershell -NoProfile -ExecutionPolicy Bypass -File tests/run_tests.ps1 -Only paint
   ```

   The generator produces [the index](VEHICLE_PALETTES.md) and
   [Godot palettes](../scripts/vehicles/vehicle_palettes.gd). Keep both with the catalogue in Git.
   The check detects stale generated files. The Godot tests check every registered kind, default,
   starter selection and random draw. Preview a listed swatch with `.\play.cmd -- --car=gs --paint=90bca8`.

## Add evidence or a missing vehicle

Use period factory brochures, order tables, paint charts and dated delivery records. Record the
source and its market. Use real photographs to check appearance. Reflections, ageing and restorations
make a photograph alone unreliable for confirming a factory option or paint code. Keep the approximate
sRGB values from the catalogue unless better evidence supports a correction.

The UTF-8 catalogue uses one block per vehicle. Fields are separated by a vertical bar. Keep empty
fields in place. The header of [vehicle_colors.txt](vehicle_colors.txt) gives the exact column order.

| Row | Meaning |
|---|---|
| `vehicle` | Folder name, optional game kind (or several, separated by commas), scope and type of evidence. Start a new block only for a missing vehicle. |
| `folder` | Optional shared folder in `Vehicles/` of the research folder. The record uses its own name for its generated sheets. |
| `photo` | Relative filename inside the model folder and observations. The image stays in the research folder. Original game designs have no photo row. |
| `notes` | Model-specific limits, required pairings, exclusions and uncertainty. |
| `source` | Title and URL. Sources are numbered from 1 within each vehicle. Append new sources to preserve existing numbers. |
| `share` | A paint's sRGB value and the percentage of the cars that wear it. The paints without one divide the rest evenly. Stands before the paints. |
| `paint` | Name, code if known, six-digit sRGB without `#`, finish, evidence period, source number, optional exclusion reason (or `<kind> only`) and required accents. |

Use `S` for solid, `M` for metallic, `U` for unspecified finish and `L` for a service livery. Give years
in full. An evidence year establishes availability at that time without implying continuous production.
Keep leading zeros in codes. List accents as comma-separated `panel:rrggbb` pairs.

The HTML and JSON sheets in the research folder are shared by all machines and branches. Write them with `--sheets`, and only
from an up-to-date `master`: an older catalogue would replace what a newer one has written. `--check --sheets` compares them.
The generator needs a folder for every vehicle of the catalogue (a hyphen stands for a
slash in its name) and names the photos that are not there. `Vehicles/_Color palettes/` holds generated files for read-only
vehicle folders. It does not represent a model.
