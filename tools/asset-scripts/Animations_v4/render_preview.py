# Render SwordCombo preview on a wooden-mannequin R15 stand-in with Blender (Cycles CPU).
# usage: bpyenv/bin/python render_preview.py <v3.lua> <v4.lua> <outdir> [frames_limit]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy, bmesh
import sim

v3p, v4p, outdir = sys.argv[1:4]
limit = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 9
os.makedirs(outdir, exist_ok=True)

c3, l3 = sim.load(v3p); sim.prep(c3, False)
c4, l4 = sim.load(v4p); sim.prep(c4, True)
CLIPSETS = {}
RUNS = [("v3", sim.simulate(c3, l3, False, False), False),
        ("v4", sim.simulate(c4, l4, True, False), False),
        ("v4walk", sim.simulate(c4, l4, True, True), True)]
if os.environ.get("STYLES"):
    import moves
    C, S = moves.build(v4p)
    RUNS = []
    for st in os.environ["STYLES"].split(","):
        walk = st.endswith("+walk")
        nm = st.replace("+walk", "")
        clips = [dict(c, keys=[dict({"_arr": [k["t"], k["p"]]}, **{f: k[f] for f in ("snap", "bd", "ease") if f in k}) for k in c["keys"]])
                 for c in moves.style_clips(C, S, nm)]
        sim.prep(clips, True)
        fr_ = sim.simulate(clips, l4, True, walk)
        CLIPSETS[id(fr_)] = clips
        RUNS.append((st.replace("+", "_"), fr_, walk))

# ---------- scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 8
scene.cycles.max_bounces = 3
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 2
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.denoising_prefilter = "FAST"
scene.render.use_persistent_data = True
scene.cycles.use_adaptive_sampling = False
scene.render.threads_mode = "FIXED"; scene.render.threads = 4
scene.render.resolution_x, scene.render.resolution_y = 440, 520
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
try:
    scene.render.compositor_device = "CPU"
except Exception:
    pass

world = bpy.data.worlds.new("W"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.20, 0.23, 0.30, 1); bg.inputs[1].default_value = 0.9

P = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=float)  # Roblox (x,y,z) -> Blender (x,-z,y)

def mat(name, color, rough=0.5, emit=None, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    return m

M_SKIN = mat("skin", (0.78, 0.58, 0.40), 0.45)
M_ROBE = mat("robe", (0.10, 0.16, 0.34), 0.7)
M_PANTS = mat("pants", (0.06, 0.06, 0.07), 0.8)
M_BELT = mat("belt", (0.65, 0.12, 0.10), 0.6)
M_BLADE = mat("blade", (0.80, 0.86, 0.95), 0.18, metal=1.0)
M_GOLD = mat("gold", (0.85, 0.62, 0.20), 0.3, metal=1.0)
M_GRIP = mat("grip", (0.18, 0.06, 0.05), 0.7)

def ellipsoid(name, center, radii, material, parent_list):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * radii[0] + center[0]
        v.co.y = v.co.y * radii[1] + center[1]
        v.co.z = v.co.z * radii[2] + center[2]
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(material)
    return me

def box(name, lo, hi, material):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        for i in range(3):
            v.co[i] = lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i])
    bm.to_mesh(me); bm.free()
    me.materials.append(material)
    return me

def blade_mesh(name):
    # flat double-edged jian blade along local -Y (Roblox), ridge in the middle, pointed tip
    me = bpy.data.meshes.new(name)
    y0, y1, tip = -0.55, -4.6, -5.05
    w, t = 0.13, 0.035
    verts = [(-w, y0, 0), (0, y0, t), (w, y0, 0), (0, y0, -t),
             (-w * 0.85, y1, 0), (0, y1, t * 0.8), (w * 0.85, y1, 0), (0, y1, -t * 0.8), (0, tip, 0)]
    faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8), (0, 3, 2, 1)]
    me.from_pydata(verts, [], faces); me.update()
    me.materials.append(M_BLADE)
    return me

# body parts: (joint key, [(mesh builder args)])
PARTS = {
    "LT": [("pelvis", (0, 0.05, 0), (0.62, 0.34, 0.38), M_PANTS), ("belt", (0, 0.36, 0), (0.6, 0.14, 0.37), M_BELT)],
    "UT": [("abdomen", (0, 0.2, 0), (0.56, 0.36, 0.35), M_ROBE), ("chest", (0, 0.72, 0), (0.8, 0.56, 0.42), M_ROBE)],
    "H": [("neck", (0, 0.1, 0), (0.17, 0.22, 0.17), M_SKIN), ("head", (0, 0.62, 0), (0.42, 0.52, 0.45), M_SKIN),
          ("hair", (0, 0.86, 0.1), (0.44, 0.36, 0.44), M_PANTS)],
    "RUA": [("rsh", (0, 0, 0), (0.27, 0.27, 0.27), M_ROBE), ("rua", (0, -0.55, 0), (0.23, 0.6, 0.23), M_ROBE)],
    "RLA": [("rel", (0, 0, 0), (0.19, 0.19, 0.19), M_ROBE), ("rla", (0, -0.5, 0), (0.2, 0.55, 0.2), M_ROBE)],
    "RH": [("rh", (0, -0.2, 0), (0.15, 0.24, 0.19), M_SKIN)],
    "LUA": [("lsh", (0, 0, 0), (0.27, 0.27, 0.27), M_ROBE), ("lua", (0, -0.55, 0), (0.23, 0.6, 0.23), M_ROBE)],
    "LLA": [("lel", (0, 0, 0), (0.19, 0.19, 0.19), M_ROBE), ("lla", (0, -0.5, 0), (0.2, 0.55, 0.2), M_ROBE)],
    "LH": [("lh", (0, -0.2, 0), (0.15, 0.24, 0.19), M_SKIN)],
    "RUL": [("rul", (0, -0.58, 0), (0.29, 0.66, 0.29), M_PANTS)],
    "RLL": [("rkn", (0, 0, 0), (0.22, 0.22, 0.22), M_PANTS), ("rll", (0, -0.58, 0), (0.23, 0.62, 0.23), M_PANTS)],
    "RF": [("rf", (0, -0.14, -0.16), (0.18, 0.13, 0.38), M_PANTS)],
    "LUL": [("lul", (0, -0.58, 0), (0.29, 0.66, 0.29), M_PANTS)],
    "LLL": [("lkn", (0, 0, 0), (0.22, 0.22, 0.22), M_PANTS), ("lll", (0, -0.58, 0), (0.23, 0.62, 0.23), M_PANTS)],
    "LF": [("lf", (0, -0.14, -0.16), (0.18, 0.13, 0.38), M_PANTS)],
}

objs = {}
for key, items in PARTS.items():
    for (nm, c, r, m) in items:
        o = bpy.data.objects.new(nm, ellipsoid(nm, c, r, m, None))
        scene.collection.objects.link(o)
        objs.setdefault(key, []).append(o)
SWORD = []
for nm, me in [("blade", blade_mesh("blade")), ("guard", box("guard", (-0.32, -0.6, -0.12), (0.32, -0.48, 0.12), M_GOLD)),
               ("hilt", box("hilt", (-0.07, -0.48, -0.07), (0.07, 0.42, 0.07), M_GRIP)),
               ("pommel", box("pommel", (-0.1, 0.42, -0.1), (0.1, 0.56, 0.1), M_GOLD))]:
    o = bpy.data.objects.new(nm, me); scene.collection.objects.link(o); SWORD.append(o)

# ground with a scrolling checker
gm = bpy.data.materials.new("ground"); gm.use_nodes = True
nt = gm.node_tree; bsdf = nt.nodes["Principled BSDF"]
chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 1.0
chk.inputs["Color1"].default_value = (0.32, 0.34, 0.33, 1); chk.inputs["Color2"].default_value = (0.25, 0.27, 0.26, 1)
mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
mp.inputs["Scale"].default_value = (0.25, 0.25, 0.25)
nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.9
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); ground = bpy.context.active_object; ground.data.materials.append(gm)

# trail material: emission with alpha from vertex colour
tm = bpy.data.materials.new("trail"); tm.use_nodes = True
tn = tm.node_tree; tn.nodes.clear()
outn = tn.nodes.new("ShaderNodeOutputMaterial"); em = tn.nodes.new("ShaderNodeEmission"); tr = tn.nodes.new("ShaderNodeBsdfTransparent")
mix = tn.nodes.new("ShaderNodeMixShader"); att = tn.nodes.new("ShaderNodeAttribute"); att.attribute_name = "age"
em.inputs["Color"].default_value = (0.45, 0.8, 1.0, 1); em.inputs["Strength"].default_value = 2.2
tn.links.new(att.outputs["Fac"], mix.inputs["Fac"]); tn.links.new(tr.outputs[0], mix.inputs[1]); tn.links.new(em.outputs[0], mix.inputs[2])
tn.links.new(mix.outputs[0], outn.inputs["Surface"])
trail_me = bpy.data.meshes.new("trail"); trail = bpy.data.objects.new("trail", trail_me); scene.collection.objects.link(trail)

sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.angle = math.radians(6)
so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(50), math.radians(10), math.radians(35)); scene.collection.objects.link(so)
fill = bpy.data.lights.new("fill", "AREA"); fill.energy = 600; fill.size = 10
fo = bpy.data.objects.new("fill", fill); fo.location = (-8, 8, 7); scene.collection.objects.link(fo)
fo.rotation_euler = (math.radians(55), 0, math.radians(-135))

cam = bpy.data.cameras.new("cam"); cam.lens = 24
co = bpy.data.objects.new("cam", cam); scene.collection.objects.link(co); scene.camera = co
CAMK = float(os.environ.get("CAMK", "1"))
_lookat = np.array([0, 0.4, 3.9])
co.location = tuple(_lookat + (np.array([8.0, 11.0, 4.6]) - _lookat) * CAMK)
look = _lookat - np.array(co.location)
import mathutils
co.rotation_euler = mathutils.Vector(look).to_track_quat("-Z", "Y").to_euler()

def to_b(M):
    return mathutils.Matrix((P @ M).tolist())

def pt(M, v):
    return (P @ M @ np.array([*v, 1.0]))[:3]

def fk(tr, grip):
    W = {}
    W["LT"] = sim.T(0, 2.8, 0) @ tr["LT"]
    W["UT"] = W["LT"] @ sim.T(0, 0.4, 0) @ tr["UT"]
    W["H"] = W["UT"] @ sim.T(0, 1.2, 0) @ tr["H"]
    for s, sx in (("R", 1), ("L", -1)):
        W[s + "UA"] = W["UT"] @ sim.T(sx * 0.95, 1.0, 0) @ tr[s + "UA"]
        W[s + "LA"] = W[s + "UA"] @ sim.T(0, -1.1, 0) @ tr[s + "LA"]
        W[s + "H"] = W[s + "LA"] @ sim.T(0, -1.0, 0) @ tr[s + "H"]
        W[s + "UL"] = W["LT"] @ sim.T(sx * 0.45, -0.2, 0) @ tr[s + "UL"]
        W[s + "LL"] = W[s + "UL"] @ sim.T(0, -1.15, 0) @ tr[s + "LL"]
        W[s + "F"] = W[s + "LL"] @ sim.T(0, -1.15, 0) @ tr[s + "F"]
    W["grip"] = W["RH"] @ sim.T(0, -0.3, 0) @ sim.cf(grip, 0, 0)
    return W

def set_trail(hist):
    me = trail.data
    me.clear_geometry()
    if len(hist) < 2:
        return
    verts, faces, ages = [], [], []
    n = len(hist)
    for i, (b, t) in enumerate(hist):
        a = (i + 1) / n
        verts += [tuple(b), tuple(t)]; ages += [a * 0.0, a * 0.42]
    for i in range(n - 1):
        faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me.from_pydata(verts, [], faces); me.update()
    if "age" in me.attributes: me.attributes.remove(me.attributes["age"])
    at = me.attributes.new("age", "FLOAT", "POINT")
    for i, a in enumerate(ages): at.data[i].value = a
    if not me.materials: me.materials.append(tm)

def want(frames, fi):
    """key moments only: each hit's wind-up peak, contact, and follow-through"""
    fr = frames[fi]
    if "clip" not in fr: return False
    clips_ = CLIPSETS.get(id(frames))
    c = clips_[fr["clip"]]
    marks = [c["keys"][2]["t"] if len(c["keys"]) > 3 else c["keys"][1]["t"]] + list(c["contact"]) + [c["contact"][-1] + 0.1]
    return any(abs(fr["t"] - m) < 0.5 / 30 + 1e-6 for m in marks)
ONLY = os.environ.get("ONLY")
STEP = int(os.environ.get("STEP", "1"))
for name, frames, walking in RUNS:
    if ONLY and name != ONLY: continue
    hist = []
    prev_tip = None
    for fi, fr in enumerate(frames[:limit]):
        W = fk(fr["tr"], fr["grip"])
        for key, ol in objs.items():
            for o in ol: o.matrix_world = to_b(W[key])
        for o in SWORD: o.matrix_world = to_b(W["grip"])
        base, tip = pt(W["grip"], (0, -3.0, 0)), pt(W["grip"], (0, -5.0, 0))
        moving = prev_tip is not None and np.linalg.norm(tip - prev_tip) > 0.35
        prev_tip = tip
        hist.append((base, tip) if moving else None)
        seg = []
        for h in hist[-4:]:
            if h is None: seg = []
            else: seg.append(h)
        set_trail(seg)
        # ground scroll: the walker stays in frame, the floor slides back under him
        ground.location = (0, -(fr["dist"] % 8.0) if walking else 0, 0)
        if fi % STEP: continue
        if os.environ.get("PICKMODE") and not want(frames, fi): continue
        scene.render.filepath = os.path.join(outdir, f"{name}_{fi:04d}.png")
        bpy.ops.render.render(write_still=True)
    print("done", name, len(frames))
