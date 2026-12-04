# Third-party components

Original code is MIT-licensed. The Blender API script tools/animate10.py is GPL-3.0-or-later; see LICENSE and LICENSING.md.
Dependencies and pretrained weights are downloaded when a notebook runs; their own licenses apply.
No character meshes, textures, model weights, or complete upstream source trees are bundled.

| Component | Role | Official source |
| --- | --- | --- |
| Pixal3D (pixal3d.cpp build, single-view GGUF weights) | Picture to textured mesh | https://huggingface.co/raven38/pixal3d-sv-q8_0-v1 |
| DINOv3 | Pixal3D image encoder | see LICENSES/Pixal3D/DINOv3_LICENSE.md |
| BiRefNet-lite (ONNX) / ONNX Runtime | Background removal | see LICENSES/Pixal3D |
| SkinTokens / TokenRig | Skeleton and skin weights (notebook 02) | https://github.com/VAST-AI-Research/SkinTokens |
| Qwen3-0.6B | TokenRig dependency | https://huggingface.co/Qwen/Qwen3-0.6B |
| PyTorch / torchvision | GPU inference | https://pytorch.org/ |
| bpy | Rig export via Blender (notebook 02) | https://www.blender.org/about/license/ |
| Pillow / NumPy / SciPy / OpenCV | Geometry and images | https://python-pillow.org/ ; https://numpy.org/ ; https://scipy.org/ ; https://opencv.org/ |
| Three.js | Viewers | https://github.com/mrdoob/three.js (MIT) |
| Image2Playable | Source of most of tools/ and reference/ | https://github.com/ntakafumi/ImageToPlayable |

Pinned source commits and weight revisions are specified in reference/setup_l4.py, reference/rig_mesh.py,
reference/pixal3d_models.json and tools/pixal3d_generate.py. Transitive dependencies have additional terms.
The viewers fetch Three.js from jsDelivr at run time; internet access is required.

The TRELLIS mesh-generation path (nvdiffrast, the Gaussian-splatting rasterizer) is not installed or used by
Image2Item: see LICENSING.md.
