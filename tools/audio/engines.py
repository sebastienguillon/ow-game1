"""Makes the engine loops of the cars from recordings of real ones: assets/sounds/<engine>_<layer>.wav.

  tools/paris/.venv/Scripts/python.exe tools/audio/engines.py [engine ...] [--out folder]

The recordings are CC0 (docs/CREDITS.md) and are downloaded the first time (recorded.py). Each one is a car that drives or revs.
SWEEPS says where in it the engine pulls or coasts, and roughly how fast it turns. From there on:

  1. `crank` follows the engine through the sweep, to a few degrees of crank angle: the firing order and its multiples must fit.
  2. The sound is unrolled, so that every engine cycle (two turns) has the same number of samples: a sweep becomes a steady speed.
     Sounds that belong to the car and not to the engine speed (pipes, muffler, body) would shift with it: `unshift` puts them back.
  3. `joined` puts runs of whole cycles together, each where it fits best, until the loop is long enough, and the end into the start.
     `steady` keeps its balance the same all the way.
  4. Microphones hung under a bonnet, at a bumper or in a cabin. What was muffled gets its treble from another recording (`air`), and
     `behind` draws all of them towards what one hears behind a car. `voice` is what is left to the taste.

Each engine has loops for five engine speeds, on the throttle ("on") and off it ("off"). The game plays all of them at once, in
step, and turns up the ones that fit (scripts/audio/car_voice.gd). For that, every cycle has a whole number of samples, all loops
begin at the same crank angle, and the sample rate written in the file is such that all of them turn at REFERENCE rpm: the
player's pitch is then rpm / REFERENCE for all.

An earlier version worked the sound out from the gas in the pipes (git: 6aa14cfd9). It never lost the ring of an electric toy.
"""
import hashlib
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly
from recorded import RAW, part
from soundkit import RATE, OUT, a_weight, apply, bell, db, freqs, high, leveled, loudness, low, save, soft

REFERENCE = 1500.0
SECONDS, IDLE_SECONDS = 3.2, 5.0

# --- Where the engines are heard -------------------------------------------------------------------------

# Recording, "on" (pulls), "off" (coasts, or turns without load) or "idle", then moments (s) and engine speeds (rpm) there. The
# speeds were read from spectrograms: they must be right to a tenth, `crank` does the rest.
SWEEPS = {
    # Renault 19 with the Cléon C2J, the 1.4 of the R9, the R11 and the late R5: microphone under the bonnet.
    "cleon": [
        ("r19_a.mp3", "idle", 0.1, 780, 2.95, 780),
        ("r19_b.mp3", "on", 10.2, 1420, 12, 2020, 14, 2180, 17, 3000, 20.2, 4090), ("r19_b.mp3", "on", 26.4, 3050, 30, 3840, 32, 3990, 39.2, 5600),
        ("r19_b.mp3", "on", 54, 1330, 58, 2100, 62, 3270, 66, 4440, 69.4, 5180), ("r19_b.mp3", "on", 78.2, 2220, 82, 3500, 85, 4130),
        ("r19_b.mp3", "on", 98.6, 3560, 103, 5000, 107.8, 5930), ("r19_b.mp3", "on", 120.2, 2220, 124, 3950, 128, 5220, 132.8, 6060),
        ("r19_a.mp3", "on", 41.5, 3480, 43.3, 6180), ("r19_a.mp3", "on", 44.7, 3700, 49.5, 5880),
        ("r19_b.mp3", "off", 39.5, 5540, 43, 4100, 47, 2300), ("r19_b.mp3", "off", 47.2, 2260, 51, 2250, 53.4, 1320),
        ("r19_b.mp3", "off", 86, 4120, 88.8, 3250), ("r19_b.mp3", "off", 108.2, 5900, 111, 4400, 113.5, 3570),
        ("r19_b.mp3", "off", 133.3, 6020, 137, 4350, 141, 2500, 145.2, 960)],
    # Ford Escort of 1985, a telephone in the car: full throttle through the gears.
    "escort": [
        ("escort_rev.mp3", "idle", 6.2, 1120, 8.6, 1110),
        ("escort_pull.mp3", "on", 15.9, 3700, 17.4, 5000, 19, 6550), ("escort_pull.mp3", "on", 19.9, 4000, 25.2, 6180),
        ("escort_pull.mp3", "on", 25.95, 4000, 33.9, 5180), ("escort_pull.mp3", "on", 34.6, 3680, 48.1, 4390),
        ("escort_town.mp3", "on", 21.1, 3000, 23, 4900), ("escort_town.mp3", "on", 31.6, 1520, 34, 2350, 36.8, 3080),
        ("escort_town.mp3", "on", 45.2, 1480, 47.4, 2650, 49.4, 4650), ("escort_town.mp3", "on", 75.3, 2180, 77, 4320),
        ("escort_town.mp3", "off", 24.2, 2850, 27, 2520, 30.4, 1500), ("escort_town.mp3", "off", 37.4, 3080, 40, 2650, 43.8, 1370),
        ("escort_town.mp3", "off", 59.4, 3600, 62.5, 1900), ("escort_town.mp3", "off", 78.2, 2580, 85, 2450, 87, 2050)],
    # Peugeot 404 of 1964, 25 cm from the exhaust: the engine of the J7, and the one the 504's grew from.
    "p404": [
        ("p404.mp3", "idle", 10.2, 1125, 12.1, 1125),
        ("p404.mp3", "on", 24, 1450, 26, 1520, 28.1, 2880), ("p404.mp3", "on", 29.5, 1530, 34, 2200, 38.7, 2570), ("p404.mp3", "on", 60, 1380, 62, 2280, 65, 2940),
        ("p404.mp3", "on", 217.2, 1550, 220.2, 3150), ("p404.mp3", "on", 222, 1700, 226.8, 3230), ("p404.mp3", "on", 272.3, 1500, 275, 2500, 278.4, 3300),
        ("p404.mp3", "on", 85, 1950, 89, 2140), ("p404.mp3", "on", 119.5, 2300, 123, 2740),
        ("p404.mp3", "off", 40.2, 1560, 53, 1590), ("p404.mp3", "off", 66.4, 1780, 74, 1790), ("p404.mp3", "off", 77.5, 1530, 79.5, 1500), ("p404.mp3", "off", 28.35, 2850, 29.1, 1700),
        ("p404.mp3", "off", 92, 2050, 98, 2240), ("p404.mp3", "off", 110, 2060, 118, 2230), ("p404.mp3", "off", 228.5, 2030, 240, 2180, 260, 2120), ("p404.mp3", "off", 265.9, 1720, 268.8, 1180)],
    # MGB of 1974, microphone on the rear bumper.
    "mgb": [
        ("mgb.mp3", "idle", 14, 1050, 42, 1060),
        ("mgb.mp3", "on", 50.1, 1880, 52.5, 3050), ("mgb.mp3", "on", 53.8, 1980, 56, 2950), ("mgb.mp3", "on", 61.6, 1580, 64, 2550, 66.6, 3720),
        ("mgb.mp3", "on", 68.1, 2330, 69.9, 2530), ("mgb.mp3", "on", 74.9, 1900, 78.5, 3400), ("mgb.mp3", "on", 104, 1400, 107.7, 3060), ("mgb.mp3", "on", 109, 1950, 111, 2270), ("mgb.mp3", "on", 122.8, 1830, 126.6, 2650),
        ("mgb.mp3", "off", 81, 2200, 84, 2380, 90, 2380, 96.5, 2230), ("mgb.mp3", "off", 57.2, 3150, 58.8, 2300), ("mgb.mp3", "off", 100.9, 2100, 103, 1410),
        ("mgb.mp3", "off", 112.5, 2280, 115.5, 2080, 117.3, 1400), ("mgb.mp3", "off", 126.9, 2600, 129.4, 1500)],
    # Citroën 2CV: at the road, and in the car.
    "twocv": [
        ("twocv_road.mp3", "on", .05, 5030, 3.55, 6170), ("twocv_road.mp3", "on", 4.75, 4310, 7.65, 4690),
        ("twocv_car.mp3", "on", 29, 3420, 38, 3750), ("twocv_car.mp3", "on", 70, 3800, 100, 4250), ("twocv_car.mp3", "on", 126, 4320, 133.5, 4630),
        ("twocv_car.mp3", "off", 10.5, 4080, 20.5, 4060), ("twocv_car.mp3", "off", 40, 3780, 60, 3690)],
    # A BMW R 1150 GS. Its engine is built like the 2CV's: two cylinders face to face, cooled by air, one firing per turn.
    "boxer": [("boxer.mp3", "idle", 12.5, 1225, 31, 1240), ("boxer.mp3", "on", 35.3, 1920, 39.6, 1900), ("boxer.mp3", "off", 35.3, 1920, 39.6, 1900)],
    # Fiat 500 of 1971 driving away.
    "fiat": [("fiat500.mp3", "on", 5.6, 2820, 7, 3080, 10.3, 4620), ("fiat500.mp3", "on", 13, 2650, 15, 3600, 18.4, 4700)],
    # A BMW F 800 GS: two cylinders side by side that rise together, like those of the 500.
    "parallel": [
        ("parallel.mp3", "idle", 28.5, 1390, 37, 1380), ("parallel.mp3", "idle", 48.5, 1380, 70, 1380), ("parallel.mp3", "on", 38.7, 3660, 42.6, 3900),
        ("parallel.mp3", "off", 180.35, 6700, 181.4, 1300), ("parallel.mp3", "off", 185.9, 7100, 187.1, 1300), ("parallel.mp3", "off", 187.75, 5900, 188.7, 1300),
        ("parallel.mp3", "off", 190.5, 4600, 196, 4650), ("parallel.mp3", "off", 197, 4000, 198.9, 3950), ("parallel.mp3", "off", 38.7, 3660, 42.6, 3900)],
    # Volkswagen Beetle, from the road and in it; and one that idles.
    "beetle": [
        ("beetle_idle.mp3", "idle", 2, 830, 40, 830),
        ("beetle.mp3", "on", 33.1, 1980, 34.05, 2950), ("beetle.mp3", "on", 35.5, 1580, 37.5, 2300, 39.5, 2990), ("beetle.mp3", "on", 41.1, 1760, 45.2, 2190), ("beetle.mp3", "on", 60.6, 960, 63, 1850, 65.5, 2530),
        ("beetle.mp3", "on", 77.2, 1590, 80.7, 2100), ("beetle.mp3", "on", 146, 1050, 149.7, 2700), ("beetle.mp3", "on", 188.5, 1330, 192, 1980, 196.7, 2380),
        ("beetle.mp3", "off", 34.2, 2950, 34.8, 2150), ("beetle.mp3", "off", 39.7, 2930, 40.35, 1980), ("beetle.mp3", "off", 149.9, 2600, 150.6, 1850), ("beetle.mp3", "off", 197.3, 2330, 200, 1880),
        ("beetle.mp3", "off", 200.5, 1870, 207, 1970), ("beetle.mp3", "off", 208.2, 1890, 211, 1830, 215.5, 1400), ("beetle.mp3", "off", 67.8, 1490, 76, 1510)],
    # An Alfa Romeo pulling away through its gears. Its firings come unevenly from left and right, as in the flat four of the Alfasud.
    "alfa": [
        ("alfa.mp3", "on", 2.1, 2390, 2.7, 3280, 3.3, 4310, 3.9, 4950), ("alfa.mp3", "on", 5.5, 2850, 6.3, 3950, 7.6, 5400), ("alfa.mp3", "on", 8.75, 3400, 9.6, 3930, 10.8, 4480, 12.95, 5380),
        ("alfa.mp3", "on", 14.1, 3880, 15.6, 4280, 17.4, 4640, 19, 4940),
        ("alfa.mp3", "off", 4.05, 4850, 4.5, 4000, 5.35, 2840), ("alfa.mp3", "off", 13.05, 5350, 13.5, 4590, 14, 3920)],
    # A Porsche 911 pulling away: a flat six cooled by air.
    "porsche": [
        ("porsche.mp3", "on", 1.2, 1000, 1.75, 1490, 2.25, 1870, 3, 2300, 4, 2480, 5, 2710, 6, 3120, 7.25, 3810), ("porsche.mp3", "off", 7.35, 3700, 7.75, 2780, 8.25, 2160, 9, 2070, 9.8, 1770)],
    # The straight six of a BMW 320 of 1988 revving: the engine of the 320 of 1977, with injection...
    "bmw": [
        ("bmw320.mp3", "idle", 2.6, 760, 5.6, 745),
        ("bmw320.mp3", "on", 5.8, 900, 6.1, 1900), ("bmw320.mp3", "on", 6.85, 1360, 7.2, 2300), ("bmw320.mp3", "on", 14.9, 900, 15.15, 1700),
        ("bmw320.mp3", "on", 7.7, 1850, 8.05, 2360, 8.3, 2060, 8.6, 2400, 8.8, 2160, 9.05, 2500, 9.25, 2200, 9.5, 2360, 9.7, 2100, 9.9, 2400),
        ("bmw320.mp3", "on", 16.9, 1800, 17.2, 2500, 17.4, 2240, 17.9, 3160, 18.6, 3000, 19, 3500),
        ("bmw320.mp3", "off", 9.95, 2360, 10.5, 1700, 11.2, 1200, 12, 840), ("bmw320.mp3", "off", 19.05, 3500, 20, 2240, 21, 1300, 22, 840)],
    # ...and a race car's under full load.
    "racer6": [("racer6.mp3", "on", 52.2, 5400, 53.5, 5950), ("racer6.mp3", "on", 56, 4000, 57.9, 6450), ("racer6.mp3", "off", 53.9, 4750, 55, 3900)],
    # Ferrari 360 Spider, right above its V8, which fires left and right in turn like the 308's.
    "ferrari": [
        ("ferrari.mp3", "idle", 19, 1100, 25.8, 1095),
        ("ferrari.mp3", "on", 6.7, 1400, 7.3, 2650, 8.35, 2830), ("ferrari.mp3", "on", 8.36, 2900, 8.65, 4350), ("ferrari.mp3", "on", 10.7, 1130, 12.5, 1640, 13.9, 1650), ("ferrari.mp3", "on", 14, 1660, 15, 2300, 15.75, 2480),
        ("ferrari.mp3", "off", 5.2, 3700, 6.3, 1500), ("ferrari.mp3", "off", 8.8, 4300, 9.9, 1700), ("ferrari.mp3", "off", 16.2, 4250, 17.4, 1650), ("ferrari.mp3", "off", 2.2, 1800, 4.3, 1030)],
    # An Italian sports car pulling through its gears, for the speeds the 360 does not reach. It is a V10, whose two sides fire in turn
    # as well. Counted as if eight firings were a cycle, five of those are four of its own: hence the number of cycles in `raw_loop`.
    "v10": [
        ("sports10.mp3", "on", .95, 2800, 1.9, 4950, 2.15, 5850, 2.65, 6300, 3.1, 7800, 3.6, 9750), ("sports10.mp3", "on", 3.9, 6900, 5.6, 9780), ("sports10.mp3", "on", 5.95, 7500, 7.85, 9330), ("sports10.mp3", "on", 8.15, 7440, 10, 8500),
        ("sports10.mp3", "off", 10.3, 8370, 12, 7950, 13.9, 7010)],
    # The same recording for the top of a V12: counted as if twelve firings were a cycle, ten of its own are five sixths of one. Every rpm is two thirds of those above.
    "v10_as_12": [
        ("sports10.mp3", "on", .95, 1867, 1.9, 3300, 2.15, 3900, 2.65, 4200, 3.1, 5200, 3.6, 6500), ("sports10.mp3", "on", 3.9, 4600, 5.6, 6520), ("sports10.mp3", "on", 5.95, 5000, 7.85, 6220), ("sports10.mp3", "on", 8.15, 4960, 10, 5667),
        ("sports10.mp3", "off", 10.3, 5580, 12, 5300, 13.9, 4673)],
    # A Lamborghini Murciélago LP 670-4 at a dealer's: the V12 of the Countach, grown to 6.5 litres. One hears its two rows: lines at 6, 9, 12, 15 and 18 times the cycle.
    # It idles, is held at 1550 and 2800 rpm, and is then revved twice to 4250. Without a load, so what is held also counts as coasting. (From 60 s on it is
    # revved much higher, but too quickly: `crank` can't follow it.)
    "murcielago": [
        ("murcielago.mp3", "idle", 8.6, 1108, 11.9, 1096), ("murcielago.mp3", "idle", 14, 1065, 16.2, 1045),
        ("murcielago.mp3", "on", 32.6, 1400, 33, 1540, 34.5, 1550, 35, 1800, 35.25, 2000, 35.5, 2350, 35.8, 2680, 36.1, 2800), ("murcielago.mp3", "on", 39.15, 2080, 39.5, 2300, 39.8, 2580, 40.1, 2760, 41.2, 2790),
        ("murcielago.mp3", "on", 42.75, 2420, 43.1, 2650, 43.5, 2850), ("murcielago.mp3", "on", 45.4, 2200, 46, 2370, 46.5, 2630, 47, 2850),
        ("murcielago.mp3", "on", 48, 2780, 48.5, 2950, 49.3, 3200, 49.7, 3560, 50, 3850, 50.3, 4120, 50.6, 4250), ("murcielago.mp3", "on", 52.8, 2600, 53.3, 2950, 54, 3250, 54.5, 3650, 55, 4030, 55.5, 4230),
        ("murcielago.mp3", "off", 27.8, 1410, 29.5, 1450, 31.2, 1580, 32.5, 1390, 33, 1540, 34.5, 1550), ("murcielago.mp3", "off", 36.15, 2800, 36.5, 2450, 36.9, 2330), ("murcielago.mp3", "off", 37.9, 2580, 38.5, 2350, 39.1, 2080),
        ("murcielago.mp3", "off", 43.7, 2870, 44.5, 2720, 44.9, 2400, 45.4, 2200), ("murcielago.mp3", "off", 50.7, 4250, 51.2, 4000, 51.7, 3450, 52.1, 2950, 52.5, 2550), ("murcielago.mp3", "off", 55.7, 4220, 56.2, 3950, 56.6, 3500, 57, 3050, 57.6, 2570)],
    # Mustang GT500: a V8 of 5.4 litres with four camshafts, 60 cc more than the Vantage's.
    "mustang": [
        ("mustang_c.mp3", "idle", 25.8, 690, 27.2, 683),
        ("mustang_a.mp3", "on", 3.1, 1000, 5.8, 3270), ("mustang_a.mp3", "on", 7.7, 2180, 10.1, 3360), ("mustang_a.mp3", "on", 12.2, 2290, 18.3, 3470),
        ("mustang_b.mp3", "on", 2.8, 1570, 5.1, 3350), ("mustang_b.mp3", "on", 7.4, 2280, 11.7, 3730), ("mustang_b.mp3", "on", 13.7, 2420, 17, 3000, 22.2, 3440), ("mustang_b.mp3", "on", 24, 2520, 26.5, 2730, 32, 2750),
        ("mustang_a.mp3", "off", 29, 1640, 33, 1320, 38.5, 1130), ("mustang_c.mp3", "off", 22.5, 1080, 25, 760)],
    # A Jaguar XK revving: a V8 of four litres, also with four camshafts.
    "xk": [
        ("xk.mp3", "idle", 53, 600, 71, 600),
        ("xk.mp3", "on", 23.75, 3525, 24.5, 3960), ("xk.mp3", "on", 28.15, 975, 28.8, 3225), ("xk.mp3", "on", 29.6, 2610, 30.2, 2670), ("xk.mp3", "on", 31.7, 3110, 32.7, 3920),
        ("xk.mp3", "off", 13, 3450, 14.2, 2100), ("xk.mp3", "off", 15.85, 3450, 17.8, 1650), ("xk.mp3", "off", 24.7, 3900, 26, 2625, 27.6, 1160), ("xk.mp3", "off", 33, 3900, 34.4, 2210, 35.8, 930),
        ("xk.mp3", "off", 41.35, 3710, 43.2, 1650), ("xk.mp3", "off", 44.1, 3900, 45.4, 2250, 46.7, 1010), ("xk.mp3", "off", 48.2, 3750, 50, 2175, 51.4, 750)],
    # An Australian V8 Supercar flat out, for the top of the range.
    "supercar": [("supercar.mp3", "on", 0, 6700, .5, 7750, 1.15, 8650), ("supercar.mp3", "on", 1.5, 6750, 1.95, 7150)],
    # Chevrolet Caprice (V8, 5 litres), a few metres away, and the idle of a Cadillac Eldorado of 1978 at the exhaust.
    "caprice": [
        ("cadillac.mp3", "idle", 23.5, 685, 36.4, 685),
        ("caprice.mp3", "on", 10.9, 950, 12.4, 2020), ("caprice.mp3", "on", 60.1, 1035, 62, 1387, 64, 1522), ("caprice.mp3", "on", 55.7, 945, 59.8, 1000), ("caprice.mp3", "on", 49, 652, 53, 660),
        ("caprice.mp3", "off", 13.2, 1500, 15.7, 922), ("caprice.mp3", "off", 16.5, 885, 26.5, 862), ("caprice.mp3", "off", 28, 750, 42.8, 750)],
    # A ride in an Ikarus, whose engine was built in Hungary after the same MAN as SAVIEM's: a diesel with six cylinders lying on its side.
    "ikarus": [
        ("bus_ikarus.mp3", "idle", 1, 640, 44, 638), ("bus_ikarus.mp3", "idle", 284.5, 600, 296, 595),
        ("bus_ikarus.mp3", "on", 47, 870, 49, 1120, 50.9, 1440), ("bus_ikarus.mp3", "on", 65.1, 850, 66, 1130, 67, 1390, 68.7, 1540), ("bus_ikarus.mp3", "on", 69.3, 1285, 70.8, 1450), ("bus_ikarus.mp3", "on", 71.7, 1110, 75, 1260, 81.3, 1340), ("bus_ikarus.mp3", "on", 83.3, 1235, 88, 1290, 95, 1335),
        ("bus_ikarus.mp3", "on", 115.3, 1090, 117, 1290, 118.8, 1490), ("bus_ikarus.mp3", "on", 119.4, 1250, 120.5, 1350, 121.8, 1430), ("bus_ikarus.mp3", "on", 137.8, 700, 139, 1190, 140.3, 1470), ("bus_ikarus.mp3", "on", 142.4, 1090, 145.4, 1450),
        ("bus_ikarus.mp3", "on", 146.1, 1110, 149, 1290, 152, 1450), ("bus_ikarus.mp3", "on", 152.7, 1060, 160, 1095), ("bus_ikarus.mp3", "on", 192.5, 840, 193.5, 1250, 195.2, 1610), ("bus_ikarus.mp3", "on", 197.2, 1150, 199.5, 1460), ("bus_ikarus.mp3", "on", 200.4, 1110, 203, 1260, 206.5, 1440),
        ("bus_ikarus.mp3", "on", 222.3, 850, 223, 1090, 224, 1310), ("bus_ikarus.mp3", "on", 249.3, 1280, 251.5, 1610), ("bus_ikarus.mp3", "on", 252.5, 1215, 254, 1300, 256.8, 1450), ("bus_ikarus.mp3", "on", 257.4, 1055, 266, 1140, 272, 1165),
        ("bus_ikarus.mp3", "off", 95.6, 1315, 98, 1210, 99, 1110, 100.2, 880), ("bus_ikarus.mp3", "off", 122.9, 1060, 123.4, 1000, 124.8, 985, 125.6, 770), ("bus_ikarus.mp3", "off", 171.3, 1830, 172.1, 1810, 173, 1640, 173.7, 1240), ("bus_ikarus.mp3", "off", 176.3, 1260, 178, 1080, 179.3, 960),
        ("bus_ikarus.mp3", "off", 226.3, 1250, 227.5, 920, 229, 720, 230.5, 660), ("bus_ikarus.mp3", "off", 278.2, 1200, 280, 1120, 281, 980, 283, 660)],
    # An old bus in Oaxaca that pulls away from its stop: a diesel with six cylinders, from the pavement...
    "oaxaca": [
        ("bus_away.mp3", "idle", .1, 690, 2.7, 680),
        ("bus_away.mp3", "on", 2.95, 740, 4, 1310, 5.05, 1880), ("bus_away.mp3", "on", 5.55, 1500, 6.9, 1880), ("bus_away.mp3", "on", 8.4, 1480, 9.8, 1660, 11.5, 1900)],
    # ...and one in Omsk, from a seat in it.
    "omsk": [
        ("bus_omsk.mp3", "idle", 53, 700, 61.5, 700), ("bus_omsk.mp3", "idle", 184.5, 700, 194, 695),
        ("bus_omsk.mp3", "on", 21.6, 800, 22.5, 1120, 24, 1430), ("bus_omsk.mp3", "on", 25.2, 1220, 26.3, 1430, 26.9, 1460), ("bus_omsk.mp3", "on", 27.8, 960, 30.6, 1080),
        ("bus_omsk.mp3", "on", 33.6, 780, 35, 1370, 36.4, 1660), ("bus_omsk.mp3", "on", 37.2, 1030, 38.6, 1180), ("bus_omsk.mp3", "on", 69, 970, 71.7, 1260), ("bus_omsk.mp3", "on", 73, 960, 80, 960),
        ("bus_omsk.mp3", "off", 31.1, 1040, 32.4, 860, 33.2, 750), ("bus_omsk.mp3", "off", 38.9, 1170, 41, 1030, 43.1, 780), ("bus_omsk.mp3", "off", 85, 1140, 88, 1040, 91.5, 730)],
    # A Mercedes 190 D, whose diesel with four cylinders came after the 240 D's. It idles, and coasts from revving without a load: there it hardly knocks...
    "merc_d": [
        ("diesel_190.mp3", "idle", 28.2, 959, 33.4, 959), ("diesel_190.mp3", "idle", 40.2, 930, 43.3, 930), ("diesel_190.mp3", "idle", 2, 704, 3, 760, 4, 804, 5, 852, 6, 884),
        ("diesel_190.mp3", "off", 7.15, 2230, 8.05, 1920), ("diesel_190.mp3", "off", 8.75, 2470, 9.7, 2150), ("diesel_190.mp3", "off", 10.4, 2783, 11, 2591, 12, 2243, 13, 1907, 14, 1583, 14.8, 1343),
        ("diesel_190.mp3", "off", 19.8, 3080, 20, 2999, 21, 2723, 22, 2363, 23, 2015, 24, 1667, 25, 1355, 26, 1055), ("diesel_190.mp3", "off", 35.1, 2090, 36, 1787, 37, 1463, 38, 1139)],
    # ...so a Volkswagen's four pulls.
    "vw_d": [
        ("diesel_vw.mp3", "on", 21.5, 1130, 24.3, 1139), ("diesel_vw.mp3", "on", 24.7, 1200, 25.7, 3200), ("diesel_vw.mp3", "on", 27.4, 2447, 29.3, 2447), ("diesel_vw.mp3", "on", 30, 1787, 34.5, 1811), ("diesel_vw.mp3", "on", 34.9, 1850, 35.7, 3230),
        ("diesel_vw.mp3", "on", 48.4, 2387, 49.15, 4050), ("diesel_vw.mp3", "on", 49.7, 2930, 50.65, 3450), ("diesel_vw.mp3", "on", 52, 1823, 52.8, 3290), ("diesel_vw.mp3", "on", 78, 2435, 80.2, 2483), ("diesel_vw.mp3", "on", 88.1, 2230, 88.9, 3950)],
}
CYLINDERS = {"twocv": 2, "boxer": 2, "fiat": 2, "parallel": 2, "porsche": 6, "bmw": 6, "racer6": 6, "ferrari": 8, "v10": 8, "v10_as_12": 12, "murcielago": 12, "mustang": 8, "xk": 8, "supercar": 8, "caprice": 8, "ikarus": 6, "oaxaca": 6, "omsk": 6}      # the others have four


MUFFLED = {"escort", "mgb", "mustang"}       # recorded in the cabin, or with the microphone wrapped up: nothing much above 700 Hz
THIN = {"vw_d"}                              # recorded with a telephone: little below 200 Hz


class Engine:
    def __init__(self, speeds, takes, level_on, level_off, idle=None, air=None, voice={}, dull=0.0, banks=None, bass=None):
        self.speeds, self.takes, self.level_on, self.level_off, self.idle, self.air, self.voice, self.dull = speeds, takes, level_on, level_off, idle or takes[0], air, voice, dull
        self.banks, self.bass = banks, bass


class Banks:
    """The two rows of cylinders of a V engine, each from the recording of an engine in line. A Ferrari's V8 is two fours that fire in turn, its V12
    two sixes, and each row has its own exhaust. A microphone above the engine hears all cylinders alike: at low speed that leaves one clean
    note and a hiss. From behind the rows are never quite alike, and one hears them chase each other.
    `one`, `two`: the recordings for each row. `fainter`: by how much the second is fainter (dB), for as many of the lowest speeds as are made this
    way. `air`: how loud the treble of the engine's own recording is against that of the rows (dB). `voice`, `idling`: as `voice` in Engine, but only for
    these speeds, and for the idle."""
    def __init__(self, one, two, fainter, air, voice, idling):
        self.one, self.two, self.fainter, self.air, self.voice, self.idling = one, two, fainter, air, voice, idling


# `takes`: the recordings, the main one first; the others fill in the speeds it lacks. `idle`: whose idle. `air`: where the treble of a muffled one comes
# from. `bass`: where a thin one gets its low notes. `level_on`, `level_off`: loudness at each speed; the first is the idle's. `voice`: dB per frequency. `dull`: dB less per octave above 1 kHz.
ENGINES = {
    # Citroën 2CV 6: 602 cc, two cylinders.
    "rolltop": Engine([850, 1500, 2500, 3900, 5600], ["twocv", "boxer"], [-28, -26, -23.5, -20, -17], [-28, -28, -26, -24, -22], "boxer"),
    # Fiat 500 L: 499 cc, two cylinders in the tail.
    "twin500": Engine([950, 1500, 2500, 3700, 5000], ["fiat", "parallel"], [-28, -25.5, -23, -19.5, -17], [-28, -27.5, -26, -24, -22], "parallel"),
    # Renault 4, 5 TL and Lauréate, 9 and 11: the Cléon block with its rattling tappets. The Solara's from Poissy rattles as well.
    "cleon": Engine([800, 1500, 2500, 3900, 5700], ["cleon"], [-27.5, -25, -22, -18.5, -16], [-27.5, -27, -25, -23, -20.5]),
    # Fiesta, Golf, 205, 305 and BX: small fours that rev.
    "small4": Engine([850, 1500, 2500, 3900, 5900], ["escort", "cleon"], [-27.5, -25, -22, -18.5, -16], [-27.5, -27, -25, -23, -20.5], air="cleon"),
    # Peugeot 504, 505 and J7.
    "xc4": Engine([800, 1500, 2300, 3300, 5200], ["p404", "mgb", "escort"], [-27, -24.5, -22, -18.5, -16], [-27, -26.5, -25, -23, -20.5], air="p404"),
    # Mercedes 230 E, Saab 99, Citroën CX: two litres and more, better silenced.
    "tourer4": Engine([800, 1500, 2300, 3300, 5400], ["mgb", "p404", "escort"], [-27, -24.5, -22, -18.5, -16], [-27, -26.5, -25, -23, -20.5], "p404", "p404", dull=1.5),
    # Renault 17 TS: twin-choke carburettor and an open exhaust.
    "coupe": Engine([850, 1600, 2700, 3800, 6100], ["mgb", "escort"], [-27, -24.5, -21.5, -17.5, -15], [-27, -26.5, -24.5, -22, -19.5], air="cleon", voice={250: 0, 700: 2, 2500: 2}),
    # Citroën GS 1220: a flat four cooled by air.
    "flat4": Engine([850, 1600, 2600, 4200, 6400], ["beetle", "escort"], [-28, -25.5, -22.5, -19, -16.5], [-28, -27.5, -25.5, -23.5, -21], air="beetle", voice={500: 0, 1000: 1, 3000: 2}),
    # Alfasud: a flat four as well, but cooled by water, with a camshaft on each side and an exhaust one hears.
    "boxer4": Engine([900, 1700, 2800, 4200, 6000], ["alfa", "beetle"], [-27.5, -25, -21.5, -17.5, -15.5], [-27.5, -27, -24.5, -22.5, -20], "beetle", voice={130: 0, 230: 5, 400: 3, 900: 2, 2500: 2}),
    # Volkswagen Beetle: 1.3 litres that whir behind the seats and never turn fast.
    "vw4": Engine([800, 1400, 2000, 2900, 4300], ["beetle", "alfa"], [-27.5, -25, -22.5, -19, -16], [-27.5, -27, -25, -23, -20.5], voice={150: 1, 500: 0}),
    # Fiat Ritmo Abarth 130 TC: two litres, two camshafts, two double carburettors and a sports exhaust.
    "twincam": Engine([950, 1700, 2800, 4300, 6300], ["escort", "mgb"], [-26.5, -23.5, -20.5, -16.5, -14], [-26.5, -26, -23.5, -21, -18.5], "mgb", "cleon", voice={150: 2, 400: 1, 1000: 2, 3000: 2}),
    # Porsche 911 SC: a flat six of three litres, cooled by air.
    "flat6": Engine([900, 1650, 2700, 3900, 6100], ["porsche", "racer6"], [-26.5, -24, -20.5, -16.5, -14], [-26.5, -26, -24, -21.5, -18.5], "bmw", voice={200: 1, 700: 2, 2000: 1}),
    # BMW 320: a straight six of two litres.
    "inline6": Engine([800, 1550, 2700, 4300, 6100], ["bmw", "racer6"], [-27.5, -25, -21.5, -17.5, -15], [-27.5, -27, -25, -22, -19.5], voice={150: 0, 300: 2, 700: 2, 2000: 0}, dull=.5),
    # Ferrari 308 GTS: a V8 that sounds like two fours chasing each other.
    "flatv8": Engine([1000, 1800, 2900, 4500, 7000], ["ferrari", "v10"], [-26, -23, -20, -16, -13.5], [-26, -25, -22.5, -20, -17.5], voice={500: 0, 1000: 2, 2500: 2},
        banks=Banks(["mgb"], ["p404"], [4, 3, 2], 0, {60: -8, 125: -9, 250: 3, 500: 5, 1000: 2, 2000: 0, 4000: -3}, {65: -14, 125: 2, 250: 5, 500: 3, 1000: 0, 2000: -2, 4000: -5})),
    # Lamborghini Countach: a V12 of 4.8 litres with four camshafts and six double carburettors right behind one's ears.
    "v12": Engine([1000, 1700, 2800, 4300, 6700], ["murcielago", "v10_as_12"], [-26, -23, -20, -16, -13.5], [-26, -25, -22.5, -20, -17.5], voice={60: 5, 125: 6, 250: 2, 400: -1, 1000: 0, 2500: 0, 5000: -4, 10000: -6}),
    # Ferrari 275 GTB: a V12 of 3.3 litres. No free recording of one was found, so its two rows come from sixes in line at every speed, and only the treble from the other V12.
    "colombo": Engine([950, 1650, 2700, 4300, 6700], ["murcielago", "v10_as_12"], [-26, -23, -20, -16, -13.5], [-26, -25, -22.5, -20, -17.5],
        banks=Banks(["bmw", "racer6"], ["bmw", "racer6"], [4, 4, 3.5, 3, 2.5], 3, {60: 0, 220: -2, 500: 1, 1200: 2, 2500: 1, 6000: -3}, {60: 0, 250: 2, 700: 0, 2000: -3, 6000: -6})),
    # Jaguar XJ12: a V12 of 5.3 litres that was built to be silent. Made like the Ferrari's, from two rows of straight sixes, but hushed: little treble, and both rows almost alike.
    "velvet12": Engine([700, 1550, 2700, 4300, 6100], ["murcielago", "v10_as_12"], [-29.5, -27, -24, -20.5, -17], [-29.5, -29, -27.5, -25, -22],
        banks=Banks(["bmw", "racer6"], ["bmw", "racer6"], [3.5, 3.5, 3.5, 3, 3], -3, {60: 1, 220: 0, 500: -1, 1000: -3, 2000: -6, 4000: -9, 8000: -12}, {60: 1, 250: 1, 700: -2, 2000: -6, 6000: -10})),
    # Aston Martin V8 Vantage.
    "v8sport": Engine([750, 1500, 2400, 3600, 6000], ["mustang", "supercar", "xk"], [-26.5, -23.5, -20.5, -16.5, -14], [-26.5, -25.5, -23.5, -21, -18.5], air="xk", voice={100: 2, 500: 1, 1000: 0}),
    # Lincoln Town Car.
    "landau": Engine([650, 1050, 1500, 2100, 3700], ["caprice", "mustang", "xk"], [-26.5, -24, -21.5, -18.5, -15.5], [-26.5, -26, -24.5, -22.5, -20], air="xk", voice={100: 2, 500: 0}, dull=1.5),
    # Rolls-Royce Corniche: a V8 of 6.75 litres that nobody is meant to hear.
    "hush8": Engine([600, 1000, 1400, 2000, 3500], ["caprice", "xk", "mustang"], [-29.5, -27, -24.5, -21.5, -18], [-29.5, -29, -27.5, -25.5, -23], voice={100: 1, 400: 0}, dull=3.0),
    # The taxis (Peugeot 504 GLD and 505 GRD, Mercedes 240 D), Mercedes 220 D, Peugeot J9 and SAVIEM SG2: diesels with four cylinders. They knock loudest when they idle.
    "diesel4": Engine([750, 1400, 2200, 3200, 4500], ["vw_d", "merc_d"], [-25.5, -23.5, -21, -18, -16], [-25.5, -25.5, -24, -22, -20], "merc_d", voice={1000: 0, 2500: 2, 5000: 2.5}, bass="merc_d"),
    # SAVIEM SC 10: a diesel with six cylinders and 5.5 litres that never turns fast.
    "bus": Engine([560, 950, 1400, 1900, 2500], ["ikarus", "oaxaca", "omsk"], [-24.5, -21.5, -18.5, -16, -14.5], [-24.5, -24, -23, -21.5, -20]),
}

# --- Following the engine --------------------------------------------------------------------------------


def smoothed(x, width):
    """x averaged over about `width` samples to each side (three plain averages in a row: as quick for wide ones as for narrow ones)."""
    size = max(1, int(round(width * 2)))
    for _ in range(3):
        x = uniform_filter1d(x, size, mode="nearest")
    return x


def unroll(x, rate, cycles, per):
    """x with `per` samples for each engine cycle. `cycles`: how many cycles have passed at each sample of x."""
    return unrolled(resample_poly(x, 4, 1), rate, cycles, per)


def unrolled(fine, rate, cycles, per):
    """The same for a sound that has four times as many samples already."""
    first, last = int(np.ceil(cycles[0])), int(np.floor(cycles[-1]))
    at = np.interp(np.arange(first * per, last * per) / per, cycles, np.arange(len(cycles)))
    return np.interp(at * 4, np.arange(len(fine)), fine), at / rate


def best_path(score, reach, stiff):
    """The best way through a table of scores (moment, choice) that never jumps."""
    cost, back = score[0].copy(), np.zeros(score.shape, np.int32)
    step = np.arange(-reach, reach + 1)
    for t in range(1, len(score)):
        near = np.lib.stride_tricks.sliding_window_view(np.pad(cost, reach, constant_values=-1e9), 2 * reach + 1) - stiff * (step / reach) ** 2
        k = near.argmax(1)
        back[t] = np.arange(len(cost)) + step[k]
        cost = score[t] + near[np.arange(len(cost)), k]
    path = [int(cost.argmax())]
    for t in range(len(score) - 1, 0, -1):
        path.append(int(back[t][path[-1]]))
    return np.array(path[::-1])


def crank(x, points, count):
    """Engine cycles passed at each sample of x, from a rough idea of the engine speed: `points` = [(s, rpm)...]."""
    q = 8
    y, rate = resample_poly(x, 1, q), RATE / q
    t = np.arange(len(y)) / rate
    rpm = np.exp(np.interp(t, [p[0] for p in points], np.log([p[1] for p in points])))
    per = 256
    for width, choices in ((.16, 81), (.035, 41)):
        cycles = np.cumsum(rpm) / 120.0 / rate
        z, when = unroll(y, rate, cycles, per)
        long = int(np.clip(.35 * np.median(rpm) / 120.0, 4, 20)) * per
        long = min(long, len(z))
        hop = max(per // 4, int(.012 * np.median(rpm) / 120.0 * per))
        frames = np.lib.stride_tricks.sliding_window_view(z, long)[::hop] * np.hanning(long)
        size = 4 * long
        s = np.abs(np.fft.rfft(frames, size))
        fine = size / per                                       # bins per multiple of the cycle's frequency
        s = s / (smoothed(s, 1.5 * fine) + 1e-9)
        s = np.log1p(s)
        top = int(min(100, 1100.0 / (np.median(rpm) / 120.0), rate * .45 / (rpm.max() / 120.0)))
        k = np.arange(1, top + 1)
        weight = np.where(k % count == 0, 1.0, np.where(k % 2 == 0, .6, .35)) / np.sqrt(np.maximum(k / count, 1.0))
        choice = np.linspace(-width, width, choices)
        bins = np.minimum(np.round(np.exp(choice)[:, None] * k * fine).astype(int), s.shape[1] - 1)
        score = (s[:, bins] * weight).sum(2) / weight.sum()
        path = best_path(score - .15 * (choice / width) ** 2, 4, .02)
        middle = when[np.minimum(np.arange(len(frames)) * hop + long // 2, len(when) - 1)]
        rpm = rpm * np.exp(np.interp(t, middle, smoothed(choice[path], 2.0)))
    # The notes of the engine say how far the crank really is: their phases must stand still. All of them together, each as far as it is
    # a clean note: reflections turn the phase of a single one back and forth, and the others would wobble with it.
    cycles = np.cumsum(rpm) / 120.0 / rate
    turned, weight = 0.0, 1e-20
    for k in sorted({count // 2 or 1, count, count * 3 // 2, 2 * count, 5 * count // 2, 3 * count, 4 * count}):
        if k * rpm.max() / 120.0 > .4 * rate:
            break
        wave = y * np.exp(-2j * np.pi * k * cycles)
        quick, slow = (smoothed(wave.real, w * rate) + 1j * smoothed(wave.imag, w * rate) for w in (.012, .045))
        clean = np.clip(np.mean(np.abs(slow) ** 2) / np.mean(np.abs(quick) ** 2) * 1.6 - .6, .001, 1.0)      # noise: 0, a note: 1
        slow = slow / np.sqrt(np.mean(np.abs(slow) ** 2) + 1e-20) * clean ** 1.5
        turned = turned + k * np.imag(np.conj(slow) * np.gradient(slow))
        weight = weight + k * k * np.abs(slow) ** 2
    turned, weight = smoothed(turned, .01 * rate), smoothed(weight, .01 * rate)
    cycles = cycles + np.cumsum(turned / (weight + .02 * weight.mean())) / (2 * np.pi)
    cycles = np.maximum.accumulate(cycles)
    return np.interp(np.arange(len(x)) / RATE, t, cycles)


CRANK = 2           # raise it after a change to crank(), or the old results stay in use
_followed = {}
_steady = {}


def sweeps(take, load):
    """The sweeps of a recording, followed: [(sound with four times as many samples, cycles)]."""
    if (take, load) not in _followed:
        found = []
        for name, what, *points in SWEEPS[take]:
            if what != load:
                continue
            points = list(zip(points[::2], points[1::2]))
            x = part(name, points[0][0], points[-1][0])
            # Following a sweep takes seconds, and several engines share recordings: keep the result.
            key = hashlib.md5(repr((name, points, CYLINDERS.get(take, 4), CRANK)).encode()).hexdigest()[:12]
            path = os.path.join(RAW, "crank_%s_%s.npy" % (name.split(".")[0], key))
            if not os.path.exists(path):
                cycles = crank(x, [(s - points[0][0], rpm) for s, rpm in points], CYLINDERS.get(take, 4))
                np.save(path + ".%d.npy" % os.getpid(), cycles.astype(np.float64))
                os.replace(path + ".%d.npy" % os.getpid(), path)
            found.append((resample_poly(x, 4, 1), np.load(path)))
        _followed[take, load] = found
    return _followed[take, load]


# --- Balance ---------------------------------------------------------------------------------------------

EDGES = 25.0 * 2.0 ** (np.arange(0, 24 * 9.4 + 1) / 24.0)
MIDDLE = np.sqrt(EDGES[1:] * EDGES[:-1])


def envelope(x, width=.33):
    """Level of each part of the scale (dB, smoothed over `width` octaves), as if x had the loudness 0."""
    f = freqs(len(x))
    p = np.histogram(f, EDGES, weights=np.abs(np.fft.rfft(x)) ** 2)[0]
    reach = np.exp(-.5 * (np.arange(-60, 61) / 24.0 / width) ** 2)
    p = np.convolve(p, reach / reach.sum(), "same") / len(x) ** 2
    return 10.0 * np.log10(p + 1e-13) - loudness(x)


def shaped(x, gain, limit=18.0):
    """x with a gain (dB) for each part of the scale."""
    f = freqs(len(x))
    gain = np.clip(gain, -limit, limit)
    return apply(x, db(np.interp(np.log2(np.maximum(f, 1.0)), np.log2(MIDDLE), gain)))


def curve(points):
    """{Hz: dB} for each part of the scale."""
    return np.interp(np.log2(MIDDLE), np.log2(list(points)), list(points.values())) if points else np.zeros(len(MIDDLE))


# What one hears a few metres behind a car, in dB per octave against the loudness of the whole: the average of the recordings made in the open.
BEHIND_ON = {300: -1, 500: -3.5, 1000: -6.5, 2000: -9, 4000: -14, 8000: -20, 16000: -30}
BEHIND_OFF = {300: -2, 500: -5, 1000: -7, 2000: -9.5, 4000: -14, 8000: -19, 16000: -30}


def behind(x, firing, wanted, share=.75):
    """x drawn towards the balance behind the car, from its second firing note on. What lies below is the engine's own."""
    lacks = curve(wanted) - 10 * np.log10(24.0) - envelope(x, .5)
    above = np.clip(np.log2(MIDDLE / max(1.6 * firing, 200.0)), 0, 1)
    return shaped(x, share * above * lacks, 20.0)


# --- Loops -----------------------------------------------------------------------------------------------

def runs(take, load, rpm, per, reach):
    """Pieces of whole cycles near `rpm`: [(sound, how much slower or faster it was (octaves) in each cycle)]."""
    if (take, load, per) not in _steady:
        _steady.clear()                         # one speed after the other
        _steady[take, load, per] = [unrolled(x, RATE, cycles, per) for x, cycles in sweeps(take, load)]
    found = []
    for z, when in _steady[take, load, per]:
        count = len(z) // per
        if count < 6:
            continue
        speed = 120.0 / np.gradient(when[::per][:count])
        off = np.log2(smoothed(speed, 1.0) / rpm)
        good = np.abs(off) <= reach
        good[:1] = good[-1:] = False
        edge = np.flatnonzero(np.diff(np.r_[0, good.astype(int), 0])).reshape(-1, 2)
        found += [(z[a * per:b * per], off[a:b]) for a, b in edge if b - a >= 4]
    return found


def moved(levels, octaves):
    """An envelope moved up the scale."""
    scale = np.log2(MIDDLE)
    return np.interp(scale - octaves, scale, levels)


def unshift(x, octaves):
    """Puts back what unrolling did to the pipes and the body, which sound the same at any engine speed. x came from `octaves` higher
    and now lies that much too low."""
    if abs(octaves) < .02:
        return x
    now = envelope(x, .25)
    return shaped(x, .8 * (moved(now, octaves) - now), 14.0)


def evened(x, per):
    """Without the swell of a car that drives by or a throttle that opens."""
    f = freqs(len(x))
    heard = apply(x, a_weight(f)) ** 2
    wide = max(per * 2.0, .16 * RATE)
    return x / np.sqrt(smoothed(heard, wide) + 1e-14)


def steady(x, per, share):
    """A loop whose balance stays the same from beginning to end, without passing noises (voices, birds, gravel). The pieces come from
    different moments of a drive: without this it would swell and fade in every turn of the loop."""
    size = int(max(.07 * RATE, 2 * per)) // 4 * 4
    hop = len(x) / np.ceil(len(x) / (size / 4))
    starts = np.round(np.arange(0, len(x) - .5, hop)).astype(int)
    window = np.sin(np.pi * (np.arange(size) + .5) / size)
    at = (starts[:, None] + np.arange(size)) % len(x)
    s = np.fft.rfft(x[at] * window)
    f = np.fft.rfftfreq(size, 1.0 / RATE)
    # How loud each part of the scale (a third of an octave) is at each moment, against its average.
    middle = 31.5 * 2.0 ** (np.arange(0, 28) / 3.0)
    part_of = np.exp(-.5 * (np.log2(np.maximum(f, 1.0) / middle[:, None]) / .17) ** 2)
    level = np.abs(s) ** 2 @ part_of.T + 1e-16
    reach = max(1.0, .11 * RATE / hop)
    level = uniform_filter1d(uniform_filter1d(level, int(2 * reach) | 1, axis=0, mode="wrap"), int(2 * reach) | 1, axis=0, mode="wrap")
    gain = np.clip(.5 * share * np.log(level.mean(0) / level), -1.6, 1.4)
    near = np.interp(np.log2(np.maximum(f, 1.0)), np.log2(middle), np.arange(len(middle)))
    low_one = np.minimum(near.astype(int), len(middle) - 2)
    s = s * np.exp(gain[:, low_one] * (1 - near + low_one) + gain[:, low_one + 1] * (near - low_one))
    # Whatever stands out from what a note usually does was not the engine.
    much = np.abs(s)
    s = s * np.minimum(1.0, 2.0 * np.median(much, axis=0) / (much + 1e-12))
    out, sum_of = np.zeros(len(x)), np.zeros(len(x))
    np.add.at(out, at, np.fft.irfft(s, size) * window)
    np.add.at(sum_of, at, np.broadcast_to(window ** 2, at.shape))
    out = out / sum_of
    # And the whole as loud everywhere.
    wide = int(max(.05 * RATE, 1.5 * per)) | 1
    heard = apply(out, a_weight(freqs(len(out)))) ** 2
    heard = uniform_filter1d(uniform_filter1d(heard, wide, mode="wrap"), wide, mode="wrap")
    return out * np.clip((heard.mean() / (heard + 1e-16)) ** (.5 * share), .5, 2.2)


def joined(pieces, per, count, rng):
    """A loop of `count` cycles from pieces of whole cycles."""
    blend = max(1, int(round(.10 * RATE / per)))        # cycles that overlap, about 0.1 s
    pieces = [p for p in pieces if len(p) // per >= blend * 2 + 2] or pieces
    used = [np.zeros(len(p) // per) for p in pieces]
    ramp = np.linspace(0, np.pi / 2, blend * per)
    up, down = np.sin(ramp), np.cos(ramp)

    def fit(a, b):
        return float(np.dot(a, b) / np.sqrt(np.dot(a, a) * np.dot(b, b) + 1e-20))

    def laid(old, new):
        """One into the other, without a bump in loudness however alike they are."""
        like = np.clip(fit(old, new), -.7, 1)
        return (old * down + new * up) / np.sqrt(1 + 2 * like * up * down)

    # Begin where the longest piece begins, and go on from place to place.
    order = sorted(range(len(pieces)), key=lambda i: -len(pieces[i]))
    i, at = order[0], 0
    out = pieces[i][:0]
    while True:
        take = min(len(pieces[i]) // per - at, count + blend * 2 - len(out) // per)
        chunk = pieces[i][at * per:(at + take) * per]
        used[i][at:at + take] += 1
        if len(out):
            out = np.concatenate([out[:-blend * per], laid(out[-blend * per:], chunk[:blend * per]), chunk[blend * per:]])
        else:
            out = chunk.copy()
        if len(out) // per >= count + blend:
            break
        # Where does it go on best? Not where it has been.
        end, options = out[-blend * per:], []
        for j, p in enumerate(pieces):
            for a in range(0, len(p) // per - blend * 2 - 1):
                run = len(p) // per - a
                again = used[j][a:a + 12].mean()
                options.append((fit(end, p[a * per:(a + blend) * per]) - .5 * again + .15 * min(run / 16.0, 1.0) + .02 * rng.random(), j, a))
        if not options:
            i, at = order[0], 0
            continue
        _, i, at = max(options)
    out = out[:(count + blend) * per]
    start = laid(out[count * per:], out[:blend * per])       # the end runs into the beginning
    return np.concatenate([start, out[blend * per:count * per]])


def gather(takes, load, rpm):
    """The recording to use at this speed: the first that has enough, or else the one that comes nearest."""
    per = 2 * int(round(RATE * 120.0 / rpm / 2))
    seconds = 1.1
    near = []
    for take in takes:
        for reach in (.10, .16, .24, .34) if load != "idle" else (.5, 1.0):
            found = runs(take, load, rpm, per, reach)
            if sum(len(p) for p, _ in found) >= seconds * RATE:
                return take, per, found
        near.append(take)
    best = None
    for place, take in enumerate(near):     # none was that fast: from the nearest speed there is, and rather from the right car
        for reach in (.45, .6, .8, 1.0, 1.3, 1.6):
            found = runs(take, load, rpm, per, reach)
            if sum(len(p) for p, _ in found) >= .6 * RATE:
                if best is None or reach + .2 * place < best[0]:
                    best = reach + .2 * place, take, found
                break
    return best[1], per, best[2]


def raw_loop(takes, load, rpm):
    """A loop as recorded: (recording, samples per cycle, sound)."""
    take, per, found = gather(takes, load, rpm)
    rng = np.random.default_rng(int(rpm))
    pieces = []
    for x, off in found:
        pieces.append(evened(unshift(evened(x, per), float(np.mean(off))), per))
    count = 5 * int(round((IDLE_SECONDS if load == "idle" else SECONDS) * rpm / 120.0 / 5))
    x = steady(joined(pieces, per, count, rng), per, .6 if load == "idle" else .9)
    f = freqs(len(x))
    lowest = .45 * rpm / 120.0 * CYLINDERS.get(take, 4)
    return take, per, leveled(apply(x, high(f, max(lowest, 24.0), 3) * low(f, 15000.0, 2)), 0.0)


def two_rows(e, load, rpm):
    """The same as whole_loop for an engine put together from its two rows of cylinders."""
    b = e.banks
    one, per, x = raw_loop(b.one, load, rpm)
    two, _, y = raw_loop(b.two, load, rpm)
    count = CYLINDERS.get(one, 4)
    # The second row fires halfway between two firings of the first. If both come from one recording, it also plays other cycles of it.
    late = per / (2 * count) + (len(y) // per // 2 * per + per / count if one == two else 0)
    y = np.roll(y, turned_to(y, x, per, per) + int(round(late))) if one != two else np.roll(y, int(round(late)))
    x = leveled(x + db(-b.fainter[e.speeds.index(rpm)]) * y, 0.0)
    own, _, air = raw_loop([e.idle] if load == "idle" else e.takes, load, rpm)
    air = np.roll(air, turned_to(air, x, per, per))
    top = high(freqs(len(x)), 700.0, 2)
    x = steady(x + db(b.air) * apply(air, top), per, .6 if load == "idle" else .9)
    x = behind(x, rpm / 60.0 * count, BEHIND_ON if load == "on" else BEHIND_OFF)
    return "%s+%s+%s" % (one, two, own), per, shaped(x, curve(b.idling if load == "idle" else b.voice))


def whole_loop(e, load, rpm):
    """A loop with all it needs but its loudness and its place in the turn: (recordings, samples per cycle, sound)."""
    if e.banks and e.speeds.index(rpm) < len(e.banks.fainter):
        return two_rows(e, load, rpm)
    take, per, x = raw_loop([e.idle] if load == "idle" else e.takes, load, rpm)
    if take in MUFFLED and e.air:
        other = raw_loop([e.air], load, rpm)[2]
        other = np.roll(other, turned_to(other, x, per, per))
        f = freqs(len(x))
        top = high(f, 700.0, 2)
        x = apply(x, np.sqrt(1 - top ** 2)) + apply(other, top)
        take = "%s+%s" % (take, e.air)
    if take in THIN and e.bass:
        other = raw_loop([e.bass], "off", rpm)[2]
        other = np.roll(other, turned_to(other, x, per, per))
        x = x + apply(other, low(freqs(len(x)), 200.0, 3))
        take = "%s+%s" % (take, e.bass)
    x = behind(x, rpm / 120.0 * CYLINDERS.get(take.split("+")[0], 4), BEHIND_ON if load == "on" else BEHIND_OFF)
    return take, per, shaped(x, curve(e.voice) - e.dull * np.maximum(np.log2(MIDDLE / 1000.0), 0.0))


def layers(e):
    """(name, load, rpm, loudness) of every loop of an engine."""
    yield "idle", "idle", e.speeds[0], e.level_on[0]
    for k in range(1, len(e.speeds)):
        yield "on%d" % k, "on", e.speeds[k], e.level_on[k]
        yield "off%d" % k, "off", e.speeds[k], e.level_off[k]


def turned_to(x, other, per, per_other):
    """By how many samples x must be turned for its firings to fall together with those of another loop."""
    grid = 512

    def cycle(x, per):
        mean = x[:len(x) // per * per].reshape(-1, per).mean(0)
        s = np.fft.rfft(mean)
        s = np.concatenate([s, np.zeros(max(0, grid // 2 + 1 - len(s)))])[:grid // 2 + 1]
        s[0] = 0
        s[40:] = 0
        return s / np.sqrt(np.sum(np.abs(s) ** 2) + 1e-20)

    match = np.fft.irfft(np.conj(cycle(x, per)) * cycle(other, per_other), grid)
    return int(round(match.argmax() / grid * per))


def in_step(made):
    """Turns every loop until its firings fall together with those of its neighbours: {name: (samples per cycle, rpm, sound)}."""
    done = {}
    for name in sorted(made, key=lambda n: (made[n][1], n[:2] == "of")):
        per, rpm, x = made[name]
        if done:
            before = min(done, key=lambda n: (abs(np.log(made[n][1] / rpm)), n[:2] != name[:2]))
            x = np.roll(x, turned_to(x, done[before], per, made[before][0]))
        done[name] = x
    return done


def build(name, out):
    e = ENGINES[name]
    made, source = {}, []
    for layer, load, rpm, _ in layers(e):
        take, per, x = whole_loop(e, load, rpm)
        made[layer] = (per, rpm, x)
        source.append("%s=%s" % (layer, take))
    ready = in_step(made)
    for layer, _, rpm, level in layers(e):
        # Written as if it turned at REFERENCE rpm.
        save("%s_%s" % (name, layer), soft(leveled(ready[layer], level, RATE), .92), int(round(made[layer][0] * REFERENCE / 120.0)), True, out, RATE)
    print("%s: %s" % (name, "  ".join(source)))


if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    wanted = [a for a in args if a in ENGINES] or list(ENGINES)
    if len(wanted) == 1:
        build(wanted[0], folder)
    else:
        with ProcessPoolExecutor(3) as pool:
            for job in [pool.submit(build, name, folder) for name in wanted]:
                job.result()
