#!/usr/bin/env python3
"""The material step of the samples, with a record of what was run.

The four samples were first made on Colab (run-record.json beside this record) before Image2Item had the MATERIAL setting. Their shapes were
not made again: the material step was run on what those runs left, on a CPU, by the same programs the notebooks call.

  item   — from the run's model.refined.glb: set_material, then finish (the notebook's steps 3-end and 4). It is run twice: once with
           "as-generated", whose GLB must come out with the hash of the published one, and once with the chosen material.
  final  — on the finished GLB of an enemy: tools/material.py. (For the rule-based wing bones this was checked to give the same file,
           byte for byte, as choosing the material before the bones.)

  python3 docs/runs/jobs/material_job.py item  <name> <run folder with model.refined.glb and record/reports/generated/model.svviews> <picture> <height> <effect> <value> <material> <out>
  python3 docs/runs/jobs/material_job.py final <name> <name.glb> <name.json> <material> <out>
"""
import hashlib, json, platform, shutil, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
PROGRAMS = ['tools/material.py', 'tools/colab_runtime.py', 'tools/finish_item.py', 'docs/runs/jobs/material_job.py']


def base(kind, name, material):
    return dict(schema='image2item-material-record-v0', name=name, kind=kind, material=material,
                made_by='the programs listed under "programs", run by the command under "command"; no file was edited by hand or written by a language model',
                command=[sys.executable, *sys.argv], started_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                machine=dict(platform=platform.platform(), python=platform.python_version(), gpu=None, note='CPU only: the shape was not made again'),
                programs={p: sha(ROOT / p) for p in PROGRAMS})


def item(name, run, picture, height, effect, value, material, out):
    from colab_runtime import set_material, material_of
    from finish_item import finish
    run, out = Path(run), Path(out)
    record = base('item', name, material)
    record['input'] = dict(refined_glb_sha256=sha(run / 'model.refined.glb'), picture_sha256=sha(picture))
    made = {}
    for choice in ('as-generated', material):
        job = out / 'work' / choice
        shutil.rmtree(job, ignore_errors=True)
        (job / 'refined').mkdir(parents=True); (job / 'generated').mkdir()
        shutil.copy2(run / 'model.refined.glb', job / 'refined/model.refined.glb')
        shutil.copytree(run / 'record/reports/generated/model.svviews', job / 'generated/model.svviews')
        set_material(ROOT, job / 'refined', job, choice)
        model, info = finish(job / 'refined/model.refined.glb', job / 'item', float(height), name, effect, float(value), picture=Path(picture),
                             views=job / 'generated/model.svviews', material=material_of(job))
        made[choice] = (model, info, job)
    record['as_generated_glb_sha256'] = sha(made['as-generated'][0])
    model, info, job = made[material]
    shutil.copy2(model, out / model.name); shutil.copy2(model.with_suffix('.json'), out / model.with_suffix('.json').name)
    shutil.copy2(job / 'material.log', out / 'material.log')
    record['outputs'] = [dict(name=model.name, sha256=sha(model), bytes=model.stat().st_size), dict(name=model.with_suffix('.json').name, sha256=sha(model.with_suffix('.json')))]
    record['material_record'] = info['material']
    return record, out


def final(name, glb, info, material, out):
    import contextlib, io
    from material import apply, say
    glb, info, out = Path(glb), Path(info), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    record = base('finished GLB', name, material)
    record['input'] = dict(glb_sha256=sha(glb), json_sha256=sha(info))
    shutil.copy2(info, out / info.name)
    result = apply(glb, material, out / glb.name, out / info.name)
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        say(result); print('rule:', result['rule'])
    (out / 'material.log').write_text(text.getvalue()); print(text.getvalue())
    record['outputs'] = [dict(name=glb.name, sha256=sha(out / glb.name), bytes=(out / glb.name).stat().st_size), dict(name=info.name, sha256=sha(out / info.name))]
    record['material_record'] = {k: v for k, v in result.items() if k != 'model_sha256'}
    return record, out


if __name__ == '__main__':
    record, out = item(*sys.argv[2:]) if sys.argv[1] == 'item' else final(*sys.argv[2:])
    record['finished_utc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    (Path(out) / 'material-record.json').write_text(json.dumps(record, ensure_ascii=False, indent=2))
    print('RECORD', Path(out) / 'material-record.json')
