"""One static GLB -> bones (TokenRig) -> the creature motions (walk, hop, flap, fly). Image2Item, notebook 02."""
from pathlib import Path
import hashlib
import json

from colab_runtime import run_logged, glb_metadata


def run_case(root, engine, source, job, pixal_front=True, reference=None):
    root, engine, source, job = map(Path, (root, engine, source, job))
    reference = Path(reference) if reference else root / 'motions/creature-motion.json'
    clips = set(json.loads(reference.read_text())['clips'])
    source = source.resolve(strict=True)
    doc = glb_metadata(source)
    if not doc.get('meshes') or doc.get('skins') or doc.get('animations'):
        raise ValueError('骨や動きが入る前の、形だけのGLBを指定してください。 / Give a GLB that has a shape only: no bones, no animation yet.')
    job.mkdir(parents=True, exist_ok=True)
    python = engine / 'venv/bin/python'
    normalized = source
    if pixal_front:
        normalized = job / 'mesh.glb'
        run_logged([python, root / 'tools/orient_pixal_input.py', source, normalized], job / 'orientation.log')
    rig = job / 'rigged.glb'
    run_logged([python, root / 'reference/rig_mesh.py', '--engine', engine,
                '--mesh', normalized, '--out', rig, '--seed', 1011], job / 'rig.log')
    if not glb_metadata(rig).get('skins'):
        raise ValueError('TokenRigの出力に骨がありません。絵の姿勢（腕と脚が体から離れているか）を見直してください。 / TokenRig returned no bones. Check the pose of the picture.')
    transfer = job / 'transfer'
    run_logged([python, root / 'tools/prepare_transfer.py', '--source', rig, '--out', transfer,
                '--reference', reference], job / 'transfer.log')
    final = glb_metadata(transfer / 'character/character.glb')
    if {a['name'] for a in final.get('animations', [])} != clips:
        raise ValueError('動きがそろっていません。 / The clips are not all there: ' + ', '.join(sorted(clips)))
    report = json.loads((transfer / 'result.json').read_text())
    if report['motion_sha256'] != hashlib.sha256(reference.read_bytes()).hexdigest():
        raise ValueError('動きの参照が、このフォルダーの物と一致しません。 / The motion reference does not match this folder.')
    return transfer


def wing_case(root, source, job, pixal_front=True, reference=None):
    """A winged shape: bones by rule (tools/wing_rig.py) instead of the learned rigger. No GPU, a few seconds.
    Leaves the same folder layout as run_case, so that the steps after it are the same."""
    import sys
    sys.path.insert(0, str(Path(root) / 'tools'))
    from wing_rig import rig
    root, source, job = Path(root), Path(source), Path(job)
    reference = Path(reference) if reference else root / 'motions/creature-motion.json'
    character = job / 'transfer' / 'character'
    character.mkdir(parents=True, exist_ok=True)
    report = rig(source, character / 'character.glb', reference, pixal_front)
    (character / 'wing-report.json').write_text(json.dumps(report, indent=2))
    (job / 'transfer' / 'result.json').write_text(json.dumps(dict(
        status='complete', rig='wings by rule', validation=dict(direction_gate_passed=None, numeric_gate_passed=None),
        motion_sha256=hashlib.sha256(reference.read_bytes()).hexdigest()), indent=2))
    print('翼の骨を入れました / wing bones are in:', {k: report[k] for k in ('height', 'wing_reach', 'clips')})
    return job / 'transfer'
