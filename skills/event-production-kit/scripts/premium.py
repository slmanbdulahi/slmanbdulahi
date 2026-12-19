"""Premium layer for event3d.py: real-world light (HDRI), scanned PBR materials, CC0 models, people, haze, table
settings and photographic colour. It only dresses scenes that event3d.py has built; it never sets a brand's look.

Turn it on with look.json  "premium": {"assets": "/path/to/cache"}  (fill the cache with fetch_assets.py).
Anything missing from the cache is skipped, so a scene still renders, only plainer.
"""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Matrix
from render3d_base import lin, mat, link, lathe, box_uv, smooth

A = None          # asset cache folder
L = None          # look getter from event3d
_LIB = {}
_PPL = {}
RNG = random.Random(7)


def setup(look_getter, assets):
    global A, L
    L = look_getter; A = os.path.expanduser(assets)


def clear():
    _LIB.clear(); _PPL.clear(); RNG.seed(7)


def have(kind, name):
    p = {"hdri": f"{A}/hdri/{name}.hdr", "tex": f"{A}/tex/{name}/diff.jpg", "model": f"{A}/models/{name}/{name}.gltf"}[kind]
    return os.path.exists(p)


# ---------------------------------------------------------------- colour and render

def photographic(q):
    """AgX keeps highlights from clipping (lamps, LED walls, candles), which is most of what reads as 'real'."""
    sc = bpy.context.scene
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = L("premium.look", "AgX - Medium High Contrast")
    sc.view_settings.exposure = L("premium.exposure", 0.0)
    sc.cycles.samples = q.get("psamples", q["samples"] * 3); sc.cycles.adaptive_threshold = L("premium.noise", 0.02)
    sc.cycles.max_bounces = 8; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 8
    sc.cycles.volume_bounces = 1; sc.cycles.volume_step_rate = 4.0
    sc.cycles.blur_glossy = 1.0; sc.cycles.sample_clamp_indirect = 8.0
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass


def hdri(name, strength=1.0, rot=0.0, cam_bg=None, cam_strength=1.0):
    """Light the scene with a real environment. cam_bg='#hex' hides the photo from the camera (keeps our set clean)."""
    if not have("hdri", name):
        return False
    w = bpy.context.scene.world; nt = w.node_tree; N = nt.nodes
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{A}/hdri/{name}.hdr")
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    bgl = N.new("ShaderNodeBackground"); bgl.inputs["Strength"].default_value = strength
    nt.links.new(env.outputs["Color"], bgl.inputs["Color"])
    out = N["World Output"]
    if cam_bg is None:
        nt.links.new(bgl.outputs[0], out.inputs["Surface"])
    else:
        bgc = N.new("ShaderNodeBackground"); bgc.inputs["Color"].default_value = (*lin(cam_bg), 1); bgc.inputs["Strength"].default_value = cam_strength
        lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); nt.links.new(bgl.outputs[0], mx.inputs[1]); nt.links.new(bgc.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return True


def pbr(name, tex, tile=1.0, tint=None, rough=None, rough_mul=1.0, bump=1.0, coat=0.0, sheen=0.0):
    """Scanned material from the cache, box-projected in object space so any shape gets real-world scale (tile = metres).
    tint='#hex' recolours it to the brand while keeping the scan's grain."""
    if not have("tex", tex):
        return mat(name, tint or "#BBBBBB", rough if rough is not None else 0.5)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def im(f, color=True):
        n = N.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(f"{A}/tex/{tex}/{f}.jpg", check_existing=True)
        if not color:
            n.image.colorspace_settings.name = "Non-Color"
        n.projection = "BOX"; n.projection_blend = 0.25; nt.links.new(mp.outputs["Vector"], n.inputs["Vector"]); return n
    d = im("diff")
    if tint:
        bw = N.new("ShaderNodeRGBToBW"); nt.links.new(d.outputs["Color"], bw.inputs["Color"])
        # normalise the scan around mid-grey so the tint lands on the brand value, grain kept as +-variation
        mth = N.new("ShaderNodeMath"); mth.operation = "MULTIPLY_ADD"; mth.inputs[1].default_value = 1.6; mth.inputs[2].default_value = 0.25
        nt.links.new(bw.outputs[0], mth.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1.0
        nt.links.new(mth.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = (*lin(tint), 1)
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    else:
        nt.links.new(d.outputs["Color"], b.inputs["Base Color"])
    if rough is not None:
        b.inputs["Roughness"].default_value = rough
    elif os.path.exists(f"{A}/tex/{tex}/rough.jpg"):
        r = im("rough", False)
        if rough_mul != 1.0:
            mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough_mul
            nt.links.new(r.outputs["Color"], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs["Roughness"])
        else:
            nt.links.new(r.outputs["Color"], b.inputs["Roughness"])
    if os.path.exists(f"{A}/tex/{tex}/nor.jpg") and bump:
        n = im("nor", False); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if coat:
        b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    return m


def retex(obj_names, m):
    for o in bpy.data.objects:
        if o.type == "MESH" and any(o.name == n or o.name.startswith(n + ".") for n in obj_names):
            o.data.materials.clear(); o.data.materials.append(m)


def floor_objects():
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Plane")]


# ---------------------------------------------------------------- models (collection instances, cheap to repeat)

def lib(name, parts=None):
    key = (name, tuple(parts or ()))
    if key in _LIB:
        return _LIB[key]
    if not have("model", name):
        _LIB[key] = None; return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{A}/models/{name}/{name}.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    keep = [o for o in new if o.type == "MESH" and (not parts or any(p in o.name for p in parts))]
    coll = bpy.data.collections.new("lib_" + name)
    mws = {o: o.matrix_world.copy() for o in keep}
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    for o in keep:
        o.parent = None; o.matrix_world = mws[o]; coll.objects.link(o)
    for o in new:
        if o not in keep:
            bpy.data.objects.remove(o)
    pts = [o.matrix_world @ Vector(c) for o in keep for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    coll.instance_offset = ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)
    _LIB[key] = (coll, mx - mn); return _LIB[key]


def model(name, loc, rz=0, h=None, s=1.0, parts=None):
    r = lib(name, parts)
    if not r:
        return None
    coll, size = r
    o = bpy.data.objects.new(name, None); o.instance_type = "COLLECTION"; o.instance_collection = coll; link(o)
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rz))
    k = (h / size.z) if h else s; o.scale = (k, k, k); return o


def plant(loc, kind="tall", rz=None, h=None):
    """Greenery: tall = money tree in a planter, low = potted shrub, table = small succulent."""
    rz = RNG.uniform(0, 360) if rz is None else rz
    if kind == "low":
        return model("potted_plant_02", loc, rz, h or 1.0)
    if kind == "table":
        return model("potted_plant_04", loc, rz, h or 0.28)
    if kind == "palm":
        return model("island_tree_02", loc, rz, h or 5.5)
    pot = lathe("planter", [(0.001, 0), (0.2, 0), (0.24, 0.5), (0.25, 0.52), (0.001, 0.52)], 40)
    pot.location = loc; pot.data.materials.append(mat("planterm", L("premium.planter", "#E9E4DA"), 0.35, coat=0.3))
    return model("pachira_aquatica_01", (loc[0], loc[1], loc[2] + 0.46), rz, h or 1.55, parts=["_d"])


# ---------------------------------------------------------------- people (faceless figures in real clothing colours)

CLOTH = ["#23262D", "#1B2638", "#2E3138", "#BBA98E", "#E6E1D8", "#151518", "#3A3F48", "#5B4A3A"]
SCARF = ["#6B2131", "#1E3A5F", "#C2A06A", "#2C2C31", "#D8CDBF", "#3F5A4A", "#8A6A55"]
SKIN = ["#7A4E33", "#5E3A25", "#8F6244", "#4E3020", "#9A6C4B"]


def _sph(bm, c, s, seg=16):
    m = Matrix.Translation(c) @ Matrix.Diagonal((*s, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1.0, matrix=m)


def _cyl(bm, p0, p1, r0, r1=None, seg=14):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    m = Matrix.Translation((p0 + p1) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1 if r1 is not None else r0, depth=d.length, matrix=m)


def _blob(name, bm, voxel=0.018):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel
    s = o.modifiers.new("s", "SMOOTH"); s.factor = 0.9; s.iterations = 6
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    for p in o.data.polygons:
        p.use_smooth = True
    for c in list(o.users_collection):
        c.objects.unlink(o)
    return o


def _proto(kind):
    """kind: man | woman (abaya + hijab) ; _sit suffix for a seated pose. Origin at the feet (seat front for _sit), front = -Y."""
    if kind in _PPL:
        return _PPL[kind]
    sit = kind.endswith("_sit"); woman = kind.startswith("woman")
    cl = bmesh.new(); sk = bmesh.new(); hair = bmesh.new()
    z = 0.0 if not sit else -0.42                      # seated: hips at seat height, the rest shifted down
    hip = 0.92 + z if not sit else 0.50
    tor = hip + 0.30; sho = hip + 0.53; head = hip + 0.76
    if sit:
        for x in (-0.1, 0.1):
            _cyl(cl, (x, 0.02, hip), (x, -0.42, hip + 0.02), 0.085, 0.07); _cyl(cl, (x, -0.42, hip + 0.02), (x, -0.46, 0.06), 0.065, 0.055)
            _sph(cl, (x, -0.50, 0.045), (0.05, 0.12, 0.045))
        _sph(cl, (0, 0, hip + 0.04), (0.19, 0.15, 0.12))
        if woman:
            _cyl(cl, (0, -0.1, hip + 0.02), (0, -0.48, 0.05), 0.2, 0.25)
        for x in (-1, 1):
            _cyl(cl, (0.2 * x, 0.0, sho - 0.02), (0.24 * x, -0.06, tor - 0.08), 0.055, 0.048)
            _cyl(cl, (0.24 * x, -0.06, tor - 0.08), (0.14 * x, -0.3, hip + 0.12), 0.046, 0.04)
            _sph(sk, (0.13 * x, -0.33, hip + 0.12), (0.04, 0.055, 0.025))
    else:
        if woman:
            _cyl(cl, (0, 0, hip + 0.05), (0, 0, 0.03), 0.17, 0.29, 24)
            for x in (-0.08, 0.08):
                _sph(cl, (x, -0.06, 0.03), (0.05, 0.11, 0.035))
        else:
            for x in (-0.095, 0.095):
                _cyl(cl, (x, 0, hip), (x * 1.05, 0.0, 0.08), 0.085, 0.062)
                _sph(cl, (x * 1.05, -0.05, 0.04), (0.055, 0.13, 0.045))
            _sph(cl, (0, 0, hip), (0.19, 0.12, 0.12))
        for x in (-1, 1):
            _cyl(cl, (0.215 * x, 0, sho - 0.02), (0.25 * x, 0.02, hip + 0.26), 0.055, 0.048)
            _cyl(cl, (0.25 * x, 0.02, hip + 0.26), (0.235 * x, -0.03, hip - 0.02), 0.047, 0.04)
            _sph(sk, (0.235 * x, -0.035, hip - 0.08), (0.04, 0.03, 0.07))
    _sph(cl, (0, 0, tor), (0.2, 0.125, 0.30)); _sph(cl, (0, 0, sho), (0.225, 0.125, 0.08))
    if woman:                                           # hijab: head, neck and shoulders in one drape
        _sph(cl, (0, 0.005, head), (0.098, 0.11, 0.125)); _cyl(cl, (0, 0, head - 0.06), (0, 0, sho), 0.09, 0.2)
        _sph(sk, (0, -0.085, head - 0.005), (0.058, 0.03, 0.075))
    else:
        _cyl(sk, (0, 0, sho), (0, 0, head - 0.05), 0.055); _sph(sk, (0, -0.005, head), (0.086, 0.1, 0.116))
        _sph(hair, (0, 0.012, head + 0.035), (0.09, 0.103, 0.09))
    objs = [_blob(kind + "_c", cl), _blob(kind + "_s", sk, 0.012)]
    if not woman:
        objs.append(_blob(kind + "_h", hair, 0.012))
    _PPL[kind] = objs; return objs


def person(loc, rz=0, kind=None, cloth=None, h=None):
    """A faceless figure. kind: man | woman | man_sit | woman_sit (random man/woman when None)."""
    sit = kind and kind.endswith("_sit")
    if kind in (None, "sit"):
        kind = ("woman" if RNG.random() < 0.42 else "man") + ("_sit" if kind == "sit" else "")
    woman = kind.startswith("woman")
    cols = [cloth or RNG.choice(SCARF if woman else CLOTH), RNG.choice(SKIN), "#141210"]
    root = bpy.data.objects.new("person", None); link(root); root.location = loc; root.rotation_euler = (0, 0, math.radians(rz))
    k = (h / 1.75) if h else RNG.uniform(0.95, 1.05); root.scale = (k, k, k)
    for o, c in zip(_proto(kind), cols):
        x = bpy.data.objects.new(o.name, o.data); link(x); x.parent = root
        if not x.material_slots:
            x.data.materials.append(None)
        x.material_slots[0].link = "OBJECT"
        x.material_slots[0].material = mat("pm" + c, c, 0.72 if o.name.endswith("_c") else 0.5)
    return root


def crowd(area, n, face=None, seed=1, avoid=(), kinds=None):
    """Scatter standing people in a rectangle (x0, y0, x1, y1). face=(x, y) turns them towards a point."""
    rr = random.Random(seed); out = []; tries = 0
    while len(out) < n and tries < n * 40:
        tries += 1
        x, y = rr.uniform(area[0], area[2]), rr.uniform(area[1], area[3])
        if any(abs(x - a) < 0.55 and abs(y - b) < 0.55 for a, b in out):
            continue
        if any(a0 <= x <= a1 and b0 <= y <= b1 for a0, b0, a1, b1 in avoid):
            continue
        out.append((x, y))
    for x, y in out:
        if face:
            rz = math.degrees(math.atan2(face[1] - y, face[0] - x)) + 90 + rr.uniform(-25, 25)
        else:
            rz = rr.uniform(0, 360)
        person((x, y, 0), rz, rr.choice(kinds) if kinds else None)


# ---------------------------------------------------------------- atmosphere and light

def haze(center, size, density=0.012, aniso=0.55):
    """Stage haze: makes spot beams visible, the single biggest 'live event' cue."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=center); o = bpy.context.object; o.scale = size; o.name = "haze"
    m = bpy.data.materials.new("hazem"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    N.remove(N["Principled BSDF"]); v = N.new("ShaderNodeVolumePrincipled")
    v.inputs["Density"].default_value = density; v.inputs["Anisotropy"].default_value = aniso
    nt.links.new(v.outputs[0], N["Material Output"].inputs["Volume"]); o.data.materials.append(m)
    o.visible_shadow = False
    return o


def beam(loc, target, energy, size=8, col="#FFFFFF"):
    d = bpy.data.lights.new("beam", "SPOT"); d.energy = energy; d.spot_size = math.radians(size); d.spot_blend = 0.15
    d.color = lin(col); d.shadow_soft_size = 0.02
    o = bpy.data.objects.new("beam", d); o.location = loc; link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


def point(loc, energy, col="#FFD9A8", r=0.05):
    d = bpy.data.lights.new("pt", "POINT"); d.energy = energy; d.color = lin(col); d.shadow_soft_size = r
    o = bpy.data.objects.new("pt", d); o.location = loc; link(o); return o


def track_light(loc, target):
    """Small black arm spotlight on a wall top, with its own beam."""
    bm = bmesh.new(); _cyl(bm, loc, (loc[0], loc[1] - 0.25, loc[2] + 0.12), 0.008)
    hd = Vector((loc[0], loc[1] - 0.25, loc[2] + 0.12)); _cyl(bm, hd, hd + (Vector(target) - hd).normalized() * 0.14, 0.035, 0.045)
    me = bpy.data.meshes.new("trk"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("trk", me); link(o)
    o.data.materials.append(mat("trkm", "#141416", 0.35, metal=0.5))
    beam(tuple(hd + (Vector(target) - hd).normalized() * 0.16), target, 120, 50, "#FFF1DE")


# ---------------------------------------------------------------- banquet details

def cloth_skirt(name, loc, r, top=0.765, folds=20, amp=0.028, col="#FFFFFF", seg=160):
    """Floor-length tablecloth with soft vertical folds that widen towards the floor."""
    bm = bmesh.new(); rings = []
    prof = [(0.0, top + 0.004), (r, top + 0.004), (r + 0.025, top - 0.02)] + [(r + 0.04 + 0.03 * (i / 8), top - 0.04 - (top - 0.04) * i / 8) for i in range(9)]
    c = bm.verts.new((0, 0, top + 0.004))
    for j, (pr, pz) in enumerate(prof[1:]):
        ring = []
        fall = max(0.0, (top - pz) / top)
        for i in range(seg):
            a = 2 * math.pi * i / seg; rr = pr + amp * fall * (0.6 * math.sin(folds * a) + 0.4 * math.sin(folds * 2.3 * a + 1.3))
            ring.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, pz)))
        rings.append(ring)
    for i in range(seg):
        bm.faces.new((c, rings[0][i], rings[0][(i + 1) % seg]))
    for j in range(len(rings) - 1):
        for i in range(seg):
            a, b = rings[j][i], rings[j][(i + 1) % seg]; cc, d = rings[j + 1][(i + 1) % seg], rings[j + 1][i]
            bm.faces.new((a, d, cc, b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); link(o)
    o.location = loc; smooth(o)
    m = pbr(name + "m", "rough_linen", 0.35, tint=col, sheen=0.5) if have("tex", "rough_linen") else mat(name + "m", col, 0.8)
    o.data.materials.append(m)
    return o


def glass_mat(name="crystal"):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.5
    return m


_SET = {}


def setting_coll(charger="#C9A24A", napkin="#FFFFFF"):
    """One place setting (charger, plate, napkin, two glasses, cutlery) as a collection; guest side = -Y."""
    if "c" in _SET:
        return _SET["c"]
    coll = bpy.data.collections.new("setting"); objs = []
    ch = lathe("charger", [(0.001, 0), (0.16, 0), (0.165, 0.012), (0.14, 0.008), (0.001, 0.008)], 48)
    ch.data.materials.append(mat("chg", charger, 0.28, metal=0.9)); objs.append(ch)
    pl = lathe("plate", [(0.001, 0.01), (0.09, 0.01), (0.12, 0.022), (0.135, 0.028), (0.13, 0.03), (0.11, 0.022), (0.001, 0.02)], 48)
    pl.data.materials.append(mat("plt", "#F7F6F2", 0.12, coat=0.6)); objs.append(pl)
    nk = box_uv("napkin", 0.09, 0.2, 0.03, {"side": mat("npk", napkin, 0.8)}, bevel=0.01); nk.location = (0, 0.0, 0.045); objs.append(nk)
    g = glass_mat()
    wine = lathe("wglass", [(0.001, 0.0), (0.035, 0.0), (0.035, 0.003), (0.004, 0.006), (0.004, 0.09), (0.03, 0.11), (0.042, 0.15),
                            (0.036, 0.2), (0.034, 0.2), (0.04, 0.15), (0.028, 0.112), (0.001, 0.1)], 32)
    wine.location = (0.13, 0.17, 0); wine.data.materials.append(g); objs.append(wine)
    wat = lathe("water", [(0.001, 0.0), (0.03, 0.0), (0.033, 0.11), (0.031, 0.11), (0.028, 0.004), (0.001, 0.004)], 32)
    wat.location = (0.04, 0.2, 0); wat.data.materials.append(g); objs.append(wat)
    sil = mat("silver", "#D8D8DA", 0.18, metal=1.0)
    for x, w in ((-0.2, 0.022), (-0.235, 0.018), (0.2, 0.018), (0.23, 0.018)):
        c = box_uv("cut", w, 0.2, 0.004, {"side": sil}, bevel=0.001); c.location = (x, -0.01, 0.004); objs.append(c)
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
    _SET["c"] = coll; return coll


def table_settings(loc, r, n, top=0.77, **kw):
    coll = setting_coll(**kw)
    for k in range(n):
        a = 2 * math.pi * k / n
        o = bpy.data.objects.new("set", None); o.instance_type = "COLLECTION"; o.instance_collection = coll; link(o)
        o.location = (loc[0] + math.cos(a) * (r - 0.24), loc[1] + math.sin(a) * (r - 0.24), top)
        o.rotation_euler = (0, 0, a + math.pi / 2)


def remove(prefixes):
    for o in list(bpy.data.objects):
        if any(o.name == p or o.name.startswith(p + ".") for p in prefixes):
            bpy.data.objects.remove(o, do_unlink=True)
