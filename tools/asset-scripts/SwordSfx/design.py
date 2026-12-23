"""Ice sword basic attack: every sound is 10-29 layers, cut from real CC0 recordings (the three sfxmint files will picked + packs listed in SUMBER.md).
Run with Blender's own python (numpy only):  python -I design.py <source folder> <out folder> [swing|ice12|ice34|flesh]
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
    x = eq(x, *LEAN) if name[:5] in ("swing", "recov") else x; y = finish(x, dur, level, drive); save(name, y); BANK[name] = dict(at=at, peak=round(peak_at(y)/SR, 4), dur=round(len(y)/SR, 3), layers=COUNT)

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
def unwhistle(x, over=6., rounds=9, lo_=1900, hi_=9200, q_=14):                     # finds single notes that stick out of their surroundings at 2-9 kHz and presses only those back
    W = 8192; a = int((T+.02)*SR); w = np.hanning(W)
    for _ in range(rounds):
        s = 20*np.log10(sum(np.abs(np.fft.rfft(np.pad(x.mean(1), (0, 4*W))[k:k+W]*w)) for k in (a, a+W//2, a+W))+1e-9); f = np.fft.rfftfreq(W, 1/SR); q = np.where((f > lo_) & (f < hi_))[0]
        c = np.concatenate(([0], np.cumsum(s))); lo, hi = (q*.85).astype(int), (q*1.18).astype(int); d = s[q]-(c[hi]-c[lo])/(hi-lo); j = int(d.argmax())
        if d[j] < over+3: break
        x = biquad(x, "pk", f[q[j]], q_, -min(d[j]-over, 14))
    return x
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

# ---------- monster flesh: one recording will picked by ear ("like cutting a real person"), used as it is: trimmed, levelled, and shifted a little per hit so it does not repeat. Every layered version before it sounded like wood or plastic, so do not add to it. Its first 78 ms are the hiss of the blade, the body is hit right after: that is "at"
def flesh():
    for name, r, lvl in (("flesh_1", 1., 0), ("flesh_2", 1.06, 0), ("flesh_3", .95, 0), ("flesh_heavy", .84, 1.5)):
        x = load("fleshy__sword-1a.wav"); USED.add("fleshy__sword-1a"); x = pitch(x, r) if r != 1 else x; e = np.convolve((x**2).mean(1), np.ones(220)/220, "same"); a = max(0, int(np.argmax(e > e.max()*.03))-90); x = x[a:].copy(); x[:44] *= np.linspace(0, 1, 44)[:, None]
        k = np.sqrt(np.convolve((x**2).mean(1), np.ones(2205)/2205, "same").max()); y = limit(x*.2*db(lvl)/k, .95); save(name, y); BANK[name] = dict(at=round(.0785/r, 4), peak=round(peak_at(y)/SR, 4), dur=round(len(y)/SR, 3), layers=1)

def night():                                              # a very quiet cold night under the video, so the gaps are not dead digital silence
    n = int(12*SR); g = np.random.default_rng(77); y = eq(g.standard_normal((n, 2)), LP(420), HP(70), ("pk", 230, .8, 5)); w = np.interp(np.arange(n)/SR, np.arange(0, 13, .8), g.uniform(.55, 1, 17)); y = norm(y*w[:, None])*db(-33); y[:22050] *= np.linspace(0, 1, 22050)[:, None]; y[-22050:] *= np.linspace(1, 0, 22050)[:, None]; save("udara_malam", y)
PARTS = dict(swing=(swings, night), ice12=(lambda: ice(0), lambda: ice(1)), ice34=(lambda: ice(2), ice_heavy), flesh=(flesh,)); js = lambda k: os.path.join(OUT, k+".json")
if PART:
    for f in PARTS[PART]: f()
    json.dump([BANK, sorted(USED)], open(js("_"+PART), "w"))
else:                                                     # each family in its own process
    J = [subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), SRC, OUT, k]) for k in PARTS]; assert not any([j.wait() for j in J])
    for k in PARTS: b, u = json.load(open(js("_"+k))); BANK.update(b); USED.update(u); os.remove(js("_"+k))
    json.dump(BANK, open(js("bank"), "w"), indent=1); json.dump(sorted(USED), open(js("used"), "w"), indent=1); print(json.dumps(BANK)); print(len(USED), "recordings used")
