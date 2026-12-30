"""Makes those sounds of the cars that are worked out: tires, wind, scraping, bumps, overrun pops, reverse whine.

  tools/paris/.venv/Scripts/python.exe tools/audio/effects.py [name ...] [--out folder]

The others are cut from recordings: the engines by engines.py; skids, doors, starters, horns and crashes by recorded.py.
"""
import sys
import numpy as np
from soundkit import RATE, OUT, apply, band, bell, db, fade, freqs, leveled, low, noise, resonance, save, soft, wander

HALF = RATE // 2


def seconds(t, rate=RATE):
    return int(round(t * rate))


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


# --- Single sounds -------------------------------------------------------------------------------------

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


SOUNDS = {
    "roll": roll, "wind": wind, "scrape": scrape, "reverse": reverse_whine, "bump": bump,
    "pop1": overrun_pop(221, .2), "pop2": overrun_pop(222, .55), "pop3": overrun_pop(223, .85),
}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
