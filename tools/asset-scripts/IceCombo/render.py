# blender -b --factory-startup --python-exit-code 1 -P render.py -- <outdir> check | sheet t0,t1,.. [views] | frames <part> <parts> | blend <file>
import sys, os, math
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix as M
import bake, old
rig, keys = bake.rig, bake.keys
a = sys.argv[sys.argv.index("--")+1:]; out, mode = a[0], a[1]; os.makedirs(out, exist_ok=True)
FPS = 60; E_ = int(os.environ.get("END", 0)); NEW, CH = bake.ending(E_, FPS) if E_ else bake.bake(FPS); CON = keys.CONTACT[:E_] if E_ else keys.CONTACT   # END=1..3: stop after that hit
OLD, OLDC = old.bake(FPS); TIP = 4.75
def stats(name, S, spans, contacts):
    P = {k: np.array([tuple(W[k][1]) for W in S]) for k in ("LT", "RF", "LF", "SW")}; tip = np.array([tuple(W["SW"][1]+W["SW"][0] @ V((0, 0, TIP))) for W in S])
    sp = np.linalg.norm(np.diff(tip, axis=0), axis=1)*FPS; grip = np.array([tuple(W["SW"][1]) for W in S]); print("==", name, "tip min z", tip[:, 2].min().round(2), "at", round(tip[:, 2].argmin()/FPS, 2), "hip travel", (P["LT"][-1]-P["LT"][0]).round(2), "hip z", P["LT"][:, 2].min().round(2), P["LT"][:, 2].max().round(2))
    for (t0, t1), c in zip(spans, contacts):
        s = sp[int(t0*FPS):int(t1*FPS)]; print("  hit %.2f-%.2f contact %.2f: peak %d stud/s at %.2f, frames over half peak %d, slowest %d" % (t0, t1, c, s.max(), t0+s.argmax()/FPS, (s > .5*s.max()).sum(), s.min()))
    J = []
    for j, p in rig.PARENT.items():
        q = [(W[j][0] if p is None else W[p][0].transposed() @ W[j][0]).to_quaternion() for W in S]; w = []
        for A, B in zip(q, q[1:]): d = A.inverted() @ B; d = -d if d.w < 0 else d; w.append(V(d.to_exponential_map())*180/math.pi*FPS)
        J += [((y-x).length, j, round((i+1)/FPS, 2)) for i, (x, y) in enumerate(zip(w, w[1:]))]
    v = np.array([x[0] for x in J]); print("  jolts >600:", int((v > 600).sum()), ">1000:", int((v > 1000).sum()), "rms", round(float(np.sqrt((v**2).mean()))), "in", round(len(S)/FPS, 2), "s; worst", [(round(x), j, t) for x, j, t in sorted(J, reverse=True)[:10]])
if mode == "check":
    stats("OLD", OLD, old.SPANS, OLDC)
    S = [W for _, W, _ in NEW]; c = CON; stats("NEW", S, list(zip([0]+keys.CHAIN, keys.CHAIN[:len(c)]+[2.3])), c)
    if E_:                          # the ending must leave the full combo without a step
        F, _ = bake.bake(FPS)
        for t in (CON[-1], keys.CHAIN[E_-1]-.03, keys.CHAIN[E_-1]): i = round(t*FPS); X, Y = F[i][1], S[i]; print("  against the full combo at %.2f: place %.3f stud, turn %.1f deg" % (t, max((X[k][1]-Y[k][1]).length for k in X), max(math.degrees((X[k][0].transposed() @ Y[k][0]).to_quaternion().angle) for k in X)))
    if E_: stats("ENDING", S[round(keys.CHAIN[E_-1]*FPS):], [], [])
    for k_, lim in (("Rreach", .12), ("Lreach", .3), ("Rfoot", .06), ("Lfoot", .06)):
        b = [(round(t, 2), round(i[k_], 2)) for t, _, i in NEW if i[k_] > lim]; print("  over", k_, len(b), b[::max(1, len(b)//8)])
    for t in c:
        W = S[round(t*FPS)]; b = W["SW"][0].col[2]; print("  contact", t, "blade dir", [round(x, 2) for x in b], "edge", [round(x, 2) for x in W["SW"][0].col[0]], "tip fwd of hips", round((W["SW"][1]+b*TIP-W["LT"][1]).y, 2))
    # sword through the body: blade line against head and chest boxes
    for t, W, _ in NEW:
        for part, half, cen in (("H", (.5, .5, .55), (0, 0, .58)), ("UT", (.85, .42, .8), (0, 0, .85)), ("LUL", (.4, .4, .6), (0, 0, -.47)), ("RUL", (.4, .4, .6), (0, 0, -.47))):
            R, p = W[part]; hit = [z for z in np.arange(-.6, TIP, .1) if all(abs(x) < h for x, h in zip(R.transposed() @ (W["SW"][1]+W["SW"][0] @ V((0, 0, z))-p)-V(cen), half))]
            if hit: print("  CLIP", part, round(t, 2), "from", round(hit[0], 1), "to", round(hit[-1], 1))
    sys.exit()
# ---------- scene
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, col, rough=.6, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m
skin, robe, dark, trim = mat("skin", (.72, .47, .34)), mat("robe", (.52, .62, .78), .7), mat("dark", (.035, .05, .10), .7), mat("trim", (.12, .3, .55), .5)
def box(name, size, cen, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V([v.co[i]*size[i]+cen[i] for i in range(3)])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(size)*.2, segments=4, profile=.6, affect="EDGES")
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(m); sc.collection.objects.link(o); return o
SZ = dict(LT=(1.7,.95,.40), UT=(1.8,.95,1.70), H=(1.12,1.12,1.18), UA=(.86,.86,1.24), LA=(.84,.84,1.12), Hd=(.8,.86,.42), UL=(.93,.93,1.36), LL=(.9,.9,1.3), F=(.92,1.0,.31))
CEN = dict(LT=(0,0,.2), UT=(0,0,.849), H=(0,0,.5758), LL=(0,0,-.4134), UL=(0,0,-.4714), F=(0,0,-.106), LA=(0,0,-.2748), Hd=(0,0,-.1316))
B = {"LT": [box("LT", SZ["LT"], CEN["LT"], dark)], "UT": [box("UT", SZ["UT"], CEN["UT"], robe), box("belt", (1.86,1.0,.2), (0,0,.14), trim), box("lapel", (.16,.05,1.3), (.0,.47,.95), trim)],
     "H": [box("H", SZ["H"], CEN["H"], skin), box("hair", (1.22,1.02,.5), (0,-.13,1.02), dark), box("bun", (.5,.5,.46), (0,-.3,1.46), dark), box("eyes", (.66,.06,.09), (0,.55,.62), dark)]}
for s, g in (("R",1),("L",-1)):
    B[s+"UA"] = [box(s+"UA", SZ["UA"], (.5005*g,0,-.4189), robe)]; B[s+"LA"] = [box(s+"LA", SZ["LA"], CEN["LA"], robe), box(s+"cuff", (.88,.88,.2), (0,0,-.72), trim)]; B[s+"H"] = [box(s+"H", SZ["Hd"], CEN["Hd"], skin)]
    B[s+"UL"] = [box(s+"UL", SZ["UL"], CEN["UL"], dark)]; B[s+"LL"] = [box(s+"LL", SZ["LL"], CEN["LL"], dark)]; B[s+"F"] = [box(s+"F", SZ["F"], CEN["F"], trim)]
SRC = os.path.normpath(os.path.join(HERE, "../../../../Assets/SkySword_v10/game/SkySword_v10_game.blend"))
with bpy.data.libraries.load(SRC) as (fr, to): to.objects = ["Sword", "Tassel"]
SW, TA = to.objects
for o in (SW, TA):
    sc.collection.objects.link(o); o.parent = None; o.matrix_world = M()
    for md in list(o.modifiers): o.modifiers.remove(md)
HOOK = V((.1954, 0, -.8881)); TA.data.transform(M.Translation(-HOOK)); B["SW"] = [SW]
def tassel(S):
    """damped pendulum from the pommel"""
    r = []; p = q = None
    for W in S:
        h = W["SW"][1]+W["SW"][0] @ HOOK
        if p is None: p = q = h-V((0, 0, .7))
        for _ in range(4): v = (p-q)*.955; q = p; p = p+v+V((0, 0, -60/(FPS*4)**2)); p = h+(p-h).normalized()*.7
        r.append((h.copy(), (p-h).normalized()))
    return r
SN = [W for _, W, _ in NEW]; DATA = dict(new=(SN, tassel(SN)), old=(OLD, tassel(OLD)))
def place(ver, i):
    S, T = DATA[ver]; i = min(i, len(S)-1); W = S[i]
    for n, os_ in B.items():
        for o in os_: o.matrix_world = M.Translation(W[n][1]) @ W[n][0].to_4x4()
    h, d = T[i]; TA.matrix_world = M.Translation(h) @ (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
# floor: checker so a sliding foot or a step is easy to read
fl = bpy.data.meshes.new("floor"); fl.from_pydata([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)], [], [(0,1,2,3)]); fo = bpy.data.objects.new("floor", fl); sc.collection.objects.link(fo)
fm = mat("floor", (.1,.11,.13), .85); nt = fm.node_tree; ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = .5; ck.inputs["Color1"].default_value = (.085,.10,.125,1); ck.inputs["Color2"].default_value = (.12,.14,.17,1)
geo = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(geo.outputs["Position"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]); fl.materials.append(fm)
def sun(e, rot, col, ang=.05):
    d = bpy.data.lights.new("s", "SUN"); d.use_shadow = e > 2; d.energy = e; d.color = col; d.angle = ang; o = bpy.data.objects.new("s", d); o.rotation_euler = [math.radians(x) for x in rot]; sc.collection.objects.link(o)
sun(3.0, (48,0,35), (1,.95,.88)); sun(1.5, (62,0,-120), (.55,.72,1)); sun(1.0, (60,0,150), (.75,.85,1))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.07,.10,.16,1); bg.inputs[1].default_value = .8
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = e; break
    except TypeError: pass
sc.eevee.taa_render_samples = 12; sc.view_settings.view_transform = "Standard"
if os.environ.get("NICE") != "1" and mode != "blend":   # Workbench: ~10x faster, enough to judge motion. NICE=1 = EEVEE
    sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "TEXTURE"; sh.show_shadows = True; sh.shadow_intensity = .45; sh.show_cavity = True; sc.display.light_direction = (.4, -.45, .8); sc.display.render_aa = "5"; sc.world.color = (.20, .25, .33)
    for m in bpy.data.materials:
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if b and m.name != "SkySword_v10": m.diffuse_color = b.inputs["Base Color"].default_value[:]
    fl.materials[0].diffuse_color = (.10, .12, .15, 1); ln = mat("line", (.17, .2, .25)); ln.diffuse_color = (.17, .2, .25, 1)
    for g_ in range(-12, 25, 2): box("lx", (60, .05, .01), (0, g_, 0), ln); box("ly", (.05, 60, .01), (g_-6, 6, 0), ln)
VIEWS = dict(main=((2.0,-12.0,4.4), 29), side=((13.5,0,1.2), 30), front=((-6,11.5,2.2), 38), left=((-13.5,0,1.2), 38), top=((.1,-1,16), 38))   # main = the game's follow camera
def look(view, tgt):
    eye, cam.lens = VIEWS[view]; co.location = V(tgt)+V(eye); co.rotation_euler = (-V(eye)).to_track_quat("-Z", "Y").to_euler()
def px(p):
    im = bpy.data.images.load(p); w_, h_ = im.size; q = np.empty(w_*h_*4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); return q.reshape(h_, w_, 4)
def save(A, p): im = bpy.data.images.new("s", A.shape[1], A.shape[0]); im.pixels.foreach_set(A.astype(np.float32).ravel()); im.filepath_raw = p; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
def shot(tag="t"): p = out+"/_%s.png" % tag; sc.render.filepath = p; bpy.ops.render.render(write_still=True); return px(p)
FOL = {v: bake.gauss(np.array([(W["LT"][1].x*.5, W["LT"][1].y) for W in S]), .09, FPS) for v, (S, _) in DATA.items()}   # the camera follows softly
# ---------- preview-only swing trail (same recipe for old and new) + the hit-stop the game already has
SUBF, COLS_, ROWS = 6, 48, (.22, .5, .75, .92, 1.0, 1.03); EDGE = (0, .05, .2, .6, 1, 0)
def dense(S):
    n = (len(S)-1)*SUBF+1; p = [W["SW"][1] for W in S]; out_ = []
    for k_ in range(n):
        i, u = divmod(k_, SUBF); u /= SUBF; j = min(i+1, len(S)-1); a_, b_ = max(i-1, 0), min(i+2, len(S)-1)
        f = lambda x: .5*(2*x[i]+(x[j]-x[a_])*u+(2*x[a_]-5*x[i]+4*x[j]-x[b_])*u*u+(3*x[i]-x[a_]-3*x[j]+x[b_])*u**3)
        d = f(DIR[id(S)]).normalized(); g_ = f(p); out_.append((*g_, *d))
    A = np.array(out_); tip = A[:, :3]+A[:, 3:]*TIP; sp = np.linalg.norm(np.gradient(tip, axis=0), axis=1)*FPS*SUBF; u = np.clip((sp-70)/110, 0, 1); return A, u*u*(3-2*u)
DIR = {id(S): [W["SW"][0].col[2].copy() for W in S] for S, _ in DATA.values()}; DEN = {v: dense(S) for v, (S, _) in DATA.items()}
nr = len(ROWS); tm_ = bpy.data.meshes.new("trail"); tm_.from_pydata([(0,0,-9)]*(COLS_*nr+8), [], [(c*nr+r, c*nr+r+1, (c+1)*nr+r+1, (c+1)*nr+r) for c in range(COLS_-1) for r in range(nr-1)]+[tuple(COLS_*nr+x for x in f) for f in ((0,1,2,3), (4,5,6,7))])
tc = tm_.color_attributes.new("A", "FLOAT_COLOR", "POINT"); TO = bpy.data.objects.new("trail", tm_); sc.collection.objects.link(TO); tmat = bpy.data.materials.new("trail"); tmat.use_nodes = True; nt = tmat.node_tree; nt.nodes.clear(); tmat.surface_render_method = "BLENDED"; tmat.use_backface_culling = False
nn = lambda t: nt.nodes.new("ShaderNode"+t); vc, em, tr_, mx, ou = nn("VertexColor"), nn("Emission"), nn("BsdfTransparent"), nn("MixShader"), nn("OutputMaterial"); vc.layer_name = "A"; em.inputs[1].default_value = 1.35
nt.links.new(vc.outputs[0], em.inputs[0]); nt.links.new(vc.outputs[1], mx.inputs[0]); nt.links.new(tr_.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0]); tm_.materials.append(tmat); TO.visible_shadow = False
THR = dict(new=CON[3] if len(CON) > 3 else 99, old=OLDC[3])
def trail(ver, i):
    A, sp = DEN[ver]; k0 = min(i*SUBF, len(A)-1); P = np.zeros((COLS_*nr+8, 3)); P[:, 2] = -9; C_ = np.zeros((COLS_*nr+8, 4)); ice, wht = np.array((.18, .55, 1.)), np.array((.92, .98, 1.))
    for c in range(COLS_):
        k_ = k0-c; al = 0 if k_ < 0 else sp[k_]*(1-c/(COLS_-1))**1.6; k_ = max(k_, 0)
        for r, (h, e) in enumerate(zip(ROWS, EDGE)): h = h+(1-h)*.92*(c/(COLS_-1))**.8 if h < 1 else h; P[c*nr+r] = A[k_, :3]+A[k_, 3:]*TIP*h; w_ = e*(1-c/COLS_)**.7; C_[c*nr+r] = (*(ice*(1-w_)+wht*w_), al*(.12+.8*e if e else 0))
    u = (i/FPS-THR[ver]+.03)/.17
    if 0 < u < 1:   # thrust: one thin line of light through the tip
        g_, d = A[k0, :3], A[k0, 3:]; a0, a1 = g_+d*(1.5+3*u), g_+d*(TIP+3.4*min(1, u*3)); w_ = .13*(1-u)
        for q_, n_ in enumerate((np.array((0, 0, 1.)), np.array((1., 0, 0)))): b_ = COLS_*nr+4*q_; P[b_:b_+4] = (a0-n_*w_, a0+n_*w_, a1+n_*w_*.15, a1-n_*w_*.15); C_[b_:b_+4] = (*wht, 0), (*wht, 0), (*wht, .9*(1-u)), (*wht, .9*(1-u))
    tm_.vertices.foreach_set("co", P.astype(np.float32).ravel()); tc.data.foreach_set("color", C_.astype(np.float32).ravel()); tm_.update()
def played(S, con):   # frame list with the game's hit-stop: 0.055 s per hit, 0.1 s on the finisher
    o = []
    for i in range(len(S)): o += [i]*(1+(3 if any(round(c*FPS) == i for c in con[:3]) else 6 if len(con) > 3 and round(con[3]*FPS) == i else 0))
    return o
PLAY = dict(new=played(SN, CON), old=played(OLD, OLDC))
FX = None
if mode in ("fxsheet", "fx", "live"):   # the ice effects (fx.py) instead of the plain trail
    import fx; VIEWS["main"] = ((2.9,-12.6,5.0), 24.5); bg.inputs[0].default_value = (.022,.04,.085,1); ck.inputs["Color1"].default_value = (.035,.045,.065,1); ck.inputs["Color2"].default_value = (.05,.064,.09,1)
    for l_ in bpy.data.lights: l_.energy *= .8; l_.shadow_filter_radius = 3; l_.shadow_maximum_resolution = .02; l_.angle = .02
    bpy.data.objects.remove(TO); FX = fx.Fx(DEN["new"], SUBF, PLAY["new"]+[len(SN)-1]*(8 if E_ else 20), keys, co, E_)
def fxframe(i, view="main"): k_ = FX.play[min(i, len(FX.play)-1)]; place("new", k_); f_ = FOL["new"][min(k_, len(FOL["new"])-1)]; look(view, (f_[0], f_[1]+(3 if view == "side" else 0), 3.0)); bpy.context.view_layer.update(); FX.update(i)
if mode == "fxsheet":   # fxsheet f0,f1,.. [views]: played frames (hit-stop included)
    n = int(os.environ.get("PX", 480)); sc.render.resolution_x, sc.render.resolution_y = n, n*9//16; sc.eevee.taa_render_samples = 6; C = int(os.environ.get("COLS", 4)); fs = [int(x) for x in a[2].split(",")]; rows = []
    for v in (a[3] if len(a) > 3 else "main").split(","):
        for r in range(0, len(fs), C):
            row = []
            for f in fs[r:r+C]: fxframe(f, v); row.append(shot())
            rows.append(np.concatenate(row+[row[0]*0]*(C-len(row)), 1))
    save(np.concatenate(rows[::-1], 0), out+"/fxsheet.png")
elif mode == "live":   # opened in Blender's window (buka_basic_attack.bat): press space to play, scrub the timeline
    sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, len(FX.play)-1; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.sync_mode = "NONE"
    for n_, t_ in zip(("1 tebas turun", "2 sabet naik", "3 putar", "4 tusuk"), FX.tc): sc.timeline_markers.new(n_, frame=round(t_*FPS))
    def live_(sc_, dg=None): fxframe(sc_.frame_current, bpy.context.scene.get("view", "main"))
    bpy.app.handlers.frame_change_pre.append(live_); sc.frame_set(round(FX.tc[-1]*FPS)+6); live_(sc)
    for scr in bpy.data.screens:
        for ar in scr.areas:
            if ar.type == "VIEW_3D": ar.spaces[0].region_3d.view_perspective = "CAMERA"; ar.spaces[0].shading.type = "RENDERED"; ar.spaces[0].overlay.show_overlays = False
elif mode == "fx":   # fx [first last]
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.eevee.taa_render_samples = 6
    if os.environ.get("LAB"): lab = bpy.data.curves.new("lab", "FONT"); lab.size = .2; lab.body = os.environ["LAB"]; lo = bpy.data.objects.new("lab", lab); sc.collection.objects.link(lo); lab.materials.append(mat("lab", (1, 1, 1), emit=1)); lo.parent = co; lo.location = (-3.45, 1.72, -5); lo.visible_shadow = False
    for i in range(int(a[2]) if len(a) > 2 else 0, int(a[3]) if len(a) > 3 else len(FX.play)): fxframe(i, os.environ.get("VIEW", "main")); sc.render.filepath = "%s/f_%04d.png" % (out, i); bpy.ops.render.render(write_still=True)
if mode == "sheet":
    ver = os.environ.get("VER", "new"); n = int(os.environ.get("PX", 300)); sc.render.resolution_x = sc.render.resolution_y = n; sc.eevee.taa_render_samples = 6; ts = [float(x) for x in a[2].split(",")]; vs = (a[3] if len(a) > 3 else "main,side").split(","); C = int(os.environ.get("COLS", 8)); rows = []
    for r in range(0, len(ts), C):
        for v in vs:
            row = []
            for t in ts[r:r+C]: i = round(t*FPS); place(ver, i); trail(ver, i); j = min(i, len(FOL[ver])-1); look(v, (*FOL[ver][j], 2.7)); row.append(shot())
            row += [row[0]*0]*(C-len(row)); rows.append(np.concatenate(row, 1))
    save(np.concatenate(rows[::-1], 0), out+"/sheet.png")
N = max(len(p) for p in PLAY.values())
if mode == "frames":   # frames [first last]: left = in the game now, right = new; top = follow camera, bottom = side
    TW, TH = 640, 400; sc.render.resolution_x, sc.render.resolution_y = TW, TH; sc.eevee.taa_render_samples = 4
    lab = bpy.data.curves.new("lab", "FONT"); lab.size = .2; lo = bpy.data.objects.new("lab", lab); sc.collection.objects.link(lo); lo.parent = co; lab.materials.append(mat("lab", (1, 1, 1), emit=1))
    for i in range(int(a[2]) if len(a) > 2 else 0, int(a[3]) if len(a) > 3 else N):
        T = {}
        for ver in ("old", "new"):
            k_ = PLAY[ver][min(i, len(PLAY[ver])-1)]; place(ver, k_); trail(ver, k_); j = min(k_, len(FOL[ver])-1)
            for v in ("main", "side"):
                look(v, (*FOL[ver][j], 2.9)); lo.location = (-5*.47*36/cam.lens, 5*.27*36/cam.lens, -5); lo.scale = [36/cam.lens]*3; lab.body = "LAMA" if ver == "old" else "BARU"; T[ver, v] = shot("f%s" % (a[2] if len(a) > 2 else ""))
        save(np.concatenate([np.concatenate([T["old", v], T["new", v]], 1) for v in ("side", "main")], 0), "%s/f_%04d.png" % (out, i))
elif mode == "solo":   # solo [first last]: only the new combo, follow camera, large
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.eevee.taa_render_samples = 6
    for i in range(int(a[2]) if len(a) > 2 else 0, int(a[3]) if len(a) > 3 else len(PLAY["new"])):
        k_ = PLAY["new"][min(i, len(PLAY["new"])-1)]; place("new", k_); trail("new", k_); look("main", (*FOL["new"][k_], 3.0)); sc.render.filepath = "%s/f_%04d.png" % (out, i); bpy.ops.render.render(write_still=True)
elif mode == "blend":   # the new motion as keyframes, to scrub in Blender (edit keys.py, not this file)
    bpy.data.objects.remove(TO); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, len(SN)-1; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; O_ = [o for os_ in B.values() for o in os_]+[TA]; last = {}
    for o in O_: o.rotation_mode = "QUATERNION"
    for i in range(len(SN)):
        place("new", i); look("main", (*FOL["new"][i], 2.9)); co.keyframe_insert("location", frame=i)
        for o in O_:
            q = o.rotation_quaternion.copy()
            if o.name in last and q.dot(last[o.name]) < 0: q.negate(); o.rotation_quaternion = q
            last[o.name] = q; o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_quaternion", frame=i)
    for n, t in zip(("1 tebas turun", "2 sabet balik", "3 putar rendah", "4 tusuk"), keys.CONTACT): sc.timeline_markers.new(n, frame=round(t*FPS))
    sc.frame_set(0)
    for scr in bpy.data.screens:
        for ar in scr.areas:
            if ar.type == "VIEW_3D": ar.spaces[0].region_3d.view_perspective = "CAMERA"; ar.spaces[0].shading.type = "MATERIAL"; ar.spaces[0].overlay.show_overlays = False
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=a[2])
