"""Pasang gigi, mata, tulang, dan bobot ke versi game, terus ekspor FBX.
   blender -b <folder>/SpiritWolf.blend -P rangka.py -- <pahatan.npz> <folder>
Keluar: SpiritWolf_rig.blend + SpiritWolf.fbx (mesh Wolf bertulang, EyeL, EyeR). Di file ini depan = +y, kanan = +x, biar di Roblox depannya -z.
Bobot dihitung dari posisi, bukan otomatis: helai bulu ikut pangkalnya, jadi gumpalannya tetap utuh pas badannya nekuk."""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index("--") + 1:]; Z = np.load(A[0]); D = A[1]
W = bpy.data.objects["Wolf"]; sc = bpy.context.scene
st = lambda a, b, q: (lambda k: k * k * (3 - 2 * k))(np.clip((q - a) / (b - a), 0, 1))

# sendi, satuan pahatan: x positif = sisi kiri serigala, depan = -y
F, H = {}, {}
for s, i in ((1, 1), (-1, 2)): F[i] = [(0.62 * s, -1.66, 2.75), (0.70 * s, -1.38, 2.10), (0.66 * s, -1.74, 0.96), (0.66 * s, -1.81, 0.41), (0.66 * s, -2.15, 0.10)]
for s, i in ((1, 3), (-1, 4)): H[i] = [(0.62 * s, 1.45, 2.75), (0.70 * s, 1.08, 2.02), (0.68 * s, 2.10, 1.24), (0.66 * s, 1.87, 0.40), (0.66 * s, 1.52, 0.10)]
BONES = [("Root", None, (0, 0, 0), (0, 0.4, 0)), ("Body", "Root", (0, 0, 2.75), (0, 0.6, 2.75)), ("Chest", "Body", (0, -0.55, 3.10), (0, -1.6, 3.20)), ("Hips", "Body", (0, 0.75, 3.20), (0, 1.9, 3.25)),
         ("Neck", "Chest", (0, -2.30, 3.50), (0, -3.10, 3.75)), ("Jaw", "Neck", (0, -3.25, 3.42), (0, -4.0, 3.36)), ("EarL", "Neck", (0.36, -2.96, 4.16), (0.63, -2.93, 4.90)), ("EarR", "Neck", (-0.36, -2.96, 4.16), (-0.63, -2.93, 4.90)),
         ("Mane", "Chest", (0, -1.70, 3.75), (0, -0.9, 4.05)), ("Ruff", "Neck", (0, -2.60, 4.05), (0, -1.9, 4.40)),
         ("Tail1", "Hips", (0, 2.15, 3.38), (0, 3.30, 2.86)), ("Tail2", "Tail1", (0, 3.30, 2.86), (0, 4.20, 2.76)), ("Tail3", "Tail2", (0, 4.20, 2.76), (0, 5.05, 3.10))]
for i, c in [*F.items(), *H.items()]:
    for k, n in enumerate(("Hip", "Knee", "Hock", "Paw")): BONES.append((n + str(i), ("Chest" if i < 3 else "Hips") if k == 0 else ("Hip", "Knee", "Hock")[k - 1] + str(i), c[k], c[k + 1]))
names = [b[0] for b in BONES]; ix = {n: i for i, n in enumerate(names)}

# ---------------------------------------------------------------- gigi (nempel ke tekstur) + mata
guv = json.load(open(os.path.join(D, "gigi.json")))["gigi"]
def spike(a, b, r, seg=5):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0.3, 0.9, 0.2))).normalized(); t = d.cross(s)
    ring = lambda c, k: [c + (s * math.cos(i / seg * math.tau) + t * math.sin(i / seg * math.tau)) * k for i in range(seg)]
    v = ring(a, r) + ring(a.lerp(b, 0.55), r * 0.62) + [b]; f = []
    for i in range(seg): j = (i + 1) % seg; f += [(i, j, seg + j), (i, seg + j, seg + i), (seg + i, seg + j, 2 * seg)]
    return v, f
L = lambda y: 3.445 + (y + 4.25) * -0.10; U = lambda y: L(y) + 0.055 * math.exp(-((y + 3.98) / 0.17) ** 2)
kit = []                                                                       # (titik, muka, di rahang?)
for s in (-1, 1):
    kit += [(*spike((0.155 * s, -4.16, U(-4.16) + 0.04), (0.165 * s, -4.20, L(-4.2) - 0.26), 0.052, 6), 0), (*spike((0.125 * s, -4.07, L(-4.07) - 0.05), (0.14 * s, -4.09, L(-4.07) + 0.19), 0.044, 6), 1)]
    for i, h in enumerate((0.10, 0.13, 0.09)):
        y = -3.95 + i * 0.15; w = 0.205 + i * 0.022
        kit += [(*spike((w * s, y, U(y) + 0.03), (w * s, y - 0.02, U(y) - h), 0.042), 0), (*spike(((w - 0.045) * s, y + 0.08, L(y) - 0.04), ((w - 0.045) * s, y + 0.06, L(y) + 0.08), 0.038), 1)]
    for i in range(2): kit.append((*spike(((0.035 + 0.055 * i) * s, -4.31 + 0.02 * i, L(-4.3) + 0.03), ((0.035 + 0.055 * i) * s, -4.32 + 0.02 * i, L(-4.3) - 0.075), 0.026), 0))
tv, tf, tj = [], [], []
for v, f, j in kit: b = len(tv); tv += v; tf += [tuple(b + k for k in t) for t in f]; tj += [j] * len(v)
me = bpy.data.meshes.new("gigi"); me.from_pydata(tv, [], tf); me.uv_layers.new(name=W.data.uv_layers[0].name)
for l in me.uv_layers[0].data: l.uv = guv
me.attributes.new("jaw", "FLOAT", "POINT").data.foreach_set("value", np.array(tj, np.float32)); me.attributes.new("gigi", "FLOAT", "POINT").data.foreach_set("value", np.ones(len(tv), np.float32))
me.materials.append(W.data.materials[0]); G = bpy.data.objects.new("gigi", me); sc.collection.objects.link(G)
W.data.attributes.new("gigi", "FLOAT", "POINT")
bpy.ops.object.select_all(action="DESELECT"); G.select_set(True); W.select_set(True); bpy.context.view_layer.objects.active = W; bpy.ops.object.join()
eyes = []
for s, n in ((1, "EyeL"), (-1, "EyeR")):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, location=(0.275 * s, -3.70, 3.875)); e = bpy.context.object; e.name = e.data.name = n
    e.scale = (0.150, 0.085, 0.062); e.rotation_euler = (0, math.radians(-28) * s, math.radians(42) * s); bpy.ops.object.transform_apply(location=False); eyes.append(e)
    m = bpy.data.materials.new("Eye"); e.data.materials.append(m); bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- bobot
me = W.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
jaw = np.empty(n, np.float32); me.attributes["jaw"].data.foreach_get("value", jaw); gig = np.empty(n, np.float32); me.attributes["gigi"].data.foreach_get("value", gig)
V = Z["body_v"]; keep = np.flatnonzero(V[:, 0] > -0.01)[::2]; kd = KDTree(len(keep))
for k, i in enumerate(keep.tolist()): kd.insert(V[i].tolist(), i)
kd.balance(); p = co.copy(); p[:, 0] = np.abs(p[:, 0])
near = np.array([[j for _, j, _ in kd.find_n(q, 5)] for q in p.tolist()])
I = Z["body_i"].astype(int)[near]; idb = np.array([np.bincount(r).argmax() for r in I]); idb[(jaw > 0.5) | (gig > 0.5)] = 0
T = np.where(I == idb[:, None], Z["body_t"][near], 0).sum(1) / np.maximum((I == idb[:, None]).sum(1), 1)
tab = Z["body_tab"]; on = idb > 0; root = np.where(on[:, None], tab[idb, 1:4], p); root[:, 0] = np.abs(root[:, 0])
tail = (root[:, 1] > 2.05) & ((root[:, 2] > 2.85) | (root[:, 1] > 2.75)) & ~((root[:, 0] > 0.36) & (root[:, 1] < 2.6))
mid = np.where((on & ~tail)[:, None], root * 0.6 + p * 0.4, p)                    # helai: kebanyakan ikut pangkal
Wt = np.zeros((n, len(names))); x, y, z = mid.T
s = ((y + 1.65) * -0.949 + (z - 3.40) * 0.316); neck = st(0.42, 1.25, s)
chest, hips = 1 - st(-1.35, -0.05, y), st(0.15, 1.45, y)
rx, ry, rz = np.where(on[:, None] & ~tail[:, None], root, p).T; px, py, pz = p.T
fur = on & (root[:, 1] < -0.95) & (root[:, 2] > 2.40)                               # surai dan dada nggak boleh ketarik kaki
fl = (1 - st(2.10, 2.90, rz)) * (1 - st(-0.95, -0.55, ry)) * np.where(rz > 1.85, st(0.12, 0.45, rx), 1) * ~fur
hl = (1 - st(2.25, 3.15, rz)) * st(0.50, 1.10, ry + 0.35 * (2.4 - rz)) * np.where(rz > 1.85, st(0.05, 0.32, rx), 1) * ~tail
leg = np.maximum(fl, hl); trunk = 1 - leg
Wt[:, ix["Neck"]] = trunk * neck; Wt[:, ix["Chest"]] = trunk * (1 - neck) * chest; Wt[:, ix["Hips"]] = trunk * (1 - neck) * hips; Wt[:, ix["Body"]] = trunk * (1 - neck) * np.clip(1 - chest - hips, 0, 1)
t1, t2, t3 = st(2.05, 2.65, py) * np.maximum(st(2.70, 2.95, pz), st(2.50, 2.80, py)) * tail, st(2.95, 3.65, py) * tail, st(3.85, 4.55, py) * tail
Wt *= (1 - t1)[:, None]; Wt[:, ix["Tail1"]] = t1 * (1 - t2); Wt[:, ix["Tail2"]] = t1 * t2 * (1 - t3); Wt[:, ix["Tail3"]] = t1 * t2 * t3
left = co[:, 0] >= 0
kn, hk, pw = 1 - st(1.88, 2.34, rz), 1 - st(0.80, 1.14, pz), 1 - st(0.30, 0.50, pz)
bk, bh = st(-0.20, 0.30, (ry - 1.08) * 0.222 - (rz - 2.02) * 0.975), st(-0.13, 0.17, (ry - 2.10) * 0.32 - (rz - 1.24) * 0.948)
bk = np.maximum(bk, bh)
for wl, a, b, c, (l, r) in ((fl, kn, hk, pw, (1, 2)), (hl, bk, bh, pw, (3, 4))):
    own = wl if wl is fl else np.where(fl > hl, 0, hl); own = np.where(fl > hl, fl, 0) if wl is fl else own
    for i, side in ((l, left), (r, ~left)):
        for nm, w in (("Hip", 1 - a), ("Knee", a * (1 - b)), ("Hock", a * b * (1 - c)), ("Paw", a * b * c)): Wt[:, ix[nm + str(i)]] = own * side * w
mane = on * st(3.35, 3.85, root[:, 2]) * st(-3.05, -2.75, root[:, 1]) * (1 - st(-0.95, -0.55, root[:, 1])) * st(0.05, 0.75, T) * 0.9
Wt *= (1 - mane)[:, None]; Wt[:, ix["Mane"]] = mane * (1 - neck); Wt[:, ix["Ruff"]] = mane * neck
e0, e1 = np.array((0.36, -2.96, 4.16)), np.array((0.63, -2.93, 4.90)); ax = (e1 - e0) / np.linalg.norm(e1 - e0); q = p - e0; h = q @ ax; off = np.linalg.norm(q - h[:, None] * ax, axis=1)
ear = st(-0.02, 0.22, h) * (off < 0.42) * (py < -2.62) * (~on | (np.linalg.norm(root - e0 - ((root - e0) @ ax)[:, None] * ax, axis=1) < 0.36) & (root[:, 1] < -2.75) & (root[:, 0] > 0.17))
Wt *= (1 - ear)[:, None]; Wt[:, ix["EarL"]] = ear * left; Wt[:, ix["EarR"]] = ear * ~left
k = jaw > 0.5; Wt[k] = 0; Wt[k, ix["Jaw"]] = 1; k = (gig > 0.5) & ~k; Wt[k] = 0; Wt[k, ix["Neck"]] = 1
o = np.argsort(-Wt, axis=1); np.put_along_axis(Wt, o[:, 4:], 0, 1); Wt[Wt < 0.02] = 0; Wt /= Wt.sum(1, keepdims=True); assert np.isfinite(Wt).all()

# ---------------------------------------------------------------- balik badan biar depan = +y, terus pasang tulang
R = Matrix.Rotation(math.pi, 4, "Z"); me.transform(R)
for e in eyes: e.data.transform(R); e.location = R @ e.location
ad = bpy.data.armatures.new("Rig"); ar = bpy.data.objects.new("Rig", ad); sc.collection.objects.link(ar)
bpy.context.view_layer.objects.active = ar; bpy.ops.object.mode_set(mode="EDIT")
for nm, pa, a, b in BONES:
    e = ad.edit_bones.new(nm); e.head, e.tail = R @ Vector(a), R @ Vector(b); e.roll = 0; e.use_connect = False
    if pa: e.parent = ad.edit_bones[pa]
bpy.ops.object.mode_set(mode="OBJECT"); W.vertex_groups.clear()
for i, nm in enumerate(names):
    g = W.vertex_groups.new(name=nm); w = np.round(Wt[:, i], 3)
    for v in np.unique(w[w > 0]): g.add(np.flatnonzero(w == v).tolist(), float(v), "REPLACE")
W.parent = ar; m = W.modifiers.new("Rig", "ARMATURE"); m.object = ar
for a in ("jaw", "gigi"): me.attributes.remove(me.attributes[a])
print("titik", n, "segitiga", len(me.polygons), "tulang", len(names), "paling banyak pengaruh", int((Wt > 0).sum(1).max()))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "SpiritWolf_rig.blend"), compress=True)
W.data.materials[0].name = "Wolf"
for o in sc.objects: o.select_set(o in [W, ar] + eyes)
bpy.ops.export_scene.fbx(filepath=os.path.join(D, "SpiritWolf.fbx"), use_selection=True, object_types={"ARMATURE", "MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                         add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False, mesh_smooth_type="FACE", path_mode="STRIP", embed_textures=False)
print("fbx", os.path.getsize(os.path.join(D, "SpiritWolf.fbx")) // 1024, "KB")
