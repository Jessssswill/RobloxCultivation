"""python post.py <folder npz> <folder png> [view ...] : kabut tinggi + langit awan + tonemap. Beberapa detik per gambar."""
import sys, os, glob, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
src, dst = sys.argv[1:3]; os.makedirs(dst, exist_ok=True); names = sys.argv[3:] or [os.path.basename(f)[:-4] for f in glob.glob(src + "/*.npz")]
rng = np.random.default_rng(7); LAT = rng.random((64, 64, 64)).astype(np.float32); SUN = np.array([-.50, -.52, .69]); SUN /= np.linalg.norm(SUN)

def noise3(p):
    i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); g = lambda a, b, c: LAT[(i[..., 0] + a) & 63, (i[..., 1] + b) & 63, (i[..., 2] + c) & 63]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + g(a, b, c) * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return r
def fbm(p, o=5):
    s = 0; a = .5
    for k in range(o): s = s + a * noise3(p); p = p * 2.03 + 11.7; a *= .5
    return s
def blur(x, r):   # blur kotak 3x, cepat
    for ax in (0, 1):
        for _ in range(3):
            q = np.pad(x, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode="edge").cumsum(ax, dtype=np.float64)
            x = ((np.take(q, range(2 * r + 1, q.shape[ax]), ax) - np.take(q, range(0, q.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)).astype(np.float32)
    return x
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def go(n):
    d = np.load(f"{src}/{n}.npz"); c = d["c"].astype(np.float32); p = d["p"]; M = d["cam"]; h0, w0 = c.shape[:2]; H, W = p.shape[:2]; al = np.clip(c[..., 3:], 0, 1); hit = p[..., 3:] > .5; night = n.startswith("malam")
    t = np.tan(np.radians(float(d["fov"])) / 2); y, x = np.mgrid[0:H, 0:W]; r = np.stack([(2 * (x + .5) / W - 1) * t * W / H, (1 - 2 * (y + .5) / H) * t, -np.ones((H, W))], -1); r /= np.linalg.norm(r, axis=-1, keepdims=True); r = r @ M[:3, :3].T; cam = M[:3, 3]
    up = r[..., 2:]; sd = np.clip(r @ SUN, -1, 1)[..., None]
    hor, mid, zen = [np.array(k) for k in (((1.02, .80, .58), (.50, .66, .80), (.13, .30, .58)) if not night else ((.10, .13, .22), (.04, .07, .16), (.012, .024, .075)))]
    sky = hor + (mid - hor) * ss(-.04, .24, up) + (zen - mid) * ss(.18, .85, up)
    cp = r / np.maximum(up, .035) * np.array([1, 1, 0]); a = ss(.50, .74, fbm(cp * np.array([.55, .95, 1]) + 3.1)[..., None]) * ss(.0, .13, up); lit = ss(.25, .75, fbm(cp * np.array([.55, .95, 1]) + 3.25 + SUN * .2)[..., None])
    cl = (np.array([1.06, .90, .75]) * (1 - lit) + np.array([.62, .66, .74]) * lit) if not night else np.array([.07, .09, .15]); sky = sky * (1 - a * .85) + cl * a * .85
    dist = np.where(hit[..., 0], np.linalg.norm(p[..., :3] - cam, axis=-1), 4000.)[..., None]; pz = np.where(hit, p[..., 2:3], 0)
    top = n in ("atas",)
    def fog(z0, HH, rho):   # kabut tinggi eksponensial, dihitung persis sepanjang garis pandang
        dz = np.where(hit, pz - cam[2], up * dist); k = np.clip(dz / HH, -30, 30); g = np.where(np.abs(k) < 1e-3, 1., (1 - np.exp(-k)) / np.where(np.abs(k) < 1e-3, 1, k)); return rho * dist * np.exp(-np.clip((cam[2] - z0) / HH, -3, 30)) * g
    w = fbm(np.where(hit, p[..., :3], cam + r * 900) / np.array([95., 95., 38.]))[..., None]
    P_ = p[..., :3]; out_ = np.maximum(ss(140, 230, np.abs(P_[..., :1])), np.maximum(ss(-430, -520, P_[..., 1:2]), ss(365, 480, P_[..., 1:2]))) * hit   # lautan kabut di luar kota
    tau = fog(0, 150, .00058) + out_ * ss(200, 420, dist) * ss(95, -10, pz) * (1.1 + 2.6 * ss(.36, .60, w)) + fog(-14, 15, .0052) * ss(120, 300, dist) * ss(.34, .62, w) * 1.8; f = (1 - np.exp(-tau)) * (.0 if top else 1.); f = np.minimum(f, .93)
    fc = np.array([.56, .67, .76]) * (1 - ss(.1, 1., sd)) + np.array([1.05, .82, .60]) * ss(.1, 1., sd); fc = fc * .92 + .06 * np.array([1, .9, .8]) if not night else np.array([.035, .055, .11])
    ds = lambda q: q[: h0 * 2, : w0 * 2].reshape(h0, 2, w0, 2, -1).mean((1, 3)) if H != h0 else q      # kabut dihitung 2x lebih rapat biar pinggirannya halus
    hf = hit * 1.; cov = np.maximum(ds(hf), 1e-3); ff = ds(fc * f * hf) / cov; f = ds(f * hf) / cov; sky = ds(sky); H, W = h0, w0; y, x = np.mgrid[0:H, 0:W]
    img = c[..., :3] * (1 - f) + ff * al; img = img + sky * (1 - al)
    ex = {"atas": .85, "malam": 1.5, "malam2": 1.5}.get(n, .98); img = np.maximum(img * ex, 0); br = np.maximum(img - 1.0, 0); br = np.minimum(br, 6)
    img = img + blur(br, max(2, W // 320)) * .30 + blur(br, max(4, W // 90)) * .22
    a_, b_, c_, d_, e_ = 2.51, .03, 2.43, .59, .14; img = np.clip((img * (a_ * img + b_)) / (img * (c_ * img + d_) + e_), 0, 1) ** (1 / 2.2)   # tonemap filmic
    l = img.mean(-1, keepdims=True); img = l + (img - l) * 1.06; img = img + (np.array([.012, .004, -.012]) * ss(.45, 1, l) + np.array([-.010, .002, .016]) * (1 - ss(0, .45, l)))
    v = 1 - .16 * ((x / W - .5) ** 2 + (y / H - .5) ** 2)[..., None] * 2 if not top else 1; Image.fromarray((np.clip(img * v, 0, 1) * 255).astype(np.uint8)).save(f"{dst}/{n}.png"); return n
with ThreadPoolExecutor(3) as ex: print(*ex.map(go, names))
