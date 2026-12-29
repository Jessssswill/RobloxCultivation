"""blender -b --factory-startup -P lihat.py -- <folder game> <png> <mesh:x,y,z>x,y,z[:fov]> ... : foto dekat mesh game satu-satu (kamera > target).
mesh = KOTA: gerbang + pasar lengkap. Variabel LEBAR = lebar foto, KECIL = 4 meniru tekstur dari jauh."""
import sys, json, math, bpy, os
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(A[0] + "/game.blend") as (a, b): b.meshes = a.meshes
js = json.load(open(A[0] + "/pasang.json")); w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.45, .58, .75, 1)
su = bpy.data.lights.new("S", "SUN"); su.energy = 4.5; su.color = (1, .85, .66); so = bpy.data.objects.new("S", su); sc.collection.objects.link(so); so.rotation_euler = Vector((.50, .62, -.60)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("K", bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; cy = sc.cycles; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]
cy.device = "GPU"; cy.samples = 32; cy.use_denoising = True; cy.denoising_use_gpu = True; cy.max_bounces = 3; cy.transparent_max_bounces = 12; W_ = int(os.environ.get('LEBAR', 900)); sc.render.resolution_x = W_; sc.render.resolution_y = W_ * 32 // 45; sc.view_settings.view_transform = "AgX"; cam.data.clip_end = 3000; sc.render.use_persistent_data = True; obs, tadi = [], None
if os.environ.get("KECIL"):      # tiru tekstur yang diperkecil Roblox dari jauh (mip): atlas dirata-rata per kotak k x k
    import numpy as np; k = int(os.environ["KECIL"])
    for im in [i for i in bpy.data.images if i.name.startswith("atlas_")]:
        n = im.size[0]; a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(n // k, k, n // k, k, 4).mean((1, 3)); j = bpy.data.images.new("kecil_" + im.name, n // k, n // k, alpha=True, float_buffer=im.is_float); j.colorspace_settings.name = im.colorspace_settings.name; j.pixels.foreach_set(a.ravel()); j.update(); im.user_remap(j)
for i, q in enumerate(A[2:]):
    nm, k, *f = q.split(":"); c, t = [Vector(map(float, x.split(","))) for x in k.split(">")]; sama = nm == tadi; tadi = nm; [bpy.data.objects.remove(o) for o in obs if not sama]; obs = obs if sama else []
    # KOTA = semua mesh dipasang di tempat aslinya, kamera pakai koordinat kota
    for n, M in [] if sama else js["tempat"] if nm == "KOTA" else [(n, None) for n in nm.split("+")]:
        for me, _ in js["mesh"][n]: o = bpy.data.objects.new(me, bpy.data.meshes[me]); sc.collection.objects.link(o); o.matrix_world = Matrix(M) if M else Matrix(); obs.append(o)
    if nm == "KOTA" and not sama:      # rumput sederhana setinggi tanah place tes, biar kelihatan batas batu dan tanahnya
        me = bpy.data.meshes.new("rumput"); me.from_pydata([(-600, -900, -1), (600, -900, -1), (600, 300, -1), (-600, 300, -1)], [], [(0, 1, 2, 3)]); g = bpy.data.materials.new("rumput"); g.use_nodes = True; nt = g.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = 1; ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = .22; ns.inputs["Detail"].default_value = 8; rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position = .35; rp.color_ramp.elements[0].color = (.075, .105, .032, 1); rp.color_ramp.elements[1].position = .7; rp.color_ramp.elements[1].color = (.15, .185, .07, 1); ge = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(ge.outputs["Position"], ns.inputs["Vector"]); nt.links.new(ns.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Base Color"]); me.materials.append(g); o = bpy.data.objects.new("rumput", me); sc.collection.objects.link(o); obs.append(o)
    cam.location = c; cam.rotation_euler = (t - c).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(float(f[0]) if f else 60); sc.render.filepath = f"{A[1]}_{i}.png"; bpy.ops.render.render(write_still=True)
