![Image2Item — draw one picture; it becomes a game item, or an enemy that walks, hops and flies](docs/title.jpg)

# Image2Item

**Draw one picture. It becomes an item you can put in a game — or an enemy that walks, hops and flies.**

[日本語](README.ja.md)

![The cucumber soldier walks, the crow flaps as it hops and flies, the fish biscuit and the feast tin float and turn](docs/media/playground.webp)

The four drawings (left) went in; the 3D models (right, and moving above) came out of Google Colab. Video: [docs/media/playground.mp4](docs/media/playground.mp4). The drawings were made by Claude Fable 5.2 (an AI by Anthropic) as SVG code, at the author's direction. The shapes, colours, bones and motions of the 3D models are exactly what the programs in this repository produced ([run records](docs/runs/README.md)).

Image2Item is two notebooks that run on Google Colab.

| Notebook | What goes in | What comes out |
|---|---|---|
| **01 Picture to item** | a picture of one thing | a GLB of the right size and facing, and a JSON that says what it does (one more life, say) |
| **02 Picture to enemy** | a picture of a two-legged character standing in an A pose, or of a character with its wings spread | a GLB with bones and clips (idle, walk, hop, flap, hop and flap, fly; four wingbeat clips for a winged character), and a JSON |

The repository is **[github.com/ntakafumi/ImageToItem](https://github.com/ntakafumi/ImageToItem)** (the repository is named ImageToItem; the project is called Image2Item).

It is meant to go with [Image2Playable](https://github.com/ntakafumi/ImageToPlayable), which makes the hero, and [HakoniwaCity](https://github.com/ntakafumi/hakoniwa-city), which makes the town.

## Try it with the sample pictures

1. Download this repository (**Code → Download ZIP**) and unpack it. **Rename the folder that comes out (`ImageToItem-main`) to `Image2Item`** and put it on Google Drive. The place the notebooks expect is `My Drive/Colab Notebooks/GameCreation/Image2Item` (with another name or place, change `PROJECT_DIR` in the notebook to match).
2. Open `01_Image_to_Item.ipynb` from Drive in Colab.
3. **Runtime → Change runtime type → L4 GPU.** (An A100 is accepted too. With no GPU, or a T4, the first cell says so and stops.)
4. Run the cells from the top. `PROJECT_DIR` is where you put the folder; set `PICTURE_PATH` to `examples/item-fish-biscuit.png`.
5. A viewer shows the item turning. The GLB and the JSON are saved on Drive under `outputs/items/`.
6. The last cell lets you **put down what you have saved on a ground with the mouse** and watch it move.

For an enemy, open `02_Image_to_Enemy.ipynb` and set `PICTURE_PATH` to `examples/enemy-cucumber.png` (a walker; `BODY = arms and legs`) or `examples/enemy-crow.png` (winged; `BODY = wings`).

**Time and what it needs.** An L4 GPU on Colab is assumed. Once at the start of a session, building the engine that makes the shapes takes about 12 minutes. After that an item took 4 to 7 minutes, a winged enemy about 5, and an enemy with arms and legs about 19 (see "What actually came out").

## Make your own

How the picture is drawn decides most of the result. **[How to draw the picture](docs/DRAWING_GUIDE.md)** shows what works and how to mend what does not. In short:

**You can start from a drawing on paper.** Draw it with dark lines, photograph it, and have an AI that makes pictures (ChatGPT, Gemini and the like) redraw it as an illustration with colour and shading that makes good 3D. **[Prompts for redrawing](docs/REDRAW_PROMPTS.md)** has the text to paste (for hand drawings, for flat illustrations, and lines to add when it goes wrong). **These texts are not perfect**: an AI may change a drawing toward its own taste, and two or three rounds may be needed. They have not been tried widely.

**An item**
- One thing, on a plain white (or transparent) ground, all of it inside the picture.
- No cast shadow, no floor. Thin lines and shapes that are only a thin sheet come out badly.

**An enemy** (there are conditions)
- **The whole figure, two-legged, standing, seen from the front.**
- **Arms held away from the body: an A pose** (out and down) or a T pose. Arms drawn against the body get no bones.
- **A gap between the legs.**
- A winged character has its **wings spread to the sides from the height of the shoulders.** With `BODY` set to `wings` in the notebook, a bone goes in at the root of each wing and another half-way along, and the wings beat (a few seconds, no GPU).
- **Shade it so that it reads as round.** A drawing of outlines and flat colours comes out flat front and back.
- A shape with no limbs (a ball, a box) gets no bones. Make it as an item.

The notebooks check these when you choose the picture and tell you what does not fit (they do not stop you). You can check beforehand on your own machine:

```bash
python3 tools/check_picture.py my-enemy.png --kind enemy
```

## What comes out

**An item**: `name.glb` and `name.json`

```json
{ "schema": "hakoniwa-item-v0", "name": "fish-biscuit", "model": "fish-biscuit.glb",
  "effect": "life", "value": 1,
  "size": { "width": 0.52, "height": 0.6, "depth": 0.21 }, "radius": 0.26,
  "front": "+Z", "up": "+Y", "origin": "bottom centre", "units": "metres" }
```

The GLB faces +Z, stands on y = 0 with its middle over the origin, and is in metres: put it down as it is.

**An enemy**: `name.glb` and `name.json`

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

- Scale the GLB by `scale` and it is `height` metres tall.
- `speed` is how fast that clip is meant to travel (m/s); `rise` is how far the body goes up within the clip (m). The height of a hop is in the clip.
- The flying clip keeps the body at the origin: the game sets the height it flies at.

With three.js:

```js
const gltf = await new GLTFLoader().loadAsync('crow.glb'), info = await (await fetch('crow.json')).json();
gltf.scene.scale.setScalar(info.scale);
const mixer = new THREE.AnimationMixer(gltf.scene);
const clip = name => THREE.AnimationClip.findByName(gltf.animations, info.clips[name].clip);
mixer.clipAction(clip(info.moves.flyer.move)).play();      // then mixer.update(dt) every frame
```

## Where the motions come from

They are those of the Shiitakemu, the enemies of the author's game **TakaBounce Campus 3D** (not yet released): the one that walks, the one that hops, and the winged one. Only **the direction each limb points in and how the trunk is turned** were taken, frame by frame, into `motions/creature-motion.json`. No shape, colour or bone length is in it.

The winged Shiitakemu swings small wings on its back forwards and backwards. Image2Item keeps **the timing and the size** of that swing and turns it into **the rise and fall of the arms**, which are the wings of a character drawn as above.

## What actually came out

![The four sample pictures: a cucumber soldier, a crow in a red scarf, a fish biscuit, a feast tin (drawn by Claude Fable 5.2 as SVG code)](docs/examples.jpg)

The four sample pictures, taken from picture to finished file on a Google Colab L4 GPU (4 December 2026). **Each is exactly what the programs produced; no file was touched up by hand, by a person or by an AI.** The SHA-256 of the pictures that went in, of the GLBs that came out and of the programs used, with the full log of every step, are in [docs/runs/](docs/runs/README.md).

| Sample | Went in | Came out | Size | Time (once the engine is built) |
|---|---|---|---|---|
| Cucumber soldier (walker) | `examples/enemy-cucumber.png`, `BODY = arms and legs`, `SEED = 42` | bones + idle, walk, hop, flap, hop-flap, fly | 39 MB, 132,518 faces | about 19 min (shape 6, preparing the bones parts 4, bones 3, motions 7) |
| Crow (hopper and flyer) | `examples/enemy-crow.png`, `BODY = wings` | wing bones + idle, flap, hop-flap, fly | 22 MB, 125,044 faces | 4 min 45 s |
| Fish biscuit (life +1) | `examples/item-fish-biscuit.png` | a GLB 0.5 m tall and its JSON | 15 MB, 79,674 faces | 3 min 34 s |
| Feast tin (life +3) | `examples/item-feast-tin.png` | a GLB 0.6 m tall and its JSON | 30 MB, 224,710 faces | 7 min 19 s |

Apart from these, **once at the start of a session, building the engine that makes the shapes (Pixal3D) takes about 12 minutes** (timed twice, 12 minutes both times). The weights (about 8 GB) are fetched then too.

![The crow: four frames of the wingbeat above; side, back, bones and flying below](docs/media/crow-clips.jpg)

![The cucumber soldier: idle, walk, hop (four frames each); side, back and bones at the bottom](docs/media/cucumber-clips.jpg)

![Above: the fish biscuit. Below: the feast tin (front, quarter, side, back of each)](docs/media/items-views.jpg)

### What went wrong on the way, and what was done

Set down plainly. The same things will happen with your pictures.

1. **A fish drawn from the side became a sheet 6 cm thick.** → Redrawn from where its thickness shows. The finishing step now says when a shape is a sheet, and thickens thin things (`THICKEN`).
2. **Flat-coloured drawings gave flat bodies** (the first crow, the first cucumber). → Redrawn with shading that shows roundness.
3. **A tin drawn looking down on it came out with its back half cut flat, leaning 27 degrees toward the viewer.** → Redrawn looking down less steeply, it came out round all the way. The lean that remained (13 degrees) is set level by the finishing step (`LEVEL`).
4. **The side the picture does not show came out dark.** → The back and the sides are painted with the body colours of the front (`PAINT_BACK`).
5. **The files were heavy** (55 MB for an item, 106 MB for an enemy). → A lighter shape is now the default (`DETAIL = light`): 15 to 40 MB, and the bones step went from 26 minutes to about 3.
6. **About a third of the triangles of a lighter shape come out facing inward** (holes in a one-sided renderer, specks elsewhere). → A step that looks from 26 directions and turns every visible triangle outward (`tools/mesh_tidy.py`).
7. **Colours of places no camera sees were left in the texture and showed as specks.** → Places not reached take the colour of the nearest painted spot on the surface.
8. **With `SEED = 42` the cucumber's face stands a little forward, like a board** (not seen from the front; a step shows from the quarter view — the cucumber in the table and the video above is this one). → Made again with `SEED = 7`, the body came out round with no board. But **that round shape then failed the direction check after the bones went in, and the run stopped** (the limbs did not point as in the reference; the bones seem to have been placed wrongly). The record is in `docs/runs/cucumber-seed7-stopped/`. So a good shape and a shape that takes bones well are two things, and `SEED` changes both. The sample stays with `SEED = 42`, where the bones went in properly.
9. **With `SEED = 7` a small crumb floated behind the back.** → Small bits floating apart from the body are now removed (one was removed in that Colab run).
10. **The bones step for arms and legs (TokenRig) did not suit a bird's build** (no bones in the wings; it stopped part-way). → A way to find the roots of the wings from the shape and put bones there (`BODY = wings`).

## What it does not do yet, and what is still rough

- No bones for four-legged characters, for wings on the back, or for shapes without limbs.
- A winged character (`BODY = wings`) moves its wings only: not its legs or neck, nor each feather.
- The cucumber's shape check ends "with warnings" (some distortion remains around the joints). Its direction check (do the limbs point as in the reference) passes.
- **The side the picture does not show is a guess.** The back takes a blurred version of the front's colours, and the front's markings (the hearts of the tin, the crow's scarf) show there faintly. From the side, streaks drawn out from the picture's outline can remain.
- 15 to 40 MB is still heavy for putting dozens in a game.
- No motion for being defeated (squashed, wings knocked off).

## What has been checked, and what has not

- **Taken from picture to finished file on Colab (L4)**: all four samples; the records are in [docs/runs/](docs/runs/README.md). They were run from the command line, calling the same functions as the notebooks in the same order. **They have not yet been run as notebooks opened in a browser and executed from the top** (mounting Drive, the file picker, the pages shown inside the notebook).
- **Checked on a desk machine**: the picture check, the three viewers (item, enemy, put-down-and-watch), the filming.
- **Not checked**: pictures other than the four samples. The path from a drawing on paper through an AI redraw (the [prompts](docs/REDRAW_PROMPTS.md) are there but have not been tried widely). GPUs other than Colab's L4.

## What machine it needs

- **Checked on a Google Colab L4 GPU (24 GB).** The programs **stop on any GPU other than an L4 or an A100** (given a T4 to try, they stopped at the shape step). The rule is there so that a GPU nobody has checked does not quietly give odd results.
- **The bones step (arms and legs) stops when the GPU has less than 20 GB.** A rule inherited from Image2Playable. The memory actually seen in use was far less (below), but the step has not been checked with the rule lifted.
- **GPU memory**: sampled every 5 seconds while running on the L4, the most in use was 5.4 GB (over the 50 minutes in which the four samples were made one after another; 3.4 to 3.6 GB in two earlier runs). That suggests an 8 GB GPU would do, but **it has not been run on one**, and a sample every 5 seconds can miss a brief peak.
- **To try another GPU**, set the environment variable `IMAGE2ITEM_ANY_GPU=1`: the check of the GPU's name is then skipped (in a notebook, put `import os; os.environ['IMAGE2ITEM_ANY_GPU'] = '1'` in the first cell). **Whether it then works has not been checked.** The 20 GB rule is not lifted by this (it is in `reference/setup_l4.py`).
- **On a GPU machine of your own**: the notebooks are written for Colab (a work folder under `/content`, parts installed with `apt-get`, reading from Drive). With Linux and an NVIDIA GPU (one that takes the CUDA 12 development parts), calling the functions in `tools/` in the same order should work, but **it has never been run on such a machine**. Allow about 15 GB of disk for the weights and the engine. More CPU cores build the engine faster (12 minutes on Colab's 12).

## License

- Code and documentation: MIT, except `tools/animate10.py` (it calls Blender), which is GPL-3.0-or-later.
- The motion reference `motions/creature-motion.json`: CC BY 4.0 ([MOTIONS_LICENSE.md](MOTIONS_LICENSE.md)). A GLB you make carries motion made from it: keep the credit ("Shiitakemu game-motion reference by Takafumi Nakanishi").
- The four sample pictures in `examples/`: CC BY 4.0, credit "Image2Item sample pictures by Takafumi Nakanishi". **These four are SVG code written by Claude Fable 5.2 (an AI by Anthropic) at the author's direction, turned into PNG by a program** (neither photographs nor the output of an image generator; the SVG is in `examples/source/`). How far copyright reaches a picture made by an AI differs between countries, so CC BY 4.0 is granted to the extent copyright applies.
- Takanyan, Taka and the Shiitakemu — pictures, models and names — are not covered by these licenses.
- Software and weights fetched at run time keep their own terms: see [LICENSING.md](LICENSING.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The parts limited to non-commercial use that Image2Playable's notebook 01 relies on (nvdiffrast and others) are not installed by Image2Item.
- Put in only pictures you may use. These licenses give no right to use something made from a picture of someone else's character.
