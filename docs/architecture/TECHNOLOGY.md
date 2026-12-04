# Technology and upstream options

Status: proposed defaults, plus a Prototype that runs on a different stack (Qt) in a separate local checkout. Neither is a locked selection. Updated: 2026-12-02.

## Baseline

| Area | Proposed choice | Tradeoff / validation |
| --- | --- | --- |
| Desktop | Electron + TypeScript + React | Consistent Chromium surface; measure memory/startup and maintain runtime updates |
| Source browser | WebContentsView | Separate remote view from trusted UI; verify sessions/acquisition on target sites |
| Engine | Python worker | Good OCR/AI ecosystem; validate per-OS packaging and model runtime compatibility |
| Control protocol | JSON-RPC over stdio | No local HTTP server for core; validate framing, logs, cancellation, and large-asset references |
| Canonical data | SQLite, one worker writer | Simple local ownership; add migrations/backups with implementation |
| Media | Local content-addressed file store | Preserve sources; control cache growth and decoded-image memory |
| OCR baseline | PaddleOCR detection; manga-ocr for Japanese; PP-OCRv5 configurations for Chinese/Korean | Not a quality conclusion; mixed scripts/artistic text need evaluation |
| Translation | Direct provider SDKs behind one interface | Verify image/schema/context capabilities per provider |
| Retrieval experiment | Qdrant local | Avoid mandatory server; benchmark filtering, size, and ownership behavior |
| Embedding experiment | Qwen3-Embedding-0.6B with BGE-M3 comparison | Load on demand; measure target-language and story-query quality |
| Reader lettering | Application-owned geometry solver and render plan; Chromium/SVG/Canvas candidate renderer | Measure real glyphs; share plan with export; engine boundary needs a spike |
| Novel web extraction | Domain adapter, Readability fallback | General article extraction is not complete chapter discovery |
| EPUB later | Evaluate foliate-js behind adapter | Pin revision; upstream documents API instability |

No model/provider, exact font set, layout backend, dependency versions, or platform minimums are locked before prototype results.

## Running Prototype versus proposed baseline

The table above is **Proposed**. The Prototype in the separate `runtime/` checkout differs from it, and the difference is an observation, not a decision.

| Area | Proposed baseline | Running Prototype (label: Prototype) |
| --- | --- | --- |
| Desktop | Electron + TypeScript + React | PySide6/Qt with Fluent controls, inherited from the fork |
| Engine | Python worker | Python worker (the fork's engine) |
| OCR and cleanup | PaddleOCR / manga-ocr routing | The fork's local detection, OCR and inpainting. See [Linux PyTorch backend](#linux-pytorch-backend) |
| Translation | Direct provider SDKs behind one interface | Gemini 2.5 Flash-Lite and 3.1 Flash-Lite, used only as experiment settings. They are not the default, and no paid provider is selected (O-001 stays Open) |
| Canonical data | SQLite, one worker writer | SQLite library and memory store with no managed migrations |
| Retrieval | Qdrant local, Qwen3-Embedding-0.6B vs BGE-M3 | A read-only SQLite research vector store built outside the app. Qdrant is not used. No embedding comparison was run |
| Source browser | WebContentsView | None. Intake is by a Chrome companion extension and a native host |

Only the dependencies already in the `runtime/` checkout are installed there. The proposed Electron stack is not installed anywhere.

### Linux PyTorch backend

The Qt shortcut and the Chrome native host use `runtime/.venv/bin/python -m desktop_qt_ui.main`. From the runtime checkout, use the existing locked NVIDIA dependency group to provision that environment with `uv sync --locked --no-default-groups --group cuda13.0`. This group includes PyTorch `2.13.0+cu130` and torchvision `0.28.0+cu130`. The [PyTorch wheel matrix](https://pytorch.org/get-started/previous-versions/) lists these builds, and the [NVIDIA compatibility table](https://docs.nvidia.com/deploy/cuda-compatibility/latest/minor-version-compatibility.html) lists the CUDA 13.x driver requirement.

The desktop engine requests CUDA through the existing **Use GPU** setting. It falls back to CPU if the GPU is unavailable. For a CPU-only installation, select the existing `cpu` group in place of `cuda13.0`.

On 2026-12-02, the Linux Prototype was checked on an RTX 3050 Laptop GPU with 4 GiB VRAM and NVIDIA driver `595.99.02`. A PyTorch matrix multiplication completed on `cuda:0`. On one synthetic page, the Reader's reference OCR workflow ran the default text detector and the 48px OCR model on CUDA and exported the expected text. With CUDA hidden, the same workflow completed on CPU while **Use GPU** was still enabled. The first CUDA trial completed after a memory allocation warning at the configured 2048-pixel detection size. This check covers one page of detection and OCR.

### Desktop resource protection

On first launch without a saved user configuration, the Qt Prototype checks available logical CPU threads, installed RAM and PyTorch CUDA memory. It selects a starting configuration for GPU use, pages per batch, text detection, inpainting, upscale tile size and colorization, and enables resource protection. Devices with at most four available threads, under 12 GiB RAM or under 5 GiB CUDA memory use the lighter configuration. CUDA starts enabled with at least 3 GiB visible VRAM when PyTorch can use it. A dismissible dialog summarizes the selected settings and can open Settings. Existing saved configurations keep their values. These are starting heuristics based on capacity.

The Qt Prototype enables **Resource Protection** by default for desktop translation jobs, including Reader chapter translation and reference OCR. Preferences apply to the next job. The defaults are 85% system CPU load for five consecutive one-second samples, 85% system RAM use, and 80% total CUDA VRAM use. Protected jobs run pipeline stages sequentially. At a processing checkpoint, sustained CPU pressure reduces PyTorch and OpenCV threads, and RAM pressure drops idle image model caches while keeping in-flight translation data. If system load remains high, the job waits and automatically continues when usage drops below the threshold. The Reader displays the current resource when waiting, and the user can still stop the job.

On CUDA, the guard sets a PyTorch allocator budget after accounting for memory already in use. It starts on CPU when it cannot establish a CUDA budget with at least 512 MiB of additional headroom. If total VRAM reaches the threshold at a processing checkpoint, it releases idle image models and moves image processing to CPU in the same job. If PyTorch reports CUDA out of memory during page preprocessing, the job switches to CPU and retries preprocessing that page once. At the start of a later page, the guard can return to CUDA when usage is at least 10 percentage points below the fallback threshold and a fresh budget leaves at least 512 MiB of headroom. With the default 80% fallback threshold, it can resume CUDA at 70% or lower. After a fallback it leaves at least one further page on CPU, doubling that delay after each fallback in the same job up to eight pages. Completed pages are kept. Protected jobs use CPU for ONNX inference. A running native operation can delay a checkpoint, and the hard GPU allocation budget applies to PyTorch's CUDA allocator. Independent editor tools and the CLI have separate execution paths.

Protected CUDA jobs reserve an additional 128 MiB below the configured VRAM threshold. Before protected Default/DBNet detection, the guard refreshes the allocator budget and estimates the required memory from the padded image or tile batch, model state and optional auxiliary detection. It reuses measured allocation peaks for comparable detections within the task. If the estimate does not fit, the guard first releases idle non-detector image models and checks again. It selects CPU before inference when the estimate still does not fit and keeps the configured detection resolution. External GPU allocations can still change between checkpoints.

## Why Electron is currently preferred

This is the proposed rationale. The Prototype currently runs on Qt, and Electron is kept as a comparison option (D-021 Proposed, O-003 Open). The latest product direction includes opening remote sources and a right-hand app tools panel. Electron exposes WebContentsView and a bundled browser runtime. Tauri remains a valid alternative, particularly if the source browser is removed; its platform WebViews need a separate compatibility evaluation.

This is not a claim that Electron uses less RAM or that all sites work inside it.

## Upstream assessment

| Upstream | Verified documentation facts | Proposed use |
| --- | --- | --- |
| [`TaiThanDen/manga-translator-ui`](https://github.com/TaiThanDen/manga-translator-ui) | User-authorized fork of `hgmzhn/manga-translator-ui`; fork confirmed on 2026-11-29; GPL-3.0 | Prototype baseline (SPIKE-001 started): cloned as a separate local `runtime/` checkout with a companion browser extension. It is a candidate, not a final selection (O-003). This repository's Git does not track it and does not vendor its code |
| Electron React Boilerplate | Electron/React/TypeScript foundation; MIT | Leading starter candidate for a future scaffold |
| Min Browser | Electron browser; Apache-2.0 | Compare if full browser features are required |
| Comic Translate | Python/PySide6 pipeline and editor; Apache-2.0 repository license | Study or selectively integrate after code/dependency review |
| BallonsTranslator | Context, glossary, visual memory and typesetting documented | Research reference, not assumed integration |
| manga-image-translator | OCR/cleanup/render pipeline; GPL-3.0 repository license | Research reference; deliberate licensing decision before reuse |
| Wexond browser-base | Repository archived in 2023 | Not the default starter |

This repository is a documentation repository and is not a fork of any of these projects. No upstream runtime code is copied into it. The `runtime/` checkout is a separate Git repository (a fork, GPL-3.0). It is neither a submodule nor staged here. Whether to track it as a submodule, a pinned reference, or leave it untracked with an ignore rule is Open (O-011). Creating a starter-based project later is distinct from preserving a long-lived fork relationship.

## Framework restraint

LangChain is not necessary to implement retrieval plus provider calls. Begin with explicit pipeline stages, schemas, and durable job state. Evaluate LangGraph if interrupts, resume, branching, and review state become complex enough to justify it.

A separate model per role is not required. Separate discovery, screening, and quality assessment as stages; same-model calls are a baseline, selective escalation is an experiment.

Defer graph DB, Redis/Celery, server accounts, mandatory cloud storage, image embeddings, custom training, and fine-tuning until a demonstrated need exists. A SQL representation can model relationships without a graph database.

## Packaging and implementation checks

- Prototype current supported OS first; release OS order is open.
- Test Python/OCR dependencies and download paths on each intended platform.
- Pin selected models and package versions only after compatibility checks.
- Do not install every OCR/embedding model at startup; use explicit download/cache policy.
- Keep keys in a suitable OS-backed credential store, not renderer source or project exports.
- Review original code, dependencies, fonts, weights, and datasets as separate license inventories.

Primary sources and comparison limitations are in the [reference index](../research/REFERENCES.md). Pending choices are in the [decision register](../decisions/DECISIONS.md).
