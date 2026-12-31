"""Turunin pahatan ke ukuran game + panggang tekstur.
   blender -b -P gamemesh.py -- <masuk.npz> <folder keluar> [segitiga badan] [ukuran tekstur]
Keluar: SpiritWolf.blend (mesh Wolf), SpiritWolf_Color/Normal/Glow.png"""
import bpy, bmesh, sys, os, time, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]
src, out = A[0], A[1]; TRI = int(A[2]) if len(A) > 2 else 8500; RES = int(A[3]) if len(A) > 3 else 1024
os.makedirs(out, exist_ok=True); t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; Z = np.load(src)

def raw(name, v, f, cols=()):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    for n, c in cols:
        a = me.color_attributes.new(n, "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
hi, lo = [], []
for n, tri in (("body", TRI), ("jaw", 420)):
    h = raw("hi_" + n, Z[n + "_v"], Z[n + "_f"]); hi.append(h)
    l = raw(n, Z[n + "_v"], Z[n + "_f"]); bpy.context.view_layer.objects.active = l
    bm = bmesh.new(); bm.from_mesh(l.data)                                     # separuh aja, nanti dicerminin
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4, plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
    bm.to_mesh(l.data); bm.free(); q = np.zeros(len(l.data.vertices) * 3, np.float32); l.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3)
    # kepala dikasih jatah segitiga lebih banyak dari badan
    vg = l.vertex_groups.new(name="keep"); y, z_ = q[:, 1], q[:, 2]
    if n == "body":
        vg.add(np.flatnonzero(~((y < -3.15) & (z_ > 3.2))).tolist(), 1.0, "REPLACE"); vg.add(np.flatnonzero((y < -3.15) & (z_ > 3.2)).tolist(), 0.2, "REPLACE")
    m = l.modifiers.new("d", "DECIMATE"); m.ratio = tri / 2 / len(l.data.polygons); m.use_symmetry = False
    if n == "body": m.vertex_group = "keep"; m.vertex_group_factor = 1.0
    bpy.ops.object.select_all(action="DESELECT"); l.select_set(True); bpy.ops.object.modifier_apply(modifier="d")
    for v in l.data.vertices:
        if v.co.x < 0.012: v.co.x = 0
    l.vertex_groups.clear(); lo.append(l); print(n, len(l.data.polygons), round(time.time() - t0, 1))
part = lo[0].data.attributes.new("jaw", "FLOAT", "POINT"); part = lo[1].data.attributes.new("jaw", "FLOAT", "POINT")
part.data.foreach_set("value", np.ones(len(lo[1].data.vertices), np.float32))
bpy.ops.object.select_all(action="DESELECT")
for l in lo: l.select_set(True)
bpy.context.view_layer.objects.active = lo[0]; bpy.ops.object.join(); W = lo[0]; W.name = W.data.name = "Wolf"
# potongan tekstur: tumbuh dari muka terbesar selama arahnya mirip, potongan kecil digabung ke tetangganya
bm = bmesh.new(); bm.from_mesh(W.data); bm.faces.ensure_lookup_table()
fs = bm.faces; ch = [-1] * len(fs); nc = 0
for sd in sorted(range(len(fs)), key=lambda i: -fs[i].calc_area()):
    if ch[sd] >= 0: continue
    ch[sd] = nc; avg = fs[sd].normal * fs[sd].calc_area(); q = [sd]
    while q:
        i = q.pop(0)
        for e in fs[i].edges:
            for h in e.link_faces:
                if ch[h.index] < 0 and h.normal.dot(avg.normalized()) > 0.50 and h.normal.dot(fs[i].normal) > -0.2:
                    ch[h.index] = nc; avg += h.normal * h.calc_area(); q.append(h.index)
    nc += 1
for lim in (2, 4, 7):
    while True:
        size = np.bincount(ch, minlength=nc); done = True
        for c in np.flatnonzero((size > 0) & (size < lim)):
            nb = {}
            mem = [i for i in np.flatnonzero(np.array(ch) == c)]
            for i in mem:
                for e in fs[i].edges:
                    for h in e.link_faces:
                        if ch[h.index] != c: nb[ch[h.index]] = nb.get(ch[h.index], 0) + e.calc_length() * (1.2 + fs[i].normal.dot(h.normal))
            if nb:
                t = max(nb, key=nb.get)
                for i in mem: ch[i] = t
                done = False
        if done: break
area = np.array([f.calc_area() for f in fs])
nrm = np.array([f.normal[:] for f in fs]); adj = [[h.index for e in f.edges for h in e.link_faces if h.index != f.index] for f in fs]
eds = [[f.index for f in e.link_faces] for e in bm.edges]; bm.free(); ch = np.array(ch); med = W.data
def unwrap():
    """Buka semua potongan, balikin kerapatan tekstur tiap segitiga (1 = rata-rata)."""
    med.edges.foreach_set("use_seam", [bool(len(k) != 2 or ch[k[0]] != ch[k[1]]) for k in eds])
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="MINIMUM_STRETCH", fill_holes=True, no_flip=True, iterations=25, margin=0.001); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    u = np.zeros(len(med.loops) * 2, np.float32); med.uv_layers[0].data.foreach_get("uv", u); t = u.reshape(-1, 3, 2); d = t[:, 1:] - t[:, :1]
    r = np.sqrt(np.abs(d[:, 0, 0] * d[:, 1, 1] - d[:, 0, 1] * d[:, 1, 0]) / 2 / (area + 1e-9)); o = np.argsort(r); c = np.cumsum(area[o])
    k = r[o][np.searchsorted(c, c[-1] / 2)]; return r / k, k, u.reshape(-1, 3, 2)
last = 9
for it in range(7):
    r, dens, uvt = unwrap(); bad = (r < 0.55) | (r > 2.2); print("putaran", it, "potongan", len(np.unique(ch)), "gepeng", round(float(area[bad].sum() / area.sum()) * 100, 1), "% luas")
    now = area[bad].sum() / area.sum()
    if now < 0.004 or it == 6 or now > last * 0.9: break
    last = now
    left = set(np.flatnonzero(bad))                                             # yang gepeng jadi potongan sendiri
    while left:
        sd = max(left, key=lambda i: area[i]); left.discard(sd); nc = ch.max() + 1; ch[sd] = nc; avg = nrm[sd] * area[sd]; q = [sd]
        while q:
            i = q.pop(0)
            for h in adj[i]:
                if h in left and nrm[h] @ avg / (np.linalg.norm(avg) + 1e-9) > 0.6: left.discard(h); ch[h] = nc; avg = avg + nrm[h] * area[h]; q.append(h)
# potongan yang nggak ketemu bukaannya: diproyeksi lurus dari arah rata-ratanya (semua mukanya searah, jadi nggak banyak gepeng)
for c in np.unique(ch[bad]):
    k = np.flatnonzero(ch == c)
    if area[k][bad[k]].sum() < 0.3 * area[k].sum(): continue
    n = (nrm[k] * area[k, None]).sum(0); n /= np.linalg.norm(n) + 1e-9; a = np.cross([0, 0, 1] if abs(n[2]) < 0.9 else [0, 1, 0], n); a /= np.linalg.norm(a); b = np.cross(n, a)
    p3 = np.array([[med.vertices[j].co[:] for j in med.polygons[i].vertices] for i in k]); uvt[k] = np.stack([p3 @ a, p3 @ b], -1) * dens
med.uv_layers[0].data.foreach_set("uv", uvt.astype(np.float32).ravel())
# muka dapat tekstur 1,7 kali lebih rapat
me = W.data; uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); f = lv.reshape(-1, 3)
par = np.arange(len(uv))
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
seen = {}
for i in range(len(uv)):
    k = (lv[i], round(float(uv[i, 0]), 5), round(float(uv[i, 1]), 5)); j = seen.setdefault(k, i)
    if j != i: par[find(i)] = find(j)
for t in range(len(f)): par[find(3 * t + 1)] = find(3 * t); par[find(3 * t + 2)] = find(3 * t)
isl = np.array([find(i) for i in range(len(uv))])
from mathutils.kdtree import KDTree
hv, ha = Z["body_v"][::3], Z["body_ao"][::3]; kd = KDTree(len(hv))
for i, p in enumerate(hv.tolist()): kd.insert(p, i)
kd.balance(); vis = np.array([ha[kd.find(p)[1]] for p in co.tolist()])
for r in np.unique(isl):
    k = isl == r
    if vis[lv[k]].mean() < 0.22 and co[lv[k]].mean(0)[1] > -3.2: uv[k] = (uv[k] - uv[k].mean(0)) * 0.55 + uv[k].mean(0)
for r in np.unique(isl):
    k = isl == r; c = co[lv[k]].mean(0)
    if c[1] < -3.1 and c[2] > 3.1: uv[k] = (uv[k] - uv[k].mean(0)) * 1.7 + uv[k].mean(0)
me.uv_layers[0].data.foreach_set("uv", uv.ravel())
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.pack_islands(margin=0.0016, margin_method="FRACTION", shape_method="CONCAVE", rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
me.uv_layers[0].data.foreach_get("uv", uv_ := np.zeros(len(uv) * 2, np.float32)); t = uv_.reshape(-1, 3, 2); d = t[:, 1:] - t[:, :1]
ua = np.abs(d[:, 0, 0] * d[:, 1, 1] - d[:, 0, 1] * d[:, 1, 0]); T3 = co[f]; wa = np.linalg.norm(np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]), axis=1)
q = np.sqrt(ua / (wa + 1e-9)) * RES; big = wa > np.percentile(wa, 30)
print("uv kerapatan piksel per stud p2/p10/p50/p98:", np.percentile(q[big], (2, 10, 50, 98)).round(1), "luas", round(float(ua.sum() / 2), 2), "batas", uv_.min().round(3), uv_.max().round(3))
print("uv", len(np.unique(isl)), "pulau", round(time.time() - t0, 1))

mir = W.modifiers.new("mir", "MIRROR"); mir.use_axis = (True, False, False); mir.use_clip = True; mir.merge_threshold = 0.002; mir.offset_u = 1.0   # digeser keluar biar nggak ikut kepanggang
sc.render.engine = "CYCLES"
try:   # QI_CPU=1 kalau GPU lagi dipakai kerjaan lain
    if os.environ.get("QI_CPU"): raise RuntimeError("diminta")
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e: print("cpu", e)
tgt = bpy.data.materials.new("Wolf"); tgt.use_nodes = True; W.data.materials.clear(); W.data.materials.append(tgt)
node = tgt.node_tree.nodes.new("ShaderNodeTexImage"); tgt.node_tree.nodes.active = node
img = {}
bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = 0.05; bk.max_ray_distance = 0.12; bk.margin = 8
bpy.ops.object.select_all(action="DESELECT")
for h in hi: h.select_set(True)
W.select_set(True); bpy.context.view_layer.objects.active = W
for k, ty, spp in (("Normal", "NORMAL", 4),):
    im = bpy.data.images.new("SpiritWolf_" + k, RES, RES, alpha=False, float_buffer=False); im.colorspace_settings.name = "Non-Color" if k == "Normal" else "sRGB"
    node.image = im; sc.cycles.samples = spp; bpy.ops.object.bake(type=ty)
    im.filepath_raw = os.path.join(out, im.name + ".png"); im.file_format = "PNG"; im.save(); img[k] = im
    print("bake", k, round(time.time() - t0, 1))
# warna nggak ditembak pakai sinar (helai yang numpuk bikin bercak), tapi dicari titik pahatan terdekat: tekstur.py
for h in hi: bpy.data.objects.remove(h)
bk.use_selected_to_active = False; bk.margin = 0; sc.cycles.samples = 1
nt = tgt.node_tree; geo = nt.nodes.new("ShaderNodeNewGeometry"); em = nt.nodes.new("ShaderNodeEmission"); mo = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
nt.links.new(em.outputs[0], mo.inputs[0])
for k, sock in (("pos", "Position"), ("nor", "Normal")):
    im = bpy.data.images.new(k, RES, RES, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = (99, 99, 99, 1)
    va = nt.nodes.new("ShaderNodeVectorMath"); va.operation = "ADD"; va.inputs[1].default_value = (50, 50, 50)
    nt.links.new(geo.outputs[sock], va.inputs[0]); nt.links.new(va.outputs[0], em.inputs[0]); bk.use_clear = True
    node.image = im; bpy.ops.object.bake(type="EMIT")
    px = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(px); np.save(os.path.join(out, k + ".npy"), px.reshape(RES, RES, 4)[..., :3] - 50); bpy.data.images.remove(im)
nt.nodes.remove(em)
b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 0.8
for k in ("Color", "Glow"):
    im = bpy.data.images.new("SpiritWolf_" + k, 8, 8); im.source = "FILE"; im.filepath = os.path.join(out, "SpiritWolf_" + k + ".png"); im.colorspace_settings.name = "sRGB" if k == "Color" else "Non-Color"; img[k] = im
def tex(k): n = nt.nodes.new("ShaderNodeTexImage"); n.image = img[k]; return n
node.image = img["Color"]; nt.links.new(node.outputs[0], b.inputs["Base Color"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("Normal").outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
nt.links.new(node.outputs[0], b.inputs["Emission Color"]); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 1.1
nt.links.new(tex("Glow").outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs["Emission Strength"])
nt.links.new(b.outputs[0], mo.inputs[0])
mir.offset_u = 0.0; bpy.ops.object.modifier_apply(modifier="mir")
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "SpiritWolf.blend"), compress=True)
v = np.array([q.co[:] for q in W.data.vertices]); f = np.array([p.vertices[:] for p in W.data.polygons]); assert (v[f[:, 0]] * np.cross(v[f[:, 1]], v[f[:, 2]])).sum() > 0, "mesh kebalik luar-dalam"
print("selesai", len(W.data.polygons), "segitiga", round(time.time() - t0, 1))
