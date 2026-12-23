"""Ice sword basic attack: every sound is 10-29 layers, cut from real CC0 recordings (the three sfxmint files will picked + packs listed in SUMBER.md).
Run with Blender's own python (numpy only):  python -I design.py <source folder> <out folder> [swing|hit12|hit34|ice12|ice34|flesh|scale]
Rule: anything tonal comes from recordings; only air (noise), bass and room are synthesised. Synth metal sounded cheap in v1.
bank.json holds "at" for every file = where the contact sits inside it, so play it at (contact - at). "at" never exceeds the time the combo leaves before that contact.
"""
import json, os, struct, subprocess, sys
import numpy as np
SR = 44100; SRC, OUT = sys.argv[1:3]; PART = sys.argv[3] if len(sys.argv) > 3 else ""; os.makedirs(OUT, exist_ok=True); TAU = 2*np.pi
db = lambda v: 10**(v/20)

def load(name):
    b = open(os.path.join(SRC, name), "rb").read(); i = 12
    while i < len(b)-8:
        k, n = b[i:i+4], struct.unpack("<I", b[i+4:i+8])[0]
        if k == b"fmt ": ch, sr, bits = struct.unpack("<HI", b[i+10:i+16])+(struct.unpack("<H", b[i+22:i+24])[0],)
        if k == b"data": d = b[i+8:i+8+n]; break
        i += 8+n+(n & 1)
    assert (sr, bits) == (SR, 16); return np.frombuffer(d[:len(d)//(2*ch)*2*ch], "<i2").reshape(-1, ch)/32768.
def save(name, x):
    x = np.clip(x, -1, 1); d = np.round(x*32767+np.random.default_rng(1).uniform(-.5, .5, x.shape)).clip(-32768, 32767).astype("<i2").tobytes()
    open(os.path.join(OUT, name+".wav"), "wb").write(b"RIFF"+struct.pack("<I", 36+len(d))+b"WAVEfmt "+struct.pack("<IHHIIHH", 16, 1, 2, SR, SR*4, 4, 16)+b"data"+struct.pack("<I", len(d))+d)

# ---------- tools
def biquad(x, kind, f, q=.707, g=0):
    A = 10**(g/40); w = TAU*f/SR; c, a = np.cos(w), np.sin(w)/(2*q); s = 2*np.sqrt(A)*a
    B = dict(lp=((1-c)/2, 1-c, (1-c)/2, 1+a, -2*c, 1-a), hp=((1+c)/2, -1-c, (1+c)/2, 1+a, -2*c, 1-a), pk=(1+a*A, -2*c, 1-a*A, 1+a/A, -2*c, 1-a/A),
        ls=(A*((A+1)-(A-1)*c+s), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-s), (A+1)+(A-1)*c+s, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-s),
        hs=(A*((A+1)+(A-1)*c+s), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-s), (A+1)-(A-1)*c+s, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-s))[kind]
    b0, b1, b2, a0, a1, a2 = B; b0, b1, b2, a1, a2 = b0/a0, b1/a0, b2/a0, a1/a0, a2/a0
    out = np.empty_like(x)
    for ch in range(x.shape[1]):
        z1 = z2 = 0.; y = out[:, ch]
        for i, v in enumerate(x[:, ch].tolist()): o = b0*v+z1; z1 = b1*v-a1*o+z2; z2 = b2*v-a2*o; y[i] = o
    return out
def eq(x, *bands):
    for b in bands: x = biquad(x, *b)
    return x
def pitch(x, r):                                         # 4x oversampled resample: r > 1 = higher and shorter
    n = len(x); X = np.fft.rfft(x, axis=0); u = np.fft.irfft(np.pad(X, ((0, 4*n//2+1-len(X)), (0, 0))), 4*n, axis=0)*4
    t = np.arange(int(n/r))*r*4; t = t[t < 4*n-1]; i = t.astype(int); f = (t-i)[:, None]; return u[i]*(1-f)+u[i+1]*f
def cut(x, a, b, fi=.002, fo=.03):
    y = x[int(a*SR):int(b*SR)].copy(); i, o = max(1, int(fi*SR)), max(1, int(fo*SR)); y[:i] *= np.linspace(0, 1, i)[:, None]; y[-o:] *= (np.cos(np.linspace(0, np.pi, o))*.5+.5)[:, None]; return y
norm = lambda x: x/np.abs(x).max()
def peak_at(x):                                          # centre of the loudest 6 ms
    e = np.convolve((x**2).sum(1), np.ones(int(.006*SR)), "same"); return int(e.argmax())
def onset(x): e = np.convolve((x**2).sum(1), np.ones(132)/132, "same"); return int(np.argmax(e > e.max()*.02))
def mixdown(dur, *layers):
    """layers from L(): (sound, gain dB, time, "peak"|"on", pan -1..1). peak = loudest moment lands on time, on = its start does"""
    y = np.zeros((int(dur*SR), 2)); global COUNT; COUNT = len(layers)
    for x, g, t, how, pan in layers:
        a = int(t*SR)-(peak_at(x) if how == "peak" else onset(x)); s = max(0, -a); a = max(0, a); n = min(len(x)-s, len(y)-a)
        if n > 0: z = x[s:s+n].copy(); q = min(n, 44); z[:q] *= np.linspace(0, 1, q)[:, None] if s else 1; y[a:a+n] += z*db(g)*np.array((min(1, 1-pan), min(1, 1+pan)))
    return y
def sat(x, drive): return np.tanh(x*db(drive))/np.tanh(db(drive))
def punch(x, amt, fast=.0008, slow=.022):                # transient shaper: lifts the attack over the slow envelope
    e = np.abs(x).max(1); f = s = 0.; g = np.empty(len(e)); af, as_, rl = np.exp(-1/(fast*SR)), np.exp(-1/(slow*SR)), np.exp(-1/(.06*SR))
    for i, v in enumerate(e.tolist()): f = v+(f-v)*(af if v > f else rl); s = v+(s-v)*(as_ if v > s else rl); g[i] = f/(s+1e-5)
    return x*(np.clip(g, 1, 4)**amt)[:, None]
def limit(x, ceil=.89, look=.0015, rel=.05):
    e = np.abs(x).max(1); n = int(look*SR); need = np.minimum(1, ceil/np.maximum(e, 1e-9)); m = need.copy()
    for k in range(1, n): m[:-k] = np.minimum(m[:-k], need[k:])
    g = 1.; r = np.exp(-1/(rel*SR)); o = np.empty(len(m))
    for i, v in enumerate(m.tolist()): g = v if v < g else 1+(g-1)*r if 1+(g-1)*r < v else v; o[i] = g
    o = np.convolve(np.pad(o, n//2, "edge"), np.ones(n//2*2+1)/(n//2*2+1), "same")[n//2:-(n//2)]; return np.clip(x*o[:, None], -ceil, ceil)

# ---------- the three things that are made, not sampled
def air(dur, at, f0, f1, f2, rise, fall, width, seed, flutter=.25):
    """wind of a blade: filtered noise whose pitch climbs to f1 as the blade passes (at) and drops behind it"""
    r = np.random.default_rng(seed); n = int(dur*SR); W, H = 1024, 128; win = np.hanning(W); y = np.zeros((n+W, 2)); fr = np.maximum(np.fft.rfftfreq(W, 1/SR), 20)
    src = r.standard_normal((n+W, 2)); src[:, 1] = src[:, 0]*.8+src[:, 1]*.6; fl = np.interp(np.arange(0, n, H)/SR, np.arange(0, dur+.02, .014), r.uniform(1-flutter, 1+flutter, len(np.arange(0, dur+.02, .014))))
    for k, i in enumerate(range(0, n, H)):
        t = i/SR-at; u = np.exp(-(-t/rise)**1.6*2.5) if t < 0 else np.exp(-(t/fall)**.9*2.5); fc = f1*(f0/f1)**(1-u) if t < 0 else f1*(f2/f1)**(1-u)
        o = np.log2(fr/fc); g = np.exp(-(o/np.where(o < 0, width*.8, width))**2)/np.sqrt(fc); y[i:i+W] += np.fft.irfft(np.fft.rfft(src[i:i+W]*win[:, None], axis=0)*g[:, None], W, axis=0)*win[:, None]*u*fl[k]
    return norm(y[W//2:W//2+n])
def thump(f0, f1, drop, decay, dur=.6):                  # bass punch; the saturation adds harmonics so phone speakers still show it
    t = np.arange(int(dur*SR))/SR; ph = TAU*np.cumsum(f1+(f0-f1)*np.exp(-t/drop))/SR; e = np.minimum(1, t/.0015)*np.exp(-t/decay)
    e[-2000:] *= np.linspace(1, 0, 2000); return norm(sat(np.repeat((np.sin(ph)*e)[:, None], 2, 1), 5))
def boom(f0, f1, drop, hold, decay, grit, dur):         # the weight under a hit: falls in pitch, holds, then lets go; grit = harmonics that small speakers can show
    t = np.arange(int(dur*SR))/SR; f = f1+(f0-f1)*np.exp(-t/drop); ph = TAU*np.cumsum(f)/SR; e = np.minimum(1, t/.004)*np.where(t < hold, 1, np.exp(-np.maximum(t-hold, 0)/decay)); e[-3000:] *= np.linspace(1, 0, 3000)**2
    lo = np.sin(ph)*e; hi = np.tanh((np.sin(ph)+.35*np.sin(2*ph+.4))*e*grit)*e; hi = eq(np.repeat(hi[:, None], 2, 1), ("hp", 95), ("lp", 420)); return norm(np.repeat(lo[:, None], 2, 1)+hi*1.15)
def clean(f0, f1, drop, hold, decay, dur, h2, hd=.075):           # one pure bass note for the thrust: nothing distorts it; h2 = a short octave on top so small speakers show the hit, gone before the tail
    t = np.arange(int(dur*SR))/SR; ph = TAU*np.cumsum(f1+(f0-f1)*np.exp(-t/drop))/SR; e = np.sin(np.minimum(1, t/.004)*np.pi/2)**2*np.where(t < hold, 1, np.exp(-(np.maximum(t-hold, 0)/decay)**1.15)); e[-6000:] *= np.cos(np.linspace(0, np.pi/2, 6000))**2
    return norm(np.repeat((e*(np.sin(ph)+h2*np.exp(-t/hd)*np.sin(2*ph)+h2*.45*np.exp(-t/hd*1.7)*np.sin(3*ph)))[:, None], 2, 1))
def room(x, t60, wet, tail, seed=5, lo=350, pre=.012):   # cold stone/ice hall: bright start, highs die first, no mud
    r = np.random.default_rng(seed); n = int(tail*SR); t = np.arange(n)/SR; h = np.zeros((n, 2))
    for f, k in ((900, 1.), (2800, .8), (7500, .45)): h += biquad(r.standard_normal((n, 2)), "pk", f, .7, 12)*np.exp(-6.9*t/(t60*k))[:, None]*.4
    h[:int(.004*SR)] *= np.linspace(0, 1, int(.004*SR))[:, None]; h = np.pad(h, ((int(pre*SR), 0), (0, 0))); m = len(x)+len(h); L = 1 << (m-1).bit_length()
    w = np.fft.irfft(np.fft.rfft(x.mean(1)[:, None], L, axis=0)*np.fft.rfft(h, L, axis=0), L, axis=0)[:m]; w = eq(w, ("hp", lo), ("lp", 9500)); w *= np.abs(x).max()/np.abs(w).max()*db(wet)
    y = np.pad(x, ((0, m-len(x)), (0, 0)))+w; return y
def finish(x, dur, level, drive=2., ceil=.89):                     # level = loudness of the loudest 50 ms, so every file sits equally loud
    x = x[:int(dur*SR)].copy(); o = int(.35*dur*SR); x[-o:] *= (np.cos(np.linspace(0, np.pi, o))*.5+.5)[:, None]; x = sat(norm(x), drive)
    e = np.sqrt(np.convolve((eq(x, ("hp", 90), ("hs", 1700, .7, 4))**2).mean(1), np.ones(2205)/2205, "same").max()); return limit(x*db(level)/e, ceil)

# ---------- recordings
RAW = {}; USED = set()
def L(name, rate, gain, t, *bands, how="peak", pan=0., a=0., b=None, wide=0., rev=False):
    """one layer: recording [a..b] s, resampled by rate, eq bands, loudest moment (or start) at t"""
    if name not in RAW: RAW[name] = load(name+".wav"); USED.add(name)
    x = RAW[name]; x = cut(x, a, b if b else len(x)/SR, .0008 if a else .0002, .03)
    if rev: x = x[::-1].copy()
    x = pitch(x, rate); x = eq(x, *bands) if bands else x
    if wide: d = int(wide*SR); m = x.copy(); m[d:, 1] = x[:-d, 1]; x = m
    return (norm(x), gain, t, how, pan)
def M(x, gain, t, how="peak", pan=0.): return (x, gain, t, how, pan)
SW, FL, IC = "sfxmint-impact-sword-17", "sfxmint-flesh-hit-04", "sfxmint-ice-crack-02"
HP, LP = lambda f: ("hp", f), lambda f: ("lp", f)
BANK = {}
LEAN = (("hp", 55), ("ls", 120, .7, -2))                  # a swing is air, not a boom: the bass belongs to the hit
def out(name, x, dur, level, drive=2., at=.03):           # at = the moment of contact inside the file: play it at (contact - at)
    x = eq(x, *LEAN) if name[:5] in ("swing", "recov") else x; y = finish(x, dur, level, drive, .7 if name[:5] == "scale" else .89); save(name, y); BANK[name] = dict(at=at, peak=round(peak_at(y)/SR, 4), dur=round(len(y)/SR, 3), layers=COUNT)

# ---------- swings, cut to the v2 motion (IceCombo/keys.py). Times are measured on the tip of the blade and the soles, relative to contact C:
#            falling cut  -.09 .. +.07 fastest -.008, stomp -.004          rising cut  -.12 .. +.10 fastest +.009, step -.06
#            leap  push-off -.31, slow whirl -.28 .. -.08, whip -.08 .. +.10 fastest +.016, both feet land -.009
#            thrust  blade levelled -.28, still beat -.20 .. -.09, dash -.08 .. +.03 fastest -.027, stomp +.117 (after the hit-stop)
def step(t, g, r=1., gr=1., pan=0.):                      # sole on frozen ground: dull body, grit, a thin creak of ice
    return (L("sfx100__slam_07", .85*r, g, t, LP(900), pan=pan), L("sfx100v2__sfx100v2_wood_hit_02", .5*r, g-3, t, LP(600), pan=pan), L("rpg80__stones_04", .9*gr, g-9, t+.008, HP(500), pan=pan), L(IC, 1.5*gr, g-13, t+.012, HP(1200), how="on", a=.19, b=.42, pan=pan))
def cloth(t, g, r=1., pan=0., heavy=False): return L("rpgpack__cloth-heavy" if heavy else "rpgpack__cloth", r, g, t, HP(120), pan=pan)
def swings():
    C = .24
    x = mixdown(.85, cloth(C-.13, -17, 1.25, .3), L(SW, 1.05, -2, C-.008, HP(180), ("pk", 4600, 1.2, -4), b=.42), L("swishes__swish-9", .86, -3, C-.010), L("swishes__swish-9", .55, -8, C-.004), L("rpgpack__swing", .82, -5, C-.008), L("rpgpack__swing", 1.4, -13, C+.004, pan=-.35),
                M(air(.7, C-.008, 700, 1950, 260, .080, .100, .9, 11), -5, C-.008), M(air(.7, C-.004, 210, 380, 90, .085, .13, .7, 21, .1), -8, C-.004), L("sword20__sword.4", .80, -14, C, ("pk", 7000, .8, -4), wide=.007), L("rpg80__blade_03", .88, -17, C-.03, pan=.35), *step(C-.002, -9),
                L("icespells__ice", 1.15, -23, C+.07, HP(1800), wide=.011), L(IC, 1.35, -23, C+.06, HP(1500), how="on", a=.19, b=.62, wide=.013), L("rpg80__item_gem_04", 1.2, -27, C+.10, HP(2000), how="on", pan=-.4))
    out("swing_down", room(x, .5, -20, .4), .8, -13, at=C)
    x = mixdown(.85, cloth(C-.11, -15, 1.1, -.3), *step(C-.062, -12, 1.15, 1.1, -.2), L(SW, 1.16, -2, C+.006, HP(200), ("pk", 4600, 1.2, -4), b=.42), L("swishes__swish-7", .90, -3, C+.004), L("swishes__swish-7", .56, -9, C-.01), L("rpgpack__swing2", .80, -5, C+.006), L("rpgpack__swing2", 1.45, -12, C+.022, pan=.4),
                M(air(.7, C+.009, 260, 2100, 1150, .115, .105, .9, 12), -5, C+.009), M(air(.7, C, 95, 350, 190, .12, .11, .7, 22, .1), -9, C), L("sword20__sword.3", .88, -13, C+.012, ("pk", 7000, .8, -4), wide=.007), L("rpg80__blade_03", 1.0, -17, C-.01, pan=-.35),
                L("icespells__ice", 1.25, -22, C+.09, HP(1800), wide=.011), L(IC, 1.5, -23, C+.08, HP(1500), how="on", a=.19, b=.62, wide=.013), L("rpg80__item_gem_02", 1.3, -25, C+.11, HP(2000), how="on", pan=.4))
    out("swing_up", room(x, .5, -20, .4), .8, -13, at=C)
    C = .40
    x = mixdown(1.35, *step(C-.31, -9, 1.0, .9), cloth(C-.29, -8, .85, heavy=True), cloth(C-.17, -10, .9, -.45), cloth(C-.08, -11, 1.15, .45), L("swishes__swish-3", .50, -12, C-.19, pan=-.4), M(air(1.2, C-.17, 200, 520, 420, .13, .16, .8, 33, .35), -13, C-.17),
                L(SW, .86, -2, C+.012, HP(150), ("pk", 3800, 1.2, -4), b=.5), L("swishes__swish-9", .60, -3, C+.010), L("swishes__swish-5", .85, -8, C-.03, pan=-.4), L("swishes__swish-7", .48, -7, C+.03), L("rpgpack__swing", .58, -4, C+.012), L("rpgpack__swing", 1.0, -11, C+.05, pan=.5),
                M(air(1.2, C+.016, 300, 1650, 300, .095, .15, 1., 31), -4, C+.016), M(air(1.2, C+.014, 85, 280, 70, .10, .19, .7, 32, .1), -6, C+.014), L("sword20__sword.10", .75, -14, C+.03, ("pk", 6000, .8, -3), wide=.009), L("sword20__sword.7", .9, -20, C-.17, pan=-.5),
                *step(C-.009, -4, .8, .85, -.15), L("sfx100__slam_06", .80, -7, C-.004, LP(1100)), L("sfx100v2__sfx100v2_hit_02", .52, -9, C-.004, LP(1400)), cloth(C+.05, -13, .8, .2, True),
                L("icespells__ice", .85, -19, C+.12, HP(1200), wide=.013), L("oga__freeze", 1.3, -22, C+.18, HP(700), wide=.011), L(IC, 1.15, -21, C+.10, HP(1200), how="on", a=.19, b=.84, wide=.015))
    out("swing_spin", room(x, .8, -18, .6), 1.4, -12, at=C)
    x = mixdown(1.3, cloth(C-.33, -15, 1.1, -.3), L("swishes__swish-1", 1.15, -13, C-.28, pan=.35), L("rpgpack__sword-unsheathe2", 1.0, -17, C-.27, HP(900), pan=.3, wide=.006), L("icespells__ice", 1.6, -15, C-.10, HP(1500), rev=True, a=.15, wide=.01),
                L(SW, 1.25, -3, C-.026, HP(220), b=.42), L(SW, .74, -6, C-.015, HP(120), LP(3500), b=.45), L("swishes__swish-1", .80, -2, C-.024), L("swishes__swish-3", .56, -7, C-.012), L("rpgpack__swing2", .68, -5, C-.02),
                M(air(1., C-.027, 900, 3000, 650, .050, .15, .8, 41), -6, C-.027), M(air(1., C, 60, 210, 65, .075, .24, .6, 43, .1), -3, C), L("rpgpack__sword-unsheathe2", .80, -11, C-.01, ("pk", 7500, .8, -4), wide=.008), L("sword20__sword.8", .78, -15, C-.005, wide=.011), cloth(C+.03, -11, .8, heavy=True),
                *step(C+.117, -6, .85, .9, .15), L(IC, 1.4, -21, C+.08, HP(1500), how="on", a=.19, b=.7, wide=.013), L("rpg80__item_gem_04", 1.0, -25, C+.12, HP(2000), how="on", pan=-.4))
    out("swing_thrust", room(x, .9, -17, .6), 1.35, -11.5, at=C)
    C = .33                                                    # recovery: one turn of the wrist (fastest at 2.50 s in the clip), two soft steps
    x = mixdown(.9, cloth(C-.24, -9, .95), L("swishes__swish-5", .62, -4, C), M(air(.8, C, 220, 620, 260, .20, .17, .9, 51), -4, C), L("sword20__sword.7", 1.05, -13, C+.02, HP(1500), wide=.007), *step(C-.104, -9, 1.25, 1.2, .2), *step(C-.033, -11, 1.35, 1.25, -.2), L("rpg80__item_gem_04", 1.1, -20, C+.16, HP(2200), how="on", pan=.3))
    out("recover", room(x, .5, -20, .4), .85, -21, at=C)

T = .03
# ---------- kind to the ear. The ear is most sensitive at 2-5 kHz: a crack may flash there, it may not stab, and nothing may whistle
def ear(x):                                              # loudness of the whole hit (first 0.35 s) the way the ear weighs it
    m = np.pad(x.mean(1), (0, SR))[:int((T+.35)*SR)]; f = np.maximum(np.fft.rfftfreq(len(m), 1/SR), 1); K = 1/np.sqrt(1+(38/f)**4)*db(4/(1+(1500/f)**2)); return np.sqrt((np.fft.irfft(np.fft.rfft(m)*K, len(m))**2).mean()*(T+.35)/.35)
def unwhistle(x, over=6., rounds=9):                     # finds single notes that stick out of their surroundings at 2-9 kHz and presses only those back
    W = 8192; a = int((T+.02)*SR); w = np.hanning(W)
    for _ in range(rounds):
        s = 20*np.log10(sum(np.abs(np.fft.rfft(np.pad(x.mean(1), (0, 4*W))[k:k+W]*w)) for k in (a, a+W//2, a+W))+1e-9); f = np.fft.rfftfreq(W, 1/SR); q = np.where((f > 1900) & (f < 9200))[0]
        c = np.concatenate(([0], np.cumsum(s))); lo, hi = (q*.85).astype(int), (q*1.18).astype(int); d = s[q]-(c[hi]-c[lo])/(hi-lo); j = int(d.argmax())
        if d[j] < over+3: break
        x = biquad(x, "pk", f[q[j]], 14, -min(d[j]-over, 14))
    return x
def tame(x, f, ceil, ref):                               # everything above f may never be louder than ceil dB next to the whole hit; below that nothing happens, so the detail stays
    h = biquad(x, "hp", f, .6); e = np.sqrt(np.convolve((h**2).mean(1), np.ones(220)/220, "same")); need = np.minimum(1, ref*db(ceil)/np.maximum(e, 1e-9)); n = 176; m = need.copy()
    for k in range(1, n, 4): m[:-k] = np.minimum(m[:-k], need[k:])
    g = 1.; r = np.exp(-1/(.035*SR)); o = np.empty(len(m))
    for i, v in enumerate(m.tolist()): g = v if v < g else min(v, 1+(g-1)*r); o[i] = g
    o = np.convolve(np.pad(o, 44, "edge"), np.ones(89)/89, "same")[44:-44]; return x-h*(1-o)[:, None]
def weight(x, bm, gain, knock, ice, at=.042, duck=-3.5):
    """the bass gets its own bus: crack first, then everything else steps back for ~0.1 s while the boom comes in, and returns so the ice detail stays"""
    x = eq(norm(x), ("hs", 1500, .6, ice)); tail = np.clip((np.arange(len(x))/SR-.16)/.12, 0, 1)[:, None]; x = x*db(3*tail)        # ice: lifted so the bass cannot bury it, its falling pieces a bit more
    b = norm(boom(*bm)); n = max(len(x), len(b)+int(at*SR)); t = np.arange(n)/SR; g = db(duck*np.clip((t-at)/.012, 0, 1)*np.clip(1-(t-at-.07)/.10, 0, 1))
    y = np.pad(x, ((0, n-len(x)), (0, 0)))*g[:, None]; a = int(at*SR); y[a:a+len(b)] += b*db(gain)
    k = eq(norm(thump(210, 88, .016, .050, .3)), ("hp", 60)); a = int((at-.008)*SR); y[a:a+len(k)] += k*db(knock); return y    # knock = 90-200 Hz, the part a laptop can play
def seal(name, x, dur, level):                           # same loudness rule as out(), but without its saturation
    x = x[:int(dur*SR)].copy(); o = int(.35*dur*SR); x[-o:] *= (np.cos(np.linspace(0, np.pi, o))*.5+.5)[:, None]; e = np.sqrt(np.convolve((eq(x, ("hp", 90), ("hs", 1700, .7, 4))**2).mean(1), np.ones(2205)/2205, "same").max())
    y = limit(x*db(level)/e, .89, .003, .2); save(name, y); BANK[name] = dict(at=T, peak=round(peak_at(y)/SR, 4), dur=round(len(y)/SR, 3), layers=COUNT+2)
# ---------- hits 1-3 are v3, bit for bit: will likes them because they sound real. Do not touch
def hit(r, sub, crack, crack2, ring, rr, body, shard, sr, side, bm, bg):
    return punch(mixdown(1.0, L("sfx100v2__sfx100v2_metal_hit_02", .8*r, -9, T, HP(1500)), L("sfx100v2__sfx100v2_hit_03", .7*r, -8, T), L(FL, .88*r, 0, T, HP(60), a=.185, b=.42), L(FL, 1.3*r, -9, T, HP(400), a=.185, b=.40), L("sfx100v2__sfx100v2_hit_02", .75*r, -3, T+.003), L(body, .95*r, -2, T+.004), L("sfx100__slam_06", 1.1*r, -6, T+.006, LP(1500)), L("sfx100v2__sfx100v2_wood_hit_02", .62*r, -5, T+.004),
        M(thump(*sub), -4, T+.010), M(boom(*bm), bg, T+.018, how="on"), L("sfx100v2__sfx100v2_wood_hit_01", .55*r, -6, T+.008), L(crack, .82*r, -5, T+.002, HP(250), wide=.004), L(crack2, 1.0*r, -10, T+.022, HP(500), how="on", pan=side), L(IC, .85*r, -5, T, HP(200), a=.092, b=.2),
        L(ring, rr, -15, T+.004, HP(900), ("pk", 8000, .7, -5), wide=.009), L(SW, 1.15*r, -11, T-.004, HP(800), a=.04, b=.2, pan=-side*.6), L(shard, .95*sr, -14, T+.075, HP(900), how="on", wide=.013), L(IC, 1.05*sr, -14, T+.06, HP(900), how="on", a=.19, b=.84, wide=.017),
        L("icespells__coldsnap", .85*sr, -21, T+.03, HP(1200), how="on", pan=-side, b=1.1), L(FL, .9*r, -17, T+.07, HP(300), a=.285, b=.5)), .30)
HITS = ((1., (170, 62, .020, .038, .22), "iceshat__LedasLuzta33", "sfx100__glass_04", "clash__sword_clash.1", .68, "sfx100__slam_04", "rpg80__stones_03", 1., .45, (120, 52, .035, .030, .075, 2.5, .45), -7), (1.07, (185, 68, .018, .036, .2), "iceshat__LedasLuzta", "sfx100__glass_05", "clash__sword_clash.8", .74, "sfx100v2__sfx100v2_hit_01", "sfx100v2__sfx100v2_stones_01", 1.15, -.45, (126, 55, .035, .035, .080, 2.8, .45), -6.5), (.93, (160, 57, .021, .041, .22), "iceshat__LedasLuzta5", "sfx100v2__sfx100v2_glass_03", "clash__sword_clash.9", .62, "sfx100__slam_06", "sfx100v2__sfx100v2_stones_03", .88, .45, (118, 47, .045, .050, .120, 3.2, .6), -4.5))
HEFT = (((112, 48, .050, .060, .125, 3.4, .75), -.5, -4, 7), ((120, 51, .048, .060, .120, 3.4, .75), -.5, -4, 7), ((112, 43, .060, .085, .170, 3.8, 1.), 1, -3, 8))   # grows through the combo
def hits(i): out("hit_%d" % (i+1), weight(room(hit(*HITS[i]), .75, -17, .7), *HEFT[i]), 1.3, -7, 2.5)
def thrust():                                            # the thrust: the same recipe as hits 1-3, only heavier. Point goes in (stab + chop), the body takes it (slams), one bass that falls and is gone in 0.3 s. No gong, no thunder, no long note
    r = .86; x = punch(mixdown(1.6, L("sfx100v2__sfx100v2_metal_hit_02", .8*r, -10, T, HP(1500)), L("sfx100v2__sfx100v2_hit_03", .7*r, -7, T), L(FL, .80, 0, T, HP(75), a=.185, b=.45), L(FL, 1.15, -6, T, HP(400), a=.185, b=.42), L(FL, 1.0, -7, T+.045, HP(250), a=.185, b=.45, pan=.2),
        L("sfx100v2__sfx100v2_hit_02", .66, -3, T+.003), L("sfx100__slam_06", .84, -2, T+.004, HP(70)), L("sfx100__slam_02", .82, -5, T+.006, HP(80)), L("sfx100__slam_01", .95, -7, T+.002, HP(80)), L("sfx100v2__sfx100v2_wood_hit_02", .56, -5, T+.004, HP(70)), L("sfx100v2__sfx100v2_wood_hit_01", .55, -6, T+.008, HP(70)),
        L("iceshat__LedasLuzta33", .80, -4, T+.002, HP(220), wide=.005), L("iceshat__LedasLuzta", .9, -8, T+.020, HP(300), pan=-.4), L(IC, .80, -4, T, HP(200), a=.092, b=.2), L("clash__sword_clash.9", .60, -14, T+.004, HP(900), ("pk", 8000, .7, -5), wide=.009), L(SW, 1.1, -9, T-.006, HP(700), a=.04, b=.24), L("rpgpack__sword-unsheathe2", .9, -15, T+.03, HP(900), wide=.007),
        L("rpgpack__cloth-heavy", .9, -10, T+.02, HP(120)), L(FL, .9*r, -15, T+.09, HP(300), a=.285, b=.5)), .30)
    x = eq(room(x, 1.0, -15, .9), ("hs", 1500, .6, 8)); k = ear(x); x = norm(tame(tame(x, 5200, -2., k), 2100, .5, k)); t = np.arange(len(x))/SR; x = x*db(-3*np.clip((t-.046)/.012, 0, 1)*np.clip(1-(t-.12)/.10, 0, 1))[:, None]
    y = np.zeros((int(1.8*SR), 2)); n = min(len(x), len(y)); y[:n] = x[:n]
    for b, g, at in ((clean(210, 90, .020, .025, .045, .35, .4, .03), 3., T+.002), (clean(118, 52, .050, .09, .23, 1.15, 1.1, .10), 4., T+.016)): a = int(at*SR); y[a:a+len(b)] += b*db(g)
    global COUNT; COUNT = 19; seal("hit_heavy", y, 1.8, -4.)
# ---------- ice as its own layer behind the hit: real breaking ice close to its natural pitch. It starts 15-20 ms after the contact, so the crack of the hit stays what it was and nothing gets sharper
def frost(x): x = unwhistle(eq(x, ("hp", 180), ("hs", 9000, .7, -4))); return x
def ice(i):                                              # split -> crumble -> pieces landing one by one on the ground
    r, a, b, c, side = ((1., "33", "4", "rpg80__stones_03", .4), (1.08, "", "5", "sfx100v2__sfx100v2_stones_01", -.4), (.92, "33", "4", "sfx100v2__sfx100v2_stones_03", .4))[i]
    x = mixdown(1.6, L("iceshat__LedasLuzta"+a, .95*r, 0, T+.024, HP(200), wide=.005), L("iceshat__LedasLuzta33", .70*r, -2, T+.036, ("pk", 800, .8, 4), LP(4500), pan=-side*.5), L("iceshat__LedasLuzta"+b, 1.0*r, -4, T+.030, how="on", pan=side), L("rpg80__stones_04", .75*r, -6, T+.045, ("pk", 700, .8, 4), pan=-side),
        L("rpg80__stones_01", .85*r, -6, T+.10, how="on", pan=side*.6), L(c, .95*r, -8, T+.16, how="on", wide=.013), L(IC, .95*r, -8, T+.09, HP(500), how="on", a=.19, b=.84, wide=.015), L("sfx100v2__sfx100v2_stones_02", 1.05*r, -11, T+.30, how="on", pan=-side), L("sfx100__glass_03", .8*r, -13, T+.24, HP(400), how="on", pan=side), L("sfx100__glass_04", 1.1*r, -17, T+.38, HP(600), how="on", pan=-side*.7))
    out("ice_%d" % (i+1), frost(room(x, .8, -17, .7)), 1.5, ICE_DB, 1.5)
def ice_heavy():                                         # the spear runs through: a deep split, a long crumble, big blocks first, small ones last
    x = mixdown(2.4, L("iceshat__LedasLuzta33", .72, 0, T+.026, HP(150), wide=.006), L("iceshat__LedasLuzta33", .55, -1, T+.044, ("pk", 600, .8, 4), LP(3500), pan=-.3), L("iceshat__LedasLuzta", .85, -3, T+.060, pan=.4), L("iceshat__LedasLuzta4", .80, -2, T+.040, how="on", pan=-.4), L("iceshat__LedasLuzta5", .85, -4, T+.13, how="on", pan=.45), L("rpg80__stones_04", .6, -5, T+.055, ("pk", 600, .8, 4)),
        L("rpg80__stones_02", .75, -4, T+.12, how="on", pan=.3), L("rpg80__stones_01", .7, -5, T+.24, how="on", pan=-.4), L("rpg80__stones_03", .85, -7, T+.34, how="on", wide=.013), L(IC, .80, -7, T+.10, HP(400), how="on", a=.19, b=.84, wide=.017), L("sfx100v2__sfx100v2_stones_03", .9, -10, T+.62, how="on", pan=.5), L("sfx100v2__sfx100v2_stones_02", 1.0, -13, T+.84, how="on", pan=-.5), L("sfx100__glass_03", .7, -11, T+.30, HP(400), how="on", pan=-.3), L("sfx100__glass_05", 1.0, -17, T+.55, HP(600), how="on", pan=.4))
    out("ice_heavy", frost(room(x, 1.3, -14, 1.2)), 2.4, ICE_DB+2, 1.5)
ICE_DB = -14.

def step_back(x, at=.042, duck=-3.):                       # the material gives way for the same 0.1 s as the ice, so the bass still reads
    t = np.arange(len(x))/SR; return norm(x)*db(duck*np.clip((t-at)/.012, 0, 1)*np.clip(1-(t-at-.07)/.10, 0, 1))[:, None]
HARD = (("ls", 420, .7, -9), ("pk", 2700, .6, 5), ("hs", 8500, .7, -4))          # plate has no belly: it lies on top of a hit that already has one
def shell(x, mid, lift=0.): x = unwhistle(eq(x, *HARD, ("pk", 3000, .7, lift)), 5., 14); r = ear(x); return tame(tame(x, 5200, -5, r), 2100, mid, r)
# monster flesh, on top of the hit: the edge goes in (wet impact) -> gristle and bone give (+10 ms) -> skin tears along the blade (+45 ms) -> the wound opens (+90 ms) -> blood lands (+0.2 s). Real meat and wet impacts, near their own pitch
C1, C2 = "splat__crack11", "splat__crack12"
def flesh(i):
    r, bite, bone, tear, wet, side = ((1., "wetimp__02", (C2, 4.44, 4.88), (C1, 5.18, 5.77), "wetimp__05", .35), (1.07, "wetimp__06", (C1, 1.82, 2.46), (C1, 3.37, 3.67), "wetimp__07", -.35), (.92, "wetimp__01", (C1, 4.69, 5.13), (C2, 1.56, 2.11), "wetimp__05", .35))[i]
    x = mixdown(1.2, L(bite, r, (-5, 0, 0)[i], T+.003, HP(130)), L(FL, 1.0*r, -3, T, HP(130), a=.185, b=.45), L(bone[0], .95*r, -2, T+.012, HP(130), a=bone[1], b=bone[2], pan=-side*.4), L("rpgpack__bite-small3", .95*r, -5, T+.022, HP(300), pan=side*.4), L(tear[0], .95*r, -4, T+.045, HP(250), how="on", a=tear[1], b=tear[2], wide=.006), L("rpgpack__bite-small", .85*r, -7, T+.075, HP(300), pan=-side),
        L(wet, .95*r, -4, T+.095, HP(180), pan=side*.5), L("squish__s_01", .9*r, -9, T+.13, HP(300), how="on", pan=-side*.6), L("rpgpack__cloth-heavy", 1.1*r, -9, T+.015, HP(150)), L(C2, 1.0*r, -13, T+.20, HP(600), how="on", a=2.19, b=2.50, wide=.012), L(C1, 1.0*r, -14, T+.30, HP(600), how="on", a=6.74, b=6.93, pan=side), L("squish__s_06", 1.15*r, -16, T+.36, HP(600), how="on", pan=-side))
    bleed("flesh_%d" % (i+1), room(x, .35, -24, .3), .85, FLESH_DB)
def stab():                                              # the thrust: punches in, grinds past bone, slides through, then a slow wet drip
    x = mixdown(1.8, L("wetimp__03", .9, 0, T+.003, HP(120)), L("wetimp__01", .85, -2, T+.006, HP(130), pan=.2), L(FL, .85, -2, T, HP(120), a=.185, b=.45), L(C2, .85, -1, T+.012, HP(130), a=4.44, b=4.88), L(C1, .9, -4, T+.040, HP(150), a=1.82, b=2.46, pan=-.3), L("rpgpack__bite-small3", .8, -5, T+.030, HP(250), pan=.3), L(C1, .85, -3, T+.070, HP(200), how="on", a=5.79, b=6.42, wide=.007), L("rpgpack__bite-small", .7, -7, T+.11, HP(250), pan=-.4),
        L("wetimp__05", .8, -4, T+.15, HP(150), pan=.3), L("wetimp__06", .8, -8, T+.24, HP(200), how="on", pan=-.3), L("rpgpack__cloth-heavy", .9, -8, T+.02, HP(130)), L("squish__s_06", .8, -10, T+.26, HP(300), how="on", pan=.4), L(C2, .95, -12, T+.34, HP(500), how="on", a=6.06, b=6.44, wide=.013), L(C2, .9, -14, T+.55, HP(500), how="on", a=2.19, b=2.50, pan=-.5), L("squish__s_01", .75, -15, T+.75, HP(400), how="on", pan=.5))
    bleed("flesh_heavy", room(x, .6, -20, .5), 1.3, FLESH_DB+1.5)
def bleed(name, x, dur, level): x = eq(x, ("pk", 420, .7, 4), ("hs", 2600, .7, -4), ("hs", 9000, .7, -3)); r = ear(x); out(name, tame(tame(x, 5200, -6., r), 2100, -3., r), dur, level, 1.8)
FLESH_DB = -11.
# scales and plate: hard clang, the shell knocks hollow, the edge skids and bounces off (+55 ms), then loose plates rattle. The ring is low and dirty, not a clean sword bell
def scale():
    for i, (r, cl, cl2, plate, rat, side) in enumerate(((1., "clash__sword_clash.9", "clash__sword_clash.2", "sfx100__metal_06", "rpgpack__chainmail2", .4), (1.08, "clash__sword_clash.4", "clash__sword_clash.7", "sfx100__metal_01", "rpgpack__armor-light", -.4), (.90, "clash__sword_clash.1", "clash__sword_clash.8", "sfx100__metal_09", "rpgpack__chainmail1", .4)), 1):
        x = punch(mixdown(1.1, L("sfx100v2__sfx100v2_metal_hit_01", .92*r, 0, T, HP(110)), L(plate, .85*r, -2, T+.002, HP(100)), L("sfx100__metal_03", .8*r, -3, T+.002), L("sfx100v2__sfx100v2_wood_hit_03", .72*r, -5, T+.003), L("sfx100__metal_02", .8*r, -8, T, wide=.004), L("rpgpack__metal-small1", .62*r, -8, T+.002, pan=-side),
            L(cl, .62*r, -4, T+.002, HP(500), ("pk", 8000, .7, -4), wide=.008), L(cl, .36*r, -4, T+.004, HP(300), wide=.011), L("sfx100__metal_07", 1.25*r, -9, T+.004, HP(200)), L("sfx100__gong_01", 1.7*r, -10, T+.006, HP(500), pan=side*.5), L("rpgpack__metal-ringing", .52*r, -6, T+.012, HP(700), wide=.013), L("sfx100__metal_05", 1.7*r, -10, T+.008, HP(500), pan=-side*.6),
            L(cl2, .75*r, -5, T+.055, HP(1000), ("pk", 8500, .7, -4), pan=side), L("sfx100v2__sfx100v2_metal_06", .9*r, -8, T+.052, pan=side), L(rat, 1.1*r, -7, T+.085, HP(400), wide=.012), L("rpg80__chain_02", .7*r, -19, T+.11, HP(1500), pan=-side), L("sfx100v2__sfx100v2_stones_02", .9*r, -16, T+.09, HP(700), how="on", pan=-side*.7)), .12)
        out("scale_%d" % i, step_back(shell(room(x, 1.1, -14, .9), *((-5.5, -4.), (-2.5, 1.), (-2.5, 6.))[i-1])), 1.15, SCALE_DB, 2.2)
    x = punch(mixdown(1.8, L("sfx100v2__sfx100v2_metal_hit_01", .68, 0, T, HP(70)), L("sfx100__metal_09", .66, -2, T+.003, HP(70)), L("sfx100__metal_08", .8, -3, T+.004, HP(80)), L("sfx100__metal_03", .6, -4, T+.002), L("sfx100__metal_06", .7, -4, T), L("sfx100v2__sfx100v2_wood_hit_03", .55, -5, T+.003), L("sfx100__metal_02", .65, -8, T, wide=.005), L("sfx100__shot_02", 1.1, -10, T, HP(400)),
        L("clash__sword_clash.1", .45, -3, T+.002, HP(300), ("pk", 6500, .7, -3), wide=.011), L("clash__sword_clash.9", .30, -4, T+.005, HP(200), wide=.013), L("sfx100__gong_01", 1.15, -7, T+.008, HP(350)), L("rpgpack__metal-ringing", .40, -5, T+.014, HP(500), wide=.015), L("sfx100__metal_05", 1.1, -7, T+.006, HP(300), pan=-.3), L("clash__sword_clash.3", .62, -6, T+.075, HP(900), pan=.5), L("sfx100__metal_11", .7, -8, T+.07, pan=.4),
        L("rpgpack__chainmail2", .85, -8, T+.10, HP(250), wide=.013), L("rpgpack__armor-light", .8, -11, T+.19, HP(250), pan=-.4), L("rpgpack__chainmail1", 1.0, -14, T+.32, HP(400), pan=.4), L("rpg80__chain_03", .7, -20, T+.16, HP(1500), how="on", wide=.011), L("sfx100v2__sfx100v2_stones_02", .7, -14, T+.12, HP(500), how="on", wide=.013)), .12)
    out("scale_heavy", step_back(shell(eq(room(x, 1.7, -12, 1.4), ("hp", 110)), -5., -4.), .046), 1.8, SCALE_DB+1.5, 2.4)
SCALE_DB = -7.5

def night():                                              # a very quiet cold night under the video, so the gaps are not dead digital silence
    n = int(12*SR); g = np.random.default_rng(77); y = eq(g.standard_normal((n, 2)), LP(420), HP(70), ("pk", 230, .8, 5)); w = np.interp(np.arange(n)/SR, np.arange(0, 13, .8), g.uniform(.55, 1, 17)); y = norm(y*w[:, None])*db(-33); y[:22050] *= np.linspace(0, 1, 22050)[:, None]; y[-22050:] *= np.linspace(1, 0, 22050)[:, None]; save("udara_malam", y)
PARTS = dict(swing=(swings, night), hit12=(lambda: hits(0), lambda: hits(1)), hit34=(lambda: hits(2), thrust), ice12=(lambda: ice(0), lambda: ice(1)), ice34=(lambda: ice(2), ice_heavy), flesh=(lambda: flesh(0), lambda: flesh(1), lambda: flesh(2), stab), scale=(scale,)); js = lambda k: os.path.join(OUT, k+".json")
if PART:
    for f in PARTS[PART]: f()
    json.dump([BANK, sorted(USED)], open(js("_"+PART), "w"))
else:                                                     # each family in its own process
    J = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), SRC, OUT, k]) for k in PARTS]; assert not any([j.wait() for j in J])
    for k in PARTS: b, u = json.load(open(js("_"+k))); BANK.update(b); USED.update(u); os.remove(js("_"+k))
    json.dump(BANK, open(js("bank"), "w"), indent=1); json.dump(sorted(USED), open(js("used"), "w"), indent=1); print(json.dumps(BANK)); print(len(USED), "recordings used")
