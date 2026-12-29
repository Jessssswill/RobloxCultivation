"""Pelataran depan gerbang Lanyun, versi game langsung (nggak ada versi detailnya). Dipanggil game.py lewat bikin(globals()).
Titik mulai = pulau bundar dikelilingi kolam cincin, dua jembatan (gerbang di +Y, hutan di -Y), empat tiang upacara di air, sumber air di ujung kanal.
Semua koordinat di sini relatif ke pusat pulau (0, -396). Tapaknya sama kayak desain rev 0: jari-jari 35,6."""
import math, random
from types import SimpleNamespace
from klib import *
import tekstur
C0 = -396.                                             # y pusat pulau
R_LANTAI, R_BIBIR, R_AIR, R_LUAR = 26., 27.1, 34.4, 35.5; Z = .3; AIR = -.35      # tinggi lantai dan air sama kayak pasar
JB = 9.4; BR = 1.1; XR = JB + BR / 2                   # setengah lebar jembatan, lebar batu tepi, sumbu pagar
PB, BRS, SEL, KB, KS = tekstur.PB, tekstur.BARIS, tekstur.SEL, tekstur.KB, tekstur.KS
SEG = 72; PL = lambda r, d: (r * math.cos(math.radians(d)), r * math.sin(math.radians(d)))
PINUS = ((-43, -372, 1.0, "A", 20), (47, -378, 1.05, "B", 200), (-66, -392, 1.2, "B", 80), (70, -402, 1.15, "A", 150), (-52, -424, .95, "A", 300), (50, -428, .9, "B", 250), (-112, -364, 1.3, "A", 40), (108, -366, 1.2, "B", 120))
TIANG = (50, 130, 230, 310); k = None                  # k = isi game.py


class Kayu(MB):
    """batang + cabang bertekstur kulit: tube() yang UV-nya melingkar dan nggak kotak."""
    def tube(s, path, rad, n, mt, M=None, flat=1.):
        P = [Vector(p) for p in path]; R = rad if isinstance(rad, (list, tuple)) else [rad] * len(P); m = max(R); n = 10 if m > .6 else 7 if m > .33 else 5; ul = max(1, round(TAU * m / 4.5)); v, uv, f = [], [], []; prev = None; L = 0.
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = prev - t * prev.dot(t) if prev else t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))); u.normalize(); w = t.cross(u); prev = u; L += (p - P[i - 1]).length if i else 0
            for q in range(n + 1): a = TAU * q / n; v.append(tuple(p + (u * math.cos(a) + w * math.sin(a)) * R[i])); uv.append((ul * q / n, L / 4.5))
        for i in range(len(P) - 1): f += [(i * (n + 1) + q, i * (n + 1) + q + 1, (i + 1) * (n + 1) + q + 1, (i + 1) * (n + 1) + q) for q in range(n)]
        o = (len(P) - 1) * (n + 1); f.append(tuple(range(o, o + n))); s.add(v, f, "kulit", M, uv)


# ------------------------------------------------ alat
def muka(m, vs, uv, arah, mt="batu", per=PB):      # satu muka, otomatis dibalik biar ngadep "arah"
    p = [Vector(v) for v in vs]; n = Vector()
    for i in range(1, len(p) - 1): n += (p[i] - p[0]).cross(p[i + 1] - p[0])
    if n.dot(Vector(arah)) < 0: vs, uv = vs[::-1], uv[::-1]
    m.add(vs, [tuple(range(len(vs)))], mt, uvs=[(a / per, b / per) for a, b in uv])


def polos(m, vs, arah, mt="gold"):      # muka tanpa UV (warna dari atlas), otomatis ngadep "arah"
    p = [Vector(v) for v in vs]; m.add(vs, [tuple(range(len(vs)))[::1 if (p[1] - p[0]).cross(p[2] - p[0]).dot(Vector(arah)) > 0 else -1]], mt)


def gabung(m, s, M):      # tempel modul kecil ke modul besar, UV-nya ikut
    o = len(m.v); m.v += [tuple(M @ Vector(v)) for v in s.v]; m.uv.update({o + i: u for i, u in s.uv.items()})
    for f, q in zip(s.f, s.m): m.f.append(tuple(i + o for i in f)); m.m.append(m._mi(s.mats[q]))


def sapu(m, jalur, P, u0=0.):
    """tarik penampang P = [(d, z, baris, v)] sepanjang jalur [(x, y, ex, ey)]; e = arah dari sisi jalan ke sisi air. baris tiap ruas ikut titik keduanya."""
    u = u0
    for (xa, ya, ea, fa), (xb, yb, eb, fb) in zip(jalur, jalur[1:]):
        L = math.hypot(xb - xa, yb - ya); e = Vector((ea + eb, fa + fb, 0)).normalized()
        for (d0, z0, _, _), (d1, z1, br, (v0, v1)) in zip(P, P[1:]):
            b = BRS[br][0]; w = u % PB; muka(m, [(xa + ea * d0, ya + fa * d0, z0), (xb + eb * d0, yb + fb * d0, z0), (xb + eb * d1, yb + fb * d1, z1), (xa + ea * d1, ya + fa * d1, z1)], [(w, b + v0), (w + L, b + v0), (w + L, b + v1), (w, b + v1)], e * -(z1 - z0) + Vector((0, 0, d1 - d0)))
        u += L
def busur(r, a0, a1, n, s=1, cx=0., cy=0.): return [(cx + PL(r, a)[0], cy + PL(r, a)[1], s * PL(1, a)[0], s * PL(1, a)[1]) for a in (a0 + (a1 - a0) * i / n for i in range(n + 1))]
def bibir(dasar=-1.1, luar=False):      # penampang batu tepi, ukirannya sama kayak tepi kanal. luar = sisi jalannya kelihatan sampai tanah
    P = [(0, .20, "bibir", (0, 0)), (0, .66, "bibir", (0, .46)), (.09, .75, "bibir", (.46, .58)), (1.01, .75, "bibir", (.58, 1.52)), (1.1, .66, "bibir", (1.52, 1.64)), (1.1, -.75, "bibir", (1.64, 3.03)), (1.1, dasar, "bibir", (3.03, 3.04))]
    return ([(-.16, -1.3, "fondasi", (0, 0)), (-.16, .08, "fondasi", (.02, .96)), (-.06, .18, "aus", (.06, .18)), (0, .20, "aus", (.10, .14))] if luar else []) + P[1 if luar else 0:]
def bubut(m, ruas, n, x=0., y=0., g=0.):
    """bubut per ruas: (r0, z0, r1, z1, baris, v0, v1, u satu sisi, geser u)."""
    for r0, z0, r1, z1, br, v0, v1, w, o in ruas:
        b = BRS[br][0]
        for i in range(n):
            a, c = TAU * (i + .5) / n + g, TAU * (i + 1.5) / n + g; q = lambda r, t, z: (x + r * math.cos(t), y + r * math.sin(t), z); h = Vector((math.cos((a + c) / 2), math.sin((a + c) / 2), 0)); muka(m, [q(r0, a, z0), q(r0, c, z0), q(r1, c, z1), q(r1, a, z1)], [(o + w * i, b + v0), (o + w * i + w, b + v0), (o + w * i + w, b + v1), (o + w * i, b + v1)], h * (z1 - z0) + Vector((0, 0, r0 - r1)))


def giok_berdiri(m, R, r, t, z, n=24):
    """cincin giok kecil berdiri (bidang XZ) + lis emas di dua tepinya."""
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; p = lambda q, c, y: (math.cos(c) * q, y, z + math.sin(c) * q); mid = Vector((math.cos((a + b) / 2), 0, math.sin((a + b) / 2))); e = .13 * R / 1.6
        for s in (-1, 1):
            muka(m, [p(r + e, a, s * t / 2), p(r + e, b, s * t / 2), p(R - e, b, s * t / 2), p(R - e, a, s * t / 2)], [(.3 + s * math.cos(c) * q / 17, .5 + math.sin(c) * q / 18.9) for q, c in ((r + e, a), (r + e, b), (R - e, b), (R - e, a))], (0, s, 0), "giok_", 1)
            for q0, q1 in ((r, r + e), (R - e, R)): polos(m, [p(q0, a, s * (t / 2 + .05)), p(q0, b, s * (t / 2 + .05)), p(q1, b, s * (t / 2 + .05)), p(q1, a, s * (t / 2 + .05))], (0, s, 0))
            for q, h in ((r + e, 1), (R - e, -1)): polos(m, [p(q, a, s * t / 2), p(q, b, s * t / 2), p(q, b, s * (t / 2 + .05)), p(q, a, s * (t / 2 + .05))], mid * h)
        for q, h in ((r, -1), (R, 1)): muka(m, [p(q, a, -t / 2 - .05), p(q, b, -t / 2 - .05), p(q, b, t / 2 + .05), p(q, a, t / 2 + .05)], [(a * q / 17, .50), (b * q / 17, .50), (b * q / 17, .50 + t / 18.9), (a * q / 17, .50 + t / 18.9)], mid * h, "giok_", 1)


def ikal(m, M, r, mt="gold", w=.1, n=14, sisi=5):      # ikal awan yang halus dari dekat; curl() di mode ringan jadi segi enam
    ring, LITE[0] = LITE[0], False; P = [(-r * 1.1, 0, -r * .02)]; R = [w * 1.15]
    for i in range(n + 1): t = i / n; a = -math.pi / 2 + TAU * 1.35 * t; q = r * (1 - t) ** .8 + r * .12; P.append((math.cos(a) * q, 0, r + math.sin(a) * q)); R.append(w * (1 - .55 * t))
    m.tube(P, R, sisi, mt, M, flat=1.5); LITE[0] = ring


def kepala_lampu(m):
    """kotak cahaya berkisi cincin + atap limas kecil. Genteng dari tekstur, jadi nggak ada baris yang nembus."""
    m.box(0, 0, 6.15, 1.35, 1.35, 1.95, "glow"); m.box(0, 0, 8.02, 1.58, 1.58, .66, "wood"); [m.box(i * .78, j * .78, 6.15, .28, .28, 1.95, "wood") for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for q in range(4):
        M = RZ(90 * q); P = lambda x, y, z: tuple(M @ Vector((x, y, z))); ar = lambda *v: M.to_3x3() @ Vector(v)
        def bat(xa, xb, za, zb):      # batang kisi: muka depan + dua sisi panjang
            polos(m, [P(xa, -.77, za), P(xb, -.77, za), P(xb, -.77, zb), P(xa, -.77, zb)], ar(0, -1, 0), "wood")
            for s in (-1, 1):
                if xb - xa > zb - za: z = zb if s > 0 else za; polos(m, [P(xa, -.77, z), P(xb, -.77, z), P(xb, -.68, z), P(xa, -.68, z)], ar(0, 0, s), "wood")
                else: x = xb if s > 0 else xa; polos(m, [P(x, -.77, za), P(x, -.77, zb), P(x, -.68, zb), P(x, -.68, za)], ar(s, 0, 0), "wood")
        for a in (-.37, .37): bat(a - .04, a + .04, 6.2, 8.05)
        for z in (6.62, 7.50): bat(-.64, .64, z - .04, z + .04)
        for i in range(12): a, b = TAU * i / 12, TAU * (i + 1) / 12; c = lambda t, r, y: P(math.cos(t) * r, y, 7.06 + math.sin(t) * r); polos(m, [c(a, .22, -.79), c(b, .22, -.79), c(b, .31, -.79), c(a, .31, -.79)], ar(0, -1, 0), "wood"); [polos(m, [c(a, r, -.79), c(b, r, -.79), c(b, r, -.68), c(a, r, -.68)], ar(math.cos((a + b) / 2) * h, 0, math.sin((a + b) / 2) * h), "wood") for r, h in ((.22, -1), (.31, 1))]
    A, z0, h, naik, maju, tb = 1.9, 8.0, 1.45, .60, .38, .15
    def S(c, d, t=0.): k_ = abs(c) ** 3 * (1 - d) ** 1.7; w = A * (1 - d) + .10 + maju * k_; return Vector((c * w, -w, z0 + h * (.40 * d + .60 * d ** 2.1) + naik * k_ - t))
    CC, DD = (-1, -.84, -.6, -.3, 0, .3, .6, .84, 1), (0, .16, .36, .60, .82, 1.); n = len(CC)
    for q in range(4):
        M = RZ(90 * q); v = [S(c, d) for d in DD for c in CC]; sj = [0.]
        for a, b in zip(DD, DD[1:]): sj.append(sj[-1] + (S(0, b) - S(0, a)).length)
        m.add(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(DD) - 1) for j in range(n - 1)], "tile", M, [(p.x * 3.57, sj[i // n] * 2.76) for i, p in enumerate(v)])
        D2 = (0, .32, .66); v = [S(c, d, tb) for d in D2 for c in CC]; m.add(v, [(i * n + j + n, i * n + j + n + 1, i * n + j + 1, i * n + j) for i in range(len(D2) - 1) for j in range(n - 1)], "wood", M)
        v = [S(c, 0, t) for t in (0, tb) for c in CC]; m.add(v, [(n + j, n + j + 1, j + 1, j) for j in range(n - 1)], "teal", M); P = [M @ S(1, d, .03) for d in DD]; m.sweep(P, .24, .22, "ridge")
        u = Vector((P[0].x, P[0].y, 0)).normalized(); ikal(m, Matrix.Translation(P[0] - u * .12 + Vector((0, 0, .17))) @ RZ(math.degrees(math.atan2(u.y, u.x))), .25, "ridge", .075, 16, 4)
    m.lathe([(.30, z0 + h - .08), (.34, z0 + h + .10), (.17, z0 + h + .20), (.27, z0 + h + .40), (.24, z0 + h + .58), (.03, z0 + h + .92)], 8, "gold")


# ------------------------------------------------ lantai
def cincin_ubin(m, r0, r1, baris, balik=False):
    v0, v1 = KB[baris]; ul = round(TAU * (r0 + r1) / 2 / PB) or 1
    for i in range(SEG): a, b = 360 * i / SEG, 360 * (i + 1) / SEG; ua, ub = PB * ul * i / SEG, PB * ul * (i + 1) / SEG; q = [(*PL(r0, a), Z), (*PL(r1, a), Z), (*PL(r1, b), Z), (*PL(r0, b), Z)]; w = (v1, v0) if balik else (v0, v1); muka(m, q, [(ua, w[0]), (ua, w[1]), (ub, w[1]), (ub, w[0])], (0, 0, 1), "kipas")


def lantai_pulau(m):
    MR = tekstur.MR; e = .5 / 1024
    for q in range(4):
        for i in range(SEG // 4): a, b = 90 * i / (SEG // 4), 90 * (i + 1) / (SEG // 4); uv = [(min(1 - e, max(e, x / MR)), min(1 - e, max(e, y / MR))) for x, y in ((0, 0), PL(MR, a), PL(MR, b))]; muka(m, [(0, 0, Z), (*PL(MR, a + 90 * q), Z), (*PL(MR, b + 90 * q), Z)], uv, (0, 0, 1), "medali", 1)
    cincin_ubin(m, 16., 19., "A"); cincin_ubin(m, 19., 20.4, "pita"); cincin_ubin(m, 20.4, 23.2, "B"); cincin_ubin(m, 23.2, R_LANTAI, "A", True)


def tepi_lantai(x):      # y tepi lantai pulau di x; ngikutin segi 72-nya, bukan lingkaran, biar nggak ada celah
    a = math.degrees(math.acos(x / R_LANTAI)); s = 360 / SEG; i = math.floor(a / s); (xa, ya), (xb, yb) = PL(R_LANTAI, i * s), PL(R_LANTAI, (i + 1) * s); return ya + (yb - ya) * (x - xa) / (xb - xa)
LAJUR = ((-JB, -5.8, "B", 1), (-5.8, -2.2, "A", 1), (-2.2, 2.2, "karpet", 0), (2.2, 5.8, "A", 0), (5.8, JB, "B", 0))
def jalan(m, y1, sg, bawah=tepi_lantai, y0=None, lajur=LAJUR):
    """jalan batu lurus: karpet ukir di tengah, dua lajur ubin di kiri kanan. bawah(x) = garis mulainya."""
    for xa, xb, br, balik in lajur:
        v0, v1 = KB[br]; pot = [xa] + sorted(x for x in (R_LANTAI * math.cos(math.radians(90 + 360 / SEG * i)) for i in range(-6, 7)) if xa + .01 < x < xb - .01) + [xb] if y0 is None else [xa, xb]; f = bawah if y0 is None else (lambda x: y0)
        P = [(x, f(x)) for x in pot] + [(xb, y1), (xa, y1)]; uv = [((-y if balik else y) + (3.1 if br == "B" else 0), (v0 + (x - xa) / (xb - xa) * (v1 - v0)) if balik else (v1 - (x - xa) / (xb - xa) * (v1 - v0))) for x, y in P]; muka(m, [(x * sg, y * sg, Z) for x, y in P], uv, (0, 0, 1), "kipas")


def lengkung_jembatan(m, sg):      # mata jembatan di dua sisi: lubang gelap + batu lengkung
    n = 10; cy, a, b = 28.9, 2.7, .78
    for s in (-1, 1):
        x = s * (JB + BR); p = lambda t, q, d: (sg * (x + s * d), sg * (cy + math.cos(math.pi * t / n) * (a + q)), AIR - .05 + math.sin(math.pi * t / n) * (b + q)); m.add([p(t, 0, .02) for t in range(n + 1)], [tuple(range(n + 1)) if s * 1 > 0 else tuple(reversed(range(n + 1)))], "ridge")
        for t in range(n):
            u = 1.1 * t; v = BRS["lis"][0]; muka(m, [p(t, 0, .09), p(t + 1, 0, .09), p(t + 1, .24, .09), p(t, .24, .09)], [(u, v), (u + .9, v), (u + .9, v + .3), (u, v + .3)], (sg * s, 0, 0)); c = Vector((0, sg * math.cos(math.pi * (t + .5) / n), math.sin(math.pi * (t + .5) / n)))
            for q, h in ((0, -1), (.24, 1)): muka(m, [p(t, q, 0), p(t + 1, q, 0), p(t + 1, q, .09), p(t, q, .09)], [(u, 14.09), (u + .9, 14.09), (u + .9, 14.18), (u, 14.18)], c * h)


# ------------------------------------------------ pagar batu cincin
def tiang_pagar(sudut=False, h=2.55):
    m = k.LM(); x0, x1, t = SEL["kuncup"]; v0 = BRS["sel"][0]; vv = [.02, .06, .10, .34, .62, .98, 1.32, 1.48]
    if sudut: k.balok(m, 0, 0, -1.25, 2.1, 2.1, 1.37, .07, "fondasi"); k.balok(m, 0, 0, .12, 1.95, 1.95, .72, .08, "awan"); z = .84      # umpak pojok: nutup sambungan dua batu tepi
    else: k.balok(m, 0, 0, .70, 1.2, 1.2, .24, .06, "lis"); z = .94
    k.balok(m, 0, 0, z, .95, .95, h + .70 - z, .08, "pos"); q = h + .70
    k.putar(m, [(r, q - .02 + d) for r, d in ((.27, 0), (.38, .12), (.28, .24), (.48, .44), (.55, .67), (.45, .97), (.22, 1.24), (.01, 1.38))], 10, lambda i, j: (x0 + (x1 - x0) * i / 10, v0 + vv[j])); return m


def panel_pagar(w, n=3):
    """satu ruas: palang bawah, n petak berlubang cincin (lubangnya bentuk asli), palang atas."""
    m = k.LM(); z0 = .72; k.balok(m, 0, 0, z0, w, .66, .44, .07, "lis", "lis"); k.balok(m, 0, 0, z0 + 1.94, w, .66, .42, .10, "lis", "lis", True); cw = w / n; zc = z0 + .44 + .75; x0, x1, v0, v1 = KS["panel"]; A = sorted([0, 16.5, 61.5, 90, 118.5, 163.5, 180, 196.5, 241.5, 270, 298.5, 343.5] + [math.degrees(math.atan2(s * .75, c * cw / 2)) % 360 for c, s in ((1, 1), (-1, 1), (-1, -1), (1, -1))]); r = .66      # sudut petak ikut lebar ruasnya, kalau nggak pojoknya bolong
    for j in range(n):
        cx = -w / 2 + cw * (j + .5)
        for i in range(16):
            a, b = [math.radians(A[(i + q) % 16]) for q in (0, 1)]; I = [(math.cos(t) * r, math.sin(t) * r) for t in (a, b)]; O = []
            for t in (a, b): c, s = math.cos(t), math.sin(t); q = min(cw / 2 / abs(c) if abs(c) > 1e-6 else 9e9, .75 / abs(s) if abs(s) > 1e-6 else 9e9); O.append((c * q, s * q))
            poli = [I[0], O[0], O[1], I[1]]
            for s in (-1, 1): muka(m, [(cx + x, s * .16, zc + z) for x, z in poli], [((x0 + x1) / 2 + -s * x * (x1 - x0) / cw, (v0 + v1) / 2 + z) for x, z in poli], (0, s, 0), "kipas")
            u = r * (a if a <= b else a - TAU); muka(m, [(cx + I[0][0], -.16, zc + I[0][1]), (cx + I[1][0], -.16, zc + I[1][1]), (cx + I[1][0], .16, zc + I[1][1]), (cx + I[0][0], .16, zc + I[0][1])], [(u + 9, 14.4), (u + 9 + .28, 14.4), (u + 9 + .28, 14.7), (u + 9, 14.7)], (-(I[0][0] + I[1][0]), 0, -(I[0][1] + I[1][1])))
    return m


def pagar(m):
    r = math.hypot(XR, 24.6); a0 = math.degrees(math.atan2(24.6, XR)); n = 8; st = (180 - 2 * (90 - a0)) / n      # 8 ruas tiap sisi, dari pojok jembatan utara ke pojok selatan
    pn = panel_pagar(2 * r * math.sin(math.radians(st / 2)) - .95); tp, sd = tiang_pagar(), tiang_pagar(True); pj = panel_pagar(33.5 - 24.6 - .95)
    for s in (0, 180):
        for i in range(n):
            a = s + a0 - st * (i + .5); x, y = PL(r * math.cos(math.radians(st / 2)), a); gabung(m, pn, T(x, y, 0, a + 90))
            if i: x, y = PL(r, s + a0 - st * i); gabung(m, tp, T(x, y, 0, a + st / 2 + 90))
    for sx in (-1, 1):
        for sy in (-1, 1): gabung(m, sd, T(sx * XR, sy * 24.6)); gabung(m, sd, T(sx * XR, sy * 33.5)); gabung(m, pj, T(sx * XR, sy * 29.05, 0, 90 * sx))


# ------------------------------------------------ tiang upacara (huabiao) berpuncak cincin giok
def tiang_upacara(m):
    P8 = 3.; o = -1.5; ws = lambda z: 1.64 + (.66 - z)
    bubut(m, [(2.55, -1.3, 2.55, .42, "bibir", 3.03, ws(.42), 2., 0), (2.55, .42, 2.42, .55, "aus", .06, .18, 2., 0), (2.42, .55, 2.05, .58, "lis", .1, .4, 1.6, 0), (2.05, .58, 1.88, .78, "aus", .06, .18, 1.6, 0), (1.88, .78, 1.88, 1.72, "pot", .16, 1.34, P8, o), (1.88, 1.72, 2.05, 1.90, "aus", .06, .18, 1.6, 0), (2.05, 1.90, 2.30, 2.02, "lis", .1, .3, 1.6, 0), (2.30, 2.02, 2.30, 2.42, "lis", .05, .55, 1.8, 0), (2.30, 2.42, 2.20, 2.52, "aus", .06, .18, 1.8, 0), (2.20, 2.52, 1.40, 2.54, "lis", .05, .55, 1.8, 0)], 8)
    x0, x1, _ = SEL["kuncup"]
    for i in range(16):      # teratai telungkup di kaki tiang, teratai mekar di puncaknya
        a, c = TAU * i / 16, TAU * (i + 1) / 16; ua, ub = x0 + (x1 - x0) * i / 16, x0 + (x1 - x0) * (i + 1) / 16; p = lambda r, t, z: (r * math.cos(t), r * math.sin(t), z); h = Vector((math.cos((a + c) / 2), math.sin((a + c) / 2), 0)); vb = BRS["sel"][0]
        for (ra, za, va), (rb, zb, vc) in (((1.74, 2.52, 1.18), (1.66, 2.82, .80)), ((1.66, 2.82, .80), (1.14, 3.06, .10)), ((1.04, 13.02, .02), (1.40, 13.12, .16)), ((1.40, 13.12, .16), (1.98, 13.62, .85)), ((1.98, 13.62, .85), (2.02, 13.84, 1.20))): muka(m, [p(ra, a, za), p(ra, c, za), p(rb, c, zb), p(rb, a, zb)], [(ua, vb + va), (ub, vb + va), (ub, vb + vc), (ua, vb + vc)], h * abs(zb - za) + Vector((0, 0, (ra - rb) * (1 if zb > za else -1))))
    u0, u1, v0, v1 = KS["tutup"]; n = 16; uc, vc = (u0 + u1) / 2, (v0 + v1) / 2; muka(m, [(2.02 * math.cos(TAU * i / n), 2.02 * math.sin(TAU * i / n), 13.84) for i in range(n)], [(uc + 1.25 * math.cos(TAU * i / n), vc + 1.25 * math.sin(TAU * i / n)) for i in range(n)], (0, 0, 1), "kipas")
    n = 14; ra = lambda z: 1.12 - .14 * (z - 3.0) / 10; b = KB["pilar"][0]; H = [3.0, 6.4, 9.8, 13.04]      # badan tiang: awan bertumpuk, sambungan teksturnya di belakang
    for z0, z1 in zip(H, H[1:]):
        for i in range(n): a, c = TAU * i / n, TAU * (i + 1) / n; q = lambda t, z: (ra(z) * math.cos(t), ra(z) * math.sin(t), z); uz = lambda z: .02 + (z - 3.0) / 10.04 * (tekstur.PTG - .04); va, vc = b + .01 + (tekstur.PLG - .02) * i / n, b + .01 + (tekstur.PLG - .02) * (i + 1) / n; muka(m, [q(a, z0), q(c, z0), q(c, z1), q(a, z1)], [(uz(z0), va), (uz(z0), vc), (uz(z1), vc), (uz(z1), va)], (math.cos((a + c) / 2), math.sin((a + c) / 2), 0), "kipas")
    # pita emas nanjak ngelilingin tiang: arahnya sama kayak air Cincin Langit
    n = 46; tr = 2.35; hz = lambda t: 3.35 + 8.7 * t; w = lambda t: .10 + .20 * min(1, t * 6) * min(1, (1 - t) * 8 + .35); pt = lambda t, d, e: ((ra(hz(t)) + e) * math.cos(TAU * tr * t - 1.1), (ra(hz(t)) + e) * math.sin(TAU * tr * t - 1.1), hz(t) + d)
    for i in range(n):
        a, c = i / n, (i + 1) / n; h = TAU * tr * (a + c) / 2 - 1.1; ar = Vector((math.cos(h), math.sin(h), 0)); wa, wc = w(a), w(c)
        for v, d in (([pt(a, -wa, .11), pt(c, -wc, .11), pt(c, wc, .11), pt(a, wa, .11)], ar), ([pt(a, wa, -.04), pt(c, wc, -.04), pt(c, wc, .11), pt(a, wa, .11)], Vector((0, 0, 1))), ([pt(a, -wa, -.04), pt(c, -wc, -.04), pt(c, -wc, .11), pt(a, -wa, .11)], Vector((0, 0, -1)))): polos(m, v, d)
    # papan awan
    G = tekstur.garis_papan(); x0, _, v0, _ = KS["papan"]
    for s in (0, 180):
        M = T(0, 0, 10.15, s) @ T(.72, 0, 0)
        for y in (-.19, .19): muka(m, [tuple(M @ Vector((x, y, z))) for x, z in G], [(x0 + x, v0 + z) for x, z in G], M.to_3x3() @ Vector((0, y, 0)), "kipas")
        for (xa, za), (xb, zb) in zip(G, G[1:] + G[:1]): polos(m, [tuple(M @ Vector(p)) for p in ((xa, -.19, za), (xa, .19, za), (xb, .19, zb), (xb, -.19, zb))], M.to_3x3() @ Vector((za - zb, 0, xb - xa)))      # garisnya searah jarum jam
    k.balok(m, 0, 0, 13.82, 1.7, .9, .42, .06, "lis"); s = k.LM(); giok_berdiri(s, 1.85, .95, .62, 16.02); gabung(m, s, Matrix())
    for q in (-1, 1): ikal(m, T(q * 1.15, 0, 14.0, 0 if q > 0 else 180), .52, w=.16)


# ------------------------------------------------ sumber air di ujung kanal (0, -333)
def kepala_kanal(m, g):
    sapu(m, busur(4.1, 180, 360, 16, -1), [(d, z, b, v) for d, z, b, v in bibir(-2.)], 2.)
    k.balok(m, 0, -3.62, .73, 2.9, 1.35, .42, .07, "awan"); k.balok(m, 0, -3.62, 1.13, 1.5, .95, .24, .05, "lis")
    s = k.LM(); giok_berdiri(s, 1.55, .72, .52, 2.80); gabung(m, s, T(0, -3.62, 0))
    for q in (-1, 1): ikal(m, T(q * 1.0, -3.62, 1.16, 0 if q > 0 else 180), .40, w=.12)
    P = [(-3.62 - .27, 2.14), (-3.62 + .27, 2.15), (-3.2, 2.08), (-2.95, 1.86), (-2.74, 1.45), (-2.58, .85), (-2.47, .2), (-2.42, AIR - .02)]; W = 6      # tirai air dari lubang cincin: tebal di tengah, tipis di pinggir
    for tb, s in ((.10, 1), (-.02, -1)): vs = [(x * (.40 + .035 * i + .03 * math.sin(i * 2.1 + x * 5)), y + tb * (1 - x * x), z + (tb * (1 - x * x) if i < 3 else 0)) for i, (y, z) in enumerate(P) for x in (-1 + 2 * j / W for j in range(W + 1))]; g.add(vs, [tuple([i * (W + 1) + j, i * (W + 1) + j + 1, (i + 1) * (W + 1) + j + 1, (i + 1) * (W + 1) + j][::s]) for i in range(len(P) - 1) for j in range(W)], "tirai")


# ------------------------------------------------ tumbuhan
def daun(nm, kartu):
    """kartu = [(titik pangkal, arah ranting, arah lebar, ukuran, normal, 0 pinus / 1 semak)]"""
    import bpy, numpy as np
    vs, fs, us, no = [], [], [], []
    for p, d, w, L, n, j in kartu: o = len(vs); vs += [tuple(p + w * a * L / 2 + d * b * L) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]; fs.append((o, o + 1, o + 2, o + 3)); us += [(.5 * j + .004, .004), (.5 * j + .496, .004), (.5 * j + .496, .996), (.5 * j + .004, .996)]; no += [tuple(n)] * 4
    me = bpy.data.meshes.new(nm + "__daun_hijau"); me.from_pydata(vs, [], fs); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(us, np.float32).ravel()); me.materials.append(k.bahan_("daun_hijau")); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.normals_split_custom_set_from_vertices(no); me.update(); k.HASIL.setdefault(nm, []).append((me.name, tris(me)))


def pinus(nm, seed, H=25, miring=.20):
    """pinus Huangshan: batang meliuk, tajuk datar bertumpuk kayak awan."""
    rnd = random.Random(seed); m = Kayu(); X = lambda t: Vector((miring * H * t ** 1.4 + 1.5 * math.sin(t * 4.4 + seed), 1.2 * math.sin(t * 3.7 + seed * 2), H * .86 * t)); o = X(0); o.z = 0; f = lambda t: X(t) - o; n = 9; m.tube([(0, 0, -1.2), (0, 0, -.2)] + [tuple(f(i / n)) for i in range(1, n + 1)], [1.65, 1.15] + [.98 * (1 - .80 * i / n) + .04 for i in range(1, n + 1)], 10, "bark"); K = []
    for a in range(5): h = TAU * a / 5 + rnd.uniform(-.3, .3); m.tube([(math.cos(h) * .5, math.sin(h) * .5, .5), (math.cos(h) * 1.5, math.sin(h) * 1.5, -.15), (math.cos(h) * 2.5, math.sin(h) * 2.5, -.75)], [.55, .40, .12], 5, "bark")
    def tajuk(c, rx, rz, n):
        for i in range(n):      # disebar rata: sudut emas
            q = math.sqrt((i + .5) / n); h = i * 2.399963 + rnd.uniform(-.25, .25); d = Vector((math.cos(h), math.sin(h), 0)); p = c + d * rx * q * rnd.uniform(.86, 1.05) + Vector((0, 0, rz * math.sqrt(max(0, 1 - q * q)) + rnd.uniform(-.2, .2))); L = rnd.uniform(2.1, 2.9) * (1 - .10 * q)
            t = (d * (.30 + .9 * q) + Vector((rnd.uniform(-.85, .85), rnd.uniform(-.85, .85), rnd.uniform(.10, 1.1) * (1.15 - .75 * q)))).normalized(); w = t.cross(Vector((0, 0, 1))).normalized(); w = (w + Vector((0, 0, rnd.uniform(-.7, .7)))).normalized(); no = (Vector((d.x * q * .8, d.y * q * .8, 1.0 - .45 * q)) + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0))).normalized(); K.append((p - t * L * .45, t, w, L, no, 0))
    for i, t in enumerate((.40, .52, .62, .73, .83, .92)):
        L = (10.5 - 1.25 * i) * rnd.uniform(.88, 1.1); h = (0 if i % 2 else math.pi) + rnd.uniform(-.75, .75) + seed; d = Vector((math.cos(h), math.sin(h), 0)); a = f(t); e = a + d * L + Vector((0, 0, rnd.uniform(.4, 1.8))); r = .42 * (1 - .45 * t); m.tube([tuple(a), tuple(a + d * L * .35 + Vector((0, 0, -.5))), tuple(a + d * L * .7 + Vector((0, 0, .1))), tuple(e)], [r, r * .8, r * .55, r * .2], 6, "bark")
        tajuk(e - d * .8, 4.4 - .28 * i, 1.45, 58 - 4 * i); b = a + d * L * .45 + Vector((-d.y, d.x, 0)) * rnd.choice((-1, 1)) * 2.4 + Vector((0, 0, .7)); tajuk(b, 3.3 - .2 * i, 1.2, 34 - 2 * i)
    tajuk(f(1) + Vector((0, 0, .3)), 4.0, 1.9, 56); k.LOW["_b" + nm] = m; k.rakit(nm, [("_b" + nm, Matrix())]); daun(nm, K)


def semak(nm="Semak"):
    rnd = random.Random(6); K = []
    for cx, cy, r, n in ((0, 0, 1.75, 17), (1.9, .7, 1.25, 11), (-1.6, 1.0, 1.1, 9)):
        for i in range(n): z = 1 - (i + .5) / n; h = i * 2.399963; q = math.sqrt(1 - z * z); d = Vector((math.cos(h) * q, math.sin(h) * q, z)); L = rnd.uniform(1.7, 2.2) * r / 1.6; t = (d + Vector((0, 0, .55))).normalized(); w = Vector((-math.sin(h), math.cos(h), rnd.uniform(-.25, .25))).normalized(); K.append((Vector((cx, cy, -.1)) + d * r * .55 - t * L * .25, t, w, L, (d + Vector((0, 0, .45))).normalized(), 1))
    daun(nm, K)


def bikin(g):
    """bangun semua mesh + daftar tempatnya."""
    global k; k = SimpleNamespace(**g); k.bahan_ = lambda nm: k.BH.get(nm) or k.BH.setdefault(nm, k.bahan(nm)); P0 = T(0, C0, 0); LM, LOW, rakit, tempat = k.LM, k.LOW, k.rakit, k.TEMPAT
    m = LM(); lantai_pulau(m); jalan(m, 46.6, 1); jalan(m, 35.25, -1)
    dalam = ((-10.9, -JB, "A", 1),) + LAJUR + ((JB, 10.9, "A", 0),); jalan(m, 58.4, 1, y0=46.6, lajur=dalam); lp = [(x0, x1, b, q) for x0, x1, b, q in dalam if b != "karpet"]      # di dalam terowongan lantainya dilebarin sampai cincin
    yk = lambda x: 63 - math.sqrt(max(0, 4.06 ** 2 - x * x))
    for xa, xb, br, balik in lp:      # sampai ujung pasar (y 63), dipotong bundar di kepala kanal
        X = [xa, xb] if min(abs(xa), abs(xb)) > 4.06 else sorted({xa, xb, *[s * 4.06 * math.sin(math.radians(a)) for a in (35, 45, 55, 65, 75, 83, 90) for s in (-1, 1) if xa < s * 4.06 * math.sin(math.radians(a)) < xb]}); v0, v1 = KB[br]
        for a, b in zip(X, X[1:]): P = [(a, 58.4), (b, 58.4), (b, yk(b) if abs(b) < 4.06 else 63), (a, yk(a) if abs(a) < 4.06 else 63)]; P = [P[0], P[1]] + ([(b, 63)] if abs(b) >= 4.059 else [P[2]]) + ([(a, 63)] if abs(a) >= 4.059 else [P[3]]); muka(m, [(x, y, Z) for x, y in P], [((-y if balik else y), (v0 + (x - xa) / (xb - xa) * (v1 - v0)) if balik else (v1 - (x - xa) / (xb - xa) * (v1 - v0))) for x, y in P], (0, 0, 1), "kipas")
    X = [-2.2 + 4.4 * i / 8 for i in range(9)]; v = BRS["lis"][0]; [muka(m, [(a, 58.4, Z), (b, 58.4, Z), (b, yk(b), Z), (a, yk(a), Z)], [(a, v + .02), (b, v + .02), (b, v + .02 + yk(b) - 58.4), (a, v + .02 + yk(a) - 58.4)], (0, 0, 1)) for a, b in zip(X, X[1:])]
    LOW["_plt"] = m; e = LM(); aj = math.degrees(math.asin(XR / R_LANTAI)); al = math.degrees(math.asin(XR / R_LUAR))      # batu tepi berhenti di dalam umpak pojok
    for s in (0, 180): sapu(e, busur(R_LANTAI, s - 90 + aj, s + 90 - aj, 28), bibir()); sapu(e, busur(R_LUAR, s - 90 + al, s + 90 - al, 34, -1), bibir(luar=True), 5.)
    for sx in (-1, 1):
        for sy, a, b in ((1, 24.6, 33.5), (-1, 24.6, 33.5)): sapu(e, [(sx * JB, sy * y, sx, 0) for y in (a, b)], bibir(), 3. + sx + sy)
        lr = [(d if d >= 0 else 0, z, b, v) for d, z, b, v in bibir()[:5]] + [(1.1, .20, "bibir", (1.64, 2.0)), (1.2, .12, "aus", (.06, .18)), (1.2, -1.3, "fondasi", (.96, .02))]; sapu(e, [(sx * JB, y, sx, 0) for y in (33.5, 45.6)], lr, 7.); sapu(e, [(sx * JB, -y, sx, 0) for y in (33.5, 35.9)], lr, 1.)
        u = tiang_pagar(True, 1.05); gabung(e, u, T(sx * XR, 45.55)); gabung(e, u, T(sx * XR, -35.9))
    k.balok(e, 0, -35.65, -1.3, 2 * JB, .9, Z + 1.33, .07, "fondasi", "lis")      # batu bibir: ubin jalannya cuma lembaran, tanpa ini kelihatan kolongnya dari depan
    for i, z in enumerate((-.13, -.56)): k.balok(e, 0, -36.5 - 1.05 * i, -1.3, 2 * JB, 1.15, z + 1.3, .07, "fondasi", "lis")
    [lengkung_jembatan(e, s) for s in (1, -1)]; LOW["_tep"] = e; p = LM(); pagar(p); LOW["_pgr"] = p
    a = LM(); ri, ro = R_BIBIR - .05, R_AIR + .05; a.add([(*PL(r, 360 * i / SEG), AIR) for i in range(SEG) for r in (ri, ro)], [(i * 2, i * 2 + 1, (i * 2 + 3) % (2 * SEG), (i * 2 + 2) % (2 * SEG)) for i in range(SEG)], "water")
    kp = LM(); a2 = LM(); kepala_kanal(kp, a2); a2.add([(0, .02, AIR)] + [(*PL(3.02, 180 + 180 * i / 14), AIR) for i in range(15)], [(0, i + 1, i + 2) for i in range(14)], "water"); a2.v = [(x, y + 63, z) for x, y, z in a2.v]; gabung(a, a2, Matrix()); a.dbl = [i for i, f in enumerate(a.f) if i >= len(a.f) - len(a2.f) and i - (len(a.f) - len(a2.f)) in a2.dbl]; LOW["_air"] = a; LOW["_kpl"] = kp; t = LM(); tiang_upacara(t); LOW["_tiang"] = t
    for n, q in (("Pelataran_Lantai", "_plt"), ("Pelataran_Tepi", "_tep"), ("Pelataran_Pagar", "_pgr"), ("Air_Pelataran", "_air")): rakit(n, [(q, Matrix())]); tempat.append((n, P0))
    rakit("Kepala_Kanal", [("_kpl", Matrix())]); tempat.append(("Kepala_Kanal", T(0, -333, 0))); rakit("Tiang_Cincin", [("_tiang", Matrix())])
    for d in TIANG: x, y = PL((R_BIBIR + R_AIR) / 2, 90 - d); tempat.append(("Tiang_Cincin", P0 @ T(x, y, 0)))
    for d in (80, 146, 214, 280): x, y = PL(24.1 if d in (80, 280) else 23.6, 90 - d); tempat.append(("LampuBatu", P0 @ T(x, y, Z)))
    for s in (-1, 1): tempat.append(("LampuBatu", T(s * 13.6, -356.5, -1.1)))
    pinus("Pinus_A", 1, 25, .22); pinus("Pinus_B", 5, 22, -.16); semak(); tempat += [("Pinus_" + j, T(x, y, -1.1, rz, s)) for x, y, s, j, rz in PINUS]; rnd = random.Random(4)
    for s in (-1, 1):
        for i in range(11): tempat.append(("Semak", T(s * (18.5 + 5.6 * i + rnd.uniform(-.8, .8)), -351.6 - rnd.uniform(0, 1.6) - (1.5 if 20 < 18.5 + 5.6 * i < 33 else 0), -1.05, rnd.uniform(0, 360), rnd.uniform(.75, 1.25))))
        for i in range(7): a = math.radians(rnd.uniform(-52, 48)); r = rnd.uniform(39, 43); tempat.append(("Semak", T(s * r * math.cos(a), C0 + r * math.sin(a), -1.05, rnd.uniform(0, 360), rnd.uniform(.7, 1.3))))
