"""NEXUS-01 SFX: 100% sintesis prosedural (tanpa sampel pihak ketiga).
python synth_nexus01.py <folder NEXUS01_SOUND_LIBRARY> <folder preview>"""
import numpy as np, soundfile as sf, json, os, re, sys, subprocess, csv, datetime
from scipy.signal import butter, sosfilt, fftconvolve
ROOT, PREV = sys.argv[1:3]; SR = 48000
rng = np.random.default_rng(1)

def n(d): return int(d * SR)
def t(d): return np.arange(n(d)) / SR
def noise(d): return rng.standard_normal(n(d))
def filt(x, lo=None, hi=None, o=2):
    kind, f = ('bandpass', [lo, hi]) if lo and hi else (('highpass', lo) if lo else ('lowpass', hi))
    return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def env(d, a=.01, r=.1, curve=2):
    e = np.ones(n(d)); na, nr = min(n(a), len(e)), min(n(r), len(e))
    e[:na] *= np.linspace(0, 1, na); e[len(e) - nr:] *= np.linspace(1, 0, nr) ** curve
    return e
def osc(freq):   # freq: array Hz -> fase kontinu
    return np.sin(2 * np.pi * np.cumsum(freq) / SR)
def saw(freq, partials=10):
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return sum(np.sin(k * ph) / k for k in range(1, partials + 1)) * .6
def mix(*items, d=None):
    """items: (signal, offset_s, gain)"""
    L = n(d) if d else max(n(o) + len(s) for s, o, g in items)
    st = any(s.ndim == 2 for s, _, _ in items)
    out = np.zeros((L, 2) if st else L)
    for s, o, g in items:
        i = n(o); m = min(len(s), L - i)
        if m <= 0: continue
        v = s[:m] * g
        if st and v.ndim == 1: v = np.stack([v, v], 1)
        out[i:i + m] += v
    return out
def pan(x, p):
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)
def reverb(x, secs=1.2, wet=.18):
    if x.ndim == 1: x = np.stack([x, x], 1)
    ir = rng.standard_normal((n(secs), 2)) * np.exp(-t(secs) * 6 / secs)[:, None]
    ir = filt(ir, 150, 6000); ir /= np.sqrt((ir ** 2).sum(0))
    w = np.stack([fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1)
    dry = np.zeros_like(w); dry[:len(x)] = x
    return dry + w * wet

# ---------- elemen dasar ----------
def sub(d=.7, f0=75, f1=32):
    return osc(np.linspace(f0, f1, n(d))) * np.exp(-t(d) * 5 / d)
def click(d=.03, lo=2500): return filt(noise(d), lo) * np.exp(-t(d) * 180)
def modes(size=1.0, d=None):
    d = d or .25 + size * .8
    base = 620 / (.5 + size * 1.6)
    ratios = [1, 1.47, 2.09, 2.56, 3.41, 4.83, 6.3]
    x = sum(np.sin(2 * np.pi * base * r * (1 + rng.uniform(-.02, .02)) * t(d) + rng.uniform(0, 6)) * np.exp(-t(d) * (5 + i * 4) / (.4 + size)) / (1 + i * .5) for i, r in enumerate(ratios))
    return x * .35
def clank(size=1.0):
    return mix((modes(size), 0, .8), (click(.04, 1800), 0, .5), (filt(noise(.09), 200, 2200) * np.exp(-t(.09) * 45), 0, .7), (sub(.2 + size * .5), 0, min(.9, size * .6)))
def lock(size=.6):
    return mix((click(), 0, .5), (clank(size * .5), .045, .9), (click(.02, 3500), .09, .25))
def servo(d=.6, f0=280, f1=520):
    d = max(.08, d); u = t(d) / d
    f = f0 + (f1 - f0) * np.sin(np.pi * u) ** .6 + rng.uniform(-8, 8)
    body = filt(saw(f, 8), 180, 3800)
    gear = .65 + .35 * np.sign(np.sin(2 * np.pi * np.cumsum(f * .21) / SR))
    whine = osc(f * 6.03) * .12
    return (body * gear * .5 + whine + filt(noise(d), 3000, 8000) * .08) * env(d, .025, .07)
def hydraulic(d=.9):
    hiss = filt(noise(d), 900, 7000) * np.exp(-t(d) * 3.2 / d) * env(d, .012, .15)
    press = osc(np.linspace(140, 62, n(d))) * np.exp(-t(d) * 4 / d) * env(d, .02, .1)
    return mix((hiss, 0, .45), (press, 0, .5), (lock(.4), d * .82, .35))
def slide(d=.6):
    d = max(.12, d); x = filt(noise(d), 500, 4200)
    comb = x.copy()
    for k in (n(.0021), n(.0047)): comb[k:] += x[:-k] * .7
    am = .6 + .4 * filt(noise(d), hi=35) * 8
    return (comb * np.clip(am, .1, 1.4) * .22 + filt(noise(d), 120, 500) * .3) * env(d, .05, .08)
def rotate(d=.8):
    d = max(.2, d); u = t(d) / d
    grind = filt(saw(46 + 16 * np.sin(np.pi * u), 24), 60, 900) * (.7 + .3 * osc(np.full(n(d), 17.0)))
    creak = osc(310 + 90 * np.sin(2 * np.pi * 1.7 * u) + 30 * filt(noise(d), hi=20) * 20) * filt(noise(d), hi=8) * 4
    return (grind * .7 + np.clip(creak, -1, 1) * .08 + filt(noise(d), 80, 350) * .35) * env(d, .08, .12)
def wheel(d=.9):
    d = max(.3, d); u = t(d) / d; rpm = 25 + 45 * np.sin(np.pi * u)
    tread = filt(noise(d), 200, 1800) * (.5 + .5 * osc(rpm)) * .35
    return (tread + filt(saw(rpm * 5, 6), 90, 1500) * .3) * env(d, .08, .15)

# ---------- energy core: tanda suara NEXUS (D - A - E) ----------
SIG = (293.66, 440.0, 659.25)
def chime(f, d=1.2):
    x = sum(np.sin(2 * np.pi * f * m * t(d)) * a * np.exp(-t(d) * (3 + m) / d) for m, a in ((1, 1), (2.01, .35), (3.02, .15), (.5, .25)))
    return x * env(d, .008, .2) * .35
def signature(step=.14, d=1.4):
    return reverb(mix(*[(pan(chime(f, d), p), i * step, 1) for i, (f, p) in enumerate(zip(SIG, (-.35, .35, 0)))]), 1.8, .35)
def hum(d, level=1.0):
    x = sum(osc(np.full(n(d), f)) * a for f, a in ((55.0, 1), (55.6, .6), (82.4, .45), (110.0, .25), (220.4, .08)))
    sh = sum(osc(np.full(n(d), f * 4.0)) * (.5 + .5 * np.sin(2 * np.pi * r * t(d))) for f, r in zip(SIG, (.21, .34, .13))) * .035
    return (x * .28 * (.88 + .12 * np.sin(2 * np.pi * 1.0 * t(d))) + sh) * level
def pulse(d=.8):
    return mix((sub(d, 90, 45), 0, .7), (chime(SIG[0], d), 0, .5), (filt(noise(d), 2000, 9000) * np.exp(-t(d) * 14), 0, .2))
def zap(d=.5):
    gate = (filt(noise(d), hi=60) > .02).astype(float)
    return (filt(noise(d), 1500, 11000) * gate * .5 + osc(np.linspace(2400, 300, n(d))) * .15 * gate) * env(d, .002, .15)
def charge(d=2.4):
    u = t(d) / d; f = 70 * 2 ** (u * 3.6)
    x = filt(saw(f, 6), 50, 5000) * .3 + osc(f * 1.498) * .2 + filt(noise(d), 4000) * u ** 3 * .25
    return x * (.15 + .85 * u ** 1.6) * (.7 + .3 * osc(4 + 22 * u ** 2)) * env(d, .05, .04)
def activation():
    return reverb(mix((charge(1.6), 0, .55), (pulse(1.0), 1.58, .9), (zap(.35), 1.58, .4), (chime(SIG[0]), 1.6, .6), (chime(SIG[1]), 1.74, .55), (chime(SIG[2]), 1.88, .5)), 1.6, .2)
def impact(size=1.6):
    boom = mix((sub(1.6, 68, 26), 0, 1.0), (clank(size), 0, .9), (clank(size * .6), .018, .5), (filt(noise(.9), 60, 900) * np.exp(-t(.9) * 6), 0, .55), (slide(.35), .02, .3))
    return reverb(boom, 1.8, .25)

# ---------- hypercar: turbin listrik + harmonik rendah (bukan F1/motor) ----------
def engine(rpm, load):
    """rpm: array 0..1, load: array 0..1"""
    d = len(rpm) / SR
    f = 34 + rpm * 118
    jit = 1 + filt(noise(d), hi=25)[:len(rpm)] * .05
    low = sum(osc(f * h * jit) * a for h, a in ((.5, .55), (1, 1), (1.5, .6), (2, .5), (3, .28), (4.5, .16), (6, .09)))
    low = np.tanh(low * (.55 + load * .55)) * .55
    emotor = (osc(380 + rpm * 2500) * .07 + osc(765 + rpm * 5030) * .025) * (.35 + load)
    turbo = filt(noise(d), 2200, 7600)[:len(rpm)] * rpm ** 2 * load * .16 + osc(1700 + rpm * 4300) * rpm ** 3 * load * .045
    air = filt(noise(d), 120, 1400)[:len(rpm)] * rpm * .12
    mono = low + emotor + turbo + air
    wide = filt(noise(d), 300, 3000)[:len(rpm)] * rpm * .05
    return np.stack([mono + wide, mono - wide], 1)
def ramp(d, pts):
    x = t(d); return np.interp(x, [p[0] * d for p in pts], [p[1] for p in pts])
def eng(d, r, l, a=.05, rel=.3): return engine(ramp(d, r), ramp(d, l)) * env(d, a, rel)[:, None]
def loopable(x, fade=1.0):
    k = n(fade); w = np.linspace(0, 1, k)
    if x.ndim == 2: w = w[:, None]
    y = x[:-k].copy(); y[:k] = x[:k] * np.sqrt(w) + x[-k:] * np.sqrt(1 - w)
    return y
def startup():
    crank = mix((servo(.5, 120, 300), 0, .6), (charge(1.0), .1, .35))
    return reverb(mix((crank, 0, 1), (eng(2.6, [(0, 0), (.12, .65), (.35, .3), (1, .1)], [(0, .2), (.12, 1), (1, .25)]), .95, .95), (sub(.9, 80, 35), .98, .8), (chime(SIG[2], .8), .05, .35)), 1.0, .14)
def passby():
    d = 3.2; x = t(d) - 1.6; dist = np.sqrt(1 + (x * 5) ** 2)
    core = engine(.78 - .16 * np.tanh(x * 5), np.full(n(d), .9))[:, 0] + filt(noise(d), 400, 5000) * .25
    y = core / dist ** .9
    p = np.clip(x * 1.6, -1, 1); a = (p + 1) * np.pi / 4
    return reverb(np.stack([y * np.cos(a), y * np.sin(a)], 1) * env(d, .1, .4)[:, None], 1.0, .1)

# ---------- ambience (loop) ----------
def air(d, lo, hi, g):
    return np.stack([filt(noise(d), lo, hi), filt(noise(d), lo, hi)], 1) * g
def sprinkle(d, fn, count, g):
    return mix(*[((lambda v: v if v.ndim == 2 else pan(v, rng.uniform(-.8, .8)))(fn()), rng.uniform(0, d - 2), g * rng.uniform(.4, 1)) for _ in range(count)], (np.zeros((n(d), 2)), 0, 0), d=d)
def beep():
    f = SIG[rng.integers(3)] * 4; d = .09
    return mix((np.sin(2 * np.pi * f * t(d)) * env(d, .004, .03) * .4, 0, 1), (np.sin(2 * np.pi * f * 1.5 * t(d)) * env(d, .004, .03) * .3, .11, 1))
def amb(kind, d=21.0):
    base = [(air(d, 40, 180, .18), 0, 1)]
    if kind == 'research_facility': base += [(air(d, 250, 2500, .025), 0, 1), (np.stack([hum(d, .12)] * 2, 1), 0, 1), (sprinkle(d, beep, 9, .07), 0, 1), (sprinkle(d, lambda: servo(.5), 3, .06), 0, 1)]
    if kind == 'laboratory_machinery': base += [(np.stack([filt(saw(np.full(n(d), 48.0), 16), 60, 700) * (.6 + .4 * (np.sin(2 * np.pi * 1.5 * t(d)) > 0))] * 2, 1), 0, .12), (sprinkle(d, lambda: hydraulic(.7), 5, .14), 0, 1), (sprinkle(d, lambda: servo(.8), 6, .09), 0, 1)]
    if kind == 'ventilation': base = [(air(d, 90, 1100, .14), 0, 1), (np.stack([osc(np.full(n(d), 118.0)) * .025] * 2, 1), 0, 1)]
    if kind == 'electrical_systems': base = [(np.stack([sum(osc(np.full(n(d), f)) * a for f, a in ((100.0, .12), (200.0, .06), (400.0, .025)))] * 2, 1), 0, 1), (sprinkle(d, lambda: zap(.15), 7, .09), 0, 1)]
    if kind == 'hangar': base += [(air(d, 150, 900, .03), 0, 1), (reverb(sprinkle(d, lambda: clank(rng.uniform(.5, 1.3)), 6, .09), 2.8, .9)[:n(d)], 0, 1), (reverb(sprinkle(d, lambda: hydraulic(1.0), 3, .07), 2.5, .8)[:n(d)], 0, 1)]
    if kind == 'distant_mechanical': base = [(reverb(filt(sprinkle(d, lambda: clank(1.5), 9, .25) + sprinkle(d, lambda: rotate(1.5), 4, .2), hi=900), 3.0, .9)[:n(d)], 0, 1), (air(d, 40, 140, .1), 0, 1)]
    if kind == 'futuristic_city':
        swell = (.55 + .45 * np.sin(2 * np.pi * t(d) / 9.7))[:, None]
        base += [(air(d, 200, 2200, .05) * swell, 0, 1), (sprinkle(d, lambda: passby()[:n(1.9)] * env(1.9, .8, .8)[:, None], 6, .06), 0, 1), (sprinkle(d, beep, 3, .025), 0, 1)]
    return loopable(mix(*base, d=d))

# ---------- tulis file ----------
CAT = []
def write(folder, name, x, desc, peak=-3.0, loop=False, path=None):
    x = np.asarray(x, float)
    x = x - x.mean(0); x = filt(x, 22)
    if not loop:
        nz = np.where(np.abs(x if x.ndim == 1 else x.max(1)) > np.abs(x).max() * .002)[0]
        x = x[:nz[-1] + 1] if len(nz) else x
        f = min(n(.008), len(x)); w = np.linspace(1, 0, f); x[-f:] *= w[:, None] if x.ndim == 2 else w
    x = x * 10 ** (peak / 20) / np.abs(x).max()
    p = path or f'{ROOT}/processed_sfx/{folder}/NX01_{name}.wav'
    sf.write(p, x, SR, subtype='PCM_24')
    CAT.append(dict(name='NX01_' + name, category=folder, file=os.path.relpath(p, ROOT), seconds=round(len(x) / SR, 2), channels=1 if x.ndim == 1 else 2, loop=loop, peak_dbfs=peak, description=desc))
    return x

L = {}
def add(folder, name, x, desc, **kw): L[name] = write(folder, name, x, desc, **kw)
# robot (mono = posisional)
add('robot', 'servo_short', servo(.28, 320, 620), 'Servo pendek'); add('robot', 'servo_long', servo(1.1, 200, 470), 'Servo panjang')
add('robot', 'joint_articulation', mix((servo(.4), 0, .6), (lock(.35), .38, .7)), 'Sendi bergerak lalu berhenti')
add('robot', 'hydraulic_piston', hydraulic(.9), 'Piston hidrolik'); add('robot', 'armor_movement', mix((slide(.45), 0, .9), (clank(.6), .42, .6), (servo(.4, 180, 300), 0, .3)), 'Pelat armor')
add('robot', 'mechanical_lock', lock(.8), 'Penguncian')
for i in range(1, 5): add('robot', f'footstep_heavy_{i:02d}', mix((impact(1.3).mean(1), 0, .9), (hydraulic(.35), .09, .25), (servo(.2), 0, .12))[:n(1.4)] * env(1.4, .001, .5), f'Langkah berat, variasi {i}')
add('robot', 'head_rotation', mix((servo(.55, 480, 760), 0, .7), (click(.02), .54, .3)), 'Putaran kepala')
add('robot', 'arm_movement', mix((servo(.9, 170, 340), 0, .7), (rotate(.9), 0, .35), (lock(.45), .88, .6)), 'Gerak lengan')
add('robot', 'stabilization', mix((servo(.18, 300, 420), 0, .5), (servo(.14, 380, 300), .22, .4), (servo(.1, 320, 350), .42, .3), (hydraulic(.5), .1, .4)), 'Stabilisasi')
add('robot', 'activation', mix((activation(), 0, .8), (servo(.7, 140, 380), 1.7, .3), (servo(.4, 400, 700), 2.2, .25), (lock(.8), 2.6, .45)), 'Robot aktif: core, servo, kunci')
# transformation (12 tahap)
for i, (nm, x, de) in enumerate([
    ('activation', activation(), 'Pemicu'), ('internal_startup', mix((charge(1.2), 0, .4), (servo(.5, 150, 500), .2, .4), (servo(.35, 420, 760), .6, .3), (click(), .95, .5)), 'Mekanisme dalam menyala'),
    ('pressure_release', reverb(hydraulic(1.3), 1.0, .15), 'Lepas tekanan'), ('panel_separation', reverb(mix((click(), 0, .7), (clank(.7), .02, .6), (slide(.55), .07, .9)), .8, .15), 'Panel armor terpisah'),
    ('mechanical_slide', slide(.8), 'Geser mekanis'), ('heavy_rotation', reverb(rotate(1.4), 1.0, .15), 'Rotasi logam berat'), ('wheel_movement', mix((wheel(1.2), 0, 1), (lock(.9), 1.17, .7)), 'Roda pindah'),
    ('mechanical_fold', mix((servo(.6, 220, 420), 0, .5), (slide(.6), 0, .5), (clank(.5), .55, .6)), 'Lipatan'), ('structural_lock', reverb(mix((lock(1.2), 0, 1), (sub(.6), .04, .6)), 1.0, .2), 'Kunci struktur'),
    ('core_pulse', reverb(pulse(1.0), 1.4, .3), 'Denyut core'), ('final_impact', impact(2.0), 'Benturan rakitan akhir'), ('complete', signature(), 'Selesai: motif D-A-E')], 1):
    add('transformation', f'{i:02d}_{nm}', x, de)
# hypercar
add('hypercar', 'engine_startup', startup(), 'Start: listrik lalu inti rendah')
add('hypercar', 'engine_idle_loop', loopable(engine(.11 + .008 * np.sin(2 * np.pi * 1.0 * t(7)), np.full(n(7), .28))), 'Idle', loop=True, peak=-9)
add('hypercar', 'acceleration', reverb(eng(4.5, [(0, .12), (.33, .8), (.36, .52), (.66, .9), (.69, .64), (1, 1)], [(0, .6), (.33, 1), (.36, .2), (.4, 1), (.66, 1), (.69, .2), (.73, 1), (1, 1)]), .8, .1), 'Akselerasi dengan dua perpindahan gigi')
add('hypercar', 'rev', eng(2.8, [(0, .1), (.18, .75), (.4, .2), (.55, .88), (1, .1)], [(0, .3), (.18, 1), (.3, .1), (.55, 1), (1, .15)]), 'Geber dua kali')
add('hypercar', 'turbo', (filt(noise(2.0), 2500, 9000) * ramp(2.0, [(0, 0), (.7, 1), (.72, .2), (1, 0)]) * .5 + osc(ramp(2.0, [(0, 900), (.7, 5800), (1, 1500)])) * ramp(2.0, [(0, 0), (.7, .25), (.72, 0), (1, 0)])) * env(2.0, .05, .3), 'Spool dan blow-off')
add('hypercar', 'emotor_whine', (osc(ramp(2.5, [(0, 300), (1, 2900)])) * .4 + osc(ramp(2.5, [(0, 603), (1, 5830)])) * .12) * env(2.5, .2, .4), 'Dengung motor listrik')
add('hypercar', 'gear_shift', mix((click(.03, 1200), 0, .8), (clank(.35), .012, .6), (hydraulic(.22), .02, .5), (sub(.18, 70, 45), 0, .5)), 'Pindah gigi')
add('hypercar', 'tire_rolling_loop', loopable(air(7, 90, 1300, 1) * (.85 + .15 * np.sin(2 * np.pi * 3 * t(7)))[:, None]), 'Ban menggelinding', loop=True, peak=-12)
add('hypercar', 'tire_friction', (filt(noise(1.6), 700, 3200) * .4 + osc(940 + 90 * filt(noise(1.6), hi=14) * 25) * .22 + osc(np.full(n(1.6), 1315.0)) * .1) * env(1.6, .06, .4), 'Gesekan ban')
add('hypercar', 'braking', mix((eng(2.2, [(0, .8), (1, .12)], [(0, .1), (1, .15)]), 0, .7), (filt(noise(2.2), 1800, 6500) * env(2.2, .15, .9), 0, .22), (osc(ramp(2.2, [(0, 2600), (1, 300)])) * env(2.2, .1, .8), 0, .09)), 'Pengereman regeneratif')
add('hypercar', 'passby', passby(), 'Melintas cepat (doppler)')
add('hypercar', 'suspension_impact', mix((sub(.45, 90, 38), 0, .8), (clank(.8), 0, .35), (hydraulic(.4), .03, .5)), 'Benturan suspensi')
add('hypercar', 'aero_wind_loop', loopable(air(7, 500, 5000, 1) * (.8 + .2 * np.sin(2 * np.pi * .4 * t(7)))[:, None]), 'Angin aerodinamis', loop=True, peak=-12)
# energy core
add('energy_core', 'activation', activation(), 'Aktivasi')
add('energy_core', 'hum_loop', loopable(np.stack([hum(9), hum(9)], 1)), 'Dengung daya', loop=True, peak=-12)
add('energy_core', 'electric_pulses', mix(*[(mix((pulse(.6), 0, .8), (zap(.2), 0, .3)), i * .5, 1) for i in range(6)]), 'Denyut listrik')
add('energy_core', 'charging', charge(3.0), 'Pengisian'); add('energy_core', 'discharge', reverb(mix((zap(.8), 0, 1), (sub(1.0, 100, 30), 0, .8), (click(.06), 0, .6)), 1.4, .25), 'Pelepasan')
add('energy_core', 'stabilization', mix((hum(3.0) * env(3.0, .3, 1.0), 0, 1), (signature(.22, 1.6), .8, .5)), 'Stabil')
u = t(3.0) / 3.0
add('energy_core', 'shutdown', reverb(mix((saw(220 * 2 ** (-u * 2.6), 6) * (1 - u) ** 1.5 * .5, 0, 1), (chime(SIG[2]), 0, .4), (chime(SIG[1]), .3, .4), (chime(SIG[0]), .6, .4), (lock(.7), 2.9, .4)), 1.4, .2), 'Mati: motif terbalik')
# environment
for k in ('research_facility', 'laboratory_machinery', 'ventilation', 'electrical_systems', 'hangar', 'distant_mechanical', 'futuristic_city'):
    add('environment', f'amb_{k}_loop', amb(k), f'Ambience {k}', loop=True, peak=-12)
add('environment', 'ui_interface', mix(*[(beep(), i * .28, 1) for i in range(4)]), 'Antarmuka komputer', peak=-9)
# impacts
for nm, s in (('light', .4), ('medium', 1.0), ('heavy', 2.2)): add('impacts', f'metal_{nm}', impact(s), f'Benturan {nm}', peak=-6 if nm == 'light' else -3)

# ---------- track transformasi mengikuti animasi ----------
EV = json.load(open(f'{ROOT}/source_audio/animation_events_raw.json'))
def category(p):
    if re.search('Energy', p): return 'core'
    if re.search('Wheel|Suspension', p): return 'wheel'
    if re.search('Hand|Finger|Thumb|Head|Neck', p): return 'detail'
    if re.search('Arm|Thigh|Shin|Leg|Hip|Torso|Pelvis|Waist|Shoulder|Knee|Frame|Spine', p): return 'joint'
    return 'panel'
markers = {}
os.makedirs(PREV, exist_ok=True)
for clip, evs in EV.items():
    groups = []
    for e in sorted(evs, key=lambda e: (category(e['part']), e['start'])):
        c = category(e['part']); g = groups[-1] if groups else None
        if g and g['cat'] == c and e['start'] - g['start'] <= 6:
            g['end'] = max(g['end'], e['end']); g['parts'].append(e['part'])
        else: groups.append(dict(cat=c, start=e['start'], end=e['end'], parts=[e['part']]))
    groups.sort(key=lambda g: g['start'])
    total = 468 / 24; layers = []; mk = []
    def mark(frame, typ, sound, parts=()):
        mk.append(dict(frame=int(frame), seconds=round(frame / 24, 3), type=typ, sound=sound, parts=list(parts)))
    first = groups[0]['start']
    layers += [(L['01_activation'], 0, .55), (L['02_internal_startup'], .35, .4), (L['03_pressure_release'], max(0, first / 24 - .25), .45)]
    mark(0, 'energy_activation', '01_activation'); mark(8, 'engine_startup' if 'Car_To' in clip else 'internal_startup', '02_internal_startup')
    for i, g in enumerate(groups):
        s, d = g['start'] / 24, max(.15, (g['end'] - g['start']) / 24); k = len(g['parts']); gain = min(1.0, .35 + .11 * np.log2(1 + k)); p = ((i * 37) % 11 - 5) / 9
        c = g['cat']
        if c == 'wheel': body, typ, snd = wheel(d), 'wheel_relocation', 'wheel'
        elif c == 'joint': body, typ, snd = mix((rotate(d), 0, .8), (hydraulic(min(d, 1.4)), 0, .35), (servo(d, 150, 300), 0, .25)), 'joint_rotation', 'rotate+hydraulic+servo'
        elif c == 'detail': body, typ, snd = servo(d, 360, 720), 'servo_detail', 'servo'
        elif c == 'core': body, typ, snd = pulse(1.0), 'energy_activation', 'core_pulse'
        else: body, typ, snd = mix((click(), 0, .6), (slide(d), 0, .8), (servo(d, 190, 360), 0, .2)), 'panel_opening', 'slide+servo'
        layers.append((pan(body[:n(d + .3)], p), s, gain * (.55 if c == 'detail' else .7)))
        mark(g['start'], typ, snd, g['parts'])
        if c in ('panel', 'joint', 'wheel'):
            layers.append((pan(lock(.5 if c == 'panel' else 1.0), p), min(g['end'] / 24, total - .3), gain * .55))
            mark(min(g['end'], 468), 'armor_locking', 'lock', g['parts'])
    last = max(g['end'] for g in groups if g['cat'] in ('panel', 'joint', 'wheel'))
    end = min(last, 462) / 24
    layers += [(L['11_final_impact'], end, .95), (L['12_complete'], min(end + .25, total - .7), .55)]
    mark(end * 24, 'final_assembly_impact', '11_final_impact'); mark(min(end * 24 + 6, 467), 'transformation_complete', '12_complete')
    bed = hum(total) * env(total, 1.5, 1.0)
    layers.append((bed, 0, .16))
    for q in range(2, 19, 4): layers.append((L['10_core_pulse'], q, .18))
    full = mix(*layers, d=total + 1.8)
    full = np.tanh(full / np.percentile(np.abs(full), 99.7) * .9)   # limiter lunak
    short = 'Robot_To_Car' if 'Robot_To' in clip else 'Car_To_Robot'
    add('transformation', f'SEQ_{short}', full, f'Track penuh sinkron {clip}, frame 0 = awal clip', peak=-2.5)
    markers[clip] = sorted(mk, key=lambda m: m['frame'])
json.dump(dict(fps=24, frames=468, clips=markers), open(f'{ROOT}/unreal/audio_events/transformation_events.json', 'w'), indent=1)

# ---------- preview ----------
def mp3(name, parts):
    seq = []; at = 0
    for k in parts:
        x = L[k][:n(8)]; x = x * env((len(x) + .5) / SR, .005, .05)[:, None] if x.ndim == 2 else x
        if x.ndim == 1: x = np.stack([x, x], 1) * .707
        x = x * 10 ** (-3 / 20) / np.abs(x).max() * (.55 if 'amb_' in k or 'loop' in k else 1)
        seq.append((x, at, 1)); at += len(x) / SR + .6
    if name == 'NEXUS01_SFX_DEMO':
        seq = []; at = 0
        for k in parts:
            x = L[k]; x = x if x.ndim == 2 else np.stack([x, x], 1) * .707
            seq.append((x, at, 1)); at += len(x) / SR + .6
    tmp = f'{PREV}/_t.wav'; sf.write(tmp, mix(*seq), SR, subtype='PCM_24')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-b:a', '256k', f'{PREV}/{name}.mp3'], check=True); os.remove(tmp)
# urutan demo sesuai brief: aktivasi, gerak, langkah, start, akselerasi, transformasi, core, kunci
mp3('NEXUS01_SFX_DEMO', ['activation', 'arm_movement', 'footstep_heavy_01', 'footstep_heavy_02', 'footstep_heavy_03', 'engine_startup', 'acceleration', 'SEQ_Car_To_Robot', 'stabilization', 'mechanical_lock'])
mp3('NEXUS01_preview_robot', ['joint_articulation', 'hydraulic_piston', 'armor_movement', 'head_rotation', 'arm_movement', 'footstep_heavy_01', 'mechanical_lock'])
mp3('NEXUS01_preview_hypercar', ['engine_startup', 'engine_idle_loop', 'rev', 'acceleration', 'passby', 'braking'])
mp3('NEXUS01_preview_energy_core', ['charging', 'electric_pulses', 'discharge', 'stabilization', 'shutdown'])
mp3('NEXUS01_preview_environment', [f'amb_{k}_loop' for k in ('research_facility', 'hangar', 'futuristic_city')])
mp3('NEXUS01_preview_transformation', ['SEQ_Robot_To_Car', 'SEQ_Car_To_Robot'])

doc = f'{ROOT}/documentation'
today = datetime.date.today().isoformat()
with open(f'{doc}/sfx_license_manifest.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Asset Name', 'Original File Name', 'Source URL', 'Creator', 'License Type', 'Commercial Use Permission', 'Attribution Requirement', 'Modification Permission', 'Download Date'])
    for c in CAT: w.writerow([c['name'], os.path.basename(c['file']), 'source_audio/synth_nexus01.py (dibuat dari kode)', 'Disintesis oleh Claude untuk pemilik proyek', 'Karya sintesis asli proyek; tanpa aset pihak ketiga', 'Ya', 'Tidak', 'Ya', 'N/A (tidak diunduh)'])
with open(f'{doc}/sfx_catalog.md', 'w') as f:
    f.write('# Katalog SFX NEXUS-01\n\n| File | Detik | Ch | Loop | Keterangan |\n|---|---|---|---|---|\n')
    for c in CAT: f.write(f"| {c['file']} | {c['seconds']} | {c['channels']} | {'ya' if c['loop'] else '-'} | {c['description']} |\n")
bad = []
for c in CAT:
    x, sr = sf.read(f"{ROOT}/{c['file']}")
    if sr != SR or sf.info(f"{ROOT}/{c['file']}").subtype != 'PCM_24' or np.abs(x).max() > .9 or not np.isfinite(x).all(): bad.append(c['name'])
json.dump(dict(files=len(CAT), failed=bad, format='48 kHz 24-bit PCM WAV', clips={k: len(v) for k, v in markers.items()}), open(f'{doc}/qc_report.json', 'w'), indent=1)
print('FILES', len(CAT), 'BAD', bad, {k: len(v) for k, v in markers.items()})
