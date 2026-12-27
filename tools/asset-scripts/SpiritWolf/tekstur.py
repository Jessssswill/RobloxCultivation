"""Lukis tekstur per piksel dari titik pahatan terdekat: warna, cahaya qi, dan garis bulu halus di normal map.
   uv run --no-project --with numpy --with scipy --with pillow python tekstur.py <pahatan.npz> <folder dari gamemesh.py>"""
import sys, os, json, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt, distance_transform_cdt, gaussian_filter
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from warna import warna, streak, hairs, FUR, EARIN
Z, D = np.load(sys.argv[1]), sys.argv[2]
P, N = np.load(os.path.join(D, "pos.npy")), np.load(os.path.join(D, "nor.npy"))
ok = np.abs(P).max(2) < 20
nb = len(Z["body_v"]); cat = lambda k: np.concatenate([Z["body_" + k], Z["jaw_" + k]])
V, T, O, AO, M = cat("v"), cat("t"), cat("o"), cat("ao"), cat("m")
I = np.concatenate([Z["body_i"].astype(int), Z["jaw_i"].astype(int)]); tab = Z["body_tab"]; F = np.concatenate([Z["body_f"], Z["jaw_f"] + nb]); JAW = np.arange(len(V)) >= nb
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V)
for i in range(3):
    for a in range(3): vn[:, a] += np.bincount(F[:, i], fn[:, a], len(V))
vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
p, n = P[ok], N[ok]; n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
d, i = cKDTree(V).query(p + n * 0.01, k=10, workers=-1)
w = np.clip((vn[i] * n[:, None]).sum(2), 0.02, 1) ** 2 / (d ** 2 + 1e-4)
idb = I[i[np.arange(len(i)), w.argmax(1)]]; w *= (I[i] == idb[:, None]) + 1e-6; w /= w.sum(1, keepdims=True)      # rata-rata cuma dari helai yang sama
av = lambda A: (A[i] * w).sum(1)
q = (V[i] * w[..., None]).sum(1); q[:, 0] = np.abs(q[:, 0]); nn = (vn[i] * w[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
m = np.zeros(len(q), int)
for k in range(1, 6): m[av(M == k) > 0.5] = k
on = (idb > 0) & (m == FUR); s = tab[idb, 0]; lit = s >= 2; s = np.where(lit, s - 2, s); t = np.where(on, av(T), 0)
g = np.where(on, hairs(av(O), t, idb, tab[idb, 4]), streak(q, nn)) * ((m == FUR) | (m == EARIN))
muzzle = 0.45 + 0.55 * np.clip((q[:, 1] + 4.35) / 0.9, 0, 1); g = np.where(on, g, g * muzzle)
c, gl = warna(q, nn, t, s, lit, m, av(AO), g, on, JAW[i[:, 0]])
col = np.zeros(P.shape, np.float32); glo = np.zeros(P.shape[:2], np.float32); hgt = glo.copy(); col[ok], glo[ok], hgt[ok] = c, gl, g * np.where(on, 0.0085, 0.0050) * (1 - gl)
_, (yy, xx) = distance_transform_edt(~ok, return_indices=True); col, glo, hgt = col[yy, xx], glo[yy, xx], hgt[yy, xx]      # isi sela antar potongan
# petak kosong paling lega dicat warna gigi (giginya ditempel belakangan sama rangka.py)
cd = distance_transform_cdt(~ok, metric="chessboard"); cd[:6] = cd[-6:] = 0; cd[:, :6] = cd[:, -6:] = 0
gy, gx = np.unravel_index(cd.argmax(), cd.shape); r = min(int(cd.max()) - 1, 12); kotak = np.s_[gy - r:gy + r + 1, gx - r:gx + r + 1]
col[kotak], glo[kotak], hgt[kotak] = (0.80, 0.77, 0.68), 0, 0
json.dump({"gigi": [(gx + 0.5) / ok.shape[1], (gy + 0.5) / ok.shape[0]], "jari": r}, open(os.path.join(D, "gigi.json"), "w"))
# garis bulu jadi lekukan: kemiringan tinggi per piksel, ditumpuk ke normal hasil panggang
path = os.path.join(D, "dasar_normal.png"); NP = os.path.join(D, "SpiritWolf_Normal.png")
if not os.path.exists(path) or os.path.getmtime(NP) > os.path.getmtime(path) + 1: Image.open(NP).convert("RGB").save(path)
b = np.asarray(Image.open(path).convert("RGB"), np.float32)[::-1] / 127.5 - 1
px = np.linalg.norm(np.gradient(P, axis=1), axis=2); px = np.clip(np.where(ok, px, 0.0128), 0.004, 0.026); px = gaussian_filter(px, 3)
h = gaussian_filter(hgt, 0.5); b[..., 0] -= np.gradient(h, axis=1) / px; b[..., 1] -= np.gradient(h, axis=0) / px
b[kotak] = (0, 0, 1); b[..., 2] = np.maximum(b[..., 2], 0.05); b /= np.linalg.norm(b, axis=2, keepdims=True)
png = lambda a, f: Image.fromarray((np.clip(a, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(os.path.join(D, f))
png(np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055), "SpiritWolf_Color.png"); png(glo, "SpiritWolf_Glow.png"); png(b * 0.5 + 0.5, "SpiritWolf_Normal.png"); Image.open(NP).save(NP)
t0 = os.path.getmtime(NP); os.utime(path, (t0 + 5, t0 + 5))
print("terisi", round(float(ok.mean()) * 100), "% , petak gigi", 2 * r + 1, "px")
