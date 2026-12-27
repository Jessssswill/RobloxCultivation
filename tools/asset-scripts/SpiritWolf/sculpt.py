"""Pahat serigala roh jadi mesh padat (SDF -> marching cubes). Keluar: .npz buat dibaca Blender (render.py).
   uv run --no-project --with numpy --with scikit-image --with scipy python sculpt.py <keluar.npz> [voxel]
Satuan = stud. x samping, y belakang (depan = -y), z tinggi dari tanah. Tengah root game ada di z 2.75.
Dipahat separuh (x >= 0) terus dicerminin. Sendi ngikutin tools/studio/rig-serigala.lua."""
import sys, numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes

OUT, H = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.024
rng = np.random.default_rng(7)
V = lambda *a: np.array(a, np.float32)
st = lambda a, b, q: (lambda k: k * k * (3 - 2 * k))(np.clip((q - a) / (b - a), 0, 1))
FUR, NOSE, CLAW, MOUTH, EARIN, TONGUE = range(6)


class Vol:
    """Kotak voxel: D jarak, T posisi di gumpalan bulu (0 pangkal, 1 ujung), S warna acak per gumpalan, M bahan."""

    def __init__(s, lo, hi, h):
        s.lo, s.h = V(*lo), h
        s.n = np.ceil((V(*hi) - s.lo) / h).astype(int)
        s.D = np.full(s.n, 9, np.float32)
        s.T = np.zeros(s.n, np.float32)
        s.S = np.full(s.n, 0.5, np.float32)
        s.M = np.zeros(s.n, np.uint8)

    def box(s, lo, hi):
        a = np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n)
        b = np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, 0, s.n)
        sl = tuple(slice(i, j) for i, j in zip(a, b))
        ax = [(s.lo[i] + s.h * np.arange(a[i], b[i], dtype=np.float32)) for i in range(3)]
        return sl, (ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :])

    def add(s, fn, lo, hi, k=0.1, mat=FUR, tip=None, shade=None, pad=0.05):
        sl, P = s.box(np.asarray(lo) - k - pad, np.asarray(hi) + k + pad)
        if min(p.size for p in P) == 0: return
        r = fn(*P)
        d, t = r if isinstance(r, tuple) else (r, None)
        D = s.D[sl]
        win = d < D
        if t is not None: s.T[sl] = np.where(win, t, s.T[sl])
        elif tip is not None: s.T[sl] = np.where(win, tip, s.T[sl])
        if shade is not None: s.S[sl] = np.where(win, shade, s.S[sl])
        s.M[sl] = np.where(win, mat, s.M[sl])
        g = np.maximum(k - np.abs(D - d), 0) / max(k, 1e-6)
        s.D[sl] = np.minimum(D, d) - g * g * k * 0.25

    def cut(s, fn, lo, hi, k=0.04, mat=None):
        sl, P = s.box(np.asarray(lo) - k, np.asarray(hi) + k)
        d = -fn(*P)
        D = s.D[sl]
        if mat is not None: s.M[sl] = np.where((d > D - 0.015) & (d < 0.12), mat, s.M[sl])
        g = np.maximum(k - np.abs(D - d), 0) / max(k, 1e-6)
        s.D[sl] = np.maximum(D, d) + g * g * k * 0.25

    def at(s, F, p, order=1):
        return map_coordinates(F, ((p - s.lo) / s.h).T, order=order, mode="nearest")

    def normal(s, p, e=0.03):
        g = np.stack([s.at(s.D, p + e * np.eye(3)[i]) - s.at(s.D, p - e * np.eye(3)[i]) for i in range(3)], 1)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)


# ------------------------------------------------------------------ bentuk dasar
def cone(a, ra, b, rb, sx=1.0, pw=2.0):
    a, b = V(*a), V(*b)
    ab = b - a
    L = float(ab @ ab)

    def f(x, y, z):
        t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1] + (z - a[2]) * ab[2]) / L, 0, 1)
        q = (np.abs((x - a[0] - t * ab[0]) / sx) ** pw + np.abs(y - a[1] - t * ab[1]) ** pw + np.abs(z - a[2] - t * ab[2]) ** pw) ** (1 / pw)
        return (q - (ra + (rb - ra) * t)) * min(1, sx)

    m = max(ra, rb) * max(1, sx)
    return f, np.minimum(a, b) - m, np.maximum(a, b) + m


def ell(c, r, tilt=0.0, yaw=0.0):
    """tilt = putar di sumbu x (derajat, + = depan naik), yaw = putar di sumbu z"""
    c, r = V(*c), V(*r)
    ct, st = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    cy, sy = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))

    def f(x, y, z):
        x, y, z = x - c[0], y - c[1], z - c[2]
        x, y = x * cy + y * sy, -x * sy + y * cy
        y, z = y * ct - z * st, y * st + z * ct
        k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
        k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2)
        return k0 * (k0 - 1) / (k1 + 1e-6)

    m = float(r.max())
    return f, c - m, c + m


def lock(pts, up, W, thick=0.45, groove=0.0, root=0.55):
    """Sehelai bulu tebal di sepanjang titik pts: pangkal sedang, gendut di depan, lancip di ujung. up = arah keluar kulit tiap titik."""
    pts = np.asarray(pts, np.float32); seg = len(pts) - 1

    def f(x, y, z):
        best = bt = None
        for i in range(seg):
            a, ab = pts[i], pts[i + 1] - pts[i]
            l2 = float(ab @ ab) + 1e-9
            qx, qy, qz = x - a[0], y - a[1], z - a[2]
            t = np.clip((qx * ab[0] + qy * ab[1] + qz * ab[2]) / l2, 0, 1)
            qx, qy, qz = qx - t * ab[0], qy - t * ab[1], qz - t * ab[2]
            s = (i + t) / seg
            w = W * np.where(s < 0.35, root + (1 - root) * s / 0.35, np.clip(1 - np.clip((s - 0.35) / 0.65, 0, 1) ** 1.35, 0, 1) ** 0.85) + 0.005
            tan = ab / np.sqrt(l2)
            n = up[i] - tan * (up[i] @ tan); n = n / (np.linalg.norm(n) + 1e-9)
            side = np.cross(tan, n)
            ob = qx * side[0] + qy * side[1] + qz * side[2]
            on = qx * n[0] + qy * n[1] + qz * n[2]
            ot = qx * tan[0] + qy * tan[1] + qz * tan[2]
            h = w * thick + 0.008
            q = (np.abs(ob / w) ** 1.45 + np.abs(on / h) ** 1.45) ** 0.69
            dd = np.sqrt(np.maximum((q - 1) * h, 0) ** 2 + ot ** 2) + np.minimum((q - 1) * h, 0)
            if best is None: best, bt = dd, np.broadcast_to(s, dd.shape).copy()
            else:
                win = dd < best
                best = np.where(win, dd, best); bt = np.where(win, s, bt)
        return best, bt

    return f, pts.min(0) - W * 1.1, pts.max(0) + W * 1.1


# ------------------------------------------------------------------ badan
B = Vol((-0.08, -4.95, -0.04), (1.9, 5.6, 5.45), H)
def put(shape, k=0.1, **kw): B.add(*shape, k=k, pad=0.6, **kw)

put(ell((0, -0.95, 3.00), (0.74, 1.50, 0.98), tilt=6), k=0.01)               # rusuk
put(cone((0, -0.3, 3.30), 0.66, (0, 1.5, 3.26), 0.52, 1.05), k=0.35)         # pinggang ramping
put(ell((0, 1.68, 3.12), (0.62, 0.80, 0.66), tilt=-16), k=0.3)               # panggul
put(ell((0.44, -1.58, 3.10), (0.40, 0.62, 0.95), tilt=16), k=0.2)            # bahu
put(ell((0, -1.35, 3.72), (0.38, 0.80, 0.40), tilt=8), k=0.3)                # punuk
put(cone((0, -1.65, 3.40), 0.80, (0, -2.85, 3.80), 0.52, 0.95), k=0.3)       # leher
put(ell((0, -2.05, 2.72), (0.46, 0.55, 0.66), tilt=-20), k=0.3)              # dada depan

# kaki depan: lengan berotot, pergelangan nonjol, telapak besar
put(cone((0.58, -1.72, 2.85), 0.42, (0.70, -1.38, 2.12), 0.29, 0.8), k=0.2)
put(cone((0.69, -1.44, 2.14), 0.27, (0.67, -1.66, 1.35), 0.19, 0.9), k=0.12)
put(cone((0.67, -1.66, 1.35), 0.18, (0.66, -1.74, 0.98), 0.165, 0.92), k=0.08)
put(ell((0.66, -1.76, 0.96), (0.165, 0.18, 0.17)), k=0.09)
put(cone((0.66, -1.75, 0.92), 0.15, (0.66, -1.82, 0.40), 0.175), k=0.09)
# kaki belakang: paha besar, lutut maju, tumit lancip ke belakang
put(ell((0.52, 1.46, 2.66), (0.36, 0.66, 0.88), tilt=26), k=0.22)
put(cone((0.62, 1.38, 2.6), 0.44, (0.70, 1.06, 2.02), 0.30, 0.8), k=0.2)
put(cone((0.70, 1.10, 2.02), 0.28, (0.68, 1.98, 1.30), 0.15, 0.85), k=0.18)
put(cone((0.68, 1.98, 1.34), 0.13, (0.68, 2.20, 1.26), 0.10, 0.85), k=0.1)
put(cone((0.68, 2.10, 1.20), 0.145, (0.66, 1.86, 0.40), 0.165), k=0.09)
for px, py, big in ((0.66, -1.90, 0.96), (0.66, 1.76, 0.90)):                 # telapak
    put(ell((px, py + 0.06, 0.25), (0.26 * big, 0.36 * big, 0.21)), k=0.12)
    for tx, ty in ((-0.20, -0.17), (-0.07, -0.33), (0.07, -0.33), (0.20, -0.17)):
        c = (px + tx * big, py + ty * big, 0.16)
        put(ell(c, (0.088, 0.20, 0.135), tilt=-12, yaw=tx * -60), k=0.035)
        put(cone((c[0] + tx * 0.12, c[1] - 0.15, 0.15), 0.048, (c[0] + tx * 0.35, c[1] - 0.34, 0.03), 0.008), k=0.008, mat=CLAW)

# ------------------------------------------------------------------ kepala: tengkorak lebar, moncong pendek dan tebal
put(ell((0, -3.08, 3.93), (0.55, 0.60, 0.47), tilt=-8), k=0.16)              # tempurung
put(ell((0.30, -3.18, 3.70), (0.31, 0.46, 0.32), tilt=-8), k=0.14)           # pipi
put(cone((0, -3.30, 4.03), 0.33, (0, -3.72, 3.84), 0.25, 1.2), k=0.12)       # dahi
put(cone((0, -3.52, 3.71), 0.335, (0, -4.20, 3.60), 0.235, 0.90, 2.8), k=0.07)     # moncong
put(ell((0.105, -4.17, 3.56), (0.16, 0.24, 0.165)), k=0.06)                  # bibir atas
put(cone((0, -3.66, 3.93), 0.13, (0, -4.26, 3.77), 0.10, 1.25), k=0.05)
for i in range(3):                                                            # kerutan geram
    y0 = -3.86 - i * 0.12
    put(cone((0.10, y0 - 0.03, 3.90 - i * 0.035), 0.030, (0.235, y0 + 0.07, 3.72 - i * 0.02), 0.022), k=0.05)     # batang hidung
put(cone((0.085, -3.90, 3.875), 0.062, (0.43, -3.52, 4.03), 0.055), k=0.08)     # alis galak, nutupin atas mata
put(cone((0.22, -3.74, 3.76), 0.06, (0.48, -3.30, 3.80), 0.09), k=0.08)     # tulang pipi
mouth = lambda y: 3.445 + (y + 4.25) * -0.10 + 0.055 * np.exp(-((y + 3.98) / 0.17) ** 2)
B.cut(lambda x, y, z: np.maximum(np.maximum(z - mouth(y), y + 3.42), 2.9 - z) + 0 * x, (-0.1, -4.9, 2.9), (0.7, -3.35, 3.6), k=0.02, mat=MOUTH)
EYE = V(0.275, -3.70, 3.875)
B.cut(ell(EYE + V(0.05, -0.05, 0), (0.17, 0.15, 0.075), tilt=0, yaw=-44)[0], EYE - 0.3, EYE + 0.3, k=0.03)
put(ell((0, -4.39, 3.71), (0.155, 0.115, 0.125)), k=0.03, mat=NOSE)
put(ell((0, -4.39, 3.77), (0.18, 0.09, 0.07)), k=0.04, mat=NOSE)
B.cut(ell((0.085, -4.50, 3.70), (0.038, 0.06, 0.036), yaw=25)[0], (0, -4.7, 3.6), (0.2, -4.34, 3.8), k=0.015)

# telinga: pendek, lebar, jauh jaraknya, condong ke depan
e0, e1 = V(0.36, -2.96, 4.16), V(0.63, -2.93, 4.90)
ax = (e1 - e0) / np.linalg.norm(e1 - e0)
face = V(0.50, -0.86, 0.1); face -= ax * (face @ ax); face /= np.linalg.norm(face)
side = np.cross(ax, face)
def leaf(w0, th, off, s0=0.0, s1=1.0):
    L = float(np.linalg.norm(e1 - e0))
    def f(x, y, z):
        q = [x - e0[0], y - e0[1], z - e0[2]]
        s = sum(q[i] * ax[i] for i in range(3)) / L
        o = sum(q[i] * side[i] for i in range(3))
        n = sum(q[i] * face[i] for i in range(3)) - off
        c = np.clip((s - s0) / (s1 - s0), 0, 1)
        w = w0 * (1 - c ** 1.7) ** 0.8 * (1 + 0.25 * c) + 0.02
        n = n + 0.8 * o * o
        hh = th * (1 - 0.5 * c)
        q2 = np.sqrt((o / w) ** 2 + (n / hh) ** 2)
        over = np.maximum(np.maximum(s - s1, s0 - s) * L, 0)
        return np.sqrt(np.maximum((q2 - 1) * hh, 0) ** 2 + over ** 2) + np.minimum((q2 - 1) * hh, 0)
    return f, np.minimum(e0, e1) - 0.45, np.maximum(e0, e1) + 0.45
B.add(*leaf(0.30, 0.13, 0.0), k=0.12)
B.cut(leaf(0.215, 0.11, 0.13, 0.12, 0.90)[0], e0 - 0.45, e1 + 0.45, k=0.03, mat=EARIN)

base = Vol.__new__(Vol); base.lo, base.h, base.D = B.lo, B.h, B.D.copy()

# ------------------------------------------------------------------ bulu: helai panjang yang ngalir ngikutin badan
# titik acuan: posisi, arah tumbuh
FLOW = [(p, d) for p, d in [
    ((0.50, -3.00, 3.62), (0.55, 0.85, -0.45)), ((0.35, -2.95, 3.35), (0.25, 0.80, -0.65)), ((0.10, -2.75, 4.35), (0.05, 1.0, 0.22)),
    ((0.00, -2.20, 4.25), (0.00, 1.0, 0.22)), ((0.45, -2.20, 4.05), (0.22, 1.0, -0.05)), ((0.00, -1.40, 4.10), (0.00, 1.0, 0.00)),
    ((0.50, -1.45, 3.85), (0.12, 1.0, -0.28)), ((0.75, -2.25, 3.45), (0.18, 0.95, -0.42)), ((0.80, -1.85, 3.00), (0.08, 0.80, -0.65)),
    ((0.10, -2.75, 3.15), (0.10, 0.55, -0.85)), ((0.10, -2.50, 2.65), (0.05, 0.50, -0.90)), ((0.10, -2.05, 2.10), (0.00, 0.75, -0.65)),
    ((0.85, -1.45, 2.75), (0.02, 0.60, -0.80)), ((0.75, -0.30, 3.05), (0.00, 1.0, -0.28)), ((0.05, -0.20, 3.95), (0.00, 1.0, -0.02)),
    ((0.05, 1.00, 3.80), (0.00, 1.0, -0.03)), ((0.15, -0.30, 2.05), (0.00, 1.0, -0.12)), ((0.55, 0.90, 2.70), (0.00, 0.9, -0.45)),
    ((0.65, 0.90, 3.20), (0.00, 1.0, -0.28)), ((0.40, 2.05, 3.45), (0.02, 0.85, -0.50)), ((0.88, 1.45, 2.65), (0.00, 0.60, -0.80)),
    ((0.55, 2.10, 2.55), (0.00, 0.50, -0.88)), ((0.70, -1.10, 2.05), (0.00, 0.85, -0.55)), ((0.66, -1.50, 1.40), (0.00, 0.35, -0.95)),
    ((0.68, 1.75, 1.65), (0.00, 0.60, -0.80))]]
fp = np.array([p for p, _ in FLOW], np.float32); fd = np.array([d for _, d in FLOW], np.float32)
def flow(p):
    w = 1 / (((p - fp) ** 2).sum(1) ** 2 + 1e-3)
    d = w @ fd
    return d / (np.linalg.norm(d) + 1e-9)

v, _, _, _ = marching_cubes(base.D[::2, ::2, ::2], 0)
v = v * H * 2 + B.lo
v = v[v[:, 0] >= 0]
x, y, z = v.T
nz = base.normal(v, 0.05)
count = 0
def grow(p, L, W, lift, thick=0.45, groove=0.0, wild=0.1, sink=0.03, glow=False, seg=6):
    """Jalan ngikutin arah bulu sambil nempel di kulit: lift = setinggi apa ujungnya lepas (kali panjang)."""
    global count
    count += 1
    mid = p[0] < 0.06
    if mid: p = p * V(0, 1, 1)
    off = V(*rng.normal(0, wild, 3))
    if mid: off[0] = 0
    curl = rng.normal(0, 0.35)
    pts, ups = [], []
    n = base.normal(p[None], 0.05)[0]
    q = p - n * sink
    for i in range(seg + 1):
        s = i / seg
        pts.append(q); ups.append(n)
        d = flow(q) + off + np.cross(n, flow(q)) * (0 if mid else curl * (s - 0.3)) + V(0, 0, -0.22 * s)
        d /= np.linalg.norm(d)
        q = q + d * (L / seg)
        n1 = base.normal(q[None], 0.06)[0]
        dist = base.at(base.D, q[None])[0]
        want = lift * L * np.sin(min(1, (s + 1 / seg)) * 2.0) + W * thick * 0.25 - sink * 0.3
        if dist < 1: q = q + n1 * ((want - dist) * (1.0 if dist < want else 0.45))
        if mid: q = q * V(0, 1, 1)
        if dist < 0.6: n = n * 0.4 + n1 * 0.6; n /= np.linalg.norm(n) + 1e-9
    # sinyal cahaya qi dititip di shade: di atas 1 = helai yang nyala
    B.add(*lock(pts, ups, W, thick, groove), k=0.028, shade=rng.random() + (2 if glow else 0))

def scatter(mask, gap):
    idx = rng.permutation(np.flatnonzero(mask)); keep, cell = [], {}
    for i in idx:
        key = tuple(np.floor(v[i] / gap).astype(int))
        near = [j for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) for j in cell.get((key[0] + a, key[1] + b, key[2] + c), ())]
        if near and np.min(((v[near] - v[i]) ** 2).sum(1)) < gap * gap: continue
        cell.setdefault(key, []).append(i); keep.append(i)
    return sorted(keep, key=lambda i: -v[i, 1])

# batas surai: dari belakang telinga sampai punuk, turun ke dada
cheek = (y > -3.36) & (y < -2.75) & (z < 3.86) & (x > 0.34)
mane = ((y > -2.80) & (y < -1.15 + 0.35 * (z - 3.4)) & (z > 2.45 + 0.25 * (y + 2.6)) & ~((z < 3.0) & (y > -1.75))) | cheek
throat = (y < -2.05) & (y > -2.95) & (z < 3.4) & (z > 1.9) & (nz[:, 1] < 0.1)
far = lambda i: st(-2.9, -1.9, v[i, 1])

# badan: helai pendek dan rebah, cuma biar permukaannya nggak licin
short = ~mane & ~throat & (y > -2.7) & (z > 1.55) & (x > 0.02)
# pinggiran yang motong siluet: perut, belakang paha, siku, punggung
edge = [((0.05, 0.25), (-1.2, 1.0), (1.8, 2.7), 0.21, 0.42, 0.11, 0.16), ((0.3, 0.9), (1.75, 2.6), (1.9, 3.1), 0.22, 0.60, 0.13, 0.22),
        ((0.45, 0.95), (-1.35, -0.95), (1.75, 2.35), 0.17, 0.48, 0.10, 0.24), ((-0.05, 0.22), (-0.9, 2.1), (3.5, 4.3), 0.24, 0.62, 0.13, 0.10),
        ((0.5, 0.9), (1.7, 2.3), (1.25, 1.85), 0.16, 0.32, 0.075, 0.2), ((0.5, 0.85), (-1.62, -1.35), (1.1, 1.75), 0.16, 0.28, 0.065, 0.16)]
for (x0, x1), (y0, y1), (z0, z1), gap, L, W, lift in edge:
    for i in scatter((x >= x0) & (x <= x1) & (y >= y0) & (y <= y1) & (z >= z0) & (z <= z1), gap): grow(v[i], L * rng.uniform(0.8, 1.2), W, lift, 0.4)
for i in scatter(throat, 0.26): grow(v[i], rng.uniform(0.70, 1.0), rng.uniform(0.13, 0.18), 0.20, 0.45, 0.22)
# surai tiga lapis: dasar tebal, tengah, helai lepas
size = lambda i: 0.55 + 0.45 * far(i)
for i in scatter(mane, 0.27): grow(v[i], rng.uniform(1.10, 1.55) * size(i), rng.uniform(0.17, 0.23) * (0.7 + 0.3 * far(i)), 0.17, 0.5, 0.28)
for i in scatter(mane, 0.33): grow(v[i], rng.uniform(1.05, 1.50) * size(i), rng.uniform(0.10, 0.14), 0.27, 0.55, 0.2, wild=0.16)
tuft = (y > -3.20) & (y < -2.70) & (z > 4.05) & (x < 0.15)
for i in scatter(tuft, 0.15): grow(v[i], rng.uniform(0.45, 0.7), rng.uniform(0.07, 0.10), 0.20, 0.5)
crest = mane & (z > 3.75) & (x < 0.62) & (y > -2.7)
for i in scatter(crest, 0.36): grow(v[i], rng.uniform(1.15, 1.7) * size(i), rng.uniform(0.075, 0.105), 0.36, 0.6, wild=0.14, glow=True)
for i in scatter(cheek, 0.15): grow(v[i], rng.uniform(0.5, 0.85), rng.uniform(0.075, 0.115), 0.24, 0.5)

# ekor: helai panjang dari pangkal ke ujung, ujungnya mecah
tail = np.array([(0, 2.15, 3.38), (0, 2.70, 3.16), (0, 3.30, 2.86), (0, 3.95, 2.72), (0, 4.55, 2.82), (0, 5.05, 3.10)], np.float32)
def on(t):
    f = np.clip(t, 0, 0.9999) * (len(tail) - 1); i = int(f); u = f - i
    P = lambda j: tail[np.clip(j, 0, len(tail) - 1)]
    a, b, c, d = P(i - 1), P(i), P(i + 1), P(i + 2)
    return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
rad = lambda t: 0.15 + 0.25 * np.sin(np.pi * np.clip(t * 1.05 + 0.02, 0, 1) ** 1.1)
for i in range(12): put(cone(on(i / 13), rad(i / 13), on((i + 1) / 13), rad((i + 1) / 13)), k=0.12)
for r in range(10):
    t = 0.80 - r * 0.085
    m = 6
    for j in range(m + 1):
        a = np.pi * (j + (0.5 if r % 2 else 0)) / m
        if a > np.pi + 0.01: continue
        L = rng.uniform(1.0, 1.45) * (0.75 + 0.35 * t); pts, ups = [], []
        spread = rng.uniform(0.9, 1.25)
        for i in range(7):
            s = i / 6; tt = t + s * L / 3.35
            p = on(min(tt, 1)); d = on(min(tt, 0.96) + 0.03) - on(min(tt, 0.96))
            d /= np.linalg.norm(d)
            p = p + d * max(0, tt - 1) * 3.35
            up = np.cross(V(1, 0, 0), d)
            n = np.sin(a) * V(1, 0, 0) + np.cos(a) * up
            rr = rad(min(tt, 1)) * (0.9 + 0.25 * s) * spread if tt < 0.8 else rad(0.8) * (1.15 - 1.1 * (tt - 0.8)) * spread * 0.9
            pts.append(p + n * max(rr, 0.02)); ups.append(n)
        if a < 0.01 or a > np.pi - 0.01: pts = [p * V(0, 1, 1) for p in pts]
        B.add(*lock(pts, ups, rng.uniform(0.12, 0.19), 0.5, 0.25), k=0.03, shade=rng.random())
        count += 1
for t, a, L, W in ((0.50, 0.0, 1.5, 0.10), (0.42, 0.75, 1.45, 0.09), (0.52, 1.45, 1.35, 0.085), (0.45, 2.2, 1.4, 0.09), (0.60, 0.35, 1.35, 0.075), (0.62, 1.9, 1.25, 0.075)):
    pts, ups = [], []                                                         # helai qi di ekor, lapisan paling luar
    for i in range(8):
        s = i / 7; tt = min(t + s * L / 3.35, 1)
        d = on(min(tt, 0.96) + 0.03) - on(min(tt, 0.96)); d /= np.linalg.norm(d)
        n = np.sin(a) * V(1, 0, 0) + np.cos(a) * np.cross(V(1, 0, 0), d)
        pts.append(on(tt) + d * max(0, t + s * L / 3.35 - 1) * 3.35 + n * (rad(min(tt, 0.8)) * 1.18 + 0.10 * s * s)); ups.append(n)
    B.add(*lock(pts, ups, W, 0.6), k=0.02, shade=2.5)
for s, o in ((0.10, 0.10), (0.14, -0.09), (0.05, 0.0)):                      # bulu dalam telinga
    a = e0 + ax * s + side * o + face * 0.05
    B.add(*lock([a + ax * 0.09 * i + side * o * 0.06 * i for i in range(5)], [face] * 5, 0.07, 0.35), k=0.02, shade=0.95)
print("helai", count)

# ------------------------------------------------------------------ rahang (mesh sendiri biar bisa ngebuka)
J = Vol((-0.05, -4.6, 2.85), (0.62, -2.9, 3.75), H * 0.6)
J.add(*cone((0, -3.25, 3.36), 0.30, (0, -4.03, 3.37), 0.175, 0.95), k=0.01)
J.add(*ell((0, -4.04, 3.35), (0.175, 0.19, 0.125)), k=0.06)
J.cut(lambda x, y, z: (3.445 + (y + 4.25) * -0.10 - 0.015) - z + 0 * x, (-0.1, -4.7, 2.8), (0.7, -2.8, 3.8), k=0.02, mat=MOUTH)
J.add(*ell((0, -3.66, 3.365), (0.13, 0.36, 0.05), tilt=-3), k=0.02, mat=TONGUE)

# ------------------------------------------------------------------ jadi mesh + warna
def srgb(h): c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
mixc = lambda a, b, k: a + (b - a) * np.clip(k, 0, 1)[:, None]
WHITE, SILVER, SLATE, DEEP = srgb("F2F6FB"), srgb("B4C3D8"), srgb("5F769C"), srgb("33446A")
QI = srgb("6FE6FF")

def smooth(p, f, it):
    """Taubin: ngilangin tangga voxel tanpa bikin kempes."""
    from scipy.sparse import coo_matrix, diags
    n = len(p); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    A = coo_matrix((np.ones(len(e) * 2, np.float32), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr()
    A = diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for _ in range(it):
        for k in (0.5, -0.53): p = p + k * (A @ p - p)
    return p

def mesh(vol):
    z0 = int(round(-vol.lo[0] / vol.h))
    full = np.concatenate([vol.D[:z0:-1], vol.D[z0:]], 0)
    p, f, _, _ = marching_cubes(full, 0)
    p = p * vol.h
    p[:, 0] -= (vol.D.shape[0] - z0 - 1) * vol.h
    p[:, 1:] += vol.lo[1:]
    return smooth(p.astype(np.float32), f, 5).astype(np.float32), f[:, ::-1]

NOI = rng.random((64, 64, 64), np.float32)
def streak(q, n, reach=0.26, size=0.034):
    """Goresan bulu: bintik acak yang diseret sepanjang arah bulu."""
    w = 1 / (((q[:, None] - fp[None]) ** 2).sum(2) ** 2 + 1e-3)
    d = w @ fd
    d -= n * (d * n).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
    r = 0
    for k in np.linspace(-1, 1, 25): r = r + map_coordinates(NOI, ((q + d * k * reach) / size % 64).T, order=1, mode="grid-wrap")
    return np.clip((r - r.mean()) / (r.std() * 2.2), -1, 1)

def paint(vol, p, jaw=False):
    q = p.copy(); q[:, 0] = np.abs(q[:, 0])
    n = vol.normal(q, vol.h * 1.3)
    t, s = vol.at(vol.T, q), vol.at(vol.S, q - n * vol.h * 0.5, 0)
    lit, s = s >= 2, np.where(s >= 2, s - 2, s)
    m = np.zeros(len(q), int)
    for i in range(1, 6):
        if (vol.M == i).any(): m[vol.at((vol.M == i).astype(np.float32), q - n * vol.h * 0.5) > 0.5] = i
    ao = np.mean([np.clip(vol.at(vol.D, q + n * r) / r, 0, 1) for r in (0.04, 0.09, 0.17)], 0)
    x, y, z = q.T
    fur = m == 0
    g = np.concatenate([streak(a, b) for a, b in zip(np.array_split(q, 12), np.array_split(n, 12))]) * fur * (0.35 + 0.65 * st(-4.2, -3.2, y))
    p = p + n * np.where(p[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]) * (g * 0.007)[:, None]
    j = (s - 0.5) * (t > 0) + g * 0.35                                                       # batas warna ikut helai bulunya, jadi bergerigi
    zz, yy = z + j * 0.55, y + j * 0.5
    c = np.tile(SILVER, (len(q), 1))
    back = st(3.05, 3.55, zz - 0.10 * st(0.5, 2.0, y))
    c = mixc(c, SLATE, back * st(-3.3, -2.7, y))
    c = mixc(c, DEEP, st(3.75, 4.15, zz) * st(-3.1, -2.6, y) * 0.8)
    c = mixc(c, WHITE, (1 - st(2.15, 2.75, zz)) * 0.8)                           # perut, kaki
    c = mixc(c, WHITE, (1 - st(-2.6, -2.05, yy)) * (1 - st(3.35, 3.75, zz)))      # dada, jambang
    tl = st(2.3, 2.9, yy)
    c = mixc(c, SLATE, tl); c = mixc(c, DEEP, st(3.4, 4.4, yy) * 0.7)
    # muka: topeng putih, dahi dan batang hidung gelap, bibir dan pinggir mata hitam
    fc = 1 - st(-3.25, -2.95, y)
    c = mixc(c, WHITE, fc)
    top = st(3.70, 3.90, z - 0.10 * st(0.0, 0.3, x) - 0.32 * st(-3.5, -4.2, y) * -1 * 0.4)
    c = mixc(c, SLATE, fc * top * 0.95)
    c = mixc(c, DEEP, fc * st(3.98, 4.25, z) * 0.75)
    ear = (z > 4.35) & (y < -2.6) & (x > 0.2)
    c[ear] = mixc(c[ear], DEEP, 0.45 + 0.55 * st(4.5, 4.95, z[ear]))
    ink = srgb("151922")
    if not jaw:
        de = np.linalg.norm((q - EYE - V(0.02, -0.02, 0)) / V(0.215, 0.22, 0.105), axis=1)
        c = mixc(c, ink, 1 - st(0.75, 1.05, de))
        a_, b_ = EYE + V(0.10, 0.10, 0.03), EYE + V(0.27, 0.36, 0.15)               # garis mata ditarik ke belakang
        k = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1)
        c = mixc(c, ink, (1 - st(0.6, 1.0, np.linalg.norm(q - a_ - k[:, None] * (b_ - a_), axis=1) / (0.062 * (1 - k) + 0.008))) * 0.95)
        c = mixc(c, ink, (1 - st(0.02, 0.055, z - mouth(y))) * (y < -3.40) * (z > 3.2))
    else: c = mixc(np.tile(WHITE, (len(q), 1)), ink, 1 - st(0.02, 0.06, mouth(y) - z))
    c = mixc(c, SLATE, (1 - st(1.7, 2.3, z)) * st(0.35, 0.9, z) * st(0.15, 0.75, -n[:, 1] + g * 0.3) * 0.75)  # garis gelap di depan kaki
    c = c * (0.80 + 0.40 * s)[:, None] * (1 + 0.17 * g)[:, None]
    tip = st(0.0, 0.8, t)
    c = np.where((t > 0)[:, None], c * (0.50 + 0.74 * tip)[:, None], c)
    c = c * (0.38 + 0.62 * ao)[:, None]
    # qi: helai tertentu di surai dan ekor nyala dari tengah ke ujung
    glow = lit * st(0.30, 0.95, t)
    # tanda di dahi: tetes api + dua sayap
    def flame(cy, w, l, lean, x0=0.0):
        u = (cy - y) / l * -1; k = np.clip(u, 0, 1)
        o = np.abs(x - x0 - lean * k ** 1.6) / (w * np.sqrt(k) * (1 - k) * 2.6 + 1e-4)
        return ((u > 0) & (u < 1)) * np.clip((1.12 - o) / 0.2, 0, 1)
    if not jaw:
        mark = np.maximum(flame(-3.74, 0.055, 0.60, 0), flame(-3.62, 0.042, 0.40, 0.17, 0.05)) * (n[:, 2] > 0.25) * (z > 3.8)
        glow = np.maximum(glow, mark)
    c = mixc(c, QI, glow)
    for i, h in ((NOSE, "1B1F29"), (CLAW, "252B3A"), (MOUTH, "4E1D2A"), (EARIN, "8C8FAE"), (TONGUE, "B0505E")):
        c[m == i] = srgb(h) * (0.35 + 0.65 * ao[m == i])[:, None]; glow[m == i] = 0
    return p.astype(np.float32), np.clip(c, 0, 1).astype(np.float32), glow.astype(np.float32)

out = {}
for name, vol in (("body", B), ("jaw", J)):
    p, f = mesh(vol)
    p, c, g = paint(vol, p, name == "jaw")
    out |= {name + "_v": p, name + "_f": f.astype(np.int32), name + "_c": c, name + "_g": g}
    print(name, len(p), len(f))
np.savez(OUT, **out)
