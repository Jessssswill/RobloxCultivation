# Render the ice skill on the wooden mannequin (same FK + Catmull-Rom as SwordCombo). usage: python preview.py outdir [times...]
import sys, os, math, importlib
V4 = "/mnt/project-files/assets/Animations/v4"
sys.path.insert(0, V4); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sim, clip, bpy, bmesh, mathutils
outdir = sys.argv[1]; os.makedirs(outdir, exist_ok=True)
times = [float(x) for x in sys.argv[2:]] or [i / 30 for i in range(int(clip.DUR * 30) + 1)]
LAG = dict(LT=0, RUL=0, LUL=0, RLL=0.01, LLL=0.01, RF=0.015, LF=0.015, UT=0.018, H=0.05, RUA=0.03, LUA=0.04, RLA=0.045, LLA=0.055, RH=0.055, LH=0.06)
keys = []
for k in clip.KEYS:
    d = {"_arr": [k[0], k[1]]}
    if len(k) > 2: d.update(k[2])
    keys.append(d)
C = sim.prep([{"keys": keys, "contact": clip.CONTACT, "dur": clip.DUR}], True)[0]
def pose(t):
    return {j: sim.cf(*[sim.sample(C, j, i, max(0, t - LAG.get(j, 0.03)), True) for i in range(6)]) for j in sim.JOINTS}
def root(t):
    R = clip.ROOT
    for a, b in zip(R, R[1:]):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); u = 1 - (1 - u) ** 2
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return R[-1][1], R[-1][2]
# reuse render_preview's scene by exec'ing its scene part only
src = open(os.path.join(V4, "render_preview.py")).read()
scene_src = src[src.index("# ---------- scene ----------"):src.index("def want(")]
g = dict(globals()); exec(scene_src, g)
bpy = g["bpy"]; scene = g["scene"]; co = g["co"]; mathutils = g["mathutils"]
scene.render.resolution_x, scene.render.resolution_y = 560, 420
g["ground"].scale = (2, 2, 1)
CAM = os.environ.get("CAM", "side")
hist = []
for fi, t in enumerate(times):
    fw, up = root(t)
    tr = pose(t)
    tr["LT"] = sim.T(0, up, -fw) @ tr["LT"]
    W = g["fk"](tr, 0.0)
    for key, ol in g["objs"].items():
        for o in ol: o.matrix_world = g["to_b"](W[key])
    for o in g["SWORD"]: o.matrix_world = g["to_b"](W["grip"])
    # camera: 3/4 front-left, follows the character
    tgt = np.array([0, fw, 2.6 + up])
    off = {"side": np.array([-11.0, -9.0, 4.0]), "front": np.array([-7.0, 9.0, 3.0]), "back": np.array([0.0, -16.0, 5.0])}[CAM]
    co.location = tuple(tgt + off)
    co.rotation_euler = mathutils.Vector(tuple(tgt - np.array(co.location))).to_track_quat("-Z", "Y").to_euler()
    base, tip = g["pt"](W["grip"], (0, -3.0, 0)), g["pt"](W["grip"], (0, -5.0, 0))
    hist.append((base, tip))
    if os.environ.get("TRAIL"): g["set_trail"](hist[-4:])
    scene.render.filepath = os.path.join(outdir, f"f_{fi:04d}_{t:.2f}.png")
    bpy.ops.render.render(write_still=True)
print("done", len(times))
