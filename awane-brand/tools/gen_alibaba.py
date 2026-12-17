#!/usr/bin/env python3
"""Generate images with Alibaba Cloud Model Studio (Qwen-Image, Wan text-to-image).

The API key is never stored here. Either:
  - save it as a Network secret for host dashscope-intl.aliyuncs.com in the cloud
    environment settings (the proxy adds it to each request), or
  - export DASHSCOPE_API_KEY on your own machine.

Usage:
  python3 gen_alibaba.py "prompt" out.png [--model qwen-image|wan2.2-t2i-plus] [--size 1328*1328] [--seed 7]

Tip for real-looking branded mockups: ask for the logo area as
"a flat patch in completely solid pure chroma-key green #00FF00, evenly lit, no text",
then place the real artwork with the brand skill's photo_mockup.py chroma command.
"""
import argparse, json, os, sys, time, urllib.request

BASE = os.environ.get("DASHSCOPE_BASE", "https://dashscope-intl.aliyuncs.com/api/v1")
KEY = os.environ.get("DASHSCOPE_API_KEY", "sk-placeholder")  # placeholder is replaced by the proxy


def call(method, path, body=None, extra=None):
    h = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}
    h.update(extra or {})
    req = urllib.request.Request(BASE + path, method=method, headers=h,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:400]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt"); ap.add_argument("out")
    ap.add_argument("--model", default="qwen-image")
    ap.add_argument("--size", default="1328*1328", help="qwen-image: 1664*928, 1472*1140, 1328*1328, 1140*1472, 928*1664")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--negative", default="text, letters, watermark, logo, blurry, deformed hands")
    a = ap.parse_args()

    params = {"size": a.size, "n": 1, "prompt_extend": False, "watermark": False}
    if a.seed is not None:
        params["seed"] = a.seed
    body = {"model": a.model, "input": {"prompt": a.prompt, "negative_prompt": a.negative}, "parameters": params}
    task = call("POST", "/services/aigc/text2image/image-synthesis", body, {"X-DashScope-Async": "enable"})
    tid = task["output"]["task_id"]; print("task", tid)
    for _ in range(90):
        time.sleep(4)
        st = call("GET", f"/tasks/{tid}")["output"]
        if st["task_status"] == "SUCCEEDED":
            url = st["results"][0]["url"]
            urllib.request.urlretrieve(url, a.out); print("saved", a.out); return
        if st["task_status"] in ("FAILED", "CANCELED", "UNKNOWN"):
            sys.exit(f"task {st['task_status']}: {json.dumps(st)[:400]}")
    sys.exit("timed out")


if __name__ == "__main__":
    main()
