# Sword-holding postures: standing, moving at 17 studs/s, sprinting at 28 (the speeds WeaponLife switches on). Preview only, on the basic attack's rig and scene.
# blender -b --factory-startup --python-exit-code 1 -P postur.py -- <outdir> check | sheet [views] | frames <style> <first> <last> | blend <file>
import sys, os, math
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); IC = os.path.normpath(os.path.join(HERE, "../IceCombo")); sys.path.insert(0, IC)
argv = sys.argv[sys.argv.index("--")+1:]; MODE = argv[1]
src = open(os.path.join(IC, "render.py"), encoding="utf-8").read().split("# ---------- preview-only swing trail")[0]      # scene, mannequin, sword v10, cameras
sys.argv = sys.argv[:sys.argv.index("--")+1]+[argv[0], "blend" if MODE == "blend" else "postur"]; __file__ = os.path.join(IC, "render.py"); exec(compile(src, "render.py", "exec"))
# g = grip from the right shoulder, lh = left hand from the left shoulder (both turn with the chest). blade, edge, elbows = body frame. Angles as in keys.py:
# yaw + left, pitch - forward, roll + right. sw = how many degrees the sword arm swings per step, bl = how much of that the blade follows, ls = left arm swing.
REST = dict(lh=(-.50,.10,-1.84), lthumb=(.25,1,.1), elbL=(-.5,-1,-.1), elbR=(.5,-1,-.1), ls=0, sw=0, bl=.5)
MOVE = dict(walk=dict(z=1.98, hipR=(0,-6,0), chestR=(0,-5,0), headR=(0,-2,0), lh=(-.38,.42,-1.36), ls=30, sw=8), run=dict(z=1.84, hipR=(0,-15,0), chestR=(0,-13,0), headR=(0,-5,0), lh=(-.26,.62,-1.02), ls=44, sw=5))
def st(kind, **d): return {**REST, **MOVE.get(kind, {}), **d}
STYLE = {
 "0": dict(idle=st("idle", z=2.08, hipR=(10,-3,0), chestR=(8,-2,0), headR=(0,0,0), g=(.6,.75,-1.06), blade=(.47,.06,.88), edge=(-.2,-.95,.2), elbR=(1,-.8,-.4), lh=(-.25,.95,-1.2), elbL=(-1,-.7,-.3)),   # in the game now
           walk=st("walk", g=(.62,.5,-1.2), blade=(.55,-.2,.8), edge=(-.2,-.95,.2), elbR=(1,-.8,-.4), sw=11), run=st("run", g=(.62,-.85,-1.3), blade=(.3,-.92,.25), edge=(0,0,-1))),
 "1": dict(idle=st("idle", z=2.15, hipR=(-12,1,1), chestR=(-6,3,-1), headR=(6,1,0), g=(.72,.12,-1.76), blade=(.84,.34,-.41), edge=(0,0,-1), lh=(-.52,-.06,-1.84)),        # low, out to the side
           walk=st("walk", g=(.80,-.34,-1.60), blade=(.74,-.54,-.34), edge=(0,0,-1), sw=6), run=st("run", g=(.64,-1.12,-1.26), blade=(.46,-.86,-.17), edge=(0,0,-1), sw=4)),
 "2": dict(idle=st("idle", z=2.16, hipR=(8,2,0), chestR=(4,3,0), headR=(-4,1,0), g=(.80,-.32,-1.74), blade=(.20,-.36,.91), edge=(1,0,0), lh=(1.0,.96,-1.0), lthumb=(.4,.2,1), elbL=(-1,.1,-.4)),   # blade up behind the arm
           walk=st("walk", g=(.76,-.48,-1.66), blade=(.20,-.44,.87), edge=(1,0,0), sw=3, hipR=(0,-3,0), chestR=(0,-2,0), lh=(1.0,.96,-1.0), lthumb=(.4,.2,1), elbL=(-1,.1,-.4), ls=2),
           run=st("run", g=(.66,-1.02,-1.40), blade=(.24,-.74,.62), edge=(1,0,0), sw=3)),
 "3": dict(idle=st("idle", z=2.14, hipR=(-10,1,-1), chestR=(-5,3,1), headR=(8,0,2), g=(.74,1.02,.20), blade=(-.20,-.87,.45), edge=(.2,-.45,-.87), elbR=(.8,.1,-1), lh=(-.52,-.02,-1.84)),   # resting on the shoulder
           walk=st("walk", g=(.74,1.0,.30), blade=(-.20,-.86,.47), edge=(.2,-.45,-.87), elbR=(.8,.1,-1), sw=2), run=st("run", g=(.74,.98,.42), blade=(-.16,-.88,.45), edge=(.2,-.45,-.87), elbR=(.8,.1,-1), sw=2))}
FEET = {"0": ((.62,-.35,0,-28,0), (-.52,.4,0,8,0)), "1": ((.86,-.16,0,-30,0), (-.72,.20,0,16,0)), "2": ((.42,.12,0,-14,0), (-.46,-.14,0,14,0)), "3": ((.80,.10,0,-30,0), (-.66,-.14,0,20,0))}
GAIT = dict(walk=dict(v=17, T=.54, a=.78, b=-1.08, h=.62, bob=.10, tw=7), run=dict(v=28, T=.43, a=.86, b=-1.42, h=.95, bob=.13, tw=10))
SEG = [("idle", 2.4), ("walk", 2.0), ("run", 2.0), ("idle", 1.4)]; DUR = sum(d for _, d in SEG)
sm = lambda u: (lambda x: x*x*(3-2*x))(min(1, max(0, u)))
def weights(t):
    w = dict(idle=0, walk=0, run=0); c = 0; cur = SEG[0][0]; prev = cur
    for i, (n, d) in enumerate(SEG):
        if t >= c or i == 0: prev, cur, t0 = (SEG[i-1][0] if i else n), n, c
        c += d
    u = sm((t-t0)/.38) if prev != cur else 1; w[prev] += 1-u; w[cur] += u; return w
def foot(g, ph, x):
    s = (g["a"]-g["b"])/g["v"]/g["T"]; ph %= 1
    if ph < s: u = ph/s; return (x, g["a"]+(g["b"]-g["a"])*u, 0, -6*(1 if x > 0 else -1), max(0, u-.35)/.65*46)
    u = (ph-s)/(1-s); e = sm(u); return (x, g["b"]+(g["a"]-g["b"])*e, g["h"]*math.sin(math.pi*u**.8), -6*(1 if x > 0 else -1), 46+(62-46)*math.sin(math.pi*min(1, u*1.6)*.5) if u < .6 else 62*(1-sm((u-.6)/.4))-4*sm((u-.6)/.4))
def mix(ws, f): v = [(w, f(n)) for n, w in ws.items() if w > 0]; return [sum(w*x[i] for w, x in v) for i in range(len(v[0][1]))]
def ctrl(name, t, ph, ws):
    P = STYLE[name]; G = GAIT; mv = ws["walk"]+ws["run"]; sn = math.sin(2*math.pi*ph); cs2 = math.cos(4*math.pi*(ph-.16)); br = math.sin(2*math.pi*.26*t); slow = math.sin(2*math.pi*.11*t+.8)
    c = dict(turn=0, two=0, rev=0, kneeR=-8*(1-mv), kneeL=8*(1-mv)); V3 = lambda k: V(mix(ws, lambda n: P[n][k])); one = lambda k: mix(ws, lambda n: (P[n].get(k, 0),))[0]
    tw = sum(ws[n]*G[n]["tw"] for n in G)*sn; bob = sum(ws[n]*G[n]["bob"] for n in G)*-cs2; idle = ws["idle"]
    z = one("z")+bob+.012*br*idle; hR, cR, dR = V3("hipR"), V3("chestR"), V3("headR")
    c["hipR"] = (hR.x+tw*.7, hR.y, hR.z); c["chestR"] = (cR.x-tw*1.7+.6*slow*idle, cR.y+1.3*br*idle, cR.z); c["headR"] = (dR.x+1.5*slow*idle, dR.y-.6*br*idle, dR.z); c["hip"] = (0, 0, z)
    RP = rig.ypr(*c["hipR"]); RC = RP @ rig.ypr(*c["chestR"]); PC = V(c["hip"])+RP @ V((0, 0, rig.WAIST)); lag = math.sin(2*math.pi*(ph-.06))
    a = one("sw")*sn*mv; al = -one("ls")*sn*mv
    c["grip"] = tuple(PC+RC @ (V((rig.SHX, 0, rig.SHZ))+rig.rx(a+1.2*br*idle) @ V3("g"))); c["lh"] = tuple(PC+RC @ (V((-rig.SHX, 0, rig.SHZ))+rig.rx(al+1.0*br*idle) @ V3("lh")))
    b = rig.rx(one("bl")*one("sw")*lag*mv+1.6*math.sin(2*math.pi*.26*t-.7)*idle) @ rig.rz(2.2*slow*idle) @ V3("blade").normalized(); c["_b"] = b.normalized(); c["_e"] = V3("edge")
    for k in ("elbR", "elbL", "lthumb"): c[k] = tuple(V3(k))
    for f, i, x, o in (("footR", 0, .42, .0), ("footL", 1, -.42, .5)):
        c[f] = tuple(mix(ws, lambda n: FEET[name][i] if n == "idle" else foot(G[n], ph+o, x)))
    return c
def bakestyle(name):
    N = round(DUR*FPS)+1; ph = .1; y = 0; C = []; Y = []; pq = None
    for i in range(N):
        t = i/FPS; ws = weights(t); mv = ws["walk"]+ws["run"]; sp = 17*ws["walk"]+28*ws["run"]; ph += (ws["walk"]/.54+ws["run"]/.43)/FPS; y += sp/FPS; C.append(ctrl(name, t, ph, ws)); Y.append(y)
    B_ = bake.gauss(np.array([tuple(c["_b"]) for c in C]), .05, FPS)       # the blade trails the hand a little and never snaps between stances
    for c, b in zip(C, B_): q = rig.sword_quat(tuple(b), tuple(c["_e"])); q = -q if pq and q.dot(pq) < 0 else q; pq = q; c["swordQ"] = q
    prev = None; tr = []
    for c in C: _, prev = rig.solve(c, prev); tr.append([prev["tw"]["R"], prev["tw"]["L"], *prev["side"]["R"], *prev["side"]["L"]])
    tr = bake.gauss(np.array(tr, float), .04, FPS); S = []; I = []
    for c, v, y in zip(C, tr, Y):
        W, info = rig.solve(c, None, dict(tw=dict(R=v[0], L=v[1]), side=dict(R=V(v[2:5]), L=V(v[5:8])))); S.append({k: (R, p+V((0, y, 0))) for k, (R, p) in W.items()}); I.append(info)
    return S, I, Y
VIEWS["cam"] = ((2.0,-12.0,4.4), 41); VIEWS["front"] = ((5.0,10.8,1.0), 42); VIEWS["samping"] = ((13,1.5,1.2), 40)
AT = dict(idle=1.4, walk=3.62, run=5.6)
def load(name):
    S, I, Y = bakestyle(name); DATA[name] = (S, tassel(S)); return S, I, Y
GROUND = [o for o in sc.objects if o.name.startswith(("lx", "ly", "floor"))]; SHIFT = [0]
def view(v, name, i):
    y = YS[name][i]; g = 4*math.floor(y/4)       # the floor grid (2 studs a line) walks along in whole squares
    for o in GROUND: o.location.y += g-SHIFT[0]
    SHIFT[0] = g; place(name, i); look(v, (.55 if v == "cam" else .75, y, 3.0))
YS = {}
if MODE == "check":
    for n in STYLE:
        S, I, Y = load(n); tip = np.array([tuple(W["SW"][1]+W["SW"][0] @ V((0, 0, TIP))) for W in S]); w = [weights(i/FPS) for i in range(len(S))]
        print("== style", n, "lowest blade", {k: round(float(min(z for z, x in zip(tip[:, 2], w) if x[k] > .99)), 2) for k in AT}, "in transitions", round(float(tip[:, 2].min()), 2), "worst hand/foot miss", {k: round(max(float(i[k]) for i in I), 2) for k in ("Rreach", "Lreach", "Rfoot", "Lfoot")})
        q = [W["SW"][0].to_quaternion() for W in S]; d = [math.degrees(a.rotation_difference(b).angle) for a, b in zip(q, q[1:])]; print("   fastest sword turn %.1f deg/frame at %.2f s" % (max(d), d.index(max(d))/FPS))
        for part, half, cen in (("H", (.56, .56, .62), (0, -.03, .62)), ("UT", (.9, .47, .85), (0, 0, .85)), ("RUA", (.4, .4, .6), (.5, 0, -.42)), ("RUL", (.44, .44, .66), (0, 0, -.47)), ("RLL", (.44, .44, .64), (0, 0, -.41)), ("LUL", (.44, .44, .66), (0, 0, -.47))):
            bad = [i for i, W in enumerate(S) for z in np.arange(.45, TIP, .15) if all(abs(x) < h for x, h in zip(W[part][0].transposed() @ (W["SW"][1]+W["SW"][0] @ V((0, 0, z))-W[part][1])-V(cen), half))]
            if bad: print("   blade inside", part, "for", len(set(bad)), "frames, from", round(bad[0]/FPS, 2), "to", round(bad[-1]/FPS, 2))
    sys.exit()
if MODE == "sheet":
    n_ = int(os.environ.get("PX", 330)); sc.render.resolution_x = sc.render.resolution_y = n_; rows = []; vs = (argv[2] if len(argv) > 2 else "front,cam").split(",")
    for n in STYLE:
        _, _, YS[n] = load(n); rows.append(np.concatenate([(view(v, n, round(t*FPS)), shot())[1] for t in AT.values() for v in vs], 1))
    save(np.concatenate(rows[::-1], 0), out+"/sheet.png")
if MODE == "frames":      # one jpg per frame and camera: <outdir>/<style>_<view>/0001.jpg ; join.py puts them side by side
    sc.render.resolution_x = sc.render.resolution_y = 520; sc.eevee.taa_render_samples = 8; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 94; sc.render.use_persistent_data = True; cur = [None]
    bpy.app.handlers.frame_change_pre.append(lambda *_: view(cur[0][1], cur[0][0], sc.frame_current-1))
    for n in argv[2].split(","):
        _, _, YS[n] = load(n); sc.frame_start = 1; sc.frame_end = int(argv[3]) if len(argv) > 3 else len(YS[n])
        for v in ("front", "cam"): cur[0] = (n, v); sc.render.filepath = out+"/%s_%s/" % cur[0]; bpy.ops.render.render(animation=True)
