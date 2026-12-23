# blender -b --factory-startup --python-exit-code 1 -P export.py [-- truth.json]
#   -> luau/ReplicatedStorage/IceComboAnim.lua     body motion of the four hits + where the effects sit
#   -> VFX/BasicAttack/IceSlash_Pack.fbx           slash sheets (steps of the sweep, then breaking) and the thrust spear
# Each clip = hits 1..n of the choreography from its chain point, followed by its closing move (hit 4: its own recovery).
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Matrix as M, Vector as V
import bake, fx, rig
keys = bake.keys; FPS = 60; SUB = 6; TIP = fx.TIP
OUT = os.path.join(HERE, "../../../luau/ReplicatedStorage/IceComboAnim.lua"); FBX = os.path.normpath(os.path.join(HERE, "../../../../VFX/BasicAttack/IceSlash_Pack.fbx"))
Ci = rig.C.transposed(); D = M(((0, 0, -1), (0, -1, 0), (-1, 0, 0)))      # how a tool sits in the hand, see IceSkill/anim_v3/export.py
CUT = [0]+[round(c*FPS) for c in keys.CHAIN]                               # first frame of each clip in the full combo
full = bake.bake(FPS); clips = [bake.ending(n, FPS) for n in (1, 2, 3)]+[full]
rb = lambda p: (p[0], p[2], -p[1])                                          # Blender -> Roblox
def channels(W, y):
    W = {k: (R, p-V((0, y, 0))) for k, (R, p) in W.items()}; q, hip, hand = rig.transforms(W)
    h = Ci @ hand; e, b = h.col[0], h.col[2]; q["GRIP"] = (M((e, b, e.cross(b))).transposed() @ D.transposed()).to_quaternion()
    q = {k: (v.x, v.y, v.z, v.w) for k, v in q.items()}; q["HIP"] = tuple(hip); return q
ints = lambda L: " ".join("%d" % round(x*10000) for v in L for x in v)
names = [*rig.PARENT, "GRIP", "HIP"]; blocks = []; truth = []; Y0 = []
for n, (S, A) in enumerate(clips):
    f0 = CUT[n]; S = S[f0:]; y = A["pos"][f0:, 1]; Y0.append(float(y[0])); C = [channels(W, float(y[i])) for i, (_, W, _) in enumerate(S)]; body = []
    for k in names:
        L = []
        for c in C:
            v = c[k]; L.append(tuple(-x for x in v) if L and len(v) == 4 and sum(a*b for a, b in zip(L[-1], v)) < 0 else v)
        body.append('\t\t%s = "%s",' % (k, ints(L)))
    body.append('\t\tROOT = "%s",' % ints([(float(v-y[0]),) for v in y])); blocks.append("\t{ N = %d,\n%s\n\t}," % (len(S), "\n".join(body)))
    sw = [(rb(W["SW"][1]-V((0, Y0[n], 0))), rb((W["SW"][1]+W["SW"][0].col[2]*TIP)-V((0, Y0[n], 0)))) for _, W, _ in S]; truth.append([[*a, *b] for a, b in sw])
    sp = np.gradient(y)*FPS; print("CLIP", n+1, "frames", len(S), "root travel %.2f" % (y[-1]-y[0]), "fastest %.1f studs/s" % np.abs(sp).max())
# ---- effects: the arcs come from fx.py, untouched
S = full[0]; p = np.array([tuple(W["SW"][1]) for _, W, _ in S]); d = np.array([tuple(W["SW"][0].col[2]) for _, W, _ in S]); n = (len(S)-1)*SUB+1
def cat(x):       # Catmull-Rom, like the preview
    k = np.arange(n); i = k//SUB; u = ((k % SUB)/SUB)[:, None]; j = np.minimum(i+1, len(x)-1); a, b = np.maximum(i-1, 0), np.minimum(i+2, len(x)-1)
    return .5*(2*x[i]+(x[j]-x[a])*u+(2*x[a]-5*x[i]+4*x[j]-x[b])*u*u+(3*x[i]-x[a]-3*x[j]+x[b])*u**3)
d = cat(d); den = np.concatenate([cat(p), d/np.linalg.norm(d, axis=1)[:, None]], 1)
X = fx.Fx.__new__(fx.Fx); X.A, X.sub, X.C, X.nh = den, SUB, keys.CONTACT, 4; X.tipp = den[:, :3]+den[:, 3:]*TIP; X.arcs()
bpy.ops.wm.read_factory_settings(use_empty=True); mesh = {}
def put(name, P, F, U):      # both sides, centred; remembers centre and size in Roblox axes
    P = np.asarray(P, float); lo, hi = P.min(0), P.max(0); c = (lo+hi)/2; me = bpy.data.meshes.new(name); m = len(P)
    me.from_pydata([tuple(v) for v in np.concatenate([P-c]*2)], [], [tuple(f) for f in F]+[tuple(m+i for i in reversed(f)) for f in F]); uv = me.uv_layers.new(name="UV"); U = np.concatenate([U]*2)
    for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); s = hi-lo; mesh[name] = (rb(c), (s[0], s[2], s[1])); return sum(len(f)-2 for f in me.polygons and [f.vertices for f in me.polygons])
N = 28; R = fx.ROW; tris = 0; hits = []; v = np.linspace(0, 1, R)*.96+.02
for h, A in enumerate(X.arc):
    span = .62 if h == 2 else 1.; steps = (5, 6, 9)[h]; t0, t1 = A["a"]/FPS/SUB-CUT[h]/FPS, A["b"]/FPS/SUB-CUT[h]/FPS; grid = A["P"]-np.array((0, Y0[h], 0))
    def strip(name, head, row):
        global tris
        x = np.linspace(max(0, head-span), head, N); Q = np.stack([[np.interp(x, A["u"], grid[:, r, k]) for k in range(3)] for r in range(R)], 0).transpose(2, 0, 1); Q[..., 2] = np.maximum(Q[..., 2], .16); u = np.clip(1-(head-x)/span, .002, .998)
        F = [(c*R+r, c*R+r+1, (c+1)*R+r+1, (c+1)*R+r) for c in range(N-1) for r in range(R-1)]; tris += put(name, Q.reshape(-1, 3), F, np.stack([np.repeat(u, R), (3-row+np.tile(v, N))/4], 1))
    for k in range(steps): strip("Slash%d_%d" % (h+1, k+1), (k+1)/steps, 0)
    for r in (1, 2, 3): strip("Slash%d_B%d" % (h+1, r), 1., r)
    tt = np.linspace(t0, t1, 13); hd = np.interp((tt+CUT[h]/FPS)*FPS*SUB, A["idx"], A["s"]); ed = []
    for q in np.linspace(.12, .98, 8):
        c = int(q*(fx.COL-1)); a, b = grid[max(c-1, 0), -1], grid[min(c+1, fx.COL-1), -1]; w = (b-a)/np.linalg.norm(b-a); ed.append((float(A["u"][c]), rb(np.maximum(grid[c, -1], (-99, -99, .16))), rb(w)))
    hits.append(dict(t0=t0, t1=t1, steps=steps, head=hd, edge=ed))
for r in range(4):           # two crossed cards, unit size: length along y (forward), 1 wide; scaled in the game
    P, F, U = [], [], []
    for nn in ((1, 0, .25), (-.25, 0, 1)):
        nn = np.array(nn)/np.linalg.norm(nn); b = len(P); y = np.array((0, .5, 0)); P += [-y-nn/2, y-nn/2, y+nn/2, -y+nn/2]; F.append((b, b+1, b+2, b+3)); U += [(.002, (3-r)/4+.004), (.998, (3-r)/4+.004), (.998, (4-r)/4-.004), (.002, (4-r)/4-.004)]
    tris += put("Spear_%d" % (r+1), P, F, np.array(U))
for h in range(4):           # where the blade is and where it goes at contact
    k = round(keys.CONTACT[h]*FPS*SUB); w = X.tipp[k+3]-X.tipp[k-3]; w /= np.linalg.norm(w); g = den[k, :3]-np.array((0, Y0[h], 0)); q = np.clip((5.6-den[k, 1])/max(den[k, 4], .25), 1, TIP); z = float((den[k, :3]+den[k, 3:]*q)[2]) if h < 3 else float(g[2])
    if h == 3: hits.append(dict(t0=keys.CONTACT[3]-.035-CUT[3]/FPS))
    hits[h].update(z=z, cut=rb(w), grip=rb(g), dir=rb(den[k, 3:]))
f3 = lambda v: "Vector3.new(%s)" % ", ".join("%.3f" % x for x in v); L = []
for h in hits:
    L.append("\t{ t0 = %.3f, height = %.2f, cut = %s, grip = %s, dir = %s%s }," % (h["t0"], h["z"], f3(h["cut"]), f3(h["grip"]), f3(h["dir"]), "" if "t1" not in h else ",\n\t\tt1 = %.3f, steps = %d, head = { %s },\n\t\tedge = {\n%s\n\t\t}" % (h["t1"], h["steps"], ", ".join("%.3f" % x for x in h["head"]), "\n".join("\t\t\t{ %.3f, %s, %s }," % (u, f3(a), f3(b)) for u, a, b in h["edge"]))))
ms = "\n".join("\t%s = { %s, %s }," % (k, f3(c), f3(s)) for k, (c, s) in mesh.items())
con = [keys.CONTACT[i]-CUT[i]/FPS for i in range(4)]; ch = [(CUT[i+1]-CUT[i])/FPS for i in range(3)]; print("CONTACT", ["%.4f" % c for c in con], "CHAIN", ["%.4f" % c for c in ch])
lua = """-- ModuleScript: ReplicatedStorage.IceComboAnim  (GENERATED by tools/asset-scripts/IceCombo/export.py, edit keys.py / fx.py there)
-- The four hits of the ice sword's basic attack, each followed by its closing move: %d fps, plain numbers x 10000.
-- Joints and GRIP = quaternion x y z w; HIP = Root joint offset in studs; ROOT = studs forward since the start of the clip.
-- A clip starts on the pose the previous one has at its chain point, so chained hits run on without a jump.
-- FX = where the effects sit (studs, from the ground point under the root at the start of the clip; -Z is forward),
-- MESH = centre and size of each mesh in ReplicatedStorage.IceSlashAssets, same space.
local FPS = %d
local RAW = {
%s
}
""" % (FPS, FPS, "\n".join(blocks)) + open(os.path.join(HERE, "reader.lua"), encoding="utf8").read().replace("--FX--", "\n".join(L)).replace("--MESH--", ms)
open(OUT, "w", encoding="utf8", newline="\n").write(lua); print("EXPORT", len(lua), "bytes; meshes", len(mesh), "tris", tris)
for o in bpy.context.scene.objects: o.select_set(True)
bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", bake_space_transform=True); print("FBX", os.path.getsize(FBX))
if "--" in sys.argv: json.dump(truth, open(sys.argv[sys.argv.index("--")+1], "w"))
