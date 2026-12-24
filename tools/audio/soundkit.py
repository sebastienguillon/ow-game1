"""Tools shared by the scripts that make the game's sounds (engines.py, effects.py).

Loops are treated as periodic: every filter works on the whole loop at once (circular, through the
Fourier transform), so the end always runs into the start without a click.
"""
import os
import struct
import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "sounds")


def db(x):
    return 10.0 ** (np.asarray(x, float) / 20.0)


def freqs(n, rate=RATE):
    return np.fft.rfftfreq(n, 1.0 / rate)


def apply(x, response):
    """Filters a loop with a frequency response (one value per frequency of freqs())."""
    return np.fft.irfft(np.fft.rfft(x) * response, len(x))


def low(f, cut, order=2):
    return 1.0 / np.sqrt(1.0 + (f / cut) ** (2 * order))


def high(f, cut, order=2):
    r = np.maximum(f, 1e-6) / cut
    return 1.0 / np.sqrt(1.0 + r ** (-2.0 * order))


def band(f, a, b, order=2):
    return high(f, a, order) * low(f, b, order)


def bell(f, center, width, gain_db):
    """A bump (or dip) of gain_db around center, width in octaves."""
    o = np.log2(np.maximum(f, 1e-3) / center) / width
    return db(gain_db * np.exp(-0.5 * o * o))


def resonance(f, center, q):
    """Response of something that rings at center."""
    r = np.maximum(f, 1e-6) / center
    return 1.0 / (1.0 + 1j * q * (r - 1.0 / r))


def a_weight(f):
    """How sensitive the ear is at each frequency (A curve)."""
    s = np.maximum(f, 1e-3) ** 2
    r = 12194.0 ** 2 * s * s / ((s + 20.6 ** 2) * np.sqrt((s + 107.7 ** 2) * (s + 737.9 ** 2)) * (s + 12194.0 ** 2))
    return r * 1.2589


def loudness(x, rate=RATE):
    """Level in dB as the ear weighs it."""
    p = np.abs(np.fft.rfft(x)) ** 2 * a_weight(freqs(len(x), rate)) ** 2
    return 10.0 * np.log10(2.0 * p.sum() / len(x) ** 2 + 1e-20)


def leveled(x, level, rate=RATE):
    """Scales x to a loudness in dB."""
    return x * db(level - loudness(x, rate))


def balance(x, wanted, amount=.85, lowest=0.0, fading=0.0, rate=RATE):
    """Corrects the balance of low and high notes towards `wanted`: {Hz: dB per third of an octave}.
    Works on broad bands, so single notes and narrow resonances stay. Below `lowest` Hz it lifts nothing,
    and turns down by `fading` dB per octave."""
    f = freqs(len(x), rate)
    spectrum = np.fft.rfft(x)
    edges = 20.0 * 2.0 ** (np.arange(0, 24 * 10 + 1) / 24.0)
    power = np.histogram(f, edges, weights=np.abs(spectrum) ** 2)[0]
    reach = np.exp(-0.5 * (np.arange(-36, 37) / 24.0 / .30) ** 2)
    now = 10.0 * np.log10(np.convolve(power, reach, "same") + 1e-12)
    mid = np.log2(np.sqrt(edges[1:] * edges[:-1]))
    goal = np.interp(mid, np.log2(list(wanted)), list(wanted.values()))
    fix = (goal - now) * amount
    first = np.searchsorted(mid, np.log2(max(lowest, 20.0)))
    fix[:first] = np.minimum(fix[:first], fix[first] - fading * (mid[first] - mid[:first]))
    fix -= fix.max()
    return np.fft.irfft(spectrum * db(np.interp(np.log2(np.maximum(f, 1.0)), mid, fix)), len(x))


def noise(rng, n):
    return rng.standard_normal(n)


def wander(rng, n, rate, speed):
    """Slow random movement for a loop, about -1..1, changing `speed` times a second."""
    x = apply(noise(rng, n), low(freqs(n, rate), speed, 3))
    return x / (np.std(x) * 2.0)


def soft(x, limit=0.9):
    """Rounds off peaks above about two thirds of the limit."""
    return limit * np.tanh(x / limit)


def fade(x, t_in=0.0, t_out=0.0, rate=RATE):
    x = x.copy()
    a, b = int(t_in * rate), int(t_out * rate)
    if a:
        x[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    if b:
        x[-b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return x


def save(name, x, rate=RATE, loop=False, folder=OUT, heard=0):
    """Writes 16-bit mono WAV; loops carry a "smpl" mark, which Godot reads. `heard`: the real sample rate,
    where the one in the file is for show."""
    os.makedirs(folder, exist_ok=True)
    peak = float(np.max(np.abs(x)))
    if peak > 0.999:
        raise SystemExit("%s clips: peak %.2f" % (name, peak))
    dither = np.random.default_rng(1).uniform(-0.5, 0.5, len(x)) 
    end = len(x)
    if loop:
        x = np.append(x, x[:4])         # the player looks a little past the end to smooth between samples
        dither = np.append(dither, dither[:4])
    data = np.round(x * 32767.0 + dither).astype("<i2").tobytes()
    parts = [b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)]
    if loop:
        parts.append(b"smpl" + struct.pack("<I9I6I", 60, 0, 0, int(1e9 / rate), 60, 0, 0, 0, 1, 0,
                                          0, 0, 0, end, 0, 0))
    parts.append(b"data" + struct.pack("<I", len(data)) + data + (b"\0" if len(data) % 2 else b""))
    body = b"WAVE" + b"".join(parts)
    with open(os.path.join(folder, name + ".wav"), "wb") as out:
        out.write(b"RIFF" + struct.pack("<I", len(body)) + body)
    print("%-26s %5.2f s  %6d Hz  loudness %6.1f  peak %5.1f dB%s" % (
        name, end / (heard or rate), rate, loudness(x, heard or rate), 20 * np.log10(peak + 1e-9), "  loop" if loop else ""))
