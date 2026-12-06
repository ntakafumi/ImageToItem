"""Image2Item: what the notebooks call. The source stays in the Drive folder; the work is done under /content."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import signal
import struct
import subprocess
import threading
import time
import uuid
import zipfile

REQUIRED = [
    'reference/setup_l4.py', 'reference/rig_mesh.py', 'reference/pixal3d_models.json',
    'reference/item-viewer.html', 'reference/enemy-viewer.html', 'reference/playground.html',
    'tools/pixal3d_generate.py', 'tools/pixal3d_refine/photo_paint.py', 'tools/orient_pixal_input.py',
    'tools/check_picture.py', 'tools/finish_item.py', 'tools/paint_back.py', 'tools/wing_rig.py', 'tools/rig_to_creature.py', 'tools/prepare_transfer.py',
    'motions/creature-motion.json', 'MOTIONS_LICENSE.md',
]
LABELS = {'Idle_preview': ('idle', '待つ', 'Idle'), 'Walk_preview': ('walk', '歩く', 'Walk'), 'Hop_preview': ('hop', '跳ねる', 'Hop'),
          'Flap_preview': ('flap', '羽ばたく', 'Flap'), 'HopFlap_preview': ('hopflap', '羽ばたいて跳ねる', 'Hop and flap'), 'Fly_preview': ('fly', '飛ぶ', 'Fly')}


def check_project(root):
    root = Path(root).expanduser().resolve()
    missing = [name for name in REQUIRED if not (root / name).is_file()]
    if missing:
        raise FileNotFoundError('PROJECT_DIR に Image2Item の一式がありません。足りないファイル / Missing in PROJECT_DIR: ' + ', '.join(missing))
    reference = json.loads((root / 'motions/creature-motion.json').read_text())
    if reference.get('geometry_included') is not False:
        raise ValueError('形を含まない動きの参照が必要です。 / The motion reference must carry no geometry.')
    return root


def create_job(root, work_dir='/content/image2item/jobs'):
    job = Path(work_dir) / uuid.uuid4().hex[:12]
    job.mkdir(parents=True)
    sources = list((root / 'reference').glob('*')) + list((root / 'tools').glob('*.py')) + [root / 'motions/creature-motion.json']
    record = {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources if p.is_file()}
    (job / 'source-record.json').write_text(json.dumps(record, indent=2))
    return job


def run_logged(command, log_path, env=None):
    command = list(map(str, command))
    log_path = Path(log_path)
    label = command[2] if len(command) > 2 and command[1] == '-m' else Path(command[1]).name if len(command) > 1 else command[0]
    print('実行 / running:', label, flush=True)
    done = threading.Event()
    started = time.monotonic()

    def progress():
        while not done.wait(30):
            print('  … 続いています / still working:', round(time.monotonic() - started), '秒 s /', log_path.name, flush=True)
    threading.Thread(target=progress, daemon=True).start()
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True,
                               env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', **(env or {})))
    try:
        with log_path.open('w') as log:
            for line in process.stdout:
                print(line, end='', flush=True)
                log.write(line)
                log.flush()
        if process.wait():
            raise RuntimeError('この工程が止まりました。ログ / This step stopped. Log: ' + str(log_path))
    finally:
        done.set()
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGTERM)


def glb_metadata(path):
    with Path(path).open('rb') as stream:
        magic, version, size, length, chunk = struct.unpack('<4sIII4s', stream.read(20))
        if (magic, version, chunk) != (b'glTF', 2, b'JSON') or size != Path(path).stat().st_size:
            raise ValueError(f'GLB ではありません / Not a GLB: {path}')
        return json.loads(stream.read(length))


def read_input(path):
    if str(path).strip():
        source = Path(path).expanduser()
        if not source.is_file():
            raise FileNotFoundError('ファイルが見つかりません / File not found: ' + str(source))
        return source.name, source.read_bytes()
    from google.colab import files
    uploaded = files.upload()
    if len(uploaded) != 1:
        raise ValueError('ファイルを 1 つ選んでください。 / Choose one file.')
    return next(iter(uploaded.items()))


def prepare_picture(path, job, kind):
    """Copy the picture into the job, show it, and say what may go wrong with it (advice only: nothing is refused)."""
    import io
    from PIL import Image, ImageOps
    from check_picture import check, report
    name, data = read_input(path)
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert('RGBA')
    destination = job / 'input.png'
    image.save(destination)
    result = check(destination, kind)
    (job / 'input-record.json').write_text(json.dumps(dict(
        filename=Path(name).name, original_sha256=hashlib.sha256(data).hexdigest(),
        prepared_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(), check=result), ensure_ascii=False, indent=2))
    try:
        from IPython.display import display
        shown = image.copy(); shown.thumbnail((420, 420)); display(shown)
    except Exception:
        pass
    print(report(result, 'ja')); print(); print(report(result, 'en'))
    if result['notes']:
        print('\n△ は「こうなるかもしれません」という知らせです。このまま進めることもできます。\n△ marks are things to know. You may go on as it is.')
    return destination


def pixal3d_environment(root, engine, job):
    """The small Python environment the picture-to-shape step runs in (the CUDA build and the weights are fetched by that step itself)."""
    import sys
    uv_path = shutil.which('uv')
    if uv_path is None:
        bootstrap = engine / 'uv-bootstrap'
        run_logged([sys.executable, '-m', 'pip', 'install', '--target', bootstrap, 'uv==0.9.5'], job / 'uv-bootstrap.log')
        uv_path = str(bootstrap / 'bin/uv')
    python = engine / 'venv-uv/bin/python'
    if not python.is_file():
        run_logged([uv_path, 'venv', '--python', sys.executable, engine / 'venv-uv'], job / 'venv.log')
    run_logged([uv_path, 'pip', 'install', '--python', python, 'numpy==2.2.6', 'scipy==1.16.2', 'pillow==11.3.0',
                'opencv-python-headless==4.12.0.88', 'onnxruntime==1.30.0'], job / 'dependencies.log')
    run_logged([python, '-c', 'import numpy, scipy, PIL, cv2, onnxruntime'], job / 'imports.log')
    return python


def picture_to_shape(root, engine, python, picture, job, seed=42, fov=20.0, paint_back=True, decim=0, atlas=0, material='matte'):
    """Picture -> shape with colour (Pixal3D), then the colour of the picture laid back on it, then what it is made of.
    Returns the folder with model.refined.glb."""
    from material import CHOICES
    if material not in CHOICES:
        raise ValueError('MATERIAL は ' + ' / '.join(CHOICES) + ' から選びます。 / MATERIAL must be one of these.')
    generated, refined = job / 'generated', job / 'refined'
    run_logged([python, root / 'tools/pixal3d_generate.py', '--base', engine, '--image', picture, '--out', generated,
                '--seed', seed, '--fov', fov, '--decim', int(decim), '--atlas', int(atlas)], job / 'generation.log')
    if int(decim) > 0:
        # A lighter mesh comes out with about a third of its triangles facing inward: turn them before anything is painted.
        run_logged([python, root / 'tools/mesh_tidy.py', '--model', generated / 'model.glb'], job / 'tidy.log',
                   env={'PYTHONPATH': str(root / 'tools'), 'OPENBLAS_NUM_THREADS': '2', 'OMP_NUM_THREADS': '2'})
    run_logged([python, '-m', 'pixal3d_refine', '--model', generated / 'model.glb', '--views', generated / 'model.svviews',
                '--output', refined], job / 'refine.log',
               env={'PYTHONPATH': str(root / 'tools'), 'OPENBLAS_NUM_THREADS': '2', 'OMP_NUM_THREADS': '2'})
    if paint_back:
        # The side the picture does not show: give it the body's colours instead of the generator's guess (often dark).
        painted = refined / 'model.painted.glb'
        run_logged([python, root / 'tools/paint_back.py', '--model', refined / 'model.refined.glb', '--views', generated / 'model.svviews',
                    '--output', painted], job / 'paint-back.log',
                   env={'PYTHONPATH': str(root / 'tools'), 'OPENBLAS_NUM_THREADS': '2', 'OMP_NUM_THREADS': '2'})
        (refined / 'model.refined.glb').rename(refined / 'model.front-only.glb')
        painted.rename(refined / 'model.refined.glb')
    set_material(root, refined, job, material)
    try:
        from IPython.display import Image, display
        for name in ('00_projection.jpg', '01_colour.jpg'):
            if (refined / name).is_file():
                display(Image(filename=str(refined / name)))
    except Exception:
        pass
    return refined


def set_material(root, refined, job, material='matte'):
    """What the shape is made of. The generator's own guess is kept beside it (model.material-as-generated.glb), so that this step can be
    done again with another choice without making the shape again:  set_material(ROOT, REFINED, JOB, 'glossy')"""
    import contextlib, io
    from material import apply, say
    refined = Path(refined)
    model, kept = refined / 'model.refined.glb', refined / 'model.material-as-generated.glb'
    if not kept.is_file():
        shutil.copy2(model, kept)
    record = apply(kept, material, model)
    (refined / 'material.json').write_text(json.dumps(record, ensure_ascii=False, indent=2))
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        say(record)
        print('rule:', record['rule'])
    (Path(job) / 'material.log').write_text(text.getvalue())
    say(record)
    return record


def material_of(job):
    """The material record of this job, for the JSON that goes with the GLB (None when the shape was made without this step)."""
    path = Path(job) / 'refined' / 'material.json'
    if not path.is_file():
        return None
    return {k: v for k, v in json.loads(path.read_text()).items() if k != 'model_sha256'}


def serve_web(web):
    from functools import partial
    from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
    server = ThreadingHTTPServer(('0.0.0.0', 0), partial(SimpleHTTPRequestHandler, directory=str(web)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _slug(name, fallback):
    return ''.join(c if c.isalnum() or c in '-_' else '-' for c in str(name).strip()) or fallback


def item_web(root, model, info, job):
    web = job / 'web'
    web.mkdir(exist_ok=True)
    shutil.copy2(model, web / 'item.glb')
    (web / 'item.json').write_text(json.dumps(info, ensure_ascii=False, indent=2))
    shutil.copy2(root / 'reference/item-viewer.html', web / 'index.html')
    return web


def save_item(root, model, info, job, refined=None):
    destination = root / 'outputs' / 'items' / (_slug(info['name'], 'item') + '-' + job.name)
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copy2(model, destination / model.name)
    shutil.copy2(model.with_suffix('.json'), destination / model.with_suffix('.json').name)
    for path in [job / 'input.png', job / 'input-record.json', job / 'source-record.json', *job.glob('*.log')]:
        if path.is_file():
            shutil.copy2(path, destination / path.name)
    if refined is not None and (Path(refined) / 'model.refined.glb').is_file():
        shutil.copy2(Path(refined) / 'model.refined.glb', destination / 'model.refined.glb')
    print('Drive に保存しました / Saved to Drive:', destination)
    print('ゲームに置くファイル / For the game:', model.name, 'と / and', model.with_suffix('.json').name)
    return destination


def enemy_info(root, transfer, name, height, picture=None, moves='all', material=None):
    """enemy.json: what a game needs to know to use the GLB — its clips, how big it is, and how each way of moving is meant."""
    import numpy as np
    import sys
    sys.path.insert(0, str(root / 'tools'))
    from glb10 import GLB
    character = transfer / 'character'
    model = character / 'character.glb'
    reference = json.loads((root / 'motions/creature-motion.json').read_text())
    wing_report = character / 'wing-report.json'
    if wing_report.is_file():                               # bones by rule: the height and the clips are in its report
        report = json.loads(wing_report.read_text())
        tall = float(report['height'])
        reference = dict(reference, clips={k: v for k, v in reference['clips'].items() if k in report['clips']})
    else:
        points = np.concatenate([p for _, p in GLB(model).pose()[0]])
        tall = float(np.ptp(points[:, 1]))
    scale = float(height) / tall
    rise = {k: max(f['body_translation'][1] for f in c['frames']) - min(f['body_translation'][1] for f in c['frames']) for k, c in reference['clips'].items()}
    unit = tall / reference['target_height']       # the reference speaks in a body 2.2 units tall
    clips = {LABELS[k][0]: dict(clip=k, seconds=round(c['duration'], 3), loop=True,
                                speed=round(c['game_speed'] * unit * scale, 3), rise=round(rise[k] * unit * scale, 3))
             for k, c in reference['clips'].items()}
    result = json.loads((transfer / 'result.json').read_text())
    every = dict(walker=dict(stand='idle', move='walk'), hopper=dict(stand='idle', move='hop', note='the rise of the hop is in the clip'),
                 flapper=dict(stand='flap', move='hopflap', note='the rise of the hop is in the clip'),
                 flyer=dict(stand='flap', move='fly', note='the clip keeps the body at the origin: the game sets the height it flies at'))
    wanted = list(every) if moves in (None, '', 'all') else [m.strip() for m in str(moves).split(',') if m.strip()]
    every = {k: v for k, v in every.items() if v['move'] in clips and v['stand'] in clips}      # only what this GLB has clips for
    wanted = [m for m in wanted if m in every] if moves in (None, '', 'all') else wanted
    unknown = [m for m in wanted if m not in every]
    if unknown or not wanted:
        raise ValueError('動き方は walker / hopper / flapper / flyer から選びます。 / moves must be chosen from these: ' + ', '.join(every))
    return dict(schema='hakoniwa-enemy-v0', name=str(name), model=_slug(name, 'enemy') + '.glb', units='model units; multiply by scale for metres',
                model_height=round(tall, 4), height=float(height), scale=round(scale, 6), front='+Z', up='+Y', origin='between the feet, on the ground',
                clips=clips,
                moves={m: every[m] for m in wanted},   # how this enemy is meant to move in a game; all six clips are in the GLB whatever is chosen
                material=material,
                status=result['status'], validation=dict(direction_gate_passed=result['validation'].get('direction_gate_passed'), numeric_gate_passed=result['validation'].get('numeric_gate_passed')),
                motion_reference_sha256=result['motion_sha256'], motion_license='CC-BY-4.0', motion_attribution=reference.get('attribution'),
                model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
                picture_sha256=hashlib.sha256(Path(picture).read_bytes()).hexdigest() if picture and Path(picture).is_file() else None)


def enemy_web(root, transfer, info, job):
    web = job / 'web'
    web.mkdir(exist_ok=True)
    shutil.copy2(transfer / 'character/character.glb', web / 'enemy.glb')
    (web / 'enemy.json').write_text(json.dumps(info, ensure_ascii=False, indent=2))
    shutil.copy2(root / 'reference/enemy-viewer.html', web / 'index.html')
    print('状態 / status:', info['status'], '| 方向の検査 / direction check:', info['validation']['direction_gate_passed'], '| 形の検査 / shape check:', info['validation']['numeric_gate_passed'], '（None は「翼の骨を決まりで入れたので検査なし」 / None: wing bones by rule, no check）')
    return web


def save_enemy(root, transfer, info, job, refined=None):
    destination = root / 'outputs' / 'enemies' / (_slug(info['name'], 'enemy') + '-' + job.name)
    destination.mkdir(parents=True, exist_ok=True)
    character = transfer / 'character'
    shutil.copy2(character / 'character.glb', destination / info['model'])
    (destination / (Path(info['model']).stem + '.json')).write_text(json.dumps(info, ensure_ascii=False, indent=2))
    shutil.copy2(root / 'MOTIONS_LICENSE.md', destination / 'MOTIONS_LICENSE.md')
    with zipfile.ZipFile(destination / 'reports-and-logs.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in [*character.glob('*.json'), *job.glob('*.log'), *job.glob('*-record.json'), job / 'input.png']:
            if path.is_file():
                archive.write(path, path.name)
    if refined is not None and (Path(refined) / 'model.refined.glb').is_file():
        shutil.copy2(Path(refined) / 'model.refined.glb', destination / 'model.refined.glb')
    print('Drive に保存しました / Saved to Drive:', destination)
    print('ゲームに置くファイル / For the game:', info['model'], 'と / and', Path(info['model']).stem + '.json')
    return destination


def playground_web(root, job):
    """A page where everything saved so far (outputs/items, outputs/enemies) can be put down on a ground with the mouse and watched moving."""
    web = job / 'playground'
    web.mkdir(exist_ok=True)
    assets, start = [], []
    for kind in ('enemies', 'items'):
        for info_path in sorted((root / 'outputs' / kind).glob('*/*.json')):
            try:
                info = json.loads(info_path.read_text())
            except ValueError:
                continue
            if not str(info.get('schema', '')).startswith('hakoniwa-') or not (info_path.parent / info['model']).is_file():
                continue
            if any(a['name'] == info['name'] for a in assets):
                continue                                    # the same name saved twice: the first (oldest folder name) is shown
            target = web / (info_path.parent.name + '-' + info['model'])
            if not target.exists():
                os.symlink(info_path.parent / info['model'], target)
            shutil.copy2(info_path, target.with_suffix('.json'))
            assets.append(dict(name=info['name'], glb=target.name, json=target.with_suffix('.json').name))
            key = info['name'] + ('|walker' if kind == 'enemies' else '')
            start.append(dict(key=key, x=round(-3 + 2.2 * len(start), 1), z=0.0 if kind == 'enemies' else 2.5))
    if not assets:
        raise FileNotFoundError('outputs/ に保存した物がまだありません。先に「Drive に保存する」を実行してください。 / Nothing saved under outputs/ yet.')
    (web / 'playground.json').write_text(json.dumps(dict(assets=[dict(glb=a['glb'], json=a['json']) for a in assets], start=start[:6]), indent=1))
    shutil.copy2(root / 'reference/playground.html', web / 'index.html')
    print('置ける物 / assets:', ', '.join(a['name'] for a in assets))
    return web
