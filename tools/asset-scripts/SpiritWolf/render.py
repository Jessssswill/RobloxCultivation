"""blender -b -P render.py -- <masuk.npz> <keluar_dasar> [view,view..] [sampel]"""
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]
src, out = A[0], A[1]
views = A[2].split(",") if len(A) > 2 else ["tiga", "samping", "depan"]
spp = int(A[3]) if len(A) > 3 else 40
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
Z = np.load(src)

def mat(name, col=None, rough=0.75, emit=None, power=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough
    if col is None:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
        g = nt.nodes.new("ShaderNodeVertexColor"); g.layer_name = "Glow"
        nt.links.new(a.outputs["Color"], b.inputs["Emission Color"])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 1.1
        nt.links.new(g.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs["Emission Strength"])
    else:
        b.inputs["Base Color"].default_value = (*col, 1)
        if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = power
    return m

def obj(name, v, f, m, c=None, g=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    n = f.shape[1]
    me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel().astype(np.int32))
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, n, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.full(len(f), smooth))
    for nm, val in (("Col", c), ("Glow", None if g is None else np.repeat(g[:, None], 3, 1))):
        if val is not None:
            a = me.color_attributes.new(nm, "FLOAT_COLOR", "POINT")
            a.data.foreach_set("color", np.concatenate([val, np.ones((len(val), 1), np.float32)], 1).astype(np.float32).ravel())
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.materials.append(m)
    return o

fur = mat("fur")
wolf = [obj("Body", Z["body_v"], Z["body_f"], fur, Z["body_c"], Z["body_g"])]
jaw = obj("Jaw", Z["jaw_v"], Z["jaw_f"], fur, Z["jaw_c"], Z["jaw_g"])
hinge = Vector((0, -3.25, 3.42)); ang = math.radians(11)
JM = Matrix.Translation(hinge) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Translation(-hinge)
jaw.matrix_world = JM

def spike(a, b, r, m, name, M=None, seg=8):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); s = d.cross(Vector((0.3, 0.9, 0.2))).normalized(); t = d.cross(s)
    v = [a + (s * math.cos(i / seg * 6.2832) + t * math.sin(i / seg * 6.2832)) * r for i in range(seg)] + [a.lerp(b, 0.55) + (s * math.cos(i / seg * 6.2832) + t * math.sin(i / seg * 6.2832)) * r * 0.62 for i in range(seg)] + [b]
    f = []
    for i in range(seg):
        j = (i + 1) % seg
        f += [(i, j, seg + j), (i, seg + j, seg + i), (seg + i, seg + j, 2 * seg)]
    o = obj(name, np.array(v), np.array(f), m)
    if M: o.matrix_world = M
    return o
bone = mat("bone", (0.82, 0.80, 0.72), 0.35)
L = lambda y: 3.445 + (y + 4.25) * -0.10                      # garis mulut, sama kayak sculpt.py
U = lambda y: L(y) + 0.055 * math.exp(-((y + 3.98) / 0.17) ** 2)
for s in (-1, 1):
    spike((0.155 * s, -4.16, U(-4.16) + 0.04), (0.165 * s, -4.20, L(-4.2) - 0.26), 0.052, bone, "Fang")
    spike((0.125 * s, -4.07, L(-4.07) - 0.05), (0.14 * s, -4.09, L(-4.07) + 0.19), 0.044, bone, "Fang", JM)
    for i, h in enumerate((0.10, 0.13, 0.09)):
        y = -3.95 + i * 0.15; w = 0.205 + i * 0.022
        spike((w * s, y, U(y) + 0.03), (w * s, y - 0.02, U(y) - h), 0.042, bone, "Tooth")
        spike(((w - 0.045) * s, y + 0.08, L(y) - 0.04), ((w - 0.045) * s, y + 0.06, L(y) + 0.08), 0.038, bone, "Tooth", JM)
    for i in range(2): spike(((0.035 + 0.055 * i) * s, -4.31 + 0.02 * i, L(-4.3) + 0.03), ((0.035 + 0.055 * i) * s, -4.32 + 0.02 * i, L(-4.3) - 0.075), 0.026, bone, "Tooth")
eye = mat("eye", (0.1, 0.7, 0.9), 0.3, (0.16, 0.80, 1.0), 4)
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=(0.275 * s, -3.70, 3.875))
    e = bpy.context.object; e.scale = (0.150, 0.085, 0.062); e.rotation_euler = (math.radians(0), math.radians(-28) * s, math.radians(42) * s)
    e.data.materials.append(eye)

# ------------------------------------------------------------------ panggung
g = mat("ground", (0.035, 0.06, 0.04), 0.9)
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(g)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.045, 0.07, 0.09, 1)
def area(loc, at, size, power, col):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = power, size, col
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
area((-7, -7, 9), (0, -1, 2.5), 5, 1500, (1, 0.96, 0.9))
area((8, 4, 7), (0, 0, 3), 4, 1100, (0.55, 0.8, 1))
area((5, -9, 3), (0, -2, 3), 6, 260, (0.7, 0.85, 1))
CAM = {
    "tiga": ((-7.2, -9.6, 4.6), (0, -0.55, 2.65), 48, (1400, 1000)),
    "samping": ((-15, 0.0, 3.4), (0, 0.05, 2.65), 48, (1500, 800)),
    "depan": ((-1.2, -13, 3.6), (0, 0, 2.7), 60, (800, 900)),
    "muka": ((-3.6, -7.6, 4.5), (0, -3.2, 3.75), 66, (1200, 950)),
    "belakang": ((7.5, 9.5, 5.6), (0, 0.3, 2.6), 48, (1400, 1000)),
    "main": ((3.5, -15.5, 8.5), (0, 0, 2.2), 42, (1200, 800)),
}
sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e: print("cpu", e)
sc.cycles.samples = spp; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
for n in views:
    loc, at, lens, res = CAM[n]
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = f"{out}_{n}.png"
    bpy.ops.render.render(write_still=True)
