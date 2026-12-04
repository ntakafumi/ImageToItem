"""Read the Shiitakemu clips of the game (GLB, bones and animation only) and write them as a motion reference:
for every frame, the direction each limb points in and how the trunk is turned. No mesh, no texture and no bone
length is written, so the reference carries the movement and nothing of the character's shape."""
from pathlib import Path
import json, struct, hashlib, sys
import numpy as np
from scipy.spatial.transform import Rotation, Slerp

CT = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

class Doc:
    def __init__(self, path):
        b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]
        self.j = json.loads(b[20:20 + n]); self.bin = b[20 + n + 8:]; self.sha = hashlib.sha256(b).hexdigest()
        self.nodes = self.j['nodes']; self.parent = {c: i for i, nd in enumerate(self.nodes) for c in nd.get('children', [])}
        self.name = {nd.get('name'): i for i, nd in enumerate(self.nodes)}
    def acc(self, i):
        a = self.j['accessors'][i]; v = self.j['bufferViews'][a['bufferView']]; k = NC[a['type']]
        dt = np.dtype('<' + CT[a['componentType']]); off = v.get('byteOffset', 0) + a.get('byteOffset', 0); stride = v.get('byteStride') or dt.itemsize * k
        raw = np.frombuffer(self.bin, np.uint8, count=stride * (a['count'] - 1) + dt.itemsize * k, offset=off)
        out = np.lib.stride_tricks.as_strided(raw, (a['count'], dt.itemsize * k), (stride, 1)).copy().view(dt).reshape(a['count'], k).astype(float)
        return out
    def local(self, i, over):
        nd = self.nodes[i]; t = over.get((i, 'translation'), nd.get('translation', [0, 0, 0])); r = over.get((i, 'rotation'), nd.get('rotation', [0, 0, 0, 1])); s = over.get((i, 'scale'), nd.get('scale', [1, 1, 1]))
        m = np.eye(4); m[:3, :3] = Rotation.from_quat(r).as_matrix() * np.array(s); m[:3, 3] = t; return m
    def world(self, over={}):
        out = {}
        def get(i):
            if i not in out: out[i] = (get(self.parent[i]) if i in self.parent else np.eye(4)) @ self.local(i, over)
            return out[i]
        for i in range(len(self.nodes)): get(i)
        return out
    def sample(self, anim, t):
        over = {}
        for ch in anim['channels']:
            path = ch['target']['path']
            if path == 'weights' or 'node' not in ch['target']: continue
            s = anim['samplers'][ch['sampler']]; times = self.acc(s['input'])[:, 0]; vals = self.acc(s['output']); mode = s.get('interpolation', 'LINEAR')
            if mode == 'CUBICSPLINE': vals = vals.reshape(len(times), 3, -1)[:, 1]
            if len(times) == 1 or t <= times[0]: v = vals[0]
            elif t >= times[-1]: v = vals[-1]
            else:
                k = int(np.searchsorted(times, t) - 1); u = (t - times[k]) / (times[k + 1] - times[k])
                if mode == 'STEP': v = vals[k]
                elif path == 'rotation': v = Slerp([0, 1], Rotation.from_quat([vals[k], vals[k + 1]]))(u).as_quat()
                else: v = vals[k] * (1 - u) + vals[k + 1] * u
            over[(ch['target']['node'], path)] = list(v)
        return over

def rot(m):
    u, _, v = np.linalg.svd(m[:3, :3]); r = u @ v
    if np.linalg.det(r) < 0: u[:, -1] *= -1; r = u @ v
    return r
unit = lambda v: (v / np.linalg.norm(v)).tolist()

def frames_of(doc, clip, fps=30, arms='arms'):
    """arms='arms': the arm bones give the arm directions. arms='wings': the wing bones do, so that a character
    whose wings are its arms beats them as the winged Shiitakemu beats its wings."""
    anim = next(a for a in doc.j['animations'] if a['name'] == clip)
    dur = max(doc.j['accessors'][s['input']]['max'][0] for s in anim['samplers']); n = max(2, int(round(dur * fps)) + 1)
    N = doc.name; rest = doc.world(); out = []
    for t in np.linspace(0, dur, n):
        w = doc.world(doc.sample(anim, float(t))); p = lambda nm: w[N[nm]][:3, 3]; f = {}
        for side, S in (('left', 'L'), ('right', 'R')):
            f[f'{side}_thigh'] = unit(p(f'shin.{S}') - p(f'thigh.{S}')); f[f'{side}_knee'] = unit(p(f'foot.{S}') - p(f'shin.{S}'))
            # A foot has no child bone: its direction is the way the bone itself points (its own Y axis, as Blender writes bones).
            f[f'{side}_foot'] = unit(w[N[f'foot.{S}']][:3, 1])
            if arms == 'wings':
                # (the wing and its root sit at one point: the way the wing points is the bone's own Y axis)
                f[f'{side}_arm'] = unit(w[N[f'wing.{S}']][:3, 1]); f[f'{side}_forearm'] = f[f'{side}_arm']
            else:
                f[f'{side}_arm'] = unit(p(f'forearm.{S}') - p(f'upper_arm.{S}')); f[f'{side}_forearm'] = unit(p(f'hand.{S}') - p(f'forearm.{S}'))
        R = lambda nm: rot(w[N[nm]])
        # The Shiitakemu has a pelvis, a spine and a head. The reference format also names a chest and a neck:
        # the chest follows the spine and the neck follows the head.
        f['orientation'] = {k: R(b).tolist() for k, b in (('pelvis', 'pelvis'), ('spine', 'spine'), ('chest', 'spine'), ('neck', 'head'), ('head', 'head'))}
        f['_pelvis'] = (p('pelvis') - rest[N['pelvis']][:3, 3]).tolist(); f['_root'] = (p('root') - rest[N['root']][:3, 3]).tolist()
        out.append(f)
    return dur, out

if __name__ == '__main__':
    d = Doc(sys.argv[1]); w = d.world(); N = d.name
    for b in ['root', 'pelvis', 'head', 'upper_arm.L', 'hand.L', 'foot.L', 'foot.R', 'wing.L', 'wing.L_root']:
        if b in N: print(b, np.round(w[N[b]][:3, 3], 3), 'Y axis', np.round(w[N[b]][:3, 1], 2))
    for clip in sys.argv[2:]:
        dur, fr = frames_of(d, clip); P = np.array([f['_pelvis'] for f in fr]); Rt = np.array([f['_root'] for f in fr])
        print(clip, 'dur', round(dur, 3), 'frames', len(fr), 'pelvis y', np.round([P[:, 1].min(), P[:, 1].max()], 3), 'pelvis xz', np.round(np.abs(P[:, [0, 2]]).max(0), 3), 'root y', np.round([Rt[:, 1].min(), Rt[:, 1].max()], 3), 'root xz', np.round(np.abs(Rt[:, [0, 2]]).max(0), 3))
        print('   f0 left_arm', np.round(fr[0]['left_arm'], 2), 'left_thigh', np.round(fr[0]['left_thigh'], 2), 'left_foot', np.round(fr[0]['left_foot'], 2))
