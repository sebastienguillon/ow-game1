class_name VehicleFactory
extends RefCounted
## Builds Vehicle nodes from presets (tuning, size, collision) and the models of Look.
##
## All cars of a kind share their meshes; the paint color is per instance. Traffic on rails
## uses far_mesh(), a light version of the same car in one piece.

const KINDS := ["rolltop", "fiesta", "escort", "gs", "peugeot504", "coupe", "solara", "landau",
	"w123", "j7", "renault5", "renault9", "renault11", "saab99", "golf1",
	"laureate", "e21", "targa", "targa_open", "bx", "cinquecento", "v8gt", "hatch205", "renault4", "renault4_f4", "renault4_ptt",
	"renault12", "renault12_police", "peugeot305", "peugeot505", "cx", "sc10", "peugeot504_taxi", "peugeot505_taxi", "w123_taxi", "talbot1510_taxi",
	"alfasud", "typeh", "porsche911", "porsche911_open", "pr180", "w115", "beetle", "volvo245", "audi80", "estafette", "corniche", "trafic", "ritmo", "j9",
	"sg2", "trafic_sos", "renault14", "renault16", "simca1301", "taunus", "simca1100", "talbot1308", "talbot1510", "horizon", "samba", "visa", "peugeot104", "supercinq", "mini", "ami8", "jn90", "manta", "mantab", "countach", "renault20", "renault30", "renault25", "espace", "rancho", "w116", "mulsanne", "f275", "testarossa", "camargue", "berliet770", "mustang_marginal", "panda", "delta", "rangerover", "a310", "xj6", "xj12", "a112"]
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
	"escort": "Ford Escort 1.3 GL",
	"gs": "Citroën GS 1220 Club",
	"peugeot504": "Peugeot 504 GL",
	"coupe": "Renault 17 TS",
	"solara": "Talbot Solara 1.6 GLS",
	"landau": "Lincoln Town Car",
	"laureate": "Renault 5 Lauréate TL",
	"e21": "BMW 320",
	"targa": "Ferrari 308 GTS Quattrovalvole",
	"targa_open": "Ferrari 308 GTS Quattrovalvole",
	"bx": "Citroën BX 14 RE",
	"cinquecento": "Fiat 500 L",
	"v8gt": "Aston Martin V8 Vantage",
	"hatch205": "Peugeot 205 GL",
	"renault4": "Renault 4 GTL",
	"renault4_f4": "Renault 4 F4",
	"renault4_ptt": "Renault 4 F4 PTT",
	"renault12": "Renault 12 TL",
	"renault12_police": "Renault 12 Break Police",
	"peugeot305": "Peugeot 305 GL",
	"peugeot505": "Peugeot 505 GR",
	"cx": "Citroën CX 2400 Pallas",
	"sc10": "SAVIEM SC 10",
	"peugeot504_taxi": "Peugeot 504 GLD Taxi",
	"peugeot505_taxi": "Peugeot 505 GRD Taxi",
	"w123_taxi": "Mercedes-Benz 240 D Taxi",
	"alfasud": "Alfa Romeo Alfasud Super 1.3",
	"typeh": "Citroën Type H",
	"porsche911": "Porsche 911 SC Targa",
	"porsche911_open": "Porsche 911 SC Targa",
	"pr180": "Renault PR 180",
	"w115": "Mercedes-Benz 220 D",
	"beetle": "Volkswagen Coccinelle 1300",
	"volvo245": "Volvo 245 DL",
	"audi80": "Audi 80 GL",
	"estafette": "Renault Estafette 800",
	"corniche": "Rolls-Royce Corniche",
	"camargue": "Rolls-Royce Camargue",
	"trafic": "Renault Trafic T1000",
	"ritmo": "Fiat Ritmo Abarth 130 TC",
	"j9": "Peugeot J9",
	"sg2": "Saviem SG2",
	"trafic_sos": "Renault Trafic SOS Dépannage",
	"simca1100": "Simca 1100 GLS",
	"rancho": "Talbot-Matra Rancho",
	"w116": "Mercedes-Benz 450 SEL 6.9",
	"mulsanne": "Bentley Mulsanne",
	"f275": "Ferrari 275 GTB",
	"talbot1308": "Talbot 1308 GT",
	"talbot1510": "Talbot 1510 GLS",
	"talbot1510_taxi": "Talbot 1510 GL Taxi",
	"horizon": "Talbot Horizon GL",
	"renault14": "Renault 14 TL",
	"renault16": "Renault 16 TL",
	"simca1301": "Simca 1301 GL",
	"taunus": "Ford Taunus 1.6 GL",
	"samba": "Talbot Samba GLS",
	"visa": "Citroën Visa Club",
	"peugeot104": "Peugeot 104 ZS",
	"supercinq": "Renault Supercinq GTL",
	"mini": "Mini 1000",
	"ami8": "Citroën Ami 8",
	"jn90": "Renault JN 90 FPTL",
	"berliet770": "Berliet 770 KB EPA",
	"manta": "Opel Manta A GT/E",
	"mantab": "Opel Manta B Berlinetta",
	"countach": "Lamborghini Countach 5000 S",
	"testarossa": "Ferrari Testarossa",
	"renault20": "Renault 20 TS",
	"renault30": "Renault 30 TX",
	"renault25": "Renault 25 V6 Injection",
	"espace": "Renault Espace 2000 TSE",
	"mustang_marginal": "Ford Mustang 289 (Le Marginal)",
	"panda": "Fiat Panda 45",
	"delta": "Lancia Delta 1300 LX",
	"rangerover": "Range Rover",
	"a310": "Alpine A310 V6",
	"xj6": "Jaguar XJ6 4.2",
	"xj12": "Jaguar XJ12 Sovereign H.E.",
	"a112": "Autobianchi A112 Junior",
}
const MID_RANGE := 36.0         ## Physics Vehicle switches from full body+wheels to mid mesh here (m).
const DETAIL_RANGE := 68.0      ## Distance up to which cars keep high-detail body, wheels, and transparent glass (m).
const LOWEST := 0.24            ## No car's underside hits anything lower than this (m).
const RAISED_ENDS := 0.16       ## How far it rises from the axles to the nose and the tail (m).
const STATIC_SAG := 0.09        ## Suspension compression at rest (m), unless the preset has its own "sag".

## How a car drives (tests/handling.gd puts them all side by side):
## "engine", "power", "top": pull from a standstill (N), what the engine can do (W), top speed (m/s). "drive": the axle that pulls ("fwd", "rwd", or "awd" for both).
## "front": share of the weight on the front axle. "grip_f", "grip_r": of the tires. "slip": how far they turn before they hold best (rad): 0.08 sharp, 0.16 vague.
## "hold": share of the grip left in a slide. "traction": share of it that the engine may take: from 0.85 up the gas swings the tail out.
## "handbrake": share of it left at the rear with the handbrake on. "swing": how unwilling the car is to turn, 1 for the usual spread of its weight.
## "steer", "wheel": lock (degrees) and how fast the wheels get there (rad/s). "brake": the hardest braking (m/s²), below 9.8 x grip or the wheels lock.
## "level": 1 = no body roll. "sag", "damp": softness of the springs (m) and how soon they stop bouncing (0.24 floats, 0.58 is firm).
## "sliding_doors" (optional): on which sides (-1 left, 1 right) the front door slides back instead of turning on hinges.
## "scissor_doors" (optional): true if the doors lift, turning about their upper front corner.
## "lining" (optional): the material of the doors' inner side, a number from car.gdshaderinc, if it isn't dark.
## "recline" (optional): how far the driver lies back (rad), in a car too low to sit upright. The backrest of the model must lean as far (`lean` of `cockpit`).
## "stray" (optional): how far the body of the version for 16 to 68 m may stray from the real one, if not as far as the others (see _simplify_body). Less for thin panels close to each other, more for a car whose pictures look right in spite of it (the CX: 0.181).
## "livery" (optional): a picture in assets/vehicles that lies on the paint (car.gdshader).
## "idle" to "gears" and "gas" (optional): see Drivetrain. "loops": the engine speeds of its sounds, as in tools/audio/engines.py.
const PRESETS := {
	# Five-door Lauréate TL, sold beside the first Supercinqs. The older three-door remains in traffic.
	"laureate": {
		"model": "laureate", "seat": Vector3(-0.311, 0.468, 0.15), "lamps": 0.495,
		"length": 3.49, "body_z": 0.03, "width": 1.525, "body_h": 0.67, "clearance": 0.2,
		"cabin_front": -0.5, "cabin_rear": 1.45, "cabin_h": 0.53,
		"wheelbase": 2.419, "track": 1.267, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 790.0, "engine": 4230.0, "power": 49000.0, "top": 38.1,
		"front": 0.6, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.125, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.5, "level": 0.42, "damp": 0.4, "brake": 9.3, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.02, "tone": 5000.0,
	},
	# Two-door 320, with a straight six and rear-wheel drive.
	"e21": {
		"model": "e21", "seat": Vector3(-0.339, 0.438, 0.133), "lamps": 0.549,
		"length": 4.372, "body_z": 0.151, "width": 1.61, "body_h": 0.715, "clearance": 0.194,
		"cabin_front": -0.55, "cabin_rear": 1.36, "cabin_h": 0.485,
		"wheelbase": 2.563, "track": 1.404, "wheel_r": 0.287,
		"rest": 0.311, "sag": 0.086, "com_h": 0.335, "mass": 1100.0, "engine": 4780.0, "power": 103400.0, "top": 50.3,
		"front": 0.55, "grip_f": 1.22, "grip_r": 1.17, "slip": 0.1, "hold": 0.9, "traction": 0.85, "handbrake": 0.45, "drive": "rwd",
		"steer": 35.0, "wheel": 2.8, "level": 0.66, "damp": 0.5, "brake": 10.5, "swing": 1.0,
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 24.0, 35.5, 48.0, 57.0],
		"sound": "inline6", "loops": [800, 1550, 2700, 4300, 6100],
		"horn": "german", "door": "german", "starter": "six", "pitch": 1.0, "tone": 6200.0, "crackle": 0.40,
	},
	# Short-wheelbase, mid-engined GTS with a high-revving V8.
	"targa": {
		"model": "targa", "seat": Vector3(-0.351, 0.252, 0.08), "lamps": 0.56,
		"length": 4.241, "body_z": -0.075, "width": 1.72, "body_h": 0.66, "clearance": 0.11,
		"cabin_front": -0.5, "cabin_rear": 0.85, "cabin_h": 0.36,
		"wheelbase": 2.34, "track": 1.46, "wheel_r": 0.316,
		"rest": 0.267, "sag": 0.064, "com_h": 0.278, "mass": 1380.0, "engine": 9420.0, "power": 135200.0, "top": 70.0,
		"front": 0.43, "grip_f": 1.48, "grip_r": 1.45, "slip": 0.08, "hold": 0.86, "traction": 0.85, "handbrake": 0.5, "drive": "rwd",
		"steer": 32.0, "wheel": 3.6, "level": 0.86, "damp": 0.58, "brake": 13.0, "swing": 0.82,
		"idle": 950.0, "redline": 7700.0, "gears": [19.5, 31.0, 43.0, 57.0, 73.0],
		"sound": "flatv8", "loops": [1000, 1800, 2900, 4500, 7000],
		"horn": "italian", "door": "landau", "starter": "exotic", "gas": 0.8, "pitch": 1.0, "tone": 5600.0, "crackle": 0.90,
	},
	# The same car with its roof taken off.
	"targa_open": {
		"model": "targa_open", "seat": Vector3(-0.351, 0.252, 0.08), "lamps": 0.56,
		"length": 4.241, "body_z": -0.075, "width": 1.72, "body_h": 0.66, "clearance": 0.11,
		"cabin_front": -0.5, "cabin_rear": 0.85, "cabin_h": 0.36,
		"wheelbase": 2.34, "track": 1.46, "wheel_r": 0.316,
		"rest": 0.267, "sag": 0.064, "com_h": 0.278, "mass": 1380.0, "engine": 9420.0, "power": 135200.0, "top": 70.0,
		"front": 0.43, "grip_f": 1.48, "grip_r": 1.45, "slip": 0.08, "hold": 0.86, "traction": 0.85, "handbrake": 0.5, "drive": "rwd",
		"steer": 32.0, "wheel": 3.6, "level": 0.86, "damp": 0.58, "brake": 13.0, "swing": 0.82,
		"idle": 950.0, "redline": 7700.0, "gears": [19.5, 31.0, 43.0, 57.0, 73.0],
		"sound": "flatv8", "loops": [1000, 1800, 2900, 4500, 7000],
		"horn": "italian", "door": "landau", "starter": "exotic", "gas": 0.8, "pitch": 1.0, "tone": 5600.0, "crackle": 0.90,
	},
	# The tall five-door 4 GTL: long, soft springs, a narrow track and only 34 hp.
	"renault4": {
		"model": "renault4", "seat": Vector3(-0.3, 0.505, 0.17), "lamps": 0.413,
		"length": 3.6, "body_z": 0.085, "width": 1.492, "body_h": 0.735, "clearance": 0.215,
		"cabin_front": -0.4, "cabin_rear": 1.56, "cabin_h": 0.565,
		"wheelbase": 2.425, "track": 1.262, "wheel_r": 0.27,
		"rest": 0.355, "sag": 0.135, "com_h": 0.35, "mass": 720.0, "engine": 3460.0, "power": 41800.0, "top": 33.9,
		"front": 0.57, "grip_f": 1.06, "grip_r": 1.03, "slip": 0.15, "hold": 0.95, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.1, "level": 0.18, "damp": 0.34, "brake": 8.4, "swing": 1.0,
		"idle": 750.0, "redline": 5300.0, "gears": [9.0, 17.0, 26.5, 41.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 0.95, "tone": 4700.0,
	},
	# Its van: the same car as far as the doors, then a wider box with a raised roof (`box_*`). Firmer springs, slower.
	"renault4_f4": {
		"model": "renault4_f4", "seat": Vector3(-0.3, 0.505, 0.17), "lamps": 0.413,
		"length": 3.59, "body_z": 0.08, "width": 1.5, "body_h": 0.735, "clearance": 0.215,
		"cabin_front": -0.4, "cabin_rear": 1.72, "cabin_h": 0.565, "box_front": 0.27, "box_w": 1.36, "box_h": 0.71,
		"wheelbase": 2.425, "track": 1.262, "wheel_r": 0.27,
		"rest": 0.34, "sag": 0.12, "com_h": 0.38, "mass": 740.0, "engine": 3220.0, "power": 44400.0, "top": 32.8,
		"front": 0.53, "grip_f": 1.03, "grip_r": 1.0, "slip": 0.15, "hold": 0.95, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.0, "level": 0.2, "damp": 0.36, "brake": 8.2, "swing": 1.0,
		"idle": 750.0, "redline": 5300.0, "gears": [9.0, 17.0, 26.5, 41.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 0.95, "tone": 4700.0,
	},
	# The same van for the postal service, always in its yellow.
	"renault4_ptt": {
		"model": "renault4_ptt", "seat": Vector3(-0.3, 0.505, 0.17), "lamps": 0.413,
		"length": 3.59, "body_z": 0.08, "width": 1.5, "body_h": 0.735, "clearance": 0.215,
		"cabin_front": -0.4, "cabin_rear": 1.72, "cabin_h": 0.565, "box_front": 0.27, "box_w": 1.36, "box_h": 0.71,
		"wheelbase": 2.425, "track": 1.262, "wheel_r": 0.27,
		"rest": 0.34, "sag": 0.12, "com_h": 0.38, "mass": 740.0, "engine": 3220.0, "power": 44400.0, "top": 32.8,
		"front": 0.53, "grip_f": 1.03, "grip_r": 1.0, "slip": 0.15, "hold": 0.95, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.0, "level": 0.2, "damp": 0.36, "brake": 8.2, "swing": 1.0,
		"idle": 750.0, "redline": 5300.0, "gears": [9.0, 17.0, 26.5, 41.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 0.95, "tone": 4700.0,
	},
	# Renault 12 TL, built in France until 1980 and still in every street: 1.3 litres ahead of the front axle, a stiff rear axle and long soft springs.
	"renault12": {
		"model": "renault12", "seat": Vector3(-0.335, 0.455, 0.15), "lamps": 0.548,
		"length": 4.348, "body_z": 0.084, "width": 1.616, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.50, "cabin_rear": 1.32, "cabin_h": 0.53,
		"wheelbase": 2.441, "track": 1.312, "wheel_r": 0.284,
		"rest": 0.34, "sag": 0.115, "com_h": 0.35, "mass": 900.0, "engine": 4720.0, "power": 55800.0, "top": 40.3,
		"front": 0.61, "grip_f": 1.08, "grip_r": 1.05, "slip": 0.135, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.2, "level": 0.3, "damp": 0.36, "brake": 9.0, "swing": 1.0,
		"idle": 750.0, "redline": 5900.0, "gears": [11.5, 20.5, 31.0, 44.5],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "light", "starter": "small", "pitch": 0.96, "tone": 4700.0,
	},
	# Five-door hatchback of the late 1970s. Front-wheel drive like the Renault 12, on soft torsion bars, with a rattling engine across the nose.
	"simca1100": {
		"model": "simca1100", "seat": Vector3(-0.335, 0.455, 0.12), "lamps": 0.603,
		"length": 3.93, "body_z": 0.077, "width": 1.588, "body_h": 0.72, "clearance": 0.2,
		"cabin_front": -0.48, "cabin_rear": 1.44, "cabin_h": 0.53,
		"wheelbase": 2.52, "track": 1.365, "track_rear": 1.31, "wheel_r": 0.283,
		"rest": 0.335, "sag": 0.112, "com_h": 0.345, "mass": 920.0, "engine": 4860.0, "power": 58200.0, "top": 40.0,
		"front": 0.61, "grip_f": 1.1, "grip_r": 1.07, "slip": 0.128, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.3, "level": 0.36, "damp": 0.36, "brake": 9.2, "swing": 1.0,
		"idle": 850.0, "redline": 6200.0, "gears": [11.2, 19.6, 29.5, 43.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "coupe", "pitch": 1.0, "tone": 4400.0,
	},
	# Talbot-Matra Rancho of 1984: the Simca 1100 behind its windscreen a plastic house on stilts, with 1,442 cc, 80 hp and four gears. Tall, soft and in no hurry.
	"rancho": {
		"model": "rancho", "seat": Vector3(-0.335, 0.50, 0.13), "lamps": 0.603,
		"length": 4.3, "body_z": 0.13, "width": 1.67, "body_h": 0.80, "clearance": 0.24,
		"cabin_front": -0.50, "cabin_rear": 1.78, "cabin_h": 0.66,
		"wheelbase": 2.52, "track": 1.41, "track_rear": 1.352, "wheel_r": 0.30,
		"rest": 0.36, "sag": 0.125, "com_h": 0.44, "mass": 1130.0, "engine": 6500.0, "power": 75000.0, "top": 40.3,
		"front": 0.59, "grip_f": 1.06, "grip_r": 1.04, "slip": 0.135, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.1, "level": 0.28, "damp": 0.33, "brake": 8.9, "swing": 1.05,
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 29.0, 43.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "small", "door": "light", "starter": "coupe", "pitch": 0.94, "tone": 4300.0,
	},
	# Renault 14 TL of 1981: the 1.2 litres of the Peugeot 104 with 58 hp, lying far down in the nose; soft and roomy. 143 km/h, 14.8 s to 100.
	"renault14": {
		"model": "renault14", "seat": Vector3(-0.332, 0.467, 0.115), "lamps": 0.485,
		"length": 4.03, "body_z": -0.03, "width": 1.64, "body_h": 0.68, "clearance": 0.2,
		"cabin_front": -0.62, "cabin_rear": 1.45, "cabin_h": 0.52,
		"wheelbase": 2.514, "track": 1.352, "track_rear": 1.378, "wheel_r": 0.275,
		"rest": 0.32, "sag": 0.115, "com_h": 0.37, "mass": 865.0, "engine": 5250.0, "power": 60500.0, "top": 40.2,
		"front": 0.61, "grip_f": 1.07, "grip_r": 1.05, "slip": 0.13, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.4, "level": 0.28, "damp": 0.36, "brake": 9.2, "swing": 1.05,
		"idle": 820.0, "redline": 6100.0, "gears": [11.7, 19.8, 30.3, 43.7],
		"sound": "small4", "loops": [850, 1600, 2700, 4100, 5900],
		"horn": "small", "door": "light", "starter": "small", "pitch": 0.97, "tone": 4300.0,
	},
	# Renault 16 TL of 1978: the first large hatchback, 66 hp from 1.6 litres of aluminium behind the front axle, on long soft torsion bars. 150 km/h, about 16 s to 100.
	"renault16": {
		"model": "renault16", "seat": Vector3(-0.35, 0.47, 0.06), "lamps": 0.555,
		"length": 4.22, "body_z": 0.013, "width": 1.63, "body_h": 0.7, "clearance": 0.2,
		"cabin_front": -0.72, "cabin_rear": 1.6, "cabin_h": 0.55,
		"wheelbase": 2.72, "track": 1.34, "track_rear": 1.29, "wheel_r": 0.29,
		"rest": 0.33, "sag": 0.128, "com_h": 0.38, "mass": 1010.0, "engine": 5950.0, "power": 68500.0, "top": 42.4,
		"front": 0.58, "grip_f": 1.05, "grip_r": 1.04, "slip": 0.135, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.3, "level": 0.2, "damp": 0.33, "brake": 9.1, "swing": 1.08,
		"idle": 800.0, "redline": 5900.0, "gears": [11.9, 20.2, 30.8, 45.0],
		"sound": "coupe", "loops": [850, 1600, 2700, 3800, 6100],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.93, "tone": 4300.0,
	},
	# Simca 1301 GL of 1969: the plain family saloon of the late 1960s, 62 hp from 1.3 litres in front, a rigid axle behind. 135 km/h, about 20 s to 100.
	"simca1301": {
		"model": "simca1301", "seat": Vector3(-0.35, 0.48, 0.15), "lamps": 0.587,
		"length": 4.46, "body_z": 0.128, "width": 1.58, "body_h": 0.7, "clearance": 0.19,
		"cabin_front": -0.58, "cabin_rear": 1.36, "cabin_h": 0.52,
		"wheelbase": 2.52, "track": 1.322, "track_rear": 1.3, "wheel_r": 0.293,
		"rest": 0.33, "sag": 0.115, "com_h": 0.375, "mass": 1010.0, "engine": 3850.0, "power": 61000.0, "top": 39.4,
		"front": 0.515, "grip_f": 1.03, "grip_r": 1.0, "slip": 0.135, "hold": 0.9, "traction": 0.8, "handbrake": 0.45, "drive": "rwd",
		"steer": 37.0, "wheel": 2.2, "level": 0.3, "damp": 0.32, "brake": 8.9, "swing": 1.02,
		"idle": 800.0, "redline": 5600.0, "gears": [10.9, 18.9, 28.6, 42.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 0.95, "tone": 4200.0,
	},
	# Ford Taunus 1.6 GL of 1976: 72 hp in the nose and a live axle on soft coils behind it, so the light tail steps out on wet cobbles. 152 km/h, 14.5 s to 100.
	"taunus": {
		"model": "taunus", "seat": Vector3(-0.362, 0.47, 0.125), "lamps": 0.538,
		"length": 4.38, "body_z": 0.116, "width": 1.70, "body_h": 0.695, "clearance": 0.19,
		"cabin_front": -0.60, "cabin_rear": 1.45, "cabin_h": 0.44,
		"wheelbase": 2.578, "track": 1.422, "wheel_r": 0.292,
		"rest": 0.325, "sag": 0.1, "com_h": 0.35, "mass": 1050.0, "engine": 6100.0, "power": 98000.0, "top": 42.2,
		"front": 0.54, "grip_f": 1.12, "grip_r": 1.10, "slip": 0.125, "hold": 0.9, "traction": 0.73, "handbrake": 0.46, "drive": "rwd",
		"steer": 36.0, "wheel": 2.5, "level": 0.4, "damp": 0.36, "brake": 9.5, "swing": 1.02,
		"idle": 800.0, "redline": 5900.0, "gears": [12.0, 21.0, 31.0, 46.0],
		"sound": "tourer4", "loops": [800, 1500, 2300, 3300, 5400],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 1.03, "tone": 4600.0,
	},
	# Talbot Samba GLS of 1983: a Peugeot 104 in a new coat, short, light and keen, with 72 hp and five gears.
	"samba": {
		"model": "samba", "seat": Vector3(-0.325, 0.43, 0.14), "lamps": 0.468,
		"length": 3.505, "body_z": -0.0625, "width": 1.528, "body_h": 0.688, "clearance": 0.2,
		"cabin_front": -0.43, "cabin_rear": 1.3, "cabin_h": 0.475,
		"wheelbase": 2.34, "track": 1.292, "track_rear": 1.242, "wheel_r": 0.28,
		"rest": 0.32, "sag": 0.1, "com_h": 0.318, "mass": 790.0, "engine": 4900.0, "power": 56500.0, "top": 44.2,
		"front": 0.62, "grip_f": 1.18, "grip_r": 1.13, "slip": 0.108, "hold": 0.92, "traction": 0.83, "handbrake": 0.4, "drive": "fwd",
		"steer": 36.0, "wheel": 2.9, "level": 0.48, "damp": 0.43, "brake": 9.8, "swing": 0.94,
		"idle": 900.0, "redline": 6500.0, "gears": [10.5, 17.8, 26.0, 35.5, 46.5],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.03, "tone": 5600.0,
	},
	# Citroën Visa Club of 1983: two cylinders and 652 cc in a grown-up body, 34 hp. As soft as a 2CV and hardly faster. 124 km/h, 26 s to 100.
	"visa": {
		"model": "visa", "seat": Vector3(-0.325, 0.47, 0.085), "lamps": 0.465,
		"length": 3.69, "body_z": -0.033, "width": 1.51, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.6, "cabin_rear": 1.5, "cabin_h": 0.5,
		"wheelbase": 2.43, "track": 1.292, "track_rear": 1.241, "wheel_r": 0.267,
		"rest": 0.33, "sag": 0.125, "com_h": 0.35, "mass": 745.0, "engine": 3700.0, "power": 41000.0, "top": 34.4,
		"front": 0.61, "grip_f": 1.05, "grip_r": 1.03, "slip": 0.145, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 36.0, "wheel": 2.3, "level": 0.22, "damp": 0.33, "brake": 8.8, "swing": 1.02,
		"idle": 850.0, "redline": 6000.0, "gears": [8.8, 16.0, 24.4, 34.9],
		"sound": "rolltop", "loops": [850, 1500, 2500, 3900, 5600],
		"horn": "small", "door": "light", "starter": "rolltop", "pitch": 0.95, "tone": 4500.0,
	},
	# Peugeot 104 ZS of 1978: the short coupé, 1,124 cc and 66 hp in 780 kg on a wheelbase of 2.23 m. Nimble, with four gears. 155 km/h, 12.5 s to 100.
	"peugeot104": {
		"model": "peugeot104", "seat": Vector3(-0.325, 0.435, 0.19), "lamps": 0.478,
		"length": 3.33, "body_z": -0.032, "width": 1.52, "body_h": 0.69, "clearance": 0.2,
		"cabin_front": -0.35, "cabin_rear": 1.25, "cabin_h": 0.47,
		"wheelbase": 2.23, "track": 1.29, "track_rear": 1.24, "wheel_r": 0.281,
		"rest": 0.32, "sag": 0.1, "com_h": 0.316, "mass": 780.0, "engine": 4800.0, "power": 55500.0, "top": 43.9,
		"front": 0.62, "grip_f": 1.17, "grip_r": 1.11, "slip": 0.11, "hold": 0.92, "traction": 0.83, "handbrake": 0.4, "drive": "fwd",
		"steer": 36.0, "wheel": 2.95, "level": 0.46, "damp": 0.42, "brake": 9.7, "swing": 0.93,
		"idle": 900.0, "redline": 6400.0, "gears": [12.1, 21.1, 32.6, 47.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.05, "tone": 5400.0, "crackle": 0.1,
	},
	# Renault 5 GTL of October 1984, the Supercinq: the engine of the Renault 9 set across a car of 730 kg, 60 hp and five gears. Soft and sure of itself. 158 km/h, 13.8 s to 100.
	"supercinq": {
		"model": "supercinq", "seat": Vector3(-0.325, 0.455, 0.165), "lamps": 0.53,
		"length": 3.59, "body_z": -0.03, "width": 1.584, "body_h": 0.69, "clearance": 0.19,
		"cabin_front": -0.5, "cabin_rear": 1.45, "cabin_h": 0.49,
		"wheelbase": 2.407, "track": 1.323, "track_rear": 1.291, "wheel_r": 0.275,
		"rest": 0.314, "sag": 0.1, "com_h": 0.318, "mass": 745.0, "engine": 4550.0, "power": 50000.0, "top": 43.9,
		"front": 0.62, "grip_f": 1.18, "grip_r": 1.14, "slip": 0.11, "hold": 0.93, "traction": 0.83, "handbrake": 0.4, "drive": "fwd",
		"steer": 36.0, "wheel": 2.8, "level": 0.46, "damp": 0.42, "brake": 9.8, "swing": 0.96,
		"idle": 800.0, "redline": 5900.0, "gears": [11.2, 20.0, 29.5, 38.5, 49.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.0, "tone": 4900.0,
	},
	# Mini 1000 of 1978: 41 hp in a car of 640 kg with a wheel in each corner and rubber for springs. Slow on paper, but it turns in like a kart. 132 km/h, 20 s to 100.
	"mini": {
		"model": "mini", "seat": Vector3(-0.29, 0.4, 0.075), "lamps": 0.512,
		"length": 3.04, "body_z": 0.01, "width": 1.41, "body_h": 0.65, "clearance": 0.17,
		"cabin_front": -0.38, "cabin_rear": 1.12, "cabin_h": 0.48,
		"wheelbase": 2.036, "track": 1.205, "track_rear": 1.164, "wheel_r": 0.24,
		"rest": 0.27, "sag": 0.07, "com_h": 0.262, "mass": 640.0, "engine": 3000.0, "power": 36500.0, "top": 36.7,
		"front": 0.62, "grip_f": 1.24, "grip_r": 1.21, "slip": 0.1, "hold": 0.95, "traction": 0.86, "handbrake": 0.38, "drive": "fwd",
		"steer": 37.0, "wheel": 4.0, "level": 0.72, "damp": 0.55, "brake": 9.6, "swing": 1.06,
		"idle": 850.0, "redline": 5800.0, "gears": [10.5, 17.5, 27.5, 40.5],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.02, "tone": 5200.0,
	},
	# Fiat Panda 45 of 1982: 45 hp in 680 kg on narrow tyres, flat panes and a leaf spring behind. It hops, leans and never stops being cheerful. 140 km/h, 18.5 s to 100.
	"panda": {
		"model": "panda", "seat": Vector3(-0.311, 0.510, 0.13), "lamps": 0.47,
		"length": 3.38, "body_z": 0.0, "width": 1.46, "body_h": 0.72, "clearance": 0.19,
		"cabin_front": -0.55, "cabin_rear": 1.50, "cabin_h": 0.54,
		"wheelbase": 2.16, "track": 1.254, "track_rear": 1.249, "wheel_r": 0.271,
		"rest": 0.325, "sag": 0.1, "com_h": 0.345, "mass": 700.0, "engine": 3900.0, "power": 42000.0, "top": 38.9,
		"front": 0.62, "grip_f": 1.09, "grip_r": 1.07, "slip": 0.125, "hold": 0.94, "traction": 0.83, "handbrake": 0.38, "drive": "fwd",
		"steer": 36.0, "wheel": 2.7, "level": 0.36, "damp": 0.36, "brake": 9.1, "swing": 1.0,
		"idle": 850.0, "redline": 6000.0, "gears": [10.5, 18.5, 28.5, 41.5],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "italian", "door": "light", "starter": "small", "pitch": 1.06, "tone": 5300.0, "crackle": 0.1,
	},
	# Autobianchi A112 Junior of 1983: 42 hp in 670 kg, hardly longer than a Mini and as eager to turn. 135 km/h, 18.5 s to 100.
	"a112": {
		"model": "a112", "seat": Vector3(-0.31, 0.44, 0.09), "lamps": 0.512,
		"length": 3.268, "body_z": -0.01, "width": 1.48, "body_h": 0.68, "clearance": 0.17,
		"cabin_front": -0.45, "cabin_rear": 1.25, "cabin_h": 0.512,
		"wheelbase": 2.038, "track": 1.25, "track_rear": 1.224, "wheel_r": 0.265,
		"rest": 0.305, "sag": 0.082, "com_h": 0.305, "mass": 670.0, "engine": 3800.0, "power": 41000.0, "top": 37.5,
		"front": 0.62, "grip_f": 1.16, "grip_r": 1.14, "slip": 0.108, "hold": 0.94, "traction": 0.85, "handbrake": 0.38, "drive": "fwd",
		"steer": 36.0, "wheel": 3.2, "level": 0.56, "damp": 0.48, "brake": 9.6, "swing": 1.0,
		"idle": 850.0, "redline": 6000.0, "gears": [10.5, 18.0, 27.5, 40.5],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "italian", "door": "light", "starter": "small", "pitch": 1.08, "tone": 5600.0, "crackle": 0.15,
	},
	# Lancia Delta 1300 LX of 1984: 78 hp, independent springs all around and five gears. A well-bred small car that holds the road better than its engine asks for. 163 km/h, 14.3 s to 100.
	"delta": {
		"model": "delta", "seat": Vector3(-0.33, 0.47, 0.13), "lamps": 0.497,
		"length": 3.9, "body_z": -0.054, "width": 1.62, "body_h": 0.68, "clearance": 0.2,
		"cabin_front": -0.6, "cabin_rear": 1.45, "cabin_h": 0.483,
		"wheelbase": 2.475, "track": 1.4, "track_rear": 1.4, "wheel_r": 0.275,
		"rest": 0.312, "sag": 0.088, "com_h": 0.32, "mass": 935.0, "engine": 5050.0, "power": 60500.0, "top": 45.0,
		"front": 0.62, "grip_f": 1.21, "grip_r": 1.19, "slip": 0.1, "hold": 0.92, "traction": 0.83, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.8, "level": 0.58, "damp": 0.48, "brake": 10.1, "swing": 0.99,
		"idle": 850.0, "redline": 6300.0, "gears": [12.0, 20.5, 30.0, 40.0, 50.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "italian", "door": "coupe", "starter": "small", "pitch": 0.98, "tone": 5600.0, "crackle": 0.15,
	},
	# Range Rover of 1984, two doors: a V8 of 3.5 litres with 125 hp, four driven wheels, long soft springs and 1.8 tonnes that stand high. It heels over like a boat and climbs any curb. 155 km/h, 15 s to 100.
	"rangerover": {
		"model": "rangerover", "seat": Vector3(-0.38, 0.86, 0.11), "lamps": 0.548,
		"length": 4.469, "body_z": 0.214, "width": 1.776, "body_h": 0.83, "clearance": 0.32,
		"lean": 0.22, "cabin_front": -0.52, "cabin_rear": 2.20, "cabin_h": 0.636,
		"wheelbase": 2.54, "track": 1.486, "track_rear": 1.486, "wheel_r": 0.36,
		"rest": 0.43, "sag": 0.14, "com_h": 0.58, "mass": 1800.0, "engine": 11000.0, "power": 115000.0, "top": 43.1,
		"front": 0.5, "grip_f": 1.1, "grip_r": 1.09, "slip": 0.15, "hold": 0.95, "traction": 0.8, "handbrake": 0.5, "drive": "awd",
		"steer": 35.0, "wheel": 2.2, "level": 0.24, "damp": 0.3, "brake": 8.6, "swing": 1.05,
		"idle": 650.0, "redline": 5000.0, "gears": [9.5, 17.0, 27.0, 38.0, 48.0],
		"sound": "landau", "loops": [650, 1050, 1500, 2100, 3700],
		"horn": "german", "door": "van", "starter": "landau", "pitch": 1.12, "tone": 4700.0, "crackle": 0.15,
	},
	# Jaguar XJ6 4.2 Series III of 1982: the old straight six with 205 hp in 1.8 tonnes that glide. Light steering, soft springs, and a tail that follows politely. 205 km/h, 10.3 s to 100.
	"xj6": {
		"model": "xj6", "seat": Vector3(-0.37, 0.40, 0.18), "lamps": 0.542,
		"length": 4.959, "body_z": 0.16, "width": 1.77, "body_h": 0.735, "clearance": 0.18,
		"lean": 0.40, "cabin_front": -0.58, "cabin_rear": 1.55, "cabin_h": 0.45,
		"wheelbase": 2.865, "track": 1.473, "track_rear": 1.488, "wheel_r": 0.325,
		"rest": 0.355, "sag": 0.115, "com_h": 0.36, "mass": 1830.0, "engine": 10900.0, "power": 158000.0, "top": 57.0,
		"front": 0.53, "grip_f": 1.18, "grip_r": 1.17, "slip": 0.12, "hold": 0.93, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 36.0, "wheel": 2.3, "level": 0.5, "damp": 0.4, "brake": 10.3, "swing": 1.1,
		"idle": 700.0, "redline": 5500.0, "gears": [25.0, 42.0, 61.0],
		"sound": "inline6", "loops": [800, 1550, 2700, 4300, 6100],
		"horn": "german", "door": "landau", "starter": "six", "pitch": 0.86, "tone": 4700.0, "crackle": 0.15,
	},
	# Jaguar Sovereign H.E. of 1984: the same car with the V12 of 5.3 litres and 295 hp. Nothing else with four doors goes as fast with so little noise. 238 km/h, 8 s to 100.
	"xj12": {
		"model": "xj12", "seat": Vector3(-0.37, 0.40, 0.18), "lamps": 0.542,
		"length": 4.959, "body_z": 0.16, "width": 1.77, "body_h": 0.735, "clearance": 0.18,
		"lean": 0.40, "cabin_front": -0.58, "cabin_rear": 1.55, "cabin_h": 0.45,
		"wheelbase": 2.865, "track": 1.473, "track_rear": 1.488, "wheel_r": 0.331,
		"rest": 0.358, "sag": 0.112, "com_h": 0.36, "mass": 1900.0, "engine": 13900.0, "power": 246000.0, "top": 66.0,
		"front": 0.545, "grip_f": 1.21, "grip_r": 1.19, "slip": 0.118, "hold": 0.92, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 36.0, "wheel": 2.3, "level": 0.52, "damp": 0.42, "brake": 10.6, "swing": 1.12,
		"idle": 700.0, "redline": 6500.0, "gears": [29.0, 49.0, 70.0],
		"sound": "velvet12", "loops": [700, 1550, 2700, 4300, 6100],
		"horn": "german", "door": "landau", "starter": "exotic", "pitch": 1.0, "tone": 4000.0, "crackle": 0.0,
	},
	# Alpine A310 V6 of 1984: 150 hp from the V6 of 2.7 litres behind the rear axle, in a plastic body of a tonne. Nervous nose, heavy tail: lift off in a bend and it comes around. 225 km/h, 7.7 s to 100.
	"a310": {
		"model": "a310", "seat": Vector3(-0.345, 0.3, -0.09), "lamps": 0.52,
		"length": 4.25, "body_z": 0.0, "width": 1.65, "body_h": 0.62, "clearance": 0.14,
		"recline": 0.86, "cabin_front": -0.70, "cabin_rear": 0.95, "cabin_h": 0.36,
		"wheelbase": 2.27, "track": 1.404, "track_rear": 1.43, "wheel_r": 0.280, "wheel_r_rear": 0.297,
		"rest": 0.262, "sag": 0.066, "com_h": 0.285, "mass": 1020.0, "engine": 6150.0, "power": 97000.0, "top": 62.5,
		"front": 0.36, "grip_f": 1.37, "grip_r": 1.42, "slip": 0.082, "hold": 0.87, "traction": 0.85, "handbrake": 0.5, "drive": "rwd",
		"steer": 32.0, "wheel": 3.5, "level": 0.82, "damp": 0.56, "brake": 12.3, "swing": 0.96,
		"idle": 900.0, "redline": 6500.0, "gears": [16.5, 27.5, 39.0, 51.0, 64.5],
		"sound": "inline6", "loops": [800, 1550, 2700, 4300, 6100],
		"horn": "coupe", "door": "light", "starter": "six", "pitch": 0.98, "tone": 6500.0, "crackle": 0.65,
	},
	# Citroën Ami 8 of 1977: the engine and the springs of the 2CV under a larger body, 602 cc and 32 hp. It leans as far, and being heavier it is no quicker, though it runs 123 km/h.
	"ami8": {
		"model": "ami8", "seat": Vector3(-0.31, 0.5, 0.12), "lamps": 0.505,
		"length": 3.96, "body_z": 0.02, "width": 1.51, "body_h": 0.73, "clearance": 0.2,
		"cabin_front": -0.55, "cabin_rear": 1.55, "cabin_h": 0.52,
		"wheelbase": 2.4, "track": 1.26, "track_rear": 1.22, "wheel_r": 0.3,
		"rest": 0.36, "sag": 0.14, "com_h": 0.36, "mass": 735.0, "engine": 3450.0, "power": 37000.0, "top": 34.2,
		"front": 0.59, "grip_f": 1.04, "grip_r": 1.02, "slip": 0.158, "hold": 0.95, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 1.95, "level": 0.13, "damp": 0.29, "brake": 8.3, "swing": 1.02,
		"idle": 850.0, "redline": 5900.0, "gears": [8.2, 16.0, 24.5, 34.9],
		"sound": "rolltop", "loops": [850, 1500, 2500, 3900, 5600],
		"horn": "rolltop", "door": "rolltop", "starter": "rolltop", "pitch": 0.97, "tone": 4700.0,
	},
	# Opel Manta A GT/E of 1974: a light four with petrol injection, 105 hp at the rear wheels, and black stripes.
	"manta": {
		"model": "manta", "seat": Vector3(-0.335, 0.385, 0.23), "lamps": 0.527,
		"length": 4.343, "body_z": 0.12, "width": 1.626, "body_h": 0.7, "clearance": 0.2,
		"cabin_front": -0.55, "cabin_rear": 1.55, "cabin_h": 0.446,
		"wheelbase": 2.43, "track": 1.329, "track_rear": 1.32, "wheel_r": 0.29,
		"rest": 0.312, "sag": 0.086, "com_h": 0.318, "mass": 980.0, "engine": 4650.0, "power": 86000.0, "top": 52.2,
		"front": 0.54, "grip_f": 1.19, "grip_r": 1.16, "slip": 0.108, "hold": 0.92, "traction": 0.82, "handbrake": 0.45, "drive": "rwd",
		"steer": 35.0, "wheel": 2.8, "level": 0.62, "damp": 0.48, "brake": 10.0, "swing": 0.98,
		"idle": 900.0, "redline": 6300.0, "gears": [16.0, 25.4, 40.0, 54.8],
		"sound": "coupe", "loops": [850, 1600, 2700, 3800, 6100],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 0.95, "tone": 5200.0, "crackle": 0.30,
	},
	# Belmondo's 1967 Ford Mustang from Le Marginal (1983, plate 9 TL 75). The film gives the tyre diameter and approximate track under the flared arches.
	"mustang_marginal": {
		"model": "mustang_marginal", "seat": Vector3(-0.380, 0.395, 0.320), "lamps": 0.656,
		"length": 4.60, "body_z": -0.02, "width": 1.94, "body_h": 0.72, "clearance": 0.14,
		"cabin_front": -0.45, "cabin_rear": 1.38, "cabin_h": 0.39,
		"wheelbase": 2.743, "track": 1.632, "track_rear": 1.660, "wheel_r": 0.338,
		"rest": 0.285, "sag": 0.072, "com_h": 0.315, "mass": 1260.0, "engine": 9200.0, "power": 175000.0, "top": 62.5,
		"front": 0.54, "grip_f": 1.30, "grip_r": 1.24, "slip": 0.095, "hold": 0.86, "traction": 0.90, "handbrake": 0.42, "drive": "rwd",
		"steer": 34.0, "wheel": 2.9, "level": 0.74, "damp": 0.52, "brake": 11.4, "swing": 0.98,
		"idle": 800.0, "redline": 6200.0, "gears": [18.0, 31.0, 46.5, 65.0],
		"sound": "v8sport", "loops": [750, 1500, 2400, 3600, 6000],
		"horn": "landau", "door": "landau", "starter": "exotic", "gas": 0.8, "pitch": 0.92, "tone": 6800.0, "crackle": 0.95,
	},
	# Opel Manta B 1.9 S Berlinetta of 1978: 90 hp over a well-guided live axle, low and with a third of its length behind the rear wheels. 172 km/h, 12 s to 100.
	"mantab": {
		"model": "mantab", "seat": Vector3(-0.35, 0.418, 0.20), "lamps": 0.582,
		"length": 4.45, "body_z": 0.10, "width": 1.67, "body_h": 0.68, "clearance": 0.19,
		"cabin_front": -0.62, "cabin_rear": 1.62, "cabin_h": 0.41,
		"wheelbase": 2.518, "track": 1.384, "track_rear": 1.388, "wheel_r": 0.2925,
		"rest": 0.318, "sag": 0.09, "com_h": 0.325, "mass": 1000.0, "engine": 5000.0, "power": 85000.0, "top": 47.8,
		"front": 0.545, "grip_f": 1.15, "grip_r": 1.135, "slip": 0.115, "hold": 0.91, "traction": 0.78, "handbrake": 0.46, "drive": "rwd",
		"steer": 35.0, "wheel": 2.7, "level": 0.54, "damp": 0.44, "brake": 9.8, "swing": 1.0,
		"idle": 850.0, "redline": 5800.0, "gears": [14.0, 23.0, 35.5, 50.5],
		"sound": "coupe", "loops": [850, 1600, 2700, 3800, 6100],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 0.90, "tone": 4700.0,
	},
	# Lamborghini Countach 5000 S of 1984: a wedge with a twelve-cylinder engine behind the seats, 375 hp, and doors that swing up.
	"countach": {
		"model": "countach", "seat": Vector3(-0.335, 0.252, -0.05), "recline": 0.86, "lamps": 0.327,
		"length": 4.17, "body_z": -0.105, "width": 1.93, "body_h": 0.66, "clearance": 0.11,
		"cabin_front": -0.72, "cabin_rear": 0.66, "cabin_h": 0.27, "scissor_doors": true, "lining": 40,
		"wheelbase": 2.45, "track": 1.532, "track_rear": 1.606, "wheel_r": 0.290, "wheel_r_rear": 0.300,
		"rest": 0.243, "sag": 0.056, "com_h": 0.262, "mass": 1570.0, "engine": 9300.0, "power": 250000.0, "top": 81.5,
		"front": 0.41, "grip_f": 1.54, "grip_r": 1.525, "slip": 0.078, "hold": 0.87, "traction": 0.86, "handbrake": 0.5, "drive": "rwd",
		"steer": 31.0, "wheel": 3.4, "level": 0.9, "damp": 0.6, "brake": 13.2, "swing": 0.84,
		"idle": 1000.0, "redline": 7400.0, "gears": [29.0, 37.5, 49.0, 64.5, 83.0],
		"sound": "v12", "loops": [1000, 1700, 2800, 4300, 6700],
		"horn": "italian", "door": "coupe", "starter": "exotic", "gas": 0.8, "pitch": 1.0, "tone": 6400.0, "crackle": 0.85,
	},
	# Mid-engined flat twelve, much wider at the back than in front: heavier and calmer than the Countach, with 40% of the weight on the front wheels.
	"testarossa": {
		"model": "testarossa", "seat": Vector3(-0.36, 0.270, -0.09), "lamps": 0.535, "stray": 0.1,
		"length": 4.45, "body_z": -0.12, "width": 1.93, "body_h": 0.67, "clearance": 0.12,
		"cabin_front": -0.80, "cabin_rear": 0.86, "cabin_h": 0.34, "lining": 40,
		"wheelbase": 2.55, "track": 1.518, "track_rear": 1.660, "wheel_r": 0.320, "wheel_r_rear": 0.328,
		"rest": 0.262, "sag": 0.062, "com_h": 0.285, "mass": 1620.0, "engine": 9350.0, "power": 252000.0, "top": 80.6,
		"front": 0.40, "grip_f": 1.51, "grip_r": 1.46, "slip": 0.082, "hold": 0.87, "traction": 0.87, "handbrake": 0.5, "drive": "rwd",
		"steer": 32.0, "wheel": 3.3, "level": 0.84, "damp": 0.56, "brake": 13.0, "swing": 0.90,
		"idle": 1000.0, "redline": 6800.0, "gears": [23.3, 36.3, 47.9, 62.7, 83.6],
		"sound": "v12", "loops": [1000, 1700, 2800, 4300, 6700],
		"horn": "italian", "door": "coupe", "starter": "exotic", "gas": 0.8, "pitch": 0.96, "tone": 5800.0, "crackle": 0.7,
	},

	# Its estate as the Paris police drove it, black and white, with a blue lamp on the roof.
	"renault12_police": {
		"model": "renault12_police", "seat": Vector3(-0.335, 0.455, 0.15), "lamps": 0.548,
		"length": 4.348, "body_z": 0.084, "width": 1.616, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.50, "cabin_rear": 1.92, "cabin_h": 0.53,
		"wheelbase": 2.441, "track": 1.312, "wheel_r": 0.284,
		"rest": 0.34, "sag": 0.115, "com_h": 0.36, "mass": 960.0, "engine": 5100.0, "power": 61400.0, "top": 41.9,
		"front": 0.57, "grip_f": 1.13, "grip_r": 1.09, "slip": 0.125, "hold": 0.93, "traction": 0.85, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.4, "level": 0.38, "damp": 0.42, "brake": 9.5, "swing": 1.0,
		"idle": 750.0, "redline": 5900.0, "gears": [11.5, 20.5, 31.0, 44.5],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "light", "starter": "small", "pitch": 0.98, "tone": 4800.0,
	},
	# Peugeot 305 GL 1.5 with the big lamps of 1983: soft springs, front-wheel drive and an engine that likes to turn.
	"peugeot305": {
		"model": "peugeot305", "seat": Vector3(-0.345, 0.47, 0.125), "lamps": 0.498,
		"length": 4.224, "body_z": 0.069, "width": 1.616, "body_h": 0.715, "clearance": 0.19,
		"cabin_front": -0.55, "cabin_rear": 1.32, "cabin_h": 0.485,
		"wheelbase": 2.62, "track": 1.344, "wheel_r": 0.287,
		"rest": 0.34, "sag": 0.115, "com_h": 0.345, "mass": 955.0, "engine": 5380.0, "power": 63000.0, "top": 42.8,
		"front": 0.62, "grip_f": 1.14, "grip_r": 1.12, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.4, "level": 0.35, "damp": 0.38, "brake": 9.6, "swing": 1.0,
		"idle": 800.0, "redline": 6200.0, "gears": [12.0, 21.5, 32.5, 47.5],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.94, "tone": 4800.0,
	},
	# Peugeot 505 GR 2.0 with the carburettor engine and the axles of the 504: long springs, rear-wheel drive, a little firmer than its forerunner.
	"peugeot505": {
		"model": "peugeot505", "seat": Vector3(-0.365, 0.50, 0.19), "lamps": 0.59,
		"length": 4.52, "body_z": 0.163, "width": 1.716, "body_h": 0.74, "clearance": 0.19,
		"cabin_front": -0.60, "cabin_rear": 1.50, "cabin_h": 0.485,
		"wheelbase": 2.743, "track": 1.45, "wheel_r": 0.305,
		"rest": 0.34, "sag": 0.11, "com_h": 0.37, "mass": 1200.0, "engine": 5010.0, "power": 110400.0, "top": 46.1,
		"front": 0.54, "grip_f": 1.14, "grip_r": 1.1, "slip": 0.12, "hold": 0.92, "traction": 0.85, "handbrake": 0.45, "drive": "rwd",
		"steer": 36.0, "wheel": 2.4, "level": 0.42, "damp": 0.4, "brake": 9.6, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [12.6, 22.5, 34.0, 48.5],
		"sound": "xc4", "loops": [800, 1500, 2300, 3300, 5200],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.03, "tone": 4600.0,
	},
	# Citroen CX 2400 Pallas with four gears: hydropneumatic springs that keep it level, front-wheel drive, most of its weight ahead, and very direct steering.
	"cx": {
		"model": "cx", "seat": Vector3(-0.365, 0.45, -0.12), "lamps": 0.54, "stray": 0.19,
		"length": 4.62, "body_z": -0.11, "width": 1.722, "body_h": 0.70, "clearance": 0.18,
		"cabin_front": -0.62, "cabin_rear": 1.62, "cabin_h": 0.475,
		"wheelbase": 2.845, "track": 1.474, "track_rear": 1.36, "wheel_r": 0.322,
		"rest": 0.365, "sag": 0.14, "com_h": 0.33, "mass": 1290.0, "engine": 8120.0, "power": 92900.0, "top": 50.6,
		"front": 0.67, "grip_f": 1.18, "grip_r": 1.16, "slip": 0.105, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 3.7, "level": 0.26, "damp": 0.32, "brake": 10.8, "swing": 1.0,
		"idle": 800.0, "redline": 5800.0, "gears": [14.0, 25.5, 38.5, 53.0],
		"sound": "tourer4", "loops": [800, 1500, 2300, 3300, 5400],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.94, "tone": 4100.0,
	},
	# The standard bus of the Paris transport board, 11 m long: a flat six-cylinder diesel under the floor beside the driver, rear-wheel drive, 15 t when full.
	"sc10": {
		"model": "sc10", "seat": Vector3(-0.56, 1.19, -4.02), "lamps": 0.742,
		"length": 10.95, "body_z": 0.03, "width": 2.50, "body_h": 1.12, "clearance": 0.26,
		"cabin_front": -5.10, "cabin_rear": 5.42, "cabin_h": 1.54,
		"wheelbase": 5.58, "track": 2.07, "wheel_r": 0.488,
		"rest": 0.50, "sag": 0.16, "com_h": 0.80, "mass": 9500.0, "engine": 22500.0, "power": 140000.0, "top": 18.0,
		"front": 0.42, "grip_f": 1.0, "grip_r": 1.0, "slip": 0.08, "hold": 0.95, "traction": 0.6, "handbrake": 0.5, "drive": "rwd",
		"steer": 40.0, "wheel": 0.9, "level": 0.5, "damp": 0.45, "brake": 6.8, "swing": 1.0,
		"lean": 0.06, "door_at": Vector2(1.0, -4.55),
		"idle": 550.0, "redline": 2600.0, "gears": [4.0, 7.5, 13.0, 20.0],
		"sound": "bus", "loops": [560, 950, 1400, 1900, 2500],
		"horn": "van", "door": "bus", "starter": "bus", "tone": 5000.0,
	},
	# Early BX with long travel and self-levelling suspension.
	"bx": {
		"model": "bx", "seat": Vector3(-0.346, 0.438, 0.081), "lamps": 0.543,
		"length": 4.23, "body_z": -0.0345, "width": 1.66, "body_h": 0.678, "clearance": 0.182,
		"cabin_front": -0.65, "cabin_rear": 1.6, "cabin_h": 0.49,
		"wheelbase": 2.655, "track": 1.382, "wheel_r": 0.293,
		"rest": 0.355, "sag": 0.13, "com_h": 0.34, "mass": 910.0, "engine": 5390.0, "power": 58200.0, "top": 45.0,
		"front": 0.63, "grip_f": 1.18, "grip_r": 1.15, "slip": 0.11, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.6, "level": 0.28, "damp": 0.36, "brake": 10.6, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 39.0, 49.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.96, "tone": 4500.0,
	},
	# Rear-engined 500 L. Short gearing and narrow tyres.
	"cinquecento": {
		"model": "cinquecento", "seat": Vector3(-0.263, 0.415, 0.04), "lamps": 0.408,
		"length": 3.023, "body_z": 0.076, "width": 1.32, "body_h": 0.657, "clearance": 0.163,
		"cabin_front": -0.4, "cabin_rear": 0.92, "cabin_h": 0.498,
		"wheelbase": 1.84, "track": 1.13, "wheel_r": 0.25,
		"rest": 0.296, "sag": 0.092, "com_h": 0.268, "mass": 530.0, "engine": 2310.0, "power": 29700.0, "top": 31.4,
		"front": 0.42, "grip_f": 1.06, "grip_r": 1.03, "slip": 0.13, "hold": 0.94, "traction": 0.75, "handbrake": 0.42, "drive": "rwd",
		"steer": 37.0, "wheel": 2.9, "level": 0.45, "damp": 0.4, "brake": 8.0, "swing": 0.95,
		"idle": 850.0, "redline": 5600.0, "gears": [8.0, 14.0, 23.0, 39.0],
		"sound": "twin500", "loops": [950, 1500, 2500, 3700, 5000],
		"horn": "italian", "door": "rolltop", "starter": "rolltop", "pitch": 1.0, "tone": 5600.0, "crackle": 0.15,
	},
	# A front-engined British grand tourer with a 5.3-litre V8.
	"v8gt": {
		"model": "v8gt", "seat": Vector3(-0.374, 0.426, 0.196), "lamps": 0.655,
		"length": 4.645, "body_z": 0.116, "width": 1.83, "body_h": 0.711, "clearance": 0.171,
		"cabin_front": -0.4, "cabin_rear": 1.55, "cabin_h": 0.439,
		"wheelbase": 2.61, "track": 1.5, "wheel_r": 0.342,
		"rest": 0.29, "sag": 0.08, "com_h": 0.336, "mass": 1727.0, "engine": 10040.0, "power": 196900.0, "top": 75.0,
		"front": 0.52, "grip_f": 1.32, "grip_r": 1.31, "slip": 0.095, "hold": 0.9, "traction": 0.85, "handbrake": 0.45, "drive": "rwd",
		"steer": 33.0, "wheel": 2.7, "level": 0.72, "damp": 0.5, "brake": 11.3, "swing": 1.05,
		"idle": 750.0, "redline": 6200.0, "gears": [21.0, 34.0, 48.0, 62.0, 78.0],
		"sound": "v8sport", "loops": [750, 1500, 2400, 3600, 6000],
		"horn": "german", "door": "landau", "starter": "exotic", "pitch": 1.0, "tone": 6800.0, "crackle": 0.80,
	},
	# First-series five-door 205 GL.
	"hatch205": {
		"model": "hatch205", "seat": Vector3(-0.321, 0.447, 0.125), "lamps": 0.542,
		"length": 3.705, "body_z": -0.0375, "width": 1.562, "body_h": 0.673, "clearance": 0.178,
		"cabin_front": -0.5, "cabin_rear": 1.42, "cabin_h": 0.525,
		"wheelbase": 2.42, "track": 1.325, "wheel_r": 0.281,
		"rest": 0.314, "sag": 0.095, "com_h": 0.312, "mass": 805.0, "engine": 4850.0, "power": 49900.0, "top": 41.1,
		"front": 0.62, "grip_f": 1.22, "grip_r": 1.18, "slip": 0.1, "hold": 0.92, "traction": 0.82, "handbrake": 0.4, "drive": "fwd",
		"steer": 36.0, "wheel": 3.0, "level": 0.55, "damp": 0.46, "brake": 10.0, "swing": 0.97,
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 29.5, 44.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.04, "tone": 5200.0,
	},
	# Mercedes-Benz W123 230 E
	"w123": {
		"model": "w123", "seat": Vector3(-0.361, 0.495, 0.068), "lamps": 0.53,
		"length": 4.75, "body_z": 0.176, "width": 1.786, "body_h": 0.756, "clearance": 0.2,
		"cabin_front": -0.58, "cabin_rear": 1.42, "cabin_h": 0.442,
		"wheelbase": 2.795, "track": 1.456, "wheel_r": 0.308, "painted_hubs": true,
		"rest": 0.340, "sag": 0.115, "com_h": 0.39, "mass": 1360.0, "engine": 5300.0, "power": 119700.0, "top": 50.0,
		"front": 0.54, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.125, "hold": 0.93, "traction": 0.8, "handbrake": 0.48, "drive": "rwd",
		"steer": 36.0, "wheel": 2.1, "level": 0.42, "damp": 0.44, "brake": 10.0, "swing": 1.05,
		"idle": 850.0, "redline": 6100.0, "gears": [14.0, 25.0, 37.0, 53.0],
		"sound": "tourer4", "loops": [800, 1500, 2300, 3300, 5400],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 0.97, "tone": 4800.0,
	},
	# The taxis of Paris (tools/blender/taxi.py), three of them Diesels: heavy in front, slow to pull away and out of breath early. "back_seat": the hips of the passenger.
	# Peugeot 504 GLD, 2.3 litres and 70 hp: 141 km/h, 20 s to 100.
	"peugeot504_taxi": {
		"model": "peugeot504_taxi", "seat": Vector3(-0.36, 0.47, 0.12), "back_seat": Vector3(0.33, 0.43, 0.90), "lamps": 0.55,
		"length": 4.51, "body_z": 0.145, "width": 1.69, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.59, "cabin_rear": 1.45, "cabin_h": 0.50, "wheelbase": 2.74, "track": 1.42, "track_rear": 1.36, "wheel_r": 0.306,
		"rest": 0.34, "sag": 0.115, "com_h": 0.38, "mass": 1300.0, "engine": 4750.0, "power": 89500.0, "top": 40.0,
		"front": 0.56, "grip_f": 1.09, "grip_r": 1.06, "slip": 0.13, "hold": 0.94, "traction": 0.85, "handbrake": 0.45, "drive": "rwd",
		"steer": 36.0, "wheel": 2.2, "level": 0.34, "damp": 0.34, "brake": 9.4, "swing": 1.04,
		"idle": 750.0, "redline": 4800.0, "gears": [10.0, 18.0, 28.0, 41.0],
		"sound": "diesel4", "loops": [750, 1400, 2200, 3200, 4500],
		"horn": "coupe", "door": "coupe", "starter": "diesel", "pitch": 1.00, "tone": 6000.0,
	},
	# Peugeot 505 GRD, 2.5 litres and 76 hp: 150 km/h, 18 s to 100.
	"peugeot505_taxi": {
		"model": "peugeot505_taxi", "seat": Vector3(-0.365, 0.50, 0.19), "back_seat": Vector3(0.33, 0.46, 0.95), "lamps": 0.59,
		"length": 4.52, "body_z": 0.163, "width": 1.716, "body_h": 0.74, "clearance": 0.19,
		"cabin_front": -0.60, "cabin_rear": 1.50, "cabin_h": 0.485,
		"wheelbase": 2.743, "track": 1.45, "wheel_r": 0.305,
		"rest": 0.34, "sag": 0.11, "com_h": 0.37, "mass": 1290.0, "engine": 4800.0, "power": 94500.0, "top": 42.6,
		"front": 0.57, "grip_f": 1.14, "grip_r": 1.1, "slip": 0.12, "hold": 0.92, "traction": 0.85, "handbrake": 0.45, "drive": "rwd",
		"steer": 36.0, "wheel": 2.4, "level": 0.42, "damp": 0.4, "brake": 9.6, "swing": 1.04,
		"idle": 750.0, "redline": 4800.0, "gears": [10.8, 19.5, 30.0, 43.5],
		"sound": "diesel4", "loops": [750, 1400, 2200, 3200, 4500],
		"horn": "coupe", "door": "coupe", "starter": "diesel", "pitch": 1.03, "tone": 5600.0,
	},
	# Mercedes-Benz 240 D, 72 hp: 144 km/h, 22 s to 100.
	"w123_taxi": {
		"model": "w123_taxi", "seat": Vector3(-0.361, 0.495, 0.068), "back_seat": Vector3(0.33, 0.45, 0.88), "lamps": 0.53,
		"length": 4.75, "body_z": 0.176, "width": 1.786, "body_h": 0.756, "clearance": 0.2,
		"cabin_front": -0.58, "cabin_rear": 1.42, "cabin_h": 0.442,
		"wheelbase": 2.795, "track": 1.456, "wheel_r": 0.308, "painted_hubs": true,
		"rest": 0.340, "sag": 0.115, "com_h": 0.39, "mass": 1400.0, "engine": 4950.0, "power": 91500.0, "top": 41.0,
		"front": 0.56, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.125, "hold": 0.93, "traction": 0.8, "handbrake": 0.48, "drive": "rwd",
		"steer": 36.0, "wheel": 2.1, "level": 0.42, "damp": 0.44, "brake": 10.0, "swing": 1.08,
		"idle": 720.0, "redline": 4700.0, "gears": [10.2, 18.5, 28.5, 42.0],
		"sound": "diesel4", "loops": [750, 1400, 2200, 3200, 4500],
		"horn": "german", "door": "german", "starter": "diesel", "pitch": 0.97, "tone": 5400.0,
	},
	# Peugeot J7 panel van
	"j7": {
		"model": "j7", "seat": Vector3(-0.47, 0.965, -1.25), "lamps": 0.748,
		"length": 4.725, "body_z": -0.09, "width": 2, "body_h": 1.090, "clearance": 0.2,
		"cabin_front": -2.12, "cabin_rear": 2.2, "cabin_h": 0.95,
		"wheelbase": 2.5, "track": 1.6, "wheel_r": 0.32,
		"rest": 0.346, "sag": 0.121, "com_h": 0.47, "mass": 1670.0, "engine": 7310.0, "power": 83500.0, "top": 34.4,
		"front": 0.55, "grip_f": 1.0, "grip_r": 0.98, "slip": 0.15, "hold": 0.95, "traction": 0.82, "handbrake": 0.5, "drive": "fwd",
		"steer": 33.0, "wheel": 1.6, "level": 0.22, "damp": 0.36, "brake": 7.8, "swing": 1.05,
		"lean": 0.03, "door_at": Vector2(-1.0, -1.2), "sliding_doors": [-1, 1],
		"idle": 850.0, "redline": 5400.0, "gears": [9.0, 17.0, 25.0, 38.0],
		"sound": "xc4", "loops": [800, 1500, 2300, 3300, 5200],
		"horn": "van", "door": "van", "starter": "coupe", "pitch": 0.92, "tone": 4600.0,
	},
	# Renault 5 TL
	"renault5": {
		"model": "renault5", "seat": Vector3(-0.311, 0.468, 0.15), "lamps": 0.495,
		"length": 3.49, "body_z": 0.03, "width": 1.525, "body_h": 0.67, "clearance": 0.2,
		"cabin_front": -0.5, "cabin_rear": 1.45, "cabin_h": 0.53,
		"wheelbase": 2.419, "track": 1.267, "wheel_r": 0.279,
		"rest": 0.335, "sag": 0.11, "com_h": 0.328, "mass": 765.0, "engine": 4090.0, "power": 47400.0, "top": 38.1,
		"front": 0.6, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.125, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.5, "level": 0.42, "damp": 0.4, "brake": 9.3, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [10.0, 18.0, 28.0, 42.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.03, "tone": 5100.0,
	},
	# Renault 9 GTL
	"renault9": {
		"model": "renault9", "seat": Vector3(-0.339, 0.507, 0.1), "lamps": 0.505,
		"length": 4.113, "body_z": 0.07, "width": 1.63, "body_h": 0.75, "clearance": 0.2,
		"cabin_front": -0.48, "cabin_rear": 1.16, "cabin_h": 0.44,
		"wheelbase": 2.477, "track": 1.364, "wheel_r": 0.285,
		"rest": 0.326, "sag": 0.101, "com_h": 0.34, "mass": 875.0, "engine": 4850.0, "power": 59500.0, "top": 43.3,
		"front": 0.61, "grip_f": 1.14, "grip_r": 1.11, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.4, "level": 0.46, "damp": 0.4, "brake": 9.6, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 19.0, 28.0, 38.0, 49.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.98, "tone": 4600.0,
	},
	# Renault 11 GTL
	"renault11": {
		"model": "renault11", "seat": Vector3(-0.339, 0.507, 0.1), "lamps": 0.5,
		"length": 3.977, "body_z": 0.0, "width": 1.63, "body_h": 0.75, "clearance": 0.2,
		"cabin_front": -0.48, "cabin_rear": 1.42, "cabin_h": 0.44,
		"wheelbase": 2.483, "track": 1.364, "wheel_r": 0.285,
		"rest": 0.323, "sag": 0.098, "com_h": 0.336, "mass": 915.0, "engine": 5070.0, "power": 62200.0, "top": 43.9,
		"front": 0.61, "grip_f": 1.14, "grip_r": 1.11, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.5, "level": 0.46, "damp": 0.4, "brake": 9.6, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 29.0, 39.0, 50.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 0.97, "tone": 4700.0,
	},
	# Saab 99 GL
	"saab99": {
		"model": "saab99", "seat": Vector3(-0.345, 0.482, 0.124), "lamps": 0.46,
		"length": 4.456, "body_z": 0.072, "width": 1.63, "body_h": 0.712, "clearance": 0.2,
		"cabin_front": -0.62, "cabin_rear": 1.31, "cabin_h": 0.49,
		"wheelbase": 2.473, "track": 1.412, "wheel_r": 0.312,
		"rest": 0.330, "sag": 0.105, "com_h": 0.35, "mass": 1120.0, "engine": 6660.0, "power": 73900.0, "top": 46.1,
		"front": 0.61, "grip_f": 1.18, "grip_r": 1.15, "slip": 0.11, "hold": 0.92, "traction": 0.85, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.4, "level": 0.55, "damp": 0.46, "brake": 10.4, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [13.0, 23.0, 34.0, 51.0],
		"sound": "tourer4", "loops": [800, 1500, 2300, 3300, 5400],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 1.03, "tone": 4500.0, "crackle": 0.15,
	},
	# Volkswagen Golf Mk I CL
	"golf1": {
		"model": "golf1", "seat": Vector3(-0.332, 0.458, 0.095), "lamps": 0.545,
		"length": 3.725, "body_z": -0.072, "width": 1.61, "body_h": 0.671, "clearance": 0.2,
		"cabin_front": -0.47, "cabin_rear": 1.47, "cabin_h": 0.51,
		"wheelbase": 2.4, "track": 1.376, "wheel_r": 0.285,
		"rest": 0.318, "sag": 0.093, "com_h": 0.316, "mass": 810.0, "engine": 4880.0, "power": 51800.0, "top": 42.2,
		"front": 0.62, "grip_f": 1.22, "grip_r": 1.17, "slip": 0.1, "hold": 0.92, "traction": 0.82, "handbrake": 0.4, "drive": "fwd",
		"steer": 36.0, "wheel": 2.9, "level": 0.62, "damp": 0.48, "brake": 10.0, "swing": 0.97,
		"idle": 850.0, "redline": 6100.0, "gears": [11.0, 20.0, 30.0, 46.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "german", "door": "german", "starter": "small", "pitch": 0.99, "tone": 4900.0, "crackle": 0.15,
	},
	# A small, simple French four-door of the 1970s: slow, narrow and very softly sprung, so it leans in corners.
	"rolltop": {
		"model": "rolltop", "seat": Vector3(-0.315, 0.56, 0.12), "lamps": 0.425, "stray": 0.1,
		"length": 3.84, "width": 1.48, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.3, "cabin_rear": 1.45, "cabin_h": 0.6, "wheelbase": 2.4, "track": 1.26, "wheel_r": 0.295,
		"rest": 0.36, "sag": 0.14, "com_h": 0.36, "mass": 610.0, "engine": 2870.0, "power": 32900.0, "top": 33.3,
		"front": 0.58, "grip_f": 1.06, "grip_r": 1.03, "slip": 0.16, "hold": 0.96, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 36.0, "wheel": 1.9, "level": 0.12, "damp": 0.28, "brake": 8.2, "swing": 1.0,
		"idle": 850.0, "redline": 5900.0, "gears": [8.5, 17.0, 26.0, 42.0],
		"sound": "rolltop", "loops": [850, 1500, 2500, 3900, 5600],
		"horn": "rolltop", "door": "rolltop", "starter": "rolltop", "pitch": 1.0, "tone": 5200.0,
	},
	# European Mk1 Fiesta 1.1 L, a light three-door with short gearing.
	"fiesta": {
		"model": "fiesta", "seat": Vector3(-0.322, 0.431, 0.078), "lamps": 0.562,
		"length": 3.65, "body_z": 0.025, "width": 1.567, "body_h": 0.663, "clearance": 0.187,
		"cabin_front": -0.43, "cabin_rear": 1.39, "cabin_h": 0.51, "wheelbase": 2.286, "track": 1.328, "wheel_r": 0.262,
		"rest": 0.31, "sag": 0.098, "com_h": 0.319, "mass": 725.0, "engine": 4190.0, "power": 45000.0, "top": 39.4,
		"front": 0.62, "grip_f": 1.17, "grip_r": 1.13, "slip": 0.105, "hold": 0.92, "traction": 0.82, "handbrake": 0.4, "drive": "fwd",
		"steer": 34.0, "wheel": 3.1, "level": 0.52, "damp": 0.44, "brake": 9.6, "swing": 0.95,
		"idle": 850.0, "redline": 6200.0, "gears": [10.8, 18.8, 28.0, 42.5],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "small", "door": "light", "starter": "small", "pitch": 1.05, "tone": 5400.0,
	},
	# Ford Escort 1.3 GL of 1982: 69 hp in 870 kg, a car that revs gladly and turns in at once, on springs that hop over the cobbles. 157 km/h, 12.8 s to 100.
	"escort": {
		"model": "escort", "seat": Vector3(-0.34, 0.445, 0.17), "lamps": 0.515,
		"length": 3.96, "body_z": 0.065, "width": 1.64, "body_h": 0.69, "clearance": 0.195,
		"cabin_front": -0.45, "cabin_rear": 1.6, "cabin_h": 0.48,
		"wheelbase": 2.393, "track": 1.39, "track_rear": 1.43, "wheel_r": 0.285,
		"rest": 0.316, "sag": 0.09, "com_h": 0.32, "mass": 870.0, "engine": 5300.0, "power": 61000.0, "top": 44.4,
		"front": 0.61, "grip_f": 1.21, "grip_r": 1.16, "slip": 0.1, "hold": 0.92, "traction": 0.82, "handbrake": 0.4, "drive": "fwd",
		"steer": 35.0, "wheel": 3.0, "level": 0.58, "damp": 0.36, "brake": 9.9, "swing": 0.98,
		"idle": 850.0, "redline": 6300.0, "gears": [12.0, 21.5, 32.0, 48.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "german", "door": "german", "starter": "small", "pitch": 1.03, "tone": 5300.0, "crackle": 0.1,
	},
	# Citroen GS 1220 Club. Long, soft suspension travel with roll control.
	"gs": {
		"model": "gs", "seat": Vector3(-0.332, 0.425, 0.09), "lamps": 0.535,
		"length": 4.12, "width": 1.608, "body_h": 0.7, "clearance": 0.184,
		"cabin_front": -0.5, "cabin_rear": 1.39, "cabin_h": 0.465, "wheelbase": 2.55, "track": 1.354, "wheel_r": 0.306,
		"rest": 0.36, "sag": 0.135, "com_h": 0.34, "mass": 855.0, "engine": 4850.0, "power": 53000.0, "top": 41.9,
		"front": 0.62, "grip_f": 1.15, "grip_r": 1.12, "slip": 0.12, "hold": 0.94, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.5, "level": 0.24, "damp": 0.32, "brake": 10.4, "swing": 1.0,
		"idle": 850.0, "redline": 6800.0, "gears": [11.5, 20.5, 31.0, 46.5],
		"sound": "flat4", "loops": [850, 1600, 2600, 4200, 6400],
		"horn": "coupe", "door": "coupe", "starter": "small", "pitch": 1.0, "tone": 5600.0, "crackle": 0.15,
	},
	# Peugeot 504 GL 2.0. The boot extends 28 cm farther past its axle than the nose.
	"peugeot504": {
		"model": "peugeot504", "seat": Vector3(-0.36, 0.47, 0.12), "lamps": 0.55,
		"length": 4.51, "body_z": 0.145, "width": 1.69, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.59, "cabin_rear": 1.45, "cabin_h": 0.50, "wheelbase": 2.74, "track": 1.42, "track_rear": 1.36, "wheel_r": 0.306,
		"rest": 0.34, "sag": 0.115, "com_h": 0.38, "mass": 1230.0, "engine": 5060.0, "power": 110700.0, "top": 45.6,
		"front": 0.53, "grip_f": 1.09, "grip_r": 1.06, "slip": 0.13, "hold": 0.94, "traction": 0.85, "handbrake": 0.45, "drive": "rwd",
		"steer": 36.0, "wheel": 2.2, "level": 0.34, "damp": 0.34, "brake": 9.4, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [12.5, 22.0, 33.5, 48.0],
		"sound": "xc4", "loops": [800, 1500, 2300, 3300, 5200],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.00, "tone": 4400.0,
	},
	# A French sports coupe of the early 1970s: light, low and front-wheel driven.
	"coupe": {
		"model": "coupe", "seat": Vector3(-0.345, 0.42, 0.21), "lamps": 0.51,
		"length": 4.26, "width": 1.64, "body_h": 0.63, "clearance": 0.2,
		"cabin_front": -0.55, "cabin_rear": 1.5, "cabin_h": 0.47, "wheelbase": 2.44, "track": 1.38, "wheel_r": 0.293,
		"rest": 0.3, "com_h": 0.33, "mass": 1055.0, "engine": 6700.0, "power": 76000.0, "top": 49.4,
		"front": 0.62, "grip_f": 1.24, "grip_r": 1.2, "slip": 0.1, "hold": 0.91, "traction": 0.85, "handbrake": 0.42, "drive": "fwd",
		"steer": 36.0, "wheel": 2.8, "level": 0.64, "damp": 0.5, "brake": 10.4, "swing": 1.0,
		"idle": 850.0, "redline": 6500.0, "gears": [13.5, 22.5, 32.0, 43.0, 55.0],
		"sound": "coupe", "loops": [850, 1600, 2700, 3800, 6100],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.0, "tone": 6000.0, "crackle": 0.45,
	},
	# 1983 Talbot Solara 1.6 GLS. Uses the touring four-cylinder samples.
	"solara": {
		"model": "solara", "seat": Vector3(-0.35, 0.46, 0.12), "lamps": 0.49,
		"length": 4.393, "width": 1.68, "body_h": 0.7, "clearance": 0.2,
		"cabin_front": -0.57, "cabin_rear": 1.28, "cabin_h": 0.49, "wheelbase": 2.604, "track": 1.412, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.105, "com_h": 0.365, "mass": 1060.0, "engine": 5670.0, "power": 74200.0, "top": 45.3,
		"front": 0.6, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.3, "level": 0.42, "damp": 0.4, "brake": 9.5, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [12.0, 21.0, 30.0, 41.0, 54.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.94, "tone": 4600.0,
	},
	# Talbot Horizon GL of 1982: the engine of the Solara with 1,442 cc and 65 hp, on long and soft torsion bars. It leans and pushes wide early.
	"horizon": {
		"model": "horizon", "seat": Vector3(-0.335, 0.44, 0.06), "lamps": 0.495,
		"length": 3.932, "body_z": 0.016, "width": 1.65, "body_h": 0.735, "clearance": 0.2,
		"cabin_front": -0.48, "cabin_rear": 1.5, "cabin_h": 0.49,
		"wheelbase": 2.52, "track": 1.412, "track_rear": 1.398, "wheel_r": 0.277,
		"rest": 0.33, "sag": 0.108, "com_h": 0.35, "mass": 960.0, "engine": 5180.0, "power": 63800.0, "top": 43.1,
		"front": 0.62, "grip_f": 1.12, "grip_r": 1.1, "slip": 0.125, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.3, "level": 0.4, "damp": 0.38, "brake": 9.5, "swing": 1.0,
		"idle": 850.0, "redline": 6000.0, "gears": [12.0, 21.0, 32.0, 47.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.95, "tone": 4500.0,
	},
	# An American luxury four-door of the early 1980s: long, heavy and soft.
	"landau": {
		"model": "landau", "seat": Vector3(-0.38, 0.53, 0.17), "lamps": 0.6,
		"length": 5.56, "body_z": 0.118, "width": 1.96, "body_h": 0.75, "clearance": 0.21,
		"cabin_front": -0.6, "cabin_rear": 1.6, "cabin_h": 0.46, "wheelbase": 2.98, "track": 1.57, "wheel_r": 0.34,
		"rest": 0.35, "sag": 0.14, "com_h": 0.42, "mass": 1830.0, "engine": 6950.0, "power": 153700.0, "top": 46.1,
		"front": 0.57, "grip_f": 1.09, "grip_r": 1.07, "slip": 0.155, "hold": 0.94, "traction": 0.85, "handbrake": 0.5, "drive": "rwd",
		"steer": 38.0, "wheel": 1.7, "level": 0.2, "damp": 0.28, "brake": 8.3, "swing": 1.1,
		"idle": 650.0, "redline": 4600.0, "gears": [17.0, 29.0, 45.0, 66.0],
		"sound": "landau", "loops": [650, 1050, 1500, 2100, 3700],
		"horn": "landau", "door": "landau", "starter": "landau", "pitch": 1.0, "tone": 4800.0,
	},
	# Alfasud Super 1.3: a water-cooled flat four ahead of the front wheels, a low bonnet and sharp steering.
	"alfasud": {
		"model": "alfasud", "seat": Vector3(-0.33, 0.435, 0.12), "lamps": 0.495,
		"length": 3.912, "body_z": -0.007, "width": 1.59, "body_h": 0.7, "clearance": 0.19,
		"cabin_front": -0.55, "cabin_rear": 1.35, "cabin_h": 0.48,
		"wheelbase": 2.455, "track": 1.384, "track_rear": 1.36, "wheel_r": 0.281,
		"rest": 0.315, "sag": 0.09, "com_h": 0.32, "mass": 870.0, "engine": 5130.0, "power": 58500.0, "top": 44.4,
		"front": 0.61, "grip_f": 1.22, "grip_r": 1.18, "slip": 0.1, "hold": 0.92, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.8, "level": 0.52, "damp": 0.46, "brake": 10.2, "swing": 0.95,
		"idle": 900.0, "redline": 6500.0, "gears": [12.5, 21.5, 32.0, 47.0],
		"sound": "boxer4", "loops": [900, 1700, 2800, 4200, 6000],
		"horn": "italian", "door": "light", "starter": "small", "pitch": 1.0, "tone": 5800.0, "crackle": 0.25,
	},
	# Citroën Type H: corrugated steel around the engine and gearbox of the Traction, front-wheel drive, no hurry.
	"typeh": {
		"model": "typeh", "seat": Vector3(-0.43, 0.935, -1.005), "lamps": 0.555,
		"length": 4.25, "body_z": -0.22, "width": 1.96, "body_h": 1.10, "clearance": 0.22,
		"cabin_front": -1.65, "cabin_rear": 1.76, "cabin_h": 0.90,
		"wheelbase": 2.50, "track": 1.61, "track_rear": 1.65, "wheel_r": 0.345,
		"rest": 0.365, "sag": 0.12, "com_h": 0.50, "mass": 1500.0, "engine": 6270.0, "power": 86500.0, "top": 32.0,
		"front": 0.57, "grip_f": 0.98, "grip_r": 0.96, "slip": 0.155, "hold": 0.95, "traction": 0.82, "handbrake": 0.5, "drive": "fwd",
		"steer": 33.0, "wheel": 1.5, "level": 0.2, "damp": 0.34, "brake": 7.4, "swing": 1.05,
		"lean": 0.05, "door_at": Vector2(-1.0, -1.0),
		"idle": 750.0, "redline": 4300.0, "gears": [9.0, 19.5, 37.0],
		"sound": "xc4", "loops": [800, 1500, 2300, 3300, 5200],
		"horn": "van", "door": "van", "starter": "coupe", "pitch": 0.86, "tone": 4200.0,
	},
	# Porsche 911 SC Targa: 204 hp from an air-cooled flat six behind the rear axle.
	"porsche911": {
		"model": "porsche911", "seat": Vector3(-0.345, 0.365, 0.235), "lamps": 0.60,
		"length": 4.291, "body_z": 0.08, "width": 1.652, "body_h": 0.66, "clearance": 0.13,
		"cabin_front": -0.48, "cabin_rear": 1.30, "cabin_h": 0.46,
		"wheelbase": 2.272, "track": 1.369, "track_rear": 1.379, "wheel_r": 0.318,
		"rest": 0.285, "sag": 0.07, "com_h": 0.31, "mass": 1180.0, "engine": 8260.0, "power": 107500.0, "top": 65.3,
		"front": 0.4, "grip_f": 1.38, "grip_r": 1.42, "slip": 0.085, "hold": 0.88, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 33.0, "wheel": 3.3, "level": 0.8, "damp": 0.55, "brake": 12.4, "swing": 0.95,
		"idle": 900.0, "redline": 6900.0, "gears": [17.0, 28.5, 40.5, 52.5, 66.0],
		"sound": "flat6", "loops": [900, 1650, 2700, 3900, 6100],
		"horn": "german", "door": "german", "starter": "six", "pitch": 1.05, "tone": 6600.0, "crackle": 0.60,
	},
	# The same car with its roof taken off.
	"porsche911_open": {
		"model": "porsche911_open", "seat": Vector3(-0.345, 0.365, 0.235), "lamps": 0.60,
		"length": 4.291, "body_z": 0.08, "width": 1.652, "body_h": 0.66, "clearance": 0.13,
		"cabin_front": -0.48, "cabin_rear": 1.30, "cabin_h": 0.46,
		"wheelbase": 2.272, "track": 1.369, "track_rear": 1.379, "wheel_r": 0.318,
		"rest": 0.285, "sag": 0.07, "com_h": 0.31, "mass": 1180.0, "engine": 8260.0, "power": 107500.0, "top": 65.3,
		"front": 0.4, "grip_f": 1.38, "grip_r": 1.42, "slip": 0.085, "hold": 0.88, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 33.0, "wheel": 3.3, "level": 0.8, "damp": 0.55, "brake": 12.4, "swing": 0.95,
		"idle": 900.0, "redline": 6900.0, "gears": [17.0, 28.5, 40.5, 52.5, 66.0],
		"sound": "flat6", "loops": [900, 1650, 2700, 3900, 6100],
		"horn": "german", "door": "german", "starter": "six", "pitch": 1.05, "tone": 6600.0, "crackle": 0.60,
	},
	# Renault PR 180 of the RATP, 1983: 18 m, a joint in the middle and room for 150. `length` is that of the front part, as far
	# forward as back from the middle between its axles; behind the joint goes "pr180_rear".
	"pr180": {
		"model": "pr180", "rear": "pr180_rear", "seat": Vector3(-0.56, 1.19, -4.10), "lamps": 0.81,
		"length": 10.88, "body_z": 0.0, "cut": 1.54, "width": 2.50, "body_h": 1.12, "clearance": 0.28,
		"cabin_front": -5.10, "cabin_rear": 3.88, "cabin_h": 1.54,
		"wheelbase": 5.60, "track": 2.09, "wheel_r": 0.488,
		"rest": 0.50, "sag": 0.16, "com_h": 0.80, "mass": 15000.0, "engine": 34500.0, "power": 215000.0, "top": 17.6,
		"front": 0.4, "grip_f": 1.0, "grip_r": 1.0, "slip": 0.08, "hold": 0.95, "traction": 0.6, "handbrake": 0.5, "drive": "rwd",
		"steer": 42.0, "wheel": 0.9, "level": 0.5, "damp": 0.45, "brake": 6.6, "swing": 1.0,
		"lean": 0.06, "door_at": Vector2(1.0, -4.40),
		"idle": 550.0, "redline": 2400.0, "gears": [4.5, 8.0, 13.5, 21.0],
		"sound": "bus", "loops": [560, 950, 1400, 1900, 2500],
		"horn": "van", "door": "bus", "starter": "bus", "pitch": 0.94, "tone": 4800.0,
	},
	# Mercedes-Benz 220 D (W115): 60 hp from a diesel in a heavy saloon that never wears out.
	"w115": {
		"model": "w115", "seat": Vector3(-0.36, 0.49, 0.06), "lamps": 0.68,
		"length": 4.67, "body_z": 0.19, "width": 1.77, "body_h": 0.75, "clearance": 0.20,
		"cabin_front": -0.64, "cabin_rear": 1.45, "cabin_h": 0.49,
		"wheelbase": 2.75, "track": 1.445, "wheel_r": 0.318, "painted_hubs": true,
		"rest": 0.345, "sag": 0.12, "com_h": 0.39, "mass": 1370.0, "engine": 4620.0, "power": 73900.0, "top": 38.5,
		"front": 0.56, "grip_f": 1.08, "grip_r": 1.05, "slip": 0.135, "hold": 0.94, "traction": 0.8, "handbrake": 0.48, "drive": "rwd",
		"steer": 37.0, "wheel": 2.0, "level": 0.36, "damp": 0.38, "brake": 9.4, "swing": 1.08,
		"idle": 750.0, "redline": 4500.0, "gears": [10.5, 18.5, 28.0, 41.0],
		"sound": "diesel4", "loops": [750, 1400, 2200, 3200, 4500],
		"horn": "german", "door": "german", "starter": "diesel", "pitch": 0.85, "tone": 4200.0,
	},
	# Volkswagen 1300 of the 1972 model year: an air-cooled flat four behind the rear axle.
	"beetle": {
		"model": "beetle", "seat": Vector3(-0.31, 0.49, 0.06), "lamps": 0.521,
		"length": 4.03, "body_z": 0.085, "width": 1.55, "body_h": 0.72, "clearance": 0.20,
		"cabin_front": -0.56, "cabin_rear": 1.25, "cabin_h": 0.57,
		"wheelbase": 2.40, "track": 1.31, "track_rear": 1.35, "wheel_r": 0.322,
		"rest": 0.332, "sag": 0.11, "com_h": 0.37, "mass": 820.0, "engine": 3510.0, "power": 48700.0, "top": 35.5,
		"front": 0.41, "grip_f": 1.04, "grip_r": 1.02, "slip": 0.145, "hold": 0.92, "traction": 0.78, "handbrake": 0.42, "drive": "rwd",
		"steer": 35.0, "wheel": 2.3, "level": 0.4, "damp": 0.38, "brake": 8.2, "swing": 0.98,
		"idle": 800.0, "redline": 4700.0, "gears": [9.5, 17.5, 27.0, 40.0],
		"sound": "vw4", "loops": [800, 1400, 2000, 2900, 4300],
		"horn": "rolltop", "door": "light", "starter": "rolltop", "pitch": 0.90, "tone": 5000.0,
	},
	# Volvo 245 DL: an estate as long as a room, with rear-wheel drive and a live axle.
	"volvo245": {
		"model": "volvo245", "seat": Vector3(-0.36, 0.48, 0.08), "lamps": 0.476,
		"length": 4.79, "body_z": 0.138, "width": 1.71, "body_h": 0.74, "clearance": 0.20,
		"cabin_front": -0.62, "cabin_rear": 2.20, "cabin_h": 0.51,
		"wheelbase": 2.64, "track": 1.37, "track_rear": 1.36, "wheel_r": 0.315,
		"rest": 0.34, "sag": 0.11, "com_h": 0.38, "mass": 1310.0, "engine": 5330.0, "power": 136900.0, "top": 45.0,
		"front": 0.52, "grip_f": 1.1, "grip_r": 1.07, "slip": 0.13, "hold": 0.93, "traction": 0.82, "handbrake": 0.46, "drive": "rwd",
		"steer": 39.0, "wheel": 2.1, "level": 0.4, "damp": 0.4, "brake": 9.6, "swing": 1.08,
		"idle": 850.0, "redline": 6000.0, "gears": [12.5, 22.5, 34.0, 48.5],
		"sound": "tourer4", "loops": [800, 1500, 2300, 3300, 5400],
		"horn": "german", "door": "german", "starter": "coupe", "pitch": 0.96, "tone": 4500.0,
	},
	# Audi 80 GL 1.6 of the 1983 model year: the engine of the Golf family lengthways ahead of the front axle.
	"audi80": {
		"model": "audi80", "seat": Vector3(-0.35, 0.45, 0.08), "lamps": 0.50,
		"length": 4.383, "body_z": 0.04, "width": 1.682, "body_h": 0.685, "clearance": 0.19,
		"cabin_front": -0.60, "cabin_rear": 1.35, "cabin_h": 0.49,
		"wheelbase": 2.541, "track": 1.40, "track_rear": 1.42, "wheel_r": 0.286,
		"rest": 0.32, "sag": 0.097, "com_h": 0.335, "mass": 950.0, "engine": 5550.0, "power": 62700.0, "top": 44.4,
		"front": 0.63, "grip_f": 1.17, "grip_r": 1.13, "slip": 0.115, "hold": 0.92, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 36.0, "wheel": 2.6, "level": 0.5, "damp": 0.44, "brake": 10.0, "swing": 1.0,
		"idle": 850.0, "redline": 6000.0, "gears": [12.0, 21.5, 32.5, 48.0],
		"sound": "small4", "loops": [850, 1500, 2500, 3900, 5900],
		"horn": "german", "door": "german", "starter": "small", "pitch": 0.95, "tone": 4700.0,
	},
	# Renault Estafette 800 (R2136), 1973 to 1980: the Cléon engine between the front seats and a flat floor behind.
	"estafette": {
		"model": "estafette", "seat": Vector3(-0.44, 0.90, -1.13), "lamps": 0.507,
		"length": 4.09, "body_z": -0.155, "width": 1.80, "body_h": 1.06, "clearance": 0.20,
		"cabin_front": -1.85, "cabin_rear": 1.76, "cabin_h": 0.69,
		"wheelbase": 2.27, "track": 1.47, "track_rear": 1.51, "wheel_r": 0.313,
		"rest": 0.334, "sag": 0.115, "com_h": 0.45, "mass": 1200.0, "engine": 5030.0, "power": 64800.0, "top": 33.0,
		"front": 0.56, "grip_f": 1.0, "grip_r": 0.97, "slip": 0.15, "hold": 0.95, "traction": 0.82, "handbrake": 0.48, "drive": "fwd",
		"steer": 34.0, "wheel": 1.7, "level": 0.22, "damp": 0.36, "brake": 8.0, "swing": 1.03,
		"lean": 0.06, "door_at": Vector2(-1.0, -1.25), "sliding_doors": [-1],
		"idle": 800.0, "redline": 5400.0, "gears": [8.5, 16.0, 25.0, 37.5],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "van", "door": "van", "starter": "small", "pitch": 0.95, "tone": 4600.0,
	},
	# Mercedes-Benz 450 SEL 6.9 of 1979: 1.9 tonnes, 286 hp from 6.8 litres, three gears, and springs of oil and gas that keep it level in every bend.
	"w116": {
		"model": "w116", "seat": Vector3(-0.365, 0.500, 0.085), "lamps": 0.535,
		"length": 5.03, "body_z": 0.18, "width": 1.87, "body_h": 0.735, "clearance": 0.2,
		"cabin_front": -0.64, "cabin_rear": 1.66, "cabin_h": 0.445,
		"wheelbase": 2.96, "track": 1.521, "track_rear": 1.505, "wheel_r": 0.308,
		"rest": 0.330, "sag": 0.105, "com_h": 0.38, "mass": 1935.0, "engine": 11300.0, "power": 246000.0, "top": 62.5,
		"front": 0.53, "grip_f": 1.20, "grip_r": 1.18, "slip": 0.115, "hold": 0.92, "traction": 0.85, "handbrake": 0.47, "drive": "rwd",
		"steer": 36.0, "wheel": 2.2, "level": 0.72, "damp": 0.50, "brake": 10.4, "swing": 1.1,
		"idle": 650.0, "redline": 5300.0, "gears": [26.0, 43.0, 66.0],
		"sound": "landau", "loops": [650, 1050, 1500, 2100, 3700], "horn": "german", "door": "german", "starter": "landau", "pitch": 1.08, "tone": 4800.0, "crackle": 0.25,
	},
	# Bentley Mulsanne of 1984: the Corniche's 6.75 litres in a saloon of 2.35 tonnes, with the weight well spread, soft self-levelling springs and light steering.
	"mulsanne": {
		"model": "mulsanne", "seat": Vector3(-0.375, 0.570, 0.09), "lamps": 0.56,
		"length": 5.27, "body_z": 0.144, "width": 1.87, "body_h": 0.80, "clearance": 0.2,
		"cabin_front": -0.70, "cabin_rear": 1.72, "cabin_h": 0.500,
		"wheelbase": 3.061, "track": 1.550, "track_rear": 1.555, "wheel_r": 0.338,
		"rest": 0.34, "sag": 0.12, "com_h": 0.43, "mass": 2350.0, "engine": 11000.0, "power": 262000.0, "top": 56.7,
		"front": 0.52, "grip_f": 1.08, "grip_r": 1.06, "slip": 0.15, "hold": 0.94, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 38.0, "wheel": 1.8, "level": 0.34, "damp": 0.32, "brake": 9.3, "swing": 1.12, "painted_hubs": true,
		"idle": 600.0, "redline": 4600.0, "gears": [20.5, 34.0, 60.0],
		"sound": "hush8", "loops": [600, 1000, 1400, 2000, 3500],
		"horn": "landau", "door": "landau", "starter": "landau", "pitch": 1.0, "tone": 4300.0,
	},
	# Ferrari 275 GTB of 1965: 280 horsepower in 1.2 tonnes, the gearbox at the rear axle for an even balance, and the narrow tyres of its time, which let go early and softly.
	"f275": {
		"model": "f275", "seat": Vector3(-0.36, 0.330, 0.44), "lamps": 0.59,
		"length": 4.31, "body_z": 0.12, "width": 1.745, "body_h": 0.76, "clearance": 0.14,
		"cabin_front": -0.20, "cabin_rear": 1.50, "cabin_h": 0.330,
		"wheelbase": 2.400, "track": 1.377, "track_rear": 1.393, "wheel_r": 0.330,
		"rest": 0.28, "sag": 0.075, "com_h": 0.32, "mass": 1240.0, "engine": 7800.0, "power": 145000.0, "top": 68.0,
		"front": 0.49, "grip_f": 1.28, "grip_r": 1.32, "slip": 0.105, "hold": 0.92, "traction": 0.83, "handbrake": 0.5, "drive": "rwd",
		"steer": 34.0, "wheel": 2.9, "level": 0.66, "damp": 0.48, "brake": 11.4, "swing": 0.94,
		"idle": 950.0, "redline": 7600.0, "gears": [21.0, 31.5, 42.5, 55.0, 71.0],
		"sound": "colombo", "loops": [950, 1650, 2700, 4300, 6700],
		"horn": "italian", "door": "coupe", "starter": "exotic", "gas": 0.8, "pitch": 1.0, "tone": 5600.0, "crackle": 0.7,
	},
	# Rolls-Royce Corniche convertible with its hood up: 6.75 litres, 2.2 tonnes and self-levelling springs.
	"corniche": {
		"model": "corniche", "seat": Vector3(-0.375, 0.52, 0.09), "lamps": 0.495, "stray": 0.17,
		"length": 5.19, "body_z": 0.225, "width": 1.83, "body_h": 0.82, "clearance": 0.19,
		"cabin_front": -0.70, "cabin_rear": 1.54, "cabin_h": 0.525,
		"wheelbase": 3.061, "track": 1.52, "wheel_r": 0.345,
		"rest": 0.34, "sag": 0.12, "com_h": 0.42, "mass": 2200.0, "engine": 9370.0, "power": 246800.0, "top": 53.0,
		"front": 0.52, "grip_f": 1.1, "grip_r": 1.08, "slip": 0.15, "hold": 0.94, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 38.0, "wheel": 1.9, "level": 0.3, "damp": 0.3, "brake": 9.2, "swing": 1.1,
		"idle": 600.0, "redline": 4600.0, "gears": [19.0, 32.0, 56.0],
		"sound": "hush8", "loops": [600, 1000, 1400, 2000, 3500],
		"horn": "landau", "door": "landau", "starter": "landau", "pitch": 0.97, "tone": 4000.0,
	},
	# Rolls-Royce Camargue: the Corniche's engine and springs below a lower, wider coupé of steel by Pininfarina, 200 kg heavier and a little more settled.
	"camargue": {
		"model": "camargue", "seat": Vector3(-0.375, 0.480, 0.12), "lamps": 0.63,
		"length": 5.17, "body_z": 0.232, "width": 1.88, "body_h": 0.77, "clearance": 0.19,
		"cabin_front": -0.62, "cabin_rear": 1.52, "cabin_h": 0.505, "lining": 40,
		"wheelbase": 3.055, "track": 1.524, "track_rear": 1.514, "wheel_r": 0.342,
		"rest": 0.34, "sag": 0.12, "com_h": 0.41, "mass": 2400.0, "engine": 9900.0, "power": 256000.0, "top": 53.6,
		"front": 0.52, "grip_f": 1.1, "grip_r": 1.08, "slip": 0.15, "hold": 0.94, "traction": 0.85, "handbrake": 0.48, "drive": "rwd",
		"steer": 38.0, "wheel": 1.8, "level": 0.36, "damp": 0.32, "brake": 9.2, "swing": 1.14,
		"idle": 600.0, "redline": 4600.0, "gears": [19.0, 32.0, 56.6],
		"sound": "hush8", "loops": [600, 1000, 1400, 2000, 3500],
		"horn": "landau", "door": "landau", "starter": "landau", "pitch": 0.98, "tone": 3800.0,
	},
	# Renault Trafic T1000 as built from 1982 to 1986: the Estafette's successor, with the 1.4 of the Renault 5 set across the nose and front-wheel drive.
	"trafic": {
		"model": "trafic", "seat": Vector3(-0.47, 0.925, -0.93), "lamps": 0.68,
		"length": 4.335, "body_z": -0.03, "width": 1.905, "body_h": 1.07, "clearance": 0.19,
		"cabin_front": -1.40, "cabin_rear": 2.08, "cabin_h": 0.75,
		"wheelbase": 2.80, "track": 1.56, "track_rear": 1.52, "wheel_r": 0.315,
		"rest": 0.34, "sag": 0.115, "com_h": 0.45, "mass": 1300.0, "engine": 5810.0, "power": 71800.0, "top": 33.0,
		"front": 0.58, "grip_f": 1.03, "grip_r": 1.0, "slip": 0.14, "hold": 0.95, "traction": 0.82, "handbrake": 0.48, "drive": "fwd",
		"steer": 35.0, "wheel": 1.9, "level": 0.32, "damp": 0.38, "brake": 8.6, "swing": 1.03,
		"lean": 0.17, "door_at": Vector2(-1.0, -1.0),
		"idle": 800.0, "redline": 5600.0, "gears": [9.0, 16.0, 25.5, 39.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "van", "door": "van", "starter": "small", "pitch": 0.92, "tone": 4600.0,
	},
	# The same van in the service of SOS Dépannage. Two are parked in the city, on rue du Faubourg-Montmartre and at the gate of the zoo (ParisParking.ONE_OF_A_KIND).
	"trafic_sos": {
		"model": "trafic_sos", "livery": "livery_sos", "seat": Vector3(-0.47, 0.925, -0.93), "lamps": 0.68,
		"length": 4.335, "body_z": -0.03, "width": 1.905, "body_h": 1.07, "clearance": 0.19,
		"cabin_front": -1.40, "cabin_rear": 2.08, "cabin_h": 0.75,
		"wheelbase": 2.80, "track": 1.56, "track_rear": 1.52, "wheel_r": 0.315,
		"rest": 0.34, "sag": 0.115, "com_h": 0.45, "mass": 1300.0, "engine": 5810.0, "power": 71800.0, "top": 33.0,
		"front": 0.58, "grip_f": 1.03, "grip_r": 1.0, "slip": 0.14, "hold": 0.95, "traction": 0.82, "handbrake": 0.48, "drive": "fwd",
		"steer": 35.0, "wheel": 1.9, "level": 0.32, "damp": 0.38, "brake": 8.6, "swing": 1.03,
		"lean": 0.17, "door_at": Vector2(-1.0, -1.0),
		"idle": 800.0, "redline": 5600.0, "gears": [9.0, 16.0, 25.5, 39.0],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "van", "door": "van", "starter": "small", "pitch": 0.92, "tone": 4600.0,
	},
	# Ritmo Abarth 130 TC: a two-litre twin-cam with two double carburettors in a light three-door.
	"ritmo": {
		"model": "ritmo", "seat": Vector3(-0.335, 0.44, 0.14), "lamps": 0.54,
		"length": 4.014, "body_z": -0.055, "width": 1.663, "body_h": 0.715, "clearance": 0.165,
		"cabin_front": -0.60, "cabin_rear": 1.46, "cabin_h": 0.492,
		"wheelbase": 2.441, "track": 1.38, "track_rear": 1.336, "wheel_r": 0.289,
		"rest": 0.30, "sag": 0.078, "com_h": 0.315, "mass": 950.0, "engine": 6490.0, "power": 79500.0, "top": 54.2,
		"front": 0.64, "grip_f": 1.3, "grip_r": 1.25, "slip": 0.085, "hold": 0.9, "traction": 0.85, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 3.3, "level": 0.74, "damp": 0.55, "brake": 11.2, "swing": 0.96,
		"idle": 950.0, "redline": 6800.0, "gears": [14.5, 24.0, 34.0, 44.5, 57.0],
		"sound": "twincam", "loops": [950, 1700, 2800, 4300, 6300],
		"horn": "italian", "door": "light", "starter": "coupe", "pitch": 1.03, "tone": 6400.0, "crackle": 0.60,
	},
	# Peugeot J9 with the 2.3-litre diesel (closed van, 1981 to 1984): the J7's successor, front-wheel drive, sliding doors.
	"j9": {
		"model": "j9", "seat": Vector3(-0.47, 0.965, -1.173), "lamps": 0.664,
		"length": 4.64, "body_z": -0.04, "width": 2.02, "body_h": 1.09, "clearance": 0.20,
		"cabin_front": -2.02, "cabin_rear": 2.16, "cabin_h": 0.93,
		"wheelbase": 2.50, "track": 1.58, "track_rear": 1.72, "wheel_r": 0.34,
		"rest": 0.346, "sag": 0.121, "com_h": 0.47, "mass": 1750.0, "engine": 7460.0, "power": 94200.0, "top": 33.0,
		"front": 0.57, "grip_f": 1.0, "grip_r": 0.98, "slip": 0.15, "hold": 0.95, "traction": 0.82, "handbrake": 0.5, "drive": "fwd",
		"steer": 33.0, "wheel": 1.65, "level": 0.22, "damp": 0.36, "brake": 7.8, "swing": 1.06,
		"lean": 0.03, "door_at": Vector2(-1.0, -1.25), "sliding_doors": [-1, 1],
		"idle": 750.0, "redline": 4700.0, "gears": [8.0, 15.0, 24.0, 37.0],
		"sound": "diesel4", "loops": [750, 1400, 2200, 3200, 4500],
		"horn": "van", "door": "van", "starter": "diesel", "pitch": 0.88, "tone": 4500.0,
	},
	# Saviem SG2 (Super Goélette) as built around 1971 to 1976, the factory's panel van with the short wheelbase: a small lorry with its cab over the engine, rear-wheel drive and a diesel of 3.3 litres.
	"sg2": {
		"model": "sg2", "seat": Vector3(-0.44, 1.02, -1.31), "lamps": 0.65,
		"length": 4.90, "body_z": -0.06, "width": 1.98, "body_h": 1.14, "clearance": 0.29,
		"cabin_front": -2.25, "cabin_rear": 2.34, "cabin_h": 1.07,
		"wheelbase": 2.64, "track": 1.636, "track_rear": 1.63, "wheel_r": 0.35,
		"rest": 0.37, "sag": 0.12, "com_h": 0.54, "mass": 2140.0, "engine": 7820.0, "power": 122900.0, "top": 32.5,
		"front": 0.55, "grip_f": 1.1, "grip_r": 1.07, "slip": 0.155, "hold": 0.95, "traction": 0.84, "handbrake": 0.5, "drive": "rwd",
		"steer": 33.0, "wheel": 1.6, "level": 0.2, "damp": 0.34, "brake": 7.6, "swing": 1.06,
		"lean": 0.04, "door_at": Vector2(-1.0, -1.62),
		"idle": 750.0, "redline": 3600.0, "gears": [6.5, 12.5, 21.5, 34.5],
		"sound": "diesel4", "loops": [750, 1400, 2200, 3200, 4500],
		"horn": "van", "door": "van", "starter": "diesel", "pitch": 0.80, "tone": 4300.0,
	},
	# Talbot 1308 GT of 1979: the hatchback before the Solara, lighter at the rear, with twin carburettors and four gears.
	"talbot1308": {
		"model": "talbot1308", "seat": Vector3(-0.345, 0.46, 0.09), "lamps": 0.482,
		"length": 4.245, "body_z": 0.022, "width": 1.68, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.60, "cabin_rear": 1.50, "cabin_h": 0.49,
		"wheelbase": 2.604, "track": 1.415, "track_rear": 1.39, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.105, "com_h": 0.36, "mass": 1075.0, "engine": 5750.0, "power": 75500.0, "top": 46.4,
		"front": 0.59, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.35, "level": 0.4, "damp": 0.4, "brake": 9.5, "swing": 1.0,
		"idle": 900.0, "redline": 6300.0, "gears": [12.6, 21.6, 32.0, 47.5],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 1.0, "tone": 5000.0, "crackle": 0.2,
	},
	# Talbot 1510 GLS of 1981: the 1308 with the front of the Solara, its 1.6 litres of 88 hp and five gears. 166 km/h, 12.7 s to 100.
	"talbot1510": {
		"model": "talbot1510", "seat": Vector3(-0.345, 0.46, 0.09), "lamps": 0.466,
		"length": 4.279, "body_z": 0.003, "width": 1.68, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.60, "cabin_rear": 1.50, "cabin_h": 0.49,
		"wheelbase": 2.604, "track": 1.415, "track_rear": 1.39, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.105, "com_h": 0.36, "mass": 1080.0, "engine": 5760.0, "power": 75900.0, "top": 46.1,
		"front": 0.60, "grip_f": 1.12, "grip_r": 1.09, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.3, "level": 0.42, "damp": 0.4, "brake": 9.5, "swing": 1.0,
		"idle": 850.0, "redline": 6100.0, "gears": [12.0, 21.0, 30.5, 41.5, 54.5],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.95, "tone": 4500.0,
	},
	# The same as a taxi of 1980, a plain GL with 1.4 litres and four gears: the only one of the taxis that runs on petrol. 162 km/h, 13.5 s to 100 with nobody in the back.
	"talbot1510_taxi": {
		"model": "talbot1510_taxi", "seat": Vector3(-0.345, 0.46, 0.09), "back_seat": Vector3(0.32, 0.44, 0.86), "lamps": 0.466,
		"length": 4.279, "body_z": 0.003, "width": 1.68, "body_h": 0.71, "clearance": 0.2,
		"cabin_front": -0.60, "cabin_rear": 1.50, "cabin_h": 0.49,
		"wheelbase": 2.604, "track": 1.415, "track_rear": 1.39, "wheel_r": 0.298,
		"rest": 0.32, "sag": 0.11, "com_h": 0.365, "mass": 1110.0, "engine": 5500.0, "power": 72000.0, "top": 44.5,
		"front": 0.59, "grip_f": 1.10, "grip_r": 1.07, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 34.0, "wheel": 2.25, "level": 0.38, "damp": 0.38, "brake": 9.4, "swing": 1.0,
		"idle": 850.0, "redline": 6000.0, "gears": [12.4, 21.2, 31.5, 46.5],
		"sound": "cleon", "loops": [800, 1500, 2500, 3900, 5700],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.98, "tone": 4300.0,
	},
	# Renault 20 TS of 1981: the large five-door hatchback, soft and roomy, with the two-litre four it shares with the CX and five gears.
	"renault20": {
		"model": "renault20", "seat": Vector3(-0.36, 0.47, 0.115), "lamps": 0.595,
		"length": 4.52, "body_z": 0.0, "width": 1.73, "body_h": 0.74, "clearance": 0.2,
		"cabin_front": -0.62, "cabin_rear": 1.70, "cabin_h": 0.48,
		"wheelbase": 2.665, "track": 1.444, "track_rear": 1.436, "wheel_r": 0.285,
		"rest": 0.335, "sag": 0.12, "com_h": 0.355, "mass": 1257.0, "engine": 6550.0, "power": 86500.0, "top": 47.5,
		"front": 0.60, "grip_f": 1.14, "grip_r": 1.12, "slip": 0.12, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.3, "level": 0.32, "damp": 0.35, "brake": 9.7, "swing": 1.04,
		"idle": 800.0, "redline": 6000.0, "gears": [12.5, 21.5, 31.5, 41.5, 52.0],
		"sound": "tourer4", "loops": [800, 1500, 2300, 3300, 5400],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.98, "tone": 4500.0,
	},
	# Renault 30 TX of 1983: the same body with the V6 of 2.7 litres and 142 hp, power steering and firmer springs.
	"renault30": {
		"model": "renault30", "seat": Vector3(-0.36, 0.47, 0.115), "lamps": 0.59,
		"length": 4.51, "body_z": -0.02, "width": 1.73, "body_h": 0.74, "clearance": 0.2,
		"cabin_front": -0.62, "cabin_rear": 1.70, "cabin_h": 0.48,
		"wheelbase": 2.665, "track": 1.444, "track_rear": 1.438, "wheel_r": 0.291,
		"rest": 0.337, "sag": 0.115, "com_h": 0.355, "mass": 1320.0, "engine": 7900.0, "power": 108000.0, "top": 51.5,
		"front": 0.63, "grip_f": 1.19, "grip_r": 1.17, "slip": 0.11, "hold": 0.93, "traction": 0.82, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.8, "level": 0.38, "damp": 0.38, "brake": 10.4, "swing": 1.05,
		"idle": 800.0, "redline": 6000.0, "gears": [14.0, 24.5, 35.5, 46.0, 58.0],
		"sound": "inline6", "loops": [800, 1550, 2700, 4300, 6100],
		"horn": "coupe", "door": "coupe", "starter": "six", "pitch": 0.95, "tone": 5000.0,
	},
	# Renault 25 V6 Injection of 1984: the new flagship, 144 hp from the V6 of 2.7 litres, a slippery body, five gears and power steering. 201 km/h, about 10 s to 100.
	"renault25": {
		"model": "renault25", "seat": Vector3(-0.37, 0.498, -0.06), "lamps": 0.6,
		"length": 4.63, "body_z": 0.008, "width": 1.75, "body_h": 0.72, "clearance": 0.19,
		"cabin_front": -0.80, "cabin_rear": 1.76, "cabin_h": 0.48,
		"wheelbase": 2.723, "track": 1.497, "track_rear": 1.461, "wheel_r": 0.298,
		"rest": 0.337, "sag": 0.112, "com_h": 0.345, "mass": 1280.0, "engine": 7900.0, "power": 104000.0, "top": 56.6,
		"front": 0.63, "grip_f": 1.22, "grip_r": 1.2, "slip": 0.108, "hold": 0.94, "traction": 0.84, "handbrake": 0.42, "drive": "fwd",
		"steer": 35.0, "wheel": 2.9, "level": 0.45, "damp": 0.4, "brake": 10.6, "swing": 1.05,
		"idle": 800.0, "redline": 6000.0, "gears": [14.3, 25.0, 36.8, 48.5, 61.5],
		"sound": "inline6", "loops": [800, 1550, 2700, 4300, 6100],
		"horn": "coupe", "door": "coupe", "starter": "six", "pitch": 0.98, "tone": 4800.0,
	},
	# Renault Espace 2000 TSE of 1984: the first car of its kind, plastic panels on a zinc-coated frame, 110 hp from two litres. It is tall but light, and goes like a saloon. 177 km/h, 11.6 s to 100.
	"espace": {
		"model": "espace", "seat": Vector3(-0.375, 0.70, -0.23), "lamps": 0.58,
		"length": 4.25, "body_z": -0.028, "width": 1.77, "body_h": 0.86, "clearance": 0.20,
		"cabin_front": -1.10, "cabin_rear": 1.86, "cabin_h": 0.59,
		"wheelbase": 2.58, "track": 1.46, "track_rear": 1.504, "wheel_r": 0.298,
		"rest": 0.337, "sag": 0.112, "com_h": 0.40, "mass": 1200.0, "engine": 7420.0, "power": 90000.0, "top": 49.4,
		"front": 0.60, "grip_f": 1.11, "grip_r": 1.09, "slip": 0.120, "hold": 0.94, "traction": 0.84, "handbrake": 0.44, "drive": "fwd",
		"steer": 35.0, "wheel": 2.4, "level": 0.36, "damp": 0.38, "brake": 9.6, "swing": 1.04,
		"idle": 800.0, "redline": 5800.0, "gears": [12.8, 22.0, 32.0, 42.5, 53.5],
		"sound": "tourer4", "loops": [800, 1500, 2600, 4100, 5900],
		"horn": "coupe", "door": "coupe", "starter": "coupe", "pitch": 0.98, "tone": 4600.0,
	},
	# Renault JN 90 of the early 1980s as an FPTL (light engine with a pump and a tank) of the brigade of Paris, body by Maheu-Labrosse: 8 tonnes with its water, six cylinders of 5.5 litres (those of the SC 10), rear-wheel drive on twin tyres.
	"jn90": {
		"model": "jn90", "seat": Vector3(-0.56, 1.30, -1.525), "lamps": 0.78,
		"length": 5.79, "body_z": 0.235, "width": 2.22, "body_h": 1.10, "clearance": 0.36,
		"cabin_front": -2.33, "cabin_rear": 2.78, "cabin_h": 1.12,
		"wheelbase": 2.74, "track": 1.696, "track_rear": 1.98, "wheel_r": 0.40,
		"rest": 0.44, "sag": 0.13, "com_h": 0.74, "mass": 8000.0, "engine": 24800.0, "power": 205000.0, "top": 27.6,
		"front": 0.46, "grip_f": 1.05, "grip_r": 1.06, "slip": 0.11, "hold": 0.95, "traction": 0.65, "handbrake": 0.5, "drive": "rwd",
		"steer": 38.0, "wheel": 1.25, "level": 0.36, "damp": 0.42, "brake": 7.2, "swing": 1.04, "painted_hubs": true,
		"lean": 0.05, "door_at": Vector2(-1.0, -1.90),
		"idle": 560.0, "redline": 2900.0, "gears": [4.2, 8.0, 13.2, 19.8, 28.0],
		"sound": "bus", "loops": [560, 950, 1400, 1900, 2500],
		"horn": "van", "siren": "firemen", "door": "van", "starter": "bus", "pitch": 1.04, "tone": 5600.0,
	},
	# Berliet 770 KB with a turntable ladder of 30 m (EPA), as the brigade of Paris had it from 1980: 12 tonnes, a slow diesel with four cylinders, a crew cab, rear-wheel drive on twin tyres. The ladder reaches 1.4 m ahead of the bumper, high enough for cars to stand below it.
	"berliet770": {
		"model": "berliet770", "seat": Vector3(-0.56, 1.38, -2.445), "lamps": 0.845,
		"length": 7.73, "body_z": 0.36, "width": 2.50, "body_h": 0.86, "clearance": 0.38,
		"cabin_front": -3.10, "cabin_rear": 4.10, "cabin_h": 1.38,
		"wheelbase": 4.50, "track": 1.97, "track_rear": 1.996, "wheel_r": 0.472,
		"rest": 0.50, "sag": 0.14, "com_h": 0.86, "mass": 12000.0, "engine": 37000.0, "power": 270000.0, "top": 24.6,
		"front": 0.42, "grip_f": 1.06, "grip_r": 1.07, "slip": 0.115, "hold": 0.95, "traction": 0.62, "handbrake": 0.5, "drive": "rwd",
		"steer": 40.0, "wheel": 1.05, "level": 0.42, "damp": 0.43, "brake": 6.9, "swing": 1.04, "painted_hubs": true,
		"lean": 0.05, "door_at": Vector2(-1.0, -2.75),
		"idle": 540.0, "redline": 2700.0, "gears": [3.4, 6.2, 10.2, 15.6, 24.8],
		"sound": "bus", "loops": [560, 950, 1400, 1900, 2500],
		"horn": "van", "siren": "firemen", "door": "van", "starter": "bus", "pitch": 0.92, "tone": 5000.0,
	},
}

## Generated from the researched pre-1985 paint catalogue; see docs/vehicle_colors.txt.
const PaintCatalog = preload("res://scripts/vehicles/vehicle_palettes.gd")
const PALETTES := PaintCatalog.PALETTES
const PAINT_NAMES := PaintCatalog.PAINT_NAMES
const PAINT_SHARES := PaintCatalog.PAINT_SHARES      ## how common each paint is: STREET in tools/vehicle_colors.py

## The parts behind the joint of articulated buses: a model of its own on one axle (RearSection), its origin on the road under that axle.
const REARS := {
	"pr180_rear": {
		"model": "pr180_rear", "joint": 4.68, "reach": 4.38, "middle": 0.25, "length": 6.70, "width": 2.50, "height": 2.96, "clearance": 0.28,
		"track": 2.16, "wheel_r": 0.488,
	},
}
static var _mid_meshes := {}
static var _far_meshes := {}
static var _distant_meshes := {}
static var _ground_meshes := {}
static var _physics_material: PhysicsMaterial
static var _hulls := {}             ## kind -> what its body collides with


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
	return colors[rg.rand_weighted(PAINT_SHARES[kind])]


static func preset_of(kind: String) -> Dictionary:
	if REARS.has(kind):
		return REARS[kind]
	return PRESETS[kind]


## The kind itself, and the part behind its joint if it has one.
static func parts_of(kind: String) -> Array[String]:
	var out: Array[String] = [kind]
	if preset_of(kind).has("rear"):
		out.append(preset_of(kind)["rear"])
	return out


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
	v.collision_mask = Layers.WORLD | Layers.VEHICLES | Layers.EDGE | Layers.TRAINS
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
	v.power = p["power"]
	v.max_speed = p["top"]
	v.brake_force = v.mass * float(p["brake"])
	v.max_steer = deg_to_rad(p["steer"])
	v.grip_front = p["grip_f"]
	v.grip_rear = p["grip_r"]
	v.front_weight = p["front"]
	v.slip = p["slip"]
	v.hold = p["hold"]
	v.traction = p["traction"]
	v.handbrake_grip = p["handbrake"]
	v.steer_speed = p["wheel"]
	v.rest_length = rest
	v.wheel_radius = r
	v.wheel_radius_rear = float(p.get("wheel_r_rear", r))
	v.wheelbase = p["wheelbase"]
	v.sag = _sag(p)
	v.damping_ratio = p["damp"]
	v.anti_roll_lift = p["level"]
	v.front_drive = p["drive"] != "rwd"
	v.rear_drive = p["drive"] != "fwd"
	v.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	v.center_of_mass = Vector3(0.0, float(p["com_h"]) - height, (0.5 - v.front_weight) * v.wheelbase)

	var length: float = p["length"]
	var width: float = p["width"]
	var bottom: float = float(p["clearance"]) - height
	var top: float = bottom + float(p["body_h"])
	var cabin_h: float = p["cabin_h"]
	var cf: float = p["cabin_front"]
	var cr: float = p["cabin_rear"]
	var box_h: float = p.get("box_h", 0.0)
	v.half_extents = Vector3(width * 0.5, (top + maxf(cabin_h, box_h) - bottom) * 0.5, length * 0.5)
	var tall := top - bottom + cabin_h
	v.inertia = Vector3(tall * tall + length * length, (width * width + length * length) * float(p["swing"]), width * width + tall * tall) * v.mass / 12.0

	_add_shape(v, _hull(kind, p), Vector3(0.0, -height, 0.0))
	_add_box_shape(v, Vector3(0.0, top + cabin_h * 0.5, (cf + cr) * 0.5), Vector3(width - float(p.get("lean", 0.3)), cabin_h, cr - cf))
	if box_h > 0.0:
		var bf: float = p["box_front"]
		_add_box_shape(v, Vector3(0.0, top + box_h * 0.5, (bf + cr) * 0.5), Vector3(p["box_w"], box_h, cr - bf))

	v.wheel_mounts = _wheel_mounts(p)
	_add_model(v, p)
	if p.has("rear"):
		_add_rear(v, p)
	v.set_paint(paint)
	v.finalize()
	return v


static func _wheel_mounts(p: Dictionary) -> PackedVector3Array:
	var x := float(p["track"]) * 0.5
	var x_rear := float(p.get("track_rear", p["track"])) * 0.5
	var z := float(p["wheelbase"]) * 0.5
	var dy_rear := float(p.get("wheel_r_rear", p["wheel_r"])) - float(p["wheel_r"])
	return PackedVector3Array([Vector3(-x, 0.0, -z), Vector3(x, 0.0, -z), Vector3(-x_rear, dy_rear, z), Vector3(x_rear, dy_rear, z)])


static func _add_box_shape(v: Vehicle, center: Vector3, size: Vector3) -> CollisionShape3D:
	var box := BoxShape3D.new()
	box.size = size
	return _add_shape(v, box, center)


static func _add_shape(v: Vehicle, shape: Shape3D, at: Vector3) -> CollisionShape3D:
	var cs := CollisionShape3D.new()
	cs.shape = shape
	cs.position = at
	v.add_child(cs)
	return cs


## What the body below the windows collides with, above the road: a box whose underside rises from the axles to both ends, and a little to the
## sides. A plain box dug its nose into every curb that the car met while it dipped, and stopped dead.
static func _hull(kind: String, p: Dictionary) -> ConvexPolygonShape3D:
	if _hulls.has(kind):
		return _hulls[kind]
	var floor_ := maxf(float(p["clearance"]) + 0.05, LOWEST)
	var top := float(p["clearance"]) + float(p["body_h"])
	var x := float(p["width"]) * 0.5
	var z := float(p["length"]) * 0.5
	var mid: float = p.get("body_z", 0.0)
	var cut: float = p.get("cut", 0.0)      # what `length` counts, but belongs to the bellows of an articulated bus
	var axle := float(p["wheelbase"]) * 0.5
	var points := PackedVector3Array()
	for side: float in [-1.0, 1.0]:
		for end: float in [mid - z, mid + z - cut]:
			points.append(Vector3(x * side, top, end))
			points.append(Vector3(x * side, floor_ + RAISED_ENDS, end))
			points.append(Vector3((x - 0.15) * side, floor_, axle * signf(end)))
			points.append(Vector3(x * side, floor_ + 0.08, axle * signf(end)))
	var hull := ConvexPolygonShape3D.new()
	hull.points = points
	_hulls[kind] = hull
	return hull


## The meshes. The model stands on the road; vehicles have their origin at ride height.
## Beyond MID_RANGE (36 m), a single simplified "mid" mesh (still with transparent glass & wheels) replaces
## the 49k-tri body and 4 animated wheels; beyond DETAIL_RANGE (68 m), the light "far" mesh takes over.
static func _add_model(v: Vehicle, p: Dictionary) -> void:
	var model: String = p["model"]
	v.body_mesh = _part(v, "Body", Look.car_mesh(model, "body"))
	v.pops_up = not Look.popup_of(model).is_empty()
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
	v.shadow_mesh = _part(v.body_mesh, "Shadow", shad)
	v.shadow_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	_part(v, "Ground", _ground_mesh(v.preset))
	for i in Vehicle.WHEELS:
		var axle := Node3D.new()
		axle.name = "Wheel%d" % i
		axle.position = v.wheel_mounts[i] - Vector3(0.0, v.rest_length - _sag(p), 0.0)
		v.add_child(axle)
		v.wheel_nodes.append(axle)
		var rim := _part(axle, "Rim", wheel_mesh(model, i > 1))
		rim.rotation.y = 0.0 if i % 2 == 1 else PI      # the model's outer side is +X
		rim.visibility_range_end = MID_RANGE
	var driver := PeopleDistribution.pick_from(PeopleDistribution.profile_of_car(v.preset), randf())
	v.occupant = _part(v.body_mesh, "Occupant", Look.seated_mesh(Wardrobe.model_of(driver), p.get("recline", 0.0)))
	Person.dye(v.occupant, driver)
	v.driver_look = driver
	v.occupant.position = p["seat"]
	v.occupant.visible = false
	v.occupant.visibility_range_end = MID_RANGE
	if p.has("back_seat"):
		var guest := PeopleDistribution.pick_from("business", randf())
		v.passenger = _part(v.body_mesh, "Passenger", Look.passenger_mesh(Wardrobe.model_of(guest)))
		Person.dye(v.passenger, guest)
		v.passenger.position = p["back_seat"]
		v.passenger.rotation.x = 0.2      # leaning back
		v.passenger.visible = false
		v.passenger.visibility_range_end = MID_RANGE


## The part behind the joint. It weighs nothing of its own: the front part has the mass of all, and turns like the box it is.
static func _add_rear(v: Vehicle, p: Dictionary) -> void:
	var title: String = p["rear"]
	var q := preset_of(title)
	var model: String = q["model"]
	var half := v.half_extents
	v.inertia = Vector3(half.y * half.y + half.z * half.z, half.x * half.x + half.z * half.z, half.x * half.x + half.y * half.y) * (v.mass / 3.0)
	var view := RearView.new()
	view.name = "Rear"
	view.track = q["track"]
	view.radius = q["wheel_r"]
	v.add_child(view)
	v.rear_view = view
	var body := _part(view, "Body", Look.car_mesh(model, "body"))
	body.visibility_range_end = MID_RANGE
	_part(body, "Glass", Look.car_mesh(model, "glass")).visibility_range_end = MID_RANGE
	_part(body, "Shadow", Look.car_mesh(model, "tiny")).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	view.bellows = _part(view, "Bellows", Look.car_mesh(model, "bellows"))
	view.bellows.position.z = -float(q["reach"])
	view.bellows.visibility_range_end = MID_RANGE
	var mid := _part(view, "Mid", mid_mesh(title))
	mid.visibility_range_begin = MID_RANGE
	mid.visibility_range_end = DETAIL_RANGE
	var far := _part(view, "Far", Look.car_mesh(model, "far"))
	far.visibility_range_begin = DETAIL_RANGE
	view.skins = [body, mid, far]
	var ground := ArrayMesh.new()
	_darken_ground(ground, title, 0.0)
	_part(view, "Ground", ground)
	for side in 2:
		var axle := Node3D.new()
		axle.name = "Wheel%d" % side
		axle.position = Vector3((side - 0.5) * view.track, view.radius, 0.0)
		view.add_child(axle)
		view.wheels.append(axle)
		var rim := _part(axle, "Rim", Look.car_mesh(model, "wheel"))
		rim.rotation.y = 0.0 if side == 1 else PI
		rim.visibility_range_end = MID_RANGE
	var low: float = float(q["clearance"]) + 0.05
	var high: float = q["height"]
	view.box_at = Vector3(0.0, (low + high) * 0.5, -float(q["middle"]))
	view.shape = _add_box_shape(v, view.box_at, Vector3(q["width"], high - low, q["length"]))
	v.rear = RearSection.of(q, half.z)
	var front := Transform3D(Basis.IDENTITY, Vector3(0.0, -v.ride_height, 0.0))
	v.rear.straighten(front)
	view.transform = v.rear.place
	view.shape.transform = view.transform * Transform3D(Basis.IDENTITY, view.box_at)


## A lorry has other wheels behind: the disc lies deep, and a second tyre stands beside the first ("wheel_rear").
static func wheel_mesh(model: String, rear: bool) -> Mesh:
	return Look.car_mesh(model, "wheel_rear" if rear and Look.has_car_mesh(model, "wheel_rear") else "wheel")


static func _part(parent: Node3D, title: String, mesh: Mesh) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = title
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi


const LAMP_PARTS: Array[int] = [3, 4, 10, 12, 13, 25, 26, 27, 28]  # HEAD, TAIL, REFLECTOR, AMBER and LAMP in carkit.py, and the sign of a taxi
const CLOSE := 6   # UV.y of what is only drawn up to 16 m (tools/blender/badges.py): 1 to 5 mark emblems, lettering and corners
const POD := 32    # added to the marks of what turns with headlamps that rise (tools/blender/popup.py)
const INSIDE_PARTS: Array[int] = [6, 9]  # CABIN and SEAT
const MID_CACHE_PATH := "user://car_mid_cache_v1.bin"
const MID_CACHE_VERSION := 6
const FACES := 0.966      ## Cosine of 15°: a corner of a simplified triangle that points further away than that may have the normal of the panel beside it.
const STRAY := 0.165      ## How far a simplified body may stray (see _simplify_indices). A car made of thin panels close to each other needs less ("stray" in its preset).
const MID_FLAGS := Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES


## Precomputes simplified ~17k-tri mid/detail meshes for all unique car models, reusing the disk cache
## in user://car_mid_cache_v1.bin and computing any missing/updated models in parallel on worker threads.
static func prepare_details() -> void:
	var todo: Array[String] = []
	for kind: String in KINDS:
		for part in parts_of(kind):
			var model: String = preset_of(part)["model"]
			if not _mid_meshes.has(model) and model not in todo:
				todo.append(model)
	if todo.is_empty():
		return
	var cache := _load_mid_cache()
	var misses: Array[String] = []
	var miss_sigs: Array = []
	for model in todo:
		MetroTicket.tell(_mid_meshes.size(), todo.size() * 2)      # the second half of this step is TrafficManager._ready
		var sig := _mid_model_sig(model)
		var entry: Variant = cache.get(model, null)
		if entry is Dictionary and entry.get("sig", []) == sig:
			_store_model_details(model, Look.car_material(model), Look.glass_material(), _unpack_mid(entry))
		else:
			misses.append(model)
			miss_sigs.append(sig)
	if misses.is_empty():
		return
	# Read mesh arrays on the main thread (renderer buffers must not be read back from workers).
	# All this takes some seconds at the first start on a PC, reading two fifths of them.
	var inputs: Array = []
	for model in misses:
		MetroTicket.tell((todo.size() - misses.size()) * 5 + inputs.size() * 2, todo.size() * 10)
		inputs.append(_read_model_arrays(model))
	var results: Array = []
	results.resize(misses.size())
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
		var inp: Array = inputs[i]
		results[i] = _build_mid_arrays(inp[1], inp[2], inp[3], inp[6], inp[7], inp[8]),
		misses.size(), -1, true, "Car mid LODs")
	while MetroTicket.filling != null and not WorkerThreadPool.is_group_task_completed(job):
		MetroTicket.tell(todo.size() * 5 - (misses.size() - WorkerThreadPool.get_group_processed_element_count(job)) * 3, todo.size() * 10)
		OS.delay_msec(20)
	WorkerThreadPool.wait_for_group_task_completion(job)
	for i in misses.size():
		var model := misses[i]
		var inp: Array = inputs[i]
		_store_model_details(model, inp[4], inp[5], results[i])
		cache[model] = _pack_mid(results[i], miss_sigs[i])
	_save_mid_cache(cache)


static func _ensure_model_details(model: String) -> void:
	if _mid_meshes.has(model):
		return
	var cache := _load_mid_cache()
	var sig := _mid_model_sig(model)
	var entry: Variant = cache.get(model, null)
	if entry is Dictionary and entry.get("sig", []) == sig:
		_store_model_details(model, Look.car_material(model), Look.glass_material(), _unpack_mid(entry))
		return
	var inp := _read_model_arrays(model)
	var built := _build_mid_arrays(inp[1], inp[2], inp[3], inp[6], inp[7], inp[8])
	_store_model_details(model, inp[4], inp[5], built)
	cache[model] = _pack_mid(built, sig)
	_save_mid_cache(cache)


static func _mid_model_sig(model: String) -> Array:
	var path := "res://assets/vehicles/%s.glb" % model
	var mtime := FileAccess.get_modified_time(path)
	var sz := -1
	var f := FileAccess.open(path, FileAccess.READ)
	if f != null:
		sz = f.get_length()
	var p := preset_of(model)
	return [MID_CACHE_VERSION, mtime, sz, float(p["track"]), float(p.get("track_rear", p["track"])),
		float(p.get("wheelbase", 0.0)), float(p["wheel_r"]), float(p.get("wheel_r_rear", p["wheel_r"])), LAMP_PARTS, INSIDE_PARTS, float(p.get("stray", STRAY))]


static func _load_mid_cache() -> Dictionary:
	if not FileAccess.file_exists(MID_CACHE_PATH):
		return {}
	var packed := FileAccess.get_file_as_bytes(MID_CACHE_PATH)
	if packed.size() <= 4:
		return {}
	var raw := packed.slice(4).decompress(packed.decode_u32(0), FileAccess.COMPRESSION_ZSTD)
	if raw.is_empty():
		return {}
	var cached: Variant = bytes_to_var(raw)
	return cached if cached is Dictionary else {}


static func _save_mid_cache(cache: Dictionary) -> void:
	var raw := var_to_bytes(cache)
	var head := PackedByteArray()
	head.resize(4)
	head.encode_u32(0, raw.size())
	var f := FileAccess.open(MID_CACHE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_buffer(head)
	f.store_buffer(raw.compress(FileAccess.COMPRESSION_ZSTD))


static func _pack_mid(built: Array, sig: Array) -> Dictionary:
	var m: Array = built[0]
	var g: Array = built[1]
	return {
		"sig": sig,
		"mv": m[Mesh.ARRAY_VERTEX],
		"mn": m[Mesh.ARRAY_NORMAL],
		"mu": m[Mesh.ARRAY_TEX_UV],
		"mc": m[Mesh.ARRAY_COLOR],
		"mi": m[Mesh.ARRAY_INDEX],
		"gv": g[Mesh.ARRAY_VERTEX],
		"gn": g[Mesh.ARRAY_NORMAL],
		"gi": g[Mesh.ARRAY_INDEX],
	}


static func _unpack_mid(entry: Dictionary) -> Array:
	var merged := []
	merged.resize(Mesh.ARRAY_MAX)
	merged[Mesh.ARRAY_VERTEX] = entry["mv"]
	merged[Mesh.ARRAY_NORMAL] = entry["mn"]
	merged[Mesh.ARRAY_TEX_UV] = entry["mu"]
	merged[Mesh.ARRAY_COLOR] = entry["mc"]
	merged[Mesh.ARRAY_INDEX] = entry["mi"]
	var gclean := []
	gclean.resize(Mesh.ARRAY_MAX)
	gclean[Mesh.ARRAY_VERTEX] = entry["gv"]
	gclean[Mesh.ARRAY_NORMAL] = entry["gn"]
	gclean[Mesh.ARRAY_INDEX] = entry["gi"]
	return [merged, gclean]


static func _read_model_arrays(model: String) -> Array:
	var body := Look.car_mesh(model, "body") as ArrayMesh
	var wheel := Look.car_mesh(model, "wheel") as ArrayMesh
	var glass := Look.car_mesh(model, "glass") as ArrayMesh
	return [model, body.surface_get_arrays(0), wheel.surface_get_arrays(0), glass.surface_get_arrays(0),
		body.surface_get_material(0), glass.surface_get_material(0), preset_of(model),
		Look.car_mesh(model, "joint").surface_get_arrays(0) if Look.has_car_mesh(model, "joint") else [],
		wheel_mesh(model, true).surface_get_arrays(0) if Look.has_car_mesh(model, "wheel_rear") else []]


static func _store_model_details(model: String, mat_body: Material, mat_glass: Material, built: Array) -> void:
	var mid := ArrayMesh.new()
	mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, Vignette.added(built[0], model), [], {}, MID_FLAGS)
	mid.surface_set_material(0, mat_body)
	mid.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, built[1], [], {}, MID_FLAGS)
	mid.surface_set_material(1, mat_glass)
	_mid_meshes[model] = mid


## The coarsest version of a mesh that keeps `target_tris` of them and strays no further than `max_error`.
## Godot halves the triangles again and again, whatever that does to the shape: only its error tells a round arch from
## a dented one (up to 0.165 looks right from 16 m away, at 0.169 the roof of the Renault 4 F4 had corners, at 1.6 a W123 had no face left).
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


## The arrays of a mesh simplified like that, compacted. Where two panels meet at less than 60°, Godot's simplifier takes the points of both for one, and one panel gets the normal of
## the other: pale wedges lay across the flat sides of the Berliet, where every bevel does that. So a corner that points elsewhere than its triangle gets the normal that belongs there:
## that of another point at the same place, or that of the triangle itself, if it comes from a flat face. Round bodies keep their soft shading, and all triangles stay as they are.
static func _simplified(arrays: Array, target_tris: int, max_error: float) -> Array:
	var all: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var idx := _simplify_indices(arrays, target_tris, max_error)
	if idx.size() == all.size():
		return _compact_arrays(arrays, idx)
	var v: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX].duplicate()
	var n: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL].duplicate()
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV].duplicate()
	var c: PackedColorArray = arrays[Mesh.ARRAY_COLOR].duplicate()
	var count := v.size()
	var doubtful := PackedInt32Array()
	var there := {}                    # place -> all points there
	for k in range(0, idx.size(), 3):
		var face := (v[idx[k + 2]] - v[idx[k]]).cross(v[idx[k + 1]] - v[idx[k]]).normalized()
		for j in range(k, k + 3):
			if face.dot(n[idx[j]]) < FACES:
				doubtful.append(j)
				there[v[idx[j]]] = PackedInt32Array()
	for i in count:
		if there.has(v[i]):
			there[v[i]].append(i)
	var left := PackedInt32Array()     # corners that no other point helps
	var asked := PackedByteArray()     # 1: a point of such a corner, 2: one that belongs to a face that is shaded flat
	asked.resize(count)
	for j in doubtful:
		var k := j - j % 3
		var face := (v[idx[k + 2]] - v[idx[k]]).cross(v[idx[k + 1]] - v[idx[k]]).normalized()
		var most := face.dot(n[idx[j]]) + 0.03
		var part := uv[idx[j]]
		for i: int in there[v[idx[j]]]:
			if face.dot(n[i]) > most and uv[i] == part:
				most = face.dot(n[i])
				idx[j] = i
		if most < FACES and face != Vector3.ZERO:
			left.append(j)
			asked[idx[j]] = 1
	for k in range(0, all.size(), 3):
		if asked[all[k]] == 1 or asked[all[k + 1]] == 1 or asked[all[k + 2]] == 1:
			var normal := n[all[k]]
			if normal.dot(n[all[k + 1]]) > 0.9999 and normal.dot(n[all[k + 2]]) > 0.9999 and normal.dot((v[all[k + 2]] - v[all[k]]).cross(v[all[k + 1]] - v[all[k]]).normalized()) > 0.9999:
				for j in 3:
					asked[all[k + j]] = 2
	var added := {}                    # point -> those made of it
	for j in left:
		var old := idx[j]
		if asked[old] != 2:
			continue
		var k := j - j % 3
		var face := (v[idx[k + 2]] - v[idx[k]]).cross(v[idx[k + 1]] - v[idx[k]]).normalized()
		var made: PackedInt32Array = added.get_or_add(old, PackedInt32Array())
		for i in made:
			if face.dot(n[i]) > 0.999:
				idx[j] = i
		if idx[j] == old:
			made.append(v.size())
			idx[j] = v.size()
			v.append(v[old])
			n.append(face)
			uv.append(uv[old])
			c.append(c[old])
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = v
	out[Mesh.ARRAY_NORMAL] = n
	out[Mesh.ARRAY_TEX_UV] = uv
	out[Mesh.ARRAY_COLOR] = c
	return _compact_arrays(out, idx)


## A car is recognised by its lamps, so they are simplified by themselves: in one go with the body, its skin swallowed them.
## So are those that rise, with their lids and housings (POD).
## So are the emblems (UV.y = 1), which are small pieces that would be dropped. Lettering (UV.y = 2) is left out: from 16 m on
## it is a pixel or two high. So are fine flutes (UV.y = CLOSE) that lie over a smooth sheet of the same lamp. What is inside may be coarser.
## `stray`: the greatest error of the body. Returns its arrays, compacted.
static func _simplify_body(arrays: Array, stray: float) -> Array:
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var groups: Array[PackedInt32Array] = [PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array(), PackedInt32Array()]
	var all: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	for k in range(0, all.size(), 3):
		var id := int(uv[all[k]].x + 0.5)
		var badge := int(uv[all[k]].y + 0.5)
		var pod := badge >= POD
		if pod:
			badge -= POD
		if badge == 2 or badge == CLOSE:
			continue
		var g := 4 if pod else 3 if badge == 1 else 1 if id in LAMP_PARTS else 2 if id in INSIDE_PARTS else 0
		groups[g].append(all[k])
		groups[g].append(all[k + 1])
		groups[g].append(all[k + 2])
	var limits := [[5000, stray], [0, 0.045], [0, 0.4], [0, 0.01], [0, 0.02]]  # least triangles and greatest error of body, lamps, cabin, emblems, and headlamps that rise
	var out := [PackedVector3Array(), PackedVector3Array(), PackedVector2Array(), PackedColorArray(), PackedInt32Array()]
	for g in groups.size():
		if groups[g].is_empty():
			continue
		var part := _compact_arrays(arrays, groups[g])  # a group of its own is quicker to simplify
		var alone := []
		alone.resize(Mesh.ARRAY_MAX)
		for a in 5:
			alone[[Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR, Mesh.ARRAY_INDEX][a]] = part[a]
		part = _simplified(alone, limits[g][0], limits[g][1])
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
## `joint`: the stiff bellows of an articulated bus (or empty), which only bend close by. `rear`: the wheel at the back, if it differs (or empty).
static func _build_mid_arrays(ba: Array, wa: Array, ga: Array, p: Dictionary, joint: Array, rear: Array) -> Array:
	var body_c := _simplify_body(ba, p.get("stray", STRAY))
	var wheel_c := _simplified(wa, 420, 0.05)
	var rear_c := wheel_c if rear.is_empty() else _simplified(rear, 420, 0.05)
	var verts: PackedVector3Array = body_c[0]
	var norms: PackedVector3Array = body_c[1]
	var uvs: PackedVector2Array = body_c[2]
	var cols: PackedColorArray = body_c[3]
	var idx: PackedInt32Array = body_c[4]
	if not joint.is_empty():
		var first := verts.size()
		verts.append_array(joint[Mesh.ARRAY_VERTEX])
		norms.append_array(joint[Mesh.ARRAY_NORMAL])
		uvs.append_array(joint[Mesh.ARRAY_TEX_UV])
		cols.append_array(joint[Mesh.ARRAY_COLOR])
		for i: int in joint[Mesh.ARRAY_INDEX]:
			idx.append(i + first)
	var half_track := float(p["track"]) * 0.5
	var half_rear := float(p.get("track_rear", p["track"])) * 0.5
	var half_wb := float(p.get("wheelbase", 0.0)) * 0.5
	var wr := float(p["wheel_r"])
	var wr_rear := float(p.get("wheel_r_rear", wr))
	var mounts := [[Vector3(-half_track, wr, 0.0), true], [Vector3(half_track, wr, 0.0), false]] if half_wb == 0.0 else [
		[Vector3(-half_track, wr, -half_wb), true],
		[Vector3(half_track, wr, -half_wb), false],
		[Vector3(-half_rear, wr_rear, half_wb), true],
		[Vector3(half_rear, wr_rear, half_wb), false],
	]
	for m in mounts:
		var at: Vector3 = m[0]
		var wheel := rear_c if at.z > 0.0 else wheel_c
		var wi: PackedInt32Array = wheel[4]
		var base := verts.size()
		var turn := Basis(Vector3.UP, PI) if m[1] else Basis.IDENTITY
		verts.append_array(Transform3D(turn, at) * (wheel[0] as PackedVector3Array))
		norms.append_array(Transform3D(turn, Vector3.ZERO) * (wheel[1] as PackedVector3Array))
		uvs.append_array(wheel[2] as PackedVector2Array)
		cols.append_array(wheel[3] as PackedColorArray)
		var first := idx.size()
		idx.resize(first + wi.size())
		for k in wi.size():
			idx[first + k] = wi[k] + base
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


## Mid-detail body + 4 wheels + transparent glass (road at y = 0), shared by Vehicle nodes (36-68 m)
## and Fleet.detail MultiMeshes (under-car patches live in TrafficManager.car_grounds).
static func detail_mesh(kind: String) -> ArrayMesh:
	return mid_mesh(kind)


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
	var middle: float = p.get("middle", 0.0)      # of a rear part, from its axle
	Look.add_under_car(mesh, Vector2(p["width"], p["length"]) * 0.5, Vector2(p["track"], p.get("wheelbase", middle * 2.0)) * 0.5, road_y, middle)
