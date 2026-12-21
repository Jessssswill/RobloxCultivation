# VFX meshes for the ice skill, exported as FBX for Roblox (1 Blender unit = 1 stud after Roblox's import scaling check).
# Each mesh: own object, UVs set for gradient textures. Axis: Roblox Y up; crystals point +Y with base at origin.
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix
OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "meshes"
os.makedirs(OUT, exist_ok=True)
random.seed(7)

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def finish(name, bm, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def export(ob, name):
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"), use_selection=True, axis_forward="-Z", axis_up="Y",
                             apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", bake_space_transform=True)
    tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print("exported", name, "tris", tris)

# Blender is Z-up; build in Blender coords with Z = Roblox up, -Y = Roblox forward... FBX axis_up=Y maps Blender Z -> Y.

def crystal(name, sides=6, h=1.0, r=0.16, tip=0.32, twist=0.0, jag=0.25, bulge=1.0):
    """long faceted crystal: hexagonal prism (slightly flared + irregular) with a faceted point. Base at z=0, height h."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    rings = []
    levels = [(0.0, 0.75), (0.15, 1.0 * bulge), (1.0 - tip, 0.92), (1.0, 0.0)]
    offs = [random.uniform(1 - jag, 1 + jag) for _ in range(sides)]
    for li, (z, s) in enumerate(levels):
        if s == 0:
            rings.append([bm.verts.new((random.uniform(-0.04, 0.04) * r, random.uniform(-0.04, 0.04) * r, z * h))]); continue
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides + twist * z
            rr = r * s * offs[i]
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, z * h)))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    for li in range(len(rings) - 1):
        A, B = rings[li], rings[li + 1]
        for i in range(sides):
            j = (i + 1) % sides
            if len(B) == 1: f = bm.faces.new((A[i], A[j], B[0]))
            else: f = bm.faces.new((A[i], A[j], B[j], B[i]))
            for l in f.loops:  # u around, v = height (0 base .. 1 tip) for a vertical gradient
                l[uv].uv = ((math.atan2(l.vert.co.y, l.vert.co.x) / (2 * math.pi)) % 1.0, l.vert.co.z / h)
    f = bm.faces.new(list(reversed(rings[0])))
    for l in f.loops: l[uv].uv = (0.5, 0.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(name, bm)

def ribbon_arc(name, ang=200, r_out=1.0, r_in=0.55, seg=40, taper=True):
    """flat crescent slash in the XY plane (Roblox: lies flat, local up = normal). u along the arc 0..1, v 0 inner .. 1 outer.
    Ends taper to a point; thickness peaks at the middle (classic anime slash)."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    outer, inner = [], []
    a0 = math.radians(-ang / 2)
    for i in range(seg + 1):
        t = i / seg
        a = a0 + math.radians(ang) * t
        w = math.sin(math.pi * t) ** 0.7 if taper else 1
        ro = r_out
        ri = r_out - (r_out - r_in) * w
        outer.append(bm.verts.new((math.cos(a) * ro, math.sin(a) * ro, 0)))
        inner.append(bm.verts.new((math.cos(a) * ri, math.sin(a) * ri, 0)))
    for i in range(seg):
        f = bm.faces.new((inner[i], outer[i], outer[i + 1], inner[i + 1]))
        us = [i / seg, i / seg, (i + 1) / seg, (i + 1) / seg]; vs = [0, 1, 1, 0]
        for l, u, v in zip(f.loops, us, vs): l[uv].uv = (u, v)
    # invisible sliver on the far side so the bounding box (= Roblox pivot) is centred on the circle centre
    d = [bm.verts.new((-r_out, 0, 0)), bm.verts.new((-r_out + 1e-3, 1e-3, 0)), bm.verts.new((-r_out, 2e-3, 0))]
    f = bm.faces.new(d)
    for l in f.loops: l[uv].uv = (0.0, 0.0)
    return finish(name, bm, True)

def annulus(name, r_out=1.0, r_in=0.7, seg=64):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    o = [bm.verts.new((math.cos(2 * math.pi * i / seg) * r_out, math.sin(2 * math.pi * i / seg) * r_out, 0)) for i in range(seg)]
    n = [bm.verts.new((math.cos(2 * math.pi * i / seg) * r_in, math.sin(2 * math.pi * i / seg) * r_in, 0)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        f = bm.faces.new((n[i], o[i], o[j], n[j]))
        for l, u, v in zip(f.loops, [i / seg, i / seg, (i + 1) / seg, (i + 1) / seg], [0, 1, 1, 0]): l[uv].uv = (u, v)
    return finish(name, bm, True)

def band(name, r_bot=1.0, r_top=1.25, h=0.5, seg=64):
    """open cone band (vertical shockwave wall). v = 0 bottom .. 1 top"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    b = [bm.verts.new((math.cos(2 * math.pi * i / seg) * r_bot, math.sin(2 * math.pi * i / seg) * r_bot, 0)) for i in range(seg)]
    t = [bm.verts.new((math.cos(2 * math.pi * i / seg) * r_top, math.sin(2 * math.pi * i / seg) * r_top, h)) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        f = bm.faces.new((b[i], b[j], t[j], t[i]))
        for l, u, v in zip(f.loops, [i / seg, (i + 1) / seg, (i + 1) / seg, i / seg], [0, 0, 1, 1]): l[uv].uv = (u * 4, v)
    return finish(name, bm, True)

def helix(name, turns=1.25, r=1.0, h=1.0, w=0.35, seg=90):
    """spiral ribbon rising around the Y axis (leap spin). u along, v across."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    A, B = [], []
    for i in range(seg + 1):
        t = i / seg; a = 2 * math.pi * turns * t; z = h * t
        ww = w * math.sin(math.pi * t) ** 0.6
        A.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z - ww / 2)))
        B.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z + ww / 2)))
    for i in range(seg):
        f = bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        for l, u, v in zip(f.loops, [i / seg, (i + 1) / seg, (i + 1) / seg, i / seg], [0, 0, 1, 1]): l[uv].uv = (u, v)
    return finish(name, bm, True)

def shard(name):
    """small irregular ice chip for the shatter"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    pts = [(0, 0, 0.5), (0.18, 0.05, -0.1), (-0.12, 0.16, -0.15), (-0.06, -0.17, -0.12), (0.02, 0.01, -0.5)]
    v = [bm.verts.new(p) for p in pts]
    for tri in [(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)]:
        f = bm.faces.new([v[i] for i in tri])
        for l in f.loops: l[uv].uv = (0.5 + l.vert.co.x, 0.5 + l.vert.co.z)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(name, bm)

def blade_wave(name, length=1.0, width=1.0, seg=24):
    """curved crescent sheet standing up (forward sword-qi wave): arc in XY bent forward along -Y... kept simple: half-pipe cut"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    A, B = [], []
    for i in range(seg + 1):
        t = i / seg; a = math.radians(-80 + 160 * t)
        w = math.sin(math.pi * t) ** 0.7
        x, z = math.sin(a) * width, math.cos(a) * width * 0.55
        A.append(bm.verts.new((x, 0, z))); B.append(bm.verts.new((x * 0.92, -length * w, z * 0.92)))
    for i in range(seg):
        f = bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        for l, u, v in zip(f.loops, [i / seg, (i + 1) / seg, (i + 1) / seg, i / seg], [1, 1, 0, 0]): l[uv].uv = (u, v)
    return finish(name, bm, True)

def shard_crystal(name, h=1.0, w=0.16, d=0.09, bend=0.06, sides=4, seed=0):
    """stylized ice shard: flattened diamond cross-section that tapers the WHOLE way up (no straight prism),
    slight bend, sharp long tip. UV per face: u 0..1 across the face (edges at 0 and 1), v = height."""
    rnd = random.Random(seed)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    levels = [0.0, 0.18, 0.45, 0.75, 1.0]
    prof = [0.8, 1.0, 0.78, 0.42, 0.0]
    jitter = [rnd.uniform(0.85, 1.15) for _ in range(sides)]
    rings = []
    for z, s in zip(levels, prof):
        off = bend * (z ** 2)
        if s == 0:
            rings.append([bm.verts.new((off, 0, z * h))]); continue
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            ring.append(bm.verts.new((math.cos(a) * w * s * jitter[i] + off, math.sin(a) * d * s * jitter[i], z * h)))
        rings.append(ring)
    for li in range(len(rings) - 1):
        A, B = rings[li], rings[li + 1]
        for i in range(sides):
            j = (i + 1) % sides
            if len(B) == 1:
                f = bm.faces.new((A[i], A[j], B[0])); uvs = [(0, levels[li]), (1, levels[li]), (0.5, 1)]
            else:
                f = bm.faces.new((A[i], A[j], B[j], B[i])); uvs = [(0, levels[li]), (1, levels[li]), (1, levels[li + 1]), (0, levels[li + 1])]
            for l, u in zip(f.loops, uvs): l[uv].uv = u
    f = bm.faces.new(list(reversed(rings[0])))
    for l in f.loops: l[uv].uv = (0.5, 0.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(name, bm)

clear()
objs = []
objs.append(("IceCrystalA", shard_crystal("IceCrystalA", 1.0, 0.16, 0.08, 0.05, 4, 1)))
objs.append(("IceCrystalB", shard_crystal("IceCrystalB", 1.0, 0.13, 0.1, -0.08, 4, 2)))
objs.append(("IceCrystalC", shard_crystal("IceCrystalC", 1.0, 0.17, 0.07, 0.1, 5, 3)))
objs.append(("IceSlash", ribbon_arc("IceSlash")))
objs.append(("IceRing", annulus("IceRing")))
objs.append(("IceBand", band("IceBand")))
objs.append(("IceHelix", helix("IceHelix")))
objs.append(("IceShard", shard("IceShard")))
objs.append(("IceWave", blade_wave("IceWave")))
for n, o in objs:
    export(o, n)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "IceSkillVFX.blend"))
