# picture -> a lighter shape (fewer faces, smaller colour picture), back painted; with a record of what made it
import sys, zipfile, json, time
from pathlib import Path
STARTED = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
ROOT = Path('/content/drive/MyDrive/Colab Notebooks/GameCreation/Image2Item'); sys.dont_write_bytecode = True; sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, '/content/i2i')
from colab_runtime import *
import run_record
ROOT = check_project(ROOT); JOB = create_job(ROOT); print('JOB', JOB, flush=True)
NAME, KIND, PICTURE_PATH, DECIM, ATLAS = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 42
PICTURE = prepare_picture(str(ROOT / PICTURE_PATH), JOB, KIND)
ENGINE_3D = Path('/content/image2item/pixal3d'); PYTHON_3D = pixal3d_environment(ROOT, ENGINE_3D, JOB)
REFINED = picture_to_shape(ROOT, ENGINE_3D, PYTHON_3D, PICTURE, JOB, SEED, 20.0, True, DECIM, ATLAS)
glb = REFINED / 'model.refined.glb'; doc = glb_metadata(glb); prim = doc['meshes'][0]['primitives'][0]
print('LIGHT', NAME, 'decim', DECIM, 'atlas', ATLAS, 'bytes', glb.stat().st_size, 'vertices', doc['accessors'][prim['attributes']['POSITION']]['count'], 'faces', doc['accessors'][prim['indices']]['count'] // 3, flush=True)
archive = f'/content/i2i/light_{NAME}.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in [glb, *REFINED.glob('*.jpg'), JOB / 'generated/model.svviews/transforms.json', JOB / 'generated/model.svviews/input.png']:
        if p.is_file(): z.write(p, p.name)
made = [glb, REFINED / 'model.front-only.glb', JOB / 'generated/model.glb']
if KIND == 'item':                                   # the finishing step of notebook 01: size, front, level, thickness; effect written beside it
    from finish_item import finish
    height, effect, value = (float(sys.argv[7]), sys.argv[8], float(sys.argv[9])) if len(sys.argv) > 9 else {'fish': (0.5, 'life', 1), 'tin': (0.6, 'life', 3)}.get(NAME, (0.6, 'none', 0))
    import io, contextlib
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        MODEL, INFO = finish(glb, JOB / 'item', height, {'fish': 'fish-biscuit', 'tin': 'feast-tin'}.get(NAME, NAME), effect, value, picture=PICTURE, views=JOB / 'generated/model.svviews')
    print(out.getvalue(), flush=True); (JOB / 'finish.log').write_text(out.getvalue())
    with zipfile.ZipFile(archive, 'a', zipfile.ZIP_DEFLATED) as z:
        z.write(MODEL, 'item/' + MODEL.name); z.write(MODEL.with_suffix('.json'), 'item/' + MODEL.with_suffix('.json').name)
    made += [MODEL, MODEL.with_suffix('.json')]
run_record.write(ROOT, JOB, NAME, STARTED, made, archive, ROOT / PICTURE_PATH, dict(kind=KIND, decim=DECIM, atlas=ATLAS, seed=SEED, fov_degrees=20.0))
print('DONE', NAME, flush=True)
