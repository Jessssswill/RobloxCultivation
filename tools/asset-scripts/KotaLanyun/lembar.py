"""python lembar.py <folder png> <folder keluar> : denah berlabel + lembar sebelum/sesudah."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1:3]; F = lambda s, b=0: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), s)
if os.path.exists(f"{src}/atas.png"):
    im = Image.open(f"{src}/atas.png").convert("RGB"); W, H = im.size; k = W / 1600; d = ImageDraw.Draw(im, "RGBA"); P = lambda x, y: ((y - (5 - 265 * W / H)) / (530 * W / H) * W, (x + 265) / 530 * H)
    L = [("1  Titik mulai", 0, -396, 0, -190), ("2  Gerbang bulan (cincin 1)", 0, -340, 0, 215), ("3  Pasar, 10 toko", 0, -205, 0, -215), ("4  Jembatan lengkung", 0, -207, 0, 190), ("5  Tangga besar, air nanjak", 0, -46, 0, 238), ("6  Air terjun + teratai", -83, -44, -34, -112), ("7  Cincin 2", 0, -6, 0, -238),
         ("8  Arena duel", -72, 54, 66, -112), ("9  Lingkaran formasi", 72, 54, 74, 112), ("10  Perpustakaan", -126, 56, 0, -89), ("11  Balai obat", 126, 56, 0, 82), ("12  Balai utama", 0, 200, 0, -225), ("13  Menara + koridor", 122, 208, 14, 86), ("14  Cincin Langit (cincin 3)", 0, 294, 0, 238), ("15  Gapura ke Shiqiao", -10, 349, 0, -170)]
    f = F(int(19 * k), 1)
    for t, x, y, dy, dx in L:
        a = P(x, y); b = P(x + dx, y + dy); w = d.textlength(t, f); h = 26 * k; bx = min(max(b[0], w / 2 + 14 * k), W - w / 2 - 14 * k)
        d.line([a, (bx, b[1])], fill=(255, 255, 255, 220), width=int(2 * k)); d.ellipse([a[0] - 5 * k, a[1] - 5 * k, a[0] + 5 * k, a[1] + 5 * k], fill=(200, 60, 40, 255), outline=(255, 255, 255, 255))
        d.rounded_rectangle([bx - w / 2 - 10 * k, b[1] - h / 2 - 3 * k, bx + w / 2 + 10 * k, b[1] + h / 2 + 5 * k], 6 * k, fill=(18, 34, 38, 225)); d.text((bx, b[1]), t, font=f, fill=(255, 244, 222, 255), anchor="mm")
    x0, y0 = 24 * k, H - 26 * k; s = 100 / (530 * W / H) * W; d.line([(x0, y0), (x0 + s, y0)], fill=(255, 255, 255, 255), width=int(4 * k)); d.text((x0, y0 - 28 * k), "100 stud", font=F(int(18 * k), 1), fill=(255, 255, 255, 255))
    im.save(f"{out}/denah_berlabel.png")
B = os.path.join(os.path.dirname(out.rstrip("/\\")), "sebelum"); pr = [("sebelum_spawn.jpg", "mulai.png", "Pandangan pertama"), ("sebelum_plaza.jpg", "plaza.png", "Plaza"), ("sebelum_udara.jpg", "udara.png", "Dari udara")]
pr = [p for p in pr if os.path.exists(f"{B}/{p[0]}") and os.path.exists(f"{src}/{p[1]}")]
if pr:
    w, h = 960, 540; S = Image.new("RGB", (w * 2 + 12, (h + 12) * len(pr)), (12, 14, 16)); d = ImageDraw.Draw(S, "RGBA")
    for i, (a, b, t) in enumerate(pr):
        for j, (p, lab) in enumerate(((f"{B}/{a}", "SEKARANG (Studio, mode Edit)"), (f"{src}/{b}", "DESAIN REV 0 (Blender)"))):
            q = Image.open(p).convert("RGB"); r = max(w / q.width, h / q.height); q = q.resize((int(q.width * r) + 1, int(q.height * r) + 1), Image.LANCZOS); x = (q.width - w) // 2; y = (q.height - h) // 2; S.paste(q.crop((x, y, x + w, y + h)), (j * (w + 12), i * (h + 12)))
            T = f"{t}  |  {lab}"; f = F(20, 1); d.rounded_rectangle([j * (w + 12) + 14, i * (h + 12) + 12, j * (w + 12) + 34 + d.textlength(T, f), i * (h + 12) + 46], 6, fill=(18, 34, 38, 225)); d.text((j * (w + 12) + 24, i * (h + 12) + 16), T, font=f, fill=(255, 244, 222))
    S.save(f"{out}/sebelum_sesudah.jpg", quality=90)
