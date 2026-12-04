"""Build motions/creature-motion.json from the game's Shiitakemu GLBs (read only). Run by the author; the GLBs are not distributed."""
from pathlib import Path
import json, sys, hashlib
import numpy as np
from extract_ref import Doc, frames_of

SRC = Path(sys.argv[1]); OUT = Path(sys.argv[2]); HEIGHT = 0.38; TARGET = 2.2; K = TARGET / HEIGHT
docs = {n: Doc(SRC / f'{n}.glb') for n in ('normal', 'hop', 'fly')}
PLAN = [  # name, file, clip in the game, arms from, speed the game moves it at (m/s for a character 2.2 units tall, as the Taka reference)
    ('Idle_preview', 'normal', 'Idle', 'arms', 0.0), ('Walk_preview', 'normal', 'Walk', 'arms', 0.8), ('Hop_preview', 'normal', 'Hop', 'arms', 1.0),
    ('Flap_preview', 'fly', 'Wing_Flap', 'wings', 0.0), ('HopFlap_preview', 'hop', 'Hop_Flap', 'wings', 1.0), ('Fly_preview', 'fly', 'Fly', 'wings', 1.6)]
GAIN, REST, LAG = 1.6, 8.0, 2   # wingbeat: how much wider than the game's, the angle the wing rests at above level (degrees), frames the tip trails by

def beat(frames):
    """The winged Shiitakemu carries small wings on its back that swing forwards and backwards. A character whose wings
    are its arms should beat them up and down. So the swing is kept — its timing and its size — and turned to rise and fall."""
    swing = [{s: np.degrees(np.arctan2(f[f'{s}_arm'][2], abs(f[f'{s}_arm'][0]))) for s in ('left', 'right')} for f in frames]; n = len(frames)
    for i, f in enumerate(frames):
        for s, sign in (('left', 1), ('right', -1)):
            a = np.radians(REST + GAIN * swing[i][s]); b = np.radians(REST + GAIN * 1.25 * swing[(i - LAG) % n][s])
            f[f'{s}_arm'] = [sign * float(np.cos(a)), float(np.sin(a)), 0.0]; f[f'{s}_forearm'] = [sign * float(np.cos(b)), float(np.sin(b)), 0.0]

clips = {}
for name, file, clip, arms, speed in PLAN:
    dur, frames = frames_of(docs[file], clip, arms=arms)
    if arms == 'wings': beat(frames)
    for f in frames: f['body_translation'] = [round(v * K, 6) for v in f.pop('_root')]; f.pop('_pelvis')
    clips[name] = dict(duration=dur, frames=frames, game_speed=speed, game_rate=1.0, reference_speed=speed, flight_duration=None, flight_samples=None, source_runtime=f'authored clip {clip} ({file}.glb)')
ref = dict(schema='taka-game-reference/2', title='Shiitakemu game clip direction transfer', attribution='Shiitakemu game-motion reference by Takafumi Nakanishi', license='CC-BY-4.0', source_model_sha256=docs['normal'].sha, source_model_height=HEIGHT, target_height=TARGET, global_amplitude=1.0, geometry_included=False,
           physics=None, source_files={f'assets/characters/shiitakemu/{n}.glb': d.sha for n, d in docs.items()}, clips=clips,
           gait_profile=dict(mode='creature', walk_speed=0.8, hop_speed=1.0, fly_speed=1.6),
           notes='Limb directions and trunk turns only. Wing clips (Flap, HopFlap, Fly): arm directions are the wingbeat, turned from the fore-and-aft swing of the game to rise and fall.')
OUT.write_text(json.dumps(ref, separators=(',', ':')))
print(OUT, OUT.stat().st_size, hashlib.sha256(OUT.read_bytes()).hexdigest(), {k: (round(c['duration'], 3), len(c['frames'])) for k, c in clips.items()})
