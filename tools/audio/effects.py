"""Makes the other sounds of the cars: tires, wind, crashes, horns, doors, starters, overrun pops, shifts, reverse whine.

  tools/paris/.venv/Scripts/python.exe tools/audio/effects.py [name ...] [--out folder]

Like the engines, everything is worked out here; nothing is recorded.
"""
import sys
import numpy as np
from soundkit import (RATE, OUT, apply, balance, band, bell, db, fade, freqs, high, leveled, low, noise, resonance, save, soft,
                      wander)

HALF = RATE // 2


def seconds(t, rate=RATE):
    return int(round(t * rate))


def turning(rng, n, rate, pitch, sway, speed):
    """Phase of a tone that wanders around `pitch` and ends where it began."""
    f = pitch * (1.0 + sway * wander(rng, n, rate, speed))
    phase = np.cumsum(f) / rate
    return 2 * np.pi * (phase - np.arange(1, n + 1) / n * (phase[-1] - round(phase[-1])))


def ring(n, rate, modes):
    """Sum of dying tones: (frequency, seconds to die away, strength, phase)."""
    t = np.arange(n) / rate
    out = np.zeros(n)
    for f, life, strength, phase in modes:
        k = min(n, int(life * 7 * rate))
        out[:k] += strength * np.exp(-t[:k] / life) * np.sin(2 * np.pi * f * t[:k] + phase)
    return out


def even(x, level):
    """Scales x to a plain average level in dB (for thuds, whose low notes the ear's weighting would blow up)."""
    return x * db(level) / np.sqrt(np.mean(x * x))


def convolve(a, b, n):
    size = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    return np.fft.irfft(np.fft.rfft(a, size) * np.fft.rfft(b, size), size)[:n]


# --- Loops ---------------------------------------------------------------------------------------------

def roll():
    """Tires on asphalt at 20 m/s."""
    rng = np.random.default_rng(101)
    n = seconds(6, HALF)
    f = freqs(n, HALF)
    x = apply(noise(rng, n), band(f, 90, 1500, 1) * bell(f, 850, .5, 6) * bell(f, 150, .6, 7))
    x = leveled(x, 0, HALF) * (1 + .12 * wander(rng, n, HALF, 3) + .1 * wander(rng, n, HALF, 24))
    return leveled(x, -20, HALF), HALF, True


def wind():
    """Air rushing past the car at speed."""
    rng = np.random.default_rng(102)
    n = seconds(7, HALF)
    f = freqs(n, HALF)
    a = apply(noise(rng, n), band(f, 90, 420, 1))
    b = apply(noise(rng, n), band(f, 500, 1900, 1))
    x = leveled(a, 0, HALF) * (1 + .3 * wander(rng, n, HALF, 1.2)) + leveled(b, -5, HALF) * (1 + .4 * wander(rng, n, HALF, 2.0))
    return leveled(x, -20, HALF), HALF, True


def skid():
    """Sliding tires: sharp rubber stick-slip screech over gravelly asphalt scrub."""
    rng = np.random.default_rng(103)
    n = seconds(3.5)
    f = freqs(n)
    # Sharp rubber tread resonances excited by gritty noise -> authentic screech without organ-like purity.
    grit = noise(rng, n) * (0.75 + 0.40 * wander(rng, n, RATE, 11) + 0.22 * wander(rng, n, RATE, 42))
    modes = sum(
        g * np.abs(resonance(f, c, q))
        for c, q, g in ((920, 32, 0.9), (1160, 36, 1.0), (1440, 30, 0.75), (2280, 24, 0.45), (2940, 22, 0.28))
    )
    squeal = apply(grit, modes * band(f, 520, 4200, 1))
    # Coupled stick-slip rubber harmonics with tight drift + micro-roughness.
    tones = np.zeros(n)
    for pitch, strength in ((930, 0.85), (1175, 0.75), (1460, 0.45)):
        phase = turning(rng, n, RATE, pitch, .022, 4.5) + .18 * wander(rng, n, RATE, 38)
        tone = sum(np.sin(phase * h + .4 * h) / h ** 2.0 for h in range(1, 4))
        tones += strength * tone * np.clip(.72 + .42 * wander(rng, n, RATE, 5.5), .15, 1.45)
    tones = apply(tones, band(f, 600, 3600, 1))
    scrub = apply(noise(rng, n), band(f, 280, 2600, 1) * bell(f, 820, .7, 5)) * (1 + .30 * wander(rng, n, RATE, 22))
    out = leveled(squeal, 0) + leveled(tones, -2.5) + leveled(scrub, -7.5)
    return soft(leveled(out, -17.5)), RATE, True


def scrape():
    """Bodywork dragging along something hard."""
    rng = np.random.default_rng(104)
    n = seconds(3)
    f = freqs(n)
    grit = noise(rng, n) * np.maximum(wander(rng, n, RATE, 90), -.2) ** 2 * (1 + .7 * wander(rng, n, RATE, 9))
    body = sum(rng.uniform(.4, 1.0) * resonance(f, c, rng.uniform(8, 25)) * np.exp(1j * rng.uniform(0, 6.3))
               for c in np.geomspace(240, 5200, 22) * rng.uniform(.9, 1.1, 22))
    x = leveled(apply(grit, body), 0) + leveled(apply(grit, band(f, 900, 6000, 1)), -5)
    return soft(leveled(x, -19)), RATE, True


def reverse_whine():
    """Straight-cut reverse gear whine: iconic classic car transmission hum, pitch-scaled by reverse speed."""
    rng = np.random.default_rng(105)
    n = seconds(2.5)
    f = freqs(n)
    # Periodic fundamental at 420 Hz (exact integer cycles over 2.5 s -> 1050 cycles) + 2nd/3rd mesh harmonics.
    t = np.arange(n) / RATE
    base = 420.0
    x = (np.sin(2 * np.pi * base * t)
         + 0.42 * np.sin(2 * np.pi * base * 2 * t + 0.7)
         + 0.16 * np.sin(2 * np.pi * base * 3 * t + 1.4))
    x *= 1.0 + 0.12 * wander(rng, n, RATE, 8)
    grit = apply(noise(rng, n), band(f, 320, 2400, 1) * bell(f, 840, .5, 6))
    out = leveled(apply(x, band(f, 250, 2800, 1)), 0) + leveled(grit, -10)
    return soft(leveled(out, -24)), RATE, True


def horn(notes, shape, level=-15):
    """A steel plate hammered against its own magnet: a buzz, shaped by a short trumpet or a disc."""
    def make():
        rng = np.random.default_rng(int(sum(notes) * 3))
        n = RATE
        t = np.arange(n) / RATE
        f = freqs(n)
        x = np.zeros(n)
        for note in notes:
            for h in range(1, int(11000 / note)):
                x += np.sin(2 * np.pi * note * h * t + rng.uniform(0, 6.3)) / h ** .55
        color = sum(g * np.abs(resonance(f, c, q)) for c, q, g in shape) + .04
        x = apply(x, color * low(f, 7000, 1)) * (1 + .04 * wander(rng, n, RATE, 30))
        return soft(leveled(x, level)), RATE, True
    return make


# --- Single sounds -------------------------------------------------------------------------------------

def crumple(rng, n, start, length, count):
    """Moments at which metal gives way: many at first, then fewer."""
    hits = np.zeros(n)
    for _ in range(count):
        at = start + length * rng.beta(1.0, 3.2)
        hits[min(int(at * RATE), n - 1)] += rng.choice((-1, 1)) * rng.uniform(.3, 1.0) * np.exp(-1.5 * (at - start) / length)
    return hits


def crash(seed, size, glass=0.0):
    """A knock (size 0) up to a heavy crash (size 1)."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.55 + 1.5 * size)
        f = freqs(n)
        hits = crumple(rng, n, .002, .07 + .35 * size, int(8 + 80 * size))
        hits[seconds(.002)] += 2.5
        count = 120
        tones = np.geomspace(150 - 50 * size, 6200, count) * rng.uniform(.93, 1.07, count)
        panel = ring(n, RATE, [(c, (.035 + .15 * size) * (400 / (c + 200)) ** .4 * rng.uniform(.5, 1.6),
                                (300 / (c + 150)) ** .55 * rng.uniform(.3, 1.0), rng.uniform(0, 6.3)) for c in tones])
        metal = convolve(hits, panel, n)
        t = np.arange(n) / RATE
        thump = ring(n, RATE, [(58 + 22 * (1 - size), .09 + .09 * size, 1.0, .3), (105, .07 + .03 * size, .8, 0), (165, .05, .6, 1)])
        crunch = noise(rng, n) * convolve(np.abs(hits), np.exp(-t[:9000] / (.010 + .025 * size)), n)
        crunch = apply(crunch, band(f, 280, 3800, 1))
        x = even(metal, 0) + even(thump, 0) + even(crunch, -5 + 4 * size)
        if glass:
            chips = np.zeros(n)
            for _ in range(int(120 * glass)):
                at = .03 + .75 * rng.beta(1.0, 2.6)
                c, life = rng.uniform(2600, 9500), rng.uniform(.006, .05)
                k = int(at * RATE)
                m = min(n - k, int(life * 6 * RATE))
                if m > 0:
                    s = np.arange(m) / RATE
                    chips[k:k + m] += rng.uniform(.1, 1) ** 2 * np.exp(-s / life) * np.sin(2 * np.pi * c * s)
            x += even(chips, -17)
        x = balance(x, {45: -8, 70: 0, 125: 0, 250: -1, 500: -4, 1000: -8, 2000: -11 + 2 * size, 4000: -16 + 3 * size,
                        8000: -23 + 4 * size}, .7)
        x = fade(x / np.max(np.abs(x)) * (2.0 + 2.0 * size), 0, .12)
        return soft(np.tanh(x) * .9), RATE, False
    return make


def bump():
    """The suspension hitting its stop: a dull knock with a little rattle."""
    rng = np.random.default_rng(120)
    n = seconds(.4)
    f = freqs(n)
    x = ring(n, RATE, [(72, .05, 1.0, .5), (128, .035, .7, 0), (210, .02, .4, 1), (340, .015, .25, 2)])
    rattle = np.zeros(n)
    for at in (.0, .021, .047, .08):
        rattle[seconds(at)] += np.exp(-at * 18)
    r = convolve(rattle, ring(n, RATE, [(c, .012, 1, c) for c in (620, 1130, 1780, 2600)]), n)
    x = even(x, 0) + even(r, -9) + even(apply(noise(rng, n), low(f, 900)) * np.exp(-np.arange(n) / RATE / .02), -5)
    return fade(soft(x / np.max(np.abs(x)) * .8), 0, .08), RATE, False


def overrun_pop(seed, depth):
    """Exhaust overrun burble/pop on throttle lift-off: muffled low-mid detonation resonating down the tailpipe."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.28)
        t = np.arange(n) / RATE
        f = freqs(n)
        burst = noise(rng, n) * np.exp(-t / (.014 + .010 * depth)) * (1.0 - np.exp(-t / .0015))
        thump = ring(n, RATE, [(95 - 25 * depth, .032, 1.0, .2), (185 - 35 * depth, .022, .7, .9), (340, .014, .4, 0.0)])
        tail = apply(burst, band(f, 70, 950 - 200 * depth, 1) * bell(f, 160 - 40 * depth, .6, 7))
        crack = apply(burst, band(f, 650, 2400, 1)) * np.exp(-t / .008)
        x = even(tail, 0) + even(thump, -2) + even(crack, -9 + 3 * (1 - depth))
        x = fade(x / np.max(np.abs(x)) * .85, .001, .06)
        return soft(np.tanh(x * 1.4) * .78), RATE, False
    return make


def shift_clunk(seed, crisp):
    """Subtle clutch/gearbox linkage thump when changing gear."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.18)
        t = np.arange(n) / RATE
        f = freqs(n)
        hit = np.zeros(n)
        hit[seconds(.006)] = 1.0
        hit[seconds(.032)] = 0.55
        body = ring(n, RATE, [(85, .028, 1.0, .3), (170, .018, .65, 1.1), (420 + 180 * crisp, .010, .4, 0.0)])
        x = even(convolve(hit, body, n), 0)
        click = apply(noise(rng, n) * np.exp(-np.maximum(t - .006, 0) / .012) * (t >= .006), band(f, 350, 2200, 1))
        x = x + even(click, -8 + 4 * crisp)
        x = fade(x / np.max(np.abs(x)) * .55, .001, .05)
        return soft(x), RATE, False
    return make


def door(seed, opens, deep, tinny, slide=False):
    """A latch, and for closing the weight of the door landing in its frame (or a sliding van door)."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.65 if slide else .60)
        f = freqs(n)

        def click(at, strength, pitch):
            hit = np.zeros(n)
            hit[seconds(at)] = strength
            tones = [(pitch * k * rng.uniform(.95, 1.05), .006 / k ** .3, 1 / k ** .5, k) for k in (1, 1.7, 2.6, 3.9, 5.3)]
            return convolve(hit, ring(n, RATE, tones), n)

        if opens:
            x = leveled(click(.01, 1, 900) + click(.075, .7, 1300) + click(.09, .5, 700), 0)
            swish = apply(noise(rng, n), band(f, 250, 1400, 1)) * np.exp(-((np.arange(n) / RATE - .2) / .07) ** 2)
            x += leveled(swish, -13)
            x = x / np.max(np.abs(x)) * .45
        else:
            t_hit = .12 if slide else .02
            land = np.zeros(n)
            land[seconds(t_hit)] = 1.0
            land[seconds(t_hit + .016)] = .45
            thud = convolve(land, ring(n, RATE, [(deep, .062, 1, .4), (deep * 1.58, .044, .7, 0), (deep * 2.6, .022, .4, 1)]), n)
            panel = convolve(land, ring(n, RATE, [(c * rng.uniform(.95, 1.05), .018 + .048 * tinny, 1, c)
                                                  for c in np.geomspace(deep * 3.2, 2600, 14)]), n)
            puff = apply(noise(rng, n), low(f, 420)) * np.exp(-np.maximum(np.arange(n) / RATE - t_hit, 0) / .03) * (np.arange(n) > seconds(t_hit))
            x = even(thud, 0) + even(panel, -9 + 8 * tinny) + even(puff, -4) + even(click(t_hit - .004, 1, 1100) + click(t_hit + .025, .5, 1500), -11)
            if slide:
                # Metallic rail roll before the latch slams shut (Peugeot J7 sliding door).
                t = np.arange(n) / RATE
                rail = apply(noise(rng, n), band(f, 380, 2600, 1) * bell(f, 920, .5, 6)) * np.exp(-((t - .06) / .045) ** 2)
                x += even(rail, -6)
            x = balance(x, {40: -12, deep * .8: -2, deep: 0, 500: -6 + 6 * tinny, 1000: -13 + 6 * tinny, 2000: -17 + 5 * tinny, 4000: -20, 10000: -27}, .7)
            x = np.tanh(x / np.max(np.abs(x)) * 1.55) * .75
        return fade(x, 0, .1), RATE, False
    return make


def starter(seed, presses, pitch, length, geared=False):
    """Solenoid clack + mechanical starter motor laboring against each cylinder's compression."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(length + .14)
        t = np.arange(n) / RATE
        f = freqs(n)
        # Compression resistance rhythmically slows the crank each time a cylinder nears TDC.
        phase_comp = 2 * np.pi * (presses * t + 0.06 * presses * t * t)
        push = np.cos(phase_comp)
        run = (1.0 - np.exp(-t / .030)) * np.clip((length + .05 - t) / .09, 0.0, 1.0)
        # Mechanical ring-gear tooth impacts + cast-iron block formants (raspy mechanical, not a pure sine).
        mesh_hz = pitch * (0.86 + 0.16 * run) * (1.0 - .22 * push)
        phase = 2 * np.pi * np.cumsum(mesh_hz) / RATE
        raw_gear = sum(np.sin(phase * h + .5 * h) / h ** 1.15 for h in range(1, 8))
        if geared:
            # High-speed planetary/reduction starter adds a crisp upper whine harmonic.
            raw_gear += 0.55 * np.sin(phase * 2.5 + 0.4) + 0.30 * np.sin(phase * 5.0 + 1.1)
        # Modulate heavily with gritty motor-brush/gear-backlash noise so it never sounds electronic.
        raw_gear *= (0.55 + 0.45 * np.maximum(push, -0.35)) * (0.75 + 0.35 * wander(rng, n, RATE, 65)) * run
        block = sum(g * np.abs(resonance(f, c, q)) for c, q, g in (
            (180, 4.5, 1.0), (340, 5.0, 0.9), (660, 5.5, 0.8), (1280, 6.0, 0.65), (2200, 6.0, 0.4)))
        teeth = apply(raw_gear, block * band(f, 120, 3200, 1))
        # Compression air/piston chug: heavy damped low-mid thump on every TDC.
        pulse = np.maximum(push, 0.0) ** 2.6 * run
        chug = apply(noise(rng, n) * (0.25 + 0.95 * pulse), band(f, 55, 520, 1) * bell(f, 125, .65, 6))
        # Starter brush / gear-mesh hiss pulsing with load.
        grind = apply(noise(rng, n), band(f, 350, 3600, 1) * bell(f, 1100, .7, 5)) * (0.35 + 0.65 * pulse) * run
        # Crisp Bendix solenoid metallic clack right at key turn.
        clack_imp = np.zeros(n)
        clack_imp[seconds(.008)] = 1.0
        clack_imp[seconds(.022)] = 0.5
        clack = convolve(clack_imp, ring(n, RATE, [(220, .012, 1.0, .2), (620, .009, .85, 1.0), (1450, .006, .6, 0.0)]), n)
        x = leveled(teeth, -4.0) + leveled(chug, 0.0) + leveled(grind, -3.5) + even(clack, -4.5)
        x = balance(x, {50: -10, 90: -2, 160: 0, 320: -1, 640: -2, 1250: -4, 2500: -8, 5000: -16}, .65)
        x = fade(x, .004, .11)
        return soft(leveled(x, -20)), RATE, False
    return make


SOUNDS = {
    "roll": roll, "wind": wind, "scrape": scrape, "reverse": reverse_whine,   # skid is cut from a CC0 recording in recorded.py
    "hit1": crash(201, .0), "hit2": crash(202, .12), "hit3": crash(203, .25),
    "crash1": crash(204, .7, .6), "crash2": crash(205, 1.0, 1.0), "bump": bump,
    "pop1": overrun_pop(221, .2), "pop2": overrun_pop(222, .55), "pop3": overrun_pop(223, .85),
    "shift1": shift_clunk(231, .3), "shift2": shift_clunk(232, .8),
    # Period horns (6 characters: classic French, light klaxon, German Bosch, Italian air-horn, van, US luxury).
    "horn_rolltop": horn((402, 494), ((950, 2.5, 1.0), (1650, 3, .8), (3100, 3, .35))),
    "horn_small": horn((440,), ((1100, 2.4, 1.0), (2050, 3.0, .85), (3400, 3.0, .4)), -15.5),
    "horn_coupe": horn((438, 554), ((1250, 2.5, .9), (2300, 3, 1.0), (3700, 3, .5))),
    "horn_german": horn((415, 515), ((880, 2.2, 1.0), (1850, 2.8, .9), (3200, 3.0, .45)), -14.5),
    "horn_italian": horn((587, 740), ((1450, 2.6, 1.0), (2750, 3.0, 1.0), (4200, 3.0, .55)), -14.5),
    "horn_van": horn((330, 415), ((720, 2.0, 1.0), (1450, 2.6, .8), (2600, 3.0, .35)), -14.5),
    "horn_landau": horn((349, 440, 523), ((620, 1.5, 1.0), (1500, 2.5, .7), (2600, 3, .4)), -14),
    # Doors (open + 6 close weights: tinny 2CV/500, light hatch, mid French, solid German, heavy GT/luxury, sliding van).
    "door_open": door(301, True, 0, 0),
    "door_rolltop": door(302, False, 152, .90),
    "door_light": door(305, False, 122, .62),
    "door_coupe": door(303, False, 98, .35),
    "door_german": door(306, False, 78, .16),
    "door_landau": door(304, False, 66, .10),
    "door_van": door(307, False, 86, .45, slide=True),
    # Starters (realistic cranking cadence in Hz & mechanical pinion frequency: 2-cyl, small I4, mid I4, I6, exotic V8, US V8).
    "starter_rolltop": starter(401, 3.6, 175, .72),
    "starter_small": starter(404, 5.2, 210, .62),
    "starter_coupe": starter(402, 5.6, 225, .64),
    "starter_six": starter(405, 6.8, 240, .66),
    "starter_exotic": starter(406, 7.6, 295, .58, geared=True),
    "starter_landau": starter(403, 6.4, 165, .74),
}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
