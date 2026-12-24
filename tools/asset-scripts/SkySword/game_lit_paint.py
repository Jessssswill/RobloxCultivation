# lit_*.npz (game_lit.py) -> SkySword_v10_ColorLit.png. Seconds, no bake: tune the look here.
# blender -b --factory-startup -P game_lit_paint.py
import bpy, os
import numpy as np
OUT = "C:/Users/Shen/Project/ROBLOX/Assets/SkySword_v10/game"; SIZE, SS, PANEL, LIFT = 1024, 1, .82, .6
z = np.load(OUT+"/lit_ACTIVE_CAMERA.npz"); ok = z["ok"].copy(); cam, above = z["c"].astype(np.float32), np.load(OUT+"/lit_ABOVE_SURFACE.npz")["c"].astype(np.float32)
c = .7*np.minimum(cam, 5)+.3*np.minimum(above, 5)                             # mostly what the hero camera saw, softened where a side face saw nothing
c = np.where(c>.7, .7+.3*(1-np.exp(-(c-.7)/.6)), c)                         # same shoulder as bloom() in sky_sword_v10.py
c[~ok] = 0
st = np.load(OUT+"/lit_strips.npz"); fit = lambda a, i, o: np.linalg.lstsq(np.c_[a[:,i], np.ones(len(a))], a[:,o], rcond=None)[0]
def png(n):
    i = bpy.data.images.load(OUT+"/SkySword_v10_"+n+".png"); i.colorspace_settings.name = "Non-Color"; p = np.empty(SIZE*SIZE*4, np.float32); i.pixels.foreach_get(p); return p.reshape(SIZE,SIZE,4)[...,:3]
# the engraving itself: colour map at the brightness it has in the front render (125,145,177), its diamonds glow
C = png("Color"); C = np.where(C<.04045, C/12.92, ((C+.055)/1.055)**2.4); c += LIFT*np.maximum(0, .85*C-c); c[~ok] = 0   # the light in the game never leaves a gap this dark: guard crown and pommel curls went black
panel = np.clip(C*(PANEL+1.4*png("Emissive")), 0, 1)
for a, b in (("out0","in0"),("out1","in1")):                                 # engraved strip -> the plain sheet that covers it
    A, B = st[a], st[b]; r = lambda i, f: int(f(B[:,i])*SIZE*SS); w = np.s_[r(3,np.min):r(3,np.max)+1, r(2,np.min):r(2,np.max)+1]; c[w] = panel[w]   # past the end of the sheet the engraving itself shows: its point
    u0, u1, v0, v1 = A[:,2].min(), A[:,2].max(), A[:,3].min(), A[:,3].max(); N = SIZE*SS
    X, Y = np.meshgrid(np.arange(int(u0*N), int(u1*N)+1), np.arange(int(v0*N), int(v1*N)+1)); uv = np.stack([(X+.5)/N, (Y+.5)/N, np.ones(X.shape)], -1)
    xz = uv@fit(A, [2,3], [0,1]); t = np.concatenate([xz, np.ones(X.shape+(1,))], -1)@fit(B, [0,1], [2,3])*N-.5
    i = np.clip(np.floor(t).astype(int), 0, N-2); f = (t-i)[...,None,:]; s = lambda dx, dy: panel[i[...,1]+dy, i[...,0]+dx]
    c[Y,X] = (s(0,0)*(1-f[...,0])+s(1,0)*f[...,0])*(1-f[...,1])+(s(0,1)*(1-f[...,0])+s(1,1)*f[...,0])*f[...,1]; ok[Y,X] = True
for _ in range(16*SS):                                                       # grow outward so mip levels do not bleed black
    f = ok.astype(np.float32); n = np.zeros_like(f); a = np.zeros_like(c)
    for d, x in ((1,0),(-1,0),(1,1),(-1,1)): s = np.roll(f,d,x); n += s; a += np.roll(c,d,x)*s[...,None]
    new = (~ok)&(n>0); c[new] = a[new]/n[new][:,None]; ok |= new
c = c.reshape(SIZE,SS,SIZE,SS,3).mean((1,3)); p = np.where(c<.0031308, 12.92*c, 1.055*np.clip(c,1e-8,None)**(1/2.4)-.055)
im = bpy.data.images.new("lit", SIZE, SIZE, alpha=False); im.pixels.foreach_set(np.dstack([np.clip(p,0,1), np.ones((SIZE,SIZE))]).astype(np.float32).ravel()); im.filepath_raw = OUT+"/SkySword_v10_ColorLit.png"; im.file_format = "PNG"; im.save(); print("INFO saved")
