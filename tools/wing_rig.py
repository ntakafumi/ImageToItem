"""Bones by rule for a winged shape: a body and two wings of two bones each, and the wingbeat clips of the creature reference.

The learned rigger (TokenRig) looks for a two-legged figure with arms. Given a bird it may put no bones in the wings at all.
This needs no learning and no GPU: it finds where the body ends and the wings begin from the outline (a wing is where the shape,
going sideways, stops being tall), hangs each wing on a root bone at the shoulder and a second bone half-way along, and writes the
clips Idle, Flap, HopFlap and Fly. The legs get no bones: this is for things that hop with a beat of the wings, or fly.

Input: a static GLB as the picture-to-shape step leaves it (model.refined.glb). Output: a GLB with a skin and four clips."""
from pathlib import Path
import argparse, json, struct
import numpy as np
from pixal3d_refine import photo_paint as pp

CLIPS = (('Idle_preview', 'Flap_preview', 0.35), ('Flap_preview', 'Flap_preview', 1.0), ('HopFlap_preview', 'HopFlap_preview', 1.0), ('Fly_preview', 'Fly_preview', 1.0))


def smooth(low, high, value):
    t = np.clip((value - low) / max(high - low, 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def shoulders(points):
    """Half-width of the body on each side: going out from the middle, the first place where the shape is less than
    half as tall as the body is at its middle. Returns (x on the +X side, x on the -X side)."""
    x, y = points[:, 0], points[:, 1]
    edges = np.linspace(x.min(), x.max(), 81)
    tall = np.array([np.ptp(y[(x >= a) & (x < b)]) if ((x >= a) & (x < b)).any() else 0.0 for a, b in zip(edges[:-1], edges[1:])])
    mid = 0.5 * (edges[:-1] + edges[1:])
    centre = int(np.argmin(np.abs(mid)))
    full = np.median(tall[max(0, centre - 3):centre + 4])
    out = []
    for step in (1, -1):
        i = centre
        while 0 <= i + step < len(tall) and tall[i + step] >= 0.5 * full:
            i += step
        out.append(float(mid[i] + step * (edges[1] - edges[0]) / 2))
    return out[0], out[1]


def rig(source, output, reference, from_pixal3d=True):
    source, output = Path(source), Path(output)
    pp.read_glb(source)
    doc, blob = pp._split_glb(source.read_bytes())
    binary = bytearray(blob)
    prim = doc['meshes'][0]['primitives'][0]
    attrs = prim['attributes']

    def view_of(kind, width):
        accessor = doc['accessors'][attrs[kind]]
        view = doc['bufferViews'][accessor['bufferView']]
        return accessor, np.ndarray((accessor['count'], width), dtype='<f4', buffer=binary,
                                    offset=view.get('byteOffset', 0) + accessor.get('byteOffset', 0), strides=(view.get('byteStride', 4 * width), 4))
    accessor, pos = view_of('POSITION', 3)
    if from_pixal3d:
        for kind, width in (('POSITION', 3), ('NORMAL', 3), ('TANGENT', 4)):
            if kind in attrs:
                view_of(kind, width)[1][:, [0, 2]] *= -1
    ia = doc['accessors'][prim['indices']]; iv = doc['bufferViews'][ia['bufferView']]
    used = np.unique(np.frombuffer(binary, dtype={5121: '<u1', 5123: '<u2', 5125: '<u4'}[ia['componentType']], count=ia['count'], offset=iv.get('byteOffset', 0) + ia.get('byteOffset', 0)))
    low, high = pos[used].min(axis=0), pos[used].max(axis=0)
    pos -= np.array([(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2], dtype='<f4')      # feet on the ground, middle over the origin
    accessor['min'], accessor['max'] = pos.min(axis=0).tolist(), pos.max(axis=0).tolist()
    body = pos[used]
    height = float(body[:, 1].max())
    left_x, right_x = shoulders(body)
    wings = {}
    for side, sx, sign in (('L', left_x, 1), ('R', right_x, -1)):
        beyond = body[sign * (body[:, 0] - sx) > 0]
        if len(beyond) < 50:
            raise ValueError('翼が見つかりません（横へ広がった部分がありません）。 / No wings found: nothing spreads to the sides.')
        reach = float(np.abs(beyond[:, 0] - sx).max())
        near = beyond[np.abs(beyond[:, 0] - sx) < 0.2 * reach]
        wings[side] = dict(x=sx, sign=sign, reach=reach, y=float(np.median(near[:, 1])), z=float(np.median(near[:, 2])))
    if min(w['reach'] for w in wings.values()) < 0.08 * height:
        raise ValueError('翼が短すぎます。翼を肩の高さから横へ広げて描いてください。 / The wings are too short: draw them spread to the sides from the shoulders.')

    # bones: 0 root, 1 body, 2 wing.L, 3 wing.L.tip, 4 wing.R, 5 wing.R.tip
    names = ['root', 'body', 'wing.L', 'wing.L.tip', 'wing.R', 'wing.R.tip']
    hip = np.array([0, 0.45 * height, 0.0])
    world = [np.zeros(3), hip]
    for side in 'LR':
        w = wings[side]
        world += [np.array([w['x'], w['y'], w['z']]), np.array([w['x'] + w['sign'] * 0.5 * w['reach'], w['y'], w['z']])]
    parent = [-1, 0, 1, 2, 1, 4]
    weights = np.zeros((len(pos), 4), '<f4'); joints = np.zeros((len(pos), 4), '<u1'); weights[:, 0] = 1; joints[:, 0] = 1
    for k, side in enumerate('LR'):
        w = wings[side]
        along = w['sign'] * (pos[:, 0] - w['x']) / w['reach']
        on = along > 0
        tip = smooth(0.38, 0.62, along[on]); root = smooth(0.0, 0.14, along[on]) * (1 - tip)
        weights[on] = np.stack([1 - root - tip, root, tip, np.zeros(on.sum())], axis=1)
        joints[on] = np.array([1, 2 + 2 * k, 3 + 2 * k, 0], '<u1')
    inverse = np.tile(np.eye(4, dtype='<f4'), (6, 1, 1))
    for i in range(6):
        inverse[i, 3, :3] = -world[i]                      # column-major: translation in the last column -> last row of the transposed layout
    # clips from the reference: the arm directions are the wingbeat; the body's rise is the hop
    ref = json.loads(Path(reference).read_text()); unit = height / ref['target_height']

    def beat(direction, sign):                              # angle of a wing above level, from a unit direction
        return float(np.arctan2(direction[1], sign * direction[0]))

    def about_z(angle):
        return [0.0, 0.0, float(np.sin(angle / 2)), float(np.cos(angle / 2))]
    animations = []
    for name, source_clip, amount in CLIPS:
        clip = ref['clips'][source_clip]; frames = clip['frames']; n = len(frames)
        times = np.linspace(0, clip['duration'], n).astype('<f4')
        rise = np.array([f['body_translation'][1] for f in frames]); rise = (rise - rise.min()) * unit * (1.0 if amount == 1.0 else 0.0)
        tracks = {('root', 'translation'): np.stack([np.zeros(n), rise, np.zeros(n)], axis=1).astype('<f4')}
        for side, sign, base in (('left', 1, 2), ('right', -1, 4)):
            arm = np.array([beat(f[f'{side}_arm'], sign) for f in frames]); fore = np.array([beat(f[f'{side}_forearm'], sign) for f in frames])
            mean = arm.mean(); arm = mean * amount + (arm - mean) * amount; fore = fore.mean() * amount + (fore - fore.mean()) * amount
            tracks[(names[base], 'rotation')] = np.array([about_z(sign * a) for a in arm], '<f4')
            tracks[(names[base + 1], 'rotation')] = np.array([about_z(sign * (b - a)) for a, b in zip(arm, fore)], '<f4')
        animations.append((name, times, tracks))

    # write: new accessors and buffer views are appended; the mesh gets JOINTS_0 / WEIGHTS_0 and a skin
    def add(data, kind, component, target=None, bounds=False):
        nonlocal binary
        raw = np.ascontiguousarray(data).tobytes()
        binary += b'\0' * (-len(binary) % 4)
        view = dict(buffer=0, byteOffset=len(binary), byteLength=len(raw))
        if target: view['target'] = target
        binary += raw
        doc['bufferViews'].append(view)
        acc = dict(bufferView=len(doc['bufferViews']) - 1, componentType=component, count=len(data), type=kind)
        if bounds: acc['min'], acc['max'] = [float(np.min(data))], [float(np.max(data))]
        doc['accessors'].append(acc)
        return len(doc['accessors']) - 1
    attrs['JOINTS_0'] = add(joints, 'VEC4', 5121, 34962); attrs['WEIGHTS_0'] = add(weights, 'VEC4', 5126, 34962)
    mesh_node = next(i for i, node in enumerate(doc['nodes']) if 'mesh' in node)
    first = len(doc['nodes'])
    for i, name in enumerate(names):
        local = world[i] - (world[parent[i]] if parent[i] >= 0 else 0)
        doc['nodes'].append(dict(name=name, translation=[float(v) for v in local]))
    for i, p in enumerate(parent):
        if p >= 0: doc['nodes'][first + p].setdefault('children', []).append(first + i)
    doc['skins'] = [dict(joints=[first + i for i in range(6)], skeleton=first, inverseBindMatrices=add(inverse.reshape(6, 16), 'MAT4', 5126))]
    doc['nodes'][mesh_node]['skin'] = 0
    scene = doc['scenes'][doc.get('scene', 0)]; scene['nodes'] = list(scene['nodes']) + [first]
    doc['animations'] = []
    for name, times, tracks in animations:
        t = add(times, 'SCALAR', 5126, bounds=True); samplers, channels = [], []
        for (bone, path), values in tracks.items():
            samplers.append(dict(input=t, output=add(values, 'VEC3' if path == 'translation' else 'VEC4', 5126), interpolation='LINEAR'))
            channels.append(dict(sampler=len(samplers) - 1, target=dict(node=first + names.index(bone), path=path)))
        doc['animations'].append(dict(name=name, samplers=samplers, channels=channels))
    doc['buffers'][0]['byteLength'] = len(binary)
    doc.setdefault('asset', {}).setdefault('extras', {}).update(made_with='Image2Item wing_rig', motion_attribution=ref.get('attribution'), motion_license='CC-BY-4.0')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(pp._join_glb(doc, bytes(binary)))
    report = dict(height=height, shoulders=[left_x, right_x], wing_reach=[wings['L']['reach'], wings['R']['reach']], wing_height=[wings['L']['y'], wings['R']['y']],
                  vertices_on_wings=int((weights[:, 0] < 0.999).sum()), clips={name: round(float(times[-1]), 3) for name, times, _ in animations})
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, required=True); p.add_argument('--out', type=Path, required=True)
    p.add_argument('--reference', type=Path, default=Path(__file__).resolve().parents[1] / 'motions/creature-motion.json')
    p.add_argument('--keep-front', action='store_true')
    a = p.parse_args(); print(json.dumps(rig(a.model, a.out, a.reference, not a.keep_front), indent=2))
