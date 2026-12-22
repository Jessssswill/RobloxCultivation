# print sword direction (character frame: +x right, +y up, -z forward) and tip height for given times
import sys, os
sys.path.insert(0, "/mnt/project-files/assets/Animations/v4"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, numpy as np, sim, clip
T = sim.T
LAG = dict(LT=0, RUL=0, LUL=0, RLL=0.01, LLL=0.01, RF=0.015, LF=0.015, UT=0.018, H=0.05, RUA=0.03, LUA=0.04, RLA=0.045, LLA=0.055, RH=0.055, LH=0.06)
keys = []
for k in clip.KEYS:
    d = {"_arr": [k[0], k[1]]}
    if len(k) > 2: d.update(k[2])
    keys.append(d)
C = sim.prep([{"keys": keys, "contact": clip.CONTACT, "dur": clip.DUR}], True)[0]
def fk(tr):
    W = {"LT": T(0, 2.8, 0) @ tr["LT"]}
    W["UT"] = W["LT"] @ T(0, 0.4, 0) @ tr["UT"]
    for s, sx in (("R", 1), ("L", -1)):
        W[s+"UA"] = W["UT"] @ T(sx*0.95, 1.0, 0) @ tr[s+"UA"]; W[s+"LA"] = W[s+"UA"] @ T(0, -1.1, 0) @ tr[s+"LA"]
        W[s+"H"] = W[s+"LA"] @ T(0, -1.0, 0) @ tr[s+"H"]
        W[s+"UL"] = W["LT"] @ T(sx*0.45, -0.2, 0) @ tr[s+"UL"]; W[s+"LL"] = W[s+"UL"] @ T(0, -1.15, 0) @ tr[s+"LL"]
        W[s+"F"] = W[s+"LL"] @ T(0, -1.15, 0) @ tr[s+"F"]
    W["grip"] = W["RH"] @ T(0, -0.3, 0)
    return W
def at(t):
    tr = {j: sim.cf(*[sim.sample(C, j, i, max(0, t - LAG.get(j, .03)), True) for i in range(6)]) for j in sim.JOINTS}
    W = fk(tr)
    g = W["grip"]; base = (g @ [0, -0.5, 0, 1])[:3]; tip = (g @ [0, -5, 0, 1])[:3]
    d = (tip - base) / np.linalg.norm(tip - base)
    lh = W["LH"][:3, 3]; rh = W["RH"][:3, 3]
    foot = min(W["RF"][1, 3], W["LF"][1, 3])
    return d, tip, lh, rh, foot
for t in map(float, sys.argv[1:]):
    d, tip, lh, rh, foot = at(t)
    print(f"t={t:.2f} blade dir x{d[0]:+.2f} y{d[1]:+.2f} z{d[2]:+.2f} | tip ({tip[0]:+.1f},{tip[1]:+.1f},{tip[2]:+.1f}) | Rhand {np.round(rh,1)} Lhand {np.round(lh,1)} | lowest ankle {foot:+.2f}")
