"""Download free CC0 assets from Poly Haven (polyhaven.com) into a local cache for event3d.py.

python3 fetch_assets.py --cache ~/.cache/event3d [--hdri ballroom,...] [--tex terrazzo_tiles,...] [--models potted_plant_02,...]
With no lists it fetches the default kit below. Files already present are skipped.
Layout:  cache/hdri/<name>.hdr   cache/tex/<name>/{diff,rough,nor}.jpg   cache/models/<name>/<name>.gltf (+ .bin, textures/)
Every asset is CC0 (public domain): no credit required, but crediting Poly Haven in the deck is good manners.
"""
import argparse, json, os, sys, urllib.request

API = "https://api.polyhaven.com/files/"
HDRI = ["ballroom", "events_hall_interior", "studio_small_08", "venice_sunset", "photo_studio_loft_hall", "warm_restaurant_night",
        "illovo_beach_balcony"]
TEX = ["terrazzo_tiles", "marble_tiles", "velour_velvet", "wood_floor", "rectangular_paving", "plastered_wall", "rough_linen",
       "smooth_concrete_floor"]
MODELS = ["potted_plant_02", "potted_plant_04", "pachira_aquatica_01", "calathea_orbifolia_01", "anthurium_botany_01",
          "Chandelier_02", "modern_arm_chair_01", "sofa_03", "modern_coffee_table_01", "brass_vase_03", "island_tree_02",
          "ceramic_vase_02"]


def get(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "event3d-asset-fetch"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest + ".part", "wb") as f:
        f.write(r.read())
    os.replace(dest + ".part", dest)


def info(name):
    req = urllib.request.Request(API + name, headers={"User-Agent": "event3d-asset-fetch"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def hdri(cache, name, res="2k"):
    get(info(name)["hdri"][res]["hdr"]["url"], os.path.join(cache, "hdri", name + ".hdr"))


def tex(cache, name, res="2k"):
    d = info(name)
    for key, out in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor")):
        if key in d:
            get(d[key][res]["jpg"]["url"], os.path.join(cache, "tex", name, out + ".jpg"))


def model(cache, name, res="1k"):
    g = info(name)["gltf"][res]["gltf"]
    base = os.path.join(cache, "models", name)
    get(g["url"], os.path.join(base, name + ".gltf"))
    for rel, f in g.get("include", {}).items():
        get(f["url"], os.path.join(base, rel))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=os.path.expanduser("~/.cache/event3d"))
    ap.add_argument("--hdri"); ap.add_argument("--tex"); ap.add_argument("--models")
    a = ap.parse_args()
    jobs = [(hdri, (a.hdri or ",".join(HDRI)).split(",")), (tex, (a.tex or ",".join(TEX)).split(",")),
            (model, (a.models or ",".join(MODELS)).split(","))]
    bad = []
    for fn, names in jobs:
        for n in filter(None, names):
            try:
                fn(a.cache, n); print("ok", fn.__name__, n, flush=True)
            except Exception as e:
                bad.append(n); print("FAILED", fn.__name__, n, e, file=sys.stderr, flush=True)
    print("cache:", a.cache, "| failed:", bad or "none")
