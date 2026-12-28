"""Pembuat mesh + material buat desain Kota Lanyun (Blender 5.3, headless).
1 unit = 1 stud. Tiap modul = satu mesh yang dipakai berulang (instance), sama kayak cara Roblox gambar mesh."""
import bpy, math, random
from mathutils import Vector, Matrix, noise

TAU = math.tau
MESH = {}      # nama modul -> mesh
COUNT = {}     # nama modul -> jumlah dipasang
LITE = [False] # True = versi buat game: tanpa bevel, sisi lingkaran lebih sedikit. Detailnya pindah ke tekstur (game.py)


# ---------------------------------------------------------------- material
def _mix(nt, fac, a, b, mode="MIX"):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = mode
    for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if hasattr(v, "links") or isinstance(v, bpy.types.NodeSocket): nt.links.new(v, sock)
        else: sock.default_value = v if not isinstance(v, tuple) else (*v[:3], 1)
    return n.outputs[2]


def mat(name, c1, c2=None, rough=.7, metal=0., ns=.25, stretch=(1, 1, 1), bump=0., bs=1.5, ao=.55, emit=0., coat=0.,
        sss=0., brick=None, course=None, moss=None, streak=None, alpha=None, trans=0., bintik=0.):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links.new
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    m.diffuse_color = (*c1, 1)
    c2 = c2 or tuple(x * .72 for x in c1)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; L(geo.outputs["Position"], mp.inputs[0])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = ns; n1.inputs["Detail"].default_value = 4; L(mp.outputs[0], n1.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeMapRange"); r.inputs[1].default_value = .36; r.inputs[2].default_value = .64; L(n1.outputs[0], r.inputs[0])
    col = _mix(nt, r.outputs[0], c1, c2)
    hgt = None
    if brick:   # (lebar, tinggi, sumbu, tebal nat, gelap nat)
        bw, bh, axis, mort, dark = brick
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        if axis == "xy": L(sep.outputs[0], cmb.inputs[0]); L(sep.outputs[1], cmb.inputs[1])
        else:
            ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; L(sep.outputs[0], ad.inputs[0]); L(sep.outputs[1], ad.inputs[1])
            L(ad.outputs[0], cmb.inputs[0]); L(sep.outputs[2], cmb.inputs[1])
        b = nt.nodes.new("ShaderNodeTexBrick"); L(cmb.outputs[0], b.inputs["Vector"])
        b.inputs["Scale"].default_value = 1; b.inputs["Brick Width"].default_value = bw; b.inputs["Row Height"].default_value = bh
        b.inputs["Mortar Size"].default_value = mort; b.inputs["Mortar Smooth"].default_value = .6
        b.inputs["Color1"].default_value = (1, 1, 1, 1); b.inputs["Color2"].default_value = (.80, .79, .77, 1); b.inputs["Mortar"].default_value = (dark, dark, dark, 1)
        col = _mix(nt, 1., col, b.outputs["Color"], "MULTIPLY"); hgt = b.outputs["Fac"]
    if course:  # genteng: garis susun sepanjang lereng (pakai UV.v)
        uv = nt.nodes.new("ShaderNodeUVMap"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], sp.inputs[0])
        f = nt.nodes.new("ShaderNodeMath"); f.operation = "FRACT"
        ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 1 / course; L(sp.outputs[1], ml.inputs[0]); L(ml.outputs[0], f.inputs[0])
        cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs[1].default_value = 0; cr.inputs[2].default_value = .22; cr.inputs[3].default_value = .45; cr.inputs[4].default_value = 1; L(f.outputs[0], cr.inputs[0])
        g = nt.nodes.new("ShaderNodeCombineColor"); [L(cr.outputs[0], g.inputs[i]) for i in range(3)]
        col = _mix(nt, 1., col, g.outputs[0], "MULTIPLY")
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L(f.outputs[0], inv.inputs[1]); hgt = inv.outputs[0]
    if streak:  # garis air/lapuk vertikal
        ms = nt.nodes.new("ShaderNodeMapping"); ms.inputs["Scale"].default_value = (.35, .35, .02); L(geo.outputs["Position"], ms.inputs[0])
        ns2 = nt.nodes.new("ShaderNodeTexNoise"); ns2.inputs["Scale"].default_value = 1; ns2.inputs["Detail"].default_value = 5; L(ms.outputs[0], ns2.inputs["Vector"])
        rs = nt.nodes.new("ShaderNodeMapRange"); rs.inputs[1].default_value = .48; rs.inputs[2].default_value = .68; L(ns2.outputs[0], rs.inputs[0])
        col = _mix(nt, rs.outputs[0], col, streak)
    if moss:    # hijau di permukaan yang ngadep atas
        sn = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sn.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .12; L(geo.outputs["Position"], nz.inputs["Vector"])
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .9; L(nz.outputs[0], ad.inputs[0]); L(sn.outputs[2], ad.inputs[2])
        rm = nt.nodes.new("ShaderNodeMapRange"); rm.inputs[1].default_value = .78; rm.inputs[2].default_value = 1.02; L(ad.outputs[0], rm.inputs[0])
        col = _mix(nt, rm.outputs[0], col, moss)
    if bintik:  # bintik halus, biar batu polos nggak kebaca kayak plastik dari dekat
        nb_ = nt.nodes.new("ShaderNodeTexNoise"); nb_.inputs["Scale"].default_value = 3.2; nb_.inputs["Detail"].default_value = 4; L(geo.outputs["Position"], nb_.inputs["Vector"])
        rb = nt.nodes.new("ShaderNodeMapRange"); rb.inputs[1].default_value = .3; rb.inputs[2].default_value = .7; rb.inputs[3].default_value = 1 - bintik; rb.inputs[4].default_value = 1 + bintik * .6; L(nb_.outputs[0], rb.inputs[0])
        g = nt.nodes.new("ShaderNodeCombineColor"); [L(rb.outputs[0], g.inputs[i]) for i in range(3)]; col = _mix(nt, 1., col, g.outputs[0], "MULTIPLY")
    if ao:
        a = nt.nodes.new("ShaderNodeAmbientOcclusion"); a.samples = 4; a.inputs["Distance"].default_value = 2.5
        ra = nt.nodes.new("ShaderNodeMapRange"); ra.inputs[1].default_value = .25; ra.inputs[2].default_value = .95; ra.inputs[3].default_value = 1 - ao; L(a.outputs["AO"], ra.inputs[0])
        g = nt.nodes.new("ShaderNodeCombineColor"); [L(ra.outputs[0], g.inputs[i]) for i in range(3)]
        col = _mix(nt, 1., col, g.outputs[0], "MULTIPLY")
    L(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .18
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.6, 1., .7)
    if trans: p.inputs["Transmission Weight"].default_value = trans
    if emit: L(col, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    if bump or hgt:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump or .5; bp.inputs["Distance"].default_value = .25
        nb = nt.nodes.new("ShaderNodeTexNoise"); nb.inputs["Scale"].default_value = bs; nb.inputs["Detail"].default_value = 5; L(mp.outputs[0], nb.inputs["Vector"])
        h = nb.outputs[0]
        if hgt:
            mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; mm.inputs[1].default_value = -1.2 if brick else 1.4; L(hgt, mm.inputs[0]); L(h, mm.inputs[2]); h = mm.outputs[0]
        L(h, bp.inputs["Height"]); L(bp.outputs[0], p.inputs["Normal"])
    return m


def materials():
    # palet: 60% batu gading + plester, 25% genteng giok-biru, 10% pernis merah tua, 5% emas
    mat("stone", (.60, .56, .48), (.44, .42, .38), .82, bump=.25, bs=1.1, streak=(.34, .33, .30), bintik=.13)
    mat("stone_d", (.34, .35, .35), (.24, .25, .27), .85, bump=.35, bs=.9, streak=(.17, .19, .18), brick=(4.2, 2.1, "z", .06, .45), bintik=.13)
    mat("carve", (.68, .65, .57), (.55, .52, .46), .7, bump=.12, ao=.8, bintik=.13)
    mat("pave", (.50, .47, .41), (.38, .36, .33), .78, ns=.08, bump=.3, brick=(5.2, 2.6, "xy", .05, .42))
    mat("pave_d", (.27, .29, .30), (.21, .23, .25), .7, ns=.1, bump=.3, brick=(3.2, 3.2, "xy", .05, .45))
    mat("tile", (.055, .165, .19), (.035, .105, .135), .34, ns=.18, bump=.55, course=1.05, coat=.35, ao=.6)
    mat("tile_s", (.10, .125, .145), (.065, .085, .10), .48, ns=.18, bump=.55, course=1.05, coat=.15, ao=.6)
    mat("ridge", (.055, .14, .155), (.035, .09, .11), .55); mat("bronze", (.20, .135, .07), (.10, .12, .095), .42, metal=.85, ns=.35, ao=.7)
    mat("gold", (.80, .53, .20), (.62, .38, .13), .34, metal=.9, ns=.8, ao=.5)
    mat("red", (.30, .045, .028), (.22, .03, .02), .38, ns=.3, stretch=(1, 1, .15), coat=.25)
    mat("teal", (.045, .17, .185), (.03, .12, .14), .5, ns=.6)
    mat("ivory", (.72, .66, .54), (.62, .55, .44), .7, ns=.5)
    mat("wood", (.23, .115, .055), (.15, .07, .035), .6, ns=1.1, stretch=(1, 1, .12), bump=.2, bs=2)
    mat("wood_l", (.42, .245, .12), (.31, .17, .08), .62, ns=1.1, stretch=(.12, 1, 1), bump=.2, bs=2)
    mat("plaster", (.70, .64, .53), (.58, .52, .43), .88, ns=.16, bump=.12, streak=(.50, .45, .37), bintik=.05)
    mat("paper", (1., .62, .27), (.95, .50, .18), .9, ns=.35, ao=.45, emit=1.5)
    mat("glow", (1., .55, .20), (1., .45, .14), .8, ns=.8, ao=0, emit=5.)
    mat("jade", (.40, .62, .50), (.66, .76, .66), .22, ns=.055, bump=.04, coat=.5, sss=.25, ao=.8, streak=(.27, .50, .41))
    mat("jade_g", (.35, .95, .80), (.25, .80, .70), .5, ao=0, emit=1.6)
    mat("cl_red", (.42, .06, .045), (.30, .04, .03), .85, ns=.5); mat("cl_blue", (.05, .12, .20), (.035, .08, .15), .85, ns=.5)
    mat("cl_iv", (.72, .64, .48), (.62, .54, .40), .85, ns=.5); mat("cl_gr", (.18, .27, .17), (.12, .20, .12), .85, ns=.5)
    mat("water", (.035, .16, .17), (.05, .22, .22), .07, ns=.12, bump=.18, bs=.55, ao=0, coat=.5)
    mat("rock", (.33, .305, .27), (.20, .20, .205), .9, ns=.035, stretch=(1, 1, .3), bump=.8, bs=.22, ao=.5, moss=(.11, .17, .06), streak=(.16, .165, .17))
    mat("grass", (.155, .185, .075), (.10, .125, .055), .95, ns=.06, bump=.5, bs=1.2)
    mat("bark", (.20, .15, .11), (.12, .09, .07), .92, ns=.8, stretch=(1, 1, .2), bump=.6, bs=2)
    mat("leaf_g", (.92, .56, .08), (.78, .36, .04), .7, ns=.13, ao=0); mat("leaf_p", (.085, .17, .095), (.05, .11, .07), .8, ns=.12, ao=0)
    mat("leaf_b", (.22, .30, .08), (.13, .21, .06), .75, ns=.2, ao=0); mat("lotus", (.75, .33, .38), (.8, .5, .52), .6, ns=1)
    mat("skin", (.62, .40, .28), None, .7); mat("hair", (.02, .02, .025), None, .5)
    mat("goods", (.55, .30, .10), (.35, .12, .06), .7, ns=1.3); mat("iron", (.10, .10, .11), None, .45, metal=.8)
    for nm in ("leaf_g", "leaf_p", "leaf_b"):   # difus + tembus cahaya, kalau nggak sisi belakang daun jadi hitam
        m = bpy.data.materials[nm]; nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); src = p.inputs["Base Color"].links[0].from_socket
        df, tr, mx = nt.nodes.new("ShaderNodeBsdfDiffuse"), nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .38
        nt.links.new(src, df.inputs[0]); nt.links.new(src, tr.inputs[0]); nt.links.new(df.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
    # air terjun: pita transparan bergaris. "naik" = air yang jatuh ke atas: pinggirnya lembut, ujung atasnya larut jadi awan
    m = mat("fall", (.75, .90, .92), (.55, .80, .84), .35, ns=.3, stretch=(1.2, 1.2, .05), ao=0, emit=.55)
    nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    geo = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.75, .75, .03)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Detail"].default_value = 5; r = nt.nodes.new("ShaderNodeMapRange")
    r.inputs[1].default_value = .36; r.inputs[2].default_value = .62; r.inputs[3].default_value = .12; r.inputs[4].default_value = .92
    nt.links.new(geo.outputs["Position"], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs["Vector"]); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Alpha"])
    m2 = m.copy(); m2.name = "naik"; nt = m2.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); al = p.inputs["Alpha"].links[0].from_socket
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; iv = nt.nodes.new("ShaderNodeMapRange"); iv.inputs[1].default_value = .95; iv.inputs[2].default_value = .15; nt.links.new(lw.outputs["Facing"], iv.inputs[0])
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); g2 = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(g2.outputs["Position"], sp.inputs[0]); zf = nt.nodes.new("ShaderNodeMapRange"); zf.inputs[1].default_value = 350; zf.inputs[2].default_value = 190; nt.links.new(sp.outputs[2], zf.inputs[0])
    a, b = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath"); a.operation = b.operation = "MULTIPLY"; nt.links.new(al, a.inputs[0]); nt.links.new(iv.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], b.inputs[0]); nt.links.new(zf.outputs[0], b.inputs[1]); nt.links.new(b.outputs[0], p.inputs["Alpha"]); p.inputs["Emission Strength"].default_value = .8


# ---------------------------------------------------------------- pembuat mesh
class MB:
    def __init__(s): s.v, s.f, s.m, s.uv, s.mats = [], [], [], {}, []

    def _mi(s, name):
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)

    def add(s, vs, fs, mt, M=None, uvs=None):
        o = len(s.v); s.v += [tuple(M @ Vector(v)) for v in vs] if M else [tuple(v) for v in vs]
        k = s._mi(mt)
        for f in fs: s.f.append(tuple(i + o for i in f)); s.m.append(k)
        if uvs:
            for i, u in enumerate(uvs): s.uv[o + i] = u

    def box(s, x, y, z, sx, sy, sz, mt, bev=0., M=None, top=None):
        """x,y = tengah; z = ALAS. top=(fx,fy) ngecilin sisi atas."""
        a, b = sx / 2, sy / 2; fx, fy = top or (1, 1)
        if not bev or LITE[0]:
            v = [(x + i * a * (fx if k else 1), y + j * b * (fy if k else 1), z + k * sz) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            return s.add(v, f, mt, M)
        c = min(bev, a * .49, b * .49, sz * .49); v = []; f = []
        rings = [(a - c, b - c, 0, 1, 1), (a, b, c, 1, 1), (a, b, sz - c, fx, fy), (a - c, b - c, sz, fx, fy)]
        for ra, rb, zz, gx, gy in rings:
            aa, bb = ra * gx, rb * gy; q = c * .8 if zz in (c, sz - c) else c * .4
            v += [(x + px, y + py, z + zz) for px, py in ((-aa + q, -bb), (aa - q, -bb), (aa, -bb + q), (aa, bb - q), (aa - q, bb), (-aa + q, bb), (-aa, bb - q), (-aa, -bb + q))]
        for r in range(3):
            for i in range(8): j = (i + 1) % 8; f.append((r * 8 + i, r * 8 + j, r * 8 + 8 + j, r * 8 + 8 + i))
        f += [tuple(reversed(range(8))), tuple(range(24, 32))]
        s.add(v, f, mt, M)

    def lathe(s, prof, n, mt, M=None, cap=True, sq=None):
        """prof = [(r, z)]. sq: 4 = penampang kotak."""
        if LITE[0]:
            R = max(r for r, _ in prof); n = min(n, 4 if R < .2 else 5 if R < .45 else 6 if R < .7 else 8 if R < 1.6 else 12)
        v = []; f = []; off = math.pi / n if n in (4, 6, 8) else 0
        for r, z in prof: v += [(r * math.cos(TAU * i / n + off), r * math.sin(TAU * i / n + off), z) for i in range(n)]
        for k in range(len(prof) - 1):
            for i in range(n): j = (i + 1) % n; f.append((k * n + i, k * n + j, k * n + n + j, k * n + n + i))
        if cap: f += [tuple(reversed(range(n))), tuple(range((len(prof) - 1) * n, len(prof) * n))]
        s.add(v, f, mt, M)

    def tube(s, path, rad, n, mt, M=None, flat=1.):
        """rad = angka atau daftar. flat < 1 = penampang gepeng."""
        if LITE[0]: n = min(n, 3 if not isinstance(rad, (list, tuple)) and rad < .12 else 4 if len(path) > 12 or (rad if not isinstance(rad, (list, tuple)) else max(rad)) < .5 else 6)
        P = [Vector(p) for p in path]; R = rad if isinstance(rad, (list, tuple)) else [rad] * len(P); v = []; f = []; prev = None
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = prev - t * prev.dot(t) if prev else t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0)))
            u.normalize(); w = t.cross(u); prev = u
            v += [tuple(p + u * math.cos(TAU * k / n) * R[i] + w * math.sin(TAU * k / n) * R[i] * flat) for k in range(n)]
        for i in range(len(P) - 1):
            for k in range(n): j = (k + 1) % n; f.append((i * n + k, i * n + j, i * n + n + j, i * n + n + k))
        f += [tuple(reversed(range(n))), tuple(range((len(P) - 1) * n, len(P) * n))]
        s.add(v, f, mt, M)

    def sweep(s, path, w, h, mt, M=None):
        """balok persegi ngikutin garis (bubungan atap); w melintang mendatar, h ke atas dari garis."""
        P = [Vector(p) for p in path]; v = []; f = []
        for i, p in enumerate(P):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t.z = 0
            sd = Vector((t.y, -t.x, 0)).normalized() if t.length > 1e-6 else Vector((1, 0, 0))
            ww = (w[i] if isinstance(w, list) else w) / 2; hh = h[i] if isinstance(h, list) else h
            v += [tuple(p - sd * ww), tuple(p + sd * ww), tuple(p + sd * ww * .8 + Vector((0, 0, hh * .75))), tuple(p + sd * ww * .35 + Vector((0, 0, hh))), tuple(p - sd * ww * .35 + Vector((0, 0, hh))), tuple(p - sd * ww * .8 + Vector((0, 0, hh * .75)))]
        for i in range(len(P) - 1):
            for k in range(6): j = (k + 1) % 6; f.append((i * 6 + k, i * 6 + 6 + k, i * 6 + 6 + j, i * 6 + j))
        f += [tuple(range(6)), tuple(reversed(range((len(P) - 1) * 6, len(P) * 6)))]
        s.add(v, f, mt, M)

    def curl(s, M, r, mt, turns=1.35, w=None, n=18):
        """ikal awan, ciri khas Lanyun di semua ujung bubungan (pengganti kepala naga)."""
        if LITE[0]: n = min(n, 11 if r > .7 else 8)
        pts = []; rad = []
        for i in range(n + 1):
            t = i / n; a = -math.pi / 2 + TAU * turns * t; rr = r * (1 - t) ** .8 + r * .12
            pts.append((math.cos(a) * rr, 0, r + math.sin(a) * rr)); rad.append((w or r * .30) * (1 - .55 * t))
        s.tube([(-r * 1.1, 0, -r * .02)] + pts, [rad[0] * 1.15] + rad, 6, mt, M, flat=1.5)

    def obj(s, name, angle=38, norm=None):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for n in s.mats: me.materials.append(bpy.data.materials[n])
        me.polygons.foreach_set("material_index", s.m)
        uv = me.uv_layers.new(name="UVMap"); buf = [0.] * (len(me.loops) * 2)
        for p in me.polygons:   # proyeksi kotak, 1 UV = 4 stud (sama kayak kit Shiqiao v2)
            ax = max(range(3), key=lambda i: abs(p.normal[i]))
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index
                if vi in s.uv: u, w = s.uv[vi]
                else: c = me.vertices[vi].co; u, w = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]; u /= 4; w /= 4
                buf[li * 2] = u; buf[li * 2 + 1] = w
        uv.data.foreach_set("uv", buf)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(angle))
        if norm: me.normals_split_custom_set_from_vertices(norm)
        me.update(); MESH[name] = me
        return me


def tris(me): return sum(len(p.vertices) - 2 for p in me.polygons)


def cached(name, fn, *a, **k):
    if name not in MESH: mb = MB(); r = fn(mb, *a, **k); mb.obj(name, **(r if isinstance(r, dict) else {}))
    return name


_col = {}
def coll(name):
    if name not in _col:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); _col[name] = c
    return _col[name]


def put(name, M=None, zone="Kota"):
    o = bpy.data.objects.new(name, MESH[name]); coll(zone).objects.link(o)
    if M is not None: o.matrix_world = M
    COUNT[name] = COUNT.get(name, 0) + 1
    return o


def T(x=0, y=0, z=0, rz=0., s=1.):
    S = Matrix.Diagonal((*(s if isinstance(s, tuple) else (s, s, s)), 1))
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ S


def RX(d): return Matrix.Rotation(math.radians(d), 4, "X")
def RY(d): return Matrix.Rotation(math.radians(d), 4, "Y")
def RZ(d): return Matrix.Rotation(math.radians(d), 4, "Z")


# ---------------------------------------------------------------- atap
def roof(mb, a, b, h, g=None, lift=2.2, flare=1.6, row=1.5, steep=.5, tile="tile", thick=.55, orn=1., rafters=True, under="wood", nd=5, ends=True, ks=1.):
    """a,b = setengah lebar/dalam di tepi atap; g = setengah panjang bubungan.
    g < a-b+: limas-pelana (xieshan). g = a: pelana. g = a-b: limasan (wudian)."""
    gable = g is not None and g >= a - .01
    g = max(a - b, .01) if g is None else min(g, a)
    dh = min(a - g, b); C = min(a, b) * .85
    if LITE[0]: nd = max(2, round(nd * .6))

    def zz(d): t = min(d / b, 1); return h * ((1 - steep) * t + steep * t ** 2.3)

    def pt(x, y, d, q, up=0.):
        k = max(0., 1 - q / C) ** 2.3 * max(0., 1 - d / (b * .8)) ** 1.4
        s = .707 * flare * k
        return (x + math.copysign(s, x) * (1 if abs(x) > .01 else 0) * (0 if gable else 1), y + math.copysign(s, y) * (1 if abs(y) > .01 else 0), zz(d) + lift * k * (.35 if gable else 1) + up)

    def xl(d): return a - d if d < dh else g
    ds = [dh * i / nd for i in range(nd + 1)] if dh > .1 else [0]
    m2 = max(2, round(nd * (b - dh) / b)) if b - dh > .1 else 0
    ds += [dh + (b - dh) * i / m2 for i in range(1, m2 + 1)]

    def slope(front, dd, lim, half):      # lembar atas + bawah + lis tepi
        nu = max(6, int(lim(0) / 3)); us = [math.copysign(abs(t) ** .75, t) for t in [2 * i / nu - 1 for i in range(nu + 1)]]
        for off, mt, flip in ((0, tile, 0), (-thick, under, 1)):
            v, uv, f = [], [], []
            for d in dd:
                for u in us:
                    L = lim(d); c = u * L; q = L - abs(c) if d <= dh or not gable else L - abs(c)
                    x, y = (c, half * (b - d)) if front else (half * (a - d), c)
                    v.append(pt(x, y, d, q, off)); uv.append((c, math.hypot(d, zz(d))))
            n = nu + 1
            for i in range(len(dd) - 1):
                for j in range(nu):
                    F = (i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j)
                    ok = (half < 0) if front else (half > 0)
                    f.append(F if ok != bool(flip) else F[::-1])
            mb.add(v, f, mt, uvs=uv)
            if not flip: edge = v[:n]; atas = v
            else:
                if front:      # lis di ujung samping pelana, nutup celah antara genteng sama papan bawah
                    for i in range(len(dd) - 1):
                        if dd[i] < dh - .01 and not gable: continue
                        for j in (0, nu): a_, b_ = i * n + j, i * n + n + j; mb.add([atas[a_], v[a_], v[b_], atas[b_]], [(0, 1, 2, 3) if (half < 0) == (j > 0) else (3, 2, 1, 0)], "teal")
                e2 = v[:n]; mb.add(edge + e2, [((j, n + j, n + j + 1, j + 1) if ((half < 0) == front) else (j + 1, n + j + 1, n + j, j)) for j in range(nu)], "teal")

    def rows(front, half):
        L0 = a if front else b; n = int(L0 / row)
        for i in range(-n, n + 1):
            c = i * row; ac = abs(c)
            top = (b if ac <= g else a - ac) if front else min(dh, b - ac)
            if top < row * .8: continue
            m = max(2, round(nd * top / b) + (not LITE[0])); P = []
            for j in range(m + 1):
                d = top * j / m; q = (xl(d) if front else b - d) - ac
                P.append(pt(*((c, half * (b - d)) if front else (half * (a - d), c)), d, max(q, 0)))
            r = row * .27; v, uv, f = [], [], []
            for p, j in zip(P, range(m + 1)):
                s = top * j / m
                for ca, up in ((-1, 0), (-.62, .8), (.62, .8), (1, 0)):
                    o = (p[0] + ca * r, p[1], p[2] + up * r + .02) if front else (p[0], p[1] + ca * r, p[2] + up * r + .02)
                    v.append(o); uv.append((c + ca, math.hypot(s, zz(s))))
            for j in range(m):
                for k in range(3):
                    F = (j * 4 + k, j * 4 + k + 1, j * 4 + k + 5, j * 4 + k + 4); ok = (half < 0) if front else (half > 0)
                    f.append(F if ok else F[::-1])
            mb.add(v, f, tile, uvs=uv)
            p = Vector(P[0]); n_ = Vector((0, half, 0)) if front else Vector((half, 0, 0)); sd = Vector((1, 0, 0)) if front else Vector((0, 1, 0))
            if ends:
                rr = r * .98; cen = p + n_ * .1 + Vector((0, 0, r * .15))
                q8 = 6 if LITE[0] else 8; hx = [tuple(cen + sd * math.cos(TAU * k / q8) * rr + Vector((0, 0, 1)) * math.sin(TAU * k / q8) * rr) for k in range(q8)]
                cw = (Vector(hx[1]) - Vector(hx[0])).cross(Vector(hx[2]) - Vector(hx[0])).dot(n_) > 0; two = [tuple(range(q8)), tuple(reversed(range(q8)))]
                mb.add(hx, [two[0 if cw else 1]] if LITE[0] else two, "gold" if orn > .9 else "ridge")
            if rafters and i % 1 == 0:
                Lr = min(top, b * .45); p2 = Vector(pt(*((c, half * (b - Lr)) if front else (half * (a - Lr), c)), Lr, 9e9))
                p1 = p - n_ * .5; w = row * .16; up = Vector((0, 0, 1)); q0 = [p1 - sd * w, p1 + sd * w]; q1 = [p2 - sd * w, p2 + sd * w]
                v = [tuple(z - up * (thick + e)) for e in (-.16, w * 2.2) for z in (*q0, *q1)]      # atasnya masuk dikit ke papan, biar nggak kelihatan melayang
                kb = sd.cross(-n_).z > 0; mb.add(v, [q[::-1] if kb else q for q in ((4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4))], "red" if orn > .9 else "wood_l")

    for half in (-1, 1):
        slope(True, ds, xl, half); rows(True, half)
        if dh > .1:
            slope(False, ds[:nd + 1], lambda d: b - d, half); rows(False, half)
    # bubungan utama, melengkung naik di ujung + ikal awan
    k = (.8 + orn * .5) * ks; ge = g + (.6 if not gable else .2)
    q = 8 if LITE[0] else 12; pr = [(-ge + 2 * ge * i / q, 0, h - .15 + (abs(2 * i / q - 1) ** 4) * 1.1 * k) for i in range(q + 1)]
    mb.sweep(pr, .95 * k, 1.5 * k, "ridge"); mb.sweep([(x, y, z + 1.45 * k) for x, y, z in pr], .5 * k, .35 * k, "gold" if orn > .9 else "ridge")
    for sx in (-1, 1): mb.curl(Matrix.Translation((sx * ge, 0, h + 1.35 * k)) @ RZ(0 if sx > 0 else 180), 1.15 * k, "gold" if orn > .9 else "ridge")
    # bubungan miring
    for sx in (-1, 1):
        for sy in (-1, 1):
            if dh > .1:
                P = [pt(sx * (a - d), sy * (b - d), d, 0, -.05) for d in [dh * i / (5 if LITE[0] else 8) for i in range(6 if LITE[0] else 9)]]
                mb.sweep(P, .8 * k, [1.0 * k] * len(P), "ridge")
                e = Vector(P[0]); dr = math.degrees(math.atan2(sy, sx)); mb.curl(Matrix.Translation(e + Vector((-.6 * sx, -.6 * sy, .85 * k))) @ RZ(dr), .75 * k, "gold" if orn > .9 else "ridge", w=.24 * k)
                if orn > .9:
                    for i in (1, 2, 3): q = Vector(P[i]); mb.lathe([(.32, 0), (.40, .35), (.2, .7), (.27, .95), (.05, 1.3)], 6, "ridge", Matrix.Translation(q + Vector((0, 0, .85 * k))))
            if b - dh > .1:
                nb = m2 if LITE[0] else 6; P = [pt(sx * (g if not gable else a - .25), sy * (b - d), d, 9e9 if not gable else .25, 0) for d in [dh + (b - dh) * i / nb for i in range(nb + 1)]]
                mb.sweep(P, .75 * k, .9 * k, "ridge")
        if b - dh > .1:   # segitiga pelana
            x = sx * (g - .9 if not gable else a - 1.6); st = [dh + (b - dh) * i / 6 for i in range(7)]
            v = [(x, -(b - d), zz(d) - .3) for d in st] + [(x, b - d, zz(d) - .3) for d in reversed(st[:-1])]
            F = tuple(range(len(v))); mb.add(v, [F if sx < 0 else F[::-1]], "red" if orn > .9 else "plaster")
            mb.add([(p[0] - sx * .3, p[1], p[2] + .28) for p in v], [F if sx > 0 else F[::-1]], under)      # sisi dalam loteng, kelihatan dari bawah teritis
            if not gable:      # bibir di kaki pelana, dulunya celah .9 stud
                xi, yo = x - sx * .4, b - dh; Y = [yo * t for t in (-1, -.85, -.6, -.3, 0, .3, .6, .85, 1)]; O = [pt(sx * (g + .3), y, dh - .3, yo + .3 - abs(y), .03) for y in Y]; n = len(Y)      # ikut lekukan tepi teritis, kalau lurus pojoknya bolong
                for q in (0, .12): mb.add([(p[0], p[1], p[2] - q) for p in O] + [(xi, y, max(p[2], zz(dh)) + .1 - q) for y, p in zip(Y, O)], [(k, k + 1, n + k + 1, n + k) if (sx > 0) != (q > 0) else (n + k, n + k + 1, k + 1, k) for k in range(n - 1)], "ridge" if q == 0 else under)
            mb.curl(Matrix.Translation((x + sx * .25, 0, h - 4.2 * k)) @ RZ(90), .8 * k, "gold", turns=1.1)
    return zz


# ---------------------------------------------------------------- alam
def fbm(p, o=4): return noise.fractal(p, 1., 2., o)


def karst(mb, seed, R, H, taper=.55, nu=92, nz=64):
    """pilar karst: muka tebing vertikal dipahat, puncak hijau."""
    rnd = random.Random(seed); off = Vector((rnd.uniform(0, 90), rnd.uniform(0, 90), rnd.uniform(0, 90))); v = []; f = []
    for k in range(nz + 1):
        t = k / nz; z = H * t; pr = (1 - (1 - taper) * t ** 1.3) * (1. if t < .9 else math.sqrt(max(0, 1 - ((t - .9) / .1) ** 2)) * .75 + .25)
        for i in range(nu):
            a = TAU * i / nu; c, s = math.cos(a), math.sin(a)
            big = fbm(Vector((c * 1.1, s * 1.1, z / H * 1.3)) + off, 3) * .32
            cr = abs(fbm(Vector((c * 3.2, s * 3.2, z / H * .9)) + off * 2, 3)); crack = -.22 * max(0, .28 - cr) / .28
            led = .045 * math.sin(z / 9 + 5 * fbm(Vector((c, s, z / 60)) + off)); fine = .06 * fbm(Vector((c * 7, s * 7, z / 16)) + off, 3)
            vd, vp = noise.voronoi(Vector((c * 2.7, s * 2.7, z / 62 + .35 * math.sin(a * 3))) + off); plate = .17 * math.sin(vp[0].x * 12.9 + vp[0].y * 78.2 + vp[0].z * 37.7) - .16 * max(0, .16 - (vd[1] - vd[0])) / .16
            vd, vp = noise.voronoi(Vector((c * 7, s * 7, z / 21)) + off); plate += .055 * math.sin(vp[0].x * 12.9 + vp[0].y * 78.2 + vp[0].z * 37.7)
            r = R * pr * (1 + big + crack * .5 + led * .6 + fine * .5 + plate)
            v.append((c * r, s * r * .85, z + (6 * fbm(Vector((c * r / 14, s * r / 14, 3)) + off) if t > .93 else 0)))
    for k in range(nz):
        for i in range(nu): j = (i + 1) % nu; f.append((k * nu + i, k * nu + j, k * nu + nu + j, k * nu + nu + i))
    top = v[nz * nu:]; o = nz * nu      # tutup puncak: cincin mengecil, bukan satu poligon kipas
    for q, w in ((.7, 2.5), (.4, 4), (.08, 4.6)):
        b0 = len(v); v += [(x * q, y * q, z + w + 3 * fbm(Vector((x * q / 9, y * q / 9, 2)) + off)) for x, y, z in top]; f += [(o + i, o + (i + 1) % nu, b0 + (i + 1) % nu, b0 + i) for i in range(nu)]; o = b0
    f.append(tuple(range(o, o + nu))); mb.add(v, f, "rock"); return dict(angle=34)


def boulder(mb, seed, r=3.):
    off = Vector((seed * 7.3, seed * 3.1, seed)); n, m = 14, 9; v = []; f = []
    for k in range(m + 1):
        ph = math.pi * k / m
        for i in range(n):
            a = TAU * i / n; d = Vector((math.sin(ph) * math.cos(a), math.sin(ph) * math.sin(a), math.cos(ph)))
            q = d * r * (1 + .45 * fbm(d * 1.1 + off, 3)); v.append((q.x * 1.2, q.y, max(q.z * .8, -r * .4)))
    for k in range(m):
        for i in range(n): j = (i + 1) % n; f.append((k * n + i, k * n + n + i, k * n + n + j, k * n + j))
    mb.add(v, f, "rock"); return dict(angle=30)


def clump(mb, seed, r, mt, n=420, leaf=.75, flat=.75):
    """gumpalan daun: kartu kecil di permukaan bola, normal bola biar bayangannya halus (gaya stylized)."""
    rnd = random.Random(seed); norm = []
    for _ in range(n):
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(.15, 1))).normalized(); rr = r * (1 + .3 * fbm(d * 1.6 + Vector((seed, 0, 0)))) * rnd.uniform(.72, 1.05)
        c = Vector((d.x * rr, d.y * rr, d.z * rr * flat)); u = d.orthogonal().normalized(); u.rotate(Matrix.Rotation(rnd.uniform(0, TAU), 3, d))
        w = d.cross(u); w = (w + d * rnd.uniform(-.9, .9)).normalized(); L = leaf * rnd.uniform(.7, 1.3)
        Q = [c - u * L * .12, c + w * L * .7 - u * L * .55, c + w * L * .95, c + w * L * .7 + u * L * .55]; ng = (Q[1] - Q[0]).cross(Q[2] - Q[0])
        mb.add([tuple(q) for q in Q], [(0, 1, 2, 3) if ng.dot(d) > 0 else (3, 2, 1, 0)], mt)   # sisi depan selalu ngadep luar
        nn = (d + Vector((0, 0, .25))).normalized(); norm += [tuple(nn)] * 4
    return dict(angle=180, norm=norm)


def tree(mb, seed, h, spread, lean=0.):
    """batang + cabang; balikannya titik ujung buat naruh gumpalan daun."""
    rnd = random.Random(seed); tips = []; top = Vector((lean * h, 0, h * .62)); P = [Vector((lean * h * (t ** 2), math.sin(t * 3 + seed) * h * .02, h * .62 * t)) for t in [i / 6 for i in range(7)]]
    R = h * .034; mb.tube([(0, 0, -1)] + P, [R * 1.9, R * 1.45] + [R * (1.1 - .1 * i) for i in range(6)], 9, "bark")
    n = 7
    for i in range(n):
        a = TAU * i / n + rnd.uniform(-.3, .3); s0 = P[3 + i % 4]; L = spread * rnd.uniform(.7, 1.05); up = h * rnd.uniform(.14, .36)
        e = s0 + Vector((math.cos(a) * L, math.sin(a) * L, up)); mid = (s0 + e) / 2 + Vector((0, 0, -up * .18)); mb.tube([s0, mid, e], [R * .55, R * .38, R * .15], 6, "bark")
        tips += [tuple(e), tuple((mid + e) / 2 + Vector((0, 0, h * .05)))]
    tips.append(tuple(top + Vector((0, 0, h * .30)))); tips.append(tuple(top + Vector((0, 0, h * .12))))
    return tips
