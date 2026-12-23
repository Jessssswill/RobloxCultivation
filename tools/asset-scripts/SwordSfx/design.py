"""Ice sword basic attack: every sound is 8-20 layers, cut from real CC0 recordings (the three sfxmint files will picked + packs listed in SUMBER.md).
Run with Blender's own python (numpy only):  python -I design.py <source folder> <out folder>
Rule: anything tonal comes from recordings; only air (noise), bass and room are synthesised. Synth metal sounded cheap in v1.
Every file has its loudest moment at PEAK seconds (written to bank.json), so it can be lined up with the blade.
"""
import json, os, struct, sys
import numpy as np
SR = 44100; SRC, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); TAU = 2*np.pi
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
def room(x, t60, wet, tail, seed=5, lo=350, pre=.012):   # cold stone/ice hall: bright start, highs die first, no mud
    r = np.random.default_rng(seed); n = int(tail*SR); t = np.arange(n)/SR; h = np.zeros((n, 2))
    for f, k in ((900, 1.), (2800, .8), (7500, .45)): h += biquad(r.standard_normal((n, 2)), "pk", f, .7, 12)*np.exp(-6.9*t/(t60*k))[:, None]*.4
    h[:int(.004*SR)] *= np.linspace(0, 1, int(.004*SR))[:, None]; h = np.pad(h, ((int(pre*SR), 0), (0, 0))); m = len(x)+len(h); L = 1 << (m-1).bit_length()
    w = np.fft.irfft(np.fft.rfft(x.mean(1)[:, None], L, axis=0)*np.fft.rfft(h, L, axis=0), L, axis=0)[:m]; w = eq(w, ("hp", lo), ("lp", 9500)); w *= np.abs(x).max()/np.abs(w).max()*db(wet)
    y = np.pad(x, ((0, m-len(x)), (0, 0)))+w; return y
def finish(x, dur, level, drive=2.):                     # level = loudness of the loudest 50 ms, so every file sits equally loud
    x = x[:int(dur*SR)].copy(); o = int(.35*dur*SR); x[-o:] *= (np.cos(np.linspace(0, np.pi, o))*.5+.5)[:, None]; x = sat(norm(x), drive)
    e = np.sqrt(np.convolve((eq(x, ("hp", 90), ("hs", 1700, .7, 4))**2).mean(1), np.ones(2205)/2205, "same").max()); return limit(x*db(level)/e)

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
PEAK = .16; BANK = {}
LEAN = (("hp", 60), ("ls", 130, .7, -3))                  # a swing is air, not a boom: the bass belongs to the hit
def out(name, x, dur, level, drive=2.): x = eq(x, *LEAN) if name.startswith("swing") else x; y = finish(x, dur, level, drive); save(name, y); BANK[name] = dict(peak=round(peak_at(y)/SR, 4), dur=round(len(y)/SR, 3), layers=COUNT)

# ---------- swings: real cloth/blade swishes for weight, will's swish on top, a thin blade ring, frost left behind the edge
for i, (r, f, lo, mid, zing, za, gem) in enumerate(((1., 1., "swishes__swish-9", "rpgpack__swing", "sword20__sword.4", 1., "rpg80__item_gem_04"), (1.10, 1.12, "swishes__swish-7", "rpgpack__swing2", "sword20__sword.3", 1.05, "rpg80__item_gem_02"), (.92, .90, "swishes__swish-3", "rpgpack__swing3", "sword20__sword.7", .92, "rpg80__item_gem_04")), 1):
    x = mixdown(.75, L(SW, r, -2, PEAK, HP(180), ("pk", 4600, 1.2, -4), b=.5), L(lo, (.78, .78, .92)[i-1]*f, -3, PEAK-.004), L(lo, .52*f, -9, PEAK-.01), L(mid, .70*f, -5, PEAK), L(mid, 1.25*f, -13, PEAK+.02, pan=.3),
                M(air(.6, PEAK, 420*f, 1700*f, 480*f, .11, .16, .9, 10+i), -6, PEAK), M(air(.6, PEAK, 150*f, 330*f, 110*f, .10, .17, .7, 20+i, .1), -9, PEAK),
                L(zing, .80*za, -14, PEAK+.01, ("pk", 7000, .8, -4), wide=.007), L("rpg80__blade_03", .85*r, -17, PEAK-.03, pan=-.35),
                L("icespells__ice", 1.1*r, -23, PEAK+.10, HP(1800), wide=.011), L(IC, 1.35*r, -23, PEAK+.09, HP(1500), how="on", a=.19, b=.62, wide=.013), L(gem, 1.2*r, -27, PEAK+.13, HP(2000), how="on", pan=.4))
    out("swing_%d" % i, room(x, .5, -20, .4), .72, -13)
P = PEAK+.12                                               # the spin: two passes of the blade, second one is the big one
x = mixdown(1.15, L(SW, .80, -3, P, HP(150), ("pk", 3800, 1.2, -4), b=.55), L(SW, 1.08, -9, P-.11, HP(250), b=.4, pan=-.5), L("swishes__swish-9", .56, -3, P-.01), L("swishes__swish-5", .75, -8, P-.11, pan=-.4), L("swishes__swish-7", .46, -7, P+.05), L("rpgpack__swing", .50, -5, P), L("rpgpack__swing", .8, -11, P+.10, pan=.5),
            M(air(1.1, P, 260, 1350, 300, .24, .26, 1., 31), -4, P), M(air(1.1, P, 95, 250, 80, .22, .28, .7, 32, .1), -6, P), L("sword20__sword.10", .72, -14, P+.03, ("pk", 6000, .8, -3), wide=.009), L("sword20__sword.7", .85, -18, P-.10, pan=-.5),
            L("icespells__ice", .85, -19, P+.14, HP(1200), wide=.013), L("oga__freeze", 1.3, -22, P+.2, HP(700), wide=.011), L(IC, 1.15, -21, P+.12, HP(1200), how="on", a=.19, b=.84, wide=.015))
out("swing_spin", room(x, .8, -18, .6), 1.25, -12)
x = mixdown(1.0, L("icespells__ice", 1.4, -17, PEAK-.03, HP(1500), rev=True, a=.15, wide=.01), L(SW, 1.18, -4, PEAK, HP(220), b=.45), L(SW, .72, -7, PEAK, HP(120), LP(3500), b=.5), L("swishes__swish-1", .74, -3, PEAK), L("swishes__swish-3", .52, -8, PEAK+.01), L("rpgpack__swing2", .6, -5, PEAK),
            M(air(.8, PEAK, 600, 2600, 700, .07, .16, .8, 41), -7, PEAK), L("rpgpack__sword-unsheathe2", .78, -11, PEAK, ("pk", 7500, .8, -4), wide=.008), L("sword20__sword.8", .74, -15, PEAK+.01, wide=.011), L(IC, 1.4, -21, PEAK+.08, HP(1500), how="on", a=.19, b=.7, wide=.013), L("rpg80__item_gem_04", 1.0, -25, PEAK+.12, HP(2000), how="on", pan=-.4), M(air(.9, PEAK, 60, 190, 70, .10, .22, .6, 43, .1), -3, PEAK))
out("swing_thrust", room(x, .9, -17, .6), 1.1, -11.5)

def weight(x, bm, gain, knock, ice, at=.042, duck=-3.5):
    """the bass gets its own bus: crack first, then everything else steps back for ~0.1 s while the boom comes in, and returns so the ice detail stays"""
    x = eq(norm(x), ("hs", 1500, .6, ice)); tail = np.clip((np.arange(len(x))/SR-.16)/.12, 0, 1)[:, None]; x = x*db(3*tail)        # ice: lifted so the bass cannot bury it, its falling pieces a bit more
    b = norm(boom(*bm)); n = max(len(x), len(b)+int(at*SR)); t = np.arange(n)/SR; g = db(duck*np.clip((t-at)/.012, 0, 1)*np.clip(1-(t-at-.07)/.10, 0, 1))
    y = np.pad(x, ((0, n-len(x)), (0, 0)))*g[:, None]; a = int(at*SR); y[a:a+len(b)] += b*db(gain)
    k = eq(norm(thump(210, 88, .016, .050, .3)), ("hp", 60)); a = int((at-.008)*SR); y[a:a+len(k)] += k*db(knock); return y    # knock = 90-200 Hz, the part a laptop can play
# ---------- hits: click + crack (5 ms) -> chop + wood + bass (body) -> blade ring, shards, cold room (tail)
T = .03
def hit(r, sub, crack, crack2, ring, rr, body, shard, sr, side, bm, bg):
    return punch(mixdown(1.0, L("sfx100v2__sfx100v2_metal_hit_02", .8*r, -9, T, HP(1500)), L("sfx100v2__sfx100v2_hit_03", .7*r, -8, T), L(FL, .88*r, 0, T, HP(60), a=.185, b=.42), L(FL, 1.3*r, -9, T, HP(400), a=.185, b=.40), L("sfx100v2__sfx100v2_hit_02", .75*r, -3, T+.003), L(body, .95*r, -2, T+.004), L("sfx100__slam_06", 1.1*r, -6, T+.006, LP(1500)), L("sfx100v2__sfx100v2_wood_hit_02", .62*r, -5, T+.004),
        M(thump(*sub), -4, T+.010), M(boom(*bm), bg, T+.018, how="on"), L("sfx100v2__sfx100v2_wood_hit_01", .55*r, -6, T+.008), L(crack, .82*r, -5, T+.002, HP(250), wide=.004), L(crack2, 1.0*r, -10, T+.022, HP(500), how="on", pan=side), L(IC, .85*r, -5, T, HP(200), a=.092, b=.2),
        L(ring, rr, -15, T+.004, HP(900), ("pk", 8000, .7, -5), wide=.009), L(SW, 1.15*r, -11, T-.004, HP(800), a=.04, b=.2, pan=-side*.6), L(shard, .95*sr, -14, T+.075, HP(900), how="on", wide=.013), L(IC, 1.05*sr, -14, T+.06, HP(900), how="on", a=.19, b=.84, wide=.017),
        L("icespells__coldsnap", .85*sr, -21, T+.03, HP(1200), how="on", pan=-side, b=1.1), L(FL, .9*r, -17, T+.07, HP(300), a=.285, b=.5)), .30)
HITS = ((1., (170, 62, .020, .038, .22), "iceshat__LedasLuzta33", "sfx100__glass_04", "clash__sword_clash.1", .68, "sfx100__slam_04", "rpg80__stones_03", 1., .45, (120, 52, .035, .030, .075, 2.5, .45), -7), (1.07, (185, 68, .018, .036, .2), "iceshat__LedasLuzta", "sfx100__glass_05", "clash__sword_clash.8", .74, "sfx100v2__sfx100v2_hit_01", "sfx100v2__sfx100v2_stones_01", 1.15, -.45, (126, 55, .035, .035, .080, 2.8, .45), -6.5), (.93, (160, 57, .021, .041, .22), "iceshat__LedasLuzta5", "sfx100v2__sfx100v2_glass_03", "clash__sword_clash.9", .62, "sfx100__slam_06", "sfx100v2__sfx100v2_stones_03", .88, .45, (118, 47, .045, .050, .120, 3.2, .6), -4.5))
HEFT = (((112, 48, .050, .060, .125, 3.4, .75), -.5, -4, 7), ((120, 51, .048, .060, .120, 3.4, .75), -.5, -4, 7), ((112, 43, .060, .085, .170, 3.8, 1.), 1, -3, 8))   # grows through the combo
for i, (a, w_) in enumerate(zip(HITS, HEFT), 1): out("hit_%d" % i, weight(room(hit(*a), .75, -17, .7), *w_), 1.3, -7, 2.5)
x = punch(mixdown(2.2, L("sfx100v2__sfx100v2_metal_hit_02", .65, -8, T, HP(1000)), L("sfx100__shot_02", .8, -7, T), L(FL, .74, 0, T, HP(45), a=.185, b=.45), L(FL, 1.15, -8, T, HP(400), a=.185, b=.4), L("sfx100__slam_02", .72, -3, T+.006), L("sfx100__slam_01", .8, -4, T), L("sfx100__slam_06", .85, -3, T+.006, LP(1800)), L("sfx100v2__sfx100v2_metal_hit_01", .8, -7, T+.004, LP(3000)), L("sfx100v2__sfx100v2_hit_02", .55, -4, T+.005), L("sfx100v2__sfx100v2_wood_hit_01", .6, -6, T+.008),
    M(thump(150, 46, .032, .085, .5), -3, T+.012), M(boom(105, 36, .075, .11, .26, 3.6, 1.5), -2.5, T+.024, how="on"), L("sfx100__gong_02", .42, -9, T+.03, LP(500), how="on"), L("sfx100v2__sfx100v2_thunder_01", 1.35, -9, T+.05, HP(55), how="on", a=.78, b=3.6), L("iceshat__LedasLuzta33", .64, -3, T, HP(200), wide=.005), L("iceshat__LedasLuzta", .75, -6, T+.018, pan=-.5), L("sfx100__glass_04", .72, -8, T+.040, pan=.5), L("iceshat__LedasLuzta4", .85, -10, T+.085, how="on", pan=-.3), L("iceshat__LedasLuzta5", .8, -11, T+.13, how="on", pan=.4), L(IC, .62, -3, T, a=.092, b=.2), L(IC, .85, -11, T+.09, HP(700), how="on", a=.19, b=.84, wide=.017),
    L("clash__sword_clash.1", .50, -12, T+.004, HP(500), ("pk", 5500, .7, -4), wide=.011), L("sfx100__gong_02", .8, -17, T+.01, HP(120)), L("rpg80__stones_03", .8, -15, T+.12, HP(800), how="on", wide=.013), L("icespells__coldsnap", .7, -17, T+.03, HP(1000), how="on", wide=.015)), .30)
out("hit_heavy", weight(room(x, 1.7, -13, 1.5), (108, 35, .095, .20, .36, 4.2, 2.), 2.5, -1.5, 9.5, .046, -4.), 2.8, -5.5, 2.5)

# ---------- a very quiet cold night under the video, so the gaps are not dead digital silence
n = int(12*SR); g = np.random.default_rng(77); y = eq(g.standard_normal((n, 2)), LP(420), HP(70), ("pk", 230, .8, 5)); w = np.interp(np.arange(n)/SR, np.arange(0, 13, .8), g.uniform(.55, 1, 17)); y = norm(y*w[:, None])*db(-33); y[:22050] *= np.linspace(0, 1, 22050)[:, None]; y[-22050:] *= np.linspace(1, 0, 22050)[:, None]; save("udara_malam", y)
json.dump(BANK, open(os.path.join(OUT, "bank.json"), "w"), indent=1); json.dump(sorted(USED), open(os.path.join(OUT, "used.json"), "w"), indent=1); print(json.dumps(BANK)); print(len(USED), "recordings used")
