"""Plaza Lanyun (lantai z 26), versi game langsung. Dipanggil game.py lewat bikin(globals()) sesudah tangga.
Koordinat: x menyamping, y = y dunia (-20,5 tepi tangga sampai 128 kaki teras balai), z dihitung dari 25,7 (lantai di .3, sama kayak pelataran).
Air dari parit tangga lewat bawah ambang, jalan lurus nembus cincin kedua, pecah ngelilingin altar dupa, terus nyatu lagi ke tangga balai utama."""
import math, random
from klib import *
import tekstur, pelataran as pl, tangga as tb
from pelataran import muka, polos, gabung, sapu, bibir, giok_berdiri, ikal, panel_pagar, tiang_pagar
from tangga import tarik, keliling, bata, pipa, bola, tg, catmull, batu_basah
Z, AIR, ZD = .3, -.35, 25.7                            # lantai, air, tinggi dasar plaza di dunia
YD, SEG = 56., 72                                      # pusat altar | segi lingkaran
XK0, XK1 = 4.3, 6.9                                    # parit: tepi dalam dan luar airnya (sama kayak parit tangga)
RA0, RA1 = 28.6, 31.6                                  # parit melingkar
YA, YB = -20.5, 97.5                                   # parit mulai | habis
XC, RP = 71., 26.                                      # pusat arena + formasi | jari-jari panggung
XB1, XB2, LP = 36., 105.2, 1.9                         # sumbu pita gelap membujur | lebar pita
YB1, YB2 = 22., 90.                                    # sumbu pita gelap melintang
XH = 131.                                              # pusat balai samping
XT = 157.8                                             # muka luar tembok samping
YR, ZR, RR0, RR1, TR = -6., 12.8, 18.5, 27., 5.        # cincin kedua: y, tinggi pusat, jari-jari dalam, luar, tebal
PB, TB, TS, KB, KS, KP, KQ, BRS = tekstur.PB, tekstur.TB, tekstur.TS, tekstur.KB, tekstur.KS, tekstur.KP, tekstur.KQ, tekstur.BARIS
C = lambda r, a: (r * math.cos(a), r * math.sin(a))
KL0, KL1 = TB["kelopak"][0] + .02, TB["kelopak"][1] - .02; AUS = (14.06, 14.18)


# ------------------------------------------------ alat
def sumeru(h, lp=.6, z=Z, dalam=.9):
    """penampang alas Buddha: batu dasar, kelopak telungkup, pinggang berukir, kelopak mekar, bibir. d = keluar dari garisnya."""
    w = 1.5 if h > 3.5 else .65; f = h - w - 2 * lp - .83; o = []; q = 0.; v = (8.95, 10.45) if w > 1 else (8.1, 8.75)
    for d, dz, mt, a, b in ((.55, -.45, "batu", 0, 0), (.55, .45 + f, "batu", 6.95, 6.95 + min(.7, f)), (.45, .10, "batu", *AUS), (.30, 0, "batu", 6.1, 6.25), (.05, lp, "tangga", KL0, KL1), (0, .08, "batu", *AUS), (0, w, "batu", *v), (.05, .08, "batu", *AUS), (.30, lp, "tangga", KL1, KL0), (.45, 0, "batu", 6.1, 6.25), (.55, .10, "batu", *AUS), (.55, .37, "batu", 6.1, 6.47), (.45, .10, "batu", *AUS), (-dalam, 0, "batu", 14.4, 14.85 + dalam)): q += dz; o.append((d, z + q, mt, a, b))
    return o


def bundar(m, R, P, n=SEG):      # penampang P diputar keliling jari-jari R
    rep = max(1, round(TAU * R / PB))
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; ua, ub = PB * rep * i / n, PB * rep * (i + 1) / n; h = Vector((*C(1, (a + b) / 2), 0))
        for (d0, z0, *_), (d1, z1, mt, v0, v1) in zip(P, P[1:]): muka(m, [(*C(R + d0, a), z0), (*C(R + d0, b), z0), (*C(R + d1, b), z1), (*C(R + d1, a), z1)], [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], h * (z1 - z0) + Vector((0, 0, d0 - d1)), mt)


def pita(m, r0, r1, z, v0, v1, mt="kipas", n=SEG):      # gelang datar
    rep = max(1, round(TAU * (r0 + r1) / 2 / PB))
    for i in range(n): a, b = TAU * i / n, TAU * (i + 1) / n; ua, ub = PB * rep * i / n, PB * rep * (i + 1) / n; muka(m, [(*C(r0, a), z), (*C(r1, a), z), (*C(r1, b), z), (*C(r0, b), z)], [(ua, v0), (ua, v1), (ub, v1), (ub, v0)], (0, 0, 1), mt)
def gelang(m, r0, r1, z, mt, n=SEG): [polos(m, [(*C(r0, TAU * i / n), z), (*C(r1, TAU * i / n), z), (*C(r1, TAU * (i + 1) / n), z), (*C(r0, TAU * (i + 1) / n), z)], (0, 0, 1), mt) for i in range(n)]
def undak_bundar(m, R, n, naik=.8, maju=1.4, z=Z):      # anak tangga keliling, hidungnya nonjol dikit
    v = TB["undak"][0]
    for i in range(n): zt = z + naik * (i + 1); bundar(m, R - maju * i, [(0, zt - naik, "tangga", 0, 0), (.10, zt - .06, "tangga", v + 2.2, v + 1.38), (.05, zt, "tangga", v + 1.38, v + 1.30), (-maju, zt, "tangga", v + 1.30, v)])
def tepi72(x, R, s=1):      # y di tepi segi-72 berjari-jari R, biar lantai lurus ketemu lantai bundar tanpa celah
    a = math.degrees(math.acos(max(-1, min(1, x / R)))); st = 360 / SEG; i = math.floor(a / st + 1e-9); p, q = (C(R, math.radians(j * st)) for j in (i, i + 1)); return s * (p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))


def lajur_y(m, xa, xb, f0, f1, br, balik=False, g=0., pot=()):      # lajur ubin searah y dari f0(x) sampai f1(x)
    v0, v1 = KB[br] if isinstance(br, str) else br; v0, v1 = (v1, v0) if balik else (v0, v1); X = [xa] + sorted(x for x in pot if xa + .01 < x < xb - .01) + [xb]; P = [(x, f0(x)) for x in X] + [(x, f1(x)) for x in X[::-1]]; muka(m, [(x, y, Z) for x, y in P], [(y + g, v0 + (x - xa) / (xb - xa) * (v1 - v0)) for x, y in P], (0, 0, 1), "kipas")
def baris_x(m, xa, xb, ya, yb, br, g=0., balik=False, lubang=None):
    """sebaris ubin searah x. lubang = (cx, cy, r): bagian yang ketutup lingkaran dipotong."""
    v0, v1 = KB[br] if isinstance(br, str) else br; v0, v1 = (v1, v0) if balik else (v0, v1); Y = [ya, yb]; bagian = [(lambda y: xa, lambda y: xb)]
    if lubang and ya < lubang[1] + lubang[2] and yb > lubang[1] - lubang[2]:
        cx, cy, r = lubang; h = lambda y: math.sqrt(max(0, r * r - (y - cy) ** 2)); Y = [ya + (yb - ya) * i / 5 for i in range(6)]; bagian = [(lambda y: max(xa, min(xb, cx + h(y))), lambda y: xb), (lambda y: xa, lambda y: max(xa, min(xb, cx - h(y))))]
    for l, r_ in bagian:
        if max(r_(y) - l(y) for y in Y) < .05: continue
        kiri = [(l(y), y) for y in Y] if len(Y) > 2 and any(abs(l(y) - xa) > .01 for y in Y) else [(l(ya), ya), (l(yb), yb)]; kanan = [(r_(y), y) for y in Y] if len(Y) > 2 and any(abs(r_(y) - xb) > .01 for y in Y) else [(r_(ya), ya), (r_(yb), yb)]; P = kiri[::-1] + kanan; P = [p for i, p in enumerate(P) if math.dist(p, P[i - 1]) > 1e-4]
        if len(P) > 2: muka(m, [(x, y, Z) for x, y in P], [(x + g, v0 + (y - ya) / (yb - ya) * (v1 - v0)) for x, y in P], (0, 0, 1), "kipas")


def tangga_lurus(w, n, naik, maju, zd=Z):
    """tangga kecil + pipi batunya. y 0 = kaki, naik ke +y."""
    m = pl.k.LM(); v = TB["undak"][0]; rnd = random.Random(n * 7 + int(w)); L, H = n * maju, n * naik
    for i in range(n):
        y, z, u = i * maju, zd + (i + 1) * naik, rnd.uniform(0, 18); P = [(y + maju, z, 0), (y - .05, z, 1.30), (y - .10, z - .06, 1.38), (y, z - naik, 2.2)]
        for (ya, za, va), (yb, zb, vb) in zip(P, P[1:]): tg(m, [(-w / 2, ya, za), (w / 2, ya, za), (w / 2, yb, zb), (-w / 2, yb, zb)], [(u, v + va), (u + w, v + va), (u + w, v + vb), (u, v + vb)], (0, zb - za, ya - yb + 1e-6))
    S = [(.55, -.45), (.55, .80), (L - .5, H + .42), (L, H + .42), (L, -.45)]
    for s in (-1, 1):
        a, b = sorted((s * w / 2, s * (w / 2 + .95)))
        for x, d in ((a, -1), (b, 1)): muka(m, [(x, y, zd + z) for y, z in S], [(y + 3 * s, 14.5 + (z + .45) * 3.3 / (H + 1)) for y, z in S], (d, 0, 0))
        for (ya, za), (yb, zb) in zip(S[1:3], S[2:4]): q = math.hypot(yb - ya, zb - za); muka(m, [(a, ya, zd + za), (b, ya, zd + za), (b, yb, zd + zb), (a, yb, zd + zb)], [(ya, 6.12), (ya, 6.68), (ya + q, 6.68), (ya + q, 6.12)], (0, za - zb, yb - ya))
        muka(m, [(a, L, zd + H - .7), (b, L, zd + H - .7), (b, L, zd + H + .42), (a, L, zd + H + .42)], [(1, 6.12), (1.95, 6.12), (1.95, 6.9), (1, 6.9)], (0, 1, 0))      # ujung atasnya nongol dari lantai panggung, jadi harus ketutup
        q = math.hypot(L - 1.75, H - .38); c, e = (L - 1.75) / q, (H - .38) / q; x = s * (w / 2 + .95 + .07); P = [(1.15 + c * u + e * n, zd + .55 + e * u - c * n) for u, n in ((.1, .95), (q - .35, .95), (q - .35, .22), (.1, .22))]; muka(m, [(x, *p) for p in P], [(u + 4 * s, v) for u, v in ((.1, 8.1), (q - .35, 8.1), (q - .35, 8.75), (.1, 8.75))], (s, 0, 0))      # pita ukir miring di sisi luar pipi
        for (ya, za), (yb, zb) in zip(P, P[1:] + P[:1]): muka(m, [(x, ya, za), (x, yb, zb), (x - s * .07, yb, zb), (x - s * .07, ya, za)], [(ya, 14.1), (yb, 14.1), (yb, 14.17), (ya, 14.17)], (0, zb - za, ya - yb))
        pl.k.balok(m, (a + b) / 2, .1, zd - .4, 1.2, 1.2, 1.65, .08, "umpak", "petak")
    return m


def pipa_tx(m, P, R, sisi=8, n=4, mt="plaza", bag=(0, 18, KP["plat"][0] + .3, KP["plat"][1] - .3), M=None, flat=1.):      # tabung lengkung bertekstur, UV-nya satu potongan
    x0, x1, v0, v1 = bag; q = catmull(P, n); r = [a.x for a in catmull([(a, 0, 0) for a in R], n)]; pv = None; ring = []; L = 0.
    for i, p in enumerate(q):
        t = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); u = pv - t * pv.dot(t) if pv else t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))); u.normalize(); pv = u; w = t.cross(u); L += (p - q[i - 1]).length if i else 0; ring.append(([p + (u * math.cos(TAU * j / sisi) + w * math.sin(TAU * j / sisi) * flat) * r[i] for j in range(sisi + 1)], L, p))
    for (a, la, pa), (b, lb, pb) in zip(ring, ring[1:]):
        for j in range(sisi): c = (a[j] + a[j + 1] + b[j] + b[j + 1]) / 4 - (pa + pb) / 2; f = [a[j], a[j + 1], b[j + 1], b[j]]; f, c = ([M @ g for g in f], M.to_3x3() @ c) if M else (f, c); va, vb = (v0 + (v1 - v0) * abs(1 - 2 * e / sisi) for e in (j, j + 1)); muka(m, f, [(x0 + la, va), (x0 + la, vb), (x0 + lb, vb), (x0 + lb, va)], c, mt)
    for (g, la, p), d in ((ring[0], q[0] - q[1]), (ring[-1], q[-1] - q[-2])): muka(m, [(M @ a if M else a) for a in g[:sisi]], [(3 + math.cos(TAU * j / sisi) * .4, (v0 + v1) / 2 + math.sin(TAU * j / sisi) * .4) for j in range(sisi)], M.to_3x3() @ d if M else d, mt)


def bubut_tx(m, ruas, n, rep, M=None):      # benda bubut perunggu: ruas = [(r, z, baris, v)], rep = berapa kali tekstur keliling
    M = M or Matrix(); A3 = M.to_3x3()
    for (r0, z0, _, _), (r1, z1, br, (va, vb)) in zip(ruas, ruas[1:]):
        b = KP[br][0]
        for i in range(n): a, c = TAU * i / n, TAU * (i + 1) / n; muka(m, [M @ Vector((*C(r0, a), z0)), M @ Vector((*C(r0, c), z0)), M @ Vector((*C(r1, c), z1)), M @ Vector((*C(r1, a), z1))], [(18 * rep * i / n, b + va), (18 * rep * (i + 1) / n, b + va), (18 * rep * (i + 1) / n, b + vb), (18 * rep * i / n, b + vb)], A3 @ (Vector((*C(1, (a + c) / 2), 0)) * (z1 - z0) + Vector((0, 0, r0 - r1))), "plaza")


# ------------------------------------------------ lantai + parit
def lantai(m):
    rnd = random.Random(17); h = LP / 2; y0, y1, y2, y3 = YA, YB1 - h, YB1 + h, YB2 - h; y4, y5 = YB2 + h, 128.; xs = [(7.9, XB1 - h), (XB1 + h, XB2 - h), (XB2 + h, XT - .95)]
    def bidang_x(xa, xb, ya, yb, lub=None):
        n = round((yb - ya) / 3); t = (yb - ya) / n
        for i in range(n): baris_x(m, xa, xb, ya + t * i, ya + t * (i + 1), "AB"[i % 2], rnd.uniform(0, 18), rnd.random() < .5, lub)
    def bidang_y(xa, xb, ya, yb):
        n = round((xb - xa) / 3); t = (xb - xa) / n
        for i in range(n): lajur_y(m, xa + t * i, xa + t * (i + 1), lambda x: ya, lambda x: yb, "AB"[i % 2], rnd.random() < .5, rnd.uniform(0, 18))
    x0, _, v0, _ = KQ["silang"]
    for s in (-1, 1):
        X = lambda a, b: sorted((s * a, s * b)); (a, b, c) = xs
        bidang_x(*X(*a), y0, y1); bidang_y(*X(*b), y0, y1); bidang_x(*X(*c), y0, y1)
        bidang_x(*X(*a), y2, y3, (0, YD, 32.5)); bidang_x(*X(*b), y2, y3, (s * XC, YD, RP - .3)); bidang_y(*X(*c), y2, y3)
        bidang_x(*X(*a), y4, y5); bidang_y(*X(*b), y4, y5); bidang_x(*X(*c), y4, y5)
        for x in (XB1, XB2):
            for ya, yb in ((y0, y1), (y2, y3), (y4, y5)): lajur_y(m, *X(x - h, x + h), lambda t: ya, lambda t: yb, "pita", s > 0, -(ya + yb) / 2)
            for y in (YB1, YB2): muka(m, [(s * x + p * h, y + q * h, Z) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x0 + 1.1 + p * 1.08, v0 + 1.1 + q * 1.08) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, 1), "plaza")
        for y in (YB1, YB2):
            for xa, xb in (a, b, c): baris_x(m, *X(xa, xb), y - h, y + h, "pita", -s * (xa + xb) / 2, y > 50, (0, YD, 32.5) if xa < 9 else None)
    # jalan tengah: karpet ukir + tepinya, dari tangga ke altar, terus ke tangga balai
    R = 27.55; pot = [R * math.sin(math.radians(5 * i)) for i in range(-2, 3)]; A = KB["A"]
    for f0, f1 in ((lambda x: YA, lambda x: YD - tepi72(x, R)), (lambda x: YD + tepi72(x, R), lambda x: YB)):
        lajur_y(m, -2.2, 2.2, f0, f1, "karpet", g=2.25, pot=pot); lajur_y(m, -3.35, -2.2, f0, f1, (A[1] - 1.15, A[1]), g=4, pot=pot); lajur_y(m, 2.2, 3.35, f0, f1, (A[1] - 1.15, A[1]), True, 9, pot)
    n = 10; q = (128 - YB) / n; [baris_x(m, -7.9, 7.9, YB + q * i, YB + q * (i + 1), "BA"[i % 2], 5. * i) for i in range(n)]      # sampai ke bawah tangga balai utama, biar nggak ada lubang


def parit(m):
    P = bibir(); r0, r1 = 27.5, 32.7; n = 34      # jari-jari tepi jalan: bibir dalam dan luar
    for s in (-1, 1):
        def jalur(x, r, ke):      # lurus - keliling - lurus. ke = 1: airnya di sisi luar garis
            a = math.asin(x / r); st = [(s * x, YA + .4, s * ke, 0)]
            for i in range(n + 1):
                q = a + (math.pi - 2 * a) * i / n; ex, ey = math.sin(q) * ke, -math.cos(q) * ke
                if i in (0, n): d = 1 + ke * ex; ex, ey = (ke + ex) / d, ey / d      # sudut serong
                st.append((s * r * math.sin(q), YD - r * math.cos(q), s * ex, ey))
            return st + [(s * x, YB - .4, s * ke, 0)]
        sapu(m, jalur(XK0 - 1.1, r0, 1), P, 3. + s); sapu(m, jalur(XK1 + 1.1, r1, -1), P, 7. + s); cx = s * (XK0 + XK1) / 2
        for y, d in ((YA, 1), (YB, -1)):      # ambang: airnya keluar masuk lewat bawah batu ini
            pl.k.balok(m, cx, y + d * .55, -.14, 5.2, 1.1, 1.14, .08, "awan", "lis", True); polos(m, [(cx + p * 1.35, y + d * .01, z) for p, z in ((-1, -1.1), (1, -1.1), (1, .1), (-1, .1))], (0, d, 0), "ridge")
        for y in (11.4, 13.5, 15.6, 91.4, 93.5): pl.k.balok(m, cx, y, .14, 5.5, 2.1, .72, .07, ("awan", "tapak"), "tapak1", True)
        for i in range(5): pl.k.balok(m, s * (r0 + r1) / 2, YD - 4.2 + 2.1 * i, .14, 5.9, 2.1, .72, .07, ("awan", "tapak"), f"tapak{i % 2}", True)


def air(m):
    n = SEG; v = [(*C(r, TAU * i / n), AIR) for i in range(n) for r in (RA0 - .05, RA1 + .05)]; m.add([(x, y + YD, z) for x, y, z in v], [(i * 2, i * 2 + 1, (i * 2 + 3) % (2 * n), (i * 2 + 2) % (2 * n)) for i in range(n)], "water"); R = RA1 + .05; pot = [x for x in (R * math.sin(math.radians(5 * i)) for i in range(1, 4)) if XK0 < x < XK1]
    for s in (-1, 1):
        X = [XK0 - .05] + pot + [XK1 + .05]
        for f0, f1 in ((lambda x: YA, lambda x: YD - tepi72(x, R)), (lambda x: YD + tepi72(x, R), lambda x: YB)): P = [(s * x, f0(x), AIR) for x in X] + [(s * x, f1(x), AIR) for x in X[::-1]]; m.add(P, [tuple(range(len(P)))[::s]], "water")


# ------------------------------------------------ altar + dupa
def altar(m):
    """tiga undakan bundar. Koordinat dari pusatnya."""
    pita(m, 23.85, 27.55, Z, *KB["B"]); undak_bundar(m, 23.9, 3); z = Z + 2.4; pita(m, 17.2, 19.7, z, *KB["B"]); pita(m, 15.8, 17.2, z, *KB["pita"]); pita(m, 11.8, 15.8, z, *KB["karpet"]); pita(m, 7.6, 11.8, z, *KB["A"])


def dupa(m):
    """dupa perunggu besar bertelinga cincin giok, di atas alas teratai. z 0 = lantai atas altar."""
    n = 32; bundar(m, 7.6, sumeru(2.3, .30, 0, .3), n); pita(m, 0.01, 7.32, 2.3, KB["A"][0], KB["A"][1], n=n); q = 2.3; pt = lambda a, b: ("plat", (a, b))
    bubut_tx(m, [(.02, q + 2.8, 0, 0), (3.5, q + 3.2, *pt(.2, .9)), (4.85, q + 4.35, *pt(.9, 1.3)), (5.02, q + 4.50, *pt(1.3, 1.5)), (5.34, q + 6.0, "perunggu", (.02, 1.5)), (5.10, q + 7.5, "perunggu", (1.5, 2.98)), (4.78, q + 7.9, *pt(.1, .5)), (4.78, q + 8.3, *pt(.5, .9)), (5.45, q + 8.6, *pt(.9, 1.4)), (5.45, q + 9.15, "perunggu", (2.45, 2.98)), (5.30, q + 9.25, *pt(1.3, 1.45)), (4.55, q + 9.25, *pt(.1, .8)), (4.45, q + 8.5, *pt(.2, .9))], n, 2); m.add([(*C(4.5, TAU * i / 20), q + 8.55) for i in range(20)], [tuple(range(20))], "stone_d")
    for i in range(3):      # kaki awan: paha gemuk, mata kaki ramping, telapak bergulung
        M = T(0, 0, q, 120 * i + 90); pipa_tx(m, [(3.3, 0, 4.3), (4.35, 0, 3.7), (4.75, 0, 2.7), (4.25, 0, 1.6), (4.30, 0, .7), (4.75, 0, 0)], [.5, 1.05, .92, .58, .60, .92], 10, 3, M=M); ikal(m, M @ T(5.62, 0, 2.95, 0), .60, w=.22); ikal(m, M @ T(5.55, 0, .16, 0), .40, w=.18)
    for s in (-1, 1): g = pl.k.LM(); giok_berdiri(g, 1.75, .95, .62, 0, 24); gabung(m, g, T(s * 5.0, 0, q + 9.2 + 1.45, 90)); [m.box(s * 5.0, e * .95, q + 9.1, .74, .5, .6, "gold") for e in (-1, 1)]
    for x, y, h in ((-.9, .3, 3.3), (.1, -.5, 3.9), (1.0, .4, 3.5)): m.lathe([(.13, q + 8.4), (.13, q + 8.4 + h)], 6, "red", T(x, y, 0), cap=False); m.lathe([(.15, q + 8.4 + h), (.15, q + 8.62 + h), (.04, q + 8.75 + h)], 6, "glow", T(x, y, 0))      # tiga batang dupa raksasa, ujungnya nyala


# ------------------------------------------------ cincin kedua
def cincin(m):
    """bi giok besar yang berdiri ngangkang di sumbu. x, z asli; y 0 = tengah tebalnya."""
    n, rep = 96, 8; t = TR / 2; v0 = KP["muka"][0]; ap = lambda r, a, y: (r * math.cos(a), y, ZR + r * math.sin(a)); prof = [(RR0, t - .16), (RR0 + .22, t), (RR0 + .80, t), (RR0 + 1.02, t - .14), (RR1 - 1.02, t - .14), (RR1 - .80, t), (RR1 - .22, t), (RR1, t - .16)]; G = pl.tekstur.GT
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        if ZR + RR1 * max(math.sin(a), math.sin(b)) < .2: continue      # yang ketanam di lantai nggak usah
        md = Vector((math.cos((a + b) / 2), 0, math.sin((a + b) / 2))); ua, ub = (PB * rep * k / n for k in (i, i + 1))
        for s in (-1, 1):
            for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
                if ZR + rb * max(math.sin(a), math.sin(b)) < -.2: continue
                muka(m, [ap(ra, a, s * ya), ap(ra, b, s * ya), ap(rb, b, s * yb), ap(rb, a, s * yb)], [(ua * s, v0 + ra - RR0), (ub * s, v0 + ra - RR0), (ub * s, v0 + rb - RR0), (ua * s, v0 + rb - RR0)], Vector((0, s, 0)) * (rb - ra) + md * (ya - yb), "plaza")
        for r, h, k in ((RR0, -1, 7), (RR1, 1, 10)):      # dinding dalam dan luar: ukiran tepinya dipakai dua-duanya
            if ZR + r * max(math.sin(a), math.sin(b)) < 0: continue
            y = t - .16
            for s in (-1, 1): muka(m, [ap(r, a, 0), ap(r, b, 0), ap(r, b, s * y), ap(r, a, s * y)], [(k * i / n, (.5 + s * .5) - s * y / G), (k * (i + 1) / n, (.5 + s * .5) - s * y / G), (k * (i + 1) / n, .5 + s * .5), (k * i / n, .5 + s * .5)], md * h, "giok_", 1)
    GP = tekstur.garis_papan(); x0, _, v0, _ = KS["papan"]
    for s in (-1, 1):      # dudukan: alas teratai, batu penjepit, papan awan di depan dan belakang, ikal emas
        c = s * 19.6; J = [(c + p * 6.3, q * 4.2, p, q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; keliling(m, J, sumeru(2.3, .30, Z, 1.7), 3. * s); pl.k.balok(m, c, 0, Z + 2.28, 9.6, 6.4, 1.15, .1, "awan", "lis")
        for d in (-1, 1):
            M = T(c, d * 2.92, Z + 3.35) @ Matrix.Diagonal((1.45, 1, 1.45, 1)); w = pl.k.LM()
            for e in (-1, 1):
                L = [(e * x, z) for x, z in GP]
                for y in (-.22, .22): muka(w, [(x, y, z) for x, z in L], [(x0 + abs(x), v0 + z) for x, z in L], (0, y, 0), "kipas")
                for (xa, za), (xb, zb) in zip(L, L[1:] + L[:1]):
                    if abs(xa) + abs(xb) > .01: polos(w, [(xa, -.22, za), (xa, .22, za), (xb, .22, zb), (xb, -.22, zb)], Vector((za - zb, 0, xb - xa)) * e)
            gabung(m, w, M)
        for e in (-1, 1): ikal(m, T(c + e * 4.0, 0, Z + 3.42, 0 if e > 0 else 180), 1.05, w=.32, n=18, sisi=7)


# ------------------------------------------------ arena duel
def arena(m):
    """panggung bundar berpagar, tangga di timur dan barat. Koordinat dari pusatnya."""
    h = 3.; z = Z + h; bundar(m, RP - .55, sumeru(h, dalam=2.05)); e = .5 / 1024; MR = tekstur.MR
    for q in range(4):
        for i in range(SEG // 4): a, b = 90 * i / (SEG // 4), 90 * (i + 1) / (SEG // 4); uv = [(min(1 - e, max(e, x / MR)), min(1 - e, max(e, y / MR))) for x, y in ((0, 0), pl.PL(MR, a), pl.PL(MR, b))]; muka(m, [(0, 0, z), (*pl.PL(MR, a + 90 * q), z), (*pl.PL(MR, b + 90 * q), z)], uv, (0, 0, 1), "pusar", 1)
    pita(m, 16., 17.4, z, *KB["pita"]); pita(m, 17.4, 20.4, z, *KB["B"]); pita(m, 20.4, 23.4, z, *KB["A"]); r = 24.75; n = 20; pn = panel_pagar(2 * r * math.sin(math.pi / n) - .95, 2); tp = tiang_pagar(); dz = z - .73
    for i in range(n):
        a = (i + .5) * 360 / n; gabung(m, tp, T(*pl.PL(r, a), dz, a + 90))
        if i not in (n // 2 - 1, n - 1): b = (i + 1) * 360 / n; gabung(m, pn, T(*pl.PL(r * math.cos(math.pi / n), b), dz, b + 90))
    t = tangga_lurus(5.7, 4, h / 4, 1.3)
    for s in (-1, 1): gabung(m, t, T(s * (RP - .35 + 5.2), 0, -.03, 90 * s))


# ------------------------------------------------ lingkaran formasi
BAGUA = ((270, (1, 1, 1)), (225, (0, 1, 1)), (180, (0, 1, 0)), (135, (0, 0, 1)), (90, (0, 0, 0)), (45, (1, 0, 0)), (0, (1, 0, 1)), (315, (1, 1, 0)))      # susunan Fuxi: langit di selatan (arah tangga). Garis dibaca dari dalam ke luar
def formasi(m):
    undak_bundar(m, RP, 2); z = Z + 1.6; r1 = RP - 2.8; pita(m, 20.4, r1, z, *KB["B"]); pita(m, 9.6, 13.6, z, *KB["karpet"]); pita(m, 6.9, 9.6, z, *KB["A"]); pita(m, 5.5, 6.9, z, *KB["pita"]); [gelang(m, a, b, z, "gold") for a, b in ((5.25, 5.5), (13.6, 13.85), (20.15, 20.4))]; n = SEG
    for i in range(n): a, b = TAU * i / n, TAU * (i + 1) / n; muka(m, [(0, 0, z), (*C(5.25, a), z), (*C(5.25, b), z)], [(.4 + x / 17, .5 + y / 18.9) for x, y in ((0, 0), C(5.25, a), C(5.25, b))], (0, 0, 1), "giok_", 1)
    x0, _, v0, v1 = TS["lereng"]; R0, R1 = 13.85, 20.15
    for i in range(16):      # enam belas papan awan gelap
        for j in range(4):
            a, b = (TAU * (i - .5 + (j + q) / 4) / 16 for q in (0, 1)); ua, ub = x0 + .1 + 7.6 * j / 4, x0 + .1 + 7.6 * (j + 1) / 4; muka(m, [(*C(R0, a), z), (*C(R1, a), z), (*C(R1, b), z), (*C(R0, b), z)], [(ub, v0 + .05), (ub, v1 - .05), (ua, v1 - .05), (ua, v0 + .05)] if False else [(ua, v0 + .05), (ua, v1 - .05), (ub, v1 - .05), (ub, v0 + .05)], (0, 0, 1), "tangga")
    q = z + .06; garis = lambda p0, p1, w: (lambda d: polos(m, [(*(p0 + d), q), (*(p1 + d), q), (*(p1 - d), q), (*(p0 - d), q)], (0, 0, 1), "cahaya"))(Vector((p0.y - p1.y, p1.x - p0.x)).normalized() * w / 2)
    for r, w in ((7.0, .16), (13.72, .22), (20.28, .22)): gelang(m, r - w / 2, r + w / 2, q, "cahaya")
    P = lambda r, d: Vector(pl.PL(r, d))
    for i in range(8):
        garis(P(13.8, 45 * i + 22.5), P(20.2, 45 * i + 22.5), .16); garis(P(13.6, 45 * i + 22.5), P(13.6, 45 * i + 157.5), .12)
        d, L = BAGUA[i]; t = P(1, d + 90)
        for j, utuh in enumerate(L):
            c = P(16.05 + .95 * j, d)
            for a, b in (((-1.75, 1.75),) if utuh else ((-1.75, -.32), (.32, 1.75))): garis(c + t * a, c + t * b, .46)


def tiang_formasi(m):      # tugu batu berpuncak cincin giok, garis cahaya di dua mukanya
    b = KB["pilar"][0]; k = pl.k; k.balok(m, 0, 0, -.1, 2.1, 2.1, .62, .08, "umpak", "lis"); k.balok(m, 0, 0, .5, 1.6, 1.6, .42, .07, "lis", "lis")
    for q in range(4): M = RZ(90 * q); f = [(-.62, -.62, .9), (.62, -.62, .9), (.47, -.47, 6.4), (-.47, -.47, 6.4)]; muka(m, [M @ Vector(p) for p in f], [(.4, b + 1.5 * q), (.4, b + 1.5 * q + 1.24), (6.0, b + 1.5 * q + 1.1), (6.0, b + 1.5 * q + .14)], M.to_3x3() @ Vector((0, -1, 0)), "kipas")
    k.balok(m, 0, 0, 6.3, 1.45, 1.45, .40, .07, "lis", "lis", True); g = k.LM(); giok_berdiri(g, 1.02, .52, .44, 7.62, 16); gabung(m, g, Matrix()); [ikal(m, T(e * .62, 0, 6.72, 0 if e > 0 else 180), .24, w=.09, n=10) for e in (-1, 1)]
    for d in (-1, 1): y = lambda z: d * (.62 - .15 * (z - .9) / 5.5 + .035); [polos(m, [(-w, y(a), a), (w, y(a), a), (w, y(b_), b_), (-w, y(b_), b_)], (0, d, 0), "cahaya") for a, b_, w in ((1.6, 4.9, .09), (5.15, 5.4, .13), (5.6, 5.85, .13))]


# ------------------------------------------------ lampu cincin mutiara
def lampu(m):
    k = pl.k; x0, x1, t = tekstur.SEL["tiang"]; v0 = BRS["sel"][0]; k.balok(m, 0, 0, 0, 2.6, 2.6, .6, .08, "awan"); k.balok(m, 0, 0, .6, 1.9, 1.9, .5, .07, "lis", k=.75); pr = [(.55, 1.1), (.55, 1.2), (.42, 1.6), (.42, 5.9), (.62, 6.3)]
    k.putar(m, pr, 8, lambda i, j: (x0 + (pr[j][1] - 1.1) / 5.2 * (x1 - x0), v0 + t * i / 8)); k.balok(m, 0, 0, 6.3, 1.9, 1.35, .36, .07, "lis", "lis", True); g = k.LM(); giok_berdiri(g, 1.42, .92, .52, 7.98, 20); gabung(m, g, Matrix()); bola(m, Vector((0, 0, 7.98)), .60, "glow", 10)
    for s in (-1, 1): polos_kotak(m, (s * .74, 0, 7.98), (.42, .13, .13), "gold"); ikal(m, T(s * .78, 0, 6.68, 0 if s > 0 else 180), .27, w=.10, n=10)
def polos_kotak(m, c, s, mt): m.box(c[0], c[1], c[2] - s[2] / 2, *s, mt)


# ------------------------------------------------ balai samping
def balai():
    """dipanggil di dalam rekam(): rangka + dua atap. Dasarnya (_Balai_Alas) dibikin terpisah."""
    g = pl.k; f, put, ca, z = g.f_asli, g.put2, g.cached2, Z + 4; h = f(Matrix(), 27, 11.5, z, 12, 5, 2, "", "CDDDC", "CC", "WWWWW", dg=.8)
    put(ca("AtapBalaiS1", roof, 32.6, 17.1, 6.6, g=22.5, lift=2.2, flare=1.6, row=1.8, nd=5), T(.03, .03, z + h - .3)); z2 = z + h + 4.3; h2 = f(Matrix(), 20.5, 7, z2, 9, 5, 1, "", "XCCCX", "X", "XXXXX", dg=.6)
    put(ca("AtapBalaiS2", roof, 27, 13.5, 13, g=18.5, lift=3., flare=2.2, row=1.8, nd=7), T(0, 0, z2 + h2 - .1)); [put("Lampion", T(x, -14.6, z + 9.9, 0, 1.25)) for x in (-16.2, 16.2)]
def alas_balai(m):
    a, b, z = 33., 16.5, Z + 4; J = [(p * a, q * b, p, q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; keliling(m, J, sumeru(4., dalam=.9), 2.); k = pl.k
    def q(xa, xb, ya, yb, br, sb="x"): v0, v1 = KB[br]; p = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]; muka(m, [(x, y, z) for x, y in p], [(xa, v0), (xb, v0), (xb, v1), (xa, v1)] if sb == "x" else [(ya, v0), (ya, v1), (yb, v1), (yb, v0)], (0, 0, 1), "kipas")
    for s in (-1, 1): q(-32.1, 32.1, *sorted((s * 15.6, s * 12.6)), "B"); q(-32.1, 32.1, *sorted((s * 12.6, s * 9.64)), "A"); q(*sorted((s * 32.1, s * 29.1)), -9.64, 9.64, "B", "y"); q(*sorted((s * 29.1, s * 26.14)), -9.64, 9.64, "A", "y")
    gabung(m, tangga_lurus(20, 5, .8, 1.35), T(0, -b - .15 - 6.75, -.03)); L = (32.2 - 11.2) / 2; pn = panel_pagar(L - .95, 3); tp = tiang_pagar()
    for s in (-1, 1): [gabung(m, tp, T(s * (11.2 + L * i), -15.7, z - .73)) for i in range(3)]; [gabung(m, pn, T(s * (11.2 + L * (i + .5)), -15.7, z - .73)) for i in range(2)]
    zz = Z + 4 + 12 + 2.64 * .8 + 4.3      # kotak kayu di bawah lantai dua: tiangnya berdiri di sini, bukan ngambang di atas genteng
    m.box(0, 0, zz - 3.2, 43.6, 16.6, 2.75, "wood"); m.box(0, 0, zz - .5, 44.8, 17.8, .5, "carve"); [m.box(0, s * 8.32, zz - 1.35, 43.7, .16, .5, "teal") for s in (-1, 1)]; [m.box(s * 21.82, 0, zz - 1.35, .16, 16.7, .5, "teal") for s in (-1, 1)]


def papan_nama(m, teks, w=13., h=4.2):
    import bpy
    m.box(0, 0, 0, w, .5, h, "gold"); m.box(0, -.10, .32, w - .64, .5, h - .64, "teal"); cu = bpy.data.curves.new("huruf", "FONT"); cu.body = teks; cu.font = bpy.data.fonts.load("C:/Users/Shen/Project/ROBLOX/Map/KotaLanyun_v1/font/MaShanZheng-Regular.ttf", check_existing=True); cu.size = h * .80; cu.extrude = .07; cu.offset = .008 * h; cu.align_x = cu.align_y = "CENTER"; cu.resolution_u = 1
    o = bpy.data.objects.new("huruf", cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); M = T(0, -.42, h * .5) @ RX(90)
    m.add([tuple(M @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons if p.normal.z > -.5], "gold"); bpy.data.meshes.remove(me)


# ------------------------------------------------ perlengkapan
def tungku(m):
    """tungku pil: perunggu berkaki tiga, tutup bertingkat, puncaknya cincin giok."""
    k = pl.k; k.balok(m, 0, 0, -.1, 5.4, 5.4, .7, .09, "fondasi", "petak"); q = .6; pt = lambda a, b: ("plat", (a, b)); n = 20
    bubut_tx(m, [(.02, q + 1.45, 0, 0), (1.8, q + 1.75, *pt(.2, .7)), (2.18, q + 2.35, *pt(.7, 1.4)), (2.30, q + 3.35, "perunggu", (.02, 1.5)), (2.10, q + 4.35, "perunggu", (1.5, 2.98)), (1.62, q + 4.75, *pt(.1, .7)), (1.62, q + 4.95, *pt(.7, .9)), (2.15, q + 5.10, *pt(.9, 1.4)), (2.15, q + 5.32, *pt(.1, .3)), (1.35, q + 5.95, *pt(.3, 1.3)), (1.0, q + 6.05, *pt(.9, 1.4)), (1.0, q + 6.35, *pt(.1, .4)), (1.25, q + 6.45, *pt(.4, .7)), (.55, q + 7.0, *pt(.6, 1.4)), (.30, q + 7.1, *pt(.1, .3))], n, 1)
    for i in range(3): M = T(0, 0, q, 120 * i + 90); pipa_tx(m, [(1.35, 0, 2.3), (1.95, 0, 1.75), (1.80, 0, .9), (2.10, 0, 0)], [.25, .52, .30, .46], 7, 3, M=M)
    for i in range(2): ikal(m, T(0, 0, q, 120 * i + 30) @ T(2.30, 0, 3.0), .36, w=.12, n=10)
    g = k.LM(); giok_berdiri(g, .72, .36, .32, q + 7.72, 16); gabung(m, g, Matrix())
    rb = lambda z: (2.18 + .12 * (z - 2.35) if z < 3.35 else 2.30 - .20 * (z - 3.35)) + .03; p = lambda a, z, l=0.: ((rb(z) + l) * math.cos(a - math.pi / 2), (rb(z) + l) * math.sin(a - math.pi / 2), q + z); U = [(-.26, 2.80), (-.26, 3.35), (-.16, 3.72), (0, 3.84), (.16, 3.72), (.26, 3.35), (.26, 2.80), (0, 2.80)]
    for s in (-1, 1): polos(m, [p(s * a, z) for a, z in ((0, 2.80), (.26, 2.80), (.26, 3.35), (0, 3.35))], (s * .15, -1, 0), "glow"); polos(m, [p(s * a, z) for a, z in ((0, 3.35), (.26, 3.35), (.16, 3.72), (0, 3.84))], (s * .15, -1, -.1), "glow")
    pipa(m, [p(a, z, .02) for a, z in U + U[:1]], [.07] * 9, 5, "gold", n=1)      # mulut api


def prasasti(m):
    """batu tegak bertulisan 九环承天 一水归云 di depan balai kitab."""
    k = pl.k; k.balok(m, 0, 0, -.1, 5.2, 2.8, 1.0, .09, "fondasi", "lis"); k.balok(m, 0, 0, .9, 4.2, 1.9, .55, .08, "awan", "lis"); x0, x1, v0, v1 = KQ["prasasti"]; w, h, t = 1.62, 4.75, .38; z = 1.42
    for s in (-1, 1): muka(m, [(-w, s * t, z), (w, s * t, z), (w, s * t, z + h), (-w, s * t, z + h)], [(x0 if s < 0 else x1, v0), (x1 if s < 0 else x0, v0), (x1 if s < 0 else x0, v1), (x0 if s < 0 else x1, v1)], (0, s, 0), "plaza"); muka(m, [(s * w, -t, z), (s * w, t, z), (s * w, t, z + h), (s * w, -t, z + h)], [(1, 14.5), (1.7, 14.5), (1.7, 17.8), (1, 17.8)], (s, 0, 0))
    k.balok(m, 0, 0, z + h - .05, 3.9, 1.25, .5, .08, "lis", "lis", True); g = k.LM(); giok_berdiri(g, 1.0, .52, .5, z + h + 1.3, 18); gabung(m, g, Matrix()); [ikal(m, T(s * 1.05, 0, z + h + .45, 0 if s > 0 else 180), .50, w=.17) for s in (-1, 1)]


def genderang(m):
    """genderang duel, mukanya ngadep -Y."""
    n = 24; zc = 4.3; pr = [(-1.75, 2.42), (-1.2, 2.72), (0, 2.90), (1.2, 2.72), (1.75, 2.42)]; q = lambda r, a, y: (r * math.cos(a), y, zc + r * math.sin(a)); x0, x1, v0, v1 = KQ["genderang"]; cx, cy = (x0 + x1) / 2, (v0 + v1) / 2
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; md = Vector((math.cos((a + b) / 2), 0, math.sin((a + b) / 2)))
        for (ya, ra), (yb, rb) in zip(pr, pr[1:]): polos(m, [q(ra, a, ya), q(ra, b, ya), q(rb, b, yb), q(rb, a, yb)], md, "red")
    for s in (-1, 1): muka(m, [q(2.42, TAU * i / n, s * 1.75) for i in range(n)], [(cx + s * -2.08 * math.cos(TAU * i / n), cy + 2.08 * math.sin(TAU * i / n)) for i in range(n)], (0, s, 0), "plaza"); [polos(m, [q(ra, TAU * i / n, s * ya), q(ra, TAU * (i + 1) / n, s * ya), q(rb, TAU * (i + 1) / n, s * yb), q(rb, TAU * i / n, s * yb)], (math.cos(TAU * (i + .5) / n) * (yb - ya), s * (ra - rb), math.sin(TAU * (i + .5) / n) * (yb - ya))) for ra, ya, rb, yb in ((2.62, 1.45, 2.56, 1.80), (2.56, 1.80, 2.28, 1.77)) for i in range(n)]
    for s in (-1, 1):
        m.box(s * 2.4, 0, .1, .7, 5.0, .55, "red"); [pipa(m, [(s * 2.55, e * 2.0, .5), (s * 2.55, e * 1.3, 2.4), (s * 2.35, e * .9, 3.3)], [.26, .24, .22], 6, "red", n=2) for e in (-1, 1)]; [ikal(m, T(s * 2.4, e * 2.5, .62, 90 * e), .34, w=.12, n=10) for e in (-1, 1)]; m.box(s * 1.85, 0, 1.9, 1.5, 2.6, .35, "wood")
    m.box(0, 0, .15, 4.4, .5, .4, "red")


def rak(m):      # rak senjata latihan di pinggir arena
    for s in (-1, 1): m.box(s * 2.7, 0, 0, .34, .34, 4.4, "red"); m.box(s * 2.7, 0, 0, .5, 2.0, .4, "red"); m.lathe([(.12, 4.4), (.28, 4.65), (.05, 5.0)], 6, "gold", T(s * 2.7, 0, 0), cap=False)
    for z in (1.1, 3.4): m.box(0, 0, z, 5.4, .26, .30, "wood")
    for i, x in enumerate((-2.0, -1.2, -.4, .4, 1.2, 2.0)):
        M = T(x, -.30, .1) @ RX(-3)
        if i % 3 < 2: m.lathe([(.075, 0), (.075, 6.1)], 5, "wood_l", M, cap=False); m.add([(-.02, 0, 6.0), (.17, 0, 6.45), (0, 0, 7.4), (-.17, 0, 6.45), (0, -.07, 6.5), (0, .07, 6.5)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], "ivory", M); m.lathe([(.05, 5.6), (.20, 5.75), (.24, 5.35), (.05, 5.2)][::-1], 5, "cl_red", M, cap=False)
        else: m.box(0, 0, .9, .30, .08, 3.4, "ivory", M=M); m.box(0, 0, 4.3, .62, .16, .14, "gold", M=M); m.box(0, 0, 4.44, .17, .14, .95, "wood", M=M)
def bangku(m): k = pl.k; k.balok(m, 0, 0, 1.15, 6.0, 1.7, .42, .08, "lis", "lis", True); [k.balok(m, s * 2.1, 0, -.1, .9, 1.35, 1.28, .07, "umpak", "lis") for s in (-1, 1)]


def taman(m):
    """petak batu + lumut 27 x 15: pinus dan semaknya dipasang terpisah."""
    a, b = 13.5, 7.5; J = [(p * a, q * b, p, q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; keliling(m, J, [(0, .1, "batu", 0, 0), (0, 1.0, "batu", 6.95, 7.85), (-.10, 1.1, "batu", *AUS), (-.95, 1.1, "batu", 6.1, 6.68), (-1.05, 1.0, "batu", *AUS), (-1.05, .5, "batu", 14.4, 14.9)], 4.)
    nx, ny = 9, 5; x0, x1, v0, v1 = TS["karang"]; H = lambda x, y: .72 + (1.3 * math.exp(-((x + 4.5) / 4.2) ** 2 - ((y - 1) / 3.4) ** 2) + .7 * math.exp(-((x - 6) / 3.2) ** 2 - ((y + 1.5) / 2.8) ** 2)) * (1 - (x / 12.5) ** 6) * (1 - (y / 6.5) ** 6); q = lambda i, j: (-12.5 + 25 * i / nx, -6.5 + 13 * j / ny)
    for i in range(nx):
        for j in range(ny): P = [q(*c) for c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; f = lambda t, a_, b_: a_ + .1 + (b_ - a_ - .2) * abs(((t / 4.6) % 2) - 1); tg(m, [(x, y, H(x, y)) for x, y in P], [(f(x + 12.5, x0, x1), f(y + 6.5, v0, v1)) for x, y in P], (0, 0, 1))
    rnd = random.Random(5)
    for x, y, r, t in ((5.2, 1.6, 1.9, 2.3), (7.4, .2, 1.25, 1.5), (3.6, 2.9, 1.1, 1.2), (-9.6, -3.2, 1.2, .9), (8.8, -3.4, .8, .8), (-1.2, -4.2, .75, .8)): g = pl.k.LM(); batu_basah(g, 0, 0, 0, r, rnd); gabung(m, g, T(x, y, H(x, y) - .2, rnd.uniform(0, 360)) @ Matrix.Diagonal((1, 1, t, 1)))


# ------------------------------------------------ tembok samping + pilar pojok
def tembok(m, w, papan=True):
    """satu ruas tembok samping: batu susun di luar, dinding rendah berukir di atas. y 0 = muka luar, ngadep -Y, z dunia."""
    a = w / 2; lb, tb.LB = tb.LB, w; X = ((-a, 0, 0), (a, 0, 0)); tarik(m, *X, tb.KAKI, 1, (0, -1, 0)); tarik(m, *X, tb.LISP, 4, (0, -1, 0)); bata(m, lambda z: (-a, a), 1.5, 22.3, lambda x, z: (x, 0, z), (0, -1, 0))
    if papan: tb.tiang_tembok(m, -a, -a + 1.35); tb.tiang_tembok(m, a - 1.35, a, u=4.35)
    tb.LB = lb; q = [(.55, -.02, "batu", 0, 0), (.55, .50, "batu", 6.1, 6.6), (.45, .60, "batu", *AUS), (.26, .60, "batu", 14.4, 14.6), (.26, 2.10, "batu", 8.95, 10.45), (.42, 2.20, "batu", *AUS), (.42, 2.60, "batu", 6.15, 6.55), (.32, 2.70, "batu", *AUS), (-.32, 2.70, "batu", 6.1, 6.7), (-.42, 2.60, "batu", *AUS), (-.42, 2.20, "batu", 6.55, 6.15), (-.26, 2.10, "batu", *AUS), (-.26, .60, "batu", 10.45, 8.95), (-.45, .60, "batu", 14.4, 14.6), (-.55, .50, "batu", *AUS), (-.55, -.02, "batu", 6.6, 6.1)]; tarik(m, (-a, .4, 26), (a, .4, 26), q, 2., (0, -1, 0)); [pl.k.balok(m, s * (a + .1), .4, 25.9, 1.5, 1.5, 3.2, .08, "umpak", "lis", True) for s in (-1, 1) if not papan]
def pilar(m):
    k = pl.k; s = 2.25; k.balok(m, 0, 0, -1.3, 6.0, 6.0, 1.5, .1, "fondasi", "lis"); k.balok(m, 0, 0, .2, 5.2, 5.2, 1.3, .1, "lis", "lis")
    for q in range(4): M = RZ(90 * q); bata(m, lambda z: (-s, s), 1.5, 24.6, lambda x, z, M=M: M @ Vector((x, -s, z)), M.to_3x3() @ Vector((0, -1, 0)), q * 4.5)
    k.balok(m, 0, 0, 24.5, 5.1, 5.1, .7, .09, "awan", "lis", True); k.balok(m, 0, 0, 25.2, 5.8, 5.8, .95, .1, "lis", "lis", True); k.balok(m, 0, 0, 26.1, 3.4, 3.4, 2.9, .1, "umpak", "lis"); k.balok(m, 0, 0, 29.0, 4.1, 4.1, .55, .09, "lis", "lis", True); g = k.LM(); giok_berdiri(g, 1.7, .95, .7, 31.15, 24); gabung(m, g, Matrix()); [ikal(m, T(e * 1.25, 0, 29.55, 0 if e > 0 else 180), .52, w=.17) for e in (-1, 1)]


# ------------------------------------------------ pasang
def cari_kanon(k, nama):
    """bangunan baru pakai modul yang udah dipanggang: tiap nama dicariin ukuran terdekat di keluarganya, terus ditarik."""
    kel = {}; [kel.setdefault(k.aturan(c)[0], []).append(c) for c in k.MOD]
    for n in nama:
        a = k.aturan(n)
        if n in k.KANON or not a or not a[2]: continue
        u = k.ukuran(n); c = min(kel[a[0]], key=lambda c: sum(abs(math.log(p / q)) for p, q in zip(u, k.ukuran(c)))); k.KANON[n] = c; r = [p / q for p, q in zip(u, k.ukuran(c))]
        if max(max(q, 1 / q) for q in r) > 1.35 and a[0] != "Dougong": print("   ditarik jauh:", n, "<-", c, [round(q, 2) for q in r])


def bikin(g):
    k = pl.k; P0 = T(0, 0, ZD); tempat = k.TEMPAT
    def buat(nm, fn, *a): m = k.LM(); fn(m, *a); k.LOW["_" + nm] = m; k.rakit(nm, [("_" + nm, Matrix())])
    def taruh(nm, x=0, y=0, z=0, r=0, s=1.): tempat.append((nm, P0 @ T(x, y, z, r, s)))
    buat("Plaza_Lantai", lantai); buat("Plaza_Kanal", parit); buat("Plaza_Air", air); [taruh(n) for n in ("Plaza_Lantai", "Plaza_Kanal", "Plaza_Air")]
    buat("Plaza_Altar", altar); taruh("Plaza_Altar", 0, YD); buat("Plaza_Dupa", dupa); taruh("Plaza_Dupa", 0, YD, Z + 2.4); buat("Plaza_Cincin", cincin); taruh("Plaza_Cincin", 0, YR)
    buat("Plaza_Arena", arena); taruh("Plaza_Arena", -XC, YD); buat("Plaza_Formasi", formasi); taruh("Plaza_Formasi", XC, YD); buat("Plaza_Tiang_Formasi", tiang_formasi)
    for i in range(8): d = 45 * i + 22.5; taruh("Plaza_Tiang_Formasi", XC + pl.PL(21.8, d)[0], YD + pl.PL(21.8, d)[1], Z + 1.6, d + 90)
    # balai samping: rangka dari atlas lama
    rec = [(n, T(0, 0, -.02) @ M if n.startswith("Isi_D") else M) for n, M in k.rekam(balai)]; cari_kanon(k, {n for n, _ in rec}); a = k.LM(); alas_balai(a); k.LOW["_Balai_Alas"] = a; k.rakit("Balai_Samping", [("_Balai_Alas", Matrix())] + rec)
    for s, nm, teks in ((-1, "Plaza_Papan_Kitab", "藏经阁"), (1, "Plaza_Papan_Obat", "百炼阁")): H = P0 @ T(s * XH, YD, 0, -90 * s); tempat.append(("Balai_Samping", H)); buat(nm, papan_nama, teks); tempat.append((nm, H @ T(0, -13.9, Z + 4 + 9.2) @ RX(-8)))
    buat("Plaza_Prasasti", prasasti); buat("Plaza_Tungku", tungku); [taruh(n, s * 109.6, YD + e * 20.5, Z, -90 * s) for n, s in (("Plaza_Prasasti", -1), ("Plaza_Tungku", 1)) for e in (-1, 1)]
    buat("Plaza_Lampu", lampu); [taruh("Plaza_Lampu", s * x, y, z, r) for s in (-1, 1) for x, y, z, r in ((13.2, YD - 13.2, Z + 2.4, 45 * s), (13.2, YD + 13.2, Z + 2.4, -45 * s), (12.6, 18.6, Z, 0), (12.6, 88., Z, 0), (105.2, YD - 14.6, Z, 90), (105.2, YD + 14.6, Z, 90), (45.5, -14, Z, 0))]
    buat("Plaza_Genderang", genderang); buat("Plaza_Rak", rak); taruh("Plaza_Genderang", -XC, YD + 30.2, Z); [taruh("Plaza_Rak", -XC + e * 8.6, YD + 29.3, Z, -14 * e) for e in (-1, 1)]
    k.rakit("Plaza_Umbul", [("Umbul_cl_blue", Matrix())]); [taruh("Plaza_Umbul", -XC + e * 20.6, YD + f * 20.6, Z, 0 if e > 0 else 180) for e in (-1, 1) for f in (-1, 1)]
    buat("Plaza_Bangku", bangku); buat("Plaza_Taman", taman)
    for s in (-1, 1):
        for x, y, q in ((70, 0, 1.62), (56, 108.5, 1.5), (89, 109, 1.45)): taruh("Pot_Ginkgo", s * x, y, Z, x * 9 + y + 40 * s, q)
        for x, y, r in ((70, -11.5, 0), (70, 11.5, 0), (58.5, 0, 90), (81.5, 0, 90)): taruh("Plaza_Bangku", s * x, y, Z, r)
        for y, r, j in ((0, 0, "A"), (109, 180, "B")):
            M = P0 @ T(s * 131, y, 0, r + (180 if s < 0 else 0)); tempat.append(("Plaza_Taman", M)); tempat.append(("Pinus_" + j, M @ T(-4.5, 1., 1.75, 70, .86))); tempat += [("Semak", M @ T(px, py, pz, px * 50, ps)) for px, py, pz, ps in ((-10.2, 3.2, .8, .8), (1.3, -2.6, .75, .75), (10.4, 2.8, .75, .85), (5.6, -3.0, 1.1, .7), (-6.8, -4.0, .85, .7))]
    # tepi kiri kanan: tembok, tiang, pilar pojok
    y0, y1, n = -21.45, 125.55, 9; w = (y1 - y0) / n; buat("Plaza_Tembok", tembok, w); buat("Plaza_Tembok_Ujung", tembok, 6.2, False); buat("Plaza_Pilar", pilar)
    for s in (-1, 1):
        tempat += [("Plaza_Tembok", T(s * XT, y0 + w * (i + .5), 0, 90 * s)) for i in range(n)] + [("Plaza_Pilar", T(s * (XT - .3), y, 0, 0)) for y in (-23.7, 127.8)] + [("Plaza_Tembok_Ujung", T(s * 152.2, 128.95, 0, 180))]
        tempat += [("Tiang_Teras", T(s * (XT - .4), y0 + w / 2 * i, 25.86, 90)) for i in range(1, 2 * n)]
