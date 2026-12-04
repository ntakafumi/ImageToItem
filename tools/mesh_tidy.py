"""Turn every triangle of a generated shape to face outward, and give it smooth normals.

A lighter mesh (--decim) comes out of the generator with about a third of its triangles wound the wrong way round.
A viewer that draws one side only shows holes there, lighting comes out in dark flecks, and anything that asks
"does this spot face the camera" (the painting steps) gets the wrong answer facet by facet.

The shared edges of such a mesh do not say enough (it falls into tens of thousands of pieces), so the test is
by sight: the shape is looked at from 26 directions, and a triangle that is the nearest thing at some pixel has
to face that way. Triangles nothing can see are left as they are. Then the normals are recomputed across the
shared positions, and small bits floating apart from the body are taken out of the list of triangles.
Positions, texture coordinates and the texture are not touched, and the file keeps its size. numpy + scipy."""
from pathlib import Path
import argparse, json
import numpy as np
from pixal3d_refine import photo_paint as pp


def welded(positions, faces, digits=6):
    _, index = np.unique(np.round(positions, digits), axis=0, return_inverse=True)
    return index.ravel()[faces]


def directions():
    d = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)], dtype=np.float64)
    return d / np.linalg.norm(d, axis=1, keepdims=True)


def flips(positions, faces, pixels=768):
    """For each triangle, whether to turn it round. Returns (flip, report)."""
    used = np.unique(faces)
    centre = (positions[used].max(axis=0) + positions[used].min(axis=0)) / 2
    p = positions.astype(np.float64) - centre
    radius = np.linalg.norm(p[used], axis=1).max() * 1.02
    tri = p[faces]
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-20)
    vote = np.zeros(len(faces))
    for d in directions():                                             # an eye far away along d, looking back at the centre
        side = np.cross(d, (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)); side /= np.linalg.norm(side)
        up = np.cross(side, d)
        xy = np.stack([p @ side, p @ up], axis=1) / radius * (pixels / 2) + pixels / 2
        depth = -(p @ d)                                               # smaller = nearer the eye
        face_of, _ = pp.rasterize(xy[faces], depth[faces], (pixels, pixels))
        seen, count = np.unique(face_of[face_of >= 0], return_counts=True)
        vote[seen] += count * (normal[seen] @ d)                       # facing the eye: positive
    flip = vote < 0
    return flip, dict(triangles=int(len(faces)), turned=int(flip.sum()), seen_from_outside=int((vote != 0).sum()))


def floaters(positions, faces, cells=72, small=0.01):
    """Which triangles belong to small bits floating apart from the body. The generator sometimes leaves a crumb in the
    air behind the shape. The triangles of such a mesh hardly share edges, so "apart" is judged in space: the shape is
    put in a grid of cells, cells that touch (corners count, with one cell of slack) form a lump, and a lump holding
    less than `small` of the surface is a floater. A part joined to the body by anything, however thin, stays."""
    from scipy.ndimage import label, binary_dilation
    used = np.unique(faces)
    low, high = positions[used].min(axis=0), positions[used].max(axis=0)
    step = float((high - low).max()) / cells
    centre = positions[faces].astype(np.float64).mean(axis=1)
    cell = np.clip(((centre - low) / step).astype(np.int64) + 2, 0, cells + 4)
    grid = np.zeros((cells + 6,) * 3, dtype=bool)
    grid[cell[:, 0], cell[:, 1], cell[:, 2]] = True
    lumps, count = label(binary_dilation(grid, structure=np.ones((3, 3, 3), dtype=bool)), structure=np.ones((3, 3, 3), dtype=bool))
    of_face = lumps[cell[:, 0], cell[:, 1], cell[:, 2]]
    tri = positions[faces].astype(np.float64)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    share = np.bincount(of_face, weights=area, minlength=count + 1) / max(area.sum(), 1e-20)
    drop = share[of_face] < small
    return drop, dict(lumps=int(count), floating_bits_removed=int(len(np.unique(of_face[drop]))), triangles_removed=int(drop.sum()))


def smooth_normals(positions, faces, digits=6):
    w = welded(positions, faces, digits)
    p = positions[faces].astype(np.float64)
    fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])                # length = twice the area, so large triangles count for more
    total = np.zeros((int(w.max()) + 1, 3))
    for corner in range(3):
        np.add.at(total, w[:, corner], fn)
    total /= np.maximum(np.linalg.norm(total, axis=1, keepdims=True), 1e-20)
    normals = np.zeros((len(positions), 3), dtype=np.float32); normals[:, 1] = 1
    normals[faces] = total[w]
    return normals


def run(model, output=None):
    model = Path(model); output = Path(output or model)
    doc, binary = pp._split_glb(model.read_bytes()); binary = bytearray(binary)
    report = dict(primitives=[])
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            if prim.get('mode', 4) != 4 or 'indices' not in prim: continue
            positions = pp._accessor(doc, bytes(binary), prim['attributes']['POSITION']).astype(np.float32)
            index_accessor = doc['accessors'][prim['indices']]
            indices = pp._accessor(doc, bytes(binary), prim['indices']).reshape(-1, 3).astype(np.int64)
            flip, r = flips(positions, indices)
            indices[flip] = indices[flip][:, ::-1]
            drop, r2 = floaters(positions, indices); r.update(r2)
            if drop.any():                                          # kept triangles first; the accessor is then told the shorter count (the file keeps its size)
                indices = np.concatenate([indices[~drop], indices[drop]])
                index_accessor['count'] = int((~drop).sum()) * 3
                kept = indices[:(~drop).sum()]
            else:
                kept = indices
            view = doc['bufferViews'][index_accessor['bufferView']]
            at = view.get('byteOffset', 0) + index_accessor.get('byteOffset', 0)
            raw = indices.astype({5125: '<u4', 5123: '<u2', 5121: 'u1'}[index_accessor['componentType']]).tobytes()
            binary[at:at + len(raw)] = raw
            if 'NORMAL' in prim['attributes']:
                accessor = doc['accessors'][prim['attributes']['NORMAL']]
                view = doc['bufferViews'][accessor['bufferView']]
                at = view.get('byteOffset', 0) + accessor.get('byteOffset', 0)
                raw = smooth_normals(positions, kept).astype('<f4').tobytes()
                binary[at:at + len(raw)] = raw
            report['primitives'].append(r)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(pp._join_glb(doc, bytes(binary)))
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, required=True); p.add_argument('--output', type=Path)
    a = p.parse_args(); print(json.dumps(run(a.model, a.output), indent=2), flush=True)
