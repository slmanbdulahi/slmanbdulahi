"""Event-production 3D machinery (units: metres). Geometry only: every colour, material, chair, booth type and
texture comes from the brand's look.json and texture folder, so each brand looks like itself.

python3 event3d.py --look look.json --tex tex/ --out renders/ [--scenes a,b] [--quality draft|final]
See references/machinery.md for the look.json keys and the texture names each scene reads.
"""
import argparse, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from render3d_base import (Q, lin, reset, img, mat, smooth, link, empty, cyclorama, studio_lights, sky_world, clouds_backdrop,
                      floor_plane, camera, box_uv, lathe, _IMG)

RED, DEEP, BLACK, GOLD = "#A8232F", "#6E1018", "#0E0E10", "#C9A24A"
TX = {}
ALU = None
LOOK = {}


def L(path, default=None):
    """look.json value by dotted path, e.g. L('chairs.gala.color')."""
    v = LOOK
    for k in path.split("."):
        if not isinstance(v, dict) or k not in v:
            return default
        v = v[k]
    return v


def t(k, fallback=None):
    if k in TX:
        return TX[k]
    if fallback and fallback in TX:
        return TX[fallback]
    raise SystemExit(f"missing texture '{k}.png' in the texture folder (see references/machinery.md)")


# ---------------------------------------------------------------- bmesh primitives

def bm_box(bm, c, s):
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*s, 1)))


def bm_cyl(bm, p0, p1, r, seg=12, r2=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    rot = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    M = Matrix.Translation((p0 + p1) / 2) @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=L, matrix=M)


def bm_obj(name, bm, m, sm=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); o.data.materials.append(m)
    if sm:
        smooth(o)
    return o


def inst(o, loc, rz=0):
    c = o.copy(); link(c); c.location = loc; c.rotation_euler = (0, 0, math.radians(rz)); return c


def tex_panel(name, w, h, tex, loc, rz=0, emit=0.0, rough=0.55, d=0.012, side="#EDEDED"):
    o = box_uv(name, w, d, h, {"front": mat(name + "f", tex=tex, rough=rough, emit=emit), "side": mat(name + "s", side, 0.5)})
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); return o


# ---------------------------------------------------------------- props

def chiavari_meshes(col=None, metal=0.75, cushion="#FFFFFF"):
    col = col or GOLD
    bm = bmesh.new(); r = 0.013; s = 0.20; zs = 0.45
    for x in (-s, s):
        bm_cyl(bm, (x, -s, 0), (x * 0.95, -s * 0.95, zs), r)      # front legs
        bm_cyl(bm, (x * 1.05, s + 0.03, 0), (x, s, zs), r)        # rear legs
        bm_cyl(bm, (x, s, zs), (x * 0.92, s + 0.05, 0.92), r)     # back posts
        bm_cyl(bm, (x, -s, 0.16), (x, s, 0.16), r * 0.7)
    for z in (0.16, 0.30):
        bm_cyl(bm, (-s, -s, z), (s, -s, z), r * 0.7)
    for z, k in ((0.60, 1), (0.76, 1), (0.91, 1)):
        y = s + 0.05 * (z - zs) / 0.47
        bm_cyl(bm, (-s * 0.93, y, z), (s * 0.93, y, z), r * 0.8)
    for i in range(5):
        x = -0.14 + i * 0.07; bm_cyl(bm, (x, s + 0.018, 0.60), (x, s + 0.044, 0.91), r * 0.55)
    bm_box(bm, (0, 0, zs - 0.01), (2 * s + 0.03, 2 * s + 0.03, 0.025))
    ch = bm_obj("chiavari", bm, mat("chm", col, 0.28, metal=metal), sm=True)
    cu = box_uv("cush", 0.40, 0.40, 0.05, {"side": mat("cushm", cushion, 0.7)}, bevel=0.02); cu.location = (0, 0, zs + 0.025)
    cu.parent = ch
    return ch


def place_chair(proto, loc, rz):
    c = inst(proto, loc, rz)
    for k in proto.children:
        kk = k.copy(); link(kk); kk.parent = c
    return c


def round_table(loc, cloth=None, runner=None, r=0.9, chairs=None, n=8):
    cloth = cloth or L("banquet.cloth", "#FFFFFF"); runner = runner or L("banquet.runner", RED)
    tb = lathe("cloth", [(0.001, 0.765), (r, 0.765), (r + 0.03, 0.745), (r + 0.07, 0.0)], 64)
    tb.data.materials.append(mat("clothm", cloth, 0.8)); tb.location = loc
    rn = box_uv("runner", 0.32, 2 * r + 0.18, 0.006, {"side": mat("runm", runner, 0.6)}); rn.location = (loc[0], loc[1], 0.77)
    if L("banquet.centre", "bowl") == "tall":
        # tall slim stand with a low bloom and three candles at its foot: sightlines stay open across the table
        v = lathe("vase", [(0.001, 0), (0.09, 0), (0.09, 0.012), (0.018, 0.03), (0.014, 0.62), (0.07, 0.66), (0.001, 0.66)], 32)
        v.location = (loc[0], loc[1], 0.77); v.data.materials.append(mat("vasem", L("banquet.stand", GOLD), 0.22, metal=0.9))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(loc[0], loc[1], 1.52)); f = bpy.context.object; smooth(f)
        f.data.materials.append(mat("flower", L("banquet.flowers", RED), 0.75)); f.scale = (1, 1, 0.6)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.4; cx, cy = loc[0] + math.cos(a) * 0.2, loc[1] + math.sin(a) * 0.2
            c = lathe("candle", [(0.001, 0), (0.028, 0), (0.028, 0.09 + 0.03 * k), (0.001, 0.09 + 0.03 * k)], 16)
            c.location = (cx, cy, 0.77); c.data.materials.append(mat("candm", "#FFF4E2", 0.4, emit=0.6))
            d = bpy.data.lights.new("flame", "POINT"); d.energy = 4; d.color = (1, 0.72, 0.4); d.shadow_soft_size = 0.02
            o = bpy.data.objects.new("flame", d); o.location = (cx, cy, 0.77 + 0.13 + 0.03 * k); link(o)
    else:
        v = lathe("vase", [(0.001, 0), (0.07, 0), (0.06, 0.25), (0.08, 0.30), (0.001, 0.30)], 24); v.location = (loc[0], loc[1], 0.77)
        v.data.materials.append(mat("vasem", "#E8E8EA", 0.05, metal=0.0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(loc[0], loc[1], 1.17)); f = bpy.context.object; smooth(f)
        f.data.materials.append(mat("flower", L("banquet.flowers", RED), 0.7)); f.scale = (1, 1, 0.75)
    for k in range(n if chairs else 0):
        a = 2 * math.pi * k / n
        place_chair(chairs, (loc[0] + math.cos(a) * (r + 0.32), loc[1] + math.sin(a) * (r + 0.32), 0), math.degrees(a) - 90)


def octanorm(loc, back, side, fascia, counter=None, side_left=True, carpet="#5B5E66", w=2.95, d=1.95, h=2.40, rz=0, chairs=None):
    """Standard 3x2 shell-scheme booth: 3 x 95 cm back, 2 x 95 cm side, 240 cm panels, 295 x 20 cm fascia."""
    root = empty("booth", loc, (0, 0, rz))
    bm = bmesh.new(); pr = 0.022
    xs = [-w / 2 + i * w / 3 for i in range(4)]; ys = [d / 2 - i * d / 2 for i in range(3)]
    sx = -w / 2 if side_left else w / 2
    for x in xs:
        bm_cyl(bm, (x, d / 2, 0.02), (x, d / 2, h + 0.05), pr, 8)
    for y in ys[1:]:
        bm_cyl(bm, (sx, y, 0.02), (sx, y, h + 0.05), pr, 8)
    ox = w / 2 if side_left else -w / 2
    bm_cyl(bm, (ox, -d / 2, 0.02), (ox, -d / 2, h + 0.05), pr, 8)
    for z in (h + 0.03,):
        bm_box(bm, (0, d / 2, z), (w, 0.035, 0.05)); bm_box(bm, (sx, 0, z), (0.035, d, 0.05)); bm_box(bm, (ox, 0, z), (0.035, d, 0.05))
    bm_box(bm, (0, d / 2, 0.04), (w, 0.03, 0.04)); bm_box(bm, (sx, 0, 0.04), (0.03, d, 0.04))
    fr = bm_obj("frame", bm, ALU); fr.parent = root
    pw = w / 3 - 0.03
    for i in range(3):
        p = tex_panel(f"pb{i}", pw, h - 0.06, back[i], ((xs[i] + xs[i + 1]) / 2, d / 2 - 0.012, h / 2 + 0.01)); p.parent = root
    for i in range(2):
        y = (ys[i] + ys[i + 1]) / 2
        p = tex_panel(f"ps{i}", d / 2 - 0.03, h - 0.06, side[i], (sx + (0.012 if side_left else -0.012), y, h / 2 + 0.01), 90 if side_left else -90); p.parent = root
    fa = tex_panel("fascia", w, 0.20, fascia, (0, -d / 2, h - 0.04), 0, rough=0.5, d=0.02, side="#FFFFFF"); fa.parent = root
    cp = box_uv("carpet", w, d, 0.015, {"side": mat("carp", carpet, 0.95)}); cp.location = (0, 0, 0.008); cp.parent = root
    if counter:
        c = box_uv("counter", 1.0, 0.5, 1.0, {"front": mat("cntf", tex=counter, rough=0.45), "side": mat("cnts", "#FFFFFF", 0.4),
                                                "top": mat("cntt", "#FFFFFF", 0.25)}, bevel=0.006)
        c.location = (0.55 if side_left else -0.55, -d / 2 + 0.45, 0.5); c.parent = root
    if chairs:
        for k, x in enumerate((-0.75, -0.25) if side_left else (0.25, 0.75)):
            ch = place_chair(chairs, (x, 0.15, 0.015), -20 + k * 35); ch.parent = root
    return root


def pagoda(loc, L=5.0, leg=2.6, peak=2.0, valance=None, fabric="#FBFBFA", rz=0, side_walls=False):
    root = empty("pagoda", loc, (0, 0, rz)); s = L / 2
    bm = bmesh.new()
    for x in (-s, s):
        for y in (-s, s):
            bm_cyl(bm, (x, y, 0), (x, y, leg), 0.035, 10)
    for a, b in (((-s, -s), (s, -s)), ((s, -s), (s, s)), ((s, s), (-s, s)), ((-s, s), (-s, -s))):
        bm_cyl(bm, (*a, leg), (*b, leg), 0.025, 8)
    o = bm_obj("tframe", bm, ALU); o.parent = root
    # concave pagoda roof
    bm = bmesh.new(); N = 14; rings = []
    for i in range(N + 1):
        tt = i / N; hs = s * (1 - tt) ** 1.9 + 0.06 * tt; z = leg + peak * (tt ** 0.85)
        ring = [bm.verts.new((sx * hs, sy * hs, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        rings.append(ring)
    for i in range(N):
        for k in range(4):
            bm.faces.new((rings[i][k], rings[i][(k + 1) % 4], rings[i + 1][(k + 1) % 4], rings[i + 1][k]))
    bm.faces.new(rings[-1])
    bm_cyl(bm, (0, 0, leg + peak - 0.05), (0, 0, leg + peak + 0.45), 0.03, 8, 0.004)
    roof = bm_obj("roof", bm, mat("fabric", fabric, 0.75), sm=True); roof.parent = root
    ss = roof.modifiers.new("ss", "SUBSURF"); ss.levels = 1; ss.render_levels = 2
    if valance:
        for k in range(4):
            a = math.radians(90 * k); p = Vector((0, -s * 1.006, leg - 0.11)); p.rotate(Matrix.Rotation(a, 3, "Z"))
            v = tex_panel(f"val{k}", L, 0.26, valance, tuple(p), 90 * k, rough=0.6, d=0.01); v.parent = root
    return root


def truss(bm, p0, p1, sz=0.29, r=0.024):
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0); L = d.length; dn = d.normalized()
    up = Vector((0, 0, 1)) if abs(dn.z) < 0.9 else Vector((0, 1, 0))
    a = dn.cross(up).normalized(); b = dn.cross(a).normalized(); h = sz / 2
    corners = [a * h + b * h, -a * h + b * h, -a * h - b * h, a * h - b * h]
    for c in corners:
        bm_cyl(bm, p0 + c, p1 + c, r, 8)
    n = max(1, int(L / sz))
    for i in range(n):
        q0 = p0 + dn * (L * i / n); q1 = p0 + dn * (L * (i + 1) / n)
        for k in range(4):
            c0, c1 = corners[k], corners[(k + 1) % 4]
            bm_cyl(bm, q0 + c0, q1 + c1, r * 0.45, 6)


def line_array(loc, n=6, rz=0):
    root = empty("la", loc, (0, 0, rz))
    for i in range(n):
        ang = math.radians(2 + i * 3.2)
        b = box_uv("lab", 0.62, 0.42, 0.20, {"front": mat("grill", tex=t("speaker_grill"), rough=0.7), "side": mat("lacab", "#151517", 0.55)}, bevel=0.01)
        b.location = (0, -0.12 * math.sin(ang) * i * 0.35, -i * 0.205); b.rotation_euler = (ang, 0, 0); b.parent = root
    return root


def sub(loc, rz=0):
    b = box_uv("sub", 0.65, 0.75, 0.55, {"front": mat("grill", tex=t("speaker_grill"), rough=0.7), "side": mat("lacab", "#151517", 0.55)}, bevel=0.012)
    b.location = loc; b.rotation_euler = (0, 0, math.radians(rz)); return b


def mic_stand(loc, rz=0, h=1.45):
    bm = bmesh.new(); x, y, z = loc
    bm_cyl(bm, (x, y, 0), (x, y, 0.02), 0.14, 24); bm_cyl(bm, (x, y, 0), (x, y, h), 0.011)
    a = math.radians(rz); dx, dy = math.sin(a) * 0.38, -math.cos(a) * 0.38
    bm_cyl(bm, (x, y, h), (x + dx, y + dy, h + 0.12), 0.009)
    bm_cyl(bm, (x + dx, y + dy, h + 0.12), (x + dx * 1.35, y + dy * 1.35, h + 0.14), 0.018, 12, 0.022)
    o = bm_obj("mic", bm, mat("micm", "#1B1B1D", 0.35, metal=0.6), sm=True)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(x + dx * 1.42, y + dy * 1.42, h + 0.145)); g = bpy.context.object; smooth(g)
    g.data.materials.append(mat("grillm", "#3A3A3C", 0.4, metal=0.8))
    return o


def vip_seat(loc, rz=0, seats=1, body=None, cushion=None):
    body = body or L("vip.body", "#F4F1EC"); cushion = cushion or L("vip.cushion", RED)
    root = empty("vip", loc, (0, 0, rz)); W = 0.78 * seats + 0.36
    parts = [((0, 0, 0.24), (W, 0.86, 0.30), body, 0.05), ((0, 0.34, 0.62), (W, 0.2, 0.62), body, 0.07),
             ((-W / 2 + 0.09, 0, 0.5), (0.18, 0.86, 0.36), body, 0.06), ((W / 2 - 0.09, 0, 0.5), (0.18, 0.86, 0.36), body, 0.06)]
    for i in range(seats):
        x = -0.39 * (seats - 1) + 0.78 * i
        parts.append(((x, -0.04, 0.45), (0.74, 0.7, 0.14), body, 0.05))
        parts.append(((x, 0.17, 0.72), (0.46, 0.14, 0.4), cushion, 0.06))
    for c, s, col, bv in parts:
        b = box_uv("vp", *s, {"side": mat("vipm" + col, col, 0.42 if col == body else 0.75, coat=0.25 if col == body else 0)}, bevel=bv); b.location = c; b.parent = root
    for x in (-W / 2 + 0.08, W / 2 - 0.08):
        for y in (-0.36, 0.36):
            l = box_uv("vl", 0.04, 0.04, 0.09, {"side": mat("goldm", L("vip.metal", GOLD), 0.25, metal=0.9)}); l.location = (x, y, 0.045); l.parent = root
    return root


def gold_table(loc, r=0.45, h=0.42):
    tb = lathe("gt", [(0.001, h), (r, h), (r, h + 0.03), (0.001, h + 0.03)], 48); tb.location = loc
    tb.data.materials.append(mat("glass", L("vip.tabletop", "#F7F7F7"), 0.15, coat=0.6))
    lg = lathe("gl", [(0.001, 0), (r * 0.5, 0), (0.05, 0.06), (0.04, h), (0.001, h)], 32); lg.location = loc
    lg.data.materials.append(mat("goldm", L("vip.metal", GOLD), 0.25, metal=0.9))


def spot(loc, target, energy, size=40, col=(1, 0.93, 0.85), blend=0.5):
    d = bpy.data.lights.new("spot", "SPOT"); d.energy = energy; d.spot_size = math.radians(size); d.spot_blend = blend; d.color = col
    o = bpy.data.objects.new("spot", d); o.location = loc; link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def area(loc, target, energy, size, col=(1, 1, 1)):
    d = bpy.data.lights.new("a", "AREA"); d.energy = energy; d.size = size; d.color = col
    o = bpy.data.objects.new("a", d); o.location = loc; link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def sun(elev=50, az=150, strength=3.5):
    d = bpy.data.lights.new("sun", "SUN"); d.energy = strength; d.angle = math.radians(2)
    o = bpy.data.objects.new("sun", d); link(o)
    o.rotation_euler = (math.radians(90 - elev), 0, math.radians(az)); return o


def backdrop(loc, size):
    p = clouds_backdrop(loc, size)
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"):
        try: setattr(p, k, False)
        except Exception: pass
    return p


def init(q, bg="#E8E8E8"):
    global ALU
    reset(q, bg)
    fr = L("booth.frame", "alu")                       # alu | black | white | wood | #hex
    ALU = {"alu": mat("alu", "#C9CCD1", 0.28, metal=0.9), "black": mat("frm", "#151517", 0.35, metal=0.6),
           "white": mat("frm", "#F4F4F2", 0.4), "wood": mat("frm", "#9C7350", 0.6)}.get(fr) or mat("frm", fr, 0.35, metal=0.5)


def chair_proto(kind="conference"):
    """Chair for a role (conference | gala | booth): look.json chairs.<role> = {type: chiavari|modern|stool, color, metal, cushion, legs}."""
    c = L(f"chairs.{kind}", {}) or {}
    typ = c.get("type", "chiavari"); col = c.get("color", GOLD if kind == "gala" else "#FFFFFF")
    metal = 0.8 if c.get("metal", kind == "gala") else 0.0
    if typ == "modern":
        return modern_chair_meshes(col, c.get("legs", "#222222"))
    if typ == "stool":
        return stool_meshes(col, c.get("legs", "#222222"))
    return chiavari_meshes(col, metal, c.get("cushion", "#FFFFFF"))


def modern_chair_meshes(col, legs):
    """Moulded shell chair on four slim legs (front = -Y, like every chair here)."""
    bm = bmesh.new()
    for x in (-0.19, 0.19):
        bm_cyl(bm, (x * 1.1, -0.2, 0), (x, -0.16, 0.43), 0.012); bm_cyl(bm, (x * 1.1, 0.2, 0), (x, 0.16, 0.43), 0.012)
    lg = bm_obj("mleg", bm, mat("mlegm", legs, 0.3, metal=0.7), sm=True)
    sh = lathe("shell", [(0.001, 0.43), (0.22, 0.44), (0.25, 0.50), (0.001, 0.50)], 40); sh.scale = (1, 0.95, 1)
    sh.data.materials.append(mat("shellm", col, 0.35, coat=0.3)); sh.parent = lg
    bk = box_uv("mback", 0.46, 0.05, 0.36, {"side": mat("shellm2", col, 0.35, coat=0.3)}, bevel=0.03)
    bk.location = (0, 0.21, 0.70); bk.rotation_euler = (math.radians(-10), 0, 0); bk.parent = lg
    return lg


def stool_meshes(col, legs):
    bm = bmesh.new()
    for a in range(4):
        r = math.radians(45 + 90 * a); bm_cyl(bm, (math.cos(r) * 0.2, math.sin(r) * 0.2, 0), (math.cos(r) * 0.14, math.sin(r) * 0.14, 0.74), 0.012)
    bm_cyl(bm, (-0.15, -0.15, 0.3), (0.15, -0.15, 0.3), 0.009)
    lg = bm_obj("stleg", bm, mat("stlegm", legs, 0.3, metal=0.7), sm=True)
    st = lathe("seat", [(0.001, 0.74), (0.19, 0.74), (0.19, 0.79), (0.001, 0.79)], 32); st.data.materials.append(mat("stseat", col, 0.5)); st.parent = lg
    return lg



# ---------------------------------------------------------------- moods
# A mood sets background, ambient and key light so the same geometry can read as studio, daylight, gala night or
# clean corporate. Pick per scene in look.json: moods.<scene> = studio | warm | day | night | dusk.

def mood(name, q):
    if name == "day":
        init(q, L("env.sky", "#9CC0E6")); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
        backdrop((0, 90, 30), 600); sun(L("env.sun_elev", 50), L("env.sun_az", 210), 3.0); floor_plane(L("env.ground", "#A39F98"), 0.85, 600)
        if L("env.paving", False):
            paving()
    elif name == "dusk":
        init(q, "#F2B48A"); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.55
        sun(12, 250, 2.2).data.color = (1, 0.72, 0.5); floor_plane(L("env.ground", "#8E857C"), 0.8, 600)
    elif name == "night":
        init(q, L("env.night", "#08080A")); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.03
        floor_plane(L("env.night_floor", "#1A1A1D"), 0.55, 120)
    elif name == "warm":
        init(q, L("env.room", "#EDE8E1")); studio_lights(0.4, warm=True)
        floor_plane(L("env.floor", "#BFA182"), 0.5, 60, wood=L("env.wood_floor", True))
    else:  # studio
        init(q, L("env.studio", "#ECECEC")); studio_lights(0.55); cyclorama(L("env.studio", "#EEEDEC"), 0.9, depth=9)


def facade(y, w=48.0, h=6.0):
    """Optional venue front behind outdoor scenes (texture facade.png, e.g. the hotel's arcade). Without it the ground
    meets the sky in an empty line, which reads as unfinished."""
    if "facade" not in TX:
        return None
    n = max(1, round(w / 12)); seg = w / n
    for i in range(n):
        tex_panel(f"fac{i}", seg, h, t("facade"), (-w / 2 + seg * (i + 0.5), y, h / 2), 0, rough=0.8, d=0.3, side=L("env.facade_side", "#EFE8DC"))
    return True


def paving(col=None, size=120, tile=1.2):
    """Stone paving for outdoor scenes: a subtle tile grid so the ground reads as a forecourt, not a void."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0.001)); f = bpy.context.object
    m = mat("paving", col or L("env.ground", "#D6CBB8"), 0.75); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = size / tile / 2
    br.inputs["Mortar Size"].default_value = 0.006; br.offset = 0.0
    c = lin(col or L("env.ground", "#D6CBB8"))
    br.inputs["Color1"].default_value = (*c, 1); br.inputs["Color2"].default_value = (*[v * 0.93 for v in c], 1)
    br.inputs["Mortar"].default_value = (*[v * 0.78 for v in c], 1)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    f.data.materials.append(m)
    return f


def M(scene, default):
    return L(f"moods.{scene}", default)


def carpet_col():
    return L("carpet", RED)


# ---------------------------------------------------------------- booths

def booth_back():
    return [t("panel_b1"), t("panel_b2"), t("panel_b3")]


def booth_side():
    return [t("panel_s1"), t("panel_s2")]


def island(loc, rz=0, w=6.0, d=4.0, chairs=None):
    """Custom island stand: raised platform, L-shaped feature wall, lightbox tower, hanging ring banner, counter + stools.
    Textures: island_wall (wide), island_side, tower (tall), ring (long strip), counter."""
    root = empty("island", loc, (0, 0, rz))
    plat = box_uv("plat", w, d, 0.1, {"side": mat("platm", L("booth.platform", "#EDEDEB"), 0.4), "top": mat("platt", L("booth.floor", "#D8D5CF"), 0.3)}, bevel=0.01)
    plat.location = (0, 0, 0.05); plat.parent = root
    ed = box_uv("pedge", w, 0.02, 0.03, {"side": mat("pedg", L("booth.edge_light", RED), 0.3, emit=3.0)}); ed.location = (0, -d / 2 - 0.005, 0.08); ed.parent = root
    # feature wall starts where the side wall ends, so no artwork hides behind it (face = 3.42 x 3.0 m at w=6)
    ww = w * 0.62 - 0.3
    wl = box_uv("iwall", ww, 0.3, 3.0, {"front": mat("iwf", tex=t("island_wall"), rough=0.5), "side": mat("iws", L("booth.wall_side", "#FFFFFF"), 0.5)}, bevel=0.01)
    wl.location = (-w / 2 + 0.3 + ww / 2, d / 2 - 0.25, 1.6); wl.parent = root
    sd = box_uv("iside", 0.3, d * 0.55, 3.0, {"right": mat("isf", tex=t("island_side", "island_wall"), rough=0.5), "side": mat("iws", L("booth.wall_side", "#FFFFFF"), 0.5)}, bevel=0.01)
    sd.location = (-w / 2 + 0.15, d / 2 - d * 0.275 - 0.1, 1.6); sd.parent = root
    tw = box_uv("tower", 0.7, 0.7, 3.6, {"front": mat("twf", tex=t("tower"), rough=0.35, emit=L("booth.tower_glow", 0.8)), "left": mat("twf2", tex=t("tower"), rough=0.35, emit=L("booth.tower_glow", 0.8)), "side": mat("tws", "#FFFFFF", 0.4)}, bevel=0.01)
    tw.location = (w / 2 - 0.6, d / 2 - 0.6, 1.9); tw.parent = root
    # hanging ring banner (cylinder band with texture around it)
    ring = lathe("ring", [(1.6, 0.0), (1.6, 0.7)], 96, cap_top=False); ring.location = (0.4, 0.0, 3.25); ring.parent = root
    ring.data.materials.append(mat("ringm", tex=t("ring", "fascia"), rough=0.5)); ring.modifiers.new("s", "SOLIDIFY").thickness = 0.02
    for a in (0, 120, 240):
        r = math.radians(a); bm = bmesh.new(); bm_cyl(bm, (0.4 + math.cos(r) * 1.6, math.sin(r) * 1.6, 3.95), (0.4 + math.cos(r) * 1.6, math.sin(r) * 1.6, 6.0), 0.004, 4)
        c = bm_obj("cable", bm, mat("cab", "#222222", 0.4)); c.parent = root
    cnt = box_uv("icnt", 1.05, 0.6, 1.05, {"front": mat("icf", tex=t("counter"), rough=0.4), "side": mat("ics", L("booth.counter_side", "#FFFFFF"), 0.35), "top": mat("ict", L("booth.counter_top", "#FFFFFF"), 0.2)}, bevel=0.01)
    cnt.location = (0.9, -d / 2 + 0.9, 0.625); cnt.parent = root
    if chairs:
        for k, x in enumerate((-0.5, 0.1)):
            ch = place_chair(chairs, (x, -0.2, 0.1), 15 - k * 25); ch.parent = root
    return root


def S_booth(q):
    """The client's own stand. look.json booth.type = shell (3x2 shell scheme, default) | island."""
    mood(M("booth", "studio"), q)
    if L("booth.type", "shell") == "island":
        ch = chair_proto("booth"); island((0, 0, 0), chairs=ch); ch.location = (50, 50, 0)
        camera((5.6, -9.2, 3.0), (-0.2, 0.3, 1.8), 28)
    else:
        ch = chair_proto("booth")
        octanorm((0, 0, 0), booth_back(), booth_side(), t("fascia"), t("counter"), True, carpet=L("booth.carpet", "#5B5E66"), chairs=ch)
        ch.location = (50, 50, 0)
        camera((3.7, -5.6, 2.9), (-0.05, 0.1, 1.15), 34)


def S_expo_street(q):
    """A row of shell stands under pagoda tents: the client's stand leads, neighbours stay neutral."""
    mood(M("expo_street", "day"), q)
    carpet = box_uv("aisle", 24, 2.6, 0.01, {"side": mat("aisle", carpet_col(), 0.95)}); carpet.location = (0, -2.6, 0.005)
    ch = chair_proto("booth")
    nb = [t("npanel_b1"), t("npanel_b2"), t("npanel_b3")]
    for i, x in enumerate((-6.2, -3.1, 0, 3.1, 6.2)):
        if i == 2:
            octanorm((x, 0, 0), booth_back(), booth_side(), t("fascia"), t("counter"), True, carpet=L("booth.carpet", "#5B5E66"), chairs=ch)
        else:
            octanorm((x, 0, 0), nb, nb[:2], t("neutral_fascia"), None, True, carpet="#6A6D74")
        if L("tents.over_booths", True):
            pagoda((x, -0.25, 0), 3.1, 2.75, 1.25, t("valance") if i == 2 else None, fabric=L("tents.fabric", "#FBFBFA"))
    ch.location = (80, 80, 0)
    facade(L("env.facade_y_expo", 5.5))
    camera((4.6, -8.8, 1.75), (-0.4, 0.2, 1.75), 28)


def flag(loc, rz=0):
    bm = bmesh.new(); bm_cyl(bm, (0, 0, 0), (0, 0, 3.0), 0.012, 8); bm_cyl(bm, (-0.25, 0, 0), (0.25, 0, 0.01), 0.01, 6); bm_cyl(bm, (0, -0.25, 0), (0, 0.25, 0.01), 0.01, 6)
    p = bm_obj("fpole", bm, ALU); p.location = loc
    me = bpy.data.meshes.new("flagm"); bmf = bmesh.new(); uv = bmf.loops.layers.uv.new("UVMap"); N = 20; vs = []
    for i in range(N + 1):
        tt = i / N; z = 0.6 + 2.35 * tt; wdt = 0.55 * math.sin(math.pi * min(1, tt * 1.05)) ** 0.6 + 0.02
        vs.append((bmf.verts.new((0.02, 0, z)), bmf.verts.new((0.02 + wdt, 0.06 * math.sin(tt * 3), z)), tt))
    for i in range(N):
        a0, b0, t0 = vs[i]; a1, b1, t1 = vs[i + 1]
        f = bmf.faces.new((a0, b0, b1, a1))
        for l, u in zip(f.loops, [(0, t0), (1, t0), (1, t1), (0, t1)]):
            l[uv].uv = u
    f = bm_obj("flag", bmf, mat("flagm", tex=t("flag"), rough=0.7), sm=True); f.location = loc
    f.modifiers.new("s", "SOLIDIFY").thickness = 0.004
    for o in (p, f):
        o.rotation_euler = (0, 0, math.radians(rz))


def S_tents(q):
    mood(M("tents", "day"), q)
    carpet = box_uv("rc", 2.2, 30, 0.01, {"side": mat("aisle", carpet_col(), 0.95)}); carpet.location = (-3.9, -2, 0.005)
    ch = chair_proto("conference")
    for y in (0, 5.05, 10.1):
        pagoda((0, y, 0), 5.0, 2.6, 2.1, t("valance"), fabric=L("tents.fabric", "#FBFBFA"))
    for k, (x, y) in enumerate([(-1.2, -1.2), (0, -1.2), (1.2, -1.2), (-1.2, 0), (0, 0), (1.2, 0)]):
        place_chair(ch, (x, y + 0.6, 0), (k % 3 - 1) * 4)
    rt = box_uv("reg", 2.0, 0.6, 1.0, {"front": mat("df", tex=t("desk_front"), rough=0.45), "side": mat("ds", "#FFFFFF", 0.4), "top": mat("dt", "#FFFFFF", 0.3)}, bevel=0.008)
    rt.location = (0, 2.9, 0.5); rt.rotation_euler = (0, 0, math.radians(180))
    if L("tents.flags", True):
        for y in (-3.2, -0.8, 1.6):
            flag((-2.9, y, 0), 0)
    ch.location = (90, 90, 0)
    facade(L("env.facade_y_tents", 15.5))
    camera((-5.2, -9.6, 1.7), (0.4, 2.6, 1.9), 26)


# ---------------------------------------------------------------- stage and AV

def S_stage(q):
    """Conference stage. look.json stage.screens = wide (one 8x3 wall + two portrait sides) | triple (three equal 16:9
    walls); stage.skirt, stage.edge (LED edge colour), stage.seats (VIP chairs on stage), stage.wash (side light colour)."""
    mood(M("stage", "night"), q)
    back = box_uv("rb", 40, 0.2, 12, {"side": mat("rbm", L("stage.room", "#0B0B0D"), 0.9)}); back.location = (0, 4.5, 6)
    sk = L("stage.skirt", "#141416")
    st = box_uv("stage", 11.0, 5.0, 0.8, {"front": mat("skirt", sk, 0.8), "side": mat("skirt", sk, 0.8), "top": mat("deck", L("stage.deck", "#1B1B1E"), 0.35)}, bevel=0.01)
    st.location = (0, 1.5, 0.4)
    edge = box_uv("edge", 11.0, 0.02, 0.04, {"side": mat("edgeg", L("stage.edge", RED), 0.3, emit=3.0)}); edge.location = (0, -1.01, 0.74)
    z0 = 0.8
    if L("stage.screens", "wide") == "triple":
        for x, k in ((-4.1, "led_left"), (0, "led_main"), (4.1, "led_right")):
            tex_panel("led" + k, 3.6, 2.03, t(k, "led_main"), (x, 3.6, z0 + 0.8 + 1.0), emit=2.2, rough=0.3, d=0.1, side="#050506")
    else:
        tex_panel("led", 8.0, 3.0, t("led_main"), (0, 3.6, z0 + 0.6 + 1.5), emit=2.2, rough=0.3, d=0.12, side="#050506")
        for x in (-5.4, 5.4):
            tex_panel("ledside", 1.5, 3.0, t("led_side"), (x, 3.4, z0 + 0.6 + 1.5), emit=2.0, rough=0.3, d=0.1, side="#050506")
    if L("stage.truss", True):
        bm = bmesh.new()
        for x in (-6.6, 6.6):
            truss(bm, (x, 3.0, 0), (x, 3.0, 6.0))
        truss(bm, (-6.6, 3.0, 6.0), (6.6, 3.0, 6.0)); truss(bm, (-6.6, -0.8, 6.0), (6.6, -0.8, 6.0))
        for x in (-6.6, 6.6):
            truss(bm, (x, 3.0, 6.0), (x, -0.8, 6.0))
        bm_obj("truss", bm, mat("trussm", L("stage.truss_color", "#2A2A2D"), 0.35, metal=0.85))
        for x in (-7.3, 7.3):
            line_array((x, -0.4, 5.6), 7, 0)
    for x in (-7.3, 7.3):
        sub((x, -1.4, 0.275), 0)
    pod = box_uv("pod", 0.75, 0.5, 1.15, {"front": mat("podf", tex=t("podium"), rough=0.4), "side": mat("pods", L("stage.podium_side", "#151517"), 0.45), "top": mat("podt", "#0E0E10", 0.3)}, bevel=0.01)
    pod.location = (-3.2, 0.2, z0 + 0.575); pod.rotation_euler = (0, 0, math.radians(16))
    mic_stand((-3.15, -0.05, z0), 196, 1.22)
    for k, x in enumerate((0.4, 1.55, 2.7, 3.85)):
        vip_seat((x, 1.0, z0), (14, 6, -6, -14)[k], 1)
    gold_table((2.12, 0.6, z0), 0.4, 0.4)
    ch = chair_proto("conference")
    for row in range(5):
        for i in range(14):
            place_chair(ch, (-6.0 + i * 0.85 + (row % 2) * 0.2, -3.6 - row * 1.05, 0), 180)   # 180: audience faces the stage
    ch.location = (90, 90, 0)
    for x in (-4.5, -1.5, 1.5, 4.5):
        spot((x, -4.5, 6.2), (x * 0.5, 1.0, 1.4), 2600, 38)
    wash = L("stage.wash", RED); wr, wg, wb = (int(wash[i:i + 2], 16) / 255 for i in (1, 3, 5))
    for x in (-6.6, 6.6):
        spot((x, 3.0, 6.4), (x * 0.3, 0.4, 0.8), 1400, 30, (max(wr, .25), max(wg, .25), max(wb, .25)))
    area((0, -9, 4), (0, 1, 1.5), 500, 10)
    camera((1.2, -12.4, 2.6), (0.2, 1.4, 2.4), 25)


def S_av_rig(q):
    mood(M("av_rig", "night"), q)
    cyclorama(L("av.backdrop", "#141416"), 0.7, depth=6)
    if L("av.led_backdrop", True) and "led_main" in TX:
        tex_panel("avled", 8.0, 3.0, t("led_main"), (0, 4.6, 2.6), emit=1.6, rough=0.3, d=0.12, side="#050506")
    else:
        glow = box_uv("glow", 9, 0.05, 6, {"side": mat("gl", L("av.glow", DEEP), 1.0, emit=0.25)}); glow.location = (0, 5.8, 3.0)
    for x in (-1.9, 1.9):
        bm = bmesh.new(); bm_cyl(bm, (x, 0.6, 0), (x, 0.6, 1.6), 0.02)
        for a in (0, 120, 240):
            r = math.radians(a); bm_cyl(bm, (x, 0.6, 0.7), (x + math.cos(r) * 0.55, 0.6 + math.sin(r) * 0.55, 0), 0.014)
        bm_obj("tripod", bm, mat("tri", "#1B1B1D", 0.4, metal=0.7))
        spk = box_uv("top", 0.42, 0.38, 0.68, {"front": mat("grill", tex=t("speaker_grill"), rough=0.7), "side": mat("lacab", "#151517", 0.55)}, bevel=0.015)
        spk.location = (x, 0.6, 1.95); spk.rotation_euler = (0, 0, math.radians(-12 if x > 0 else 12))
        sub((x, 0.2, 0.275), 12 if x < 0 else -12)
    mon = box_uv("wedge", 0.6, 0.45, 0.32, {"front": mat("grill", tex=t("speaker_grill"), rough=0.7), "side": mat("lacab", "#151517", 0.55)}, bevel=0.012)
    mon.location = (-0.7, -1.0, 0.18); mon.rotation_euler = (math.radians(-35), 0, math.radians(15))
    tex_panel("tv", 1.45, 0.82, t("confidence"), (0.55, 0.9, 1.45), 0, emit=1.8, rough=0.25, d=0.05, side="#08080A")
    bm = bmesh.new(); bm_cyl(bm, (0.55, 0.95, 0), (0.55, 0.95, 1.05), 0.03); bm_box(bm, (0.55, 0.95, 0.02), (0.6, 0.45, 0.03))
    bm_obj("tvstand", bm, mat("tri", "#1B1B1D", 0.4, metal=0.7))
    desk = box_uv("desk", 1.3, 0.7, 0.75, {"side": mat("deskm", "#1A1A1C", 0.6), "front": mat("deskf", tex=t("counter"), rough=0.5)}, bevel=0.01); desk.location = (0.1, -0.9, 0.375)
    mx = box_uv("mixer", 0.9, 0.55, 0.08, {"side": mat("mixm", "#232326", 0.4, metal=0.3)}, bevel=0.01); mx.location = (0.1, -0.85, 0.79); mx.rotation_euler = (math.radians(8), 0, 0)
    bm = bmesh.new()
    for i in range(12):
        for j in range(3):
            bm_box(bm, (-0.3 + i * 0.055, -0.95 + j * 0.13, 0.84 + j * 0.018), (0.018, 0.03, 0.02))
    bm_obj("faders", bm, mat("fad", "#D9D9DC", 0.3, metal=0.6))
    bm = bmesh.new()
    for i in range(12):
        bm_box(bm, (-0.3 + i * 0.055, -0.62, 0.885), (0.03, 0.03, 0.012))
    bm_obj("leds", bm, mat("ledr", L("av.leds", RED), 0.3, emit=6))
    for x, rz in ((-1.1, 160), (1.35, 210)):
        mic_stand((x, -0.2, 0), rz, 1.45)
    for x in (-3, 3):
        spot((x, -3.5, 4.5), (0, 0.4, 0.9), 900, 40)
    gc = L("av.glow", DEEP); gr, gg, gb = (int(gc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    spot((0, 3.5, 4.5), (0, 0, 1.2), 1200, 50, (max(gr, .3), max(gg, .3), max(gb, .3)))
    area((0, -5, 2.5), (0, 0, 1), 250, 6)
    camera((0.9, -6.4, 1.7), (0.05, 0.2, 1.0), 33)


# ---------------------------------------------------------------- hospitality

def S_vip(q):
    mood(M("vip", "warm"), q)
    room = box_uv("rw", 30, 0.2, 9, {"side": mat("rwm", L("env.wall", "#EFEDEA"), 0.9)}); room.location = (0, 2.4, 4.5)
    tex_panel("bd", 6.0, 2.31, t("vip_backdrop"), (0, 2.2, 1.155 + 0.1), 0, rough=0.6, d=0.06)
    rug = box_uv("rug", 5.0, 3.2, 0.012, {"side": mat("rugm", L("vip.rug", RED), 0.95)}, bevel=0.004); rug.location = (0, 0.1, 0.006)
    vip_seat((0, 1.15, 0), 0, 3)                      # 0 = facing the camera (front is -Y)
    vip_seat((-2.0, 0.05, 0), 62, 1); vip_seat((2.0, 0.05, 0), -62, 1)
    gold_table((0, 0.05, 0), 0.5, 0.40)
    for x in (-1.32, 1.32):
        gold_table((x, 1.25, 0), 0.25, 0.55)
    for x in (-2.0, 0, 2.0):
        spot((x, -1.0, 3.4), (x * 0.8, 1.6, 0.9), 320, 60, (1, 0.92, 0.8))
    camera((0.4, -5.4, 1.45), (0, 0.9, 0.85), 30)


def S_seating(q):
    """Product shot of the chair family: gala chair, conference chair, VIP armchair, side table."""
    mood(M("seating", "studio"), q)
    g = chair_proto("gala"); g.location = (-1.35, 0.3, 0); g.rotation_euler = (0, 0, math.radians(-25))
    w = chair_proto("conference"); w.location = (-0.5, 0.55, 0); w.rotation_euler = (0, 0, math.radians(10))
    vip_seat((0.75, 0.45, 0), -22, 1)
    gold_table((1.75, 0.1, 0), 0.32, 0.52)
    rug = box_uv("rug", 4.6, 2.6, 0.01, {"side": mat("rugm", L("vip.rug", RED), 0.95)}, bevel=0.004); rug.location = (0.1, 0.35, 0.005)
    camera((0.15, -3.9, 1.2), (0.15, 0.4, 0.5), 32)


def S_banquet(q):
    mood(M("banquet", "night"), q)
    back = box_uv("bw", 40, 0.2, 10, {"side": mat("bwm", L("banquet.wall", "#1A0E10"), 0.9)}); back.location = (0, 9.5, 5)
    tex_panel("led", 7.0, 2.625, t("led_main"), (0, 9.2, 0.6 + 1.6), emit=2.0, rough=0.3, d=0.12, side="#050506")
    st = box_uv("stg", 9, 2.5, 0.5, {"side": mat("stg", L("stage.skirt", "#141416"), 0.6)}); st.location = (0, 8.2, 0.25)
    ch = chair_proto("gala")
    for r, y in enumerate((-1.0, 2.4, 5.6)):
        for x in ((-4.6, -1.5, 1.6, 4.7) if r != 1 else (-3.05, 0.05, 3.15)):
            round_table((x, y, 0), chairs=ch)
    ch.location = (90, 90, 0)
    if L("banquet.festoon", False):
        for i in range(7):
            for j in range(3):
                d = bpy.data.lights.new("bulb", "POINT"); d.energy = 25; d.color = (1, 0.8, 0.55); d.shadow_soft_size = 0.05
                o = bpy.data.objects.new("bulb", d); o.location = (-6 + i * 2, -1 + j * 3.3, 3.6); link(o)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=o.location); b = bpy.context.object; b.data.materials.append(mat("bulbm", "#FFD9A0", 0.3, emit=12))
    uc = L("banquet.uplight", None)
    if uc:                                              # wall washers along the back wall, in the brand's accent
        ur, ug, ub = (int(uc[i:i + 2], 16) / 255 for i in (1, 3, 5))
        for x in (-12, -9, -6, 6, 9, 12):
            spot((x, 8.9, 0.15), (x, 9.4, 6.0), 900, 28, (ur, ug, ub))
    for x in (-4, 0, 4):
        spot((x, -5, 6), (x * 0.6, 2.5, 0.8), 2600, 45, (1, 0.88, 0.75))
    area((0, -8, 3), (0, 2, 1), 400, 10)
    camera((5.8, -7.2, 2.6), (-0.2, 2.6, 0.7), 27)


def S_registration(q):
    mood(M("registration", "studio"), q)
    room = box_uv("rw", 30, 0.2, 9, {"side": mat("rwm", L("env.wall", "#F1F0EE"), 0.9)}); room.location = (0, 2.6, 4.5)
    tex_panel("mw", 4.0, 2.4, t("media_wall"), (0, 1.9, 1.2), rough=0.55, d=0.05)
    d = box_uv("desk", 2.6, 0.7, 1.05, {"front": mat("df", tex=t("desk_front"), rough=0.45), "side": mat("ds", L("booth.counter_side", "#FFFFFF"), 0.4), "top": mat("dt", "#FFFFFF", 0.25)}, bevel=0.01)
    d.location = (0, 0.1, 0.525)
    tv = tex_panel("tv", 0.9, 0.51, t("confidence"), (-0.6, 0.25, 1.36), 0, emit=1.4, rough=0.25, d=0.03, side="#08080A")
    tv.rotation_euler = (math.radians(-8), 0, 0)
    for x in (-2.4, 2.4):
        flag((x, 0.6, 0), 0)                            # 0 keeps the flag text readable from the camera
    camera((1.4, -5.6, 1.6), (0, 0.6, 1.1), 32)


# ---------------------------------------------------------------- awards, wayfinding, badges

def glass(name, tint="#F4F8FF", rough=0.02):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(tint), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Transmission Weight"].default_value = 1.0; b.inputs["IOR"].default_value = 1.5
    return m


def arch_prism(name, w, h, d, m, seg=32):
    """Extruded arch (rectangle with a round top), standing on z=0, centred on x, depth along y. UVs map the front face
    0-1 so an etched texture can sit on it."""
    r = w / 2; hs = h - r; pts = [(-r, 0.0), (r, 0.0), (r, hs)]
    pts += [(r * math.cos(math.pi * i / seg), hs + r * math.sin(math.pi * i / seg)) for i in range(1, seg)]
    pts += [(-r, hs)]
    bm = bmesh.new(); fr = [bm.verts.new((x, -d / 2, z)) for x, z in pts]; bk = [bm.verts.new((x, d / 2, z)) for x, z in pts]
    bm.faces.new(fr[::-1]); bm.faces.new(bk); n = len(pts)
    for i in range(n):
        bm.faces.new((fr[i], fr[(i + 1) % n], bk[(i + 1) % n], bk[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)   # glass needs outward normals or it renders as grey fog
    o = bm_obj(name, bm, m); bv = o.modifiers.new("bev", "BEVEL"); bv.width = min(w, d) * 0.06; bv.segments = 3
    return o


def trophy(loc, s=1.0, rz=0):
    """Award: an arch of clear crystal with the mark etched on its face, on a solid plinth with an engraved plate.
    look.json trophy = {shape: arch|slab, plinth: #hex, metal: true}; textures trophy_mark (alpha PNG), trophy_plate."""
    root = empty("trophy", loc, (0, 0, rz))
    W, H, D = 0.16 * s, 0.30 * s, 0.05 * s
    pl = box_uv("plinth", W * 1.35, D * 2.0, 0.07 * s, {"front": mat("plf", tex=t("trophy_plate"), rough=0.3, metal=0.0) if "trophy_plate" in TX else mat("plm", L("trophy.plinth", GOLD), 0.25, metal=0.9 if L("trophy.metal", True) else 0),
                                                         "side": mat("plm", L("trophy.plinth", GOLD), 0.25, metal=0.9 if L("trophy.metal", True) else 0)}, bevel=0.003 * s)
    pl.location = (0, 0, 0.035 * s); pl.parent = root
    tm = L("trophy.material", "crystal")              # crystal | gold | #hex (solid lacquer)
    cm = glass("crys") if tm == "crystal" else mat("trm", L("trophy.gold", "#D9A845") if tm == "gold" else tm, 0.3, metal=1.0 if tm == "gold" else 0.0, coat=0.3)
    if L("trophy.shape", "arch") == "slab":
        cr = box_uv("crystal", W, D, H, {"side": cm}, bevel=0.004 * s); cr.location = (0, 0, 0.07 * s + H / 2)
    else:
        cr = arch_prism("crystal", W, H, D, cm); cr.location = (0, 0, 0.07 * s)
    cr.parent = root
    if "trophy_mark" in TX:
        me = bpy.data.meshes.new("etch"); hw = W * 0.34
        me.from_pydata([(-hw, 0, -hw), (hw, 0, -hw), (hw, 0, hw), (-hw, 0, hw)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name="UVMap")
        for li, u in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
            uv.data[li].uv = u
        e = bpy.data.objects.new("etch", me); link(e); e.data.materials.append(mat("etchm", "#FFFFFF", 0.6, tex=t("trophy_mark"), alpha_tex=True, emit=0.15))
        e.location = (0, -D / 2 - 0.0008, 0.07 * s + H * 0.58); e.parent = root
    return root


def S_trophy(q):
    """Award product shot: three crystals on a low plinth, one light from above, rim light in the accent."""
    mood(M("trophy", "night"), q)
    cyclorama(L("trophy.backdrop", "#0B0D12"), 0.6, depth=3)
    plinth = box_uv("stagep", 1.4, 0.6, 0.12, {"side": mat("stg", L("trophy.stand", "#14161D"), 0.35), "top": mat("stgt", L("trophy.stand_top", "#1A1D26"), 0.18)}, bevel=0.01)
    plinth.location = (0, 0.1, 0.06)
    for x, sc, rz in ((-0.36, 0.9, 14), (0, 1.12, 0), (0.36, 0.9, -14)):
        trophy((x, 0.1, 0.12), sc, rz)
    spot((0, -0.6, 2.6), (0, 0.1, 0.3), 260, 26, (1, 0.97, 0.92))
    ac = L("accent", GOLD); ar, ag, ab = (int(ac[i:i + 2], 16) / 255 for i in (1, 3, 5))
    spot((0, 1.6, 0.9), (0, 0.1, 0.35), 220, 40, (ar, ag, ab)); spot((-1.4, 0.8, 0.8), (0, 0.1, 0.3), 90, 40, (ar, ag, ab))
    area((-1.6, -1.2, 0.9), (0, 0.1, 0.3), 28, 0.6); area((1.7, -0.6, 0.5), (0, 0.1, 0.3), 6, 0.4)
    fx = L("trophy.frame_x", 0.0)                     # >0 leaves room for type on the left of the frame
    camera((0.05 - fx, -1.75, 0.42), (-fx, 0.1, 0.31), L("trophy.lens", 58), dof=2.8)


def totem(loc, tex, rz=0, w=0.8, h=2.1, d=0.25):
    root = empty("totem", loc, (0, 0, rz))
    b = box_uv("tot", w, d, h, {"front": mat("totf" + tex[-10:], tex=tex, rough=0.45), "back": mat("totb" + tex[-10:], tex=tex, rough=0.45),
                                "side": mat("tots", L("wayfinding.side", "#FFFFFF"), 0.4)}, bevel=0.012)
    b.location = (0, 0, h / 2 + 0.04); b.parent = root
    base = box_uv("totbase", w + 0.06, d + 0.06, 0.04, {"side": mat("totbm", L("wayfinding.base", "#1A1A1C"), 0.3, metal=0.6)}); base.location = (0, 0, 0.02); base.parent = root
    return root


def S_wayfinding(q):
    """Lobby wayfinding: three freestanding totems (textures totem_1..3, or one totem.png) and the room around them."""
    mood(M("wayfinding", "warm"), q)
    room = box_uv("rw", 30, 0.2, 9, {"side": mat("rwm", L("env.wall", "#EFEDEA"), 0.9)}); room.location = (0, 3.4, 4.5)
    texs = [t(f"totem_{i}", "totem") for i in (1, 2, 3)]
    for (x, y, rz), tx in zip(((-1.5, 0.9, 14), (0.0, 0.3, 0), (1.55, 1.2, -16)), texs):
        totem((x, y, 0), tx, rz)
    for x in (-2.5, 0, 2.5):
        spot((x, -2.4, 4.2), (x * 0.6, 0.8, 1.2), 520, 50, (1, 0.94, 0.86))
    camera((0.3, -5.6, 1.45), (0, 0.6, 1.15), 32)


def S_badges(q):
    """Delegate badges on lanyards, one per role (textures badge_1..4 or badge, lanyard)."""
    mood(M("badges", "studio"), q)
    bm = bmesh.new(); bm_cyl(bm, (-0.75, 0.05, 0.62), (0.75, 0.05, 0.62), 0.006, 16); bm_obj("rail", bm, mat("railm", L("accent", GOLD), 0.25, metal=0.9))
    bw, bh = 0.105, 0.148
    for i, x in enumerate((-0.24, -0.08, 0.08, 0.24)):
        tx = t(f"badge_{i + 1}", "badge"); rz = (-9, 4, -3, 8)[i]
        root = empty("b", (x, 0.05, 0), (0, 0, rz))
        card = box_uv("card", bw, 0.002, bh, {"front": mat(f"bf{i}", tex=tx, rough=0.35, coat=0.4), "side": mat("bs", "#FFFFFF", 0.4)}, bevel=0.0006)
        card.location = (0, -0.002, 0.62 - 0.30 - bh / 2); card.parent = root
        clip = box_uv("clip", 0.014, 0.004, 0.022, {"side": mat("clipm", "#C9CCD1", 0.25, metal=0.9)}); clip.location = (0, -0.003, 0.62 - 0.30 + 0.008); clip.parent = root
        for sgn in (-1, 1):                              # two straps meeting at the clip
            ln = 0.31; ang = math.degrees(math.atan2(0.035, 0.30))
            sp = box_uv("strap", 0.018, 0.0012, ln, {"side": mat("lan", tex=t("lanyard", "fascia"), rough=0.6)})
            sp.location = (sgn * 0.0175, -0.002, 0.62 - 0.15); sp.rotation_euler = (0, math.radians(sgn * ang), 0); sp.parent = root
    camera((0.03, -0.95, 0.30), (0, 0.05, 0.30), 50, dof=5.6)


SCENES = {"booth": S_booth, "expo_street": S_expo_street, "tents": S_tents, "stage": S_stage, "av_rig": S_av_rig,
          "vip": S_vip, "seating": S_seating, "banquet": S_banquet, "registration": S_registration,
          "trophy": S_trophy, "wayfinding": S_wayfinding, "badges": S_badges}

if __name__ == "__main__":
    import json
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(); ap.add_argument("--look", required=True); ap.add_argument("--tex", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--scenes", default=None); ap.add_argument("--quality", default="draft")
    ap.add_argument("--plain", action="store_true", help="ignore look.json premium (fast layout checks)")
    a = ap.parse_args(argv)
    LOOK.update(json.load(open(a.look)))
    RED = L("primary", RED); DEEP = L("deep", RED); GOLD = L("accent", GOLD); BLACK = L("dark", BLACK)
    for f in os.listdir(a.tex):
        if f.endswith(".png"):
            TX[f[:-4]] = os.path.abspath(os.path.join(a.tex, f))
    os.makedirs(a.out, exist_ok=True); q = Q[a.quality]
    PREM = bool(L("premium.assets")) and not a.plain
    if PREM:
        import premium
        premium.setup(L, L("premium.assets"))
    names = (a.scenes or ",".join(L("scenes", list(SCENES)))).split(",")
    for name in names:
        t0 = time.time(); SCENES[name](q)
        if PREM:
            import premium, dress
            premium.photographic(q); dress.DRESS[name](L)
        bpy.context.scene.render.filepath = os.path.join(os.path.abspath(a.out), f"{name}.png")
        bpy.ops.render.render(write_still=True); _IMG.clear()
        if PREM:
            premium.clear()
        print(f"rendered {name} in {time.time()-t0:.0f}s", flush=True)
