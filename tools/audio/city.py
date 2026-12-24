"""Makes the sounds of the city that are not recorded: bells, blackbirds, swifts, leaves, water, distant traffic,
what one hears at a cafe apart from the voices, and footsteps.

  tools/paris/.venv/Scripts/python.exe tools/audio/city.py [name ...] [--out folder]

Voices, sparrows and pigeons are cut from recordings: see recorded.py. The game plays all of them in
scripts/audio/city_sounds.gd.
"""
import sys
import numpy as np
from effects import HALF, convolve, ring, seconds
from soundkit import RATE, OUT, apply, band, bell, db, fade, freqs, high, leveled, low, noise, resonance, save, soft, wander


def peaked(x, level):
    """Scales a single sound so that its highest peak is at `level` dB."""
    return x * db(level) / np.max(np.abs(x))


# --- Bells ---------------------------------------------------------------------------------------------

# Measured on a recording of the great bell of Notre-Dame: frequency against the "nominal", level (dB), seconds until it has
# dropped by 60 dB. The note one hears is half the nominal, although nothing sounds there: the ear makes it up.
PARTIALS = ((.247, -7.5, 34), (.473, -6.3, 26), (.591, -5.6, 22), (.742, -20, 12), (1.0, 0, 13), (1.215, -14, 14), (1.47, -13, 14), (2.02, -16, 13),
    (2.60, -15, 11), (3.21, -20, 6), (3.83, -27, 8), (4.48, -29, 6), (5.13, -36, 5), (5.8, -40, 3), (6.5, -43, 2))


def stroke(seed, note, length, rate=HALF):
    """One stroke of a bell that seems to sound at `note` Hz. Small bells ring shorter, and no two are tuned quite alike."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(length, rate)
        t = np.arange(n) / rate
        short = (180.0 / note) ** .55
        x = np.zeros(n)
        for k, (ratio, level, life) in enumerate(PARTIALS):
            f = 2 * note * ratio * (1 + rng.normal(0, .006) * (k != 4))
            if f > rate * .45:
                continue
            # A bell is never perfectly round: each note is two, a little apart, that beat against each other.
            apart, share = f * rng.uniform(.0004, .0016), rng.uniform(.2, .5)
            down = np.exp(-6.9 * t / (life * short * rng.uniform(.85, 1.15)))
            level = level + rng.normal(0, 1.5)
            a, b = rng.uniform(0, 6.3, 2)
            x += db(level) * down * ((1 - share) * np.sin(2 * np.pi * f * t + a) + share * np.sin(2 * np.pi * (f + apart) * t + b))
        # The clapper: a hard knock with many short high notes.
        clap = ring(n, rate, [(c, rng.uniform(.012, .05), (900 / c) ** .8, c) for c in np.geomspace(700, rate * .42, 40) * rng.uniform(.95, 1.05, 40)])
        x = x / np.max(np.abs(x)) + .30 * clap / np.max(np.abs(clap))
        x *= 1 - np.exp(-t / .0015)
        return peaked(fade(x, 0, 2.5, rate), -3), rate, False
    return make


# --- Birds ---------------------------------------------------------------------------------------------

def glide(points, n):
    """A smooth curve through (moment 0..1, value)."""
    from scipy.interpolate import PchipInterpolator
    at, value = zip(*points)
    return PchipInterpolator(at, value)(np.linspace(0, 1, n))


def among_trees(x, rng, rate=RATE):
    """The echo of leaves, trunks and walls: a short diffuse tail that takes the edge off."""
    n = len(x)
    t = np.arange(seconds(.5, rate)) / rate
    tail = noise(rng, len(t)) * np.exp(-t / .09) * (t > .012)
    tail = convolve(x, tail / np.sqrt(np.sum(tail ** 2)), n)
    return x + .22 * tail


def blackbird(seed):
    """One phrase: a few flute notes that slide into each other, then a hasty, squeaky end."""
    def make():
        rng = np.random.default_rng(seed)
        parts = []
        home = rng.uniform(1850, 2300)
        for k in range(rng.integers(4, 9)):
            long = rng.uniform(.05, .13) if rng.random() < .45 else rng.uniform(.13, .30)
            n = seconds(long)
            f0 = home * 2 ** rng.choice((-.35, -.2, 0, .17, .3, .45))
            # Each note starts with a little hook, settles, and slides off towards its end.
            hook, sink, off = rng.choice((-1, 1)) * rng.uniform(.10, .32), rng.uniform(-.05, .05), rng.choice((-1, 1), p=(.7, .3)) * rng.uniform(.03, .2)
            quick = min(.022 / long, .4)
            f = f0 * 2 ** glide(((0, hook), (quick, hook * .15), ((1 + quick) / 2.2, sink), (.85, sink * .3 + off * .25), (1, off)), n)
            s = np.arange(n) / RATE
            f = f * (1 + rng.uniform(0, .012) * np.sin(2 * np.pi * rng.uniform(22, 38) * s))
            phase = 2 * np.pi * np.cumsum(f) / RATE
            loud = np.sin(np.pi * np.linspace(0, 1, n) ** rng.uniform(.6, 1.1)) ** .55 * rng.uniform(.6, 1)
            parts.append(loud * (np.sin(phase) + .06 * np.sin(2 * phase + 1) + .02 * np.sin(3 * phase)))
            parts.append(np.zeros(seconds(rng.choice((.004, .012, .05), p=(.45, .35, .2)))))
        for k in range(rng.integers(2, 6)):          # the end: thin, high and fast
            n = seconds(rng.uniform(.03, .11))
            f0 = rng.uniform(3200, 6200)
            f = f0 * 2 ** glide([(q, rng.uniform(-.35, .35)) for q in (0, .3, .6, 1)], n)
            phase = 2 * np.pi * np.cumsum(f) / RATE + rng.uniform(0, 1.4) * np.sin(2 * np.pi * rng.uniform(60, 140) * np.arange(n) / RATE)
            parts.append(np.sin(np.pi * np.linspace(0, 1, n)) ** .7 * rng.uniform(.10, .30) * np.sin(phase))
            parts.append(np.zeros(seconds(rng.uniform(.005, .03))))
        x = np.concatenate([np.zeros(200), *parts, np.zeros(seconds(.45))])
        return peaked(fade(among_trees(x, rng), .002, .1), -4), RATE, False
    return make


def swifts(seed, birds):
    """A party of swifts racing past the roofs: long, shrill, buzzing screams, all at once."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(3.2)
        x = np.zeros(n)
        for b in range(birds):
            at = rng.uniform(0, .5)
            own = rng.uniform(.93, 1.08)
            while at < 2.4:
                m = seconds(rng.uniform(.45, .95))
                q = np.linspace(0, 1, m)
                s = np.arange(m) / RATE
                f = own * glide(((0, 4300), (.15, 5700), (.5, 6100 + rng.uniform(-300, 400)), (.85, 5300), (1, 4500)), m)
                beat = rng.uniform(95, 135)          # the call is a trill, too fast to count
                f = f * (1 + .045 * np.sin(2 * np.pi * beat * s))
                scream = np.sin(2 * np.pi * np.cumsum(f) / RATE) * (.55 + .45 * np.sin(2 * np.pi * beat * s + 1.1))
                scream *= np.sin(np.pi * q ** .7) ** .6 * rng.uniform(.35, 1)
                k = seconds(at)
                m = min(m, n - k)
                x[k:k + m] += scream[:m]
                at += rng.uniform(.6, 1.3)
        x = apply(x, low(freqs(n), 7500, 1))
        return peaked(fade(among_trees(x, rng), .05, .4), -4), RATE, False
    return make


# --- Leaves, water, distant traffic ----------------------------------------------------------------------

def drops(rng, n, rate, moments, pitches, lives, strengths, rise=.3):
    """Bubbles: each is a short tone that climbs a little. On a loop, so they run over the end into the start."""
    x = np.zeros(n)
    for at, f, life, s in zip(moments, pitches, lives, strengths):
        m = int(life * 6 * rate)
        t = np.arange(m) / rate
        tone = s * np.sin(2 * np.pi * f * (t + rise * t * t / (life * 6)) + rng.uniform(0, 6.3)) * np.exp(-t / life) * (1 - np.exp(-t / .0006))
        np.add.at(x, (int(at * rate) + np.arange(m)) % n, tone)
    return x


def leaves():
    """A crown full of leaves in a light wind."""
    rng = np.random.default_rng(501)
    n = seconds(9)
    f = freqs(n)
    hiss = apply(noise(rng, n), band(f, 1300, 6500, 1) * bell(f, 3300, .9, 4))
    ticks = np.zeros(n)          # leaves that touch
    ticks[rng.integers(0, n, 26000)] = rng.uniform(.1, 1, 26000) ** 2 * rng.choice((-1, 1), 26000)
    ticks = apply(ticks, band(f, 1800, 8000, 1))
    swell = 1 + .5 * wander(rng, n, RATE, .7) + .25 * wander(rng, n, RATE, 5)
    x = (leveled(hiss, 0) + leveled(ticks, -4)) * np.maximum(swell, .45)
    return soft(leveled(x, -22)), RATE, True


def river():
    """The Seine against its stone banks: slow slaps, and the gurgle after each."""
    rng = np.random.default_rng(502)
    long = 13
    n = seconds(long, HALF)
    f = freqs(n, HALF)
    t = np.arange(n) / HALF
    slaps = np.sort(rng.uniform(0, long, 15))
    push = np.zeros(n)
    at, pitch, life, strength = [], [], [], []
    for s in slaps:
        size = rng.uniform(.3, 1)
        since = (t - s) % long
        push += size * (since / .19) ** 1.5 * np.exp(1.5 - 1.5 * since / .19) * (since < 3)
        for _ in range(int(30 * size)):
            at.append((s + rng.gamma(2.0, .16)) % long)
            pitch.append(rng.uniform(260, 620) * rng.choice((1, 1.7, 2.8), p=(.5, .35, .15)))
            life.append(rng.uniform(.012, .045))
            strength.append(size * rng.uniform(.2, 1))
    wash = apply(noise(rng, n), band(f, 140, 800, 1) * bell(f, 380, .8, 5)) * (.16 + push)
    x = leveled(wash, 0, HALF) + leveled(drops(rng, n, HALF, at, pitch, life, strength), -3, HALF)
    x += leveled(apply(noise(rng, n), band(f, 90, 600, 1)), -13, HALF)
    return soft(leveled(x, -22, HALF)), HALF, True


def fountain():
    """Water falling from basin to basin."""
    rng = np.random.default_rng(503)
    long = 7
    n = seconds(long)
    f = freqs(n)
    rush = apply(noise(rng, n), band(f, 350, 7000, 1) * bell(f, 1100, 1.1, 5)) * (1 + .12 * wander(rng, n, RATE, 6) + .10 * wander(rng, n, RATE, 40))
    k = 5200
    gurgle = drops(rng, n, RATE, rng.uniform(0, long, k), 320 * 2 ** rng.gamma(2.2, .75, k), rng.uniform(.004, .022, k), rng.exponential(1, k))
    x = leveled(rush, 0) + leveled(gurgle, -1)
    return soft(leveled(x, -20)), RATE, True


def trickle():
    """The thin jet of a drinking fountain into its little basin."""
    rng = np.random.default_rng(504)
    long = 6
    n = seconds(long)
    f = freqs(n)
    k = 330
    at = np.sort(rng.uniform(0, long, k))
    x = leveled(drops(rng, n, RATE, at, 700 * 2 ** rng.gamma(2.0, .5, k), rng.uniform(.006, .028, k), rng.uniform(.15, 1, k) ** 1.5), 0)
    x += leveled(apply(noise(rng, n), band(f, 1500, 7000, 1)) * (1 + .4 * wander(rng, n, RATE, 12)), -7)
    return soft(leveled(x, -22)), RATE, True


def hum():
    """The traffic of a whole city, several streets away: a deep rumble that swells and fades, without a single car in it."""
    rng = np.random.default_rng(505)
    n = seconds(19, HALF)
    f = freqs(n, HALF)
    x = np.zeros(n)
    for a, b, level, sway, speed in ((45, 130, -3, .35, .35), (110, 330, 0, .45, .25), (280, 800, -5, .5, .3), (700, 1900, -13, .6, .4)):
        x += leveled(apply(noise(rng, n), band(f, a, b, 1)), level, HALF) * np.maximum(1 + sway * 1.6 * wander(rng, n, HALF, speed), .2)
    return soft(leveled(x, -24, HALF)), HALF, True


# --- At the cafe -------------------------------------------------------------------------------------------

def tableware(seed, kind):
    """Cups, spoons, glasses and plates: hard, thin things that ring briefly when they touch."""
    def make():
        rng = np.random.default_rng(seed)
        low_, count, life, spread = {"cup": (2100, 12, .035, 1.32), "plate": (1250, 16, .055, 1.24), "glass": (2700, 8, .16, 1.62), "spoon": (3400, 9, .028, 1.35)}[kind]
        n = seconds(1.5)
        # Where it touches, and how hard: things that are put down bounce, a spoon goes round and round.
        if kind == "spoon":
            hits, at = [], .01
            for k in range(rng.integers(5, 10)):
                hits.append((at, rng.uniform(.4, 1)))
                at += rng.uniform(.10, .15)
        elif kind == "glass":
            hits = [(.01, 1)]
        else:
            gap = rng.uniform(.05, .11)
            hits = [(.01, 1), (.01 + gap, rng.uniform(.25, .6)), (.01 + gap * 1.55, rng.uniform(.08, .3))]
        x = np.zeros(n)
        base = low_ * rng.uniform(.88, 1.14)
        tones = [base * spread ** k * rng.uniform(.93, 1.07) for k in range(count)]
        for at, hard in hits:
            m = n - seconds(at)
            modes = [(c, life * (base / c) ** .7 * rng.uniform(.6, 1.5), (base / c) ** .5 * rng.uniform(.25, 1), rng.uniform(0, 6.3)) for c in tones if c < 15000]
            x[n - m:] += hard * ring(m, RATE, modes)
            tap = np.zeros(m)
            tap[:300] = noise(rng, 300) * np.exp(-np.arange(300) / 40)
            x[n - m:] += .35 * hard * apply(tap, band(freqs(m), 700, 9000, 1))
        x = apply(x, low(freqs(n), 9000, 1))
        end = seconds(min(1.5, hits[-1][0] + .9))
        return peaked(fade(x[:end], 0, .15), -4), RATE, False
    return make


def chair(seed):
    """A chair pushed back over the paving: its feet stick and slip."""
    def make():
        rng = np.random.default_rng(seed)
        long = rng.uniform(.35, .6)
        n = seconds(long + .3)
        t = np.arange(n) / RATE
        f = freqs(n)
        rate_ = rng.uniform(58, 95) * (1 + .35 * np.sin(2 * np.pi * t / long * .5))
        teeth = np.diff(np.floor(np.cumsum(rate_) / RATE + .02 * rng.standard_normal(n).cumsum() / 60), prepend=0) > 0
        x = np.convolve(teeth * rng.uniform(.4, 1, n), np.exp(-np.arange(500) / 70), "full")[:n] * noise(rng, n)
        body = sum(np.abs(resonance(f, c, rng.uniform(5, 14))) * g for c, g in ((420, 1), (760, .9), (1250, .8), (2100, .6), (3300, .4)))
        x = apply(x, body * band(f, 250, 5000, 1)) * np.where(t < long, np.sin(np.pi * np.clip(t / long, 0, 1)) ** .5, 0)
        knock = ring(n, RATE, [(180, .02, 1, 0), (340, .015, .8, 1), (900, .008, .5, 2)])
        x = x / np.max(np.abs(x)) + .5 * np.roll(knock, seconds(long)) * (t >= long)
        return peaked(fade(x, .01, .1), -5), RATE, False
    return make


def steam():
    """The coffee machine froths milk: a hiss that gets hoarser and higher as the jug fills up."""
    rng = np.random.default_rng(531)
    long = 3.6
    n = seconds(long)
    t = np.arange(n) / RATE
    f = freqs(n)
    a = apply(noise(rng, n), band(f, 1600, 9000, 1))
    b = apply(noise(rng, n), band(f, 500, 1300, 1) * bell(f, 800, .3, 8)) * (.5 + .5 * np.sin(np.pi * np.clip(t / long, 0, 1)))
    x = leveled(a, 0) * (1 + .15 * wander(rng, n, RATE, 30)) + leveled(b, -4) * (1 + .5 * wander(rng, n, RATE, 25))
    return peaked(fade(x, .12, .35), -6), RATE, False


def knock():
    """The waiter empties the coffee grounds: two blows on a wooden drawer."""
    rng = np.random.default_rng(532)
    n = seconds(.7)
    x = np.zeros(n)
    for at, hard in ((.01, 1), (.21, .8)):
        m = n - seconds(at)
        x[n - m:] += hard * ring(m, RATE, [(155, .035, 1, .3), (262, .028, .8, 0), (430, .02, .6, 1), (790, .012, .5, 2), (1500, .008, .35, 0), (2900, .005, .25, 1)])
    x += .1 * apply(noise(rng, n) * np.exp(-np.arange(n) / 900), low(freqs(n), 2500))
    return peaked(fade(x, 0, .1), -4), RATE, False


# --- Footsteps -----------------------------------------------------------------------------------------------

def step(seed, shoe):
    """One step on stone: the heel, then the sole. `shoe`: "sole" (leather) or "soft" (rubber)."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.34)
        f = freqs(n)
        t = np.arange(n) / RATE
        heel, sole, click, thud, scuff = {"sole": (1, .45, 1.0, .9, .20), "soft": (.7, .5, .16, 1.0, .30)}[shoe]
        roll = rng.uniform(.075, .11)
        x = np.zeros(n)
        for at, hard in ((.006, heel), (.006 + roll, sole * rng.uniform(.7, 1.2))):
            m = n - seconds(at)
            k = rng.uniform(.9, 1.12)
            x[n - m:] += hard * click * ring(m, RATE, [(c * k, life, s, c) for c, life, s in ((620, .009, .7), (1180, .007, 1), (1900, .005, .8), (3100, .0035, .5), (4700, .002, .3))])
            x[n - m:] += hard * thud * ring(m, RATE, [(115 * k, .018, .8, .4), (205 * k, .013, .7, 0), (340 * k, .009, .5, 1)])
        rub = apply(noise(rng, n), band(f, 900, 5200, 1)) * np.exp(-((t - .03 - roll * .6) / .035) ** 2)
        x = x / np.max(np.abs(x)) + scuff * rub / np.max(np.abs(rub))
        return peaked(fade(apply(x, low(f, 7500, 1)), .001, .06), -5), RATE, False
    return make


def crunch(seed, grass=False):
    """One step on the gravel of a park (or its lawn): the grains shift under the heel, then under the sole."""
    def make():
        rng = np.random.default_rng(seed)
        n = seconds(.42)
        f = freqs(n)
        x = np.zeros(n)
        k = 90 if grass else 190
        first = rng.random(k) < .45
        at = np.where(first, .01 + rng.gamma(2.0, .014, k), .12 + rng.gamma(2.2, .024, k))
        for a, s in zip(at, rng.exponential(1, k)):
            if a < .36:
                x[seconds(a)] += s * rng.choice((-1, 1)) * (1 if a < .1 else .8)
        if grass:
            x = apply(np.convolve(x, np.exp(-np.arange(700) / 160), "full")[:n] * noise(rng, n), band(f, 700, 5200, 1) * bell(f, 2300, .8, 4))
        else:
            grains = np.zeros(n)
            for c in np.geomspace(900, 7000, 14) * rng.uniform(.9, 1.1, 14):          # stones of many sizes, each with its own note
                mine = np.where(rng.random(n) < .22, x, 0)
                grains += apply(mine, np.abs(resonance(f, c, 5)) * (1800 / c) ** .35)
            x = grains
        t = np.arange(n) / RATE
        thud = ring(n, RATE, [(90, .02, 1, .3), (150, .015, .6, 0)]) + .5 * np.roll(ring(n, RATE, [(110, .02, 1, 0)]), seconds(.12)) * (t > .12)
        x = x / np.max(np.abs(x)) + (.35 if grass else .22) * thud / np.max(np.abs(thud))
        return peaked(fade(apply(x, low(f, 8500, 1)), .001, .08), -6), RATE, False
    return make


SOUNDS = {
    "bell_great": stroke(611, 185, 13), "bell_church": stroke(612, 262, 10), "bell_small": stroke(613, 415, 7, RATE),
    **{"blackbird%d" % (k + 1): blackbird(620 + k) for k in range(10)}, **{"swifts%d" % (k + 1): swifts(640 + k, 3 + k) for k in range(3)},
    "leaves": leaves, "river": river, "fountain": fountain, "trickle": trickle, "hum": hum,
    "cup1": tableware(701, "cup"), "cup2": tableware(702, "cup"), "cup3": tableware(703, "cup"), "plate1": tableware(704, "plate"), "plate2": tableware(705, "plate"),
    "glass1": tableware(706, "glass"), "glass2": tableware(707, "glass"), "spoon1": tableware(708, "spoon"), "spoon2": tableware(709, "spoon"),
    "chair1": chair(711), "chair2": chair(712), "steam": steam, "knock": knock,
    **{"step_%s%d" % (shoe, k + 1): step(800 + 10 * i + k, shoe) for i, shoe in enumerate(("sole", "soft")) for k in range(4)},
    **{"step_gravel%d" % (k + 1): crunch(840 + k) for k in range(4)}, **{"step_grass%d" % (k + 1): crunch(850 + k, True) for k in range(3)},
}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
