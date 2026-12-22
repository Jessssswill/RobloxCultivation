# Gradient / particle textures for the ice skill (all white-to-cyan with alpha; tint in Roblox via Color).
import numpy as np, os, math
from PIL import Image, ImageFilter
OUT = "textures"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(3)
def save(a, name):
    a = np.clip(a, 0, 1); Image.fromarray((a * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png")); print(name)
def rgba(rgb, alpha):
    h, w = alpha.shape; out = np.zeros((h, w, 4)); out[..., :3] = rgb; out[..., 3] = alpha; return out
def streaks(w, h, n=60, axis=1, soft=2.0):
    """1D noise lines along `axis` (1 = along u/x)"""
    line = np.zeros(h if axis == 1 else w)
    for _ in range(n):
        c = rng.uniform(0, len(line)); s = rng.uniform(0.5, soft * 3); a = rng.uniform(0.3, 1)
        x = np.arange(len(line)); line += a * np.exp(-((x - c) / s) ** 2)
    line = line / line.max()
    return np.repeat(line[:, None], w, 1) if axis == 1 else np.repeat(line[None, :], h, 0)
def colorize(t):
    """t 0..1 brightness -> ice colour ramp (deep blue -> cyan -> white)"""
    c0, c1, c2 = np.array([0.25, 0.55, 1.0]), np.array([0.55, 0.88, 1.0]), np.array([1, 1, 1])
    t = t[..., None]
    return np.where(t < 0.6, c0 + (c1 - c0) * (t / 0.6), c1 + (c2 - c1) * ((t - 0.6) / 0.4))

# 1) slash: x = along the arc (ends fade), y = across (row 0 = image top = outer edge, bright)
W, H = 1024, 256
u = np.linspace(0, 1, W)[None, :]; v = np.linspace(0, 1, H)[:, None]  # v 0 = top
edge = np.exp(-((v - 0.06) / 0.05) ** 2)                   # razor core at the outer edge
body = np.clip(1 - v / 0.85, 0, 1) ** 1.6                    # glow fading inward
st = streaks(W, H, 90, 1, 3) * 0.55 + 0.45
ends = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.5 * np.clip(u / 0.25, 0, 1) ** 0.6  # the leading end (u=1) stays sharper
a = np.clip(edge * 1.2 + body * st * 0.9, 0, 1) * ends
save(rgba(colorize(np.clip(edge + body * 0.6, 0, 1)), a), "slash_grad")

# 2) ring (annulus v: 0 inner .. 1 outer; image top = outer): bright outer rim, broken noisy body
W, H = 1024, 128
v = np.linspace(0, 1, H)[:, None]
rim = np.exp(-((v - 0.08) / 0.07) ** 2)
body = np.clip(1 - v, 0, 1) ** 2 * (streaks(W, H, 40, 0, 6) * 0.7 + 0.3)
a = np.clip(rim + body * 0.8, 0, 1)
save(rgba(colorize(np.clip(rim + body * 0.5, 0, 1)), a), "ring_grad")

# 3) band (vertical shock wall): bottom (image bottom) bright, vertical wisps fading up
W, H = 512, 256
v = np.linspace(0, 1, H)[:, None]  # 0 top .. 1 bottom
wisp = streaks(W, H, 50, 0, 4)
a = np.clip(v ** 2.2 * (wisp * 0.8 + 0.2) + np.exp(-((v - 0.97) / 0.04) ** 2) * 0.8, 0, 1)
save(rgba(colorize(v ** 1.5), a), "band_grad")

# 4) ribbon (helix / sword qi): bright centre line, soft edges, long streaks, ends fade
W, H = 1024, 128
u = np.linspace(0, 1, W)[None, :]; v = np.linspace(-1, 1, H)[:, None]
core = np.exp(-(v / 0.12) ** 2); soft = np.exp(-(v / 0.55) ** 2)
a = np.clip(core + soft * (streaks(W, H, 70, 1, 2) * 0.7 + 0.3) * 0.8, 0, 1) * np.sin(np.pi * u) ** 0.6
save(rgba(colorize(np.clip(core + soft * 0.5, 0, 1)), a), "ribbon_grad")

# 5) crystal skin: v (image bottom = base) dark blue -> pale -> white tip, faint internal crack lines
W, H = 256, 512
y = np.linspace(1, 0, H)[:, None] * np.ones((1, W))  # 1 top (tip) .. 0 bottom
img = Image.new("L", (W, H), 0)
from PIL import ImageDraw
d = ImageDraw.Draw(img)
for _ in range(26):
    x0, y0 = rng.uniform(0, W), rng.uniform(0, H); L = rng.uniform(40, 200); ang = rng.uniform(-1.3, 1.3) - math.pi / 2
    d.line([(x0, y0), (x0 + math.cos(ang) * L, y0 + math.sin(ang) * L)], fill=int(rng.uniform(120, 255)), width=int(rng.uniform(1, 3)))
cr = np.asarray(img.filter(ImageFilter.GaussianBlur(1.2))) / 255.0
t = np.clip(0.25 + y * 0.7 + cr * 0.35, 0, 1)
save(rgba(colorize(t), np.ones_like(t)), "crystal_skin")

# 6) soft white glow (round)
S = 256; yy, xx = np.mgrid[-1:1:S * 1j, -1:1:S * 1j]; r = np.sqrt(xx ** 2 + yy ** 2)
save(rgba(np.ones((S, S, 3)), np.clip(np.exp(-(r / 0.35) ** 2) + 0.4 * np.exp(-(r / 0.08) ** 2), 0, 1)), "glow_white")

# 7) ice burst flipbook 4x4 (512 each -> 2048): radial crystal spikes growing then breaking into specks
S = 512; sheet = np.zeros((S * 4, S * 4, 4))
spikes = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.55, 1.0), rng.uniform(0.035, 0.07)) for _ in range(14)]
for f in range(16):
    t = f / 15
    im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); c = S / 2
    grow = min(1, t / 0.35); fade = 1 - max(0, (t - 0.45) / 0.55)
    for ang, ln, wd in spikes:
        L = ln * grow * S * 0.47; W2 = wd * S * (1 - 0.6 * t)
        tip = (c + math.cos(ang) * L, c + math.sin(ang) * L)
        side = (math.cos(ang + math.pi / 2) * W2, math.sin(ang + math.pi / 2) * W2)
        if t < 0.55:
            d.polygon([(c + side[0], c + side[1]), tip, (c - side[0], c - side[1])], fill=int(255 * fade))
        else:  # broken: specks flying further out
            for k in range(5):
                rr = (0.4 + 0.15 * k + (t - 0.55) * 0.8) * S * 0.47 * ln
                px, py = c + math.cos(ang + k * 0.05) * rr, c + math.sin(ang + k * 0.05) * rr
                s2 = max(1, 7 - k) * fade
                d.polygon([(px, py - s2 * 1.6), (px + s2, py), (px, py + s2 * 1.6), (px - s2, py)], fill=int(255 * fade))
    al = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0))) / 255.0
    glow = np.asarray(im.filter(ImageFilter.GaussianBlur(10))) / 255.0
    a = np.clip(al + glow * 0.7, 0, 1)
    col = colorize(np.clip(al * 0.9 + glow * 0.4 + 0.1, 0, 1))
    r_, c_ = divmod(f, 4)
    sheet[r_ * S:(r_ + 1) * S, c_ * S:(c_ + 1) * S] = rgba(col, a)
save(sheet, "ice_burst_flip")

# 8) speed streak (vertical thin line, particle stretched along velocity)
W, H = 64, 512
x = np.linspace(-1, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
a = np.exp(-(x / 0.18) ** 2) * np.sin(np.pi * y) ** 0.8
save(rgba(np.ones((H, W, 3)), a), "streak")

# 9) diamond sparkle (4-point star, sharper than flare)
S = 256; yy, xx = np.mgrid[-1:1:S * 1j, -1:1:S * 1j]
star = np.exp(-np.abs(xx) / 0.02 - np.abs(yy) / 0.5) + np.exp(-np.abs(yy) / 0.02 - np.abs(xx) / 0.5)
diag = (np.exp(-np.abs(xx + yy) / 0.03 - np.abs(xx - yy) / 0.25) + np.exp(-np.abs(xx - yy) / 0.03 - np.abs(xx + yy) / 0.25)) * 0.35
core = np.exp(-(xx ** 2 + yy ** 2) / 0.01)
save(rgba(np.ones((S, S, 3)), np.clip(star + diag + core, 0, 1)), "sparkle")

# 10) facet skin for the stylized shards: u across one face (0/1 = the shard's edges -> bright rim),
#     v up (image bottom = base deep blue, top = white tip). This painted rim is what makes ice read "sharp".
W, H = 256, 512
u = np.linspace(0, 1, W)[None, :]; v = np.linspace(1, 0, H)[:, None]
edge = np.exp(-(u / 0.07) ** 2) + np.exp(-((1 - u) / 0.07) ** 2)
mid = np.exp(-((u - 0.5) / 0.08) ** 2) * 0.35            # faint ridge highlight
img = Image.new("L", (W, H), 0); d = ImageDraw.Draw(img)
for _ in range(10):
    x0, y0 = rng.uniform(30, W - 30), rng.uniform(60, H); L = rng.uniform(40, 160); ang = rng.uniform(-1.0, 1.0) - math.pi / 2
    d.line([(x0, y0), (x0 + math.cos(ang) * L, y0 + math.sin(ang) * L)], fill=int(rng.uniform(90, 200)), width=2)
cr = np.asarray(img.filter(ImageFilter.GaussianBlur(0.8))) / 255.0
t_ = np.clip(0.0 + v ** 1.6 * 0.55 + edge * 0.95 + mid + cr * 0.25, 0, 1)
col = colorize(t_) * np.clip(0.55 + t_ * 0.6, 0, 1)[..., None]
save(rgba(col, np.clip(0.6 + edge * 0.4 + v * 0.2, 0, 1)), "crystal_facet")
