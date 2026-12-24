"""A stand-in spirit wolf to hit in the sound test video (not a game asset). build(...) returns the pivots; it faces -Y, the front of the chest sits at the root."""
import bpy, math, random
from mathutils import Matrix as M, Vector as V
def build(COL, obj, many, mat):
    rnd = random.Random(8); fur, light, dark = mat("wolfFur", (.075, .095, .135), .9, bump=9), mat("wolfLight", (.26, .32, .40), .9, bump=9), mat("wolfDark", (.012, .013, .018), .45)
    eye, bone = mat("wolfEye", (.35, .85, 1), emit=9), mat("wolfBone", (.72, .70, .62), .5)
    def pivot(name, loc, par=None): o = bpy.data.objects.new(name, None); COL.objects.link(o); o.parent = par; o.location = loc; o.rotation_mode = "QUATERNION"; return o
    root = pivot("Dummy", (0, 0, 0)); body = pivot("wolfBody", (0, 2.9, 2.5), root); head = pivot("wolfHead", (0, .55, 3.35), body); head.location = V((0, .55, 3.35))-body.location; jaw = pivot("wolfJaw", (0, -.35, -.05), head); tail = pivot("wolfTail", V((0, 3.55, 2.95))-V((0, 2.9, 2.5)), body)
    def blob(name, parts, m, par, org, voxel=.075, smooth=6):  # capsules and balls melted into one skin; parts = (from, to, r1, r2) in world space
        bm_ = [(M.Translation(V(a).lerp(V(b), t)) @ M.Diagonal((r1+(r2-r1)*t,)*3).to_4x4()) for a, b, r1, r2 in parts for t in [i/9 for i in range(10)]]
        import bmesh; me = bpy.data.meshes.new(name); bm = bmesh.new(); [bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1, matrix=mx) for mx in bm_]; bm.to_mesh(me); bm.free(); o = obj(name, me, m); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True; s = o.modifiers.new("s", "SMOOTH"); s.factor = .6; s.iterations = smooth
        d = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(d)); o.modifiers.clear(); o.data = new; new.transform(M.Translation(-V(org))); new.materials.clear(); new.materials.append(m); o.parent = par; return o
    B, H = (0, 2.9, 2.5), (0, .55, 3.35)
    blob("torso", [((0, .45, 2.65), (0, 1.5, 2.6), .78, .82), ((0, 1.5, 2.6), (0, 2.9, 2.75), .74, .56), ((0, 2.9, 2.75), (0, 3.45, 2.65), .60, .58), ((0, .75, 2.9), (0, .45, 3.35), .66, .50)]+[((x*.42, .7, 2.5), (x*.50, .55, 1.5), .42, .25) for x in (-1, 1)]+[((x*.38, 3.35, 2.5), (x*.52, 3.15, 1.55), .48, .28) for x in (-1, 1)], fur, body, B)
    for x in (-1, 1):                                    # lower legs stay with the ground
        blob("foreleg", [((x*.50, .55, 1.6), (x*.50, .60, .85), .25, .16), ((x*.50, .60, .85), (x*.50, .45, .22), .16, .14), ((x*.50, .45, .18), (x*.50, .15, .14), .20, .17)], fur, root, (0, 0, 0), .05)
        blob("hindleg", [((x*.52, 3.15, 1.65), (x*.52, 3.75, 1.05), .27, .15), ((x*.52, 3.75, 1.05), (x*.52, 3.5, .22), .14, .13), ((x*.52, 3.5, .18), (x*.52, 3.15, .14), .20, .17)], fur, root, (0, 0, 0), .05)
        many("claws", [(M.Translation((x*.50+c*.09, y, .10)) @ V((0, -1, -.35)).to_track_quat("Z", "Y").to_matrix().to_4x4(), .035, .004, .16, 6) for y in (-.06, 2.94) for c in (-1, 0, 1)], bone, root)
    blob("skull", [((0, .35, 3.55), (0, -.05, 3.68), .46, .40), ((0, -.10, 3.55), (0, -.95, 3.38), .27, .15)]+[((x*.22, -.05, 3.42), (x*.10, -.5, 3.36), .22, .14) for x in (-1, 1)], fur, head, H, .045, 4)
    J = V(H)+V((0, -.35, -.05)); blob("jawbone", [((0, .05, 3.20), (0, -.82, 3.16), .17, .09)], light, jaw, J, .04, 3)
    many("teeth", [(M.Translation(V((x*(.15-.05*i/4), -.45-.12*i, 3.27))-V(H)) @ M.Rotation(math.pi, 4, "X"), .032, .002, (.20 if i == 3 else .10), 5) for x in (-1, 1) for i in range(5)], bone, head); many("teethLow", [(M.Translation(V((x*(.12-.04*i/4), -.40-.12*i, 3.26))-J), .028, .002, (.16 if i == 2 else .09), 5) for x in (-1, 1) for i in range(4)], bone, jaw)
    many("ears", [(M.Translation(V((x*.30, .22, 4.12))-V(H)) @ V((x*.25, .28, 1)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ M.Diagonal((1, .55, 1, 1)), .20, .01, .62, 6) for x in (-1, 1)], fur, head)
    many("nose", [(M.Translation(V((0, -1.08, 3.44))-V(H)) @ M.Rotation(math.pi/2, 4, "X"), .10, .06, .10, 8)], dark, head); many("eyes", [(M.Translation(V((x*.265, -.30, 3.70))-V(H)) @ V((x, -.55, .25)).to_track_quat("Z", "Y").to_matrix().to_4x4() @ M.Rotation(.5*x, 4, "Z") @ M.Diagonal((1.5, .6, 1, 1)), .07, .05, .05, 8) for x in (-1, 1)], eye, head)
    def tuft(p, n, back, r, l, org): d = (V(n)*.45+V(back)).normalized(); return (M.Translation(V(p)+d*l*.35-V(org)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(), r*rnd.uniform(.8, 1.2), .004, l*rnd.uniform(.75, 1.25), 5)
    L = [];                                              # mane: rings of tufts around the neck, thinning along the back
    for y, zc, r0, k, l in ((.42, 3.25, .62, 26, .62), (.68, 3.10, .74, 28, .70), (.98, 2.92, .80, 26, .66), (1.32, 2.78, .82, 22, .56)):
        for i in range(k): a = 2*math.pi*(i+rnd.uniform(-.3, .3))/k; n = (math.cos(a), 0, math.sin(a)); L.append(tuft((n[0]*r0*.93, y, zc+n[2]*r0*.93), n, (0, .9, -.25), .13, l, B))
    many("mane", L, light, body); many("ridge", [tuft((rnd.uniform(-.13, .13), y, z), (0, 0, 1), (0, 1, .1), .10, .5, B) for y, z in [(1.6+i*.105, 3.42-.012*i) for i in range(20)]], light, body)
    many("cheeks", [tuft((x*.38, .05+.09*i, 3.50-.10*i), (x, 0, 0), (0, .9, -.4), .09, .42, H) for x in (-1, 1) for i in range(5)], light, head)
    T = V((0, 3.55, 2.95)); blob("tailcore", [((0, 3.5, 2.9), (0, 4.2, 2.55), .20, .24), ((0, 4.2, 2.55), (0, 4.95, 2.45), .24, .10)], fur, tail, T, .05)
    many("tailfur", [tuft((math.cos(a)*.18, 3.75+i*.16, 2.78-.045*i+math.sin(a)*.18), (math.cos(a), 0, math.sin(a)), (0, 1, -.1), .10, .5, T) for i in range(8) for a in [j*2*math.pi/9+i for j in range(9)]], light, tail)
    return root, body, head, jaw, tail, light
