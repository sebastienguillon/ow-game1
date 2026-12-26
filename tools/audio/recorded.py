"""Cuts the sounds that come from recordings: voices, the murmur of a full cafe, sparrows, pigeons and footsteps.

  tools/paris/.venv/Scripts/python.exe tools/audio/recorded.py [name ...] [--out folder]

All recordings are in the public domain (docs/CREDITS.md). They are downloaded into tools/audio/raw the first time, which
needs curl and 7-Zip; reading them needs ffmpeg. The voices are those of volunteers of LibriVox who acted old French comedies: one hears
single phrases at the tables nearby (TALK_M, TALK_W), cries (CRY_M, CRY_W, CRY_THIEF) and a mix of many voices, too dense to follow, from further away.
"""
import os
import shutil
import subprocess
import sys
import numpy as np
from scipy.signal import convolve2d, istft, stft
from effects import HALF
from soundkit import RATE, OUT, apply, band, bell, db, fade, freqs, high, leveled, loudness, low, noise, save, soft

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
ARCHIVE, COMMONS = "https://archive.org/download/", "https://commons.wikimedia.org/wiki/Special:FilePath/"
PLAYS = "collectionpiecesenunactemonologues003_2412_librivox/pam003_"
SOURCES = {
    "affaires.mp3": ARCHIVE + PLAYS + "02_affairesetrangeres_levy.mp3", "adelaide.mp3": ARCHIVE + PLAYS + "01_adelaideetvermouth_verconsin.mp3",
    "lune.mp3": ARCHIVE + PLAYS + "07_lunedemiel_paoli.mp3", "mariee.mp3": ARCHIVE + PLAYS + "09_marieedepuismidi_busnach.mp3",
    "poupee.mp3": ARCHIVE + PLAYS + "08_mapoupee_bonnetain.mp3", "maman.mp3": ARCHIVE + PLAYS + "10_ohmaman_lemercierdeneuville.mp3",
    "colis.mp3": ARCHIVE + PLAYS + "06_colis_feydeau.mp3", "allo.mp3": ARCHIVE + PLAYS + "03_allocestmoiedgar_chebroux.mp3",
    "lettre.mp3": ARCHIVE + "collection_piecesunactemonologues_002_2103_librivox/pam002_lettrerose_launay.mp3",
    "telephone.mp3": ARCHIVE + "collection_piecesunactemonologues_002_2103_librivox/pam002_partelephone_dutesch.mp3",
    "porte.mp3": ARCHIVE + "collection_piecesen1acteetmonologues_001_0911_librivox/ilfautqu1portesoitouvertefermee_musset.mp3",
    "dandin1.mp3": ARCHIVE + "george_dandin_2002_librivox/georgedandin_1_moliere.mp3", "dandin2.mp3": ARCHIVE + "george_dandin_2002_librivox/georgedandin_2_moliere.mp3",
    "prec10.mp3": ARCHIVE + "precieusesridicules_1012_librivox/precieusesridicules_10_moliere.mp3", "prec12.mp3": ARCHIVE + "precieusesridicules_1012_librivox/precieusesridicules_12_moliere.mp3",
    "sparrow1.oga": COMMONS + "Joseph%20Sardin%20-%20Passer%20domesticus%20tschilp%20call.oga", "sparrow2.ogg": COMMONS + "House%20Sparrow.ogg",
    "sparrow3.ogg": COMMONS + "Passer%20domesticus.ogg", "pigeon1.ogg": COMMONS + "Ringeltaube%20%28ruft%29.ogg",
    "leather.flac": ARCHIVE + "Red_Library_Footsteps_4/R27-45-Footsteps%20on%20Hard%20Surface.flac", "gravel.flac": ARCHIVE + "Red_Library_Footsteps_4/R19-18-Footsteps%20on%20Gravel%20Path.flac",
    "skid.flac": ARCHIVE + "Red_Library_Cars_1/R03-19-Old%20Auto%20Tire%20Skid.flac",
    "Fantozzi-footsteps.7z": "https://opengameart.org/sites/default/files/Fantozzi-footsteps.7z"}

_read = {}


def download(name):
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        os.makedirs(RAW, exist_ok=True)
        subprocess.run(["curl", "-sfL", "--retry", "2", "-A", "sound-research/1.0 (generic script)", SOURCES[name], "-o", path], check=True)
    return path


def recording(name, rate=RATE):
    """A recording as numbers, one channel. Downloaded once, and kept unpacked on the disk, so that parts of it are read at once."""
    if name not in _read:
        path = os.path.join(RAW, name)
        if not os.path.exists(path):
            if name.startswith("Fantozzi-S"):
                packed = download("Fantozzi-footsteps.7z")
                subprocess.run([shutil.which("7z") or "C:/Program Files/7-Zip/7z.exe", "e", "-y", "-o" + RAW, packed, "*.flac", "-r"], check=True, stdout=subprocess.DEVNULL)
            else:
                download(name)
        if not os.path.exists(path + ".raw"):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(rate), "-f", "s16le", path + ".part"], check=True)
            os.replace(path + ".part", path + ".raw")
        _read[name] = np.memmap(path + ".raw", "<i2", "r")
    return _read[name]


def part(name, start, end, rate=RATE):
    """From one moment to another (s)."""
    return recording(name, rate)[int(start * rate):int(end * rate)] / 32768.0


def clean(x, lowest, quiet=.25, strength=2.0, floor=.03):
    """Takes out steady background noise, and everything below `lowest` Hz."""
    f, _, z = stft(x, RATE, nperseg=512, noverlap=384)
    p = np.abs(z) ** 2
    level = p[f > lowest].sum(0)
    calm = p[:, level <= np.quantile(level, quiet)].mean(1, keepdims=True)
    keep = np.clip(1 - strength * calm / np.maximum(p, 1e-15), floor, 1) / (1 + (lowest / np.maximum(f, 1)) ** 8)[:, None]
    keep = convolve2d(keep, np.ones((3, 3)) / 9, "same")
    return istft(z * keep, RATE, nperseg=512, noverlap=384)[1][:len(x)]


def peaked(x, level):
    return x * db(level) / np.max(np.abs(x))


# --- Birds ---------------------------------------------------------------------------------------------

# Recording, start, length (s). The first one is a single bird that says the same ten times.
CHIRPS = [("sparrow1.oga", .11, .30), ("sparrow2.ogg", .61, .17), ("sparrow2.ogg", 1.39, .24), ("sparrow2.ogg", 5.61, .27), ("sparrow2.ogg", 6.45, .26), ("sparrow2.ogg", 10.53, .23),
    ("sparrow2.ogg", 12.45, .17), ("sparrow2.ogg", 12.85, .25), ("sparrow2.ogg", 14.0, .25), ("sparrow3.ogg", 1.66, .28), ("sparrow3.ogg", 2.82, .29), ("sparrow3.ogg", 4.04, .26)]
_cleaned = {}


def chirp(name, start, length):
    def make():
        if name not in _cleaned:
            _cleaned[name] = clean(recording(name) / 32768.0, {"sparrow1.oga": 1500, "sparrow2.ogg": 2000}.get(name, 2300))
        a = int((start - .015) * RATE)
        x = _cleaned[name][a:a + int((length + .03) * RATE)]
        return peaked(fade(x, .008, .05), -4), RATE, False
    return make


def coo(start, end):
    """A wood pigeon: "coo COO coo, coo-coo"."""
    def make():
        x = part("pigeon1.ogg", start, end)
        x = apply(np.pad(x, (0, RATE)), band(freqs(len(x) + RATE), 200, 2500, 2))[:len(x)]
        return peaked(fade(x, .05, .2), -5), RATE, False
    return make


# --- Voices --------------------------------------------------------------------------------------------

def phrases(x, shortest=.5, longest=5.0, rate=HALF):
    """Where someone speaks, from one pause to the next: [(from, to)] in samples."""
    step = rate // 100
    e = np.sqrt(np.add.reduceat(x[:len(x) // step * step] ** 2, np.arange(0, len(x) // step * step, step)) / step)
    e = np.convolve(e, np.ones(5) / 5, "same")
    speaks = e > np.quantile(e, .95) * db(-24)
    # Gaps of less than a quarter of a second belong to the phrase.
    edge = np.flatnonzero(np.diff(np.r_[0, speaks.astype(int), 0])).reshape(-1, 2)
    joined = []
    for a, b in edge:
        if joined and a - joined[-1][1] < 25:
            joined[-1][1] = b
        else:
            joined.append([a, b])
    return [((a - 4) * step, (b + 8) * step) for a, b in joined if a > 4 and shortest * 100 <= b - a <= longest * 100]


def in_the_open(x, rng, wet, dull):
    """Someone speaking outdoors, a few meters away: less bass than next to a microphone, less treble, and the echo of the walls."""
    n = len(x) + HALF // 2
    f = freqs(n, HALF)
    y = apply(np.pad(x, (0, n - len(x))), high(f, 170, 1) * low(f, dull, 1) * bell(f, 1400, 1.0, 3))
    t = np.arange(int(.4 * HALF)) / HALF
    tail = noise(rng, len(t)) * np.exp(-t / .075) * (t > .018)
    size = 1 << int(np.ceil(np.log2(n + len(t))))
    echo = np.fft.irfft(np.fft.rfft(y, size) * np.fft.rfft(tail / np.sqrt(np.sum(tail ** 2)), size), size)[:n]
    return y + wet * apply(echo, low(f, 3000, 1))


# The first minute of each recording is the announcement, the last seconds are too.
SPEAKERS = [("affaires.mp3", 135, 2190), ("adelaide.mp3", 90, 1270), ("lune.mp3", 90, 820), ("mariee.mp3", 90, 1550), ("poupee.mp3", 60, 620), ("maman.mp3", 60, 350), ("colis.mp3", 60, 410), ("allo.mp3", 45, 265),
    ("lettre.mp3", 60, 840), ("telephone.mp3", 40, 170), ("porte.mp3", 60, 2100), ("dandin1.mp3", 90, 1480), ("dandin2.mp3", 30, 1370), ("prec10.mp3", 30, 880), ("prec12.mp3", 30, 375)]


def murmur(seed, tables, wet):
    """A terrace full of people: `tables` conversations at once. In each, two take turns, as they do."""
    def make():
        rng = np.random.default_rng(seed)
        long = 23.0
        n = int(long * HALF)
        mix = np.zeros(n)
        who = [SPEAKERS[k % len(SPEAKERS)] for k in rng.permutation(max(tables, len(SPEAKERS)))[:tables]]
        for k, (name, first, last) in enumerate(who):
            start = rng.uniform(first, max(first, last - 150))
            x = part(name, start, min(start + 150, last), HALF)
            said = phrases(x)
            at = rng.uniform(0, long)
            end = at + long - .3
            far = db(-rng.uniform(0, 11))
            i = rng.integers(0, len(said))
            higher = rng.uniform(.94, 1.07)          # so that the same reader isn't recognized at two tables
            while at < end:
                a, b = said[i % len(said)]
                i += rng.integers(1, 4)
                y = x[a:b]
                y = np.interp(np.arange(0, len(y) - 1, higher), np.arange(len(y)), y)
                if at + len(y) / HALF > end:
                    break
                y = in_the_open(fade(leveled(y, 0, HALF), .01, .03, HALF), rng, wet, rng.uniform(1800, 4500)) * far * db(rng.uniform(-4, 2))
                np.add.at(mix, (int(at * HALF) + np.arange(len(y))) % n, y)
                at += len(y) / HALF - .5 + (rng.uniform(.05, .5) if rng.random() < .7 else rng.uniform(.8, 2.6))
        return soft(leveled(mix, -20, HALF)), HALF, True
    return make


# Play, start and end (s), what is said. Sorted by the sound of the voice, not by the role.
TALK_M = [("affaires.mp3", 268.3, 269.9, "C'est un très gentil garçon."),
    ("affaires.mp3", 537.3, 538.6, "Je ne vois pas comment."),
    ("affaires.mp3", 528.1, 529.9, "Oh, mon influence !"),
    ("affaires.mp3", 598.4, 599.4, "Tu vas me comprendre."),
    ("affaires.mp3", 654.5, 655.9, "C'est sans le faire exprès."),
    ("affaires.mp3", 787.0, 790.4, "Un kilo par semaine, ça ne se voit pas."),
    ("affaires.mp3", 818.0, 818.7, "Tu l'as dit."),
    ("affaires.mp3", 868.6, 870.1, "Une chose bien simple."),
    ("affaires.mp3", 885.6, 887.7, "Tu me demandes une chose impossible."),
    ("affaires.mp3", 897.4, 899.3, "Il me vient une idée."),
    ("affaires.mp3", 2111.2, 2113.1, "Ça ne fait rien, ça ne me gêne pas."),
    ("allo.mp3", 88.9, 89.9, "Quelle charmante intimité."),
    ("allo.mp3", 208.1, 209.9, "Vous pouvez dire tout ce que vous voulez."),
    ("allo.mp3", 210.4, 211.4, "Je ne vous entends pas.")]
TALK_W = [("affaires.mp3", 357.8, 359.9, "Il y avait deux dames et un homme."),
    ("affaires.mp3", 369.7, 371.6, "Madame Tardieu, la femme de l'épicier."),
    ("affaires.mp3", 375.3, 378.4, "Et puis le père Mollard, le conseiller municipal."),
    ("affaires.mp3", 413.2, 414.6, "J'ai compris, monsieur."),
    ("affaires.mp3", 415.2, 416.4, "Je suis pas une bête."),
    ("affaires.mp3", 1253.4, 1254.8, "Mais vous ne m'avez rien dit."),
    ("mariee.mp3", 599.2, 601.2, "Tiens, mais c'est l'écriture de Valentine."),
    ("mariee.mp3", 608.2, 612.0, "Mais c'est juste, elle s'est mariée il y a quinze jours, elle aussi."),
    ("mariee.mp3", 814.7, 817.4, "C'est tout ? Me voilà bien avancée."),
    ("mariee.mp3", 1066.9, 1068.3, "Qu'est-ce que ça veut dire ?"),
    ("mariee.mp3", 1566.7, 1568.4, "C'est peut-être que sa montre avance."),
    ("maman.mp3", 87.9, 92.1, "Tout le monde lui dit qu'elle nous élève très bien, alors elle en abuse."),
    ("maman.mp3", 109.9, 111.5, "Mais ça ne fait rien, je boudais."),
    ("maman.mp3", 148.6, 149.8, "J'ai un mauvais caractère."),
    ("maman.mp3", 205.8, 206.7, "Je n'en pouvais plus.")]
CRY_M = [("affaires.mp3", 278.2, 278.9, "Non, zut !"),
    ("lune.mp3", 802.0, 802.7, "Ah !"),
    ("colis.mp3", 331.2, 331.6, "Ah !"),
    ("prec10.mp3", 730.6, 731.1, "Hé !")]
CRY_W = [("adelaide.mp3", 475.1, 475.4, "Ah !"),
    ("colis.mp3", 260.0, 260.3, "Ah !"),
    ("colis.mp3", 302.8, 303.2, "Ciel !"),
    ("colis.mp3", 389.5, 389.9, "Ah !"),
    ("poupee.mp3", 629.4, 629.8, "Oh !"),
    ("prec10.mp3", 437.2, 438.3, "Ah, mon Dieu !")]
CRY_THIEF = [("prec10.mp3", at, to, "Au voleur !") for at, to in ((537.6, 538.2), (435.5, 436.4), (549.3, 550.0), (551.3, 552.1))]


def pause(name, at, before, after):
    """The quietest moment around there (s): the times above are only right to a tenth of a second."""
    x = part(name, at - before, at + after, HALF)
    e = np.convolve(x * x, np.ones(HALF // 40), "valid")
    return at - before + (np.argmin(e) + HALF / 80) / HALF


def phrase(name, start, end, cry=False):
    def make():
        rng = np.random.default_rng(int(start * 10))
        x = part(name, pause(name, start, .22, .05), pause(name, end, .05, .30), HALF)
        e = np.sqrt(np.convolve(x * x, np.ones(HALF // 100), "same"))
        x = x[max(0, np.argmax(e > e.max() * .04) - HALF // 40):]        # no waiting for the first word
        x = in_the_open(fade(x, .02, .08, HALF), rng, .18, 6500 if cry else 5000)
        return soft(leveled(fade(x, 0, .15, HALF), -15 if cry else -19, HALF)), HALF, False
    return make


# --- Footsteps -----------------------------------------------------------------------------------------

# An earlier version built them from a few ringing tones. "Like chopsticks on a piece of tupperware": a single note stuck out by
# 12 to 14 dB. In these it is 4 to 7 dB, as in most real steps.
LEATHER = [3.01, 4.82, 6.16, 7.27, 8.29, 8.86, 9.40, 10.97, 12.52]       # where the heel comes down (s)
GRAVEL = [3.60, 4.02, 4.39, 4.77, 6.69, 7.07, 8.62, 8.98]
SINGLE = ["L1", "R1", "L2", "R2", "L3", "R3"]


def heel(x):
    """Where a step begins: the first moment nearly as loud as the loudest."""
    e = np.convolve(x * x, np.ones(RATE // 200), "same")
    return int(np.argmax(e > e.max() * .15))


def on_ground(x, loud, dull, thud=0.0):
    """Filtered, and as loud as the others in its loudest 200 ms."""
    f = freqs(len(x), RATE)
    x = apply(x, high(f, 70, 2) * low(f, dull, 1) * bell(f, 140, .8, thud))
    n = RATE // 5
    x = x * db(loud - max(loudness(x[i:i + n], RATE) for i in range(0, max(1, len(x) - n), n // 4)))
    return soft(fade(x, .002, .16)), RATE, False


def step_of(name, at, length, before=.012):
    """A step from a recording, with the moment of the heel always at the same place."""
    x = part(name, max(0, at - .06), at + length + .1)
    a = max(0, heel(x) - int(before * RATE))
    return x[a:a + int(length * RATE)]


def on_stone(k, leather):
    def make():
        rub = step_of("Fantozzi-Stone%s.flac" % SINGLE[k % 6], 0, .34)
        if not leather:
            return on_ground(rub, -30, 4200, 3)
        x = step_of("leather.flac", LEATHER[k], .34)
        x = x * np.exp(-np.maximum(np.arange(len(x)) / RATE - .06, 0) / .07)         # without the room it was recorded in
        x, rub = (y / np.sqrt(np.mean(y * y)) for y in (x, rub))
        n = max(len(x), len(rub))
        return on_ground(np.pad(x, (0, n - len(x))) + .7 * np.pad(rub, (0, n - len(rub))), -28.5, 5000, 3)
    return make


def on_gravel(k):
    return lambda: on_ground(step_of("gravel.flac", GRAVEL[k], .36), -28, 8000)


def on_grass(k):
    return lambda: on_ground(step_of("Fantozzi-Sand%s.flac" % SINGLE[k], 0, .34), -32, 2600, 6)


def tire_skid():
    """Seamless loop cut from two real classic-car tire screeches (USC Red Library, CC0)."""
    a = part("skid.flac", 3.15, 5.10)
    b = part("skid.flac", 0.68, 1.53)
    xf = int(0.24 * RATE)
    n = len(a) + len(b) - 2 * xf
    out = np.zeros(n)
    w = np.sin(np.linspace(0.0, np.pi / 2.0, xf))
    for clip, pos in ((a, 0), (b, len(a) - xf)):
        c = clip.copy()
        c[:xf] *= w
        c[-xf:] *= w[::-1]
        idx = (pos + np.arange(len(c))) % n
        np.add.at(out, idx, c)
    f = freqs(n, RATE)
    out = apply(out, high(f, 380, 2) * low(f, 7500, 1))
    return soft(leveled(out, -18.5, RATE)), RATE, True


SOUNDS = {
    "skid": tire_skid,
    **{"step_sole%d" % (k + 1): on_stone(k, True) for k in range(len(LEATHER))}, **{"step_soft%d" % (k + 1): on_stone(k, False) for k in range(6)},
    **{"step_gravel%d" % (k + 1): on_gravel(k) for k in range(len(GRAVEL))}, **{"step_grass%d" % (k + 1): on_grass(k) for k in range(6)},
    **{"sparrow%d" % (k + 1): chirp(*c) for k, c in enumerate(CHIRPS)}, "pigeon1": coo(2.33, 5.25), "pigeon2": coo(5.17, 8.55),
    "murmur_few1": murmur(901, 5, .3), "murmur_few2": murmur(902, 6, .3), "murmur_many1": murmur(903, 15, .5), "murmur_many2": murmur(904, 17, .5),
    **{"%s%d" % (kind, k + 1): phrase(*p[:3], kind[:3] == "cry") for kind, rows in (("talk_m", TALK_M), ("talk_w", TALK_W), ("cry_m", CRY_M), ("cry_w", CRY_W), ("cry_thief", CRY_THIEF)) for k, p in enumerate(rows)},
}

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    for name in [a for a in args if a in SOUNDS] or SOUNDS:
        x, rate, loop = SOUNDS[name]()
        save(name, x, rate, loop, folder)
