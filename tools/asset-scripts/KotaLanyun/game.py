"""blender -b --factory-startup -P game.py -- <folder keluar> [ukuran atlas] [rakit] : versi GAME dari gerbang + pasar.
Bentuk rumit (kisi, siku atap, balok batu, butir cincin) dipanggang ke satu atlas bareng; siluetnya tetap geometri.
Keluar: tekstur PNG, game.blend (mesh jadi), pasang.json (letak tiap mesh). Nggak ada yang di-upload.
"rakit" = pakai atlas yang udah ada (30 detik), cuma boleh kalau modul yang dipanggang nggak berubah.
"tekstur" = bikin ulang tekstur batu + giok walaupun filenya udah ada."""
import sys, os, re, json, time; t0 = time.time(); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
import klib, kit, city, tekstur, pelataran, tangga, plaza
from klib import *
A = sys.argv[sys.argv.index("--") + 1:]; OUT = A[0]; RES = int(A[1]) if len(A) > 1 else 2048; RAKIT = "rakit" in A; CUMA = tuple(filter(None, os.environ.get("CUMA", "").split(",")));      # CUMA=Plaza,Balai: rakit mesh berawalan itu saja, buat nyoba cepat
os.makedirs(OUT, exist_ok=True); materials()
log = lambda *a: print(f"[{time.time() - t0:.0f}s]", *a, flush=True)

# ------------------------------------------------ 1. rekam semua pemasangan dari desain
FN, REC, TEMPAT = {}, [], []; c_asli, f_asli, p_asli = klib.cached, kit.frame, kit.pavilion
def cached2(name, fn, *a, **k): FN.setdefault(name, (fn, a, k)); return c_asli(name, fn, *a, **k)
def put2(name, M=None, zone=""): REC.append((name, M.copy() if M is not None else Matrix()))
for m in (klib, kit, city): m.cached = cached2; m.put = put2
def rekam(fn): REC.clear(); fn(); return list(REC)
papan = lambda n: n.startswith("Papan_") and not re.match(r"Papan_\d", n)      # papan nama, bukan papan sela
G = {f"Toko_{q}": rekam(lambda: kit.shop(Matrix(), q, "", None)) for q in "ABCD"}
for a in (12, 15): G[f"Rumah_{a}"] = rekam(lambda: (f_asli(Matrix(), a, 9, .5, 10, 3, 1, "", "WDW", "W", "WWW", dg=0, beams=False), put2(cached2(f"AtapRumah_{a}", roof, a + 3.5, 12.5, 8.5, g=a + 3.5, lift=1., flare=.2, row=1.5, tile="tile_s", orn=.5, nd=4), T(0, 0, 10.6))))
G["Paviliun"] = rekam(lambda: p_asli(Matrix(), 11, 22, "", h=11, tiers=2, base=4))
NAMA = []
def shop2(M, kind, zone, text=None, seed=0):
    TEMPAT.append((f"Toko_{kind}", M.copy())); n = len(REC); kit.shop(M, kind, zone, text); NAMA.extend(x for x in REC[n:] if papan(x[0])); del REC[n:]
def frame3(M, a, b, z, h, nx, ny, zone, *r, **k):
    if b == 9 and a in (12, 15): TEMPAT.append((f"Rumah_{a}", M.copy())); return h
    return f_asli(M, a, b, z, h, nx, ny, zone, *r, **k)
city.shop, city.frame = shop2, frame3; city.pavilion = lambda M, *a, **k: TEMPAT.append(("Paviliun", M.copy()))
st = rekam(city.street); gt = rekam(city.gate); nm_ = lambda n: re.sub(r"\.\d+$", "", n)
G["Lantai_Pasar"] = [x for x in st if x[0].startswith(("Jalan_", "Tepi_", "Belakang_"))]; G["Air_Kanal"] = [x for x in st if x[0] == "AirKanal"]
i = [k for k, x in enumerate(st) if x[0] == "JembatanKecil"][0]; inv = st[i][1].inverted(); G["Jembatan_Kanal"] = [(n, inv @ M) for n, M in st[i:i + 3]]
def untai(dst, tali):
    for k, (n, M) in enumerate(st):
        if n != tali: continue
        lam = []; q = k + 1
        while q < len(st) and st[q][0] == "Lampion": lam.append(st[q]); q += 1
        G.setdefault(dst, [(n, Matrix())] + [(a, M.inverted() @ B) for a, B in lam]); TEMPAT.append((dst, M))
untai("Untaian_Samping", "TaliSamping"); untai("Untaian_Lintang", "Tali")
for n, M in st:
    if n == "JembatanKecil": TEMPAT.append(("Jembatan_Kanal", M))
    elif n in ("LampuBatu", "Guci", "Peti", "Keranjang", "JembatanLengkung") or n.startswith("Lapak"): G.setdefault(n, [(n, Matrix())]); TEMPAT.append((n, M))
GP = T(0, -340, 0); gi = GP.inverted(); NAMA += [x for x in gt if papan(x[0])]
G["Cincin_1"] = [("Cincin1", Matrix())]; TEMPAT.append(("Cincin_1", [M for n, M in gt if n == "Cincin1"][0]))
G["Gerbang"] = [(n, gi @ M) for n, M in gt if not papan(n) and not n.startswith(("Cincin1", "Tembok", "AtapTembok", "LisTembok"))]; TEMPAT.append(("Gerbang", GP))
tb = [(n, gi @ M) for n, M in gt if n.startswith(("Tembok", "AtapTembok", "LisTembok"))]; off = T(-49, 0, 0); G["Tembok_Kota"] = [(n, off @ M) for n, M in tb if 33 < M.translation.x < 65]      # dua ruas = 32 stud
for s in (-1, 1): TEMPAT += [("Tembok_Kota", GP @ T(s * (49 + 32 * j), 0, 0)) for j in range(3)]
G["Tembok_Kota"] += [(cached2("TutupTembok", lambda mb: mb.box(0, 0, 0, .3, 10.8, 23.5, "stone_d")), T(s * 15.8, .5, -1)) for s in (-1, 1)]; G["Papan_Nama"] = NAMA; TEMPAT += [("Papan_Nama", Matrix()), ("Lantai_Pasar", Matrix()), ("Air_Kanal", Matrix())]
log("rekam", len(G), "mesh game,", len(TEMPAT), "dipasang")

# ------------------------------------------------ 2. modul ringan
B = "@"      # muka yang teksturnya dipanggang
class LM(MB):
    def __init__(s): super().__init__(); s.dbl = []
    def q(s, x0, x1, y, z0, z1, mt=B): s.add([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], mt)      # tegak, ngadep -Y
    def h(s, x0, x1, y0, y1, z, up, mt=B): s.add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3) if up else (3, 2, 1, 0)], mt)
    def two(s, vs, fs, mt=B): n = len(s.f); s.add(vs, fs, mt); s.dbl += range(n, len(s.f))      # kain: dua sisi, UV-nya sama
    def ambang(s, w, y, z0, z1, d, mt=B, atas=True, bawah=True):
        s.q(-w / 2, w / 2, y, z0, z1, mt)
        if atas: s.h(-w / 2, w / 2, y, y + d, z1, True, mt)
        if bawah: s.h(-w / 2, w / 2, y, y + d, z0, False, mt)


def l_isi(m, k, w, h):
    if k in "WCX":
        z = h * .32; m.q(-w / 2, w / 2, -.27, 0, z); m.ambang(w + .3, -.55, z, z + .35, .5); m.q(-w / 2, w / 2, -.07, z + .35, h - .3); m.ambang(w + .3, -.35, h - .3, h + .2, .3, atas=False)
    elif k == "D": m.q(-w / 2, w / 2, -.17, .5, h - .3); m.ambang(w + .4, -.35, 0, .5, .3, bawah=False); m.ambang(w + .4, -.35, h - .3, h + .2, .3, atas=False)
    else:
        m.q(-w / 2, w / 2, 4.1, 0, h - .3); m.ambang(w + .3, -.35, h - .3, h + .2, .5, atas=False); m.q(-w / 2 + .6, w / 2 - .6, -.9, 0, 3.1)
        for s in (-1, 1): x = s * w / 2; m.add([(x, 0, 0), (x, 4.5, 0), (x, 4.5, h), (x, 0, h)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], "wood")      # samping dalam ditutup, biar nggak tembus ke ruang sebelah
        m.h(-w / 2, w / 2, 0, 4.5, h - .32, False, "wood"); m.box(0, .1, 3.1, w - .8, 2.8, .35, "wood")
        for z in (4.2, 6.4, 8.4): m.q(-w / 2 + .3, w / 2 - .3, 3.5, z, z + .18, "wood_l"); m.h(-w / 2 + .3, w / 2 - .3, 3.5, 4.1, z + .18, True, "wood_l")
        rnd = random.Random(int(w * 10))
        for i in range(6):
            x = -w / 2 + 1.3 + i * (w - 2.4) / 5; k3 = i % 3
            if k3 == 0: m.lathe([(.4, 3.45), (.62, 3.9), (.5, 4.5), (.28, 4.7), (.36, 4.85)], 8, "jade", Matrix.Translation((x, .1, 0)))
            elif k3 == 1: m.box(x, 0, 3.45, .95, 1.3, .5, "goods"); m.box(x, 0, 3.95, .75, 1.0, .22, "cl_red")
            else: m.lathe([(.55, 3.45), (.6, 3.75)], 6, "wood"); [m.lathe([(.05, 3.7), (.24, 3.9), (.05, 4.1)], 5, "goods", Matrix.Translation((x + rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0)), cap=False) for _ in range(4)]
        for i in range(4): x = -w / 2 + w * (i + .5) / 4; a = w / 8 - .08; m.two([(x - a, -.13, h - 2.7), (x + a, -.13, h - 2.7), (x + a, -.13, h - .3), (x - a, -.13, h - .3)], [(0, 1, 2, 3)], "cl_blue")


def l_dougong(m, s):
    def peti(x0, x1, y0, y1, z0, z1, k=1.):      # tanpa sisi atas, bawahnya bisa lebih kecil
        a, b = (x0 + x1) / 2, (y0 + y1) / 2; v = [(a + (x - a) * k, b + (y - b) * k, z0) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] + [(x, y, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        m.add([tuple(c * s for c in p) for p in v], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], B)
    peti(-.78, .78, -.78, .78, 0, .7, .8)
    for z, L in ((.7, 2.9), (1.67, 4.2)): peti(-L / 2 - .1, L / 2 + .1, -.36, .36, z, z + .97, .94); peti(-.36, .36, -L * .575 - .1, L * .575 + .1, z, z + .97, .94)
    m.box(0, -2.9 * s, 1.29 * s, .34 * s, 1.6 * s, .3 * s, "gold")


def l_tiang(m, h): m.box(0, 0, 0, 3.1, 3.1, .5, B); m.lathe([(1.5, .5), (1.5, .95), (1.04, 1.3), (.95, h)], 8, B, cap=False)
def l_balok(m, w): m.q(-w / 2, w / 2, -.58, 0, 1.7); m.h(-w / 2, w / 2, -.58, .5, 0, False); m.ambang(w, -.675, 1.7, 2.05, .2, atas=False)
def l_sela(m, w, dg): m.q(-w / 2, w / 2, -.2, 0, 2.64 * dg + .3)


def l_rel(m, w, h=2.7):
    for s in (-1, 1): m.box(s * w / 2, 0, 0, .5, .5, h + .5, "red"); m.lathe([(.18, h + .5), (.34, h + .75), (.05, h + 1.1)], 5, "gold", Matrix.Translation((s * w / 2, 0, 0)), cap=False)
    def bat(x0, z0, x1, z1, t=.13, d=.18):      # empat sisi, ujungnya nggak kelihatan
        L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0); M = Matrix.Translation(((x0 + x1) / 2, 0, (z0 + z1) / 2)) @ RY(-math.degrees(a)); c = [(-d / 2, -t / 2), (d / 2, -t / 2), (d / 2, t / 2), (-d / 2, t / 2)]
        m.add([(sx * L / 2, y, z) for sx in (-1, 1) for y, z in c], [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)], "red", M)
    bat(-w / 2, h - .04, w / 2, h - .04, .32, .42); bat(-w / 2, .37, w / 2, .37, .25, .3); bat(-w / 2, h * .66 + .1, w / 2, h * .66 + .1, .2, .24); lw = w / 4; a, b = .5, h * .66
    for i in range(4):
        x = -w / 2 + lw * i; bat(x + lw, a, x + lw, b, .16) if i < 3 else 0
        if i % 2: bat(x, a, x + lw, b); bat(x, b, x + lw, a)
        else: bat(x, (a + b) / 2, x + lw, (a + b) / 2); bat(x + lw / 3, a, x + lw / 3, b); bat(x + lw * 2 / 3, a, x + lw * 2 / 3, b)


def l_tembok(m, h, w=16): m.q(-w / 2, w / 2, -.1, 0, h - 1.25); m.ambang(w, -.38, h - 1.25, h - .7, .4, atas=False); m.ambang(w, -.72, h - .7, h, 1.5)
def l_lampion(m, r=1.05): m.lathe([(r * .5, -r * 1.25), (r * .52, -r * 1.04), (r * .84, -r * .8), (r * 1.04, 0), (r * .84, r * .8), (r * .52, r * 1.0), (r * .5, r * 1.22)], 8, B); m.lathe([(r * .05, -r * 2.6), (r * .24, -r * 1.6), (r * .08, -r * 1.2)], 4, "cl_red", cap=False); m.lathe([(r * .06, r * 1.2), (r * .06, r * 2.1)], 3, "wood", cap=False)


def l_umbul(m, h, col):
    balok(m, 0, 0, 0, 1.3, 1.3, .8, .06, "umpak"); m.lathe([(.2, .8), (.15, h)], 5, "wood"); m.box(.95, 0, h - .6, 2.5, .18, .2, "wood"); m.lathe([(.12, h), (.3, h + .3), (.04, h + .9)], 5, "gold")
    m.two([(x + 1.05 + .12 * math.sin(i * .9), .18 * math.sin(i * .8 + x), h - .7 - i * (h * .6) / 8) for i in range(0, 9, 2) for x in (-.85, .85)], [(i * 2 + 2, i * 2 + 3, i * 2 + 1, i * 2) for i in range(4)])


def l_panji(m, w=5.2, h=19):
    m.lathe([(.22, -w / 2 - .7), (.22, w / 2 + .7)], 6, "gold", Matrix.Translation((0, -.5, 0)) @ RY(90)); X = (-w / 2, 0, w / 2)
    m.two([(x, -.5 - .16 * math.sin(i * .7 + x), -h * i / 12 - (1.6 * (1 - abs(x) / (w / 2)) if i == 12 else 0)) for i in range(0, 13, 2) for x in X], [((i + 1) * 3 + k, (i + 1) * 3 + k + 1, i * 3 + k + 1, i * 3 + k) for i in range(6) for k in (0, 1)])


def l_tenda(m, w, col):
    m.two([(x, -.4 - 5.2 * j / 3, -2.4 * (j / 3) ** 1.25) for j in range(4) for x in (-w, w)], [(j * 2 + 2, j * 2 + 3, j * 2 + 1, j * 2) for j in range(3)])
    for k in range(10): x = -w + 2 * w * (k + .5) / 10; q = w / 10; y, z = -5.6, -2.4; m.two([(x - q, y, z), (x + q, y, z), (x + q, y - .05, z - .7), (x, y - .05, z - 1.15), (x - q, y - .05, z - .7)], [(4, 3, 2, 1, 0)], col if k % 2 else "cl_iv" if col != "cl_iv" else "cl_red")
    for s in (-1, 1): m.tube([(s * w * .95, -5.5, -2.5), (s * w * .95, -.3, -4.2)], .12, 4, "wood")


def l_papan(m, w, h):
    m.q(-w / 2, w / 2, -.42, 0, h); m.h(-w / 2, w / 2, -.42, .25, 0, False, "gold"); m.h(-w / 2, w / 2, -.42, .25, h, True, "gold"); m.add([(-w / 2, .25, 0), (w / 2, .25, 0), (w / 2, .25, h), (-w / 2, .25, h)], [(3, 2, 1, 0)], "wood")
    for s in (-1, 1): x = s * w / 2; m.add([(x, -.42, 0), (x, .25, 0), (x, .25, h), (x, -.42, h)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], "gold")


def l_gerbang(m, W=66, H=33, t=15, r=16.8, cz=13.2):      # seperempat gerbang (x > 0, depan); tiga lainnya cerminan
    n = 16; hw = W / 2; Y = -t / 2 - .02; P, Q = [], []
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n; c, s = math.cos(a), math.sin(a); P.append((c * r, Y, cz + s * r)); k = min(hw / c if c > 1e-6 else 9e9, ((H - cz) if s > 0 else cz + 6) / abs(s) if abs(s) > 1e-6 else 9e9); Q.append((c * k, Y, cz + s * k))
    m.add(P + Q, [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)], B); y = -t / 2 - .8
    m.q(hw - 1.1, hw + 1.1, y, -6, H); m.add([(hw - 1.1, y, -6), (hw - 1.1, 0, -6), (hw - 1.1, 0, H), (hw - 1.1, y, H)], [(3, 2, 1, 0)], "stone"); m.add([(hw + 1.1, y, -6), (hw + 1.1, 0, -6), (hw + 1.1, 0, H), (hw + 1.1, y, H)], [(0, 1, 2, 3)], "stone")
    x0, x1 = 17.4, hw - 1.1; m.q(x0, x1, -t / 2 - .75, -1, 4.2); m.h(x0, x1, -t / 2 - .75, -t / 2, 4.2, True, "stone_d"); m.add([(x0, -t / 2 - .75, -1), (x0, -t / 2, -1), (x0, -t / 2, 4.2), (x0, -t / 2 - .75, 4.2)], [(3, 2, 1, 0)], "stone_d")
    m.q(0, hw + .5, -t / 2 - 1.0, H - 1.6, H, "teal"); m.q(0, hw + .5, -t / 2 - 1.25, H - 2, H - 1.6, "gold"); m.h(0, hw + .5, -t / 2 - 1.25, -t / 2, H - 2, False, "gold"); m.h(0, hw + .5, -t / 2 - 1.25, -t / 2 - 1., H - 1.6, True, "gold")
    for a in ((21.2, 30.6, 5.4, 5.9), (21.2, 30.6, 29.1, 29.6), (21.2, 21.7, 5.9, 29.1), (30.1, 30.6, 5.9, 29.1)): m.box((a[0] + a[1]) / 2, -t / 2 - .2, a[2], a[1] - a[0], .54, a[3] - a[2], "carve")      # bingkai panel
    e = hw + 1.25; d = -(t + 3) / 2; m.q(0, e, d, H, H + 1.2, "carve"); m.h(0, e, d, 0, H, False, "carve"); m.h(0, e, d, 0, H + 1.2, True, "carve"); m.add([(e, d, H), (e, 0, H), (e, 0, H + 1.2), (e, d, H + 1.2)], [(0, 1, 2, 3)], "carve")


def l_cincin(m, R=19.6, r=16.4, t=tekstur.GT, rim=.5):      # seperdelapan cincin, setengah tebal
    prof = [(r, 0), (r, -t * .5), (r + rim, -t * .5), (r + rim * 1.35, -t * .47), (R - rim * 1.35, -t * .47), (R - rim, -t * .5), (R, -t * .5), (R, 0)]; n = 8; k = len(prof)
    m.add([(math.cos(math.radians(45 * i / n)) * a, y, math.sin(math.radians(45 * i / n)) * a) for i in range(n + 1) for a, y in prof], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(1, k - 2)], B)
    m.add([(math.cos(math.radians(45 * i / n)) * a, y, math.sin(math.radians(45 * i / n)) * a) for i in range(n + 1) for a, y in prof], [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in (0, k - 2)], "giok")      # dinding dalam + luar: tekstur giok sendiri, UV-nya dihitung di rakit()


# ---- batu ukir: muka ditempel ke potongan di tekstur "batu" (tekstur.py). UV ditulis dalam stud
PB, BRS, SEL = tekstur.PB, tekstur.BARIS, tekstur.SEL; acb = random.Random(21)
def tempel(m, vs, uv): m.add(vs, [tuple(range(len(vs)))], "batu", uvs=[(u / PB, v / PB) for u, v in uv])
def polos(m, vs, a, b): o, q = acb.uniform(0, 18), BRS["polos"][0] + .1; r = [(p[a], p[b]) for p in vs]; x0, y0 = min(p[0] for p in r), min(p[1] for p in r); k = min(1., 3.3 / max(1e-6, max(p[1] for p in r) - y0)); tempel(m, vs, [(o + (x - x0) * k, q + (y - y0) * k) for x, y in r])
def aus(m, vs, L): u = acb.uniform(0, 18); v = BRS["aus"][0] + .12; tempel(m, vs, [(u, v - .06), (u + L, v - .06), (u + L, v + .06), (u, v + .06)])      # serong tipis = garis tepi yang aus


def balok(m, x, y, z, sx, sy, sz, c=.07, sisi="lis", atas="petak", bawah=False, k=1., f=None):
    """balok batu, semua tepinya serong. sisi = potongan buat 4 muka tegak (atau dua: muka Y, muka X). f(x) = ngangkat z ngikutin lengkung."""
    a, b = sx / 2, sy / 2; f = f or (lambda x: 0)
    def ring(zz, e, k): A, B_ = a * k - e, b * k - e; return [(x + p, y + q, zz + f(x + p)) for p, q in ((-A + c, -B_), (A - c, -B_), (A, -B_ + c), (A, B_ - c), (A - c, B_), (-A + c, B_), (-A, B_ - c), (-A, -B_ + c))]
    R = [ring(z, 0, 1), ring(z + sz - c, 0, k), ring(z + sz, c, k)]; sisi = sisi if isinstance(sisi, tuple) else (sisi, sisi)
    for i in range(8):
        j = (i + 1) % 8; w = (sx, sy)[i % 4 // 2]; q = [R[0][i], R[0][j], R[1][j], R[1][i]]; s = sisi[i % 4 // 2]
        if i % 2: aus(m, [q[1], q[2], q[3], q[0]], sz)
        elif s in SEL: x0, x1, t = SEL[s]; v0 = BRS["sel"][0]; tempel(m, q, [(x0, v0), (x1, v0), (x1, v0 + t), (x0, v0 + t)])
        elif s == "tapak": v0 = BRS[s][0]; tempel(m, q, [(0, v0), (9, v0), (9, v0 + .6), (0, v0 + .6)])
        else:
            v0, v1 = BRS[s]; g = w * (v1 - v0) / sz if s == "lis" else min(w, tekstur.AWAN * 1.02) if s == "awan" else w; u = tekstur.AWAN * acb.randrange(7) - g / 2 if s == "awan" else acb.uniform(0, 18); tempel(m, q, [(u, v0), (u + g, v0), (u + g, v1), (u, v1)])
        aus(m, [R[1][i], R[1][j], R[2][j], R[2][i]], w if i % 2 == 0 else c)
    T_ = R[2]; mn, mx = [min(p[i] for p in T_) for i in (0, 1)], [max(p[i] for p in T_) for i in (0, 1)]; r = [((p[0] - mn[0]) / (mx[0] - mn[0]), (p[1] - mn[1]) / (mx[1] - mn[1])) for p in T_]
    if atas.startswith("tapak"): u0, v0 = 9 * int(atas[5:]), BRS["tapak"][0] + .6; uv = [(u0 + 9 * (p if sx > sy else q), v0 + 2 * (q if sx > sy else p)) for p, q in r]      # panjang gambarnya ngikutin sisi panjang batunya
    elif atas == "lis": v0, v1 = BRS["lis"]; g = max(sx, sy) * .6 / min(sx, sy); u = acb.uniform(0, 18); uv = [(u + g * (p if sx > sy else q), v0 + .6 * (q if sx > sy else p)) for p, q in r]
    else: x0, x1, t = SEL["petak"]; uv = [(x0 + (x1 - x0) * p, BRS["sel"][0] + t * q) for p, q in r]
    tempel(m, T_, uv); (polos(m, R[0][::-1], 0, 1) if bawah else 0)


def putar(m, prof, n, uv, x=0, y=0, tutup=False):      # benda bubut; uv(i, k) buat titik ke-i keliling, ke-k profil
    P = [[(x + r * math.cos(TAU * i / n + math.pi / n), y + r * math.sin(TAU * i / n + math.pi / n), z) for i in range(n + 1)] for r, z in prof]
    for k in range(len(prof) - 1):
        for i in range(n): tempel(m, [P[k][i], P[k][i + 1], P[k + 1][i + 1], P[k + 1][i]], [uv(i, k), uv(i + 1, k), uv(i + 1, k + 1), uv(i, k + 1)])


def l_tepi(m, s, y0=-333, y1=-74):      # tepi kanal: muka jalan, serong, muka atas, serong, muka air
    b0 = BRS["bibir"][0]; P = [(4.1, .20, 0), (4.1, .66, .46), (4.01, .75, .58), (3.09, .75, 1.52), (3., .66, 1.64), (3., -.75, 3.03)]; L = y1 - y0; o = 0 if s > 0 else 7.
    for (xa, za, va), (xb, zb, vb) in zip(P, P[1:]): q = [(s * xa, y0, za), (s * xa, y1, za), (s * xb, y1, zb), (s * xb, y0, zb)]; r = [(o, b0 + va), (o + L, b0 + va), (o + L, b0 + vb), (o, b0 + vb)]; tempel(m, *((q, r) if s > 0 else (q[::-1], r[::-1])))
    q = [(s * 3., y0, -.75), (s * 3., y1, -.75), (s * 3., y1, -2.), (s * 3., y0, -2.)]; polos(m, q if s > 0 else q[::-1], 1, 2); C = [(x, z) for x, z, _ in P] + [(3., -2.), (4.1, -2.)]
    for y, k in ((y0, -s), (y1, s)): q = [(s * x, y, z) for x, z in C]; polos(m, q if k > 0 else q[::-1], 0, 2)


def l_jembatan(m):
    for i in range(6): balok(m, -5.4 + 1.8 * (i + .5), 0, math.sin(math.pi * (i + .5) / 6) + .2, 2., 9, .6, .07, ("awan", "tapak"), f"tapak{i % 2}", bawah=True)
def l_pagar(m, w=10.8, h=1.5):      # pagar jembatan kecil: naik ngikutin lengkung, tiang kepala teratai di dua ujung
    X, Y_ = 4.85, 1.62; f = lambda x: .06 + .71 * min(1, max(0, (X - abs(x)) / (X - Y_))); x0, x1, t = SEL["kuncup"]; v0 = BRS["sel"][0]
    for s in (-1, 1):
        z = f(X); balok(m, s * X, 0, z, .95, .95, h + .3, .08, "pos"); prof = [(.26, h + .28), (.37, h + .40), (.27, h + .52), (.47, h + .72), (.54, h + .95), (.44, h + 1.25), (.22, h + 1.52), (.01, h + 1.66)]; vv = [.02, .06, .10, .34, .62, .98, 1.32, 1.48]
        putar(m, [(r, z + q) for r, q in prof], 12, lambda i, k: (x0 + (x1 - x0) * i / 12, v0 + vv[k]), s * X); balok(m, s * Y_, 0, f(Y_), .52, .66, h + .14, .06, "pos")
    for a, b in ((-X + .47, -Y_ - .25), (-Y_ + .25, Y_ - .25), (Y_ + .25, X - .47)):
        x, L = (a + b) / 2, b - a; balok(m, x, 0, -.35, L, .62, .75, .06, "lis", "lis", True, f=f); balok(m, x, 0, h - .45, L, .56, .45, .09, "lis", "lis", True, f=f); u = tekstur.AWAN * acb.randrange(7) - tekstur.AWAN / 2; v, v1 = BRS["awan"]
        for s in (1, -1): p = a if s > 0 else b; q = b if s > 0 else a; tempel(m, [(p, -.15 * s, .4 + f(p)), (q, -.15 * s, .4 + f(q)), (q, -.15 * s, h - .45 + f(q)), (p, -.15 * s, h - .45 + f(p))], [(u, v), (u + tekstur.AWAN, v), (u + tekstur.AWAN, v1), (u, v1)])


def l_lampu(m):
    m.row = 1.5; x0, x1, t = SEL["tiang"]; v0 = BRS["sel"][0]; pelataran.kepala_lampu(m)      # atap dari desain dibikin ulang: baris gentengnya nembus dan ikalnya kotak-kotak dari dekat
    balok(m, 0, 0, 0, 2.6, 2.6, .6, .08, "awan"); balok(m, 0, 0, .6, 1.9, 1.9, .5, .07, "lis", k=.75); balok(m, 0, 0, 5.8, 2.2, 2.2, .35, .07, "lis", bawah=True); pr = [(.55, 1.1), (.55, 1.2), (.42, 1.6), (.42, 5.4), (.62, 5.8)]
    putar(m, pr, 8, lambda i, k: (x0 + (pr[k][1] - 1.1) / 4.7 * (x1 - x0), v0 + t * i / 8))


def l_fondasi(m, W, D):
    a, b = W + 1.5, D + 1.5; P = [(-a, -b), (a, -b), (a, b), (-a, b)]; v0 = BRS["fondasi"][0]; u = 0.; c = .1; polo = BRS["polos"][0] + .1
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]; L = math.dist(p, q); g = lambda z, e: [(r[0] - math.copysign(e, r[0]), r[1] - math.copysign(e, r[1]), z) for r in (p, q)]; A, C, E, F_ = g(0, 0), g(1 - c, 0), g(1, c), g(1, .5)
        tempel(m, [A[0], A[1], C[1], C[0]], [(u, v0), (u + L, v0), (u + L, v0 + 1), (u, v0 + 1)]); aus(m, [C[0], C[1], E[1], E[0]], L); tempel(m, [E[0], E[1], F_[1], F_[0]], [(u, polo), (u + L, polo), (u + L - .4, polo + .4), (u + .4, polo + .4)]); u += L
    m.box(0, 0, 1.0, 2 * W + 2, 2 * D + 2, .5, "pave")


def l_pot(m):
    pr = [(3.3, 0), (3.3, 1.4), (3.2, 1.5), (2.7, 1.5), (2.6, 1.42), (2.6, .8)]; v = [0, 1.40, 1.47, 5.4, 5.7, 6.3]; putar(m, pr, 16, lambda i, k: (18 * i / 16, BRS["pot"][0] + v[k])); m.lathe([(2.6, 1.0), (.01, 1.2)], 12, "wood", cap=False)


def ukuran(n): return [float(x) for x in re.findall(r"\d+\.?\d*", n)]
def aturan(n):      # nama -> (keluarga, pembuat, dalamnya sinar bakar, bobot rapat tekstur)
    u = ukuran(n)
    if n.startswith("Isi_"): k = n[4]; return ("Isi_" + k, lambda m: l_isi(m, k, *u), 1.3 if k == "S" else .5, 1.)
    if n.startswith("Dougong_"): return ("Dougong", lambda m: l_dougong(m, u[0]), .22, 1.)
    if n.startswith("Tiang_"): return ("Tiang", lambda m: l_tiang(m, u[0]), .25, .75)
    if n.startswith("Balok_"): return ("Balok", lambda m: l_balok(m, u[0]), .22, 1.05)
    if re.match(r"Papan_\d", n): return ("Sela", lambda m: l_sela(m, *u), .3, .8)
    if papan(n): h = 5.2 if n == "Papan_岚云" else 3.; w = 13 if h > 4 else 9; return (n, lambda m: l_papan(m, w, h), .35, .85)
    if n.startswith("Rel_"): return (n, lambda m: l_rel(m, u[0]), 0, 0)
    if n.startswith("Tembok_"): return (f"Tembok{int(u[0]) % 2}", lambda m: l_tembok(m, u[1]), .4, .6)
    if n == "Lampion": return (n, l_lampion, .2, 1.5)
    if n.startswith("Umbul_"): return (n, lambda m: l_umbul(m, 14, n[6:]), 1.2, .9)
    if n == "PanjiPanjang": return (n, l_panji, 1.2, .9)
    if n.startswith("Tenda_"): c, w = n[6:].rsplit("_", 1); return ("Tenda_" + c, lambda m: l_tenda(m, int(w) * .62, c), .5, .5)
    if n.startswith("Tepi_"): return (n, lambda m: l_tepi(m, -1 if "-" in n else 1), 0, 0)
    if n == "JembatanKecil": return (n, l_jembatan, 0, 0)
    if n == "Pagar_10.8": return (n, l_pagar, 0, 0)
    if n == "LampuBatu": return (n, l_lampu, 0, 0)
    if n.startswith("Fondasi_"): return (n, lambda m: l_fondasi(m, *u), 0, 0)
    if n == "GerbangBulan": return (n, l_gerbang, .9, .62)
    if n == "Cincin1": return (n, l_cincin, .5, 1.5)
    return None


pakai = {}
for g in G.values():
    for n, _ in g:
        if not n.endswith("_huruf"): pakai[n] = pakai.get(n, 0) + 1
KEL = {}      # keluarga -> daftar nama; ukuran yang mirip pakai satu modul yang ditarik dikit (maks 18%)
for n in sorted(pakai):
    a = aturan(n)
    if a and a[2]: KEL.setdefault(a[0], []).append(n)
KANON = {}
for f, L in KEL.items():
    L.sort(key=lambda n: tuple(ukuran(n))); grup = []
    for n in L:
        u = ukuran(n) if not papan(n) else [1.]
        for g in grup:
            v = ukuran(g[0]) if not papan(n) else [1.]
            if f.startswith("Tembok") or all(max(p, q) / min(p, q) < 1.19 for p, q in zip(u, v)): g.append(n); break
        else: grup.append([n])
    for g in grup: c = g[len(g) // 2]; [KANON.__setitem__(n, c) for n in g]
MOD = sorted(set(KANON.values())); log("modul dipanggang", len(MOD), "dari", len(KANON)); print("   ", MOD)


def skala(n):
    c = KANON[n]; u, v = ukuran(n), ukuran(c)
    if n.startswith("Isi_"): return (u[0] / v[0], 1, u[1] / v[1])
    if n.startswith("Tiang_"): return (1, 1, u[0] / v[0])
    if n.startswith("Balok_"): return (u[0] / v[0], 1, 1)
    if n.startswith("Papan_") and not papan(n): return (u[0] / v[0], 1, u[1] / v[1])
    if n.startswith("Dougong_"): return (u[0] / v[0],) * 3
    if n.startswith("Tenda_"): return (int(n.rsplit("_", 1)[1]) / int(c.rsplit("_", 1)[1]), 1, 1)
    return (1, 1, 1)


LITE[0] = True; LOW = {}
def low(n):
    n = KANON.get(n, n)
    if n not in LOW:
        a = aturan(n); m = LM()
        if a: a[1](m)
        else:
            fn, ar, kw = FN[n]; fn(m, *ar, **kw); m.row = kw.get("row", 1.5)
            if n.startswith("Lapak"):      # kain di desain udah punya muka depan + belakang: sisain satu, sisi belakangnya dibikin rakit()
                ada, sisa = set(), []
                for i, (f, k) in enumerate(zip(m.f, m.m)):
                    q = frozenset(f)
                    if not m.mats[k].startswith("cl_"): sisa.append(i)
                    elif q not in ada: ada.add(q); sisa.append(i)
                m.f, m.m = [m.f[i] for i in sisa], [m.m[i] for i in sisa]; m.dbl = [i for i, k in enumerate(m.m) if m.mats[k].startswith("cl_")]
        LOW[n] = m
    return LOW[n]
for n in pakai: low(n)

# ------------------------------------------------ 3. atlas: susun modul berjejer, bongkar UV, panggang
SW = ["red", "teal", "ivory", "gold", "wood", "wood_l", "carve", "stone", "stone_d", "plaster", "ridge", "jade", "cl_red", "cl_blue", "cl_iv", "cl_gr", "goods", "glow", "paper", "leaf_b"]
LITE[0] = False; q = MB(); kit.bi(q, 19.6, 16.4, tekstur.GT, 320, None, True, .5, .47, 3); q.obj("Cincin1_halus"); LITE[0] = True      # segi 80 punya desain bikin garis-garis di terowongan pas dipanggang
V, F, W8, TAG = [], [], [], []; asal = {}; tinggi = []; X = 0.; col = bpy.context.scene.collection
gelap = mat("gelap", (.022, .020, .018), None, .9, ao=0)
def obj(nm, me, M=None): o = bpy.data.objects.new(nm, me); col.objects.link(o); o.matrix_world = M or Matrix(); return o
def tambah(n, vs, fs, bobot, kelas, lebar=()):
    global X
    xs = [p[0] for p in vs] + list(lebar); X -= min(xs); M = Matrix.Translation((X, 0, 0)); o = len(V); V.extend(tuple(M @ Vector(p)) for p in vs); asal[n] = len(F)
    for f in fs: F.append(tuple(i + o for i in f)); W8.append(bobot); TAG.append(kelas)
    X += max(xs) + 9; return M
for n in MOD:
    m = LOW[n]; a = aturan(n); at = m.mats.index(B); fs = [f for f, k in zip(m.f, m.m) if k == at]; M = tambah(n, m.v, fs, a[3], 1 if a[2] > 1 else 0, [f(v.co.x for v in MESH[n].vertices) for f in (min, max)])      # model detailnya bisa lebih lebar dari potongan ringan (cincin, gerbang)
    tinggi.append(obj("H_" + n, MESH[n if n != "Cincin1" else "Cincin1_halus"], M))
    if papan(n): s, h_ = [x[1] for x in NAMA if x[0] == n][0], [x[1] for x in NAMA if x[0] == n + "_huruf"][0]; tinggi.append(obj("H_huruf", MESH[n + "_huruf"], M @ s.inverted() @ h_))
    bk = MB(); vv = [Vector(p) for p in m.v]      # alas gelap di belakang tiap muka, biar sela nggak bolong
    for f in fs:
        p = [vv[i] for i in f]; nr = (p[1] - p[0]).cross(p[2] - p[0]).normalized(); k = len(p); d_ = [(p[(i + 1) % k] - p[i]) for i in range(k)]; dl = [nr.cross(x.normalized()) for x in d_]; q = []      # arah ke dalam tiap sisi
        for i in range(k): a_, b_ = dl[i - 1], dl[i]; q.append(p[i] + (a_ + b_) * (.14 / max(.3, 1 + a_.dot(b_))))      # diciutin .14, kalau pas ujungnya nongol jadi garis hitam di tepi
        if sum(((q[i] - q[0]).cross(q[i + 1] - q[0])).dot(nr) for i in range(1, k - 1)) > .02 and all((q[(i + 1) % k] - q[i]).dot(d_[i]) > 0 for i in range(k)): bk.add([tuple(x - nr * (.45 if a[2] < 1 else 1.)) for x in q], [tuple(range(k))], "teal" if n.startswith("Dougong") else "gelap")
    bk.obj("Alas_" + n); tinggi.append(obj("H_alas", MESH["Alas_" + n], M))
for n in SW: M = tambah("sw_" + n, [(0, 0, 0), (4, 0, 0), (4, 0, 4), (0, 0, 4)], [(0, 1, 2, 3)], .8, 0); q = MB(); q.add([(-1, .02, -1), (5, .02, -1), (5, .02, 5), (-1, .02, 5)], [(0, 1, 2, 3)], n); q.obj("S_" + n); tinggi.append(obj("H_sw", MESH["S_" + n], M))
def buang_kembar(me):      # kain di desain punya dua muka nempel persis; kalau dibiarin, bayangan AO-nya belang
    import bmesh; b = bmesh.new(); b.from_mesh(me); ada, bu = set(), []
    for f in b.faces: k = frozenset(v.index for v in f.verts); (bu.append(f) if k in ada else ada.add(k))
    bmesh.ops.delete(b, geom=bu, context="FACES"); b.to_mesh(me); b.free()
# satu objek gabungan: Blender manggang tiap objek sebagai render sendiri, 200 objek = setengah jam
satu = obj("TINGGI", bpy.data.meshes.new("TINGGI")); [o.select_set(o in tinggi or o == satu) for o in col.objects]; bpy.context.view_layer.objects.active = satu; bpy.ops.object.join(); tinggi = [satu]; buang_kembar(satu.data); log("model detail digabung", f"{len(satu.data.polygons):,} muka", len(satu.data.materials), "bahan")
me = bpy.data.meshes.new("LOWBAKE"); me.from_pydata(V, [], F); me.uv_layers.new(name="UVMap"); me.update(); lo = obj("LOWBAKE", me)
if RAKIT: uv = np.load(OUT + "/uv.npy"); assert len(uv) == len(me.loops), "modul berubah, panggang ulang"
else:
    bpy.context.view_layer.objects.active = lo; [o.select_set(False) for o in col.objects]; lo.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); w = np.concatenate([np.full(len(f), k) for f, k in zip(F, W8)])[:, None]; uv *= w; me.uv_layers[0].data.foreach_set("uv", uv.ravel())
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="ADD", margin=8 / RES); bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    np.save(OUT + "/uv.npy", uv)
def luasuv(p): q = uv[list(p.loop_indices)]; return abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1))) / 2
pj = lambda n: next(me.polygons[i] for i in [asal[n]]); s = pj("sw_red"); log("atlas isi", f"{sum(luasuv(p) for p in me.polygons) * 100:.0f}%", "rapat", f"{math.sqrt(luasuv(s)) * RES / 4 / .8:.0f} px/stud")
UVF = {}      # nama -> uv tiap muka yang dipanggang
for n, a in asal.items(): UVF[n] = [uv[list(me.polygons[a + k].loop_indices)] for k in range(sum(1 for q in (LOW[n].m if n in LOW else [0]) if n not in LOW or q == LOW[n].mats.index(B)))]

KOT = {n: (UVF["sw_" + n][0].min(0), UVF["sw_" + n][0].max(0)) for n in SW}
def panggang():
    global im, al
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; cy = sc.cycles; pr = bpy.context.preferences.addons["cycles"].preferences
    for d in ("OPTIX", "CUDA"):
        try: pr.compute_device_type = d; pr.get_devices(); [setattr(x, "use", x.type == d) for x in pr.devices]; cy.device = "GPU"; break
        except Exception as e: print(d, e)
    bm = bpy.data.materials.new("BAKE"); bm.use_nodes = True; im = bm.node_tree.nodes.new("ShaderNodeTexImage"); bm.node_tree.nodes.active = im; lo.data.materials.append(bm)
    def mode(k):
        for m in {m for o in tinggi for m in o.data.materials if m}:
            nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); e = nt.nodes.get("E_") or nt.nodes.new("ShaderNodeEmission"); e.name = "E_"
            for l in list(e.inputs[0].links): nt.links.remove(l)
            if k == "normal": nt.links.new(p.outputs[0], out.inputs[0]); continue
            if k == "posisi": q = nt.nodes.get("G_") or nt.nodes.new("ShaderNodeNewGeometry"); q.name = "G_"; nt.links.new(q.outputs["Position"], e.inputs[0])
            elif k == "nyala": v = p.inputs["Emission Strength"].default_value / 5; e.inputs[0].default_value = (v, v, v, 1)
            else:
                q = p.inputs[{"warna": "Base Color", "kasar": "Roughness", "logam": "Metallic"}[k]]
                if q.links: nt.links.new(q.links[0].from_socket, e.inputs[0])
                else: v = q.default_value; e.inputs[0].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
            nt.links.new(e.outputs[0], out.inputs[0])
    for m_ in bpy.data.materials:      # bayangan AO buat tekstur dipersempit: modulnya kecil, jarak 2,5 stud bikin semuanya gelap
        for q in m_.node_tree.nodes if m_.node_tree else (): (setattr(q.inputs["Distance"], "default_value", 1.1) if q.type == "AMBIENT_OCCLUSION" else 0)
    kelas = np.array(TAG); PX = {}; BS = RES * 2      # dipanggang 2x lipat terus diperkecil, biar garis kisi nggak bergerigi
    geo = bm.node_tree.nodes.new("ShaderNodeNewGeometry"); em = bm.node_tree.nodes.new("ShaderNodeEmission"); bo = next(n for n in bm.node_tree.nodes if n.type == "OUTPUT_MATERIAL"); bm.node_tree.links.new(em.outputs[0], bo.inputs[0])
    def bagian(c):
        sub = bpy.data.meshes.new("x"); idx = np.where(kelas == c)[0] if c is not None else range(len(F)); sub.from_pydata(V, [], [F[i] for i in idx]); sub.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([uv[list(me.polygons[i].loop_indices)] for i in idx]).ravel()); sub.materials.append(bm); sub.polygons.foreach_set("use_smooth", [True] * len(sub.polygons)); sub.set_sharp_from_angle(angle=math.radians(40)); lo.data = sub
    def kanvas(k): im.image = bpy.data.images.new("atlas_" + k, BS, BS, float_buffer=True, alpha=True); im.image.generated_color = (0, 0, 0, 0); im.image.colorspace_settings.name = "Non-Color"
    def ambil(): a = np.empty(BS * BS * 4, np.float32); im.image.pixels.foreach_get(a); bpy.data.images.remove(im.image); return a.reshape(BS, BS, 4)
    def dari_detail(k, margin=0):      # margin wajib 0: dulu margin gelombang pertama tumpah ke petak gelombang kedua. Tepinya diisi isi_tepi()
        kanvas(k); cy.samples = 4 if k == "posisi" else 16
        for c in (0, 1):      # modul dalam (rak toko) butuh sinar panjang, jadi dipanggang terpisah
            bagian(c); [o.select_set(True) for o in tinggi]; lo.select_set(True); bpy.context.view_layer.objects.active = lo
            bpy.ops.object.bake(type="NORMAL" if k == "normal" else "EMIT", use_selected_to_active=True, cage_extrusion=(.3, 1.3)[c], max_ray_distance=(1.0, 2.6)[c], margin=margin, margin_type="EXTEND", use_clear=c == 0, normal_space="TANGENT")
        return ambil()
    def dari_ringan(k, sok):
        kanvas(k); bm.node_tree.links.new(geo.outputs[sok], em.inputs[0]); bagian(None); [o.select_set(o == lo) for o in col.objects]; bpy.context.view_layer.objects.active = lo; cy.samples = 1; bpy.ops.object.bake(type="EMIT", use_selected_to_active=False, margin=0, use_clear=True); return ambil()
    kecil = lambda a: a.reshape(RES, 2, RES, 2, -1).mean((1, 3)).squeeze()
    def kabur(a, r):      # blur kotak dua kali
        for ax in (0, 1, 0, 1): q = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax, dtype=np.float64); a = ((q[2 * r + 1:] - q[:-2 * r - 1]) if ax == 0 else (q[:, 2 * r + 1:] - q[:, :-2 * r - 1])).astype(np.float32) / (2 * r + 1)
        return a
    # kedalaman: seberapa jauh permukaan detail dari muka ringannya. Jadi tepi kisi di normal map + bayangan di sela-selanya
    mode("posisi"); Ph = dari_detail("posisi"); mode("warna"); Pl = dari_ringan("posisi_r", "Position"); Nl = dari_ringan("normal_r", "Normal"); Hg = ((Ph - Pl)[..., :3] * Nl[..., :3]).sum(-1); isi = (Pl[..., 3] > .5) & (Ph[..., 3] > .5) & (np.abs((Ph - Pl)[..., :3]).max(-1) < 3); Hg[~isi] = 0; dn = math.sqrt(luasuv(s) / .64) * BS / 4; del Ph, Pl, Nl
    wk = isi.astype(np.float32); r0 = max(1, round(dn * .04)); hs = kabur(Hg, r0) / np.maximum(kabur(wk, r0), 1e-3); r1 = round(dn * .22); hb = kabur(Hg, r1) / np.maximum(kabur(wk, r1), 1e-3); CELUK = np.clip((hb - hs) * 1.8, 0, .4) * isi
    GX, GY = np.zeros_like(hs), np.zeros_like(hs); GX[:, 1:-1] = (hs[:, 2:] - hs[:, :-2]) * .5 * dn * (isi[:, 2:] & isi[:, :-2]); GY[1:-1] = (hs[2:] - hs[:-2]) * .5 * dn * (isi[2:] & isi[:-2]); GX, GY = np.clip(GX, -1.1, 1.1) * isi, np.clip(GY, -1.1, 1.1) * isi; log("kedalaman", f"isi {isi.mean() * 100:.0f}%", f"{dn / 2:.0f} px/stud")
    def tambal(a, m):      # isi daerah kosong atlas pakai warna sekitarnya, biar tepi nggak menghitam pas tekstur diperkecil dari jauh
        if a.shape[0] <= 4: return np.where(m[..., None] > 0, a, a[m > 0].mean(0) if (m > 0).any() else 0)
        f = lambda x: x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2, -1).sum((1, 3)); w = f(m).squeeze(-1); b = tambal(f(a * m[..., None]) / np.maximum(w, 1e-6)[..., None], (w > 0).astype(np.float32)); return np.where(m[..., None] > 0, a, b.repeat(2, 0).repeat(2, 1))
    LAB = label_petak(); np.save(OUT + "/petak.npy", LAB); DARI = None
    for k in ("warna", "normal", "kasar", "logam", "nyala"):
        mode(k); a = dari_detail(k); al = a[..., 3] > .5 if k != "normal" else al; a = a[..., :3]
        if k == "normal":
            a = a * 2 - 1; a[a[..., 2] < 0] *= -1; z = np.maximum(a[..., 2:], .25); a = np.concatenate([a[..., :1] / z - GX[..., None], a[..., 1:2] / z - GY[..., None], np.ones_like(z)], -1); a[..., :2] *= np.minimum(1, 1.2 / np.maximum(np.linalg.norm(a[..., :2], axis=-1, keepdims=True), 1e-6)); a /= np.linalg.norm(a, axis=-1, keepdims=True); a[~al] = (0, 0, 1)      # miringnya mentok 50 derajat: lebih dari itu jadi piksel hitam putus-putus di tepi pipa
        if k == "warna": a = a * (1 - CELUK)[..., None]
        a = kecil(a * al[..., None]) / np.maximum(kecil(al.astype(np.float32)), 1e-6)[..., None]; ok = (kecil(al.astype(np.float32)) > 0) & (LAB >= 0); a[~ok] = 0
        DARI = isi_tepi(ok, LAB) if DARI is None else DARI; a = a.reshape(-1, 3)[np.maximum(DARI, 0)] * (DARI >= 0)[..., None]; ok = DARI >= 0
        PX[k] = (a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6) * .5 + .5) if k == "normal" else tambal(a, ok.astype(np.float32)); PX[k][~ok] = (.5, .5, 1) if k == "normal" else PX[k][~ok]; log("panggang", k, f"terisi {ok.mean() * 100:.0f}%")

    # ------------------------------------------------ 4. simpan tekstur
    srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055)
    def simpan(nm, a, alpha=None):
        a = a if a.ndim == 3 else np.repeat(a[..., None], 3, -1); H, W = a.shape[:2]; i = bpy.data.images.new(nm, W, H, alpha=alpha is not None); i.colorspace_settings.name = "Non-Color"; q = np.ones((H, W, 4), np.float32); q[..., :3] = np.clip(a, 0, 1)
        if alpha is not None: q[..., 3] = alpha
        i.pixels.foreach_set(q.ravel()); i.filepath_raw = f"{OUT}/{nm}.png"; i.file_format = "PNG"; i.save(); return i
    for k in ("warna", "normal", "kasar", "logam"): simpan(f"atlas_{k}", srgb(PX[k]) if k == "warna" else PX[k])
    simpan("atlas_nyala", PX["nyala"])
    h2 = lambda a: a.reshape(512, 2, 512, 2, *a.shape[2:]).mean((1, 3))
    for nm, (c, n, r) in {"genteng_biru": tekstur.genteng((.055, .165, .19), (.035, .105, .135)), "genteng_abu": tekstur.genteng((.10, .125, .145), (.065, .085, .10), seed=7), "lantai": tekstur.lantai((.50, .47, .41), (.38, .36, .33), 4, 8, .5), "lantai_tua": tekstur.lantai((.27, .29, .30), (.21, .23, .25), 6, 6, .5, seed=4, ukir=False)}.items():
        g = nm.startswith("genteng"); q = h2 if g else (lambda a: a); simpan(nm + "_warna", srgb(q(c))); simpan(nm + "_normal", q(n)); simpan(nm + "_kasar", q(r))
    c, al, n = tekstur.daun_ginkgo(); simpan("daun_ginkgo_warna", srgb(h2(c)), h2(al)); simpan("daun_ginkgo_normal", h2(n)); log("tekstur kesimpan")
def label_petak():
    """nomor petak tiap piksel atlas (-1 = kosong). Muka yang titik + UV-nya nyambung dihitung satu petak."""
    ind = list(range(len(F))); ada = {}
    def cari(i):
        while ind[i] != i: ind[i] = ind[ind[i]]; i = ind[i]
        return i
    fu = [uv[list(p.loop_indices)] for p in me.polygons]
    for i, f in enumerate(F):
        for v, q in zip(f, fu[i]): k = (v, round(q[0] * 8192), round(q[1] * 8192)); ind[cari(i)] = cari(ada.setdefault(k, i))
    L = np.full((RES, RES), -1, np.int32)
    for i, q in enumerate(fu):
        P = q * RES - .5; x0, y0 = np.maximum(np.floor(P.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int) + 1, RES); y, x = np.mgrid[y0:y1, x0:x1]; dl = np.zeros(x.shape, bool); dk = np.full(x.shape, 9e9)
        for a, b in zip(P, np.roll(P, -1, 0)):
            e = b - a; n2 = max(1e-9, float(e @ e)); t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / n2, 0, 1); dk = np.minimum(dk, (x - a[0] - t * e[0]) ** 2 + (y - a[1] - t * e[1]) ** 2)
            if a[1] != b[1]: dl ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0])
        L[y0:y1, x0:x1][dl | (dk < .72)] = cari(i)      # termasuk piksel yang cuma kesenggol tepinya: itu juga dibaca pas digambar
    return L


def isi_tepi(ok, L):
    """piksel yang sinar bake-nya meleset diisi dari petaknya SENDIRI, terus tiap petak dikasih pinggiran 4 px warnanya sendiri. Balikannya: ambil dari piksel mana."""
    L = L.copy(); bolong = (L >= 0) & ~ok; pinggir = np.zeros_like(ok)      # piksel paling pinggir nggak dipercaya: sinarnya nyerempet tepi modul, hasilnya putus-putus gelap terang
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): pinggir |= np.roll(L, (a, b), (0, 1)) != L
    dalam = ok & ~pinggir; ada = np.zeros(L.max() + 2, bool); ada[L[dalam]] = True; ok = np.where(ada[L], dalam, ok); D = np.where(ok, np.arange(RES * RES).reshape(RES, RES), -1)      # petak setipis 2 piksel nggak punya bagian dalam, jadi tetap apa adanya
    print(f"    piksel petak yang bake-nya meleset: {bolong.sum():,} ({bolong.sum() / (L >= 0).sum() * 100:.2f}%), diisi dari petaknya sendiri"); bolong = (L >= 0) & ~ok; arah = ((0, 1), (0, -1), (1, 0), (-1, 0)); ys, xs = np.nonzero(bolong)
    while len(ys):
        n = np.full(len(ys), -1)
        for a, b in arah: y, x = np.clip(ys + a, 0, RES - 1), np.clip(xs + b, 0, RES - 1); n = np.where((n < 0) & (L[y, x] == L[ys, xs]), D[y, x], n)
        if (n < 0).all(): print("    petak kosong total:", len({int(q) for q in L[ys, xs]}), "petak,", len(ys), "piksel"); break
        D[ys, xs] = n; ys, xs = ys[n < 0], xs[n < 0]
    for _ in range(5):
        n = np.full_like(D, -1)
        for a, b in arah: q = np.roll(D, (-a, -b), (0, 1)); n = np.where((n < 0) & (L < 0), q, n)
        D = np.where((D < 0) & (n >= 0), n, D)
    return D


def tekstur_ulang():      # dihitung 2x lipat terus diperkecil
    srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055); kecil = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, *a.shape[2:]).mean((1, 3))
    def simpan(nm, a, al=None): a = a if a.ndim == 3 else np.repeat(a[..., None], 3, -1); H, W = a.shape[:2]; i = bpy.data.images.new(nm, W, H, alpha=al is not None); i.colorspace_settings.name = "Non-Color"; q = np.ones((H, W, 4), np.float32); q[..., :3] = np.clip(a, 0, 1); q[..., 3] = 1 if al is None else al; i.pixels.foreach_set(q.ravel()); i.filepath_raw = f"{OUT}/{nm}.png"; i.file_format = "PNG"; i.save(); bpy.data.images.remove(i)
    ada = lambda nm: os.path.exists(f"{OUT}/{nm}.png") and "tekstur" not in A
    for nm in ("batu", "giok", "medali", "kipas", "kulit", "tangga", "plaza", "pusar"):      # kulit 512, sisanya 1024
        if ada(nm + "_kasar"): continue
        for k, a in zip(("warna", "normal", "kasar", "logam"), getattr(tekstur, nm)()): a = kecil(a); simpan(f"{nm}_{k}", srgb(a) if k == "warna" else a)
        log("tekstur", nm)
    if not ada("jeram_warna"): c, al = tekstur.jeram(); simpan("jeram_warna", srgb(kecil(c)), kecil(al)); log("tekstur jeram")
    if not ada("daun_hijau_warna"): c, al = tekstur.daun_hijau(); simpan("daun_hijau_warna", srgb(kecil(c)), kecil(al)); log("tekstur daun_hijau")
if not RAKIT: panggang()
tekstur_ulang()

# ------------------------------------------------ 5. rakit
SET = {"tile": "genteng_biru", "tile_s": "genteng_abu", "pave": "lantai", "pave_d": "lantai_tua", "water": "air", "batu": "batu", "giok": "giok", "giok_": "giok", "tirai": "tirai", "medali": "medali", "kipas": "kipas", "kulit": "kulit", "tangga": "tangga", "jeram": "jeram", "plaza": "plaza", "pusar": "pusar", "cahaya": "cahaya"}
UVS = {"batu", "giok_", "medali", "kipas", "kulit", "tangga", "jeram", "plaza", "pusar"}      # bahan yang UV-nya udah ditulis pembuat modulnya
for o in list(col.objects): bpy.data.objects.remove(o)
def bahan(nm):
    m = bpy.data.materials.new("G_" + nm); m.use_nodes = True; nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); N = nt.nodes.new
    if nm == "air": p.inputs["Base Color"].default_value = (.04, .19, .19, 1); p.inputs["Roughness"].default_value = .07; return m
    if nm == "tirai": p.inputs["Base Color"].default_value = (.55, .82, .80, 1); p.inputs["Roughness"].default_value = .12; p.inputs["Alpha"].default_value = .45; return m      # air jatuh, tembus pandang
    if nm == "cahaya": p.inputs["Base Color"].default_value = (.30, .92, .76, 1); p.inputs["Emission Color"].default_value = (.24, .95, .74, 1); p.inputs["Emission Strength"].default_value = 1.7; return m      # garis formasi: di Studio jadi Neon
    def tx(k, data=True): t = N("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{OUT}/{nm}_{k}.png", check_existing=True); t.image.colorspace_settings.name = "Non-Color" if data else "sRGB"; return t
    if nm == "jeram": c = tx("warna", False); nt.links.new(c.outputs[0], p.inputs["Base Color"]); nt.links.new(c.outputs[1], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = .18; return m      # air jatuh bergaris, tembus pandang
    c = tx("warna", False); nt.links.new(c.outputs[0], p.inputs["Base Color"]); nm_ = N("ShaderNodeNormalMap"); (nt.links.new(tx("normal").outputs[0], nm_.inputs[1]), nt.links.new(nm_.outputs[0], p.inputs["Normal"])) if nm != "daun_hijau" else None
    if not nm.startswith("daun"): nt.links.new(tx("kasar").outputs[0], p.inputs["Roughness"])
    if nm in ("atlas", "medali", "plaza", "pusar"): nt.links.new(tx("logam").outputs[0], p.inputs["Metallic"])
    if nm == "atlas":
        nt.links.new(c.outputs[0], p.inputs["Emission Color"]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.name = "NYALA"; mu.inputs[1].default_value = 5.; nt.links.new(tx("nyala").outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], p.inputs["Emission Strength"])
    if nm.startswith("daun"):
        d, t, x, tr, y, out = N("ShaderNodeBsdfDiffuse"), N("ShaderNodeBsdfTranslucent"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); x.inputs[0].default_value = .38
        for q in (d, t): nt.links.new(c.outputs[0], q.inputs[0])
        nt.links.new(d.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(c.outputs[1], y.inputs[0]); nt.links.new(tr.outputs[0], y.inputs[1]); nt.links.new(x.outputs[0], y.inputs[2]); nt.links.new(y.outputs[0], out.inputs[0])
    else: x, tr, gb, out = N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeNewGeometry"), next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(gb.outputs["Backfacing"], x.inputs[0]); nt.links.new(p.outputs[0], x.inputs[1]); nt.links.new(tr.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0])      # Roblox nggak ngegambar muka belakang; di sini dibikin tembus juga biar muka kebalik ketahuan
    return m
TERBALIK = {}; TIMBUN = {}; acak_ = random.Random(9)
def periksa(g, S):
    """Roblox nggak ngegambar sisi belakang muka. Dua hal yang dicari:
    kebalik  = dilihat dari luar (setinggi pemain sampai dari udara), yang kena duluan sisi belakangnya -> dilaporin
    ketimbun = semua sinar dari sisi depan kena sisi belakang muka lain, artinya mukanya ada di dalam benda padat -> dibuang"""
    vs, fs, dr, tm = [], [], [], []
    for t in S.values(): o = len(vs); vs += t[0]; fs += [tuple(i + o for i in f) for f in t[1]]; dr += t[3]
    bv = BVHTree.FromPolygons(vs, fs); buang = []
    for no, (f, d) in enumerate(zip(fs, dr)):
        buang.append(False)
        if d is None: continue
        p = [vs[i] for i in f]; n = Vector()
        for i in range(1, len(p) - 1): n += (p[i] - p[0]).cross(p[i + 1] - p[0])
        L = n.length / 2
        if L < 1e-7: buang[-1] = True; continue
        n.normalize(); c = sum(p, Vector()) / len(p); u = n.orthogonal().normalized(); w = n.cross(u); dpn = True
        # titik tes sesuai luas muka: satu saja lihat dunia luar, mukanya dipertahankan
        titik = [c] + [c.lerp(v, .93) for v in p]
        for _ in range(min(90, int(L * 4))): i = acak_.randrange(1, len(p) - 1); a, b = acak_.random(), acak_.random(); a, b = (a, b) if a + b < 1 else (1 - a, 1 - b); titik.append(p[0] + (p[i] - p[0]) * a + (p[i + 1] - p[0]) * b)
        for q in titik:
            for k in range(5):
                a = k * 2.4 + .3; r = math.sqrt((k + .5) / 5.5); dd = (u * math.cos(a) + w * math.sin(a)) * r + n * math.sqrt(1 - r * r); h = bv.ray_cast(q + dd * .004, dd)
                if h[0] is None or h[2] == no or h[1].dot(dd) <= 0: dpn = False; break      # kena dirinya sendiri = mukanya melengkung, bukan ketimbun
            if not dpn: break
        bk = 0
        for k in range(6):
            a = k * 2.4; r = math.sqrt((k + .5) / 6); dd = (u * math.cos(a) + w * math.sin(a)) * r - n * math.sqrt(1 - r * r); h = bv.ray_cast(c + dd * .02, dd)
            if h[0] is None: bk += dd.z > -.05 or c.z > 2.5
            elif h[3] > .4: bk += h[1].dot(dd) < 0
        if dpn and bk == 0: buang[-1] = True
    lo_, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]; rn = random.Random(3); C = Vector([(a + b) / 2 for a, b in zip(lo_, hi)])
    for k in range(30000):
        t = Vector([rn.uniform(a, b) for a, b in zip(lo_, hi)]); a = rn.uniform(0, TAU); z = lo_[2] + rn.uniform(2, 7) if k % 2 else hi[2] + rn.uniform(-.3, .6) * (hi[2] - lo_[2]); m = rn.uniform(1.05, 2.2)
        o_ = Vector((C.x + math.cos(a) * m * (hi[0] - lo_[0] + 6) * .71, C.y + math.sin(a) * m * (hi[1] - lo_[1] + 6) * .71, max(z, lo_[2] + 2))); dd = (t - o_).normalized(); h = bv.ray_cast(o_, dd)
        if h[0] is not None and h[1].dot(dd) > 1e-3 and dr[h[2]]: d = dr[h[2]]; t = TERBALIK.setdefault((d[0], d[1]), [0, set(), set(), None]); t[0] += 1; t[1].add(h[2]); t[2].add(g); t[3] = t[3] or (g, tuple(round(x, 1) for x in h[0]), "arah", tuple(round(x, 1) for x in dd))
    o = 0
    for t in S.values():
        k = len(t[1]); sisa = [i for i in range(k) if not buang[o + i]]; o += k; TIMBUN[g] = TIMBUN.get(g, 0) + sum(len(t[1][i]) - 2 for i in range(k) if buang[o - k + i]); q, us = 0, []
        for i, f in enumerate(t[1]): us += t[2][q:q + len(f)] if not buang[o - k + i] else []; q += len(f)
        t[1][:] = [t[1][i] for i in sisa]; t[3][:] = [t[3][i] for i in sisa]; t[2][:] = us
BH = {}; HASIL = {}
HALUS = ("Naga", "Cincin_Bordes", "Rumah_Air", "Tangga", "Tembok_Teras", "Pancuran", "Plaza")      # emasnya jangan belang: tiap muka ambil bagian tengah contoh warna
KET = [Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)) for a, z in ((i * 2.399963, (i + .5) / 14) for i in range(14))]


def rakit(g, rec):
    if CUMA and not g.startswith(CUMA): HASIL[g] = []; return
    S = {}; acak = random.Random(5)
    def tulis(st, vs, fs, uvs, dr): t = S.setdefault(st, ([], [], [], [])); t[3].append(dr); o = len(t[0]); t[0].extend(vs); [t[1].append(tuple(i + o for i in f)) for f in fs]; t[2].extend(uvs)
    sw = []
    for n, M in rec:
        if n.endswith("_huruf"): continue
        m = low(n); c = KANON.get(n, n); k = T(0, 0, 0, 0, skala(n)) if n in KANON else Matrix(); L = [M @ k]
        if n == "Cincin1": L = [M @ RY(-45 * (i + i % 2)) @ T(0, 0, 0, 0, (1, s, -1 if i % 2 else 1)) for i in range(8) for s in (1, -1)]
        if n == "GerbangBulan": L = [M @ T(0, 0, 0, 0, (a, b, 1)) for a in (1, -1) for b in (1, -1)]
        if n.startswith("Tembok_2"): L = [M @ T(0, 0, 0, 0, (-1, 1, 1))]
        for Q in L:
            fl = Q.determinant() < 0; vs = [Q @ Vector(v) for v in m.v]; ib = 0; dbl = set(getattr(m, "dbl", ())); VN = {}
            for fi in dbl:      # arah rata-rata di tiap titik kain: sisi belakang digeser bareng, jadi lipatannya nggak retak
                f = m.f[fi]
                for k in range(1, len(f) - 1): nn = (vs[f[k]] - vs[f[0]]).cross(vs[f[k + 1]] - vs[f[0]]); [VN.__setitem__(i, VN.get(i, Vector()) + nn) for i in (f[0], f[k], f[k + 1])]
            for fi, (f, mi) in enumerate(zip(m.f, m.m)):
              ut = UVF[c][ib] if m.mats[mi] == B else None; ib += ut is not None
              for iz in ([(0, k, k + 1) for k in range(1, len(f) - 1)] if fi in dbl else [range(len(f))]):      # kain dua sisi dipotong segitiga dulu, kalau nggak depan dan belakangnya saling nembus
                mt = m.mats[mi]; p = [vs[f[i]] for i in iz]
                if mt == B: u = [tuple(ut[i]) for i in iz]; st = "atlas"
                elif mt in SET:
                    st = SET[mt]; nr = (p[1] - p[0]).cross(p[2] - p[0]); ax = max(range(3), key=lambda i: abs(nr[i]))
                    if mt.startswith("tile"): u = [(m.uv[i][0] / (8 * m.row), m.uv[i][1] / 8.4) for i in (f[q] for q in iz)] if f[0] in m.uv else [(a.x / 12, a.z / 8.4) for a in p]
                    elif mt in UVS: u = [m.uv[f[q]] for q in iz]
                    elif mt == "giok":      # keliling cincin = 6 ulangan, tebalnya pas satu gambar. Dihitung dari letak asli, jadi nggak kecermin
                        an = [math.atan2(a.z, a.x) for a in p]; an = [a + TAU * round((an[0] - a) / TAU) for a in an]; u = [(a / TAU * 6, q.y / tekstur.GT + .5) for a, q in zip(an, p)]
                    else: per = 20.8 if mt == "pave" else 19.2; u = [((a.y, a.z), (a.x, a.z), (a.x, a.y))[ax] for a in p]; u = [(a / per, b / per) for a, b in u]
                else: st = None
                if fl: p = p[::-1]; u = u[::-1] if st else None
                db = fi in dbl; dr = None if db else (c, mt); ix = [f[i] for i in iz][::-1 if fl else 1]; p2 = [a - VN[i].normalized() * (-.015 if fl else .015) for a, i in zip(p[::-1], ix[::-1])] if db else 0      # sisi belakang kain digeser tipis: kalau nempel persis, dibuang pas titiknya digabung
                if st: tulis(st, p, [tuple(range(len(p)))], u, dr); (tulis(st, p2, [tuple(range(len(p)))], u[::-1], None) if db else 0)
                else: sw.append((p, mt, dr)); (sw.append((p2, mt, None)) if db else 0)
    # muka polos: ambil potongan swatch sesuai ukuran, digelapin kalau kejepit
    av = [q for t in S.values() for q in t[0]]; af = []; o = 0
    for t in S.values(): af += [tuple(i + o for i in f) for f in t[1]]; o += len(t[0])
    for p, _, _ in sw: af.append(tuple(range(len(av), len(av) + len(p)))); av += p
    bv = BVHTree.FromPolygons(av, af) if av else None
    for p, mt, dr in sw:
        nr = (p[1] - p[0]).cross(p[2] - p[0]); 
        if nr.length < 1e-9: nr = (p[2] - p[1]).cross(p[-1] - p[1])
        if nr.length < 1e-9: continue
        nr.normalize(); c = sum(p, Vector()) / len(p); e = (p[1] - p[0]); q = max(range(len(p)), key=lambda i: (p[(i + 1) % len(p)] - p[i]).length); e = (p[(q + 1) % len(p)] - p[q]).normalized(); b = nr.cross(e); P = [((a - c).dot(e), (a - c).dot(b)) for a in p]
        a0, b0 = KOT[mt if mt in KOT else "wood"]; sz = b0 - a0; hx = max(abs(x) for x, _ in P) or .01; hy = max(abs(y) for _, y in P) or .01; k = min(1, 1.9 / hx); k2 = min(1, 1.9 / hy); sx, sy = (2 - hx * k) * .95, (2 - hy * k2) * .95; ox, oy = acak.uniform(-sx, sx), acak.uniform(-sy, sy); ox, oy = (ox * .15, oy * .15) if g.startswith(HALUS) else (ox, oy)
        tulis("atlas", p, [tuple(range(len(p)))], [(a0[0] + sz[0] * ((x * k + ox) / 4 + .5), a0[1] + sz[1] * ((y * k2 + oy) / 4 + .5)) for x, y in P], dr)
    periksa(g, S); parts = []
    for st, (vs, fs, us, _) in S.items():
        me = bpy.data.meshes.new(f"{g}__{st}"); me.from_pydata(vs, [], fs); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(us, np.float32).ravel()); me.materials.append(BH.setdefault(st, None) or BH.__setitem__(st, bahan(st)) or BH[st])
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0008); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(85 if st == "kulit" else 40)); me.update(); parts.append((me.name, tris(me)))
    HASIL[g] = parts


for g, rec in G.items(): rakit(g, rec)


def pohon(nm="Pot_Ginkgo", s=.74):
    """batang dari desain + kartu daun kipas. Normal kartu dibikin bulat biar rimbunnya halus."""
    m = pelataran.Kayu(); m.row = 1.5; tips = tree(m, 1, 30, 11, .03); LOW["_batang"] = m; pot = LM(); l_pot(pot); LOW["_pot"] = pot
    rakit(nm, [("_pot", Matrix()), ("_batang", T(0, 0, .9, 0, s))]); rnd = random.Random(8); vs, fs, us, no = [], [], [], []; mid = sum((Vector(t) for t in tips), Vector()) / len(tips)
    for i, t in enumerate(tips):
        r = 6.2 * (.72 + .4 * ((i * 37) % 10) / 10)
        for k in range(72):
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.25, 1))).normalized(); c = Vector(t) + Vector((d.x * r, d.y * r, d.z * r * .8)) * rnd.uniform(.55, 1.04); u = d.orthogonal().normalized(); u.rotate(Matrix.Rotation(rnd.uniform(0, TAU), 3, d)); w = d.cross(u); w = (w + d * rnd.uniform(-.75, .75)).normalized(); L = rnd.uniform(1.25, 1.85)
            o = len(vs); vs += [T(0, 0, .9, 0, s) @ (c + u * a * L + w * b * L) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; fs.append((o, o + 1, o + 2, o + 3)); us += [(0, 0), (1, 0), (1, 1), (0, 1)]; n = (d * .8 + (c - mid).normalized() * .55 + Vector((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), .25))).normalized(); no += [tuple(n)] * 4
    me = bpy.data.meshes.new(nm + "__daun_ginkgo"); me.from_pydata(vs, [], fs); me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(us, np.float32).ravel()); me.materials.append(bahan("daun_ginkgo")); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.normals_split_custom_set_from_vertices(no); me.update(); HASIL[nm].append((me.name, tris(me)))
pohon(); TEMPAT += [("Pot_Ginkgo", T(x, y, .3, x * 9 + y, sc_ / .74)) for x, y, sc_ in city.POHON]
pelataran.bikin(globals()); tangga.bikin(globals()); plaza.bikin(globals())

# ------------------------------------------------ 6. simpan + laporan
bpy.data.libraries.write(f"{OUT}/game.blend", {bpy.data.meshes[n] for p in HASIL.values() for n, _ in p}, fake_user=True, compress=True)
json.dump(dict(mesh={g: p for g, p in HASIL.items()}, tempat=[(g, [list(r) for r in M]) for g, M in TEMPAT]), open(f"{OUT}/pasang.json", "w"), indent=0)
jm = {}; [jm.__setitem__(g, jm.get(g, 0) + 1) for g, _ in TEMPAT]; tot = 0
for g, p in sorted(HASIL.items(), key=lambda x: -sum(t for _, t in x[1]) * jm.get(x[0], 0)): s = sum(t for _, t in p); tot += s * jm.get(g, 0); print(f"  {g:18} x{jm.get(g, 0):<3} {s:>7,} seg  total {s * jm.get(g, 0):>8,}  " + "  ".join(f"{n.split('__')[1]}:{t:,}" for n, t in p) + ("   LEWAT 20 RIBU" if any(t > 20000 for _, t in p) else ""))
bb = {}; [bb.__setitem__(re.split(r"[_.]?[-\d]", n)[0], bb.get(re.split(r"[_.]?[-\d]", n)[0], 0) + sum(len(f) - 2 for f in low(n).f) * jm.get(g, 0)) for g, r in G.items() for n, _ in r if not n.endswith("_huruf")]; print("beban per modul:", sorted(((v, k) for k, v in bb.items()), reverse=True)[:22]); print("ketimbun dibuang (segitiga):", {k: v for k, v in TIMBUN.items() if v}); print("SISI BELAKANG KELIHATAN DARI LUAR (kena sinar, jumlah muka, contoh titik):", "nggak ada" if not TERBALIK else ""); [print(f"   {n:20} {mt:8} {a:6} {len(k):5}  {sorted(q)[:4]} {ct}") for (n, mt), (a, k, q, ct) in sorted(TERBALIK.items(), key=lambda x: -x[1][0])[:40]]
print("TOTAL", f"{tot:,}", "| mesh unik", sum(len(p) for p in HASIL.values()), "| segitiga unik", f"{sum(t for p in HASIL.values() for _, t in p):,}"); log("selesai")
