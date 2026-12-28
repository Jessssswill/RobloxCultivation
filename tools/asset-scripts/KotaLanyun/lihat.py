"""blender -b --factory-startup -P lihat.py -- <folder game> <png> <mesh:x,y,z>x,y,z[:fov]> ... : foto dekat mesh game satu-satu (kamera > target)."""
import sys, json, math, bpy, os
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(A[0] + "/game.blend") as (a, b): b.meshes = a.meshes
js = json.load(open(A[0] + "/pasang.json")); w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.45, .58, .75, 1)
su = bpy.data.lights.new("S", "SUN"); su.energy = 4.5; su.color = (1, .85, .66); so = bpy.data.objects.new("S", su); sc.collection.objects.link(so); so.rotation_euler = Vector((.50, .62, -.60)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("K", bpy.data.cameras.new("K")); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = "CYCLES"; cy = sc.cycles; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(x, "use", x.type == "OPTIX") for x in pr.devices]
cy.device = "GPU"; cy.samples = 32; cy.use_denoising = True; cy.max_bounces = 3; cy.transparent_max_bounces = 12; sc.render.resolution_x = 900; sc.render.resolution_y = 640; sc.view_settings.view_transform = "AgX"; cam.data.clip_end = 3000
for i, q in enumerate(A[2:]):
    nm, k, *f = q.split(":"); c, t = [Vector(map(float, x.split(","))) for x in k.split(">")]; obs = []
    for n in nm.split("+"):
        for me, _ in js["mesh"][n]: o = bpy.data.objects.new(me, bpy.data.meshes[me]); sc.collection.objects.link(o); obs.append(o)
    cam.location = c; cam.rotation_euler = (t - c).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(float(f[0]) if f else 60); sc.render.filepath = f"{A[1]}_{i}.png"; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in obs]
