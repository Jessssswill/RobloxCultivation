"""Pahat serigala roh jadi mesh padat (SDF -> marching cubes). Keluar: .npz buat dibaca Blender (render.py).
   uv run --no-project --with numpy --with scikit-image --with scipy python sculpt.py <keluar.npz> [voxel]
Satuan = stud. x samping, y belakang (depan = -y), z tinggi dari tanah. Tengah root game ada di z 2.75.
Dipahat separuh (x >= 0) terus dicerminin. Sendi ngikutin tools/studio/rig-serigala.lua."""
import sys, os, numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from warna import V, st, flow, mouth, EYE, FUR, NOSE, CLAW, MOUTH, EARIN, TONGUE

OUT, H = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.024
rng, rng2 = np.random.default_rng(7), np.random.default_rng(11)


class Vol:
    """Kotak voxel: D jarak, T posisi di helai (0 pangkal, 1 ujung), O melintang helai (-1..1), I nomor helai (0 = kulit), M bahan.
    tab = per helai: warna acak (2+ = nyala), titik pangkal xyz, lebar."""

    def __init__(s, lo, hi, h):
        s.lo, s.h = V(*lo), h
        s.n = np.ceil((V(*hi) - s.lo) / h).astype(int)
        s.D = np.full(s.n, 9, np.float32)
        s.T = np.zeros(s.n, np.float32)
        s.O = np.zeros(s.n, np.float32)
        s.I = np.zeros(s.n, np.uint16)
        s.tab = [(0.5, 0, 0, 0, 0.1)]
        s.M = np.zeros(s.n, np.uint8)

    def box(s, lo, hi):
        a = np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n)
        b = np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, 0, s.n)
        sl = tuple(slice(i, j) for i, j in zip(a, b))
        ax = [(s.lo[i] + s.h * np.arange(a[i], b[i], dtype=np.float32)) for i in range(3)]
        return sl, (ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :])

    def add(s, fn, lo, hi, k=0.1, mat=FUR, shade=None, root=None, W=0.1, pad=0.05):
        sl, P = s.box(np.asarray(lo) - k - pad, np.asarray(hi) + k + pad)
        if min(p.size for p in P) == 0: return
        r = fn(*P)
        d, t, o = r if isinstance(r, tuple) else (r, None, None)
        D = s.D[sl]
        win = d < D
        if t is not None:
            s.tab.append((shade, *root, W)); s.T[sl] = np.where(win, t, s.T[sl]); s.O[sl] = np.where(win, o, s.O[sl]); s.I[sl] = np.where(win, len(s.tab) - 1, s.I[sl])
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
        best = bt = bo = None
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
            u = np.clip(ob / w, -1, 1)
            if best is None: best, bt, bo = dd, np.broadcast_to(s, dd.shape).copy(), np.broadcast_to(u, dd.shape).copy()
            else:
                win = dd < best
                best = np.where(win, dd, best); bt = np.where(win, s, bt); bo = np.where(win, u, bo)
        return best, bt, bo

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
        put(ell(c, (0.086, 0.20, 0.135), tilt=-12, yaw=tx * -60), k=0.022)
        k0 = V(c[0] + tx * 0.12, c[1] - 0.14, 0.17); k1 = k0 + V(tx * 0.16, -0.13, -0.015); k2 = k1 + V(tx * 0.10, -0.10, -0.115)
        put(cone(k0, 0.050, k1, 0.038), k=0.008, mat=CLAW); put(cone(k1, 0.038, k2, 0.006), k=0.01, mat=CLAW)

put(cone((0.52, -1.70, 0.74), 0.045, (0.46, -1.80, 0.62), 0.035), k=0.04)      # taji
put(cone((0.46, -1.80, 0.62), 0.032, (0.45, -1.88, 0.52), 0.006), k=0.008, mat=CLAW)

# ------------------------------------------------------------------ kepala: tengkorak lebar, moncong pendek dan tebal
put(ell((0, -3.08, 3.93), (0.55, 0.60, 0.47), tilt=-8), k=0.16)              # tempurung
put(ell((0.30, -3.18, 3.70), (0.31, 0.46, 0.32), tilt=-8), k=0.14)           # pipi
put(cone((0, -3.30, 4.03), 0.33, (0, -3.72, 3.84), 0.25, 1.2), k=0.12)       # dahi
put(cone((0, -3.52, 3.71), 0.335, (0, -4.20, 3.60), 0.235, 0.90, 2.8), k=0.07)     # moncong
put(ell((0.105, -4.17, 3.56), (0.16, 0.24, 0.165)), k=0.06)                  # bibir atas
put(cone((0, -3.66, 3.93), 0.13, (0, -4.26, 3.77), 0.10, 1.25), k=0.05)
for i in range(3):                                                            # kerutan geram
    y0 = -3.86 - i * 0.12
    put(cone((0.07, y0 - 0.04, 3.925 - i * 0.035), 0.042, (0.265, y0 + 0.09, 3.71 - i * 0.02), 0.028), k=0.022)     # batang hidung
put(cone((0.085, -3.90, 3.875), 0.062, (0.43, -3.52, 4.03), 0.055), k=0.08)     # alis galak, nutupin atas mata
put(cone((0.22, -3.74, 3.76), 0.06, (0.48, -3.30, 3.80), 0.09), k=0.08)     # tulang pipi
B.cut(lambda x, y, z: np.maximum(np.maximum(z - mouth(y), y + 3.42), 2.9 - z) + 0 * x, (-0.1, -4.9, 2.9), (0.7, -3.35, 3.6), k=0.02, mat=MOUTH)
B.cut(ell(EYE + V(0.05, -0.05, 0), (0.17, 0.15, 0.075), tilt=0, yaw=-44)[0], EYE - 0.3, EYE + 0.3, k=0.03)
put(ell((0, -4.39, 3.71), (0.155, 0.115, 0.125)), k=0.03, mat=NOSE)
put(ell((0, -4.39, 3.77), (0.18, 0.09, 0.07)), k=0.04, mat=NOSE)
B.cut(ell((0.085, -4.50, 3.70), (0.042, 0.07, 0.040), yaw=25)[0], (0, -4.7, 3.6), (0.2, -4.34, 3.8), k=0.012)
B.cut(cone((0, -4.53, 3.68), 0.013, (0, -4.44, 3.48), 0.016)[0], (-0.05, -4.6, 3.42), (0.05, -4.35, 3.74), k=0.02)   # belahan bawah hidung
put(cone(EYE + V(-0.09, -0.12, -0.075), 0.020, EYE + V(0.15, 0.13, -0.035), 0.026), k=0.035)          # kelopak bawah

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

put(ell((0, -2.30, 2.78), (0.46, 0.46, 0.82), tilt=-24), k=0.2)
base = Vol.__new__(Vol); base.lo, base.h, base.D = B.lo, B.h, B.D.copy()

# ------------------------------------------------------------------ bulu: helai panjang yang ngalir ngikutin badan
v, _, _, _ = marching_cubes(base.D[::2, ::2, ::2], 0)
v = v * H * 2 + B.lo
v = v[v[:, 0] >= 0]
x, y, z = v.T
nz = base.normal(v, 0.05)
count = 0
def grow(p, L, W, lift, thick=0.45, groove=0.0, wild=0.1, sink=0.03, glow=False, seg=6, R=None):
    """Jalan ngikutin arah bulu sambil nempel di kulit: lift = setinggi apa ujungnya lepas (kali panjang)."""
    global count
    count += 1
    mid = p[0] < 0.06
    if mid: p = p * V(0, 1, 1)
    off = V(*(R or rng).normal(0, wild, 3))
    if mid: off[0] = 0
    curl = (R or rng).normal(0, 0.35)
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
    B.add(*lock(pts, ups, W, thick, groove), k=0.028, shade=(R or rng).random() + (2 if glow else 0), root=p, W=W)

def scatter(mask, gap, R=None):
    idx = (R or rng).permutation(np.flatnonzero(mask)); keep, cell = [], {}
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
        W = rng.uniform(0.12, 0.19); B.add(*lock(pts, ups, W, 0.5, 0.25), k=0.03, shade=rng.random(), root=pts[0], W=W)
        count += 1
for t, a, L, W in ((0.48, 0.0, 1.55, 0.13), (0.42, 0.80, 1.50, 0.12), (0.52, 1.50, 1.40, 0.115), (0.45, 2.25, 1.45, 0.115), (0.64, 0.38, 1.30, 0.10)):
    pts, ups = [], []                                                         # helai qi di ekor, lapisan paling luar
    for i in range(8):
        s = i / 7; tt = min(t + s * L / 3.35, 1)
        d = on(min(tt, 0.96) + 0.03) - on(min(tt, 0.96)); d /= np.linalg.norm(d)
        n = np.sin(a) * V(1, 0, 0) + np.cos(a) * np.cross(V(1, 0, 0), d)
        pts.append(on(tt) + d * max(0, t + s * L / 3.35 - 1) * 3.35 + n * (rad(min(tt, 0.8)) * 1.24 + 0.05 + 0.20 * s * s)); ups.append(n)
    B.add(*lock(pts, ups, W, 0.6), k=0.02, shade=2.5, root=pts[0], W=W)
# telinga: rumbai di dalam, gerigi di pinggir
def tuftlet(a, d, n, L, W, shade, bend=0.0, k=0.02, seg=4):
    d = V(*d) / np.linalg.norm(d); n = V(*n); p = [a + d * (L * i / seg) + n * (bend * (i / seg) ** 2) for i in range(seg + 1)]
    B.add(*lock(p, [n] * (seg + 1), W, 0.45), k=k, shade=shade, root=a, W=W)
for s_, o, L in ((0.02, 0.12, 0.40), (0.05, 0.01, 0.50), (0.03, -0.11, 0.38)):
    tuftlet(e0 + ax * s_ + side * o + face * 0.035, ax * 0.9 + side * o * 1.2 + face * 0.25, face, L, 0.080, 0.8 + 0.2 * rng2.random(), 0.05)
for sg in (-1, 1):
    for s_ in (0.20, 0.46): tuftlet(e0 + ax * s_ * 0.74 + side * sg * (0.27 - 0.13 * s_), ax + side * sg * 0.55, face, 0.24, 0.065, 0.35 + 0.3 * rng2.random())
# alis dan pelipis: gumpalan kecil yang disapu ke belakang
for p, d, L, W in (((0.20, -3.72, 4.03), (0.35, 0.80, 0.42), 0.30, 0.050), ((0.33, -3.58, 4.06), (0.42, 0.85, 0.30), 0.34, 0.055), ((0.44, -3.46, 4.00), (0.45, 0.90, 0.10), 0.36, 0.055),
                   ((0.47, -3.40, 3.84), (0.40, 0.95, -0.10), 0.36, 0.060), ((0.46, -3.42, 3.68), (0.38, 0.95, -0.25), 0.36, 0.060)):
    grow(V(*p), L, W, 0.16, 0.5, wild=0.03, sink=0.02, seg=4, R=rng2)
# lapisan halus paling luar: surai, dada, ekor, punggung
for i in scatter(mane & (z > 2.9), 0.40, rng2): grow(v[i], rng2.uniform(0.8, 1.25) * size(i), rng2.uniform(0.055, 0.08), 0.30, 0.6, wild=0.20, R=rng2)
for i in scatter(throat, 0.36, rng2): grow(v[i], rng2.uniform(0.55, 0.85), rng2.uniform(0.06, 0.085), 0.24, 0.6, wild=0.18, R=rng2)
for i in scatter((x < 0.35) & (y > -0.6) & (y < 2.0) & (z > 3.5), 0.34, rng2): grow(v[i], rng2.uniform(0.45, 0.65), rng2.uniform(0.06, 0.08), 0.13, 0.55, wild=0.10, R=rng2)
for q in range(16):
    t, a = rng2.uniform(0.12, 0.62), rng2.uniform(0.15, 3.0); pts, ups, L = [], [], rng2.uniform(0.7, 1.05)
    for i in range(7):
        s_ = i / 6; tt = min(t + s_ * L / 3.35, 1); d = on(min(tt, 0.96) + 0.03) - on(min(tt, 0.96)); d /= np.linalg.norm(d)
        n = np.sin(a) * V(1, 0, 0) + np.cos(a) * np.cross(V(1, 0, 0), d); pts.append(on(tt) + n * (rad(min(tt, 0.8)) * 1.10 + 0.17 * s_ ** 1.5)); ups.append(n)
    B.add(*lock(pts, ups, 0.07, 0.6), k=0.02, shade=rng2.random(), root=pts[0], W=0.07)
print("helai", count)

# ------------------------------------------------------------------ rahang (mesh sendiri biar bisa ngebuka)
J = Vol((-0.05, -4.6, 2.85), (0.62, -2.9, 3.75), H * 0.6)
J.add(*cone((0, -3.25, 3.36), 0.30, (0, -4.03, 3.37), 0.175, 0.95), k=0.01)
J.add(*ell((0, -4.04, 3.35), (0.175, 0.19, 0.125)), k=0.06)
J.cut(lambda x, y, z: (3.445 + (y + 4.25) * -0.10 - 0.015) - z + 0 * x, (-0.1, -4.7, 2.8), (0.7, -2.8, 3.8), k=0.02, mat=MOUTH)
J.add(*ell((0, -3.66, 3.365), (0.13, 0.36, 0.05), tilt=-3), k=0.02, mat=TONGUE)

# ------------------------------------------------------------------ jadi mesh + warna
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
    p = smooth(p.astype(np.float32), f, 5).astype(np.float32); a, b, c = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]
    return p, f if (a * np.cross(b, c)).sum() > 0 else f[:, ::-1]               # muka harus ngadep keluar: Roblox nggak ngerender sisi belakang

out = {}
for name, vol in (("body", B), ("jaw", J)):
    p, f = mesh(vol)
    q = p.copy(); q[:, 0] = np.abs(q[:, 0]); n = vol.normal(q, vol.h * 1.3); i = q - n * vol.h * 0.5
    m = np.zeros(len(q), np.uint8)
    for k in range(1, 6):
        if (vol.M == k).any(): m[vol.at((vol.M == k).astype(np.float32), i) > 0.5] = k
    ao = np.mean([np.clip(vol.at(vol.D, q + n * r) / r, 0, 1) for r in (0.04, 0.09, 0.17)], 0)
    out |= {name + "_" + k: a for k, a in dict(v=p, f=f.astype(np.int32), t=vol.at(vol.T, q, 0), o=vol.at(vol.O, q, 0), i=vol.at(vol.I, i, 0).astype(np.uint16), m=m, ao=ao.astype(np.float32), tab=np.array(vol.tab, np.float32)).items()}
    print(name, len(p), len(f))
np.savez(OUT, **out)
