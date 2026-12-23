# Ice effects of the basic attack, for the preview. Everything here can be built in Roblox: textured meshes that swap rows of one
# texture, camera-facing cards (particles), small crystal meshes. No Neon blocks. TIER: 3 high, 2 medium, 1 low.
# Two clocks: the blade edge follows the motion (stops during hit-stop), particles and break-up run on real time (as in the game).
import math, os, numpy as np, bpy
from mathutils import Vector as V, Matrix as M
HERE = os.path.dirname(os.path.abspath(__file__)); VFX = os.path.normpath(os.path.join(HERE, "../../../../VFX"))
PACK = VFX+"/IceSkill/roblox_pack/"; T1 = VFX+"/textures_v1/"; TEX = os.environ.get("TEX", VFX+"/BasicAttack/tex/")
FPS = 60; TIP = 4.75; EDGE = .90; TIER = int(os.environ.get("TIER", 3)); BOW = [float(x) for x in os.environ.get("BOW", "-2.6,3.0,1.2").split(",")]; COL, ROW = 72, 7; SIZE = (.8, .8, 1.); H0 = .26   # SIZE: how much of the full sheet hits 1-3 keep (will, 23 Dec: 20% smaller on 1 and 2)
ICE, WHT, DEEP = np.array((.30,.70,1.)), np.array((.90,.98,1.)), np.array((.08,.30,.85))
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def img(p): return bpy.data.images.load(p, check_existing=True)
def material(name, path, strength=1.1, tint=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); m.surface_render_method = "BLENDED"; m.use_backface_culling = False; m.use_transparency_overlap = True
    N = lambda t: nt.nodes.new("ShaderNode"+t); L = nt.links.new; tx, vc, mc, ma, em, tr, mx, ou = N("TexImage"), N("VertexColor"), N("MixRGB"), N("Math"), N("Emission"), N("BsdfTransparent"), N("MixShader"), N("OutputMaterial")
    tx.image = img(path); tx.extension = "CLIP"; vc.layer_name = "A"; mc.blend_type = "MULTIPLY"; mc.inputs[0].default_value = 1; ma.operation = "MULTIPLY"; em.inputs[1].default_value = strength
    L(tx.outputs[0], mc.inputs[1]); L(vc.outputs[0], mc.inputs[2]); L(mc.outputs[0], em.inputs[0]); L(tx.outputs[1], ma.inputs[0]); L(vc.outputs[1], ma.inputs[1]); L(ma.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], ou.inputs[0]); return m
class Mesh:
    """a mesh whose points, uv and colours are rewritten every frame"""
    def __init__(s, name, nv, faces, mat):
        s.me = bpy.data.meshes.new(name); s.me.from_pydata([(0,0,-9)]*nv, [], faces); s.uvl = s.me.uv_layers.new(name="UV"); s.ca = s.me.color_attributes.new("A", "FLOAT_COLOR", "POINT"); s.me.materials.append(mat)
        s.o = bpy.data.objects.new(name, s.me); bpy.context.scene.collection.objects.link(s.o); s.o.visible_shadow = False; s.loop = np.array([l.vertex_index for l in s.me.loops]); s.nv = nv; s.clear()
    def clear(s): s.P = np.zeros((s.nv, 3)); s.P[:, 2] = -9; s.C = np.zeros((s.nv, 4)); s.U = np.zeros((s.nv, 2)); s.n = 0
    def flush(s):
        s.me.vertices.foreach_set("co", s.P.astype(np.float32).ravel()); s.uvl.uv.foreach_set("vector", s.U[s.loop].astype(np.float32).ravel()); s.ca.data.foreach_set("color", s.C.astype(np.float32).ravel()); s.me.update()
class Cards(Mesh):
    def __init__(s, name, n, path, strength=1.1): super().__init__(name, n*4, [tuple(4*i+k for k in range(4)) for i in range(n)], material(name, path, strength)); s.max = n
    def add(s, p, ax, ay, col, a, uv=(0,0,1,1)):
        if a <= .004 or s.n >= s.max: return
        b = s.n*4; p, ax, ay = np.asarray(p), np.asarray(ax), np.asarray(ay); s.P[b:b+4] = p-ax-ay, p+ax-ay, p+ax+ay, p-ax+ay; s.C[b:b+4] = (*col, a); s.U[b:b+4] = (uv[0],uv[1]), (uv[2],uv[1]), (uv[2],uv[3]), (uv[0],uv[3]); s.n += 1
class Fx:
    def __init__(s, den, sub, play, keys, cam, end=0):
        s.A, s.sp = den; s.sub, s.play, s.keys, s.cam = sub, play, keys, cam; s.rng = np.random.default_rng(3); s.first = {}
        for i, k in enumerate(play): s.first.setdefault(k, i)
        s.tipp = s.A[:, :3]+s.A[:, 3:]*TIP; s.end = end; s.C = keys.CONTACT[:end or 4]; s.nh = len(s.C)
        s.tc = [s.rt(c) for c in s.C]; grid = [(h*(COL*ROW)+c*ROW+r, h*(COL*ROW)+c*ROW+r+1, h*(COL*ROW)+(c+1)*ROW+r+1, h*(COL*ROW)+(c+1)*ROW+r) for h in range(6) for c in range(COL-1) for r in range(ROW-1)]
        s.slash = Mesh("fx_slash", 6*COL*ROW, grid, material("fx_slash", TEX+"/slash_ice.png", 1.15)); s.spear = Cards("fx_spear", 8, TEX+"/thrust_ice.png", 1.15); s.frost = Cards("fx_frost", 3, TEX+"/frost_sweep.png", 1.0)
        s.glow = Cards("fx_glow", 260, PACK+"tex/glow.png", 1.2); s.star = Cards("fx_star", 24, PACK+"tex/star.png", 1.4); s.mist = Cards("fx_mist", 90, PACK+"tex/puff.png", .9); s.need = Cards("fx_need", 40, PACK+"tex/needle.png", 1.3); s.ring = Cards("fx_ring", 10, T1+"shock_ring.png", 1.1); s.flake = Cards("fx_flake", 30, PACK+"tex/snowflake.png", 1.1)
        s.cards = [s.spear, s.frost, s.glow, s.star, s.mist, s.need, s.ring, s.flake]; s.crystals(); s.dummy(); s.arcs(); s.emit()
    def rt(s, t): return s.first[min(round(t*FPS), s.play[-1])]/FPS      # motion time -> real time
    # ---- set-up
    def crystals(s, n=150):
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=PACK+"FrozenDomain_Pack.fbx"); new = [o for o in bpy.data.objects if o not in old]; sh = next(o for o in new if o.name.startswith("Shard")); me = sh.data
        W = sh.matrix_world; P = np.array([tuple(W @ v.co) for v in me.vertices]); P -= (P.min(0)+P.max(0))/2; P /= np.ptp(P[:, 2])  # length 1 along z
        F = [tuple(p.vertices) for p in me.polygons]; uv = np.zeros((len(P), 2)); [uv.__setitem__(l.vertex_index, tuple(me.uv_layers[0].data[i].uv)) for i, l in enumerate(me.loops)]
        for o in new: bpy.data.objects.remove(o)
        s.sP, s.nS = P, n; k = len(P); m = bpy.data.materials.new("fx_crystal"); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); tx, te = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeTexImage"); tx.image = img(PACK+"tex/crystal_color.png"); te.image = img(PACK+"tex/crystal_emissive.png"); te.image.colorspace_settings.name = "Non-Color"
        mul = nt.nodes.new("ShaderNodeMixRGB"); mul.blend_type = "ADD"; mul.inputs[0].default_value = .35; nt.links.new(tx.outputs[0], b.inputs["Base Color"]); nt.links.new(tx.outputs[0], mul.inputs[1]); nt.links.new(te.outputs[0], mul.inputs[2]); nt.links.new(mul.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75; b.inputs["Roughness"].default_value = .15
        s.cr = Mesh("fx_crystal", k*n, [tuple(i*k+x for x in f) for i in range(n) for f in F], m); s.sUV = uv
    def crystal(s, p, z, L, w, spin=0.):
        """one crystal: centre p, long axis z"""
        if s.cr.n >= s.nS or L < .01: return
        z = V(z).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); c, n = math.cos(spin), math.sin(spin); X, Y = x*c+y*n, y*c-x*n; k = len(s.sP); b = s.cr.n*k
        s.cr.P[b:b+k] = np.array(p)+s.sP[:, :1]*np.array(X)*w+s.sP[:, 1:2]*np.array(Y)*w*1.6+s.sP[:, 2:]*np.array(z)*L; s.cr.U[b:b+k] = s.sUV; s.cr.C[b:b+k] = 1; s.cr.n += 1
    def dummy(s):
        """practice target: shows that every hit lands (preview only)"""
        import bmesh; s.dm = bpy.data.materials.new("dummy"); s.dm.use_nodes = True; b = s.db = next(x for x in s.dm.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .8; s.do = []
        for sz, c in (((1.7,1.0,1.9), (0,0,2.95)), ((1.05,1.05,1.05), (0,0,4.5)), ((3.6,.5,.5), (0,0,3.4)), ((.6,.6,2.0), (0,0,1.0)), ((1.9,1.9,.3), (0,0,.15))):
            me = bpy.data.meshes.new("dummy"); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
            for v in bm.verts: v.co = V([v.co[i]*sz[i]+c[i] for i in range(3)])
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(sz)*.16, segments=3, affect="EDGES"); bm.to_mesh(me); bm.free(); me.materials.append(s.dm); o = bpy.data.objects.new("dummy", me); bpy.context.scene.collection.objects.link(o); s.do.append(o)
        s.push = [(t+dt_, d, a) for t, (dt_, d, a) in zip(s.tc, ((0, .35, (-5, 3)), (0, .35, (6, 4)), (0, .8, (7, 7)), (.05, 2.6, (0, 13))))]; s.Y0 = 6.5
    def dy(s, T): return s.Y0+sum(d*(1-math.exp(-(T-t0)/.09)) for t0, d, _ in s.push if T > t0)
    def pose_dummy(s, T):
        r = p = 0
        for t0, _, (a, b) in s.push:
            if T > t0: q = math.exp(-(T-t0)/.16)*math.cos((T-t0)*15)*min(1, (T-t0)/.025); r += a*q; p += b*q
        m = M.Translation((0, s.dy(T), 0)) @ M.Rotation(math.radians(-p), 4, "X") @ M.Rotation(math.radians(r), 4, "Y")
        for o in s.do: o.matrix_world = m
        cold = sum(.16*min(1, (T-t0)/.05) for t0, _, _ in s.push if T > t0); fl = sum(math.exp(-(T-t0)/.045) for t0, _, _ in s.push if T > t0); c = np.array((.20,.17,.15))*(1-cold)+np.array((.36,.60,.85))*cold
        s.db.inputs["Base Color"].default_value = (*c, 1); s.db.inputs["Emission Color"].default_value = (.35,.7,1,1); s.db.inputs["Emission Strength"].default_value = .32*fl
    def arcs(s):
        """the path of the blade of each cut becomes one fixed mesh (baked per hit for the game as well)"""
        s.arc = []; sp = np.linalg.norm(np.gradient(s.tipp, axis=0), axis=1)*FPS*s.sub
        for h, lim in enumerate((70, 70, 85)[:s.nh]):
            c = round(s.C[h]*FPS*s.sub); a = b = c
            while sp[a-1] > lim: a -= 1
            while sp[b+1] > lim: b += 1
            a = max(a, round((.247, .655, 1.19)[h]*FPS*s.sub))     # not the part that starts behind the back, right in front of the camera
            if SIZE[h] < 1:         # drop the part above and behind the head: the start of the falling cut, the end of the rising one
                L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.tipp[a:b+1], axis=0), axis=1))]); x = np.arange(a, b+1)
                if h == 0: a = round(np.interp(L[-1]*(1-SIZE[h]), L, x))
                else: b = round(np.interp(L[-1]*SIZE[h], L, x))
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.tipp[a:b+1], axis=0), axis=1))]); u = np.linspace(0, L[-1], COL); f = np.interp(u, L, np.arange(a, b+1)); g = np.array([[np.interp(x, np.arange(len(s.A)), s.A[:, k]) for k in range(6)] for x in f]); d = g[:, 3:]/np.linalg.norm(g[:, 3:], axis=1)[:, None]
            h0 = 1-(1-H0)*SIZE[h]; hs = h0+(1-h0)/EDGE*np.linspace(0, 1, ROW); P = g[:, None, :3]+d[:, None]*TIP*hs[None, :, None]
            n = np.cross(d[0], d[COL//2])+np.cross(d[COL//2], d[-1]); n /= np.linalg.norm(n); un = u/L[-1]      # bowl: the inner side leans out of the plane, so the sheet opens towards a camera behind the player
            P = P+n*BOW[h]*((1-np.linspace(0, 1, ROW))**1.3)[None, :, None]*(np.sin(np.pi*np.clip(un*.85+.12, 0, 1))**.7)[:, None, None]; s.arc.append(dict(P=P, u=u/L[-1], L=L[-1], a=a, b=b, idx=np.arange(a, b+1), s=L/L[-1])); print("arc", h+1, "t %.3f-%.3f" % (a/FPS/s.sub, b/FPS/s.sub), "len", round(L[-1], 1))
    def emit(s):
        """all particles, decided once: (kind, birth, life, pos, vel, gravity, drag, size, colour, alpha, spin)"""
        r = s.rng; s.pt = []; add = lambda *x: s.pt.append(x); k = {1: .4, 2: .7, 3: 1}[TIER]
        for h, A in enumerate(s.arc):
            for j in range(int((20, 20, 30)[h]*k)):            # chips that fall out of the slash as it breaks
                c = int(COL*r.uniform(.25, .98)); w = r.choice([ROW-1, ROW-2, ROW-2, ROW-3]); p = A["P"][c, w]; tan = A["P"][min(c+1, COL-1), w]-A["P"][max(c-1, 0), w]; tan /= np.linalg.norm(tan)+1e-6
                t0 = s.rt((A["a"]+(A["b"]-A["a"])*A["u"][c])/FPS/s.sub)+r.uniform(.05, .20); add("shard", t0, r.uniform(.28, .55), p, tan*r.uniform(3, 11)+r.normal(0, 1.4, 3), -16, 2.2, r.uniform(.16, .42), None, 1, r.uniform(-14, 14))
            for j in range(int((26, 26, 36)[h]*k)):            # cold light points left hanging on the edge
                c = int(COL*r.uniform(.1, 1)); p = A["P"][c, ROW-1]+r.normal(0, .10, 3); tan = A["P"][min(c+1, COL-1), ROW-1]-A["P"][max(c-1, 0), ROW-1]; tan /= np.linalg.norm(tan)+1e-6
                add("glow", s.rt((A["a"]+(A["b"]-A["a"])*A["u"][c])/FPS/s.sub), r.uniform(.25, .75), p, tan*r.uniform(1, 7)+r.normal(0, .8, 3)+(0,0,.5), -2.5, 3.5, r.uniform(.035, .10), ICE*.5+WHT*.5, .95, 0)
        for h, t0 in enumerate(s.tc):                           # contact: flying ice, frost puff
            p = s.hitp(h); d = s.cut(h); heavy = h == 3; n = int((10, 10, 14, 26)[h]*k)
            for j in range(n):
                v = d*r.uniform(3, 13)+np.array((0,1,0))*r.uniform(1, 9 if not heavy else 22)+r.normal(0, 3.4 if not heavy else 5.5, 3)+(0,0,3); add("shard", t0+.01, r.uniform(.3, .65), p+r.normal(0, .25, 3), v, -26, 1.4, r.uniform(.18, .5 if not heavy else .75), None, 1, r.uniform(-18, 18))
            for j in range(int(n*1.6)): add("glow", t0+.005, r.uniform(.18, .5), p, d*r.uniform(2, 20)+r.normal(0, 5, 3), -8, 4, r.uniform(.04, .12), WHT, 1, 0)
            for j in range((0, 2, 4, 5)[TIER]): add("mist", t0+.01, r.uniform(.35, .7), p+r.normal(0, .3, 3), d*r.uniform(.5, 3)+r.normal(0, 1.2, 3), .3, 2.5, r.uniform(.7, 1.25), ICE*.6+WHT*.4, .20, r.uniform(-1, 1))
            if TIER == 3:
                for j in range(3): add("flake", t0+.02, r.uniform(.5, .95), p+r.normal(0, .5, 3), r.normal(0, 2, 3)+(0,1.5,1.5), -3, 2, r.uniform(.12, .24), WHT, .8, r.uniform(-3, 3))
        # feet: every plant, take-off and landing gives a low puff of snow
        for t0, x, y, n, sp in ((.30,.66,1.7,4,2.4), (.665,-.55,2.2,4,2.0), (.965,.2,1.6,7,3.0), (1.27,.1,2.1,12,6.0), (1.82,-.6,1.1,6,4.0), (1.885,.42,4.5,7,3.4)):
            if s.end and t0 > s.keys.CHAIN[s.end-1]: continue
            for j in range(int(n*k)):
                a = r.uniform(0, 2*math.pi) if t0 != 1.82 else r.uniform(-2.2, -.9); add("mist", s.rt(t0)+r.uniform(0, .03), r.uniform(.35, .7), np.array((x, y, .15))+r.normal(0, .1, 3)*(1,1,.3), np.array((math.cos(a), math.sin(a), .22))*sp*r.uniform(.6, 1.3), .4, 4, r.uniform(.45, .8), ICE*.45+WHT*.55, .26, r.uniform(-1, 1))
        if s.end:                                               # closing moves: only a little snow
            f0, n = ((.60, 16), (1.10, 8), (1.70, 8))[s.end-1]
            for j in range(int(n*k)):
                t = f0+r.uniform(0, (.06, .16, .16)[s.end-1]); q = round(t*FPS*s.sub); q = min(q, len(s.A)-2); v = (s.tipp[q+1]-s.tipp[q-1])*FPS*s.sub/2; add("glow", s.rt(t), r.uniform(.25, .6), s.A[q, :3]+s.A[q, 3:]*r.uniform(2.6, TIP), v*r.uniform(.15, .45)+r.normal(0, .7, 3), -5, 2.5, r.uniform(.03, .08), WHT, .85, 0)
        s.spk, s.row = [], []
        if s.nh < 4: return
        # thrust: a few points of snow are pulled along the spear
        t0 = s.tc[3]
        for j in range(int(34*k)): a = r.uniform(0, 6.28); q = r.uniform(.15, .9); add("glow", t0-.02+r.uniform(0, .06), r.uniform(.2, .55), np.array((q*math.cos(a), r.uniform(4, 9), 3+q*math.sin(a))), np.array((.6*math.cos(a), r.uniform(8, 26), .6*math.sin(a))), -1.5, 3.2, r.uniform(.03, .09), WHT, .9, 0)
        # the finisher freezes: crystals burst out behind the target, then break
        s.spk = []
        for j in range((6, 10, 14, 16)[TIER]):
            a = 2*math.pi*(j*.382)+r.uniform(-.25, .25); o = r.uniform(.75, 1.25); s.spk.append((np.array((math.sin(o)*math.cos(a), math.cos(o), math.sin(o)*math.sin(a)+.10)), r.uniform(2.3, 3.4)*(1.35 if j % 3 == 0 else .85), r.uniform(1.7, 2.8), r.uniform(0, .03), r.uniform(0, 6)))
        s.row = [(np.array(((1 if j % 2 else -1)*(.75+.13*j+r.uniform(-.15, .2)), 6.4+j*.47+r.uniform(-.2, .2), 0)), r.uniform(.8, 1.3)*(1+.05*j), .010*j, V(((1 if j % 2 else -1)*r.uniform(.15, .5), .45, 1)), r.uniform(0, 6)) for j in range((0, 6, 10, 14)[TIER])]
        for d, L, w, dl, sp in s.spk:
            for q in (.45, .8): add("shard", t0+.40+dl, r.uniform(.3, .55), ("spk", d*L*q), d*r.uniform(2, 7)+(0,2,2), -20, 1.5, r.uniform(.25, .55), None, 1, r.uniform(-12, 12))
    def cut(s, h):       # direction of the cut at contact
        k = round(s.C[h]*FPS*s.sub); d = s.tipp[k+3]-s.tipp[k-3] if h < 3 else np.array((0., 1, 0)); return d/np.linalg.norm(d)
    def hitp(s, h):      # where the blade meets the target
        k = round(s.C[h]*FPS*s.sub); y = s.dy(s.tc[h])-.55; g, d = s.A[k, :3], s.A[k, 3:]; q = np.clip((y-g[1])/max(d[1], .25), 1, TIP) if h < 3 else 0; p = g+d*q if h < 3 else np.array((g[0], y, g[2])); p[0] = np.clip(p[0], -.6, .6); return p
    # ---- per frame
    def update(s, i):
        T = i/FPS; k = s.play[min(i, len(s.play)-1)]; ks = min(k*s.sub, len(s.A)-1); Mc = s.cam.matrix_world.to_3x3(); R, U = np.array(Mc.col[0]), np.array(Mc.col[1]); cp = np.array(s.cam.matrix_world.translation)
        for c in s.cards+[s.cr, s.slash]: c.clear()
        s.pose_dummy(T); s.slashes(T, ks)
        for kind, t0, life, p, v, g, dr, size, col, al, spin in s.pt:
            a = T-t0
            if not 0 <= a < life: continue
            if isinstance(p, tuple): p = s.exit()+p[1]
            q = a/life; e = (1-math.exp(-dr*a))/dr; x = np.array(p)+np.array(v)*e; x[2] = max(x[2]+.5*g*a*a, .06); vel = np.array(v)*math.exp(-dr*a)+(0, 0, g*a)
            if kind == "shard": ax = V((math.sin(spin*3+a*spin), math.cos(spin*5+a*spin*.7), math.sin(a*spin*.9+spin))); s.crystal(x, ax, size*(1-q**4), .55*(1-q**4), a*spin)
            elif kind == "glow":                          # stretched a little along its flight
                n = np.linalg.norm(vel); st = min(n*.012, .28); f = (1-q)**.6; w = vel/n if n > .1 else U; side = np.cross(w, cp-x); side /= np.linalg.norm(side)+1e-6; s.glow.add(x, side*size*f, w*(size*f+st*f), col, al*f)
            else:
                cs, sn = math.cos(spin*(1+a)), math.sin(spin*(1+a)); gsz = size*(.55+.9*(1-(1-q)**2)) if kind == "mist" else size; A = (R*cs+U*sn)*gsz, (U*cs-R*sn)*gsz; (s.mist if kind == "mist" else s.flake).add(x, *A, col, al*(min(1, q/.12)*(1-q)**1.3 if kind == "mist" else (1-q)**.7))
        # contact: a thin line of light across the target along the cut, and a small star
        for h, t0 in enumerate(s.tc):
            a = T-t0
            if 0 <= a < .16:
                q = a/.16; p = s.hitp(h)-np.array((0, .45, 0)); d = s.cut(h); big = h == 3; side = np.cross(d, cp-p); side /= np.linalg.norm(side)+1e-6; Ls = (1.5+2.3*(1-(1-q)**3))*(1 if h < 3 else 0)
                if not big:
                    for g_ in (1, -1): s.need.add(p+d*g_*Ls*.5, side*.20*(1-q), d*g_*Ls*.5, WHT, (1-q)**.5)
                z = (.95 if not big else 1.5)*(.6+.8*min(1, q*4))*(1-q*.55); an = (.5, -.4, .2, 0)[h]; cs, sn = math.cos(an), math.sin(an); s.star.add(p, (R*cs+U*sn)*z, (U*cs-R*sn)*z, WHT, (1-q)**.8)
        # the glint that runs up the blade in the still beat before the thrust
        t0 = s.rt(1.655) if s.nh == 4 else s.rt(1.90) if s.end == 3 else 99; a = T-t0      # (ending 3: when the blade stands before the face)
        if 0 <= a < .20:
            q = a/.20; g, d = s.A[ks, :3], s.A[ks, 3:]; p = g+d*(1.0+(TIP-1.0)*min(1, q/.55)); z = .35+1.0*ss(.45, .62, q)*(1-ss(.7, 1, q)); s.star.add(p-np.array((0,.2,0)), R*z, U*z, WHT, 1-ss(.8, 1, q))
        if s.nh == 4: s.thrust(T, ks, R, U, cp)
        # frost left on the ground by the spin
        a = T-s.tc[2]+.03 if s.nh > 2 else -1
        if 0 <= a < .85: z = 6.0*(.55+.45*(1-math.exp(-a/.05))); s.frost.add((.03, 2.1, .05), (z*math.cos(.4), z*math.sin(.4), 0), (-z*math.sin(.4), z*math.cos(.4), 0), (1,1,1), .62*(1-ss(.22, .85, a)))
        for c in s.cards+[s.cr, s.slash]: c.flush()
    def slashes(s, T, ks):
        for h, A in enumerate(s.arc):
            if ks < A["a"]: continue
            head = 1. if ks >= A["b"] else float(np.interp(ks, A["idx"], A["s"])); end = s.rt(A["b"]/FPS/s.sub); a = T-end; span = .62 if h == 2 else 1.
            if a > .27: continue
            stage = 0 if a < .035 else 1 if a < .085 else 2 if a < .15 else 3; u = 1-(head-A["u"])/span; vis = (u > 0)*(A["u"] <= head+1e-6); u = np.clip(u, 0, .999)
            fade = 1-ss(.17, .27, a); c0 = A["P"].mean((0, 1)); swell = 1+.05*ss(0, .25, a); b = h*COL*ROW; X = c0+(A["P"]-c0)*swell; X[..., 2] = np.maximum(X[..., 2]-1.2*max(a, 0)**2*8*(stage > 1), .16); s.slash.P[b:b+COL*ROW] = X.reshape(-1, 3)
            v = np.linspace(0, 1, ROW)*.96+.02; s.slash.U[b:b+COL*ROW] = np.stack([np.repeat(u, ROW), (3-stage+np.tile(v, COL))/4], 1); s.slash.C[b:b+COL*ROW] = np.concatenate([np.ones((COL*ROW, 3)), np.repeat(vis*fade, ROW)[:, None]], 1)
            if TIER == 3:      # second, deeper sheet a moment behind: gives the slash depth
                b += 3*COL*ROW; h2 = max(0, head-.10); u2 = 1-(h2-A["u"])/(span*.9); vis2 = (u2 > 0)*(A["u"] <= h2); X2 = c0+(X-c0)*.93; X2[..., 2] = np.maximum(X2[..., 2], .14); s.slash.P[b:b+COL*ROW] = X2.reshape(-1, 3); s.slash.U[b:b+COL*ROW] = np.stack([np.repeat(np.clip(u2, 0, .999), ROW), (3-min(stage, 2)+np.tile(v, COL))/4], 1); s.slash.C[b:b+COL*ROW] = np.concatenate([np.tile((.35,.55,1.), (COL*ROW, 1)), np.repeat(vis2*fade*.45, ROW)[:, None]], 1)
    def exit(s): p = s.hitp(3); return np.array((p[0], s.dy(s.tc[3]+.5)+.35, p[2]-.1))
    def thrust(s, T, ks, R, U, cp):
        a = T-s.tc[3]+.035
        if a < 0: return
        g, d = s.A[ks, :3], s.A[ks, 3:]; g0 = s.A[round(s.C[3]*FPS*s.sub)]; fr, dr = g0[:3], g0[3:]
        if a < .34:
            st = 0 if a < .10 else 1 if a < .16 else 2 if a < .23 else 3; L = 9.2*(1-math.exp(-a/.022)); base = fr+dr*.9; al = 1-ss(.24, .34, a); wd = 1.25*(1-.45*ss(.05, .3, a)); uv = (0, (3-st)/4+.004, 1, (4-st)/4-.004)
            for n in ((1,0,.25), (-.25,0,1)): n = np.array(n)/np.linalg.norm(n); s.spear.add(base+dr*L*.5, dr*L*.5, n*wd, (1,1,1), al, uv)
        for j, (dl, y, z0, z1) in enumerate(((0, 1.2, .5, 1.9), (.03, 4.4, .5, 2.6), (.06, 7.0, .4, 2.0))[:TIER]):   # rings across the thrust: the view from behind sees them full on
            b = a-dl-.02
            if 0 <= b < .26: q = b/.26; z = z0+(z1-z0)*(1-(1-q)**3); s.ring.add(fr+dr*(y+1.6*q), (z,0,0), (0,0,z), ICE*.5+WHT*.5, .75*(1-q)**1.2)
        b = T-s.tc[3]; ex = s.exit(); ez = np.array((0, 0, 1.)); ex_ = np.array((1., 0, 0))
        if 0 <= b < .36:           # a ring of frost needles opens around the wound, facing the player
            q = b/.36; z = 3.5*(1-math.exp(-b/.03)); c, n = math.cos(.3+q*.25), math.sin(.3+q*.25); s.frost.add(ex-np.array((0,.9,0)), (ex_*c+ez*n)*z, (ez*c-ex_*n)*z, (1.1,1.1,1.1), 1-ss(.35, 1, q))
        if -.05 <= b < .16:        # lines of speed around the thrust: from behind they fan out from the target
            q = (b+.05)/.21
            for j in range((0, 6, 10, 14)[TIER]):
                an = j*2.4; ra = .9+.55*((j*7) % 5)/2; y0 = 1.5+9*q+(j % 3); Ls = (2.6+(j % 4)*.7)*(1-q*.6); o = np.array((ra*math.cos(an), 0, ra*math.sin(an))); p = fr+dr*y0+o; side = np.cross(dr, cp-p); side /= np.linalg.norm(side)+1e-6; s.need.add(p, side*.055, dr*Ls, WHT*1.2, math.sin(math.pi*min(1, q*.9+.1)))
        if 0 <= b < .42:
            for dv, L, w, dl, sp in s.spk:
                q = 1-math.exp(-max(0, b-dl-.02)/.028); s.crystal(ex+dv*L*q*.42, dv, L*q, w*q, sp)
        if 0 <= b < .95:
            for p, L, dl, ax, sp in s.row:
                c = b-dl-.03; q = (1-math.exp(-max(0, c)/.03))*(1-ss(.55, .9, c)); s.crystal(p+np.array((0,0,L*q*.20)), ax, L*q*1.3, 2.0*q, sp)
