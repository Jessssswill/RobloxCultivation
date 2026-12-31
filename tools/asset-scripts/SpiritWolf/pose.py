"""Cek pose di Blender sebelum masuk game. Rumusnya sama dengan src/client/beast/rig.ts.
   blender -b <folder>/SpiritWolf_rig.blend -P pose.py -- <keluar_dasar> [nama,nama|semua] [lebar] [sudut kamera: depan|samping|belakang]"""
import bpy, sys, os, math
from math import radians as rad, sin, cos, atan2, acos, hypot, pi
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index("--") + 1:]; out = A[0]; want = A[1] if len(A) > 1 else "semua"; WID = int(A[2]) if len(A) > 2 else 460; CAMS = A[3].split(",") if len(A) > 3 else ["samping"]
sc = bpy.context.scene; ar, W = bpy.data.objects["Rig"], bpy.data.objects["Wolf"]; eyes = [bpy.data.objects[n] for n in ("EyeL", "EyeR")]
M = Matrix.Translation((0, 0, 2.75)) @ Matrix.Rotation(pi / 2, 4, "X"); Mi = M.inverted()          # ruang root Roblox -> Blender
T, X, Y, Z_ = Matrix.Translation, *(lambda a, k=k: Matrix.Rotation(a, 4, k) for k in "XYZ")
P = {b.name: (Mi @ b.head_local) for b in ar.data.bones}; UP = {b.name: b.parent.name if b.parent else None for b in ar.data.bones}
clamp = lambda x, a, b: max(a, min(b, x)); mix = lambda a, b, k: a + (b - a) * k; wrap = lambda a: (a + pi) % (2 * pi) - pi
ang = lambda v: atan2(v.z, v.y)
KEYS = "y z pitch roll np ny nr jaw tp ty ear ff fl bf bl arc mane".split()
POSES = dict(
    Diam={}, Idle=dict(y=-.12, np=4, ny=14, jaw=3, tp=4, ty=14), Prowl=dict(y=-.32, pitch=-3, np=-4, ear=.45, jaw=6, tp=8, ny=-60),
    Jalan=dict(y=-.32, pitch=-3, np=-4, ear=.45, jaw=5, tp=8, _speed=6, _stride=.2), Lari1=dict(y=-.22, np=6, ear=.75, jaw=9, tp=-12, _speed=20, _stride=.05), Lari2=dict(y=-.22, np=6, ear=.75, jaw=9, tp=-12, _speed=20, _stride=.55),
    Howl=dict(y=-.05, pitch=11, np=52, jaw=28, ear=1, tp=14, arc=-5), Crouch=dict(y=-1, z=.55, pitch=-9, np=15, jaw=13, ear=1, tp=-16, ff=.45, arc=5, mane=1), Lock=dict(y=-1.05, z=.85, pitch=-5, np=12, jaw=2, ear=1, tp=-26, ff=.5, bf=.2, arc=8, mane=1),
    Leap1=dict(y=.1, z=-.3, pitch=26, jaw=20, ear=1, tp=16, ff=.7, fl=1.1, bf=-1.35, bl=.1, arc=-9, mane=1, _air=1), Leap2=dict(y=.1, z=-.45, pitch=4, np=12, jaw=38, ear=1, tp=8, ff=1.5, fl=1.05, bf=-1.45, bl=.9, arc=-6, mane=1, _air=1),
    Leap3=dict(z=-.35, pitch=-19, np=22, jaw=42, ear=1, tp=-14, ff=1.35, fl=.45, bf=.35, bl=1.05, arc=8, mane=1, _air=1), Skid=dict(y=-.85, z=-.2, pitch=-29, roll=9, np=-20, nr=16, ear=1, tp=-30, ff=1.15, fl=.1, bf=.1, bl=.6, arc=-4),
    Rebound=dict(y=.05, z=.4, pitch=27, roll=-8, np=26, nr=-14, jaw=26, ear=1, tp=22, ff=.5, fl=1.25, bf=.35, arc=-6), Wind=dict(y=-.45, z=.75, pitch=8, np=24, jaw=40, ear=1, tp=-18, ff=.35, mane=1), Snap=dict(y=-.35, z=-1.15, pitch=-7, np=4, jaw=44, ear=1, tp=12, ff=.75, bf=-.45, mane=1),
    Stun=dict(y=-.55, pitch=-3, roll=6, np=-24, ny=20, nr=12, jaw=16, ear=.85, tp=30, ff=.2), Mati=dict(np=-16, nr=10, jaw=18, ear=.7, tp=20, _dead=1))

LEGS = [(i, i <= 2, *(P[k + str(i)] for k in ("Hip", "Knee", "Hock", "Paw"))) for i in range(1, 5)]
def solve(q):
    p = {k: q.get(k, 0) for k in KEYS}; speed, stride, air, dead = q.get("_speed", 0), q.get("_stride", 0), q.get("_air", 0), q.get("_dead", 0)
    ease = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(clamp((x - a) / (b - a), 0, 1))
    gait, run = ease(1, 4, speed), ease(11, 16, speed); half, duty = mix(.62, .95, run), mix(.6, .42, run); bounce = sin(stride * 2 * pi)
    body = T((0, p["y"] + abs(bounce) * .1 * gait * (1 - run) + bounce * .2 * run * gait, p["z"])) @ X(rad(p["pitch"] + sin(stride * 2 * pi + 1) * 6 * run * gait)) @ Z_(rad(p["roll"]))
    if dead: body = T((0, -2.75 + 0.85, 0)) @ Z_(rad(86))
    arc = p["arc"] + sin(stride * 2 * pi + 0.6) * 9 * run * gait
    loc = {"Body": body, "Chest": X(rad(-arc)), "Hips": X(rad(arc * 1.2)), "Neck": Y(rad(p["ny"])) @ X(rad(p["np"] + arc * .6)) @ Z_(rad(p["nr"])), "Jaw": X(rad(-max(p["jaw"], -2))),
           "EarL": X(rad(p["ear"] * 58)) @ Z_(rad(p["ear"] * 12)), "EarR": X(rad(p["ear"] * 58)) @ Z_(rad(-p["ear"] * 12)), "Mane": X(rad(-15 * p["mane"])), "Ruff": X(rad(-12 * p["mane"])),
           "Tail1": Y(rad(p["ty"] * .5)) @ X(rad(p["tp"] * .6)), "Tail2": Y(rad(p["ty"] * .5)) @ X(rad(p["tp"] * .35)), "Tail3": Y(rad(p["ty"] * .5)) @ X(rad(p["tp"] * .25))}
    Dm = {}
    def glob(n):
        if n not in Dm: a = T(P[n]) @ loc.get(n, Matrix()) @ T(-P[n]) if n != "Body" else loc[n]; Dm[n] = glob(UP[n]) @ a if UP[n] else a
        return Dm[n]
    for i, front, h, k, c, w in LEGS:
        reach, lift, along = p["ff"] if front else p["bf"], p["fl"] if front else p["bl"], 0
        phase = {1: 0, 2: .5, 3: .5, 4: 0}[i]; gal = (0 if h.x < 0 else .12) if front else (.5 if h.x < 0 else .62)
        if gait > 0:
            u = (stride + mix(phase, gal, run)) % 1
            if u < duty: along = half * (1 - 2 * u / duty)
            else: s = (u - duty) / (1 - duty); along = half * (-1 + 2 * ease(0, 1, s)); lift += sin(s * pi) * mix(.42, .7, run) * gait
            along *= gait
        base = glob("Chest" if front else "Hips"); inv = base.inverted(); fwd = along + reach
        foot = inv @ (Vector((w.x * 1.08, w.y, w.z)) + Vector((0, lift, -fwd)))
        tilt = -ang(base.to_3x3() @ Vector((0, 1, 0))) if True else 0                               # badan miring berapa (sumbu x)
        # ruas bawah: condong ke arah kaki ketinggalan, nekuk ke belakang pas diangkat
        phi = clamp(fwd * (.42 if front else .30), -.6, .6) - clamp(lift, 0, 1.2) * (.95 if front else .35) + (0 if front else .5 * clamp(-p["y"] / 1.1, 0, 1))
        c2w = w - c; T_ = foot - X(phi) @ c2w
        v = T_ - h; a, b = hypot(k.y - h.y, k.z - h.z), hypot(c.y - k.y, c.z - k.z); d = clamp(hypot(v.y, v.z), abs(a - b) + .06, a + b - .01)
        rv, ru, rl = c - h, k - h, c - k; sgn = 1 if wrap(ang(ru) - ang(rv)) > 0 else -1
        up = ang(v) + sgn * acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)); lo = ang(v) - sgn * acos(clamp((b * b + d * d - a * a) / (2 * b * d), -1, 1))
        du, dl = wrap(up - ang(ru)), wrap(lo - ang(rl)); side = clamp((v.x - rv.x) / max(abs(v.y), .5), -.5, .5)
        flat = tilt; lev = mix(flat, phi - (.5 if front else .7) * lift, clamp(lift * 1.4, 0, 1))
        if dead: du, dl, phi, lev, side = (.25 if front else -.2) + h.x * .15, (-.15 if front else .1), -.3, -.7, 0
        loc["Hip%d" % i], loc["Knee%d" % i], loc["Hock%d" % i], loc["Paw%d" % i] = Z_(side) @ X(du), X(dl - du), X(phi - dl), X(lev - phi)
        for n in ("Hip", "Knee", "Hock", "Paw"): glob(n + str(i))
    for n in P: glob(n)
    return Dm

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.16, .22, .27, 1)
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object; gm = bpy.data.materials.new("g"); gm.use_nodes = True; next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.05, .09, .06, 1); g.data.materials.append(gm)
l = bpy.data.lights.new("s", "SUN"); l.energy = 3.4; l.angle = .3; o = bpy.data.objects.new("s", l); sc.collection.objects.link(o); o.rotation_euler = (rad(38), rad(-28), rad(20))
for e in eyes:
    m = e.data.materials[0]; m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (.3, .9, 1, 1); b.inputs["Emission Strength"].default_value = 3
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50
sc.render.engine = "CYCLES"; sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
if not os.environ.get("QI_CPU"):
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); sc.cycles.device = "GPU"
    for d in pr.devices: d.use = d.type == "OPTIX"
sc.render.resolution_x, sc.render.resolution_y = WID, int(WID * .66)
CAM = {"samping": ((13.5, 0.6, 3.6), (0, 0, 2.2)), "depan": ((7.5, 11, 4.6), (0, 0.2, 2.3)), "belakang": ((7, -11.5, 5.5), (0, 0, 2.2))}
eye0 = [e.matrix_world.copy() for e in eyes]
for n in (POSES if want == "semua" else want.split(",")):
    Dm = solve(POSES[n])
    for b in ar.data.bones:
        ar.pose.bones[b.name].matrix = M @ Dm[b.name] @ Mi @ b.matrix_local; bpy.context.view_layer.update()
    for e, m0 in zip(eyes, eye0): e.matrix_world = M @ Dm["Neck"] @ Mi @ m0
    for c in CAMS:
        loc, at = CAM[c]; cam.location = loc; cam.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{out}_{n}_{c}.png"; bpy.ops.render.render(write_still=True)
    low = min((M @ Dm["Paw%d" % i] @ P["Paw%d" % i]).z for i in range(1, 5)); print("POSE", n, "telapak", [round((M @ Dm["Paw%d" % i] @ P["Paw%d" % i]).z, 2) for i in range(1, 5)])
