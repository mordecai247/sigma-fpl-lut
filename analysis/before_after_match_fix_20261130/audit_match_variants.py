"""Read-only/offline audit of Match-fix cube variants BEFORE any build.

The simulated pipeline mirrors cube_studio.main(): every op's output is
np.clip(..., 0, 1) before the next op and before the cube rows are written.
The delivered cube and V1/V2 are compared on:
- gamut severity BEFORE the build's first clip (the K.185 fit-risk proxy),
- row/channel clipping of the final 33^3 table,
- ColorChecker 0-EV target stats (the 24 patches whose fits feed Match),
- the before image transfer vs the user's after reference.

Writes only this folder's JSON report. No cube/JFT/card write.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path("D:/Setup/sigma mod")
HERE = pathlib.Path(__file__).parent
OUT = HERE / "match_variants_audit.json"
ORIGINAL = pathlib.Path("D:/Setup/GRKit-1.6.3-GR-III-20261118-2106/output/before_to_after.cube")
CHECKER = ROOT / "analysis/_fpSup_full_src/fpSup/lut/checker_q20.bin"
BEFORE = pathlib.Path("C:/Users/minhm/Downloads/before.jfif")
AFTER = pathlib.Path("C:/Users/minhm/Downloads/after.jfif")
EPS = 1e-9


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cs = load("cube_studio_match_audit", ROOT / "tools/cube_studio/cube_studio.py")


def grid():
    axis = np.linspace(0, 1, 33)
    b, g, r = np.meshgrid(axis, axis, axis, indexing='ij')
    return np.stack((r, g, b), -1)


def code_from_lab_raw(lab):
    """cube_studio.code_from_lab WITHOUT its final np.clip, to measure pre-clip gamut."""
    L, a, b = np.moveaxis(np.asarray(lab, dtype=np.float64), -1, 0)
    y = (L + 16) / 116
    t = np.stack((y + a / 500, y, y - b / 200), -1)
    fi = np.where(t > cs.EPS, t ** 3, 3 * cs.EPS ** 2 * (t - 4 / 29))
    return cs.to_gamma((fi * cs.WHITE) @ cs.XYZ2RGB.T)


def lab_transfer_raw(code, sm, ss, dm, ds, winsor=4.0):
    sm = np.asarray(sm, dtype=np.float64)
    ss = np.asarray(ss, dtype=np.float64)
    dm = np.asarray(dm, dtype=np.float64)
    ds = np.asarray(ds, dtype=np.float64)
    clipped = np.clip(cs.lab_from_code(code), sm - winsor * ss, sm + winsor * ss)
    return code_from_lab_raw(dm + (ds / ss) * (clipped - sm))


def out_of_range(code):
    bad = (code < 0) | (code > 1)
    return dict(rows_pct=round(float(100 * bad.any(-1).mean()), 3),
                channels_pct=round(float(100 * bad.mean()), 3),
                min=round(float(code.min()), 6), max=round(float(code.max()), 6))


def exact_clip(code):
    edge = (code <= EPS) | (code >= 1 - EPS)
    return dict(rows_pct=round(float(100 * edge.any(-1).mean()), 3),
                channels_pct=round(float(100 * edge.mean()), 3))


def read_table(path):
    lines = [ln.strip() for ln in path.read_text().splitlines()
             if ln.strip() and not ln.startswith('#') and not ln.startswith('TITLE')
             and not ln.startswith('LUT_3D_SIZE') and not ln.startswith('DOMAIN')]
    tab = np.array([[float(v) for v in ln.split()] for ln in lines], float)
    assert tab.shape == (35937, 3)
    return np.clip(tab.reshape(33, 33, 33, 3), 0, 1)


def image_stats(code):
    lab = cs.lab_from_code(code.reshape(-1, 3))
    s = cs.hsv(np.clip(code, 0, 1))[1]
    y = cs.luma(np.clip(code, 0, 1))
    return dict(L_mean=round(float(lab[:, 0].mean()), 3),
                L_sigma=round(float(lab[:, 0].std()), 3),
                LabC=round(float(np.linalg.norm(lab[:, 1:], axis=-1).mean()), 3),
                HSV=round(float(s.mean()), 4),
                Y_mean=round(float(y.mean()), 4), Y_sigma=round(float(y.std()), 4))


def build_table(ops):
    """Exactly cube_studio.main()'s table construction, in memory."""
    table = grid()
    clips_after_ops = []
    for op in ops:
        table = np.clip(cs.apply_op(table, op), 0, 1)
        clips_after_ops.append(exact_clip(table))
    return table, clips_after_ops


def transfer_ops_gentle():
    cfg = json.loads((HERE / "config_v2_gentle_gamut90_35.json").read_text())
    return [cfg['ops'][0]]


def transfer_ops_original():
    sm, ss = cs.lab_image_stats(BEFORE, 4)
    dm, ds = cs.lab_image_stats(AFTER, 4)
    return [{'op': 'lab_transfer_from_images', 'source': str(BEFORE), 'target': str(AFTER),
             'stride': 4, 'winsor': 4.0}], (sm, ss, dm, ds)


def transfer_raw_params(ops):
    op = ops[0]
    if op['op'] == 'lab_transfer_from_images':
        sm, ss = cs.lab_image_stats(BEFORE, 4)
        dm, ds = cs.lab_image_stats(AFTER, 4)
        return sm, ss, dm, ds
    return (op['src_mean'], op['src_sigma'], op['dst_mean'], op['dst_sigma'])


def main():
    src = np.asarray(Image.open(BEFORE).convert('RGB'), float)[::4, ::4] / 255
    dst = np.asarray(Image.open(AFTER).convert('RGB'), float)[::4, ::4] / 255
    chk = np.fromfile(CHECKER, dtype='<i4').reshape(-1, 3)[:72][24:48] / 2 ** 20

    ops_orig, params_orig = transfer_ops_original()
    raw_orig = lab_transfer_raw(grid(), *params_orig)
    final_orig = read_table(ORIGINAL)
    applied_orig = cs.apply_cube(final_orig, src)

    variants = {
        'v1_gamut90_35': ops_orig + [{'op': 'gamut_compress', 'threshold': 0.90, 'strength': 0.35}],
        'v1_gamut85_50': ops_orig + [{'op': 'gamut_compress', 'threshold': 0.85, 'strength': 0.50}],
        'v1_gamut80_65': ops_orig + [{'op': 'gamut_compress', 'threshold': 0.80, 'strength': 0.65}],
        'v2_gentle_gamut90_35': transfer_ops_gentle() + [{'op': 'gamut_compress', 'threshold': 0.90, 'strength': 0.35}],
    }

    out = dict(audit='offline only', card_written=False, cube_written=False, jft_written=False,
               pipeline='cube_studio.main: np.clip after every op',
               original_sha256=hashlib.sha256(ORIGINAL.read_bytes()).hexdigest().upper(),
               target_image=image_stats(dst),
               original=dict(pre_clip=out_of_range(raw_orig), final_clip=exact_clip(final_orig),
                             grid=cs.stats(final_orig), checker_target=image_stats(cs.apply_cube(final_orig, chk)),
                             applied_before=image_stats(applied_orig)),
               variants={})
    for name, ops in variants.items():
        table, clips = build_table(ops)
        params = transfer_raw_params(ops)
        raw = lab_transfer_raw(grid(), *params)
        applied = cs.apply_cube(table, src)
        merged = cs.lab_from_code(applied.reshape(-1, 3))
        base = cs.lab_from_code(applied_orig.reshape(-1, 3))
        out['variants'][name] = dict(
            pre_clip=out_of_range(raw),
            clips_after_ops=clips,
            final_clip=exact_clip(table),
            grid=cs.stats(table),
            checker_target=image_stats(cs.apply_cube(table, chk)),
            applied_before=image_stats(applied),
            dE_vs_after=round(float(np.linalg.norm(merged - cs.lab_from_code(dst.reshape(-1, 3)), axis=-1).mean()), 3),
            dE_vs_original_applied=round(float(np.linalg.norm(merged - base, axis=-1).mean()), 3),
        )
    OUT.write_text(json.dumps(out, indent=2), encoding='utf-8')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
