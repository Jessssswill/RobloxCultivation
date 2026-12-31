"""blender -b --factory-startup -P cek_plaza.py -- <folder game> [1,2,3,4,5] : cek plaza (plaza.py) dari mesh game yang udah dipasang, di bawah semenit.
1 lantai bolong + undakan ketinggian, 2 lubang ke bawah lantai / belakang tembok, 3 dua permukaan nempel (kedip), 4 muka kebalik yang kelihatan pemain, 5 barang saling nembus + jalan kesempitan. Koordinat = koordinat kota."""
import sys, json, math, random, time, bisect, bpy, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
t0 = time.time(); A_ = sys.argv[sys.argv.index("--") + 1:]; G = A_[0]; MAU = set((A_[1] if len(A_) > 1 else "1,2,3,4,5").split(",")); bpy.ops.wm.read_factory_settings(use_empty=True)
import plaza as pz
with bpy.data.libraries.load(G + "/game.blend") as (a, b): b.meshes = a.meshes
js = json.load(open(G + "/pasang.json")); V, F, N, GR = [], [], [], []; pos = []; XC, YD = pz.XC, pz.YD
for g, M in js["tempat"]:
    M = Matrix(M); p = M.translation
    if p.y < -80 and "Tangga" not in g: continue
    pos.append((g, p.copy(), M.to_scale().x, M.copy()))
    for n, _ in js["mesh"][g]:
        if "daun" in n: continue
        me = bpy.data.meshes[n]; o = len(V); V += [M @ v.co for v in me.vertices]; F += [tuple(i + o for i in q.vertices) for q in me.polygons]; N += [n] * len(me.polygons); GR += [len(pos) - 1] * len(me.polygons)
bv = BVHTree.FromPolygons(V, F); print(f"[{time.time() - t0:.0f}s] {len(F):,} muka"); turun = Vector((0, 0, -1)); rnd = random.Random(4); L1 = lambda p: tuple(round(q, 1) for q in p)
def tinggi(x, y, z=60.):      # permukaan pertama di bawah z
    h = bv.ray_cast(Vector((x, y, z)), turun); return (h[0].z, N[h[2]]) if h[0] is not None else (None, "-")
ax = lambda x, y: (abs(x), y)
def di_balai(x, y, l=0.): return abs(abs(x) - pz.XH) < 17.5 + l and abs(y - YD) < 34 + l
def di_barang(x, y, l=0.): return any((p.x - x) ** 2 + (p.y - y) ** 2 < ((R_[g] * s) + l) ** 2 for g, p, s, _ in pos if g in R_)
R_ = {"Plaza_Tiang_Formasi": 1.5, "Plaza_Lampu": 1.9, "Pot_Ginkgo": 4.6, "Plaza_Prasasti": 2.9, "Plaza_Tungku": 3.7, "Plaza_Genderang": 4.3, "Plaza_Rak": 3.0, "Plaza_Umbul": 1.0, "Plaza_Bangku": 3.1, "Plaza_Taman": 15.5, "Plaza_Dupa": 8.4, "Plaza_Pilar": 4.3, "Tiang_Cincin": 2.6}
# 1. lantai: tiap titik di plaza harus ketemu batu, tingginya cocok sama rancangan
if "1" in MAU:
    bol, ane = [], {}; n = 0
    for i in range(26000):
        x, y = rnd.uniform(-156.6, 156.6), rnd.uniform(-20.4, 127.9); r0 = math.hypot(x, y - YD); r1 = math.hypot(abs(x) - XC, y - YD); z, w = tinggi(x, y, 36. if r0 < 33 or r1 < 33 or di_balai(x, y, 12) else 27.3); n += 1
        if r0 < 7.9: continue      # di dalam perut dupa
        if z is None: z, w = tinggi(x + .004, y + .003, 36.)      # sinar yang pas kena garis sambungan
        if z is None or z < 24.6: bol.append((*L1((x, y)), z and round(z, 2), w))
        elif not (r0 < 32.8 or r1 < 27 or di_balai(x, y, 12) or di_barang(x, y, .3) or abs(x) < 8.2 or abs(abs(x) - 19.6) < 7 and abs(y + 6) < 5) and abs(z - 26) > .06: ane.setdefault(w, []).append((*L1((x, y)), round(z, 2)))
    for s in (-1, 1):      # sela antar batu jembatan tipis banget, jadi disisir rapat
        for x0, y0, y1 in [(s * 28.3, 50.8, 61.2), (s * 30.1, 50.8, 61.2), (s * 32.1, 50.8, 61.2), (s * 3.9, 10.4, 16.6), (s * 5.6, 10.4, 16.6), (s * 7.4, 10.4, 16.6), (s * 5.6, 90.4, 94.6)]:
            for i in range(int((y1 - y0) / .01)):
                y = y0 + .01 * i + .0013; z, w = tinggi(x0, y, 36.); n += 1
                if z is None or z < 24.6: bol.append((x0, round(y, 2), z, w))
    print(f"LANTAI {n} titik, bolong {len(bol)}", bol[:8]); print("  tinggi aneh", {k: (len(v), v[:4]) for k, v in ane.items()})
    # jalur kaki: naik satu langkah nggak boleh lebih dari 1 stud (pemain Roblox naik otomatis sampai ~2)
    J = {"tangga > cincin > altar": [(5e-3, -20), (0, 24)], "altar dari depan": [(0, 24), (0, 47)], "arena timur": [(-34, 56), (-60, 56)], "arena barat": [(-104, 56), (-80, 56)], "formasi": [(36, 56), (71, 56)], "balai kitab": [(-100, 56), (-119, 56)], "balai obat": [(100, 56), (119, 56)], "nyebrang parit": [(20, 56), (36, 56)], "ke balai utama": [(0, 84), (0, 127)], "nyebrang jembatan": [(-14, 13.5), (14, 13.5)], "nyebrang jembatan belakang": [(-14, 93), (14, 93)]}
    for nm, (a, b) in J.items():
        q, st, lob = None, 0, 0; m = int(math.dist(a, b) / .1)
        for i in range(m + 1): z, w = tinggi(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m, 36.); z = -9 if z is None else z; st = max(st, abs(z - q)) if q is not None else 0; q = z; lob = min(lob, z - 26)
        print(f"  jalur {nm}: langkah tertinggi {st:.2f}, titik terendah {lob:+.2f}")
# tempat mata pemain
def mata():
    while True:
        k = rnd.random(); h = rnd.choice((4.8, 4.8, 4.8, 9., 14.)) if k < .9 else 4.8
        if k < .45: x, y = rnd.uniform(-155, 155), rnd.uniform(-20, 127)
        elif k < .60: x, y = rnd.uniform(-22, 22), rnd.uniform(-19, 34)
        elif k < .72: a, r = rnd.uniform(0, 6.283), rnd.uniform(9, 34); x, y = r * math.cos(a), YD + r * math.sin(a)
        elif k < .90: a, r = rnd.uniform(0, 6.283), rnd.uniform(0, 31); x, y = rnd.choice((-1, 1)) * XC + r * math.cos(a), YD + r * math.sin(a)
        else: x, y = rnd.choice((-1, 1)) * rnd.uniform(114.8, 117.8), YD + rnd.uniform(-31, 31)
        if di_barang(x, y, .4) or di_balai(x, y) and abs(x) > 117.9 or abs(y + 6) < 3.6 and 16 < abs(x) < 28.5: continue
        z, w = tinggi(x, y, 33. if h < 14 else 27.3)
        if z is None: continue
        return Vector((x, y, max(z, 25.4) + h))
# 2. sinar dari mata pemain ke titik di bawah lantai: nggak boleh nyampe
if "2" in MAU:
    tb = {}
    for _ in range(60000):
        e = mata(); a = rnd.random()
        c, r = rnd.uniform(0, 6.283), rnd.uniform(0, 23); q = Vector((r * math.cos(c), YD + r * math.sin(c), 0))
        t = Vector((rnd.uniform(-156, 156), rnd.uniform(-20, 127), 23.6)) if a < .4 else Vector((rnd.uniform(-9, 9), rnd.uniform(-20, 127), 23.9)) if a < .6 else q + Vector((rnd.choice((-1, 1)) * XC, 0, 26.4)) if a < .75 else q + Vector((0, 0, 26.3)) if a < .85 else Vector((rnd.choice((-1, 1)) * rnd.uniform(119, 144), YD + rnd.uniform(-29, 29), 28))
        d = t - e; h = bv.ray_cast(e, d.normalized(), d.length - .01)
        if h[0] is None: tb.setdefault("bawah lantai" if t.z < 25 else "dalam panggung", []).append((L1(e), L1(t)))
    print("LUBANG KE DALAM", {k: (len(v), v[:5]) for k, v in tb.items()})
# 3. dua permukaan searah yang jaraknya < .012 stud (di dalam satu balai yang modulnya numpuk nggak dihitung kalau ketutup)
if "3" in MAU:
    A, I = [], []; tot = 0.
    for i, f in enumerate(F):
        if "Lantai_Pasar" in N[i] or "jeram" in N[i] or not N[i].startswith(("Plaza", "Balai")): continue
        p = [V[j] for j in f]; tot += sum(((p[k] - p[0]).cross(p[k + 1] - p[0])).length / 2 for k in range(1, len(p) - 1)); A.append(tot); I.append(i)
    kd = {}; MT = [mata() for _ in range(500)]; lihat = lambda q, m: any((e - q).dot(m) > .05 * (e - q).length and bv.ray_cast(q + m * .02, (e - q).normalized(), (e - q).length - .1)[0] is None for e in MT)      # cuma yang beneran bisa dilihat dari tempat pemain
    for _ in range(110000):
        i = I[min(len(I) - 1, bisect.bisect_left(A, rnd.random() * tot))]; p = [V[j] for j in F[i]]; k = rnd.randrange(1, len(p) - 1); a, b = rnd.random(), rnd.random(); a, b = (a, b) if a + b < 1 else (1 - a, 1 - b); q = p[0] + (p[k] - p[0]) * a + (p[k + 1] - p[0]) * b; m = (p[k] - p[0]).cross(p[k + 1] - p[0])
        if m.length < 1e-7: continue
        m.normalize(); h = bv.ray_cast(q - m * .012, m, .024); c = 0
        while h[0] is not None and c < 4:
            if h[2] != i and h[1].dot(m) > .995 and abs((h[0] - q).dot(m)) < .011:
                if lihat(q, m): kd.setdefault(tuple(sorted((N[i], N[h[2]]))), []).append(L1(q))
                break
            c += 1; h = bv.ray_cast(h[0] + m * .0004, m, .012)
    print("NEMPEL/KEDIP", sum(map(len, kd.values()))); [print("  ", k, len(v), v[:5]) for k, v in sorted(kd.items(), key=lambda z: -len(z[1]))[:14]]
# 4. muka kebalik dari mata pemain
if "4" in MAU:
    bk = {}
    for m in range(90000):
        e = mata(); d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(-.10, .45))).normalized(); h = bv.ray_cast(e, d, 170)
        if h[0] is not None and h[1].dot(d) > .001 and "jeram" not in N[h[2]] and "__air" not in N[h[2]]: bk.setdefault(N[h[2]], []).append((L1(h[0]), L1(e)))
    print("KEBALIK dari mata pemain, 90000 sinar:", sum(map(len, bk.values()))); [print("  ", q, len(v), v[:3]) for q, v in sorted(bk.items(), key=lambda z: -len(z[1]))[:16]]
# 5. barang saling nembus, masuk parit/panggung/pita jalan
if "5" in MAU:
    B = [(g, p, R_[g] * s) for g, p, s, _ in pos if g in R_ and p.z > 20]; tn = [(a[0], b[0], L1(a[1]), round((a[1] - b[1]).xy.length - a[2] - b[2], 1)) for i, a in enumerate(B) for b in B[i + 1:] if (a[1] - b[1]).xy.length < a[2] + b[2] + 1.5]; kl = []
    for g, p, r in B:
        if p.z > 26.5: continue
        r0, r1 = math.hypot(p.x, p.y - YD), math.hypot(abs(p.x) - XC, p.y - YD)
        for apa, c in (("parit bundar", 26 - r < r0 < 32.8 + r and p.z < 26.3), ("parit lurus", abs(p.x) < 8 + r), ("panggung", r1 < 26.6 + r), ("tangga arena", abs(p.y - YD) < 4 + r and abs(abs(p.x) - XC) < 32 + r and p.x < 0), ("balai", di_balai(p.x, p.y, r - .5) and "Taman" not in g), ("kaki cincin", abs(abs(p.x) - 19.6) < 6.9 + r and abs(p.y + 6) < 4.8 + r)):
            if c: kl.append((g, L1(p), apa))
    print("SALING NEMBUS (sela < 1,5)", len(tn), tn[:8], "| masuk struktur", len(kl), kl[:8])
print(f"[{time.time() - t0:.0f}s]")
