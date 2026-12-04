# notebook 02 with BODY = 'arms and legs': picture -> lighter shape -> bones (TokenRig) -> the game's motions -> saved enemy; with a record of what made it
import sys, zipfile, time
from pathlib import Path
STARTED = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
ROOT = Path('/content/drive/MyDrive/Colab Notebooks/GameCreation/Image2Item'); sys.dont_write_bytecode = True; sys.path.insert(0, str(ROOT / 'tools')); sys.path.insert(0, '/content/i2i')
from colab_runtime import *
import run_record
ROOT = check_project(ROOT); JOB = create_job(ROOT); print('JOB', JOB, flush=True)
NAME, PICTURE_PATH, HEIGHT_M, MOVES, DECIM, ATLAS, SEED = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
PICTURE = prepare_picture(str(ROOT / PICTURE_PATH), JOB, 'enemy')
ENGINE_3D = Path('/content/image2item/pixal3d'); PYTHON_3D = pixal3d_environment(ROOT, ENGINE_3D, JOB)
REFINED = picture_to_shape(ROOT, ENGINE_3D, PYTHON_3D, PICTURE, JOB, SEED, 20.0, True, DECIM, ATLAS)
glb = REFINED / 'model.refined.glb'
from rig_to_creature import run_case
ENGINE_RIG = Path('/content/image2item/tokenrig-engine')
run_logged([sys.executable, ROOT / 'reference/setup_l4.py', '--base', ENGINE_RIG, '--rig-only'], JOB / 'setup.log')
TRANSFER = run_case(ROOT, ENGINE_RIG, glb, JOB, True)
INFO = enemy_info(ROOT, TRANSFER, NAME, HEIGHT_M, PICTURE, MOVES)
WEB = enemy_web(ROOT, TRANSFER, INFO, JOB); SAVED = save_enemy(ROOT, TRANSFER, INFO, JOB, None)
archive = f'/content/i2i/out_{NAME}.zip'
with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in SAVED.glob('*'):
        if p.is_file(): z.write(p, p.name)
    for p in [*REFINED.glob('*.jpg'), JOB / 'generated/model.svviews/transforms.json']:
        if p.is_file(): z.write(p, 'shape/' + p.name)
run_record.write(ROOT, JOB, NAME, STARTED, [glb, REFINED / 'model.front-only.glb', JOB / 'generated/model.glb', JOB / 'rigged.glb', *[p for p in SAVED.glob('*') if p.suffix in ('.glb', '.json')]], archive, ROOT / PICTURE_PATH, dict(kind='enemy', body='arms and legs', decim=DECIM, atlas=ATLAS, seed=SEED, fov_degrees=20.0, moves=MOVES))
print('DONE', NAME, INFO['clips'], flush=True)
