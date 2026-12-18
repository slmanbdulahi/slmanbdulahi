#!/usr/bin/env python3
"""Awane Studio - generate the blank photo scenes on your own PC, free, with open models.

Backends
  comfy  : ComfyUI (NVIDIA GPU) at http://127.0.0.1:8188 with the ComfyUI-GGUF node.
  sdcpp  : stable-diffusion.cpp CLI (CPU fallback, slow but works anywhere).

Models (downloaded by awane-studio.ps1, all open weights, no token needed)
  flux   : FLUX.1-schnell Q4_0 GGUF  - photoreal scenes (default)
  qwen   : Qwen-Image Q4_0 GGUF       - when real Arabic/English text must appear (GPU only)
  wan    : Wan 2.2 TI2V-5B            - 5 s video clips (GPU only)

The model never draws the Awane logo: printable surfaces are generated blank and the real
artwork is placed afterwards by ai/compose.py (corner points are fitted per image).

Standard library only, so it runs from any Python 3.9+.

Examples
  python make_scenes.py --backend comfy                 # all photo scenes with FLUX
  python make_scenes.py --backend comfy --only cup,pen
  python make_scenes.py --backend comfy --model wan --only steam
  python make_scenes.py --backend sdcpp --sd D:\\AwaneStudio\\sdcpp\\sd-cli.exe --models D:\\AwaneStudio\\models
  python make_scenes.py --export-workflows workflows    # write the ComfyUI JSON files
"""
import argparse, json, os, random, shutil, subprocess, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DEFAULT = os.path.join(os.path.dirname(HERE), "ai", "raw-pc")

# Direction A+B: low warm side light with long shadows (Sundial). No text anywhere - type is placed later.
LIGHT = ("low warm late-afternoon sun from the left casting long soft shadows across the scene, "
         "photorealistic, 50mm lens, natural colour, no text, no letters, no logos, no writing")
BLANK = "completely plain and blank, nothing printed on it"

SCENES = {  # name: (width, height, seed, prompt)
    "apron": (1024, 1280, 7, "professional product photograph of a plain terracotta cotton canvas barista apron hanging on "
              f"a wooden hanger against a warm off-white plaster wall, realistic fabric weave and stitching, the chest is {BLANK}, {LIGHT}"),
    "tshirt": (1024, 1280, 11, "professional product photograph of a plain espresso-brown heavyweight cotton t-shirt on a wooden "
               f"hanger against a warm plaster wall, realistic fabric folds, the chest is {BLANK}, {LIGHT}"),
    "pen": (1280, 832, 5, "close-up product photograph of a hand holding a matte terracotta ballpoint pen over an open cream "
            f"notebook on a terrazzo café table, the pen barrel is {BLANK}, {LIGHT}"),
    "book": (1280, 1024, 9, "product photograph of a closed hardcover book with a plain matte terracotta linen cover lying on a "
             f"terrazzo café table next to a ceramic espresso cup, the cover is {BLANK}, {LIGHT}"),
    "cup": (1024, 1280, 3, "product photograph of a takeaway paper coffee cup with a plain cream cardboard sleeve on a terrazzo "
            f"counter by a window, the sleeve is {BLANK}, {LIGHT}"),
    "menu": (768, 960, 21, "a large plain blank dark espresso-brown matte board mounted on a warm plaster wall above a café "
             f"counter with a coffee grinder, the board is {BLANK}, {LIGHT}"),
    "receipt": (768, 960, 21, "a hand holding a plain blank white thermal paper receipt next to a ceramic coffee cup on a "
                f"terrazzo counter, the receipt paper is {BLANK}, {LIGHT}"),
    "shopfront": (1280, 832, 21, "exterior of a small modern coffee shop at golden hour in Nairobi, warm plaster facade, large "
                  "glass window, a plain dark espresso-brown sign band above the window with nothing on it, terracotta potted "
                  f"plants, {LIGHT}"),
    "interior": (1280, 832, 21, "interior of a calm specialty coffee house, warm plaster walls, terracotta velvet bench, "
                 "terrazzo tables, a single beam of low sunlight cutting across the room casting a long shadow, empty, quiet, "
                 f"{LIGHT}"),
}
VIDEOS = {  # Wan 2.2 TI2V-5B clips: name: (width, height, frames, seed, prompt)
    "steam": (1280, 704, 121, 4, "slow push-in on a ceramic coffee cup on a terrazzo table, gentle steam rising and curling in "
              "a beam of low warm sunlight, dust motes drifting, long soft shadows, photorealistic, cinematic, no text"),
    "pan": (1280, 704, 121, 8, "slow lateral camera pan across a calm coffee house interior at sunset, warm plaster walls, "
            "terracotta velvet bench, light beams moving across terrazzo tables, photorealistic, cinematic, no text"),
}
NEG_FAST = ("text, letters, words, logo, watermark, signature, (octane render, render, drawing, anime, cartoon:1.3), "
            "(worst quality, low quality, blurry:1.2), deformed hands, extra fingers, distorted, oversaturated")
NEG_WAN = "text, letters, logo, watermark, blurry, distorted, low quality, static, jpeg artifacts"

F = {  # model file names, as awane-studio.ps1 places them
    # ComfyUI-GGUF files (city96). stable-diffusion.cpp uses its own GGUF flavour: SDCPP below.
    "flux_unet": "flux1-schnell-Q4_K_S.gguf", "clip_l": "clip_l.safetensors", "t5": "t5-v1_1-xxl-encoder-Q4_K_M.gguf", "ae": "ae.safetensors",
    "qwen_unet": "qwen-image-Q4_0.gguf", "qwen_te": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "qwen_vae": "qwen_image_vae.safetensors",
    "fast_ckpt": "RealVisXL_V5.0_Lightning_fp16.safetensors",
    "wan_unet": "wan2.2_ti2v_5B_fp16.safetensors", "wan_te": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "wan_vae": "wan2.2_vae.safetensors",
}


SDCPP = {"flux_unet": "flux1-schnell-Q4_0.gguf", "clip_l": "clip_l-Q8_0.gguf", "t5": "t5xxl-Q4_0.gguf", "ae": "ae.safetensors"}


# ---------- ComfyUI workflows (API format) ----------
def wf_flux(prompt, w, h, seed, prefix):
    return {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": F["flux_unet"]}},
        "2": {"class_type": "DualCLIPLoaderGGUF", "inputs": {"clip_name1": F["clip_l"], "clip_name2": F["t5"], "type": "flux"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": F["ae"]}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["4", 0]}},
        "6": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "seed": seed, "steps": 4, "cfg": 1.0,
                                                    "sampler_name": "euler", "scheduler": "simple", "positive": ["4", 0],
                                                    "negative": ["5", 0], "latent_image": ["6", 0], "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": prefix}},
    }


def wf_fast(prompt, w, h, seed, prefix, batch=1):
    """RealVisXL V5 Lightning: 5 steps, CFG 1.5, DPM++ SDE Karras - a few seconds per image on a 6 GB GPU."""
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": F["fast_ckpt"]}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG_FAST, "clip": ["1", 1]}},
        "4": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": batch}},
        "5": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "seed": seed, "steps": 5, "cfg": 1.5,
                                                    "sampler_name": "dpmpp_sde", "scheduler": "karras", "positive": ["2", 0],
                                                    "negative": ["3", 0], "latent_image": ["4", 0], "denoise": 1.0}},
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
    }


def load_prompts(path):
    """name | WxH | prompt  (lines starting with # are comments)."""
    out = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        name, size, prompt = [x.strip() for x in line.split("|", 2)]
        w, h = (int(v) for v in size.lower().split("x"))
        out[name] = (w, h, prompt)
    return out


def comfy_submit(url, wf):
    req = urllib.request.Request(f"{url}/prompt", data=json.dumps({"prompt": wf, "client_id": "awane"}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req, timeout=60))["prompt_id"]
    except urllib.error.HTTPError as e:
        sys.exit(f"ComfyUI rejected the workflow:\n{e.read().decode(errors='replace')[:1500]}")


def comfy_collect(url, pid, out_dir, name):
    """Wait for one queued prompt and save every image it produced. Returns the saved paths."""
    while True:
        hist = json.load(urllib.request.urlopen(f"{url}/history/{pid}", timeout=60))
        if pid in hist:
            st = hist[pid].get("status", {})
            if st.get("status_str") == "error":
                sys.exit(f"ComfyUI error: {json.dumps(st.get('messages', []))[:1500]}")
            files = [f for node in hist[pid].get("outputs", {}).values() for f in node.get("images", [])]
            if files:
                paths = []
                for i, f in enumerate(files):
                    q = urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""),
                                                "type": f.get("type", "output")})
                    path = os.path.join(out_dir, f"{name}.png" if len(files) == 1 else f"{name}_{i + 1}.png")
                    with urllib.request.urlopen(f"{url}/view?{q}", timeout=600) as r, open(path, "wb") as o:
                        shutil.copyfileobj(r, o)
                    paths.append(path)
                return paths
        time.sleep(0.5)


def run_fast(a):
    """Queue every prompt at once so the GPU never waits, then collect. Prints images per minute."""
    table = load_prompts(a.prompts)
    names = [n.strip() for n in a.only.split(",")] if a.only else list(table)
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time(); jobs = []
    for n in names:
        w, h, p = table[n]
        seed = a.seed if a.seed is not None else random.randint(1, 2**31)
        jobs.append((n, comfy_submit(a.url, wf_fast(p, w, h, seed, f"awane/{n}", a.batch))))
    print(f"queued {len(jobs)} prompt(s) x {a.batch} image(s) each", flush=True)
    total = 0
    for n, pid in jobs:
        paths = comfy_collect(a.url, pid, a.out, n); total += len(paths)
        print(f"  [{time.time() - t0:5.1f}s] {n}: {len(paths)} image(s)", flush=True)
    dt = time.time() - t0
    print(f"\n{total} images in {dt:.0f}s = {total / dt * 60:.1f} images/minute  ->  {a.out}")


def wf_qwen(prompt, w, h, seed, prefix):
    return {
        "1": {"class_type": "UnetLoaderGGUF", "inputs": {"unet_name": F["qwen_unet"]}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": F["qwen_te"], "type": "qwen_image", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": F["qwen_vae"]}},
        "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.1}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["2", 0]}},
        "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "seed": seed, "steps": 20, "cfg": 2.5,
                                                    "sampler_name": "euler", "scheduler": "simple", "positive": ["5", 0],
                                                    "negative": ["6", 0], "latent_image": ["7", 0], "denoise": 1.0}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": prefix}},
    }


def wf_wan(prompt, w, h, frames, seed, prefix):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": F["wan_unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": F["wan_te"], "type": "wan", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": F["wan_vae"]}},
        "4": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["1", 0], "shift": 8.0}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": NEG_WAN, "clip": ["2", 0]}},
        "7": {"class_type": "Wan22ImageToVideoLatent", "inputs": {"vae": ["3", 0], "width": w, "height": h,
                                                                   "length": frames, "batch_size": 1}},
        "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "seed": seed, "steps": 20, "cfg": 5.0,
                                                    "sampler_name": "uni_pc", "scheduler": "simple", "positive": ["5", 0],
                                                    "negative": ["6", 0], "latent_image": ["7", 0], "denoise": 1.0}},
        "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
        "10": {"class_type": "CreateVideo", "inputs": {"images": ["9", 0], "fps": 24.0}},
        "11": {"class_type": "SaveVideo", "inputs": {"video": ["10", 0], "filename_prefix": prefix,
                                                      "format": "auto", "codec": "auto"}},
    }


# ---------- ComfyUI client ----------
def comfy_run(url, wf, out_path):
    req = urllib.request.Request(f"{url}/prompt", data=json.dumps({"prompt": wf, "client_id": "awane"}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        pid = json.load(urllib.request.urlopen(req, timeout=60))["prompt_id"]
    except urllib.error.HTTPError as e:
        sys.exit(f"ComfyUI rejected the workflow:\n{e.read().decode(errors='replace')[:1500]}")
    while True:
        time.sleep(2)
        hist = json.load(urllib.request.urlopen(f"{url}/history/{pid}", timeout=60))
        if pid not in hist:
            continue
        st = hist[pid].get("status", {})
        if st.get("status_str") == "error":
            sys.exit(f"ComfyUI error: {json.dumps(st.get('messages', []))[:1500]}")
        for node in hist[pid].get("outputs", {}).values():
            for key in ("images", "videos", "gifs"):
                for f in node.get(key, []):
                    q = urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""),
                                                "type": f.get("type", "output")})
                    ext = os.path.splitext(f["filename"])[1]
                    path = os.path.splitext(out_path)[0] + ext
                    with urllib.request.urlopen(f"{url}/view?{q}", timeout=600) as r, open(path, "wb") as o:
                        shutil.copyfileobj(r, o)
                    return path
        if st.get("completed"):
            sys.exit("ComfyUI finished but returned no file.")


def comfy_ready(url):
    try:
        urllib.request.urlopen(f"{url}/system_stats", timeout=5)
        return True
    except Exception:
        return False


# ---------- stable-diffusion.cpp (CPU) ----------
def sdcpp_run(sd, models, prompt, w, h, seed, out_path, threads):
    cmd = [sd, "--diffusion-model", os.path.join(models, SDCPP["flux_unet"]), "--vae", os.path.join(models, SDCPP["ae"]),
           "--clip_l", os.path.join(models, SDCPP["clip_l"]), "--t5xxl", os.path.join(models, SDCPP["t5"]),
           "--cfg-scale", "1.0", "--sampling-method", "euler", "--steps", "4", "-W", str(w), "-H", str(h),
           "--seed", str(seed), "-p", prompt, "-o", out_path]
    if threads:
        cmd += ["-t", str(threads)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(out_path):
        sys.exit(f"sd-cli failed:\n{(r.stderr or r.stdout)[-1500:]}")
    return out_path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backend", choices=["comfy", "sdcpp"], default="comfy")
    ap.add_argument("--model", choices=["fast", "flux", "qwen", "wan"], default="flux",
                    help="fast = RealVisXL Lightning (seconds per image); flux = best quality")
    ap.add_argument("--prompts", default=os.path.join(HERE, "prompts_awane.txt"), help="prompt file for --model fast")
    ap.add_argument("--batch", type=int, default=1, help="images per prompt (--model fast)")
    ap.add_argument("--only", help="comma list of scene names (default: all)")
    ap.add_argument("--out", default=OUT_DEFAULT)
    ap.add_argument("--url", default="http://127.0.0.1:8188")
    ap.add_argument("--sd", help="path to sd-cli.exe / sd.exe (sdcpp backend)")
    ap.add_argument("--models", help="folder holding the FLUX files (sdcpp backend)")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--seed", type=int, help="override every seed (new variations)")
    ap.add_argument("--random-seed", action="store_true", help="new random seed per scene")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--export-workflows", metavar="DIR")
    a = ap.parse_args()

    if a.export_workflows:
        os.makedirs(a.export_workflows, exist_ok=True)
        w, h, s, p = SCENES["cup"]
        vw, vh, n, vs, vp = VIDEOS["steam"]
        for name, wf in (("flux_schnell_gguf", wf_flux(p, w, h, s, "awane/cup")),
                         ("qwen_image_gguf", wf_qwen(p, 1328, 1328, s, "awane/qwen")),
                         ("wan22_ti2v_5b", wf_wan(vp, vw, vh, n, vs, "awane/steam"))):
            with open(os.path.join(a.export_workflows, name + ".json"), "w", encoding="utf-8") as f:
                json.dump(wf, f, indent=2, ensure_ascii=False)
        print("workflows written to", a.export_workflows)
        return

    if a.model == "fast":
        if a.backend != "comfy":
            sys.exit("--model fast needs ComfyUI on an NVIDIA GPU.")
        if not comfy_ready(a.url):
            sys.exit(f"ComfyUI is not running at {a.url}. Start it with the 'Awane Studio - ComfyUI' shortcut first.")
        a.out = a.out if a.out != OUT_DEFAULT else os.path.join(os.path.dirname(HERE), "ai", "fast")
        return run_fast(a)

    table = VIDEOS if a.model == "wan" else SCENES
    if a.list:
        for k, v in table.items():
            print(f"{k:10s} {v[0]}x{v[1]}")
        return
    names = [n.strip() for n in a.only.split(",")] if a.only else list(table)
    bad = [n for n in names if n not in table]
    if bad:
        sys.exit(f"unknown scene(s) {bad}; choose from {list(table)}")
    if a.backend == "sdcpp" and a.model != "flux":
        sys.exit("The CPU backend runs FLUX only. Qwen-Image and Wan need ComfyUI on an NVIDIA GPU.")
    if a.backend == "sdcpp" and not (a.sd and a.models):
        sys.exit("--sd and --models are required with --backend sdcpp")
    if a.backend == "comfy" and not comfy_ready(a.url):
        sys.exit(f"ComfyUI is not running at {a.url}. Start it with the 'Awane Studio - ComfyUI' shortcut first.")

    os.makedirs(a.out, exist_ok=True)
    for name in names:
        t0 = time.time()
        if a.model == "wan":
            w, h, frames, seed, prompt = table[name]
        else:
            w, h, seed, prompt = table[name]
        seed = a.seed if a.seed is not None else (random.randint(1, 2**31) if a.random_seed else seed)
        out = os.path.join(a.out, f"{name}.png" if a.model != "wan" else f"{name}.mp4")
        print(f"[{time.strftime('%H:%M:%S')}] {name} {w}x{h} seed {seed} ...", flush=True)
        if a.backend == "sdcpp":
            path = sdcpp_run(a.sd, a.models, prompt, w, h, seed, out, a.threads)
        elif a.model == "flux":
            path = comfy_run(a.url, wf_flux(prompt, w, h, seed, f"awane/{name}"), out)
        elif a.model == "qwen":
            path = comfy_run(a.url, wf_qwen(prompt, w, h, seed, f"awane/{name}"), out)
        else:
            path = comfy_run(a.url, wf_wan(prompt, w, h, frames, seed, f"awane/{name}"), out)
        print(f"    saved {path} in {time.time() - t0:.0f}s", flush=True)
    print("\nDone. Next: send these images to Claude (or run awane-studio.ps1 -Push) to place the Awane artwork.")


if __name__ == "__main__":
    main()
