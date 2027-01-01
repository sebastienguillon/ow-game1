"""Makes the sounds of the railway and its stations: the trains that roll over joints and points, the fans of a locomotive that stands, the murmur of a large hall, the rattle of the departure board and the
guard's whistle.

  tools/paris/.venv/Scripts/python.exe tools/audio/railway.py [name ...] [--out folder]

All come from recordings in the public domain (docs/CREDITS.md; their addresses are in recorded.py). None of them is a TGV of 1984: nobody has given one away yet. So nothing of the gears or of the choppers
of the younger trains in these recordings may be heard: `rolling` keeps what lies below them, the wheels on the rails, and makes the hiss above anew. RailwaySounds plays the loops.
"""
import sys
import numpy as np
from effects import HALF
from metro import halved, looped
from recorded import part
from soundkit import RATE, OUT, apply, db, fade, freqs, high, leveled, low, noise, save, soft

ARRIVES, STANDS, HALL, FLAPS, WHISTLE = "bsb_2723.ogg", "bsb_2726.ogg", "bsb_3029.ogg", "flaps.mp3", "bsb_1017.ogg"


def envelope(x, width, rate=RATE):
    w = np.hanning(int(width * rate))
    return np.sqrt(np.convolve(x * x, w / w.sum(), "same"))


def rolling():
    """Wheels that knock over the joints, as a train comes in at some 10 m/s (RailwaySounds.REFERENCE)."""
    x = part(ARRIVES, 6.5, 14.5)
    f = freqs(len(x))
    below = apply(x, high(f, 45, 3) * low(f, 430, 6))
    slow = envelope(below, 2.0)
    below = below / slow
    # Above the gears' notes: noise with the balance that the recording has between them, which breathes with the knocks.
    p = np.abs(np.fft.rfft(x)) ** 2
    bands = np.geomspace(430, 12000, 14)
    level = np.array([10 * np.log10(np.percentile(p[(f > b / 1.15) & (f < b * 1.15)], 30) + 1e-12) for b in bands])
    base = 10 * np.log10(np.percentile(p[(f > 250) & (f < 430)], 30))
    hiss = apply(noise(np.random.default_rng(84), len(x)), db(np.interp(np.log(np.maximum(f, 1)), np.log(bands), level - base)) * high(f, 430, 4) * low(f, 9000, 2))
    beats = envelope(below, .05)
    there = np.sqrt(np.mean(apply(below, high(f, 250, 4)) ** 2)) / np.sqrt(np.mean(apply(hiss, low(f, 700, 4)) ** 2))
    y = below + hiss * there * .7 * (.45 + .55 * beats / beats.mean())
    return soft(leveled(looped(y, 7.0, .6, RATE), -20.0)), RATE, True


def fans():
    """What blows the air over the motors and transformers of a locomotive, day and night."""
    x = part(STANDS, 41.0, 56.0)
    x = apply(x, high(freqs(len(x)), 60, 3))
    x = x / envelope(x, 3.0)
    return soft(leveled(looped(x, 12.0, 1.5, RATE), -22.0)), RATE, True


def hall():
    """Steps and voices under a high ceiling (Saint-Lazare)."""
    x = halved(part(HALL, 126.0, 160.0))
    x = apply(x, high(freqs(len(x), HALF), 110, 2))
    x = x / envelope(x, 6.0, HALF)
    return soft(leveled(looped(x, 30.0, 2.5, HALF), -22.0, HALF)), HALF, True


def flaps():
    """All the little leaves of a board at once: one display many times over, each of which stops when its letter is there."""
    rng = np.random.default_rng(1984)
    n = int(3.6 * RATE)
    y = np.zeros(n)
    for start, end in ((10.0, 17.0), (20.0, 27.0), (29.5, 36.0), (38.5, 45.0), (47.5, 54.5), (57.0, 62.5)) * 2:
        long = rng.uniform(.9, 3.2)
        at = rng.uniform(start, end - long)
        x = fade(part(FLAPS, at, at + long), .01, .03)
        first = int(rng.uniform(0, .25) * RATE)
        x = x[:n - first]
        y[first:first + len(x)] += x * db(rng.uniform(-9, 0))
    # A dozen metres away under the roof, and not at one's ear.
    y = apply(y, high(freqs(n), 200, 2) * low(freqs(n), 5500, 1))
    return soft(fade(leveled(y, -23.0), .005, .25)), RATE, False


def whistle():
    """The guard's, before the train leaves."""
    x = part(WHISTLE, .0, 1.02)
    x = np.append(x, np.zeros(int(.3 * RATE)))
    return soft(fade(leveled(x, -19.0), .004, .02)), RATE, False


SOUNDS = {"rail_roll": rolling, "rail_fans": fans, "rail_hall": hall, "rail_flaps": flaps, "rail_whistle": whistle}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
