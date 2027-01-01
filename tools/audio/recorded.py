"""Cuts the sounds that come from recordings: voices, the murmur of a full cafe, sparrows, pigeons, footsteps, and the doors, starters,
horns, crashes and skids of cars (their engines are in engines.py).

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
from scipy.signal import convolve2d, istft, resample_poly, stft
from effects import HALF
from soundkit import RATE, OUT, apply, band, bell, db, fade, freqs, high, leveled, loudness, low, noise, save, soft

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
ARCHIVE, COMMONS = "https://archive.org/download/", "https://commons.wikimedia.org/wiki/Special:FilePath/"
FREESOUND = "https://cdn.freesound.org/previews/"
BIGSOUND = "https://bigsoundbank.com/UPLOAD/ogg/"
VEHICLES = ARCHIVE + "SSE_Library_VEHICLES/"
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
    # Engines (engines.py). Freesound gives out these compressed copies without an account; the licence is that of the sound, CC0.
    "r19_a.mp3": FREESOUND + "141/141240_581937-hq.mp3", "r19_b.mp3": FREESOUND + "141/141245_581937-hq.mp3",
    "escort_rev.mp3": FREESOUND + "141/141269_2527354-hq.mp3", "escort_pull.mp3": FREESOUND + "141/141459_2527354-hq.mp3",
    "escort_town.mp3": FREESOUND + "141/141267_2527354-hq.mp3", "p404.mp3": FREESOUND + "647/647562_5287430-hq.mp3",
    "mgb.mp3": FREESOUND + "488/488956_4391973-hq.mp3", "twocv_road.mp3": FREESOUND + "395/395840_1742074-hq.mp3",
    "twocv_car.mp3": FREESOUND + "273/273898_1031833-hq.mp3", "boxer.mp3": FREESOUND + "23/23219_79678-hq.mp3",
    "fiat500.mp3": FREESOUND + "648/648365_84709-hq.mp3", "parallel.mp3": FREESOUND + "641/641223_6598647-hq.mp3",
    "beetle_idle.mp3": FREESOUND + "365/365174_6687602-hq.mp3", "beetle.mp3": FREESOUND + "832/832224_12712876-hq.mp3",
    "xk.mp3": FREESOUND + "113/113204_137116-hq.mp3", "bmw320.mp3": FREESOUND + "173/173005_773642-hq.mp3",
    "murcielago.mp3": FREESOUND + "112/112075_682033-hq.mp3", "sports10.mp3": FREESOUND + "457/457560_6253486-hq.mp3", "supercar.mp3": FREESOUND + "339/339137_6037438-hq.mp3",
    "racer6.mp3": FREESOUND + "185/185151_2214631-hq.mp3",
    "alfa.mp3": FREESOUND + "124/124917_804763-hq.mp3", "porsche.mp3": FREESOUND + "55/55727_267249-hq.mp3",
    "ferrari.mp3": FREESOUND + "241/241083_3450345-hq.mp3", "mustang_a.mp3": FREESOUND + "205/205503_1970026-hq.mp3",
    "mustang_b.mp3": FREESOUND + "205/205511_1970026-hq.mp3", "mustang_c.mp3": FREESOUND + "205/205507_1970026-hq.mp3",
    "caprice.mp3": FREESOUND + "391/391671_6983302-hq.mp3", "cadillac.mp3": FREESOUND + "873/873856_16094772-hq.mp3",
    "bus_ikarus.mp3": FREESOUND + "733/733916_2332564-hq.mp3", "bus_away.mp3": FREESOUND + "831/831721_15729518-hq.mp3", "bus_omsk.mp3": FREESOUND + "146/146974_2580450-hq.mp3",
    "diesel_190.mp3": FREESOUND + "173/173011_773642-hq.mp3", "diesel_vw.mp3": FREESOUND + "448/448217_8690770-hq.mp3",
    # The other sounds of cars: doors, starters, horns.
    "door_911.mp3": FREESOUND + "630/630562_723858-hq.mp3", "door_wagon.mp3": FREESOUND + "450/450766_612689-hq.mp3",
    "door_transit.mp3": FREESOUND + "819/819037_5287430-hq.mp3", "start_bmw.mp3": FREESOUND + "57/57939_515841-hq.mp3",
    "start_beetle.mp3": FREESOUND + "579/579213_485650-hq.mp3", "horn_peugeot.mp3": FREESOUND + "576/576986_5133136-hq.mp3",
    "horn_alfa.mp3": FREESOUND + "457/457425_5613947-hq.mp3", "horn_double.mp3": FREESOUND + "705/705723_15236906-hq.mp3",
    "start_jaguar.mp3": FREESOUND + "628/628334_12244617-hq.mp3", "start_diesel.mp3": FREESOUND + "435/435656_2347916-hq.mp3", "horn_takes.mp3": FREESOUND + "719/719428_15107322-hq.mp3", "horn_one.mp3": FREESOUND + "349/349922_2866779-hq.mp3",
    "firemen.mp3": FREESOUND + "139/139324_630368-hq.mp3",
    "horn_phone.mp3": FREESOUND + "885/885371_18655065-hq.mp3", "horn_mercedes.mp3": FREESOUND + "505/505322_7236652-hq.mp3",
    "door_sse.flac": VEHICLES + "DOOR/VEHDoor_Car%20door%20movement_CS_USC.flac", "lever.flac": VEHICLES + "MISC/VEHMisc_Car%20gear%20shift%20lever_CS_USC.flac",
    "crash_heavy.flac": VEHICLES + "CAR/VEHCar-CRASH_Heavy%20automobile%20crash_CS_USC.flac", "crash_short.flac": VEHICLES + "CAR/VEHCar-CRASH_Heavy%20short%20car%20crash_CS_USC.flac",
    "crash_fence.flac": VEHICLES + "CAR/VEHCar-CRASH_Car%20in%20and%20run%20into%20metal%20fence_CS_USC.flac", "crash_sign.flac": VEHICLES + "CAR/VEHCar-CRASH_Car%20crashes%20into%20metal%20sign_CS_USC.flac",
    "glass_smash.flac": ARCHIVE + "Red_Library_Crashes/R28-13-Glass%20Windows%20Smashed.flac", "glass_break.flac": ARCHIVE + "Red_Library_Crashes/R28-12-Glass%20Windows%20Break.flac",
    # The metro (metro.py).
    "santiago.mp3": FREESOUND + "271/271494_2487376-hq.mp3", "paris_doors.mp3": FREESOUND + "510/510932_3782735-hq.mp3", "paris_platform.mp3": FREESOUND + "656/656616_10443988-hq.mp3",
    "paris_steel.mp3": FREESOUND + "120/120228_1276947-hq.mp3",
    # The railway (railway.py).
    "bsb_2723.ogg": BIGSOUND + "2723.ogg", "bsb_2726.ogg": BIGSOUND + "2726.ogg", "bsb_3029.ogg": BIGSOUND + "3029.ogg", "bsb_1017.ogg": BIGSOUND + "1017.ogg",
    "flaps.mp3": FREESOUND + "261/261244_2736862-hq.mp3",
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


# --- Cars ------------------------------------------------------------------------------------------------

def at_pitch(x, pitch):
    """Played faster (above 1) or slower: a smaller or a bigger car."""
    return x if pitch == 1.0 else resample_poly(x, 100, int(round(100 * pitch)))


def in_front(x, loud, lowest=45, highest=14000, end=.1):
    """A single sound, as loud as wanted (dB) in its loudest 200 ms, but never clipping."""
    f = freqs(len(x), RATE)
    x = apply(x, high(f, lowest, 2) * low(f, highest, 1))
    n = min(RATE // 5, len(x))
    x = x * db(loud - max(loudness(x[i:i + n], RATE) for i in range(0, max(1, len(x) - n), n // 8)))
    return soft(fade(x, .002, end), .9), RATE, False


def door(name, start, end, loud, pitch=1.0, lowest=45):
    return lambda: in_front(at_pitch(part(name, start, end), pitch), loud, lowest)


CRANKING = .6           # s, as long as the starter turns in the game (Drivetrain.CRANK_TIME)


def starter(name, start, catches, after=.28, pitch=1.0, lowest=60):
    """A real start, from the pinion's clack to the moment the engine catches. The game's engine takes over there, while this one fades.
    A longer one loses a piece from the middle."""
    def make():
        x = at_pitch(part(name, start, catches + after * pitch), pitch)
        spare = int(((catches - start) / pitch - CRANKING) * RATE)
        if spare > 0:
            cut, blend = int(.45 * CRANKING * RATE), int(.03 * RATE)
            ramp = np.linspace(0, np.pi / 2, blend)
            x = np.concatenate([x[:cut], x[cut:cut + blend] * np.cos(ramp) + x[cut + spare:cut + spare + blend] * np.sin(ramp), x[cut + spare + blend:]])
        return in_front(x, -18.5, lowest, end=after)
    return make


def horn(name, start, end, notes, pitch=1.0, loud=-15.0):
    """A real horn, held. The beeps in the recordings are too short for a loop, so the strength and the phase of each overtone of its `notes` (Hz) are
    measured, and the loop is put together from them: that keeps the uneven overtones that make a horn sound like a horn."""
    def make():
        x = part(name, start, end)
        t = np.arange(len(x)) / RATE
        window = np.hanning(len(x))
        out, there = np.zeros(RATE), np.arange(RATE) / RATE
        rng = np.random.default_rng(int(notes[0]))
        for note in notes:
            # Where exactly the note lies: where its first overtones add up best.
            near = note * (1 + np.linspace(-.015, .015, 121))
            power = [sum(abs(np.sum(x * window * np.exp(-2j * np.pi * f * k * t))) for k in range(1, 6)) for f in near]
            f = near[int(np.argmax(power))]
            for k in range(1, int(11000 / (f * pitch))):
                if any(abs(f * k - other * round(f * k / other)) < 1.5 / t[-1] for other in notes if other != note) and note != notes[0]:
                    continue                                # both notes meet here: counted once
                part_of = 2 * np.sum(x * window * np.exp(-2j * np.pi * f * k * t)) / window.sum()
                out += abs(part_of) * np.cos(2 * np.pi * round(f * k * pitch) * there + np.angle(part_of))
        sway = apply(rng.standard_normal(RATE), low(freqs(RATE), 30, 3))
        return soft(leveled(out * (1 + .03 * sway / np.std(sway)), loud)), RATE, True
    return make


def two_tones(name, takes, notes, turn, loud):
    """The horn of the fire brigade: two trumpets that take turns, `turn` seconds each. The recording is of an engine that passes, with an echo from the
    houses, so the strength of each overtone is an average over the whole note, and the notes are put back where they belong."""
    def make():
        n = int(round(2 * turn * RATE))
        there = np.arange(n) / RATE
        out = np.zeros(n)
        rng = np.random.default_rng(139)
        size = int(.12 * RATE)
        at, window = np.arange(size) / RATE, np.hanning(size)
        for (start, end), note, first in zip(takes, notes, (0, n // 2)):
            x = part(name, start, end)
            strength = np.zeros(int(11000 / note) + 1)
            pieces = range(0, len(x) - size, size // 3)
            for i in pieces:
                # The note sinks while the engine passes: look for it again in every piece.
                y = x[i:i + size] * window
                near = note * np.linspace(.99, 1.04, 201)
                f = near[int(np.argmax([sum(abs(np.sum(y * np.exp(-2j * np.pi * g * k * at))) for k in range(1, 8)) for g in near]))]
                for k in range(1, len(strength)):
                    strength[k] += abs(2 * np.sum(y * np.exp(-2j * np.pi * f * k * at)) / window.sum()) ** 2 / len(pieces)
            # Every overtone swings a whole number of times in the loop. The engine passed 45 m away: the air took some of the treble.
            tone = np.zeros(n)
            for k in range(1, len(strength)):
                tone += np.sqrt(strength[k]) * db(1.1 * (note * k / 1000) ** 1.2) * np.cos(2 * np.pi * round(note * 2 * turn) / (2 * turn) * k * there + rng.normal(0, .6))
            # The air comes on at once and with a hiss, and is gone a little more slowly.
            since = there - first / RATE
            blown = np.where((since >= 0) & (since < turn), np.clip(since / .012, 0, 1) * np.clip((turn - since) / .035, 0, 1), 0)
            burst = np.exp(-np.maximum(since, 0) / .025)
            tone = leveled(tone, 0)
            hiss = leveled(apply(noise(rng, n), band(freqs(n), 900, 4000, 2)), 0)
            out += blown * (tone * (1 + .35 * burst) + hiss * (.008 + .25 * burst))
        return soft(leveled(out, loud)), RATE, True
    return make


def knock(slam, pitch, metal, share, loud):
    """The car touches something: the thud of a slammed door of an old station wagon, and sheet metal on top."""
    def make():
        x = at_pitch(part("door_wagon.mp3", slam - .02, slam + .5), pitch)
        name, start, length = metal
        y = fade(part(name, start, start + length), .002, length * .7)
        n = max(len(x), len(y))
        x, y = np.pad(x, (0, n - len(x))), np.pad(y, (0, n - len(y)))
        return in_front(x / np.max(np.abs(x)) + share * y / np.max(np.abs(y)), loud, 40, end=.25)
    return make


def crash(name, start, end, loud, lasting):
    """A real one. Old recordings lack its weight and its edge, so a thud and a sheet of metal come first, and they roar on for too long: after a
    moment it dies away within about `lasting` s."""
    def make():
        x = part(name, start, end)
        t = np.arange(len(x)) / RATE
        x = apply(x, bell(freqs(len(x)), 5000, 1.2, 8)) * np.exp(-np.maximum(t - .2, 0) / lasting * 2.3)
        x = x / np.max(np.abs(x))
        for other, share in ((at_pitch(part("door_wagon.mp3", .2, .75), .7), .8), (fade(part("crash_fence.flac", 11.0, 11.5), .002, .35), .6)):
            x[:len(other)] += share * other / np.max(np.abs(other))
        return in_front(x, loud, 35, end=.3)
    return make


def shatter(first, second, bang, loud):
    """A telephone booth that a car runs into: its aluminium gives way with a bang, its panes burst, and what is left of them rains down. Each is (recording, start, end)."""
    def make():
        x = np.zeros(int(1.95 * RATE))
        for (name, start, end), at, share, dying in ((bang, 0.0, .75, .28), (first, .012, 1.0, .55), (second, .42, .5, .8)):
            y = part(name, start, end)
            y = y / np.max(np.abs(y)) * np.exp(-np.maximum(np.arange(len(y)) / RATE - .12, 0) / dying)
            k = int(at * RATE)
            x[k:k + len(y)] += share * fade(y, .001, .15)[:len(x) - k]
        return in_front(x, loud, 60, end=.5)
    return make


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
    # What closes and how: the thin doors of a 2CV and a small hatchback, better ones, an American one, a van's that slides, and a bus's.
    "door_open": door("door_911.mp3", 4.88, 5.55, -28, lowest=80), "door_rolltop": door("door_sse.flac", 8.28, 8.88, -21, 1.12), "door_light": door("door_sse.flac", 2.25, 2.72, -21.5),
    "door_coupe": door("door_911.mp3", 6.98, 7.5, -23), "door_german": door("door_911.mp3", 2.62, 3.15, -25), "door_landau": door("door_wagon.mp3", 8.47, 9.2, -25), "door_van": door("door_transit.mp3", .5, 2.25, -22),
    # The leaves of a bus door, pushed shut by compressed air.
    "door_bus": door("bus_ikarus.mp3", 134.43, 136.6, -22, lowest=110),
    "starter_rolltop": starter("start_beetle.mp3", 4.43, 5.03, .12), "starter_small": starter("start_bmw.mp3", 2.385, 2.95, pitch=1.08), "starter_coupe": starter("start_bmw.mp3", 2.385, 2.95, pitch=.92),
    "starter_six": starter("bmw320.mp3", .655, 1.3), "starter_exotic": starter("start_jaguar.mp3", 4.11, 4.83, .2, 1.2), "starter_landau": starter("cadillac.mp3", 6.77, 7.4, .16, lowest=110),
    "starter_bus": starter("start_diesel.mp3", .13, 2.06, .4), "starter_diesel": starter("diesel_190.mp3", .53, 1.13),
    "horn_rolltop": horn("horn_peugeot.mp3", 2.4, 2.6, (504,), .86), "horn_small": horn("horn_one.mp3", 2.56, 2.9, (395,), 1.09, -15.5), "horn_coupe": horn("horn_double.mp3", .32, .5, (422, 508)),
    "horn_german": horn("horn_mercedes.mp3", 2.4, 2.9, (419, 509.5), loud=-14.5), "horn_italian": horn("horn_alfa.mp3", 1.2, 1.4, (402, 500), 1.26, -14.5), "horn_van": horn("horn_phone.mp3", 1.0, 2.0, (433,), .8, -14.5),
    "horn_firemen": two_tones("firemen.mp3", ((2.85, 3.42), (3.62, 4.45)), (435, 488), 1.1, -12.5),
    "horn_landau": horn("horn_takes.mp3", 2.08, 2.26, (405, 493), .84, -14.0),
    "hit1": knock(22.0, 1.0, ("crash_fence.flac", 11.0, .25), .2, -21), "hit2": knock(4.89, .92, ("crash_fence.flac", 11.0, .4), .45, -18), "hit3": knock(.22, .85, ("crash_sign.flac", 6.31, .5), .8, -16),
    "crash1": crash("crash_short.flac", .3, 1.95, -12.6, 1.2), "crash2": crash("crash_heavy.flac", .31, 2.5, -11.5, 1.8),
    "shatter1": shatter(("glass_smash.flac", 8.555, 10.1), ("glass_break.flac", 8.14, 9.35), ("crash_sign.flac", 6.31, 7.0), -14),
    "shatter2": shatter(("glass_break.flac", 9.41, 11.2), ("glass_smash.flac", 12.57, 13.7), ("crash_sign.flac", 6.85, 7.4), -14),
    "shift1": door("lever.flac", 5.42, 5.75, -32), "shift2": door("lever.flac", 29.8, 30.12, -31.5),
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
