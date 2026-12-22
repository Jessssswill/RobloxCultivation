# Compose the three render runs side by side with labels, then a 0.5x slow-motion pass. Writes PNG frames for ffmpeg.
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
runs = [("v3", "SEKARANG (v3)", "berdiri diam, tiap hit balik ke kuda-kuda"),
        ("v4", "BARU (v4) diam", "ayunan melengkung, nyambung antar hit"),
        ("v4walk", "BARU (v4) sambil jalan", "kaki tetap jalan, badan atas menebas")]
n = min(len(glob.glob(os.path.join(src, f"{r}_*.png"))) for r, _, _ in runs)
font_paths = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
fp = next((p for p in font_paths if os.path.exists(p)), None)
big = ImageFont.truetype(fp, 22) if fp else ImageFont.load_default()
small = ImageFont.truetype(fp.replace("-Bold", ""), 15) if fp and os.path.exists(fp.replace("-Bold", "")) else big
k = 0
def frame(i, tag):
    global k
    tiles = [Image.open(os.path.join(src, f"{r}_{i:04d}.png")).convert("RGB") for r, _, _ in runs]
    w, h = tiles[0].size
    canvas = Image.new("RGB", (w * 3, h + 64), (18, 20, 26))
    d = ImageDraw.Draw(canvas)
    for j, (t, (_, title, sub)) in enumerate(zip(tiles, runs)):
        canvas.paste(t, (j * w, 64))
        col = (255, 120, 110) if j == 0 else (120, 220, 255)
        d.text((j * w + 14, 8), title, font=big, fill=col)
        d.text((j * w + 14, 38), sub, font=small, fill=(210, 214, 222))
    if tag:
        d.text((w * 3 - 150, 72), tag, font=big, fill=(255, 230, 120))
    canvas.save(os.path.join(out, f"c_{k:05d}.png")); k += 1
for i in range(n):
    frame(i, "")
for i in range(n):  # slow motion replay
    frame(i, "SLOW 0.5x"); frame(i, "SLOW 0.5x")
print("frames", k)
