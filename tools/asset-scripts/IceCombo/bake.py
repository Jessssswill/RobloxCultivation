# keys.py -> 60 fps poses, through the skill V rig (IceSkill/anim_v3/rig.py: two-bone IK + sword free in the fist).
import os, sys, math
import numpy as np
_h = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path[:0] = [_h, os.path.join(_h, "../IceSkill/anim_v3")]
from mathutils import Vector as V, Matrix as M, Quaternion as Q
import importlib.util, rig
_s = importlib.util.spec_from_file_location("combo_keys", os.path.join(_h, "keys.py")); keys = importlib.util.module_from_spec(_s); _s.loader.exec_module(keys)
SIG = dict(blade=.0085, grip=.011, footR=.011, footL=.011, turn=.022, headR=.04, lh=.028, elbR=.03, elbL=.03, lthumb=.03)   # gaussian seconds, default .02
LAG = dict(chestR=.012, headR=.03, lh=.03, elbL=.03)   # overlap: these trail the hips
MONO = ("turn", "footR", "footL")                      # no overshoot allowed; the rest takes round (Catmull) curves
def curve(ts, ys, t, mono):
    if t <= ts[0]: return ys[0]
    if t >= ts[-1]: return ys[-1]
    n = len(ts); i = max(j for j in range(n-1) if ts[j] <= t)
    d = lambda j: (ys[j+1]-ys[j])/(ts[j+1]-ts[j])
    def m(j):
        if j in (0, n-1): return 0.
        a, b, h0, h1 = d(j-1), d(j), ts[j]-ts[j-1], ts[j+1]-ts[j]
        if mono: return 0. if a*b <= 0 else 3*(h0+h1)/((2*h1+h0)/a+(h1+2*h0)/b)
        return (a*h1+b*h0)/(h0+h1)
    h = ts[i+1]-ts[i]; u = (t-ts[i])/h
    return ys[i]*(1+2*u)*(1-u)**2+m(i)*h*u*(1-u)**2+ys[i+1]*u*u*(3-2*u)+m(i+1)*h*u*u*(u-1)
def gauss(A, s, fps):
    r = int(3.5*s*fps)+1; w = np.exp(-.5*(np.arange(-r, r+1)/(s*fps))**2); w /= w.sum()
    P = np.pad(A, ((r, r), (0, 0)), "edge"); return np.stack([np.convolve(P[:, c], w, "valid") for c in range(A.shape[1])], 1)
CUT = None
def split(K, R, L):       # one list of (time, value) per channel
    TR = {}
    for t, d in K:
        for k, v in d.items(): TR.setdefault(k, []).append((t, tuple(v) if hasattr(v, "__len__") else (v,)))
    TR["footR"] = [(r[0], r[1:]) for r in R]; TR["footL"] = [(r[0], r[1:]) for r in L]; return TR
def tracks(fps):
    TR = split(keys.K, keys.R, keys.L)
    if CUT:               # an ending: the full combo, sampled finely up to the cut, then the keys of the ending
        for k, tr in CUT[1].items():
            ts = [a for a, _ in tr]; TR[k] = [(t, tuple(curve(ts, [b[c] for _, b in tr], t, k in MONO) for c in range(len(tr[0][1])))) for t in np.arange(0, CUT[0]+.001, .005)]+[x for x in TR[k] if x[0] > CUT[0]+.01]
    N = round(keys.DUR*fps)+1; sub = 4; out = {}
    for k, tr in TR.items():
        ts = [a for a, _ in tr]; lag = LAG.get(k, 0); A = []
        for i in range((N-1)*sub+1):
            t = i/(fps*sub); t = max(0, t-lag*min(1, (keys.DUR-t)/.3)); A.append([curve(ts, [b[c] for _, b in tr], t, k in MONO) for c in range(len(tr[0][1]))])
        out[k] = gauss(np.array(A), SIG.get(k, .02), fps*sub)[::sub]
    return out, N
def ending(n, fps=60):    # hits 1..n and then the closing move
    global CUT; bake(fps); old = keys.K, keys.R, keys.L, keys.DUR
    c, K, R, L, d = keys.ending(n); CUT = (c, split(*old[:3]))
    try: keys.K, keys.R, keys.L, keys.DUR = K, R, L, d; return bake(fps)
    finally: (keys.K, keys.R, keys.L, keys.DUR), CUT = old, None
def bake(fps=60):
    global EDGES
    A, N = tracks(fps); tm = np.arange(N)/fps
    A["blade"] /= np.linalg.norm(A["blade"], axis=1)[:, None]
    br = np.sin(tm*2*np.pi/2.6); A["chestR"][:, 1] += .7*br; A["z"][:, 0] += .01*br
    # edge = the way the blade travels (weighted over ~0.1 s, a jian has two edges so only the line matters)
    T = [rig.rz(a) for a in A["turn"][:, 0]]; wb = np.array([tuple(T[i] @ V(A["blade"][i])) for i in range(N)]); vel = np.gradient(wb, axis=0)*fps
    ten = np.einsum("ni,nj->nij", vel, vel).reshape(N, 9); ten = gauss(ten, .035, fps)
    ten[:] += 1e-3*np.eye(3).ravel(); e_ = []; last = V((-.2, -.95, .2))
    rest = V((-.2, -.95, .2))
    for i in range(N):
        b = wb[i]; Pm = np.eye(3)-np.outer(b, b); q = T[i] @ rest; q = np.array(tuple(q)); w0 = 1.2*(max(0, 1-tm[i]/.12)+max(0, 1-(keys.DUR-tm[i])/.35))**2
        m = Pm @ (ten[i].reshape(3, 3)+w0*20*np.outer(q, q)) @ Pm; w, v = np.linalg.eigh(m); e = V(v[:, 2]); e = -e if e.dot(last) < 0 else e; last = e; e_.append(tuple(e))
    e_ = gauss(np.array(e_), .02, fps)
    if CUT:                    # the roll of the blade is the full combo's up to the cut, then eases into the ending's own
        for i in range(N):
            u = min(1, max(0, (tm[i]-CUT[0])/.18)); u = u*u*(3-2*u); b = V(wb[i]).normalized(); o_ = V(EDGES[min(i, round(CUT[0]*fps))]); o_ = (o_-b*o_.dot(b)).normalized(); n_ = V(e_[i]); n_ = (n_-b*n_.dot(b)).normalized()
            a_ = math.atan2(b.dot(o_.cross(n_)), o_.dot(n_)); e_[i] = tuple(Q(b, a_*u) @ o_)
    else: EDGES = e_
    C = []; prev_q = None
    for i in range(N):
        Ti = T[i].transposed(); o = V((*A["pos"][i], 0)); c = dict(turn=A["turn"][i, 0], hip=(0, 0, A["z"][i, 0]), two=0, rev=0, kneeR=0, kneeL=0)
        for k in ("hipR", "chestR", "headR", "grip", "elbR", "elbL", "lh", "lthumb"): c[k] = list(A[k][i])
        RP = rig.ypr(*c["hipR"]); RC = RP @ rig.ypr(*c["chestR"]); c["lh"] = tuple(V(c["hip"])+RP @ V((0, 0, rig.WAIST))+RC @ (V((-rig.SHX, 0, rig.SHZ))+V(c["lh"])))
        q = rig.sword_quat(A["blade"][i], tuple(Ti @ V(e_[i]))); q = -q if prev_q and q.dot(prev_q) < 0 else q; prev_q = q; c["swordQ"] = q
        for f in ("footR", "footL"):
            x, y, z, yaw, lift = A[f][i]; p = Ti @ (V((x, y, 0))-o); c[f] = (p.x, p.y, z, yaw-c["turn"], lift)
        C.append(c)
    prev = None; tr = []
    for c in C: _, prev = rig.solve(c, prev); tr.append([prev["tw"]["R"], prev["tw"]["L"], *prev["side"]["R"], *prev["side"]["L"]])
    tr = gauss(np.array(tr, float), .04, fps); out = []
    for i, (c, v) in enumerate(zip(C, tr)):
        W, info = rig.solve(c, None, dict(tw=dict(R=v[0], L=v[1]), side=dict(R=V(v[2:5]), L=V(v[5:8])))); o = V((*A["pos"][i], 0))
        out.append((i/fps, {k: (R, p+o) for k, (R, p) in W.items()}, info))
    return out, A
