# How to draw the picture

[日本語](DRAWING_GUIDE.ja.md)

When one picture becomes a 3D shape, the picture decides most of the result. The program can only build what the picture shows.

## For both kinds

| Do this | Why |
|---|---|
| A plain white or transparent ground | The shape is cut out of the ground. A scene or a pattern becomes part of the shape |
| One thing, all of it inside | What the edge cuts off stays cut off |
| Use 70 to 90% of the height | Drawn small, the detail is lost |
| 1024 px or more on the short side | Eyes and patterns survive |
| No floor, no cast shadow | A shadow becomes a thing too |
| Nothing that is only a thin line | Threads, whiskers and thin rods break or turn into sheets. Draw them thick |
| Clear outlines and clear colours | A pale part that melts into the ground goes missing |

The back, which the picture does not show, is guessed (its colours or its face may differ from the front). A thing whose back matters is a poor fit. Which way to draw it differs between an item and an enemy (below).

## An item

**Above all: draw it from where its thickness shows.** A flat side view or front view becomes a sheet a few centimetres thick (the first sample, a fish drawn from the side, came out 6 cm thick for a width of 1 m). View it from the front, a little from above and a little from one side, so that the top and one side show, and give it soft shading. [Prompts for redrawing](REDRAW_PROMPTS.md) has text for having your own drawing redrawn.

A thing drawn from above comes out **leaning toward the viewer** by that much (the sample feast tin leaned 27 degrees). `LEVEL = auto` in the finishing step sets it level again; give `LEVEL` a number of degrees when it goes too far or not far enough. The far side, which the picture does not show, may come out cut flat (the back half of the tin did). For a thing that will be shown turning, look down on it less steeply: the far side then tends to come out round.

- Draw it the way it will stand. The bottom of the picture is the side that rests on the ground.
- Its size has nothing to do with the picture: `HEIGHT_M` in the notebook sets it, in metres.

Samples: `examples/item-fish-biscuit.png`, `examples/item-feast-tin.png`

## An enemy (there are conditions)

![Left: good (an A pose). Middle: bad (arms against the body, one lump for the legs). Right: good, for a winged character](guide-enemy.jpg)

Bones are put in by fitting "a two-legged body standing face-on". So the picture has to look like one.

1. **Two legs, standing straight.** No twist, no crouch.
2. **Arms away from the body.** An A pose — out and down — is the surest. A T pose, straight out, will do. The ground must show between arm and body.
3. **A gap between the legs,** so that two legs are seen.
4. **The same on both sides.** Not one hand up, not one foot forward.
5. **Nothing in the hands.** What is held bends as part of the arm.

In the bad example the arms lie against the body and the legs are one lump. That picture gives a character whose arms and legs do not move.

### A winged character

As on the right: draw the **wings where arms would be — from the height of the shoulders, spread to the sides.** Do not draw arms as well. The wings are the arms.

- Give a wing about the thickness of the body, thicker at the root.
- Let the tips reach about one and a half body widths. Spread wider, the body comes out small.
- The beat bends at the shoulder (the root of the wing) and at the elbow (half-way along it).

Wings that grow from the back (an angel's, an insect's) get no bones.

### Shapes that get no bones

A ball, a box, a snake, a fish, four legs. Make these as items with notebook 01 and move them in the game (bounce, turn, float).

## Check beforehand

The notebooks check the picture when you choose it. You can do the same on your own machine (Python with Pillow and NumPy):

```bash
python3 tools/check_picture.py my-enemy.png --kind enemy
python3 tools/check_picture.py my-item.png --kind item
```

It looks at the size, the ground, how much of the frame is used, whether the edge cuts the subject, and for an enemy the symmetry, whether the arms are clear of the body and whether two legs show. It only sees the outline, so it can miss things and can complain too much. Take it as a guide.

## Rights

Put in only pictures you drew or know you may use. Something made from a picture of an existing character cannot be used without leave from whoever holds the rights in that character.
