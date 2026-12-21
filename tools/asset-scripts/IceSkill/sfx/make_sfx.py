"""Ice Lotus SFX v2: designed (synthesized) layered sounds, no samples from anywhere.

Run with the bpy venv python (numpy + scipy):
    /home/user/bpyenv/bin/python make_sfx.py [video.mp4 t0]
Writes one WAV per beat into ./wav/ and, with a video, a preview mp4 with the new mix.

Design rules (donghua style): every hit = transient + body + tail.
  transient: short bright click/crack, body: pitched metal or crystal, tail: long airy reverb.
  Silence before the blink (0.6-0.8) is part of the design.
"""
import os
import subprocess
import sys

import numpy as np
import scipy.io.wavfile as wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
RNG = np.random.default_rng(7)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wav")


# ------------------------------------------------------------------ building blocks
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def env_exp(dur, attack, decay):
    t = t_axis(dur)
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - attack, 0) / decay)


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo / (SR / 2), min(hi / (SR / 2), 0.99)], btype="band", output="sos")
    return sosfilt(sos, x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), btype="high", output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f / (SR / 2), btype="low", output="sos"), x)


def sweep_bp_noise(dur, f0, f1, q=3.0, steps=48, curve=1.0):
    """noise through a band-pass whose centre moves f0 -> f1 (piecewise, crossfaded)"""
    n = int(dur * SR)
    noise = RNG.standard_normal(n)
    out = np.zeros(n)
    seg = n // steps + 1
    for i in range(steps):
        u = (i / max(steps - 1, 1)) ** curve
        fc = f0 * (f1 / f0) ** u
        bw = fc / q
        y = bp(noise, max(30, fc - bw), fc + bw)
        w = np.zeros(n)
        c = i * seg
        lo, hi = max(0, c - seg), min(n, c + 2 * seg)
        w[lo:hi] = np.hanning(hi - lo)
        out += y * w
    return out / (np.max(np.abs(out)) + 1e-9)


def metal(dur, f0, ratios=(1, 2.756, 5.404, 8.933, 13.34), decays=(1.6, 1.1, 0.7, 0.45, 0.3), amps=(1, 0.7, 0.5, 0.35, 0.2), detune=0.0015):
    """inharmonic bar/blade ring (free-free beam modes), two slightly detuned copies for shimmer"""
    t = t_axis(dur)
    y = np.zeros_like(t)
    for r, d, a in zip(ratios, decays, amps):
        f = f0 * r
        if f > SR / 2.2:
            continue
        for s in (-1, 1):
            y += a * np.sin(2 * np.pi * f * (1 + s * detune) * t + RNG.uniform(0, 6.28)) * np.exp(-t / d)
    return y / (np.max(np.abs(y)) + 1e-9)


def bell(dur, f, decay=1.2, bright=1.0):
    """FM bell: crystal / glass chime"""
    t = t_axis(dur)
    idx = 3.0 * bright * np.exp(-t / (decay * 0.35))
    y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * 1.4 * t)) * np.exp(-t / decay)
    y += 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / (decay * 0.4))
    a = np.clip(t / 0.002, 0, 1)
    return y * a


def click(n_ms=3, lo=2500, hi=16000):
    n = int(n_ms * SR / 1000)
    return bp(RNG.standard_normal(n) * np.hanning(n), lo, hi)


def grains(dur, rate_fn, pitch=(3000, 9000), size_ms=(2, 9), bell_mix=0.4, seed_decay=None):
    """granular ice crackle / shatter: many tiny clicks and micro-chimes"""
    n = int(dur * SR)
    y = np.zeros(n)
    t = 0.0
    while t < dur:
        r = max(rate_fn(t), 1e-3)
        t += RNG.exponential(1.0 / r)
        i = int(t * SR)
        if i >= n:
            break
        amp = RNG.uniform(0.3, 1.0) * (np.exp(-t / seed_decay) if seed_decay else 1)
        if RNG.random() < bell_mix:
            g = bell(RNG.uniform(0.04, 0.18), RNG.uniform(*pitch), decay=RNG.uniform(0.02, 0.08)) * 0.6
        else:
            g = click(RNG.uniform(*size_ms), pitch[0] * 0.6, min(pitch[1] * 1.8, 20000))
        j = min(n, i + len(g))
        y[i:j] += amp * g[: j - i]
    return y / (np.max(np.abs(y)) + 1e-9)


def sub_drop(dur, f0, f1, decay):
    t = t_axis(dur)
    f = f1 + (f0 - f1) * np.exp(-t / (decay * 0.25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_exp(dur, 0.003, decay)


# reverb: one shared stereo hall so everything sits in the same space
def make_ir(dur=2.6, decay=0.9, damp=6000):
    t = t_axis(dur)
    irs = []
    for _ in range(2):
        n = RNG.standard_normal(len(t)) * np.exp(-t / decay)
        n = lp(n, damp) * 0.6 + hp(n, 3000) * 0.4 * np.exp(-t / (decay * 0.5))
        n[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
        irs.append(n / np.sqrt(np.sum(n**2)))
    return irs


IR = make_ir()


def verb(x, wet=0.35, pre_ms=18):
    pre = np.zeros(int(pre_ms * SR / 1000))
    xs = np.concatenate([pre, x])
    l = fftconvolve(xs, IR[0])[: len(x) + len(IR[0])]
    r = fftconvolve(xs, IR[1])[: len(x) + len(IR[1])]
    dry = np.concatenate([x, np.zeros(len(l) - len(x))])
    return np.stack([dry * (1 - wet) + l * wet * 1.6, dry * (1 - wet) + r * wet * 1.6], 1)


def pan(x, p):
    """mono -> stereo, p in [-1, 1]"""
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def mixdown(parts, dur):
    """parts: list of (start_s, stereo_or_mono_array, gain)"""
    out = np.zeros((int(dur * SR), 2))
    for st, x, g in parts:
        if x.ndim == 1:
            x = pan(x, 0)
        i = int(st * SR)
        j = min(len(out), i + len(x))
        if j > i:
            out[i:j] += x[: j - i] * g
    return out


def norm(x, peak=0.9):
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def fade(x, out_s=0.05, in_s=0.002):
    n_in, n_out = int(in_s * SR), int(out_s * SR)
    x = x.copy()
    if n_in:
        x[:n_in] *= np.linspace(0, 1, n_in)[:, None] if x.ndim == 2 else np.linspace(0, 1, n_in)
    if n_out:
        x[-n_out:] *= np.linspace(1, 0, n_out)[:, None] if x.ndim == 2 else np.linspace(1, 0, n_out)
    return x


# ------------------------------------------------------------------ the beats
def s_domain():
    """0.00: the world goes dark. reversed crystal swell + cold sub drone + inhale"""
    dur = 1.0
    # reversed bell cluster (the classic 'reverse swell' into the first hit)
    cl = sum(bell(1.2, f, decay=0.6) for f in (1318.5, 1975.5, 2637.0))
    rv = verb(cl, wet=0.8)[::-1][-int(0.75 * SR):]
    rv = norm(rv, 0.7)
    drone = sum(np.sin(2 * np.pi * f * t_axis(dur)) for f in (55, 55.4, 110.3)) * env_exp(dur, 0.25, 0.9) * 0.5
    inhale = sweep_bp_noise(0.7, 300, 3500, q=2.5, curve=1.6) * np.linspace(0, 1, int(0.7 * SR)) ** 2
    return fade(mixdown([(0.0, pan(drone, 0), 0.2), (0.0, rv, 0.55), (0.05, verb(inhale * 0.5, 0.3), 0.6)], dur + 0.4), 0.15)


def s_wipe():
    """0.20: two fingers glide along the blade: rising scrape + long blade ring"""
    dur = 1.6
    scrape = sweep_bp_noise(0.36, 2500, 9000, q=4, curve=0.8) * np.hanning(int(0.36 * SR)) ** 0.5
    ring = metal(dur, 1180) * env_exp(dur, 0.25, 0.9)  # swells in under the finger, rings on
    shimmer = metal(dur, 2360, detune=0.004) * env_exp(dur, 0.3, 0.5) * 0.4
    body = ring + shimmer
    x = mixdown([(0, pan(scrape, -0.2), 0.35), (0.0, verb(body, 0.45), 0.6)], dur + 0.3)
    return fade(x, 0.3)


def s_glint():
    """0.56: the tip glint, 'kira'"""
    x = bell(1.0, 5274, decay=0.35, bright=0.6) + 0.5 * bell(1.0, 7040, decay=0.25, bright=0.4)
    return fade(verb(x, 0.55) * 0.5, 0.2)


def s_dash_cut():
    """0.80 blink + 0.92 cut: air rip, then a hard 'tsing' with a sub punch"""
    dur = 1.4
    rip = sweep_bp_noise(0.16, 9000, 1200, q=2, curve=0.6) * env_exp(0.16, 0.01, 0.09)
    tr = np.concatenate([click(2, 3000, 18000) * 3, np.zeros(10)])
    tsing = metal(1.1, 1560, decays=(0.6, 0.4, 0.25, 0.15, 0.1)) * env_exp(1.1, 0.001, 0.35)
    slice_air = sweep_bp_noise(0.25, 6000, 2000, q=3) * env_exp(0.25, 0.002, 0.07)
    punch = sub_drop(0.5, 160, 45, 0.18)
    cut = 0.25
    x = mixdown(
        [(0, pan(rip, 0.3), 0.8), (cut, pan(tr, 0), 0.7), (cut, verb(tsing, 0.4), 0.55), (cut, pan(slice_air, -0.3), 0.6), (cut, pan(punch, 0), 0.9)],
        dur,
    )
    return fade(x, 0.25)


def s_crackle():
    """1.06: ice bursts out of the cut line"""
    dur = 1.3
    g = grains(dur, lambda t: 900 * np.exp(-t / 0.18) + 30, pitch=(2500, 8000), bell_mix=0.3)
    thud = sub_drop(0.4, 120, 50, 0.12)
    x = mixdown([(0, verb(g * env_exp(dur, 0.003, 0.35), 0.35), 0.6), (0, pan(thud, 0), 0.5)], dur + 0.2)
    return fade(x, 0.3)


def s_leap():
    """1.18: spin up, a rising swirl"""
    dur = 0.5
    sw = sweep_bp_noise(dur, 400, 4500, q=2.5, curve=1.2)
    t = t_axis(dur)
    sw = sw * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)) * np.hanning(len(t)) ** 0.7  # tremolo = spinning
    return fade(verb(sw, 0.25) * 0.8, 0.1)


def s_star():
    """1.50: light spears from the apex: high chime cluster"""
    notes = (2093.0, 2637.0, 3136.0, 3951.0, 5274.0)
    x = np.zeros(int(1.8 * SR))
    for k, f in enumerate(notes):
        b = bell(1.6, f, decay=0.5, bright=0.7)
        i = int(k * 0.018 * SR)
        x[i : i + len(b)] += b[: len(x) - i] * (0.9 - k * 0.1)
    return fade(verb(x, 0.6) * 0.5, 0.3)


def s_bloom():
    """1.70 plunge + 1.78 bloom: down-whoosh, big impact, ice lotus growing with a crystal chord"""
    dur = 2.6
    down = sweep_bp_noise(0.1, 7000, 900, q=2) * env_exp(0.1, 0.005, 0.06)
    hit = 0.08
    boom = sub_drop(1.6, 120, 42, 0.6)
    crack = np.concatenate([click(4, 1500, 16000) * 4])
    body = lp(RNG.standard_normal(int(0.5 * SR)), 900) * env_exp(0.5, 0.002, 0.12)
    grow = grains(1.3, lambda t: 120 + 700 * np.exp(-t / 0.4), pitch=(1800, 6000), bell_mix=0.5)
    grow = grow * env_exp(1.3, 0.05, 0.6)
    chord = sum(bell(2.4, f, decay=1.1, bright=0.5) for f in (659.3, 987.8, 1318.5, 1975.5))  # open fifths, cold
    x = mixdown(
        [
            (0, pan(down, 0.2), 0.6),
            (hit, pan(boom, 0), 1.0),
            (hit, pan(crack, 0), 0.6),
            (hit, verb(body, 0.3), 0.6),
            (hit + 0.03, verb(grow, 0.4), 0.45),
            (hit + 0.06, verb(chord, 0.55), 0.35),
        ],
        dur,
    )
    return fade(x, 0.5)


def s_creak():
    """2.42: the lotus strains before it breaks"""
    dur = 0.3
    t = t_axis(dur)
    f = 180 + 60 * t / dur
    groan = np.sin(2 * np.pi * np.cumsum(f) / SR + 2.5 * np.sin(2 * np.pi * 37 * t)) * np.hanning(len(t))
    cr = grains(dur, lambda tt: 80 + 900 * (tt / dur) ** 2, pitch=(1500, 5000), bell_mix=0.1)
    groan = hp(groan, 220)
    x = verb(groan * 0.3 + cr * 0.7, 0.2)[: int(1.2 * SR)]
    return fade(x * 0.7, 0.6)


def s_shatter():
    """2.62: everything breaks: crack + sub + a shower of glass grains + long shimmer"""
    dur = 3.0
    crack = click(5, 1200, 18000) * 5
    boom = sub_drop(1.4, 100, 40, 0.5)
    shower = grains(2.2, lambda t: 2200 * np.exp(-t / 0.25) + 60 * np.exp(-t / 1.0), pitch=(2500, 11000), bell_mix=0.45)
    shower = shower * env_exp(2.2, 0.002, 0.7)
    shimmer = sum(bell(2.8, f, decay=1.3, bright=0.4) for f in (2637.0, 3520.0, 4698.6)) * 0.4
    air = sweep_bp_noise(1.2, 8000, 2500, q=1.5) * env_exp(1.2, 0.002, 0.35)
    x = mixdown(
        [(0, pan(crack, 0), 0.7), (0, pan(boom, 0), 0.9), (0.005, verb(shower, 0.45), 0.7), (0.05, verb(shimmer, 0.7), 0.35), (0, verb(air, 0.3), 0.35)],
        dur,
    )
    return fade(x, 0.8)


BEATS = {
    # name: (fn, start time in the skill, gain)
    "domain": (s_domain, 0.0, 0.8),
    "wipe": (s_wipe, 0.2, 0.75),
    "glint": (s_glint, 0.56, 0.6),
    "dashcut": (s_dash_cut, 0.67, 0.95),  # its cut sits at +0.25 -> 0.92
    "crackle": (s_crackle, 1.06, 0.7),
    "leap": (s_leap, 1.18, 0.6),
    "star": (s_star, 1.5, 0.5),
    "bloom": (s_bloom, 1.7, 1.0),  # impact at +0.08 -> 1.78
    "creak": (s_creak, 2.42, 0.7),
    "shatter": (s_shatter, 2.62, 1.0),
}


def soft_limit(x, ceiling=0.89):
    return np.tanh(x / ceiling) * ceiling


def main():
    os.makedirs(OUT, exist_ok=True)
    rendered = {}
    for name, (fn, _, _) in BEATS.items():
        x = norm(fn(), 0.89)
        rendered[name] = x
        wavfile.write(os.path.join(OUT, f"ice_{name}.wav"), SR, (x * 32767).astype(np.int16))
    # whole skill mix (for listening alone)
    full = mixdown([(st, rendered[n], g) for n, (_, st, g) in BEATS.items()], 6.0)
    full = np.stack([hp(full[:, 0], 35), hp(full[:, 1], 35)], 1)
    full = soft_limit(norm(full, 1.0) * 0.95)
    wavfile.write(os.path.join(OUT, "ice_lotus_full_mix.wav"), SR, (full * 32767).astype(np.int16))
    if len(sys.argv) >= 3:
        video, t0 = sys.argv[1], float(sys.argv[2])
        dst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "preview_sfx_v2.mp4")
        subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-i", os.path.join(OUT, "ice_lotus_full_mix.wav"),
             "-filter_complex", f"[1:a]adelay={int(t0 * 1000)}|{int(t0 * 1000)}[a]", "-map", "0:v", "-map", "[a]",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", dst],
            check=True,
        )
        print("preview:", dst)


if __name__ == "__main__":
    main()
