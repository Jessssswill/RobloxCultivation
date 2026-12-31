"""Tangga besar Lanyun + tembok teras, rumah air, dan kolam teratai. Versi game langsung, dipanggil game.py lewat bikin(globals()) sesudah pelataran.
Koordinat: x menyamping, y maju dari kaki tangga (y dunia = -71 + y), z ke atas. Dua tanjakan 16 anak, bordes di z 13, plaza di z 26.
Garis hidung = garis miring yang nyentuh ujung semua anak tangga; pagar, lereng, dan air semuanya diukur dari garis itu."""
import math, random
from klib import *
import tekstur, pelataran as pl
from pelataran import muka, polos, gabung, sapu, busur, bibir, giok_berdiri, ikal, panel_pagar, tiang_pagar
NAIK, MAJU = 13 / 16, 20.5 / 16; SL = NAIK / MAJU; MIR = math.hypot(1, SL)
Y1, Y2, Y3, YA = 15 * MAJU, 27.5 - MAJU, 27.5 + 15 * MAJU, 47.95      # garis hidung: tanjakan 1 habis | tanjakan 2 mulai | habis | tepi plaza
XD, XL = 7.4, 44.6                                     # sumbu pagar dalam dan luar
YT, YP, LB = 47., 50.5, 16.1                           # muka tembok teras | plaza mulai | lebar satu modul tembok
XA = 45.1 + LB * 2.5; YK, RK = 27., 21.4               # rumah air dan pusat kolam | jari-jari luar kolam
PB, TB, TS, KB = tekstur.PB, tekstur.TB, tekstur.TS, tekstur.KB; AIR = -.35


def garis(y): return NAIK + SL * y if y < Y1 else 13. if y < Y2 else 13 + SL * (y - Y2) if y < Y3 else 26.
def tg(m, vs, uv, arah): muka(m, vs, uv, arah, "tangga")
def lereng_ke(y, z, s=SL): return Matrix(((0, -1, 0, 0), (1, 0, 0, y), (s, 0, 1, z), (0, 0, 0, 1)))      # x modul jadi arah nanjak, tegaknya tetap tegak


def catmull(P, n):
    """garis halus lewat semua titik P, n titik per ruas."""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for i in range(n): t = i / n; o.append(((b * 2) + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * .5)
    return o + [P[-1]]


def pipa(m, P, R, sisi, mt, M=None, flat=1., n=5):      # tabung halus lewat titik P, tebalnya R
    q = catmull(P, n); r = [p.x for p in catmull([(a, 0, 0) for a in R], n)]; ring, LITE[0] = LITE[0], False; m.tube(q, [max(.012, a) for a in r], sisi, mt, M, flat=flat); LITE[0] = ring


def tarik(m, A, B, P, u0=0., mel=(1, 0, 0)):
    """tarik penampang lurus dari A ke B (sepanjang x atau y). P = [(d, z, bahan, v0, v1)], d = jarak ke arah "mel"; v dibaca di ruas yang berakhir di titik itu. Penampang jalan dari luar-bawah ke atas."""
    A, B, e = Vector(A), Vector(B), Vector(mel); L = (B - A).length; pw, pk = tekstur.AWAN, PB / 16
    for (d0, z0, *_), (d1, z1, mt, v0, v1) in zip(P, P[1:]):
        u, w = u0, L
        if abs(L - LB) < .01: u, w = (pw / 2, 6 * pw) if mt == "batu" and 8 < v1 < 8.8 else (pk / 2, 14 * pk) if mt == "tangga" and TB["kelopak"][0] < v1 < TB["kelopak"][1] else (u, w)      # satu modul tembok = 6 papan awan / 14 kelopak utuh, jadi nggak kepotong di sambungan
        muka(m, [A + e * d0 + Vector((0, 0, z0)), B + e * d0 + Vector((0, 0, z0)), B + e * d1 + Vector((0, 0, z1)), A + e * d1 + Vector((0, 0, z1))], [(u, v0), (u + w, v0), (u + w, v1), (u, v1)], e * (z1 - z0) + Vector((0, 0, d0 - d1)), mt)


def keliling(m, J, P, u=0.):      # sama kayak tarik, tapi belok: J = [(x, y, ex, ey)], sudutnya kesambung serong
    for (xa, ya, ea, fa), (xb, yb, eb, fb) in zip(J, J[1:]):
        L = math.hypot(xb - xa, yb - ya); e = Vector((yb - ya, xa - xb, 0)) / L; e = e if e.dot(Vector((ea + eb, fa + fb, 0))) > 0 else -e; q = lambda x, y, a, b, d, z: (x + a * d, y + b * d, z)
        for (d0, z0, *_), (d1, z1, mt, v0, v1) in zip(P, P[1:]): muka(m, [q(xa, ya, ea, fa, d0, z0), q(xb, yb, eb, fb, d0, z0), q(xb, yb, eb, fb, d1, z1), q(xa, ya, ea, fa, d1, z1)], [(u, v0), (u + L, v0), (u + L, v1), (u, v1)], e * (z1 - z0) + Vector((0, 0, d0 - d1)), mt)
        u += L


def bata(m, X, zb, zt, titik, arah, u0=0., z0=1.5):
    """muka tembok batu susun dari zb ke zt, dipotong tiap 3,6 (tinggi satu ulangan). X(z) = (kiri, kanan) di tinggi z. titik(a, z) = posisi 3D."""
    v = TB["susun"][0]; Z = sorted({zb, zt, *[z0 + 3.6 * i for i in range(-3, 10) if zb < z0 + 3.6 * i < zt]})
    for a, b in zip(Z, Z[1:]):
        k = math.floor(((a + b) / 2 - z0) / 3.6); q = lambda z: v + z - z0 - 3.6 * k; (l0, r0), (l1, r1) = X(a), X(b); p = [(l0, a), (r0, a), (r1, b), (l1, b)]; p = [c for i, c in enumerate(p) if math.dist(c, p[i - 1]) > 1e-4]
        if len(p) > 2: tg(m, [titik(x, z) for x, z in p], [(x + u0, q(z)) for x, z in p], arah)


# ------------------------------------------------ anak tangga + lantai
def undak(m):
    """satu tanjakan, sisi kanan (x 7,9 sampai 44,1, simetris di x 26). Hidungnya nonjol .1 biar ada garis bayangan."""
    rnd = random.Random(3); I, H, v0 = tekstur.INJAK, tekstur.HIDUNG, TB["undak"][0]
    for i in range(16):
        y, z = i * MAJU, (i + 1) * NAIK; P = [(y + MAJU, z, 0), (y - .05, z, I), (y - .10, z - .06, H), (y - .10, z - .20, 1.54), (y, z - .24, 1.58), (y, z - NAIK, 2.2)]
        for xa, xb, kar in ((7.9, 23.8, 0), (23.8, 28.2, 1), (28.2, 44.1, 0)):
            u, v = (TS["kundak"][0], TS["kundak"][2]) if kar else (rnd.uniform(0, 18), v0)
            for (ya, za, va), (yb, zb, vb) in zip(P, P[1:]): tg(m, [(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)], [(u, v + va), (u + xb - xa, v + va), (u + xb - xa, v + vb), (u, v + vb)], (0, zb - za, ya - yb + 1e-6))


def ubin(m, xa, xb, ya, yb, z, baris, balik=False, sb="x"):      # satu lajur ubin; sb = arah lajurnya
    v0, v1 = KB[baris]; v0, v1 = (v1, v0) if balik else (v0, v1); p = [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)]; uv = [(xa, v0), (xb, v0), (xb, v1), (xa, v1)] if sb == "x" else [(ya, v0), (ya, v1), (yb, v1), (yb, v0)]; muka(m, p, uv, (0, 0, 1), "kipas")


def lantai(m):
    for s in (-1, 1):
        X = lambda a, b: sorted((s * a, s * b))
        for a, b in ((7.9, 23.8), (28.2, 44.1)): ubin(m, *X(a, b), 20.5, 21.9, 13, "pita"); ubin(m, *X(a, b), 21.9, 24.7, 13, "A"); ubin(m, *X(a, b), 24.7, 27.5, 13, "A", True)      # bordes
        for ya, yb, z in ((20.5, 27.5, 13), (48., YP, 26), (-3, 0, .3)): ubin(m, *X(23.8, 28.2), ya, yb, z, "karpet", sb="y")
        for a, b in ((7.9, 23.8), (28.2, 45.1)): ubin(m, *X(a, b), 48., YP, 26, "B")      # bibir plaza
        for a, b in ((7.95, 23.8), (28.2, 46.)): ubin(m, *X(a, b), -3, 0, .3, "B")      # ambang kaki tangga
        tarik(m, (s * 27, -3, 0), (s * 46, -3, 0), [(0, -1.2, "batu", 0, 0), (0, .3, "batu", 6.9, 7.9)], mel=(0, -1, 0)); tarik(m, (s * 46, -3, 0), (s * 46, 0, 0), [(0, -1.2, "batu", 0, 0), (0, .3, "batu", 6.9, 7.9)], 5, (s, 0, 0)); ubin(m, *X(44.1, 45.1), Y3 + .8, 48., 26, "pita")
        sapu(m, [(s * 4.1, -4.06, 0, 1), (s * 7.95, -4.06, -s, 1), (s * 7.95, -.4, -s, 0)], bibir(), 4. + s)      # tepi parit di kaki lereng: kanal pasar pecah dua di sini
    pl.k.balok(m, 0, 48.22, 25.2, 13.9, .62, 1.32, .09, "lis", "lis"); ubin(m, -7.9, 7.9, 48.5, YP, 26, "B")


# ------------------------------------------------ pagar yang ikut nanjak
def tiang_lereng(h=3.25):
    m = pl.k.LM(); x0, x1, t = tekstur.SEL["kuncup"]; v0 = tekstur.BARIS["sel"][0]; vv = [.02, .06, .10, .34, .62, .98, 1.32, 1.48]; pl.k.balok(m, 0, 0, .2, .95, .95, h - .2, .08, "pos")
    pl.k.putar(m, [(r, h - .02 + d) for r, d in ((.27, 0), (.38, .12), (.28, .24), (.48, .44), (.55, .67), (.45, .97), (.22, 1.24), (.01, 1.38))], 10, lambda i, j: (x0 + (x1 - x0) * i / 10, v0 + vv[j])); return m


def pagar_tangga(m):
    """satu jalur pagar utuh (kaki sampai tepi plaza), dipasang empat kali. x = 0 di sumbunya."""
    b = tekstur.BARIS["bibir"][0]; P = [(-.55, -.95, 0, 0), (-.55, -.73, 3.04, 3.03), (-.55, .66, 3.03, 1.64), (-.46, .75, 1.64, 1.52), (.46, .75, 1.52, .58), (.55, .66, 1.52, 1.64), (.55, -.73, 1.64, 3.03), (.55, -.95, 3.03, 3.04)]; J = [(-.5, garis(-.5)), (Y1, 13), (Y2, 13), (Y3, 26), (YA, 26)]; u = 0.
    for (ya, za), (yb, zb) in zip(J, J[1:]):
        L = math.hypot(yb - ya, zb - za)
        for (x0, h0, *_), (x1, h1, va, vb) in zip(P, P[1:]): muka(m, [(x0, ya, za + h0), (x0, yb, zb + h0), (x1, yb, zb + h1), (x1, ya, za + h1)], [(u, b + va), (u + L, b + va), (u + L, b + vb), (u, b + vb)], (h0 - h1, 0, x1 - x0))
        u += L
    pn, tp, pb = panel_pagar(5.1 - .95, 2), tiang_lereng(), panel_pagar(7.1 - .95, 3); tr = lambda y, z: T(0, y, z, 90)
    for oy, oz in ((0, 0), (27.5, 13)):
        gabung(m, tiang_pagar(True, 3.5), tr(oy - .5, oz)); gabung(m, tiang_pagar(True, 2.8 if oz else 3.5), tr(oy + 19.9, oz + 13))
        for i in range(4): y = oy - .5 + 5.1 * (i + .5); gabung(m, pn, lereng_ke(y, garis(y)))
        for i in (1, 2, 3): y = oy - .5 + 5.1 * i; gabung(m, tp, tr(y, garis(y)))
    gabung(m, pb, lereng_ke(23.45, 13, 0)); k = pl.k      # ruas datar di bordes
    # batu genderang di ujung pagar: cincin giok berdiri di atas gulungan awan
    k.balok(m, 0, -2.85, -1.2, 1.36, 2.7, 2.02, .09, "fondasi", "lis"); k.balok(m, 0, -2.75, .82, 1.0, 2.2, .34, .07, "awan", "lis"); s = k.LM(); giok_berdiri(s, 1.42, .62, .62, 2.54, 28); gabung(m, s, tr(-2.75, 0)); [ikal(m, T(0, -2.75 + q * .95, 1.14, 90 * q), .34, w=.11) for q in (-1, 1)]


# ------------------------------------------------ lereng ukir di tengah + parit air di kiri kanannya
def lereng(m):
    """papan batu gelap: ombak di dasar, awan di atasnya. Air di parit |x| 4,3 sampai 6,85 merambat NAIK."""
    def papan(ya, yb, bag, v):      # v = dari dasar potongan, dalam stud
        x0, _, v0, _ = TS[bag]; za, zb = garis(ya) + .15, garis(yb) + .15; L = math.hypot(yb - ya, zb - za); tg(m, [(-3.9, ya, za), (3.9, ya, za), (3.9, yb, zb), (-3.9, yb, zb)], [(x0 + .02, v0 + v), (x0 + 7.78, v0 + v), (x0 + 7.78, v0 + v + L), (x0 + .02, v0 + v + L)], (0, -SL, 1))
    a = 4.2 / MIR; papan(0, a, "ombak", 0.); H = 6.2
    for y0, y1, mr in ((a, Y1, MIR), (Y1, Y2, 1.), (Y2, Y3, MIR), (Y3, YA, 1.)):
        y = y0; v = 1.2 if y0 == Y1 else 0.
        while y < y1 - 1e-4: d = min((y1 - y) * mr, H - v); papan(y, y + d / mr, "lereng", v); y += d / mr; v = (v + d) % H if v + d < H - 1e-4 else 0.
    J = [(0, garis(0)), (Y1, 13), (Y2, 13), (Y3, 26), (YA, 26)]; b = tekstur.BARIS["lis"][0]; au = tekstur.BARIS["aus"][0]
    for s in (-1, 1):
        u = 0.; P = [(3.9, .10, 0, 0), (3.9, .46, b, b + .36), (3.95, .52, au + .06, au + .18), (4.25, .52, b + .1, b + .4), (4.3, .46, au + .06, au + .18), (4.3, -.7, b, b + .6)]
        for (ya, za), (yb, zb) in zip(J, J[1:]):
            L = math.hypot(yb - ya, zb - za)
            for (x0, h0, *_), (x1, h1, va, vb) in zip(P, P[1:]): muka(m, [(s * x0, ya, za + h0), (s * x0, yb, zb + h0), (s * x1, yb, zb + h1), (s * x1, ya, za + h1)], [(u, va), (u + L, va), (u + L, vb), (u, vb)], (s * (h0 - h1), 0, x1 - x0))
            u += L
        muka(m, [(s * x, 0, garis(0) + h) for x, h in ((3.9, -2), (4.3, -2), (4.3, .46), (4.25, .52), (3.95, .52), (3.9, .46))], [(x, 6.2 + h * .1) for x, h in ((3.9, 0), (4.3, 0), (4.3, 1), (4.25, 1), (3.95, 1), (3.9, 1))], (0, -1, 0))
        for y in [1.6 + 2.3 * i for i in range(8)] + [Y2 + 1.7 + 2.3 * i for i in range(8)] + [Y1 + 1.8, Y1 + 5.1]:      # batu serong di dasar parit, bikin airnya beriak
            for q in (-1, 1):
                c = s * 5.575; z = lambda y_, h: garis(y_) + h; A, B = (c + q * 1.28, y - .55), (c, y + .35); w = .20; e = [(A[0], A[1]), (B[0], B[1]), (B[0], B[1] + w), (A[0], A[1] + w)]; top = [(x, y_, z(y_, -.245)) for x, y_ in e]; kx, _, kv, _ = TS["karang"]; tg(m, top, [(kx + 1, kv + 1), (kx + 2.5, kv + 1), (kx + 2.5, kv + 1.2), (kx + 1, kv + 1.2)], (0, -SL, 1))
                for i, j, ar in ((0, 1, (0, -1, .2)), (2, 3, (0, 1, 0))): tg(m, [top[i], top[j], (e[j][0], e[j][1], z(e[j][1], -.5)), (e[i][0], e[i][1], z(e[i][1], -.5))], [(kx + 1, kv + 2), (kx + 2.5, kv + 2), (kx + 2.5, kv + 1.7), (kx + 1, kv + 1.7)], ar)
        muka(m, [(s * 4.3, 0, -1.3), (s * 6.9, 0, -1.3), (s * 6.9, 0, garis(0) - .3), (s * 4.3, 0, garis(0) - .3)], [(0, 6.9), (2.6, 6.9), (2.6, 7.9), (0, 7.9)], (0, -1, 0)); muka(m, [(s * 4.3, 47.97, 25.2), (s * 6.9, 47.97, 25.2), (s * 6.9, 47.97, 26.4), (s * 4.3, 47.97, 26.4)], [(0, 6.9), (2.6, 6.9), (2.6, 7.9), (0, 7.9)], (0, -1, 0))
    x0, _, v0, _ = TS["ombak"]; tg(m, [(-3.9, 0, -1.3), (3.9, 0, -1.3), (3.9, 0, garis(0) + .15), (-3.9, 0, garis(0) + .15)], [(x0 + .02, v0), (x0 + 7.78, v0), (x0 + 7.78, v0 + 2.2), (x0 + .02, v0 + 2.2)], (0, -1, 0))


def lembar(m, G, uv, mt="jeram", tebal=.02):      # lembar air dua sisi; G[i][j] = titik
    n = len(G[0]); vs = [Vector(p) for r in G for p in r]; us = [q for r in uv for q in r]; fs = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(G) - 1) for j in range(n - 1)]; N = [Vector() for _ in vs]
    for f in fs: q = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]]); [N[i].__iadd__(q) for i in f]
    for s in (1, -1): m.add([tuple(v + q.normalized() * tebal * s) for v, q in zip(vs, N)], [f[::s] for f in fs], mt, uvs=us)


def air_tangga(m):
    m.add([(-6.88, -3., AIR), (6.88, -3., AIR), (6.88, .02, AIR), (-6.88, .02, AIR)], [(0, 1, 2, 3)], "water"); J = [(0, garis(0)), (Y1, 13), (Y2, 13), (Y3, 26), (47.93, 26)]
    for s in (-1, 1):
        x0, x1 = sorted((s * 4.28, s * 6.88)); u = 0.; muka(m, [(x0, -.03, AIR), (x1, -.03, AIR), (x1, -.03, garis(0) - .23), (x0, -.03, garis(0) - .23)], [(0, 0), (.43, 0), (.43, .1), (0, .1)], (0, -1, 0), "jeram", 1)
        for (ya, za), (yb, zb) in zip(J, J[1:]):
            L = math.hypot(yb - ya, zb - za); q = lambda h: [(x0, ya, za + h), (x1, ya, za + h), (x1, yb, zb + h), (x0, yb, zb + h)]; m.add(q(-.30), [(0, 1, 2, 3)], "water"); muka(m, q(-.21), [(0, u / 9), (.43, u / 9), (.43, (u + L) / 9), (0, (u + L) / 9)], (0, 0, 1), "jeram", 1); u += L


# ------------------------------------------------ sisi luar tangga
def sisi(m):
    x = XL + .45
    for s in (-1, 1):
        t = lambda y, z: (s * x, y, z); L = lambda z: (max(-.5, (z - NAIK) / SL) if z <= 13 else Y2 + (z - 13) / SL, YT); bata(m, L, -1.3, 13., t, (s, 0, 0), z0=-1.4 + 3.6); bata(m, lambda z: (Y2 + (z - 13) / SL, YT), 13., 26., t, (s, 0, 0), z0=-1.4 + 3.6)
        tarik(m, (s * x, -1.4, 0), (s * x, YT, 0), [(1.0, -1.3, "batu", 0, 0), (1.0, .10, "batu", 6.9, 7.9), (.9, .20, "batu", 14.06, 14.18), (.62, .20, "batu", 6.1, 6.4), (.50, 1.40, "tangga", TB["kelopak"][0] + .02, TB["kelopak"][1] - .02), (.40, 1.5, "batu", 14.06, 14.18), (0, 1.5, "batu", 6.1, 6.5)], 0, (s, 0, 0)); muka(m, [(s * (x + a), -1.4, z) for a, z in ((0, -1.3), (1., -1.3), (1., .1), (.9, .2), (.5, 1.4), (.4, 1.5), (0, 1.5))], [(a, 6.95 + z * .3) for a, z in ((0, 0), (1., 0), (1., 1), (.9, 1), (.5, 2), (.4, 2), (0, 2))], (0, -1, 0))
        J = [(2.2, garis(2.2)), (Y1, 13), (Y2, 13), (Y3, 26), (YT, 26)]; b = tekstur.BARIS["awan"][0]; u = 0.      # pita awan di bawah pagar, ikut nanjak
        for (ya, za), (yb, zb) in zip(J, J[1:]):
            Lp = math.hypot(yb - ya, zb - za)
            for h0, h1, d0, d1, v0, v1, ar in ((-.9, -1.62, .22, .22, b + .64, b + .01, (s, 0, 0)), (-1.62, -1.75, .22, 0, 14.06, 14.18, (s * .5, 0, -1))): muka(m, [(s * (x + d0), ya, za + h0), (s * (x + d0), yb, zb + h0), (s * (x + d1), yb, zb + h1), (s * (x + d1), ya, za + h1)], [(u, v0), (u + Lp, v0), (u + Lp, v1), (u, v1)], ar)
            u += Lp
        ya, yb = 18.2, 28.2; g = lambda a, d, z: (s * (x + d), a, z)      # tiang tembok di bawah bordes, papan awan gelap + cincin giok
        bata(m, lambda z: (ya, yb), 1.5, 11.2, lambda a, z: g(a, .5, z), (s, 0, 0), 4., -1.4 + 3.6)
        for a, ar in ((ya, -1), (yb, 1)): bata(m, lambda z: (0, .5), 1.5, 11.2, lambda d, z, a=a: g(a, d, z), (0, ar, 0), 2., -1.4 + 3.6)
        tarik(m, (s * x, ya - .2, 0), (s * x, yb + .2, 0), [(.5, 11.2, "batu", 0, 0), (.7, 11.3, "batu", 14.06, 14.18), (.7, 11.95, "batu", b, b + .65), (.6, 12.05, "batu", 14.06, 14.18), (0, 12.05, "batu", 6.1, 6.6)], 3, (s, 0, 0)); [muka(m, [g(a, d, z) for d, z in ((0, 11.2), (.5, 11.2), (.7, 11.3), (.7, 11.95), (.6, 12.05), (0, 12.05))], [(d, 6.2 + z * .3) for d, z in ((0, 0), (.5, 0), (.7, 0), (.7, 1), (.6, 1), (0, 1))], (0, ar, 0)) for a, ar in ((ya - .2, -1), (yb + .2, 1))]
        papan_awan(m, T(s * (x + .5), 23.2, 6.35, 90 * s), 7.8, 7.4, 2.35)


def papan_awan(m, M, w, h, R, g_=.55):
    """papan batu gelap berawan dibingkai lis, cincin giok di tengah. Pusat di 0,0; ngadep -Y."""
    s = pl.k.LM(); x0, _, v0, v1 = TS["lereng"]; Z = [-h / 2]; H = v1 - v0
    while Z[-1] < h / 2 - 1e-6: Z.append(min(h / 2, Z[-1] + H))
    for a, b in zip(Z, Z[1:]): tg(s, [(-w / 2, -.06, a), (w / 2, -.06, a), (w / 2, -.06, b), (-w / 2, -.06, b)], [(x0 + 3.9 - w / 2 + .02, v0), (x0 + 3.9 + w / 2 - .02, v0), (x0 + 3.9 + w / 2 - .02, v0 + b - a), (x0 + 3.9 - w / 2 + .02, v0 + b - a)], (0, -1, 0))
    b = tekstur.BARIS["lis"][0]; I, O = (w / 2, h / 2), (w / 2 + g_, h / 2 + g_); C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        (ax, az), (bx, bz) = C[i], C[(i + 1) % 4]; L = w if i % 2 == 0 else h; f = lambda K, d: [(ax * K[0], -d, az * K[1]), (bx * K[0], -d, bz * K[1])]; i0, o0, i1, o1 = f(I, .06), f(O, 0), f((I[0] + .08, I[1] + .08), .24), f((O[0] - .08, O[1] - .08), .24); n = Vector((ax + bx, 0, az + bz)); u = 4. * i
        for p, q, va, vb, ar in ((i0, i1, 14.06, 14.18, -n - Vector((0, 1, 0))), (i1, o1, b + .06, b + .54, Vector((0, -1, 0))), (o1, o0, 14.06, 14.18, n - Vector((0, .3, 0)))): muka(s, p + q[::-1], [(u, va), (u + L, va), (u + L, vb), (u, vb)], ar)
    if R: r = pl.k.LM(); giok_berdiri(r, R, R * .56, .5, 0, 32); gabung(s, r, T(0, -.30, 0))
    gabung(m, s, M)


# ------------------------------------------------ tembok teras
def pagar_atas(m, n=3):      # batu tepi + pagar di atas tembok, sumbunya y .4
    b = tekstur.BARIS["bibir"][0]; tarik(m, (-LB / 2, .4, 26), (LB / 2, .4, 26), [(.55, -.02, "batu", 0, 0), (.55, .66, "batu", b + 2.32, b + 1.64), (.46, .75, "batu", b + 1.64, b + 1.52), (-.46, .75, "batu", b + 1.52, b + .58), (-.55, .66, "batu", b + 1.52, b + 1.64), (-.55, -.02, "batu", b + 1.64, b + 2.32)], 0, (0, -1, 0)); w = LB / n; pn = panel_pagar(w - .95, 2)
    for i in range(n): gabung(m, pn, T(-LB / 2 + w * (i + .5), .4, 26))      # tiangnya dipasang sendiri (Tiang_Teras)
def tiang_tembok(m, x0, x1, z0=1.5, z1=22.3, d=.55, u=3.):
    b, pg = KB["pilar"][0], tekstur.PLG; va, vb = (b + pg / 2, b + pg - .02) if x0 < 0 else (b + .02, b + pg / 2); H = [z0 + (z1 - z0) * i / 4 for i in range(5)]      # satu gambar awan utuh pas selebar tiang (dua belahan modul)
    for a, c in zip(H, H[1:]): muka(m, [(x0, -d, a), (x1, -d, a), (x1, -d, c), (x0, -d, c)], [(.03, va), (.03, vb), (tekstur.PTG - .03, vb), (tekstur.PTG - .03, va)], (0, -1, 0), "kipas")
    for x, s in ((x0, -1), (x1, 1)):
        if abs(abs(x) - LB / 2) > .01: bata(m, lambda z: (0, d), z0, z1, lambda a, z, x=x: (x, -a, z), (s, 0, 0), u + 5)
KAKI = [(1.0, -1.3, "batu", 0, 0), (1.0, .10, "batu", 6.9, 7.9), (.9, .20, "batu", 14.06, 14.18), (.72, .20, "batu", 6.1, 6.4), (.62, 1.40, "tangga", TB["kelopak"][0] + .02, TB["kelopak"][1] - .02), (.55, 1.5, "batu", 14.06, 14.18), (0, 1.5, "batu", 6.1, 6.6)]
LISP = [(0, 22.3, "batu", 0, 0), (.62, 22.45, "batu", 6.1, 6.6), (.62, 23.1, "batu", 8.1, 8.75), (.95, 23.25, "batu", 14.06, 14.18), (.95, 23.85, "batu", 6.1, 6.7), (.72, 23.95, "batu", 14.06, 14.18), (.80, 25.15, "tangga", TB["kelopak"][1] - .02, TB["kelopak"][0] + .02), (1.12, 25.3, "batu", 14.06, 14.18), (1.12, 25.9, "batu", 6.1, 6.7), (1.02, 26., "batu", 14.06, 14.18), (-.95, 26., "batu", 14.4, 16.4)]


def tembok(m, papan):
    """satu modul 16,1 stud. y 0 = muka tembok, ngadep -Y. papan: ada panel awan + cincin giok di tengahnya."""
    a = LB / 2; tarik(m, (-a, 0, 0), (a, 0, 0), KAKI, 1, (0, -1, 0)); tarik(m, (-a, 0, 0), (a, 0, 0), LISP, 4, (0, -1, 0)); bata(m, lambda z: (-a, a), 1.5, 22.3, lambda x, z: (x, 0, z), (0, -1, 0)); tiang_tembok(m, -a, -a + 1.35); tiang_tembok(m, a - 1.35, a, u=4.35); ubin(m, -a, a, .95, YP - YT, 26, "B")
    if papan: papan_awan(m, T(0, 0, 12.1), 7.8, 12.4, 2.75)
    pagar_atas(m)


def pancuran(m):
    """kepala naga batu pembuang air hujan di bibir teras. Ngadep -Y, pangkalnya di y 0."""
    q0 = tekstur.BARIS["polos"][0] + .1; V = Vector
    def loft(St, F=Matrix(), n=10):
        R = [[V((math.cos(TAU * i / n + .314) * w, -y, (up + dn) / 2 + math.sin(TAU * i / n + .314) * (up - dn) / 2)) for i in range(n)] for y, w, up, dn in St]
        for a, b, sa, sb in zip(R, R[1:], St, St[1:]):
            for i in range(n): j = (i + 1) % n; f = [a[i], a[j], b[j], b[i]]; c = V((0, -(sa[0] + sb[0]) / 2, (sa[2] + sa[3] + sb[2] + sb[3]) / 4)); muka(m, [F @ p for p in f], [(i * .3 + 2, q0 + sa[0]), (i * .3 + 2.3, q0 + sa[0]), (i * .3 + 2.3, q0 + sb[0]), (i * .3 + 2, q0 + sb[0])], F.to_3x3() @ (sum(f, V()) / 4 - c))
        muka(m, [F @ p for p in R[-1]], [(3 + p.x, q0 + 1 + p.z) for p in R[-1]], F.to_3x3() @ V((0, -1, 0)))
    loft([(-.3, .52, .55, -.50), (.45, .56, .62, -.42), (.85, .62, .70, -.20), (1.20, .50, .48, -.08), (1.55, .42, .34, -.05), (1.92, .47, .54, .0), (2.14, .36, .54, .12), (2.24, .18, .44, .22)]); loft([(.5, .42, .02, -.30), (1.0, .38, -.02, -.28), (1.5, .28, .06, -.16), (1.72, .13, .14, .0)], T(0, 0, -.12) @ Matrix.Translation(V((0, -.5, 0))) @ RX(24) @ Matrix.Translation(V((0, .5, 0))))
    for s in (-1, 1): pipa(m, [(s * .26, -.75, .60), (s * .42, -.25, .98), (s * .52, .15, 1.02)], [.13, .11, .02], 5, "carve", n=3); bola(m, V((s * .47, -1.0, .38)), .15, "carve", 7); pipa(m, [(s * .30, -1.35, .42), (s * .56, -1.02, .62), (s * .66, -.55, .66)], [.05, .10, .02], 5, "carve", n=3); ikal(m, T(s * .62, -.38, -.30, 90), .22, "carve", .075, 10, 4)


def rumah_air(m):
    """modul tembok dengan rumah batu yang nonjol 3,2: cincin giok besar, airnya keluar dari lubangnya. Atap teritis kecil di atasnya."""
    a, D, w, zc, h = LB / 2, 3.2, 7.1, 15.3, 6.3; tarik(m, (-a, 0, 0), (a, 0, 0), LISP, 4, (0, -1, 0)); ubin(m, -a, a, .95, YP - YT, 26, "B"); pagar_atas(m); b = tekstur.BARIS["awan"][0]
    for s in (-1, 1): bata(m, lambda z: (s * w, s * a) if s > 0 else (-a, -w), 1.5, 22.3, lambda x, z: (x, 0, z), (0, -1, 0)); tarik(m, (s * w, 0, 0), (s * a, 0, 0), KAKI, 1, (0, -1, 0)); bata(m, lambda z: (0, D), 1.5, 22.2, lambda q, z: (s * w, -q, z), (s, 0, 0), 3)
    kel = [(w, 0, 1, 0), (w, -D, 1, -1), (-w, -D, -1, -1), (-w, 0, -1, 0)]; keliling(m, kel, KAKI, 2); m.add([(-w, -D, 22.79), (w, -D, 22.79), (w, 0, 22.79), (-w, 0, 22.79)], [(0, 1, 2, 3)], "wood"); bata(m, lambda z: (-w, w), 1.5, zc - h, lambda x, z: (x, -D, z), (0, -1, 0), 7); bata(m, lambda z: (-h, h), zc + h, 22.2, lambda x, z: (x, -D, z), (0, -1, 0), 9)
    for s in (-1, 1): bata(m, lambda z: (s * h, s * w) if s > 0 else (-w, -h), zc - h, 22.2, lambda x, z: (x, -D, z), (0, -1, 0), 2.)
    x0, _, v0, _ = TS["lereng"]; n = 8; r = 4.7      # papan gelap berlubang bundar, tiap perempat pakai potongan awan yang dicermin
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i in range(n):
                P = []
                for t in (i, i + 1): c, q = math.cos(math.pi / 2 * t / n), math.sin(math.pi / 2 * t / n); o = min(h / c if c > 1e-6 else 9e9, h / q if q > 1e-6 else 9e9); P.append(((c * r, q * r), (c * o, q * o)))
                pts = [P[0][0], P[0][1]] + ([(h, h)] if i == n // 2 - 1 and False else []) + [P[1][1], P[1][0]]; tg(m, [(sx * x, -D - .02, zc + sz * z) for x, z in pts], [(x0 + .1 + x * 7.6 / h * .82, v0 + .05 + (z if sz > 0 else h - z) * 6.1 / h) for x, z in pts], (0, -1, 0))
                ua, ub = (r * math.pi / 2 * t / n for t in (i, i + 1)); muka(m, [(sx * P[0][0][0], -D, zc + sz * P[0][0][1]), (sx * P[1][0][0], -D, zc + sz * P[1][0][1]), (sx * P[1][0][0], -.1, zc + sz * P[1][0][1]), (sx * P[0][0][0], -.1, zc + sz * P[0][0][1])], [(ua, 2.4), (ub, 2.4), (ub, 5.5), (ua, 5.5)], (-sx * (P[0][0][0] + P[1][0][0]), 0, -sz * (P[0][0][1] + P[1][0][1])), "tangga")
    m.add([(math.cos(TAU * i / 32) * 4.75, -.1, zc + math.sin(TAU * i / 32) * 4.75) for i in range(32)], [tuple(range(32))], "ridge"); g = pl.k.LM(); giok_berdiri(g, 6.0, 4.25, 1.25, zc, 48); gabung(m, g, T(0, -D - .35, 0)); L = tekstur.BARIS["lis"][0]
    keliling(m, kel, [(0, 22.0, "batu", 0, 0), (.3, 22.1, "batu", 14.06, 14.18), (.3, 22.75, "batu", b, b + .65), (0, 22.8, "batu", 14.06, 14.18)], 3)
    # teritis: genteng lengkung, ujungnya naik
    W, DP, z0, H = 8.4, D + 2.3, 22.75, 3.5; S = lambda c, d, t=0.: Vector((c * (W + .55 * (1 - d)), -DP * (1 - d), z0 + H * (.42 * d + .58 * d ** 2) + 1.05 * abs(c) ** 5 * (1 - d) ** 1.5 - t)); CC = [math.copysign(1 - (1 - abs(q)) ** 1.6, q) for q in [-1 + i / 8 for i in range(17)]]; DD = (0, .12, .3, .5, .75, 1.); n = len(CC); m.row = 1.5; sj = [0.]
    for q, e in zip(DD, DD[1:]): sj.append(sj[-1] + (S(0, e) - S(0, q)).length)
    v = [S(c, d) for d in DD for c in CC]; m.add(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(DD) - 1) for j in range(n - 1)], "tile", None, [(p.x * 1.9, sj[i // n] * 1.7) for i, p in enumerate(v)])
    v = [S(c, d, .22) for d in DD for c in CC]; m.add(v, [(i * n + j + n, i * n + j + n + 1, i * n + j + 1, i * n + j) for i in range(len(DD) - 1) for j in range(n - 1)], "wood"); v = [S(c, 0, t) for t in (0, .22) for c in CC]; m.add(v, [(n + j, n + j + 1, j + 1, j) for j in range(n - 1)], "gold"); ring, LITE[0] = LITE[0], False
    for s in (-1, 1): m.sweep([S(s, d, -.02) for d in DD], .34, .32, "ridge"); p = S(s, 0); ikal(m, T(p.x, p.y + .15, p.z + .25, -65 if s > 0 else -115), .42, "ridge", .12); m.add([tuple(S(s, d, t)) for d in DD for t in (0, .22)], [tuple((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::s]) for i in range(len(DD) - 1)], "teal")
    LITE[0] = ring
    for x in [-6.6 + 2.2 * i for i in range(7)]: m.box(x, -D - .85, 22.50, .36, 1.9, .40, "red"); polos(m, [(x - .19, -D - 1.81, 22.50), (x + .19, -D - 1.81, 22.50), (x + .19, -D - 1.81, 22.91), (x - .19, -D - 1.81, 22.91)], (0, -1, 0))      # usuk merah, ujungnya emas


def air_rumah(m):
    """air dari lubang cincin: dua lapis, tebal di tengah. y 0 = muka tembok."""
    D, zc = 3.2, 15.3; n = 12; ztop = zc - 2.35; za = AIR - .02
    m.add([(-3.75, -.2, ztop - .05), (3.75, -.2, ztop - .05), (3.75, -4.1, ztop - .05), (-3.75, -4.1, ztop - .05)], [(3, 2, 1, 0)][::1], "water")
    for lap, (lb, maju, su, geser) in enumerate(((3.55, 1.0, 5.5, 0.), (2.5, 1.55, 4.1, .37))):
        G, U = [], []
        for i in range(13):
            t = i / 12; z = ztop - (ztop - za) * t ** 1.75; y = -4.0 - maju * 2.1 * t ** .62; L = (ztop - z) * .9 + 2.6 * t; r, q = [], []
            for j in range(n + 1): c = -1 + 2 * j / n; c *= 1 + (.09 * math.sin(t * 11 + lap * 2 + (c > 0) * 1.7) + .05 * math.sin(t * 23 + (c > 0) * 4)) * t * (abs(c) > .8); g = .10 * math.sin(c * 9 + lap * 2) * t + .08 * math.sin(c * 17 + t * 3) * t; r.append((c * lb * (1 + .12 * t), y - .75 * (1 - c * c) * min(1, t * 4) + g, z)); q.append(((c * lb) / su + geser, 1 - L / 9 - geser))
            G.append(r); U.append(q)
        lembar(m, G, U)
    for s in (-1, 1):      # helai yang misah di pinggir
        for x, lb, t0, t1, u0 in ((3.72, .30, .10, 1., .1), (4.12, .16, .28, 1., .55), (3.95, .20, .45, .92, .8)):
            G, U = [], []
            for i in range(8): t = t0 + (t1 - t0) * i / 7; z = ztop - (ztop - za) * t ** 1.75; y = -4.0 - 2.0 * t ** .62; k = lb * math.sin(math.pi * min(1, (i + .3) / 4)) * (1 - .5 * (i == 7)); r = s * (x + .35 * t + .08 * math.sin(i * 2 + x * 9)); G.append([(r - k, y, z), (r + k, y - .05, z)]); U.append([(u0, 1 - (ztop - z) / 9), (u0 + lb / 2.2, 1 - (ztop - z) / 9)])
            lembar(m, G, U)
    n = 22; pb = lambda q, a: (math.cos(a) * (3.9 + q * 2.1), -6.5 + math.sin(a) * (1.0 + q * 2.3), AIR + .05 - .03 * q)      # buih di permukaan kolam, melebar keluar
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        for q0, q1 in ((-.9, 0), (0, .6), (.6, 1.)): muka(m, [pb(q0, a), pb(q0, b), pb(q1, b), pb(q1, a)], [(a * .64, q0 * .16), (b * .64, q0 * .16), (b * .64, q1 * .16), (a * .64, q1 * .16)], (0, 0, 1), "jeram", 1)


# ------------------------------------------------ kolam teratai
def batu_basah(m, x, y, z, r, rnd):
    """batu kali: bola dipencet noise, dasarnya datar."""
    x0, x1, v0, v1 = TS["karang"]; nb, nk = 9, 5; of = Vector((rnd.uniform(0, 50), rnd.uniform(0, 50), 3)); gp = rnd.uniform(.55, .85); pt = {}
    for i in range(nk + 1):
        for j in range(nb): b, a = math.pi / 2 * i / nk - .25 * (i == 0), TAU * j / nb; d = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); q = r * (1 + .42 * noise.noise(d * 1.5 + of) + .16 * noise.noise(d * 4 + of)); pt[i, j] = Vector((x + d.x * q * 1.15, y + d.y * q, z + d.z * q * gp))
    for i in range(nk):
        for j in range(nb):
            q = [pt[i, j], pt[i, (j + 1) % nb], pt[i + 1, (j + 1) % nb], pt[i + 1, j]] if i < nk - 1 else [pt[i, j], pt[i, (j + 1) % nb], pt[nk, 0]]; u = [(x0 + .1 + (x1 - x0 - .2) * (j + e) / nb, v0 + .1 + (v1 - v0 - .2) * (i + f) / nk) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))][:len(q)]; c = sum(q, Vector()) / len(q); tg(m, q, u, c - Vector((x, y, z - r * .4)))


def daun_teratai(m, x, y, r, rnd):      # daun bundar bertakik, pinggirnya turun ke air (kalau naik, sisi belakangnya kelihatan bolong dari samping)
    x0, _, v0, _ = TS["daun"]; p = rnd.uniform(0, TAU); n = 12; z = AIR + rnd.uniform(.05, .10); A = [p + .16 + (TAU - .32) * i / n for i in range(n + 1)]; f = lambda a, q, h: (x + math.cos(a) * r * q, y + math.sin(a) * r * q, z + h); uv = lambda a, q: (x0 + 1.3 + math.cos(a - p) * 1.27 * q, v0 + 1.3 + math.sin(a - p) * 1.27 * q); tepi = [-.035 - .02 * math.sin(a * 3 + p) for a in A]
    for i in range(n): a, b = A[i], A[i + 1]; tg(m, [f(a, .72, 0), f(b, .72, 0), (x, y, z + .0)], [uv(a, .72), uv(b, .72), (x0 + 1.3, v0 + 1.3)], (0, 0, 1)); tg(m, [f(a, .72, 0), f(a, 1, tepi[i]), f(b, 1, tepi[i + 1]), f(b, .72, 0)], [uv(a, .72), uv(a, 1), uv(b, 1), uv(b, .72)], (0, 0, 1))


def bunga(m, x, y, z, s, rnd, buka=1.):
    x0, x1, v0, v1 = TS["bunga"]; w = x1 - x0; bx, _, bv, _ = TS["biji"]; g = rnd.uniform(0, TAU)
    for lap, (n, el, L, lb) in enumerate(((8, .30, 1.25, .62), (8, .72, 1.15, .58), (5, 1.12, .95, .50))):
        for i in range(n):
            a = g + TAU * (i + .5 * lap) / n; d, k = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0)); e = el + (1.2 - el) * (1 - buka); G, U = [], []
            for t, q in ((0, .30), (.35, .95), (.7, .85), (1., .04)): c = Vector((x, y, z)) + (d * (math.cos(e) * t + .10) + Vector((0, 0, math.sin(e) * t + .35 * t * t * (1.2 - e)))) * L * s; G.append([c - k * lb * q * s * .5 + d * 0, c - d * .10 * q * s, c + k * lb * q * s * .5]); U.append([((x0 + .05 + (w - .1) * h) / PB, (v0 + .03 + (v1 - v0 - .06) * t) / PB) for h in (.5 - q / 2, .5, .5 + q / 2)])
            lembar(m, G, U, "tangga", .012)
    n = 7; P = [(x + .26 * s * math.cos(TAU * i / n), y + .26 * s * math.sin(TAU * i / n), z + .42 * s) for i in range(n)]; tg(m, P, [(bx + .5 + .4 * math.cos(TAU * i / n), bv + .5 + .4 * math.sin(TAU * i / n)) for i in range(n)], (0, 0, 1)); [tg(m, [P[i], P[(i + 1) % n], (x + .12 * s * math.cos(TAU * (i + 1) / n), y + .12 * s * math.sin(TAU * (i + 1) / n), z), (x + .12 * s * math.cos(TAU * i / n), y + .12 * s * math.sin(TAU * i / n), z)], [(bx + .1, bv + .5), (bx + .5, bv + .5), (bx + .5, bv + .1), (bx + .1, bv + .1)], (math.cos(TAU * (i + .5) / n), math.sin(TAU * (i + .5) / n), 0)) for i in range(n)]
    pipa(m, [(x, y, AIR - .3), (x + .1 * s, y, (AIR + z) / 2), (x, y, z + .05)], [.07, .07, .07], 5, "leaf_b", n=2)


def kolam(m):      # pusat kolam di 0,0; tembok di +y (y 20)
    a = 78; sapu(m, busur(RK, 180 - a, 360 + a, 46, -1), bibir(luar=True), 2.); rnd = random.Random(12); pakai = [(0, 13.2, 5.)]
    def cari(r, lo, hi):
        for _ in range(300):
            q, a_ = math.sqrt(rnd.uniform(lo * lo, hi * hi)), rnd.uniform(0, TAU); x, y = q * math.cos(a_), q * math.sin(a_)
            if y < 15 and all(math.hypot(x - b, y - c) > r + d for b, c, d in pakai): pakai.append((x, y, r)); return x, y
    for x, y, r in ((-5.6, 15.4, 1.9), (-7.9, 16.9, 1.3), (5.9, 14.9, 1.6), (4.6, 17.0, 1.2), (8.0, 16.6, 1.5), (-4.2, 11.4, .9), (3.1, 10.2, .8), (-16.4, 8.2, 1.2), (15.6, -9.4, 1.4), (17.0, -7.2, .9)): batu_basah(m, x, y, AIR - .35, r, rnd); pakai.append((x, y, r))
    pusat = [(-10, 2), (9, 3), (-5, -11), (8, -10), (-14, -6), (1, -4)]
    for i in range(34):
        r = rnd.uniform(.9, 1.9)
        for _ in range(60):      # berkelompok, bukan disebar rata
            cx, cy = rnd.choice(pusat); x, y = cx + rnd.gauss(0, 2.7), cy + rnd.gauss(0, 2.7)
            if math.hypot(x, y) < 19.2 - r and all(math.hypot(x - b, y - c) > (r + d) * .93 for b, c, d in pakai): pakai.append((x, y, r)); daun_teratai(m, x, y, r, rnd); break
    for i, (cx, cy) in enumerate(pusat + [(-11, 5), (11, -7), (-3, -13)]): x, y = cx + rnd.uniform(-2, 2), cy + rnd.uniform(-2, 2); bunga(m, x, y, AIR + rnd.uniform(.9, 1.6), rnd.uniform(1.0, 1.35), rnd, 1. if i % 3 else .25)


def air_kolam(m):
    n = 64; r = RK - 1.05; m.add([(r * math.cos(TAU * i / n), min(YT - YK - .02, r * math.sin(TAU * i / n)), AIR) for i in range(n)], [tuple(range(n))], "water"); m.add([(-7.1, 19.9, AIR), (7.1, 19.9, AIR), (7.1, 21, AIR), (-7.1, 21, AIR)], [(0, 1, 2, 3)], "water")


# ------------------------------------------------ cincin giok di bordes
YC, ZC, RC = 22.75, 18.15, 4.4
def cincin_bordes(m):
    k = pl.k; k.balok(m, 0, 0, 13.05, 7.4, 3.6, .55, .1, "fondasi", "lis"); k.balok(m, 0, 0, 13.6, 5.6, 2.6, .55, .08, "awan", "lis"); s = k.LM(); giok_berdiri(s, RC, 2.95, 1.35, ZC, 56); gabung(m, s, Matrix())
    for q in (-1, 1): ikal(m, T(q * 2.15, 0, 14.12, 0 if q > 0 else 180), .72, w=.24, n=18, sisi=7); ikal(m, T(q * 1.25, 0, 14.12, 0 if q > 0 else 180), .34, w=.14)


# ------------------------------------------------ naga
L_ = garis
JALUR = [(-2.6, 1.3, L_(1.3) - .15), (-1.6, 2.9, L_(2.9) + .35), (.8, 4.7, L_(4.7) + .62), (2.15, 7.2, L_(7.2) + .80), (1.0, 10.0, L_(10.) + .98), (-1.5, 12.2, L_(12.2) + 1.12), (-2.0, 15.0, L_(15.) + 1.75), (-.85, 18.6, 16.0), (0, YC, ZC), (.75, 26.6, 19.0), (2.1, 30.2, 18.5), (1.7, 33.6, L_(33.6) + 1.12), (-.9, 35.9, L_(35.9) + 1.08), (-2.2, 38.5, L_(38.5) + 1.10), (-.9, 41.2, L_(41.2) + 1.25), (1.5, 42.6, L_(42.6) + 1.9), (2.75, 44.4, 27.4), (1.95, 46.4, 29.7), (-.2, 46.75, 31.3), (-1.75, 45.2, 32.1), (-1.45, 43.0, 32.0), (-.55, 41.3, 31.2)]
TEBAL = [.10, .26, .46, .64, .80, .93, 1.02, 1.08, 1.10, 1.10, 1.10, 1.08, 1.06, 1.05, 1.04, 1.03, 1.0, .97, .94, .92, .92, .95]


def badan():
    """jalur badan dipotong rata menurut panjang sisik: tiap 10 satuan = satu ulangan tekstur. Balikannya daftar (titik, arah, atas, tebal)."""
    n = 24; P = catmull(JALUR, n); R = [p.x for p in catmull([(r, 0, 0) for r in TEBAL], n)]; U = [0.]
    for i in range(1, len(P)): U.append(U[-1] + (P[i] - P[i - 1]).length / max(.5, (R[i] + R[i - 1]) / 2))
    N = round(U[-1] / 10 * 12); o = []; j = 0
    for i in range(N + 1):
        u = U[-1] * i / N
        while j < len(U) - 2 and U[j + 1] < u: j += 1
        f = (u - U[j]) / (U[j + 1] - U[j]); p = P[j].lerp(P[j + 1], f); t = (P[min(j + 2, len(P) - 1)] - P[max(j - 1, 0)]).normalized(); a = Vector((0, 0, 1)); a = (a - t * a.dot(t)).normalized(); o.append((p, t, a, R[j] + (R[j + 1] - R[j]) * f))
    return o


def naga(m):
    B = badan(); D = (0, 24, 48, 72, 97, 123, 150); x0, _, v0, _ = TS["sisik"]; S = tekstur.SISIK; tk = lambda q, d, s: q[0] + (q[2] * math.cos(math.radians(d)) * 1.05 + q[2].cross(q[1]).normalized() * -s * math.sin(math.radians(d))) * q[3]
    for i, (a, b) in enumerate(zip(B, B[1:])):
        j = i % 12; ua, ub = x0 + .01 + 9.98 * j / 12, x0 + .01 + 9.98 * (j + 1) / 12
        for s in (-1, 1):
            for d0, d1 in zip(D, D[1:]): va, vb = v0 + S * (1 - d0 / 150), v0 + S * (1 - d1 / 150); c = Vector(tk(a, (d0 + d1) / 2, s)) - a[0]; tg(m, [tk(a, d0, s), tk(b, d0, s), tk(b, d1, s), tk(a, d1, s)], [(ua, va), (ub, va), (ub, vb), (ua, vb)], c)
            tg(m, [tk(a, 150, s), tk(b, 150, s), tk(b, 180, s), tk(a, 180, s)], [(ua, v0 + 2.71), (ub, v0 + 2.71), (ub, v0 + 2.96), (ua, v0 + 2.96)], a[2] * -1)
    # sirip punggung: lidah api emas, condong ke ekor
    s_ = 0.; lalu = -9
    for i in range(3, len(B) - 3):
        s_ += (B[i][0] - B[i - 1][0]).length; p, t, a, r = B[i]
        if s_ - lalu < .78 * max(r, .45): continue
        lalu = s_; w = t.cross(a); r_ = max(r, .4); q = p + a * r * .98; h = .98 * r_; l = .50 * r_; e = w * .13 * r_; X = [(l, 0, 1), (.10 * l, .42 * h, .7), (-1.0 * l, .80 * h, .35), (-2.3 * l, 1.06 * h, 0), (-1.45 * l, .42 * h, .55), (-1.25 * l, 0, 1)]; Q = [q + t * x + a * y for x, y, _ in X]      # badan sirip melengkung ke belakang
        for k in (-1, 1): polos(m, [Q[i] + e * k * X[i][2] for i in (0, 1, 4, 5)], w * k); polos(m, [Q[i] + e * k * X[i][2] for i in (1, 2, 3, 4)], w * k)
        for i, j, d in ((0, 1, t + a * .5), (1, 2, t + a), (4, 5, -t)): polos(m, [Q[i] + e * X[i][2], Q[i] - e * X[i][2], Q[j] - e * X[j][2], Q[j] + e * X[j][2]], d)
        polos(m, [Q[2] + e * .35, Q[2] - e * .35, Q[3]], a); polos(m, [Q[4] + e * .55, Q[4] - e * .55, Q[3]], -a)
    # ekor: tiga lidah api di atas ombak
    p, t, a, r = B[2]; w = t.cross(a)
    for i, (sd, L, mt) in enumerate(((0, 2.2, "gold"), (.55, 1.7, "teal"), (-.55, 1.7, "teal"), (.95, 1.1, "gold"), (-.95, 1.1, "gold"))): d = (-t + w * sd).normalized(); pipa(m, [p + t * .3, p + d * L * .4 + a * .25, p + d * L * .75 + w * sd * .3 + a * .55, p + d * L + a * 1.0], [.16, .24, .15, .02], 6, mt, flat=.45, n=4)
    # kaki
    for y, s, maju in ((10.6, 1, .9), (13.4, -1, .9), (33.4, 1, 1.5), (36.6, -1, 1.5)):
        q = min((b for b in B if b[0].y < 40 or b[0].z < garis(b[0].y) + 2), key=lambda b: abs(b[0].y - y)); p, t, a, r = q; w = Vector((s, 0, 0)); nx = s * 3.05; lt = lambda yy, h=0.: Vector((nx, yy, garis(yy) + .15 + h)); f = lt(p.y + maju, .28); bahu = p + w * r * .55 - a * r * .15; siku = Vector(((bahu.x + nx) / 2 + s * .55, p.y - .75, max(bahu.z, f.z) + .35)); siku.x = max(-3.6, min(3.6, siku.x)); kaki_naga(m, bahu, siku, f, s)
    # kepala
    p, t, a, r = B[-1]; w = t.cross(a); M = Matrix(((w.x, t.x, a.x, p.x), (w.y, t.y, a.y, p.y), (w.z, t.z, a.z, p.z), (0, 0, 0, 1))) @ RX(-15) @ Matrix.Scale(1.36, 4); kepala(m, M)


def kulit_pipa(m, P, R, sisi=9, n=5, M=None, flat=1.):      # tabung berkulit naga (potongan "kulit")
    x0, x1, v0, v1 = TS["kulit"]; q = catmull(P, n); r = [a.x for a in catmull([(a, 0, 0) for a in R], n)]; pv = None; ring = []; L = 0.
    for i, p in enumerate(q):
        t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); u = pv - t * pv.dot(t) if pv else t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))); u.normalize(); pv = u; w = t.cross(u); L += (p - q[i - 1]).length if i else 0; ring.append(([p + (u * math.cos(TAU * j / sisi) + w * math.sin(TAU * j / sisi) * flat) * r[i] for j in range(sisi + 1)], L, p))
    k = min(1, (x1 - x0 - .2) / max(.1, L))
    for (a, la, pa), (b, lb, pb) in zip(ring, ring[1:]):
        for j in range(sisi): v = [v0 + .1 + (v1 - v0 - .2) * (j + e) / sisi for e in (0, 1)]; f = [a[j], a[j + 1], b[j + 1], b[j]]; c = sum(f, Vector()) / 4 - (pa + pb) / 2; f = [M @ g for g in f] if M else f; tg(m, f, [(x0 + .1 + la * k, v[0]), (x0 + .1 + la * k, v[1]), (x0 + .1 + lb * k, v[1]), (x0 + .1 + lb * k, v[0])], M.to_3x3() @ c if M else c)


def kaki_naga(m, bahu, siku, f, s):
    kulit_pipa(m, [bahu, bahu.lerp(siku, .5) + Vector((0, 0, .18)), siku, siku.lerp(f, .55) + Vector((s * .12, 0, .10)), f], [.62, .56, .40, .32, .30], 9, 4); d0 = Vector((0, 1, SL)).normalized(); w = Vector((1, 0, 0)); up = w.cross(d0)
    for i, a in enumerate((-.85, -.28, .28, .85)): d = d0 * math.cos(a) + w * math.sin(a); kulit_pipa(m, [f - d * .1, f + d * .42 + up * .16, f + d * .80 - up * .02], [.20, .17, .12], 6, 3); pipa(m, [f + d * .74, f + d * 1.02 + up * .10, f + d * 1.28 - up * .24], [.12, .09, .012], 5, "gold", n=3)
    d = -d0; pipa(m, [f - d * .0, f + d * .45 + up * .12, f + d * .72 - up * .20], [.12, .10, .012], 5, "gold", n=3)
    for i, (h, L, mt) in enumerate(((.15, 1.7, "teal"), (.45, 1.35, "gold"), (-.12, 1.25, "gold"))): q = bahu.lerp(siku, .82) + up * .16; e = (-d0 + Vector((s * .55, 0, h))).normalized(); pipa(m, [q, q + e * L * .35 + up * .06, q + e * L * .75 - up * .02, q + e * L + up * .34], [.05, .19, .13, .015], 6, mt, flat=.42, n=4)      # rambut api di siku


def kepala(m, M):
    """kepala naga. y = moncong, z = atas, panjang moncong 4 satuan. Rahang kebuka, tanduk bercabang, surai dua lapis."""
    x0, x1, v0, v1 = TS["kulit"]; V = Vector
    def loft(St, n=16, F=None, tutup=True):      # St = [(y, lebar, atas, bawah, kotak)] ; F = matriks tambahan
        Q = M @ F if F else M; ring = []
        for y, w, up, dn, e in St:
            c, h = (up + dn) / 2, (up - dn) / 2; ring.append([V((math.copysign(abs(math.cos(a)) ** e, math.cos(a)) * w, y, c + math.copysign(abs(math.sin(a)) ** e, math.sin(a)) * h)) for a in (TAU * i / n for i in range(n + 1))])
        ys, L = St[0][0], St[-1][0] - St[0][0]
        for ra, rb, a, b in zip(ring, ring[1:], St, St[1:]):
            for i in range(n): f = [ra[i], ra[i + 1], rb[i + 1], rb[i]]; c = V((0, (a[0] + b[0]) / 2, ((a[2] + a[3]) / 2 + (b[2] + b[3]) / 2) / 2)); ar = sum(f, V()) / 4 - c; ar.y += (a[1] - b[1]) * .3; u = lambda y: x0 + .1 + (y - ys) / L * min(4.2, L * 1.1); v = lambda j: v0 + .1 + (v1 - v0 - .2) * abs(1 - 2 * j / n); tg(m, [Q @ g for g in f], [(u(a[0]), v(i)), (u(a[0]), v(i + 1)), (u(b[0]), v(i + 1)), (u(b[0]), v(i))], Q.to_3x3() @ ar)
        if tutup: r = ring[-1][:n]; tg(m, [Q @ g for g in r], [(x0 + 2 + g.x, v0 + 2 + g.z) for g in r], Q.to_3x3() @ V((0, 1, 0)))
    loft([(-1.0, .70, .72, -.74, 1.), (-.35, .95, 1.0, -.72, .95), (.35, 1.14, 1.20, -.50, .9), (.95, 1.10, 1.12, -.32, .85), (1.45, .90, .80, -.24, .85), (1.9, .78, .60, -.20, .85), (2.4, .78, .60, -.20, .8), (2.85, .86, .76, -.19, .8), (3.25, .90, .93, -.12, .8), (3.60, .78, .93, .02, .85), (3.82, .54, .80, .16, .9), (3.92, .28, .66, .30, 1.)])
    J = Matrix.Translation(V((0, .35, -.42))) @ RX(-29); loft([(-.5, .60, .18, -.42, .9), (.2, .90, .10, -.48, .85), (.9, .82, .06, -.42, .8), (1.7, .72, .08, -.36, .8), (2.3, .68, .16, -.34, .8), (2.75, .54, .26, -.24, .85), (2.95, .30, .20, -.08, .9)], 14, J)
    P = lambda L, F=None: [((M @ F) if F else M) @ V(p) for p in L]; k_ = M.to_scale().x; pp = lambda L, R, n, mt, flat=1., F=None, q=5: pipa(m, P(L, F), [r * k_ for r in R], n, mt, flat=flat, n=q)
    polos(m, P([(-.6, .6, -.46), (.6, .6, -.46), (.6, 3.0, -.235), (-.6, 3.0, -.235)]), M.to_3x3() @ V((0, 0, -1)), "red"); polos(m, P([(-.6, 0, .13), (.6, 0, .13), (.55, 2.5, .22), (-.55, 2.5, .22)], J), M.to_3x3() @ J.to_3x3() @ V((0, 0, 1)), "red")      # langit-langit dan dasar mulut
    pp([(0, .2, .18), (0, 1.3, .34), (0, 2.3, .36), (0, 3.0, .62), (0, 3.35, .50)], [.26, .28, .22, .12, .02], 7, "cl_red", .4, J, 4)
    for s in (-1, 1):
        for y, L, r, dx in ((3.12, .80, .15, .72), (2.70, .30, .10, .72), (2.32, .34, .10, .68), (1.94, .30, .10, .68), (1.52, .40, .11, .74)): pp([(s * dx, y, -.10), (s * dx * .98, y + .04, -.10 - L * .6), (s * dx * .92, y - .06, -.10 - L)], [r, r * .75, .012], 5, "ivory", q=2)
        for y, L, r, dx in ((2.52, .66, .13, .50), (2.08, .28, .09, .56), (1.68, .30, .09, .58), (1.26, .28, .09, .64)): pp([(s * dx, y, .08), (s * dx * 1.03, y + .04, .08 + L * .6), (s * dx, y - .05, .08 + L)], [r, r * .75, .012], 5, "ivory", F=J, q=2)
        kulit_pipa(m, [V(q) for q in ((s * .16, 3.72, .72), (s * .42, 3.72, .98), (s * .68, 3.48, 1.02), (s * .84, 3.12, .84), (s * .80, 2.78, .62))], [.06, .20, .25, .20, .05], 8, 4, M); bola(m, M @ V((s * .50, 3.72, .70)), .15 * k_, "ridge", 7)      # cuping hidung + lubangnya
        pp([(s * .30, 3.86, .20), (s * .72, 3.62, .06), (s * .93, 3.1, -.10), (s * .86, 2.4, -.17), (s * .88, 1.8, -.18), (s * 1.06, 1.1, -.16), (s * 1.24, .4, .10)], [.06, .10, .10, .09, .09, .11, .03], 6, "gold", .8)      # bibir atas
        bola(m, M @ V((s * .90, 1.30, .60)), .31 * k_, "glow"); bola(m, M @ V((s * 1.105, 1.45, .56)), .15 * k_, "ridge", 8, M.to_3x3().normalized() @ Matrix.Diagonal((.55, .50, 1.25))); kulit_pipa(m, [V(q) for q in ((s * .60, 2.00, .56), (s * .99, 1.68, .80), (s * 1.17, 1.05, .93), (s * 1.16, .45, .82))], [.10, .21, .22, .06], 7, 4, M); kulit_pipa(m, [V(q) for q in ((s * .66, 1.84, .32), (s * 1.08, 1.52, .31), (s * 1.22, 1.0, .42), (s * 1.18, .6, .60))], [.05, .11, .11, .04], 7, 4, M)      # mata + kelopaknya
        pp([(s * .42, 2.15, .70), (s * .82, 1.75, 1.12), (s * 1.16, 1.05, 1.36), (s * 1.42, .15, 1.55), (s * 1.75, -.75, 2.10)], [.08, .22, .24, .17, .015], 7, "gold", .55)      # alis api
        pp([(s * .85, 1.9, 1.02), (s * 1.3, 1.5, 1.35), (s * 1.75, 1.0, 1.95)], [.10, .11, .012], 6, "gold", .6)
        pp([(s * .46, .15, .92), (s * .66, -.75, 1.75), (s * .98, -1.75, 2.25), (s * 1.30, -2.75, 2.55), (s * 1.38, -3.6, 3.25)], [.25, .21, .17, .12, .015], 8, "gold"); pp([(s * .72, -.95, 1.85), (s * .95, -1.05, 2.55), (s * .95, -1.45, 3.15)], [.15, .11, .012], 7, "gold"); pp([(s * 1.06, -2.0, 2.33), (s * 1.62, -2.35, 2.75), (s * 1.95, -2.95, 3.15)], [.13, .10, .012], 7, "gold")      # tanduk
        kulit_pipa(m, [V(q) for q in ((s * 1.02, .05, .55), (s * 1.66, -.25, .85), (s * 2.10, -.90, .98), (s * 2.40, -1.75, .80))], [.12, .32, .24, .015], 8, 4, M, .4); [pp([(s * 1.02, .15 - i * .1, -.10 - .26 * i), (s * (1.50 - .1 * i), -.45, -.30 - .32 * i), (s * (1.75 - .1 * i), -1.15, -.22 - .40 * i), (s * (2.15 - .2 * i), -1.9 + .3 * i, -.55 - .45 * i)], [.10, .24, .16, .012], 6, "gold" if i == 1 else "teal", .4) for i in range(3)]      # kuping
        pp([(s * .80, 3.30, .30), (s * 1.45, 3.75, .20), (s * 2.05, 3.55, -.35), (s * 2.35, 2.5, -.55), (s * 2.95, 1.5, -.05), (s * 3.75, .75, .15), (s * 4.25, -.35, -.25)], [.11, .11, .10, .085, .07, .05, .012], 6, "gold")      # kumis
    rnd = random.Random(7)
    for lap, (n, r0, y0, L, mt) in enumerate(((13, .86, -.25, 2.7, "teal"), (12, .74, -.75, 3.3, "teal"), (9, .95, .15, 1.7, "gold"))):      # surai: ngelilingin belakang kepala, berkibar ke belakang
        for i in range(n):
            a = math.radians(-128 + 256 * (i + .5) / n) + rnd.uniform(-.06, .06); d = V((math.sin(a), 0, math.cos(a) * .98)); q = L * rnd.uniform(.85, 1.18); lk = rnd.uniform(-.28, .28); e = V((-d.z, 0, d.x)); p = d * r0 + V((0, y0, .06))
            pp([p - d * .15, p + d * q * .30 + V((0, -q * .22, 0)), p + d * q * .40 + e * lk * .5 + V((0, -q * .58, .05)), p + d * q * .62 + e * lk + V((0, -q * .95, .30))], [.20, .33, .22, .012], 6, mt, .42, q=4)
    for i, x in enumerate((-.34, -.12, .12, .34)): pp([(x, 2.6 - abs(x) * .8, -.30), (x * 1.5, 2.55, -.95), (x * 2.0, 2.0, -1.45 - .3 * (i in (1, 2))), (x * 1.7, 2.15, -2.0 - .4 * (i in (1, 2)))], [.13, .15, .10, .012], 6, "gold" if i in (1, 2) else "teal", .6, J, 4)      # janggut


def bola(m, c, r, mt, n=9, A=Matrix.Identity(3)):
    P = lambda i, j: c + A @ Vector((math.cos(TAU * j / n) * math.sin(math.pi * i / 6), math.sin(TAU * j / n) * math.sin(math.pi * i / 6), math.cos(math.pi * i / 6))) * r
    for i in range(6):
        for j in range(n): f = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]; f = f[1:] if i == 0 else f[:3] if i == 5 else f; polos(m, f, sum(f, Vector()) / len(f) - c, mt)


# ------------------------------------------------ pasang
def bikin(g):
    k = pl.k; P0 = T(0, -71, 0); tempat = k.TEMPAT
    def buat(nm, fn, *a): m = k.LM(); fn(m, *a); k.LOW["_" + nm] = m; k.rakit(nm, [("_" + nm, Matrix())])
    buat("Tangga_Undak", undak); tempat += [("Tangga_Undak", P0 @ T(x, y, z)) for x in (0, -52) for y, z in ((0, 0), (27.5, 13))]
    buat("Tangga_Pagar", pagar_tangga); tempat += [("Tangga_Pagar", P0 @ T(x, 0, 0)) for x in (-XL, -XD, XD, XL)]
    for nm, fn in (("Tangga_Lantai", lantai), ("Tangga_Lereng", lereng), ("Tangga_Sisi", sisi), ("Naga_Giok", naga), ("Air_Tangga", air_tangga)): buat(nm, fn); tempat.append((nm, P0))
    buat("Cincin_Bordes", cincin_bordes); tempat.append(("Cincin_Bordes", P0 @ T(0, YC, 0)))
    buat("Tembok_Teras_A", tembok, True); buat("Tembok_Teras_B", tembok, False); buat("Rumah_Air", rumah_air); buat("Air_Rumah", air_rumah); buat("Kolam_Teratai", kolam); buat("Air_Kolam", air_kolam)
    for s in (-1, 1):
        for i, nm in enumerate(("Tembok_Teras_A", "Tembok_Teras_B", "Rumah_Air", "Tembok_Teras_B", "Tembok_Teras_A", "Tembok_Teras_B", "Tembok_Teras_A")): tempat.append((nm, P0 @ T(s * (45.1 + LB * (i + .5)), YT, 0)))
        tempat += [("Air_Rumah", P0 @ T(s * XA, YT, 0)), ("Kolam_Teratai", P0 @ T(s * XA, YK, 0)), ("Air_Kolam", P0 @ T(s * XA, YK, 0)), ("Tiang_Cincin", P0 @ T(s * 48.9, 51.6, 26))]
        tempat += [("LampuBatu", P0 @ T(s * x, 24., 13)) for x in (20.8, 31.2)] + [("Pinus_" + j, P0 @ T(s * x, y, -1.1, rz, sk)) for x, y, sk, j, rz in ((56, 33, .82, "A", 100 + 60 * s), (114, 34, .95, "B", 30 + 50 * s), (128, 26, 1.05, "A", 200 - 40 * s))]
    buat("Tiang_Teras", lambda m: gabung(m, tiang_pagar(), Matrix())); tempat += [("Tiang_Teras", P0 @ T(s * (45.1 + LB / 3 * i), YT + .4, 26)) for s in (-1, 1) for i in range(1, 22)]
    buat("Pancuran_Naga", pancuran); tempat += [("Pancuran_Naga", P0 @ T(s * (45.1 + LB * i), YT - .72, 24.55)) for s in (-1, 1) for i in range(1, 8)]
    rnd = random.Random(9)
    for s in (-1, 1):
        for x in [48.5 + 3.2 * i for i in range(6)] + [109 + 4.4 * i for i in range(11)]: tempat.append(("Semak", P0 @ T(s * x + rnd.uniform(-.7, .7), 43.4 - rnd.uniform(0, 1.6), -1.05, rnd.uniform(0, 360), rnd.uniform(.75, 1.25))))
        for a in (188, 197, 207, 228, 311, 332, 343, 352): r = RK + rnd.uniform(1.9, 2.9); tempat.append(("Semak", P0 @ T(s * XA + r * math.cos(math.radians(a)), YK + r * math.sin(math.radians(a)), -1.05, rnd.uniform(0, 360), rnd.uniform(.5, .9))))
