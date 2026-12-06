#!/usr/bin/env python3
"""What the model is made of: matte, glossy, metal — or left as the generator guessed.

The generator (Pixal3D) writes, beside the colours, how metallic and how rough each spot of the surface is. That guess is often wrong for a
drawing: a cucumber or a crow can come out as metal all over, and a metal shows only reflections, so it looks nearly black wherever there is
nothing bright around it to reflect. Here the maker of the picture says what it is, and the two values are rewritten to match.

  matte         cloth, plush, food, animals        no metal; not shinier than a set roughness
  glossy        plastic, candy, rubber, wet things no metal; smooth
  metal         a sword, a tin, a robot, a coin    metal where the generator saw metal; all over if it saw (almost) none
  as-generated  nothing is changed

Only the metallic-roughness texture (and the two factors) of the GLB change. Shape, colours, bones and animations are copied byte for byte.

  python3 tools/material.py --model name.glb --material matte            (rewrites name.glb; name.json gets a "material" entry if it is there)
  python3 tools/material.py --model name.glb --material metal --output other.glb
  python3 tools/material.py --model name.glb --measure                   (only says what is in the file)
"""
import argparse, hashlib, io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

CHOICES = ('matte', 'glossy', 'metal', 'as-generated')
MATTE_ROUGHNESS_FLOOR = 0.60      # matte: nothing shinier than this
GLOSSY_SCALE, GLOSSY_LOW, GLOSSY_HIGH = 0.5, 0.18, 0.45
METAL_ROUGHNESS_CEILING = 0.50    # metal: the metal parts are not duller than this
METAL_SEEN_SHARE = 0.20           # the generator "saw metal" when at least this share of the surface is metallic
FACTORS = dict(matte=(0.0, 0.8), glossy=(0.0, 0.3), metal=(1.0, 0.35))   # used when the GLB has no metallic-roughness texture
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def read(path):
    data = Path(path).read_bytes()
    if data[:4] != b'glTF':
        raise ValueError(f'{path}: GLB ではありません / not a GLB')
    size = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + size]), data[20 + size + 8:]


def write(path, gltf, views_bytes):
    """Every buffer view is written again in its order, 4-byte aligned; nothing but the replaced ones differs."""
    out = bytearray()
    for view, chunk in zip(gltf['bufferViews'], views_bytes):
        while len(out) % 4:
            out.append(0)
        view['buffer'], view['byteOffset'], view['byteLength'] = 0, len(out), len(chunk)
        out.extend(chunk)
    while len(out) % 4:
        out.append(0)
    gltf['buffers'] = [{'byteLength': len(out)}]
    text = json.dumps(gltf, separators=(',', ':'), ensure_ascii=False).encode()
    text += b' ' * ((4 - len(text) % 4) % 4)
    Path(path).write_bytes(b'glTF' + struct.pack('<II', 2, 12 + 8 + len(text) + 8 + len(out)) + struct.pack('<I', len(text)) + b'JSON' + text
                           + struct.pack('<I', len(out)) + b'BIN\0' + bytes(out))


def split(gltf, binary):
    return [bytes(binary[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]) for v in gltf['bufferViews']]


def uv_of(gltf, binary, material):
    """The texture coordinates of every vertex drawn with this material."""
    found = []
    for mesh in gltf.get('meshes', []):
        for prim in mesh['primitives']:
            if prim.get('material', 0) != material or 'TEXCOORD_0' not in prim['attributes']:
                continue
            a = gltf['accessors'][prim['attributes']['TEXCOORD_0']]
            if a['componentType'] != 5126 or 'bufferView' not in a:
                continue
            v = gltf['bufferViews'][a['bufferView']]
            start, stride = v.get('byteOffset', 0) + a.get('byteOffset', 0), v.get('byteStride') or 8
            raw = np.frombuffer(binary, np.uint8, count=stride * (a['count'] - 1) + 8, offset=start)
            found.append(np.lib.stride_tricks.as_strided(raw, (a['count'], 8), (stride, 1)).copy().view(np.float32).reshape(-1, 2))
    return np.concatenate(found) if found else np.zeros((0, 2), np.float32)


def on_surface(texture, uv):
    """The texture's values where the surface actually is (the rest of an atlas is unused padding)."""
    if not len(uv):
        return texture.reshape(-1, texture.shape[-1])
    h, w = texture.shape[:2]
    x = np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int)
    y = np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int)
    return texture[y, x]


def measure(gltf, binary, views=None):
    """Per material: how much of the surface is metal, and how rough it is (0..1)."""
    views = views or split(gltf, binary)
    rows = []
    for index, material in enumerate(gltf.get('materials', [])):
        pbr = material.get('pbrMetallicRoughness', {})
        mf, rf = float(pbr.get('metallicFactor', 1.0)), float(pbr.get('roughnessFactor', 1.0))
        row = dict(material=index, name=material.get('name'), metallic_factor=mf, roughness_factor=rf, has_texture='metallicRoughnessTexture' in pbr)
        if row['has_texture']:
            image = gltf['images'][gltf['textures'][pbr['metallicRoughnessTexture']['index']]['source']]
            pixels = np.asarray(Image.open(io.BytesIO(views[image['bufferView']])).convert('RGB'), np.float32) / 255
            s = on_surface(pixels, uv_of(gltf, binary, index))
            metal, rough = s[:, 2] * mf, s[:, 1] * rf
        else:
            metal, rough = np.array([mf]), np.array([rf])
        row.update(metal_mean=round(float(metal.mean()), 3), metal_share=round(float((metal > 0.5).mean()), 3), roughness_mean=round(float(rough.mean()), 3))
        rows.append(row)
    return rows


def summary(rows):
    if not rows:
        return dict(metal_share=0.0, metal_mean=0.0, roughness_mean=1.0)
    return {k: round(float(np.mean([r[k] for r in rows])), 3) for k in ('metal_share', 'metal_mean', 'roughness_mean')}


def apply(model, material='matte', output=None, info=None):
    """Rewrites the metallic and roughness values of `model` for the chosen material. Returns the record that is also put in the JSON."""
    if material not in CHOICES:
        raise ValueError('材質は ' + ' / '.join(CHOICES) + ' から選びます。 / material must be one of these.')
    model = Path(model)
    output = Path(output) if output else model
    gltf, binary = read(model)
    views = split(gltf, binary)
    before = measure(gltf, binary, views)
    record = dict(chosen=material, generated=summary(before), rule=None)
    if material == 'as-generated':
        record['rule'] = 'nothing changed'
        if output != model:
            output.write_bytes(model.read_bytes())
    else:
        done, rules = {}, []
        for index, mat in enumerate(gltf.get('materials', [])):
            pbr = mat.setdefault('pbrMetallicRoughness', {})
            if 'metallicRoughnessTexture' not in pbr:
                pbr['metallicFactor'], pbr['roughnessFactor'] = FACTORS[material]
                rules.append(f'material {index}: no texture, factors set to {FACTORS[material]}')
                continue
            mf, rf = float(pbr.get('metallicFactor', 1.0)), float(pbr.get('roughnessFactor', 1.0))
            image = gltf['images'][gltf['textures'][pbr['metallicRoughnessTexture']['index']]['source']]
            view = image['bufferView']
            if view in done:
                rules.append(f'material {index}: shares its texture with material {done[view]}')
            else:
                picture = Image.open(io.BytesIO(views[view]))
                mode = picture.mode if picture.mode in ('RGB', 'RGBA') else 'RGB'
                pixels = np.asarray(picture.convert(mode)).copy()
                rough, metal = pixels[..., 1].astype(np.float32) / 255 * rf, pixels[..., 2].astype(np.float32) / 255 * mf
                if material == 'matte':
                    metal[:] = 0
                    rough = np.maximum(rough, MATTE_ROUGHNESS_FLOOR)
                    rules.append(f'material {index}: metal removed, roughness not below {MATTE_ROUGHNESS_FLOOR}')
                elif material == 'glossy':
                    metal[:] = 0
                    rough = np.clip(rough * GLOSSY_SCALE, GLOSSY_LOW, GLOSSY_HIGH)
                    rules.append(f'material {index}: metal removed, roughness halved and kept in {GLOSSY_LOW}..{GLOSSY_HIGH}')
                else:
                    seen = before[index]['metal_share']
                    if seen >= METAL_SEEN_SHARE:
                        metal = (metal > 0.5).astype(np.float32)                 # the generator's own map of where the metal is
                        rules.append(f'material {index}: metal kept where the generator saw it ({seen:.0%} of the surface)')
                    else:
                        metal[:] = 1
                        rules.append(f'material {index}: the generator saw metal on only {seen:.0%} of the surface, so all of it is metal')
                    rough = np.where(metal > 0.5, np.minimum(rough, METAL_ROUGHNESS_CEILING), rough)
                pixels[..., 1] = np.clip(np.rint(rough * 255), 0, 255).astype(np.uint8)
                pixels[..., 2] = np.clip(np.rint(metal * 255), 0, 255).astype(np.uint8)
                packed = io.BytesIO()
                Image.fromarray(pixels, mode).save(packed, 'PNG', optimize=False)
                views[view] = packed.getvalue()
                image['mimeType'] = 'image/png'
                done[view] = index
            pbr['metallicFactor'], pbr['roughnessFactor'] = 1.0, 1.0            # the texture now says it all
        write(output, gltf, views)
        record['rule'] = '; '.join(rules)
    after_gltf, after_binary = read(output)
    record['result'] = summary(measure(after_gltf, after_binary))
    record['needs_reflections'] = record['result']['metal_share'] >= 0.05        # a viewer must give metal something to reflect
    record['model_sha256'] = hashlib.sha256(output.read_bytes()).hexdigest()
    if info:
        info = Path(info)
        if info.is_file():
            data = json.loads(info.read_text())
            data['material'] = {k: v for k, v in record.items() if k != 'model_sha256'}
            if 'model_sha256' in data:
                data['model_sha256'] = record['model_sha256']
            info.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return record


def say(record):
    g, r = record['generated'], record['result']
    print(f"材質 / material: {record['chosen']}")
    print(f"  生成モデルの判断 / as generated: 金属の面 metal {g['metal_share']:.0%}、ざらつき roughness {g['roughness_mean']:.2f}")
    print(f"  書き出した値 / written:          金属の面 metal {r['metal_share']:.0%}、ざらつき roughness {r['roughness_mean']:.2f}")
    if record['chosen'] == 'as-generated' and g['metal_share'] >= 0.5:
        print('  注意 / note: 面の半分以上が金属です。映り込みのない場所では黒っぽく見えます。金属でない物なら MATERIAL を matte か glossy にしてください。'
              ' / More than half of the surface is metal: it looks nearly black where there is nothing to reflect. If it is not metal, choose matte or glossy.')
    if record['chosen'] in ('matte', 'glossy') and r['metal_share'] > 0.01:
        print('  注意 / note: 金属が残っています / some metal is left')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--model', required=True)
    ap.add_argument('--material', choices=CHOICES, default='matte')
    ap.add_argument('--output')
    ap.add_argument('--json', help='the JSON beside the model (default: the same name with .json, if it exists)')
    ap.add_argument('--report', help='write the record here as JSON')
    ap.add_argument('--measure', action='store_true', help='only say what the file holds')
    a = ap.parse_args()
    if a.measure:
        gltf, binary = read(a.model)
        print(json.dumps(measure(gltf, binary), indent=1))
        return
    target = Path(a.output or a.model)
    record = apply(a.model, a.material, a.output, a.json or (target.with_suffix('.json') if target.with_suffix('.json').is_file() else None))
    say(record)
    if a.report:
        Path(a.report).write_text(json.dumps(record, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
