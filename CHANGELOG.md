# Changes

## Notebook 03 for Colab T4

- Adds one-image item, walking-enemy and winged-enemy export with TripoSR, a 3D preview and GLB/JSON downloads.
- Records four Tesla T4 runs, including the walking enemy’s remaining deformation warnings.

## 0.1.1 — 2026-12-06

- **`MATERIAL`** (both notebooks): `matte` (default), `glossy`, `metal`, `as-generated`. Pixal3D's guess of how metallic and shiny the surface is often comes out wrong for a drawing (the sample cucumber soldier and crow were metal all over, and looked black in a game). The chosen material rewrites those two values; shape, colours, bones and motions are untouched. `as-generated` gives the same files as 0.1.0.
- `tools/material.py`: the same step for a finished GLB, without a GPU (`--material`, `--measure`).
- `set_material(ROOT, REFINED, JOB, ...)`: change the material part-way through a notebook without making the shape again.
- The JSON of items and enemies has a `material` entry (what was chosen, what Pixal3D guessed, what was written, `needs_reflections`).
- Viewers: a "show material" button (light and a sky to reflect). The default view is still colours only.
- The four samples have the material step run on them (records in `docs/runs/*/material/`).

## 0.1.0 — 2026-12-05

First release.

---

# 変更点

## ノートブック03のColab T4版

- TripoSRを使うノートブックを追加しました。絵1枚からアイテム、歩く敵、翼のある敵を生成し、3Dプレビューの後でGLBとJSONを保存できます。
- Tesla T4での4件の実行記録を追加しました。歩く敵の変形検査に残った警告も記載しています。

## 0.1.1 — 2026-12-06

- **`MATERIAL`**（両方のノートブック）: `matte`（既定）、`glossy`、`metal`、`as-generated`。Pixal3D が当て推量で書く「金属らしさ」と「つや」は、絵に対してはよく外れます（同梱のきゅうり兵とカラスは全身金属で、ゲームの中では黒く見えました）。選んだ材質でこの 2 つを書き直します。形・色・骨・動きは変えません。`as-generated` は 0.1.0 と同じファイルになります。
- `tools/material.py`: できあがった GLB に同じ手順をかける道具（GPU 不要。`--material`、`--measure`）。
- `set_material(ROOT, REFINED, JOB, ...)`: ノートブックの途中で、形を作り直さずに材質を変える。
- アイテムと敵キャラの JSON に `material`（選んだ材質、Pixal3D の判断、書き出した値、`needs_reflections`）。
- 表示画面に「材質を見る」（明かりと空の映り込み）。ふだんの表示は、これまでどおり色だけ。
- 同梱の例 4 つに材質の手順をかけた（記録は `docs/runs/*/material/`）。

## 0.1.0 — 2026-12-05

最初の公開。
