# License scope

## This repository

Original code and documentation are MIT-licensed. `tools/animate10.py`, which calls the Blender
Python API, is GPL-3.0-or-later; Blender (bpy) itself is downloaded for the walking-enemy pipeline and is
not included here. A GPL-licensed production tool does not by itself make the GLB it writes GPL-licensed.
Most of `tools/` and `reference/` comes from [Image2Playable](https://github.com/ntakafumi/ImageToPlayable)
(same author); the changes made for Image2Item are listed in `docs/CHANGES_FROM_IMAGE2PLAYABLE.md`.

## What the notebooks download

**Picture to shape (notebook 03, T4).** TripoSR code is MIT-licensed by Tripo AI and Stability AI.
The official [TripoSR model card](https://huggingface.co/stabilityai/TripoSR) lists MIT for the weights.
The notebook downloads both from upstream. Its compatibility code adapts portions of TripoSR and
SkinTokens. Their upstream MIT notices are reproduced in `LICENSES/TripoSR-MIT.txt` and
`LICENSES/SkinTokens-MIT.txt`. For walking enemies, notebook 03 also downloads the existing
[TokenRig checkpoints](https://huggingface.co/VAST-AI/SkinTokens) (MIT on the model card) and Qwen3 tokenizer configuration. Check each upstream distribution's terms
and the rights in the input picture and motion before distributing outputs.

**Picture to shape (the two L4 notebooks).** A pinned pixal3d.cpp CUDA build and pinned
[Pixal3D single-view GGUF weights](https://huggingface.co/raven38/pixal3d-sv-q8_0-v1/tree/46d399ac986f45a0d7f5b1ca5058614d8729a131).
The Pixal3D and runtime notices are retained in `LICENSES/Pixal3D`. DINOv3 has its own license with
use restrictions, redistribution conditions and research attribution requirements. The NAF component
retains Apache-2.0. Background removal uses the MIT BiRefNet-lite ONNX conversion and MIT ONNX Runtime.

**Bones (notebook 02).** TokenRig / SkinTokens code and published checkpoints, with their dependencies,
installed by `reference/setup_l4.py --rig-only`.

**What is not installed.** Image2Item never runs the TRELLIS mesh-generation path of Image2Playable's
notebook 01, so nvdiffrast (NVIDIA Source Code License: non-commercial research or evaluation) and the
Gaussian-splatting rasterizer (non-commercial research and evaluation) are not built or used.
`reference/setup_l4.py` still names them, because it is the same file as in Image2Playable; with
`--rig-only`, which is the only way these notebooks call it, that part is skipped.

Read each upstream license yourself before a commercial use: this summary is not legal advice.

## Motions, pictures and outputs

`motions/creature-motion.json` is CC BY 4.0 (MOTIONS_LICENSE.md). The four pictures in `examples/`
(and their SVG sources in `examples/source/`) are CC BY 4.0, credit "Image2Item sample pictures by Takafumi Nakanishi".
Their SVG code was written by Claude Fable 5.2 (an AI by Anthropic) at the author's direction and turned into PNG by a
program; how far copyright reaches a picture made by an AI differs between countries, so the grant is made to the
extent copyright applies. Takanyan, Taka and the Shiitakemu are not licensed here.

Rights in a picture you put in stay with whoever holds them. Put in only pictures you may use and
transform. Neither MIT nor CC BY gives rights in someone else's character.

## Separate ZeroGPU prototype

The README reports a private experiment using TripoSR's code and official weights.
That hosted environment, its background-removal dependencies and model weights are outside this repository's distribution.
Check their upstream terms before deploying a public service. The licenses for notebook 03 and the included sample illustrations and motions remain as listed above.
