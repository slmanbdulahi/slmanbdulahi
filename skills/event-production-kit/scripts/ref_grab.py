#!/usr/bin/env python3
"""Collect inspiration images into refs/ with their sources (references, never deliverables).

python3 ref_grab.py --out refs/ [--behance-json page.json ...] [--pinterest-json board.json ...] [--images URL ...]
                    [--per-project 4] [--per-board 8]

--behance-json  files saved from the Apify web-fetch tool on a Behance project page (formats ["html"]); the
                project images (mir-s3-cdn-cf.behance.net/project_modules/1400/...) are pulled from it. The CDN is
                reachable directly; behance.net itself blocks plain requests, which is why the page comes via Apify.
--pinterest-json  results saved from Apify rag-web-browser (search "pinterest <query> board", markdown) or web-fetch
                (markdown) on a PUBLIC Pinterest board page. Pinterest search and single pins need a login and
                fail; public boards render with their pins. Thumbnails (i.pinimg.com/236x/...) are upgraded to
                736x, which i.pinimg.com serves directly. Avatars (75x75) are skipped.
--images        direct image URLs (Dribbble shots, brand site, Instagram CDN links the user pasted, etc.).
Writes refs/NN.jpg and refs/sources.json [{file, url, page, kind}].
"""
import argparse, json, os, re, subprocess, sys, urllib.parse

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--behance-json", nargs="*", default=[])
ap.add_argument("--pinterest-json", nargs="*", default=[]); ap.add_argument("--per-board", type=int, default=8)
ap.add_argument("--pins", nargs="*", default=[], help=argparse.SUPPRESS); ap.add_argument("--images", nargs="*", default=[])
ap.add_argument("--per-project", type=int, default=4)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
src_path = os.path.join(a.out, "sources.json")
S = json.load(open(src_path)) if os.path.exists(src_path) else []
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"


def curl(url, dst=None):
    cmd = ["curl", "-sL", "-m", "30", "-A", UA, url] + (["-o", dst] if dst else [])
    r = subprocess.run(cmd, capture_output=True)
    return r.stdout.decode("utf-8", "ignore") if not dst else r.returncode == 0


def save(url, page, kind):
    n = len(S) + 1; ext = ".png" if url.lower().split("?")[0].endswith(".png") else ".jpg"
    dst = os.path.join(a.out, f"{n:02d}{ext}")
    if curl(url, dst) and os.path.exists(dst) and os.path.getsize(dst) > 8000:
        S.append({"file": os.path.basename(dst), "url": url, "page": page, "kind": kind}); print("saved", dst)
    elif os.path.exists(dst):
        os.remove(dst); print("skip (too small or blocked)", url, file=sys.stderr)


for f in a.behance_json:
    raw = open(f).read()
    try:
        j = json.loads(raw); body = j.get("body", raw)
        try:
            body = json.loads(body).get("html", body)
        except Exception:
            pass
        page = (json.loads(j["body"]).get("url") if isinstance(j.get("body"), str) and j["body"].startswith("{") else "") or f
    except Exception:
        body, page = raw, f
    raw = re.findall(r'https://mir-s3-cdn-cf\.behance\.net/project_modules/(?:1400|max_1200|fs|2800)(?:_webp|_opt_1)?/[A-Za-z0-9._-]+\.(?:jpg|jpeg|png|webp)', body)
    # page HTML lists *_webp folders; the plain folder serves the same image as jpg/png
    imgs = [re.sub(r'/(1400|max_1200|fs|2800)(?:_webp|_opt_1)/', r'/\1/', u) for u in raw]
    seen, names = [], set()
    for u in imgs:                      # same image appears in several sizes: keep the first (largest listed)
        n = u.rsplit("/", 1)[1]
        if n not in names:
            names.add(n); seen.append(u)
    for u in seen[:a.per_project]:
        save(u, page, "behance")

for f in a.pinterest_json:
    txt = open(f).read().replace("\\/", "/")
    # split by board: each rag-web-browser result carries its own url; fall back to the file name
    chunks = re.split(r'(?="searchResult")', txt) if '"searchResult"' in txt else [txt]
    for ch in chunks:
        m = re.search(r'https://www\.pinterest\.[a-z.]+/[A-Za-z0-9_-]+/[A-Za-z0-9_-]+/', ch)
        page = m.group(0) if m else f
        hashes = []
        for h in re.findall(r'https://i\.pinimg\.com/(?:236x|474x|564x|736x|1200x|originals)/([0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{32})\.(?:jpg|png|webp)', ch):
            if h not in hashes:
                hashes.append(h)
        for h in hashes[:a.per_board]:
            save(f"https://i.pinimg.com/736x/{h}.jpg", page, "pinterest")

for u in a.images:
    save(u, u, urllib.parse.urlparse(u).netloc)

json.dump(S, open(src_path, "w"), indent=1)
print(len(S), "references in", a.out)
