"""Makes the engine loops of the cars: assets/sounds/<engine>_<layer>.wav.

  tools/paris/.venv/Scripts/python.exe tools/audio/engines.py [engine ...] [--out folder]

Nothing is recorded: the sound is worked out from how each engine is built. For every cylinder, the gas
that leaves and enters is followed through one cycle (pressure, piston, valves). Those pulses go through
the exhaust pipes and mufflers as sound waves, and out of the tailpipe. Intake, valve gear, fan, gears and
the rush of gas are added on top, each at a level set by ear weight.

Each engine has loops for a few engine speeds, on the throttle ("on") and off it ("off"). The game plays
all of them at once, in step, and turns up the ones that fit (scripts/audio/engine_voice.gd). For that,
every cycle has a whole number of samples, and the sample rate written in the file is such that all
loops turn at REFERENCE rpm: the player's pitch is then rpm / REFERENCE for all of them.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from soundkit import (RATE, OUT, apply, balance, band, bell, db, freqs, high, leveled, low, noise,
                      resonance, save, soft, wander)

REFERENCE = 1500.0
SECONDS = 4.0
GAS = 287.0
AIR = 101325.0


class Engine:
    def __init__(self, **k):
        self.__dict__.update(k)


# Lengths in metres. `fires`: crank angle at which each cylinder fires. `banks`: which exhaust manifold it is on.
# `idle`, `on`, `off`: how loud each part of the scale is, in dB per third of an octave. These follow
# measurements of real recordings; the engine's own character is what lies on top of this broad shape.
# `pipe`: the way from the manifold to the open air, as (length, diameter, wool), wool = how much it swallows.
ENGINES = {
    # Two flat cylinders cooled by a fan, one firing per turn: a soft, nasal putter.
    "rolltop": Engine(
        seed=11, fires=[0, 360], banks=[0, 0], bore=.074, stroke=.070, ratio=8.5, valve_in=.040, valve_ex=.034,
        evo=140, evc=395, ivo=350, ivc=590, runners=[.55, .62], runner_d=.030, crossover=[0.0],
        pipe=[(.35, .036, 0), (.32, .115, .25), (.75, .034, 0), (.42, .105, .45), (.55, .032, 0)],
        intake=[(.38, .030, 0), (.16, .150, .2), (.20, .042, 0)],
        speeds=[850, 1800, 3300, 5400], rough=1.35, uneven=.10,
        fan=9, fan_level=-17, gears=[(17, -21), (34, -30)], valves=-17, block=-14, rush=-17, breath=-11, rasp=1.2,
        clatter=[1150, 2100, 3300, 4700],
        idle={31: -16, 63: -5, 100: -2, 160: 0, 250: -1, 400: -4, 630: -6, 1000: -10, 2000: -15, 4000: -21, 8000: -29},
        on={45: -18, 63: -9, 100: -4, 200: 0, 315: -1, 500: -3, 800: -5, 1250: -9, 2500: -14, 5000: -21, 10000: -30},
        off={45: -18, 63: -8, 100: -3, 160: 0, 315: -4, 500: -5, 800: -8, 1250: -10, 2500: -14, 5000: -21, 10000: -30},
        level_on=[-31, -26, -21, -18], level_off=[-31, -30, -27, -24]),
    # Four in line, 1.6 litres, with a sports exhaust and an intake that honks when the throttle opens.
    "coupe": Engine(
        seed=23, fires=[0, 180, 360, 540], banks=[0, 0, 0, 0], bore=.078, stroke=.084, ratio=10.2,
        valve_in=.039, valve_ex=.034, evo=125, evc=395, ivo=338, ivc=602, runners=[.42, .33, .36, .47], runner_d=.034,
        crossover=[0.0],
        pipe=[(1.1, .044, 0), (.40, .125, .35), (1.15, .044, 0), (.46, .150, .4), (.42, .043, 0)],
        intake=[(.30, .038, 0), (.22, .170, .1), (.24, .060, 0)],
        speeds=[850, 1900, 3500, 5700], rough=.8, uneven=.07,
        fan=0, fan_level=-40, gears=[(23, -36)], valves=-21, block=-17, rush=-20, breath=-7, rasp=1.6,
        clatter=[1400, 2400, 3700, 5200],
        idle={40: -18, 63: -6, 100: -2, 160: 0, 250: -4, 400: -11, 630: -12, 1000: -14, 2000: -17, 4000: -20, 8000: -25},
        on={45: -18, 63: -10, 100: -4, 160: -1, 250: 0, 400: -2, 630: -5, 1000: -8, 2000: -13, 4000: -19, 8000: -28},
        off={45: -18, 63: -9, 100: -3, 160: 0, 250: -4, 400: -8, 630: -8, 1000: -11, 2000: -15, 4000: -20, 8000: -28},
        level_on=[-32, -26, -20, -16.5], level_off=[-32, -30, -26, -22]),
    # V8, 5 litres, very well muffled. The two banks fire unevenly, which makes it burble.
    "landau": Engine(
        seed=37, fires=[0, 90, 180, 270, 360, 450, 540, 630], banks=[0, 1, 0, 0, 1, 0, 1, 1], bore=.1016, stroke=.0762,
        ratio=8.4, valve_in=.045, valve_ex=.037, evo=130, evc=390, ivo=344, ivc=596,
        runners=[.16, .20, .28, .38, .24, .34, .42, .14], runner_d=.036, crossover=[0.35, 1.25],
        pipe=[(1.3, .055, 0), (.55, .165, .55), (1.3, .055, 0), (.40, .130, .3), (.75, .050, 0)],
        intake=[(.35, .045, 0), (.20, .330, .3), (.30, .075, 0)],
        speeds=[650, 1300, 2300, 3900], rough=1.0, uneven=.09,
        fan=6, fan_level=-19, gears=[(31, -36)], valves=-24, block=-18, rush=-20, breath=-12, rasp=1.0,
        clatter=[1000, 1900, 2900, 4300],
        idle={31: -18, 50: -6, 80: 0, 160: -3, 250: -5, 400: -8, 630: -12, 1000: -17, 2000: -25, 4000: -32, 8000: -40},
        on={40: -14, 50: -8, 80: -1, 125: 0, 200: -2, 315: -4, 500: -8, 800: -12, 1600: -18, 3000: -25, 8000: -36},
        off={40: -14, 50: -7, 80: 0, 125: -1, 200: -4, 315: -6, 500: -10, 800: -14, 1600: -20, 3000: -26, 8000: -36},
        level_on=[-34, -28.5, -22.5, -18], level_off=[-34, -32, -29, -25]),
}


# --- Gas -----------------------------------------------------------------------------------------------

def orifice(area, p_up, p_down, temp):
    """Mass flow (kg/s) through an opening, never faster than sound."""
    ratio = np.maximum(p_down / p_up, .5283)
    return area * p_up * np.sqrt(2.0 * 1.4 / (.4 * GAS * temp) * np.maximum(ratio ** 1.4286 - ratio ** 1.7143, 0.0))


def gas_cycle(e, rpm, manifold, fire):
    """Flow out of the exhaust valve and into the intake valve (kg/s), one value per degree of a 720 degree
    cycle, for each value of `fire` (how well it burned, 0..1). `manifold`: intake pressure (Pa)."""
    area = np.pi / 4 * e.bore ** 2
    swept = area * e.stroke
    clear = swept / (e.ratio - 1.0)
    step = .125
    dt = step / (6.0 * rpm)
    angles = np.arange(e.evo, e.ivc, step)
    a = np.radians(angles)
    crank = e.stroke / 2
    rod = e.stroke * 1.75
    volume = clear + area * (crank + rod - crank * np.cos(a) - np.sqrt(rod ** 2 - (crank * np.sin(a)) ** 2))

    def opening(first, last, d):
        x = np.clip((angles - first) / (last - first), 0, 1)
        lift = d * .25 * np.sin(np.pi * x) ** 1.4
        return .68 * np.pi * d * lift

    def through(size, p, outside, temp, temp_outside):
        """Flow from the cylinder to the outside of a valve; negative the other way."""
        up, down = np.maximum(p, outside), np.minimum(p, outside)
        return np.where(p > outside, 1, -1) * orifice(size, up, down, np.where(p > outside, temp, temp_outside))

    out_area, in_area = opening(e.evo, e.evc, e.valve_ex), opening(e.ivo, e.ivc, e.valve_in)
    p = manifold * (1.05 + 3.3 * fire)
    m = p * volume[0] / (GAS * (600.0 + 850.0 * fire))
    out, into = np.zeros((720, len(fire))), np.zeros((720, len(fire)))
    for i in range(1, len(angles)):
        temp = p * volume[i - 1] / (m * GAS)
        q_out = through(out_area[i], p, AIR, temp, 750.0)
        q_in = -through(in_area[i], p, manifold, temp, 310.0)
        dm = np.maximum((q_in - q_out) * dt, -.3 * m)
        p = p * (1.0 + 1.36 * (dm / m - (volume[i] - volume[i - 1]) / volume[i]))
        m = m + dm
        d = int(angles[i]) % 720
        out[d] += q_out * step
        into[d] += q_in * step
    return out.T, into.T


# --- Waves in pipes ------------------------------------------------------------------------------------

class Duct:
    """Sound waves through a row of pipes, as 2 x 2 matrices for every frequency (pressure and flow)."""

    def __init__(self, f, heat):
        self.f = f
        self.c = 331.0 * np.sqrt(heat / 273.0)
        self.rho = 1.2 * 293.0 / heat
        self.m = (np.ones_like(f) + 0j, np.zeros_like(f) + 0j, np.zeros_like(f) + 0j, np.ones_like(f) + 0j)

    def join(self, n):
        a, b, c, d = self.m
        self.m = (a * n[0] + b * n[2], a * n[1] + b * n[3], c * n[0] + d * n[2], c * n[1] + d * n[3])
        return self

    def pipe(self, length, d, wool=0.0):
        z = self.rho * self.c / (np.pi / 4 * d * d)
        loss = (.10 + .004 * np.sqrt(self.f)) * .04 / d + wool * 6.0 * self.f / (self.f + 500.0)
        k = (2 * np.pi * self.f / self.c - 1j * loss) * length
        return self.join((np.cos(k), 1j * z * np.sin(k), 1j * np.sin(k) / z, np.cos(k)))

    def resist(self, d, amount):
        """Losses of the gas stream where a pipe opens into a chamber or the air."""
        zero = np.zeros_like(self.f)
        return self.join((zero + 1, zero + amount * self.rho * self.c / (np.pi / 4 * d * d), zero, zero + 1))

    def side(self, admittance):
        """Something else hanging on the pipe at this point."""
        zero = np.zeros_like(self.f)
        return self.join((zero + 1, zero, admittance, zero + 1))

    def closed(self):
        """Admittance looking in, when the far end is closed."""
        return self.m[2] / self.m[0]

    def out(self, d):
        """Sound far from the open end, per flow at the closed end."""
        z = self.rho * self.c / (np.pi / 4 * d * d)
        ka = np.pi * self.f * d / self.c
        load = z * (.25 * ka ** 2 / (1 + .25 * ka ** 2) + 1j * .61 * ka / (1 + .5 * ka) + .06)
        return 2j * np.pi * self.f / (self.m[2] * load + self.m[3])


def exhaust_paths(e, f, heat):
    """For each cylinder, the response from its valve to the listener."""
    def branch(i):
        return Duct(f, heat * 1.15).pipe(e.runners[i], e.runner_d).closed()

    size = range(len(e.fires))
    main = e.pipe[0][1]
    shared = Duct(f, heat)
    for length, d, wool in e.pipe:
        shared.pipe(length, d, wool)
        shared.resist(d, .10 if d < .08 else .02)
    ends = {}
    for bank in set(e.banks):
        ends[bank] = Duct(f, heat * 1.1).pipe(e.crossover[bank], main)
        if len(e.crossover) > 1:
            other = Duct(f, heat * 1.1).pipe(e.crossover[1 - bank], main)
            for j in size:
                if e.banks[j] != bank:
                    other.side(branch(j))
            ends[bank].side(other.closed())
        ends[bank].join(shared.m)
    paths = []
    for i in size:
        duct = Duct(f, heat * 1.1).pipe(e.runners[i], e.runner_d)
        for j in size:
            if j != i and e.banks[j] == e.banks[i]:
                duct.side(branch(j))
        paths.append(duct.join(ends[e.banks[i]].m).out(e.pipe[-1][1]))
    return paths


# --- One loop ------------------------------------------------------------------------------------------

def make(e, rpm, on, idle=False):
    """One loop: returns the sound at RATE (nearly) and the samples per cycle."""
    rng = np.random.default_rng(e.seed * 1000 + int(rpm) + (7 if on else 0))
    per = 2 * int(round(RATE * 120.0 / rpm / 2))
    cycles = max(int(round(SECONDS * rpm / 120.0)), 8)
    n = per * cycles
    f = freqs(n)
    count = len(e.fires)
    span = max(e.speeds) - min(e.speeds)
    fast = (rpm - min(e.speeds)) / span

    # How the engine breathes and burns here.
    if idle:
        manifold, fire, spread = .36 * AIR, .85, .10
    elif on:
        manifold, fire, spread = .96 * AIR, 1.0, .035
    else:
        manifold, fire, spread = .30 * AIR, .30, .35
    spread *= e.rough
    heat = 560.0 + 260.0 * fast + (90.0 if on else -40.0)
    strengths = np.linspace(0.0, 1.25, 6)
    outs, intos = gas_cycle(e, rpm, manifold, strengths * fire)

    # Lay the pulses of every cylinder on the loop, each a little different.
    degrees = np.arange(n) * 720.0 / per
    flows = []
    into = np.zeros(n)
    grid = np.arange(721)
    own = 1.0 + e.uneven * rng.uniform(-1, 1, count)
    for i in range(count):
        flow = np.zeros(n)
        power = np.clip(own[i] * (1.0 + spread * rng.standard_normal(cycles)), 0.0, 1.25)
        late = rng.standard_normal(cycles) * (2.2 if idle else .8 if on else 2.0) * e.rough
        for c in range(cycles):
            at = (np.arange(per) + c * per + int(round((e.fires[i] + late[c]) / 720.0 * per))) % n
            local = np.arange(per) * 720.0 / per
            k = np.interp(power[c], strengths, np.arange(len(strengths)))
            a, w = int(min(k, len(strengths) - 2)), k - int(min(k, len(strengths) - 2))
            shape = outs[a] * (1 - w) + outs[a + 1] * w
            flow[at] += np.interp(local, grid, np.append(shape, shape[0]))
            shape = intos[a] * (1 - w) + intos[a + 1] * w
            into[at] += np.interp(local, grid, np.append(shape, shape[0]))
        flows.append(flow)

    # Strong pulses lean forward as they travel, which gives the rasp.
    peak = max(np.max(np.abs(x)) for x in flows)
    lean = e.rasp * (1.0 if on else .3) * 6.0e-4 * RATE
    if lean > 0:
        idx = np.arange(n)
        flows = [np.interp(idx + lean * x / peak, idx, x, period=n) for x in flows]

    coarse = np.arange(0.0, RATE / 2 + 2.0)       # every Hz is fine enough for the pipes
    paths = [np.interp(f, coarse, p) for p in exhaust_paths(e, coarse, heat)]
    tail = sum(np.fft.rfft(x) * p for x, p in zip(flows, paths))
    exhaust = np.fft.irfft(tail * high(f, 28.0) * low(f, 9000.0, 1), n)

    # The rush of gas in the tailpipe, loudest when a pulse passes.
    speed = np.fft.irfft(sum(np.fft.rfft(x) for x in flows) * low(f, 220.0, 1), n)
    speed = np.maximum(speed, 0.0) + .25 * np.mean(np.abs(speed))
    rush = apply(noise(rng, n), band(f, 350.0, 2600.0, 1) * bell(f, 700, .8, 5)) * (speed / speed.max()) ** 1.5

    # The intake: the same air on its way in, through the throttle and the air filter box.
    duct = Duct(coarse, 310.0)
    for k, (length, d, wool) in enumerate(e.intake):
        duct.pipe(length, d, wool)
        duct.resist(d, (.15 if on else 6.0) if k == 0 else .12)
    breath = np.fft.irfft(np.fft.rfft(into) * np.interp(f, coarse, duct.out(e.intake[-1][1])) * high(f, 40.0) * low(f, 3500.0, 1), n)
    hiss = apply(noise(rng, n), band(f, 700.0, 5000.0, 1)) * (.35 + np.clip(into / (np.max(into) + 1e-12), 0, 1))
    breath = leveled(breath, 0.0) + leveled(hiss, -13.0)

    # Valves landing, and the knock of the burning on the block.
    ticks, knock = np.zeros(n), np.zeros(n)
    for i in range(count):
        for c in range(cycles):
            for angle, hit in ((e.evc, .8), (e.ivc, 1.0), (e.evo, .35)):
                at = (e.fires[i] + angle + rng.normal(0, 1.0)) / 720.0 * per + c * per
                ticks[int(at) % n] += hit * own[i] * rng.uniform(.6, 1.2)
            at = (e.fires[i] + 12 + rng.normal(0, 2.0)) / 720.0 * per + c * per
            knock[int(at) % n] += rng.uniform(.75, 1.15)
    ring = sum(resonance(f, m * u, q) for m, q in zip(e.clatter, (7, 9, 11, 12)) for u in (.93, 1.06))
    ticks = apply(ticks, ring * low(f, 7000.0, 1))
    body = sum(resonance(f, m, 4.0) for m in (240.0, 410.0, 690.0, 1120.0, 1650.0))
    knock = apply(knock, body * low(f, 1800.0, 1))

    # The fan and the gears turn with the crank.
    turn = 2 * np.pi * degrees / 360.0
    whine = np.zeros(n)
    if e.fan:
        blade = sum(np.sin(turn * e.fan * h + h) / h ** 1.3 for h in (1, 2, 3))
        air = apply(noise(rng, n), band(f, 300.0 + 700.0 * fast, 3500.0, 1))
        whine += leveled(leveled(blade, 0) + leveled(air, 1.5) * (1 + .25 * np.sin(turn * e.fan)), e.fan_level + 6 * fast)
    for teeth, level in e.gears:
        sway = 1 + .3 * np.sin(turn / 2) + .25 * wander(rng, n, RATE, 6.0)
        whine += leveled(np.sin(turn * teeth + .6 * np.sin(turn)) * sway, level + 5 * fast)

    quiet = 0.0 if on or idle else 1.0
    total = leveled(exhaust, 0.0)
    total = total + leveled(rush, e.rush + 4 * fast - 1 * quiet)
    total = total + leveled(breath, e.breath - (9 if idle else 7 * quiet))
    total = total + leveled(ticks, e.valves + (3 if idle else 0) + 3 * quiet)
    total = total + leveled(knock, e.block - 3 * quiet) + whine * db(3 * quiet)
    return balance(total, e.idle if idle else e.on if on else e.off, lowest=rpm / 120.0 * count * .9), per


def layers(e):
    """(name, rpm, on, idle, loudness) of every loop of an engine."""
    yield "idle", e.speeds[0], False, True, e.level_on[0]
    for k in range(1, len(e.speeds)):
        yield "on%d" % k, e.speeds[k], True, False, e.level_on[k]
        yield "off%d" % k, e.speeds[k], False, False, e.level_off[k]


def write(name, layer, rpm, on, idle, level, out):
    x, per = make(ENGINES[name], rpm, on, idle)
    # Written as if it turned at REFERENCE rpm.
    save("%s_%s" % (name, layer), soft(leveled(x, level), .92), int(round(per * REFERENCE / 120.0)), True, out, RATE)


if __name__ == "__main__":
    args = sys.argv[1:]
    folder = args[args.index("--out") + 1] if "--out" in args else OUT
    wanted = [a for a in args if a in ENGINES] or list(ENGINES)
    with ProcessPoolExecutor(4) as pool:
        jobs = [pool.submit(write, name, *layer, folder) for name in wanted for layer in layers(ENGINES[name])]
        for job in jobs:
            job.result()
