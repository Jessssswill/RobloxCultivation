# ColorLit: the light of the approved front render (preview_game/cmp_full.png) baked into the colour map, because a plain TextureID in Roblox
# has no metal, gloss or glow. Same UVs as SkySword_v10_Color, so it drops onto the uploaded mesh.
# blender -b --factory-startup -P game_lit.py
import bpy, bmesh, math, os
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+"/game"; SIZE, SS, SPP = 1024, 1, 64   # SS 2 fills the 4 GB of the laptop GPU; keep to one Blender at a time
bpy.ops.wm.open_mainfile(filepath=OUT+"/SkySword_v10_game.blend"); sc = bpy.context.scene; S, T = bpy.data.objects["Sword"], bpy.data.objects["Tassel"]
for o in [o for o in bpy.data.objects if o not in (S,T)]: bpy.data.objects.remove(o)
T.parent = None; T.modifiers.clear(); K = 6.0/(5.35+1.406)
# "front" view: pose, lights and studio HDRI of cmp_full.png / sky_sword_v10.py (the engraved panel stays blue; the hero lights bleach it)
S.matrix_world = Matrix.Rotation(math.pi/2,4,"Y")@Matrix.Scale(1/K,4)
T.matrix_world = S.matrix_world                                                # stays in its own place; only its light matters
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); ev = nt.nodes.new("ShaderNodeTexEnvironment")
ev.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource("DATAFILES", path="studiolights/world"),"studio.exr")); nt.links.new(ev.outputs[0],bg.inputs[0]); bg.inputs[1].default_value = .85
def area(p, t, size, e, c=(1,1,1)): l = bpy.data.lights.new("a","AREA"); l.size = size; l.energy = e; l.color = c; o = bpy.data.objects.new("light", l); o.location = p; o.rotation_euler = (Vector(p)-Vector(t)).to_track_quat("Z","Y").to_euler(); sc.collection.objects.link(o)
area((1,-6,4),(1,0,0),4,170); area((-3,-4,-3),(1,0,0),4,70,(.5,.72,1)); area((5,3,3),(2,0,0),3,120,(.6,.82,1))
c = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", c); sc.collection.objects.link(cam); cam.location = (1.2,-12,1.2); cam.rotation_euler = (Vector((1.2,-12,1.2))-Vector((1.2,0,0))).to_track_quat("Z","Y").to_euler(); sc.camera = cam
# The blade panel is doubled in the uploaded mesh: a plain sheet .009 above the engraved one hides the pattern and the glowing diamonds.
# Bake without the plain sheet, then paint() copies the engraved strips onto its texels (same place on the blade).
bm = bmesh.new(); bm.from_mesh(S.data); bm.faces.ensure_lookup_table(); lay = bm.loops.layers.uv["UV"]
def strip(f): return sum(l[lay].uv.x for l in f.loops)/len(f.loops)*1024
flat = [f for f in bm.faces if f.normal.y < -.99 and f.calc_center_median().y < 0 and f.calc_area() > .001 and f.calc_center_median().z > 1]
sets = {}
for f in flat:
    u = strip(f); k = "out0" if 240 < u < 295 else "out1" if 322 < u < 372 else "in0" if 148 < u < 205 else "in1" if 35 < u < 75 else None
    if k: sets.setdefault(k, []).extend((l.vert.co.x, l.vert.co.z, l[lay].uv.x, l[lay].uv.y) for l in f.loops)
print("INFO strips", {k: len(v) for k, v in sets.items()}); np.savez(OUT+"/lit_strips.npz", **{k: np.array(v, np.float64) for k, v in sets.items()})
gone = [f for f in bm.faces if abs(f.normal.y) > .99 and (240 < strip(f) < 295 or 322 < strip(f) < 372) and f.calc_area() > .001 and f.calc_center_median().z > 1]
print("INFO removed", len(gone)); bmesh.ops.delete(bm, geom=gone, context="FACES"); bm.to_mesh(S.data); bm.free()
# the two faces share their texels: only the one that looks at the camera may write
uv = S.data.uv_layers["UV"].data; back = 0
for p in S.data.polygons:
    if p.center.y > 0:
        back += 1
        for l in p.loop_indices: uv[l].uv.x += 2
print("INFO back faces", back, "of", len(S.data.polygons))
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; sc.cycles.sample_clamp_indirect = 4; sc.view_settings.view_transform = "Standard"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX","CUDA","HIP","ONEAPI"):
        try: pr.compute_device_type = t; pr.get_devices(); d = [x for x in pr.devices if x.type == t]
        except TypeError: continue
        if d:
            for x in pr.devices: x.use = x.type == t
            sc.cycles.device = "GPU"; print("INFO", t); break
except Exception as e: print("INFO cpu", e)
N_ = SIZE*SS; m = S.data.materials[0]; tn = m.node_tree.nodes.new("ShaderNodeTexImage"); m.node_tree.nodes.active = tn
def bake(o, view):
    im = bpy.data.images.new("lit", N_, N_, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.generated_color = (0,0,0,0); tn.image = im
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    sc.render.bake.view_from = view; sc.render.bake.margin = 0; sc.render.bake.use_selected_to_active = False
    bpy.ops.object.bake(type="COMBINED", use_clear=True); p = np.empty(N_*N_*4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); return np.nan_to_num(p.reshape(N_,N_,4))
for VIEW in ("ACTIVE_CAMERA","ABOVE_SURFACE"):
    acc = np.zeros((N_,N_,3), np.float32); ok = np.zeros((N_,N_), bool)
    for o in (S, T):
        p = bake(o, VIEW); k = p[...,3] > .5; acc[k] = p[...,:3][k]; ok |= k
    print("INFO", VIEW, "cover %.2f mean %s" % (ok.mean(), acc[ok].mean(0)))
    np.savez(OUT+"/lit_"+VIEW+".npz", c=acc.astype(np.float16), ok=ok)
exec(open(HERE+"/game_lit_paint.py", encoding="utf-8").read())
