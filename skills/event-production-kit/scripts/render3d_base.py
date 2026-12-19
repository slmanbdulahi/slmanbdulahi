#!/usr/bin/env python3
"""Photoreal 3D product mockups with Blender (bpy, Cycles).

Usage:
  python3 render3d.py --textures TEXDIR --out RENDERDIR [--scenes mugs,bottles,...] [--quality draft|final]

TEXDIR comes from build_book.py --export-textures (textures.json + PNGs).
Each scene renders one 1600x1000 (final) image in the studio style of the user's own books:
floating objects, 10-25 degree tilt, brand-colour cyclorama, soft key light, contact shadow,
two colourways side by side.
"""
import argparse, json, math, os, sys, time
import bpy
import bmesh
from mathutils import Vector, Matrix

Q = {"draft": dict(res=(800, 500), samples=16), "final": dict(res=(1600, 1000), samples=40, psamples=128), "hi": dict(res=(2400, 1500), samples=64, psamples=256)}


# ---------------------------------------------------------------- basics

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def reset(q, bg="#1D3F8A", look="studio"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = q["samples"]; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = q["res"]; sc.render.resolution_percentage = 100
    # Standard keeps brand colours accurate (AgX desaturates them); exposure tuned for the studio rig
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = -0.35
    sc.render.image_settings.file_format = "PNG"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*[c * 0.6 + 0.4 for c in lin(bg)], 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
    return sc


_IMG = {}


def img(path):
    if path not in _IMG:
        _IMG[path] = bpy.data.images.load(path)
    return _IMG[path]


def mat(name, col="#FFFFFF", rough=0.45, tex=None, metal=0.0, emit=0.0, alpha_tex=False, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(col), 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.08
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(tex); t.interpolation = "Cubic"
        t.extension = "CLIP" if alpha_tex else "EXTEND"
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha_tex:
            nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        if emit:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    elif emit:
        b.inputs["Emission Color"].default_value = (*lin(col), 1); b.inputs["Emission Strength"].default_value = emit
    return m


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o); return o


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; link(e); return e


def parent(child, par):
    child.parent = par


# ---------------------------------------------------------------- environment

def cyclorama(col, rough=0.85, z0=0.0, depth=6.0, height=14.0):
    me = bpy.data.meshes.new("cyc")
    prof = [(-40, z0), (-10, z0), (0, z0), (depth - 3, z0)] + \
           [(depth - 3 + 3 * math.sin(i / 20 * math.pi / 2), z0 + 3 - 3 * math.cos(i / 20 * math.pi / 2)) for i in range(1, 21)] + [(depth, z0 + height)]
    pts = []
    for x in (-60, 60):
        for y, z in prof:
            pts.append((x, y, z))
    n = len(prof)
    me.from_pydata(pts, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    o = bpy.data.objects.new("cyc", me); link(o); smooth(o)
    o.data.materials.append(mat("cyc", col, rough)); o.is_holdout = False
    return o


def studio_lights(strength=1.0, warm=False):
    def area(name, loc, target, energy, size, col=(1, 1, 1)):
        d = bpy.data.lights.new(name, "AREA"); d.energy = energy * strength; d.size = size; d.color = col
        o = bpy.data.objects.new(name, d); o.location = loc; link(o)
        direction = Vector(target) - Vector(loc); o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return o
    area("key", (-6, -7, 9), (0, 0, 1), 1800, 7, (1, 0.97, 0.93) if warm else (1, 1, 1))
    area("fill", (8, -6, 4), (0, 0, 1), 500, 6)
    area("rim", (2, 9, 7), (0, 0, 1), 900, 5)


def sky_world(sun_elev=35, sun_rot=150, strength=0.35):
    sc = bpy.context.scene; w = sc.world; nt = w.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "NISHITA"
    except Exception:
        pass
    try:
        sky.sun_elevation = math.radians(sun_elev); sky.sun_rotation = math.radians(sun_rot)
        sky.altitude = 200; sky.air_density = 1.0; sky.dust_density = 0.6
    except Exception:
        pass
    nt.links.new(sky.outputs["Color"], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = strength


def clouds_backdrop(loc=(0, 60, 10), size=200):
    """Large emissive backdrop plane with procedural clouds, so skies read as 'blue sky with clouds'."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=(math.pi / 2, 0, 0)); p = bpy.context.object
    m = bpy.data.materials.new("clouds"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 2.6, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.0; noise.inputs["Detail"].default_value = 12; noise.inputs["Roughness"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[1].position = 0.72
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); grad = nt.nodes.new("ShaderNodeValToRGB")
    grad.color_ramp.elements[0].color = (*lin("#9CC4EE"), 1); grad.color_ramp.elements[1].color = (*lin("#2F6FC2"), 1)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["B"].default_value = (1, 1, 1, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], grad.inputs["Fac"]); nt.links.new(grad.outputs["Color"], mix.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Factor"]); nt.links.new(mix.outputs["Result"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 1.0; nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    p.data.materials.append(m)
    p.visible_shadow = False
    return p


def floor_plane(col="#B8B1A7", rough=0.6, size=80, wood=False):
    bpy.ops.mesh.primitive_plane_add(size=size); f = bpy.context.object
    m = mat("floor", col, rough)
    if wood:
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        wave = nt.nodes.new("ShaderNodeTexWave"); wave.inputs["Scale"].default_value = 1.2; wave.inputs["Distortion"].default_value = 6; wave.inputs["Detail"].default_value = 4
        ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*lin("#A9825A"), 1); ramp.color_ramp.elements[1].color = (*lin("#C9A27A"), 1)
        nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    f.data.materials.append(m)
    return f


def camera(loc, target, lens=50, dof=None):
    d = bpy.data.cameras.new("cam"); d.lens = lens
    o = bpy.data.objects.new("cam", d); o.location = loc; link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if dof:
        d.dof.use_dof = True; d.dof.focus_distance = (Vector(target) - Vector(loc)).length; d.dof.aperture_fstop = dof
    bpy.context.scene.camera = o
    return o


# ---------------------------------------------------------------- mesh builders

def box_uv(name, sx, sy, sz, mats, bevel=0.0):
    """Box centred at origin with full 0-1 UVs per face. mats: dict face->material among
    'front'(-Y) 'back'(+Y) 'left'(-X) 'right'(+X) 'top'(+Z) 'bottom'(-Z), missing faces use 'side'."""
    x, y, z = sx / 2, sy / 2, sz / 2
    V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    F = {"front": (0, 1, 5, 4), "back": (2, 3, 7, 6), "left": (3, 0, 4, 7), "right": (1, 2, 6, 5), "top": (4, 5, 6, 7), "bottom": (3, 2, 1, 0)}
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], list(F.values()))
    order = list(F.keys())
    slots = []
    for k in order:
        m = mats.get(k, mats.get("side"))
        if m not in slots:
            slots.append(m)
    for m in slots:
        me.materials.append(m)
    uvl = me.uv_layers.new(name="UVMap")
    for pi, poly in enumerate(me.polygons):
        poly.material_index = slots.index(mats.get(order[pi], mats.get("side")))
        for li, uv in zip(poly.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            uvl.data[li].uv = uv
    o = bpy.data.objects.new(name, me); link(o)
    if bevel:
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 3; bv.limit_method = "ANGLE"
        try:
            bv.harden_normals = True
        except Exception:
            pass
    return o


def lathe(name, profile, segs=96, uv_wrap=True, cap_top=False):
    """Revolve a list of (r, z) points around Z. UV: u = angle, v = z normalised (for wrap labels)."""
    bm = bmesh.new(); rings = []
    zmin = min(z for r, z in profile); zmax = max(z for r, z in profile)
    for r, z in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    uv = bm.loops.layers.uv.new("UVMap")
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
            us = [i / segs, (i + 1) / segs, (i + 1) / segs, i / segs]
            zs = [profile[k][1], profile[k][1], profile[k + 1][1], profile[k + 1][1]]
            for l, u, z in zip(f.loops, us, zs):
                l[uv].uv = (u, (z - zmin) / (zmax - zmin + 1e-9))
    if cap_top:
        f = bm.faces.new(rings[-1]);
        for l in f.loops:
            l[uv].uv = (0.001, 0.999)
    bm.normal_update()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); smooth(o)
    return o


def tube_curve(name, pts, radius, m, flat=None):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius; cu.bevel_resolution = 6
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu); link(o); o.data.materials.append(m)
    return o


def ribbon(name, pts, width, m):
    """Flat textured strip along a path (lanyards, straps). Texture u runs along the strip."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); left = []; right = []
    P = [Vector(p) for p in pts]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        side = t.cross(Vector((0, 1, 0)))
        if side.length < 1e-3:
            side = t.cross(Vector((1, 0, 0)))
        side.normalize()
        left.append(bm.verts.new(p - side * width / 2)); right.append(bm.verts.new(p + side * width / 2))
    L = 0; acc = [0]
    for i in range(1, len(P)):
        L += (P[i] - P[i - 1]).length; acc.append(L)
    for i in range(len(P) - 1):
        f = bm.faces.new((left[i], right[i], right[i + 1], left[i + 1]))
        for l, (u, v) in zip(f.loops, [(acc[i] / L, 0), (acc[i] / L, 1), (acc[i + 1] / L, 1), (acc[i + 1] / L, 0)]):
            l[uv].uv = (u, v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o); smooth(o); o.data.materials.append(m)
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.004
    return o


# ---------------------------------------------------------------- products (units: ~1 = 10 cm)

def mug(T, wrap, body="#FFFFFF", inner=None, handle=None):
    root = empty("mug")
    prof = [(0.0, 0.0), (0.38, 0.0), (0.41, 0.02), (0.41, 0.95), (0.40, 0.97), (0.37, 0.97), (0.37, 0.06), (0.0, 0.06)]
    outer = lathe("mug_outer", prof[1:5], 128)
    outer.data.materials.append(mat("mugwrap", body, 0.12, wrap, coat=0.6)); parent(outer, root)
    rest = lathe("mug_rest", [(0.0, 0.0), (0.38, 0.0), (0.41, 0.02)] , 96); rest.data.materials.append(mat("mugbase", body, 0.2)); parent(rest, root)
    lip = lathe("mug_lip", [(0.41, 0.95), (0.40, 0.975), (0.385, 0.98), (0.37, 0.965), (0.37, 0.06), (0.0, 0.06)], 128)
    lip.data.materials.append(mat("muginner", inner or body, 0.12, coat=0.6)); parent(lip, root)
    hp = [(0.40, 0, 0.78), (0.62, 0, 0.80), (0.70, 0, 0.55), (0.60, 0, 0.26), (0.40, 0, 0.22)]
    h = tube_curve("handle", [(x, y, z) for x, y, z in hp], 0.045, mat("mughandle", handle or body, 0.12, coat=0.6)); parent(h, root)
    h.data.bevel_resolution = 8
    return root


def bottle(T, wrap, body="#4189DD", cap="#222222"):
    root = empty("bottle")
    prof = [(0.001, 0.0), (0.30, 0.0), (0.33, 0.03), (0.33, 1.95), (0.30, 2.08), (0.16, 2.22), (0.13, 2.26), (0.13, 2.32)]
    b = lathe("btl", prof, 128); b.data.materials.append(mat("btl", body, 0.28, wrap, metal=0.2, coat=0.3)); parent(b, root)
    c = lathe("cap", [(0.001, 2.30), (0.15, 2.30), (0.155, 2.33), (0.155, 2.52), (0.13, 2.56), (0.001, 2.56)], 64, cap_top=True)
    c.data.materials.append(mat("cap", cap, 0.35)); parent(c, root)
    ring = tube_curve("ring", [(0.0, 0.0, 2.56), (0.0, -0.05, 2.72), (0.0, 0.0, 2.85), (0.0, 0.05, 2.72), (0.0, 0.0, 2.56)], 0.022, mat("steel", "#C9CDD2", 0.2, metal=1)); parent(ring, root)
    return root


def cup(T, wrap, lid="#FFFFFF"):
    root = empty("cup")
    b = lathe("cup", [(0.001, 0.0), (0.24, 0.0), (0.25, 0.02), (0.34, 1.0)], 128)
    b.data.materials.append(mat("cupw", "#FFFFFF", 0.45, wrap)); parent(b, root)
    l = lathe("lid", [(0.34, 0.98), (0.36, 1.0), (0.36, 1.05), (0.31, 1.09), (0.30, 1.13), (0.001, 1.13)], 96)
    l.data.materials.append(mat("lid", lid, 0.3)); parent(l, root)
    return root


def card(T, front, back, w=0.85, h=0.55, t=0.012):
    m = {"front": mat("cf" + front[-12:], tex=front, rough=0.55), "back": mat("cb" + back[-12:], tex=back, rough=0.55), "side": mat("cs", "#F4F4F4", 0.6)}
    # card lies in XZ plane, front faces -Y
    o = box_uv("card", w, t, h, {"front": m["front"], "back": m["back"], "side": m["side"]}, bevel=0.002)
    return o


def sheet(T, tex, w=2.10, h=2.97, t=0.004, name="sheet"):
    o = box_uv(name, w, t, h, {"front": mat(name + "f", tex=tex, rough=0.7), "side": mat(name + "s", "#FFFFFF", 0.7)})
    me = o.data
    for poly in me.polygons:  # back plain white
        if abs(poly.normal.y - 1) < 1e-3:
            poly.material_index = me.materials.find(name + "s")
    return o


def notebook(T, cover, w=1.5, h=2.1, t=0.12):
    root = empty("notebook")
    c = box_uv("nb", w, t, h, {"front": mat("nbc" + cover[-10:], tex=cover, rough=0.5), "side": mat("pages", "#F7F6F2", 0.8)}, bevel=0.01); parent(c, root)
    steel = mat("ring", "#BFC4CA", 0.25, metal=1)
    for i in range(18):
        z = -h / 2 + 0.1 + i * (h - 0.2) / 17
        bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.009, location=(-w / 2 + 0.02, 0, z), rotation=(0, math.pi / 2, 0))
        r = bpy.context.object; r.data.materials.append(steel); smooth(r); parent(r, root)
    return root


def pen(T, body, accent):
    root = empty("pen")
    b = lathe("pen", [(0.001, 0.0), (0.03, 0.06), (0.045, 0.2), (0.05, 1.2), (0.045, 1.45), (0.001, 1.5)], 48)
    b.data.materials.append(mat("penb", body, 0.25, coat=0.5)); parent(b, root)
    clip = box_uv("clip", 0.03, 0.02, 0.45, {"side": mat("penclip", accent, 0.2, metal=0.6)}); clip.location = (0, -0.06, 1.15); parent(clip, root)
    return root


def phone(T, screen, w=0.75, h=1.55, t=0.08):
    root = empty("phone")
    body = box_uv("ph", w, t, h, {"side": mat("phb", "#1A1C20", 0.25, metal=0.6)}, bevel=0.09); parent(body, root)
    body.modifiers["bev"].segments = 8
    scr = box_uv("scr", w - 0.06, 0.002, h - 0.06, {"front": mat("scr" + screen[-10:], tex=screen, rough=0.08, emit=0.55), "side": mat("blk", "#000000", 0.1)})
    scr.location = (0, -t / 2 - 0.001, 0); parent(scr, root)
    return root


def rollup(T, tex, w=0.8, h=2.0):
    root = empty("rollup")
    base = box_uv("rbase", w + 0.08, 0.22, 0.09, {"side": mat("alu", "#B9BEC4", 0.3, metal=1)}, bevel=0.02); base.location = (0, 0, 0.045); parent(base, root)
    for x in (-w / 2 - 0.02, w / 2 + 0.02):
        f = box_uv("foot", 0.05, 0.36, 0.02, {"side": mat("alu2", "#9EA3A9", 0.3, metal=1)}); f.location = (x, 0, 0.01); parent(f, root)
    ban = box_uv("ban", w, 0.004, h, {"front": mat("rb" + tex[-10:], tex=tex, rough=0.6), "side": mat("bw", "#EEEEEE", 0.6)})
    ban.location = (0, -0.03, 0.09 + h / 2); parent(ban, root)
    bar = lathe("bar", [(0.001, -w / 2 - 0.01), (0.012, -w / 2 - 0.01), (0.012, w / 2 + 0.01), (0.001, w / 2 + 0.01)], 24)
    bar.rotation_euler = (0, math.pi / 2, 0); bar.location = (0, -0.03, 0.09 + h); bar.data.materials.append(mat("alu3", "#B9BEC4", 0.3, metal=1)); parent(bar, root)
    return root


def billboard(T, tex, w=3.0, h=4.2, pole=3.0):
    root = empty("billboard")
    steel = mat("steel2", "#2E3238", 0.5, metal=0.7)
    frame = box_uv("bbf", w + 0.1, 0.25, h + 0.1, {"side": steel}); frame.location = (0, 0.13, pole + h / 2); parent(frame, root)
    face = box_uv("bbface", w, 0.01, h, {"front": mat("bbt" + tex[-10:], tex=tex, rough=0.6), "side": steel}); face.location = (0, -0.0, pole + h / 2); parent(face, root)
    p = lathe("pole", [(0.001, 0), (0.18, 0), (0.18, pole + 0.1), (0.001, pole + 0.1)], 32); p.location = (0, 0.3, 0); p.data.materials.append(steel); parent(p, root)
    for x in (-w / 2 + 0.3, 0, w / 2 - 0.3):  # lamps
        arm = tube_curve("arm", [(x, 0.1, pole + h + 0.05), (x, -0.4, pole + h + 0.35), (x, -0.7, pole + h + 0.35)], 0.025, steel); parent(arm, root)
        lamp = box_uv("lamp", 0.3, 0.15, 0.08, {"side": steel}); lamp.location = (x, -0.75, pole + h + 0.32); parent(lamp, root)
    return root


def gift_box(T, faces, s=1.4):
    m = {k: mat("gb" + k, tex=v, rough=0.45) for k, v in faces.items()}
    return box_uv("gift", s, s, s, m, bevel=0.01)


def paper_bag(T, front, side, w=1.2, d=0.55, h=1.5, handle="#FFFFFF"):
    root = empty("bag")
    b = box_uv("bag", w, d, h, {"front": mat("bagf", tex=front, rough=0.75), "back": mat("bagb", tex=front, rough=0.75), "left": mat("bags", tex=side, rough=0.75), "right": mat("bags2", tex=side, rough=0.75), "side": mat("bagt", "#EEEEEE", 0.8)})
    b.location = (0, 0, h / 2); parent(b, root)
    hm = mat("handle", handle, 0.7)
    for y in (-d / 2 + 0.01, d / 2 - 0.01):
        hc = tube_curve("hdl", [(-0.22, y, h - 0.02), (-0.2, y, h + 0.35), (0.2, y, h + 0.35), (0.22, y, h - 0.02)], 0.018, hm); parent(hc, root)
    return root


def badge(T, tex, strap_tex, w=0.9, h=1.3):
    root = empty("badge")
    backing = box_uv("hback", w + 0.08, 0.004, h + 0.08, {"side": mat("pvcb", "#E9ECEF", 0.2)}); backing.location = (0, 0.008, 0); parent(backing, root)
    c = box_uv("bcard", w, 0.008, h, {"front": mat("bc" + tex[-10:], tex=tex, rough=0.5), "side": mat("bcs", "#FFFFFF", 0.5)}); parent(c, root)
    clip = box_uv("clipb", 0.12, 0.04, 0.16, {"side": mat("clipm", "#C9CDD2", 0.2, metal=1)}, bevel=0.01); clip.location = (0, 0, h / 2 + 0.12); parent(clip, root)
    pts = [(0, 0.0, h / 2 + 0.2), (0.05, -0.05, h / 2 + 0.8), (0.25, -0.15, h / 2 + 1.6), (0.6, -0.1, h / 2 + 2.4), (1.0, 0.1, h / 2 + 3.2)]
    rb = ribbon("strap", pts, 0.2, mat("strap", tex=strap_tex, rough=0.7)); parent(rb, root)
    return root


def wall_panel(T, tex, w, h, name="wall"):
    return box_uv(name, w, 0.06, h, {"front": mat(name + "t", tex=tex, rough=0.6), "side": mat(name + "s", "#F2F2F2", 0.6)})


# ---------------------------------------------------------------- scenes

def tilt(o, x=0, y=0, z=0, loc=None):
    o.rotation_euler = [math.radians(a) for a in (x, y, z)]
    if loc:
        o.location = loc
    return o


def S_mugs(T, q, out):
    reset(q, T["navy"]); cyclorama(T["navy"]); studio_lights()
    a = mug(T, T["tex"]["mug_primary"], body=T["primary"], inner="#FFFFFF", handle=T["primary"]); tilt(a, 8, -10, -18, (-0.75, 0, 0.85))
    b = mug(T, T["tex"]["mug_white"], body="#FFFFFF", inner=T["primary"], handle="#FFFFFF"); tilt(b, -8, 12, 200, (0.85, 0.3, 1.15))
    camera((0, -6.2, 1.9), (0.05, 0, 1.05), 55)


def S_bottles(T, q, out):
    reset(q, T["deep"]); cyclorama(T["deep"]); studio_lights()
    a = bottle(T, T["tex"]["bottle_primary"], body=T["primary"]); tilt(a, 0, -18, 10, (-0.55, 0, 0.35))
    b = bottle(T, T["tex"]["bottle_white"], body="#F5F6F8"); tilt(b, 0, 14, -15, (0.6, 0.4, 0.55))
    camera((0, -7.5, 1.8), (0, 0, 1.55), 50)


def S_cups(T, q, out):
    reset(q, T["pale"]); cyclorama(T["pale"]); studio_lights()
    for i, (x, z, rx, rz) in enumerate([(-0.9, 0.3, 0, -10), (0.0, 0.75, 18, 20), (0.95, 0.25, -6, 40)]):
        c = cup(T, T["tex"]["cup"], lid=T["primary"] if i == 1 else "#FFFFFF"); tilt(c, rx, 0, rz, (x, 0, z))
    camera((0, -6.0, 1.4), (0, 0, 0.85), 50)


def S_cards(T, q, out):
    reset(q, T["pale"]); cyclorama(T["pale"]); studio_lights()
    a = card(T, T["tex"]["card_front"], T["tex"]["card_back"]); tilt(a, 0, 0, 0, (0, 0, 0)); a.scale = (2, 2, 2)
    a.rotation_euler = (math.radians(-62), math.radians(8), math.radians(-18)); a.location = (-0.55, 0, 0.75)
    b = card(T, T["tex"]["card_back"], T["tex"]["card_front"]); b.scale = (2, 2, 2)
    b.rotation_euler = (math.radians(-58), math.radians(-6), math.radians(14)); b.location = (0.65, 0.3, 1.3)
    camera((0, -4.2, 3.0), (0.05, 0, 0.9), 55)


def S_stationery(T, q, out):
    reset(q, T["navy"]); cyclorama(T["navy"]); studio_lights()
    lh = sheet(T, T["tex"]["letterhead"]); lh.scale = (0.9, 0.9, 0.9); tilt(lh, -55, 0, -14, (-0.9, 0.2, 1.2))
    ev = sheet(T, T["tex"]["envelope"], 2.2, 1.1, 0.01, "env"); ev.scale = (0.8, 0.8, 0.8); tilt(ev, -58, 4, 12, (1.1, -0.3, 0.7))
    cd = card(T, T["tex"]["card_front"], T["tex"]["card_back"]); tilt(cd, -60, 0, 20, (1.0, -0.7, 1.75))
    camera((0, -5.8, 3.6), (0.1, 0, 1.1), 50)


def S_notebook(T, q, out):
    reset(q, T["primary"]); cyclorama(T["primary"]); studio_lights()
    a = notebook(T, T["tex"]["notebook_primary"]); tilt(a, 4, -10, 22, (-0.85, 0, 1.25))
    b = notebook(T, T["tex"]["notebook_white"]); tilt(b, -6, 12, -16, (0.95, 0.5, 1.35))
    p = pen(T, "#FFFFFF", T["primary"]); tilt(p, 70, 0, -55, (0.1, -0.9, 0.35))
    camera((0, -7.4, 1.7), (0.05, 0, 1.2), 55)


def S_phones(T, q, out):
    reset(q, T["primary"]); cyclorama(T["primary"]); studio_lights()
    for i, (x, y, rz, s) in enumerate([(-0.9, 0.35, 18, "screen_2"), (0, 0, 0, "screen_1"), (0.9, 0.35, -18, "screen_3")]):
        p = phone(T, T["tex"][s]); tilt(p, 6, 0, rz, (x, y, 1.05 + (0.08 if i == 1 else 0)))
    camera((0, -5.6, 1.3), (0, 0, 1.08), 55)


def S_rollups(T, q, out):
    reset(q, T["pale"]); cyclorama(T["pale"], 0.9); studio_lights(1.1)
    a = rollup(T, T["tex"]["rollup_1"]); tilt(a, 0, 0, 18, (-0.65, 0, 0))
    b = rollup(T, T["tex"]["rollup_2"]); tilt(b, 0, 0, -16, (0.65, 0.4, 0))
    camera((0, -6.2, 1.35), (0, 0, 1.05), 45)


def S_billboards(T, q, out):
    reset(q, "#8BB8E8"); sky_world(28, 140, 0.06); clouds_backdrop((0, 80, 6), 260)
    a = billboard(T, T["tex"]["billboard_1"]); tilt(a, 0, 0, 14, (-2.4, 0, -2.0))
    b = billboard(T, T["tex"]["billboard_2"]); tilt(b, 0, 0, -12, (2.4, 1.5, -2.0))
    d = bpy.data.lights.new("sun", "SUN"); d.energy = 0.9; d.angle = math.radians(3)
    s = bpy.data.objects.new("sun", d); s.rotation_euler = (math.radians(50), 0, math.radians(-30)); link(s)
    camera((0, -11, 1.2), (0, 0, 3.6), 32)


def S_giftbox(T, q, out):
    reset(q, T["pale"]); cyclorama(T["pale"]); studio_lights()
    g = gift_box(T, {"front": T["tex"]["box_front"], "right": T["tex"]["box_side"], "left": T["tex"]["box_side"], "back": T["tex"]["box_front"], "top": T["tex"]["box_top"], "bottom": T["tex"]["box_top"]})
    tilt(g, 0, 0, 32, (-0.2, 0, 0.7))
    bag = paper_bag(T, T["tex"]["bag_front"], T["tex"]["box_side"]); tilt(bag, 0, 0, -24, (1.25, 0.9, 0.0))
    camera((0, -6.4, 2.6), (0.4, 0, 0.85), 45)


def S_badge(T, q, out):
    reset(q, T["navy"]); cyclorama(T["navy"]); studio_lights(0.7)
    a = badge(T, T["tex"]["badge"], T["tex"]["strap"]); tilt(a, -40, 10, -22, (-0.4, 0, 0.9))
    camera((0, -4.6, 3.2), (0.1, 0, 1.2), 45)


def S_media_wall(T, q, out):
    reset(q, "#DDDDDD"); studio_lights(0.35, warm=True)
    floor_plane("#C8B79F", 0.55, wood=True)
    w = wall_panel(T, T["tex"]["media_wall"], 6.0, 2.5, "mw"); w.location = (0, 1.0, 1.25)
    back = box_uv("room", 30, 0.1, 8, {"side": mat("rw", "#EDEDEB", 0.9)}); back.location = (0, 2.2, 4)
    for x in (-2.0, 0, 2.0):
        d = bpy.data.lights.new("spot", "SPOT"); d.energy = 260; d.spot_size = math.radians(70); d.spot_blend = 0.6; d.color = (1, 0.95, 0.88)
        s = bpy.data.objects.new("spot", d); s.location = (x, -1.2, 3.3); s.rotation_euler = (math.radians(35), 0, 0); link(s)
    for x in (-0.9, 0.9):
        seat = box_uv("seat", 0.55, 0.55, 0.12, {"side": mat("chair", "#F4F4F2", 0.5)}, bevel=0.04); seat.location = (x, -0.2, 0.48)
        bk = box_uv("cback", 0.55, 0.08, 0.5, {"side": mat("chair", "#F4F4F2", 0.5)}, bevel=0.03); bk.location = (x, 0.06, 0.78)
        for lx in (-0.22, 0.22):
            for ly in (-0.22, 0.22):
                leg = box_uv("leg", 0.03, 0.03, 0.44, {"side": mat("legm", "#222222", 0.4, metal=0.6)}); leg.location = (x + lx, -0.2 + ly, 0.22)
    tb = lathe("table", [(0.001, 0.5), (0.35, 0.5), (0.35, 0.53), (0.001, 0.53)], 48); tb.data.materials.append(mat("tbl", "#FFFFFF", 0.3)); tb.location = (0, -0.25, 0)
    tl = lathe("tleg", [(0.001, 0), (0.05, 0), (0.05, 0.5), (0.001, 0.5)], 24); tl.data.materials.append(mat("legm2", "#222222", 0.4)); tl.location = (0, -0.25, 0)
    camera((0, -6.0, 1.5), (0, 0.6, 1.15), 32)


def S_booth(T, q, out):
    reset(q, "#E5E5E5"); studio_lights(0.8)
    floor_plane("#D9D6D0", 0.5)
    back = wall_panel(T, T["tex"]["booth_back"], 6.0, 2.5, "bb"); back.location = (0, 1.5, 1.25)
    side = wall_panel(T, T["tex"]["booth_side"], 3.0, 2.5, "bs"); side.rotation_euler = (0, 0, math.radians(-90)); side.location = (3.0, 0.0, 1.25)
    plat = box_uv("plat", 6.2, 3.2, 0.1, {"side": mat("plat", "#B98E64", 0.5)}); plat.location = (0, 0.0, 0.05)
    hdr = box_uv("hdr", 6.0, 0.08, 0.4, {"front": mat("hdrt", tex=T["tex"]["booth_header"], rough=0.6), "side": mat("hdrs", "#FFFFFF", 0.6)}); hdr.location = (0, 0.2, 2.9)
    cnt = box_uv("cnt", 1.4, 0.6, 1.0, {"front": mat("cntf", tex=T["tex"]["counter"], rough=0.5), "side": mat("cnts", T["primary"], 0.5), "top": mat("cntt", "#FFFFFF", 0.3)}); cnt.location = (1.5, -0.7, 0.6)
    camera((-3.2, -7.0, 2.4), (0.3, 0.3, 1.25), 32)


def S_stage(T, q, out):
    reset(q, "#0A1420"); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.04
    floor_plane("#1A2230", 0.7)
    back = box_uv("roomback", 30, 0.2, 9, {"side": mat("rb", "#121A26", 0.9)}); back.location = (0, 2.6, 4.5)
    plat = box_uv("stage", 9.0, 3.4, 0.45, {"front": mat("stf", T["primary"], 0.5), "side": mat("sts", T["primary"], 0.5), "top": mat("stt", "#1C2633", 0.35)}, bevel=0.01); plat.location = (0, 0.6, 0.225)
    edge = box_uv("edge", 9.0, 0.02, 0.05, {"side": mat("gold", T["accent"], 0.3, metal=0.6, emit=0.4)}); edge.location = (0, -1.11, 0.42)
    led = box_uv("led", 6.6, 0.12, 2.75, {"front": mat("ledm", tex=T["tex"]["stage_wide"], rough=0.25, emit=1.6), "side": mat("ledb", "#05080C", 0.4)}); led.location = (0, 2.0, 0.45 + 0.25 + 1.375)
    for x, k in ((-4.15, "rollup_1"), (4.15, "rollup_2")):
        sd = box_uv("side" + k, 1.1, 0.08, 2.75, {"front": mat("sd" + k, tex=T["tex"][k], rough=0.4, emit=0.9), "side": mat("sdb", "#05080C", 0.4)}); sd.location = (x, 1.9, 0.45 + 0.25 + 1.375)
    pod = box_uv("podium", 0.75, 0.5, 1.15, {"front": mat("podf", tex=T["tex"]["podium"], rough=0.4), "side": mat("pods", T["primary"], 0.45), "top": mat("podt", "#111111", 0.3)}, bevel=0.01)
    pod.location = (-2.6, 0.0, 0.45 + 0.575); pod.rotation_euler = (0, 0, math.radians(14))
    for x in (0.9, 1.9, 2.9):
        seat = box_uv("ch", 0.7, 0.7, 0.2, {"side": mat("chair", "#F2F1EE", 0.6)}, bevel=0.06); seat.location = (x, 0.55, 0.45 + 0.42)
        bk = box_uv("chb", 0.7, 0.15, 0.55, {"side": mat("chair", "#F2F1EE", 0.6)}, bevel=0.05); bk.location = (x, 0.85, 0.45 + 0.75)
        bs = box_uv("chbase", 0.6, 0.6, 0.32, {"side": mat("chairb", "#2B2B2B", 0.5)}); bs.location = (x, 0.55, 0.45 + 0.16)
    tb = lathe("tbl", [(0.001, 0.0), (0.28, 0.0), (0.28, 0.42), (0.001, 0.42)], 48); tb.location = (1.4, 0.0, 0.45); tb.data.materials.append(mat("tblm", T["accent"], 0.3, metal=0.5))
    for row in range(4):
        for i in range(12):
            x = -4.4 + i * 0.8; y = -3.2 - row * 1.0
            c = box_uv("aud", 0.55, 0.5, 0.45, {"side": mat("aud", T["navy"], 0.7)}, bevel=0.03); c.location = (x, y, 0.45)
            cb = box_uv("audb", 0.55, 0.1, 0.75, {"side": mat("aud", T["navy"], 0.7)}, bevel=0.03); cb.location = (x, y + 0.25, 0.85)
    for x in (-3.2, -1.0, 1.2, 3.4):
        d = bpy.data.lights.new("spot", "SPOT"); d.energy = 2200; d.spot_size = math.radians(46); d.spot_blend = 0.5; d.color = (1, 0.93, 0.82)
        sp = bpy.data.objects.new("spot", d); sp.location = (x, -3.0, 5.2); link(sp)
        sp.rotation_euler = (Vector((x * 0.6, 0.6, 1.0)) - Vector(sp.location)).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("fillst", "AREA"); d.energy = 700; d.size = 8; fo = bpy.data.objects.new("fillst", d); fo.location = (0, -6, 3.5); link(fo)
    fo.rotation_euler = (Vector((0, 1, 1.2)) - Vector(fo.location)).to_track_quat("-Z", "Y").to_euler()
    camera((0.3, -9.8, 2.9), (0.2, 0.8, 1.55), 30)


def S_wayfinding(T, q, out):
    reset(q, "#E9E5DF"); studio_lights(0.7, warm=True)
    fl = floor_plane("#E6E2DC", 0.18)
    back = box_uv("lobby", 30, 0.2, 8, {"side": mat("lw", "#D9D2C7", 0.85)}); back.location = (0, 3.2, 4)
    for x, k, rz in ((-0.75, "totem_1", 12), (0.85, "totem_2", -10)):
        t = box_uv("totem" + k, 0.6, 0.3, 2.0, {"front": mat("tf" + k, tex=T["tex"][k], rough=0.35), "side": mat("ts", T["primary"], 0.4), "top": mat("ttp", T["accent"], 0.3, metal=0.5)}, bevel=0.008)
        t.location = (x, 0.3 if x > 0 else 0.0, 1.0); t.rotation_euler = (0, 0, math.radians(rz))
        base = box_uv("tb" + k, 0.7, 0.4, 0.04, {"side": mat("tbase", "#1E1E1E", 0.3, metal=0.7)}); base.location = (x, 0.3 if x > 0 else 0.0, 0.02); base.rotation_euler = t.rotation_euler
    camera((0.15, -4.6, 1.3), (0.05, 0.15, 1.08), 42)


def S_print_set(T, q, out):
    reset(q, T["navy"]); cyclorama(T["navy"]); studio_lights()
    p1 = sheet(T, T["tex"]["programme_1"], name="pg1"); p1.scale = (0.78, 0.78, 0.78); tilt(p1, -58, 0, -16, (-1.15, 0.3, 1.25))
    p2 = sheet(T, T["tex"]["programme_2"], name="pg2"); p2.scale = (0.78, 0.78, 0.78); tilt(p2, -62, 0, 8, (0.15, 0.0, 1.0))
    ce = sheet(T, T["tex"]["certificate"], 2.97, 2.10, 0.004, "cert"); ce.scale = (0.62, 0.62, 0.62); tilt(ce, -56, 3, 14, (1.45, -0.5, 1.6))
    camera((0, -5.9, 3.8), (0.1, 0, 1.15), 45)


SCENES = {"mugs": S_mugs, "bottles": S_bottles, "cups": S_cups, "cards": S_cards, "stationery": S_stationery, "notebook": S_notebook, "phones": S_phones,
          "rollups": S_rollups, "billboards": S_billboards, "giftbox": S_giftbox, "badge": S_badge, "media_wall": S_media_wall, "booth": S_booth,
          "stage": S_stage, "wayfinding": S_wayfinding, "print_set": S_print_set}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(); ap.add_argument("--textures", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--scenes", default=",".join(SCENES)); ap.add_argument("--quality", default="final")
    a = ap.parse_args(argv)
    T = json.load(open(os.path.join(a.textures, "textures.json")))
    T["tex"] = {k: os.path.abspath(os.path.join(a.textures, v)) for k, v in T["tex"].items()}
    os.makedirs(a.out, exist_ok=True); q = Q[a.quality]
    for name in a.scenes.split(","):
        t0 = time.time()
        SCENES[name](T, q, a.out)
        bpy.context.scene.render.filepath = os.path.join(os.path.abspath(a.out), f"{name}.png")
        bpy.ops.render.render(write_still=True)
        _IMG.clear()
        print(f"rendered {name} in {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
