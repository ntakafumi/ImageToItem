<p align="center"><img src="docs/title.jpg" alt="Image2Item — draw one picture; it becomes a game item, or an enemy that walks, hops and flies" width="100%"></p>

<h1 align="center">Image2Item</h1>

<p align="center">
  <b>Draw one picture. It becomes an item you can put in a game — or an enemy that walks, hops and flies.</b><br>
  Two Google Colab notebooks turn a single drawing into a 3D model, sized and facing the right way,<br>
  with bones and motions for an enemy. No modelling, no rigging, no animating by hand.
</p>

<p align="center"><b>English</b> | <a href="README.ja.md">日本語</a></p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2ea44f"></a>
  <img alt="Google Colab T4 and L4" src="https://img.shields.io/badge/Google%20Colab-T4%20%2F%20L4-f9ab00?logo=googlecolab&logoColor=white">
  <img alt="No modelling or rigging by hand" src="https://img.shields.io/badge/modelling%20by%20hand-none-blue">
  <img alt="Viewer: three.js r180" src="https://img.shields.io/badge/three.js-r180-black">
  <img alt="Sample pictures drawn by Claude Fable 5.2" src="https://img.shields.io/badge/sample%20pictures-Claude%20Fable%205.2-d97757">
  <a href="docs/runs/README.md"><img alt="Run records included" src="https://img.shields.io/badge/run%20records-SHA--256-8a2be2"></a>
</p>

<p align="center">
  <a href="https://colab.research.google.com/github/ntakafumi/ImageToItem/blob/main/01_Image_to_Item.ipynb"><img alt="Open notebook 01 in Colab" src="https://colab.research.google.com/assets/colab-badge.svg"></a> <sub>01 picture → item</sub>
  &nbsp;&nbsp;
  <a href="https://colab.research.google.com/github/ntakafumi/ImageToItem/blob/main/02_Image_to_Enemy.ipynb"><img alt="Open notebook 02 in Colab" src="https://colab.research.google.com/assets/colab-badge.svg"></a> <sub>02 picture → enemy</sub>
</p>

<p align="center"><img src="docs/media/playground.webp" width="100%" alt="On a plain ground a cucumber soldier walks, a crow in a red scarf flaps as it hops and another flies overhead, while a fish biscuit and a feast tin float and turn"></p>

<p align="center"><sub>Everything moving here came from the four drawings in the title picture. The shapes, colours, bones and motions are exactly what the programs in this repository produced on Google Colab — <a href="docs/runs/README.md">the run records</a> hold the logs and SHA-256 of every file. The drawings were made by Claude Fable 5.2 (an AI by Anthropic) as SVG code, at the author's direction. Video: <a href="docs/media/playground.mp4">playground.mp4</a>.</sub></p>

## Try it on a free Colab T4

[![Open notebook 03 (T4) in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ntakafumi/ImageToItem/blob/main/03_ImageToItem_Colab_T4.ipynb)

Notebook 03 uses TripoSR to build a textured mesh from one image.
It exports a game item, a walking enemy with automatic TokenRig bones, or a winged enemy.
Run the cells from the top on **Runtime → Change runtime type → T4 GPU**.
Select a bundled picture and leave `MODE=auto`, or choose `SAMPLE=upload` and select the output mode explicitly.
Free T4 availability depends on Colab capacity and usage limits.

| Sample | Output mode | Verified T4 output |
| --- | --- | --- |
| `item-fish-biscuit` | `item` | Textured GLB and item JSON |
| `item-feast-tin` | `item` | Textured GLB and item JSON |
| `enemy-crow` | `winged_enemy` | Skinned GLB with four clips and enemy JSON |
| `enemy-cucumber` | `walking_enemy` | Skinned GLB with six clips, including walking, and enemy JSON. Direction check passed. Mesh-deformation warnings remain. |

Use the **3D preview** to inspect the model and its clips before the download cell.
The game ZIP contains the GLB, game metadata and run report. HakoniwaGame uses the GLB and metadata as stage assets.
Download the GLB alone to try an animated enemy through HakoniwaCity's **Character GLB** control.

See [T4 run records](docs/runs/t4/README.md) for timings, SHA-256 and validation details.
CPU image generation and the `detail` profile have yet to be verified.
The examples in the gallery below use the L4 Pixal3D workflow.

## ZeroGPU prototype

A private Hugging Face Space accepted the fish biscuit and cucumber illustrations and returned downloadable, vertex-coloured GLBs. Both files were opened and rendered in Chrome.
The Space currently exports static meshes. The walking-enemy pipeline, including rigging and motion transfer, is available in the Colab T4 notebook above. The ZeroGPU walking and itch.io workflows are still under evaluation.

[Image2Item walkthrough in Japanese](https://zenn.dev/nakanishitf/articles/0932f25821d498)

## One drawing in. A game piece out.

Plenty of tools turn a picture into a 3D shape. Image2Item goes on until the thing can be **dropped into a game**.

- **An item is ready to place.** It comes out at the height you ask for, in metres, facing +Z, standing on y = 0, centred — with a JSON that says what it does (life +1, score, time).
- **An enemy already moves.** Bones go in, and six motions come with it: idle, walk, hop, flap, hop-flap and fly (four for a winged character, whose wings alone move). A JSON says how fast each one travels and how high it rises, so a game can move it without guessing.
- **Wings flap.** Draw a character with its wings spread and bones go into the wings; it flaps as it hops and as it flies.
- **Start from a pencil drawing.** [Prompts](docs/REDRAW_PROMPTS.md) are included for having an AI turn a drawing on paper into an illustration that makes good 3D.
- **It tells you when a picture will not work.** A check runs on every picture: arms stuck to the body, no gap between the legs, a shape that will come out as a flat sheet.
- **See it before you use it.** Each notebook ends with a page where you put what you made on a ground with the mouse and watch it move.
- **Nothing is hidden.** What went wrong on the way, what is still rough, and what has not been checked are written down [below](#what-went-wrong-on-the-way-and-what-was-done).

<table>
  <tr>
    <td width="50%"><img src="docs/media/loop-cucumber-walk.webp" alt="The cucumber soldier walks (bones by TokenRig, motion from the game's walking enemy)"><br><sub>The cucumber soldier walks (bones by TokenRig, motion from the game's walking enemy)</sub></td>
    <td width="50%"><img src="docs/media/loop-crow-hop.webp" alt="The crow flaps as it hops (wing bones placed by rule)"><br><sub>The crow flaps as it hops (wing bones placed by rule)</sub></td>
  </tr>
  <tr>
    <td><img src="docs/media/loop-crow-fly.webp" alt="The same crow, flying"><br><sub>The same crow, flying</sub></td>
    <td><img src="docs/media/loop-items.webp" alt="Items float and turn: the fish biscuit (life +1) and the feast tin (life +3)"><br><sub>Items float and turn: the fish biscuit (life +1) and the feast tin (life +3)</sub></td>
  </tr>
</table>

The camera follows for the film; the motions are the ones stored in the GLB, played as a game would play them.

## Drawing by drawing

One picture went in on the left. What came out is on the right, seen from the front, from behind, and moving.

<p><img src="docs/media/pair-cucumber.jpg" width="100%" alt="Cucumber soldier — front, back, walking, hopping"><br><sub>Cucumber soldier — front, back, walking, hopping</sub></p>

<p><img src="docs/media/pair-crow.jpg" width="100%" alt="Crow — front, back, flapping, flying"><br><sub>Crow — front, back, flapping, flying</sub></p>

<p><img src="docs/media/pair-fish-biscuit.jpg" width="100%" alt="Fish biscuit — quarter, front, side, back"><br><sub>Fish biscuit — quarter, front, side, back</sub></p>

<p><img src="docs/media/pair-feast-tin.jpg" width="100%" alt="Feast tin — quarter, front, side, back"><br><sub>Feast tin — quarter, front, side, back</sub></p>


The side a picture does not show is a guess: the back takes a blurred version of the front's colours. See [what is still rough](#what-it-does-not-do-yet-and-what-is-still-rough).

## Try the L4 Pixal3D notebooks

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

## The settings

Each notebook is a column of cells with a few boxes to fill in. These are the ones that matter.

| Setting | Notebook | What it does |
|---|---|---|
| `PICTURE_PATH` | both | The picture. `examples/…` for a sample; leave it empty to choose a file from your computer. |
| `SEED` | both | A different number gives a different shape from the same picture. The quickest thing to try when a shape comes out wrong. |
| `DETAIL` | both | `light` (the default): fewer triangles and a smaller colour picture, 15 to 40 MB. `full`: 55 MB and more. |
| `PAINT_BACK` | both | Paints the back and the sides, which the picture does not show, with the body colours of the front. |
| `MATERIAL` | both | What it is made of: `matte` (default), `glossy`, `metal`, `as-generated`. See "What it is made of" below. |
| `HEIGHT_M` | both | How tall it should be in the game, in metres. |
| `EFFECT`, `VALUE` | 01 | What the item does: `life`, `score`, `time` or `none`, and by how much. Written into the JSON. |
| `THICKEN` | 01 | Makes a thin shape thicker front to back. `auto` does it only when the shape came out as a sheet. |
| `LEVEL` | 01 | Sets a leaning shape level. A thing drawn from above comes out leaning toward the viewer; `auto` finds the lean and takes it out. |
| `BODY` | 02 | `arms and legs` for a two-legged character in an A pose; `wings` for a character with its wings spread. |
| `MOVES` | 02 | Which ways of moving this enemy has: `walker`, `hopper`, `flapper`, `flyer`, or several. Written into the JSON. |

## What it is made of (`MATERIAL`)

Pixal3D, which makes the shape, also writes a guess of how metallic and how shiny each spot of the surface is. For a drawn character that guess is often wrong: the sample cucumber soldier and crow came out as **metal all over**. A metal gets its colour only from what it reflects, so in a game with nothing bright around it, it looks nearly black.

So the person who drew the picture says what it is made of, and only those two values are rewritten to match. Shape, colours, bones and motions do not change by a single byte.

| `MATERIAL` | Good for | What is rewritten |
|---|---|---|
| `matte` (default) | plush, cloth, food, animals | no metal; not too shiny |
| `glossy` | plastic, candy, rubber, wet things | no metal; smooth and shiny |
| `metal` | a sword, a tin, a robot, a coin | metal where Pixal3D saw metal; all over if it saw almost none |
| `as-generated` | to keep it as before | nothing |

![The four samples, from the left: colours only (the view until now), as-generated, matte, glossy, metal. As generated, the cucumber soldier and the crow are dark; matte and glossy are bright](docs/media/material.jpg)

<sub>Taken with "show material" in the viewers that come with this repository. The leftmost column is the usual colours-only view, which does not show the material.</sub>

![In a game town. Left: the output from before MATERIAL existed (the cucumber soldier and the crow are black). Right: matte (the tin is metal)](docs/media/material-town.jpg)

<sub>Placed in a HakoniwaGame town. Left is the earlier output; right is `matte` (the feast tin is `metal`).</sub>

- **Change the material of a finished GLB** (no GPU): `python3 tools/material.py --model name.glb --material glossy`. The `name.json` beside it is rewritten too. With `--measure` it only says what the file holds.
- **Change it part-way through a notebook**: without making the shape again, run `set_material(ROOT, REFINED, JOB, 'glossy')` and carry on from the next step.
- **"Show material" in the viewers**: the three viewers normally show the colours only (the game decides its own light). "Show material" adds light and a sky to reflect, and shows the chosen material.
- **Putting a `metal` piece in a game**: a metal needs something to reflect. When `material.needs_reflections` in the JSON is `true`, give that piece a sky to reflect (HakoniwaGame does).
- The result prints Pixal3D's guess (the share of the surface that is metal) and what was written. With `as-generated` and more than half the surface metal, it warns that the piece will look black.

## How a drawing becomes a game piece

1. **The picture is checked and prepared.** The background is removed and the picture is set square. Problems that will spoil the result are named.
2. **A shape is made from it.** [Pixal3D](https://huggingface.co/raven38/pixal3d-sv-q8_0-v1) (run through pixal3d.cpp) makes a textured mesh from the one view.
3. **The triangles are turned outward.** A lighter mesh comes out with about a third of its triangles facing inward; they are turned by looking at the shape from 26 directions (`tools/mesh_tidy.py`). Small bits floating apart from the body are removed.
4. **The picture is laid back on the front.** The colours of the drawing are projected onto the side it shows (`tools/pixal3d_refine`).
5. **The back and sides are painted.** They take the body colours of the front; places no camera reaches take the colour of the nearest painted spot on the surface (`tools/paint_back.py`).
   Then **what it is made of is set** (`MATERIAL`): the generator's guess of metal and shine is replaced by matte, glossy or metal (`tools/material.py`).
6. **An item is finished.** Turned to face +Z, levelled, thickened if it is a sheet, scaled to the height asked for, and set on the ground (`tools/finish_item.py`). The JSON is written beside it.
7. **An enemy gets bones.** With `BODY = arms and legs`, TokenRig places a skeleton; with `BODY = wings`, the roots of the wings are found from the shape and bones are placed by rule (`tools/wing_rig.py`).
8. **The motions go in.** The directions of the limbs, frame by frame, are carried over from the motion reference, then the feet, the joints and the clearance from the ground are corrected and checked (`tools/transfer10j.py` and the steps after it).
9. **You look at it.** A viewer for the one thing, and a ground to put everything on.

## What comes out

**An item**: `name.glb` and `name.json`

```json
{ "schema": "hakoniwa-item-v0", "name": "fish-biscuit", "model": "fish-biscuit.glb",
  "effect": "life", "value": 1,
  "size": { "width": 0.52, "height": 0.6, "depth": 0.21 }, "radius": 0.26,
  "front": "+Z", "up": "+Y", "origin": "bottom centre", "units": "metres" }
```

The GLB faces +Z, stands on y = 0 with its middle over the origin, and is in metres: put it down as it is.

The JSON of an item and of an enemy both carry the chosen material: `"material": { "chosen": "matte", "generated": { "metal_share": 1.0, … }, "result": { "metal_share": 0.0, … }, "needs_reflections": false }`. `generated` is Pixal3D's guess, `result` is what was written.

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

The four sample pictures, taken from picture to finished file on a Google Colab L4 GPU (4 December 2026). **Each is exactly what the programs produced; no file was touched up by hand, by a person or by an AI.** The SHA-256 of the pictures that went in, of the GLBs that came out and of the programs used, with the full log of every step, are in [docs/runs/](docs/runs/README.md).

| Sample | Went in | Came out | Size | Time (once the engine is built) |
|---|---|---|---|---|
| Cucumber soldier (walker) | `examples/enemy-cucumber.png`, `BODY = arms and legs`, `SEED = 42` | bones + idle, walk, hop, flap, hop-flap, fly | 39 MB, 132,518 faces | about 19 min (shape 6, preparing the bones parts 4, bones 3, motions 7) |
| Crow (hopper and flyer) | `examples/enemy-crow.png`, `BODY = wings` | wing bones + idle, flap, hop-flap, fly | 22 MB, 125,044 faces | 4 min 45 s |
| Fish biscuit (life +1) | `examples/item-fish-biscuit.png` | a GLB 0.5 m tall and its JSON | 15 MB, 79,674 faces | 3 min 34 s |
| Feast tin (life +3) | `examples/item-feast-tin.png` | a GLB 0.6 m tall and its JSON | 30 MB, 224,710 faces | 7 min 19 s |

**Material** (added on 6 December 2026): the four above are the outputs from before `MATERIAL` existed, and the cucumber soldier and the crow were metal all over. The shapes were not made again: the material step alone was run on those same outputs, and the results are the samples now (cucumber soldier, crow and fish biscuit `matte`; feast tin `metal`). That step uses no GPU, so it ran on a CPU, not on Colab. Its records are in the `material/` folder of each sample under [docs/runs/](docs/runs/README.md). For the two items it was also checked that running the step with `as-generated` gives a GLB identical to the original, to the bit.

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

11. **The cucumber soldier and the crow were black when placed in a game town.** Their GLBs showed that Pixal3D had judged them metal all over (100% of the surface). The viewers of Image2Item show the colours only, so it could not be noticed here. → A setting for the material (`MATERIAL`, default `matte`), and "show material" in the viewers.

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
- **Checked for the material (`MATERIAL`)**: for the four samples × four materials, that the one metallic-roughness picture is all that changes and nothing else differs by a byte. The item path (material → finish), run with the real programs from the shapes of the published records (`as-generated` gives the same SHA-256 as the published GLB). For the wing bones, that choosing the material before the bones and applying it to the finished GLB afterwards give the same file. How it looks in the viewers and in a HakoniwaGame town.
- **Not checked for the material**: a notebook with `MATERIAL` run on Colab from picture to finished file. Whether, through the arms-and-legs bones (TokenRig), choosing the material first equals applying it afterwards (the cucumber soldier had it applied afterwards).
- **Not checked**: pictures other than the four samples. The path from a drawing on paper through an AI redraw (the [prompts](docs/REDRAW_PROMPTS.md) are there but have not been tried widely). GPUs other than Colab's L4.

## What machine it needs

- **Checked on a Google Colab L4 GPU (24 GB).** The programs **stop on any GPU other than an L4 or an A100** (given a T4 to try, they stopped at the shape step). The rule is there so that a GPU nobody has checked does not quietly give odd results.
- **The bones step (arms and legs) stops when the GPU has less than 20 GB.** A rule inherited from Image2Playable. The memory actually seen in use was far less (below), but the step has not been checked with the rule lifted.
- **GPU memory**: sampled every 5 seconds while running on the L4, the most in use was 5.4 GB (over the 50 minutes in which the four samples were made one after another; 3.4 to 3.6 GB in two earlier runs). That suggests an 8 GB GPU would do, but **it has not been run on one**, and a sample every 5 seconds can miss a brief peak.
- **To try another GPU**, set the environment variable `IMAGE2ITEM_ANY_GPU=1`: the check of the GPU's name is then skipped (in a notebook, put `import os; os.environ['IMAGE2ITEM_ANY_GPU'] = '1'` in the first cell). **Whether it then works has not been checked.** The 20 GB rule is not lifted by this (it is in `reference/setup_l4.py`).
- **On a GPU machine of your own**: the notebooks are written for Colab (a work folder under `/content`, parts installed with `apt-get`, reading from Drive). With Linux and an NVIDIA GPU (one that takes the CUDA 12 development parts), calling the functions in `tools/` in the same order should work, but **it has never been run on such a machine**. Allow about 15 GB of disk for the weights and the engine. More CPU cores build the engine faster (12 minutes on Colab's 12).

## The family

Image2Item makes the things a hero meets. Two companion projects make the rest.

| Project | What it makes |
|---|---|
| **[Image2Playable](https://github.com/ntakafumi/ImageToPlayable)** | The hero: one picture of a character becomes a rigged 3D model that idles, walks, runs and jumps. Image2Item is built on its tools. |
| **[HakoniwaCity](https://github.com/ntakafumi/hakoniwa-city)** | The world: any place on the map becomes a 3D town to run through in the browser. |
| **Image2Item** (this one) | The items to pick up and the enemies to meet. |

If Image2Item is useful to you, a star helps other people find it.

## What is in the box

| Path | Contents |
|---|---|
| `01_Image_to_Item.ipynb`, `02_Image_to_Enemy.ipynb` | The two notebooks (`build_notebook.py` writes them) |
| `tools/` | The steps: picture check, shape, tidy, paint, material, finish, bones, motions, checks |
| `reference/` | The viewers and the put-down-and-watch page (three.js), and the set-up for the bones step |
| `motions/` | The motion reference (limb directions only) and where it came from |
| `examples/` | The four sample pictures, their SVG sources and `SHA256SUMS` |
| `docs/DRAWING_GUIDE.md`, `docs/REDRAW_PROMPTS.md` | How to draw, and prompts for having a drawing redrawn |
| `docs/runs/` | The record of each sample run: logs, reports, SHA-256 |
| `docs/media/` | The pictures and films on this page |
| `LICENSE`, `LICENSING.md`, `MOTIONS_LICENSE.md`, `THIRD_PARTY_NOTICES.md`, `LICENSES/` | Licenses |

The messages the notebooks print are in Japanese and English; some of those inherited from Image2Playable are in Japanese only.

## License and credits

- Code and documentation: MIT, except `tools/animate10.py` (it calls Blender), which is GPL-3.0-or-later.
- The motion reference `motions/creature-motion.json`: CC BY 4.0 ([MOTIONS_LICENSE.md](MOTIONS_LICENSE.md)). A GLB you make carries motion made from it: keep the credit ("Shiitakemu game-motion reference by Takafumi Nakanishi").
- The four sample pictures in `examples/`: CC BY 4.0, credit "Image2Item sample pictures by Takafumi Nakanishi". **These four are SVG code written by Claude Fable 5.2 (an AI by Anthropic) at the author's direction, turned into PNG by a program** (neither photographs nor the output of an image generator; the SVG is in `examples/source/`). How far copyright reaches a picture made by an AI differs between countries, so CC BY 4.0 is granted to the extent copyright applies.
- Takanyan, Taka and the Shiitakemu — pictures, models and names — are not covered by these licenses.
- Software and weights fetched at run time keep their own terms: see [LICENSING.md](LICENSING.md) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The parts limited to non-commercial use that Image2Playable's notebook 01 relies on (nvdiffrast and others) are not installed by Image2Item.
- Put in only pictures you may use. These licenses give no right to use something made from a picture of someone else's character.
- **Pictures and films on this page** (`docs/title.jpg`, `docs/media/`) were made with this program from the sample pictures and are released with them under CC BY 4.0.
- **Made with** [Pixal3D](https://huggingface.co/raven38/pixal3d-sv-q8_0-v1) for the shape and TokenRig for the bones, both fetched when a notebook runs; three.js for the viewers. Their terms are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

If you use Image2Item in research or teaching, please cite it using [`CITATION.cff`](CITATION.cff).
