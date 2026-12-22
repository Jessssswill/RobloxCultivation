# the shipped v2 clip on the same rig, for side-by-side previews (same sampler, lag and grip as SwordCombo.lua)
import re, math, os
from mathutils import Vector as V, Matrix as M
import rig
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../luau/ReplicatedStorage/IceLotus.lua")
LAG = dict(LT=0, RUL=0, LUL=0, RLL=.01, LLL=.01, RF=.015, LF=.015, UT=.018, H=.05, RUA=.03, LUA=.04, RLA=.045, LLA=.055, RH=.055, LH=.06)
KEYS = []
for l in open(SRC, encoding="utf8"):
    m = re.match(r"\s*\{ ([\d.]+), \{ (LT.*)", l)
    if m: KEYS.append((float(m[1]), {k: [float(x) for x in v.split(",")] for k, v in re.findall(r"(\w+) = \{ ([^}]*) \}", m[2])}, "snap" in l, 'ease = "in"' in l))
ROOT = [(0,0,0),(1.9,0,0),(2.02,20,0),(2.55,21,0),(2.62,21,0),(3.02,23,10),(3.26,23.5,10.5),(3.42,24,0),(5.4,24,0)]
def ch(k, j, i): v = k[1].get(j, []); return v[i] if i < len(v) else 0
def samp(j, i, t):
    K = KEYS; n = len(K)
    if t <= K[0][0]: return ch(K[0], j, i)
    if t >= K[-1][0]: return ch(K[-1], j, i)
    k = 0
    while k < n - 2 and t > K[k + 1][0]: k += 1
    a, b = K[k], K[k + 1]; u = (t - a[0]) / (b[0] - a[0])
    if b[2]: u = 1 - (1 - u) ** 3
    elif b[3]: u = u * u
    p0, p1, p2, p3 = ch(K[k - 1] if k else a, j, i), ch(a, j, i), ch(b, j, i), ch(K[min(k + 2, n - 1)], j, i)
    return .5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
def solve(t):
    T = {}
    for j in rig.PARENT:
        x, y, z, px, py, pz = [samp(j, i, max(0, t - LAG[j])) for i in range(6)]
        R = M.Rotation(math.radians(x), 3, "X") @ M.Rotation(math.radians(y), 3, "Y") @ M.Rotation(math.radians(z), 3, "Z")
        T[j] = (rig.C @ R @ rig.C.transposed(), rig.C @ V((px, py, pz)))
    W = {"LT": (T["LT"][0], V((0, 0, rig.REST_HIP)) + T["LT"][1])}
    def add(j, p, off): R, q = W[p]; W[j] = (R @ T[j][0], q + R @ V(off))
    add("UT", "LT", (0, 0, rig.WAIST)); add("H", "UT", (0, 0, rig.NECK))
    for s, g in (("R", 1), ("L", -1)):
        add(s + "UA", "UT", (rig.SHX * g, 0, rig.SHZ)); add(s + "LA", s + "UA", (rig.UA.x * g, 0, rig.UA.z)); add(s + "H", s + "LA", (0, 0, -rig.LA))
        add(s + "UL", "LT", (rig.HIPX * g, 0, 0)); add(s + "LL", s + "UL", (0, 0, -rig.UL)); add(s + "F", s + "LL", (0, 0, -rig.LL))
    R, q = W["RH"]; W["SW"] = (R @ M.Rotation(math.pi, 3, "X"), q + R @ V((0, 0, -rig.GRIP)))
    a = next(i for i in range(len(ROOT) - 1) if t <= ROOT[i + 1][0]) if t < 5.4 else len(ROOT) - 2
    p, r = ROOT[a], ROOT[a + 1]; u = min(1, (t - p[0]) / (r[0] - p[0])); u = 1 - (1 - u) ** 2
    return W, p[1] + (r[1] - p[1]) * u, p[2] + (r[2] - p[2]) * u
