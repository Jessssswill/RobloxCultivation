# R15 rig solver for skill animation (run inside Blender's Python).
# Space: Blender axes = character axes: x right, y forward, z up, studs, ground z=0. Roblox (x,y,z) -> (x,-z,y).
# Joint offsets were read from an R15 avatar in the place (AnimationConstraint attachments, all unrotated).
# You pose hands, feet and the BLADE; two-bone IK finds the joints. The sword's angle in the fist is its own channel
# (GRIP), because the default tool grip points the blade straight along the forearm like a spear.
import math
from mathutils import Vector as V, Matrix as M, Quaternion as Q
def rz(d): return M.Rotation(math.radians(d), 3, "Z")
def rx(d): return M.Rotation(math.radians(d), 3, "X")
def ry(d): return M.Rotation(math.radians(d), 3, "Y")
def ypr(y, p, r): return rz(y) @ rx(p) @ ry(r)
REST_HIP = 2.193
WAIST, NECK, HEAD_C = 0.4005, 1.698, 0.5758
SHX, SHZ = 0.9716, 1.4465
UA, LA, HAND, GRIP = V((0.5005, 0, -0.774)), 0.807, 0.1316, 0.2894   # shoulder->elbow, elbow->wrist, wrist->hand centre / grip point
HIPX, UL, LL, ANK = 0.4979, 0.9206, 1.0099, 0.262
SWORD_SCALE = 0.714
SOFT = 1.38
ELBOW_STEP, TWIST_STEP = 16, 22  # degrees per baked frame (60 fps)
def clampf(x, a, b): return max(a, min(b, x))
def frame_to(local_v, local_h, target, hint):
    """rotation taking local_v onto target's direction, with local_h's side component turned towards hint"""
    a = local_v.normalized(); b = target.normalized()
    def basis(n, s):
        s = s - n * s.dot(n)
        if s.length < 1e-5: s = n.orthogonal()
        s.normalize(); return M((n, s, n.cross(s))).transposed()
    return basis(b, hint) @ basis(a, local_h).transposed()
def solve_arm(sh, R_chest, wrist, hint, side):
    ua = V((UA.x * side, 0, UA.z))
    d = wrist - sh
    L = max(d.length, 0.62)
    if L > SOFT: L = SOFT + (1.65 - SOFT) * (1 - math.exp(-(L - SOFT) / (1.65 - SOFT)))  # soft IK: never snaps straight
    c = clampf((L * L - ua.length_squared - LA * LA) / (2 * LA * abs(UA.z)), -0.95, 1)
    th = math.degrees(math.acos(c))
    w = ua + rx(th) @ V((0, 0, -LA))
    R = frame_to(w, ua, d, hint)
    el = sh + R @ ua
    return R, R @ rx(th), el, sh + R @ w, th
def solve_leg(hip, ankle, hint):
    d = ankle - hip
    L = clampf(d.length, 0.55, UL + LL - 0.004)
    c = clampf((L * L - UL * UL - LL * LL) / (2 * UL * LL), -1, 1)
    th = -math.degrees(math.acos(c))
    w = V((0, 0, -UL)) + rx(th) @ V((0, 0, -LL))
    R = frame_to(w, V((0, 1, 0)), d, hint)
    return R, R @ rx(th), hip + R @ V((0, 0, -UL)), hip + R @ w
def twist_about(R, axis_local, world_dir, ref_local):
    """signed angle to spin R about axis_local so ref_local faces world_dir"""
    v = R.transposed() @ world_dir
    a = axis_local.normalized(); v = v - a * v.dot(a); r = ref_local - a * ref_local.dot(a)
    return math.degrees(math.atan2(a.dot(r.cross(v)), r.dot(v))), v.length
def solve(c, prev=None, fixed=None):
    """c: control dict -> parts {name:(R,pos of the joint)}, sword (R,pos), info. prev keeps hand twist continuous; fixed = smoothed {tw, side} from a first pass."""
    T = rz(c["turn"]); W = {}; info = {}
    vec = lambda k: V(c[k])
    RP = T @ ypr(*c["hipR"]); P = T @ vec("hip")
    W["LT"] = (RP, P)
    RC = RP @ ypr(*c["chestR"]); PC = P + RP @ V((0, 0, WAIST))
    W["UT"] = (RC, PC)
    RH = T @ ypr(*c["headR"]); W["H"] = (RH, PC + RC @ V((0, 0, NECK)))
    # sword frame: local z = blade, local x = edge
    S = c["swordQ"].to_matrix() @ rz(c.get("roll", 0)); S = T @ S  # roll = sword spun about its own blade
    blade = S.col[2].copy()
    grip = T @ vec("grip")
    tw_prev = (prev or {}).get("tw", {})
    info["tw"] = {}
    side_prev = (prev or {}).get("side", {}); info["side"] = {}
    def arm(tag, side, gp, thumb, hint, rev, pitch_max):
        sh = PC + RC @ V((SHX * side, 0, SHZ))
        # elbow side: may only travel ELBOW_STEP degrees per frame, so the arm never pops when the hint lines up with it
        n = (gp - sh).normalized(); s = hint.normalized() - n * hint.normalized().dot(n)
        if fixed: s = RC @ fixed["side"][tag]; s = s - n * s.dot(n)
        elif tag in side_prev:
            p = RC @ side_prev[tag]; p = (p - n * p.dot(n)).normalized()
            a = math.degrees(math.atan2(n.dot(p.cross(s)), p.dot(s))) * min(1, s.length / .3)
            s = M.Rotation(math.radians(clampf(a, -ELBOW_STEP, ELBOW_STEP)), 3, n) @ p
        hint = s.normalized(); info["side"][tag] = RC.transposed() @ hint
        fd = (gp - sh).normalized()
        for _ in range(12):
            RU, RL, el, wr, th = solve_arm(sh, RC, gp - fd * GRIP, hint, side)
            tw, amt = twist_about(RL, V((0, 0, -1)), thumb, V((0, 1, 0)))
            tw = tw + 180 * rev
            p0 = tw_prev.get(tag, 0.0)
            while tw - p0 > 180: tw -= 360
            while tw - p0 < -180: tw += 360
            if fixed: tw = fixed["tw"][tag]
            elif tag in tw_prev:  # same for the wrist: ignore the target while the blade runs along the forearm (undefined twist)
                tw = p0 + clampf((tw - p0) * min(1, amt / .45), -TWIST_STEP, TWIST_STEP)
            RL2 = RL @ M.Rotation(math.radians(tw * 0.5), 3, V((0, 0, -1)))
            RHd = RL @ M.Rotation(math.radians(tw), 3, V((0, 0, -1)))
            t = RHd.transposed() @ thumb
            # tilt the wrist towards the blade, but only as far as a wrist goes; GRIP takes the rest
            el_a = math.degrees(math.atan2(t.z, abs(t.y) + .25)) * (1 - 2 * rev)
            RHd = RHd @ rx(clampf(el_a * 0.45, -pitch_max, pitch_max))
            nd = -(RHd.col[2]); fd = (fd + nd).normalized()
        info["tw"][tag] = tw
        info[tag + "bend"] = th; info[tag + "reach"] = (wr + nd * GRIP - gp).length
        W[tag + "UA"] = (RU, sh); W[tag + "LA"] = (RL2, el); W[tag + "H"] = (RHd, wr)
        return wr + nd * GRIP
    g = arm("R", 1, grip, blade, T @ vec("elbR"), c["rev"], 32)
    W["SW"] = (S, g)
    on = c["two"]
    lh_free = T @ vec("lh")
    hilt = g - blade * 0.46
    lt = lh_free.lerp(hilt, on)
    fd = T @ vec("lthumb")
    th = (fd.normalized().lerp(blade * (1 - 2 * c["rev"]), on))
    if th.length < 0.05: th = V((0, 0, 1))
    arm("L", -1, lt, th.normalized(), T @ vec("elbL"), 0, 32)
    for tag, side in (("R", 1), ("L", -1)):
        hipj = P + RP @ V((HIPX * side, 0, 0))
        r, f, u, yaw, pit = c["foot" + tag]   # sole centre, yaw, heel lift (toe pivot)
        RF = T @ rz(yaw) @ rx(-pit)
        toe = T @ V((r, f, u)) + T @ rz(yaw) @ V((0, 0.45, 0))
        ank = toe + RF @ V((0, -0.45, ANK))
        hint = (T @ rz(yaw + c["knee" + tag]) @ V((0, 1, 0)))
        RU, RL, kn, an = solve_leg(hipj, ank, hint)
        info[tag + "foot"] = (an - ank).length
        W[tag + "UL"] = (RU, hipj); W[tag + "LL"] = (RL, kn); W[tag + "F"] = (RF, an)
    return W, info
# ---- joint Transforms for Roblox: Transform = parentR^-1 * childR (attachments are unrotated); LT also carries translation
PARENT = dict(LT=None, UT="LT", H="UT", RUA="UT", RLA="RUA", RH="RLA", LUA="UT", LLA="LUA", LH="LLA",
              RUL="LT", RLL="RUL", RF="RLL", LUL="LT", LLL="LUL", LF="LLL")
C = M(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # Roblox -> Blender
def transforms(W):
    out = {}
    for j, p in PARENT.items():
        R = W[j][0] if p is None else W[p][0].transposed() @ W[j][0]
        out[j] = (C.transposed() @ R @ C).to_quaternion()
    hip = W["LT"][1] - V((0, 0, REST_HIP))
    hand = W["RH"][0].transposed() @ W["SW"][0]
    return out, C.transposed() @ hip, hand
# ---- time-aware smoothing (Fritsch-Carlson): real key times, continuous speed through keys, no overshoot
def pchip(ts, ys, t):
    n = len(ts)
    if t <= ts[0]: return ys[0]
    if t >= ts[-1]: return ys[-1]
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    def m(i):
        if i == 0 or i == n - 1: return 0.0
        if d[i - 1] * d[i] <= 0: return 0.0
        a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        return (a + b) / (a / d[i - 1] + b / d[i])
    k = 0
    while t > ts[k + 1]: k += 1
    u = (t - ts[k]) / h[k]; m0, m1 = m(k) * h[k], m(k + 1) * h[k]
    return ys[k] * (1 + 2 * u) * (1 - u) ** 2 + m0 * u * (1 - u) ** 2 + ys[k + 1] * u * u * (3 - 2 * u) + m1 * u * u * (u - 1)
def sword_quat(blade, edge):
    b = V(blade).normalized(); e = V(edge); e = (e - b * e.dot(b)).normalized()
    return M((e, b.cross(e), b)).transposed().to_quaternion()
