"""Look at a picture before any GPU time is spent on it, and say in plain words what may go wrong.
Nothing here stops the run: these are things to know, not rules. Works on the CPU in a second or two."""
from pathlib import Path
import argparse, json
import numpy as np
from PIL import Image, ImageOps


def subject_mask(image):
    """Where the subject is: by the alpha channel when the picture has one, else by how far a pixel is from the colour of the border."""
    rgba = np.asarray(image.convert('RGBA')).astype(np.float32)
    alpha = rgba[..., 3]
    if alpha.min() < 250:
        return alpha > 32, 'transparent', None
    rgb = rgba[..., :3]
    edge = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    ground = np.median(edge, axis=0)
    spread = float(edge.std(axis=0).max()) * 2   # how much the border varies: a scene or a pattern varies, a plain ground does not
    return np.abs(rgb - ground).max(axis=2) > 28, 'plain' if spread < 20 else 'busy', spread


def runs(row):
    """How many separate stretches of subject a row of pixels crosses (gaps narrower than 1% of the width are bridged)."""
    gap = max(2, len(row) // 100); count = 0; inside = False; empty = gap
    for value in row:
        if value:
            if not inside and empty >= gap: count += 1
            inside = True; empty = 0
        else:
            empty += 1
            if empty >= gap: inside = False
    return count


def check(path, kind='item'):
    image = ImageOps.exif_transpose(Image.open(path))
    width, height = image.size
    mask, ground, spread = subject_mask(image)
    # White eyes or a pale belly are part of the subject, not holes in it: only what joins the border is background.
    from PIL import ImageDraw
    padded = Image.fromarray(np.pad(mask, 1).astype(np.uint8) * 255).copy()
    ImageDraw.floodfill(padded, (0, 0), 128)
    mask = np.asarray(padded)[1:-1, 1:-1] != 128
    notes, good = [], []
    def note(ja, en): notes.append(dict(ja=ja, en=en))
    def fine(ja, en): good.append(dict(ja=ja, en=en))
    if min(width, height) < 512: note(f'絵が小さめです（{width}×{height}）。短い辺 1024 px 以上だと細部が残ります。', f'The picture is small ({width}x{height}). 1024 px or more on the short side keeps the detail.')
    else: fine(f'大きさ {width}×{height}', f'Size {width}x{height}')
    if ground == 'busy': note('背景に模様や景色があるようです。白一色か透明の背景だと、形がきれいに切り出されます。', 'The background seems to have a pattern or a scene. A plain white or transparent one is cut out more cleanly.')
    else: fine('背景は ' + ('透明' if ground == 'transparent' else '無地'), 'Background: ' + ground)
    if mask.sum() < 0.02 * mask.size:
        note('絵の中に物が見つかりません（背景と同じ色に見えます）。', 'No subject was found (it looks the same colour as the background).')
        return dict(picture=str(path), kind=kind, size=[width, height], background=ground, notes=notes, good=good, a_pose=None)
    ys, xs = np.where(mask)
    top, bottom, left, right = ys.min(), ys.max(), xs.min(), xs.max()
    tall, wide = bottom - top + 1, right - left + 1
    share = tall / height
    if share < 0.45: note(f'物が小さく写っています（高さの {share:.0%}）。画面の 7〜9 割を占めるように描くと細部が残ります。', f'The subject is small in the frame ({share:.0%} of the height). 70 to 90% keeps the detail.')
    else: fine(f'画面に占める高さ {share:.0%}', f'Fills {share:.0%} of the height')
    if min(top, height - 1 - bottom, left, width - 1 - right) <= 2: note('物が絵の端で切れています。全体が入るようにしてください。', 'The subject is cut by the edge of the picture. Let all of it be inside.')
    else: fine('全体が絵の中に入っています', 'All of it is inside the picture')
    box = mask[top:bottom + 1, left:right + 1]
    mirror = float((box == box[:, ::-1]).mean())
    result = dict(picture=str(path), kind=kind, size=[width, height], background=ground, fills=round(float(share), 3), symmetry=round(mirror, 3))
    if kind == 'enemy':
        if mirror < 0.8: note(f'左右があまり対称ではありません（{mirror:.0%}）。骨は「正面を向いて立つ姿」で入れるので、真正面の絵がいちばん確かです。', f'Left and right differ ({mirror:.0%}). Bones are fitted to a figure standing face-on: a front view is the surest.')
        else: fine(f'正面向き（左右の対称 {mirror:.0%}）', f'Front view (symmetry {mirror:.0%})')
        # Arms: somewhere between the shoulders and the hips, a row should cross arm – gap – body – gap – arm (3 stretches).
        rows = [runs(box[int(tall * f)]) for f in np.linspace(0.30, 0.68, 24)]
        arms = float(np.mean([r >= 3 for r in rows]))
        # Legs: near the ground a row should cross two stretches (two legs with a gap between).
        legs = float(np.mean([runs(box[int(tall * f)]) >= 2 for f in np.linspace(0.86, 0.97, 10)]))
        result.update(arms_apart=round(arms, 2), legs_apart=round(legs, 2), a_pose=bool(arms >= 0.25 and legs >= 0.3))
        if arms < 0.25: note('腕（または翼）が体から離れて見えません。A の形（腕を斜め下に開く）か T の形に描くと、腕に骨が入ります。体にくっついた腕は、体と一つのかたまりになります。', 'The arms (or wings) do not show apart from the body. Draw an A pose (arms out and down) or a T pose so that bones can be put in them. Arms against the body become one lump with it.')
        else: fine('腕が体から離れています', 'Arms are clear of the body')
        if legs < 0.3: note('脚が 2 本に分かれて見えません。脚の間にすき間があると、歩く動きがきれいに入ります。', 'The legs do not show as two. A gap between them lets the walk go in cleanly.')
        else: fine('脚が 2 本に分かれています', 'Two legs, apart')
        if wide / tall > 1.6: note('横にとても広い絵です。翼や腕を広げすぎると、体が小さく作られます。', 'Very wide. Arms or wings spread too far make the body come out small.')
    result.update(notes=notes, good=good)
    return result


def report(result, lang='ja'):
    lines = [('✔ ' + g[lang]) for g in result['good']] + [('△ ' + n[lang]) for n in result['notes']]
    if not result['notes']: lines.append('この絵は条件に合っています。' if lang == 'ja' else 'This picture meets the conditions.')
    return '\n'.join(lines)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('picture', type=Path); p.add_argument('--kind', default='item', choices=('item', 'enemy')); p.add_argument('--json', action='store_true')
    a = p.parse_args(); r = check(a.picture, a.kind)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else report(r, 'ja') + '\n\n' + report(r, 'en'))
