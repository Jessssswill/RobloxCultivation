"""Warna + cahaya per titik tekstur, dari titik pahatan terdekat yang ngadep arah yang sama.
   uv run --no-project --with numpy --with scipy --with pillow python tekstur.py <pahatan.npz> <folder dari gamemesh.py>"""
import sys, os, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image
Z, D = np.load(sys.argv[1]), sys.argv[2]
P, N = np.load(os.path.join(D, "pos.npy")), np.load(os.path.join(D, "nor.npy"))
ok = np.abs(P).max(2) < 20
V = np.concatenate([Z["body_v"], Z["jaw_v"]]); C = np.concatenate([Z["body_c"], Z["jaw_c"]]); G = np.concatenate([Z["body_g"], Z["jaw_g"]])
F = np.concatenate([Z["body_f"], Z["jaw_f"] + len(Z["body_v"])])
fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); vn = np.zeros_like(V)
for i in range(3):
    for a in range(3): vn[:, a] += np.bincount(F[:, i], fn[:, a], len(V))
vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
p, n = P[ok], N[ok]; n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
d, i = cKDTree(V).query(p + n * 0.01, k=12, workers=-1)
w = np.clip((vn[i] * n[:, None]).sum(2), 0.02, 1) ** 2 / (d ** 2 + 2e-4); w /= w.sum(1, keepdims=True)
col = np.zeros(P.shape, np.float32); glo = np.zeros(P.shape[:2], np.float32)
col[ok] = (C[i] * w[..., None]).sum(1); glo[ok] = (G[i] * w).sum(1)
_, (yy, xx) = distance_transform_edt(~ok, return_indices=True); col, glo = col[yy, xx], glo[yy, xx]      # isi sela antar pulau
s = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055)
Image.fromarray((np.clip(s, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(os.path.join(D, "SpiritWolf_Color.png"))
Image.fromarray((np.clip(glo, 0, 1)[::-1] * 255 + .5).astype(np.uint8)).save(os.path.join(D, "SpiritWolf_Glow.png"))
print("terisi", round(float(ok.mean()) * 100), "%")
