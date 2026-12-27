"""blender -b --factory-startup -P qa.py : cek bug di desain. Barang nembus, melayang, dan jalur utama yang nggak bisa dilewatin."""
import sys, os, time; t0 = time.time(); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from city import *
build(); print(f"[bangun {time.time() - t0:.0f}s]"); sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ray = lambda o, d, L=200: sc.ray_cast(dg, Vector(o), Vector(d), distance=L)
def bb(o, k=.9): q = [o.matrix_world @ Vector(c) for c in o.bound_box]; a = Vector(map(min, *q)); b = Vector(map(max, *q)); c = (a + b) / 2; return c + (a - c) * k, c + (b - c) * k
kecil = ("Orang", "LampuBatu", "Lapak", "Guci", "Peti", "Keranjang", "Batang_ginkgo", "Umbul", "Dupa", "PotBesar", "PotPohon"); padat = kecil + ("Tangga", "Tiang", "Isi_", "Pagar", "Tembok", "Alas", "Cincin1", "Pipi", "Fondasi", "PotPohon", "PotBesar", "Balok")
O = [(o, *bb(o)) for o in sc.objects if o.name.startswith(padat)]; tabrak = {}
for o, a, b in O:
    if not o.name.startswith(kecil): continue
    if o.name.startswith("Batang"): c = o.matrix_world.translation; a, b = c + Vector((-1.2, -1.2, 2)), c + Vector((1.2, 1.2, 9))
    for p, c, d in O:
        if p is o or p.name.startswith(("Pot", "Fondasi")) and o.name.startswith(("Batang", "Umbul", "Guci", "Peti", "Keranjang")): continue
        if o.name.startswith("Pot") and p.name.startswith(("Batang", "Pot", "Fondasi", "Umbul", "Guci", "Peti", "Keranjang")): continue
        if p.name.startswith("Batang"): e = p.matrix_world.translation; c, d = e + Vector((-1.2, -1.2, 2)), e + Vector((1.2, 1.2, 9))
        if p.name.startswith("Umbul"): e = p.matrix_world.translation; c, d = e - Vector((.5, .5, 0)), e + Vector((.5, .5, 12))
        if all(a[i] < d[i] and b[i] > c[i] for i in range(3)): k = tuple(sorted((o.name.split(".")[0], p.name.split(".")[0]))); tabrak.setdefault(k, []).append(tuple(round(v) for v in o.matrix_world.translation))
print(f"[{time.time() - t0:.0f}s]", end=" "); print("NEMBUS", sum(map(len, tabrak.values()))); [print("  ", k, len(v), v[:3]) for k, v in sorted(tabrak.items(), key=lambda x: -len(x[1]))[:25]]
lay = []; K = [o for o, *_ in O if o.name.startswith(kecil[:6])]
def turun(o, z): h, l, *_ = ray((*o.matrix_world.translation.xy, z), (0, 0, -1), 30); return o.matrix_world.translation.z - l.z if h else 99
def sembunyi(L, v): [setattr(o, "hide_viewport", v) for o in L]; dg.update()
sembunyi(K, True); C = [(o, turun(o, o.matrix_world.translation.z + 1.2)) for o in K]; sembunyi(K, False)      # sekali sembunyi buat semua, dulu satu-satu (1 menit lebih)
for o, g in C:
    if abs(g) > .35: sembunyi([o], True); g = turun(o, o.matrix_world.translation.z + 1.2); sembunyi([o], False)      # mungkin numpuk di atas barang lain
    if abs(g) > .35: lay.append((round(g, 2), o.name, *[round(v) for v in o.matrix_world.translation]))
print(f"[{time.time() - t0:.0f}s]", end=" "); print("MELAYANG/AMBLAS", len(lay), lay[:12])
for o in sc.objects:
    if o.name.startswith("Orang"): o.hide_viewport = True
dg.update()
from mathutils.bvhtree import BVHTree      # sc.ray_cast nyisir semua objek tiap tembakan (2 menit); satu BVH lantai = hitungan detik
V, F = [], []
for o in sc.objects:
    if o.type != "MESH" or o.name.startswith(("Daun", "Orang", "Lamp", "Atap", "Dougong", "Karst", "Teritis", "Tali", "Umbul")): continue
    a, b = bb(o, 1.)
    if a[0] > 92 or b[0] < -92 or b[1] < -402 or a[1] > 360: continue
    n = len(V); mw = o.matrix_world; V.extend(mw @ v.co for v in o.data.vertices); F.extend([n + i for i in p.vertices] for p in o.data.polygons)
bv = BVHTree.FromPolygons(V, F); print(f"[{time.time() - t0:.0f}s] BVH {len(F):,} muka")
def ray2(o, d, L): l, n, i, t = bv.ray_cast(Vector(o), Vector(d), L); return l is not None, l
for lane in (-12, 12, -15, 15):
    prev = .4; bad = []; y = -396.
    while y < 160:
        h, l = ray2((lane, y, prev + 5.5), (0, 0, -1), 12)
        if not h: bad.append((round(y), "nggak ada lantai"))
        else:
            if l.z - prev > 2.2: bad.append((round(y), f"naik {l.z - prev:.1f}"))
            u, m = ray2((lane, y, l.z + .3), (0, 0, 1), 7)
            if u and m.z - l.z < 6.6: bad.append((round(y), f"plafon {m.z - l.z:.1f}"))
            prev = l.z
        y += 1
    print("JALUR x =", lane, "akhir di tinggi", round(prev, 1), "masalah", len(bad), bad[:14])

# batas wilayah: utara = Desa Shiqiao (punya temen, mulai z 361), selatan = hutan (z -432)
lewat = {}
for o in sc.objects:
    if o.type != "MESH" or o.name.startswith(("Tanah", "Karst", "Awan", "Bangau")): continue
    a, b = bb(o, 1.)
    if a[2] > 40 and o.name.startswith(("Daun", "Batang")): continue      # pinus di atas tebing yang udah ada
    if b[1] > 358.6 or a[1] < -450: lewat.setdefault(o.name.split(".")[0], []).append((round(a[1]), round(b[1])))
print("LEWAT BATAS", sum(map(len, lewat.values()))); [print("  ", k, len(v), v[:3]) for k, v in lewat.items()]
cel = {}      # celah sempit: lantai turun lebih dari 0.8 terus naik lagi dalam 4 stud (kaki nyangkut, kelihatan garis hitam)
for lane, y, akhir, prev in [(x, -340. if abs(x) < 19 else -88., 160, .4) for x in (-40, -32, -24, -18, -12, -9, 9, 12, 18, 24, 32, 40)] + [(x, 246., 338, 44.) for x in (-82, -76, -70, 70, 76, 82)] + [(-10, 327., 357.5, .3), (-15, 327., 357.5, .3)]:
    H = []
    while y < akhir: h, l = ray2((lane, y, prev + 5.5), (0, 0, -1), 14); prev = l.z if h else prev; H.append((y, l.z if h else -99)); y += .5
    for i in range(8, len(H) - 8):
        q = H[i][1]
        if q < max(v for _, v in H[i - 8:i]) - .8 and q < min(max(v for _, v in H[i - 8:i]), max(v for _, v in H[i + 1:i + 9])) - .8: cel.setdefault(lane, []).append((H[i][0], round(q, 1)))
print(f"[{time.time() - t0:.0f}s]", end=" "); print("CELAH", sum(map(len, cel.values()))); 
for k, v in cel.items():
    G = [[v[0], v[0]]]
    for a, b in zip(v, v[1:]): G[-1].__setitem__(1, b) if b[0] - a[0] < 1.1 else G.append([b, b])
    print("  x =", k, [f"y {a[0]:.0f}..{b[0]:.0f} z {a[1]}" for a, b in G])
