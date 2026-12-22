import math, os
import rig, keys
from mathutils import Vector as V, Quaternion as Q
CH = {}
def build():
    CH.clear(); last = None
    for t, d in keys.KEYS:
        for k, v in d.items():
            if k == "blade":
                q = rig.sword_quat(*v)
                if last:  # a jian has two edges: take whichever facing turns the wrist least, then the nearer sign
                    q2 = q @ Q((0, 0, 1), math.pi)
                    if abs(q2.dot(last)) > abs(q.dot(last)): q = q2
                    if q.dot(last) < 0: q = -q
                last = q; k, v = "swordQ", tuple(q)
            elif not isinstance(v, tuple): v = (v,)
            CH.setdefault(k, []).append((t, tuple(v)))
def control(t):
    c = {}
    for k, tr in CH.items():
        tt = max(0, t - keys.LAG.get(k, 0) * min(1, (keys.DUR - t) / .3))
        ts = [a for a, _ in tr]
        v = [rig.pchip(ts, [b[i] for _, b in tr], tt) for i in range(len(tr[0][1]))]
        c[k] = Q(v).normalized() if k == "swordQ" else v[0] if len(v) == 1 else v
    br = math.sin(t * 2 * math.pi / 2.6)  # breathing so holds never freeze
    c["chestR"][1] += .9 * br; c["hip"][2] += .012 * br; c["grip"][2] += .02 * br
    return c
def root(t):
    ts = [r[0] for r in keys.ROOT]
    return rig.pchip(ts, [r[1] for r in keys.ROOT], t), rig.pchip(ts, [r[2] for r in keys.ROOT], t)
SMOOTH_CTRL, SMOOTH_ARM = [float(x) for x in os.environ.get("SM", ".028,.055").split(",")]  # seconds (gaussian sigma): body/hand paths, elbow side + wrist twist
def gauss(tracks, sigma, fps):
    """tracks: list of equal-length float lists over time -> smoothed copy (ends held)"""
    r = int(3 * sigma * fps) + 1; k = [math.exp(-.5 * (i / (sigma * fps)) ** 2) for i in range(-r, r + 1)]; z = sum(k); n = len(tracks)
    return [[sum(k[j + r] * tracks[min(n - 1, max(0, i + j))][c] for j in range(-r, r + 1)) / z for c in range(len(tracks[0]))] for i in range(n)]
def bake(fps=60):
    build(); N = round(keys.DUR * fps) + 1; C = [control(i / fps) for i in range(N)]
    for k in CH:
        one = not hasattr(C[0][k], "__len__"); S = gauss([[c[k]] if one else list(c[k]) for c in C], SMOOTH_CTRL, fps)
        for c, v in zip(C, S): c[k] = Q(v).normalized() if k == "swordQ" else v[0] if one else v
    # pass 1 finds elbow side and wrist twist frame by frame, pass 2 re-solves with those tracks smoothed
    prev = None; tr = []
    for c in C: _, prev = rig.solve(c, prev); tr.append([prev["tw"]["R"], prev["tw"]["L"], *prev["side"]["R"], *prev["side"]["L"]])
    out = []
    for i, (c, v) in enumerate(zip(C, gauss(tr, SMOOTH_ARM, fps))):
        W, info = rig.solve(c, None, dict(tw=dict(R=v[0], L=v[1]), side=dict(R=V(v[2:5]), L=V(v[5:8])))); out.append((i / fps, W, info))
    return out
