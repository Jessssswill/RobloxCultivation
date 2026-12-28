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
