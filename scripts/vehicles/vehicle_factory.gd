class_name VehicleFactory
extends RefCounted
## Builds Vehicle nodes from presets (tuning, size, collision) and the models of Look.
##
## All cars of a kind share their meshes; the paint color is per instance. Traffic on rails
## uses far_mesh(), a light version of the same car in one piece.

const KINDS := ["rolltop", "fiesta", "gs", "peugeot504", "coupe", "solara", "landau", "taxi",
	"w123", "j7", "renault5", "renault9", "renault11", "saab99", "golf1",
	"laureate", "e21", "targa", "bx", "cinquecento", "v8gt", "hatch205"]
const DISPLAY_NAMES := {
	"w123": "Mercedes-Benz 230 E",
	"j7": "Peugeot J7",
	"renault5": "Renault 5 TL",
	"renault9": "Renault 9 GTL",
	"renault11": "Renault 11 GTL",
	"saab99": "Saab 99 GL",
	"golf1": "Volkswagen Golf I CL",
	"rolltop": "Citroën 2CV 6",
	"fiesta": "Ford Fiesta 1.1 L",
	"gs": "Citroën GS 1220 Club",
	"peugeot504": "Peugeot 504 GL",
	"coupe": "Renault 17 TS",
	"solara": "Talbot Solara 1.6 GLS",
	"landau": "Lincoln Town Car",
	"taxi": "Lincoln Town Car Taxi",
	"laureate": "Renault 5 Lauréate TL",
	"e21": "BMW 320",
	"targa": "Ferrari 308 GTS Quattrovalvole",
	"bx": "Citroën BX 14 RE",
	"cinquecento": "Fiat 500 L",
	"v8gt": "Aston Martin V8 Vantage",
	"hatch205": "Peugeot 205 GL",
}
const MID_RANGE := 36.0         ## Physics Vehicle switches from full body+wheels to mid mesh here (m).
const DETAIL_RANGE := 68.0      ## Distance up to which cars keep high-detail body, wheels, and transparent glass (m).
const STATIC_SAG := 0.09        ## Suspension compression at rest (m), unless the preset has its own "sag".

## "idle" to "gears": see Drivetrain. "loops": the engine speeds of its sounds, as in tools/audio/engines.py.
const PRESETS := {
	# Five-door Lauréate TL, sold beside the first Supercinqs. The older three-door remains in traffic.
	"laureate": {
		"model": "laureate", "seat": Vector3(-0.311, 0.468, 0.15), "lamps": 0.495,
		"length": 3.49, "body_z": 0.03, "width": 1.525, "body_h": 0.67, "clearance": 0.2,
		"cabin_front": -0.5, "cabin_rear": 1.45, "cabin_h": 0.53,
		"wheelbase": 2.419, "track": 1.267, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 790.0, "engine": 4690.0, "top": 39.2,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.02, "tone": 5000.0,
	},
	# Two-door 320, with a straight six and rear-wheel drive.
	"e21": {
		"model": "e21", "seat": Vector3(-0.339, 0.438, 0.133), "lamps": 0.549,
		"length": 4.372, "body_z": 0.151, "width": 1.61, "body_h": 0.715, "clearance": 0.194,
		"cabin_front": -0.55, "cabin_rear": 1.36, "cabin_h": 0.485,
		"wheelbase": 2.563, "track": 1.404, "wheel_r": 0.287,
		"rest": 0.311, "sag": 0.086, "com_h": 0.335, "mass": 1100.0, "engine": 7650.0, "top": 50.3,
		"grip_f": 1.34, "grip_r": 1.29, "steer": 35.0, "drive": "rwd",
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 24.0, 35.5, 48.0, 57.0],
		"sound": "inline6", "loops": [800, 1550, 2700, 4300, 6300],
		"horn": "german", "door": "german", "starter": "six", "pitch": 1.0, "tone": 6200.0, "crackle": 0.40,
	},
	# Short-wheelbase, mid-engined GTS with a high-revving V8.
	"targa": {
		"model": "targa", "seat": Vector3(-0.351, 0.252, 0.08), "lamps": 0.56,
		"length": 4.232, "body_z": -0.064, "width": 1.72, "body_h": 0.66, "clearance": 0.11,
		"cabin_front": -0.5, "cabin_rear": 0.85, "cabin_h": 0.36,
		"wheelbase": 2.34, "track": 1.46, "wheel_r": 0.316,
		"rest": 0.267, "sag": 0.064, "com_h": 0.278, "mass": 1380.0, "engine": 11750.0, "top": 69.5,
		"grip_f": 1.43, "grip_r": 1.45, "steer": 32.0, "drive": "rwd",
		"idle": 950.0, "redline": 7700.0, "gears": [19.5, 31.0, 43.0, 57.0, 73.0],
		"sound": "flatv8", "loops": [950, 1800, 3100, 5000, 7400],
		"horn": "italian", "door": "landau", "starter": "exotic", "pitch": 1.0, "tone": 7800.0, "crackle": 0.90,
	},
	# Early BX with long travel and self-levelling suspension.
	"bx": {
		"model": "bx", "seat": Vector3(-0.346, 0.438, 0.081), "lamps": 0.543,
		"length": 4.23, "body_z": -0.0345, "width": 1.66, "body_h": 0.678, "clearance": 0.182,
		"cabin_front": -0.65, "cabin_rear": 1.6, "cabin_h": 0.49,
		"wheelbase": 2.655, "track": 1.382, "wheel_r": 0.293,
		"rest": 0.355, "sag": 0.13, "level": 0.28, "com_h": 0.34, "mass": 910.0, "engine": 5480.0, "top": 44.5,
		"grip_f": 1.3, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 39.0, 49.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.96, "tone": 4500.0,
	},
	# Rear-engined 500 L. Short gearing and narrow tyres.
	"cinquecento": {
		"model": "cinquecento", "seat": Vector3(-0.263, 0.415, 0.04), "lamps": 0.408,
		"length": 3.023, "body_z": 0.076, "width": 1.32, "body_h": 0.657, "clearance": 0.163,
		"cabin_front": -0.4, "cabin_rear": 0.92, "cabin_h": 0.498,
		"wheelbase": 1.84, "track": 1.13, "wheel_r": 0.25,
		"rest": 0.296, "sag": 0.092, "com_h": 0.268, "mass": 530.0, "engine": 2950.0, "top": 37.5,
		"grip_f": 1.19, "grip_r": 1.22, "steer": 37.0, "drive": "rwd",
		"idle": 850.0, "redline": 5600.0, "gears": [8.0, 14.0, 23.0, 39.0],
		"sound": "twin500", "loops": [850, 1500, 2500, 3900, 5400],
		"horn": "italian", "door": "rolltop", "starter": "rolltop", "pitch": 1.0, "tone": 5600.0, "crackle": 0.15,
	},
	# A front-engined British grand tourer with a 5.3-litre V8.
	"v8gt": {
		"model": "v8gt", "seat": Vector3(-0.374, 0.426, 0.196), "lamps": 0.655,
		"length": 4.645, "body_z": 0.116, "width": 1.83, "body_h": 0.711, "clearance": 0.171,
		"cabin_front": -0.4, "cabin_rear": 1.55, "cabin_h": 0.439,
		"wheelbase": 2.61, "track": 1.5, "wheel_r": 0.342,
		"rest": 0.29, "sag": 0.08, "com_h": 0.336, "mass": 1727.0, "engine": 15100.0, "top": 74.0,
		"grip_f": 1.36, "grip_r": 1.35, "steer": 33.0, "drive": "rwd",
		"idle": 750.0, "redline": 6200.0, "gears": [21.0, 34.0, 48.0, 62.0, 78.0],
		"sound": "v8sport", "loops": [750, 1450, 2500, 4000, 5900],
		"horn": "german", "door": "landau", "starter": "exotic", "pitch": 1.0, "tone": 6800.0, "crackle": 0.80,
	},
	# First-series five-door 205 GL.
	"hatch205": {
		"model": "hatch205", "seat": Vector3(-0.321, 0.447, 0.125), "lamps": 0.542,
		"length": 3.705, "body_z": -0.0375, "width": 1.562, "body_h": 0.673, "clearance": 0.178,
		"cabin_front": -0.5, "cabin_rear": 1.42, "cabin_h": 0.525,
		"wheelbase": 2.42, "track": 1.325, "wheel_r": 0.281,
		"rest": 0.314, "sag": 0.095, "com_h": 0.312, "mass": 805.0, "engine": 4890.0, "top": 41.7,
		"grip_f": 1.32, "grip_r": 1.29, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 29.5, 44.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.04, "tone": 5200.0,
	},
	# Mercedes-Benz W123 230 E
	"w123": {
		"model": "w123", "seat": Vector3(-0.361, 0.495, 0.068), "lamps": 0.53,
		"length": 4.75, "body_z": 0.176, "width": 1.786, "body_h": 0.756, "clearance": 0.2,
		"cabin_front": -0.58, "cabin_rear": 1.42, "cabin_h": 0.442,
		"wheelbase": 2.795, "track": 1.456, "wheel_r": 0.308,
		"rest": 0.340, "sag": 0.115, "com_h": 0.39, "mass": 1360.0, "engine": 9150.0, "top": 49.5,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 36.0, "drive": "rwd",
		"idle": 850.0, "redline": 6100.0, "gears": [14.0, 25.0, 37.0, 53.0],
		"sound": "tourer4", "loops": [800, 1450, 2400, 3800, 5700],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 0.97, "tone": 3700.0,
	},
	# Peugeot J7 panel van
	"j7": {
		"model": "j7", "seat": Vector3(-0.47, 0.965, -1.25), "lamps": 0.748,
		"length": 4.725, "body_z": -0.09, "width": 2, "body_h": 1.090, "clearance": 0.2,
		"cabin_front": -2.12, "cabin_rear": 2.2, "cabin_h": 0.95,
		"wheelbase": 2.5, "track": 1.6, "wheel_r": 0.32,
		"rest": 0.346, "sag": 0.121, "com_h": 0.47, "mass": 1670.0, "engine": 10400.0, "top": 36.0,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 33.0, "drive": "fwd",
		"idle": 850.0, "redline": 5400.0, "gears": [9.0, 17.0, 25.0, 38.0],
		"sound": "tourer4", "loops": [800, 1450, 2400, 3800, 5700],
		"horn": "van", "door": "van", "starter": "coupe", "pitch": 0.92, "tone": 4600.0,
	},
	# Renault 5 TL
	"renault5": {
		"model": "renault5", "seat": Vector3(-0.311, 0.468, 0.15), "lamps": 0.495,
		"length": 3.49, "body_z": 0.03, "width": 1.525, "body_h": 0.67, "clearance": 0.2,
		"cabin_front": -0.5, "cabin_rear": 1.45, "cabin_h": 0.53,
		"wheelbase": 2.419, "track": 1.267, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 765.0, "engine": 4590.0, "top": 39.2,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.03, "tone": 5100.0,
	},
	# Renault 9 GTL
	"renault9": {
		"model": "renault9", "seat": Vector3(-0.339, 0.465, 0.1), "lamps": 0.496,
		"length": 4.137, "body_z": 0.058, "width": 1.63, "body_h": 0.708, "clearance": 0.2,
		"cabin_front": -0.48, "cabin_rear": 1.16, "cabin_h": 0.44,
		"wheelbase": 2.477, "track": 1.364, "wheel_r": 0.285,
		"rest": 0.326, "sag": 0.101, "com_h": 0.34, "mass": 875.0, "engine": 5330.0, "top": 43.8,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 28.0, 38.0, 49.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.98, "tone": 4600.0,
	},
	# Renault 11 GTL
	"renault11": {
		"model": "renault11", "seat": Vector3(-0.339, 0.465, 0.1), "lamps": 0.49,
		"length": 4.001, "body_z": -0.01, "width": 1.63, "body_h": 0.708, "clearance": 0.2,
		"cabin_front": -0.48, "cabin_rear": 1.42, "cabin_h": 0.44,
		"wheelbase": 2.483, "track": 1.364, "wheel_r": 0.285,
		"rest": 0.323, "sag": 0.098, "com_h": 0.336, "mass": 915.0, "engine": 5710.0, "top": 44.4,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 29.0, 39.0, 50.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.97, "tone": 4700.0,
	},
	# Saab 99 GL
	"saab99": {
		"model": "saab99", "seat": Vector3(-0.345, 0.47, 0.124), "lamps": 0.45,
		"length": 4.373, "body_z": 0.056, "width": 1.68, "body_h": 0.731, "clearance": 0.2,
		"cabin_front": -0.56, "cabin_rear": 1.3, "cabin_h": 0.445,
		"wheelbase": 2.473, "track": 1.412, "wheel_r": 0.312,
		"rest": 0.330, "sag": 0.105, "com_h": 0.35, "mass": 1120.0, "engine": 7240.0, "top": 46.6,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [13.0, 23.0, 34.0, 51.0],
		"sound": "tourer4", "loops": [800, 1450, 2400, 3800, 5700],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 1.03, "tone": 4500.0, "crackle": 0.15,
	},
	# Volkswagen Golf Mk I CL
	"golf1": {
		"model": "golf1", "seat": Vector3(-0.332, 0.458, 0.095), "lamps": 0.545,
		"length": 3.725, "body_z": -0.072, "width": 1.61, "body_h": 0.671, "clearance": 0.2,
		"cabin_front": -0.47, "cabin_rear": 1.47, "cabin_h": 0.51,
		"wheelbase": 2.4, "track": 1.376, "wheel_r": 0.285,
		"rest": 0.318, "sag": 0.093, "com_h": 0.316, "mass": 810.0, "engine": 5150.0, "top": 42.5,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 46.0],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "german", "door": "german", "starter": "small", "pitch": 0.99, "tone": 4900.0, "crackle": 0.15,
	},
	# A small, simple French four-door of the 1970s: slow, narrow and very softly sprung, so it leans in corners.
	"rolltop": {
		"model": "rolltop", "seat": Vector3(-0.315, 0.56, 0.12), "lamps": 0.425,
		"length": 3.84, "width": 1.48, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.3, "cabin_rear": 1.45, "cabin_h": 0.6, "wheelbase": 2.4, "track": 1.26, "wheel_r": 0.295,
		"rest": 0.36, "sag": 0.14, "level": 0.15, "com_h": 0.36, "mass": 610.0, "engine": 3700.0, "top": 40.0,
		"grip_f": 1.2, "grip_r": 1.2, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 5900.0, "gears": [8.5, 17.0, 26.0, 42.0],
		"sound": "rolltop", "loops": [850, 1500, 2500, 3900, 5600],
		"horn": "rolltop", "door": "rolltop", "starter": "rolltop", "pitch": 1.0, "tone": 5200.0,
	},
	# European Mk1 Fiesta 1.1 L, a light three-door with short gearing.
	"fiesta": {
		"model": "fiesta", "seat": Vector3(-0.322, 0.431, 0.078), "lamps": 0.566,
		"length": 3.565, "body_z": 0.0465, "width": 1.567, "body_h": 0.663, "clearance": 0.187,
		"cabin_front": -0.43, "cabin_rear": 1.39, "cabin_h": 0.51, "wheelbase": 2.286, "track": 1.322, "wheel_r": 0.268,
		"rest": 0.31, "sag": 0.098, "com_h": 0.319, "mass": 725.0, "engine": 4430.0, "top": 39.72,
		"grip_f": 1.29, "grip_r": 1.28, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6200.0, "gears": [10.8, 18.8, 28.0, 42.5],
		"sound": "small4", "loops": [850, 1500, 2400, 3800, 5800],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.05, "tone": 5400.0,
	},
	# Citroen GS 1220 Club. Long, soft suspension travel with roll control.
	"gs": {
		"model": "gs", "seat": Vector3(-0.332, 0.425, 0.09), "lamps": 0.535,
		"length": 4.12, "width": 1.608, "body_h": 0.7, "clearance": 0.184,
		"cabin_front": -0.5, "cabin_rear": 1.39, "cabin_h": 0.465, "wheelbase": 2.55, "track": 1.354, "wheel_r": 0.306,
		"rest": 0.36, "sag": 0.135, "level": 0.24, "com_h": 0.34, "mass": 855.0, "engine": 5010.0, "top": 42.5,
		"grip_f": 1.26, "grip_r": 1.24, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6800.0, "gears": [11.5, 20.5, 31.0, 46.5],
		"sound": "flat4", "loops": [850, 1600, 2800, 4500, 6600],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 1.0, "tone": 5600.0, "crackle": 0.15,
	},
	# Peugeot 504 GL 2.0. The boot extends 37 cm farther past its axle than the nose.
	"peugeot504": {
		"model": "peugeot504", "seat": Vector3(-0.351, 0.46, 0.12), "lamps": 0.57,
		"length": 4.49, "body_z": 0.185, "width": 1.69, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.56, "cabin_rear": 1.48, "cabin_h": 0.50, "wheelbase": 2.74, "track": 1.404, "wheel_r": 0.316,
		"rest": 0.34, "sag": 0.115, "level": 0.43, "com_h": 0.38, "mass": 1230.0, "engine": 7350.0, "top": 45.56,
		"grip_f": 1.31, "grip_r": 1.27, "steer": 36.0, "drive": "rwd",
		"idle": 850.0, "redline": 6100.0, "gears": [12.5, 22.0, 33.5, 48.0],
		"sound": "tourer4", "loops": [800, 1450, 2400, 3800, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.00, "tone": 4400.0,
	},
	# A French sports coupe of the early 1970s: light, low and front-wheel driven.
	"coupe": {
		"model": "coupe", "seat": Vector3(-0.345, 0.42, 0.21), "lamps": 0.51,
		"length": 4.26, "width": 1.64, "body_h": 0.63, "clearance": 0.2,
		"cabin_front": -0.55, "cabin_rear": 1.5, "cabin_h": 0.47, "wheelbase": 2.44, "track": 1.38, "wheel_r": 0.293,
		"rest": 0.3, "com_h": 0.33, "mass": 1055.0, "engine": 7600.0, "top": 50.0,
		"grip_f": 1.4, "grip_r": 1.35, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 22.5, 32.0, 43.0, 55.0],
		"sound": "coupe", "loops": [850, 1600, 2700, 4300, 6200],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.0, "tone": 6000.0, "crackle": 0.45,
	},
	# 1983 Talbot Solara 1.6 GLS. Uses the touring four-cylinder samples.
	"solara": {
		"model": "solara", "seat": Vector3(-0.35, 0.46, 0.12), "lamps": 0.545,
		"length": 4.393, "width": 1.68, "body_h": 0.7, "clearance": 0.2,
		"cabin_front": -0.57, "cabin_rear": 1.28, "cabin_h": 0.49, "wheelbase": 2.604, "track": 1.412, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.105, "com_h": 0.365, "mass": 1060.0, "engine": 6950.0, "top": 46.94,
		"grip_f": 1.31, "grip_r": 1.29, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [12.0, 21.0, 30.0, 41.0, 54.0],
		"sound": "tourer4", "loops": [800, 1450, 2400, 3800, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.03, "tone": 4600.0,
	},
	# An American luxury four-door of the early 1980s: long, heavy and soft. In yellow it is the taxi.
	"landau": {
		"model": "landau", "seat": Vector3(-0.38, 0.53, 0.17), "lamps": 0.6,
		"length": 5.56, "width": 1.96, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.6, "cabin_rear": 1.6, "cabin_h": 0.46, "wheelbase": 2.98, "track": 1.57, "wheel_r": 0.34,
		"rest": 0.3, "com_h": 0.42, "mass": 1830.0, "engine": 10800.0, "top": 47.0,
		"grip_f": 1.3, "grip_r": 1.27, "steer": 38.0, "drive": "rwd",
		"idle": 650.0, "redline": 4600.0, "gears": [17.0, 29.0, 45.0, 66.0],
		"sound": "landau", "loops": [650, 1150, 1900, 2900, 4300],
		"horn": "landau", "door": "landau", "starter": "landau", "pitch": 1.0, "tone": 3800.0,
	},
}

## Generated from the researched pre-1985 paint catalogue; see docs/vehicle_colors.txt.
const PaintCatalog = preload("res://scripts/vehicles/vehicle_palettes.gd")
const PALETTES := PaintCatalog.PALETTES
const PAINT_NAMES := PaintCatalog.PAINT_NAMES

static var _detail_meshes := {}
static var _mid_meshes := {}
static var _far_meshes := {}
static var _distant_meshes := {}
static var _ground_meshes := {}
static var _physics_material: PhysicsMaterial


static func display_name(kind: String) -> String:
	return String(DISPLAY_NAMES.get(kind, kind.capitalize()))


static func random_kind(rg: RandomNumberGenerator, pos := Vector3.INF, context := "traffic") -> String:
	if pos.x != INF:
		return CarDistribution.pick(rg, pos, context)
	return CarDistribution.pick_for_profile(rg, "historic", context)


static func default_color(kind: String) -> Color:
	return PALETTES[kind][0]


## Only accept a swatch from this model. The same name can have different
## shades across years, so use its hex value to select a specific one.
static func starter_color(kind: String, requested: String) -> Color:
	var key := requested.strip_edges().to_lower().trim_prefix("#")
	if not key.is_empty():
		var colors: Array = PALETTES[kind]
		var names: Array = PAINT_NAMES[kind]
		for i in colors.size():
			var paint: Color = colors[i]
			if paint.to_html(false) == key or String(names[i]).to_lower() == key:
				return paint
	return default_color(kind)


static func random_color(kind: String, rg: RandomNumberGenerator) -> Color:
	var colors: Array = PALETTES[kind]
	if colors.size() == 1:
		return colors[0]
	return colors[rg.randi_range(0, colors.size() - 1)]


## The preset of a kind ("taxi" is a landau).
static func preset_of(kind: String) -> Dictionary:
	return PRESETS["landau" if kind == "taxi" else kind]


## Height of the vehicle's origin above the road, at rest.
static func ride_height(kind: String) -> float:
	var p := preset_of(kind)
	return float(p["rest"]) + float(p["wheel_r"]) - _sag(p)


static func _sag(p: Dictionary) -> float:
	return p.get("sag", STATIC_SAG)


## Creates a vehicle of `kind` (see KINDS).
static func create(kind: String, paint: Color) -> Vehicle:
	var p := preset_of(kind)
	var v := Vehicle.new()
	v.name = kind.capitalize()
	v.preset = kind
	v.collision_layer = Layers.VEHICLES
	v.collision_mask = Layers.WORLD | Layers.VEHICLES
	v.mass = p["mass"]
	v.continuous_cd = true
	v.angular_damp = 0.6
	if _physics_material == null:
		_physics_material = PhysicsMaterial.new()
		_physics_material.friction = 0.35
		_physics_material.bounce = 0.1
	v.physics_material_override = _physics_material

	var r: float = p["wheel_r"]
	var rest: float = p["rest"]
	var height := ride_height(kind)
	v.ride_height = height
	v.engine_force = p["engine"]
	v.max_speed = p["top"]
	v.brake_force = v.mass * 12.0
	v.max_steer = deg_to_rad(p["steer"])
	v.grip_front = p["grip_f"]
	v.grip_rear = p["grip_r"]
	v.rest_length = rest
	v.wheel_radius = r
	v.wheelbase = p["wheelbase"]
	v.stiffness = v.mass * 9.81 / 4.0 / _sag(p)
	v.damping = 2.0 * sqrt(v.stiffness * v.mass / 4.0) * 0.45
	v.anti_roll_lift = p.get("level", v.anti_roll_lift)
	v.front_drive = p["drive"] != "rwd"
	v.rear_drive = p["drive"] != "fwd"
	v.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	v.center_of_mass = Vector3(0.0, float(p["com_h"]) - height, 0.0)

	var length: float = p["length"]
	var width: float = p["width"]
	var bottom: float = float(p["clearance"]) - height
	var top: float = bottom + float(p["body_h"])
	var cabin_h: float = p["cabin_h"]
	var cf: float = p["cabin_front"]
	var cr: float = p["cabin_rear"]
	v.half_extents = Vector3(width * 0.5, (top + cabin_h - bottom) * 0.5, length * 0.5)

	_add_box_shape(v, Vector3(0.0, (bottom + 0.05 + top) * 0.5, p.get("body_z", 0.0)), Vector3(width, top - bottom - 0.05, length))
	_add_box_shape(v, Vector3(0.0, top + cabin_h * 0.5, (cf + cr) * 0.5), Vector3(width - (0.03 if kind == "j7" else 0.3), cabin_h, cr - cf))

	v.wheel_mounts = _wheel_mounts(p)
	_add_model(v, p)
	v.set_paint(paint)
	v.finalize()
	return v


static func _wheel_mounts(p: Dictionary) -> PackedVector3Array:
	var x := float(p["track"]) * 0.5
	var z := float(p["wheelbase"]) * 0.5
	return PackedVector3Array([Vector3(-x, 0.0, -z), Vector3(x, 0.0, -z), Vector3(-x, 0.0, z), Vector3(x, 0.0, z)])


static func _add_box_shape(v: Vehicle, center: Vector3, size: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	cs.shape = box
	cs.position = center
	v.add_child(cs)


## The meshes. The model stands on the road; vehicles have their origin at ride height.
## Beyond MID_RANGE (36 m), a single simplified "mid" mesh (still with transparent glass & wheels) replaces
## the 49k-tri body and 4 animated wheels; beyond DETAIL_RANGE (68 m), the light "far" mesh takes over.
static func _add_model(v: Vehicle, p: Dictionary) -> void:
	var model: String = p["model"]
	v.body_mesh = _part(v, "Body", Look.car_mesh(model, "body"))
	v.body_mesh.position.y = -v.ride_height
	v.body_mesh.visibility_range_end = MID_RANGE
	var glass := _part(v.body_mesh, "Glass", Look.car_mesh(model, "glass"))
	glass.visibility_range_end = MID_RANGE
	v.mid_mesh = _part(v, "Mid", mid_mesh(v.preset))
	v.mid_mesh.position.y = -v.ride_height
	v.mid_mesh.visibility_range_begin = MID_RANGE
	v.mid_mesh.visibility_range_end = DETAIL_RANGE
	v.far_mesh = _part(v, "Far", Look.car_mesh(model, "far"))
	v.far_mesh.position.y = -v.ride_height
	v.far_mesh.visibility_range_begin = DETAIL_RANGE
	# The lightest version casts the shadow.
	var shad := Look.car_mesh(model, "tiny" if Look.has_car_mesh(model, "tiny") else "far")
	_part(v.body_mesh, "Shadow", shad).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_part(v, "Ground", _ground_mesh(v.preset))
	for i in Vehicle.WHEELS:
		var axle := Node3D.new()
		axle.name = "Wheel%d" % i
		axle.position = v.wheel_mounts[i] - Vector3(0.0, v.rest_length - _sag(p), 0.0)
		v.add_child(axle)
		v.wheel_nodes.append(axle)
		var rim := _part(axle, "Rim", Look.car_mesh(model, "wheel"))
		rim.rotation.y = 0.0 if i % 2 == 1 else PI      # the model's outer side is +X
		rim.visibility_range_end = MID_RANGE
	v.occupant = _part(v.body_mesh, "Occupant", Look.seated_mesh(randi() % Person.PEOPLE.size()))
	v.occupant.position = p["seat"]
	v.occupant.visible = false
	v.occupant.visibility_range_end = MID_RANGE


static func _part(parent: Node3D, title: String, mesh: Mesh) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = title
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


const LAMP_PARTS: Array[int] = [3, 4, 10, 12, 13]  # HEAD, TAIL, REFLECTOR, AMBER and LAMP in carkit.py
const INSIDE_PARTS: Array[int] = [6, 9]  # CABIN and SEAT


## Precomputes simplified ~17k-tri mid/detail meshes for all unique car models in parallel on worker threads.
static func prepare_details() -> void:
	var todo: Array[String] = []
	for kind: String in KINDS:
		var model: String = preset_of(kind)["model"]
		if not _mid_meshes.has(model) and model not in todo:
			todo.append(model)
	if todo.is_empty():
		return
	# Read mesh arrays on the main thread (renderer buffers must not be read back from workers).
	var inputs: Array = []
	for model in todo:
		inputs.append(_read_model_arrays(model))
	var results: Array = []
	results.resize(todo.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
		var inp: Array = inputs[i]
		results[i] = _build_mid_arrays(inp[1], inp[2], inp[3], inp[6]),
		todo.size(), -1, true, "Car mid LODs")
	WorkerThreadPool.wait_for_group_task_completion(job)
	for i in todo.size():
		_store_model_details(todo[i], inputs[i], results[i])


static func _ensure_model_details(model: String) -> void:
	if _mid_meshes.has(model):
		return
	var inp := _read_model_arrays(model)
	_store_model_details(model, inp, _build_mid_arrays(inp[1], inp[2], inp[3], inp[6]))


static func _read_model_arrays(model: String) -> Array:
	var body := Look.car_mesh(model, "body") as ArrayMesh
	var wheel := Look.car_mesh(model, "wheel") as ArrayMesh
	var glass := Look.car_mesh(model, "glass") as ArrayMesh
	return [model, body.surface_get_arrays(0), wheel.surface_get_arrays(0), glass.surface_get_arrays(0),
		body.surface_get_material(0), glass.surface_get_material(0), preset_of(model)]


static func _store_model_details(model: String, inp: Array, built: Array) -> void:
	var mid := ArrayMesh.new()
	mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[0])
	mid.surface_set_material(0, inp[4])
	mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[1])
	mid.surface_set_material(1, inp[5])
	_mid_meshes[model] = mid
	var det := ArrayMesh.new()
	det.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[0])
	det.surface_set_material(0, inp[4])
	det.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[1])
	det.surface_set_material(1, inp[5])
	_darken_ground(det, model, 0.0)
	_detail_meshes[model] = det


## The coarsest version of a mesh that keeps `target_tris` of them and strays no further than `max_error`.
## Godot halves the triangles again and again, whatever that does to the shape: only its error tells a round arch from
## a dented one (up to 0.17 looks right from 16 m away, at 1.6 a W123 had no face left).
static func _simplify_indices(arrays: Array, target_tris: int, max_error: float) -> PackedInt32Array:
	var orig: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var im := ImporterMesh.new()
	im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	im.generate_lods(60.0, 25.0, [])
	var best := orig
	for k in im.get_surface_lod_count(0):
		var idx := im.get_surface_lod_indices(0, k)
		if idx.size() >= target_tris * 3 and idx.size() < best.size() and im.get_surface_lod_size(0, k) <= max_error:
			best = idx
	return best


## A car is recognised by its lamps, so they are simplified by themselves: in one go with the body, its skin swallowed them.
## So are the emblems (UV.y = 1), which are small pieces that would be dropped. Lettering (UV.y = 2) is left out: from 16 m on
## it is a pixel or two high. What is inside may be coarser.
## Returns the arrays of the body, compacted.
static func _simplify_body(arrays: Array) -> Array:
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var groups: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	var all: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	for k in range(0, all.size(), 3):
		var id := int(uv[all[k]].x + 0.5)
		var badge := int(uv[all[k]].y + 0.5)
		if badge == 2:
			continue
		var g := 3 if badge == 1 else 1 if id in LAMP_PARTS else 2 if id in INSIDE_PARTS else 0
		groups[g].append(all[k])
		groups[g].append(all[k + 1])
		groups[g].append(all[k + 2])
	var limits := [[5000, 0.17], [0, 0.045], [0, 0.4], [0, 0.01]]  # least triangles and greatest error of body, lamps, cabin, emblems
	var out := [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array()]
	for g in 4:
		if groups[g].is_empty():
			continue
		var part := _compact_arrays(arrays, groups[g])  # a group of its own is quicker to simplify
		var alone := []
		alone.resize(Mesh.ARRAY_MAX)
		for a in 5:
			alone[[Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX][a]] = part[a]
		part = _compact_arrays(alone, _simplify_indices(alone, limits[g][0], limits[g][1]))
		var base: int = out[0].size()
		for a in 4:
			out[a].append_array(part[a])
		for i: int in part[4]:
			out[4].append(i + base)
	return out


## Compacts vertex buffers to only vertices referenced by `idx` so simplified meshes use ~70% less VRAM.
static func _compact_arrays(arrays: Array, idx: PackedInt32Array) -> Array:
	var src_v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var src_n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var src_uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var src_c: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var remap := PackedInt32Array()
	remap.resize(src_v.size())
	remap.fill(-1)
	var out_v := PackedVector3Array()
	var out_n := PackedVector3Array()
	var out_uv := PackedVector2Array()
	var out_c := PackedColorArray()
	var out_i := PackedInt32Array()
	out_i.resize(idx.size())
	var next := 0
	for k in idx.size():
		var old := idx[k]
		var m := remap[old]
		if m < 0:
			m = next
			remap[old] = m
			next += 1
			out_v.append(src_v[old])
			out_n.append(src_n[old])
			out_uv.append(src_uv[old])
			out_c.append(src_c[old])
		out_i[k] = m
	return [out_v, out_n, out_uv, out_c, out_i]


## Thread-safe builder for simplified body + 4 wheels + full transparent glass (~17k tris total).
static func _build_mid_arrays(ba: Array, wa: Array, ga: Array, p: Dictionary) -> Array:
	var body_c := _simplify_body(ba)
	var wheel_c := _compact_arrays(wa, _simplify_indices(wa, 420, 0.05))
	var verts: PackedVector3Array = body_c[0]
	var norms: PackedVector3Array = body_c[1]
	var uvs: PackedVector2Array = body_c[2]
	var cols: PackedColorArray = body_c[3]
	var idx: PackedInt32Array = body_c[4]
	var wv: PackedVector3Array = wheel_c[0]
	var wn: PackedVector3Array = wheel_c[1]
	var wuv: PackedVector2Array = wheel_c[2]
	var wc: PackedColorArray = wheel_c[3]
	var wi: PackedInt32Array = wheel_c[4]
	var wn_flip: PackedVector3Array = Transform3D(Basis(Vector3.UP, PI), Vector3.ZERO) * wn
	var half_track := float(p["track"]) * 0.5
	var half_wb := float(p["wheelbase"]) * 0.5
	var wr := float(p["wheel_r"])
	var mounts := [
		[Vector3(-half_track, wr, -half_wb), true],
		[Vector3(half_track, wr, -half_wb), false],
		[Vector3(-half_track, wr, half_wb), true],
		[Vector3(half_track, wr, half_wb), false],
	]
	var idx_pos := idx.size()
	idx.resize(idx_pos + wi.size() * 4)
	for m in mounts:
		var base := verts.size()
		var flip: bool = m[1]
		var xf := Transform3D(Basis(Vector3.UP, PI) if flip else Basis.IDENTITY, m[0] as Vector3)
		verts.append_array(xf * wv)
		norms.append_array(wn_flip if flip else wn)
		uvs.append_array(wuv)
		cols.append_array(wc)
		for k in wi.size():
			idx[idx_pos + k] = wi[k] + base
		idx_pos += wi.size()
	var merged := []
	merged.resize(Mesh.ARRAY_MAX)
	merged[Mesh.ARRAY_VERTEX] = verts
	merged[Mesh.ARRAY_NORMAL] = norms
	merged[Mesh.ARRAY_TEX_UV] = uvs
	merged[Mesh.ARRAY_COLOR] = cols
	merged[Mesh.ARRAY_INDEX] = idx
	var gclean := []
	gclean.resize(Mesh.ARRAY_MAX)
	gclean[Mesh.ARRAY_VERTEX] = ga[Mesh.ARRAY_VERTEX]
	gclean[Mesh.ARRAY_NORMAL] = ga[Mesh.ARRAY_NORMAL]
	gclean[Mesh.ARRAY_INDEX] = ga[Mesh.ARRAY_INDEX]
	return [merged, gclean]


## Mid-detail body + 4 wheels + transparent glass (no under-car quad), for Vehicle nodes between MID_RANGE and DETAIL_RANGE.
static func mid_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	_ensure_model_details(model)
	return _mid_meshes[model]


## Mid-detail body + 4 wheels + transparent glass + under-car patch (road at y = 0), for MultiMesh cars up to DETAIL_RANGE.
static func detail_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	_ensure_model_details(model)
	return _detail_meshes[model]


## Light "far" mesh (road at y = 0, 1 opaque surface, no decal) for cars between DETAIL_RANGE (68 m) and SHADOW_REACH (105 m).
static func far_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	if not _far_meshes.has(model):
		_far_meshes[model] = Look.car_mesh(model, "far") as ArrayMesh
	return _far_meshes[model]


## Ultra-light mesh (road at y = 0) for distant traffic (>105 m) and near shadow proxies: uses "tiny" and no decal.
static func distant_mesh(kind: String) -> ArrayMesh:
	var model: String = preset_of(kind)["model"]
	if not _distant_meshes.has(model):
		var part := "tiny" if Look.has_car_mesh(model, "tiny") else "far"
		_distant_meshes[model] = Look.car_mesh(model, part) as ArrayMesh
	return _distant_meshes[model]


## The dark patch on the road under a car (attached to Vehicle, whose origin sits at ride_height).
static func _ground_mesh(kind: String) -> ArrayMesh:
	if not _ground_meshes.has(kind):
		_ground_meshes[kind] = ArrayMesh.new()
		_darken_ground(_ground_meshes[kind], kind, -ride_height(kind))
	return _ground_meshes[kind]


static func _darken_ground(mesh: ArrayMesh, kind: String, road_y: float) -> void:
	var p := preset_of(kind)
	Look.add_under_car(mesh, Vector2(p["width"], p["length"]) * 0.5, Vector2(p["track"], p["wheelbase"]) * 0.5, road_y)
