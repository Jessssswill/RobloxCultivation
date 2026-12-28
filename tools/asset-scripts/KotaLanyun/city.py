"""Tata letak Kota Lanyun rev 0. Sumbu +Y = dari titik mulai pemain ke balai utama.
Roblox = (1990 - x, z, y) dari koordinat Blender (putar, bukan cermin), jadi pas di tapak hub yang sekarang."""
from kit import *
P1, P2, PH = 26, 44, 10          # tinggi plaza, teras balai, alas balai
ISI, POHON = [], []               # tempat yang udah kepakai (x, y, jari2) dan titik pohon pasar


def kosong(x, y, r): return all(math.hypot(x - a, y - b) > r + c for a, b, c in ISI)


def slab(nm, x0, x1, y0, y1, z0, z1, mt, zone, bev=0.):
    cached(nm, lambda mb: mb.box((x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0, mt, bev)); put(nm, None, zone)


def disc(nm, r, z0, z1, mt, M, zone, n=64, r_in=0):
    def fn(mb):
        if r_in: mb.lathe([(r_in, z0), (r_in, z1), (r, z1), (r, z0)], n, mt, cap=False)
        else: mb.lathe([(r, z0), (r, z1)], n, mt)
    put(cached(nm, fn), M, zone)


def ground(mb):
    nx, ny = 90, 120; v = []; uv = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -520 + 1040 * i / nx; y = -620 + 1300 * j / ny; e = max(0, abs(x) - 150) / 60; e2 = max(0, -455 - y) / 60
            z = -1.2 + min(e, 1.6) * (8 + 14 * fbm(Vector((x / 90, y / 90, 0)), 4)) + min(e2, 1.5) * 10 * fbm(Vector((x / 70, y / 70, 5)), 3) - (0 if y < -30 or y > 262 else 3); v.append((x, y, z))
    n = nx + 1; mb.add(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(ny) for i in range(nx)], "grass"); return dict(angle=180)


def moon_wall(mb, W=66, H=33, t=15, r=16.8, cz=13.2):
    """blok gerbang bulan: lubang bundar tembus."""
    n = 64; hw = W / 2; ring = []; box = []
    for i in range(n):
        a = TAU * i / n; c, s = math.cos(a), math.sin(a); ring.append((c * r, cz + s * r)); k = min(hw / abs(c) if abs(c) > 1e-6 else 9e9, ((H - cz) if s > 0 else cz + 6) / abs(s) if abs(s) > 1e-6 else 9e9); box.append((c * k, cz + s * k))
    v = [(x, sg * t / 2, z) for sg in (-1, 1) for L in (ring, box) for x, z in L]; f = []
    for i in range(n):
        j = (i + 1) % n; f += [(i, j, n + j, n + i), (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j), (j, i, 2 * n + i, 2 * n + j)]
    mb.add(v, [q[::-1] for q in f], "plaster"); mb.box(-hw, 0, -6, 2.2, t + 1.6, H + 6, "stone", .2); mb.box(hw, 0, -6, 2.2, t + 1.6, H + 6, "stone", .2)
    for sg in (-1, 1):
        [mb.box(sx * (hw + 16.9) / 2, sg * (t / 2 + .2), -1, hw - 17.9, 1.1, 5.2, "stone_d", .15) for sx in (-1, 1)]      # mulai di luar cincin (17,4), kalau nggak pojoknya nongol ke lubang gerbang
        mb.box(0, sg * (t / 2 + .3), H - 1.6, W + 1, 1.4, 1.6, "teal", .15); mb.box(0, sg * (t / 2 + .55), H - 2.0, W + 1, 1.4, .4, "gold")
        y = sg * (t / 2 + .12)
        for sx in (-1, 1):      # panel berbingkai + relief awan di sudut lubang
            for x0, x1, z0, z1 in ((21.2, 30.6, 5.4, 29.6),):
                for a in ((x0, x1, z0, z0 + .5), (x0, x1, z1 - .5, z1), (x0, x0 + .5, z0, z1), (x1 - .5, x1, z0, z1)): mb.box(sx * (a[0] + a[1]) / 2, y, a[2], a[1] - a[0], .7, a[3] - a[2], "carve", .1)
            for x, z, r, fl in ((17.6, 25.0, 1.9, 0), (14.6, 27.6, 1.35, 1), (19.0, 21.2, 1.25, 1), (18.6, 28.4, 1.0, 0), (11.6, 29.3, .9, 0), (19.3, 6.0, 1.2, 0), (18.2, 3.6, .9, 1)): mb.curl(Matrix.Translation((sx * x, y, z - r)) @ RZ(180 * ((sx > 0) == bool(fl))), r, "gold", w=.24, n=18)
    mb.box(0, 0, H, W + 2.5, t + 3, 1.2, "carve", .2)


def archbridge(mb, L=62, w=9, rise=6):
    n = 20; P = [(-L / 2 + L * i / n, 0, rise * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    for (x0, _, z0), (x1, _, z1) in zip(P, P[1:]):
        v = [(x, y, z + e) for e in (-.9, 0) for x, z in ((x0, z0), (x1, z1)) for y in (-w / 2, w / 2)]
        mb.add(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3)], "wood_l")
        for y in (-w / 2, w / 2): mb.add([(x, y + e, z + q) for q in (-1.9, .1) for x, z in ((x0, z0), (x1, z1)) for e in (-.45, .45)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3)], "red")
    for y in (-w / 2, w / 2):
        for q in (-1.75, -.05): mb.tube([(x, y + math.copysign(.47, y), z + q) for x, _, z in P], .11, 5, "gold")
        for i in range(1, n, 2): x, _, z = P[i]; mb.curl(Matrix.Translation((x, y + math.copysign(.48, y), z - 1.35)) @ RZ(180 * (i % 4 == 1)), .42, "gold", w=.1, n=10)
        for i in range(0, n + 1, 2): x, _, z = P[i]; mb.box(x, y, z, .5, .5, 3.6, "red", .06); mb.lathe([(.2, 3.6), (.36, 3.9), (.08, 4.3)], 7, "gold", Matrix.Translation((x, y, z)))
        for q in (1.2, 2.2, 3.1): mb.tube([(x, y, z + q) for x, _, z in P], .16, 5, "red")


def corridor(p0, p1, n, arch, zone, w=9):
    """koridor terbang beratap (ide dari mural istana Dunhuang + ref p03)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = math.hypot(d.x, d.y); rz = math.degrees(math.atan2(d.y, d.x)); s = L / n; rf = R_(f"AtapLorong_{s:.1f}", s / 2 + .5, w / 2 + 2.4, 4.6, g=s / 2 + .5, lift=.5, flare=.2, row=1.3, orn=.6, nd=4)
    def seg(mb): mb.box(0, 0, -1.2, s + .25, w, 1.2, "wood_l", .1); mb.box(0, -w / 2, -1.9, s + .25, .9, 1.4, "red"); mb.box(0, w / 2, -1.9, s + .25, .9, 1.4, "red"); [mb.lathe([(.38, 0), (.34, 8.6)], 9, "red", Matrix.Translation((sx * s / 2, sy * (w / 2 - .4), 0))) for sx in (-1, 1) for sy in (-1, 1)]; [mb.box(0, sy * (w / 2 - .4), 7.4, s, .6, 1.2, "teal") for sy in (-1, 1)]
    def leg(mb): mb.lathe([(.9, -60), (.6, -1.8)], 8, "wood")
    sg, rl = cached(f"Lorong_{s:.1f}", seg), cached(f"Rel_{s - .9:.1f}", m_rail, s - .9)
    for i in range(n):
        t = (i + .5) / n; q = p0 + d * t; q.z += arch * 4 * t * (1 - t); M = T(*q, rz); put(sg, M, zone); put(rf, M @ T(0, 0, 8.7), zone)
        for sy in (-1, 1): put(rl, M @ T(0, sy * (w / 2 - .4), 0), zone)


_tips = {}
def plant(kind, x, y, z, s=1., rz=0., zone="Pohon"):
    H, sp, r, mt, n, lf, fl, seeds = {"ginkgo": (30, 11, 6.2, "leaf_g", 430, 1.25, .8, (1, 2)), "pinus": (34, 13, 6.4, "leaf_p", 430, 1.2, .30, (3, 4)), "semak": (3, 1.5, 2.4, "leaf_b", 220, .75, .75, (5,)), "hijau": (28, 11, 6.4, "leaf_b", 400, 1.35, .75, (6, 7))}[kind]
    sd = seeds[int(abs(x * 7 + y)) % len(seeds)]; M = T(x, y, z, rz, s)
    if kind == "semak":
        nm = cached(f"Daun_{kind}", clump, 1, r, mt, n, lf, fl); put(nm, M @ T(0, 0, 1), zone); put(nm, M @ T(1.9, .6, .7, 80, .75), zone); return
    nm = f"Batang_{kind}_{sd}"
    if nm not in MESH: mb = MB(); _tips[nm] = tree(mb, sd, H, sp, .12 if kind == "pinus" else .03); mb.obj(nm)
    put(nm, M, zone); lf_ = [cached(f"Daun_{kind}_{q}", clump, q + 11, r, mt, n, lf, fl) for q in (0, 1)]
    for i, t in enumerate(_tips[nm]): put(lf_[i % 2], M @ T(*t, i * 77, (.72 + .4 * ((i * 37) % 10) / 10)), zone)


def street(z="Pasar"):
    for s in (-1, 1): slab(f"Jalan_{s}", *sorted((s * 3.8, s * 27)), -333, -74, -1, .3, "pave", z); slab(f"Tepi_{s}", *sorted((s * 3.0, s * 4.1)), -333, -74, -2, .75, "carve", z, .12); slab(f"Belakang_{s}", *sorted((s * 27, s * 134)), -333, -74, -1, .1, "pave_d", z)
    slab("AirKanal", -3, 3, -333, -74, -2.2, -.35, "water", z)
    for y in (-318, -262, -206, -150, -96):
        def small(mb): [mb.box(-5.4 + 10.8 * (i + .5) / 6, 0, 1.0 * math.sin(math.pi * (i + .5) / 6) + .2, 2.0, 9, .6, "carve", .1) for i in range(6)]
        put(cached("JembatanKecil", small), T(0, y, 0), z)
        for sy in (-1, 1): put(cached("Pagar_10.8", m_balustrade, 10.8, 1.5), T(0, y + sy * 4.3, 1.0), z)
    names = [("百草", "百草堂"), ("云楼", "岚云楼"), ("器坊", "灵器坊"), ("茶", "听雨茶"), ("丹", "丹心阁"), ("书", "藏书铺"), ("酒", "醉仙居"), ("衣", "云锦庄"), ("米", "荣记米"), ("剑", "问剑堂")]; k = 0
    for s, kinds in ((-1, "ACBDA"), (1, "BDACB")):
        y = -318
        for q in kinds:
            W = {"A": 14, "B": 12, "C": 17, "D": 13}[q]; y += W + 1.5; shop(T(s * 41.5, y, .1, 90 if s < 0 else -90), q, z, names[k]); k += 1; ISI.extend((s * 23.9, y + e * (W - 1.5), 2.1) for e in (-1, 1)); y += W + 1.5 + 9.5
            if q == kinds[-1]: continue
            if (k + (s > 0)) % 2: put(cached(f"Lapak_{'cl_red' if k % 4 < 2 else 'cl_gr'}", m_stall, "cl_red" if k % 4 < 2 else "cl_gr"), T(s * 23, y - 4.75, .3, 90 if s < 0 else -90), z); ISI.append((s * 23, y - 4.75, 6))
            else: POHON.append((s * 20.5, y - 4.75, .74)); ISI.append((s * 20.5, y - 4.75, 4))
    put(cached("JembatanLengkung", archbridge), T(0, -207, 17.2), z)
    for i in range(9):
        y = -322 + i * 29
        put(cached("LampuBatu", m_lamppost), T((-1) ** i * 7.2, y + 12, .3), z); ISI.append(((-1) ** i * 7.2, y + 12, 2.5))
        if i < 8:
            for s in (-1, 1):
                def swag(mb): mb.tube([(0, 29 * t / 10, -2.6 * math.sin(math.pi * t / 10)) for t in range(11)], .07, 4, "wood")
                put(cached("TaliSamping", swag), T(s * 20.5, y, 21), z)
                for q in range(1, 6): put(cached("Lampion", m_lantern, 1.05), T(s * 20.5, y + 29 * q / 6, 21 - 2.6 * math.sin(math.pi * q / 6) - 2.0, s=(.95, .95, .95) if q % 2 else (.7, .7, .7)), z)
        if i not in (2, 6): continue
        def line(mb): mb.tube([(-27 + 54 * t / 12, 0, -4 * math.sin(math.pi * t / 12)) for t in range(13)], .07, 4, "wood")
        put(cached("Tali", line), T(0, y, 30), z)
        for q in range(1, 9): x = q / 9; put(cached("Lampion", m_lantern, 1.05), T(-27 + 54 * x, y, 30 - 4 * math.sin(math.pi * x) - 2.0, s=.85), z)
    rnd = random.Random(5)
    for i in range(130):
        s = rnd.choice((-1, 1)); x, y = s * rnd.uniform(24.2, 25.4), rnd.uniform(-325, -85); fn = (("Guci", m_jar), ("Peti", m_crate), ("Keranjang", m_basket))[i % 3]
        if not kosong(x, y, 1.75): continue
        ISI.append((x, y, 1.75)); put(cached(*fn), T(x, y, .3, rnd.uniform(0, 90), rnd.uniform(.8, 1.15)), z)
    for s in (-1, 1):   # baris rumah belakang, biar kota kebaca padat
        for i in range(6):
            y = -300 + i * 40; a, b = (12, 15)[i % 2], 9; M = T(s * (88 + 8 * (i % 3)), y, 0, 90 if s < 0 else -90)
            hh = frame(M, a, b, .5, 10, 3, 1, z, "WDW", "W", "WWW", dg=0, beams=False); put(R_(f"AtapRumah_{a}", a + 3.5, b + 3.5, 8.5, g=a + 3.5, lift=1.0, flare=.2, row=1.5, tile="tile_s", orn=.5, nd=4), M @ T(0, 0, 10.6), z)


def gate(z="Gerbang"):
    M = T(0, -340, 0); put(cached("GerbangBulan", moon_wall), M, z); put(cached("Cincin1", bi, 19.6, 16.4, 18.9, 80, None, True, .5, .47, 3), M @ T(0, 0, 13.2), z)
    b = T(0, -340, 34.2); h = frame(b, 26, 6.5, .8, 11, 5, 1, z, "CCDCC", "X", "CCDCC", dg=.6)
    for i in range(6):
        for s in (-1, 1): w = 66 / 6; put(cached(f"Rel_{w:.1f}", m_rail, w), b @ T(-33 + w * (i + .5), s * 8.2, 0), z)
    put(R_("AtapGerbang1", 31.5, 12, 5.8, g=22, lift=2, flare=1.4, row=1.4, nd=5), b @ T(0, 0, h + .3), z); b2 = b @ T(0, 0, h + 5.2); h2 = frame(b2, 20, 3.8, 0, 8, 5, 1, z, "XCCCX", "X", "XCCCX", dg=.6)
    put(R_("AtapGerbang2", 26.5, 10.4, 12, g=17.5, lift=3, flare=2, row=1.4, nd=7), b2 @ T(0, 0, h2 - .1), z); [put(cached("PanjiPanjang", m_longbanner), T(s * 25.9, -348.2, 27.4), z) for s in (-1, 1)]; sign("岚云", "岚云", 13, 5.2, z, T(0, -349.6, 38.5) @ RX(-10))
    for s in (-1, 1):
        for i in range(6): put(cached(f"Tembok_{i % 3}_24", m_wall, 16, 24, i % 3), T(s * (41 + 16 * i), -345, -1), z); put(f"Tembok_{i % 3}_24", T(s * (41 + 16 * i), -334, -1, 180), z); put(cached("AtapTembok", roof, 8.3, 8.2, 3.6, g=8.3, lift=.0, flare=0, row=1.5, orn=.6, nd=3, rafters=False), T(s * (41 + 16 * i), -339.5, 26), z); put(cached("LisTembok", lambda mb: mb.box(0, 0, 0, 16, 11.5, 3.4, "plaster")), T(s * (41 + 16 * i), -339.5, 23), z)
        pavilion(T(s * 88, -340, 0), 11, 22, z, h=11, tiers=2, base=4)


def naga(mb, S, L):
    """naga pahat merayap naik di lereng tangga. S = bidang lereng (y ke atas lereng, z keluar), L = panjangnya. Badan mulus, sirip, tanduk emas."""
    n = 72; f = lambda t: Vector((3.1 * math.sin(TAU * 1.55 * t + .4) * min(1, .35 + t * 1.6) * (1 - .55 * max(0, t - .8) / .2), 1.0 + (L - 4.6) * t, .42 + .22 * math.sin(TAU * 3.1 * t)))
    rad = lambda t: .16 + .72 * min(1, t * 3.2) ** .8 - .16 * max(0, t - .75) / .25
    mb.tube([tuple(f(i / n)) for i in range(n + 1)], [rad(i / n) for i in range(n + 1)], 10, "carve", S)
    def arah(t): d = f(min(1, t + .01)) - f(max(0, t - .01)); return math.degrees(math.atan2(-d.x, d.y))
    for i in range(3, 46): t = i / 47; p = f(t); r = rad(t); mb.box(0, 0, r * .86, .16, .5 * r + .12, .5 * r, "carve", M=S @ Matrix.Translation(p) @ RZ(arah(t)) @ RX(24), top=(.5, .35))
    for t, k in ((.30, 1), (.36, -1), (.68, 1), (.74, -1)):      # kaki + cakar
        B = S @ Matrix.Translation(f(t)) @ RZ(arah(t)); mb.tube([(k * .3, 0, 0), (k * 1.25, .35, .1), (k * 1.7, 1.15, -.1)], [.42, .34, .22], 7, "carve", B); [mb.tube([(k * 1.7, 1.1, -.1), (k * (1.7 + q), 1.65, .1), (k * (1.7 + q * 1.5), 1.95, -.2)], [.15, .11, .03], 5, "gold", B) for q in (-.35, 0, .35)]
    H = S @ Matrix.Translation(f(1.)) @ RZ(arah(1.)); mb.box(0, .55, -.5, 1.55, 1.7, 1.25, "carve", .3, H, (.8, .85)); mb.box(0, 1.85, -.45, 1.05, 1.6, .72, "carve", .2, H, (.85, .9)); mb.box(0, 2.5, .18, .8, .45, .3, "carve", .1, H)
    for k in (-1, 1):
        mb.box(k * .56, 1.05, .32, .3, .36, .3, "gold", .08, H); mb.tube([(k * .4, .3, .6), (k * .75, -.5, 1.2), (k * .7, -1.4, 1.45), (k * 1.05, -2.1, 1.75)], [.2, .17, .12, .03], 6, "gold", H)
        mb.tube([(k * .45, 2.4, 0), (k * 1.3, 2.7, .3), (k * 1.7, 2.0, .35), (k * 2.3, 2.3, .15)], [.1, .09, .07, .02], 5, "gold", H); [mb.tube([(k * .7, .2, -.1 + q * .3), (k * (1.3 + q * .2), -.5, q * .25), (k * (1.2 + q * .3), -1.3 - q * .3, .1)], [.24, .17, .03], 6, "carve", H) for q in range(3)]


def grand_stairs(z="Tangga"):
    n = 16
    for y0, z0, rise in ((-71, 0, 13), (-44, 13, 13)):
        for s in (-1, 1):
            for i in range(3): put(cached("TanggaBesar", m_step, 12, n, 13 / n, 20.5 / n), T(s * (14.5 + 12 * i), y0, z0), z)
    slab("AmbangTangga", -46, 46, -74.4, -70.6, -2.5, .3, "carve", z)      # nutup selokan antara lantai pasar dan anak tangga pertama
    slab("Bordes", -45, 45, -50.5, -43.5, 0, 13.02, "pave", z); slab("BibirPlaza", -45, 45, -23.3, -20.4, 0, P1, "pave", z)
    def cheek(mb):
        P = [(-71, 0), (-50.5, 13), (-43.5, 13), (-21, 26)]
        for (a, h0), (b, h1) in zip(P, P[1:]): mb.add([(x, y, q) for y, h in ((a, h0), (b, h1)) for x, q in ((-1.1, -1), (1.1, -1), (1.1, h + 1.3), (-1.1, h + 1.3))], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)], "carve")
        for a, h in P: mb.box(0, a, -1, 3, 3, h + 5, "carve", .25); mb.lathe([(1.0, h + 4), (.7, h + 4.5), (1.5, h + 5.4), (1.3, h + 6.6), (.2, h + 7.8)], 12, "carve", Matrix.Translation((0, a, 0)))
    for x in (-44.6, -7.4, 7.4, 44.6): put(cached("PipiBesar", cheek), T(x, 0, 0), z)
    def danbi(mb):       # lereng ukir naga awan, air merambat NAIK di atasnya
        P = [(-71, 0), (-50.5, 13), (-43.5, 13), (-21, 26)]
        for (a, h0), (b, h1) in zip(P, P[1:]): mb.add([(x, y, q) for y, h in ((a, h0), (b, h1)) for x, q in ((-6.4, -1), (6.4, -1), (6.4, h + .2), (-6.4, h + .2))], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7)], "carve")
        sl = math.degrees(math.atan2(13, 20.5)); rnd = random.Random(2)
        for a, h0 in ((-71, 0), (-43.5, 13)):
            for i in range(26): t = rnd.uniform(.05, .92); x = rnd.uniform(-5, 5); r = rnd.uniform(.7, 1.35); mb.curl(Matrix.Translation((x, a + 20.5 * t, h0 + 13 * t + .15)) @ RX(sl - 90) @ RY(rnd.choice((0, 180))), r, "carve", w=.26, n=14)
            naga(mb, T(0, a, h0 + .2) @ RX(sl), 24.3)
    put(cached("Danbi", danbi), None, z)
    for y0, z0 in ((-71, 0), (-43.5, 13)): put(cached("AirDanbi", lambda mb: mb.add([(-2.2, 0, .55), (2.2, 0, .55), (2.2, 20.5, 13.55), (-2.2, 20.5, 13.55)], [(0, 1, 2, 3)], "fall")), T(0, y0, z0), z)
    for s in (-1, 1):
        for i in range(7):
            if i == 2: continue
            put(cached(f"Tembok_{i % 3}_{P1}", m_wall, 15, P1, i % 3), T(s * (53.2 + 15 * i), -22, 0), z)
        slab(f"CelahAir_{s}", *sorted((s * 75.7, s * 90.7)), -18, -12, 0, P1 - 1.6, "stone_d", z)
        def fall(mb): m = 10; v = [(x, -.5 - 5.0 * math.sin(math.pi / 2 * min(1, j / 5)) - .4 * abs(x) ** .5, P1 - 1.2 - (j / m) ** 1.6 * (P1 - .4)) for j in range(m + 1) for x in (-6.4, -3, 0, 3, 6.4)]; mb.add(v, [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(m) for i in range(4)], "fall")
        put(cached("AirTerjun", fall), T(s * 83.2, -19, 0), z); disc("Kolam", 21, -1.5, .15, "water", T(s * 83.2, -44, 0), z); disc("BibirKolam", 23, -1.5, .9, "carve", T(s * 83.2, -44, 0), z, r_in=20.6)
        rnd = random.Random(8 + s)
        def pads(mb):
            for i in range(26): a, r = rnd.uniform(0, TAU), rnd.uniform(4, 18); mb.lathe([(rnd.uniform(.9, 1.7), 0), (.1, .05)], 9, "leaf_b", Matrix.Translation((math.cos(a) * r, math.sin(a) * r, .2)), cap=False)
            for i in range(9):
                a, r = rnd.uniform(0, TAU), rnd.uniform(5, 17); C = Matrix.Translation((math.cos(a) * r, math.sin(a) * r, .9))
                for k in range(10): mb.tube([(0, 0, -.2), (.55, 0, .25), (.75, 0, .9), (.62, 0, 1.25)], [.05, .28, .22, .02], 5, "lotus", C @ RZ(k * 36) @ T(s=.9 if k % 2 else .7), flat=.35)
        put(cached(f"Teratai_{s}", pads), T(s * 83.2, -44, 0), z)


def plaza(z="Plaza"):
    slab("LantaiPlaza", -158, 158, -20.5, 128, 0, P1, "pave", z); slab("Sumbu", -9, 9, -20.4, 128, P1, P1 + .12, "pave_d", z)
    for s in (-1, 1): slab(f"LisSumbu_{s}", *sorted((s * 9, s * 10.2)), -20.4, 128, P1, P1 + .3, "carve", z); slab(f"KanalPlaza_{s}", *sorted((s * 10.4, s * 12.4)), -20, 128, P1, P1 + .1, "water", z); slab(f"LisSumbu2_{s}", *sorted((s * 12.5, s * 13.6)), -20.4, 128, P1, P1 + .3, "carve", z)
    for i, (x0, x1, y0, y1) in enumerate([(s * 40 - 1.1, s * 40 + 1.1, -20, 128) for s in (-1, 1)] + [(s * 104 - 1.1, s * 104 + 1.1, -20, 128) for s in (-1, 1)] + [(-157, 157, y - 1.1, y + 1.1) for y in (22, 90)]): slab(f"PolaPlaza_{i}", x0, x1, y0, y1, P1, P1 + .07 + .015 * (i > 3), "pave_d", z)
    for q, r in enumerate((25, 30.5, 36)): disc(f"CincinPola_{q}", r + (1.6 if q % 2 else .8), 0, .16 + q * .02, "jade" if q % 2 else "pave_d", T(0, 56, P1), z, 96, r_in=r)
    M = T(0, -6, P1); put(cached("Cincin2", bi, 27, 18.5, 5, 84), M @ T(0, 0, 14.4), z)
    def seat(mb): mb.box(0, 0, 0, 44, 9, 2.2, "carve", .3); mb.box(0, 0, 2.2, 38, 7, 1.6, "stone", .2)
    for s in (-1, 1): put(cached("DudukanCincin", lambda mb: (mb.box(0, 0, 0, 12, 9, 2.4, "carve", .3), mb.box(-1, 0, 2.4, 9, 7.4, 3.4, "stone", .3, top=(.75, .85)), mb.curl(Matrix.Translation((2.4, -4.0, .9)), 1.5, "carve", w=.3))), M @ T(s * 19.5, 0, 0, 0 if s > 0 else 180), z)
    put(cached("Dupa", m_ding), T(0, 56, P1), z)
    for r0, r1, mt in ((19, 20.2, "carve"), (12, 13, "jade")): disc(f"LingkarPusat_{r1}", r1, 0, .35, mt, T(0, 56, P1), z, r_in=r0)
    # kiri arena duel, kanan lingkaran formasi (fungsi hub yang sekarang tetap ada)
    for s, mt in ((-1, "stone"), (1, "pave_d")):
        C = T(s * 72, 54, P1); disc(f"Panggung_{s}", 30, 0, 2.6, "carve", C, z); disc(f"Panggung2_{s}", 28.5, 2.6, 2.95, mt, C, z)
        for r in ((26.5, 27.3), (12, 12.6)): disc(f"Garis_{s}_{r[0]}", r[1], 2.95, 3.12, "gold" if s < 0 else "jade_g", C, z, r_in=r[0])
        for i in range(22):
            if i in (0, 11): continue
            put(cached("Pagar_8.0", m_balustrade, 8.0), C @ RZ(i * 360 / 22) @ T(0, -28.9, 2.6), z)
    def rune(mb):
        for i in range(8):
            a = TAU * i / 8; c, q = math.cos(a), math.sin(a); mb.tube([(c * 12.6, q * 12.6, .1), (c * 26.5, q * 26.5, .1)], .22, 4, "jade_g"); mb.curl(Matrix.Translation((c * 20, q * 20, .12)) @ RZ(45 * i) @ RX(-90), 2.1, "jade_g", w=.22, n=14)
        for i in range(8): a, b = TAU * i / 8, TAU * (i + 3) / 8; mb.tube([(math.cos(a) * 12, math.sin(a) * 12, .1), (math.cos(b) * 12, math.sin(b) * 12, .1)], .16, 4, "jade_g")
    put(cached("Formasi", rune), T(72, 54, P1 + 2.95), z)
    for s in (-1, 1):
        for i in range(12):
            x = 50 + 9.0 * i
            if x < 157: put(cached("Pagar_9.0", m_balustrade, 9.0), T(s * x, -20.5, P1), z)
        for i in range(16): put("Pagar_9.0", T(s * 157, -16 + 9 * i, P1, 90), z)
        for x, y in ((17.5, 10), (17.5, 38), (17.5, 90), (50, 92)): put(cached("LampuBatu", m_lamppost), T(s * x, y, P1), z)
        for i in range(10): put(cached(f"Tembok_{i % 3}_{P1}", m_wall, 15, P1, i % 3), T(s * 158.5, -14 + 15 * i, 0, 90 * s), z)
        # balai samping
        H = T(s * 126, 56, P1, 90 if s < 0 else -90); plinth(H, 33, 17, 0, 4, z, (1, 0, 0, 0), 14); h = frame(H, 28, 12, 4, 13, 5, 2, z, "CDDDC", "CC", "WWWWW", dg=.8)
        put(R_("AtapSamping1", 34.5, 18.5, 7, g=24, lift=2.2, flare=1.6, row=1.45, nd=5), H @ T(0, 0, 4 + h - .3), z); H2 = H @ T(0, 0, 4 + h + 5.6); h2 = frame(H2, 21, 7.5, 0, 9, 5, 1, z, "XCCCX", "X", "XXXXX", dg=.6)
        put(R_("AtapSamping2", 28.5, 14.5, 14, g=19, lift=3, flare=2.2, row=1.45, nd=7), H2 @ T(0, 0, h2 - .1), z); sign(("经", "丹")[s > 0], ("藏经阁", "百炼阁")[s > 0], 13, 4.2, z, H @ T(0, -14.4, 13.2) @ RX(-8))


def main_hall(z="Balai"):
    slab("TerasBalai", -150, 150, 128, 262, 0, P2, "pave", z)
    for s in (-1, 1):
        for i in range(7): put(cached(f"Tembok_{i % 3}_18", m_wall, 15, 18, i % 3), T(s * (47 + 15 * i), 126.5, P1), z)
        for i in range(12): put(cached("Pagar_9.0", m_balustrade, 9.0), T(s * (45 + 9 * i), 128.4, P2), z)
        for i in range(3): put(cached("TanggaBalai", m_step, 12, 22, 18 / 22, 1.35), T(s * (14.5 + 12 * i), 98.2, P1), z)
        for x in (7.6, 39.8): put(cached("PipiBalai", lambda mb: (mb.add([(a, y, q) for y, h in ((0, 0), (30, 18)) for a, q in ((-1.1, -1), (1.1, -1), (1.1, h + 1.3), (-1.1, h + 1.3))], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)], "carve"), mb.box(0, 0, -1, 3, 3, 5, "carve", .25), mb.lathe([(1.0, 4), (.7, 4.5), (1.5, 5.4), (1.3, 6.6), (.2, 7.8)], 12, "carve"))), T(s * x, 98, P1), z)
    put(cached("DanbiBalai", lambda mb: (mb.add([(-6.6, 0, .3), (6.6, 0, .3), (6.6, 30, 18.3), (-6.6, 30, 18.3), (-6.6, 30, -1), (6.6, 30, -1), (-6.6, 0, -1), (6.6, 0, -1)], [(0, 1, 2, 3), (6, 7, 1, 0)], "carve"), [mb.curl(Matrix.Translation((math.sin(i * 2.4) * 4.2, 2 + i * 1.06, .3 + (2 + i * 1.06) * .6)) @ RX(-59) @ RY(180 * (i % 2)), 1.5 - .5 * ((i * 3) % 5) / 5, "carve", w=.28, n=14) for i in range(25)])), T(0, 98, P1), z)
    C = T(0, 200, P2); plinth(C, 74, 38, 0, 4.5, z, (1, 0, 0, 0), 44); plinth(C, 68, 32, 4.5, 4.5, z, (1, 0, 0, 0), 30); B = C @ T(0, 0, 9)
    h = frame(B, 60, 25, 0, 18, 9, 4, z, "CCDDDDDCC", "CCCC", "WWWWWWWWW", dg=1.05); put(R_("AtapBalai1", 70, 35, 11, g=48, lift=3.6, flare=2.6, row=1.7, nd=6), B @ T(0, 0, h - .5), z)
    B2 = B @ T(0, 0, h + 8.6); put(cached("LantaiAtas", lambda mb: mb.box(0, 0, -1, 104, 38, 1.4, "wood_l", .2)), B2, z)
    pingzuo(B2 @ T(0, 0, -1), 48.5, 16, 8, z)
    for i in range(12):
        for s in (-1, 1): put(cached("Rel_8.6", m_rail, 8.6), B2 @ T(-47.3 + 8.6 * i, s * 18.2, .4), z)
    h2 = frame(B2, 46, 14.5, .4, 11, 9, 2, z, "XXCCCCCXX", "XX", "XXXXXXXXX", dg=1.05); put(R_("AtapBalai2", 60, 27.5, 25, g=40, lift=5, flare=3.4, row=1.7, nd=9), B2 @ T(0, 0, h2 - .1), z)
    sign("balai", "岚云殿", 19, 6.4, z, B2 @ T(0, -19.3, 2.2) @ RX(-5)); [put(cached("Lampion", m_lantern, 1.05), B @ T(-53.3 + 13.33 * i, -28.4, 14.2, s=1.6), z) for i in range(9)]
    for s in (-1, 1):
        pavilion(T(s * 122, 208, 0), 15, P2, z, h=13, tiers=5, base=5); corridor((s * 61, 206, P2 + 38), (s * 107, 208, P2 + 26), 6, 5, z)
        for i in range(3): put(cached("KakiLorong", lambda mb: (mb.lathe([(1.3, 0), (.9, 32)], 10, "red"), mb.box(0, 0, 0, 3.4, 3.4, 1, "carve", .1))), T(s * (76 + 13 * i), 206.6, P2), z)
        for x in (22, 52, 88): put(cached("LampuBatu", m_lamppost), T(s * x, 140, P2, s=1.3), z)


YC = 294      # Cincin Langit. Jangan lebih dari ini: z 330..370 di Studio itu celah gunung + jalan ke Shiqiao


def great_ring(z="CincinLangit"):
    """Cincin Langit: patah di kanan atas, airnya jatuh ke atas."""
    M = T(0, YC, 152); put(cached("CincinLangit", bi, 122, 86, 18, 180, (27, 50)), M, z); rnd = random.Random(3)
    def shard(mb, sd):
        r = random.Random(sd); a0 = 0; pts = []
        for y in (-7, 7): pts += [(x + r.uniform(-1.5, 1.5), y, q + r.uniform(-1.5, 1.5)) for x, q in ((-9, -13), (5, -14), (10, -2), (6, 12), (-7, 14), (-11, 1))]
        mb.add(pts, [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)], "jade"); return dict(angle=20)
    for i, (d, rr, s, ro) in enumerate(((31, 108, .95, 20), (38.5, 116, .75, -35), (46, 103, .85, 60), (36, 134, .5, 10), (44, 140, .35, 80), (40, 92, .4, -60), (50, 150, .22, 30))): a = math.radians(d); put(cached(f"Pecahan_{i % 3}", shard, i % 3), M @ T(math.cos(a) * rr, rnd.uniform(-6, 6), math.sin(a) * rr) @ RY(-d + ro * .6) @ RX(ro * .4) @ T(s=s), z)
    slab("TapakCincin", -64, 64, 262, 326, -10, P2 - 4, "pave", z); E = T(0, YC, 0, s=(1, .47, 1)); disc("KolamLangit", 58, P2 - 5, P2 - 3.2, "water", E, z); disc("BibirLangit", 62, P2 - 5, P2 - 1.5, "carve", E, z, r_in=57.5)
    for i in range(8):
        for k in (0, 1): put(cached(f"TembokB_{i % 3}", m_wall, 16, 20, i % 3), T(-56 + 16 * i, 326.6, k * 20, 180), z)
    for i in range(33):
        x = -144 + 9 * i
        if not 60 < abs(x) < 92: put(cached("Pagar_9.0", m_balustrade, 9.0), T(x, 261, P2), z)
    for s in (-1, 1):      # belakang teras balai + tangga turun ke jalan Shiqiao
        for i in range(4):
            for k in (0, 1): put(cached(f"TembokC_{i % 3}", m_wall, 15.5, 22, i % 3), T(s * (96 + 15.5 * i), 262.6, k * 22, 180), z)
        for i in (0, 1): put(cached("TanggaBelakang", m_step, 12, 55, .8, 69 / 55), T(s * (70 + 12 * i), 330.9, 0, 180), z)
        for x in (63.6, 88.6): put(cached("PipiBelakang", lambda mb: (mb.add([(a, y, q) for y, h in ((0, 0), (69, 44)) for a, q in ((-1.1, -1), (1.1, -1), (1.1, h + 1.3), (-1.1, h + 1.3))], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)], "carve"), [(mb.box(0, y, h - 1, 3, 3, 6, "carve", .25), mb.lathe([(1.0, h + 5), (.7, h + 5.5), (1.5, h + 6.4), (1.3, h + 7.6), (.2, h + 8.8)], 12, "carve", Matrix.Translation((0, y, 0)))) for y, h in ((0, 0), (69, 44))])), T(s * x, 330.9, 0, 180), z)
    # jalan ke Desa Shiqiao: lewat celah gunung yang udah ada (Studio x 1960..2060, z 330..370). Kota baru BERHENTI di z = 358
    slab("JalanBelakang", -94, 94, 326, 339, -5, .3, "pave", z); slab("JalanShiqiao", -22, 2, 339, 358, -5, .3, "pave", z); g = T(-10, 349, .3)
    for s in (-1, 1): put(cached("Tiang_17", m_column, 17), g @ T(s * 9.5, 0, 0), z); put(cached("Dougong_1.0", m_dougong, 1.0), g @ T(s * 9.5, 0, 17), z); put(cached("LampuBatu", m_lamppost), T(-10 + s * 15.5, 336.5, .3), z)
    put(cached("Balok_19.0", m_beam, 19.0), g @ T(0, 0, 14.6), z); put(cached("Balok_19.0", m_beam, 19.0), g @ T(0, 0, 10.2), z); put(R_("AtapGapura", 15, 5.2, 5.2, g=11, lift=2, flare=1.4, row=1.35, nd=4), g @ T(0, 0, 19.4), z); sign("shiqiao", "石桥", 6.4, 3, z, g @ T(0, -.6, 11.6)); sign("lanyun_b", "岚云", 6.4, 3, z, g @ T(0, .6, 11.6, 180))
    def col(mb, r0=8.5, tw=0, seed=0):
        n, m = 26, 46; v = []
        for j in range(m + 1):
            t = j / m; zz = P2 - 3 + 330 * t; r = r0 * (1.9 * math.exp(-t * 16) + .72 + .16 * math.sin(t * 13 + seed) + 1.5 * max(0, t - .72) ** 1.3 * 4)
            for i in range(n): a = TAU * i / n + t * tw; q = r * (1 + .28 * fbm(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, zz / 34 + seed)), 3)); v.append((math.cos(a) * q + 3 * math.sin(t * 5 + seed), math.sin(a) * q * .8, zz))
        mb.add(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], "naik"); return dict(angle=180)
    put(cached("AirNaik", col), T(0, YC, 0), z); put(cached("AirNaik2", col, 5.2, 3, 4), T(0, YC, 0), z)
    def rib(mb):
        for k in range(5): P = [(math.cos(t * .28 + k * 1.26) * (17 - t * .10), math.sin(t * .28 + k * 1.26) * (15 - t * .1), P2 + t * 4.4 + k * 7) for t in range(52)]; mb.tube(P, [.05 + 1.05 * math.sin(math.pi * i / 51) for i in range(52)], 6, "naik", flat=.35)
        for i in range(420): t = rnd.random() ** 1.4; a = rnd.uniform(0, TAU); r = 9 + 26 * rnd.random() ** 2 * (1 - t * .5); mb.lathe([(.02, -.9), (.38, 0), (.02, .5)], 5, "fall", T(math.cos(a) * r, math.sin(a) * r, P2 + t * 260, 0, rnd.uniform(.5, 1.7)), cap=False)
    put(cached("PitaAir", rib), T(0, YC, 0), z)


def nature(z="Alam"):
    put(cached("Tanah", ground), None, z)
    ks = [(-262, -250, 74, 330, 1), (-250, -70, 62, 250, 2), (-285, 90, 84, 400, 3), (-262, 262, 70, 300, 4), (262, -285, 70, 280, 5), (276, -110, 84, 390, 6), (258, 70, 60, 240, 2), (290, 230, 84, 360, 1), (-430, -60, 90, 360, 6), (430, 60, 90, 440, 1), (-405, 215, 88, 460, 5), (415, 225, 88, 380, 4)]
    ks += [(92, 352, 36, 232, 3), (-112, 354, 36, 212, 6), (-196, 338, 44, 470, 2)]      # tebing terrain yang UDAH ADA di celah ke Shiqiao, digambar cuma buat konteks
    for x, y, R, H, sd in ks: put(cached(f"Karst_{sd}", karst, sd, 74, 330), T(x, y, -14, sd * 47 + x, (R / 74, R / 74, H / 330)), z)
    rnd = random.Random(12)
    for i in range(70):
        s = rnd.choice((-1, 1)); x, y = s * rnd.uniform(150, 215), rnd.uniform(-388, 250); k = rnd.random()
        if not kosong(x, y, 4): continue
        ISI.append((x, y, 4)); plant("pinus" if k < .5 else "hijau" if k < .85 else "ginkgo", x, y, -2, rnd.uniform(.8, 1.35), rnd.uniform(0, 360))
        if i % 2: put(cached(f"Batu_{i % 3}", boulder, i % 3 + 1), T(x + rnd.uniform(-9, 9), y + rnd.uniform(-9, 9), -1, rnd.uniform(0, 360), rnd.uniform(1, 3.2)), z)
    for x, y, s in POHON:
        disc("PotPohon", 3.3, 0, 1.5, "carve", T(x, y, .3), z, 10, r_in=2.6); disc("TanahPot", 2.6, 0, 1.1, "grass", T(x, y, .3), z, 10); plant("ginkgo", x, y, 1.2, s, x * 9 + y)
    for x, y, s in ((-38, 6, 1.15), (38, 6, 1.1), (-58, 106, 1.05), (58, 106, 1.15), (-112, 6, 1.2), (112, 8, 1.1), (-104, 112, 1.1), (106, 112, 1.2)):
        disc("PotBesar", 5.2, 0, 1.6, "carve", T(x, y, P1), z, 12, r_in=4.3); disc("TanahBesar", 4.3, 0, 1.2, "grass", T(x, y, P1), z, 12); plant("ginkgo", x, y, P1 + 1, s, x + y); plant("semak", x + 3, y - 2, P1 + 1, .7)
    for x, y, s in ((-43, -372, 1.0), (47, -378, 1.1), (-66, -392, 1.2), (70, -402, 1.15), (-52, -424, .9), (-128, -360, 1.3), (120, -366, 1.2)): plant("pinus", x, y, -1, s, y)
    for x, y, s, k in ((112, 296, .95, "pinus"), (-114, 292, 1., "pinus"), (128, 276, .9, "hijau"), (-134, 280, 1., "hijau"), (106, 316, .7, "ginkgo"), (-104, 318, .75, "ginkgo")): plant(k, x, y, -1.5, s, x)
    for i in range(40): s = rnd.choice((-1, 1)); plant("semak", s * rnd.uniform(34, 125), rnd.uniform(-420, -352), -.8, rnd.uniform(.6, 1.2), i * 40)
    for i in range(30): s = rnd.choice((-1, 1)); plant("semak", s * rnd.uniform(50, 130), rnd.uniform(-74, -26), 0, rnd.uniform(.6, 1.1), i * 40) if i % 3 else put(cached(f"Batu_{i % 3}", boulder, i % 3 + 1), T(s * rnd.uniform(104, 130), rnd.uniform(-70, -30), 0, i * 31, rnd.uniform(.6, 1.3)), z)
    disc("PelataranAwal", 34, -1, .35, "pave", T(0, -396, 0), z, 72); disc("LisAwal", 35.6, -1, .7, "carve", T(0, -396, 0), z, 72, r_in=33.8); disc("CincinLantai", 15, .35, .42, "jade", T(0, -396, 0), z, 72, r_in=12.6); slab("JalanMasuk", -12, 12, -366, -330, -1, .32, "pave", z)
    for s in (-1, 1): put(cached("LampuBatu", m_lamppost), T(s * 14.5, -358, -1.15), z); put("LampuBatu", T(s * 24, -376.5, .35), z)


def cliff_temples(z="KuilTebing"):
    """kuil nempel di tebing (Xuankong Si): rumah panggung bertiang kayu panjang."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    for s, y0, z0 in ((-1, -70, 92), (1, -118, 118), (-1, 96, 120)):
        for i, (dy, dz, r) in enumerate(((-26, 0, 7), (0, 12, 9), (26, 26, 7))):
            hit, loc, *_ = sc.ray_cast(dg, Vector((s * 165, y0 + dy, z0 + dz)), Vector((s, 0, 0)), distance=220)
            if not hit: continue
            x = loc.x - s * (r * .55); M = T(x, y0 + dy, z0 + dz, 90 if s < 0 else -90)
            put(cached(f"Panggung_{r}", lambda mb: (mb.box(0, 0, -1, 2 * r + 5, 2 * r + 4, 1, "wood_l", .1), [mb.tube([(a * r, -r, -1), (a * r * .9, r * .4, -24)], .42, 7, "red") for a in (-1, -.33, .33, 1)])), M, z)
            h = frame(M, r, r * .7, 0, 9, 2, 1, z, "CD", "X", "WW", dg=.6); put(R_(f"AtapTebing_{r}", r + 4, r * .7 + 4, 3.8, g=r - 2, lift=1.5, flare=1, row=1.3, orn=.95, nd=4), M @ T(0, 0, h - .3), z)
            U = M @ T(0, 0, h + 3); h = frame(U, r - 1.5, r * .5, 0, 7, 2, 1, z, "XX", "X", "XX", dg=.6); put(R_(f"AtapTebing2_{r}", r + 2.8, r * .5 + 3.8, 6.5, g=r - 3, lift=2, flare=1.3, row=1.3, orn=.95, nd=5), U @ T(0, 0, h - .3), z)
            for k in range(3): put(cached(f"Rel_{(2 * r + 4) / 3:.1f}", m_rail, (2 * r + 4) / 3), M @ T(-(2 * r + 4) / 3 + k * (2 * r + 4) / 3, -r - 1.6, 0), z)


def life(z="Hidup"):
    """pinus di puncak + bibir tebing, burung bangau."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); rnd = random.Random(31)
    for o in [o for o in sc.objects if o.name.startswith("Karst_")]:
        c = o.matrix_world.translation; R = o.scale.x * 74; n = 0
        for _ in range(26):
            a, q = rnd.uniform(0, TAU), R * rnd.uniform(.1, 1.05); hit, loc, nor, _i, ob, _m = sc.ray_cast(dg, Vector((c.x + math.cos(a) * q, c.y + math.sin(a) * q * .85, 620)), Vector((0, 0, -1)))
            if hit and ob.name.startswith("Karst_") and nor.z > .32 and loc.z > 60: plant("pinus", loc.x, loc.y, loc.z - 1, rnd.uniform(.5, .95), rnd.uniform(0, 360)); n += 1
            if n > 8: break
    def crane(mb): mb.tube([(0, -2.2, .1), (0, -1, .15), (0, 0, 0), (0, 1.1, 0), (0, 2.4, -.1)], [.08, .16, .42, .34, .05], 6, "ivory"); [mb.add([(0, -.5, .2), (s * 2.2, -.9, 1.0), (s * 4.6, .1, .7), (s * 2.3, .7, .9), (0, .8, .2)], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], "ivory") for s in (-1, 1)]; [mb.add([(s * 2.6, -.75, 1.0), (s * 4.7, .1, .72), (s * 2.9, .72, .88)], [(0, 1, 2), (2, 1, 0)], "iron") for s in (-1, 1)]
    for x, y, h, r, s in ((-60, -60, 92, 20, 1.5), (-48, -44, 99, 14, 1.4), (-76, -40, 96, 32, 1.5), (-62, -22, 106, 8, 1.3), (70, 60, 120, -30, 1.6), (84, 74, 126, -22, 1.5), (30, 230, 170, 60, 1.8), (14, 242, 178, 70, 1.7)): put(cached("Bangau", crane), T(x, y, h, r + 180, s), z)


def people(z="Orang"):
    rnd = random.Random(21); [cached(f"Orang_{c}", m_person, c) for c in range(4)]; pts = [(rnd.choice((-1, 1)) * rnd.uniform(6, 19), rnd.uniform(-325, -85), .3) for _ in range(34)] + [(rnd.uniform(-40, 40), rnd.uniform(0, 90), P1) for _ in range(16)] + [(rnd.uniform(-34, 34), rnd.uniform(-24, -22), P1) for _ in range(3)] + [(s * 72 + rnd.uniform(-14, 14), 54 + rnd.uniform(-14, 14), P1 + 2.95) for s in (-1, 1) for _ in range(4)] + [(-9, -366, .3), (-7, -363, .3), (8, -352, .3), (5, -330, .3)]
    for i, (x, y, q) in enumerate(pts):
        if not kosong(x, y, 1.6): continue
        ISI.append((x, y, .9)); put(f"Orang_{i % 4}", T(x, y, q, rnd.uniform(0, 360)), z)
    put("Orang_1", T(0, -396, .4, 180), z)


def build(skip=()):
    materials()
    for fn in (street, nature, gate, grand_stairs, plaza, main_hall, great_ring, cliff_temples, life, people):
        if fn.__name__ not in skip: fn()
