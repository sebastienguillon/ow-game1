"""Makes the sounds of the metro's trains on rubber tyres (line 6, the MP 73).

  tools/paris/.venv/Scripts/python.exe tools/audio/metro.py [name ...] [--out folder]

They come from recordings in the public domain (docs/CREDITS.md; their addresses are in recorded.py): a train of Santiago's metro, built after those of Paris,
which arrives at a platform and leaves again, and in Paris the buzzer before the doors close, the doors and their compressed air.

The gears whine: their teeth meet so many times per metre, so the note goes up and down with the speed. `gears` follows that note through the arrival and the departure and plays
both at an even speed (REFERENCE). The game plays that loop faster or slower (TrainSounds). Everything that is not a note of the gears stays out of it.
"""
import sys
import numpy as np
from scipy.ndimage import median_filter
from scipy.signal import stft
from effects import HALF
from recorded import part
from soundkit import RATE, OUT, apply, db, fade, freqs, high, leveled, low, noise, save, soft, wander

REFERENCE = 10.0            # m/s, the speed at which the loops sound as they are (TrainSounds.REFERENCE)
NOTE = 320.0                # of the gears at that speed (Hz)
SANTIAGO, BUZZER, PLATFORM = "santiago.mp3", "paris_doors.mp3", "paris_platform.mp3"
# From, to (s), and the note of the gears at some moments, read from a spectrogram. Outside of these times something else hums louder.
RUNS = [(7.0, 17.8, [(5, 490), (8, 440), (9, 415), (12.5, 322), (17.2, 200), (18.5, 175)]),
        (82.3, 93.5, [(82, 190), (84, 240), (86.3, 302), (90.5, 382), (93.7, 447)])]


def followed(x, start, points):
    """The gears' note at every sample: the loudest one within 7% of what was read, then a smooth curve through those."""
    n = 8192
    f, t, z = stft(x, HALF, nperseg=n, noverlap=n - 512, nfft=2 * n)
    p, t = np.abs(z) ** 2, t + start
    near = np.interp(t, *zip(*points))
    found, sure = np.zeros(len(t)), np.zeros(len(t))
    for i in range(len(t)):
        k = (f > near[i] * .93) & (f < near[i] * 1.07)
        found[i] = f[k][p[k, i].argmax()]
        sure[i] = min(p[k, i].max() / np.median(p[k, i]), 20)
    curve = np.polyfit(t - start, found, 3, w=sure)
    for _ in range(6):
        off = np.abs(np.polyval(curve, t - start) - found)
        curve = np.polyfit(t - start, found, 3, w=sure * np.exp(-(off / 6) ** 2))
    return np.polyval(curve, np.arange(len(x)) / HALF)


def even_speed(start, end, points):
    """A run as if the train had kept to REFERENCE, equally loud throughout."""
    x = halved(part(SANTIAGO, start, end))
    turns = np.cumsum(followed(x, start, points)) / HALF
    y = np.interp(np.arange(0, turns[-1], NOTE / HALF), turns, x)
    f = freqs(len(y), HALF)
    y = apply(y, high(f, 90, 2))
    level = np.sqrt(np.convolve(y * y, np.hanning(HALF) / (HALF / 2), "same"))
    return y / level


def halved(x):
    n = len(x) // 2 * 2
    return apply(x[:n], low(freqs(n), HALF * .42, 6))[::2]


def looped(x, length, cross, rate):
    """`length` s of it as a loop, whose end goes over into its start."""
    n, c = int(length * rate), int(cross * rate)
    y = x[:n + c].copy()
    w = np.sin(np.linspace(0, np.pi / 2, c))
    y[:c] = y[:c] * w + y[n:n + c] * w[::-1]
    return y[:n]


def gears():
    runs = [even_speed(*r) for r in RUNS]
    # What stands out in both of them belongs to the gears: 1/3, 2/3, 1, 4/3... times the note.
    n = HALF * 2
    f = np.fft.rfftfreq(n, 1 / HALF)
    power = [np.mean([np.abs(np.fft.rfft(y[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(y) - n, n // 2)], 0) for y in runs]
    out = [10 * np.log10(np.convolve(p, np.ones(5) / 5, "same") + 1e-12) for p in power]
    stands = np.mean([o - median_filter(o, 121) for o in out], 0)
    keep = np.clip((stands - 1.2) / 4.0, 0, 1) * (f < 3000)
    keep = np.convolve(keep, np.hanning(9) / 4, "same")
    length = 4.0
    y = sum(looped(r, length, .5, HALF) * share for r, share in zip(runs, (.75, .65)))
    g = freqs(len(y), HALF)
    y = apply(y, np.interp(g, f, keep) + .05 * low(g, 1500))
    return soft(leveled(y, -21.0, HALF)), HALF, True


def rolling():
    """Tyres on steel: a hiss with a rumble under it. The balance is that of the recording, the median over the time in which the gears' notes glide away from everywhere."""
    n = 8192
    spectra = []
    for start, end in ((11.0, 18.5), (81.0, 87.0)):
        _, _, z = stft(part(SANTIAGO, start, end), RATE, nperseg=n)
        p = np.abs(z) ** 2
        spectra.append(np.median(p / p.sum(0), 1))
    f = np.fft.rfftfreq(n, 1 / RATE)
    p = np.mean(spectra, 0)
    # Smooth over a third of an octave, and without the hum of the choppers around 700 and 1,200 Hz, which this train has and the MP 73 has not.
    bands = np.geomspace(40, 15000, 60)
    level = np.array([10 * np.log10(np.median(p[(f > b / 1.13) & (f < b * 1.13)]) + 1e-15) for b in bands])
    level = median_filter(level, 7)
    m = int(5.0 * RATE)
    g, rng = freqs(m), np.random.default_rng(606)
    x = np.zeros(m)
    for lo, hi, speed, depth in ((40, 250, 5.0, .28), (250, 1200, 3.0, .15), (1200, 15000, 2.0, .10)):
        x += apply(noise(rng, m), high(g, lo, 4) * low(g, hi, 4)) * (1 + depth * wander(rng, m, RATE, speed))
    x = apply(x, db(np.interp(np.log(np.maximum(g, 1)), np.log(bands), level - level.max())) * high(g, 45, 3) * low(g, 12000, 2))
    return soft(leveled(x, -20.0)), RATE, True


def buzzer():
    x = part(BUZZER, .24, 3.2)
    n = len(x)
    x = apply(x, high(freqs(n), 250, 3))
    return fade(leveled(x, -19.0), .01, .03), RATE, False


def shut():
    """The leaves of the doors roll and strike each other, one car after the other."""
    x = part(BUZZER, 4.9, 6.35)
    x = apply(x, high(freqs(len(x)), 120, 2))
    return soft(fade(leveled(x, -21.0), .15, .35)), RATE, False


def air():
    """Compressed air lets go of the doors."""
    x = part(PLATFORM, 25.0, 27.2)
    x = apply(x, high(freqs(len(x)), 500, 2))
    return soft(fade(leveled(x, -25.0), .004, .6)), RATE, False


SOUNDS = {"metro_gears": gears, "metro_roll": rolling, "metro_buzzer": buzzer, "metro_shut": shut, "metro_air": air}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
