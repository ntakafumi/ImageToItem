"""Make the GLB of notebook 03's kind ready to be put down in a game: facing +Z, standing on y = 0 with its
middle over the origin, and as tall as asked (metres). Writes item.glb and item.json beside it.
Only the vertex positions, normals and tangents are rewritten; faces, UVs and the texture are left as they are."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
from pixal3d_refine import photo_paint as pp

EFFECTS = ('life', 'score', 'time', 'none')


def camera_yaw(views):
    """The turn about the vertical that brings the side the picture shows to face +Z. Pixal3D places the shape as it
    imagines it, which is often turned some tens of degrees from face-on; the camera it gives for the picture says by how much."""
    meta = json.loads((Path(views) / 'transforms.json').read_text())
    c = np.asarray(meta['frames'][0]['transform_matrix'], dtype=float)[:3, 3]
    perm, signs = pp.PIXAL3D_FRAME                       # view[i] = signs[i] * glb[perm[i]]
    glb = np.zeros(3)
    for i in range(3):
        glb[perm[i]] = signs[i] * c[i]
    if np.hypot(glb[0], glb[2]) < 1e-6:
        return 0.0
    return float(np.arctan2(-glb[0], glb[2]))


def finish(source, out, height=0.6, name='item', effect='none', value=0, from_pixal3d=True, picture=None, views=None, thicken='auto', level='auto', material=None):
    source, out = Path(source), Path(out)
    if not 0.05 <= float(height) <= 20:
        raise ValueError('高さは 0.05〜20 m で指定してください。 / Height must be 0.05 to 20 m.')
    if effect not in EFFECTS:
        raise ValueError('効果は ' + ' / '.join(EFFECTS) + ' のどれかです。 / effect must be one of these.')
    pp.read_glb(source)                                   # one mesh, one primitive, no node transform — or it is refused
    doc, blob = pp._split_glb(source.read_bytes())
    binary = bytearray(blob)
    attrs = doc['meshes'][0]['primitives'][0]['attributes']

    def view_of(kind, width):
        accessor = doc['accessors'][attrs[kind]]
        view = doc['bufferViews'][accessor['bufferView']]
        return accessor, np.ndarray((accessor['count'], width), dtype='<f4', buffer=binary,
                                    offset=view.get('byteOffset', 0) + accessor.get('byteOffset', 0),
                                    strides=(view.get('byteStride', 4 * width), 4))
    accessor, pos = view_of('POSITION', 3)
    yaw = None
    if views is not None and (Path(views) / 'transforms.json').is_file():
        yaw = camera_yaw(views)                           # turn the side the picture shows to +Z
        cos, sin = np.cos(yaw), np.sin(yaw)
        for kind, width in (('POSITION', 3), ('NORMAL', 3), ('TANGENT', 4)):
            if kind in attrs:
                v = view_of(kind, width)[1]
                x, z = v[:, 0].copy(), v[:, 2].copy()
                v[:, 0] = x * cos + z * sin
                v[:, 2] = -x * sin + z * cos
    elif from_pixal3d:                                    # no camera to go by: Pixal3D's front looks down -Z, so turn it half round
        for kind, width in (('POSITION', 3), ('NORMAL', 3), ('TANGENT', 4)):
            if kind in attrs:
                view_of(kind, width)[1][:, [0, 2]] *= -1
    # Size and middle go by the vertices the faces use: a GLB may carry a few that belong to no face.
    indices = doc['meshes'][0]['primitives'][0].get('indices')
    if indices is not None:
        ia = doc['accessors'][indices]; iv = doc['bufferViews'][ia['bufferView']]
        dt = {5121: '<u1', 5123: '<u2', 5125: '<u4'}[ia['componentType']]
        faces_all = np.frombuffer(binary, dtype=dt, count=ia['count'], offset=iv.get('byteOffset', 0) + ia.get('byteOffset', 0)).astype(np.int64).reshape(-1, 3)
        used = np.unique(faces_all); index_accessor = ia
    else:
        used = np.arange(len(pos)); index_accessor = None
    # A sheet-like shape sometimes comes out standing at an angle to the camera that drew it. Seen from above, find the way it is
    # thinnest; when it is a sheet (thinner than a fifth of its length) turn it so that its face looks straight down +Z.
    flat = pos[used][:, [0, 2]].astype(float); flat -= flat.mean(axis=0)
    values, vectors = np.linalg.eigh(np.cov(flat.T))
    squared = None
    if values[1] > 0 and np.sqrt(max(values[0], 0) / values[1]) < 0.2:
        normal = vectors[:, 0] * (1 if vectors[1, 0] >= 0 else -1)          # the sheet's normal, taken on the +Z side (the side already facing front)
        squared = float(np.arctan2(-normal[0], normal[1]))                   # turn about Y that takes it onto +Z
        if abs(squared) > np.radians(2):
            cos, sin = np.cos(squared), np.sin(squared)
            for kind, width in (('POSITION', 3), ('NORMAL', 3), ('TANGENT', 4)):
                if kind in attrs:
                    v = view_of(kind, width)[1]
                    x, z = v[:, 0].copy(), v[:, 2].copy()
                    v[:, 0] = x * cos + z * sin
                    v[:, 2] = -x * sin + z * cos
    # Level. A thing drawn as seen from a little above (so that its top shows) comes out leaning toward the camera by that much:
    # the generator takes the picture as seen from straight in front. 'auto' tries leaning it back or forward, up to 50 degrees,
    # and keeps the lean that makes the box around it smallest — a tin, a box or a plate then sits flat — but only when that
    # box is clearly smaller (by 6% or more) than as it came and the shape has a flat face leaning by about as much; a number leans it by that many degrees (back is positive); 0 leaves it.
    levelled = 0.0
    if level == 'auto':
        sample = pos[used][::max(1, len(used) // 40000)].astype(float)
        def box(degrees):
            c, s_ = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
            y, z = sample[:, 1] * c - sample[:, 2] * s_, sample[:, 1] * s_ + sample[:, 2] * c
            return float(np.ptp(sample[:, 0]) * np.ptp(y) * np.ptp(z))
        angles = np.arange(-50, 51)
        volumes = np.array([box(a) for a in angles])
        best = int(np.argmin(volumes))
        if abs(angles[best]) >= 4 and volumes[best] < 0.94 * box(0) and index_accessor is not None:
            # ... and only when the shape has a flat top or bottom that leans by about as much: where its up- and down-facing
            # triangles point, weighted by their area, has to peak near the same angle (a round body has no such peak there)
            tri = pos[faces_all].astype(float)
            normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); area = np.linalg.norm(normal, axis=1)
            normal /= np.maximum(area, 1e-20)[:, None]
            flat = np.abs(normal[:, 0]) < 0.25
            lean = np.degrees(np.arctan2(normal[flat, 2], np.abs(normal[flat, 1])))
            inside = np.abs(lean) < 50
            histogram, edges = np.histogram(lean[inside], bins=100, range=(-50, 50), weights=area[flat][inside])
            peak = int(histogram.argmax())
            if abs(abs(edges[peak] + 0.5) - abs(angles[best])) <= 7 and histogram[max(0, peak - 2):peak + 3].sum() >= 0.04 * area.sum():
                levelled = float(angles[best])
    elif level not in (None, '', 0, 0.0, '0'):
        levelled = float(level)
    if not -80 <= levelled <= 80:
        raise ValueError('傾きの直しは -80〜80 度で指定してください。 / The levelling angle must be -80 to 80 degrees.')
    if levelled:
        cos, sin = np.cos(np.radians(levelled)), np.sin(np.radians(levelled))
        for kind, width in (('POSITION', 3), ('NORMAL', 3), ('TANGENT', 4)):
            if kind in attrs:
                v = view_of(kind, width)[1]
                y, z = v[:, 1].copy(), v[:, 2].copy()
                v[:, 1] = y * cos - z * sin
                v[:, 2] = y * sin + z * cos
    # Thicker, front to back. One picture of a flat thing gives a flat shape: 'auto' brings a shape thinner than a quarter of
    # its smaller side up to 0.4 of that side; a number multiplies the depth by that much; 1 leaves it alone.
    low, high = pos[used].min(axis=0), pos[used].max(axis=0)
    depth, side = float(high[2] - low[2]), float(min(high[0] - low[0], high[1] - low[1]))
    factor = 1.0
    if thicken == 'auto':
        factor = 0.4 * side / depth if depth > 0 and depth < 0.25 * side else 1.0
    elif thicken not in (None, '', 1, 1.0, '1'):
        factor = float(thicken)
    if not 0.2 <= factor <= 12:
        raise ValueError('厚みの倍率は 0.2〜12 で指定してください。 / The thickening factor must be 0.2 to 12.')
    if abs(factor - 1) > 1e-3:
        middle = (low[2] + high[2]) / 2
        pos[:, 2] = (pos[:, 2] - middle) * factor + middle
        if 'NORMAL' in attrs:                                   # a surface stretched along Z turns its normals away from Z
            normals = view_of('NORMAL', 3)[1]
            normals[:, 2] /= factor
            normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-9)
    low, high = pos[used].min(axis=0), pos[used].max(axis=0)
    tall = float(high[1] - low[1])
    if not tall > 1e-6:
        raise ValueError('高さのない形です。 / The shape has no height.')
    scale = float(height) / tall
    pos -= np.array([(low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2], dtype='<f4')
    pos *= scale
    accessor['min'], accessor['max'] = pos.min(axis=0).tolist(), pos.max(axis=0).tolist()
    size = (pos[used].max(axis=0) - pos[used].min(axis=0)).astype(float)
    # Is it a sheet? Seen from above, how thin is it across its thinnest way compared with its longest.
    flat = pos[used][:, [0, 2]].astype(float); flat -= flat.mean(axis=0)
    spread = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(flat.T)), 0))
    thin = bool(spread[1] > 0 and spread[0] / spread[1] < 0.2 and min(size[0], size[2]) < 0.25 * size[1])
    doc.setdefault('asset', {}).setdefault('extras', {}).update(made_with='Image2Item', front='+Z', up='+Y', origin='bottom centre', metres=True)
    out.mkdir(parents=True, exist_ok=True)
    slug = ''.join(c if c.isalnum() or c in '-_' else '-' for c in str(name).strip()) or 'item'
    model = out / (slug + '.glb')
    model.write_bytes(pp._join_glb(doc, bytes(binary)))
    info = dict(schema='hakoniwa-item-v0', name=str(name), model=model.name, effect=effect, value=float(value),
                size=dict(width=round(float(size[0]), 4), height=round(float(size[1]), 4), depth=round(float(size[2]), 4)),
                radius=round(float(max(size[0], size[2]) / 2), 4), front='+Z', up='+Y', origin='bottom centre', units='metres',
                scale_applied=round(scale, 6), turned_to_front_degrees=None if yaw is None else round(float(np.degrees(yaw)), 1), sheet_squared_degrees=None if squared is None else round(float(np.degrees(squared)), 1), thin=thin, thickened_by=round(factor, 3), levelled_degrees=round(levelled, 1), model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
                material=material,
                source_glb_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                picture_sha256=hashlib.sha256(Path(picture).read_bytes()).hexdigest() if picture and Path(picture).is_file() else None)
    (out / (slug + '.json')).write_text(json.dumps(info, ensure_ascii=False, indent=2))
    if abs(factor - 1) > 1e-3:
        print(f'厚みを {factor:.2f} 倍にしました（奥行き {size[2]:.2f} m）。 / Thickened {factor:.2f} times (depth {size[2]:.2f} m).')
    if levelled:
        print(f'傾きを {levelled:.0f} 度直しました（上から見た絵は、その分だけ手前に傾いた形になります）。 / Levelled by {levelled:.0f} degrees (a picture seen from above gives a shape leaning by that much).')
    if thin:
        print('△ 薄い板のような形になりました。絵に厚みの手がかりが無い時に起こります。docs/REDRAW_PROMPTS.ja.md の文で、斜め上から見た絵に描き直すと立体になります。\n'
              '△ It came out as a thin sheet. This happens when the picture gives no clue to thickness. Redraw it seen a little from above (docs/REDRAW_PROMPTS.md).')
    return model, info


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, required=True); p.add_argument('--out', type=Path, required=True)
    p.add_argument('--height', type=float, default=0.6); p.add_argument('--name', default='item')
    p.add_argument('--effect', default='none', choices=EFFECTS); p.add_argument('--value', type=float, default=0)
    p.add_argument('--keep-front', action='store_true', help='the GLB already faces +Z (not from notebook 03)')
    p.add_argument('--thicken', default='auto'); p.add_argument('--level', default='auto'); p.add_argument('--picture', type=Path); p.add_argument('--views', type=Path, help='generated/model.svviews of the same run')
    a = p.parse_args()
    model, info = finish(a.model, a.out, a.height, a.name, a.effect, a.value, not a.keep_front, a.picture, a.views, a.thicken, a.level)
    print(json.dumps(info, ensure_ascii=False, indent=2)); print('OUTPUT', model)
