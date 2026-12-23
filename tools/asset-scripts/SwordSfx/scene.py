"""Ice sword combo (motion v2, ../IceCombo) with its sounds, to judge the sounds against the real motion before anything goes to Roblox.
blender -b --factory-startup --python scene.py -- <bank folder> <out.blend>
Motion and contact times come from IceCombo/keys.py; the hit-stop is the game's (SwordComboClient). First pass: a hide dummy. Second pass: a dummy in scale armour. Both get knocked back.
The effects here are a stand-in, not the game's.
"""
import bpy, bmesh, sys, os, math, json, random
import numpy as np
from mathutils import Matrix as M, Vector as V, Quaternion as Q
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "../../../..")); sys.path.insert(0, os.path.join(HERE, "../IceCombo")); sys.dont_write_bytecode = True
import bake
BANK, BLEND = sys.argv[sys.argv.index("--")+1:][:2]; bank = json.load(open(os.path.join(BANK, "bank.json")))
FPS, DUR, CUT, STARTS = 60, 10.0, 4.9, (.75, 5.4); N = int(DUR*FPS); SUB = 8; DT = 1/(FPS*SUB); random.seed(4); TIP = 4.75

# ---------- motion: the baked clip, played in real time with the hit-stop (0.055 s, 0.1 s on the thrust, clip runs at 6 % meanwhile)
CLIP = [W for _, W, _ in bake.bake(FPS*SUB)[0]]; CON = bake.keys.CONTACT; FR = []; HIT = []; REC = []; queue = list(STARTS); t = fz = 0.; k = 4; go = False
for n_ in range(int(DUR/DT)+SUB):
    now = n_*DT
    if go and now >= CUT and len(queue) == 1: go = False           # the cut puts everyone back on their marks
    if queue and now >= queue[0]: queue.pop(0); t = fz = 0.; k = 0; go = True; rec = False
    if go:
        d = DT if fz <= 0 else DT*.06; fz -= DT; t += d
        if k < 4 and t >= CON[k]: HIT.append((now, k, True)); fz = .1 if k == 3 else .055; k += 1
        if not rec and t >= 2.50: rec = True; REC.append(now)
    FR.append(min(len(CLIP)-1, int(t/DT)) if go else 0)
tip = np.array([tuple(CLIP[i]["SW"][1]+CLIP[i]["SW"][0] @ V((0, 0, TIP))) for i in range(len(CLIP))]); sp = np.convolve(np.linalg.norm(np.gradient(tip, axis=0), axis=1)/DT, np.ones(9)/9, "same")[FR]; TRAIL = []   # speed of the clip itself, so the hit-stop does not read as a stop
for t, k, _ in HIT:                                      # a slash is lit while the tip moves faster than 22 % of its best around that contact
    c = int(t/DT); w = int(.10/DT); j = c-w+int(sp[c-w:c+w].argmax()); lim = .22*sp[j]; a = b = j
    while a > 0 and sp[a] > lim and j-a < .30/DT: a -= 1
    while b < len(sp)-1 and (sp[b] > lim or b < c+(.11 if k == 3 else .062)/DT) and b-j < .25/DT: b += 1
    TRAIL.append([a*DT, b*DT, k])
print("HITS", [(round(a, 3), k, b) for a, k, b in HIT]); print("TRAIL", [[round(v, 3) for v in t] for t in TRAIL], "REC", REC)
def pose(i):
    i = min(len(FR)-1, max(0, i)); br = .02*math.sin(i*DT*2.4); legs = ("LT", "RUL", "RLL", "RF", "LUL", "LLL", "LF")
    return {k: M.Translation(p+V((0, 0, 0 if k in legs else br))) @ R.to_4x4() for k, (R, p) in CLIP[FR[i]].items()}

# ---------- scene
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, N-1; COL = sc.collection
node = lambda m, ty: next(n for n in m.node_tree.nodes if n.type == ty)
def mat(name, col, rough=.6, metal=0, emit=0, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = node(m, "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    if bump:
        nt = m.node_tree; n, bp, r = (nt.nodes.new("ShaderNode"+k) for k in ("TexNoise", "Bump", "MapRange")); n.inputs["Scale"].default_value = bump; n.inputs["Detail"].default_value = 6; bp.inputs["Strength"].default_value = .25; r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = rough*.45, rough*1.5
        nt.links.new(n.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"]); nt.links.new(n.outputs[0], r.inputs["Value"]); nt.links.new(r.outputs[0], b.inputs["Roughness"])
    return m
skin, robe, dark, trim = mat("skin", (.72, .48, .36)), mat("robe", (.42, .56, .78), .7), mat("dark", (.035, .05, .10), .6), mat("trim", (.75, .85, .95), .4)
floor, wood, straw, rope = mat("floor", (.045, .07, .11), .42, bump=1.4), mat("wood", (.16, .085, .045), .7, bump=6), mat("straw", (.50, .36, .17), .85, bump=9), mat("rope", (.25, .05, .04), .7)
spark = mat("spark", (1, .62, .22), emit=22); ice = mat("ice", (.32, .66, .95), .12, emit=.55); ice2 = mat("ice2", (.10, .24, .42), .18, emit=.10)
def obj(name, me, m, par=None): o = bpy.data.objects.new(name, me); COL.objects.link(o); me.materials.append(m) if m else 0; o.parent = par; return o
def box(name, size, cen, m, bev=.24, par=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V(a*b+c for a, b, c in zip(v.co, size, cen))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(size)*bev, segments=4, profile=.6, affect="EDGES")
    for f in bm.faces: f.smooth = bool(bev)
    bm.to_mesh(me); bm.free(); return obj(name, me, m, par)
def cone(name, r1, r2, h, z, m, seg=20, par=None, flat=False):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, segments=seg, radius1=r1, radius2=r2, depth=h, cap_ends=True, matrix=M.Translation((0, 0, z)))
    for f in bm.faces: f.smooth = not flat and len(f.verts) == 4
    bm.to_mesh(me); bm.free(); return obj(name, me, m, par)
def crystal(name, r, h, m):                              # six sided, long shoulder, chipped tip, base at the origin
    me = bpy.data.meshes.new(name); k = [random.uniform(.8, 1.15) for _ in range(6)]; tip = (random.uniform(-.2, .2)*r, random.uniform(-.2, .2)*r, h)
    ring = lambda z, s: [(math.cos(i*math.pi/3)*r*s*k[i], math.sin(i*math.pi/3)*r*s*k[i], z+random.uniform(-.05, .05)*h) for i in range(6)]
    me.from_pydata(ring(0, .8)+ring(h*.68, 1)+[tip], [], [(i, (i+1) % 6, 6+(i+1) % 6, 6+i) for i in range(6)]+[(6+i, 6+(i+1) % 6, 12) for i in range(6)]+[tuple(range(5, -1, -1))]); me.update(); return obj(name, me, m)
O = {"LT": box("LT", (1.7, .95, .4), (0, 0, .2), dark), "UT": box("UT", (1.8, .95, 1.7), (0, 0, .849), robe), "H": box("H", (1.12, 1.12, 1.18), (0, 0, .5758), skin)}
box("sash", (1.86, 1.0, .2), (0, 0, .12), trim, .3, O["UT"]); box("collar", (.5, .06, 1.0), (0, .47, 1.15), trim, .3, O["UT"]); box("skirtF", (1.5, .10, 1.0), (0, .47, -.35), robe, .3, O["LT"]); box("skirtB", (1.6, .10, 1.15), (0, -.47, -.42), robe, .3, O["LT"])
box("hair", (1.2, 1.0, .55), (0, -.14, .98), dark, .24, O["H"]); box("knot", (.42, .42, .42), (0, -.25, 1.42), dark, .3, O["H"]); box("tail", (.36, .22, 1.3), (0, -.62, .55), dark, .3, O["H"]); box("eyeR", (.13, .05, .2), (.24, .555, .62), dark, .2, O["H"]); box("eyeL", (.13, .05, .2), (-.24, .555, .62), dark, .2, O["H"])
for s, x in (("R", 1), ("L", -1)):
    O[s+"UA"] = box(s+"UA", (.86, .86, 1.24), (.5005*x, 0, -.4189), robe); O[s+"LA"] = box(s+"LA", (.84, .84, 1.12), (0, 0, -.2748), robe); box(s+"cuff", (.9, .9, .2), (0, 0, -.72), trim, .3, O[s+"LA"]); O[s+"H"] = box(s+"H", (.8, .86, .42), (0, 0, -.1316), skin)
    O[s+"UL"] = box(s+"UL", (.93, .93, 1.36), (0, 0, -.4714), dark); O[s+"LL"] = box(s+"LL", (.9, .9, 1.3), (0, 0, -.4134), dark); O[s+"F"] = box(s+"F", (.92, 1.0, .31), (0, 0, -.106), trim)
with bpy.data.libraries.load(os.path.join(ROOT, "Assets/SkySword_v10/game/SkySword_v10_game.blend")) as (a, b): b.objects = ["Sword", "Tassel"]
K = 1.; HOOK = V((.1954, 0, -.8881))
for o, k, off in zip(b.objects, ("SW", "TS"), (V(), HOOK)):
    COL.objects.link(o); o.parent = None; o.modifiers.clear(); o.animation_data_clear(); o.data.transform(M.Scale(K, 4) @ M.Translation(-off) @ o.matrix_world.to_3x3().to_4x4()); O[k] = o
gem = bpy.data.lights.new("bladeGlow", "POINT"); gem.energy = 35; gem.color = (.45, .75, 1); gem.shadow_soft_size = .4; gem.use_shadow = False; go = bpy.data.objects.new("bladeGlow", gem); COL.objects.link(go); go.parent = O["SW"]; go.location = (0, .1, 2.4)

me = bpy.data.meshes.new("ground"); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); obj("ground", me, floor)
for i in range(46):                                      # far ice, only silhouettes
    a = random.uniform(0, 2*math.pi); r = random.uniform(15, 34); o = crystal("far", random.uniform(.5, 1.5), random.uniform(2, 9)*r/24, ice2); o.visible_shadow = False; o.location = (math.cos(a)*r, math.sin(a)*r, -.1); o.rotation_euler = (random.uniform(-.25, .25), random.uniform(-.25, .25), a)
DY0, PUSH = 6.1, (.55, .55, .6, 1.5)
PASS = lambda t: int(t >= CUT-1e-6)                       # 0 = hide, 1 = scales
END = (CUT-1/FPS, DUR)
def dummy_y(t): return DY0+sum(PUSH[k]*(1-math.exp(-max(0, t-h-(.06 if k == 3 else .03))*11)) for h, k, _ in HIT if PASS(h) == PASS(t))
DUM = bpy.data.objects.new("Dummy", None); COL.objects.link(DUM); DUM.location = (0, DY0, 0)
hide, fur = mat("hide", (.20, .085, .055), .85, bump=7), mat("fur", (.085, .07, .075), .95); plate, core_, gold = mat("plate", (.045, .20, .20), .30, .85), mat("under", (.02, .03, .035), .6), mat("gold", (.62, .40, .13), .35, .9)
def many(name, L, m, par):                                # one mesh out of many little cones: (matrix, r1, r2, height, sides)
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for mx, r1, r2, h, n in L: bmesh.ops.create_cone(bm, segments=n, radius1=r1, radius2=r2, depth=h, cap_ends=True, matrix=mx)
    bm.to_mesh(me); bm.free(); return obj(name, me, m, par)
rad = lambda z: .74-(z-1.6)/2.3*.14                       # body radius at height z
SKIN = ([cone("d", .72, .60, 2.3, 2.75, hide, par=DUM), cone("d", .40, .34, .8, 4.5, hide, par=DUM), cone("d", .75, .75, .12, 2.15, rope, par=DUM),
         many("fur", [(M.Translation((math.cos(a)*(rad(z)+.02), math.sin(a)*(rad(z)+.02), z)) @ V((math.cos(a)*.75, math.sin(a)*.75, -1)).to_track_quat("Z", "Y").to_matrix().to_4x4(), random.uniform(.07, .12), .005, random.uniform(.35, .6), 5) for z in (3.95, 3.8, 3.62, 3.45, 3.25) for a in [i*2*math.pi/26+random.uniform(-.12, .12) for i in range(26)]]
              +[(M.Translation((math.cos(a)*.36, math.sin(a)*.36, 4.75)) @ V((math.cos(a)*.4, math.sin(a)*.4, 1)).to_track_quat("Z", "Y").to_matrix().to_4x4(), .08, .005, .4, 5) for a in [i*2*math.pi/14 for i in range(14)]], fur, DUM)],
        [cone("d", .68, .56, 2.3, 2.75, core_, par=DUM), cone("d", .40, .30, .85, 4.55, plate, par=DUM, seg=8, flat=True), cone("d", .47, .47, .10, 4.2, gold, par=DUM), cone("d", .78, .78, .13, 1.72, gold, par=DUM), cone("d", .70, .70, .12, 3.9, gold, par=DUM), cone("d", .10, .0, .7, 5.3, gold, par=DUM),
         many("scales", [(M.Translation((math.cos(a)*(rad(z)+.05), math.sin(a)*(rad(z)+.05), z)) @ M.Rotation(a, 4, "Z") @ M.Rotation(math.radians(-14), 4, "Y") @ M.Diagonal((.26, 1, 1.25, 1)), .02, .235, .36, 7) for j, z in enumerate([1.85+.265*i for i in range(8)]) for a in [(i+.5*(j % 2))*2*math.pi/13 for i in range(13)]], plate, DUM)])
cone("post", .17, .15, 5.0, 2.5, wood, par=DUM)
arm = cone("arm", .15, .13, 3.4, 0, wood, par=DUM); arm.rotation_euler = (0, math.pi/2, 0); arm.location = (0, 0, 3.35); foot = cone("foot", .75, .5, .3, .15, wood); foot.location = DUM.location

def light(kind, name, e, col, loc=(0, 0, 0), rot=(0, 0, 0), size=.1):
    d = bpy.data.lights.new(name, kind); d.energy = e; d.color = col; o = bpy.data.objects.new(name, d); COL.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(v) for v in rot]
    if kind == "SUN": d.angle = size; d.shadow_maximum_resolution = .03
    elif kind == "AREA": d.size = size
    else: d.shadow_soft_size = size
    return o
light("SUN", "moon", 2.3, (.62, .78, 1), rot=(48, 0, 200)); light("SUN", "key", 1.7, (1, .93, .86), rot=(52, 0, 62), size=.3); light("SUN", "fill", .5, (.5, .65, 1), rot=(70, 0, -30), size=.5).data.use_shadow = False
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); tc, sp, rp = (nt.nodes.new("ShaderNode"+k) for k in ("TexCoord", "SeparateXYZ", "ValToRGB"))
nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); rp.color_ramp.elements[0].color = (.022, .050, .10, 1); rp.color_ramp.elements[1].color = (.004, .008, .022, 1); rp.color_ramp.elements[1].position = .45; bg.inputs[1].default_value = 1.1

# ---------- glow materials (additive)
def glow(name, st, img=None, col=(.45, .8, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); m.surface_render_method = "BLENDED"; m.use_backface_culling = False; X, Lk = nt.nodes.new, nt.links.new
    o, e, tr, ad, val = (X("ShaderNode"+k) for k in ("OutputMaterial", "Emission", "BsdfTransparent", "AddShader", "Value")); val.name = "amt"; val.outputs[0].default_value = 0; e.inputs[0].default_value = (*col, 1); Lk(tr.outputs[0], ad.inputs[0]); Lk(e.outputs[0], ad.inputs[1]); Lk(ad.outputs[0], o.inputs[0])
    mu = X("ShaderNodeMath"); mu.operation = "MULTIPLY"; Lk(val.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = st
    if img: t = X("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(ROOT, "VFX/textures_v1", img), check_existing=True); m2 = X("ShaderNodeMath"); m2.operation = "MULTIPLY"; bw = X("ShaderNodeRGBToBW"); Lk(t.outputs[0], bw.inputs[0]); m3 = X("ShaderNodeMath"); m3.operation = "MULTIPLY"; Lk(bw.outputs[0], m3.inputs[0]); Lk(t.outputs[1], m3.inputs[1]); Lk(m3.outputs[0], m2.inputs[0]); Lk(mu.outputs[0], m2.inputs[1]); Lk(m2.outputs[0], e.inputs[1])
    else: Lk(mu.outputs[0], e.inputs[1])
    return m, val.outputs[0], e, mu
def key(sock, vals):                                     # [(seconds, value)]
    for t, v in vals: sock.default_value = v; sock.keyframe_insert("default_value", frame=t*FPS)
def card(name, m, size, loc):
    me = bpy.data.meshes.new(name); s = size/2; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="UV")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = c
    o = obj(name, me, m); o.location = loc; return o
def show(o, a, b):                                       # only rendered between a and b
    for f, h in ((0, True), (int(a*FPS+.07), False), (int(b*FPS+1e-6)+1, True)): o.hide_render = o.hide_viewport = h; o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
# slash: the exact surface the blade swept, u = time, v = along the blade; a moving window of light runs over it
for n_, (a, b, k) in enumerate(TRAIL):
    i0, i1 = int((a-.02)/DT), int((b+.02)/DT); R = [pose(i)["SW"] for i in range(i0, i1+1, 2)]; m_, vs = len(R), (.30, .52, .72, .88, 1.); me = bpy.data.meshes.new("slash")
    me.from_pydata([A @ V((0, 0, (1.2+(TIP-1.2)*v)*K)) for A in R for v in vs], [], [(5*i+j, 5*i+j+1, 5*i+j+6, 5*i+j+5) for i in range(m_-1) for j in range(4)]); uv = me.uv_layers.new(name="UV")
    for l in me.loops: uv.data[l.index].uv = ((a-.02+(l.vertex_index//5)*2*DT), vs[l.vertex_index % 5])
    m, amt, e, mu = glow("Slash%d" % n_, 1); nt = m.node_tree; X, Lk = nt.nodes.new, nt.links.new; o = obj("slash", me, m); show(o, a-.02, b+.30)
    def ma(op, x, y=None, clamp=False):
        q = X("ShaderNodeMath"); q.operation = op; q.use_clamp = clamp
        for s_, v_ in zip(q.inputs, (x, y)):
            if v_ is None: continue
            if isinstance(v_, (int, float)): s_.default_value = v_
            else: Lk(v_, s_)
        return q.outputs[0]
    u_, sx, no, mp = X("ShaderNodeUVMap"), X("ShaderNodeSeparateXYZ"), X("ShaderNodeTexNoise"), X("ShaderNodeMapping"); Lk(u_.outputs[0], sx.inputs[0]); Lk(u_.outputs[0], mp.inputs[0]); mp.inputs["Scale"].default_value = (5, 26, 1); mp.inputs["Location"].default_value = (n_*3.1, n_*1.7, 0); Lk(mp.outputs[0], no.inputs[0]); no.inputs["Scale"].default_value = 1; no.inputs["Detail"].default_value = 3
    age = ma("SUBTRACT", amt, sx.outputs[0]); born = ma("MULTIPLY", age, 90, True); left = ma("SUBTRACT", 1, ma("DIVIDE", age, .20 if k < 3 else .28), True); life = ma("POWER", left, 2.2); edge = ma("POWER", sx.outputs[1], 3.2); streak = ma("MULTIPLY", ma("SUBTRACT", no.outputs[0], .36, True), 3.4)
    core = ma("POWER", sx.outputs[1], 26); body_ = ma("MULTIPLY", edge, ma("ADD", ma("MULTIPLY", streak, 1.1), .22)); fin = ma("MULTIPLY", ma("MULTIPLY", ma("ADD", ma("MULTIPLY", core, 3.2), ma("MULTIPLY", body_, 1.5)), life), born); Lk(fin, e.inputs[1])
    ra = X("ShaderNodeValToRGB"); ra.color_ramp.elements[0].color = (.10, .35, 1, 1); ra.color_ramp.elements[1].color = (.80, .95, 1, 1); Lk(ma("MULTIPLY", ma("ADD", core, streak), .7, True), ra.inputs[0]); Lk(ra.outputs[0], e.inputs[0])
    key(amt, ((a-.1, a-.1), (b+.4, b+.4)))
    fcs = [fc for l_ in nt.animation_data.action.layers for s_ in l_.strips for cb in s_.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

for t, k, _ in HIT:                                      # the thrust has no arc, so it gets one thin line of light
    if k < 3: continue
    A = pose(int((t+.05)/DT))["SW"]; m, a, *_ = glow("Line", 7, None, (.7, .92, 1)); me = bpy.data.meshes.new("line"); z0, z1, w_ = 2.2, TIP+3.2, .085
    me.from_pydata([A @ V(v) for v in ((-w_, 0, z0), (w_, 0, z0), (w_*.1, 0, z1), (-w_*.1, 0, z1), (0, -w_, z0), (0, w_, z0), (0, w_*.1, z1), (0, -w_*.1, z1))], [], [(0, 1, 2, 3), (4, 5, 6, 7)]); o = obj("line", me, m); show(o, t-.034, t+.2); key(a, ((t-.034, .35), (t, 1), (t+.18, 0)))

# ---------- hits on the dummy: flash, ring, light, flying shards; the thrust also throws ice out of the ground
CAMS = ((V((14.2, -3.2, 4.3)), V((0, 5.0, 2.7)), 30),)*2; QC = [(b-a).to_track_quat("-Z", "Y") for a, b, _ in CAMS]; KICK = []
for t, k, real in HIT:
    if not real: continue
    hv = k == 3; p = V((.35, dummy_y(t)-.55, (3.5, 3.2, 2.3, 3.0)[k])); m, a, *_ = glow("Flash", 9 if hv else 5.5, "flare.png", (.7, .92, 1)); o = card("flash", m, 6.2 if hv else 3.8, p+V((.5, -.2, 0))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = QC[1] @ Q((0, 0, 1), random.uniform(0, 3)); show(o, t-.001, t+.2); key(a, ((t, 1), (t+.03, .8), (t+(.18 if hv else .12), 0)))
    m, a, *_ = glow("Ring", 2.2 if hv else 1.3, "shock_ring.png"); o = card("ring", m, 1, p+V((.4, -.1, 0))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = QC[1]; show(o, t-.001, t+.3); key(a, ((t, 1), (t+.26, 0)))
    for tt, s in ((t, .8), (t+.08, 4.6 if hv else 2.9), (t+.26, 7 if hv else 4.2)): o.scale = (s,)*3; o.keyframe_insert("scale", frame=tt*FPS)
    l = light("POINT", "hitLight", 0, (.5, .8, 1), p+V((1.2, -1, .3)), size=.5); l.data.use_shadow = False
    for tt, e_ in ((t-.02, 0), (t, 2600 if hv else 1100), (t+.05, 900 if hv else 350), (t+.28, 0)): l.data.energy = e_; l.data.keyframe_insert("energy", frame=tt*FPS)
    dirn = ((-.9, .5, -.3), (.9, .5, .4), (.9, .5, .1), (0, 1, .2))[k]
    for i in range(46 if hv else 20):
        r = random.uniform(.035, .11)*(1.4 if hv else 1); o = crystal("shard", r, r*random.uniform(2.5, 5.5), ice); o.visible_shadow = False; o.rotation_mode = "QUATERNION"; v = V((random.gauss(0, 3.3)+dirn[0]*5, random.gauss(0, 2.6)+dirn[1]*5, random.uniform(0, 7.5)))*(1.25 if hv else .9); ax = V((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized(); wv = random.uniform(5, 22); life = random.uniform(.5, 1.25); show(o, t-.001, t+life); x, vv, q0 = p.copy(), v, random.uniform(0, 6)
        for f in range(int(t*FPS), int((t+life)*FPS)+2):
            s = max(0, f/FPS-t); o.location = x; o.rotation_quaternion = Q(ax, q0+wv*s); o.scale = (max(.01, 1-(s/life)**4),)*3
            for d in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(d, frame=f)
            for _ in range(2):
                vv = vv+V((0, 0, -20))/120; vv *= .992; x = x+vv/120
                if x.z < .06: x.z = .06; vv = V((vv.x*.45, vv.y*.45, abs(vv.z)*.35)); wv *= .7
    if PASS(t):                                          # plate throws sparks
        for i in range(34 if hv else 18):
            o = box("spark", (.028, .028, random.uniform(.18, .42)), (0, 0, 0), spark, 0); o.visible_shadow = False; o.rotation_mode = "QUATERNION"; life = random.uniform(.16, .42); show(o, t-.001, t+life); x = p+V((.2, 0, 0)); vv = V((random.gauss(0, 6)+dirn[0]*9, random.gauss(-3, 4), random.uniform(-1, 9)))*(1.3 if hv else 1)
            for f in range(int(t*FPS), int((t+life)*FPS)+2):
                s = max(0, f/FPS-t); o.location = x; o.rotation_quaternion = vv.to_track_quat("Z", "Y"); o.scale = (1, 1, max(.02, 1-s/life))
                for d in ("location", "rotation_quaternion", "scale"): o.keyframe_insert(d, frame=f)
                vv = vv*.95+V((0, 0, -26/60)); x = x+vv/60
    if hv:
        for i in range(15):
            an = i/15*2*math.pi+random.uniform(-.2, .2); rr = random.uniform(.8, 2.0); h = random.uniform(.9, 2.7)*(1.25-rr*.25); o = crystal("spike", .16+h*.10, h, ice); o.location = (math.cos(an)*rr*.9, dummy_y(END[PASS(t)])+.3+math.sin(an)*rr*.75, -.05); o.rotation_euler = (V((math.cos(an)*.5, math.sin(an)*.5, 1))).to_track_quat("Z", "Y").to_euler(); st = t+.01+.045*rr+random.uniform(0, .03); show(o, st-.001, END[PASS(t)])
            for tt, s in ((st, .05), (st+.05, 1.12), (st+.12, 1.)): o.scale = (s, s, s); o.keyframe_insert("scale", frame=tt*FPS)
        m, a, *_ = glow("Frost", .85, "frost_ground.png", (.35, .7, 1)); o = card("frost", m, 7.5, (0, dummy_y(END[PASS(t)])-.2, .03)); show(o, t, END[PASS(t)]); key(a, ((t, 0), (t+.06, 1.6), (t+.5, .8), (END[PASS(t)], .45)))
    KICK.append((t, (.17 if hv else .07), dirn, hv))

# ---------- bake: body, sword, tassel, dummy, camera
for o in list(O.values())+[DUM]: o.rotation_mode = "QUATERNION"
last = {}; tp = None; td = V((0, 0, 0)); tv = V((0, 0, 0)); cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); COL.objects.link(co); sc.camera = co; co.rotation_mode = "QUATERNION"
def putkey(o, mtx, f):
    l_, q, s = mtx.decompose(); q0 = last.get(o.name); q = -q if q0 and q.dot(q0) < 0 else q; last[o.name] = q; o.location = l_; o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
for f in range(N):
    W = pose(f*SUB)
    for k_, o in O.items():
        if k_ != "TS": putkey(o, W[k_], f)
    for s in range(SUB):                                 # tassel: a hanging pendulum
        h = pose(f*SUB+s)["SW"] @ (HOOK*K)
        if tp is None: tp = tq = h+V((0, 0, -.8))
        v_ = (tp-tq)*.985; tq = tp; tp = tp+v_+V((0, 0, -40))*DT*DT; tp = h+(tp-h).normalized()*.8
    putkey(O["TS"], M.Translation(W["SW"] @ (HOOK*K)) @ (W["SW"] @ (HOOK*K)-tp).to_track_quat("Z", "Y").to_matrix().to_4x4(), f)
    t = f/FPS; tx = ty = 0; sh = V((0, 0, 0))
    for h_, amp, d_, hv in KICK:
        s = t-h_
        if s < 0: continue
        stop = .1 if hv else .055; q = max(0, s-stop*.6); e_ = math.exp(-q*4.2)*math.cos(q*15)*min(1, s/.025); ty += d_[0]*(.30 if hv else .17)*e_; tx -= d_[1]*(.42 if hv else .13)*e_
        sh += V((math.sin(s*95+1)*1., math.sin(s*83)*.4, math.sin(s*107+2)))*amp*math.exp(-s*11)
    DUM.location = foot.location = (0, dummy_y(t), 0)
    for o in (DUM, foot): o.keyframe_insert("location", frame=f)
    DUM.rotation_quaternion = Q((1, 0, 0), tx) @ Q((0, 1, 0), ty); DUM.keyframe_insert("rotation_quaternion", frame=f)
    c = int(t >= CUT); eye, tg, lens = CAMS[c]; push = (t-(CUT if c else 0))*.05; e2 = eye.lerp(tg, .018*push/.05*.5)+QC[c] @ V((sh.x, sh.z, 0)); co.location = e2; co.rotation_quaternion = QC[c]; cam.lens = lens
    co.keyframe_insert("location", frame=f); co.keyframe_insert("rotation_quaternion", frame=f); cam.keyframe_insert("lens", frame=f)
for i, g_ in enumerate(SKIN):
    for o in g_: show(o, (0, CUT)[i], END[i])
for i, tx_ in enumerate(("DAGING / BULU", "SISIK / ZIRAH")):   # which material this is
    cu = bpy.data.curves.new("label", "FONT"); cu.body = tx_; cu.size = .2; o = bpy.data.objects.new("label", cu); COL.objects.link(o); cu.materials.append(mat("label", (.8, .9, 1), emit=1)); o.parent = co; o.location = (-2.75, 1.45, -5.2); show(o, (0, CUT)[i], END[i])
for a_ in bpy.data.actions:
    for l_ in a_.layers:
        for s_ in l_.strips:
            for cb in s_.channelbags:
                for fc in cb.fcurves:
                    if len(fc.keyframe_points) > 100:
                        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ---------- sounds: one strip per swing and per hit, so each can be moved or muted on its own
se = sc.sequence_editor_create(); st = se.strips; sc.sync_mode = "AUDIO_SYNC"; sc.render.ffmpeg.audio_mixrate = 48000; LOG = []
def snd(name, ch, at, gain, label): s = st.new_sound(label, os.path.join(BANK, name+".wav"), ch, 1); s.sound.pack(); s.frame_start = at*FPS; s.volume = 10**((gain-2.7)/20); LOG.append((label, name, round(at, 4), gain))
snd("udara_malam", 1, 0, 0, "udara malam")                  # every file knows where its contact is ("at"), so nothing is nudged by hand
for i, (t, k, real) in enumerate(HIT):
    sw = ("swing_down", "swing_up", "swing_spin", "swing_thrust")[k]; snd(sw, 2+i % 3, t-bank[sw]["at"], -5, "ayunan %d" % (k+1))
    for h, ch in (("hit", 5), ("ice", 8), (("flesh", "scale")[PASS(t)], 12)): h += ("_1", "_2", "_3", "_heavy")[k]; snd(h, ch+i % 3, t-bank[h]["at"], (-3.5, -3.5, -2.5, -1.5)[k] if h[:3] == "hit" else 0 if h[:3] == "ice" else (-7 if h[:3] == "sca" else 0), "%s %d" % (h.split("_")[0], k+1))   # sword layer + material layer
for i, t in enumerate(REC): snd("recover", 11, t-bank["recover"]["at"], -3, "balik siap %d" % (i+1))
for t, k, real in HIT: sc.timeline_markers.new(("kena %d" if real else "ayun %d") % (k+1), frame=round(t*FPS))
print("SND", LOG)

r = sc.render; r.resolution_x, r.resolution_y = 1280, 720; r.use_motion_blur = True; r.motion_blur_shutter = .45
r.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .1
sc["cuts"] = [math.ceil(CUT*FPS)-1, math.ceil(CUT*FPS)]; sc.frame_set(0); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); print("SAVED", N)
