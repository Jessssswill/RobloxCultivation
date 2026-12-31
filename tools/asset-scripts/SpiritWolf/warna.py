"""Warna serigala per titik. Dipakai tekstur.py (tiap piksel tekstur), arah bulunya juga dipakai sculpt.py."""
import numpy as np
from scipy.ndimage import map_coordinates
V = lambda *a: np.array(a, np.float32)
FUR, NOSE, CLAW, MOUTH, EARIN, TONGUE = range(6)
st = lambda a, b, q: (lambda k: k * k * (3 - 2 * k))(np.clip((q - a) / (b - a), 0, 1))
mixc = lambda a, b, k: a + (b - a) * np.clip(k, 0, 1)[:, None]
def srgb(h): c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
WHITE, SILVER, SLATE, DEEP, QI, INK = map(srgb, ("F2F6FB", "B4C3D8", "5F769C", "2E3E64", "6FE6FF", "12151D"))
EYE = V(0.275, -3.70, 3.875)
mouth = lambda y: 3.445 + (y + 4.25) * -0.10 + 0.055 * np.exp(-((y + 3.98) / 0.17) ** 2)

# arah bulu: posisi, arah tumbuh
FLOW = [
    ((0.50, -3.00, 3.62), (0.55, 0.85, -0.45)), ((0.35, -2.95, 3.35), (0.25, 0.80, -0.65)), ((0.10, -2.75, 4.35), (0.05, 1.0, 0.22)),
    ((0.00, -2.20, 4.25), (0.00, 1.0, 0.22)), ((0.45, -2.20, 4.05), (0.22, 1.0, -0.05)), ((0.00, -1.40, 4.10), (0.00, 1.0, 0.00)),
    ((0.50, -1.45, 3.85), (0.12, 1.0, -0.28)), ((0.75, -2.25, 3.45), (0.18, 0.95, -0.42)), ((0.80, -1.85, 3.00), (0.08, 0.80, -0.65)),
    ((0.10, -2.75, 3.15), (0.10, 0.55, -0.85)), ((0.10, -2.50, 2.65), (0.05, 0.50, -0.90)), ((0.10, -2.05, 2.10), (0.00, 0.75, -0.65)),
    ((0.85, -1.45, 2.75), (0.02, 0.60, -0.80)), ((0.75, -0.30, 3.05), (0.00, 1.0, -0.28)), ((0.05, -0.20, 3.95), (0.00, 1.0, -0.02)),
    ((0.05, 1.00, 3.80), (0.00, 1.0, -0.03)), ((0.15, -0.30, 2.05), (0.00, 1.0, -0.12)), ((0.55, 0.90, 2.70), (0.00, 0.9, -0.45)),
    ((0.65, 0.90, 3.20), (0.00, 1.0, -0.28)), ((0.40, 2.05, 3.45), (0.02, 0.85, -0.50)), ((0.88, 1.45, 2.65), (0.00, 0.60, -0.80)),
    ((0.55, 2.10, 2.55), (0.00, 0.50, -0.88)), ((0.70, -1.10, 2.05), (0.00, 0.85, -0.55)), ((0.66, -1.50, 1.40), (0.00, 0.35, -0.95)),
    ((0.68, 1.75, 1.65), (0.00, 0.60, -0.80))]
fp = np.array([p for p, _ in FLOW], np.float32); fd = np.array([d for _, d in FLOW], np.float32)
def flow(p):
    w = 1 / (((p - fp) ** 2).sum(1) ** 2 + 1e-3)
    d = w @ fd
    return d / (np.linalg.norm(d) + 1e-9)

NOI = np.random.default_rng(3).random((64, 64, 64), np.float32)
def streak(q, n, reach=0.24, size=0.024):
    """Goresan bulu pendek: bintik acak yang diseret sepanjang arah bulu. -1..1"""
    out = []
    for a, b in zip(np.array_split(q, 16), np.array_split(n, 16)):
        w = 1 / (((a[:, None] - fp[None]) ** 2).sum(2) ** 2 + 1e-3)
        d = w @ fd
        d -= b * (d * b).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        r = 0
        for k in np.linspace(-1, 1, 21): r = r + map_coordinates(NOI, ((a + d * k * reach) / size % 64).T, order=1, mode="grid-wrap")
        out.append(r)
    r = np.concatenate(out)
    return np.clip((r - r.mean()) / (r.std() * 2.0), -1, 1)

def hairs(o, t, i, w):
    """Garis helai di dalam satu gumpalan: o = posisi melintang (-1..1), t = pangkal ke ujung."""
    r = np.random.default_rng(5).random((int(i.max()) + 1, 6))[i]
    n = np.clip(w / 0.17, 0.5, 1.6); u = o * (1 - 0.25 * t) + 0.10 * np.sin(t * 5 + r[:, 0] * 6.28)
    h = 0.55 * np.cos(6.283 * (1.7 * n * u + r[:, 1])) + 0.40 * np.cos(6.283 * (3.1 * n * u + r[:, 2] + 0.15 * t)) + 0.25 * np.cos(6.283 * (4.6 * n * u + r[:, 3]))
    return np.clip(h, -1, 1)

def _bez(p, a, b, c, w):
    """Seberapa masuk titik p (2D) ke goresan melengkung a-b-c yang gendut di pangkal dan lancip di ujung."""
    s = np.linspace(0, 1, 40)[:, None]; k = (1 - s) ** 2 * np.array(a) + 2 * s * (1 - s) * np.array(b) + s * s * np.array(c)
    d = np.linalg.norm(p[:, None] - k[None], axis=2); j = d.argmin(1); u = s[j, 0]
    r = w * np.minimum(1, (u + 0.02) / 0.22) ** 0.6 * np.clip(1 - u, 0, 1) ** 0.8 + 1e-4
    return np.clip((r - d[np.arange(len(p)), j]) / 0.010 + 0.5, 0, 1)

def warna(q, n, t, s, lit, m, ao, g, on, jaw):
    """q titik (x sudah positif), n arah permukaan, t/s/lit/on helai bulunya, m bahan, g garis bulu. Balikin warna linear + cahaya qi."""
    x, y, z = q.T; N = len(q); jj = ~jaw
    fur = m == FUR
    j = (s - 0.5) * on + g * 0.30                                                # batas warna ikut helai bulunya, jadi bergerigi
    zz, yy = z + j * 0.50, y + j * 0.45
    c = np.tile(SILVER, (N, 1))
    c = mixc(c, SLATE, st(3.02, 3.42, zz - 0.10 * st(0.5, 2.0, y)) * st(-3.3, -2.7, y))
    c = mixc(c, DEEP, st(3.72, 4.10, zz) * st(-3.1, -2.6, y) * 0.85)
    c = mixc(c, WHITE, (1 - st(2.15, 2.75, zz)) * 0.8)                           # perut, kaki
    c = mixc(c, WHITE, (1 - st(-2.6, -2.05, yy)) * (1 - st(3.35, 3.75, zz)))      # dada, jambang
    tl = st(2.3, 2.9, yy); c = mixc(c, SLATE, tl); c = mixc(c, DEEP, st(3.4, 4.4, yy) * 0.75)
    fc = 1 - st(-3.25, -2.95, y)                                                  # muka: topeng putih, atasnya gelap
    c = mixc(c, WHITE, fc)
    top = st(3.70, 3.88, z + g * 0.045 - 0.10 * st(0.0, 0.3, x) + 0.13 * st(-4.2, -3.5, y) - 0.13)
    c = mixc(c, SLATE, fc * top * 0.95); c = mixc(c, DEEP, fc * st(3.95, 4.22, z + g * 0.06) * 0.8)
    c = mixc(c, DEEP, fc * st(0.035, 0.0, x + g * 0.012) * st(3.78, 3.86, z) * 0.55)  # garis tengah dahi sampai hidung
    c = mixc(c, SLATE, fc * st(0.36, 0.52, x) * st(3.62, 3.80, z + g * 0.06) * (1 - st(3.80, 3.95, z)) * 0.55)  # bayangan tulang pipi
    br = fc * st(0.17, 0.09, x + g * 0.018) * st(0.25, 0.6, n[:, 2]) * (z > 3.70) * st(-4.36, -4.22, y)       # punggung moncong gelap
    c = mixc(c, SLATE, br * 0.80); c = mixc(c, SILVER, fc * st(-3.95, -3.55, y) * st(0.22, 0.42, x) * (1 - st(3.62, 3.74, z)) * 0.75)       # pipi bawah mata
    c = mixc(c, SLATE, fc * (y < -3.72) * (y > -4.2) * st(3.60, 3.70, z) * st(0.10, 0.45, np.sin((y + 3.86 + (3.9 - z) * 0.35) / 0.12 * 6.283 + 1.4)) * (x > 0.08) * 0.42)     # sela kerutan geram
    ear = (z > 4.30) & (y < -2.6) & (x > 0.2)
    c = np.where(ear[:, None], mixc(c, DEEP, 0.40 + 0.60 * st(4.45, 4.85, z + g * 0.08)), c)
    c = np.where((ear & on & (s > 0.78) & (y < -2.75))[:, None], mixc(np.tile(WHITE, (N, 1)), SLATE, st(0.45, 1.0, t) * 0.8), c)            # rumbai telinga terang
    c = mixc(c, SLATE, (1 - st(1.7, 2.3, z)) * st(0.35, 0.9, z) * st(0.15, 0.75, -n[:, 1] + g * 0.35) * 0.8)     # garis gelap depan kaki
    sk = z + g * 0.16 + 0.10 * np.sin(y * 9 + x * 5); c = mixc(c, SLATE, (1 - st(0.62, 1.12, sk)) * 0.92); c = mixc(c, DEEP, (1 - st(0.22, 0.72, sk)) * 0.80)        # kaos kaki gelap, batasnya bergerigi
    c = mixc(c, DEEP, (1 - st(0.10, 0.24, z)) * 0.55)                             # sela jari dan telapak
    c = np.where(jaw[:, None], np.tile(WHITE, (N, 1)), c)
    # tinta: pinggir mata yang ditarik ke belakang, bibir, bintik kumis
    de = np.linalg.norm((q - EYE - V(0.02, -0.02, 0)) / V(0.215, 0.22, 0.105), axis=1)
    a_, b_ = EYE + V(0.10, 0.10, 0.03), EYE + V(0.27, 0.36, 0.15); k = np.clip((q - a_) @ (b_ - a_) / ((b_ - a_) @ (b_ - a_)), 0, 1)
    liner = 1 - st(0.6, 1.0, np.linalg.norm(q - a_ - k[:, None] * (b_ - a_), axis=1) / (0.062 * (1 - k) + 0.008))
    a2, b2 = EYE + V(-0.10, -0.13, -0.05), EYE + V(-0.15, -0.36, -0.10); k = np.clip((q - a2) @ (b2 - a2) / ((b2 - a2) @ (b2 - a2)), 0, 1)
    tear = 1 - st(0.5, 1.0, np.linalg.norm(q - a2 - k[:, None] * (b2 - a2), axis=1) / (0.045 * (1 - k) + 0.006))
    ink = np.maximum.reduce([1 - st(0.78, 1.02, de), liner * 0.95, tear * 0.85, (1 - st(0.02, 0.05, z - mouth(y) + g * 0.008)) * (y < -3.40) * (z > 3.2)]) * jj
    for wy, wz in [(-4.02 - 0.09 * a, 3.655 - 0.055 * b - 0.02 * a) for a in range(3) for b in range(2)]:
        ink = np.maximum(ink, 0.8 * (1 - st(0.008, 0.016, np.hypot(y - wy, z - wz))) * (x > 0.15) * jj)
    ink = np.where(jaw, 1 - st(0.02, 0.055, 3.445 + (y + 4.25) * -0.10 - z + g * 0.008), ink)
    c = mixc(c, INK, ink)
    # helai: tiap gumpalan beda terang, pangkal gelap, ujung terang, garis rambut
    c = c * (0.80 + 0.40 * s)[:, None] * (1 + np.where(on, 0.24, 0.17) * g * (1 - ink * 0.7))[:, None]
    c = np.where(on[:, None], c * (0.60 + 0.64 * st(0.0, 0.8, t))[:, None], c)
    c = c * (0.34 + 0.66 * ao)[:, None]
    # qi: helai tertentu nyala ke ujung, tanda api di dahi, tiga goresan di paha
    glow = lit * st(0.28, 0.95, t + g * 0.05)
    def flame(cy, w, l, lean, x0=0.0):
        u = (y - cy) / l; k = np.clip(u, 0, 1); o = np.abs(x - x0 - lean * k ** 1.6) / (w * np.sqrt(k) * (1 - k) * 2.6 + 1e-4)
        return ((u > 0) & (u < 1)) * np.clip((1.10 - o) / 0.14, 0, 1)
    mark = np.maximum(flame(-3.74, 0.050, 0.60, 0), flame(-3.60, 0.040, 0.42, 0.17, 0.06)) * (n[:, 2] > 0.25) * (z > 3.8) * jj * ~on
    glow = np.maximum(glow, mark)
    yz = q[:, 1:]; th = (x > 0.45) & (n[:, 0] > 0.15) & (y > 0.6) & (y < 2.3) & (z > 1.7) & (z < 3.4) & ~on
    if th.any():
        p = yz[th]; b = np.maximum.reduce([_bez(p, (0.98, 3.06), (1.60, 3.04), (1.98, 2.46), 0.062), _bez(p, (0.94, 2.80), (1.48, 2.72), (1.76, 2.16), 0.054), _bez(p, (0.98, 2.56), (1.36, 2.44), (1.50, 2.02), 0.044),
                                           np.clip((0.040 - np.hypot(p[:, 0] - 0.84, p[:, 1] - 2.98)) / 0.010 + 0.5, 0, 1)])
        glow[th] = np.maximum(glow[th], b * 0.85)
    glow = np.where(fur, glow, 0)
    c = mixc(c, QI * 0.95, glow)
    for i, h in ((NOSE, "1B1F29"), (CLAW, "20242F"), (MOUTH, "4E1D2A"), (EARIN, "8C8FAE"), (TONGUE, "B0505E")):
        k = m == i
        if k.any(): c[k] = srgb(h) * (0.35 + 0.65 * ao[k])[:, None] * (1 + (0.16 * g[k] if i == EARIN else 0 * g[k]))[:, None]
    k = m == CLAW; c[k] = c[k] * (1 + 1.6 * st(0.10, 0.20, z[k]))[:, None]        # kuku lebih terang di pangkal
    return np.clip(c, 0, 1).astype(np.float32), np.clip(glow, 0, 1).astype(np.float32)
