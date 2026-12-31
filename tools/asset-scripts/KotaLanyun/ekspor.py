"""blender -b --factory-startup -P ekspor.py -- <folder game>
game.blend + pasang.json -> 3 file GLB siap upload (polos, tekstur di-upload terpisah) + pasang_data.lua buat pasang_studio.lua.
1 unit = 1 stud. Arah: Blender (x, y, z) -> Roblox (-x, z, y)."""
import sys, os, json, math, bpy, bmesh
from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
with bpy.data.libraries.load(OUT + "/game.blend") as (a, b): b.meshes = a.meshes
js = json.load(open(OUT + "/pasang.json"))
PAKET = {"Lanyun_Toko": ["Toko_A", "Toko_B", "Toko_C", "Toko_D"], "Lanyun_Bangunan": ["Gerbang", "Cincin_1", "Tembok_Kota", "Paviliun", "Rumah_12", "Rumah_15", "JembatanLengkung", "Papan_Nama"]}
PAKET["Lanyun_Pelataran"] = ["Pelataran_Lantai", "Pelataran_Tepi", "Pelataran_Pagar", "Air_Pelataran", "Kepala_Kanal", "Tiang_Cincin", "Pinus_A", "Pinus_B", "Semak", "Pot_Ginkgo", "LampuBatu"]      # ginkgo ikut di sini karena batangnya ganti tekstur, lampu karena atapnya dibikin ulang
PAKET["Lanyun_Tangga"] = [g for g in js["mesh"] if g.startswith(("Tangga_", "Naga_", "Cincin_Bordes", "Tembok_Teras", "Tiang_Teras", "Pancuran_", "Rumah_Air", "Kolam_", "Air_Tangga", "Air_Rumah", "Air_Kolam"))]      # tangga besar + tembok teras (tangga.py)
PAKET["Lanyun_Plaza"] = [g for g in js["mesh"] if g.startswith(("Plaza_", "Balai_Samping"))]      # plaza (plaza.py)
PAKET["Lanyun_Properti"] = [g for g in js["mesh"] if g not in sum(PAKET.values(), [])]
def segitiga(me):      # Roblox minta tangent, dan Blender cuma bisa ngitung tangent buat segitiga/segi empat
    if max(len(p.vertices) for p in me.polygons) < 5: return
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free()
polos = bpy.data.materials.new("polos"); L = ["-- dibikin ekspor.py, jangan diedit tangan", "return {", "mesh = { -- nama = {tengah x,y,z, ukuran x,y,z, segitiga} (arah Roblox)"]; tot = 0
for nm, gs in PAKET.items():
    obs = []
    for g in gs:
        for n, t in js["mesh"][g]:
            me = bpy.data.meshes[n]; segitiga(me); me.materials.clear(); me.materials.append(polos); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); obs.append(o)
            v = [me.vertices[i].co for i in {i for p in me.polygons for i in p.vertices}]; lo = [min(q[i] for q in v) for i in range(3)]; hi = [max(q[i] for q in v) for i in range(3)]; c = [(a + b) / 2 for a, b in zip(lo, hi)]; s = [b - a for a, b in zip(lo, hi)]; tot += t
            L.append(f'["{n}"]={{{-c[0]:.3f},{c[2]:.3f},{c[1]:.3f},{s[0]:.3f},{s[2]:.3f},{s[1]:.3f},{t}}},')
    f = f"{OUT}/{nm}.glb"; bpy.ops.export_scene.gltf(filepath=f, export_format="GLB", export_yup=True, export_normals=True, export_tangents=True, export_texcoords=True, export_materials="PLACEHOLDER", export_animations=False, export_apply=False)
    print(nm, len(obs), "mesh", os.path.getsize(f) // 1024, "KB"); [bpy.data.objects.remove(o) for o in obs]
L += ["},", "tempat = { -- {grup, x, y, z, putar derajat, skala} (arah Roblox)"]
for g, M in js["tempat"]: M = Matrix(M); p, q, s = M.decompose(); L.append(f'{{"{g}",{-p.x:.3f},{p.z:.3f},{p.y:.3f},{math.degrees(q.to_euler().z):.3f},{s.x:.4f}}},')
open(OUT + "/pasang_data.lua", "w", newline="\n").write("\n".join(L + ["}}"]) + "\n"); print("segitiga unik", tot, "| dipasang", len(js["tempat"]))
