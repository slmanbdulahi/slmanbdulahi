#!/usr/bin/env python3
"""Collect inspiration images into refs/ with their sources (references, never deliverables).

python3 ref_grab.py --out refs/ [--behance-json page.json ...] [--pins URL ...] [--images URL ...] [--per-project 4]

--behance-json  files saved from the Apify web-fetch tool on a Behance project page (formats ["html"]); the
                project images (mir-s3-cdn-cf.behance.net/project_modules/1400/...) are pulled from it. The CDN is
                reachable directly; behance.net itself blocks plain requests, which is why the page comes via Apify.
--pins          Pinterest pin URLs (find them with a web search: site:pinterest.com <query>); the og:image is used.
--images        direct image URLs (Dribbble shots, brand site, Instagram CDN links the user pasted, etc.).
Writes refs/NN.jpg and refs/sources.json [{file, url, page, kind}].
"""
import argparse, json, os, re, subprocess, sys, urllib.parse

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True); ap.add_argument("--behance-json", nargs="*", default=[])
ap.add_argument("--pins", nargs="*", default=[]); ap.add_argument("--images", nargs="*", default=[])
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
    imgs = re.findall(r'https://mir-s3-cdn-cf\.behance\.net/project_modules/(?:1400|max_1200|fs)/[A-Za-z0-9._-]+\.(?:jpg|jpeg|png)', body)
    seen = []
    for u in imgs:
        if u not in seen:
            seen.append(u)
    for u in seen[:a.per_project]:
        save(u, page, "behance")

for p in a.pins:
    html = curl(p)
    m = re.search(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', html) or re.search(r'"(https://i\.pinimg\.com/originals/[^"]+\.(?:jpg|png))"', html)
    if m:
        save(m.group(1), p, "pinterest")
    else:
        print("no image found on pin", p, file=sys.stderr)

for u in a.images:
    save(u, u, urllib.parse.urlparse(u).netloc)

json.dump(S, open(src_path, "w"), indent=1)
print(len(S), "references in", a.out)
