# The combo that is in the game now (Moon style, clicks spammed), on the same rig, for side-by-side previews.
import os, sys, math
import numpy as np
_h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_h, "../Animations_v4"))
from mathutils import Vector as V, Matrix as M
import sim, moves, rig
LAG = dict(LT=0, RUL=0, LUL=0, RLL=.01, LLL=.01, RF=.015, LF=.015, UT=.018, H=.05, RUA=.03, LUA=.04, RLA=.045, LLA=.055, RH=.055, LH=.06)
SPANS = []
def bake(fps=60):
    C, S = moves.build(); clips = [dict(c, keys=[dict({"_arr": [k["t"], k["p"]]}, **{f: k[f] for f in ("snap", "bd", "ease") if f in k}) for k in c["keys"]]) for c in moves.style_clips(C, S, "Moon")]
    sim.prep(clips, True); F = sim.simulate(clips, LAG, True, False, fps=fps, lead=0, tail=.5); out = []; con = []; SPANS.clear()
    for ci, c in enumerate(clips):
        I = [i for i, f in enumerate(F) if f.get("clip") == ci]; SPANS.append((I[0]/fps, I[-1]/fps)); con.append(round(I[0]/fps+c["contact"][0], 2))
    for f in F:
        T = {j: (rig.C @ M(np.array(f["tr"][j])[:3, :3].tolist()) @ rig.C.transposed(), rig.C @ V(np.array(f["tr"][j])[:3, 3].tolist())) for j in rig.PARENT}
        W = {"LT": (T["LT"][0], V((0, 0, rig.REST_HIP))+T["LT"][1])}
        def add(j, p, off): R, q = W[p]; W[j] = (R @ T[j][0], q+R @ V(off))
        add("UT", "LT", (0, 0, rig.WAIST)); add("H", "UT", (0, 0, rig.NECK))
        for s, g in (("R", 1), ("L", -1)):
            add(s+"UA", "UT", (rig.SHX*g, 0, rig.SHZ)); add(s+"LA", s+"UA", (rig.UA.x*g, 0, rig.UA.z)); add(s+"H", s+"LA", (0, 0, -rig.LA)); add(s+"UL", "LT", (rig.HIPX*g, 0, 0)); add(s+"LL", s+"UL", (0, 0, -rig.UL)); add(s+"F", s+"LL", (0, 0, -rig.LL))
        R, q = W["RH"]; W["SW"] = (R @ M.Rotation(math.pi, 3, "X"), q+R @ V((0, 0, -rig.GRIP))); out.append(W)
    return out, con
