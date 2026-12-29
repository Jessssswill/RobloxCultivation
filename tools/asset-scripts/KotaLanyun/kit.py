"""Modul Kota Lanyun. Semua dipasang lewat put(), jadi satu mesh dipakai berkali-kali."""
from klib import *
import bpy


# ------------------------------------------------ bagian kecil
def m_column(mb, h=14, r=.95):
    mb.box(0, 0, 0, 3.1, 3.1, .5, "carve", .1); mb.lathe([(1.45, .5), (1.62, .85), (1.35, 1.25), (1.12, 1.35)], 12, "carve")
    mb.lathe([(r, 1.3), (r * 1.03, h * .4), (r * .9, h)], 12, "red")
    mb.lathe([(r * 1.1, 1.35), (r * 1.1, 1.75)], 12, "gold", cap=True); mb.lathe([(r * 1.0, h - 1.5), (r * 1.06, h - 1.4), (r * 1.06, h - .5), (r * .98, h - .4)], 12, "gold", cap=False)


def m_dougong(mb, s=1.):
    """siku penyangga atap: tiga lapis, makin ke atas makin lebar."""
    z = 0
    for i, L in enumerate((1.0, 2.9, 4.2)):
        if i == 0: mb.box(0, 0, 0, 1.25 * s, 1.25 * s, .7 * s, "teal", top=(1.25, 1.25)); z = .7 * s; continue
        mb.box(0, 0, z, L * s, .5 * s, .55 * s, "teal", .08); mb.box(0, 0, z, .5 * s, L * 1.15 * s, .55 * s, "teal", .08)
        for x, y in ((L / 2 - .25, 0), (-L / 2 + .25, 0), (0, L * .575 - .25), (0, -L * .575 + .25), (0, 0)):
            mb.box(x * s, y * s, z + .55 * s, .72 * s, .72 * s, .42 * s, "ivory", top=(1.18, 1.18))
        z += .97 * s
    mb.box(0, -2.9 * s, z - 1.35 * s, .34 * s, 1.6 * s, .3 * s, "gold")


def m_infill(mb, w=10, h=2.6):
    """papan di antara siku atap (gongyanbi): bidang merah, lis emas."""
    mb.box(0, 0, 0, w, .3, h + .3, "red")
    for s in (-1, 1): mb.box(s * w / 4, -.17, h * .2, w * .26, .06, h * .55, "teal"); mb.box(s * w / 4, -.2, h * .42, w * .12, .06, h * .11, "gold")


def pingzuo(M, a, b, h, zone, dg=.8, step=8.6):
    """tumpuan balkon: dinding merah + lis + deretan siku. M = sisi bawah lantai balkon."""
    put(cached(f"Tumpuan_{a:.0f}x{b:.0f}", lambda mb: (mb.box(0, 0, -h, 2 * a, 2 * b, h, "red"), mb.box(0, 0, -h * .5, 2 * a + .5, 2 * b + .5, .5, "teal"), mb.box(0, 0, -.5, 2 * a + .7, 2 * b + .7, .5, "wood_l"))), M, zone)
    d = cached(f"Dougong_{dg:.1f}", m_dougong, dg)
    for r, L, D in ((0, a, b), (180, a, b), (90, b, a), (-90, b, a)):
        n = max(2, round(2 * L / step)); [put(d, M @ RZ(r) @ T(-L + 2 * L * (i + .5) / n, -D - .2, -2.64 * dg), zone) for i in range(n)]


def m_beam(mb, w=10):
    mb.box(0, 0, 0, w, 1.0, 1.7, "teal", .12); mb.box(0, 0, 1.7, w, 1.35, .35, "ivory")
    for y in (-.53, .53):
        mb.box(0, y, .28, w * .34, .08, 1.15, "gold"); mb.box(0, y * 1.06, .42, w * .30, .06, .87, "teal")
        for sx in (-1, 1): mb.box(sx * w * .33, y, .28, .28, .08, 1.15, "gold"); mb.box(sx * w * .40, y, .28, .28, .08, 1.15, "gold")
        mb.box(0, y, 0.02, w, .06, .12, "gold"); mb.box(0, y, 1.56, w, .06, .12, "gold")


def lattice(mb, x, z, w, h, y, kind=0, t=.13, mt="wood"):
    """kisi jendela, 3 pola: petak lapis, awan-lingkar, belah ketupat."""
    d = .16
    def bar(x0, z0, x1, z1):
        L = math.hypot(x1 - x0, z1 - z0); a = math.degrees(math.atan2(z1 - z0, x1 - x0))
        mb.box(0, 0, -t / 2, L, d, t, mt, M=Matrix.Translation(((x0 + x1) / 2, y, (z0 + z1) / 2)) @ RY(-a))
    X0, X1, Z0, Z1 = x - w / 2, x + w / 2, z, z + h
    for a in ((X0, Z0, X1, Z0), (X0, Z1, X1, Z1), (X0, Z0, X0, Z1), (X1, Z0, X1, Z1)): bar(*a)
    if kind == 0:
        for i in range(1, 4): bar(X0 + w * i / 4, Z0, X0 + w * i / 4, Z1)
        n = max(3, int(h / 1.1))
        for i in range(1, n): bar(X0, Z0 + h * i / n, X1, Z0 + h * i / n)
    elif kind == 1:   # lingkaran = motif sembilan cincin
        cx, cz, r = x, z + h / 2, min(w, h) * .40; P = [(cx + math.cos(TAU * i / 12) * r, cz + math.sin(TAU * i / 12) * r) for i in range(13)]
        for a, b in zip(P, P[1:]): bar(*a, *b)
        bar(cx, Z0, cx, cz - r); bar(cx, cz + r, cx, Z1); bar(X0, cz, cx - r, cz); bar(cx + r, cz, X1, cz)
        q = r * .55
        for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)): bar(cx + sx * q * .3, cz + sz * q, cx + sx * q, cz + sz * q * .3); bar(cx + sx * r * .7, cz + sz * r * .7, X1 if sx > 0 else X0, Z1 if sz > 0 else Z0)
    else:
        n = 3
        for i in range(-n, n + 1):
            for s in (1, -1):
                x0 = x + i * w / n; pts = []
                for zt in (0, 1):
                    xx = x0 + s * (zt - .5) * h * .8; pts.append((xx, Z0 + zt * h))
                (xa, za), (xb, zb) = pts
                def clip(xa, za, xb, zb):
                    for lim, g in ((X0, 1), (X1, -1)):
                        if (xa - lim) * g < 0 and (xb - lim) * g < 0: return None
                        if (xa - lim) * g < 0: k = (lim - xa) / (xb - xa); za += (zb - za) * k; xa = lim
                        if (xb - lim) * g < 0: k = (lim - xb) / (xa - xb); zb += (za - zb) * k; xb = lim
                    return xa, za, xb, zb
                c = clip(xa, za, xb, zb)
                if c: bar(*c)


def m_door(mb, w=8, h=11, kind=1):
    n = 4; lw = w / n
    mb.box(0, .25, 0, w, .12, h, "paper"); mb.box(0, 0, 0, w + .4, .7, .5, "wood"); mb.box(0, 0, h - .3, w + .4, .7, .5, "wood")
    for i in range(n):
        x = -w / 2 + lw * (i + .5)
        for sx in (-1, 1): mb.box(x + sx * (lw / 2 - .14), 0, .4, .28, .42, h - .6, "red", .05)
        mb.box(x, .05, .5, lw - .5, .22, h * .30, "red"); mb.box(x, -.08, .9, lw - 1.0, .1, h * .30 - .8, "gold"); mb.box(x, -.12, 1.0, lw - 1.2, .1, h * .30 - 1.0, "red")
        mb.box(x, 0, h * .30 + .5, lw - .3, .36, .3, "red"); lattice(mb, x, h * .30 + .9, lw - .5, h * .7 - 1.8, 0, kind, mt="wood")


def m_window(mb, w=8, h=11, kind=0, low="wood_l"):
    mb.box(0, .25, h * .34, w, .12, h * .66, "paper"); mb.box(0, .05, 0, w, .5, h * .32, low, .06)
    for i in range(int(w / 2)): mb.box(-w / 2 + 1 + i * 2, -.25, .4, 1.5, .12, h * .32 - .8, "wood")
    mb.box(0, -.1, h * .32, w + .3, .9, .35, "wood", .08); mb.box(0, 0, h - .3, w + .3, .7, .5, "wood")
    n = 3 if w > 6 else 2; lw = w / n
    for i in range(n): lattice(mb, -w / 2 + lw * (i + .5), h * .36, lw - .25, h * .60, 0, kind)


def m_shopfront(mb, w=8, h=11):
    """lantai bawah kebuka: meja jualan, rak isi barang, tirai pendek (noren gaya Tiongkok)."""
    mb.box(0, 4.6, 0, w, .3, h, "wood"); mb.box(0, 0, h - .3, w + .3, .7, .5, "wood")
    mb.box(0, .2, 0, w - 1.2, 2.2, 3.1, "wood_l", .1); mb.box(0, .1, 3.1, w - .8, 2.8, .35, "wood", .08)
    rnd = random.Random(int(w * 10))
    for i in range(6):
        x = -w / 2 + 1.3 + i * (w - 2.4) / 5; k = i % 3
        if k == 0: mb.lathe([(.4, 3.45), (.62, 3.9), (.5, 4.5), (.28, 4.7), (.36, 4.85)], 8, "jade", Matrix.Translation((x, .1, 0)))
        elif k == 1: mb.box(x, 0, 3.45, .95, 1.3, .5, "goods", .08); mb.box(x, 0, 3.95, .75, 1.0, .22, "cl_red")
        else: mb.lathe([(.55, 3.45), (.6, 3.75)], 8, "wood"); [mb.lathe([(.05, 3.7), (.24, 3.9), (.05, 4.1)], 6, "goods", Matrix.Translation((x + rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0))) for _ in range(4)]
    for z in (4.2, 6.4, 8.4):
        mb.box(0, 4.0, z, w - .6, 1.0, .18, "wood_l")
        for i in range(7): x = -w / 2 + .9 + i * (w - 1.8) / 6; mb.lathe([(.3, z + .18), (.42, z + .6), (.3, z + 1.05), (.16, z + 1.2)], 7, ("jade", "goods", "ivory", "teal")[int(z * 3 + i) % 4], Matrix.Translation((x, 4.0, 0)))
    mb.box(0, 4.3, h - 2.6, w * .5, .1, .6, "glow")
    for i in range(4): x = -w / 2 + w * (i + .5) / 4; mb.box(x, -.1, h - 2.7, w / 4 - .16, .07, 2.4, "cl_blue")


def m_rail(mb, w=8, h=2.7):
    for sx in (-1, 1): mb.box(sx * w / 2, 0, 0, .5, .5, h + .5, "red", .06); mb.lathe([(.18, h + .5), (.34, h + .75), (.1, h + 1.1)], 8, "gold", Matrix.Translation((sx * w / 2, 0, 0)))
    mb.box(0, 0, h - .2, w, .42, .32, "red", .06); mb.box(0, 0, .25, w, .3, .25, "red"); mb.box(0, 0, h * .66, w, .24, .2, "red")
    n = 4; lw = w / n
    for i in range(n): lattice(mb, -w / 2 + lw * (i + .5), .5, lw - .1, h * .66 - .5, 0, 2 if i % 2 else 0, .1, "red")


def m_balustrade(mb, w=8, h=2.6):
    """pagar batu: tiang kepala awan + panel berlubang cincin."""
    mb.box(-w / 2, 0, 0, .95, .95, h + .3, "carve", .1); mb.lathe([(.45, h + .3), (.3, h + .5), (.56, h + .85), (.5, h + 1.3), (.12, h + 1.7)], 10, "carve", Matrix.Translation((-w / 2, 0, 0)))
    W = w - .95; mb.box(0, 0, 0, W, .62, .5, "carve"); mb.box(0, 0, h - .55, W, .62, .5, "carve", .1); mb.box(0, 0, h - 1.0, W, .34, .16, "carve")
    for i in range(3):
        x = -W / 2 + W * (i + .5) / 3; mb.box(x + W / 6, 0, .5, .3, .4, h - 1.0, "carve"); r = (h - 1.5) / 2 + .05
        mb.tube([(x + math.cos(TAU * k / 12) * r, 0, .5 + r + math.sin(TAU * k / 12) * r) for k in range(13)], .15, 5, "carve")
        for sx in (-1, 1): mb.box(x + sx * (r + .28), 0, .5, .35, .28, h - 1.45, "carve")


def m_step(mb, w=10, n=5, rise=.8, run=1.35):
    for i in range(n): mb.box(0, i * run + run / 2 + .1, 0, w, run + .25, (i + 1) * rise, "stone", .07)


def m_base(mb, w=10, h=4.):
    """potongan xumizuo (alas berpinggang), sisi depan -Y, dalam 2."""
    mb.box(0, 1, 0, w, 2.7, h * .14, "carve", .08); mb.box(0, 1, h * .14, w, 2.3, h * .12, "carve", .08); mb.box(0, 1.1, h * .26, w, 1.7, h * .44, "stone")
    mb.box(0, 1, h * .70, w, 2.4, h * .12, "carve", .08); mb.box(0, 1, h * .82, w, 2.9, h * .18, "carve", .1)
    for i in range(3): x = -w / 2 + w * (i + .5) / 3; mb.curl(Matrix.Translation((x, .18, h * .30)), h * .13, "carve", w=h * .035, n=10); mb.box(x + w / 6, .3, h * .26, .3, .4, h * .44, "carve")


def m_wall(mb, w=16, h=16, seed=0):
    """dinding penahan teras: balok batu beneran, tiap ukurannya beda dikit."""
    rnd = random.Random(seed); z = 0; mb.box(0, 1.5, 0, w, 1.6, h, "stone_d")
    while z < h - 1.4:
        rh = rnd.choice((1.7, 2.1, 2.5)); rh = min(rh, h - 1.2 - z); x = -w / 2
        while x < w / 2 - .1:
            bw = min(rnd.uniform(2.4, 4.8), w / 2 - x); bw = bw if w / 2 - x - bw > 1 else w / 2 - x
            mb.box(x + bw / 2, .55 + rnd.uniform(-.14, .14) + z * .012, z, bw - .12, 1.2, rh - .1, "stone" if rnd.random() < .72 else "stone_d", .14); x += bw
        z += rh
    mb.box(0, .6, h - 1.25, w, 1.9, .55, "carve", .1); mb.box(0, .5, h - .7, w, 2.4, .7, "carve", .12)


def bi(mb, R, r, t, seg=96, gap=None, dots=True, rim=None, muka=.36, baris=4):
    """cincin giok 'bi' berdiri (bidang XZ), pusat di (0,0,0). gap=(a0,a1) derajat = bagian yang patah.
    muka = letak bidang berbutir (x tebal). Kalau cincinnya nempel di tembok, bidang ini wajib di depan muka tembok."""
    rim = rim or (R - r) * .11; a0, a1 = (gap[1], gap[0] + 360) if gap else (0, 360); n = int(seg * (a1 - a0) / 360); full = gap is None
    prof = [(r, -t * .42), (r, -t * .5), (r + rim, -t * .5), (r + rim * 1.35, -t * muka), (R - rim * 1.35, -t * muka), (R - rim, -t * .5), (R, -t * .5), (R + rim * .12, -t * .42)]
    prof = prof + [(a, -b) for a, b in reversed(prof)]; k = len(prof); v = []; f = []
    for i in range(n + (0 if full else 1)):
        a = math.radians(a0 + (a1 - a0) * i / n); jag = 0
        for j, (rr, y) in enumerate(prof):
            aa = a
            if not full and i in (0, n): aa += (.030 * math.sin(j * 2.1 + i) + .018 * math.sin(j * 5.3)) * (1 if i else -1)
            v.append((math.cos(aa) * rr, y, math.sin(aa) * rr))
    for i in range(n):
        i2 = (i + 1) % n if full else i + 1
        for j in range(k): j2 = (j + 1) % k; f.append((i * k + j, i * k + j2, i2 * k + j2, i2 * k + j))
    if not full: f += [tuple(reversed(range(k))), tuple(range(n * k, n * k + k))]
    mb.add(v, f, "jade")
    if dots:   # pola butir (guwen) khas cincin bi
        band = (R - rim * 1.5) - (r + rim * 1.5); rows = max(baris, int(band / (rim * 1.25))); dr = band / rows; s = dr * .30
        for q in range(rows):
            rr = r + rim * 1.5 + dr * (q + .5); m = max(12, int(TAU * rr / dr * .92))
            for i in range(m):
                d = 360 * (i + .5 * (q % 2)) / m
                if gap and gap[0] - 1.5 < d < gap[1] + 1.5: continue
                a = math.radians(d)
                for sg in (-1, 1): mb.lathe([(s, 0), (s * .86, s * .42), (s * .5, s * .7), (0.01, s * .8)], 8, "jade", Matrix.Translation((math.cos(a) * rr, sg * t * muka, math.sin(a) * rr)) @ RX(90 if sg < 0 else -90), cap=False)
    for rr in (R - rim * 1.62, r + rim * 1.62):     # lis emas di dua sisi
        m = int(n)
        for sg in (-1, 1):
            q = [(math.cos(math.radians(a0 + (a1 - a0) * i / m)) * a, sg * t * e, math.sin(math.radians(a0 + (a1 - a0) * i / m)) * a) for i in range(m + 1) for a, e in ((rr - rim * .16, muka - .01), (rr - rim * .13, muka + min(.04, (.5 - muka) * .3)), (rr + rim * .13, muka + min(.04, (.5 - muka) * .3)), (rr + rim * .16, muka - .01))]
            F = [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(m) for k in range(3)]; mb.add(q, F if sg > 0 else [x[::-1] for x in F], "gold")
    return dict(angle=40)


def bordir(mb, kain, cx, cz, r, w, mt, n=36):
    """cincin bordiran: pita rata yang nempel ngikutin lipatan kain. Jangan pakai tube: sisi pipanya jadi piksel gelap putus-putus di normal map."""
    p = [(cx + math.cos(TAU * k / n) * q, cz + math.sin(TAU * k / n) * q) for k in range(n) for q in (r - w, r + w)]
    mb.add([(x, kain(x, z) - .06, z) for x, z in p], [(k * 2 + 1, (k * 2 + 3) % (2 * n), (k * 2 + 2) % (2 * n), k * 2) for k in range(n)], mt)
def lipat(f, n, x0, x1, tiga=False):
    """kedalaman kain di (x, i). tiga = dihitung per segitiga (belahan dari (i+1, x0) ke (i, x1)): wajib buat kain selebar satu petak,
    kalau nggak bordirannya tenggelam di lipatan. Kain yang petaknya udah dibagi-bagi (panji gerbang) pakai lengkung biasa."""
    def y(x, i):
        j = min(n - 1, max(0, int(i))); a, b = i - j, (x - x0) / (x1 - x0); p, q, r, s = f(x0, j), f(x1, j), f(x0, j + 1), f(x1, j + 1)
        if not tiga: return (p * (1 - b) + q * b) * (1 - a) + (r * (1 - b) + s * b) * a
        return p + a * (r - p) + b * (q - p) if a + b < 1 else s + (1 - a) * (q - s) + (1 - b) * (r - s)
    return y


def m_longbanner(mb, w=5.2, h=19):
    """panji panjang gerbang, lambang tiga cincin."""
    # KAIN: satu lapis menghadap depan. Dua lapis yang nempel bikin bake kena sisi belakang yang gelap (belang kotak). Lipatannya juga
    # harus sama dengan kain ringan di game.py, kalau lebih rapat selisihnya jadi belang segitiga di normal map.
    mb.tube([(-w / 2 - .7, -.5, 0), (w / 2 + .7, -.5, 0)], .22, 8, "gold"); n = 6; f = lambda x, i: -.5 - .16 * math.sin(i * 1.4 + x); XS = [w * q for q in (-.5, -.3, -.1, 0, .1, .3, .5)]
    kr, kn = lipat(f, n, -w / 2, 0), lipat(f, n, 0, w / 2); y = lambda x, i: (kr if x < 0 else kn)(x, i)
    for X, mt in ((XS[:2], "gold"), (XS[1:6], "cl_blue"), (XS[5:], "gold")):
        v = [(x, y(x, i), -h * i / n - (1.6 * (1 - abs(x) / (w / 2)) if i == n else 0)) for i in range(n + 1) for x in X]; q = len(X)
        mb.add(v, [(i * q + j, i * q + q + j, i * q + q + j + 1, i * q + j + 1) for i in range(n) for j in range(q - 1)], mt)
    kain = lambda x, z: y(x, -z * n / h)
    for q, r in enumerate((1.25, .95, .7)): bordir(mb, kain, 0, -4.2 - q * 3.6, r, .13, "gold")


# ------------------------------------------------ lampu, props
def m_lantern(mb, r=1.):
    mb.lathe([(r * .45, -r * 1.05), (r * .82, -r * .8), (r, 0), (r * .82, r * .8), (r * .45, r * 1.05)], 12, "glow")
    for i in range(12): a = TAU * i / 12; mb.tube([(math.cos(a) * q * 1.02, math.sin(a) * q * 1.02, z) for q, z in ((r * .45, -r * 1.05), (r * .82, -r * .8), (r, 0), (r * .82, r * .8), (r * .45, r * 1.05))], r * .035, 4, "cl_red")
    for z in (-1.25, 1.0): mb.lathe([(r * .5, r * z), (r * .5, r * (z + .22))], 10, "gold")
    mb.tube([(0, 0, r * 1.2), (0, 0, r * 2.1)], r * .05, 4, "wood"); mb.lathe([(r * .06, -r * 2.6), (r * .22, -r * 1.6), (r * .1, -r * 1.25)], 6, "cl_red")


def m_lamppost(mb):
    """lampu batu jalan: atap awan kecil, kotak cahaya."""
    mb.box(0, 0, 0, 2.6, 2.6, .6, "carve", .12); mb.box(0, 0, .6, 1.9, 1.9, .5, "carve", .1, top=(.75, .75)); mb.lathe([(.55, 1.1), (.42, 1.6), (.42, 5.4), (.62, 5.8)], 8, "stone")
    mb.box(0, 0, 5.8, 2.2, 2.2, .35, "carve", .08); mb.box(0, 0, 6.15, 1.35, 1.35, 1.9, "glow")
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): mb.box(i * .78, j * .78, 6.15, .28, .28, 1.95, "wood")
    o = len(mb.v); roof(mb, 1.75, 1.75, 1.3, lift=.55, flare=.35, row=.5, tile="tile", thick=.16, orn=.12, rafters=False, nd=3, ends=False, ks=.27)
    mb.v[o:] = [(x, y, z + 8.05) for x, y, z in mb.v[o:]]


def m_banner(mb, h=13, col="cl_blue"):
    mb.box(0, 0, 0, 1.3, 1.3, .8, "carve", .1); mb.lathe([(.2, .8), (.15, h)], 7, "wood"); mb.box(.95, 0, h - .6, 2.5, .18, .2, "wood"); mb.lathe([(.12, h), (.3, h + .3), (.04, h + .9)], 7, "gold")
    n = 4; v = [(x + 1.05 + .12 * math.sin(i * 1.8), .18 * math.sin(i * 1.6 + x), h - .7 - i * (h * .6) / n) for i in range(n + 1) for x in (-.85, .85)]
    mb.add(v, [(i * 2 + 2, i * 2 + 3, i * 2 + 1, i * 2) for i in range(n)], col)
    y = lipat(lambda a, i: .18 * math.sin(i * 1.6 + a), n, -.85, .85, True)
    for i in range(1, 5): bordir(mb, lambda x, z: y(x - 1.05, (h - .7 - z) * n / (h * .6)), 1.05, h - 1.2 - i * h * .115, .42, .075, "cl_iv" if col != "cl_iv" else "cl_blue")      # kain putih: cincinnya biru, kalau putih juga kebacanya penyok


def m_jar(mb): mb.lathe([(.7, 0), (1.15, .7), (1.2, 1.4), (.8, 2.1), (.62, 2.25), (.78, 2.5)], 12, "teal"); mb.lathe([(.74, 2.5), (.6, 2.75), (.1, 2.9)], 12, "cl_red")
def m_crate(mb):
    mb.box(0, 0, 0, 2.4, 2.4, 2.2, "wood_l")
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): mb.box(i * 1.1, j * 1.1, -.02, .4, .4, 2.3, "wood", .05)
    for z in (0, 1.95): mb.box(0, -1.2, z, 2.4, .2, .3, "wood"); mb.box(0, 1.2, z, 2.4, .2, .3, "wood"); mb.box(1.2, 0, z, .2, 2.4, .3, "wood"); mb.box(-1.2, 0, z, .2, 2.4, .3, "wood")


def m_basket(mb):
    rnd = random.Random(4); mb.lathe([(.8, 0), (1.15, .5), (1.2, 1.0), (1.28, 1.05), (1.05, 1.0)], 12, "wood_l")
    for _ in range(14): a, r = rnd.uniform(0, TAU), rnd.uniform(0, .8); mb.lathe([(.05, -.3), (.32, 0), (.05, .3)], 6, "goods", Matrix.Translation((math.cos(a) * r, math.sin(a) * r, 1.1 + rnd.uniform(0, .25))))


def m_stall(mb, col="cl_red"):
    """lapak: empat tiang bambu, kain melengkung dua warna."""
    for i, j, h in ((-1, -1, 7), (1, -1, 7), (1, 1, 8.8), (-1, 1, 8.8)): mb.lathe([(.18, 0), (.15, h)], 7, "wood_l", Matrix.Translation((i * 4.2, j * 2.4, 0)))
    n, m = 12, 6
    for k in range(n):
        v = [(-5 + 10 * (k + a) / n, -3.6 + 6.8 * j / m, 7 + 1.9 * j / m - .5 * math.sin(math.pi * j / m) - .22 * math.sin(math.pi * ((k + a) % 3) / 3)) for j in range(m + 1) for a in (0, 1)]
        F = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(m)]; mt = col if k % 2 else "cl_iv"; mb.add(v, F, mt)
        x = -5 + 10 * (k + .5) / n; w = 5 / n; mb.add([(x - w, -3.6, 7), (x + w, -3.6, 7), (x + w, -3.75, 6.3), (x, -3.8, 5.8), (x - w, -3.75, 6.3)], [(4, 3, 2, 1, 0)], mt)
    mb.box(0, -.6, 0, 8.4, 3.2, 3, "wood_l", .1); mb.box(0, -.6, 3, 8.8, 3.6, .3, "wood", .06)
    rnd = random.Random(9)
    for i in range(5):
        x = -3.4 + i * 1.7; mb.box(x, -.7, 3.3, 1.4, 2.6, .5, "wood")
        for _ in range(9): mb.lathe([(.04, 0), (.27, .26), (.04, .52)], 6, ("goods", "leaf_b", "cl_red", "jade", "ivory")[i], Matrix.Translation((x + rnd.uniform(-.5, .5), -.7 + rnd.uniform(-1.1, 1.1), 3.65 + rnd.uniform(0, .15))))


def m_ding(mb):
    """dupa besar kaki tiga di pusat plaza."""
    mb.lathe([(8.2, 0), (8.2, .9), (7.2, 1.1), (7.2, 2.0)], 8, "carve"); prof = [(1.5, 5.0), (4.4, 5.4), (5.2, 7.0), (5.0, 9.4), (4.5, 10.3), (5.3, 10.7), (5.4, 11.3), (4.6, 11.3), (4.3, 10.4)]; mb.lathe(prof, 24, "bronze", cap=False); mb.lathe([(5.32, 10.75), (5.42, 11.0), (5.42, 11.3), (4.6, 11.36)], 24, "gold", cap=False); mb.lathe([(5.02, 8.9), (5.14, 9.1), (4.98, 9.3)], 24, "gold", cap=False); mb.lathe([(4.4, 10.5), (4.2, 10.6)], 24, "iron")
    for i in range(3): a = TAU * i / 3 + .5; c, s = math.cos(a), math.sin(a); mb.tube([(c * 3.6, s * 3.6, 6.2), (c * 4.6, s * 4.6, 4.4), (c * 4.0, s * 4.0, 3), (c * 4.6, s * 4.6, 2)], [1.1, .9, .6, .85], 8, "bronze")
    for sx in (-1, 1): mb.tube([(sx * 4.6, -1.3, 11), (sx * 5.6, -1.4, 13.4), (sx * 5.8, 0, 14.2), (sx * 5.6, 1.4, 13.4), (sx * 4.6, 1.3, 11)], .42, 8, "bronze")
    for i in range(8): a = TAU * i / 8; mb.curl(Matrix.Translation((math.cos(a) * 5.15, math.sin(a) * 5.15, 7.0)) @ RZ(math.degrees(a) + 90), .75, "gold", w=.2, n=10)


def m_person(mb, c=0):
    r1, r2 = (("ivory", "cl_blue"), ("cl_blue", "ivory"), ("cl_gr", "ivory"), ("cl_red", "ivory"))[c]
    mb.lathe([(1.15, 0), (.95, 1.0), (.68, 2.5), (.62, 3.0), (.8, 3.7), (.72, 4.15), (.25, 4.35)], 10, r1, Matrix.Diagonal((1, .72, 1, 1))); mb.lathe([(.68, 2.65), (.70, 3.05)], 10, r2, Matrix.Diagonal((1.02, .75, 1, 1)))
    for s in (-1, 1): mb.tube([(s * .7, 0, 4.0), (s * 1.0, -.1, 3.0), (s * .8, -.45, 2.3)], [.28, .36, .52], 7, r1)
    mb.lathe([(.05, 4.3), (.42, 4.55), (.48, 4.95), (.36, 5.35), (.05, 5.5)], 9, "skin"); mb.lathe([(.5, 4.85), (.54, 5.1), (.4, 5.5), (.06, 5.66)], 9, "hair", Matrix.Translation((0, .07, 0))); mb.lathe([(.08, 5.55), (.24, 5.75), (.06, 6.0)], 7, "hair", Matrix.Translation((0, .1, 0)))


# ------------------------------------------------ tulisan
def sign(mb_name, text, w, h, zone, M):
    """papan nama: bingkai emas, dasar giok tua, huruf emas."""
    nm = f"Papan_{mb_name}"
    if nm not in MESH:
        mb = MB(); mb.box(0, 0, 0, w, .5, h, "gold", .12); mb.box(0, -.12, .35, w - .7, .5, h - .7, "teal", .06); mb.obj(nm)
        cu = bpy.data.curves.new(nm, "FONT"); cu.body = text; cu.font = bpy.data.fonts.load("C:/Users/Shen/Project/ROBLOX/Map/KotaLanyun_v1/font/MaShanZheng-Regular.ttf", check_existing=True); cu.size = h * .74; cu.extrude = .07; cu.offset = .008 * h; cu.align_x = cu.align_y = "CENTER"; cu.resolution_u = 2
        o = bpy.data.objects.new(nm, cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        me.materials.clear(); me.materials.append(bpy.data.materials["gold"]); MESH[nm + "_huruf"] = me
    put(nm, M, zone); put(nm + "_huruf", M @ Matrix.Translation((0, -.42, h * .5)) @ RX(90), zone)


# ------------------------------------------------ bangunan
def R_(name, *a, **k): return cached(name, roof, *a, **k)


def row_facade(M, xs, z, h, mods, zone):
    """isi antar tiang di satu sisi (sisi depan -Y lokal)."""
    for (x0, x1), m in zip(zip(xs, xs[1:]), mods):
        if not m: continue
        w = x1 - x0 - 1.9; fn = {"D": (m_door, 1), "W": (m_window, 0), "C": (m_window, 1), "X": (m_window, 2), "S": (m_shopfront, None)}[m]
        nm = f"Isi_{m}_{w:.1f}x{h:.1f}"; cached(nm, fn[0], w, h, *([fn[1]] if fn[1] is not None else [])); put(nm, M @ T((x0 + x1) / 2, 0, z), zone)


def frame(M, a, b, z, h, nx, ny, zone, front, side, back, dg=1., beams=True):
    """rangka: tiang keliling, balok lukis, dougong, isi dinding. a,b = setengah lebar/dalam."""
    xs = [-a + 2 * a * i / nx for i in range(nx + 1)]; ys = [-b + 2 * b * i / ny for i in range(ny + 1)]; cn = cached(f"Tiang_{h:.0f}", m_column, h)
    for x in xs:
        for y in (-b, b): put(cn, M @ T(x, y, z), zone)
    for y in ys[1:-1]:
        for x in (-a, a): put(cn, M @ T(x, y, z), zone)
    bh = 2.05 if beams else 0; ih = h - 2.3 if beams else h - .4
    faces = [(M, xs, b, front, a), (M @ RZ(180), xs, b, back, a), (M @ RZ(90), ys, a, side, b), (M @ RZ(-90), ys, a, side, b)]
    for F, ss, dist, mods, _ in faces:
        Fm = F @ T(0, -dist, 0); row_facade(Fm, ss, z, ih, mods, zone)
        for x0, x1 in zip(ss, ss[1:]):
            w = x1 - x0
            if beams: put(cached(f"Balok_{w:.1f}", m_beam, w), Fm @ T((x0 + x1) / 2, 0, z + h - 2.1), zone)
            if dg:
                d = cached(f"Dougong_{dg:.1f}", m_dougong, dg); put(d, Fm @ T(x0, 0, z + h), zone); put(d, Fm @ T((x0 + x1) / 2, 0, z + h), zone)
                put(cached(f"Papan_{w:.1f}x{dg:.1f}", m_infill, w, 2.64 * dg), Fm @ T((x0 + x1) / 2, .45, z + h - .05), zone)      # nutup celah tembus cahaya di atas balok
    return h + 2.64 * dg


def plinth(M, a, b, z, h, zone, stairs=(1, 0, 0, 0), sw=20, rail=True):
    """alas batu berukir + pagar + tangga depan."""
    cached(f"Inti_{a:.0f}x{b:.0f}x{h:.0f}", lambda mb: mb.box(0, 0, 0, 2 * a - 1.5, 2 * b - 1.5, h, "pave")); put(f"Inti_{a:.0f}x{b:.0f}x{h:.0f}", M @ T(0, 0, z), zone)
    for k, (rot, L, D) in enumerate(((0, a, b), (180, a, b), (90, b, a), (-90, b, a))):
        F = M @ RZ(rot); n = max(1, round(2 * L / 10)); w = 2 * L / n
        for i in range(n):
            x = -L + w * (i + .5); put(cached(f"Alas_{w:.1f}x{h:.1f}", m_base, w, h), F @ T(x, -D, z), zone)
            if rail and not (stairs[k] and abs(x) < sw / 2 + w * .2): put(cached(f"Pagar_{w:.1f}", m_balustrade, w), F @ T(x, -D + .9, z + h), zone)
        if stairs[k]:
            ns = max(3, round(h / .8)); nm = cached(f"Tangga_{sw}x{ns}", m_step, sw, ns, h / ns, 1.35); put(nm, F @ T(0, -D - ns * 1.35 - .2, z), zone)
            for sx in (-1, 1):
                def cheek(mb, L_=ns * 1.35, H=h): mb.add([(-.8, 0, 0), (.8, 0, 0), (.8, L_, 0), (-.8, L_, 0), (-.8, 0, .9), (.8, 0, .9), (.8, L_, H + .5), (-.8, L_, H + .5)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "carve")
                put(cached(f"Pipi_{ns}x{h:.0f}", cheek), F @ T(sx * (sw / 2 + .8), -D - ns * 1.35 - .2, z), zone)


def shop(M, kind, zone, text=None, seed=0):
    """toko pasar, 4 bentuk. Depan = -Y lokal."""
    W, D, fl, col = {"A": (14, 11, 2, "cl_red"), "B": (12, 11, 3, "cl_blue"), "C": (17, 11, 2, "cl_iv"), "D": (13, 10, 2, "cl_gr")}[kind]
    put(cached(f"Fondasi_{W}x{D}", lambda mb: (mb.box(0, 0, 0, 2 * W + 3, 2 * D + 3, 1.0, "stone", .2), mb.box(0, 0, 1.0, 2 * W + 2, 2 * D + 2, .5, "pave", .1))), M, zone)
    nx = 3 if kind != "C" else 4; mods1 = {"A": "SDS", "B": "WDW", "C": "SSDS", "D": "SDS"}[kind]; z = 1.5
    h1 = frame(M, W, D, z, 12, nx, 2, zone, mods1, "WW", "W" * nx, dg=.6); z1 = z + h1
    # teritis lantai satu
    put(R_(f"Teritis_{W}x{D}", W + 4.5, D + 4.5, 5.2, g=W - 3, lift=1.3, flare=1.0, row=1.35, tile="tile_s", orn=.6, nd=4), M @ T(0, 0, z1 - .6), zone)
    zf = zf0 = z1 + 1.2; w2, d2 = W - 1.0, D - 1.0
    for f in range(1, fl):
        put(cached(f"Lantai_{w2:.0f}x{d2:.0f}", lambda mb: (mb.box(0, 0, 0, 2 * w2 + 3.6, 2 * d2 + 3.6, .6, "wood_l", .1), mb.box(0, 0, -.8, 2 * w2 + 2.4, 2 * d2 + 2.4, .8, "wood"))), M @ T(0, 0, zf), zone)
        n = max(2, round((2 * w2 + 3) / 8)); rw = (2 * w2 + 3) / n
        for i in range(n): put(cached(f"Rel_{rw:.1f}", m_rail, rw), M @ T(-w2 - 1.5 + rw * (i + .5), -d2 - 1.5, zf + .6), zone)
        for s in (-1, 1):
            for i in range(3): rr = (2 * d2 + 3) / 3; put(cached(f"Rel_{rr:.1f}", m_rail, rr), M @ T(s * (w2 + 1.5), -d2 - 1.5 + rr * (i + .5), zf + .6, 90), zone)
        hh = frame(M, w2 - 1.5, d2 - 1.5, zf + .6, 10, nx, 2, zone, {"A": "CDC", "B": "XCX", "C": "WCCW", "D": "XDX"}[kind], "WX", "W" * nx, dg=.6)
        top = zf + .6 + hh
        if f < fl - 1: put(R_(f"Teritis2_{w2:.0f}x{d2:.0f}", w2 + 3.5, d2 + 3.5, 4.6, g=w2 - 4, lift=1.3, flare=1.0, row=1.35, tile="tile_s", orn=.6, nd=4), M @ T(0, 0, top - .5), zone); zf = top + .6; w2 -= 1.6; d2 -= 1.4
    if kind in "AD": put(R_(f"AtapToko{kind}", d2 + 4.6, w2 + 4.6, 10.5, g=d2 + 1.0, lift=2.0, flare=1.5, row=1.35, tile="tile_s", orn=.8, nd=6), M @ T(0, 0, top - .5, 90), zone)
    else: put(R_(f"AtapToko{kind}", w2 + 4.8, d2 + 4.8, 9.5, g=w2 - 1.5, lift=2.2, flare=1.6, row=1.35, tile="tile", orn=.95, nd=6), M @ T(0, 0, top - .5), zone)
    # tenda, lampion, papan nama
    put(cached(f"Tenda_{col}_{W}", m_awning, W * .62, col), M @ T(0, -D - .4, 11.0), zone)
    for s in (-1, 1):
        put(cached("Lampion", m_lantern, 1.05), M @ T(s * (W + 1), -D - 3.6, 10.6), zone); put("Lampion", M @ T(s * (w2 + .5), -d2 - 2.6, zf + 7.6, s=.8), zone)
        put(cached(f"Umbul_{col}", m_banner, 14, col), M @ T(s * (W - 1.5), -D - 6.6, .2, 0 if s > 0 else 180), zone)
    if text: sign(text[0], text[1], 9, 3.0, zone, M @ T(0, -[W, D][1] + 1.0 - 2.15, zf0 + .55))
    return top + 10


def m_awning(mb, w, col):
    n, m = 10, 4
    for k in range(n):
        v = [(-w + 2 * w * (k + a) / n, -.4 - 5.2 * j / m, 0 - 2.4 * (j / m) ** 1.25 - .18 * math.sin(math.pi * a)) for j in range(m + 1) for a in (0, 1)]
        F = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(m)]; mt = col if k % 2 else "cl_iv" if col != "cl_iv" else "cl_red"; mb.add(v, [q[::-1] for q in F], mt)
        x = -w + 2 * w * (k + .5) / n; q = w / n; y, z = -5.6, -2.4; mb.add([(x - q, y, z), (x + q, y, z), (x + q, y - .05, z - .7), (x, y - .05, z - 1.15), (x - q, y - .05, z - .7)], [(4, 3, 2, 1, 0)], mt)
    for s in (-1, 1): mb.tube([(s * w * .95, -5.5, -2.5), (s * w * .95, -.3, -4.2)], .12, 5, "wood")


def pavilion(M, r, z, zone, n=8, h=10, tiers=1, base=2., tile="tile", hollow=False):
    """paviliun / menara segi delapan."""
    put(cached(f"AlasOkt_{r:.0f}", lambda mb: (mb.lathe([(r + 3, 0), (r + 3, base * .3), (r + 2.4, base * .4), (r + 2.4, base * .75), (r + 3, base * .85), (r + 3, base)], 8, "carve"))), M @ T(0, 0, z), zone); zz = z + base; rr = r
    for t in range(tiers):
        hh = h * (1 - .06 * t); cn = cached(f"Tiang_{hh:.0f}", m_column, round(hh)); side = 2 * rr * math.sin(math.pi / n)
        for i in range(n):
            a = 360 * i / n + 22.5; A = M @ RZ(a); put(cn, A @ T(rr, 0, zz, s=(.75, .75, 1)), zone)
            B = M @ RZ(a + 180 / n + 90) @ T(0, -rr * math.cos(math.pi / n), 0); put(cached(f"Balok_{side:.1f}", m_beam, side), B @ T(0, 0, zz + round(hh) - 2.1), zone)
            for q in (0, .5): put(cached("Dougong_0.6", m_dougong, .6), (B @ T(0, 0, zz + round(hh))) if q else (A @ T(rr, 0, zz + round(hh), 90)), zone)
            put(cached(f"Papan_{side:.1f}x1.1", m_infill, side, 2.64 * 1.1), B @ T(0, .45, zz + round(hh) - .05), zone)      # nutup celah di atas balok
            if tiers > 1 and not hollow: ww = side - 1.3; nm = f"Isi_{'CX'[t % 2]}_{ww:.1f}x{round(hh) - 2.3:.1f}"; cached(nm, m_window, ww, round(hh) - 2.3, 1 + t % 2); put(nm, B @ T(0, 0, zz), zone)
            else: put(cached(f"Rel_{side:.1f}", m_rail, side), B @ T(0, 0, zz), zone) if i % 2 or tiers > 1 else None
        zt = zz + round(hh) + 1.5; last = t == tiers - 1
        put(cached(f"AtapOkt_{rr:.1f}_{int(last)}", oct_roof, rr + 4.2, 9. if last else 3.8, 0. if last else rr * .72, n), M @ T(0, 0, zt), zone); zz = zt + (3.2 if not last else 0); rr *= .88
    return zt


def oct_roof(mb, R, h, r_in, n=8, lift=1.5, tile="tile"):
    ns = 6; sg = 8
    def P(i, u, t):   # i sisi, u -1..1, t 0 tepi..1 puncak
        a0, a1 = [TAU * (i + k) / n + math.radians(22.5) for k in (0, 1)]; rr = R + (r_in - R) * t; q = abs(u) ** 6 * (1 - t) ** 2
        p = (Vector((math.cos(a0), math.sin(a0), 0)) * (1 - u) / 2 + Vector((math.cos(a1), math.sin(a1), 0)) * (1 + u) / 2) * rr * (1 + .05 * q); p.z = h * (.55 * t + .45 * t ** 2.2) + lift * q; return p
    for i in range(n):
        v, uv = [], []
        for k in range(ns + 1):
            for j in range(sg + 1): p = P(i, 2 * j / sg - 1, k / ns); v.append(tuple(p)); uv.append((j, (R - r_in) * k / ns))
        F = [(k * (sg + 1) + j, k * (sg + 1) + j + 1, (k + 1) * (sg + 1) + j + 1, (k + 1) * (sg + 1) + j) for k in range(ns) for j in range(sg)]; mb.add(v, F, tile, uvs=uv)
        mb.add([(x, y, z - .4) for x, y, z in v], [f[::-1] for f in F], "wood"); e = v[:sg + 1]; mb.add(e + [(x, y, z - .4) for x, y, z in e], [(j, sg + 1 + j, sg + 2 + j, j + 1) for j in range(sg)], "teal")
        W = 2 * R * math.sin(math.pi / n); m = int(W / 1.4)
        for j in range(1, m):
            u = 2 * j / m - 1; tm = min(1, (1 - abs(u)) * R / max(R - r_in, .1)) if r_in < .1 else min(1., (1 - abs(u)) * R / (R - r_in)); tm = max(tm, .12); pts = []
            for k in range(4): t = tm * k / 3 * .98; rr = R + (r_in - R) * t; uu = u * R / max(rr, .01); pts.append(tuple(P(i, max(-1, min(1, uu)), t) + Vector((0, 0, .12))))
            mb.tube(pts, .30, 5, tile);
        rd = [tuple(P(i, 1, k / 6)) for k in range(7)]; mb.sweep(rd, .7, .85, "ridge"); d = math.degrees(math.atan2(rd[0][1], rd[0][0])); mb.curl(Matrix.Translation(Vector(rd[0]) * .97 + Vector((0, 0, .6))) @ RZ(d), .7, "gold", w=.22, n=12)
    if r_in < .1: mb.lathe([(1.5, h - .6), (1.7, h + .4), (.7, h + 1), (1.3, h + 2.2), (.9, h + 3.4), (.4, h + 3.9), (.75, h + 4.8), (.08, h + 6.6)], 12, "gold")
