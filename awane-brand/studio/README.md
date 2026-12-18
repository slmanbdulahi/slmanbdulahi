# Awane Studio: free local AI scenes on your PC

This sets up a studio on your own Windows PC. It uses only free, open-weight models, so it needs no API keys and doesn't use your Claude limits.

## Quick start
1. Download `awane-studio.ps1` into any folder, for example `Downloads`.
2. Open PowerShell in that folder and run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File awane-studio.ps1
   ```
   You need `-ExecutionPolicy Bypass` because your PC blocks `.ps1` files by default. It applies to this one run only.

The script checks your PC, installs everything, makes one test image (the cup), and then asks whether to make the other 8 scenes.

## Options
| Flag | What it adds | Download | Needs |
|---|---|---|---|
| *(none)* | FLUX.1-schnell photo scenes | ~9 GB | any PC (fast with NVIDIA, slow on CPU) |
| `-QwenImage` | Qwen-Image, which can render real Arabic and English text | ~21 GB | NVIDIA GPU |
| `-Wan` | Wan 2.2 TI2V-5B, 5-second clips (cup steam, café pan) | ~18 GB | NVIDIA GPU, 8 GB+ VRAM |
| `-HfLogin` | Hugging Face sign-in for higher download limits (optional) | none | free HF account |
| `-Root E:\AwaneStudio` | installs on another drive | none | |
| `-CpuOnly` | ignores the GPU | none | |
| `-NoScenes` / `-SkipModels` | sets up without generating, or without downloading | none | |
| `-Push` | commits the scenes to the GitHub branch so Claude can finish them | none | your git login |

## What it installs
- **Engine:**
  - With an NVIDIA GPU: ComfyUI portable plus the ComfyUI-GGUF node.
  - Without one: stable-diffusion.cpp (CPU).
- **Tools:** Git, Python 3.12 and 7-Zip, using winget, only if they're missing.
- **Project:** this repository, in `D:\AwaneStudio\repo`.
- **OmniRoute:** checks that OmniRoute is running on port 20128 so `claude-free` keeps working. It installs OmniRoute only if it's missing.
- **Desktop shortcuts:** "Awane Studio - Make scenes", and "Awane Studio - ComfyUI" on GPU PCs.

## Making more
```powershell
D:\AwaneStudio\make-scenes.cmd --only cup,pen       # just these
D:\AwaneStudio\make-scenes.cmd --random-seed        # new variations
D:\AwaneStudio\make-scenes.cmd --model qwen         # Qwen-Image (GPU)
D:\AwaneStudio\make-scenes.cmd --model wan          # Wan video clips (GPU)
```
Images go to `repo\awane-brand\ai\raw-pc\`. The workflows in `workflows/` can also be dragged into ComfyUI to edit them by hand.

## Why the logo isn't in the images
The model never draws the Awane logo. AI models misspell and distort logos. The scenes come out with blank surfaces, and the real artwork is placed onto them afterwards (`ai/compose.py`), matching the folds and light. Send the images to Claude, or run with `-Push`, to get that step done.

## Troubleshooting
- **"winget is missing":** install **App Installer** from the Microsoft Store.
- **One-line install (no sign-in):** `irm https://raw.githubusercontent.com/slmanbdulahi/slmanbdulahi/claude/branding-blockers-k3bc1c/awane-brand/studio/awane-studio.ps1 -OutFile $env:TEMP\a.ps1; powershell -ExecutionPolicy Bypass -File $env:TEMP\a.ps1`
- **ComfyUI didn't start:** run `D:\AwaneStudio\start-comfyui.cmd` to see the error.
- **Everything is logged** in `D:\AwaneStudio\setup.log`.
