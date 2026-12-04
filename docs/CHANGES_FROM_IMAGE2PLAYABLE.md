# What Image2Item changes in the code it takes from Image2Playable

Source: https://github.com/ntakafumi/ImageToPlayable (tools/, reference/), same author.

| File | Change |
| --- | --- |
| `tools/transfer10j.py` | Which clips carry a baked flight path is read from the reference (`flight_samples`), not from the clip's name; the credit written into the GLB comes from the reference. The transfer itself is unchanged. |
| `tools/validate10j.py` | The constant ground offset is taken off every clip (the creature reference has no clip with a baked flight path). |
| `tools/prepare_transfer.py` | Takes `--reference`; the clips expected are those of the reference. |
| `tools/colab_runtime.py` | Rewritten for the two notebooks of Image2Item. |
| `tools/rig_to_creature.py` | New (was `rig_to_taka.py`). |
| `tools/finish_item.py`, `tools/check_picture.py` | New. |
| `tools/author/` | New: how `motions/creature-motion.json` was read from the game's clips. |
| `reference/item-viewer.html`, `reference/enemy-viewer.html` | New. |
| Not taken | `reference/generate_mesh.py`, `tools/setup_transfer.py`, `motions/taka-motion.json`, `integration/`, notebooks 01 to 05. |
