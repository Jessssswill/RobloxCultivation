# Blender look-dev still of the ice lotus bloom (approximation of the Roblox effect, for direction only).
# usage: python lookdev.py out.png [t]
import sys, os, math, random
V4 = "/mnt/project-files/assets/Animations/v4"; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V4); sys.path.insert(0, HERE)
import numpy as np, sim, clip, bpy, bmesh, mathutils
out = sys.argv[1]; T = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
random.seed(4)
LAG = dict(LT=0, RUL=0, LUL=0, RLL=0.01, LLL=0.01, RF=0.015, LF=0.015, UT=0.018, H=0.05, RUA=0.03, LUA=0.04, RLA=0.045, LLA=0.055, RH=0.055, LH=0.06)
keys = []
for k in clip.KEYS:
    d = {"_arr": [k[0], k[1]]}
    if len(k) > 2: d.update(k[2])
    keys.append(d)
Cc = sim.prep([{"keys": keys, "contact": clip.CONTACT, "dur": clip.DUR}], True)[0]
src = open(os.path.join(V4, "render_preview.py")).read()
g = dict(globals()); exec(src[src.index("# ---------- scene ----------"):src.index("def want(")], g)
scene = g["scene"]; co = g["co"]
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.cycles.samples = 48
g["ground"].scale = (3, 3, 1)
# dark domain: navy world, dark glossy ice floor
bg = scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.01, 0.015, 0.035, 1); bg.inputs[1].default_value = 1
gm = g["ground"].data.materials[0]; b = gm.node_tree.nodes["Principled BSDF"]
for l in list(gm.node_tree.links):
    if l.to_socket == b.inputs["Base Color"]: gm.node_tree.links.remove(l)
b.inputs["Base Color"].default_value = (0.02, 0.03, 0.06, 1); b.inputs["Roughness"].default_value = 0.25
for o in bpy.data.objects:
    if o.type == "LIGHT": o.data.energy *= 0.08
# pose the mannequin
tr = {j: sim.cf(*[sim.sample(Cc, j, i, max(0, T - LAG.get(j, .03)), True) for i in range(6)]) for j in sim.JOINTS}
W = g["fk"](tr, 0.0)
for key, ol in g["objs"].items():
    for o in ol: o.matrix_world = g["to_b"](W[key])
for o in g["SWORD"]: o.matrix_world = g["to_b"](W["grip"])
# rim light on him
rim = bpy.data.lights.new("rim", "AREA"); rim.energy = 400; rim.color = (0.6, 0.85, 1); rim.size = 3
ro = bpy.data.objects.new("rim", rim); ro.location = (0, 6, 6); scene.collection.objects.link(ro)
ro.rotation_euler = mathutils.Vector((0, -6, -4)).to_track_quat("-Z", "Y").to_euler()

def img_mat(name, path, color, strength, alpha_mult=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tp = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(path)
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = alpha_mult
    cm = nt.nodes.new("ShaderNodeMixRGB"); cm.blend_type = "MULTIPLY"; cm.inputs[0].default_value = 1; cm.inputs[2].default_value = (*color, 1)
    nt.links.new(im.outputs["Color"], cm.inputs[1]); nt.links.new(cm.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = strength
    nt.links.new(im.outputs["Alpha"], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(tp.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m
def plane(name, size, z, mat):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); p = bpy.context.active_object; p.name = name; p.data.materials.append(mat); return p
VFX = "/mnt/project-files/assets/VFX/textures_v1"; TX = os.path.join(HERE, "textures")
plane("formation", 34, 0.03, img_mat("form", os.path.join(VFX, "formation_Ice.png"), (0.7, 0.9, 1), 3.0, 0.9))
plane("frost", 26, 0.05, img_mat("frost", os.path.join(VFX, "frost_ground.png"), (0.8, 0.95, 1), 2.0, 0.8))
# crystals: import the FBX meshes
def load(name):
    bpy.ops.import_scene.fbx(filepath=os.path.join(HERE, "meshes", name + ".fbx"))
    o = bpy.context.selected_objects[0]; o.select_set(False); return o
templ = [load(n) for n in ("IceCrystalA", "IceCrystalB", "IceCrystalC")]
for t in templ: t.hide_render = True; t.location = (999, 0, 0)
glass = bpy.data.materials.new("glass"); glass.use_nodes = True
bb = glass.node_tree.nodes["Principled BSDF"]; bb.inputs["Base Color"].default_value = (0.45, 0.75, 1, 1)
bb.inputs["Transmission Weight"].default_value = 0.85; bb.inputs["Roughness"].default_value = 0.08; bb.inputs["IOR"].default_value = 1.31
bb.inputs["Emission Color"].default_value = (0.35, 0.7, 1, 1); bb.inputs["Emission Strength"].default_value = 0.25
heart = bpy.data.materials.new("heart"); heart.use_nodes = True; hb = heart.node_tree.nodes["Principled BSDF"]
hb.inputs["Emission Color"].default_value = (0.4, 0.8, 1, 1); hb.inputs["Emission Strength"].default_value = 2.5; hb.inputs["Alpha"].default_value = 0.6
def crystal(base_loc, up, length, width):
    t = random.choice(templ)
    for mat, s, L in ((FACET, 1.0, 1.0),):
        o = t.copy(); o.data = t.data.copy(); scene.collection.objects.link(o); o.hide_render = False
        o.data.materials.clear(); o.data.materials.append(mat)
        # template bbox: width ~0.32 x 0.32, height 1 (Roblox: MeshPart.Size scales the bbox)
        dims = o.dimensions
        q = mathutils.Vector(up).to_track_quat("Z", "Y")
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q
        k = width * s / max(dims.x, 1e-6)
        o.scale = (k, k, length * L / max(dims.z, 1e-6))
        o.rotation_quaternion = q @ mathutils.Quaternion((0, 0, 1), random.uniform(0, 6.28))
        o.location = base_loc
FACET = img_mat("facet", os.path.join(TX, "crystal_facet.png"), (1, 1, 1), 1.5, 0.9)
center = np.array([0.0, 0.0, 0.0])
RINGS = [(7, 3.0, 7.5, 0.9, 26), (10, 5.6, 12, 1.2, 44), (13, 8.8, 9.5, 1.0, 64)]
for ri, (n, r, L, w, tilt) in enumerate(RINGS):
    for i in range(n):
        yaw = i / n * 2 * math.pi + (ri + 1) * 0.35 + random.uniform(-0.07, 0.07)
        out_ = np.array([math.sin(yaw), math.cos(yaw), 0]); rr = r * random.uniform(0.9, 1.1)
        tl = math.radians(tilt + random.uniform(-6, 6))
        up = out_ * math.sin(tl) + np.array([0, 0, 1]) * math.cos(tl)
        crystal(tuple(center + out_ * rr), tuple(up), L * random.uniform(0.85, 1.15), w)
        side = np.array([math.cos(yaw), -math.sin(yaw), 0])
        for sgn in ((-1, 1) if ri == 1 else ()):
            up2 = up + side * sgn * 0.45 + out_ * 0.2; up2 = up2 / np.linalg.norm(up2)
            crystal(tuple(center + out_ * rr + side * sgn * w * 0.6), tuple(up2), L * random.uniform(0.35, 0.55), w * 0.6)
for i in range(8):
    yaw = i / 8 * 2 * math.pi + math.pi / 8; out_ = np.array([math.sin(yaw), math.cos(yaw), 0])
    for k in range(1, 5):
        d = 11 + k * 15 / 4; tl = math.radians(30 + random.uniform(0, 15))
        up = out_ * math.sin(tl) + np.array([0, 0, 1]) * math.cos(tl)
        crystal(tuple(out_ * d), tuple(up), 4.5 - k * 0.6, 0.6 - k * 0.07)
# shock ring
ring = load("IceRing"); ring.hide_render = False; ring.data.materials.clear()
ring.data.materials.append(img_mat("ringm", os.path.join(TX, "ring_grad.png"), (0.85, 0.95, 1), 4.0))
ring.scale = (19, 19, 19); ring.location = (0, 0, 0.25)
light = bpy.data.lights.new("core", "POINT"); light.energy = 2500; light.color = (0.5, 0.8, 1)
lo = bpy.data.objects.new("core", light); lo.location = (0, 0, 3); scene.collection.objects.link(lo)
# camera: low 3/4 hero angle
co.location = (-15, 19, 9); co.data.lens = 26
co.rotation_euler = mathutils.Vector((17, -21, 0.5)).to_track_quat("-Z", "Y").to_euler()
co.rotation_euler = mathutils.Vector((15, -19, -6.5)).to_track_quat("-Z", "Y").to_euler()
# bloom via compositor glare
scene.use_nodes = True if hasattr(scene, "use_nodes") else None
try:
    tree = scene.compositing_node_group or bpy.data.node_groups.new("comp", "CompositorNodeTree")
    scene.compositing_node_group = tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers"); gl = tree.nodes.new("CompositorNodeGlare")
    outn = tree.nodes.new("NodeGroupOutput"); tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    try: gl.glare_type = "BLOOM"
    except Exception: pass
    for nm, v in (("Threshold", 1.0), ("Strength", 0.5), ("Size", 0.7)):
        if nm in gl.inputs: gl.inputs[nm].default_value = v
    tree.links.new(rl.outputs["Image"], gl.inputs["Image"]); tree.links.new(gl.outputs["Image"], outn.inputs[0])
except Exception as e:
    print("compositor skipped:", e)
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("rendered", out)
