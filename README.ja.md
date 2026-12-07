<p align="center"><img src="docs/title.jpg" alt="Image2Item — 絵を 1 枚描くと、ゲームのアイテムや、歩く・跳ねる・飛ぶ敵キャラになる" width="100%"></p>

<h1 align="center">Image2Item</h1>

<p align="center">
  <b>絵を 1 枚描く。それが、ゲームに置けるアイテムと、歩く・跳ねる・飛ぶ敵キャラになります。</b><br>
  Google Colab のノートブックが、1 枚の絵を、大きさと向きのそろった 3D モデルにします。<br>
  敵キャラには骨と動きまで入ります。手でのモデリングも、骨入れも、アニメーション付けも要りません。
</p>

<p align="center"><a href="README.md">English</a> | <b>日本語</b></p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2ea44f"></a>
  <img alt="Google Colab T4 and L4" src="https://img.shields.io/badge/Google%20Colab-T4%20%2F%20L4-f9ab00?logo=googlecolab&logoColor=white">
  <img alt="No modelling or rigging by hand" src="https://img.shields.io/badge/modelling%20by%20hand-none-blue">
  <img alt="Viewer: three.js r180" src="https://img.shields.io/badge/three.js-r180-black">
  <img alt="Sample pictures drawn by Claude Fable 5.2" src="https://img.shields.io/badge/sample%20pictures-Claude%20Fable%205.2-d97757">
  <a href="docs/runs/README.ja.md"><img alt="Run records included" src="https://img.shields.io/badge/run%20records-SHA--256-8a2be2"></a>
</p>

<p align="center">
  <a href="https://colab.research.google.com/github/ntakafumi/ImageToItem/blob/main/01_Image_to_Item.ipynb"><img alt="Open notebook 01 in Colab" src="https://colab.research.google.com/assets/colab-badge.svg"></a> <sub>01 絵からアイテム</sub>
  &nbsp;&nbsp;
  <a href="https://colab.research.google.com/github/ntakafumi/ImageToItem/blob/main/02_Image_to_Enemy.ipynb"><img alt="Open notebook 02 in Colab" src="https://colab.research.google.com/assets/colab-badge.svg"></a> <sub>02 絵から敵キャラ</sub>
</p>

<p align="center"><img src="docs/media/playground.webp" width="100%" alt="地面の上で、きゅうり兵が歩き、赤いスカーフのカラスが羽ばたいて跳ね、もう 1 羽が上を飛び、おさかなビスケットとごちそう缶が浮いて回っている"></p>

<p align="center"><sub>ここで動いている物は全部、タイトル画像の 4 枚の絵から出てきました。形・色・骨・動きは、このリポジトリのプログラムが Google Colab で作ったそのままです（全工程のログと各ファイルの SHA-256 は<a href="docs/runs/README.ja.md">実行の記録</a>に）。絵は、作者の指示で Claude Fable 5.2（Anthropic の AI）が SVG のコードとして描きました。動画: <a href="docs/media/playground.mp4">playground.mp4</a></sub></p>

## 無料ColabのT4で試す

[![ノートブック03（T4版）をColabで開く](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ntakafumi/ImageToItem/blob/main/03_ImageToItem_Colab_T4.ipynb)

ノートブック03はTripoSRで絵1枚からテクスチャ付きの3D形状を作ります。
アイテム、TokenRigで骨を入れた歩く敵、翼のある敵を、1本のノートブックで生成できます。
Colabで **ランタイム → ランタイムのタイプを変更 → T4 GPU** を選び、上からセルを実行します。
同梱画像は `MODE=auto` で試せます。
手元の画像を使う場合は `SAMPLE=upload` と出力モードを選びます。
無料枠のT4は、利用状況と空き容量に応じて割り当てられます。

| 同梱画像 | 出力モード | T4で確認した結果 |
| --- | --- | --- |
| おさかなビスケット | `item` | テクスチャ付きGLBとアイテム用JSON |
| ごちそう缶 | `item` | テクスチャ付きGLBとアイテム用JSON |
| カラス | `winged_enemy` | 骨と4種類の動きが入ったGLBと敵用JSON |
| きゅうり兵 | `walking_enemy` | 歩行を含む6種類の動きが入ったGLBと敵用JSON。方向検査には合格し、メッシュ変形の警告が残りました。 |

ダウンロードの前に、**3Dプレビュー**で形や動きを確認できます。
ZIPのGLBと設定JSONは、HakoniwaGameのステージに組み込む素材です。
HakoniwaCityで敵のモデルを操作キャラとして試す場合は、GLB単体を保存し、`Character GLB` に渡します。

時間、SHA-256、検査結果は[T4検証記録](docs/runs/t4/README.md)に掲載しています。
CPUでの画像生成と高精細設定 `detail` の完走は未確認です。
以下のギャラリーは、L4版のPixal3Dを用いた出力です。

## ZeroGPUでの試作

非公開のHugging Face Spaceで魚ビスケットときゅうり兵の画像を受け付け、頂点色付きGLBを生成しました。2つともダウンロードし、Chromeで3D表示を確認しました。
ZeroGPUで確認した範囲は静止モデルです。骨入れと歩行モーション付きの敵は、上のColab T4版で作れます。ZeroGPUでの歩行とitch.io連携は検証中です。

[Image2Itemの使い方と実装を解説したZenn記事](https://zenn.dev/nakanishitf/articles/0932f25821d498)

## 絵を 1 枚入れると、ゲームの部品が出てくる

絵から 3D の形を作る道具は、たくさんあります。Image2Item は、**ゲームにそのまま置ける**所まで進めます。

- **アイテムは、置くだけ。** 指定した高さ（メートル）で、正面が +Z、底が y = 0、真ん中が原点。何をする物か（ライフ +1、スコア、時間）を書いた JSON が付きます。
- **敵キャラは、もう動いている。** 骨が入り、動きが 6 本付きます（待つ・歩く・跳ねる・羽ばたく・羽ばたいて跳ねる・飛ぶ。翼のキャラクターは翼だけが動く 4 本）。それぞれ「どの速さで進むか」「どれだけ体が上がるか」が JSON に書いてあるので、ゲームの側で当て推量をしなくて済みます。
- **翼は羽ばたく。** 翼を広げたキャラクターを描くと、翼に骨が入り、跳ねながら、飛びながら羽ばたきます。
- **鉛筆の絵から始められる。** 紙に描いた絵を、3D にしやすいイラストへ AI に描き直してもらうための[プロンプト](docs/REDRAW_PROMPTS.ja.md)を同梱しています。
- **うまくいかない絵は、先に知らせる。** どの絵にも点検が走ります（腕が体にくっついている、脚の間にすき間がない、板のような形になる、など）。
- **使う前に、見て確かめる。** どちらのノートブックも、最後に「作った物をマウスで地面に置いて、動いている所を見る」画面が出ます。
- **隠していません。** 作る途中で起きた問題、残っている粗、まだ確かめていないことを、[下](#作っている途中で出た問題と直した所)に書いてあります。

<table>
  <tr>
    <td width="50%"><img src="docs/media/loop-cucumber-walk.webp" alt="きゅうり兵が歩く（骨は TokenRig、動きはゲームの歩く敵から）"><br><sub>きゅうり兵が歩く（骨は TokenRig、動きはゲームの歩く敵から）</sub></td>
    <td width="50%"><img src="docs/media/loop-crow-hop.webp" alt="カラスが羽ばたいて跳ねる（翼の骨は決まりで入れたもの）"><br><sub>カラスが羽ばたいて跳ねる（翼の骨は決まりで入れたもの）</sub></td>
  </tr>
  <tr>
    <td><img src="docs/media/loop-crow-fly.webp" alt="同じカラスが飛ぶ"><br><sub>同じカラスが飛ぶ</sub></td>
    <td><img src="docs/media/loop-items.webp" alt="アイテムは浮いて回る: おさかなビスケット（ライフ +1）とごちそう缶（ライフ +3）"><br><sub>アイテムは浮いて回る: おさかなビスケット（ライフ +1）とごちそう缶（ライフ +3）</sub></td>
  </tr>
</table>

撮影のためにカメラが追いかけています。動きは GLB に入っている物を、ゲームと同じやり方で再生しています。

## 絵 1 枚ごとに

左の絵を 1 枚入れて、出てきた物が右です（正面、後ろ、動いている所）。

<p><img src="docs/media/pair-cucumber.jpg" width="100%" alt="きゅうり兵 — 正面、後ろ、歩く、跳ねる"><br><sub>きゅうり兵 — 正面、後ろ、歩く、跳ねる</sub></p>

<p><img src="docs/media/pair-crow.jpg" width="100%" alt="カラス — 正面、後ろ、羽ばたく、飛ぶ"><br><sub>カラス — 正面、後ろ、羽ばたく、飛ぶ</sub></p>

<p><img src="docs/media/pair-fish-biscuit.jpg" width="100%" alt="おさかなビスケット — 斜め、正面、横、後ろ"><br><sub>おさかなビスケット — 斜め、正面、横、後ろ</sub></p>

<p><img src="docs/media/pair-feast-tin.jpg" width="100%" alt="ごちそう缶 — 斜め、正面、横、後ろ"><br><sub>ごちそう缶 — 斜め、正面、横、後ろ</sub></p>


絵に見えていない側は当て推量です（裏は、表の色をぼかした色になります）。[残っている粗](#まだできないこと残っている粗)をご覧ください。

## L4のPixal3D版を試す

1. このリポジトリを **Code → Download ZIP** で取って展開します。できたフォルダー（`ImageToItem-main`）の**名前を `Image2Item` に変えて**、フォルダーごと Google Drive に置きます。既定の場所は `マイドライブ/Colab Notebooks/GameCreation/Image2Item` です（別の名前・別の場所にした時は、ノートブックの `PROJECT_DIR` をその場所に書き換えます）。
2. Drive の中の `01_Image_to_Item.ipynb` を Colab で開きます。
3. 「ランタイム → ランタイムのタイプを変更」で **L4 GPU** を選びます（A100 も受け付けます。GPU なしや T4 では、最初のセルが知らせて止まります）。
4. 上のセルから順に実行します。`PROJECT_DIR` は 1 で置いた場所、`PICTURE_PATH` は `examples/item-fish-biscuit.png` にします。
5. 回して見られる画面が出ます。GLB と JSON は Drive の `outputs/items/` に保存されます。
6. 最後のセルで、保存した物を**地面の上にマウスで置いて**、動いている所を確かめられます。

敵キャラは `02_Image_to_Enemy.ipynb` で、`PICTURE_PATH` を `examples/enemy-cucumber.png`（歩く敵。`BODY = arms and legs`）か `examples/enemy-crow.png`（翼のある敵。`BODY = wings`）にします。

**かかる時間と必要な物。** Colab の L4 GPU を想定しています。セッションの最初に、形を作るエンジンの組み立てに約 12 分。そのあとは、アイテム 1 つが 4〜7 分、翼の敵が約 5 分、腕と脚の敵が 約 19 分 でした（下の「実際に動かした結果」）。

## 自分の絵で作る

絵の描き方で、できあがりの大半が決まります。くわしくは **[絵の描き方](docs/DRAWING_GUIDE.ja.md)** に、良い例と直し方をまとめました。要点だけ:

**紙に手で描いた絵から始められます。** 線を濃く描いて写真に撮り、画像を作れる AI（ChatGPT、Gemini など）に、色と陰影の付いた「3D にしやすいイラスト」へ描き直してもらいます。そのまま貼って使える文を **[描き直しのプロンプト](docs/REDRAW_PROMPTS.ja.md)** に用意しました（手描き用、平たいイラスト用、うまくいかない時に足す一言）。**この文は完璧ではありません**: AI が絵を自分の好みに変えてしまうことがあり、2〜3 回のやり取りが要ることがあります。広くは試せていません。

**アイテム**
- 白い（または透明の）背景に、物を 1 つだけ。全体が絵の中に入るように。
- 影や地面は描かない。細い線や、薄い板だけの形は崩れやすい。

**敵キャラ**（条件があります）
- **正面を向いて立つ、二本足の全身。**
- **腕は体から離して、A の形**（斜め下に開く）か T の形。体にくっついた腕には骨が入りません。
- **脚の間にすき間。**
- 翼のあるキャラクターは、**翼を肩の高さから、横へ広げて**描きます。ノートブックで `BODY` を `wings` にすると、翼の付け根と中ほどに骨が入って羽ばたきます（数秒、GPU なし）。
- **丸みの陰影を付ける。** 輪郭と平塗りだけの絵は、前後が平らな形になります。
- 手足のない形（玉、箱など）には骨が入りません。アイテムとして作ってください。

ノートブックは、絵を選んだ時にこれらを確かめて、合っていない点を知らせます（止めはしません）。手元で先に確かめることもできます。

```bash
python3 tools/check_picture.py my-enemy.png --kind enemy
```

## 設定できること

ノートブックは、セルが縦に並んだものです。いくつかの欄に値を入れて、上から実行します。大事な欄は次のとおりです。

| 欄 | ノートブック | 何をするか |
|---|---|---|
| `PICTURE_PATH` | 両方 | 入れる絵。同梱の絵は `examples/…`。空のままにすると、手元のファイルを選ぶ画面が出ます。 |
| `SEED` | 両方 | 数字を変えると、同じ絵から違う形が出ます。形が気に入らない時に、いちばん早く試せること。 |
| `DETAIL` | 両方 | `light`（既定）は三角形と色の絵を減らした軽い形で 15〜40 MB。`full` は 55 MB 以上。 |
| `PAINT_BACK` | 両方 | 絵に描いていない裏と横を、表の体の色で塗ります。 |
| `MATERIAL` | 両方 | 何でできているか。`matte`（既定）、`glossy`、`metal`、`as-generated`。くわしくは下の「何でできているか」。 |
| `HEIGHT_M` | 両方 | ゲームの中での高さ（メートル）。 |
| `EFFECT`、`VALUE` | 01 | アイテムの効果（`life`、`score`、`time`、`none`）と、その大きさ。JSON に書かれます。 |
| `THICKEN` | 01 | 薄い形を前後に厚くします。`auto` は、板になった時だけ厚くします。 |
| `LEVEL` | 01 | 傾いた形を水平に戻します。上から見て描いた物は手前に傾いて出るので、`auto` がその傾きを見つけて戻します。 |
| `BODY` | 02 | `arms and legs` は A の形で立つ二本足のキャラクター、`wings` は翼を広げたキャラクター。 |
| `MOVES` | 02 | この敵の動き方（`walker` 歩く、`hopper` 跳ねる、`flapper` 羽ばたいて跳ねる、`flyer` 飛ぶ。複数も可）。JSON に書かれます。 |

## 何でできているか（`MATERIAL`）

形を作る Pixal3D は、色のほかに、面ごとの「金属らしさ」と「つや」も当て推量で書き出します。絵のキャラクターでは、これがよく外れます。同梱のきゅうり兵とカラスは**全身が金属**と判断されていました。金属は映り込みだけで色が出るので、明るい物が周りにないゲームの中では、ほぼ黒く見えます。

そこで、絵を描いた本人が材質を選びます。選んだ材質に合わせて「金属らしさ」と「つや」だけを書き直します。形・色・骨・動きは 1 バイトも変わりません。

| `MATERIAL` | 向いているもの | 書き直し方 |
|---|---|---|
| `matte`（既定） | ぬいぐるみ、布、食べ物、動物 | 金属を外す。つやは控えめに |
| `glossy` | プラスチック、飴、ゴム、ぬれた物 | 金属を外す。つやを強く |
| `metal` | 剣、缶、ロボット、コイン | Pixal3D が金属と見た所を金属に。ほとんど無ければ全体を金属に |
| `as-generated` | 以前と同じにしたい時 | 何も変えない |

![4 つの例を、左から「色だけの表示（これまでの表示）」「as-generated」「matte」「glossy」「metal」で並べたもの。as-generated のきゅうり兵とカラスは暗く、matte と glossy は明るい](docs/media/material.jpg)

<sub>同梱の表示画面の「材質を見る」で撮ったものです。いちばん左は、これまでどおりの「色だけ」の表示で、材質は見えません。</sub>

![ゲームの町に置いた時。左は MATERIAL が無かった時の出力（きゅうり兵とカラスが黒い）、右は matte（缶は metal）にした出力](docs/media/material-town.jpg)

<sub>HakoniwaGame の町に置いた時。左がこれまでの出力、右が `matte`（ごちそう缶は `metal`）にした出力です。</sub>

- **できあがった GLB の材質をあとから変える**（GPU は要りません）: `python3 tools/material.py --model name.glb --material glossy`。隣の `name.json` も書き直します。`--measure` を付けると、中の値を測るだけです。
- **ノートブックの途中で変える**: 形を作り直さずに `set_material(ROOT, REFINED, JOB, 'glossy')` を実行して、次の手順から続けます。
- **表示画面の「材質を見る」**: 3 つの表示画面は、ふだんは色だけを見せます（明かりはゲームが決めるため）。「材質を見る」を押すと、明かりと空の映り込みを付けて、選んだ材質で見られます。
- **`metal` を選んだ物をゲームに置く時**: 金属は映り込む物が要ります。JSON の `material.needs_reflections` が `true` の時は、その物に空を映してください（HakoniwaGame はそうします）。
- 結果には、Pixal3D の判断（金属の面の割合）と、書き出した値が出ます。`as-generated` で面の半分以上が金属の時は、黒く見えることを知らせます。

## 絵がゲームの部品になるまで

1. **絵を点検して、整える。** 背景を取り除き、正方形にそろえます。できあがりを悪くする点があれば、名前を挙げて知らせます。
2. **絵から形を作る。** [Pixal3D](https://huggingface.co/raven38/pixal3d-sv-q8_0-v1)（pixal3d.cpp で動かす）が、1 つの向きの絵から、色の付いた形を作ります。
3. **三角形を外向きにそろえる。** 軽い形は、三角形の約 3 分の 1 が裏返しで出てきます。26 方向から見て、向きをそろえます（`tools/mesh_tidy.py`）。体から離れて浮いた小さなかけらも取り除きます。
4. **絵を表に貼り戻す。** 絵の色を、絵に見えている側へ映します（`tools/pixal3d_refine`）。
5. **裏と横を塗る。** 表の体の色で塗り、どのカメラも届かない所は、表面のいちばん近い塗れた所の色で埋めます（`tools/paint_back.py`）。
   そのあと、**何でできているかを決めます**（`MATERIAL`）。Pixal3D が当て推量で書いた金属とつやを、マット・つや・金属のどれかに書き直します（`tools/material.py`）。
6. **アイテムを仕上げる。** 正面を +Z に向け、水平に戻し、板なら厚くし、指定の高さに合わせ、地面に立たせます（`tools/finish_item.py`）。そばに JSON を書きます。
7. **敵キャラに骨を入れる。** `BODY = arms and legs` なら TokenRig が骨格を入れます。`BODY = wings` なら、翼の付け根を形から見つけて、決まりで骨を入れます（`tools/wing_rig.py`）。
8. **動きを入れる。** 動きの参照から、手足の向きを 1 コマずつ移し、足・関節・地面からの浮きを直して、検査します（`tools/transfer10j.py` と、その後の工程）。
9. **見て確かめる。** 1 つを回して見る画面と、全部を地面に置いて見る画面。

## 出てくるファイル

**アイテム**: `name.glb` と `name.json`

```json
{ "schema": "hakoniwa-item-v0", "name": "fish-biscuit", "model": "fish-biscuit.glb",
  "effect": "life", "value": 1,
  "size": { "width": 0.52, "height": 0.6, "depth": 0.21 }, "radius": 0.26,
  "front": "+Z", "up": "+Y", "origin": "bottom centre", "units": "metres" }
```

GLB は、正面が +Z、底が y = 0、真ん中が原点、単位はメートルです。そのまま置けます。

アイテムと敵キャラのどちらの JSON にも、選んだ材質が入ります: `"material": { "chosen": "matte", "generated": { "metal_share": 1.0, … }, "result": { "metal_share": 0.0, … }, "needs_reflections": false }`。`generated` は Pixal3D の判断、`result` は書き出した値です。

**敵キャラ**: `name.glb` と `name.json`

```json
{ "schema": "hakoniwa-enemy-v0", "name": "crow", "model": "crow.glb",
  "height": 1.0, "scale": 0.4545,
  "clips": { "idle": { "clip": "Idle_preview", "seconds": 3.04, "speed": 0, "rise": 0 },
             "walk": { "clip": "Walk_preview", "seconds": 1.04, "speed": 0.36, "rise": 0.03 },
             "hop":  { "clip": "Hop_preview",  "seconds": 1.38, "speed": 0.45, "rise": 0.27 },
             "fly":  { "clip": "Fly_preview",  "seconds": 3.04, "speed": 0.73, "rise": 0.05 } },
  "moves": { "walker": { "stand": "idle", "move": "walk" }, "hopper": { "stand": "idle", "move": "hop" },
             "flapper": { "stand": "flap", "move": "hopflap" }, "flyer": { "stand": "flap", "move": "fly" } } }
```

- GLB を `scale` 倍すると、身長が `height` メートルになります。
- `speed` はその動きで進む速さ（m/秒）、`rise` は動きの中で体が上がる高さ（m）です。跳ねる高さは動きの中に入っています。
- 飛ぶ動きは体を原点に置いたままです。飛ぶ高さはゲームの側で決めます。

three.js での使い方:

```js
const gltf = await new GLTFLoader().loadAsync('crow.glb'), info = await (await fetch('crow.json')).json();
gltf.scene.scale.setScalar(info.scale);
const mixer = new THREE.AnimationMixer(gltf.scene);
const clip = name => THREE.AnimationClip.findByName(gltf.animations, info.clips[name].clip);
mixer.clipAction(clip(info.moves.flyer.move)).play();      // 毎フレーム mixer.update(dt)
```

## 動きはどこから来たか

動きは、作者のゲーム **TakaBounce Campus 3D**（未公開）の敵キャラ「シータケム」のものです。歩くシータケム、跳ねるシータケム、羽のある「羽シータケム」の動きから、**手足の向きと体のひねりだけ**を取り出して `motions/creature-motion.json` にしました。形・色・骨の長さは入っていません。

羽シータケムは背中の小さな羽を前後に振ります。Image2Item では、その振りの**速さと大きさをそのまま**使い、向きを**腕（＝翼）の上下**に置きかえています。

## 実際に動かした結果

同梱の絵 4 枚を、Google Colab の L4 GPU で、絵から最後まで通した結果です（2026 年 12 月 4 日）。**どれもプログラムが出したそのままで、人や AI が手で直したファイルはありません。** 入れた絵・出てきた GLB・使ったプログラムの SHA-256 と全工程のログを [docs/runs/](docs/runs/README.ja.md) に置いてあります。

| 例 | 入れた絵 | 出てきた物 | 大きさ | かかった時間（エンジンの組み立て後） |
|---|---|---|---|---|
| きゅうり兵（歩く敵） | `examples/enemy-cucumber.png`、`BODY = arms and legs`、`SEED = 42` | 骨 + 待つ・歩く・跳ねる・羽ばたく・羽ばたいて跳ねる・飛ぶ | 39 MB、132,518 面 | 約 19 分（形 6 分、骨入れの部品の準備 4 分、骨 3 分、動き 7 分） |
| カラス（跳ねる・飛ぶ敵） | `examples/enemy-crow.png`、`BODY = wings` | 翼の骨 + 待つ・羽ばたく・羽ばたいて跳ねる・飛ぶ | 22 MB、125,044 面 | 4 分 45 秒 |
| おさかなビスケット（ライフ +1） | `examples/item-fish-biscuit.png` | 高さ 0.5 m の GLB と JSON | 15 MB、79,674 面 | 3 分 34 秒 |
| ごちそう缶（ライフ +3） | `examples/item-feast-tin.png` | 高さ 0.6 m の GLB と JSON | 30 MB、224,710 面 | 7 分 19 秒 |

**材質**（2026 年 12 月 6 日に追加）: 上の 4 つは `MATERIAL` が無かった時の出力で、きゅうり兵とカラスは全身が金属になっていました。形は作り直さず、同じ出力に材質の手順だけをかけ直したものを、今の見本にしています（きゅうり兵・カラス・おさかなビスケットは `matte`、ごちそう缶は `metal`）。この手順は GPU を使わないので、Colab ではなく CPU で動かしました。記録は [docs/runs/](docs/runs/README.ja.md) の各例の `material/` にあります。アイテム 2 つは、`as-generated` で通すと元の GLB と 1 ビットも違わない物が出ることも確かめました。

これとは別に、**セッションの最初に 1 回、形を作るエンジン（Pixal3D）の組み立てに約 12 分**かかります（2 回測って 2 回とも 12 分）。重み（約 8 GB）の取得もこの時です。

![カラス: 上の段は羽ばたきの 4 コマ、下の段は横・後ろ・骨・飛ぶ](docs/media/crow-clips.jpg)

![きゅうり兵: 上から、待つ・歩く・跳ねる（各 4 コマ）、いちばん下は横・後ろ・骨](docs/media/cucumber-clips.jpg)

![上: おさかなビスケット、下: ごちそう缶（それぞれ正面・斜め・横・後ろ）](docs/media/items-views.jpg)

### 作っている途中で出た問題と、直した所

隠さずに書きます。同じことが自分の絵でも起こります。

1. **真横から描いた魚は、厚さ 6 cm の板になった。** → 厚みが見える向きで描き直した。仕上げで、板になった時は知らせ、薄い物は厚くする（`THICKEN`）。
2. **平塗りの絵は、体が平たくなった**（最初のカラス、きゅうり兵）。→ 丸みの陰影を付けて描き直した。
3. **上から見下ろして描いた缶は、後ろ半分が平らに切れ、27 度手前に傾いた。** → 見下ろしを浅くして描き直すと、後ろまで丸い缶になった。残る傾き（13 度）は、仕上げが水平に戻す（`LEVEL`）。
4. **絵に無い裏側が黒っぽくなった。** → 裏側と横を、表の体の色で塗る（`PAINT_BACK`）。
5. **ファイルが重かった**（アイテム 55 MB、敵 106 MB）。→ 軽い形（`DETAIL = light`）を既定にした。15〜40 MB になり、骨入れも 26 分から約 3 分に縮んだ。
6. **軽い形は、三角形の約 3 分の 1 が裏返しで出てくる**（片面だけ描く表示では穴があき、斑点に見える）。→ 26 方向から見て、見えている三角形を外向きにそろえる処理を足した（`tools/mesh_tidy.py`）。
7. **色の絵に、どのカメラからも見えない所の色が残り、斑点になった。** → 見えない所は、表面のいちばん近い塗れた所の色で埋める。
8. **きゅうり兵は、`SEED = 42` だと顔の部分が板のように少し前へ出た**（正面からは分からないが、斜めから見ると段がある。上の表と動画のきゅうり兵はこの形）。→ `SEED = 7` で作り直すと、板は出ず、丸い体になった。ところが、**その丸い形は、骨を入れたあとの「方向の検査」に不合格で止まった**（手足の向きが参照と合わない。骨の位置が合わなかったと見ている）。記録は `docs/runs/cucumber-seed7-stopped/`。つまり、形の良さと骨の入りやすさは別で、`SEED` を変えるとどちらも変わる。いまの同梱の例は、骨が正しく入った `SEED = 42` のほうにしている。
9. **`SEED = 7` では、背中の後ろに小さなかけらが浮いた。** → 体から離れて浮いた小さなかけらを取り除く処理を足した（Colab の通しで、1 つ取り除かれたことを確かめた）。
10. **鳥のような体つきには、腕と脚用の骨入れ（TokenRig）が合わなかった**（翼に骨が入らず、途中で止まった）。→ 翼の付け根を形から見つけて骨を入れる方法を足した（`BODY = wings`）。

11. **きゅうり兵とカラスが、ゲームの町に置くと黒かった。** GLB を調べると、Pixal3D が全身を金属と判断していた（金属の面 100%）。Image2Item の表示画面は色だけを見せるので、ここでは気づけなかった。→ 材質を選ぶ設定を足し（`MATERIAL`、既定は `matte`）、表示画面に「材質を見る」を足した。

## まだできないこと・残っている粗

- 四本足、羽が背中にあるキャラクター、手足のない形には、骨を入れられません。
- 翼のあるキャラクター（`BODY = wings`）は、翼だけが動きます。脚と首は動きません。羽の 1 枚 1 枚も動きません。
- きゅうり兵は、形の検査が「注意あり」です（関節のまわりにゆがみが残る）。方向の検査（手足の向きが参照と合っているか）は合格です。
- **絵に見えていない側は、当て推量です。** 裏側は表の色をぼかした色になり、表のもよう（缶のハート、カラスのスカーフ）がぼんやり写ります。横から見ると、絵の輪郭線が伸びた筋が残ることがあります。
- 15〜40 MB は、ゲームに何十個も置くにはまだ重いです。
- やられた時の動き（つぶれる、羽が取れる）は入っていません。

## 確かめたこと・確かめていないこと

- **Colab（L4）で、絵から最後まで通した**: 4 つの例すべて。記録は [docs/runs/](docs/runs/README.ja.md)。ただし、コマンドからノートブックと同じ関数を同じ順に呼んだものです。**ノートブックをブラウザーで開いて上から順に実行する形（Drive の接続、ファイルを選ぶ画面、ページの中の表示）では、まだ通していません。**
- **手元で確かめた**: 絵の点検、3 つの表示画面（アイテム、敵キャラ、置いて動かして見る）、動画の撮影。
- **材質（`MATERIAL`）について確かめた**: 4 つの例 × 4 つの材質で、変わるのが金属とつやの絵 1 枚だけで、ほかは 1 バイトも変わらないこと。アイテムの手順（材質 → 仕上げ）を、公開した記録と同じ形から実際のプログラムで通したこと（`as-generated` は公開した GLB と同じ SHA-256）。翼の骨の手順で、材質を骨の前に選んでも、できあがった GLB にあとからかけても、同じファイルになること。表示画面と HakoniwaGame の町での見え方。
- **材質について確かめていない**: `MATERIAL` を入れたノートブックを Colab で絵から最後まで通すこと。腕と脚の骨入れ（TokenRig）を通した時に、材質を先に選ぶのとあとからかけるのが同じになるか（きゅうり兵は、あとからかけた物です）。
- **確かめていない**: 同梱の 4 枚以外の絵。紙に描いた絵から AI で描き直す流れ（[プロンプト](docs/REDRAW_PROMPTS.ja.md) は用意しましたが、広くは試していません）。Colab の L4 以外の GPU。

## 必要な計算機

- **Google Colab の L4 GPU（24 GB）で確かめています。** プログラムは、**L4 と A100 以外の GPU では止まります**（T4 を割り当てて試したところ、形を作る所で止まりました）。これは、確かめていない GPU で黙って変な結果を出さないための決まりです。
- **骨入れ（腕と脚）は、GPU メモリが 20 GB 未満だと止まります。** Image2Playable から受け継いだ決まりです。下のとおり、測った使用量はずっと少なかったのですが、決まりを外して確かめてはいません。
- **GPU メモリ**: L4 で動かしている間、5 秒おきに使用量を見た範囲では、最大で 5.4 GB でした（4 つの例を続けて作った 50 分間。その前の 2 回は 3.4〜3.6 GB）。この数字からは 8 GB の GPU でも足りそうに見えますが、**8 GB の GPU で実際に動かしてはいません**。5 秒おきの値なので、一瞬の山は見落としている可能性があります。
- **ほかの GPU で試す時**は、環境変数 `IMAGE2ITEM_ANY_GPU=1` を付けると、GPU の名前の確認を飛ばして先へ進みます（ノートブックなら、最初のセルに `import os; os.environ['IMAGE2ITEM_ANY_GPU'] = '1'`）。**動くかどうかは確かめていません。** 20 GB の決まりはこれでは外れません（`reference/setup_l4.py` の中にあります）。
- **手元の GPU マシンで動かす場合**: ノートブックは Colab を前提に書いてあります（`/content` に作業フォルダーを作る、`apt-get` で部品を入れる、Drive を読む）。Linux と NVIDIA の GPU（CUDA 12 系の開発用の部品が入るもの）があれば、`tools/` の関数を同じ順に呼ぶことで動くはずですが、**手元のマシンではまだ一度も動かしていません**。ディスクは、重みとエンジンで 15 GB ほど見てください。CPU は多いほどエンジンの組み立てが速くなります（Colab の 12 コアで 12 分）。

## なかま

Image2Item が作るのは、主人公が出会う物です。残りは、組になる 2 つのプロジェクトが作ります。

| プロジェクト | 作る物 |
|---|---|
| **[Image2Playable](https://github.com/ntakafumi/ImageToPlayable)** | 主人公。キャラクターの絵 1 枚が、待つ・歩く・走る・跳ぶ、骨入りの 3D モデルになります。Image2Item は、この道具の上に作ってあります。 |
| **[HakoniwaCity](https://github.com/ntakafumi/hakoniwa-city)** | 世界。地図の上のどこでも、ブラウザーで走り回れる 3D の町になります。 |
| **Image2Item**（これ） | 拾うアイテムと、出会う敵キャラ。 |

役に立ったら、スターを付けていただけると、ほかの人が見つけやすくなります。

## 入っている物

| 場所 | 中身 |
|---|---|
| `01_Image_to_Item.ipynb`、`02_Image_to_Enemy.ipynb` | 2 冊のノートブック（`build_notebook.py` が書き出します） |
| `tools/` | 各工程（絵の点検、形、向きそろえ、塗り、仕上げ、骨、動き、検査）、材質（`material.py`） |
| `reference/` | 見る画面と「置いて動かして見る」画面（three.js）、骨入れの準備 |
| `motions/` | 動きの参照（手足の向きだけ）と、その出どころ |
| `examples/` | 同梱の絵 4 枚、元の SVG、`SHA256SUMS` |
| `docs/DRAWING_GUIDE.ja.md`、`docs/REDRAW_PROMPTS.ja.md` | 絵の描き方と、描き直してもらうためのプロンプト |
| `docs/runs/` | 同梱の例を作った時の記録（ログ、報告、SHA-256） |
| `docs/media/` | このページの画像と動画 |
| `LICENSE`、`LICENSING.md`、`MOTIONS_LICENSE.md`、`THIRD_PARTY_NOTICES.md`、`LICENSES/` | ライセンス |

ノートブックが出す文は、日本語と英語です。Image2Playable から受け継いだ部分には、日本語だけの文もあります。

## ライセンスとクレジット

- コードと文書: MIT。ただし `tools/animate10.py`（Blender の機能を使う）は GPL-3.0-or-later。
- 動きの参照 `motions/creature-motion.json`: CC BY 4.0（[MOTIONS_LICENSE.md](MOTIONS_LICENSE.md)）。作った GLB には、この動きから作った動きが入ります。表示（"Shiitakemu game-motion reference by Takafumi Nakanishi"）を残してください。
- 同梱の絵 4 枚（`examples/`）: CC BY 4.0。表示は "Image2Item sample pictures by Takafumi Nakanishi"。**この 4 枚は、作者の指示で Claude Fable 5.2（Anthropic の AI）が書いた SVG のコードを、プログラムで PNG にした絵です**（写真でも画像生成 AI の出力でもありません。元の SVG は `examples/source/`）。AI が作った絵に著作権がどこまで及ぶかは国によって扱いが違うため、CC BY 4.0 は「著作権が及ぶ範囲で」の許諾です。
- たかにゃん、Taka、シータケムの絵・モデル・名前は、このライセンスの対象外です。
- 実行時に取ってくるソフトと重みには、それぞれの条件があります。[LICENSING.md](LICENSING.md) と [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を見てください。Image2Playable のノートブック 01 が使う、非商用に限られた部品（nvdiffrast など）は、Image2Item では入れません。
- 入れる絵は、使ってよい絵だけにしてください。他人のキャラクターを描いた絵から作った物を使う権利は、このライセンスからは生まれません。
- **このページの画像と動画**（`docs/title.jpg`、`docs/media/`）は、同梱の絵からこのプログラムで作ったもので、絵と同じ CC BY 4.0 です。
- **使っている物**: 形は [Pixal3D](https://huggingface.co/raven38/pixal3d-sv-q8_0-v1)、骨は TokenRig（どちらもノートブックの実行時に取ってきます）、見る画面は three.js。それぞれの条件は [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) にあります。

研究や授業で使う時は、[`CITATION.cff`](CITATION.cff) で引用してください。
