![Image2Item — 絵を 1 枚描くと、ゲームのアイテムや、歩く・跳ねる・飛ぶ敵キャラになる](docs/title.jpg)

# Image2Item

**絵を 1 枚描く。それが、ゲームに置けるアイテムと、歩く・跳ねる・飛ぶ敵キャラになります。**

[English](README.md)

![きゅうり兵が歩き、カラスが羽ばたいて跳ねる・飛ぶ。おさかなビスケットとごちそう缶が浮いて回る](docs/media/playground.webp)

上の絵 4 枚（左）を入れて、Google Colab で出てきた 3D モデル（右と、動いている画面）です。動画は [docs/media/playground.mp4](docs/media/playground.mp4)。絵は、作者の指示で Claude Fable 5.2（Anthropic の AI）が SVG のコードとして描きました。3D の形・色・骨・動きは、このリポジトリのプログラムが作ったそのままです（[実行の記録](docs/runs/README.ja.md)）。

Image2Item は、Google Colab で動く 2 冊のノートブックです。

| ノートブック | 入れる物 | 出てくる物 |
|---|---|---|
| **01 絵からアイテム** | 物を 1 つ描いた絵 | 大きさと向きのそろった GLB と、効果（ライフ +1 など）を書いた JSON |
| **02 絵から敵キャラ** | A の形で立つ二本足のキャラクターの絵、または翼を広げたキャラクターの絵 | 骨と動き（待つ・歩く・跳ねる・羽ばたく・羽ばたいて跳ねる・飛ぶ。翼のキャラクターは羽ばたきの 4 本）の入った GLB と JSON |

リポジトリは **[github.com/ntakafumi/ImageToItem](https://github.com/ntakafumi/ImageToItem)** です（リポジトリ名は ImageToItem、呼び名は Image2Item）。

主人公を作る [Image2Playable](https://github.com/ntakafumi/ImageToPlayable)、町を作る [HakoniwaCity](https://github.com/ntakafumi/hakoniwa-city) と組にして使う想定です。

## まず同梱の絵で試す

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

## 出てくるファイル

**アイテム**: `name.glb` と `name.json`

```json
{ "schema": "hakoniwa-item-v0", "name": "fish-biscuit", "model": "fish-biscuit.glb",
  "effect": "life", "value": 1,
  "size": { "width": 0.52, "height": 0.6, "depth": 0.21 }, "radius": 0.26,
  "front": "+Z", "up": "+Y", "origin": "bottom centre", "units": "metres" }
```

GLB は、正面が +Z、底が y = 0、真ん中が原点、単位はメートルです。そのまま置けます。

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

![同梱の絵 4 枚: きゅうり兵、赤いスカーフのカラス、おさかなビスケット、ごちそう缶（Claude Fable 5.2 が SVG のコードとして描いた絵）](docs/examples.jpg)

同梱の絵 4 枚を、Google Colab の L4 GPU で、絵から最後まで通した結果です（2026 年 12 月 4 日）。**どれもプログラムが出したそのままで、人や AI が手で直したファイルはありません。** 入れた絵・出てきた GLB・使ったプログラムの SHA-256 と全工程のログを [docs/runs/](docs/runs/README.ja.md) に置いてあります。

| 例 | 入れた絵 | 出てきた物 | 大きさ | かかった時間（エンジンの組み立て後） |
|---|---|---|---|---|
| きゅうり兵（歩く敵） | `examples/enemy-cucumber.png`、`BODY = arms and legs`、`SEED = 42` | 骨 + 待つ・歩く・跳ねる・羽ばたく・羽ばたいて跳ねる・飛ぶ | 39 MB、132,518 面 | 約 19 分（形 6 分、骨入れの部品の準備 4 分、骨 3 分、動き 7 分） |
| カラス（跳ねる・飛ぶ敵） | `examples/enemy-crow.png`、`BODY = wings` | 翼の骨 + 待つ・羽ばたく・羽ばたいて跳ねる・飛ぶ | 22 MB、125,044 面 | 4 分 45 秒 |
| おさかなビスケット（ライフ +1） | `examples/item-fish-biscuit.png` | 高さ 0.5 m の GLB と JSON | 15 MB、79,674 面 | 3 分 34 秒 |
| ごちそう缶（ライフ +3） | `examples/item-feast-tin.png` | 高さ 0.6 m の GLB と JSON | 30 MB、224,710 面 | 7 分 19 秒 |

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
- **確かめていない**: 同梱の 4 枚以外の絵。紙に描いた絵から AI で描き直す流れ（[プロンプト](docs/REDRAW_PROMPTS.ja.md) は用意しましたが、広くは試していません）。Colab の L4 以外の GPU。

## 必要な計算機

- **Google Colab の L4 GPU（24 GB）で確かめています。** プログラムは、**L4 と A100 以外の GPU では止まります**（T4 を割り当てて試したところ、形を作る所で止まりました）。これは、確かめていない GPU で黙って変な結果を出さないための決まりです。
- **骨入れ（腕と脚）は、GPU メモリが 20 GB 未満だと止まります。** Image2Playable から受け継いだ決まりです。下のとおり、測った使用量はずっと少なかったのですが、決まりを外して確かめてはいません。
- **GPU メモリ**: L4 で動かしている間、5 秒おきに使用量を見た範囲では、最大で 5.4 GB でした（4 つの例を続けて作った 50 分間。その前の 2 回は 3.4〜3.6 GB）。この数字からは 8 GB の GPU でも足りそうに見えますが、**8 GB の GPU で実際に動かしてはいません**。5 秒おきの値なので、一瞬の山は見落としている可能性があります。
- **ほかの GPU で試す時**は、環境変数 `IMAGE2ITEM_ANY_GPU=1` を付けると、GPU の名前の確認を飛ばして先へ進みます（ノートブックなら、最初のセルに `import os; os.environ['IMAGE2ITEM_ANY_GPU'] = '1'`）。**動くかどうかは確かめていません。** 20 GB の決まりはこれでは外れません（`reference/setup_l4.py` の中にあります）。
- **手元の GPU マシンで動かす場合**: ノートブックは Colab を前提に書いてあります（`/content` に作業フォルダーを作る、`apt-get` で部品を入れる、Drive を読む）。Linux と NVIDIA の GPU（CUDA 12 系の開発用の部品が入るもの）があれば、`tools/` の関数を同じ順に呼ぶことで動くはずですが、**手元のマシンではまだ一度も動かしていません**。ディスクは、重みとエンジンで 15 GB ほど見てください。CPU は多いほどエンジンの組み立てが速くなります（Colab の 12 コアで 12 分）。

## ライセンス

- コードと文書: MIT。ただし `tools/animate10.py`（Blender の機能を使う）は GPL-3.0-or-later。
- 動きの参照 `motions/creature-motion.json`: CC BY 4.0（[MOTIONS_LICENSE.md](MOTIONS_LICENSE.md)）。作った GLB には、この動きから作った動きが入ります。表示（"Shiitakemu game-motion reference by Takafumi Nakanishi"）を残してください。
- 同梱の絵 4 枚（`examples/`）: CC BY 4.0。表示は "Image2Item sample pictures by Takafumi Nakanishi"。**この 4 枚は、作者の指示で Claude Fable 5.2（Anthropic の AI）が書いた SVG のコードを、プログラムで PNG にした絵です**（写真でも画像生成 AI の出力でもありません。元の SVG は `examples/source/`）。AI が作った絵に著作権がどこまで及ぶかは国によって扱いが違うため、CC BY 4.0 は「著作権が及ぶ範囲で」の許諾です。
- たかにゃん、Taka、シータケムの絵・モデル・名前は、このライセンスの対象外です。
- 実行時に取ってくるソフトと重みには、それぞれの条件があります。[LICENSING.md](LICENSING.md) と [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を見てください。Image2Playable のノートブック 01 が使う、非商用に限られた部品（nvdiffrast など）は、Image2Item では入れません。
- 入れる絵は、使ってよい絵だけにしてください。他人のキャラクターを描いた絵から作った物を使う権利は、このライセンスからは生まれません。
