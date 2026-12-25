class_name VehicleFactory
extends RefCounted
## Builds Vehicle nodes from presets (tuning, size, collision) and the models of Look.
##
## All cars of a kind share their meshes; the paint color is per instance. Traffic on rails
## uses far_mesh(), a light version of the same car in one piece.

const KINDS := ["rolltop", "fiesta", "gs", "peugeot504", "coupe", "solara", "landau", "taxi",
	"w123", "j7", "renault5", "renault9", "renault11", "saab99", "golf1",
	"laureate", "e21", "targa", "bx", "cinquecento", "v8gt", "hatch205"]
const SHARES := {
	"rolltop": 0.095, "fiesta": 0.055, "gs": 0.06, "peugeot504": 0.076, "coupe": 0.039, "solara": 0.055, "landau": 0.03, "taxi": 0.075,
	"w123": 0.04, "j7": 0.034, "renault5": 0.064, "renault9": 0.047, "renault11": 0.039, "saab99": 0.021, "golf1": 0.04,
	"laureate": 0.055, "e21": 0.042, "targa": 0.005, "bx": 0.041, "cinquecento": 0.035, "v8gt": 0.002, "hatch205": 0.05,
}
const STATIC_SAG := 0.09        ## Suspension compression at rest (m), unless the preset has its own "sag".

## "idle" to "gears": see Drivetrain. "loops": the engine speeds of its sounds, as in tools/audio/engines.py.
const PRESETS := {
	# Five-door Lauréate TL. The older three-door remains in traffic.
	"laureate": {
		"model": "laureate", "seat": Vector3(-0.311, 0.468, 0.095), "lamps": 0.533,
		"length": 3.54, "body_z": 0.03, "width": 1.525, "body_h": 0.67, "clearance": 0.2,
		"cabin_front": -0.371, "cabin_rear": 1.36, "cabin_h": 0.53,
		"wheelbase": 2.419, "track": 1.283, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 790.0, "engine": 4690.0, "top": 39.2,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Two-door 320, with a straight six and rear-wheel drive.
	"e21": {
		"model": "e21", "seat": Vector3(-0.339, 0.438, 0.133), "lamps": 0.573,
		"length": 4.355, "body_z": 0.171, "width": 1.61, "body_h": 0.715, "clearance": 0.194,
		"cabin_front": -0.5, "cabin_rear": 1.31, "cabin_h": 0.471,
		"wheelbase": 2.563, "track": 1.394, "wheel_r": 0.295,
		"rest": 0.311, "sag": 0.086, "com_h": 0.335, "mass": 1100.0, "engine": 7650.0, "top": 50.3,
		"grip_f": 1.34, "grip_r": 1.29, "steer": 35.0, "drive": "rwd",
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 24.0, 35.5, 48.0, 57.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Short-wheelbase, mid-engined GTS with a high-revving V8.
	"targa": {
		"model": "targa", "seat": Vector3(-0.351, 0.318, 0.08), "lamps": 0.573,
		"length": 4.259, "body_z": -0.079, "width": 1.72, "body_h": 0.655, "clearance": 0.14,
		"cabin_front": -0.61, "cabin_rear": 0.62, "cabin_h": 0.39,
		"wheelbase": 2.34, "track": 1.46, "wheel_r": 0.316,
		"rest": 0.267, "sag": 0.064, "com_h": 0.278, "mass": 1380.0, "engine": 11750.0, "top": 69.5,
		"grip_f": 1.43, "grip_r": 1.45, "steer": 32.0, "drive": "rwd",
		"idle": 950.0, "redline": 7700.0, "gears": [19.5, 31.0, 43.0, 57.0, 73.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Early BX with long travel and self-levelling suspension.
	"bx": {
		"model": "bx", "seat": Vector3(-0.346, 0.438, 0.081), "lamps": 0.543,
		"length": 4.23, "body_z": -0.0345, "width": 1.66, "body_h": 0.678, "clearance": 0.182,
		"cabin_front": -0.596, "cabin_rear": 1.531, "cabin_h": 0.505,
		"wheelbase": 2.655, "track": 1.382, "wheel_r": 0.293,
		"rest": 0.355, "sag": 0.13, "level": 0.28, "com_h": 0.34, "mass": 910.0, "engine": 5480.0, "top": 44.5,
		"grip_f": 1.3, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 39.0, 49.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Rear-engined 500 L. Short gearing and narrow tyres.
	"cinquecento": {
		"model": "cinquecento", "seat": Vector3(-0.263, 0.415, 0.04), "lamps": 0.47,
		"length": 3.025, "body_z": 0.0585, "width": 1.32, "body_h": 0.657, "clearance": 0.163,
		"cabin_front": -0.39, "cabin_rear": 1.05, "cabin_h": 0.505,
		"wheelbase": 1.84, "track": 1.128, "wheel_r": 0.253,
		"rest": 0.296, "sag": 0.092, "com_h": 0.268, "mass": 530.0, "engine": 2950.0, "top": 37.5,
		"grip_f": 1.19, "grip_r": 1.22, "steer": 37.0, "drive": "rwd",
		"idle": 850.0, "redline": 5600.0, "gears": [8.0, 14.0, 23.0, 39.0],
		"sound": "rolltop", "loops": [850, 1800, 3300, 5400],
	},
	# A front-engined British grand tourer with a 5.3-litre V8.
	"v8gt": {
		"model": "v8gt", "seat": Vector3(-0.374, 0.438, 0.196), "lamps": 0.69,
		"length": 4.586, "body_z": 0.11, "width": 1.829, "body_h": 0.711, "clearance": 0.171,
		"cabin_front": -0.42, "cabin_rear": 1.39, "cabin_h": 0.439,
		"wheelbase": 2.61, "track": 1.52, "wheel_r": 0.342,
		"rest": 0.29, "sag": 0.08, "com_h": 0.336, "mass": 1727.0, "engine": 15100.0, "top": 74.0,
		"grip_f": 1.36, "grip_r": 1.35, "steer": 33.0, "drive": "rwd",
		"idle": 750.0, "redline": 6200.0, "gears": [21.0, 34.0, 48.0, 62.0, 78.0],
		"sound": "landau", "loops": [650, 1300, 2300, 3900],
	},
	# First-series five-door 205 GL.
	"hatch205": {
		"model": "hatch205", "seat": Vector3(-0.321, 0.447, 0.085), "lamps": 0.542,
		"length": 3.705, "body_z": -0.0375, "width": 1.562, "body_h": 0.673, "clearance": 0.178,
		"cabin_front": -0.425, "cabin_rear": 1.375, "cabin_h": 0.525,
		"wheelbase": 2.42, "track": 1.325, "wheel_r": 0.281,
		"rest": 0.314, "sag": 0.095, "com_h": 0.312, "mass": 805.0, "engine": 4890.0, "top": 41.7,
		"grip_f": 1.32, "grip_r": 1.29, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 29.5, 44.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Mercedes-Benz W123 230 E
	"w123": {
		"model": "w123", "seat": Vector3(-0.361, 0.495, 0.068), "lamps": 0.53,
		"length": 4.725, "body_z": 0.122, "width": 1.786, "body_h": 0.756, "clearance": 0.2,
		"cabin_front": -0.630, "cabin_rear": 1.426, "cabin_h": 0.482,
		"wheelbase": 2.795, "track": 1.446, "wheel_r": 0.321,
		"rest": 0.340, "sag": 0.115, "com_h": 0.39, "mass": 1360.0, "engine": 9150.0, "top": 49.5,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 36.0, "drive": "rwd",
		"idle": 850.0, "redline": 6100.0, "gears": [14.0, 25.0, 37.0, 53.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Peugeot J7 panel van
	"j7": {
		"model": "j7", "seat": Vector3(-0.507, 1.012, -1.198), "lamps": 0.718,
		"length": 4.74, "body_z": 0.11, "width": 2, "body_h": 1.090, "clearance": 0.2,
		"cabin_front": -2.030, "cabin_rear": 2.310, "cabin_h": 1.060,
		"wheelbase": 2.5, "track": 1.6, "wheel_r": 0.348,
		"rest": 0.346, "sag": 0.121, "com_h": 0.47, "mass": 1670.0, "engine": 10400.0, "top": 36.0,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 33.0, "drive": "fwd",
		"idle": 850.0, "redline": 5400.0, "gears": [9.0, 17.0, 25.0, 38.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Renault 5 TL
	"renault5": {
		"model": "renault5", "seat": Vector3(-0.311, 0.468, 0.095), "lamps": 0.533,
		"length": 3.54, "body_z": 0.03, "width": 1.525, "body_h": 0.67, "clearance": 0.2,
		"cabin_front": -0.371, "cabin_rear": 1.36, "cabin_h": 0.53,
		"wheelbase": 2.419, "track": 1.283, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 765.0, "engine": 4590.0, "top": 39.2,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Renault 9 GTL
	"renault9": {
		"model": "renault9", "seat": Vector3(-0.339, 0.469, 0.084), "lamps": 0.56,
		"length": 4.063, "body_z": 0.089, "width": 1.65, "body_h": 0.708, "clearance": 0.2,
		"cabin_front": -0.508, "cabin_rear": 1.244, "cabin_h": 0.497,
		"wheelbase": 2.477, "track": 1.368, "wheel_r": 0.29,
		"rest": 0.326, "sag": 0.101, "com_h": 0.34, "mass": 875.0, "engine": 5330.0, "top": 43.8,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 28.0, 38.0, 49.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Renault 11 GTL
	"renault11": {
		"model": "renault11", "seat": Vector3(-0.339, 0.469, 0.084), "lamps": 0.57,
		"length": 3.973, "body_z": 0.044, "width": 1.66, "body_h": 0.708, "clearance": 0.2,
		"cabin_front": -0.508, "cabin_rear": 1.497, "cabin_h": 0.492,
		"wheelbase": 2.483, "track": 1.368, "wheel_r": 0.29,
		"rest": 0.323, "sag": 0.098, "com_h": 0.336, "mass": 915.0, "engine": 5710.0, "top": 44.4,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 29.0, 39.0, 50.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Saab 99 GL
	"saab99": {
		"model": "saab99", "seat": Vector3(-0.35, 0.47, 0.124), "lamps": 0.58,
		"length": 4.53, "body_z": 0.106, "width": 1.69, "body_h": 0.731, "clearance": 0.2,
		"cabin_front": -0.507, "cabin_rear": 1.290, "cabin_h": 0.499,
		"wheelbase": 2.473, "track": 1.397, "wheel_r": 0.312,
		"rest": 0.330, "sag": 0.105, "com_h": 0.35, "mass": 1120.0, "engine": 7240.0, "top": 46.6,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [13.0, 23.0, 34.0, 51.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Volkswagen Golf Mk I CL
	"golf1": {
		"model": "golf1", "seat": Vector3(-0.328, 0.458, 0.079), "lamps": 0.548,
		"length": 3.705, "body_z": 0.022, "width": 1.61, "body_h": 0.671, "clearance": 0.2,
		"cabin_front": -0.434, "cabin_rear": 1.502, "cabin_h": 0.539,
		"wheelbase": 2.4, "track": 1.368, "wheel_r": 0.285,
		"rest": 0.318, "sag": 0.093, "com_h": 0.316, "mass": 810.0, "engine": 5150.0, "top": 42.5,
		"grip_f": 1.31, "grip_r": 1.28, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 46.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# A small, simple French four-door of the 1970s: slow, narrow and very softly sprung, so it leans in corners.
	"rolltop": {
		"model": "rolltop", "seat": Vector3(-0.315, 0.56, 0.12), "lamps": 0.425,
		"length": 3.84, "width": 1.48, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.3, "cabin_rear": 1.45, "cabin_h": 0.6, "wheelbase": 2.4, "track": 1.26, "wheel_r": 0.295,
		"rest": 0.36, "sag": 0.14, "level": 0.15, "com_h": 0.36, "mass": 610.0, "engine": 3700.0, "top": 40.0,
		"grip_f": 1.2, "grip_r": 1.2, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 5900.0, "gears": [8.5, 17.0, 26.0, 42.0], "loops": [850, 1800, 3300, 5400],
	},
	# European Mk1 Fiesta 1.1 L, a light three-door with short gearing.
	"fiesta": {
		"model": "fiesta", "seat": Vector3(-0.322, 0.431, 0.078), "lamps": 0.566,
		"length": 3.565, "body_z": 0.0465, "width": 1.567, "body_h": 0.663, "clearance": 0.187,
		"cabin_front": -0.43, "cabin_rear": 1.39, "cabin_h": 0.51, "wheelbase": 2.286, "track": 1.322, "wheel_r": 0.268,
		"rest": 0.31, "sag": 0.098, "com_h": 0.319, "mass": 725.0, "engine": 4430.0, "top": 39.72,
		"grip_f": 1.29, "grip_r": 1.28, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6200.0, "gears": [10.8, 18.8, 28.0, 42.5],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Citroen GS 1220 Club. Long, soft suspension travel with roll control.
	"gs": {
		"model": "gs", "seat": Vector3(-0.332, 0.425, 0.09), "lamps": 0.535,
		"length": 4.12, "width": 1.608, "body_h": 0.7, "clearance": 0.184,
		"cabin_front": -0.5, "cabin_rear": 1.39, "cabin_h": 0.465, "wheelbase": 2.55, "track": 1.354, "wheel_r": 0.306,
		"rest": 0.36, "sag": 0.135, "level": 0.24, "com_h": 0.34, "mass": 855.0, "engine": 5010.0, "top": 42.5,
		"grip_f": 1.26, "grip_r": 1.24, "steer": 35.0, "drive": "fwd",
		"idle": 850.0, "redline": 6800.0, "gears": [11.5, 20.5, 31.0, 46.5],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# Peugeot 504 GL 2.0. The boot extends 37 cm farther past its axle than the nose.
	"peugeot504": {
		"model": "peugeot504", "seat": Vector3(-0.351, 0.46, 0.12), "lamps": 0.57,
		"length": 4.49, "body_z": 0.185, "width": 1.69, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.56, "cabin_rear": 1.48, "cabin_h": 0.50, "wheelbase": 2.74, "track": 1.404, "wheel_r": 0.316,
		"rest": 0.34, "sag": 0.115, "level": 0.43, "com_h": 0.38, "mass": 1230.0, "engine": 7350.0, "top": 45.56,
		"grip_f": 1.31, "grip_r": 1.27, "steer": 36.0, "drive": "rwd",
		"idle": 850.0, "redline": 6100.0, "gears": [12.5, 22.0, 33.5, 48.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# A French sports coupe of the early 1970s: light, low and front-wheel driven.
	"coupe": {
		"model": "coupe", "seat": Vector3(-0.345, 0.42, 0.21), "lamps": 0.51,
		"length": 4.26, "width": 1.64, "body_h": 0.63, "clearance": 0.2,
		"cabin_front": -0.55, "cabin_rear": 1.5, "cabin_h": 0.47, "wheelbase": 2.44, "track": 1.38, "wheel_r": 0.293,
		"rest": 0.3, "com_h": 0.33, "mass": 1055.0, "engine": 7600.0, "top": 50.0,
		"grip_f": 1.4, "grip_r": 1.35, "steer": 36.0, "drive": "fwd",
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 22.5, 32.0, 43.0, 55.0], "loops": [850, 1900, 3500, 5700],
	},
	# 1983 Talbot Solara 1.6 GLS. Uses the coupe's four-cylinder samples.
	"solara": {
		"model": "solara", "seat": Vector3(-0.35, 0.46, 0.12), "lamps": 0.545,
		"length": 4.393, "width": 1.68, "body_h": 0.7, "clearance": 0.2,
		"cabin_front": -0.57, "cabin_rear": 1.28, "cabin_h": 0.49, "wheelbase": 2.604, "track": 1.412, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.105, "com_h": 0.365, "mass": 1060.0, "engine": 6950.0, "top": 46.94,
		"grip_f": 1.31, "grip_r": 1.29, "steer": 34.0, "drive": "fwd",
		"idle": 850.0, "redline": 6100.0, "gears": [12.0, 21.0, 30.0, 41.0, 54.0],
		"sound": "coupe", "loops": [850, 1900, 3500, 5700],
	},
	# An American luxury four-door of the early 1980s: long, heavy and soft. In yellow it is the taxi.
	"landau": {
		"model": "landau", "seat": Vector3(-0.38, 0.53, 0.17), "lamps": 0.6,
		"length": 5.56, "width": 1.96, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.6, "cabin_rear": 1.6, "cabin_h": 0.46, "wheelbase": 2.98, "track": 1.57, "wheel_r": 0.34,
		"rest": 0.3, "com_h": 0.42, "mass": 1830.0, "engine": 10800.0, "top": 47.0,
		"grip_f": 1.3, "grip_r": 1.27, "steer": 38.0, "drive": "rwd",
		"idle": 650.0, "redline": 4600.0, "gears": [17.0, 29.0, 45.0, 66.0], "loops": [650, 1300, 2300, 3900],
	},
}

const ROLLTOP_COLORS := [
	Color(0.80, 0.76, 0.62), Color(0.80, 0.76, 0.62), Color(0.64, 0.67, 0.65), Color(0.58, 0.69, 0.60),
	Color(0.45, 0.59, 0.69), Color(0.70, 0.07, 0.05), Color(0.87, 0.72, 0.15), Color(0.80, 0.35, 0.07),
	Color(0.14, 0.33, 0.45), Color(0.40, 0.08, 0.10), Color(0.68, 0.59, 0.45),
]
const FIESTA_COLORS := [
	Color("e44832"), Color("e9ddba"), Color("e8e8de"), Color("259693"),
	Color("acb2b6"), Color("812933"), Color("efa028"),
]
const GS_COLORS := [
	Color(0.55, 0.77, 0.64), Color(0.17, 0.62, 0.71), Color(0.79, 0.71, 0.55),
	Color(0.84, 0.82, 0.75), Color(0.68, 0.22, 0.08), Color(0.34, 0.45, 0.56),
]
const PEUGEOT504_COLORS := [
	Color("e8e4d3"), Color("c4b99f"), Color("abbdca"), Color("bfc2c8"),
	Color("773431"), Color("284258"), Color("617061"),
]
const SOLARA_COLORS := [
	Color(0.33, 0.52, 0.65), Color(0.85, 0.84, 0.78), Color(0.67, 0.54, 0.34),
	Color(0.39, 0.43, 0.26), Color(0.51, 0.09, 0.10), Color(0.76, 0.77, 0.54),
]
const COUPE_COLORS := [
	Color(0.85, 0.64, 0.01), Color(0.82, 0.29, 0.03), Color(0.60, 0.05, 0.04), Color(0.82, 0.80, 0.72),
	Color(0.30, 0.42, 0.54), Color(0.09, 0.19, 0.40), Color(0.20, 0.32, 0.12), Color(0.36, 0.19, 0.09),
	Color(0.62, 0.50, 0.32), Color(0.46, 0.56, 0.08),
]
## The first one, a dark red, is the most common.
const LANDAU_COLORS := [
	Color(0.27, 0.015, 0.075), Color(0.27, 0.015, 0.075), Color(0.04, 0.04, 0.045), Color(0.80, 0.79, 0.74),
	Color(0.06, 0.09, 0.20), Color(0.42, 0.52, 0.60), Color(0.50, 0.51, 0.52), Color(0.56, 0.48, 0.37),
	Color(0.24, 0.13, 0.09), Color(0.10, 0.17, 0.13),
]
const TAXI_COLOR := Color(0.90, 0.65, 0.02)

const PALETTES := {
	"laureate": [Color("e6e7e1"), Color("cdb79b"), Color("a1372c"), Color("b0b9bd"), Color("496993")],
	"e21": [Color("6992aa"), Color("bcbcb1"), Color("993f2d"), Color("3c4651"), Color("ece4d1")],
	"targa": [Color("de1111"), Color("b7bdc2"), Color("272729"), Color("eab038"), Color("dedfdb")],
	"bx": [Color("dacf25"), Color("ac302c"), Color("c7c9c8"), Color("ede8d6"), Color("347340"), Color("45515c")],
	"cinquecento": [Color("e6b745"), Color("c65536"), Color("c0d5be"), Color("efebd8"), Color("90b4c6")],
	"v8gt": [Color("273f60"), Color("868786"), Color("252526"), Color("9fb9bd"), Color("27554f")],
	"hatch205": [Color("edead9"), Color("99b1bc"), Color("c74631"), Color("babbbf"), Color("716359")],
	"w123": [Color("d5b886"), Color("71899a"), Color("e0dbbd"), Color("334339"), Color("742d29"), Color("28272b")],
	"j7": [Color("eee2c3"), Color("b03222"), Color("437b67"), Color("dad9cf"), Color("46739c")],
	"renault5": [Color("75bd8c"), Color("df7756"), Color("e6e6db"), Color("345978"), Color("f3d87c"), Color("c74128")],
	"renault9": [Color("95afc0"), Color("cebb99"), Color("f1e5d6"), Color("872b2e"), Color("365c80")],
	"renault11": [Color("446b9d"), Color("7e2032"), Color("c4c6c8"), Color("eee4d7"), Color("3e4448")],
	"saab99": [Color("cc5426"), Color("a3c3cf"), Color("882932"), Color("e6d9bb"), Color("466540")],
	"golf1": [Color("d9dacf"), Color("b7bec6"), Color("a42f24"), Color("3c5a75"), Color("446947"), Color("d9a227")],
	"rolltop": ROLLTOP_COLORS, "fiesta": FIESTA_COLORS, "gs": GS_COLORS, "peugeot504": PEUGEOT504_COLORS,
	"coupe": COUPE_COLORS, "solara": SOLARA_COLORS, "landau": LANDAU_COLORS, "taxi": [TAXI_COLOR],
}

static var _far_meshes := {}
static var _distant_meshes := {}
static var _ground_meshes := {}
static var _physics_material: PhysicsMaterial


static func random_kind(rg: RandomNumberGenerator) -> String:
	var r := rg.randf()
	for kind: String in KINDS:
		r -= SHARES[kind]
		if r < 0.0:
			return kind
	return KINDS[0]


static func random_color(kind: String, rg: RandomNumberGenerator) -> Color:
	if kind == "taxi":
		return TAXI_COLOR
	var colors: Array = PALETTES[kind]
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
## Beyond 36 m, a single light "far" mesh replaces the high-detail body, glass, and 4 separate wheels.
static func _add_model(v: Vehicle, p: Dictionary) -> void:
	var model: String = p["model"]
	const DETAIL_RANGE := 36.0
	v.body_mesh = _part(v, "Body", Look.car_mesh(model, "body"))
	v.body_mesh.position.y = -v.ride_height
	v.body_mesh.visibility_range_end = DETAIL_RANGE
	var glass := _part(v.body_mesh, "Glass", Look.car_mesh(model, "glass"))
	glass.visibility_range_end = DETAIL_RANGE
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
		rim.visibility_range_end = DETAIL_RANGE
	v.occupant = _part(v.body_mesh, "Occupant", Look.seated_mesh(randi() % Person.PEOPLE.size()))
	v.occupant.position = p["seat"]
	v.occupant.visible = false
	v.occupant.visibility_range_end = DETAIL_RANGE


static func _part(parent: Node3D, title: String, mesh: Mesh) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = title
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


## Body and wheels in one mesh, for traffic drawn as MultiMesh instances.
static func far_mesh(kind: String) -> ArrayMesh:
	if not _far_meshes.has(kind):
		_far_meshes[kind] = Look.lifted(Look.car_mesh(preset_of(kind)["model"], "far"), -ride_height(kind))
		_darken_ground(_far_meshes[kind], kind)
	return _far_meshes[kind]


## Ultra-light mesh for distant traffic (>105 m): uses "tiny" if available and skips the transparent under-car quad.
static func distant_mesh(kind: String) -> ArrayMesh:
	if not _distant_meshes.has(kind):
		var model: String = preset_of(kind)["model"]
		var part := "tiny" if Look.has_car_mesh(model, "tiny") else "far"
		_distant_meshes[kind] = Look.lifted(Look.car_mesh(model, part), -ride_height(kind))
	return _distant_meshes[kind]


## The dark patch on the road under a car.
static func _ground_mesh(kind: String) -> ArrayMesh:
	if not _ground_meshes.has(kind):
		_ground_meshes[kind] = ArrayMesh.new()
		_darken_ground(_ground_meshes[kind], kind)
	return _ground_meshes[kind]


static func _darken_ground(mesh: ArrayMesh, kind: String) -> void:
	var p := preset_of(kind)
	Look.add_under_car(mesh, Vector2(p["width"], p["length"]) * 0.5, Vector2(p["track"], p["wheelbase"]) * 0.5, -ride_height(kind))
