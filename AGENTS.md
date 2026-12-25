# Vehicle colours

For every new vehicle or change to an existing model, follow the [paint rules](docs/VEHICLE_COLORS.md).
Find the model in the [vehicle index and paint tables](docs/VEHICLE_PALETTES.md) first. The index includes
the vehicles awaiting implementation. The private `Vehicles/` folder is optional and stays out of Git.

Use the matching record in `docs/vehicle_colors.txt` for the vehicle's palette. Match the modelled year,
trim, body and market. Only include documented customer colours available by 31 December 1984.
Keep fleet liveries and paired finishes separate. Document and source new choices in the catalogue first.

Run `python tools/vehicle_colors.py`, then `python tools/vehicle_colors.py --check` and the paint tests.
Keep the catalogue, generated index and generated Godot palettes together in the same change.
