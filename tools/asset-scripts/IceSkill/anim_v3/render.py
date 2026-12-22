# blender -b -P render.py -- outdir poses|video|check [times]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as M
import rig, anim, keys
a = sys.argv[sys.argv.index("--") + 1:]; out, mode = a[0], a[1]; os.makedirs(out, exist_ok=True)
FPS = 60; B = anim.bake(FPS)
def at(t): return B[min(len(B) - 1, round(t * FPS))]
if mode == "check":
    worst = {}
    for t, W, info in B:
        for k, lim in (("Rreach", .12), ("Lreach", .25), ("Rfoot", .06), ("Lfoot", .06)):
            if info[k] > lim: worst.setdefault(k, []).append((round(t, 2), round(info[k], 2)))
        S, g = W["SW"]; tip = g + S @ V((0, 0, 4.63))
        if tip.z + anim.root(t)[1] < -.05: worst.setdefault("tipUnder", []).append((round(t, 2), round(tip.z, 2)))
    for k, v in worst.items(): print("CHECK", k, len(v), v[:: max(1, len(v) // 10)])
    pk = {}
    P = None
    for t, W, info in B:
        q, _, hand = rig.transforms(W); q["GRIP"] = (hand).to_quaternion()
        if P:
            for j in q:
                s = math.degrees(P[j].rotation_difference(q[j]).angle); s = min(s, 360 - s) * FPS
                pk.setdefault(j, []).append((s, round(t, 2)))
        P = q
    for j, v in pk.items(): print("SPEED", j, [(round(s), t) for s, t in sorted(v, reverse=True)[:3]])
    # roughness: how abruptly joint speed changes from one 60 fps frame to the next (deg/s per frame), v2 vs v3
    import old
    def rough(seq):
        J = {}
        for j in rig.PARENT:
            w = []
            for A, Bq in zip(seq, seq[1:]):
                d = A[j].inverted() @ Bq[j]; d = -d if d.w < 0 else d; w.append(V(d.to_exponential_map()) * 180 / math.pi * FPS)
            J[j] = [(b - a_).length for a_, b in zip(w, w[1:])]
        al = np.array(list(J.values())); top = sorted(((round(float(al[a, b])), list(J)[a], round((b + 1) / FPS, 2)) for a, b in zip(*np.where(al > 600))), reverse=True)[:8]; return round(float(al.max())), round(float(np.sqrt((al ** 2).mean()))), int((al > 600).sum()), top
    print("ROUGH v2 max/rms/jolts>600", rough([rig.transforms(old.solve(t)[0])[0] for t, _, _ in B]), "\nROUGH v3", rough([rig.transforms(W)[0] for _, W, _ in B]))
    sys.exit()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(name, col, rough=.6, metal=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
skin, robe, dark, ground = mat("skin", (.75, .52, .4)), mat("robe", (.55, .68, .85)), mat("dark", (.06, .09, .17)), mat("ground", (.16, .18, .22), .9)
SZ = dict(LT=(1.7, .95, .40), UT=(1.8, .95, 1.70), H=(1.12, 1.12, 1.18), UA=(.86, .86, 1.24), LA=(.84, .84, 1.12), Hd=(.8, .86, .42), UL=(.93, .93, 1.36), LL=(.9, .9, 1.3), F=(.92, 1.0, .31))
CEN = dict(LT=(0, 0, .2), UT=(0, 0, .849), H=(0, 0, .5758), LL=(0, 0, -.4134), UL=(0, 0, -.4714), F=(0, 0, -.106), LA=(0, 0, -.2748), Hd=(0, 0, -.1316))
OBJ = {}
def box(name, size, cen, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + V(cen)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(size) * .24, segments=4, profile=.6, affect="EDGES")
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(m); sc.collection.objects.link(o); return o
for p in ("LT", "UT", "H"): OBJ[p] = box(p, SZ[p], CEN[p], skin if p == "H" else robe if p == "UT" else dark)
face = box("face", (.62, .08, .1), (0, .56, .66), dark); face.parent = OBJ["H"]
hair = box("hair", (1.2, 1.0, .55), (0, -.14, .98), dark); hair.parent = OBJ["H"]
for s, sg in (("R", 1), ("L", -1)):
    OBJ[s + "UA"] = box(s + "UA", SZ["UA"], (.5005 * sg, 0, -.4189), robe); OBJ[s + "LA"] = box(s + "LA", SZ["LA"], CEN["LA"], robe)
    OBJ[s + "H"] = box(s + "H", SZ["Hd"], CEN["Hd"], skin)
    OBJ[s + "UL"] = box(s + "UL", SZ["UL"], CEN["UL"], dark); OBJ[s + "LL"] = box(s + "LL", SZ["LL"], CEN["LL"], dark); OBJ[s + "F"] = box(s + "F", SZ["F"], CEN["F"], skin)
# the real Sky Sword v9 mesh, grip point at the origin, blade along +z
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath="C:/Users/Shen/Project/ROBLOX/Assets/SkySword_v9/SkySword_v9r.fbx")
new = [o for o in bpy.data.objects if o not in before]
bpy.context.view_layer.update()
SWORD = bpy.data.objects.new("SwordRoot", None); sc.collection.objects.link(SWORD)
ms = [o for o in new if o.type == "MESH"]
for o in ms: print("FBX", o.name, [round(x, 2) for x in o.dimensions], [round(x, 2) for x in o.matrix_world.translation])
pts = np.array([tuple(o.matrix_world @ v.co) for o in ms for v in o.data.vertices]); lo, hi = pts.min(0), pts.max(0)
print("FBX bounds", lo.round(2), hi.round(2))
main = max(ms, key=lambda o: max(o.dimensions)); mp = np.array([tuple(main.matrix_world @ v.co) for v in main.data.vertices]); ml, mh = mp.min(0), mp.max(0)
ax = int(np.argmax(mh - ml)); k = 7.5 * rig.SWORD_SCALE / (mh - ml)[ax]
rot = {2: M.Identity(3), 1: M.Rotation(math.radians(90), 3, "X"), 0: M.Rotation(math.radians(-90), 3, "Y")}[ax]
# blade end = the longer side from the widest slice (guard)
wd = 0 if ax != 0 else 1
sl = [(np.ptp(mp[(mp[:, ax] >= x) & (mp[:, ax] < x + (mh - ml)[ax] / 30)][:, wd]) if ((mp[:, ax] >= x) & (mp[:, ax] < x + (mh - ml)[ax] / 30)).any() else 0) for x in np.linspace(ml[ax], mh[ax], 31)[:-1]]
print("FBX axis", ax, "slices", [round(float(x), 2) for x in sl])
flip = os.environ.get("FLIP") == "1"
cen = (ml + mh) / 2
X = M.Translation(V((0, 0, 2.739 * rig.SWORD_SCALE))) @ ((M.Rotation(math.pi, 3, "X") if flip else M.Identity(3)) @ rot).to_4x4() @ M.Scale(k, 4) @ M.Translation(-V(cen))
for o in ms:
    mw = o.matrix_world.copy(); o.parent = None
    for md in list(o.modifiers): o.modifiers.remove(md)
    o.data.transform(X @ mw); o.matrix_world = M.Identity(4); o.parent = SWORD
OBJ["SW"] = SWORD
g = box("ground", (400, 400, .2), (0, 0, -.1), ground)
for i in range(-6, 40):  # floor lines so forward motion reads
    l = box("l%d" % i, (30, .05, .02), (0, i * 2, 0), dark)
def light(e, rot, col, ang=.2):
    d = bpy.data.lights.new("s", "SUN"); d.energy = e; d.color = col; d.angle = ang; o = bpy.data.objects.new("s", d); o.rotation_euler = [math.radians(x) for x in rot]; sc.collection.objects.link(o)
light(3.2, (45, 0, 215), (1, .96, .9)); light(1.4, (60, 0, 80), (.6, .75, 1)); light(1.2, (60, 0, -20), (.8, .85, 1))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.32, .37, .45, 1); bg.inputs[1].default_value = .7
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 45
FAST = os.environ.get("NICE") != "1"  # Workbench for iterating, EEVEE for the final stills
for e in (("BLENDER_WORKBENCH",) if FAST else ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT")):
    try: sc.render.engine = e; break
    except TypeError as x: print(x)
try: sc.eevee.taa_render_samples = 16
except Exception: pass
sc.view_settings.view_transform = "Standard"
if FAST:
    sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_shadows = True; sh.show_cavity = True; sh.shadow_intensity = .45
    sc.display.light_direction = (.4, -.45, .8); sc.display.render_aa = "5"
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if m.name in ("skin", "robe", "dark", "ground"): m.diffuse_color = b.inputs["Base Color"].default_value[:]
        else: m.diffuse_color = (.55, .85, 1, 1)
    sc.world.color = (.32, .37, .45)
def place(t, rootmove=True):
    _, W, _ = at(t); fw, up = anim.root(t) if rootmove else (0, 0)
    for n, o in OBJ.items():
        R, p = W[n]; o.matrix_world = M.Translation(p + V((0, fw, up))) @ R.to_4x4()
    return fw, up
def look(eye, tgt):
    co.location = eye; co.rotation_euler = (V(tgt) - V(eye)).to_track_quat("-Z", "Y").to_euler()
def shot(path): sc.render.filepath = path; bpy.ops.render.render(write_still=True)
VIEWS = dict(front=(-6.2, 9.5, 1.6), side=(11.5, 1.5, 1.2), back=(4.5, -10, 3.5), front2=(6.2, 9.5, 1.6))
if mode == "poses":
    done = []
    sc.render.resolution_x, sc.render.resolution_y = 480, 480
    for t in map(float, a[2].split(",")):
        fw, up = place(t)
        for vn in (a[3].split(",") if len(a) > 3 else ("front", "side")):
            tg = V((0, fw, up + 2.7)); look(tg + V(VIEWS[vn]), tg); f = f"{out}/p_{t:.2f}_{vn}.png"; shot(f); done.append(f)
    # contact sheet: one row per view
    nv = len(a[3].split(",")) if len(a) > 3 else 2; rows = []
    def px(f):
        im = bpy.data.images.load(f); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(h, w, 4)
    P = [px(f) for f in done]
    S = np.concatenate([np.concatenate(P[v::nv], 1) for v in reversed(range(nv))], 0)
    im = bpy.data.images.new("sheet", S.shape[1], S.shape[0]); im.pixels.foreach_set(S.ravel()); im.filepath_raw = os.environ.get("SHEET", out + "/sheet.png"); im.file_format = "PNG"; im.save()
elif mode == "video":  # video <first> <end>: top row = v3, bottom row = v2, front + side
    import old
    fps = 30; TW, TH = 640, 440; sc.render.resolution_x, sc.render.resolution_y = TW, TH
    lab = bpy.data.curves.new("lab", "FONT"); lab.size = .16; lo_ = bpy.data.objects.new("lab", lab); sc.collection.objects.link(lo_); lo_.parent = co; lo_.location = (-1.95, 1.2, -5.5)
    white = mat("white", (1, 1, 1)); white.diffuse_color = (1, 1, 1, 1); lab.materials.append(white)
    tmp = f"{out}/_t{a[2]}.png"
    for i in range(int(a[2]), int(a[3])):
        t = i / fps; tiles = []
        for ver in ("v3", "v2"):
            if ver == "v3": fw, up = place(t)
            else:
                W, fw, up = old.solve(t)
                for n, o in OBJ.items(): R, p = W[n]; o.matrix_world = M.Translation(p + V((0, fw, up))) @ R.to_4x4()
            lab.body = f"{ver}  {t:.2f}s"; s_ = V((0, fw, up + 2.7)); row = []
            for vn in ("front", "side"):
                look(s_ + V(VIEWS[vn]) * 1.15, s_); shot(tmp); im = bpy.data.images.load(tmp); p = np.empty(TW * TH * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); row.append(p.reshape(TH, TW, 4))
            tiles.append(np.concatenate(row, 1))
        S = np.concatenate(tiles[::-1], 0); im = bpy.data.images.new("f", TW * 2, TH * 2); im.pixels.foreach_set(S.ravel()); im.filepath_raw = f"{out}/f_{i:04d}.png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
    os.remove(tmp)
elif mode == "blend":  # blend <file.blend>: the whole clip as keyframes (60 fps), to open and scrub in Blender
    fps = 60; sc.render.fps = fps; sc.frame_start, sc.frame_end = 0, len(B) - 1
    tgt = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(tgt)
    co.parent = tgt; co.location = V(VIEWS["front"]) * 1.15; co.rotation_euler = (-co.location).to_track_quat("-Z", "Y").to_euler()
    for o in OBJ.values(): o.rotation_mode = "QUATERNION"
    last = {}
    for i in range(len(B)):
        fw, up = place(i / fps); tgt.location = (0, fw, up + 2.7); tgt.keyframe_insert("location", frame=i)
        for n, o in OBJ.items():
            q = o.rotation_quaternion.copy()
            if n in last and q.dot(last[n]) < 0: q.negate(); o.rotation_quaternion = q
            last[n] = q; o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_quaternion", frame=i)
    for n, t in (("sikap", 0), ("usap bilah", .55), ("kuda-kuda", 1.74), ("TEBAS", 2.02), ("tahan", 2.22), ("lompat", 2.62), ("puncak", 3.2), ("TUSUK", 3.42), ("cabut", 4.47), ("kibas", 4.75)): sc.timeline_markers.new(n, frame=round(t * fps))
    sc.frame_set(0)
    for scr in bpy.data.screens:
        for ar in scr.areas:
            if ar.type == "VIEW_3D":
                ar.spaces[0].region_3d.view_perspective = "CAMERA"; ar.spaces[0].shading.color_type = "MATERIAL"; ar.spaces[0].overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=a[2])
