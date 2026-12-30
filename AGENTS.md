# Vehicles

Every new vehicle, and every revision of its shape or details, starts with the [research guide](docs/VEHICLE_RESEARCH.md):
version, facts, photos, measuring, checks, and a record. Photos and records lie in the research folder, which is
not in Git: `python tools/research.py` says where. The rules for it are in [CLAUDE.md](CLAUDE.md#research).

# Vehicle colours

For every new vehicle or change to an existing model, follow the [paint rules](docs/VEHICLE_COLORS.md).
Find the model in the [vehicle index and paint tables](docs/VEHICLE_PALETTES.md) first. The index includes
the vehicles awaiting implementation. The photos are in `Vehicles/` in the research folder.

Use the matching record in `docs/vehicle_colors.txt` for the vehicle's palette. Match the modelled year,
trim, body and market. Only include documented customer colours available by 31 December 1984.
Keep fleet liveries and paired finishes separate. Document and source new choices in the catalogue first.

Run `python tools/vehicle_colors.py`, then `python tools/vehicle_colors.py --check` and the paint tests.
Keep the catalogue, generated index and generated Godot palettes together in the same change.
