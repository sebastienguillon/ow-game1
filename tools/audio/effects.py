"""Makes the other sounds of the cars: tires, wind, crashes, horns, doors, starters.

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
    """Sliding tires: rubber that sticks and lets go hundreds of times a second."""
    rng = np.random.default_rng(103)
    n = seconds(3.5)
    f = freqs(n)
    out = np.zeros(n)
    for pitch, strength in ((655, 1.0), (742, .8), (873, .6)):
        phase = turning(rng, n, RATE, pitch, .05, 7) + .35 * wander(rng, n, RATE, 60)
        # A rounded saw: sticks slowly, slips fast.
        tone = sum(np.sin(phase * h + .4 * h) / h ** 1.35 for h in range(1, 9))
        out += strength * tone * np.clip(.75 + .55 * wander(rng, n, RATE, 5) + .25 * wander(rng, n, RATE, 45), .05, 2)
    out = apply(out, low(f, 3800, 1) * high(f, 350))
    rub = apply(noise(rng, n), band(f, 350, 2600, 1) * bell(f, 900, .6, 6))
    out = leveled(out, 0) + leveled(rub * (1 + .4 * wander(rng, n, RATE, 30)), -4)
    return soft(leveled(out, -17)), RATE, True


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


def horn(notes, shape, level=-15):
    """A steel plate hammered against its own magnet: a buzz, shaped by a short trumpet or a disc."""
    def make():
        rng = np.random.default_rng(int(sum(notes)))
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
        # Panels: many tones that do not fit together, the high ones dying first.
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


def door(seed, opens, deep, tinny):
    """A latch, and for closing the weight of the door landing in its frame. `deep`: pitch of the thud,
    `tinny`: how much the panel rings."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.6)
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
            land = np.zeros(n)
            land[seconds(.02)] = 1
            land[seconds(.034)] = .45
            thud = convolve(land, ring(n, RATE, [(deep, .060, 1, .4), (deep * 1.62, .045, .7, 0), (deep * 2.7, .022, .4, 1)]), n)
            panel = convolve(land, ring(n, RATE, [(c * rng.uniform(.95, 1.05), .02 + .05 * tinny, 1, c)
                                                  for c in np.geomspace(deep * 3.3, 2600, 12)]), n)
            puff = apply(noise(rng, n), low(f, 420)) * np.exp(-np.maximum(np.arange(n) / RATE - .02, 0) / .03) * (np.arange(n) > seconds(.02))
            x = even(thud, 0) + even(panel, -8 + 8 * tinny) + even(puff, -4) + even(click(.016, 1, 1100) + click(.045, .5, 1500), -12)
            x = balance(x, {40: -12, deep * .8: -2, deep: 0, 500: -6 + 6 * tinny, 1000: -13 + 6 * tinny, 2000: -17 + 5 * tinny, 4000: -20, 10000: -27}, .7)
            x = np.tanh(x / np.max(np.abs(x)) * 1.6) * .75
        return fade(x, 0, .1), RATE, False
    return make


def starter(seed, presses, pitch, length):
    """The electric motor turning the engine over, slowed by every compression (`presses` a second)."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(length + .12)
        t = np.arange(n) / RATE
        f = freqs(n)
        push = np.cos(2 * np.pi * presses * t)
        run = 1 - np.exp(-t / .05)
        phase = 2 * np.pi * np.cumsum(pitch * run * (1 - .13 * push + .05 * t)) / RATE
        whine = sum(np.sin(phase * h + h) / h ** 1.1 for h in range(1, 12)) + .5 * np.sin(phase / 8) + .4 * np.sin(phase * 1.51)
        whine *= (.65 + .35 * push) * run
        grind = apply(noise(rng, n), band(f, 500, 4200, 1)) * (.6 + .4 * push)
        chug = apply(np.maximum(push, 0) ** 6 * noise(rng, n), band(f, 60, 380))
        x = leveled(apply(whine, band(f, 220, 3600, 1)), 0) + leveled(grind, -5) + leveled(chug, -4)
        x = fade(x, .008, .12)
        clack = ring(n, RATE, [(c, .008, 1, c) for c in (310, 760, 1450, 2300)])
        x += leveled(clack, -6)
        return soft(leveled(x, -20)), RATE, False
    return make


SOUNDS = {
    "roll": roll, "wind": wind, "skid": skid, "scrape": scrape,
    "hit1": crash(201, .0), "hit2": crash(202, .12), "hit3": crash(203, .25),
    "crash1": crash(204, .7, .6), "crash2": crash(205, 1.0, 1.0), "bump": bump,
    # Two notes with a nasal edge for the small car, a brighter pair for the coupe, a low chord for the American.
    "horn_rolltop": horn((402, 494), ((950, 2.5, 1.0), (1650, 3, .8), (3100, 3, .35))),
    "horn_coupe": horn((438, 554), ((1250, 2.5, .9), (2300, 3, 1.0), (3700, 3, .5))),
    "horn_landau": horn((349, 440, 523), ((620, 1.5, 1.0), (1500, 2.5, .7), (2600, 3, .4)), -14),
    "door_open": door(301, True, 0, 0),
    "door_rolltop": door(302, False, 150, .9), "door_coupe": door(303, False, 98, .35), "door_landau": door(304, False, 70, .1),
    "starter_rolltop": starter(401, 4.2, 520, .75), "starter_coupe": starter(402, 8.0, 610, .65),
    "starter_landau": starter(403, 13.5, 430, .7),
}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
