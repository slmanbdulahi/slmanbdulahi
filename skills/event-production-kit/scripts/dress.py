"""Scene dressing for the premium layer: what each event3d scene gains (light, materials, people, props).
Positions follow the geometry in event3d.py; colours come from look.json through L."""
import math
import bpy
import premium as P
from render3d_base import mat, box_uv


def _floor(m):
    for o in P.floor_objects():
        o.data.materials.clear(); o.data.materials.append(m)


def booth(L):
    P.hdri("events_hall_interior", 0.7, 40, cam_bg=L("premium.hall_bg", "#2B2E34"), cam_strength=0.9)
    P.remove(["cyc", "Plane"])                           # cyclorama goes: the stand sits in a hall
    bpy.ops.mesh.primitive_plane_add(size=80); f = bpy.context.object; f.name = "Plane"
    f.data.materials.append(P.pbr("hallfloor", "smooth_concrete_floor", 2.5, tint=L("premium.hall_floor", "#8E8C88"), rough_mul=0.45))
    for o in bpy.data.objects:                           # the platform top gets real carpet pile
        if o.name.startswith("plat") and o.type == "MESH":
            o.data.materials[-1] = P.pbr("carp", "velour_velvet", 0.4, tint=L("booth.floor", "#333333"), rough=0.9, bump=0.6)
    P.plant((-2.55, -1.55, 0.1), "low", h=1.1); P.plant((2.45, -1.6, 0.1), "low", h=0.9)
    P.plant((-2.4, 1.0, 0.1), "tall")
    P.person((0.9, -0.25, 0.1), 180, "woman")            # host behind the counter
    P.person((1.2, -2.6, 0.0), 20, "man"); P.person((0.45, -2.75, 0.0), -15, "woman")
    P.person((-1.2, -0.6, 0.1), 160, "man"); P.person((-3.8, -3.6, 0.0), 70, "man")
    P.person((4.2, -2.2, 0.0), -60, "woman")
    for x in (-2.0, -0.8, 0.4):
        P.track_light((x, 1.62, 3.12), (x + 0.2, 1.3, 1.6))


def expo_street(L):
    P.hdri("illovo_beach_balcony", 0.5, 120, cam_bg=L("env.sky", "#9CC0E6"), cam_strength=0.9)
    _paving(L)
    for x in (-8.5, 8.6):
        P.plant((x, -4.4, 0), "palm", h=6.0)
    P.crowd((-8, -4.2, 8, -1.6), 13, None, seed=3, avoid=[(-0.2, -2.0, 1.6, -1.2)])
    P.person((0.5, -1.3, 0), 200, "woman"); P.person((0.0, -0.2, 0), 175, "man")


def tents(L):
    P.hdri("illovo_beach_balcony", 0.5, 200, cam_bg=L("env.sky", "#9CC0E6"), cam_strength=0.9)
    _paving(L)
    for x, y in ((-6.5, 3), (4.2, 12.5), (-6.8, 11.5)):
        P.plant((x, y, 0), "palm", h=6.2)
    P.person((0.4, 3.4, 0), 0, "woman"); P.person((-0.5, 3.4, 0), 0, "man")
    P.crowd((-4.6, -4.5, 2.5, 1.8), 9, (0, 3), seed=5, avoid=[(-1.6, -1.7, 1.6, 0.8)])
    for k, (x, y) in enumerate([(-1.2, -0.6), (1.2, -0.6), (0, 0.6)]):
        P.person((x, y, 0.0), 0, "sit")


def _paving(L):
    m = P.pbr("pave", "rectangular_paving", 2.0, tint=L("env.ground", "#D6CBB8"), rough_mul=1.0)
    for o in P.floor_objects():
        o.data.materials.clear(); o.data.materials.append(m)


def stage(L):
    P.hdri("warm_restaurant_night", 0.08, 0, cam_bg="#000000", cam_strength=0)
    _floor(P.pbr("carpet", "velour_velvet", 0.5, tint=L("carpet", "#222222"), rough=0.92, bump=0.5))
    P.haze((0, -2, 4), (34, 22, 9), L("premium.haze", 0.010))
    acc = L("stage.wash", "#3388CC")
    for k, x in enumerate((-5.6, -3.0, 3.0, 5.6)):
        P.beam((x, -0.8, 5.9), (x * 0.25 + (1 if k % 2 else -1) * 1.5, -6.5, 0), 9000, 7, acc)
    for x in (-6.0, 6.0):
        P.beam((x, 3.0, 5.8), (x * -0.15, 0.8, 0.8), 6000, 10, L("accent", "#E8BD63"))
    rr = __import__("random").Random(11)
    for row in range(5):
        for i in range(14):
            if rr.random() < 0.82:
                P.person((-6.0 + i * 0.85 + (row % 2) * 0.2, -3.6 - row * 1.05 + 0.02, 0), 180, "sit")
    P.person((-3.05, -0.15, 0.8), 196, "man", h=1.78)          # speaker at the podium
    for k, x in enumerate((0.4, 1.55, 2.7)):
        P.person((x, 1.0 - 0.08, 0.8 - 0.05), (14, 6, -6)[k], "sit")
    P.plant((-5.0, 0.9, 0.8), "low", h=1.0); P.plant((4.9, 0.9, 0.8), "low", h=1.0)


def av_rig(L):
    P.hdri("studio_small_08", 0.25, 0, cam_bg="#000000", cam_strength=0)
    P.haze((0, 1, 3), (14, 12, 7), 0.02)
    P.beam((-3.5, 3.5, 5.5), (0.5, -0.5, 0), 3500, 9, L("av.glow", "#3388CC"))
    P.beam((3.5, 3.5, 5.5), (-0.5, -0.5, 0), 3500, 9, L("accent", "#E8BD63"))
    P.person((0.1, -0.3, 0), 0, "man")                         # engineer behind the desk, facing the room


def vip(L):
    P.hdri("ballroom", 0.6, 90, cam_bg=L("env.wall", "#EEEEEE"), cam_strength=0.6)
    _floor(P.pbr("vfloor", "wood_floor", 1.5, rough_mul=0.7, coat=0.2))
    for o in bpy.data.objects:
        if o.name.startswith("rug") and o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(P.pbr("rugv", "velour_velvet", 0.3, tint=L("vip.rug", "#333333"), rough=0.95, bump=0.7))
    P.plant((-2.95, 1.75, 0), "tall", h=1.7); P.plant((2.95, 1.75, 0), "tall", h=1.6)
    P.plant((0.15, 0.05, 0.45), "table", h=0.25)
    P.person((-0.78, 1.12, 0.03), 0, "man_sit"); P.person((2.0, 0.05, 0.03), -62, "woman_sit")


def seating(L):
    P.hdri("studio_small_08", 0.9, 30, cam_bg=L("env.studio", "#EEEEEE"), cam_strength=0.85)
    for o in bpy.data.objects:
        if o.name.startswith("rug") and o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(P.pbr("rugs", "velour_velvet", 0.3, tint=L("vip.rug", "#333333"), rough=0.95, bump=0.7))
    P.plant((2.5, 0.9, 0), "tall", h=1.6)


def banquet(L):
    P.hdri("warm_restaurant_night", 0.06, 0, cam_bg="#000000", cam_strength=0)
    _floor(P.pbr("bcarpet", "velour_velvet", 0.5, tint=L("carpet", "#222222"), rough=0.92, bump=0.5))
    P.haze((0, 3, 4), (34, 20, 8), L("premium.haze", 0.006), 0.4)
    cloth = L("banquet.cloth", "#FFFFFF")
    tables = []
    for o in list(bpy.data.objects):
        if o.name.startswith("cloth") and o.type == "MESH":
            tables.append(tuple(o.location)); bpy.data.objects.remove(o, do_unlink=True)
    for k, loc in enumerate(tables):
        P.cloth_skirt(f"tc{k}", loc, 0.9, col=cloth)
        P.table_settings(loc, 0.9, 8, top=0.774, charger=L("banquet.stand", "#C9A24A"), napkin=L("banquet.napkin", "#F4F1EA"))
    for loc in tables[:6]:
        P.model("Chandelier_02", (loc[0], loc[1], 3.4), 0, 1.0)
        P.point((loc[0], loc[1], 3.7), 40, "#FFD7A0", 0.15)
    rr = __import__("random").Random(4)
    for loc in tables:
        for k in range(8):
            if rr.random() < 0.55:
                a = 2 * math.pi * k / 8
                P.person((loc[0] + math.cos(a) * 1.1, loc[1] + math.sin(a) * 1.1, 0.03), math.degrees(a) - 90, "sit")


def registration(L):
    P.hdri("ballroom", 0.55, 60, cam_bg=L("env.wall", "#EEEEEE"), cam_strength=0.6)
    _floor(P.pbr("rfloor", "marble_tiles", 1.2, rough_mul=0.35, coat=0.3))
    P.person((0.4, 0.55, 0), 180, "woman"); P.person((-0.55, 0.55, 0), 180, "man")
    P.person((1.75, -0.7, 0), 35, "man"); P.person((2.3, -1.4, 0), 30, "woman"); P.person((-2.0, -1.2, 0), -40, "man")
    P.plant((-3.2, 1.4, 0), "tall"); P.plant((3.2, 1.4, 0), "tall", h=1.7)


def wayfinding(L):
    P.hdri("ballroom", 0.6, 120, cam_bg=L("env.room", "#EEEEEE"), cam_strength=0.6)
    _floor(P.pbr("wfloor", "terrazzo_tiles", 1.2, rough_mul=0.4, coat=0.25))
    P.crowd((-4, -1, 4, 4), 6, None, seed=9, avoid=[(-2.2, -0.6, 2.2, 0.6)])
    P.plant((-3.2, 1.8, 0), "tall"); P.plant((3.0, 2.2, 0), "low")


def trophy(L):
    P.hdri("studio_small_08", 0.5, 160, cam_bg="#000000", cam_strength=0)


def badges(L):
    P.hdri("studio_small_08", 0.8, 30, cam_bg=L("env.studio", "#EEEEEE"), cam_strength=0.85)


DRESS = {"booth": booth, "expo_street": expo_street, "tents": tents, "stage": stage, "av_rig": av_rig, "vip": vip,
         "seating": seating, "banquet": banquet, "registration": registration, "wayfinding": wayfinding,
         "trophy": trophy, "badges": badges}
