"""blender -b --factory-startup -P cek_tangga.py -- <folder game> : cek tangga besar + tembok teras dari mesh game yang udah dipasang (di bawah semenit).
1 lantai bolong, 2 lubang ke bagian dalam, 3 dua permukaan nempel (kedip), 4 muka kebalik yang kelihatan pemain, 5 barang saling nembus. Koordinat laporan: y dari kaki tangga."""
import sys, json, math, random, time, bpy, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
t0 = time.time(); G = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.read_factory_settings(use_empty=True)
import tangga; garis = tangga.garis
with bpy.data.libraries.load(G + "/game.blend") as (a, b): b.meshes = a.meshes
js = json.load(open(G + "/pasang.json")); V, F, N = [], [], []; pos = []; K = Matrix.Translation((0, 71, 0))
for g, M in js["tempat"]:
    M = K @ Matrix(M); p = M.translation
    if p.y < -9 and g not in ("Lantai_Pasar", "Air_Kanal"): continue
    pos.append((g, p.copy(), M.to_scale().x))
    for n, _ in js["mesh"][g]:
        if "daun" in n: continue
        me = bpy.data.meshes[n]; o = len(V); V += [M @ v.co for v in me.vertices]; F += [tuple(i + o for i in q.vertices) for q in me.polygons]; N += [n] * len(me.polygons)
o = len(V); V += [Vector(v) for v in ((-158, 50.5, 26), (158, 50.5, 26), (158, 130, 26), (-158, 130, 26))]; F.append((o, o + 1, o + 2, o + 3)); N.append("PLAZA")      # lantai plaza rev 0, cuma pengganti
bv = BVHTree.FromPolygons(V, F); print(f"[{time.time() - t0:.0f}s] {len(F):,} muka"); turun = Vector((0, 0, -1)); rnd = random.Random(4); L1 = lambda p: tuple(round(q, 1) for q in p)
# 1. lantai: tangga, bordes, bibir plaza, ambang
bol = []; n = 0
for i in range(9000):
    x, y = rnd.choice((-1, 1)) * rnd.uniform(8.1, 43.9), rnd.uniform(-2.9, 50.4); n += 1; h = bv.ray_cast(Vector((x, y, 40)), turun); z = .3 if y < 0 else garis(y); w = N[h[2]] if h[0] else "-"
    if h[0] is None or (h[0].z < z - .95 and "Lampu" not in w): bol.append((*L1((x, y)), h[0] and round(h[0].z, 2), w))
print(f"LANTAI {n} titik, bolong {len(bol)}", bol[:6])
# tempat mata pemain
def mata():
    k = rnd.random()
    if k < .35: x, y = rnd.uniform(-130, 130), rnd.uniform(-45, -5); return Vector((x, y, rnd.choice((4.8, 4.8, 9., 14.))))
    if k < .75: x, y = rnd.choice((-1, 1)) * rnd.uniform(8.6, 43.4), rnd.uniform(-3, 50); return Vector((x, y, (0 if y < 0 else garis(y)) + rnd.choice((4.8, 4.8, 9., 14.))))
    if k < .88: return Vector((rnd.choice((-1, 1)) * rnd.uniform(47, 156), rnd.uniform(-3, 40), rnd.choice((4., 8., 14.))))
    return Vector((rnd.uniform(-150, 150), rnd.uniform(49.4, 75), 26 + rnd.choice((4.8, 9., 14.))))
def dalam_benda(e): return any((e - p).xy.length < r and p.z - 1 < e.z < p.z + t for g, p, s in pos for r, t in [{"LampuBatu": (3., 11), "Tiang_Cincin": (3., 20), "Pinus_A": (2.4, 30), "Pinus_B": (2.4, 30)}.get(g, (0, 0))])
# 2. sinar dari mata pemain ke tanah di BAWAH tangga / di BELAKANG tembok: nggak boleh nyampe
tb = {}
for _ in range(70000):
    e = mata()
    if dalam_benda(e): continue
    t = Vector((rnd.uniform(-44.5, 44.5), rnd.uniform(.6, 47.5), -1.2)) if rnd.random() < .6 else Vector((rnd.choice((-1, 1)) * rnd.uniform(45, 157), rnd.uniform(47.6, 50), rnd.uniform(-1, 25.5))); d = t - e; h = bv.ray_cast(e, d.normalized(), d.length - .01)
    if h[0] is None: tb.setdefault(("bawah tangga" if abs(t.x) < 44.6 else "belakang tembok"), []).append((L1(e), L1(t)))
print("LUBANG KE DALAM", {k: (len(v), v[:3]) for k, v in tb.items()})
# 3. dua permukaan searah yang jaraknya < .012 stud
A = [];  tot = 0.
for i, f in enumerate(F):
    if "Lantai_Pasar" in N[i] or "jeram" in N[i]: A.append(tot); continue
    p = [V[j] for j in f]; tot += sum(((p[k] - p[0]).cross(p[k + 1] - p[0])).length / 2 for k in range(1, len(p) - 1)); A.append(tot)
import bisect; kd = {}
for _ in range(90000):
    i = bisect.bisect_left(A, rnd.random() * tot); p = [V[j] for j in F[i]]; k = rnd.randrange(1, len(p) - 1); a, b = rnd.random(), rnd.random(); a, b = (a, b) if a + b < 1 else (1 - a, 1 - b); q = p[0] + (p[k] - p[0]) * a + (p[k + 1] - p[0]) * b; m = (p[k] - p[0]).cross(p[k + 1] - p[0])
    if m.length < 1e-7: continue
    m.normalize(); h = bv.ray_cast(q - m * .012, m, .024); c = 0
    while h[0] is not None and c < 4:
        if h[2] != i and h[1].dot(m) > .995 and abs((h[0] - q).dot(m)) < .011: kd.setdefault(tuple(sorted((N[i], N[h[2]]))), []).append(L1(q)); break
        c += 1; h = bv.ray_cast(h[0] + m * .0004, m, .012)
print("NEMPEL/KEDIP", sum(map(len, kd.values()))); [print("  ", k, len(v), v[:4]) for k, v in sorted(kd.items(), key=lambda z: -len(z[1]))[:14]]
# 4. muka kebalik dari mata pemain
bk = {}; m = 0
while m < 90000:
    e = mata()
    if dalam_benda(e): continue
    d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(-.15, .5))).normalized(); m += 1; h = bv.ray_cast(e, d)
    if h[0] is not None and h[1].dot(d) > .001 and "jeram" not in N[h[2]] and "__air" not in N[h[2]]: bk.setdefault(N[h[2]], []).append(L1(h[0]))
print(f"KEBALIK dari mata pemain, {m} sinar:", sum(map(len, bk.values()))); [print("  ", q, len(v), v[:4]) for q, v in sorted(bk.items(), key=lambda z: -len(z[1]))[:14]]
# 5. barang saling nembus
R = {"Tiang_Cincin": 2.6, "LampuBatu": 1.9, "Pinus_A": 2.2, "Pinus_B": 2.2, "Semak": 1.5}; B = [(g, p, R[g] * s) for g, p, s in pos if g in R]; tn = [(a[0], b[0], L1(a[1])) for i, a in enumerate(B) for b in B[i + 1:] if a[0] != b[0] or a[0] != "Semak" if (a[1] - b[1]).xy.length < a[2] + b[2] and abs(a[1].z - b[1].z) < 5]
kl = [(g, L1(p)) for g, p, r in B if p.z < 5 and (math.hypot(abs(p.x) - tangga.XA, p.y - tangga.YK) < tangga.RK + r * .8 or p.y > 46 - r or abs(p.x) < 46.2 + r and p.y > 0)]; print("SALING NEMBUS", len(tn), tn[:6], "| masuk kolam/tembok/tangga", len(kl), kl[:6]); print(f"[{time.time() - t0:.0f}s]")
