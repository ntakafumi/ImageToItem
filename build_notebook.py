"""Write the two Colab notebooks. They are thin: every step calls the source in the Drive folder (PROJECT_DIR)."""
from pathlib import Path
import json
ROOT = Path(__file__).resolve().parent

MOUNT = '''from google.colab import drive, output
from pathlib import Path
import sys

import shutil, subprocess, os
if not shutil.which('nvidia-smi'):
    raise SystemExit('このランタイムには GPU がありません。メニューの「ランタイム」→「ランタイムのタイプを変更」で L4 か A100 を選び、もう一度上から実行してください。 / This runtime has no GPU. Choose L4 or A100 under Runtime > Change runtime type, then run from the top again.')
GPU_NAME = subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'], text=True).splitlines()[0]
print('GPU:', GPU_NAME)
if 'L4' not in GPU_NAME and 'A100' not in GPU_NAME and os.environ.get('IMAGE2ITEM_ANY_GPU') != '1':
    raise SystemExit('確かめてあるのは L4 だけで、プログラムが受け付けるのは L4 と A100 です（いまの GPU: ' + GPU_NAME + '）。ランタイムのタイプを変更してください。 / Only L4 has been checked, and the programs accept L4 and A100 (this GPU: ' + GPU_NAME + '). Change the runtime type.')
drive.mount('/content/drive')
PROJECT_DIR = '/content/drive/MyDrive/Colab Notebooks/GameCreation/Image2Item' #@param {type:'string'}
ROOT = Path(PROJECT_DIR).expanduser()
if not (ROOT / 'tools/colab_runtime.py').is_file():
    raise FileNotFoundError('PROJECT_DIR に Image2Item の一式（tools、reference、motions など）を置いてください。 / Put the Image2Item folder (tools, reference, motions ...) at PROJECT_DIR.')
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'tools'))
import importlib, colab_runtime
importlib.reload(colab_runtime)
from colab_runtime import *
ROOT = check_project(ROOT)
JOB = create_job(ROOT)
print('読み込み先 / source:', ROOT)
print('作業先 / work folder:', JOB)
'''
SHAPE = '''SEED = 42 #@param {type:'integer'}
FOV_DEGREES = 20.0 #@param {type:'number'}
PAINT_BACK = True #@param {type:'boolean'}
DETAIL = 'light' #@param ['light', 'full']
MATERIAL = 'matte' #@param ['matte', 'glossy', 'metal', 'as-generated']

ENGINE_3D = Path('/content/image2item/pixal3d')
ENGINE_3D.mkdir(parents=True, exist_ok=True)
PYTHON_3D = pixal3d_environment(ROOT, ENGINE_3D, JOB)
REFINED = picture_to_shape(ROOT, ENGINE_3D, PYTHON_3D, PICTURE, JOB, SEED, FOV_DEGREES, PAINT_BACK, *((128, 2048) if DETAIL == 'light' else (0, 0)), material=MATERIAL)
print('形ができました / shape made:', REFINED / 'model.refined.glb')
'''
VIEW = '''if 'VIEW_SERVER' in globals():
    VIEW_SERVER.shutdown()
    VIEW_SERVER.server_close()
VIEW_SERVER = serve_web(WEB)
output.serve_kernel_port_as_iframe(VIEW_SERVER.server_address[1], height=760, cache_in_notebook=False)
'''

PLAYGROUND = '''if 'PLAY_SERVER' in globals():
    PLAY_SERVER.shutdown()
    PLAY_SERVER.server_close()
PLAY_SERVER = serve_web(playground_web(ROOT, JOB))
output.serve_kernel_port_as_iframe(PLAY_SERVER.server_address[1], height=760, cache_in_notebook=False)
'''
PLAY_TEXT = '''## 7. 置いて、動かして見る / Put it down and watch

これまでに `outputs/` に保存したアイテムと敵キャラを、地面の上にマウスで置いて確かめます。

- 左で置く物を選び、**地面をクリック**すると置けます。
- ドラッグで回す、ホイールで寄る、右ドラッグで横へ動かす。
- アイテムは浮いて回り、敵は置いた所を中心に行き来します（歩く・跳ねる・飛ぶ）。
- 「配置を保存」で、置いた場所の JSON（`layout.json`）が保存されます。'''


def notebook(cells):
    out = []
    for kind, text in cells:
        cell = dict(cell_type=kind, metadata={}, source=text.splitlines(True))
        if kind == 'code':
            cell.update(outputs=[], execution_count=None)
        out.append(cell)
    return dict(cells=out, metadata=dict(colab=dict(gpuType='L4'), accelerator='GPU', kernelspec=dict(name='python3', display_name='Python 3'),
                                         language_info=dict(name='python')), nbformat=4, nbformat_minor=5)


ITEM = [
 ('markdown', '''# 01 絵からアイテムを作る / A picture becomes an item

絵を 1 枚選ぶと、ゲームに置ける 3D のアイテム（GLB）になります。

1. 絵を選ぶ → 2. 3D の形にする → 3. 大きさと効果を決める → 4. 回して見る → 5. Drive に保存

**用意するもの**: 白い（または透明の）背景に、物を 1 つだけ、全体が入るように描いた絵（PNG / JPEG）。使ってよい絵だけを入れてください。
**ランタイム**: 「ランタイム → ランタイムのタイプを変更」で **L4 GPU** を選びます（Colab Pro を想定）。初回は部品の組み立てと約 8 GB の取得で 20〜30 分かかります。

One picture in, one item for a game (GLB) out. Use an **L4 GPU** runtime. The first run builds its parts and fetches about 8 GB (20 to 30 minutes).'''),
 ('markdown', '''## 1. Drive のフォルダーを読み込む / Load the folder on Drive

GitHub から取った Image2Item の一式を Google Drive に置き、その場所を `PROJECT_DIR` に書きます。'''),
 ('code', MOUNT),
 ('markdown', '''## 2. 絵を選ぶ / Choose the picture

`PICTURE_PATH` に Drive の中の場所を書きます。**空のまま実行すると、ファイルを選ぶ画面が出ます。**
同梱の例: `examples/item-fish-biscuit.png`、`examples/item-feast-tin.png`

絵を見て、うまくいかなそうな点があれば △ で知らせます（止めはしません）。

**厚みの見える絵にしてください。** 真横や真正面から見た平たい絵は、薄い板になります。自分の絵を 3D にしやすい絵に描き直してもらう文が `docs/REDRAW_PROMPTS.ja.md` にあります。'''),
 ('code', '''PICTURE_PATH = '' #@param {type:'string'}
PICTURE = prepare_picture(str(ROOT / PICTURE_PATH) if PICTURE_PATH.startswith('examples/') else PICTURE_PATH, JOB, 'item')
'''),
 ('markdown', '''## 3. 3D の形にする / Make the shape

Pixal3D が絵から形を作り、そのあと絵の色を形に戻します。終わると確認の画像が 2 枚出ます。
形が気に入らない時は `SEED` を変えてもう一度実行します。

`DETAIL`: `light` は面の数と色の絵を減らした軽い形（同梱の例で 17〜27 MB）、`full` は減らさない形（55〜60 MB）です。ゲームに何個も置くなら `light` にします。

`PAINT_BACK`: 絵に描いていない裏側を、表の色（目や口などの細かい模様は除く）で塗ります。切ると、裏側は Pixal3D の当て推量のままになります（黒っぽくなりがちです）。

`MATERIAL`: 何でできているか。Pixal3D は色のほかに「金属らしさ」と「つや」も当て推量で書き出しますが、絵に対しては外れることがよくあります（きゅうりやカラスが全身金属になる、など）。金属は映り込みで見えるので、明るい物が周りにないゲームの中では黒っぽくなります。ここで選んだ材質に書き直します。

| `MATERIAL` | 向いているもの | やること |
|---|---|---|
| `matte`（初期値） | ぬいぐるみ、布、食べ物、動物 | 金属を外す。つやは控えめ |
| `glossy` | プラスチック、飴、ゴム、ぬれた物 | 金属を外す。つやを強く |
| `metal` | 剣、缶、ロボット、コイン | Pixal3D が金属と見た所を金属に（ほとんど無ければ全体を金属に） |
| `as-generated` | 前と同じにしたい時 | 何も変えない |

変えるのは「金属らしさ」と「つや」の 2 つだけで、形と色はそのままです。あとから変えたい時は、3 をやり直さずに `set_material(ROOT, REFINED, JOB, 'glossy')` を実行して、次の手順から続けます。'''),
 ('code', SHAPE),
 ('markdown', '''## 4. 大きさと効果を決める / Size and effect

- `HEIGHT_M`: ゲームの中での高さ（メートル）。人は 1.6 m くらいです。
- `EFFECT`: 取った時の効果。`life`（ライフが増える）、`score`（点）、`time`（秒）、`none`（効果なし）
- `VALUE`: 増える数。ライフが 1 増えるなら 1、3 増えるなら 3。
- `LEVEL`: 傾きの直し。上から見下ろして描いた絵（缶の上の面が見える絵など）は、その分だけ手前に傾いた形になります。`auto` は、形を囲む箱がいちばん小さくなる傾きを探して水平に戻します（はっきり小さくなる時だけ）。`0` は何もしません。数字は度で、マイナスが手前に起こす向きです。
- `THICKEN`: 厚みを増やす倍率。`auto` は、薄い形（奥行きが短い辺の 4 分の 1 未満）の時だけ、短い辺の 0.4 倍まで厚くします。`1` は何もしません。

アイテムは「絵に描いた面が正面（+Z）、底が地面（y = 0）、真ん中が原点」にそろえて書き出します。薄い板のような形になった時は、ここで知らせます。'''),
 ('code', '''from finish_item import finish

ITEM_NAME = 'fish-biscuit' #@param {type:'string'}
HEIGHT_M = 0.6 #@param {type:'number'}
EFFECT = 'life' #@param ['life', 'score', 'time', 'none']
VALUE = 1 #@param {type:'number'}
THICKEN = 'auto' #@param ['auto', '1', '1.5', '2', '3']
LEVEL = 'auto' #@param ['auto', '0', '10', '20', '30', '40', '-10', '-20', '-30', '-40']

MODEL, INFO = finish(REFINED / 'model.refined.glb', JOB / 'item', HEIGHT_M, ITEM_NAME, EFFECT, VALUE, picture=PICTURE, views=JOB / 'generated/model.svviews', thicken=THICKEN, level=LEVEL, material=material_of(JOB))
print(INFO['model'], INFO['size'])
'''),
 ('markdown', '## 5. 回して見る / Look at it\n\n「人と比べる」で大きさを確かめられます。大きさを変えたい時は、4 だけをやり直します（3 はやり直さなくてよい）。'),
 ('code', 'WEB = item_web(ROOT, MODEL, INFO, JOB)\n' + VIEW),
 ('markdown', '## 6. Drive に保存する / Save to Drive\n\n`outputs/items/` に、GLB と JSON（大きさ・効果）が入ります。この 2 つをゲームに渡します。'),
 ('code', 'SAVED = save_item(ROOT, MODEL, INFO, JOB, REFINED)\n'),
 ('markdown', PLAY_TEXT),
 ('code', PLAYGROUND),
]

ENEMY = [
 ('markdown', '''# 02 絵から敵キャラを作る / A picture becomes an enemy

絵を 1 枚選ぶと、骨が入って、歩く・跳ねる・羽ばたく・飛ぶ動きのついた敵キャラ（GLB）になります。

1. 絵を選ぶ → 2. 3D の形にする → 3. 骨を入れて動きを移す → 4. 動かして見る → 5. Drive に保存

**絵の条件（大事）**: 正面を向いて立つ、**二本足**の全身。**腕（または翼）を体から離した A の形**（腕を斜め下に開く）か T の形。脚の間にすき間。白い（または透明の）背景。
翼のあるキャラクターは、**翼を腕の位置に、横に広げて**描きます。腕に入る骨が翼を動かします。
**ランタイム**: **L4 GPU**（Colab Pro を想定）。初回は 30〜40 分かかります。

One picture in, one enemy with bones and six clips out. The picture must show a **two-legged** figure from the front, whole, with its **arms (or wings) held away from the body** — an A pose or a T pose. A winged character has its wings where arms would be, spread to the sides.'''),
 ('markdown', '## 1. Drive のフォルダーを読み込む / Load the folder on Drive'),
 ('code', MOUNT),
 ('markdown', '''## 2. 絵を選ぶ / Choose the picture

**空のまま実行すると、ファイルを選ぶ画面が出ます。** 同梱の例: `examples/enemy-cucumber.png`（歩く敵）、`examples/enemy-crow.png`（翼のある敵）

腕が体から離れているか、脚が 2 本に分かれているかを、ここで確かめて知らせます。
自分の絵を条件に合う絵に描き直してもらう文が `docs/REDRAW_PROMPTS.ja.md` にあります。'''),
 ('code', '''PICTURE_PATH = '' #@param {type:'string'}
PICTURE = prepare_picture(str(ROOT / PICTURE_PATH) if PICTURE_PATH.startswith('examples/') else PICTURE_PATH, JOB, 'enemy')
'''),
 ('markdown', '## 3. 3D の形にする / Make the shape\n\n終わると確認の画像が出ます。腕や翼が体にくっついて見える時は、絵を直すか `SEED` を変えます。\n`PAINT_BACK` を入れておくと、背中が表と同じ体の色になります（切ると黒っぽくなりがちです）。\n`DETAIL`: `light` は軽い形、`full` は減らさない形です。\n同梱のきゅうり兵は、`SEED = 42` だと顔が板のように少し前へ出ます。`SEED = 7` では丸い体になりました。\n\n`MATERIAL`: 何でできているか。`matte`（初期値。ぬいぐるみ、食べ物、動物）、`glossy`（プラスチック、飴）、`metal`（ロボット、よろい）、`as-generated`（Pixal3D の当て推量のまま）。Pixal3D は絵のキャラクターを全身金属と見ることがよくあり、金属はゲームの中で黒っぽく見えます。`matte` と `glossy` は金属を外します。あとから変える時は `set_material(ROOT, REFINED, JOB, \'glossy\')` を実行して 4 から続けます。'),
 ('code', SHAPE),
 ('markdown', '''## 4. 骨を入れて、動きを移す / Bones, then the motions

骨の入れ方を `BODY` で選びます。

- **`arms and legs`（腕と脚のあるキャラクター）**: TokenRig が骨を入れ、動き 6 本を移します。20〜30 分かかります。
- **`wings`（翼のあるキャラクター）**: 翼の付け根と中ほどに、決まりで骨を入れます（体は 1 つのかたまり、脚は動きません）。動きは「待つ・羽ばたく・羽ばたいて跳ねる・飛ぶ」の 4 本。**数秒で終わり、GPU を使いません。** TokenRig は鳥の翼に骨を入れてくれないことがあるので、翼のあるキャラクターはこちらを選びます。

動きは、ゲーム「TakaBounce Campus 3D」の敵キャラ「シータケム」のものです。

| 動き | 元になった動き |
|---|---|
| 待つ・歩く・跳ねる | シータケム |
| 羽ばたく・羽ばたいて跳ねる・飛ぶ | 羽シータケム（羽の動きを、腕＝翼の上下に置きかえています） |

`HEIGHT_M` はゲームの中での身長（メートル）です。

`MOVES` は、この敵のゲームでの動き方です。手足のあるキャラクターは `walker`（歩く）や `hopper`（跳ねる）、翼のあるキャラクターは `flapper,flyer`（羽ばたいて跳ねる・飛ぶ）を選びます。GLB には 6 つの動きが全部入るので、あとで JSON を書きかえれば変えられます。'''),
 ('code', '''from rig_to_creature import run_case

ENEMY_NAME = 'cucumber' #@param {type:'string'}
BODY = 'arms and legs' #@param ['arms and legs', 'wings']
HEIGHT_M = 1.0 #@param {type:'number'}
MOVES = 'walker' #@param ['walker', 'hopper', 'walker,hopper', 'flapper,flyer', 'flyer', 'all']

if BODY == 'wings':
    from rig_to_creature import wing_case
    TRANSFER = wing_case(ROOT, REFINED / 'model.refined.glb', JOB, True)
    if MOVES in ('walker', 'hopper', 'walker,hopper'):
        MOVES = 'flapper,flyer'
else:
    ENGINE_RIG = Path('/content/image2item/tokenrig-engine')
    run_logged([sys.executable, ROOT / 'reference/setup_l4.py', '--base', ENGINE_RIG, '--rig-only'], JOB / 'setup.log')
    TRANSFER = run_case(ROOT, ENGINE_RIG, REFINED / 'model.refined.glb', JOB, True)
INFO = enemy_info(ROOT, TRANSFER, ENEMY_NAME, HEIGHT_M, PICTURE, MOVES, material_of(JOB))
print({k: v['seconds'] for k, v in INFO['clips'].items()})
'''),
 ('markdown', '''## 5. 動かして見る / Watch it move

- 上の段: 動きを 1 つずつ再生します。
- 下の段: ゲームでの動き方（歩く敵・跳ねる敵・飛ぶ敵）で、輪を描いて動かします。
- 「骨」で骨を表示できます。翼に骨が入っているかは、ここで分かります。

正面・横・後ろから、関節のねじれと足の沈みを見てください。'''),
 ('code', 'WEB = enemy_web(ROOT, TRANSFER, INFO, JOB)\n' + VIEW),
 ('markdown', '## 6. Drive に保存する / Save to Drive\n\n`outputs/enemies/` に、GLB と JSON（動きの一覧・大きさ・速さ）が入ります。この 2 つをゲームに渡します。'),
 ('code', 'SAVED = save_enemy(ROOT, TRANSFER, INFO, JOB, REFINED)\n'),
 ('markdown', PLAY_TEXT),
 ('code', PLAYGROUND),
 ('markdown', '''## うまくいかない時 / When it goes wrong

| 見た目 | 直し方 |
|---|---|
| 腕や翼が動かない、体と一緒に曲がる | 絵で、腕（翼）と体の間のすき間を広げる。A の形をはっきり |
| 脚が 1 本のかたまりで動く | 脚の間にすき間を描く |
| 翼が腕と見なされない | 翼を肩の高さから、横へまっすぐ広げる。翼を厚めに描く |
| 4 で「骨がありません」と止まる | 二本足で立つ形か確かめる。丸い玉のような形には骨が入りません |
| 関節がつぶれる | 体に対して手足を太めに、関節の位置が分かるように描く |'''),
]

for name, cells in (('01_Image_to_Item.ipynb', ITEM), ('02_Image_to_Enemy.ipynb', ENEMY)):
    (ROOT / name).write_text(json.dumps(notebook(cells), ensure_ascii=False, indent=1))
    print('wrote', name, len(cells), 'cells')
