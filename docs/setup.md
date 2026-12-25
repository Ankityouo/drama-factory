# Setup — install the drama pipeline on a fresh PC

Written to be executed literally — by an AI agent or by a human. Every step has a check.
If a check fails, fix it before moving on; later steps depend on it.

You are installing: ComfyUI (the local render server) + custom nodes + the AI models (the big
downloads) + the engine's Python packages + ffmpeg. Everything is local and free — no cloud,
no accounts, no subscriptions.

**Install folder:** Clone this repo into **`C:\DramaSeries`** so the entire pipeline (`engine/`,
`rules/`, `skill/`, `workflows/`, `docs/`, `config.json`, and every series you create) lives in
one folder. Whenever you want to make a new drama series later, open a new AI agent session,
select **`C:\DramaSeries`** as the workspace folder, and tell the agent to read the pipeline and
start creating.

```powershell
git clone https://github.com/Ankityouo/drama-factory.git C:\DramaSeries
cd C:\DramaSeries
```

## 1. Check the PC

| What | Need | Check |
|---|---|---|
| OS | Windows 10/11 | `winver` |
| GPU | NVIDIA, **16 GB+ VRAM** (built around 16-17 GB; ReCaVSR int8 needs compute capability 7.5+ — RTX 20-series up — and its fast kernels need 8.0+, RTX 30-series up) | `nvidia-smi` — read the total memory |
| Disk | ~100 GB free for models + ~20 GB for ComfyUI and outputs | `Get-PSDrive C` |
| RAM | 32 GB recommended (16 GB works with the `mp_by_refs` cap) | `Get-CimInstance Win32_ComputerSystem` |

An agent: run these and report the numbers before continuing. Below the bar? Stop — the renders
will OOM or crawl.

## 2. Python 3.10+ (3.13 recommended)

From python.org (tick **Add python.exe to PATH**) or `winget install Python.Python.3.13`.
Check: `python --version`

## 3. ffmpeg

`winget install Gyan.FFmpeg` — or download from ffmpeg.org and add its `bin` folder to PATH.
Check: `ffmpeg -version`

## 4. ComfyUI

**Version matters: the pipeline was built on ComfyUI 0.49.3.** The MiniMax-H3 and Qwen-Image-2.1
core nodes only exist in recent builds — do **not** use an old ComfyUI. Python 3.12 recommended
(3.13 works; ComfyUI 0.49.x supports 3.9-3.13).

Pick one:

- **Comfy Desktop** (easiest): installer from comfy.org. It manages its own Python environment
  and keeps a `ComfyUI-Shared` folder (step 8 points config.json at it).
- **Portable / git**: clone `https://github.com/comfyanonymous/ComfyUI` wherever you like, and
  install its requirements into its own venv.

Start ComfyUI, then check the server answers:

```powershell
Invoke-WebRequest http://127.0.0.1:8188/system_stats -UseBasicParsing
```

Expected: `StatusCode 200`.

## 5. Custom nodes

Good news first: **`gen_images.py` and `gen_ph3.py` (reference pictures) need only core
ComfyUI** — their nodes ship with 0.49.3. The video/upscale workflows need these packs.
Install each into `<ComfyUI root>\custom_nodes\` (run the pack's `requirements.txt` if present,
then restart ComfyUI). ComfyUI Manager is the easy way; `git clone` also works.

**Verified sources:**

| Pack | Provides | Install |
|---|---|---|
| [rgthree-comfy](https://github.com/rgthree/rgthree-comfy) | Power Lora Loader / Power Puter (in the workflows) | Manager `rgthree-comfy` or git clone |
| [kijai/ComfyUI-KJNodes](https://github.com/kijai/ComfyUI-KJNodes) | MiniMaxChunkFeedForward, MiniMaxLowVRAMAttention, sage-attn patch | Manager `ComfyUI-KJNodes` or git clone |
| [pixaroma/ComfyUI-Pixaroma](https://github.com/pixaroma/ComfyUI-Pixaroma) | PixaromaMonitor / RunTimer (display only) | Manager or git clone |
| [yolain/ComfyUI-Easy-Use](https://github.com/yolain/ComfyUI-Easy-Use) | easy anythingIndexSwitch | Manager or git clone |
| [Carasibana/ComfyUI-H3-FaceRefine](https://github.com/Carasibana/ComfyUI-H3-FaceRefine) | H3FaceTrackCrop etc. (face refine — OFF by rule, but referenced in the graphs) | git clone |
| [PedroMarinhoDev/ComfyUI-ReCaVSR](https://github.com/PedroMarinhoDev/ComfyUI-ReCaVSR) | ReCaVSRLoader — the current upscale path | git clone + `pip install -r requirements.txt` (triton, opencv) |
| [T8mars/comfyui-minimax-h3-audio-T8](https://github.com/T8mars/comfyui-minimax-h3-audio-T8) | SolAttnMiniMax (attention) | git clone |

**Unconfirmed sources** — these packs are installed on the author's machine but carry no public
git remote. Try a ComfyUI Manager search first; if the pack isn't there, get it from the author
([youtube.com/@vyrekai_1](https://youtube.com/@vyrekai_1)). `recavsr-autofit` is the one the
current pipeline needs:

| Pack | Provides | Status |
|---|---|---|
| recavsr-autofit | `ReCaVSRUpscaleAuto` — **required by `recavsr.py`** (current upscale) | ⚠️ get from author if Manager can't find it |
| comfy-kitchen | fused kernels (adaln / rope / window attention / int8 GEMM) — package dependency pulled in by ReCaVSR's fast path | ⚠️ confirm with author |
| pika-h3-lowram | H3FreeAfterRun etc. (older graphs) | ⚠️ legacy |
| comfyui-h3-take | H3TakeLoad / H3TakeSave (older graphs) | ⚠️ legacy |
| plaguekind-nodes | MMH3LatentUpscale\* (latent-upscale path; references [ModelTC/LightX2V](https://github.com/ModelTC/LightX2V)) | ⚠️ legacy |
| comfyui-video-finishing | VideoFinishDetailTone | ⚠️ legacy |

Check: ComfyUI starts with no "missing node type" errors (open any workflow — no red nodes).

## 6. Models

Every file below goes in the folder shown. Put them where your ComfyUI install expects them
(defaults shown; check `extra_model_paths.yaml` if your install redirects folders).
**Download every row marked NEEDED for your path — ComfyUI resolves every loader path at run
time, even when a node's switch is off.** Skip the variant rows you don't use: each DiT is
~20 GB and the full set is 110-130 GB.

Your default path (graph `workflow_v4_api.json` — Singularity v1.3 — + ReCaVSR upscale +
H3-Image references) is about **75 GB**. The Singularity V3 alternative graph
(`workflow_v3pika6_api.json`) adds its ~20 GB DiT if you want it too.

| File | Size | Needed for | Folder | Download | Status |
|---|---|---|---|---|---|
| `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | ~15 GB | **all** graphs + gen_ph3 | `models\text_encoders\` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors) | ✅ |
| `minimax_h3_video_vae_int8_convrot.safetensors` | ~3 GB | **all** graphs | `models\vae\` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_video_vae_int8_convrot.safetensors) | ✅ |
| `minimax_h3_audio_vae_fp32.safetensors` | ~577 MB | **all** graphs (H3 generates audio) | `models\vae\` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_audio_vae_fp32.safetensors) | ✅ |
| `Minimax-h3_Singularity_ref2va_v3_pruned_int8.safetensors` | ~20 GB | alternative graph (v3pika6) — only if you select it in series.json | `models\diffusion_models\` | [DataifyResearch/Minimax-h3_Singularity_V3](https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3/resolve/main/Minimax-h3_Singularity_ref2va_v3_pruned_int8.safetensors) | ✅ |
| `pika_h3_flex_ref2va_comfy_bf16.safetensors` | ~1.9 GB | **all** graphs | `models\loras\` | [Pika-Labs/Pika-H3-Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex/resolve/main/comfy/loras/pika_h3_flex_ref2va_comfy_bf16.safetensors) | ✅ |
| `pika_h3_flex_fl2va_comfy_bf16.safetensors` | ~1.9 GB | referenced by graph slots | `models\loras\` | [Pika-Labs/Pika-H3-Flex](https://huggingface.co/Pika-Labs/Pika-H3-Flex/resolve/main/comfy/loras/pika_h3_flex_fl2va_comfy_bf16.safetensors) | ✅ |
| `h3-realism-people-t2v-i2v-r2v.safetensors` | ~125 MB | v3pika6 alternative graph, realistic style (off for `style: 3d`); the default v4 graph keeps all EXTRA LORAs off as saved | `models\loras\` | [fal/MiniMax-H3-Realism-People-LoRA](https://huggingface.co/fal/MiniMax-H3-Realism-People-LoRA/resolve/main/h3-realism-people-t2v-i2v-r2v.safetensors) | ✅ |
| `minimax_h3_singularity_v2_lora_avg_rank_351_bf16.safetensors` | ~3.15 GB | referenced by v3pika6 slots | `models\loras\` | [Kijai/MiniMax-H3-experimental](https://huggingface.co/Kijai/MiniMax-H3-experimental/resolve/main/loras/minimax_h3_singularity_v2_lora_avg_rank_351_bf16.safetensors) | ✅ |
| `minimax_h3_latent_upscaler_3d_fp16.safetensors` | ~659 MB | referenced by v3pika6/v4 graphs (legacy path — current upscale is ReCaVSR) | `models\latent_upscale_models\` | [Konteni2/Minimax_h3_latent_Upscaler](https://huggingface.co/Konteni2/Minimax_h3_latent_Upscaler/resolve/main/minimax_h3_latent_upscaler_3d_fp16.safetensors) | ✅ |
| `transformer_int8_convrot.safetensors` (ReCaVSR) | ~6 GB | **ReCaVSR upscale** (current path) | `models\recavsr\` | [PedroMarinhoDev/ReCaVSR-ComfyUI](https://huggingface.co/PedroMarinhoDev/ReCaVSR-ComfyUI/resolve/main/recavsr/transformer_int8_convrot.safetensors) | ✅ |
| `prompt.safetensors` (ReCaVSR) | ~4 MB | ReCaVSR | `models\recavsr\` | [kopper/ReCaVSR](https://huggingface.co/kopper/ReCaVSR/resolve/main/prompt.safetensors) | ✅ |
| `flashdecoder.safetensors` (ReCaVSR) | ~218 MB | ReCaVSR | `models\recavsr\` | [kopper/ReCaVSR](https://huggingface.co/kopper/ReCaVSR/resolve/main/flashdecoder.safetensors) | ✅ |
| `minimax_h3_image_pruned_int8_convrot.safetensors` | ~20 GB | **gen_ph3** reference pictures (current) | `models\diffusion_models\` | [Comfy-Org/MiniMax-H3-Image](https://huggingface.co/Comfy-Org/MiniMax-H3-Image/resolve/main/diffusion_models/minimax_h3_image_pruned_int8_convrot.safetensors) | ✅ |
| `minimax_h3_image_vae_fp16.safetensors` | ~1.1 GB | gen_ph3 | `models\vae\` | [Comfy-Org/MiniMax-H3-Image](https://huggingface.co/Comfy-Org/MiniMax-H3-Image/resolve/main/vae/minimax_h3_image_vae_fp16.safetensors) | ✅ |
| `face_yolov8m.pt` | ~50 MB | referenced in graphs (needed only by clips marked `face_refine: yes` — cheap insurance) | `models\ultralytics\bbox\` | [Bingsu/adetailer](https://huggingface.co/Bingsu/adetailer/resolve/main/face_yolov8m.pt) | ✅ |
| `Minimax-h3_Singularity_ref2va_Pruned_v1.3_int8.safetensors` | ~20 GB | **default graph** (v4 Singularity v1.3; the example series uses it too) | `models\diffusion_models\` | [WarmBloodAban/Minimax-h3_Singularity](https://huggingface.co/WarmBloodAban/Minimax-h3_Singularity/resolve/main/Minimax-h3_Singularity_ref2va_Pruned_v1.3_int8.safetensors) | ✅ |
| `minimax_h3_video_vae_fp16.safetensors` | ~5 GB | v4 graph (second VAE slot) | `models\vae\` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/vae/minimax_h3_video_vae_fp16.safetensors) | ✅ |
| `Motion_Repair_V2.safetensors` | ~148 MB | v4 slots | `models\loras\` | [JOKER141/MiniMax-H3-General-Motion-Continuity-Repair](https://huggingface.co/JOKER141/MiniMax-H3-General-Motion-Continuity-Repair/resolve/main/Motion_Repair_V2.safetensors) | ✅ |
| `MMH3-RealismSlider-V1.safetensors` | ~2.6 MB | v4 slots | `models\loras\` | [Kendrick222/RealismSliderH3](https://huggingface.co/Kendrick222/RealismSliderH3/resolve/main/MMH3-RealismSlider-V1.safetensors) | ✅ but ⚠️ low-trust repo (0 downloads, unknown license) |
| `minimax_h3_taomate_3step_lora_avg_rank_19_bf16.safetensors` | ~173 MB | v4 slots | `models\loras\` | ⚠️ exact file not found hosted — closest verified: [Kijai fl2va sibling](https://huggingface.co/Kijai/MiniMax-H3-experimental/tree/main/loras) (`...taomate_fl2va_3step_avg_rank_19_bf16`); family [TaoLiveAIGC/TaoMate-H3](https://huggingface.co/TaoLiveAIGC) | ⚠️ author must confirm |
| `minimax_h3_ref2v_lightx2v_turbo_4step_v0.1_resized_avg_rank_20_bf16.safetensors` | — | v4 slots | `models\loras\` | ⚠️ exact file not found hosted — verified equivalent: [lightx2v/Minimax-h3-Turbo](https://huggingface.co/lightx2v/Minimax-h3-Turbo/resolve/main/minimax_h3_ref2v_turbo_4step_v0.1_comfyui_bf16.safetensors) (different file — may change output) | ⚠️ author must confirm |
| `minimax_h3_ref2va_pruned_int8_convrot.safetensors` | ~20 GB | skip unless a graph's fallback slot loads it (v4 references it) | `models\diffusion_models\` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/diffusion_models/minimax_h3_ref2va_pruned_int8_convrot.safetensors) | ✅ |
| `minimax_h3_fl2va_pruned_int8_convrot.safetensors` | ~20 GB | skip (fl2va path only) | `models\diffusion_models\` | [Comfy-Org/MiniMax-H3](https://huggingface.co/Comfy-Org/MiniMax-H3/resolve/main/diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors) | ✅ |
| `qwen_image_2.1_int8_convrot.safetensors` | ~6.9 GB | `gen_images.py` only (legacy reference path) | `models\diffusion_models\` | [Comfy-Org/Qwen-Image-2.1](https://huggingface.co/Comfy-Org/Qwen-Image-2.1/resolve/main/diffusion_models/qwen_image_2.1_int8_convrot.safetensors) | ✅ |
| `qwen3vl_8b_int8_convrot.safetensors` | ~8.9 GB | `gen_images.py` only | `models\text_encoders\` | [Comfy-Org/Qwen-Image-2.1](https://huggingface.co/Comfy-Org/Qwen-Image-2.1/resolve/main/text_encoders/qwen3vl_8b_int8_convrot.safetensors) | ✅ |
| `qwen_image_2.1_vae_bf16.safetensors` | ~644 MB | `gen_images.py` only | `models\vae\` | [Comfy-Org/Qwen-Image-2.1](https://huggingface.co/Comfy-Org/Qwen-Image-2.1/resolve/main/vae/qwen_image_2.1_vae_bf16.safetensors) | ✅ |
| InsightFace `buffalo_l` pack | ~275 MB | skip (face refine OFF by rule; auto-downloads on first run if you enable it) | `models\insightface\models\buffalo_l\` | [insightface v0.7 release](https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip) | ⚠️ cited in workflow author's notes |

> Sources verified against the Hugging Face file-tree API; 17 of the files also byte-match the
> author's working install. The two ⚠️ LoRA rows are exact filenames the workflows reference but
> that could not be located hosted — the closest verified equivalents are different files and can
> change output/step counts.

Check: every file exists where it should: `Get-ChildItem <folder> -Recurse -Filter <filename>`.

## 7. Engine dependencies

From `C:\DramaSeries` (the repo root):

```bash
pip install -r engine/requirements.txt
```

Check: `python -c "import faster_whisper, PIL; print('ok')"`

Note: the first transcription downloads the Whisper "medium" model (~1.5 GB, CPU int8) from
Hugging Face — one time, automatic, then cached.

## 8. config.json

```powershell
copy config.example.json config.json
```

Open `config.json` and set:

- `comfy_host` — leave `http://127.0.0.1:8188` unless your ComfyUI runs elsewhere.
- `comfy_shared_dir` — the folder ComfyUI writes outputs to and reads inputs from:
  - Comfy Desktop: `%LOCALAPPDATA%\Comfy-Desktop\ComfyUI-Shared`
  - plain install: your `ComfyUI` folder (the one containing `input\` and `output\`)
- `workspace_root` — optional. Default: this repo's folder (series get created here; they stay
  out of git automatically). Set it to keep series elsewhere, e.g. `"D:/drama-series"`.

## 9. Smoke test

From `C:\DramaSeries` (the repo root) — all three must behave before the first real render:

```powershell
python -c "import sys; sys.path.insert(0, 'engine'); import config, comfy; print(comfy.SHARED)"
python engine/new_series.py "Smoke Test" ST
Remove-Item -Recurse -Force "Smoke Test"
```

1. Prints your ComfyUI-Shared path (an error here = config.json is wrong).
2. Creates the folder + `series.json` (proves the engine runs).
3. Cleans up.

## 10. Done — make a series

Follow `docs/first-series.md`, or hand the whole thing to your AI agent with the paste-ready
prompt in the README.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `comfy_shared_dir is not set (or does not exist)` | Step 8 — set it to the real folder |
| `missing node type` in ComfyUI | Step 5 — a node pack is missing |
| Render fails: model not found | Step 6 — file missing or in the wrong folder |
| CUDA out of memory | Lower `megapixels` in series.json, set `"mp_by_refs": true`, close other GPU apps |
| Render completes in under a second, no video | A switch feeds a video pass-through and prunes the graph — `clip.py` drops the known wrappers; if you edited the workflow, re-check it with `clip.py SERIES api E01_C01` |
