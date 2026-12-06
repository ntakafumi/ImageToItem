# Run records — the samples were made by the programs

[Tesla T4 run records](t4/README.md)

[日本語](README.ja.md)

This folder is the record that lets anyone check, afterwards, that the samples shown in the `README` (the cucumber soldier, the crow, the fish biscuit, the feast tin) **came out of the programs in this repository**. None of the shapes, colours, bones or motions is a file written or touched up by hand, by a person or by an AI.

Each sample has a folder with:

| File | What it holds |
|---|---|
| `run-record.json` | the picture that went in (path and SHA-256), the command, start and end times (UTC), the machine (GPU, Colab release), the files that came out (name, size, SHA-256), the programs used (SHA-256 of every file in `tools/`, `reference/`, `motions/`), the list of Pixal3D weights |
| `logs/` | everything each step printed (shape generation, turning the triangles, laying the colour back, painting the back, bones, motion transfer, checks) |
| `reports/` | the figures each step wrote (outline agreement, share painted, direction error and so on) |
| `console.log` | the whole run's output |

## How to check

1. Compare `picture.sha256` in `run-record.json` with the picture in `examples/` (`examples/SHA256SUMS`).
2. Compare `outputs[].sha256` with the published GLB (`shasum -a 256 file`).
3. Compare the SHA-256 values under `programs` with the same files in this repository. That shows whether the programs are the ones the record was taken with (a file changed since has a different value).

Running the notebook on the same picture with the same `SEED` follows the same steps. GPU arithmetic varies slightly from run to run, so **the GLB that comes out need not be the same to the last bit** (the shape is nearly the same).

## The sample pictures

The four pictures in `examples/` are neither photographs nor the output of an image generator: they are **SVG (shapes and colours written as text) turned into PNG by a program**. The SVG code was written by Claude Fable 5.2 (an AI by Anthropic) at the author's direction. The SVG is in `examples/source/`; `python3 examples/source/render.py` gives the same PNGs (to the bit, on the machine they were made on).

## Where it ran

The records say which machine each step ran on. Where `machine.colab` is `true`, it ran on Google Colab (L4 GPU).

## The record of each sample

All four are records of runs from picture to finished file on Google Colab (NVIDIA L4), taken on 4 December 2026 with the programs as they were in the repository then (v0.1.0). Since then the material step was added, which changed five of the 36 files listed under `programs` (`tools/colab_runtime.py`, `tools/finish_item.py` and the three viewers in `reference/`); the other 31 still match the repository. The README's pictures and video show these four outputs; the sample GLBs now have the material step run on them (see the end of this page).

| Sample | Folder | Start → end (UTC) | SHA-256 of the GLB that came out (first 16 characters) |
|---|---|---|---|
| Cucumber soldier (SEED 42) | [`cucumber/`](cucumber/) | 12:05:30 → 12:37:01 | `7d50a27668d3820b` |
| Crow | [`crow/`](crow/) | 11:47:04 → 11:51:48 | `fa79a95fe2d16bf9` |
| Fish biscuit | [`fish-biscuit/`](fish-biscuit/) | 11:43:30 → 11:47:03 | `b8c50756918b06f0` |
| Feast tin | [`feast-tin/`](feast-tin/) | 11:36:11 → 11:43:29 | `a1f2b6df064dd9ea` |
| Cucumber soldier (SEED 7, stopped part-way) | [`cucumber-seed7-stopped/`](cucumber-seed7-stopped/) | — | — |

- The cucumber's time includes building the engine at the start of its session (about 12 minutes). The other three ran in a session where it was already built.
- **The cucumber soldier (SEED 7)** is a run with the same programs that stopped at the direction check after the bones went in. Having stopped part-way it has no `run-record.json`, only the output (`console.log`). The run that did not work is kept too.
- The same picture and the same `SEED` do not give the same GLB to the last bit from run to run (the crow, run twice, had the same number of faces and the same file size, and a different SHA-256).
- The scripts that took the records are in [`jobs/`](jobs/) (they call the same functions as the notebooks in the same order, then write the record).

## The material step (added 6 December 2026)

The runs above were made before Image2Item had the `MATERIAL` setting, and in them the cucumber soldier and the crow came out as metal all over (Pixal3D's guess). The samples now are **those same outputs with the material step run on them**. The shapes were not made again, so this step ran on a CPU (it needs no GPU), not on Colab.

Each sample's `material/` folder holds `material-record.json` (the command, the SHA-256 of the programs, of what went in and of what came out, and the values measured before and after), `material.log` (what the step printed) and the JSON that goes with the GLB.

| Sample | `MATERIAL` | How | SHA-256 of the GLB before → after (first 16 characters) |
|---|---|---|---|
| Cucumber soldier | `matte` | `tools/material.py` on the finished GLB | `7d50a27668d3820b` → `9f4f5ea9523896b1` |
| Crow | `matte` | `tools/material.py` on the finished GLB | `fa79a95fe2d16bf9` → `8f42bf3f85ed27a1` |
| Fish biscuit | `matte` | the notebook's steps from `model.refined.glb`: material, then finish | `b8c50756918b06f0` → `35e141397014071a` |
| Feast tin | `metal` | the notebook's steps from `model.refined.glb`: material, then finish | `a1f2b6df064dd9ea` → `85ab03e48ef866b2` |

- For the two items the step was run twice from the run's `model.refined.glb`: once with `as-generated`, which gave a GLB with **the same SHA-256 as the published one** (`as_generated_glb_sha256` in the record), and once with the chosen material.
- For the two enemies, `model.refined.glb` of the runs was not kept, so the tool was applied to the finished GLB. For the rule-based wing bones it was checked (on another crow shape) that choosing the material before the bones and applying it afterwards give the same file, byte for byte. For the arms-and-legs bones (TokenRig) that has not been checked.
- Only the metallic-roughness picture inside the GLB changes; every other part of the file is identical (compared buffer view by buffer view).
- **The programs have changed since the Colab runs**: `tools/colab_runtime.py`, `tools/finish_item.py`, `build_notebook.py` and the three viewers in `reference/` now have the material step, and `tools/material.py` is new. So the SHA-256 of those files under `programs` in the four `run-record.json` no longer match the repository; the other files still do. A run from picture to finished file on Colab with the `MATERIAL` setting has not been made yet.
- The script is [`jobs/material_job.py`](jobs/material_job.py).
