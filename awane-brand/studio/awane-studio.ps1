<#
  Awane Studio - one-file setup for a free, local AI image/video studio on Windows.

  Run in PowerShell (your PC blocks .ps1 files by default, so use Bypass for this one run):
      powershell -ExecutionPolicy Bypass -File awane-studio.ps1
  Options:
      -Root D:\AwaneStudio   install folder (default: D:\AwaneStudio, or C:\AwaneStudio if there is no D:)
      -QwenImage             also install Qwen-Image (Arabic/English text in images, ~21 GB, NVIDIA GPU)
      -Wan                   also install Wan 2.2 TI2V-5B video (~18 GB, NVIDIA GPU, 8 GB+ VRAM)
      -CpuOnly               force the CPU engine even if an NVIDIA GPU is present
      -HfLogin               sign in to Hugging Face (optional; you type the token in this window only)
      -SkipModels            skip model downloads
      -NoScenes              set up only; do not generate the Awane scenes
      -Push                  commit the generated scenes to the GitHub branch (uses your own git login)

  What it uses - all free, open weights, no Claude usage, no API keys:
      FLUX.1-schnell (Black Forest Labs, Apache-2.0)  photo scenes
      Qwen-Image (Alibaba, Apache-2.0)                 optional, text-aware images
      Wan 2.2 TI2V-5B (Alibaba, Apache-2.0)            optional, 5-second video clips
      ComfyUI + ComfyUI-GGUF on NVIDIA GPUs, or stable-diffusion.cpp on CPU
      OmniRoute (already on this PC) is checked and started so claude-free keeps working.
#>
param(
    [string]$Root = "",
    [switch]$QwenImage,
    [switch]$Wan,
    [switch]$CpuOnly,
    [switch]$HfLogin,
    [switch]$SkipModels,
    [switch]$NoScenes,
    [switch]$Push
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # makes Invoke-WebRequest much faster
$RepoUrl = "https://github.com/slmanbdulahi/slmanbdulahi.git"
$Branch = "claude/branding-blockers-k3bc1c"

function Step($t) { Write-Host ""; Write-Host "==> $t" -ForegroundColor Cyan }
function Ok($t)   { Write-Host "    [ok] $t" -ForegroundColor Green }
function Warn($t) { Write-Host "    [!]  $t" -ForegroundColor Yellow }
function Have($c) { return [bool](Get-Command $c -ErrorAction SilentlyContinue) }
function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function Winget-Install($id, $cmd) {
    if ($cmd -and (Have $cmd)) { Ok "$id already installed"; return }
    if (-not (Have "winget")) { throw "winget is missing. Install 'App Installer' from the Microsoft Store, then run this again." }
    Write-Host "    installing $id ..."
    winget install --id $id -e --silent --accept-package-agreements --accept-source-agreements | Out-Null
    Refresh-Path
    Ok "$id installed"
}
function Latest-Asset($repo, $pattern, $exclude) {
    $rel = Invoke-RestMethod "https://api.github.com/repos/$repo/releases/latest" -Headers @{ "User-Agent" = "awane-studio" }
    $a = $rel.assets | Where-Object { $_.name -match $pattern -and (-not $exclude -or $_.name -notmatch $exclude) } | Select-Object -First 1
    if (-not $a) { throw "No release file matching '$pattern' in $repo ($($rel.tag_name))." }
    return $a
}
function Download($url, $dest) {
    if (Test-Path $dest) { Ok "already downloaded: $(Split-Path $dest -Leaf)"; return }
    Write-Host "    downloading $(Split-Path $dest -Leaf) ..."
    Invoke-WebRequest $url -OutFile "$dest.part" -UseBasicParsing
    Move-Item "$dest.part" $dest
}

# ---------------------------------------------------------------- 1. checks
Step "Checking this PC"
if (-not $Root) { if (Test-Path "D:\") { $Root = "D:\AwaneStudio" } else { $Root = "C:\AwaneStudio" } }
New-Item -ItemType Directory -Force -Path $Root, "$Root\dl" | Out-Null
Start-Transcript -Path "$Root\setup.log" -Append | Out-Null

$os = (Get-CimInstance Win32_OperatingSystem).Caption
$ramGB = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
Ok "$os, $ramGB GB RAM, installing to $Root"

$gpuName = ""; $vramGB = 0
if (-not $CpuOnly -and (Have "nvidia-smi")) {
    try {
        $q = (& nvidia-smi --query-gpu=name,memory.total --format=csv,noheader,nounits | Select-Object -First 1).Split(",")
        $gpuName = $q[0].Trim(); $vramGB = [math]::Round([double]$q[1].Trim() / 1024)
    } catch { $gpuName = "" }
}
$UseGpu = [bool]$gpuName
if ($UseGpu) { Ok "NVIDIA GPU: $gpuName ($vramGB GB VRAM) -> ComfyUI engine" }
else {
    Warn "No NVIDIA GPU found -> CPU engine (stable-diffusion.cpp). Expect roughly 5-15 minutes per image."
    if ($QwenImage -or $Wan) { Warn "Qwen-Image and Wan need an NVIDIA GPU, so they will be skipped."; $QwenImage = $false; $Wan = $false }
}
if ($Wan -and $vramGB -lt 8) { Warn "Wan 2.2 5B wants 8 GB+ VRAM; you have $vramGB GB. It may be very slow or run out of memory." }

$needGB = 14
if ($QwenImage) { $needGB += 22 }
if ($Wan) { $needGB += 19 }
$drive = (Split-Path -Qualifier $Root).TrimEnd(":")
$freeGB = [math]::Round((Get-PSDrive $drive).Free / 1GB)
if ($SkipModels) { $needGB = 4 }
if ($freeGB -lt $needGB) {
    throw "Drive ${drive}: has $freeGB GB free; this setup needs about $needGB GB. Free some space, or pass -Root on another drive."
}
Ok "Disk ${drive}: $freeGB GB free, needs about $needGB GB"

# ---------------------------------------------------------------- 2. tools
Step "Installing tools (Git, Python 3.12$(if ($UseGpu) { ', 7-Zip' }))"
Winget-Install "Git.Git" "git"
$py = $null
foreach ($cand in @("py -3.12", "python")) {
    try {
        $exe, $arg = $cand.Split(" ", 2)
        $v = if ($arg) { & $exe $arg --version 2>&1 } else { & $exe --version 2>&1 }
        if ("$v" -match "Python 3\.(1[0-4])") { $py = $cand; break }
    } catch {}
}
if (-not $py) { Winget-Install "Python.Python.3.12" $null; $py = "py -3.12" }
Ok "Python: $py"
$SevenZip = "$env:ProgramFiles\7-Zip\7z.exe"
if ($UseGpu -and -not (Test-Path $SevenZip)) { Winget-Install "7zip.7zip" $null }

# ---------------------------------------------------------------- 3. repo + venv
Step "Getting the Awane project"
$Repo = "$Root\repo"
if (Test-Path "$Repo\.git") {
    git -C $Repo fetch origin $Branch; git -C $Repo checkout $Branch; git -C $Repo pull --ff-only origin $Branch
} else {
    Write-Host "    (if GitHub asks you to sign in, a browser window will open)"
    git clone --branch $Branch $RepoUrl $Repo
}
if (-not (Test-Path "$Repo\awane-brand\studio\make_scenes.py")) { throw "Clone failed - $Repo\awane-brand\studio\make_scenes.py is missing." }
Ok "project at $Repo"

$Venv = "$Root\venv"
if (-not (Test-Path "$Venv\Scripts\python.exe")) {
    $exe, $arg = $py.Split(" ", 2)
    if ($arg) { & $exe $arg -m venv $Venv } else { & $exe -m venv $Venv }
}
& "$Venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
& "$Venv\Scripts\python.exe" -m pip install --quiet pillow numpy opencv-python "huggingface_hub[cli]" requests
$Py3 = "$Venv\Scripts\python.exe"
$Hf = "$Venv\Scripts\hf.exe"
Ok "Python environment ready"

# ---------------------------------------------------------------- 4. Hugging Face
Step "Hugging Face"
if ($HfLogin) {
    Write-Host "    Create a READ token at https://huggingface.co/settings/tokens and paste it below (this window only)."
    & $Hf auth login
} else {
    Ok "All models used here are public, so no token is needed. (Run with -HfLogin for higher download limits.)"
}

# ---------------------------------------------------------------- 5. engine
if ($UseGpu) {
    Step "Installing ComfyUI (NVIDIA)"
    $Comfy = "$Root\ComfyUI_windows_portable"
    if (-not (Test-Path "$Comfy\run_nvidia_gpu.bat")) {
        $a = Latest-Asset "comfyanonymous/ComfyUI" "^ComfyUI_windows_portable_nvidia.*\.7z$" "amd|intel"
        Download $a.browser_download_url "$Root\dl\$($a.name)"
        & $SevenZip x "$Root\dl\$($a.name)" "-o$Root" -y | Out-Null
    }
    $Nodes = "$Comfy\ComfyUI\custom_nodes"
    if (-not (Test-Path "$Nodes\ComfyUI-GGUF")) { git clone https://github.com/city96/ComfyUI-GGUF "$Nodes\ComfyUI-GGUF" }
    & "$Comfy\python_embeded\python.exe" -s -m pip install --quiet -r "$Nodes\ComfyUI-GGUF\requirements.txt"
    $M = "$Comfy\ComfyUI\models"
    $Dir = @{ unet = "$M\unet"; dm = "$M\diffusion_models"; te = "$M\text_encoders"; vae = "$M\vae" }
    Ok "ComfyUI + GGUF node ready"
} else {
    Step "Installing stable-diffusion.cpp (CPU)"
    $Sd = "$Root\sdcpp"
    $SdExe = Get-ChildItem $Sd -Recurse -Include "sd-cli.exe", "sd.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $SdExe) {
        $a = Latest-Asset "leejet/stable-diffusion.cpp" "win-avx2-x64\.zip$" "cuda|vulkan|rocm|sycl"
        Download $a.browser_download_url "$Root\dl\$($a.name)"
        Expand-Archive "$Root\dl\$($a.name)" -DestinationPath $Sd -Force
        $SdExe = Get-ChildItem $Sd -Recurse -Include "sd-cli.exe", "sd.exe" | Select-Object -First 1
    }
    if (-not $SdExe) { throw "sd-cli.exe not found after unpacking stable-diffusion.cpp." }
    $SdExe = $SdExe.FullName
    $Dir = @{ unet = "$Root\models"; dm = "$Root\models"; te = "$Root\models"; vae = "$Root\models" }
    Ok "engine: $SdExe"
}
$Dir.Values | ForEach-Object { New-Item -ItemType Directory -Force -Path $_ | Out-Null }

# ---------------------------------------------------------------- 6. models
function Hf-Get($repo, $file, $destDir) {
    $leaf = Split-Path $file -Leaf
    $dest = Join-Path $destDir $leaf
    if (Test-Path $dest) { Ok "have $leaf"; return }
    Write-Host "    downloading $leaf from $repo ..."
    & $Hf download $repo $file --local-dir "$Root\dl\hf"
    if ($LASTEXITCODE -ne 0) { throw "Download failed: $repo/$file" }
    Move-Item (Join-Path "$Root\dl\hf" $file) $dest -Force
    Ok "$leaf"
}
if (-not $SkipModels) {
    Step "Downloading FLUX.1-schnell (about 9 GB)"
    $fx = "second-state/FLUX.1-schnell-GGUF"
    Hf-Get $fx "ae.safetensors" $Dir.vae
    if ($UseGpu) {
        # ComfyUI-GGUF needs city96's GGUF flavour; the second-state files are for stable-diffusion.cpp
        Hf-Get "city96/FLUX.1-schnell-gguf" "flux1-schnell-Q4_K_S.gguf" $Dir.unet
        Hf-Get "city96/t5-v1_1-xxl-encoder-gguf" "t5-v1_1-xxl-encoder-Q4_K_M.gguf" $Dir.te
        Hf-Get $fx "clip_l.safetensors" $Dir.te
    } else {
        Hf-Get $fx "flux1-schnell-Q4_0.gguf" $Dir.unet
        Hf-Get $fx "clip_l-Q8_0.gguf" $Dir.te
        Hf-Get $fx "t5xxl-Q4_0.gguf" $Dir.te
    }
    if ($QwenImage) {
        Step "Downloading Qwen-Image (about 21 GB)"
        Hf-Get "city96/Qwen-Image-gguf" "qwen-image-Q4_0.gguf" $Dir.unet
        Hf-Get "Comfy-Org/Qwen-Image_ComfyUI" "split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors" $Dir.te
        Hf-Get "Comfy-Org/Qwen-Image_ComfyUI" "split_files/vae/qwen_image_vae.safetensors" $Dir.vae
    }
    if ($Wan) {
        Step "Downloading Wan 2.2 TI2V-5B (about 18 GB)"
        $wr = "Comfy-Org/Wan_2.2_ComfyUI_Repackaged"
        Hf-Get $wr "split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors" $Dir.dm
        Hf-Get $wr "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors" $Dir.te
        Hf-Get $wr "split_files/vae/wan2.2_vae.safetensors" $Dir.vae
    }
}

# ---------------------------------------------------------------- 7. OmniRoute
Step "OmniRoute (free model router for claude-free)"
$omni = Get-Command "omniroute.cmd" -ErrorAction SilentlyContinue
if (-not $omni) {
    if (Have "npm.cmd") {
        Write-Host "    OmniRoute not found - installing it with npm ..."
        npm.cmd install -g omniroute | Out-Null
        Refresh-Path
        $omni = Get-Command "omniroute.cmd" -ErrorAction SilentlyContinue
    } else { Warn "OmniRoute and Node.js are not installed; skipping. (Install Node.js LTS, then: npm.cmd install -g omniroute)" }
}
if ($omni) {
    function Omni-Up { try { Invoke-RestMethod "http://127.0.0.1:20128/v1/models" -TimeoutSec 3 } catch { $null } }
    $models = Omni-Up
    if (-not $models) {
        Start-Process -FilePath $omni.Source -WindowStyle Hidden
        for ($i = 0; $i -lt 30 -and -not $models; $i++) { Start-Sleep 2; $models = Omni-Up }
    }
    if ($models) { Ok "OmniRoute running on port 20128 with $(@($models.data).Count) models" }
    else { Warn "OmniRoute did not answer on port 20128. Open its dashboard (http://localhost:20128) to check." }
    if (Have "claude-free") { Ok "claude-free command is available" } else { Warn "claude-free command not found on PATH" }
}

# ---------------------------------------------------------------- 8. launchers
Step "Creating launchers"
$Make = "$Repo\awane-brand\studio\make_scenes.py"
if ($UseGpu) {
    $engineArgs = "--backend comfy"
    @"
@echo off
cd /d "$Comfy"
.\python_embeded\python.exe -s ComfyUI\main.py --windows-standalone-build
"@ | Set-Content -Encoding ASCII "$Root\start-comfyui.cmd"
} else {
    $engineArgs = "--backend sdcpp --sd `"$SdExe`" --models `"$Root\models`""
}
@"
@echo off
echo Awane Studio - generating the blank photo scenes (FLUX.1-schnell, free, local)
"$Py3" "$Make" $engineArgs %*
pause
"@ | Set-Content -Encoding ASCII "$Root\make-scenes.cmd"

$desk = [Environment]::GetFolderPath("Desktop")
$sh = New-Object -ComObject WScript.Shell
function Shortcut($name, $target) {
    $l = $sh.CreateShortcut((Join-Path $desk "$name.lnk")); $l.TargetPath = $target; $l.WorkingDirectory = $Root; $l.Save()
}
if ($UseGpu) { Shortcut "Awane Studio - ComfyUI" "$Root\start-comfyui.cmd" }
Shortcut "Awane Studio - Make scenes" "$Root\make-scenes.cmd"
Ok "desktop shortcuts created in $desk"

# ---------------------------------------------------------------- 9. first scenes
if (-not $NoScenes -and -not $SkipModels) {
    Step "Test: generating one scene (cup)"
    if ($UseGpu) {
        $up = $false
        try { Invoke-RestMethod "http://127.0.0.1:8188/system_stats" -TimeoutSec 3 | Out-Null; $up = $true } catch {}
        if (-not $up) {
            Start-Process -FilePath "$Root\start-comfyui.cmd" -WindowStyle Minimized
            for ($i = 0; $i -lt 150 -and -not $up; $i++) {
                Start-Sleep 2
                try { Invoke-RestMethod "http://127.0.0.1:8188/system_stats" -TimeoutSec 3 | Out-Null; $up = $true } catch {}
            }
            if (-not $up) { throw "ComfyUI did not start. Run start-comfyui.cmd in $Root to see the error." }
        }
        & $Py3 $Make --backend comfy --only cup
    } else {
        & $Py3 $Make --backend sdcpp --sd $SdExe --models "$Root\models" --only cup
    }
    if ($LASTEXITCODE -ne 0) { throw "The test scene failed - see the message above." }
    $ans = Read-Host "Test worked. Generate the other 8 Awane scenes now? [Y/n]"
    if ($ans -notmatch "^[nN]") {
        $rest = "apron,tshirt,pen,book,menu,receipt,shopfront,interior"
        if ($UseGpu) { & $Py3 $Make --backend comfy --only $rest }
        else { & $Py3 $Make --backend sdcpp --sd $SdExe --models "$Root\models" --only $rest }
        if ($Wan) { & $Py3 $Make --backend comfy --model wan }
    }
}

# ---------------------------------------------------------------- 10. push (optional)
if ($Push) {
    Step "Sending the scenes to GitHub"
    $raw = "awane-brand/ai/raw-pc"
    if (-not (git -C $Repo config user.name)) { git -C $Repo config user.name "Awane Studio" }
    if (-not (git -C $Repo config user.email)) { git -C $Repo config user.email "awane-studio@users.noreply.github.com" }
    git -C $Repo add $raw
    git -C $Repo commit -m "Add Awane scenes generated locally with Awane Studio"
    git -C $Repo push origin $Branch
    Ok "pushed - tell Claude 'scenes pushed' to place the artwork"
}

Step "Done"
Write-Host "    Scenes:     $Repo\awane-brand\ai\raw-pc"
Write-Host "    Make more:  double-click 'Awane Studio - Make scenes' on the desktop"
if ($UseGpu) { Write-Host "    ComfyUI:    double-click 'Awane Studio - ComfyUI', then open http://127.0.0.1:8188" }
Write-Host "    Log:        $Root\setup.log"
Write-Host "    Next:       send the images to Claude, or run again with -Push -NoScenes -SkipModels"
Stop-Transcript | Out-Null
