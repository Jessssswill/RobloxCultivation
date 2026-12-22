# blender -b -P strip.py -- framesdir out.png cols frame...   film strip of the v3 (top) row, half size
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; c = int(a[2]); T = []
for n in a[3:]:
    im = bpy.data.images.load(f"{a[0]}/f_{int(n):04d}.png"); w, h = im.size; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p)
    p = p.reshape(h, w, 4)[h // 2:]; p = p[::2, ::2]; q = p.shape[1] // 2
    T.append(np.concatenate([p[:, q:][:, 60:260], p[:, :q][:, 60:260]], 0))
while len(T) % c: T.append(np.zeros_like(T[0]))
S = np.concatenate([np.concatenate(T[i:i + c], 1) for i in range(0, len(T), c)][::-1], 0)
im = bpy.data.images.new("s", S.shape[1], S.shape[0]); im.pixels.foreach_set(S.ravel()); im.filepath_raw = a[1]; im.file_format = "PNG"; im.save()
