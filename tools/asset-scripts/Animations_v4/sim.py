import re, math
import numpy as np

# ---------- tiny Lua table parser ----------
def tokens(s):
    s = re.sub(r"--[^\n]*", "", s)
    for m in re.finditer(r'-?\d+\.?\d*|[A-Za-z_]\w*|"[^"]*"|[{}=,]', s):
        yield m.group(0)

def parse_table(toks, env):
    arr, d = [], {}
    while True:
        t = next(toks)
        if t == "}": break
        if t == ",": continue
        nxt = None
        if re.match(r"[A-Za-z_]\w*$", t) and t not in ("true", "false"):
            nxt = next(toks)
            if nxt == "=":
                d[t] = value(next(toks), toks, env); continue
            arr.append(env[t]); t = nxt
            if t == "}": break
            continue
        arr.append(value(t, toks, env))
    if d and arr: d["_arr"] = arr; return d
    return d if d else arr

def value(t, toks, env):
    if t == "{": return parse_table(toks, env)
    if t == "true": return True
    if t == "false": return False
    if t.startswith('"'): return t[1:-1]
    if re.match(r"-?\d", t): return float(t)
    return env[t]

def grab(src, start):
    i = src.index(start); j = src.index("{", i); depth = 0
    for k in range(j, len(src)):
        if src[k] == "{": depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0: return src[j:k + 1]

def load(path):
    src = open(path).read()
    env = {}
    env["READY"] = parse_table(iter(list(tokens(grab(src, "local READY")))[1:]), env)
    lag = parse_table(iter(list(tokens(grab(src, "local LAG")))[1:]), env)
    clips = parse_table(iter(list(tokens(grab(src, "SwordCombo.CLIPS =")))[1:]), env)
    return clips, lag

JOINTS = ["LT", "UT", "H", "RUA", "RLA", "RH", "LUA", "LLA", "LH", "RUL", "RLL", "RF", "LUL", "LLL", "LF"]

def prep(clips, v4):
    for c in clips:
        keys = c["keys"] = [k if isinstance(k, dict) else {"_arr": k} for k in c["keys"]]
        for ki, k in enumerate(keys):
            k["t"], k["p"] = k["_arr"][0], dict(k["_arr"][1])
        if v4:
            for ki, k in enumerate(keys):
                if k.get("bd"):
                    a, b = keys[ki - 1], keys[ki + 1]
                    u = (k["t"] - a["t"]) / (b["t"] - a["t"])
                    for j in JOINTS:
                        if j not in k["p"] and (j in a["p"] or j in b["p"]):
                            pa, pb = a["p"].get(j, []), b["p"].get(j, [])
                            k["p"][j] = [(pa[i] if i < len(pa) else 0) + ((pb[i] if i < len(pb) else 0) - (pa[i] if i < len(pa) else 0)) * u for i in range(6)]
        for k in keys:
            if "H" not in k["p"]:
                lt, ut = k["p"].get("LT", [0, 0, 0]), k["p"].get("UT", [0, 0, 0])
                yaw = ((lt[1] + ut[1]) + 180) % 360 - 180
                k["p"]["H"] = [-(lt[0] + ut[0]) * .55, -yaw * .75, -(lt[2] + ut[2]) * .6]
    return clips

def ch(v, i): return v[i] if v and i < len(v) else 0

def sample(c, j, i, t, v4):
    keys = c["keys"]; n = len(keys)
    if t <= keys[0]["t"]: return ch(keys[0]["p"].get(j), i)
    if t >= keys[-1]["t"]: return ch(keys[-1]["p"].get(j), i)
    k = 0
    while k < n - 2 and t > keys[k + 1]["t"]: k += 1
    a, b = keys[k], keys[k + 1]
    u = (t - a["t"]) / max(1e-4, b["t"] - a["t"])
    if b.get("snap"): u = 1 - (1 - u) ** 3
    elif v4 and b.get("ease") == "in": u = u * u
    p0 = ch(keys[k - 1]["p"].get(j) if k > 0 else a["p"].get(j), i)
    p1, p2 = ch(a["p"].get(j), i), ch(b["p"].get(j), i)
    p3 = ch(keys[k + 2]["p"].get(j) if k + 2 < n else b["p"].get(j), i)
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)

def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def cf(rx, ry, rz, x=0, y=0, z=0):
    M = np.eye(4); M[:3, :3] = Rx(math.radians(rx)) @ Ry(math.radians(ry)) @ Rz(math.radians(rz)); M[:3, 3] = [x, y, z]; return M
def lerp(A, B, w):  # good enough for preview: blend matrices then re-orthonormalise
    M = A * (1 - w) + B * w; u, _, vt = np.linalg.svd(M[:3, :3]); M[:3, :3] = u @ vt; return M
def euler_yxz(M):
    R = M[:3, :3]; rx = math.asin(max(-1, min(1, -R[1, 2]))); ry = math.atan2(R[0, 2], R[2, 2]); return rx, ry
def T(x, y, z): M = np.eye(4); M[:3, 3] = [x, y, z]; return M


def walk_anim(j, ph, walking):
    """stand-in for what the Animator + WeaponLife write when no attack plays: sword hold on the arm, walk cycle on the legs"""
    if j == "RUA": return cf(19, 0, 0)       # toolnone hold (79) + WeaponLife idle stance (-60)
    if j == "RLA": return cf(50, 0, 0)
    if j == "LUA": return cf(4 * math.sin(ph) if walking else 0, 0, -6)
    if j == "LLA": return cf(12, 0, 0)
    if not walking: return np.eye(4)
    s = math.sin(ph)
    if j == "RUL": return cf(-30 * s, 0, 0)
    if j == "LUL": return cf(30 * s, 0, 0)
    if j == "RLL": return cf(-45 * max(0, math.sin(ph + 1.3)), 0, 0)
    if j == "LLL": return cf(-45 * max(0, math.sin(ph + 1.3 + math.pi)), 0, 0)
    if j == "LT": return cf(0, 6 * s, 0, 0, -0.06 + 0.1 * abs(math.cos(ph)), 0)
    return np.eye(4)

LOWER = {"LT", "RUL", "LUL", "RLL", "LLL", "RF", "LF"}

def simulate(clips, lag, v4, walking, fps=30, lead=0.35, tail=0.7):
    """frames for the whole 4-hit chain (clicks spammed): list of dicts {tr, grip, dist}"""
    frames = []
    ph, dist, grip = 0.0, 0.0, 55.0
    def idle_frame(n):
        nonlocal ph, dist, grip, cur
        for _ in range(n):
            spd = 16 if walking else 0
            dist += spd / fps; ph += 2 * math.pi * 0.9 / fps * (1 if spd else 0)
            grip += (55 - grip) * min(1, 8 / fps)
            out = {}
            for j in JOINTS:
                out[j] = lerp(cur[j], walk_anim(j, ph, walking), 0.35)
            cur = out
            frames.append({"tr": out, "grip": grip, "dist": dist})
    cur = {j: walk_anim(j, 0, walking) for j in JOINTS}
    idle_frame(int(lead * fps))
    for ci, c in enumerate(clips):
        last = ci == len(clips) - 1
        nxt_at = c["contact"][-1] + 0.16 if not last else c["dur"]
        frm = dict(cur); t = 0.0
        chained = ci > 0
        fade_in_time = max(0.09, c["keys"][1]["t"] * 0.85) if (v4 and chained) else (0.09 if v4 else 0.06)
        speed = (16 * c.get("move", 0.6) if v4 else 0) if walking else 0
        while t < nxt_at - 1e-6:
            t += 1 / fps
            dist += speed / fps; ph += 2 * math.pi * 0.9 * (speed / 16) / fps
            grip += (0 - grip) * min(1, 8 / fps)
            legW = 0 if (walking and v4) else 1
            fin = min(1, t / fade_in_time); fin = fin * fin * (3 - 2 * fin)
            fo = max(0, min(1, (c["dur"] - t) / (0.2 if v4 else 0.18))); fo = fo * fo * (3 - 2 * fo)
            twist = np.eye(4)
            if v4 and legW < 1:
                p = cf(*[sample(c, "LT", i, max(0, t - lag.get("LT", 0)), v4) for i in range(3)])
                rx, ry = euler_yxz(p); twist = cf(math.degrees(rx) * .5, max(-70, min(70, math.degrees(ry) * .85)), 0)
            out = {}
            for j in JOINTS:
                tt = max(0, t - lag.get(j, 0.03))
                pose = cf(*[sample(c, j, i, tt, v4) for i in range(6)])
                anim = walk_anim(j, ph, walking and speed > 0)
                if j == "UT": pose = twist @ pose
                if j in LOWER and legW < 1: pose = lerp(anim, pose, legW)
                pose = lerp(frm[j] if v4 else anim, pose, fin)
                pose = lerp(anim, pose, fo)
                out[j] = pose
            cur = out
            frames.append({"tr": out, "grip": grip, "dist": dist, "clip": ci, "t": t})
    idle_frame(int(tail * fps))
    return frames
