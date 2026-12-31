"""python huruf.py : gambar delapan huruf prasasti plaza jadi prasasti.npy (0..255, baris 0 = bawah). Butuh pillow, jadi jalannya di luar Blender.
九环承天 / 一水归云 = sembilan cincin menopang langit, satu air pulang ke awan. Dibaca tegak, kolom kanan dulu."""
import os, sys, numpy as np; from PIL import Image, ImageDraw, ImageFont
F = sys.argv[1] if len(sys.argv) > 1 else "C:/Users/Shen/Project/ROBLOX/Map/KotaLanyun_v1/font/MaShanZheng-Regular.ttf"; W, H = 216, 330; im = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, 178)
for k, kol in enumerate(("九环承天", "一水归云")):
    for i, c in enumerate(kol): d.text((W * 2 * (.735 - .47 * k), H * 2 * (i + .5) / 4 - 6), c, 255, f, anchor="mm")
a = np.asarray(im); assert max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) == 0, "huruf kepotong tepi gambar"
np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prasasti.npy"), np.asarray(im.resize((W, H), Image.LANCZOS))[::-1])
