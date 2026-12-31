"""blender -b --factory-startup -P shoot.py -- <folder keluar> <lebar> <sampel> <view,view> [blend]
Simpan warna linear + posisi dunia (.npy), kabut dan langit digambar belakangan di post.py (cepet diulang)."""
import sys, os, time, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from city import *
A = sys.argv[sys.argv.index("--") + 1:]; out, W, SP, views = A[0], int(A[1]), int(A[2]), A[3].split(","); os.makedirs(out, exist_ok=True)
t0 = time.time(); build(); sc = bpy.context.scene
if os.environ.get("GAME"):      # ganti gerbang + pasar sama mesh game (hasil game.py), sisanya tetap versi detail
    g = os.environ["GAME"]; dekat = lambda o: any(math.hypot(o.matrix_world.translation.x - x, o.matrix_world.translation.y - y) < 14 for x, y, _ in POHON); bpy.context.view_layer.update(); asal = {me.name: n for n, me in MESH.items()}
    for o in [o for o in sc.objects if o.users_collection[0].name in ("Pasar", "Gerbang", "Tangga", "Plaza") or (dekat(o) and o.name.startswith(("PotPohon", "TanahPot", "Batang_ginkgo", "Daun_ginkgo")))]: COUNT[asal[o.data.name]] -= 1; bpy.data.objects.remove(o)
    for o in [o for o in sc.objects if o.matrix_world.translation.y < -349 and abs(o.matrix_world.translation.x) < 131 and o.name.startswith(("PelataranAwal", "LisAwal", "CincinLantai", "JalanMasuk", "LampuBatu", "Daun_semak", "Batang_pinus", "Daun_pinus"))] + [o for o in sc.objects if o.name.startswith("JalanMasuk")]: COUNT[asal[o.data.name]] -= 1; bpy.data.objects.remove(o)      # pelataran rev 0 diganti versi game (pelataran.py)
    for o in [o for o in sc.objects if 40 < abs(o.matrix_world.translation.x) < 160 and -76 < o.matrix_world.translation.y < -22 and o.matrix_world.translation.z < 9 and o.name.startswith(("Daun_semak", "Batu", "Karang", "Daun_", "Batang_", "Rock", "Kerikil", "Bongkah"))]: COUNT[asal[o.data.name]] -= 1; bpy.data.objects.remove(o)      # semak dan batu rev 0 di kolam teras
    besar = [(-38, 6), (38, 6), (-58, 106), (58, 106), (-112, 6), (112, 8), (-104, 112), (106, 112)]
    for o in [o for o in sc.objects if 20 < o.matrix_world.translation.z < 45 and (o.name.startswith("Orang_") and -21 < o.matrix_world.translation.y < 128 or o.name.startswith(("PotBesar", "TanahBesar", "Batang_ginkgo", "Daun_ginkgo", "Daun_semak")) and any(math.hypot(o.matrix_world.translation.x - x, o.matrix_world.translation.y - y) < 9 for x, y in besar))]: COUNT[asal[o.data.name]] -= 1; bpy.data.objects.remove(o)      # pot dan orang rev 0 di plaza
    with bpy.data.libraries.load(f"{g}/game.blend") as (a, b): b.meshes = a.meshes
    js = json.load(open(f"{g}/pasang.json")); ng = 0
    for n, M in js["tempat"]:
        for me_, t in js["mesh"][n]: o = bpy.data.objects.new(me_, bpy.data.meshes[me_]); coll("Game").objects.link(o); o.matrix_world = Matrix(M); ng += t
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()      # orang di plaza versi game: kakinya nempel ke permukaan di bawahnya
    for i, (x, y, r) in enumerate(((3.1, 8, 180), (-1.5, 3, 170), (16, -13, 60), (18.5, -12, -120), (-14.2, 34.6, 200), (-11.4, 33.4, 20), (5, 42.6, 180), (-9.5, 47.5, 215), (10.5, 62, 120), (-71, 60.5, 0), (-71, 49, 180), (-49, 40, 300), (-46, 42, 310), (-90, 27, 350), (71, 56, 180), (58, 47, 300), (99, 62, 80), (103, 49, 95), (-104, 63, 270), (-101.5, 65, 255), (68, 13.8, 180), (-72, 13.8, 180), (33, 80, 140), (-30, 96, 30), (-4, 95, 180), (44, 5, 100), (-96, 5, 80))):
        h = sc.ray_cast(dg, Vector((x, y, 40)), Vector((0, 0, -1)));
        if h[0]: put(f"Orang_{i % 4}", T(x, y, h[1].z, r), "Orang")
    print(f"BANGUN GAME: {len(coll('Game').objects)} objek, {ng:,} segitiga")
tot = sum(tris(MESH[n]) * c for n, c in COUNT.items()); print(f"BANGUN {time.time()-t0:.0f}s | modul unik {len(COUNT)} | dipasang {sum(COUNT.values())} | segitiga unik {sum(tris(MESH[n]) for n in COUNT):,} | total {tot:,}")
json.dump({n: dict(n=c, tris=tris(MESH[n]), mats=[m.name for m in MESH[n].materials]) for n, c in COUNT.items()}, open(f"{out}/modul.json", "w"), indent=0, ensure_ascii=False)
VIEW = {  # kamera, target, fov vertikal (Roblox = 70)
 "mulai": ((0, -405, 9.5), (0, -300, 23), 62), "udara": ((-150, -560, 250), (14, 0, 62), 46), "pasar": ((-14, -302, 12), (4, -200, 20), 66), "plaza": ((-13, 13, P1 + 17), (3, 150, P1 + 36), 66),
 "tangga": ((-17, -116, 15), (3, -20, 34), 66), "atap": ((-46, 150, 74), (-20, 176, 79), 45), "cincin": ((-96, 118, P2 + 52), (16, 300, 128), 64), "toko": ((10, -268, 9), (-32, -245, 16), 58), "belakang": ((-14, 412, 13), (0, 262, 78), 70), "naga": ((-7, -88, 13), (0, -58, 9), 60), "atas": ((0, 5, 900), (.1, 5, 0), 46), "samping": ((-60, 20, P1 + 8), (126, 60, P1 + 16), 60), "jembatan": ((0, -232, 24), (0, -60, 34), 64), "siku": ((-12, -262, 15), (-30, -250, 21.5), 44), "dekat": ((-15.5, -241, 6.5), (-34, -243, 13), 70), "malam": ((-14, -302, 12), (4, -200, 20), 66),
 "pulau": ((-64, -474, 60), (6, -378, 0), 50), "kolam": ((30, -352.5, 7.5), (2, -384, 2.5), 58), "sumber": ((2.4, -325.5, 4.8), (-.3, -338, 2.2), 52), "datang": ((0, -452, 9), (0, -340, 17), 58), "tiang": ((10, -386, 6.5), (24, -376, 9), 62), "malam2": ((0, -418, 12), (0, -330, 17), 62),
 "tangga2": ((-1.2, -99, 7.2), (0, -30, 21), 64), "bordes": ((13, -55, 18.5), (-1.5, -33, 26), 66), "kolam2": ((66, -84, 7), (92, -20, 14), 66), "udara2": ((-92, -190, 92), (6, -30, 14), 48), "punggung": ((-10, 2, P1 + 7), (2, -44, P1 - 1), 66), "altar": ((-25, 17, P1 + 9), (6, 62, P1 + 10), 62), "arena": ((-27, 45, P1 + 13), (-84, 60, P1 + 7), 60), "formasi": ((40, 24, P1 + 13), (80, 64, P1 + 6), 62), "balai2": ((-98, 27, P1 + 7), (-128, 62, P1 + 18), 66), "lewat": ((-4.5, -26, P1 + 9), (1, 56, P1 + 17), 68), "udara3": ((-140, -126, 188), (0, 60, 18), 48), "malam4": ((40, 24, P1 + 13), (80, 64, P1 + 6), 62), "malam5": ((-4, 7, P1 + 8), (3, 110, P1 + 27), 66),
 "malam3": ((-14, -112, 7.5), (0, -20, 24), 62)}
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
tc = w.node_tree.nodes.new("ShaderNodeTexCoord"); sp = w.node_tree.nodes.new("ShaderNodeSeparateXYZ"); r = w.node_tree.nodes.new("ShaderNodeValToRGB"); w.node_tree.links.new(tc.outputs["Generated"], sp.inputs[0]); w.node_tree.links.new(sp.outputs[2], r.inputs[0]); w.node_tree.links.new(r.outputs[0], bg.inputs[0])
r.color_ramp.elements[0].color = (.95, .80, .62, 1); r.color_ramp.elements[0].position = 0; r.color_ramp.elements[1].color = (.22, .42, .68, 1); r.color_ramp.elements[1].position = .55; bg.inputs[1].default_value = 1.15
su = bpy.data.lights.new("Matahari", "SUN"); su.energy = 5.2; su.color = (1, .83, .62); su.angle = .02; so = bpy.data.objects.new("Matahari", su); sc.collection.objects.link(so); so.rotation_euler = Vector((.50, .52, -.69)).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 5000; cam.data.sensor_fit = "VERTICAL"
if len(A) > 4: bpy.ops.wm.save_as_mainfile(filepath=A[4], compress=True); print("BLEND", A[4])
sc.render.engine = "CYCLES"; cy = sc.cycles; pr = bpy.context.preferences.addons["cycles"].preferences
for d in ("OPTIX", "CUDA"):
    try: pr.compute_device_type = d; pr.get_devices(); [setattr(x, "use", x.type == d) for x in pr.devices]; cy.device = "GPU"; break
    except Exception as e: print(d, e)
cy.samples = SP; cy.use_adaptive_sampling = True; cy.use_denoising = True; cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 10; cy.sample_clamp_indirect = 4; sc.render.use_persistent_data = True
sc.render.resolution_x = W; sc.render.resolution_y = W * 9 // 16; sc.render.film_transparent = True; sc.view_settings.view_transform = "Raw"
sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_mode = "RGBA"; sc.render.image_settings.color_depth = "32"
pm = bpy.data.materials.new("POS"); pm.use_nodes = True; nt = pm.node_tree; nt.nodes.clear(); g = nt.nodes.new("ShaderNodeNewGeometry"); e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(g.outputs["Position"], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
def menyala(nm, terang, kamera):      # nerangin sekitar pakai "terang", tapi kamera cuma lihat "kamera" biar warnanya nggak gosong jadi putih
    nt = bpy.data.materials[nm].node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); lp = nt.nodes.new("ShaderNodeLightPath"); m = nt.nodes.new("ShaderNodeMapRange"); m.inputs[3].default_value = terang; m.inputs[4].default_value = kamera
    nt.links.new(lp.outputs["Is Camera Ray"], m.inputs[0]); nt.links.new(m.outputs[0], p.inputs["Emission Strength"])
def terang_game(m): nt = m.node_tree; lp = nt.nodes.new("ShaderNodeLightPath"); r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value = 26; r.inputs[4].default_value = 2.8; nt.links.new(lp.outputs["Is Camera Ray"], r.inputs[0]); nt.links.new(r.outputs[0], nt.nodes["NYALA"].inputs[1])
def load(p): im = bpy.data.images.load(p); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[::-1].copy(); bpy.data.images.remove(im); os.remove(p); return a
views.sort(key=lambda v: v.startswith("malam"))      # malam ngubah lampu, jadi selalu paling akhir
for v in views:
    t = time.time(); c, tg, fov = VIEW[v]; cam.location = c; cam.rotation_euler = (Vector(tg) - Vector(c)).to_track_quat("-Z", "Y").to_euler(); cam.data.angle_y = math.radians(fov)
    if v == "atas": cam.rotation_euler = (0, 0, math.pi / 2)      # denah: titik mulai di kiri, Cincin Langit di kanan
    for o in sc.objects:
        if o.name.startswith(("Karst", "Batang_pinus", "Daun_pinus")): o.hide_render = v == "atas"
    cam.data.type = "ORTHO" if v == "atas" else "PERSP"; cam.data.ortho_scale = 530
    if v.startswith("malam") and su.energy > 1: su.energy = .5; su.color = (.45, .6, 1); bg.inputs[1].default_value = .10; menyala("glow", 26, 2.6); menyala("paper", 5, 1.5); [terang_game(m) for m in bpy.data.materials if m.name.startswith("G_atlas")]
    sc.render.filepath = f"{out}/{v}_c.exr"; bpy.ops.render.render(write_still=True); C = load(sc.render.filepath)
    bpy.context.view_layer.material_override = pm; cy.samples = 1; cy.use_denoising = False; sc.render.resolution_percentage = 200; sc.render.filepath = f"{out}/{v}_p.exr"; bpy.ops.render.render(write_still=True); P = load(sc.render.filepath); bpy.context.view_layer.material_override = None; sc.render.resolution_percentage = 100; cy.samples = SP; cy.use_denoising = True
    np.savez_compressed(f"{out}/{v}.npz", c=C.astype(np.float16), p=P.astype(np.float32)[..., :4], cam=np.array(cam.matrix_world), fov=fov); print(f"VIEW {v} {time.time()-t:.0f}s", flush=True)
