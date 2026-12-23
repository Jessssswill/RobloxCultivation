# Paints the textures of the ice slash (all our own, numpy only): blender -b --factory-startup -P tex.py -- <outdir>
# slash_ice.png  1024x1024 = 4 rows (top to bottom: whole, cracked, breaking, chips). u: tail -> head, v: inner -> outer edge at EDGE
# thrust_ice.png 1024x1024 = 4 rows, same stages, for the spear of light of the thrust (u: hand -> far tip)
# frost_sweep.png 1024x1024 = ring of frost needles left on the ground by the spin
import sys, os, bpy, numpy as np
EDGE = .90
rng = np.random.default_rng(7); out = sys.argv[sys.argv.index("--")+1]; os.makedirs(out, exist_ok=True)
ss = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
def noise(h, w, fy, fx, oct=3):          # smooth value noise, fy/fx cells
    r = np.zeros((h, w)); amp = 1; tot = 0
    for _ in range(oct):
        g = rng.random((fy+2, fx+2)); y, x = np.linspace(0, fy, h), np.linspace(0, fx, w); yi, xi = y.astype(int), x.astype(int); fy_, fx_ = y-yi, x-xi; fy_ = (fy_*fy_*(3-2*fy_))[:, None]; fx_ = (fx_*fx_*(3-2*fx_))[None]
        r += amp*((g[yi][:, xi]*(1-fx_)+g[yi][:, xi+1]*fx_)*(1-fy_)+(g[yi+1][:, xi]*(1-fx_)+g[yi+1][:, xi+1]*fx_)*fy_); tot += amp; amp *= .5; fy *= 2; fx *= 2
    return r/tot
def cells(h, w, n, sx, sy):              # Voronoi plates: id and distance to the crack between two plates
    P = rng.random((n, 2))*(w, h); y, x = np.mgrid[0:h, 0:w]; d1 = np.full((h, w), 1e9); d2 = d1.copy(); idx = np.zeros((h, w), int)
    for i, (a, b) in enumerate(P):
        d = np.hypot((x-a)/sx, (y-b)/sy); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idx = np.where(m, i, idx); d1 = np.where(m, d, d1)
    return idx, d2-d1, P
RAMP = np.array([(.02,.10,.42), (.05,.26,.82), (.20,.62,1.), (.62,.90,1.), (.97,1.,1.)])
def ramp(i): i = np.clip(i, 0, 1)*4; k = np.minimum(i.astype(int), 3); f = (i-k)[..., None]; return RAMP[k]*(1-f)+RAMP[k+1]*f
def save(A, name):                       # A is top row first
    im = bpy.data.images.new(name, A.shape[1], A.shape[0], alpha=True); im.pixels.foreach_set(np.clip(A[::-1], 0, 1).astype(np.float32).ravel()); im.filepath_raw = os.path.join(out, name); im.file_format = "PNG"; im.save()
H, W_ = 256, 1024
u, v = np.meshgrid((np.arange(W_)+.5)/W_, 1-(np.arange(H)+.5)/H)
def slash():
    idx, crack, P = cells(H, W_, 150, 2.4, 1.0); cr = rng.random(150); cu = P[idx, 0]/W_; cv = 1-P[idx, 1]/H
    fib = noise(H, W_, 46, 3, 3); fine = noise(H, W_, 90, 7, 2); rows = []
    for s in range(4):
        q = s/3; wide = .84*(np.clip(u, 0, 1)**.55 if s == 0 else np.sin(np.pi*np.clip(u*.90+.05, 0, 1))**.75); body = np.clip((v-(EDGE-wide))/np.maximum(wide, .02), 0, 1)*(v < EDGE)   # row 0 ends at the blade, the others are a whole crescent
        line = np.exp(-((v-EDGE+.012)/(.008+(.019*u if s == 0 else .017*np.sin(np.pi*u))*(1-.55*q)))**2); halo = np.exp(-np.abs(v-EDGE)/.045)*.34
        plate = .55+.75*cr[idx]; vein = np.exp(-crack/2.2)
        I = body**1.35*(.40+.62*ss(.35, .7, fib))*plate+.50*body**.9*vein*(.5+.5*q)+.25*body**3*fine
        I = np.round(I*7)/7*.45+I*.55     # soft steps = drawn look
        # plates drop out from the tail and from the inside first
        life = cr[idx]*.75+(cu*.75 if s == 0 else .12+.5*np.sin(np.pi*cu))+cv*.35; gone = ss(.62+q*.62, .56+q*.62, life) if s else ss(.42, .36, life)
        gap = 1-ss(1.0+7*q*q, 0, crack)*(q > 0)
        tail = ss(0, .22+.2*q, u)*(1 if s == 0 else ss(1, .86, u)); keep = (1-gone)*gap
        ln = line*tail*ss(.30*q, .30*q+.25, u)*(1 if s < 2 else (.75 if s == 2 else .30)*ss(.40, .62, noise(H, W_, 1, 26, 2)))
        A = np.clip(np.clip(I*1.25, 0, .82)*keep*ss(0, .12, u)*(1 if s == 0 else ss(1, .93, u))+ln+halo*tail*(1-q)*(v > EDGE-.12), 0, 1)*(1-ss(.985, 1.0, u)*.6)
        A *= ss(1.0, .965, v)
        rows.append(np.concatenate([ramp(np.clip(I*.95+ln*1.1+.12+.25*q*body*keep, 0, 1)), A[..., None]], 2))
    save(np.concatenate(rows, 0), "slash_ice.png")
def thrust():
    idx, crack, P = cells(H, W_, 120, 4.5, 1.0); cr = rng.random(120); cu = P[idx, 0]/W_; fib = noise(H, W_, 60, 3, 3); y = np.abs(v-.5)*2; rows = []
    prof = (.07+.55*np.clip(u/.26, 0, 1)**1.4)*np.where(u > .26, np.clip((1-u)/.74, 0, 1)**.85, 1)   # long spear head, widest a quarter along
    b = np.clip(1-y/np.maximum(prof, .004), 0, 1)
    for s in range(4):
        q = s/3; core = np.exp(-(y/(.014+.05*prof*(1-.7*q)))**2)*ss(1.0, .93, u)
        I = b**.7*(.42+.6*ss(.4, .7, fib))*(.55+.7*cr[idx])+.5*np.exp(-crack/2)*b**.6; I = np.round(I*6)/6*.45+I*.55
        rim = np.exp(-((b-.06)/.07)**2)*(b > 0)*.75
        life = cr[idx]*.6+cu*.7; keep = 1-ss(q*1.18, q*1.18-.07, life) if s else 1; gap = 1-ss(1+7*q*q, 0, crack)*(q > 0)
        A = np.clip((np.clip(I, 0, .75)+rim*(1-.5*q))*keep*gap+core*(1-q)**.7+np.exp(-y/.10)*.22*(1-q)*(prof > .05), 0, 1)*ss(0, .10, u)
        rows.append(np.concatenate([ramp(np.clip(I*.9+core+rim*.6+.15, 0, 1)), A[..., None]], 2))
    save(np.concatenate(rows, 0), "thrust_ice.png")
def sweep(n=1024):
    A = np.zeros((n, n)); yy, xx = np.mgrid[0:n, 0:n]
    def seg(p, q, w0, a):
        lo = np.maximum(np.floor(np.minimum(p, q)-w0*2-2), 0).astype(int); hi = np.minimum(np.ceil(np.maximum(p, q)+w0*2+2), n).astype(int); s = np.s_[lo[1]:hi[1], lo[0]:hi[0]]; X, Y = xx[s], yy[s]; d = q-p; t = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1])/(d@d), 0, 1)
        A[s] = np.maximum(A[s], a*(1-.6*t)*np.clip(1.4-np.hypot(X-p[0]-d[0]*t, Y-p[1]-d[1]*t)/(w0*(1-.85*t)), 0, 1))
    for i in range(300):
        a = 2*np.pi*(i+rng.random())/300; r0 = rng.uniform(.60, .70); L = rng.uniform(.06, .16)*(1.9 if rng.random() < .16 else 1); dr = np.array([np.cos(a), np.sin(a)]); a2 = a+rng.normal(0, .35); d2 = np.array([np.cos(a2), np.sin(a2)]); p = (dr*r0*.5+.5)*n; q = p+d2*L*n*.5; al = rng.uniform(.45, 1)
        seg(p, q, rng.uniform(2.2, 4.5), al)
        if L > .12:
            for f in (.3, .5, .7):
                for g in (-1, 1): a3 = a2+g*1.05; seg(p+(q-p)*f, p+(q-p)*f+np.array([np.cos(a3), np.sin(a3)])*L*n*.5*(1-f)*.45, 1.8, al*.8)
    r = np.hypot(xx-n/2, yy-n/2)/(n/2); th = noise(n, n, 14, 14, 3); film = np.exp(-((r-.64)/.09)**2)*ss(.35, .7, th)*.45+np.exp(-((r-.62)/.012)**2)*.5*ss(.4, .55, noise(n, n, 9, 9, 2))
    al = np.clip(np.maximum(A, film), 0, 1)*ss(1, .93, r); save(np.concatenate([ramp(.35+.65*np.maximum(A, film)), al[..., None]], 2), "frost_sweep.png")
slash(); thrust(); sweep()
if "sheet" in sys.argv:                  # on dark, for a look
    t = [bpy.data.images[n] for n in ("slash_ice.png", "thrust_ice.png", "frost_sweep.png")]; S = []
    for im in t: q = np.array(im.pixels[:], np.float32).reshape(1024, 1024, 4)[::2, ::2]; c = q[..., :3]*q[..., 3:]+np.array((.05, .07, .11))*(1-q[..., 3:]); S.append(np.concatenate([c, np.ones((512, 512, 1))], 2))
    A = np.concatenate(S, 1); save(A[::-1], "_look.png")
