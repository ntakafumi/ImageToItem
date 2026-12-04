"""Write down what made a file: the picture that went in, the command, the programs (by SHA-256), the machine, the logs, what came out."""
import hashlib, json, os, platform, subprocess, sys, time, zipfile
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def sh(command):
    try:
        return subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30).stdout.strip()
    except Exception as error:
        return 'failed: ' + str(error)


def write(root, job, name, started, outputs, archive, picture_source=None, extra=None):
    """root: the Image2Item folder; job: the work folder; outputs: files that came out; archive: zip to add the record and every log to."""
    root, job = Path(root), Path(job)
    programs = {p.relative_to(root).as_posix(): sha(p) for d in ('tools', 'reference', 'motions') for p in sorted((root / d).rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix in ('.py', '.json', '.html')}
    record = dict(
        schema='image2item-run-record-v0', name=name,
        made_by='the programs listed under "programs", run by the command under "command"; no file was edited by hand or written by a language model',
        command=[sys.executable, *sys.argv], started_utc=started, finished_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        machine=dict(gpu=sh('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader'), cpu_count=os.cpu_count(),
                     platform=platform.platform(), python=sys.version.split()[0], hostname=platform.node(), colab=bool(os.environ.get('COLAB_RELEASE_TAG')), colab_release=os.environ.get('COLAB_RELEASE_TAG')),
        picture=None if picture_source is None else dict(path=str(picture_source), sha256=sha(picture_source), bytes=Path(picture_source).stat().st_size),
        prepared_picture=next((dict(path=p.relative_to(job).as_posix(), sha256=sha(p)) for p in sorted(job.glob('generated/model.svviews/input.png'))), None),
        outputs=[dict(name=Path(p).name, sha256=sha(p), bytes=Path(p).stat().st_size) for p in outputs if Path(p).is_file()],
        logs=[dict(name=p.relative_to(job).as_posix(), sha256=sha(p), bytes=p.stat().st_size) for p in sorted(job.rglob('*.log'))],
        reports=[dict(name=p.relative_to(job).as_posix(), sha256=sha(p)) for p in sorted(job.rglob('*.json')) if p.stat().st_size < 2_000_000 and 'svviews' not in p.parts],
        programs=programs, engine=dict(pixal3d_cli=sh('ls -la /content/image2item/pixal3d/build-sm89/trellis-cli 2>/dev/null'), pixal3d_commit=sh('git -C /content/image2item/pixal3d/pixal3d.cpp rev-parse HEAD 2>/dev/null || git -C /content/image2item/pixal3d rev-parse HEAD 2>/dev/null'),
                                   weights=sh('cd /content/image2item/pixal3d 2>/dev/null && find . -name "*.gguf" -printf "%s %p\\n" | sort -k2')),
        extra=extra or {})
    text = json.dumps(record, ensure_ascii=False, indent=1)
    (job / 'run-record.json').write_text(text)
    with zipfile.ZipFile(archive, 'a', zipfile.ZIP_DEFLATED) as z:
        z.writestr('record/run-record.json', text)
        for p in sorted(job.rglob('*.log')):
            z.write(p, 'record/logs/' + p.relative_to(job).as_posix())
        for p in sorted(job.rglob('*.json')):
            if p.stat().st_size < 2_000_000 and 'svviews' not in p.parts and p.name != 'run-record.json':
                z.write(p, 'record/reports/' + p.relative_to(job).as_posix())
    return record
