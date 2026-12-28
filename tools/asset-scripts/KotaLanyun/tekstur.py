"""Tekstur yang bisa diulang mulus (genteng, lantai) + kartu daun ginkgo, dibikin pakai numpy. Dipanggil game.py.
Semua keluar: warna (sRGB), normal (OpenGL, Y ke atas, standar Roblox), kasar."""
import numpy as np, math


def pnoise(n, cells, octv=4, seed=0, ay=1):      # noise yang nyambung di keempat pinggir
    rng = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); amp = .5
    for o in range(octv):
        cx, cy = cells * 2 ** o, max(1, int(cells * ay)) * 2 ** o; g = rng.random((cy, cx)).astype(np.float32)
        x = np.arange(n) / n * cx; y = np.arange(n) / n * cy; xi, yi = x.astype(int), y.astype(int); fx, fy = x - xi, y - yi; fx = fx * fx * (3 - 2 * fx); fy = (fy * fy * (3 - 2 * fy))[:, None]
        a = g[yi % cy][:, xi % cx]; b = g[yi % cy][:, (xi + 1) % cx]; c = g[(yi + 1) % cy][:, xi % cx]; d = g[(yi + 1) % cy][:, (xi + 1) % cx]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy); amp *= .5
    return (out - out.mean()) / out.std()


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixc(a, b, t): return np.array(a)[None, None] * (1 - t[..., None]) + np.array(b)[None, None] * t[..., None]


def normal(h, kuat):      # h dalam piksel. baris 0 = v paling bawah
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * kuat; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * kuat
    n = np.stack([-gx, -gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def genteng(c1, c2, n=1024, seed=1):
    """8 kolom x 8 susun. Kolom i = baris genteng tutup (geometri), sela-selanya genteng cekung. v naik = ke arah bubungan."""
    v, u = np.mgrid[0:n, 0:n] / n * 8; rng = np.random.default_rng(seed); du = (u + .5) % 1 - .5; tutup = np.abs(du) < .29; kol = np.where(tutup, np.round(u) % 8, 8 + np.floor(u) % 8).astype(int)
    vv = v + np.where(tutup, 0, .5); f = vv % 1; sus = (np.floor(vv) % 8).astype(int); tint = rng.uniform(.74, 1.16, (16, 8))[kol, sus]; warna = rng.random((16, 8))[kol, sus]
    N = pnoise(n, 6, 5, seed + 3); G = pnoise(n, 5, 4, seed + 9, .35); col = mixc(c1, c2, np.clip(warna * .7 + .15 + .18 * N, 0, 1)) * tint[..., None]
    bayang = 1 - .62 * ss(.80, 1., f); bibir = 1 + .55 * ss(.10, .0, f); parit = 1 - .5 * ss(.05, .0, np.abs(np.abs(du) - .29)); col *= (bayang * bibir * parit)[..., None]
    lumut = ss(.7, 1.9, N) * ss(.35, .95, f) * .5; col = col * (1 - lumut[..., None]) + np.array((.17, .19, .12)) * lumut[..., None]      # debu dan lumut tipis di sela susunan
    cek = np.where(tutup, 0, .10 * (((u % 1) - .5) / .21) ** 2 * .5); h = (1 - f) * .20 + ss(.0, .03, f) * .05 + cek + .008 * N; rough = np.clip(.36 + .10 * N * .5 + .25 * lumut + .12 * (warna - .5), .2, .85) + .05 * G
    return col, normal(h * n / 8, 1.), np.clip(rough, .2, .9)


def lantai(c1, c2, bw, bh, geser, n=1024, seed=1, ukir=True):
    """papan batu susun. bw,bh = jumlah papan per ulangan. Satu papan diukir cincin (motif Lanyun)."""
    v, u = np.mgrid[0:n, 0:n] / n; rng = np.random.default_rng(seed); r = np.floor(v * bh).astype(int); uu = u * bw + geser * (r % 2); k = np.floor(uu).astype(int) % bw; fu, fv = uu % 1, (v * bh) % 1
    pu, pv = n / bw, n / bh; N = pnoise(n, 5, 6, seed); M = pnoise(n, 22, 3, seed + 5); W = pnoise(n, 3, 3, seed + 8); tepi = np.minimum(np.minimum(fu, 1 - fu) * pu, np.minimum(fv, 1 - fv) * pv) + 1.6 * M * .6
    gomp = 3.2 * ss(.9, 2.2, pnoise(n, 14, 3, seed + 21)); tepi = tepi - gomp; bat = ss(.4, 4.2, tepi); t = rng.uniform(.82, 1.12, (bh, bw))[r, k]; c = rng.random((bh, bw))[r, k]
    col = mixc(c1, c2, np.clip(.25 + .5 * c + .22 * N, 0, 1)) * t[..., None] * (1 + .035 * M)[..., None]; aus = 1 + .10 * ss(-.2, 1.4, W); col *= aus[..., None]
    h = bat * 5.2 + .55 * N + .35 * M + rng.uniform(-.6, .6, (bh, bw))[r, k]
    if ukir:
        for (a, b) in ((1, 2), (bh // 2 + 1, 0)):
            mask = (r == a % bh) & (k == b % bw); d = np.hypot((fu - .5) * pu, (fv - .5) * pv) / (min(pu, pv) * .5); g = 0
            for R in (.74, .46, .18): g = g + np.exp(-((d - R) / .045) ** 2)
            g = np.clip(g, 0, 1) * mask; h -= g * 2.6; col *= (1 - .30 * g)[..., None]
    retak = ss(.045, .0, np.abs(pnoise(n, 4, 5, seed + 40))) * ss(.9, 1.7, pnoise(n, 3, 2, seed + 41)); h -= retak * 1.8; col *= (1 - .35 * retak)[..., None]
    col = col * bat[..., None] + np.array(c2) * .52 * (1 - bat[..., None]); lum = (1 - bat) * ss(.2, 1.4, W); col = col * (1 - .55 * lum[..., None]) + np.array((.12, .15, .06)) * .55 * lum[..., None]
    return col, normal(h, .55), np.clip(.80 - .12 * ss(-.2, 1.4, W) + .04 * N, .45, .95)


def daun_ginkgo(n=1024, seed=3):
    """ranting penuh daun kipas ginkgo. Balikannya warna linear + alpha + normal."""
    rng = np.random.default_rng(seed); col = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32); h = np.zeros((n, n), np.float32); y, x = np.mgrid[0:n, 0:n] / n
    # satu kartu = satu ranting: daun selang-seling kiri kanan, bukan melingkar (kalau melingkar kebaca kayak bunga)
    rx = lambda t: .5 + .07 * math.sin(t * 4.2)
    for t in np.linspace(.03, .70, 160): k = np.hypot(x - rx(t), y - t) < .010 * (1.25 - t); col[k] = (.17, .10, .045); al[k] = 1
    for q in range(12):
        t = .10 + .56 * q / 11 + rng.uniform(-.02, .02); sisi = 1 if q % 2 else -1; th = math.pi / 2 - sisi * rng.uniform(.25, 1.5) * (1 - .55 * q / 11); s = rng.uniform(.17, .235); cx, cy = rx(t) + math.cos(th) * s * .75, t + math.sin(th) * s * .75
        X = (x - cx) * math.cos(th) + (y - cy) * math.sin(th); Y = -(x - cx) * math.sin(th) + (y - cy) * math.cos(th)
        X = X / s + .55; Y = Y / s; rr = np.hypot(X, Y); an = np.arctan2(Y, X); tepi = 1.12 + .05 * np.cos(an * 13 + q) + .03 * np.cos(an * 29) - .42 * np.exp(-(an / .09) ** 2)
        m = (rr < tepi) & (np.abs(an) < 1.02 + .10 * rr) & (rr > .03); st = (np.abs(Y) < .035) & (X < .1) & (X > -.75); urat = .5 + .5 * np.cos(an * 46)
        base = np.array(((.92, .51, .06), (.95, .60, .09), (.80, .36, .035), (.87, .43, .045))[rng.choice(4, p=(.4, .2, .2, .2))]) * rng.uniform(.82, 1.08); sh = (.80 + .22 * np.clip(rr, 0, 1.1)) * (.95 + .07 * urat); depth = .78 + .22 * ((q * 5) % 12) / 11
        gel = (rr < tepi + .16) & (np.abs(an) < 1.2) & (al > 0) & ~m; col[gel] *= .92      # bayangan antar daun
        for M, c in ((st, np.array((.42, .36, .08))), (m, base)): col[M] = (c[None] * (sh[M] * depth)[:, None]) if c is base else c * depth; al[M] = 1; h[M] = (q * .02 + .16 * rr[M] + .02 * urat[M])
    k = al > 0      # warna dibanjirin ke luar daun biar pinggirannya nggak gelap di jarak jauh
    fill = col[k].mean(0) if k.any() else np.array((.9, .55, .08)); col[~k] = fill
    return col, al, normal(h * 40, .45)
