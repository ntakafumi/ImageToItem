"""Give the side the picture does not show the colours of the side it does.

One picture shows one side. The other side is the generator's guess, and for a flat-coloured drawing the guess is
often dark or muddy (a green character with a nearly black back). Here the picture is used a second time, as if
a second camera stood directly behind: mirrored left to right, and with its small features taken out (eyes, mouth,
buttons — whatever is smaller than about a tenth of the figure), so that the back gets the body's colours and
not a second face. The front is not touched.

Run after pixal3d_refine, on its model.refined.glb, with the same model.svviews. Pure numpy + Pillow."""
from pathlib import Path
import argparse, json
import numpy as np
from PIL import Image, ImageFilter
from pixal3d_refine import photo_paint as pp


def body_colours(rgba, share=0.1):
    """The picture with what is smaller than `share` of the subject's size smoothed away, inside its own outline."""
    alpha = rgba[..., 3] > 127
    ys, xs = np.where(alpha)
    extent = max(ys.max() - ys.min(), xs.max() - xs.min()) + 1
    small = max(48, int(round(160 * max(rgba.shape[:2]) / extent)))          # the subject comes out about 160 px across
    image = Image.fromarray(rgba).convert('RGBA').resize((small, small * rgba.shape[0] // rgba.shape[1]), Image.Resampling.BOX)
    pixels = np.asarray(image).astype(np.float32)
    inside = pixels[..., 3] > 127
    # outside the outline, take the mean colour of the inside, so that the filters below do not pull the backdrop in
    pixels[~inside, :3] = pixels[inside, :3].mean(axis=0)
    rgb = Image.fromarray(pixels[..., :3].astype(np.uint8))
    size = max(3, int(round(160 * share)) | 1)
    for _ in range(3):                                                         # a median takes out spots and lines, and keeps the edges of large areas
        rgb = rgb.filter(ImageFilter.MedianFilter(min(size, 15)))
    rgb = rgb.filter(ImageFilter.GaussianBlur(1.5)).resize((rgba.shape[1], rgba.shape[0]), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(max(rgba.shape[:2]) / 160))
    out = rgba.copy()
    out[..., :3] = np.asarray(rgb)
    return out


def behind(view, centre, image):
    """The camera that stands where `view` would after half a turn about the vertical through `centre`
    (view space: Z is up), showing `image` mirrored left to right."""
    turn = np.diag([-1.0, -1.0, 1.0, 1.0])
    to, back = np.eye(4), np.eye(4)
    to[:3, 3], back[:3, 3] = -centre, centre
    return pp.View(np.ascontiguousarray(image[:, ::-1]), back @ turn @ to @ view.cam_to_world, view.fov_x, 'behind')


def fill_unreached(painted, strength, positions, uv, faces, scale, enough=0.5):
    """Texels no camera reached well (edge-on at the sides, in folds, on faces inside the shape) take the colour of the
    nearest well-painted spot on the surface, measured in space and not across the texture: the charts of a generated
    shape are tiny and lie in no order, so a neighbour in the texture can be anywhere on the body. Then the gaps
    between the charts are filled from their nearest chart. Nothing of the generator's guess is left in the picture,
    which matters when the picture is drawn small (a renderer mixes neighbouring texels) — otherwise it shows as specks."""
    from scipy.spatial import cKDTree
    from scipy.ndimage import distance_transform_edt
    height, width = painted.shape[:2]
    uv_xy = np.stack([uv[:, 0] * width, uv[:, 1] * height], axis=1)[faces]
    face_of, bary = pp.rasterize(uv_xy, np.zeros((len(faces), 3)), (height, width))
    covered = face_of >= 0
    view_pos = pp.to_view_space(positions, pp.PIXAL3D_FRAME, scale)
    points = (bary[covered][:, :, None] * view_pos[faces[face_of[covered]]]).sum(axis=1)
    out = painted.astype(np.float32)
    colour = out[covered][:, :3]
    s = strength[covered]
    strong = s >= enough
    share = float((~strong).mean())
    if strong.any() and (~strong).any():
        source = np.flatnonzero(strong)
        if len(source) > 1_500_000: source = source[::len(source) // 1_500_000 + 1]
        _, nearest = cKDTree(points[source]).query(points[~strong], workers=-1)
        t = np.clip(s[~strong] / enough, 0, 1)[:, None]; t = t * t * (3 - 2 * t)
        colour[~strong] = colour[~strong] * t + colour[source[nearest]] * (1 - t)
        rgb = out[..., :3]; rgb[covered] = colour
    index = distance_transform_edt(~covered, return_distances=False, return_indices=True)
    out[..., :3] = out[..., :3][index[0], index[1]]
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), share


# For the body's colours a surface may be used almost edge-on: the colours are broad, so a glancing view smears nothing that matters.
BROAD = dict(align=False, match_colour=False, local_colour=False, facing_low=-0.2, facing_high=0.05, edge_px=1, cutout_edge=0.0, inner_edge=0.0, depth_tolerance=0.03)   # anything a camera can see at all, however edge-on, and with a loose test of what is in front: on a lighter mesh, with its facets, tight tests leave speckles and rings


def run(model, views_dir, output, share=0.1):
    model, views_dir, output = map(Path, (model, views_dir, output))
    data = model.read_bytes()
    positions, uv, faces, texture = pp.read_glb(model)
    views, scale = pp.load_views(views_dir)
    from pixal3d_refine import view_align as va
    front, alignment = va.align_view(views[0], positions, uv, faces, texture, pp.PIXAL3D_FRAME, scale)
    used = np.unique(faces)
    centre = pp.to_view_space(positions[used], pp.PIXAL3D_FRAME, scale).mean(axis=0)
    body = body_colours(front.image, share)
    # 1. the body's colours over everything a camera in front or behind can reach, the sides included
    broad, weight = pp.paint_texture(texture, positions, uv, faces,
                                     [pp.View(body, front.cam_to_world, front.fov_x, 'front, body colours'), behind(front, centre, body)],
                                     scale, settings=pp.Settings(**BROAD))
    # 2. where the picture itself was laid on the shape by the refinement step, that paint is kept exactly as it is:
    #    the body's colours go only where the picture was not trusted (the back, the sides, the edges)
    # (asked by the shape alone — does this spot face the front camera, with nothing before it — and with loose tests:
    #  on a lighter mesh the strict tests of the refinement answer facet by facet, which shows as speckles)
    _, trusted = pp.paint_texture(texture, positions, uv, faces, [front], scale, settings=pp.Settings(**{**BROAD, 'facing_low': 0.3, 'facing_high': 0.6}))
    keep = np.clip(trusted, 0, 1)
    keep = (keep * keep * (3 - 2 * keep))[..., None]
    painted = broad.copy()
    painted[..., :3] = np.rint(texture[..., :3] * keep + broad[..., :3] * (1 - keep)).astype(np.uint8)
    painted, filled = fill_unreached(painted, np.maximum(weight, keep[..., 0]), positions, uv, faces, scale)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(pp.replace_base_colour(data, pp.encode_png(painted)))
    report = dict(texels_given_body_colours_share=float((weight > 0.5).mean()), texels_filled_from_neighbours_share=filled, front_outline_iou=float(alignment.iou_after), feature_share=share)
    output.with_suffix('.back.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path, required=True); p.add_argument('--views', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True); p.add_argument('--share', type=float, default=0.1)
    a = p.parse_args(); print(json.dumps(run(a.model, a.views, a.output, a.share), indent=2), flush=True)
