"""blender -b --factory-startup -P cek_pelataran.py -- <folder game> : cek pelataran + gerbang dari mesh game yang udah dipasang (sekitar setengah menit).
1 lantai bolong, 2 dua permukaan nempel (kedip), 3 muka kebalik yang kelihatan dari mata pemain, 4 barang saling nembus."""
import sys, json, math, random, time, bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
t0 = time.time(); G = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(G + "/game.blend") as (a, b): b.meshes = a.meshes
js = json.load(open(G + "/pasang.json")); V, F, N = [], [], []; pos = []
for g, M in js["tempat"]:
    M = Matrix(M); p = M.translation
    if p.y > -325 and g not in ("Lantai_Pasar", "Air_Kanal", "Papan_Nama"): continue
    pos.append((g, p.copy(), M.to_scale().x))
    for n, _ in js["mesh"][g]:
        if "daun" in n: continue
        me = bpy.data.meshes[n]; o = len(V); V += [M @ v.co for v in me.vertices]; F += [tuple(i + o for i in q.vertices) for q in me.polygons]; N += [n] * len(me.polygons)
bv = BVHTree.FromPolygons(V, F); print(f"[{time.time() - t0:.0f}s] {len(F):,} muka"); C0 = -396.; turun = Vector((0, 0, -1)); bol, kedip, naik = [], {}, []
def injak(x, y): r = math.hypot(x, y); return r < 25.9 or abs(x) < 9.3 and -35.9 < y < 46 or abs(x) < 9.6 and 46 <= y < 70 and not (abs(x) < 4.3 and y > 58.7)
n = 0; rnd = random.Random(2)
for i in range(-52, 53):
    for j in range(-74, 141):
        x, y = i / 2 + rnd.uniform(-.2, .2), j / 2 + rnd.uniform(-.2, .2)
        if not injak(x, y): continue
        n += 1; h = bv.ray_cast(Vector((x, y + C0, 4.)), turun)
        if h[0] is None or h[0].z < .2: bol.append((round(x, 1), round(y, 1), h[0] and round(h[0].z, 2)))
        elif h[0].z < 1.: 
            k = bv.ray_cast(h[0] - Vector((0, 0, .0005)), turun, .03)
            if k[0] is not None and k[1].z > .5: q = (N[h[2]], N[k[2]]); kedip.setdefault(q, []).append((round(x, 1), round(y, 1), round(h[0].z - k[0].z, 4)))
print(f"LANTAI {n} titik, bolong {len(bol)}", bol[:8]); print("NEMPEL", {q: (len(v), v[:3]) for q, v in kedip.items()})
tb_ = []; dl = lambda x, y: math.hypot(x, y) < 35.2 or abs(x) < 9.4 and -36.9 < y < 46      # sinar dari luar dan dalam nggak boleh nyampe tanah di bawah lantai/kolam
for _ in range(60000):
    a, r = rnd.uniform(0, math.tau), rnd.uniform(0, 62); e = Vector((r * math.cos(a), C0 + r * math.sin(a), rnd.uniform(1.5, 14)))
    if e.y > -352: continue
    a, r = rnd.uniform(0, math.tau), 36 * math.sqrt(rnd.random()); t = Vector((r * math.cos(a), r * math.sin(a), -1.))
    if rnd.random() < .35: t = Vector((rnd.uniform(-9.3, 9.3), rnd.uniform(-36.8, -33), -1.))
    if not dl(t.x, t.y): continue
    t.y += C0; d = t - e; h = bv.ray_cast(e, d.normalized(), d.length - .02)
    if h[0] is None: tb_.append((round(t.x, 1), round(t.y - C0, 1)))
print(f"TEMBUS KE BAWAH LANTAI {len(tb_)}", tb_[:8])
bk = {}; m = 0
while m < 60000:
    a = rnd.uniform(0, math.tau); r = 25 * math.sqrt(rnd.random()); e = Vector((r * math.cos(a), C0 + r * math.sin(a), rnd.choice((4.8, 9., 16., 30.)))); 
    if m % 3 == 0: e = Vector((rnd.uniform(-9, 9), C0 + rnd.uniform(-36, 60), rnd.choice((3., 4.8, 8.))))
    if any((e - p).xy.length < (3. if g == "LampuBatu" else 2.6) and e.z < 11 for g, p, s in pos if g in ("LampuBatu", "Kepala_Kanal", "Tiang_Cincin")): continue      # mata di dalam batu/lampu: bukan tempat pemain
    d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(-.25, .5))).normalized(); m += 1; h = bv.ray_cast(e, d)
    if h[0] is not None and h[1].dot(d) > .001 and "air" not in N[h[2]]: bk.setdefault(N[h[2]], []).append(tuple(round(q, 1) for q in h[0]))
print(f"KEBALIK dari mata pemain, {m} sinar:", sum(map(len, bk.values()))); [print("  ", q, len(v), v[:4]) for q, v in sorted(bk.items(), key=lambda z: -len(z[1]))[:12]]
R = {"Tiang_Cincin": 2.6, "LampuBatu": 1.9, "Pinus_A": 2.2, "Pinus_B": 2.2, "Semak": 1.6}; B = [(g, p, R[g] * s) for g, p, s in pos if g in R]; tb = [(a[0], b[0], tuple(round(q) for q in a[1])) for i, a in enumerate(B) for b in B[i + 1:] if a[0] != "Semak" and (a[1] - b[1]).xy.length < a[2] + b[2]]
bt = [(g, tuple(round(q) for q in p)) for g, p, r in B if g != "Tiang_Cincin" and p.z < 0 and math.hypot(p.x, p.y - C0) < 35.8 + r]; print("SALING NEMBUS", len(tb), tb[:6], "| masuk kolam", len(bt), bt[:6]); print(f"[{time.time() - t0:.0f}s]")
