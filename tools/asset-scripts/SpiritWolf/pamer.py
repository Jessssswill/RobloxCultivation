"""Render versi game: blender -b <folder>/SpiritWolf.blend -P pamer.py -- <keluar_dasar> [view,..] [sampel]"""
import bpy, sys, math, os, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; out = A[0]; views = A[1].split(","); spp = int(A[2]) if len(A) > 2 else 40
HERE = os.path.dirname(os.path.abspath(__file__)); sc = bpy.context.scene; W = bpy.data.objects["Wolf"]
hinge = Vector((0, -3.25, 3.42)); JM = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(11), 4, "X") @ Matrix.Translation(-hinge)
ja = W.data.attributes["jaw"].data
for i, v in enumerate(W.data.vertices):
    if ja[i].value > 0.5: v.co = JM @ v.co
W.data.update()
src = open(os.path.join(HERE, "render.py"), encoding="utf-8").read()
def flat(name, col, rough=0.6, emit=None, power=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = power
    return m
def obj(name, v, f, m, **k):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(int(j) for j in t) for t in f]); me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
mat = lambda n, c=None, r=0.75, e=None, p=0: flat(n, c, r, e, p)
exec(src[src.index("def spike("):src.index("# ------------------------------------------------------------------ panggung")])   # gigi + mata, sama persis
kit = [o for o in sc.objects if o is not W]
for o in kit: o.parent = W

def box(c, s, m, name="b"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; o.data.materials.append(m); o.name = name; return o
hx = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
fur, dark, neon = flat("of", hx("cddaeb"), .5), flat("od", hx("aab9d2"), .5), flat("on", hx("6ee6ff"), .5, hx("6ee6ff"), 2.2)
def old(x, y):
    P = [((2.4, 2.2, 5), (0, 0, 0), fur), ((1.9, 1.7, 2.2), (0, .83, -3.16), fur), ((.35, .25, .1), (-.53, 1.08, -4.26), neon), ((.35, .25, .1), (.53, 1.08, -4.26), neon),
         ((.5, .5, 2.6), (0, .11, 3.68), fur), ((.3, .9, .6), (-.57, 1.93, -2.83), dark), ((.3, .9, .6), (.57, 1.93, -2.83), dark), ((2.64, 1.1, 1.75), (0, .88, -1.25), neon),
         ((2, 1.5, 1.5), (0, -.5, -1.75), dark), ((1.04, .5, 1.15), (0, .63, -4.45), dark), ((.42, .26, .2), (0, .78, -5.05), flat("n", (.02, .02, .03))), ((.84, .24, 1.2), (0, .24, -4.3), dark)]
    for sx in (-1, 1): P += [((.78, 1.35, .95), (.86 * sx, -1.05, -1.75), fur), ((.56, 1.05, .58), (.86 * sx, -2.1, -1.75), dark), ((.7, .3, .98), (.86 * sx, -2.6, -1.91), dark),
                             ((.86, 1.5, 1.35), (.86 * sx, -1.05, 1.8), fur), ((.56, 1.05, .58), (.86 * sx, -2.1, 1.8), dark), ((.7, .3, .98), (.86 * sx, -2.6, 1.64), dark)]
    for s, p, m in P: box((x + p[0], y + p[2], p[1] + 2.75), (s[0], s[2], s[1]), m, "old")
def man(x, y, yaw=0):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(yaw, 4, "Z"); c, s_, h = flat("mc", (.012, .012, .016)), flat("ms", (.55, .38, .28)), flat("mh", (.75, .75, .8))
    for s, p, m in [((2, 1, 2), (0, 0, 3), c), ((1.2, 1.2, 1.2), (0, 0, 4.6), s_), ((1.35, 1.35, .7), (0, .08, 5), h)] + [((.95, .95, 2), (sx * a, 0, z), c) for sx in (-1, 1) for a, z in ((1.5, 3), (.5, 1))]:
        o = box((0, 0, 0), (1, 1, 1), m, "man"); o.matrix_world = M @ Matrix.Translation(p) @ Matrix.Diagonal((*s, 1))

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bpy.ops.mesh.primitive_plane_add(size=120); gnd = bpy.context.object
L = []
def area(loc, at, size, power, col):
    l = bpy.data.lights.new("a", "AREA"); l.energy, l.size, l.color = power, size, col; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); L.append(o)
def studio():
    bg.inputs[0].default_value = (0.045, 0.07, 0.09, 1); gnd.data.materials.clear(); gnd.data.materials.append(flat("g", (0.035, 0.06, 0.04), .9))
    area((-7, -7, 9), (0, -1, 2.5), 5, 1500, (1, .96, .9)); area((8, 4, 7), (0, 0, 3), 4, 1100, (.55, .8, 1)); area((5, -9, 3), (0, -2, 3), 6, 260, (.7, .85, 1))
def night():
    """Kira-kira kayak hutan di game: gelap kehijauan, cahaya bulan dari atas."""
    bg.inputs[0].default_value = (0.010, 0.022, 0.026, 1); gnd.data.materials.clear(); gnd.data.materials.append(flat("g", (0.018, 0.045, 0.014), .95))
    area((-10, 6, 16), (0, 0, 0), 7, 3400, (.72, .86, 1)); area((8, -12, 8), (0, 0, 2), 9, 700, (.8, .9, 1))
CAM = {"tiga": ((-7.2, -9.6, 4.6), (0, -.35, 2.65), 48, (1400, 1000)), "samping": ((-15, 0, 3.4), (0, .15, 2.65), 48, (1500, 800)), "depan": ((-1.2, -13, 3.6), (0, 0, 2.7), 60, (800, 900)),
       "muka": ((-3.6, -7.6, 4.5), (0, -3.2, 3.75), 66, (1200, 950)), "belakang": ((7.5, 9.5, 5.6), (0, .3, 2.6), 48, (1400, 1000)),
       "banding": ((-9, -21, 6.8), (1.3, 0, 2.2), 46, (1700, 760)), "kawanan": ((-1.2, -21, 9.2), (0, 0, 2.2), 40, (1600, 900))}
sc.render.engine = "CYCLES"
try:   # QI_CPU=1 kalau GPU lagi dipakai kerjaan lain
    if os.environ.get("QI_CPU"): raise RuntimeError("diminta")
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"
except Exception as e: print("cpu", e)
sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
def clone(M):
    for o in [W] + kit:
        c = o.copy(); c.parent = None; sc.collection.objects.link(c); c.matrix_world = M @ o.matrix_world
def shot(n):
    loc, at, lens, res = CAM[n]; cam.location = loc; cam.data.lens = lens; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f"{out}_{n}.png"; bpy.ops.render.render(write_still=True)
bpy.context.view_layer.update()
for n in views:
    if n == "banding":
        old(7.4, 1.5); man(-4.2, -3.0, math.radians(-20)); shot(n)
        for o in [o for o in sc.objects if o.name.startswith(("old", "man"))]: bpy.data.objects.remove(o)
    elif n == "kawanan":
        for o in L: bpy.data.objects.remove(o)
        L.clear(); night(); man(0, -8.5, math.pi)
        clone(Matrix.Translation((-7.5, 2.5, 0)) @ Matrix.Rotation(math.radians(42), 4, "Z")); clone(Matrix.Translation((7.2, 1.0, 0)) @ Matrix.Rotation(math.radians(-52), 4, "Z")); clone(Matrix.Translation((3.2, 10, 0)) @ Matrix.Rotation(math.radians(-100), 4, "Z"))
        shot(n)
    else:
        if not L: studio()
        shot(n)
