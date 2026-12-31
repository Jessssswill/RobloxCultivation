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


# ------------------------------------------------ batu ukir: satu lembar isi banyak potongan, semuanya nyambung mendatar
PB = 18.      # satu gambar = 18 x 18 stud (57 px/stud di 1024)
# baris (v bawah, v atas) dalam stud. Potongan di baris "sel" punya tempat u sendiri.
BARIS = dict(bibir=(.10, 3.15), tapak=(3.30, 5.90), lis=(6.10, 6.70), fondasi=(6.90, 7.90), awan=(8.10, 8.75), pot=(8.95, 10.45), sel=(10.65, 13.95), aus=(14.00, 14.24), polos=(14.32, 17.90))
SEL = dict(tiang=(0., 4.5, 3.3), petak=(4.8, 7.4, 2.6), pos=(7.7, 8.65, 1.9), kuncup=(9., 12.3, 1.5), umpak=(12.6, 13.9, .8))      # u kiri, u kanan, tinggi
SAMBUNG = dict(bibir=(0, 4.3, 8.9, 13.1), fondasi=(0, 3.1, 6.9, 10.2, 14.3)); AWAN = 18 / 7
BIBIR = (.46, .58, 1.52, 1.64)      # lipatan penampang tepi kanal: sisi jalan | serong | atas | serong | sisi air


def kabur(a, r):      # blur kotak dua kali, nyambung di pinggir
    for ax in (0, 1, 0, 1): k = a.shape[ax]; q = np.cumsum(np.concatenate([np.take(a, range(k - r - 1, k), ax), a, np.take(a, range(r), ax)], ax), ax, dtype=np.float64); a = ((np.take(q, range(2 * r + 1, k + 2 * r + 1), ax) - np.take(q, range(k), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def geser(a, dx, dy):      # ambil noise di titik yang digeser (dalam piksel), nyambung
    n = a.shape[0]; y, x = np.mgrid[0:n, 0:n]; x, y = x + dx, y + dy; xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi
    return (a[yi % n, xi % n] * (1 - fx) + a[yi % n, (xi + 1) % n] * fx) * (1 - fy) + (a[(yi + 1) % n, xi % n] * (1 - fx) + a[(yi + 1) % n, (xi + 1) % n] * fx) * fy


def ikal(cx, cy, r, ke=1, putar=1.3, ekor=1.2, naik=0.):      # garis ikal awan, sama kayak ujung bubungan. ke = 1 ekornya ke kiri
    t = np.linspace(0, 1, 90); a = -math.pi / 2 + math.tau * putar * t; rr = r * (1 - t) ** .8 + r * .10; e = np.linspace(1, 0, 40)[:-1]
    x = np.concatenate([-ekor * r * e, np.cos(a) * rr]); y = np.concatenate([naik * r * e ** 2 - r * 1.10, np.sin(a) * rr]); return cx + ke * x, cy + y
def bulat(cx, cy, r): a = np.linspace(0, math.tau, 80); return cx + np.cos(a) * r, cy + np.sin(a) * r


def coret(g, s, garis, w, ulang=None):
    """gambar garis setebal w (stud) ke g (0..1, ujung lembut). s = px per stud. ulang = (jarak, berapa kali) ke samping."""
    n = g.shape[1]; P = np.concatenate([np.stack([np.interp(np.linspace(0, len(x) - 1, 4 * len(x)), range(len(x)), q) for q in (x, y)], 1) for x, y in garis]) * s; pad = int(w * s * 2.5) + 2; x0, x1 = int(P[:, 0].min()) - pad, int(P[:, 0].max()) + pad; y0, y1 = max(0, int(P[:, 1].min()) - pad), min(g.shape[0], int(P[:, 1].max()) + pad)
    y, x = np.mgrid[y0:y1, x0:x1]; d = np.full(x.shape, 1e9, np.float32)
    for i in range(0, len(P), 60): q = P[i:i + 60]; d = np.minimum(d, ((x[..., None] - q[:, 0]) ** 2 + (y[..., None] - q[:, 1]) ** 2).min(-1))
    v = np.clip(1 - (np.sqrt(d) / (w * s)) ** 2, 0, 1) ** .7
    for k in range(ulang[1] if ulang else 1): xi = (np.arange(x0, x1) + round(k * ulang[0] * s if ulang else 0)) % n; g[y0:y1, xi] = np.maximum(g[y0:y1, xi], v)


def rias(col, h, s, gelap=.55, terang=.30):      # lekukan digelapin, tepi yang nonjol diterangin (aus)
    for r, k in ((.045, 1.), (.16, .55)): q = (h - kabur(h, max(1, round(r * s)))) / (s * .05) * k; col = col * (1 + np.clip(q * .5, -gelap, terang))[..., None]
    return col


def batu(n=2048, seed=12, c1=(.60, .56, .475), c2=(.455, .43, .375)):
    s = n / PB; Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / s; rng = np.random.default_rng(seed); N, W = pnoise(n, 7, 6, seed), pnoise(n, 3, 3, seed + 1); M = pnoise(n, 46, 4, seed + 2); B = pnoise(n, 210, 2, seed + 3); G = pnoise(n, 26, 4, seed + 4)
    P = geser(pnoise(n, 90, 2, seed + 5, .12), Y * s * .6, 0)      # bekas pahat miring
    t = .42 + .17 * N + .15 * W; h = (.42 * N + .20 * M + .10 * B + .13 * P) * s / 57; rel = np.zeros((n, n), np.float32); tint = np.ones((n, n), np.float32); basah = np.zeros((n, n), np.float32); lumut = np.zeros((n, n), np.float32); halus = np.zeros((n, n), np.float32); aus = np.zeros((n, n), np.float32); nat = np.zeros((n, n), np.float32); px = 1 / s
    gomp = .13 * ss(.9, 2.4, G + .35 * M); acak = .020 * M + .010 * B      # rompal dan tepi yang nggak lurus
    def baris(k): a, b = BARIS[k]; return np.s_[round(a * s):round(b * s)], a, b
    def tepi(sl, d, lebar=.07, dalam=.075):      # d = jarak ke tepi (stud): tepi membulat, rompal, dan lebih terang
        q = d - gomp[sl] * .8 - acak[sl]; k = ss(0, lebar, q); h[sl] += (k - 1) * dalam * s; aus[sl] = np.maximum(aus[sl], ss(.17, .03, d + acak[sl] * 2.5) * (.35 + .65 * ss(-.9, .7, G[sl] + .4 * M[sl]))); return k
    def sambungan(sl, xs, a):      # celah antar balok + beda warna tiap balok
        xs = list(xs) + [PB]; x = X[sl]; d = np.min([np.abs(x - q) for q in xs], 0); k = tepi(sl, d - .018, .06, .09); nat[sl] = np.maximum(nat[sl], ss(.030, .008, d + acak[sl] * .4))
        for i in range(len(xs) - 1): tint[sl][(x >= xs[i]) & (x < xs[i + 1])] *= rng.uniform(.86, 1.10)
        return d
    # tepi kanal
    sl, a, b = baris("bibir"); v = Y[sl] - a; d = sambungan(sl, SAMBUNG["bibir"], a)
    for q in ((BIBIR[0] + BIBIR[1]) / 2, (BIBIR[2] + BIBIR[3]) / 2): aus[sl] = np.maximum(aus[sl], ss(.19, .06, np.abs(v - q) + acak[sl] * 2.2 - .03 * G[sl])); h[sl] -= ss(.16, .02, np.abs(v - q)) * gomp[sl] * .5 * s
    for q in (BIBIR[1] + .15, BIBIR[2] - .15): rel[sl] -= ss(.030, .012, np.abs(v - q)) * ss(.24, .30, d) * .055      # dua garis ukir di muka atas
    halus[sl] = np.maximum(halus[sl], ss(BIBIR[1] + .1, 1.05, v) * ss(BIBIR[2] - .1, 1.05, v) * .7); air = v + .10 * N[sl] + .05 * M[sl]; basah[sl] = ss(2.18, 2.50, air); lumut[sl] = ss(2.20, 2.55, air) * ss(-.7, .8, G[sl]) * .75; tint[sl] *= 1 - .30 * ss(.34, .02, v + .05 * N[sl])
    # tapak jembatan: dua macam, 9 stud. bawahnya sisi tegak, atasnya muka injak 2 stud
    sl, a, b = baris("tapak"); v = Y[sl] - a; x = X[sl] % 9; tepi(sl, np.minimum(x, 9 - x)); tepi(sl, np.where(v < .6, .6 - v, np.minimum(v - .6, 2.6 - v))); tint[sl] *= np.where(X[sl] < 9, 1.03, .95); tint[sl] *= np.where(v < .6, 1 - .25 * ss(.35, .0, v), 1)
    dd = np.minimum(np.minimum(x, 9 - x) - .28, np.minimum(v - .6, 2.6 - v) - .22); rel[sl] -= ss(.028, .012, np.abs(dd)) * .06 * (v > .6); inj = ss(3.6, 1.2, np.abs(x - 4.5) + .35 * N[sl]) * (v > .6); halus[sl] = np.maximum(halus[sl], inj)
    alur = (X[sl] >= 9) & (dd > .12); rel[sl] -= alur * ss(.35, .75, np.cos(x * math.tau / .30)) * .035 * (1 - .75 * inj); g = np.zeros((n, n), np.float32); cy = a + 1.6
    coret(g, s, [bulat(4.5, cy, .42), bulat(4.5, cy, .17)] + [ikal(4.5 + e * 1.35, cy, .30, e, ekor=1.9, naik=.4) for e in (-1, 1)] + [ikal(4.5 + e * 2.35, cy + .10, .20, e, ekor=2.2, naik=.3) for e in (-1, 1)], .042); rel -= g * .065
    # lis polos (tiang, pagar), batu fondasi
    sl, a, b = baris("lis"); v = Y[sl] - a; tepi(sl, np.minimum(v, .6 - v), .05, .05)
    sl, a, b = baris("fondasi"); v = Y[sl] - a; sambungan(sl, SAMBUNG["fondasi"], a); tepi(sl, 1. - v); tint[sl] *= 1 - .34 * ss(.40, .0, v + .07 * N[sl]); lumut[sl] = np.maximum(lumut[sl], ss(.30, .04, v + .09 * G[sl]) * .55)
    # panel awan: bingkai, bidang turun, ukiran timbul
    sl, a, b = baris("awan"); v = Y[sl] - a; x = (X[sl] + AWAN / 2) % AWAN - AWAN / 2; H = b - a; tepi(sl, np.minimum(v, H - v), .05, .05); dd = np.minimum(AWAN / 2 - .16 - np.abs(x), np.minimum(v, H - v) - .10); turun = ss(-.012, .018, dd); rel[sl] -= turun * .055; tint[sl] *= 1 - .10 * turun
    g = np.zeros((n, n), np.float32); cy = a + H / 2; coret(g, s, [bulat(0, cy, .155), bulat(0, cy, .05)] + [ikal(e * .43, cy, .135, e, ekor=1.6, naik=.5) for e in (-1, 1)] + [ikal(e * .80, cy - .03, .095, e, ekor=2., naik=.4) for e in (-1, 1)], .034, (AWAN, 7)); rel += g * .055
    # pita pot: ukiran nyambung keliling
    sl, a, b = baris("pot"); v = Y[sl] - a; tint[sl] *= 1 - .30 * ss(.30, .0, v + .06 * N[sl]); lumut[sl] = np.maximum(lumut[sl], ss(.24, .02, v + .08 * G[sl]) * .5); turun = ss(.20, .23, v) * ss(1.30, 1.27, v); rel[sl] -= turun * .07; tint[sl] *= 1 - .10 * turun; rel[sl] -= ss(.024, .010, np.abs(v - 1.385)) * .05
    g = np.zeros((n, n), np.float32); cy = a + .75; coret(g, s, [bulat(0, cy, .34), bulat(0, cy, .13)] + [ikal(e * .82, cy + .03, .27, e, ekor=1.5, naik=.6) for e in (-1, 1)] + [ikal(e * 1.36, cy - .16, .15, -e, ekor=1.5, naik=.3) for e in (-1, 1)], .055, (3., 6)); rel += g * .075
    # sel: tiang lampu, petak, muka tiang pagar, kuncup teratai, umpak umbul
    a = BARIS["sel"][0]
    def sel(k): x0, x1, t = SEL[k]; q = np.s_[round(a * s):round((a + t) * s), round(x0 * s):round(x1 * s)]; return q, X[q] - x0, Y[q] - a, x1 - x0, t
    q, x, v, w, t_ = sel("tiang"); f = np.abs((v / (t_ / 8) + .5) % 1 - .5) * t_ / 8; aus[q] = np.maximum(aus[q], ss(.055, .0, f + acak[q]) * .8); k = ss(.085, .105, f) * ss(.98, 1.04, x) * ss(3.72, 3.66, x); rel[q] -= k * .035; tint[q] *= 1 - .07 * k      # u = tinggi, delapan sisi
    for r in (.70, .82, 3.86, 3.98): rel[q] -= ss(.030, .010, np.abs(x - r)) * .055
    tint[q] *= 1 - .22 * ss(.7, .0, x)
    for nm in ("petak", "pos", "umpak"):
        q, x, v, w, t_ = sel(nm); d = np.minimum(np.minimum(x, w - x), np.minimum(v, t_ - v)); tepi(q, d, .06, .06); m_ = {"petak": .24, "pos": .15, "umpak": .13}[nm]; rel[q] -= ss(.028, .010, np.abs(d - m_)) * .055; g = np.zeros((n, n), np.float32); cx, cy = SEL[nm][0] + w / 2, a + t_ / 2
        if nm != "petak": tint[q] *= 1 - .22 * ss(.4, 0, v)
        coret(g, s, {"petak": [bulat(cx, cy, .62), bulat(cx, cy, .25)], "pos": [bulat(cx, cy + .42, .19), bulat(cx, cy + .42, .07), ikal(cx, cy - .15, .15, 1, ekor=.9, naik=.6), ikal(cx, cy - .58, .11, -1, ekor=1., naik=.6)], "umpak": [bulat(cx, cy, .17), bulat(cx, cy, .06)] + [ikal(cx + e * .34, cy, .09, e, ekor=1.2) for e in (-1, 1)]}[nm], .036); rel -= g * .05
    sl, a_, b = baris("aus"); aus[sl] = .75 + .25 * ss(-1, 1, M[sl])      # buat serong tipis di semua balok, sengaja tanpa sambungan
    q, x, v, w, t_ = sel("kuncup")      # dua susun kelopak
    for j, (v0, tg) in enumerate(((.25, 1.2), (.0, .85))): k = 8; e = ((x / w * k + .5 * j) % 1 - .5) * 2; atas = v0 + tg * (1 - np.abs(e) ** 2.2 * .75); m_ = ss(-.01, .02, atas - v) * (v > v0 - .3); rel[q] = np.where(m_ > .5, .03 * (j + 1) + .04 * (1 - e ** 2) - .04 * ss(.05, .0, atas - v), rel[q]); aus[q] = np.where(m_ > .5, ss(.07, .01, atas - v) * .8, aus[q])
    # gabung
    h += rel * s; col = mixc(c1, c2, np.clip(t, 0, 1)) * tint[..., None] * (1 + .022 * B + .024 * M)[..., None]; col *= (1 - .20 * ss(1.8, 2.7, B))[..., None]      # bintik granit
    col = col * (1 - .62 * aus[..., None]) + np.array((.80, .755, .655)) * (1 + .04 * M)[..., None] * .62 * aus[..., None]; col = col * (1 - .22 * halus[..., None]) + np.array((.60, .57, .50)) * .22 * halus[..., None]
    col = rias(col, h, s); retak = ss(.05, .0, np.abs(pnoise(n, 5, 5, seed + 40))) * ss(1.0, 1.7, pnoise(n, 4, 2, seed + 41)); h -= retak * .035 * s; col *= (1 - .32 * retak)[..., None]; col *= (1 - .78 * nat)[..., None]
    col = col * (1 - lumut[..., None] * .8) + np.array((.115, .15, .055)) * (1 + .25 * M)[..., None] * lumut[..., None] * .8; col *= (1 - .42 * basah)[..., None]
    rough = np.clip(.80 - .20 * halus - .10 * aus + .05 * N + .10 * lumut - .42 * basah * (1 - .5 * lumut), .26, .95); return np.clip(col, 0, 1), normal(h, .85), rough


GT = 18.9      # tebal cincin gerbang
def giok(n=2048, seed=31, pinggir=True):
    """dinding dalam cincin giok. u nyambung (6 ulangan keliling), v = tebal cincin penuh, jadi ukiran tepinya pas di dua ujung."""
    L = GT; lebar = 16.4 * math.tau / 6 / L; s = n / L;      # lebar = satu ulangan mendatar aslinya lebih sempit dari tebalnya, ukiran dilebarin segitu biar bundarnya tetap bundar
    Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / s; a, b = pnoise(n, 3, 4, seed), pnoise(n, 3, 4, seed + 1); A = geser(pnoise(n, 3, 6, seed + 2), a * n * .045, b * n * .045); C = geser(pnoise(n, 6, 6, seed + 3), b * n * .03, a * n * .03); D = geser(pnoise(n, 3, 3, seed + 4), a * n * .035, -b * n * .035); F = pnoise(n, 120, 3, seed + 5)
    col = mixc((.34, .57, .45), (.60, .76, .645), ss(-1.5, 1.6, A + .45 * C)); susu = ss(.7, 2.2, D) * .55; col = col * (1 - susu[..., None]) + np.array((.76, .84, .74)) * susu[..., None]
    urat = ss(.10, .0, np.abs(C + .25 * D)) * ss(-.1, 1.3, A) * .55; halus = ss(.045, .0, np.abs(D)) * ss(.0, 1.1, -A) * .45; col = col * (1 - urat[..., None]) + np.array((.20, .43, .33)) * urat[..., None]; col = col * (1 - halus[..., None]) + np.array((.80, .88, .79)) * halus[..., None]; col *= (1 + .022 * F)[..., None]
    h = (.10 * F + .5 * A) * s / 57; rel = np.zeros((n, n), np.float32); d = np.minimum(Y, L - Y); rough = .19 + .07 * ss(-1, 1.5, C) + .006 * F
    if pinggir:
        for r in (.55, .72, 2.68, 2.85): rel -= ss(.045, .018, np.abs(d - r)) * .05
        turun = ss(.80, .86, d) * ss(2.60, 2.54, d); rel -= turun * .06; g = np.zeros((n, n), np.float32); J = L / 6
        for cy, e_ in ((1.70, 1), (L - 1.70, -1)): coret(g, s, [(x / lebar, y) for x, y in [bulat(0, cy, .40), bulat(0, cy, .16)] + [ikal(e * .92, cy + .05, .31, e, ekor=1.5, naik=.6) for e in (-1, 1)] + [ikal(e * 1.36, cy - .28, .14, -e, ekor=1.2, naik=.3) for e in (-1, 1)]], .062, (J, 6))
        rel += g * .075; rough = rough + .13 * turun * (1 - g); col *= (1 - .13 * turun * (1 - g))[..., None]
    h += rel * s; col = rias(col, rel * s, s, .45, .22); return np.clip(col * np.array((.42, .62, .51)) / col.mean((0, 1)), 0, 1), normal(h, .8), np.clip(rough, .12, .6)


# ------------------------------------------------ pelataran depan: medali lantai, lembar kipas, kulit kayu, daun hijau
KUNING, GIOK1, GIOK2 = np.array((.74, .50, .20)), (.215, .455, .345), (.40, .61, .49)
def normal_tepi(h, k): g = np.pad(h, 1, mode="edge"); gx, gy = (g[1:-1, 2:] - g[1:-1, :-2]) / 2 * k, (g[2:, 1:-1] - g[:-2, 1:-1]) / 2 * k; n = np.stack([-gx, -gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


MR = 16.      # jari-jari medali
def medali(n=2048, seed=51):
    """seperempat lantai Sembilan Cincin (pojok kiri bawah = pusat). Dipasang 4x diputar, jadi noise-nya dibikin sama di dua sumbu biar sambungannya hilang.
    Satu cincin besar di tengah, delapan mengelilingi, terus cincin giok berbutir 12,4-15,1 (yang ada di desain rev 0)."""
    s = n / MR; Y, X = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) / s; r, th = np.hypot(X, Y), np.degrees(np.arctan2(Y, X)); dekat = ss(1.6, .0, np.minimum(X, Y))
    def no(c, o, q): a = pnoise(n, c, o, seed + q); b = (a + a.T) / 2; a = a * (1 - dekat) + b * dekat * 1.25; return a / a.std()
    N, W, M, B, G = no(6, 6, 0), no(3, 3, 1), no(44, 4, 2), no(200, 2, 3), no(24, 4, 4); A, C, D = no(4, 6, 5), no(8, 6, 6), no(4, 3, 7); acak = .016 * M + .008 * B; rng = np.random.default_rng(seed)
    pita = lambda a, b, l=.02: ss(-l, l, r - a) * ss(-l, l, b - r)      # 1 di antara dua jari-jari
    P = [(7.5 * math.cos(math.radians(a)), 7.5 * math.sin(math.radians(a))) for a in (22.5, 67.5)]; dk = np.minimum(*[np.hypot(X - a, Y - b) for a, b in P]); pk = lambda a, b, l=.02: ss(-l, l, dk - a) * ss(-l, l, b - dk)
    terang = mixc((.60, .56, .475), (.47, .44, .385), np.clip(.42 + .17 * N + .15 * W, 0, 1)); tua = mixc((.17, .205, .215), (.115, .145, .16), np.clip(.45 + .2 * N + .12 * W, 0, 1))
    gk = mixc(GIOK1, GIOK2, ss(-1.5, 1.6, A + .45 * C)); susu = ss(.7, 2.2, D) * .5; gk = gk * (1 - susu[..., None]) + np.array((.56, .70, .58)) * susu[..., None]; urat = ss(.10, .0, np.abs(C + .25 * D)) * ss(-.1, 1.3, A) * .5; gk = gk * (1 - urat[..., None]) + np.array((.18, .40, .30)) * urat[..., None]
    lis = np.maximum(pita(2.95, 3.5), np.maximum(pita(11.7, 12.25), pita(15.25, 17))); jade = np.maximum(np.maximum(pita(1.2, 2.8), pita(12.4, 15.1)), pk(1.0, 2.1)); kn = np.maximum.reduce([pita(1.04, 1.2), pita(2.8, 2.95), pita(11.55, 11.7), pita(12.25, 12.4), pita(15.1, 15.25), pk(.86, 1.0), pk(2.1, 2.27)]); bintang = np.zeros((n, n), np.float32); g = np.zeros((n, n), np.float32)
    # garis kuningan: rasi yang nyambungin delapan cincin + bintang di lubang tengah
    luar = ss(2.27, 2.33, dk); kn = np.maximum(kn, ss(.075, .045, np.abs(r - 7.5)) * luar); kn = np.maximum(kn, ss(.14, .11, r)); kn = np.maximum(kn, ss(.24, .20, dk))
    for a in (22.5, 67.5):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); mel = np.abs(-X * q + Y * c); jj = X * c + Y * q; kn = np.maximum(kn, ss(.055, .03, mel) * ((jj > 3.5) & (jj < 11.55)) * luar)
    for a in (0, 45, 90): c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); mel = np.abs(-X * q + Y * c); jj = X * c + Y * q; kn = np.maximum(kn, ss(.0, .03, (.86 - jj) * .16 - mel) * (jj > 0))
    # awan di sela cincin. Digambar di kanvas penuh terus dilipat, biar yang kepotong sumbu nyambung
    def awan(a, R, u, ke): c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(R * c + (x * -q + y * c), R * q + (x * c + y * q)) for x, y in [ikal(0, 0, u, ke, ekor=1.5, naik=.7)]]
    gb = np.zeros((n + 600, n + 600), np.float32); L = []
    for a in (0, 45, 90):
        for ke in (-1, 1): L += awan(a + ke * 3.6, 9.9, .52, ke) + awan(a + ke * 5.2, 5.35, .34, ke) + awan(a + ke * 9.4, 10.75, .30, -ke)
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); L += [bulat(4.35 * c, 4.35 * q, .26)]
    for a in (22.5, 67.5):
        for ke in (-1, 1): L += awan(a + ke * 5.5, 4.25, .27, ke)
    k = 300 / s; [coret(gb, s, [(x + k, y + k)], .062) for x, y in L if x.min() > -k + .2 and y.min() > -k + .2]; g = gb[300:300 + n, 300:300 + n] * ((r > 3.62) & (r < 11.45)) * ss(2.35, 2.42, dk)
    # butir cincin besar: tiga baris selang-seling
    but = np.zeros((n, n), np.float32)
    for j, rr in enumerate((13.02, 13.75, 14.48)): u = (th / 90 * 30 + .5 * (j % 2) + .5) % 1 - .5; d = np.hypot(u * (90 / 30) * math.pi / 180 * rr, r - rr); but = np.maximum(but, np.sqrt(np.clip(1 - (d / .235) ** 2, 0, 1)))
    rim = np.maximum(pita(12.4, 12.62), pita(14.88, 15.1))
    # sambungan batu: tiap 45 derajat di bidang gelap, 11,25 di lis, 22,5 di giok (tipis)
    sb = lambda st, o=0: np.abs((th - o + st / 2) % st - st / 2) * math.pi / 180 * r
    nat = np.maximum.reduce([ss(.045, .015, sb(45) + acak * .4) * pita(3.5, 11.55), ss(.040, .012, sb(15) + acak * .4) * np.maximum(pita(15.25, 17), pita(11.7, 12.25)), ss(.040, .012, sb(45, 22.5) + acak * .4) * pita(2.95, 3.5), ss(.022, .006, sb(22.5, 11.25) + acak * .15) * pita(12.4, 15.1) * .8]); tint = 1 + .10 * np.sin(np.floor(th / 15) * 7.7 + 1.3) * pita(15.25, 17) + .09 * np.sin(np.floor(th / 45) * 5.1 + 2) * pita(3.5, 11.55)
    col = tua * (1 - lis[..., None]) + terang * lis[..., None]; col = col * (1 - jade[..., None]) + gk * jade[..., None]; col *= tint[..., None] * (1 + .022 * B + .024 * M)[..., None]; col = col * (1 - .42 * g[..., None]) + np.array((.50, .50, .45)) * .42 * g[..., None]      # puncak ukiran aus jadi terang
    pat = np.clip(.55 + .35 * N, 0, 1); kun = KUNING * (.72 + .28 * pat)[..., None] * (1 + .03 * M)[..., None]; col = col * (1 - kn[..., None]) + kun * kn[..., None]; col *= (1 - .72 * nat)[..., None]
    h = (.34 * N + .16 * M + .08 * B) * s / 57 * (1 - .7 * jade) * (1 - .8 * kn); rel = g * .06 + but * .085 * pita(12.62, 14.88) + rim * .055 + kn * .022 + lis * .02 + jade * .015 - nat * .07; halus = ss(-.4, 1.4, W); aus = ss(1.0, 2.4, G + .35 * M) * (1 - jade) * (1 - kn)
    h += rel * s; col = rias(np.clip(col, 0, 1), rel * s, s, .5, .24); col *= (1 - .10 * aus)[..., None]; h -= aus * .02 * s; inj = ss(11, 2, r + 1.2 * W); rough = .74 - .16 * halus * lis + .05 * N - .14 * inj; rough = rough * (1 - jade) + (.24 + .06 * ss(-1, 1.5, C)) * jade; rough = rough * (1 - kn) + (.40 - .10 * pat) * kn; rough += .25 * nat
    H = [np.clip(col, 0, 1), normal_tepi(h, .8), np.clip(rough, .16, .92), np.clip(kn * (1 - nat) * .9, 0, 1)]
    for a in H: k = r > MR + .06; q = max(2, n // 128); a[:, -q:][k[:, -q:]] = np.broadcast_to(a[:, :1], a[:, -q:].shape)[k[:, -q:]]; a[-q:][k[-q:]] = np.broadcast_to(a[:1], a[-q:].shape)[k[-q:]]      # tepi luar disamain sama garis sumbu: dari jauh Roblox nyampur dua tepi yang berseberangan
    return H


KB = dict(A=(.04, 3.0), B=(3.08, 6.04), pita=(6.14, 7.54), karpet=(7.66, 11.66), pilar=(11.76, 17.96)); KS = dict(panel=(10.9, 13.2, 11.8, 13.3), papan=(10.9, 14.9, 13.5, 15.3), tutup=(15.2, 17.8, 11.8, 14.4))      # baris (v), potongan (u0, u1, v0, v1)
PLG = KB["pilar"][1] - KB["pilar"][0]; PTG = 10.6      # keliling tiang, tinggi tiang
def garis_papan():      # siluet papan awan tiang (x 0..4, z 0..1,8), dipakai tekstur dan bentuknya
    P = [(0, .30), (.0, 1.25)]
    for cx, cz, r, a0, a1 in ((.75, 1.02, .62, 150, 50), (1.75, 1.06, .60, 128, 40), (2.68, .98, .54, 120, 25), (3.38, .74, .46, 85, -85), (2.70, .52, .42, -50, -130), (1.80, .46, .42, -50, -130), (.85, .46, .42, -50, -140)): P += [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / 5)) * r, cz + math.sin(math.radians(a0 + (a1 - a0) * i / 5)) * r) for i in range(6)]
    return P


def kipas(n=2048, seed=61):
    """lembar lantai melingkar + jalan kehormatan + ukiran tiang. 18 x 18 stud, semua baris nyambung mendatar."""
    s = n / PB; Y, X = np.mgrid[0:n, 0:n].astype(np.float32) / s; rng = np.random.default_rng(seed); N, W, M, B, G = pnoise(n, 7, 6, seed), pnoise(n, 3, 3, seed + 1), pnoise(n, 46, 4, seed + 2), pnoise(n, 210, 2, seed + 3), pnoise(n, 26, 4, seed + 4); Z = lambda: np.zeros((n, n), np.float32)
    rel, tint, aus, nat, lum, halus, gelap = Z(), np.ones((n, n), np.float32), Z(), Z(), Z(), Z(), Z(); h = (.40 * N + .20 * M + .10 * B) * s / 57; gomp = .10 * ss(1.0, 2.4, G + .35 * M); acak = .017 * M + .008 * B; t = .42 + .17 * N + .15 * W
    def tepi(sl, d, lebar=.07, dalam=.07): q = d - gomp[sl] * .8 - acak[sl]; k = ss(0, lebar, q); rel[sl] += (k - 1) * dalam; aus[sl] = np.maximum(aus[sl], ss(.15, .03, d + acak[sl] * 2.5) * (.3 + .6 * ss(-.9, .7, G[sl] + .4 * M[sl])))
    def baris(k): a, b = KB[k]; return np.s_[round(a * s):round(b * s)], a, b
    def ubin(k, xs):      # batu lantai: panjangnya beda-beda, sela dikit berlumut
        sl, a, b = baris(k); xs = list(xs) + [PB + xs[0]]; x = (X[sl] - xs[0]) % PB + xs[0]; v = Y[sl] - a; d = np.minimum(np.min([np.abs(x - q) for q in xs], 0) - .02, np.minimum(v, b - a - v)); tepi(sl, d, .08, .085); nat[sl] = np.maximum(nat[sl], ss(.035, .008, d + acak[sl] * .4)); lum[sl] = np.maximum(lum[sl], ss(.13, .01, d + .03 * G[sl]) * ss(.2, 1.3, W[sl] + .4 * G[sl]) * .7)
        for i in range(len(xs) - 1): m = (x >= xs[i]) & (x < xs[i + 1]); tint[sl] *= np.where(m, rng.uniform(.84, 1.10), 1); cx, cy = (xs[i] + xs[i + 1]) / 2 + rng.uniform(-.3, .3), (b - a) / 2 + rng.uniform(-.2, .2); halus[sl] = np.maximum(halus[sl], m * ss(1.7, .3, np.hypot((x - cx) * .8, v - cy) + .3 * N[sl]) * rng.uniform(.5, 1))
    ubin("A", (.0, 2.9, 6.5, 9.2, 12.4, 15.1)); ubin("B", (1.1, 4.5, 7.3, 10.8, 13.4, 16.6))
    # pita awan gelap
    sl, a, b = baris("pita"); v = Y[sl] - a; H = b - a; gelap[sl] = 1; tepi(sl, np.minimum(v, H - v)); d = np.abs((X[sl] + 1.5) % 6 - 3) ; nat[sl] = np.maximum(nat[sl], ss(.035, .01, 3 - d + acak[sl] * .4)); rel[sl] -= ss(.03, .012, np.abs(np.minimum(v, H - v) - .14)) * .05
    g = Z(); cy = a + H / 2; coret(g, s, [bulat(0, cy, .30), bulat(0, cy, .11)] + [ikal(e * .78, cy + .02, .27, e, ekor=1.4, naik=.6) for e in (-1, 1)] + [ikal(e * 1.28, cy - .13, .14, -e, ekor=1.4, naik=.3) for e in (-1, 1)], .052, (3., 6)); rel += g * .06; aus = np.maximum(aus, g * .55)
    # karpet batu jalan kehormatan: lis terang, bidang gelap, cincin besar + awan, ulang tiap 9 stud
    sl, a, b = baris("karpet"); v = Y[sl] - a; H = b - a; x = X[sl] % 9; e = np.minimum(v, H - v); gelap[sl] = ss(.52, .55, e); tepi(sl, e); rel[sl] -= ss(.035, .012, np.abs(e - .53)) * .06; rel[sl] -= ss(.028, .012, np.abs(e - .16)) * .045; dj = np.minimum(np.abs(x - 4.5), np.minimum(x, 9 - x)); nat[sl] = np.maximum(nat[sl], ss(.035, .01, np.where(e < .53, np.abs((x + 1.2) % 3 - 1.5), dj) + acak[sl] * .4)); g = Z(); cy = a + H / 2; L = []
    for c, u in ((2.25, 1), (6.75, -1)):
        L += [bulat(c, cy, .98), bulat(c, cy, .44)] + [ikal(c + q * 1.62, cy + q * u * .42, .40, q, ekor=1.3, naik=.7) for q in (-1, 1)] + [ikal(c + q * 1.55, cy - q * u * .62, .30, q, ekor=1.5, naik=-.4) for q in (-1, 1)] + [ikal(c + q * .75, cy + q * u * 1.16, .20, -q, ekor=2.0, naik=.3) for q in (-1, 1)]
    coret(g, s, L, .066, (9., 2)); rel += g * .075; aus = np.maximum(aus, g * .6); x0 = X[sl] % 4.5 - 2.25; dd = np.hypot(x0, v - H / 2); bt = Z(); k = ((np.arctan2(v - H / 2, x0) / math.tau * 16) % 1 - .5) * math.tau * .71 / 16; bt[sl] = np.sqrt(np.clip(1 - (np.hypot(k, dd - .71) / .095) ** 2, 0, 1)); rel += bt * .05
    # tiang upacara: u = tinggi, v = keliling. Awan bertumpuk makin jarang ke atas
    sl, a, b = baris("pilar"); q0 = (sl, slice(0, round(PTG * s))); u, v = X[q0], Y[q0] - a; g = Z(); L = [];
    for i in range(7):
        for j in range(3): c = .95 + i * 1.42 + (j % 2) * .5; y = (j + .5 * (i % 2)) * PLG / 3 + .3; R = .46 - .022 * i; e = 1 if (i + j) % 2 else -1; [L.append((X_, Y_ + a)) for X_, Y_ in [(c + yy, y + xx) for xx, yy in [ikal(0, 0, R, e, ekor=1.7, naik=.8)]]]; [L.append((c + yy + .30, y + xx - e * R * 1.9 + a)) for xx, yy in [ikal(0, 0, R * .55, -e, ekor=1.5, naik=.5)]]
    gt = np.zeros((round(PTG * s), round(PLG * s)), np.float32); [coret(gt, s, [(Y_ - a, X_)], .060) for X_, Y_ in L if X_.max() < PTG - .4]; g[q0] = np.maximum(g[q0], gt.T[:g[q0].shape[0]])      # digambar miring: coret() cuma nyambung mendatar, kelilingnya tiang itu arah tegak
    rel += g * .07; aus = np.maximum(aus, g * .5); tint[q0] *= 1 - .30 * ss(1.1, .0, u + .1 * N[q0]); rel[q0] -= sum(ss(.035, .012, np.abs(u - p)) for p in (.18, .30, PTG - .30, PTG - .18)) * .05
    # sel pagar berlubang cincin (lubangnya bentuk asli, di sini cuma bingkai + gelap di pinggir)
    def sel(k): x0, x1, v0, v1 = KS[k]; q = (slice(round(v0 * s), round(v1 * s)), slice(round(x0 * s), round(x1 * s))); return q, X[q] - x0, Y[q] - v0, x1 - x0, v1 - v0
    q, x, v, w, t_ = sel("panel"); d = np.hypot(x - w / 2, v - t_ / 2); e = np.minimum(np.minimum(x, w - x), np.minimum(v, t_ - v)); rel[q] += ss(.70, .67, d) * .05; aus[q] = np.maximum(aus[q], ss(.05, .0, np.abs(d - .66)) * .5); tint[q] *= 1 - .30 * ss(.12, .0, e); turun = ss(.10, .13, e) * ss(.74, .77, d); rel[q] -= turun * .05; tint[q] *= 1 - .10 * turun; g = Z(); x0, _, v0, _ = KS["panel"]
    coret(g, s, [ikal(x0 + w / 2 + a_ * .90, v0 + t_ / 2 + b_ * .40, .12, a_ * (1 if b_ > 0 else -1), ekor=.8, naik=.3) for a_ in (-1, 1) for b_ in (-1, 1)], .032); rel += g * .045
    q, x, v, w, t_ = sel("papan"); g = Z(); x0, _, v0, _ = KS["papan"]; P = np.array(garis_papan() + garis_papan()[:1]); k = np.linspace(0, len(P) - 1, 400); coret(g, s, [tuple(o + np.interp(k, range(len(P)), P[:, i]) for i, o in enumerate((x0, v0)))], .085); aus = np.maximum(aus, g * .7); g2 = Z(); coret(g2, s, [ikal(x0 + c, v0 + z, R, e, ekor=1.2, naik=.4) for c, z, R, e in ((.78, .98, .34, 1), (1.75, 1.0, .32, 1), (2.65, .92, .28, 1), (3.35, .72, .24, 1), (1.32, .42, .16, -1), (2.25, .44, .15, -1))], .050); rel += g2 * .07
    q, x, v, w, t_ = sel("tutup"); d = np.hypot(x - w / 2, v - t_ / 2); aus[q] = np.maximum(aus[q], ss(.10, .02, np.abs(d - 1.2)) * .6); rel[q] -= ss(.03, .012, np.abs(d - .95)) * .05
    # gabung
    c1, c2 = mixc((.60, .56, .475), (.47, .44, .385), np.clip(t, 0, 1)), mixc((.19, .225, .235), (.13, .16, .175), np.clip(t, 0, 1)); gl = gelap[..., None]; col = (c1 * (1 - gl) + c2 * gl) * tint[..., None] * (1 + .022 * B + .024 * M)[..., None]; col *= (1 - .20 * ss(1.8, 2.7, B))[..., None]
    ta = np.array((.80, .755, .655)) * (1 - gl) + np.array((.42, .44, .42)) * gl; col = col * (1 - .60 * aus[..., None]) + ta * (1 + .04 * M)[..., None] * .60 * aus[..., None]; col = col * (1 - .18 * halus[..., None]) + np.array((.63, .60, .53)) * .18 * halus[..., None]
    h += rel * s; col = rias(col, rel * s, s, .5, .26); retak = ss(.05, .0, np.abs(pnoise(n, 5, 5, seed + 40))) * ss(1.0, 1.7, pnoise(n, 4, 2, seed + 41)); h -= retak * .03 * s; col *= (1 - .30 * retak)[..., None]; col *= (1 - .74 * nat)[..., None]; col = col * (1 - lum[..., None] * .75) + np.array((.125, .16, .06)) * (1 + .25 * M)[..., None] * lum[..., None] * .75
    return np.clip(col, 0, 1), normal(h, .85), np.clip(.80 - .20 * halus - .10 * aus + .05 * N + .10 * lum - .10 * gelap, .30, .95)


def kulit(n=1024, seed=71):
    """kulit kayu, nyambung dua arah. u = keliling batang, v = ke atas."""
    A = pnoise(n, 7, 4, seed, .28); a, b = pnoise(n, 4, 3, seed + 1, .5), pnoise(n, 5, 3, seed + 2); K = lambda c, q: np.abs(geser(pnoise(n, c, 3, seed + q, .2), a * n * .02, b * n * .03)); alur = np.maximum(ss(.34, .02, K(10, 3)), .85 * ss(.30, .02, K(16, 9))); M, B = pnoise(n, 40, 4, seed + 4, .5), pnoise(n, 150, 2, seed + 5, .4); pecah = ss(.30, .0, np.abs(geser(pnoise(n, 6, 3, seed + 6, 1.6), b * n * .02, a * n * .02))) * .5
    h = (1 - alur) * 7. - pecah * 3. + .9 * M + .5 * B + A * 1.2; col = mixc((.255, .175, .115), (.165, .115, .085), np.clip(.5 + .22 * A + .12 * M, 0, 1)) * (1 + .05 * B)[..., None]; col = col * (1 - .58 * alur[..., None]) * (1 - .30 * pecah[..., None]); pun = ss(.3, 1.6, h / h.std() - (h / h.std()).mean()); col = col * (1 - .30 * pun[..., None]) + np.array((.40, .30, .21)) * .30 * pun[..., None]
    lum = ss(1.2, 2.4, pnoise(n, 3, 4, seed + 7)) * .4; col = col * (1 - lum[..., None]) + np.array((.16, .19, .085)) * lum[..., None]; return np.clip(col, 0, 1), normal(h, .55), np.clip(.88 - .08 * pun, .6, .95)


def daun_hijau(n=1024, seed=81):
    """kiri: ranting pinus (berkas jarum). kanan: ranting semak daun kecil + sedikit bunga putih. Balikannya warna linear + alpha, ukuran n x 2n."""
    rng = np.random.default_rng(seed); W = 2 * n; col = np.zeros((n, W, 3), np.float32); al = np.zeros((n, W), np.float32); y, x = np.mgrid[0:n, 0:W] / n
    def garis(x0, y0, x1, y1, w0, w1, c):      # goresan meruncing
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); p = max(w0, w1) + .004; a, b = max(0, int((min(x0, x1) - p) * n)), int((max(x0, x1) + p) * n) + 1; e, f = max(0, int((min(y0, y1) - p) * n)), int((max(y0, y1) + p) * n) + 1; X, Y = x[e:f, a:b] - x0, y[e:f, a:b] - y0; t = np.clip((X * dx + Y * dy) / L ** 2, 0, 1); d = np.hypot(X - t * dx, Y - t * dy); m = d < w0 + (w1 - w0) * t; q = (np.array(c[0])[None] * (1 - t[m][:, None]) + np.array(c[1])[None] * t[m][:, None]); col[e:f, a:b][m] = q; al[e:f, a:b][m] = 1
    # pinus: jarum mekar dari ranting, gelap di pangkal, ujungnya terang
    cab = [(.5, .04, .5, .80)] + [(.5, .16 + .15 * i, .5 + e * (.33 - .05 * i), .34 + .15 * i) for i in range(4) for e in (-1, 1)]
    for a in cab: garis(*a, .008, .004, ((.13, .085, .05), (.16, .11, .06)))
    T = []
    for (x0, y0, x1, y1), k in zip(cab, [9] + [5] * 8): T += [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.atan2(y1 - y0, x1 - x0)) for t in np.linspace(.25, 1, k)]
    J = [(px, py, th + rng.uniform(-1.25, 1.25), rng.uniform(.105, .165), rng.random()) for px, py, th in T for _ in range(30)]; J.sort(key=lambda q: q[4])      # yang terakhir digambar = paling atas = paling terang
    for px, py, th, L, k in J: g = .60 + .52 * k; ex, ey = px + math.cos(th) * L, py + math.sin(th) * L; (garis(px, py, ex, ey, .0058, .0022, (np.array((.030, .072, .050)) * g, np.array((.105, .205, .105)) * g * rng.uniform(.85, 1.15))) if .01 < ex < .99 and .01 < ey < .99 else 0)
    # semak
    S = [(1.5, .03, 1.5, .72)] + [(1.5, .12 + .14 * i, 1.5 + e * (.32 - .04 * i), .32 + .15 * i) for i in range(4) for e in (-1, 1)]
    for a in S: garis(*a, .009, .004, ((.10, .07, .04), (.12, .10, .05)))
    Q = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.atan2(y1 - y0, x1 - x0) + e * rng.uniform(.4, 1.3), rng.random()) for x0, y0, x1, y1 in S for t in np.linspace(.2, 1, 8) for e in (-1, 0, 1)]; Q.sort(key=lambda q: q[3])
    def daun(px, py, th, L, w, c, urat=True): X, Y = (x - px) * math.cos(th) + (y - py) * math.sin(th), -(x - px) * math.sin(th) + (y - py) * math.cos(th); u = X / L; m = (u > 0) & (u < 1) & (np.abs(Y) < w * np.sin(np.pi * np.clip(u, 0, 1) ** .8)) & (x > 1.01); sh = (.78 + .30 * u[m]) * (np.where(np.abs(Y[m]) < .0035, 1.22, 1) if urat else 1); col[m] = np.array(c)[None] * sh[:, None]; al[m] = 1
    for px, py, th, k in Q: L = rng.uniform(.095, .135); g = .62 + .5 * k; (daun(px, py, th, L, L * .30, np.array((.135, .235, .070)) * g * rng.uniform(.9, 1.1)) if 1.02 < px + math.cos(th) * L < 1.98 and .01 < py + math.sin(th) * L < .99 else 0)
    for px, py in ((1.34, .58), (1.63, .70), (1.47, .40), (1.74, .47)): [daun(px, py, math.tau * i / 5 + px * 9, .045, .019, (.80, .74, .66), False) for i in range(5)]; col[np.hypot(x - px, y - py) < .011] = (.78, .50, .14)
    k = al > 0
    for a, b in ((0, n), (n, W)): f = col[:, a:b][k[:, a:b]].mean(0); col[:, a:b][~k[:, a:b]] = f
    return col, al


# ------------------------------------------------ tangga besar: anak tangga, tembok susun, kelopak, lereng naga, sisik, teratai
TB = dict(undak=(.05, 2.25), susun=(2.35, 5.95), kelopak=(6.05, 7.25), ombak=(7.35, 11.55), lereng=(11.65, 17.85), sisik=(7.35, 10.55))      # baris (v)
TS = dict(ombak=(0., 7.8, 7.35, 11.55), lereng=(0., 7.8, 11.65, 17.85), sisik=(7.94, 18., 7.35, 10.55), kundak=(8.1, 12.5, 10.65, 12.85), daun=(12.7, 15.3, 10.65, 13.25), bunga=(15.5, 16.7, 10.65, 12.25), biji=(16.9, 17.9, 10.65, 11.65), kulit=(8.1, 12.5, 13., 17.4), karang=(12.7, 17.9, 13.4, 17.9))      # potongan (u0, u1, v0, v1)
INJAK, HIDUNG = 1.30, 1.38      # di baris undak: 0..INJAK muka injak, ..HIDUNG serong, sisanya muka tegak
SISIK = 2.6                     # di baris sisik: 0..SISIK sisik (perut ke punggung), 2.7..3.2 pelat perut


def tangga(n=2048, seed=91):
    s = n / PB; F = np.float32; Y, X = np.mgrid[0:n, 0:n].astype(F) / F(s); rng = np.random.default_rng(seed); N, W, M, B, G = pnoise(n, 7, 6, seed), pnoise(n, 3, 3, seed + 1), pnoise(n, 46, 4, seed + 2), pnoise(n, 210, 2, seed + 3), pnoise(n, 26, 4, seed + 4); Z = lambda: np.zeros((n, n), F)
    def garis_(g_, s_, L_, w_): [coret(g_, s_, [(a_[::2], b_[::2])], w_) for a_, b_ in L_]
    rel, tint, aus, nat, lum, halus = Z(), np.ones((n, n), F), Z(), Z(), Z(), Z(); t = np.clip(.42 + .17 * N + .15 * W, 0, 1); gomp = .10 * ss(1.0, 2.4, G + .35 * M); acak = .017 * M + .008 * B; col = mixc((.60, .56, .475), (.47, .44, .385), t).astype(F); rough = (.80 + .05 * N).astype(F); bebas = Z()      # bebas = 1: warnanya diatur sendiri, aus batu nggak ikut
    def tepi(sl, d, lebar=.07, dalam=.07): q = d - gomp[sl] * .8 - acak[sl]; rel[sl] += (ss(0, lebar, q) - 1) * dalam; aus[sl] = np.maximum(aus[sl], ss(.15, .03, d + acak[sl] * 2.5) * (.3 + .6 * ss(-.9, .7, G[sl] + .4 * M[sl])))
    def baris(k): a, b = TB[k]; return np.s_[round(a * s):round(b * s)], a, b
    def pot(k): x0, x1, v0, v1 = TS[k]; q = (slice(round(v0 * s), round(v1 * s)), slice(round(x0 * s), min(n, round(x1 * s)))); return q, X[q] - F(x0), Y[q] - F(v0), x1 - x0, v1 - v0
    def balok_(sl, xs, v0, v1, v):      # sebaris batu, sambungan tegaknya di xs
        xs = list(xs) + [PB + xs[0]]; x = (X[sl] - xs[0]) % PB + xs[0]; m_ = (v >= v0) & (v < v1); d = np.min([np.abs(x - q) for q in xs], 0) - .02; e = np.minimum(d, np.minimum(v - v0, v1 - v))
        for i in range(len(xs) - 1): tint[sl] *= np.where(m_ & (x >= xs[i]) & (x < xs[i + 1]), rng.uniform(.84, 1.10), 1)
        return m_, d, e
    # anak tangga: muka injak aus di tengah, hidungnya rompal, kaki muka tegaknya gelap
    sl, a, b = baris("undak"); v = Y[sl] - a; m_, d, e = balok_(sl, (.0, 4.1, 7.6, 11.9, 15.2), 0, 2.2, v); tepi(sl, np.minimum(d, np.abs(v - (INJAK + HIDUNG) / 2) + .02), .08, .085); nat[sl] = ss(.035, .008, d + acak[sl] * .4); halus[sl] = ss(.15, .7, v) * ss(HIDUNG, 1.0, v) * ss(-.6, 1., W[sl]); tint[sl] *= 1 - .34 * ss(.20, .0, v + .05 * N[sl]) - .30 * ss(1.85, 2.2, v + .05 * N[sl]); lum[sl] = ss(.16, .0, v + .05 * G[sl]) * ss(.1, 1.2, W[sl] + .5 * G[sl]) * .7
    rel[sl] -= ss(.028, .010, np.abs(v - 1.50)) * .05 + ss(.028, .010, np.abs(v - 1.05)) * .035
    # tembok susun: dua lapis batu 1,8, nyambung ke atas juga
    sl, a, b = baris("susun"); v = Y[sl] - a
    for j, xs in enumerate(((.4, 3.6, 6.1, 9.8, 12.9, 15.6), (1.9, 4.9, 8.2, 11.1, 14.4, 17.3))): m_, d, e = balok_(sl, xs, j * 1.8, j * 1.8 + 1.8, v); q = e - gomp[sl] * .4 - acak[sl] * .7; rel[sl] += np.where(m_, (ss(0, .10, q) - 1) * .10, 0); aus[sl] = np.where(m_, np.maximum(aus[sl], ss(.20, .05, e + acak[sl] * 2.5) * .5), aus[sl]); nat[sl] = np.where(m_, np.maximum(nat[sl], ss(.030, .004, e + acak[sl] * .4) * .72), nat[sl]); lum[sl] = np.where(m_, ss(.22, .02, e + .04 * G[sl]) * ss(.6, 1.8, W[sl] + .5 * G[sl]) * .6, lum[sl])
    # kelopak teratai telungkup, 16 lembar
    sl, a, b = baris("kelopak"); v = Y[sl] - a; H = b - a; p = PB / 16
    for j, (g_, v1) in enumerate(((.5, 1.08), (0., .98))):
        x = ((X[sl] / p + g_) % 1 - .5) * 2; bts = .10 + (v1 - .10) * 1. * (1 - np.abs(x) ** 2.6 * .9); m_ = (v > H - bts - .02) if j else (v > H - bts - .02); d = v - (H - bts); q = ss(0, .05, d); rel[sl] = np.where(m_, .05 * j + .075 * q * (1 - .55 * x * x) - .02, rel[sl]); aus[sl] = np.where(m_, ss(.10, .02, d) * .9 + .35 * ss(.10, .0, np.abs(x)), aus[sl]); tint[sl] = np.where(m_, 1 - .26 * ss(.55, 1., v / H) - (.16 * ss(.7, 1., np.abs(x))), tint[sl] * .72)
    tepi(sl, H - v, .05, .05)
    # lereng naga: batu gelap. ombak di dasar, awan di atasnya (nyambung ke atas)
    gl = [mixc((.185, .225, .24), (.115, .148, .165), t[pot(k)[0]]) for k in ("ombak", "lereng")]
    q, x, v, w, H = pot("ombak"); R = w / 8 * .98; hg = np.zeros_like(x); gr = np.zeros_like(x); top = np.full_like(x, -1)
    for j in range(6):      # baris depan (bawah) nutupin yang belakang
        y0 = 2.55 - .52 * (5 - j) + 0.; cx = (np.floor(x / (w / 8) + .5 * (j % 2)) + .5 - .5 * (j % 2)) * (w / 8); d = np.hypot(x - cx, v - y0) / R; m_ = (d < 1) & (v > y0 - .55); L_ = np.max([ss(.085, .03, np.abs(d - k)) for k in (.93, .68, .43, .16)], 0); hg = np.where(m_ & (j >= 0), .02 + .012 * (5 - j) + .05 * L_, hg) if j == 0 else np.where(m_, .02 + .05 * L_, hg); gr = np.where(m_, L_, gr); top = np.where(m_, 1, top)
    g = Z(); x0, _, v0, _ = TS["ombak"]; L = []
    for cx, cy, r, e in ((.9, 3.25, .42, 1), (2.15, 3.05, .30, 1), (6.9, 3.25, .42, -1), (5.65, 3.05, .30, -1), (.35, 3.0, .2, -1), (7.45, 3.0, .2, 1)): L.append(ikal(x0 + cx, v0 + cy, r, e, ekor=1.5, naik=.5))      # jambul ombak
    for cx, cy, r in ((1.55, 3.72, .07), (2.55, 3.62, .05), (6.2, 3.72, .07), (5.2, 3.62, .05), (3.2, 3.9, .05), (4.7, 3.95, .06)): L.append(bulat(x0 + cx, v0 + cy, r))      # percikan
    garis_(g, s, L, .075); g = g[q]; gunung = np.zeros_like(x)
    for cx, h_, l_ in ((3.9, 3.7, .95), (3.05, 3.0, .75), (4.75, 3.0, .75)): d = h_ - np.abs(x - cx) / l_ * 2.1 - v + .10 * np.sin(v * 9 + cx * 5); m_ = d > 0; gunung = np.where(m_, 1, gunung); hg = np.where(m_, .10 + .05 * ss(0, .1, d) + .04 * np.cos(d * 14) * ss(.05, .3, d), hg); gr = np.where(m_, np.maximum(ss(.12, .02, d), ss(.3, .9, np.cos(d * 14)) * .55), gr)      # tiga puncak karang di tengah ombak
    rel[q] = hg + g * .07; pk = np.maximum(gr * .75, g); col[q] = gl[0] * (1 - .55 * pk[..., None]) + np.array((.47, .52, .50)) * .55 * pk[..., None]; bebas[q] = 1; tepi(q, np.minimum(x, w - x), .05, .05)
    q, x, v, w, H = pot("lereng"); hc = int(round((H + 6) * s)); g = np.zeros((hc, n), F); gum = np.zeros_like(x); L = []
    for cx, cy, r, e in ((1.45, 1.1, .56, 1), (5.95, 2.5, .60, -1), (2.3, 4.25, .58, 1), (6.4, 5.35, .44, -1)):      # awan ruyi: tiga ikal bertumpuk + ekor panjang
        A = [(cx, cy, r, e), (cx + e * r * 1.75, cy - r * .42, r * .72, -e), (cx - e * r * 1.45, cy - r * .55, r * .58, e)]
        for dy in (-H, 0, H):
            for a_, b_, r_, e_ in A:
                y_ = b_ + dy + 3
                if 1. < y_ < H + 5: L.append(ikal(a_, y_, r_, e_, ekor=1.0, naik=.3)); gum = np.maximum(gum, ss(1.32, 1.18, np.hypot(x - a_, v - b_ - dy) / r_))
            y_ = cy + dy + 3
            if 1.4 < y_ < H + 4.6: tt = np.linspace(0, 1, 40); L += [(cx + e * r * (2.2 + 3.0 * tt), y_ - r * (1.15 + k_) - .12 * np.sin(tt * 5)) for k_ in (0., .45)]
    garis_(g, s, [(np.clip(a_, .12, w - .12), b_) for a_, b_ in L], .062); g = g[round(3 * s):round(3 * s) + x.shape[0], :x.shape[1]]; gum = gum * ss(.02, .10, np.minimum(x, w - x)); rel[q] = .045 * gum + .06 * g; pk = np.maximum(.30 * gum, g); col[q] = gl[1] * (1 - .55 * pk[..., None]) + np.array((.47, .52, .50)) * .55 * pk[..., None]; bebas[q] = 1
    # sisik naga: giok. u ke arah kepala, v 0 tepi perut, SISIK punggung. Sisik yang lebih dekat kepala nutupin yang di belakangnya
    q, x, v, w, H = pot("sisik"); sa, sb_ = .625, .65; R = .47; dk = np.full_like(x, 9); idx = np.zeros_like(x)
    k0 = np.ceil(x / sa)
    for i in range(-1, 4):      # dari ekor ke kepala, yang belakangan menang
        k = k0 + i; o = .5 * (k % 2); m = np.round(v / sb_ - o); uc, vc = k * sa, (m + o) * sb_; d = np.hypot((x - uc) / 1.62, v - vc) / R; h_ = (d < 1) & (x <= uc + .12); dk = np.where(h_, d, dk); idx = np.where(h_, (k % 16) * 7 + m, idx)
    ada = dk < 1; tn = .80 + .34 * ((np.sin(idx * 12.9898) * 43758.5453) % 1); g1 = mixc((.085, .285, .225), (.20, .44, .345), np.clip(.5 + .22 * N[q] + .2 * W[q], 0, 1)) * tn[..., None]; bb = ss(.72, .95, dk) * ada; g1 = g1 * (1 - .62 * bb[..., None]) + np.array((.55, .74, .60)) * .62 * bb[..., None]; urat = ss(.09, .0, np.abs(v - np.round(v / sb_ * 2) / 2 * sb_)) * 0
    hs = np.where(ada, .03 + .075 * dk ** 1.6, 0); g1 *= (.62 + .38 * ss(.05, .55, dk))[..., None]; g1 = np.where(ada[..., None], g1, np.array((.05, .15, .12)))
    pr = v > 2.65; f = (x / .5) % 1; hp = .07 * np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); gp = mixc((.50, .58, .44), (.66, .70, .56), np.clip(.5 + .25 * N[q], 0, 1)) * (.55 + .45 * ss(0, .25, np.minimum(f, 1 - f)))[..., None]; rel[q] = np.where(pr, hp, hs); col[q] = np.where(pr[..., None], gp, g1); bebas[q] = 1; rough[q] = .34 + .05 * N[q] + .25 * (~ada & ~pr)
    # karpet anak tangga: gelap, cincin + awan di muka injak, awan di muka tegak
    q, x, v, w, H = pot("kundak"); x0, _, v0, _ = TS["kundak"]; e = np.minimum(x, w - x); gk = ss(.30, .33, e); c2 = mixc((.19, .225, .235), (.13, .16, .175), t[q]); col[q] = col[q] * (1 - gk[..., None]) + c2 * gk[..., None]; tepi(q, np.minimum(e, np.abs(v - (INJAK + HIDUNG) / 2) + .02), .06, .07); rel[q] -= ss(.03, .012, np.abs(e - .315)) * .06; nat[q] = ss(.03, .008, e + acak[q] * .4); g = Z(); cx = x0 + w / 2
    garis_(g, s, [bulat(cx, v0 + .66, .40), bulat(cx, v0 + .66, .16), bulat(cx, v0 + 1.80, .20), bulat(cx, v0 + 1.80, .07)] + [ikal(cx + e_ * a_, v0 + b_, r, e_ * f_, ekor=1.6, naik=.6) for e_ in (-1, 1) for a_, b_, r, f_ in ((.92, .70, .28, 1), (1.45, .50, .18, 1), (.55, 1.80, .17, 1), (1.05, 1.78, .20, 1), (1.52, 1.82, .13, -1))], .045); g = g[q]; rel[q] += g * .06; pk = g * gk; col[q] = col[q] * (1 - .55 * pk[..., None]) + np.array((.45, .47, .45)) * .55 * pk[..., None]; tint[q] *= 1 - .30 * ss(.18, .0, v) - .28 * ss(1.85, 2.2, v); bebas[q] = gk
    # daun teratai (bundar, urat dari tengah), kelopak bunga, bonggol biji
    q, x, v, w, H = pot("daun"); d = np.hypot(x - w / 2, v - H / 2) / (w / 2); an = np.arctan2(v - H / 2, x - w / 2); ur = ss(.10, .02, np.abs(((an / math.tau * 14) % 1) - .5) * 2 * np.clip(d, .15, 1)) * ss(.95, .8, d); c = mixc((.085, .215, .085), (.20, .37, .13), np.clip(.35 + .5 * d + .16 * N[q], 0, 1)); c = c * (1 - .35 * ur[..., None]) + np.array((.42, .56, .24)) * .35 * ur[..., None]; k = ss(.88, .99, d); c = c * (1 - .5 * k[..., None]) + np.array((.40, .42, .16)) * .5 * k[..., None]; col[q] = c; rel[q] = .05 * ur + .10 * d ** 2; bebas[q] = 1; rough[q] = .42
    q, x, v, w, H = pot("bunga"); f = v / H; c = mixc((.90, .84, .74), (.86, .36, .42), ss(.25, 1.0, f + .06 * N[q])); ur = ss(.35, .9, np.cos((x - w / 2) * (34 - 14 * f))) * .12; col[q] = c * (1 - ur)[..., None]; rel[q] = 0; bebas[q] = 1; rough[q] = .55
    q, x, v, w, H = pot("biji"); col[q] = np.array((.80, .58, .16)) * (.8 + .2 * ss(.2, .8, np.cos(x * 19) * np.cos(v * 19)))[..., None]; rel[q] = 0; bebas[q] = 1
    # kulit kepala naga: giok berkerut halus; karang basah
    q, x, v, w, H = pot("kulit"); c = mixc((.115, .335, .265), (.27, .51, .40), np.clip(.5 + .24 * N[q] + .16 * W[q], 0, 1)); pa, pb = .30, .26; j_ = np.floor(v / pb); xx = (x / pa + .5 * (j_ % 2)) % 1 - .5; yy = v / pb - j_ - .5; dd = np.hypot(xx * 1.05, yy); kr = ss(.36, .60, dd + .05 * N[q]) * ss(-1.6, .4, W[q] + .5 * N[q]); col[q] = c * (1 - .34 * kr)[..., None] * (1 + .04 * M[q])[..., None]; rel[q] = -.035 * kr; bebas[q] = 1; rough[q] = .34 + .05 * N[q]
    q, x, v, w, H = pot("karang"); c = mixc((.30, .31, .28), (.17, .185, .18), np.clip(.5 + .3 * N[q] + .15 * G[q], 0, 1)); lm = ss(.2, 1.4, W[q] + .5 * G[q]) * .7; col[q] = c * (1 - lm[..., None]) + np.array((.115, .17, .06)) * (1 + .25 * M[q])[..., None] * lm[..., None]; rel[q] = .05 * N[q] + .03 * G[q]; bebas[q] = 1; rough[q] = .48 + .2 * lm
    # gabung
    h = ((.40 * N + .20 * M + .10 * B) * F(s / 57) * (1 - .6 * bebas) + rel * F(s)).astype(F); col *= tint[..., None] * (1 + .022 * B + .024 * M)[..., None]; au = aus * (1 - .75 * bebas); col = col * (1 - .60 * au[..., None]) + np.array((.80, .755, .655), F) * (1 + .04 * M)[..., None] * .60 * au[..., None]; col = col * (1 - .18 * halus[..., None]) + np.array((.63, .60, .53), F) * .18 * halus[..., None]
    col = rias(col, rel * F(s), s, .5, .26); retak = ss(.05, .0, np.abs(pnoise(n, 5, 5, seed + 40))) * ss(1.0, 1.7, pnoise(n, 4, 2, seed + 41)) * (1 - bebas); h -= retak * .03 * s; col *= (1 - .30 * retak)[..., None]; col *= (1 - .74 * nat)[..., None]; col = col * (1 - lum[..., None] * .75) + np.array((.125, .16, .06), F) * (1 + .25 * M)[..., None] * lum[..., None] * .75
    return np.clip(col, 0, 1), normal(h, .85), np.clip(rough - .20 * halus - .10 * au + .10 * lum, .24, .95)


def jeram(n=1024, seed=95):
    """air jatuh: goresan busa tegak, nyambung dua arah. Balikannya warna linear + alpha."""
    A, C, D = pnoise(n, 11, 4, seed, .14), pnoise(n, 30, 3, seed + 1, .10), pnoise(n, 5, 3, seed + 2, .5); g = pnoise(n, 4, 3, seed + 3, .3); A = geser(A, g * n * .012, 0); H_ = pnoise(n, 64, 2, seed + 4, .05); busa = np.clip(ss(-.4, 1.9, A + .55 * C + .45 * H_) + .30 * ss(.6, 1.9, D + .5 * C), 0, 1)
    col = mixc((.30, .62, .60), (.93, .985, .97), busa); return col, np.clip(.30 + .62 * busa + .05 * D, .12, .96)


# ------------------------------------------------ plaza: muka cincin giok besar, perunggu, kulit genderang, prasasti, petak silang
KP = dict(muka=(.05, 8.55), perunggu=(8.70, 11.70), plat=(11.80, 13.30)); KQ = dict(genderang=(.1, 4.5, 13.45, 17.85), prasasti=(4.7, 7.7, 13.45, 17.85), silang=(7.9, 10.1, 13.45, 15.65), giok=(10.3, 17.9, 13.45, 17.85))      # baris (v), potongan (u0, u1, v0, v1)


def plaza(n=2048, seed=121):
    import os; s = n / PB; F = np.float32; Y, X = np.mgrid[0:n, 0:n].astype(F) / F(s); f32 = lambda *a, **k: pnoise(*a, **k).astype(F); N, W, M, B, G = f32(n, 7, 6, seed), f32(n, 3, 3, seed + 1), f32(n, 46, 4, seed + 2), f32(n, 210, 2, seed + 3), f32(n, 26, 4, seed + 4)
    Z = lambda: np.zeros((n, n), F); rel, metal, rough = Z(), Z(), (.80 + .05 * N).astype(F); col = mixc((.60, .56, .475), (.47, .44, .385), np.clip(.42 + .17 * N + .15 * W, 0, 1)).astype(F)
    def pot(k): x0, x1, v0, v1 = KQ[k]; q = (slice(round(v0 * s), round(v1 * s)), slice(round(x0 * s), round(x1 * s))); return q, X[q] - F(x0), Y[q] - F(v0), x1 - x0, v1 - v0
    a, b = pnoise(n, 3, 4, seed + 10), pnoise(n, 3, 4, seed + 11); A = geser(pnoise(n, 3, 6, seed + 12), a * n * .045, b * n * .045).astype(F); C = geser(pnoise(n, 6, 6, seed + 13), b * n * .03, a * n * .03).astype(F); D = geser(pnoise(n, 3, 3, seed + 14), a * n * .035, -b * n * .035).astype(F); del a, b
    gk = mixc((.215, .455, .345), (.42, .62, .50), ss(-1.5, 1.6, A + .45 * C)); susu = ss(.7, 2.2, D) * .5; gk = gk * (1 - susu[..., None]) + np.array((.58, .72, .60)) * susu[..., None]; urat = ss(.10, .0, np.abs(C + .25 * D)) * ss(-.1, 1.3, A) * .5; gk = (gk * (1 - urat[..., None]) + np.array((.17, .38, .29)) * urat[..., None]).astype(F); rg = (.22 + .06 * ss(-1, 1.5, C)).astype(F)
    # muka cincin: v 0 = tepi dalam, 8,5 = tepi luar. Bibir halus, garis emas, pita awan, lima baris butir
    p0, p1 = KP["muka"]; sl = np.s_[round(p0 * s):round(p1 * s)]; v = Y[sl] - F(p0); x = X[sl]; H = p1 - p0; e = np.minimum(v, H - v); col[sl] = gk[sl]; rough[sl] = rg[sl]; r_ = ss(0, .22, e) * .05
    em = ss(.80, .83, e) * ss(1.02, .99, e); em = np.maximum(em, ss(2.40, 2.43, v) * ss(2.56, 2.53, v)); turun = ss(1.02, 1.08, v) * ss(2.40, 2.34, v); r_ -= turun * .06; g = Z(); cy = p0 + 1.72; coret(g, s, [bulat(0, cy, .42), bulat(0, cy, .16)] + [ikal(q * .98, cy + .05, .33, q, ekor=1.5, naik=.6) for q in (-1, 1)] + [ikal(q * 1.50, cy - .28, .16, -q, ekor=1.2, naik=.3) for q in (-1, 1)], .064, (3.6, 5)); r_ += g[sl] * .085
    b0, b1 = 2.95, 7.12; J = 5; jr = (b1 - b0) / (J - 1) * .985; bt = np.zeros_like(x); ek = np.zeros_like(x)
    for j in range(J): u = (x + .5 * (j % 2)) % 1. - .5; w = v - b0 - .10 - j * jr; d = np.hypot(u, w); bt = np.maximum(bt, np.sqrt(np.clip(1 - (d / .315) ** 2, 0, 1))); t = np.arctan2(w, u); ek = np.maximum(ek, ss(.055, .02, np.abs(d - .20 - .13 * ((t / math.tau + .30) % 1))) * (d < .36))      # butir padi: bola + ekor melingkar tipis
    r_ += bt * .13 - ek * bt * .035; c = col[sl] * (1 - .20 * turun * (1 - g[sl]))[..., None]; c *= (1 - .26 * ss(.45, .0, bt) * ss(2.56, 2.75, v) * ss(H - 1.02, H - 1.15, v) + .13 * bt)[..., None]; em = em[..., None]; col[sl] = c * (1 - em) + KUNING * (.80 + .16 * N[sl])[..., None] * em; metal[sl] = em[..., 0] * .9; rough[sl] = rough[sl] * (1 - em[..., 0]) + .36 * em[..., 0]; rel[sl] = r_ + em[..., 0] * .03
    st = np.abs((x + 4.5) % 9 - 4.5); k = ss(.030, .008, st); rel[sl] -= k * .05; col[sl] *= (1 - .45 * k)[..., None]      # sambungan balok giok tiap 9 stud
    # perunggu: latar petir (kotak bersarang), cincin besar + ikal, dua pita butir
    lua = ss(-.6, 1.8, N + .6 * G)
    def logam(sl, tinggi, cekung):      # cekung 1 = kena patina hijau
        pt = np.clip(cekung * (.55 + .45 * lua[sl]) + .30 * ss(1.1, 2.3, G[sl] + .4 * N[sl]), 0, 1)[..., None]; td = np.clip(tinggi, 0, 1)[..., None]; c = mixc((.330, .205, .092), (.235, .150, .075), np.clip(.5 + .22 * N[sl], 0, 1)); c = c * (1 - td * .7) + np.array((.66, .455, .205)) * td * .7; col[sl] = c * (1 - pt * .8) + np.array((.085, .175, .145)) * pt * .8; metal[sl] = np.clip(.88 - .72 * pt[..., 0], 0, 1); rough[sl] = .40 + .30 * pt[..., 0] - .08 * td[..., 0] + .03 * M[sl]
    p0, p1 = KP["perunggu"]; sl = np.s_[round(p0 * s):round(p1 * s)]; v = Y[sl] - F(p0); x = X[sl]; H = p1 - p0; e = np.minimum(v, H - v); q = .36; lx, ly = (x / q) % 1 - .5, (v / q + .5 * (np.floor(x / q) % 2)) % 1 - .5; d = np.maximum(np.abs(lx), np.abs(ly)); lt = ss(.05, .0, np.abs(d - .40)) + ss(.05, .0, np.abs(d - .20)) * (1 - ((lx > 0) & (np.abs(ly) < .10))); dm = ss(.42, .45, e); g = Z(); cy = p0 + H / 2
    coret(g, s, [bulat(0, cy, .74), bulat(0, cy, .34)] + [ikal(z * 1.40, cy + .18, .36, z, ekor=1.4, naik=.5) for z in (-1, 1)] + [ikal(z * 1.36, cy - .52, .25, z, ekor=1.4, naik=-.3) for z in (-1, 1)] + [ikal(z * 1.98, cy - .10, .19, -z, ekor=1.0, naik=.3) for z in (-1, 1)], .115, (4.5, 4)); g = g[sl]; bersih = 1 - ss(.0, .25, kabur(np.pad(g, ((0, 0), (0, 0))), max(1, round(.06 * s)))) * .9; pt_ = np.abs((x + 2.25) % 4.5 - 2.25); sp = ss(.10, .07, np.abs(pt_ - 2.25)) * dm
    ub = (x / .30) % 1 - .5; bt = np.sqrt(np.clip(1 - (np.hypot(ub * .30, e - .30) / .105) ** 2, 0, 1)); tp = ss(.14, .10, e); rel[sl] = .06 * lt * dm * bersih + .15 * g * dm + .10 * bt + .07 * tp + .15 * sp + .03 * ss(.44, .38, e); logam(sl, np.maximum.reduce([g * dm, bt, tp * .7, sp, .35 * lt * dm * bersih]), dm * (1 - g) * (1 - .4 * lt * bersih) * (1 - sp))
    p0, p1 = KP["plat"]; sl = np.s_[round(p0 * s):round(p1 * s)]; v = Y[sl] - F(p0); e = np.minimum(v, p1 - p0 - v); k = ss(.11, .02, e); rel[sl] = .015 * N[sl] - .04 * ss(.035, .012, np.abs(e - .22)); logam(sl, k * .8 + .12 * ss(.3, 1.6, W[sl]), .28 * ss(.0, 1.5, N[sl]) + .5 * ss(.05, .0, np.abs(e - .22)))
    # kulit genderang: kulit gading, pusaran awan merah, paku emas keliling
    q, x, v, w, H = pot("genderang"); dx, dy = x - w / 2, v - H / 2; d = np.hypot(dx, dy); t = np.arctan2(dy, dx); c = mixc((.74, .62, .44), (.64, .51, .34), np.clip(.5 + .22 * N[q] + .5 * ss(1.0, 2.0, d), 0, 1)); lk = ss(.10, .16, d) * ss(1.24, 1.20, d); sp = (t / math.tau * 3 + 1.15 * np.log(np.maximum(d, .05))) % 1; mr = lk * ss(.30, .34, sp) * ss(.80, .76, sp); mr = np.maximum.reduce([mr, ss(1.30, 1.33, d) * ss(1.43, 1.40, d), ss(.12, .09, d)]); mr *= .86 + .10 * M[q]; c = c * (1 - mr[..., None]) + np.array((.36, .040, .028)) * mr[..., None]; ub = (t / math.tau * 30) % 1 - .5; pk = np.sqrt(np.clip(1 - (np.hypot(ub * math.tau * 1.92 / 30, d - 1.92) / .115) ** 2, 0, 1)); pm = (pk > .05)[..., None]; c = np.where(pm, KUNING * (.55 + .5 * pk[..., None]), c); col[q] = np.where((d < 2.10)[..., None], c, np.array((.26, .035, .025))); rel[q] = pk * .09; metal[q] = pm[..., 0] * .9; rough[q] = np.where(pm[..., 0], .36, .62)
    # prasasti: batu gelap, delapan huruf dari MaShanZheng (prasasti.npy, dibikin huruf.py), bingkai awan
    q, x, v, w, H = pot("prasasti"); e = np.minimum(np.minimum(x, w - x), np.minimum(v, H - v)); c = mixc((.185, .225, .24), (.115, .148, .165), np.clip(.42 + .17 * N[q], 0, 1)); hr = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prasasti.npy")); hh, hw = hr.shape; ix, iy = np.clip(((x - .42) / (w - .84) * hw).astype(int), 0, hw - 1), np.clip(((v - .55) / (H - 1.10) * hh).astype(int), 0, hh - 1); g = hr[iy, ix] / 255. * (e > .30); em = g; c = c * (1 - em[..., None]) + np.array((.90, .62, .22)) * (.86 + .12 * M[q])[..., None] * em[..., None]; ln = np.maximum(ss(.035, .012, np.abs(e - .16)), ss(.028, .010, np.abs(e - .27))); c = c * (1 - .5 * ln[..., None]) + np.array((.50, .54, .52)) * .5 * ln[..., None]; col[q] = c; rel[q] = -.05 * g + .035 * ln; metal[q] = em * .35; rough[q] = .62 - .12 * em + .04 * N[q]
    # petak silang di pertemuan pita lantai: gelap, cincin giok kecil bertepi emas
    q, x, v, w, H = pot("silang"); d = np.hypot(x - w / 2, v - H / 2); e = np.minimum(np.minimum(x, w - x), np.minimum(v, H - v)); c = mixc((.19, .225, .235), (.13, .16, .175), np.clip(.42 + .17 * N[q], 0, 1)); jd = ss(.37, .39, d) * ss(.72, .70, d); em = np.maximum(ss(.29, .31, d) * ss(.38, .36, d), ss(.71, .73, d) * ss(.80, .78, d)); g = Z(); x0, _, v0, _ = KQ["silang"]; coret(g, s, [ikal(x0 + w / 2 + i * .80, v0 + H / 2 + j * .74, .15, i * j, ekor=.9, naik=.3) for i in (-1, 1) for j in (-1, 1)], .040); g = g[q]; c = c * (1 - .55 * g[..., None]) + np.array((.45, .47, .45)) * .55 * g[..., None]; c = c * (1 - jd[..., None]) + gk[q] * jd[..., None]; c = c * (1 - em[..., None]) + KUNING * .85 * em[..., None]; k = ss(.05, .015, e); col[q] = c * (1 - .6 * k)[..., None]; rel[q] = g * .05 + jd * .03 + em * .03 - k * .07 - .05 * ss(.03, .012, np.abs(e - .14)); metal[q] = em * .9; rough[q] = .66 - .40 * jd - .28 * em
    q, x, v, w, H = pot("giok"); col[q] = gk[q]; rough[q] = rg[q]; rel[q] = 0      # giok polos buat lantai lingkaran formasi
    h = ((.30 * N + .16 * M + .08 * B) * F(s / 57) * F(.45) + rel * F(s)).astype(F); col = rias(np.clip(col, 0, 1) * (1 + .018 * M + .014 * B)[..., None], rel * F(s), s, .5, .26); return np.clip(col, 0, 1), normal(h, .85), np.clip(rough, .16, .95), np.clip(metal, 0, 1)


def pusar(n=2048, seed=131):
    """seperempat lantai arena duel (pojok kiri bawah = pusat, jari-jari MR). Polanya sama tiap 90 derajat, jadi empat potong nyambung: delapan arus awan yang muter ke luar."""
    s = n / MR; F = np.float32; Y, X = ((np.mgrid[0:n, 0:n] + .5) / s).astype(F); r, th = np.hypot(X, Y), np.arctan2(Y, X); dekat = ss(1.6, .0, np.minimum(X, Y)).astype(F)
    def no(c, o, q): a = pnoise(n, c, o, seed + q); b = (a + a.T) / 2; a = a * (1 - dekat) + b * dekat * 1.25; return (a / a.std()).astype(F)
    N, W, M, B, G = no(6, 6, 0), no(3, 3, 1), no(44, 4, 2), no(200, 2, 3), no(24, 4, 4); A, C, D = no(4, 6, 5), no(8, 6, 6), no(4, 3, 7); acak = .016 * M + .008 * B; pita = lambda a, b, l=.02: ss(-l, l, r - a) * ss(-l, l, b - r)
    terang, tua = mixc((.60, .56, .475), (.47, .44, .385), np.clip(.42 + .17 * N + .15 * W, 0, 1)), mixc((.17, .205, .215), (.115, .145, .16), np.clip(.45 + .2 * N + .12 * W, 0, 1)); gk = mixc(GIOK1, GIOK2, ss(-1.5, 1.6, A + .45 * C)); susu = ss(.7, 2.2, D) * .5; gk = gk * (1 - susu[..., None]) + np.array((.56, .70, .58)) * susu[..., None]
    # arus: f = letak di dalam satu lengan (0..1), lengannya melintir makin ke luar. Tepi depannya bergulung (jambul awan)
    R0, R1 = 3.55, 12.35; q = np.clip((r - R0) / (R1 - R0), 0, 1); f = (th / math.tau * 8 - 1.55 * q ** .80 + .055 * np.sin(q * 9.5)) % 1; lebar = math.tau * r / 8; d0 = np.minimum(f, 1 - f) * lebar; isi = pita(R0, R1); hidup = ss(0, .10, q) * ss(1., .93, q)
    putih = ss(.02, .06, f * lebar) * ss(.0, .05, (.50 - f) * lebar) * isi; garis = np.zeros_like(r)      # separuh lengan batu terang, separuh gelap beralur
    for k in (.60, .70, .80, .90): garis = np.maximum(garis, ss(.060, .025, np.abs(f - k) * lebar) * hidup * ss(k - .55, k - .35, q * 1.2 + .02))
    tepi = ss(.055, .025, np.abs(f - .50) * lebar) * isi; kn = np.maximum.reduce([pita(1.02, 1.18), pita(2.72, 2.90), pita(3.38, 3.55), pita(12.35, 12.53), pita(15.05, 15.20)]); kn = np.maximum(kn, ss(.075, .045, d0) * isi)
    g = np.zeros((n + 600, n + 600), F); k_ = 300 / s; L = []      # ikal awan di ujung tiap lengan + pita awan di lingkaran luar. Kanvasnya lebih lebar, jadi yang kepotong sumbu nyambung
    def putar_(P, a, R): c, z = math.cos(a), math.sin(a); return [(R * c + x * z + y * c, R * z - x * c + y * z) for x, y in P]
    for i in range(-2, 11):
        a = i * math.tau / 32
        if i % 2 == 0: L += putar_([bulat(0, 0, .52), bulat(0, 0, .20)], a, 13.80)
        else: L += putar_([ikal(z * .62, .06, .36, z, ekor=1.5, naik=.6) for z in (-1, 1)] + [ikal(z * 1.12, -.26, .19, -z, ekor=1.2, naik=.3) for z in (-1, 1)], a, 13.80)
    for i in range(-1, 4):
        for qq, u, ge in ((.80, .62, .25), (.60, .46, .24), (.42, .32, .24)): a = (i + ge + 1.55 * qq ** .80 - .055 * math.sin(qq * 9.5)) * math.tau / 8; L += putar_([ikal(0, 0, u, -1, ekor=1.6, naik=.5), ikal(u * 1.55, -u * .55, u * .55, -1, ekor=1.2, naik=.3)], a, R0 + qq * (R1 - R0))
    for x, y in L:
        x, y = np.asarray(x) + k_, np.asarray(y) + k_
        if x.min() > .3 and y.min() > .3 and max(x.max(), y.max()) < (n + 600) / s - .3: coret(g, s, [(x, y)], .066)
    g = g[300:300 + n, 300:300 + n]; gl = pita(12.53, 15.05); lis = np.maximum(pita(2.90, 3.38), pita(15.20, 17)); jade = pita(1.18, 2.72); ga = g * np.maximum(putih, gl)
    sb = lambda st, o=0: np.abs((np.degrees(th) - o + st / 2) % st - st / 2) * math.pi / 180 * r; nat = np.maximum.reduce([ss(.040, .012, sb(15) + acak * .4) * pita(15.20, 17), ss(.040, .012, sb(22.5, 11.25) + acak * .4) * pita(12.53, 15.05), ss(.040, .012, sb(45, 22.5) + acak * .4) * pita(2.9, 3.38), ss(.030, .008, np.abs(r - 7.9) + acak * .4) * isi * .8])
    mk = np.maximum(putih, lis)[..., None]; col = tua * (1 - mk) + terang * mk; col = col * (1 - jade[..., None]) + gk * jade[..., None]; tint = 1 + .10 * np.sin(np.floor(np.degrees(th) / 15) * 7.7 + 1.3) * pita(15.2, 17); col *= (tint * (1 + .022 * B + .024 * M))[..., None]
    col = col * (1 - .42 * (garis + g * gl)[..., None]) + np.array((.50, .52, .48)) * .42 * (garis + g * gl)[..., None]; col = col * (1 - .40 * (g * putih)[..., None]) + np.array((.30, .30, .28)) * .40 * (g * putih)[..., None]; kun = KUNING * (.80 + .16 * np.clip(.5 + .3 * N, 0, 1))[..., None]; col = col * (1 - kn[..., None]) + kun * kn[..., None]; col *= (1 - .72 * nat)[..., None]
    but = np.zeros_like(r)
    for j, rr in enumerate((1.60, 2.28)): u = (th / (math.pi / 2) * (4, 6)[j] + .5) % 1 - .5; but = np.maximum(but, np.sqrt(np.clip(1 - (np.hypot(u * (math.pi / 2) / (4, 6)[j] * rr, r - rr) / .20) ** 2, 0, 1)))
    rel = putih * .035 + garis * .05 + g * gl * .06 - g * putih * .05 + kn * .022 + lis * .03 + but * .08 * jade - nat * .07; aus = ss(1.0, 2.4, G + .35 * M) * (1 - jade) * (1 - kn); gores = ss(.028, .0, np.abs(pnoise(n, 9, 2, seed + 30))) * ss(.6, 1.5, pnoise(n, 5, 2, seed + 31)) * (1 - jade); gores = gores * ss(.5, 1.4, np.minimum(X, Y))      # goresan bekas duel
    h = (.34 * N + .16 * M + .08 * B) * F(s / 57) * (1 - .7 * jade) * (1 - .8 * kn) + (rel - gores * .022 - aus * .02) * F(s); col = rias(np.clip(col, 0, 1), rel * F(s), s, .5, .24); col *= (1 - .10 * aus - .16 * gores)[..., None]; rough = .74 + .05 * N - .10 * ss(-.4, 1.4, W); rough = rough * (1 - jade) + .26 * jade; rough = rough * (1 - kn) + .38 * kn + .25 * nat
    H = [np.clip(col, 0, 1), normal_tepi(h, .8), np.clip(rough, .16, .92), np.clip(kn * (1 - nat) * .9, 0, 1)]
    for a in H: k = r > MR + .06; q = max(2, n // 128); a[:, -q:][k[:, -q:]] = np.broadcast_to(a[:, :1], a[:, -q:].shape)[k[:, -q:]]; a[-q:][k[-q:]] = np.broadcast_to(a[:1], a[-q:].shape)[k[-q:]]
    return H
