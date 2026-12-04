# Prompts for having your own drawing redrawn into one that makes good 3D

[日本語](REDRAW_PROMPTS.ja.md)

A drawing of your own — a hand sketch, a flat illustration — often comes out as **a thin sheet**, or with the arms fused to the body. One picture can only give the thickness it shows.

So give your drawing to an AI that can make pictures from a picture (ChatGPT, Gemini and the like): **attach the drawing and paste the text below as it is.** It redraws the same design in a form that makes good 3D.

The result goes straight into "Choose the picture" in the notebooks. You can check it first with `python3 tools/check_picture.py picture.png --kind item` (or `--kind enemy`).

## For an item

```text
Redraw the attached drawing as a source picture for making a 3D model from a single image.

Rules:
- Keep the design, colours, patterns and face exactly as in the attached drawing. Add nothing, remove nothing.
- One object only, all of it inside the frame, filling about 80% of the height.
- View it from the front, only slightly from above and slightly from one side, so that a thin strip of the top and of one side shows and its thickness and depth can be read. Not a flat side view or a flat front view. Do not look down on it steeply (when the top face shows large, the far side cannot be made and the shape comes out leaning).
- Give it soft shading so that it reads as solid: lighter on top, a little darker below and behind.
- If it has no thickness (a coin, a card, a leaf, a biscuit), draw it as a thing with thickness.
- Make parts that are only a thin line (threads, whiskers, thin rods) thick.
- Clear outlines. A plain pure white background.
- No floor, no cast shadow, no text, no border, no other objects.
- Square, 1024 pixels or more.
```

## For an enemy (with the conditions for putting bones in)

```text
Redraw the attached character as a source picture for making a 3D model from a single image and then rigging and animating it.

Rules:
- Keep the design, colours, patterns, face and build exactly as in the attached drawing.
- The whole figure, body and face turned straight to the front, standing upright. From the top of the head to the soles of the feet inside the frame, filling 80 to 90% of the height.
- Standing on two legs, with a gap between the legs through which the background shows. Both soles at the same level.
- Arms held away from the body, out and down (an A pose), with a gap between each arm and the body through which the background shows. Elbows and wrists straight.
- If the character has wings, draw the wings in place of the arms, spread to the left and right from the height of the shoulders, thick at the root and with some thickness. Do not draw arms as well.
- A symmetrical pose. Nothing in the hands. No twist of the body.
- Soft shading so that it reads as solid (round parts should look round).
- Arms, legs and neck thick enough not to break when moved. Make parts that are only a thin line thick.
- Clear outlines. A plain pure white background.
- No floor, no cast shadow, no text, no border, no other objects.
- Square, 1024 pixels or more.
```

## Starting from a drawing on paper

Text for turning a photo of a drawing on paper into a coloured illustration. **A drawing of lines alone does not become 3D as it is**: without colour and shading there is too little to read the shape from.

**Drawing it and photographing it**
- **Dark, thick lines.** Go over pencil with a soft pencil (2B or softer), or ink it. Faint or broken lines are not picked up.
- **Close** the lines (no gaps in the outline). Rub out construction lines and overshoots.
- White paper, one thing to a sheet, no ruled lines or squares.
- If it is not coloured, **say the colours in words**, or put one dab of coloured pencil on each part.
- Photograph it **from straight above**, in good light, with no shadow of the paper or of your hand, and without the edges of the paper.

**An item (from a drawing on paper)**

```text
Attached is a photo of a drawing made by hand on paper. Redraw it as a clean, coloured illustration that can serve as the source picture for making a 3D model from a single image.

Rules:
- Follow the hand-drawn lines for the shape, proportions, patterns and face. Add nothing, remove nothing. Wobbly lines may be tidied.
- Colours: [WRITE THE COLOURS HERE, e.g. the body yellow, the lid gold, the hearts pink]. Where none is given, choose colours that suit the drawing.
- Do not carry over the colour of the paper, creases, shadows, pencil smudges or rubbed-out marks.
- One object only, all of it inside the frame, filling about 80% of the height.
- View it from the front, only slightly from above and slightly from one side, so that a thin strip of the top and of one side shows and its thickness can be read. Do not look down on it steeply.
- Give it soft shading so that it reads as solid: lighter on top, a little darker below and behind. Not flat colour alone.
- If it has no thickness (a coin, a card, a leaf, a biscuit), draw it as a thing with thickness. Make parts that are only a thin line thick.
- Clear outlines in a dark colour, of even width. A plain pure white background.
- No floor, no cast shadow, no text, no border, no other objects.
- A square PNG, 1024 pixels or more.
```

**An enemy (from a drawing on paper)**

```text
Attached is a photo of a character drawn by hand on paper. Redraw it as a clean, coloured illustration that can serve as the source picture for making a 3D model from a single image, to be given bones and animated.

Rules:
- Follow the hand-drawn lines for the face, build, patterns and character. Wobbly lines may be tidied.
- Colours: [WRITE THE COLOURS HERE, e.g. the body green, the belly light green, the shoes brown]. Where none is given, choose colours that suit the drawing.
- Do not carry over the colour of the paper, creases, shadows, pencil smudges or rubbed-out marks.
- Correct the pose to this (even where the drawing differs):
  - Body and face square to the viewer, standing straight, the whole figure from the top of the head to the soles inside the frame, filling 80 to 90% of the height.
  - Standing on two legs, with background showing between them. Both soles at the same height.
  - Arms away from the body, opened out and down (an A shape), with background showing between each arm and the body. Elbows and wrists straight.
  - For a winged character: wings in place of arms, spread to left and right from shoulder height, thick at the root and with some thickness throughout.
  - The same on both sides. Nothing in the hands. No twist in the body.
- Give it soft shading so that it reads as solid (round parts should look round). Not flat colour alone.
- Arms, legs and neck on the thick side. Make parts that are only a thin line thick.
- Clear outlines in a dark colour, of even width. A plain pure white background.
- No floor, no cast shadow, no text, no border, no other objects.
- A square PNG, 1024 pixels or more.
```

**This is not perfect.** What to expect:
- An AI may **change a hand drawing toward its own taste** (a different face, added ornaments, a different number of something). Compare what comes back with your drawing, and have the differences put right with the lines under "A line to add when it goes wrong". Two or three rounds are normal.
- The background may not come back pure white: a pale grey or a texture can remain. `tools/check_picture.py` says so.
- A picture that meets every condition can still give arms fused to the body or a flat far side once it is 3D. Change the picture a little and run it again.
- These texts put into words the conditions learnt from the four sample pictures (which were drawn by program). **They have not been tried widely, across different AIs and hand drawings.** If a wording worked for you, or failed, please tell us in an Issue.

## A line to add when it goes wrong

| What came back | Add |
|---|---|
| Still flat | "View it from a little higher, so that a thin strip of the top face shows." |
| The back half came out cut flat, or leaning | "Look down on it less steeply: nearly a front view, with only a thin strip of the top showing." |
| The design changed | "Go back to the colours and patterns of the attached drawing. Only the viewpoint and the shading may change." |
| A shadow or a floor | "Remove the floor and the shadow. Pure white background only." |
| Arms against the body | "Open the arms further, so that white background shows between each arm and the body." |
| The face or shape differs from the drawing | "Match the face (the shape and place of the eyes and mouth) and the proportions of the body to the attached hand-drawn lines." |
| Paper colour or shadow remains | "Make the background pure white (#FFFFFF) only; remove the paper colour and the shadow." |
| Lines faint or thin | "Make the outlines darker and thicker." |
| It struck a pose | "Standing to attention with only the arms opened out and down, the same on both sides." |

## Rights

- Have only **your own drawings** redrawn, or ones you know you may use.
- Whether you may use a picture an AI redrew is set by the terms of that AI service. Read them before you publish or sell.
- If the result has come to resemble an existing character, do not use it: redraw.
