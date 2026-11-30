#!/usr/bin/env python3
"""Build an fpSup-ready 33^3 .cube from a same-scene reference JPEG pair.

USAGE
  python make_cube_from_reference.py SOURCE_LOOK.jpg TARGET_LOOK.jpg OUT.cube
      [--space rec709] [--gamma gamma24] [--winsor 4.0] [--stride 4]
      [--sat-gain 1.0] [--title "my look"]

SOURCE_LOOK = JPEG shot with LUT OFF / the base colour mode the cube will sit on.
TARGET_LOOK = JPEG of the SAME scene with the look you want (e.g. COLOR=Standard
              or a graded frame).  Same framing, same exposure, same subject.

WHAT IT DOES
  Measures CIELAB(D65) mean/sigma of both JPEGs, then for every node of the
  33^3 Rec.709/gamma2.4 grid: node -> Lab -> mean/sigma transfer -> RGB.
  Optional soft HSV saturation gain is applied AFTER the transfer.

  CRITICAL LESSON from the 2026-11-29 investigation: on this camera the
  perceived "paleness" was a 1.746x loss of luminance contrast (L sigma
  14.64 -> 25.56) while Lab chroma was nearly identical (11.26 -> 11.41).
  So target CONTRAST first; do not just crank saturation.

WRITES ONLY the output .cube and a sibling .json report.  No card access.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib

import numpy as np
from PIL import Image

# fpSup lut/color.py to_xyz_matrix('709'), full precision.
RGB2XYZ = np.array([
    (0.41239079926595923, 0.35758433938387801, 0.18048078840183429),
    (0.21263900587151022, 0.71516867876775603, 0.072192315360733714),
    (0.019330818715591818, 0.11919477979462598, 0.9505321522496607),
], dtype=np.float64)
XYZ2RGB = np.linalg.inv(RGB2XYZ)
WHITE = RGB2XYZ.sum(axis=1)
EPS = 6.0 / 29.0
SIZE = 33


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def gamma24_to_linear(x):
    x = np.asarray(x, dtype=np.float64)
    return np.sign(x) * np.abs(x) ** 2.4


def linear_to_gamma24(x):
    x = np.asarray(x, dtype=np.float64)
    return np.sign(x) * np.abs(x) ** (1.0 / 2.4)


def lab_from_code(code):
    linear = gamma24_to_linear(code)
    xyz = np.asarray(linear, dtype=np.float64) @ RGB2XYZ.T / WHITE
    f = np.where(xyz > EPS ** 3, np.cbrt(xyz), xyz / (3.0 * EPS ** 2) + 4.0 / 29.0)
    return np.stack((116.0 * f[..., 1] - 16.0,
                     500.0 * (f[..., 0] - f[..., 1]),
                     200.0 * (f[..., 1] - f[..., 2])), axis=-1)


def code_from_lab(lab):
    L, a, b = np.moveaxis(np.asarray(lab, dtype=np.float64), -1, 0)
    y = (L + 16.0) / 116.0
    t = np.stack((y + a / 500.0, y, y - b / 200.0), axis=-1)
    f_inv = np.where(t > EPS, t ** 3, 3.0 * EPS ** 2 * (t - 4.0 / 29.0))
    linear = (f_inv * WHITE) @ XYZ2RGB.T
    return np.clip(linear_to_gamma24(linear), 0.0, 1.0)


def sample(path: pathlib.Path, stride: int):
    rgb = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64) / 255.0
    s = rgb[::stride, ::stride].reshape(-1, 3)
    lab = lab_from_code(s)
    return lab, rgb, {
        'path': str(path), 'bytes': path.stat().st_size, 'sha256': sha(path),
        'size': list(Image.open(path).size), 'sampled_pixels': len(s),
        'lab_mean': lab.mean(axis=0).tolist(),
        'lab_sigma': np.sqrt(np.diag(np.cov(lab, rowvar=False, bias=True))).tolist(),
    }


def soft_hsv_gain(rgb, g):
    if g == 1.0:
        return rgb
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    d = np.maximum(mx - mn, 1e-12)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-12), 0.0)
    r, gg, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((gg - b) / d) % 6, 0.0)
    h = np.where(mx == gg, ((b - r) / d) + 2, h)
    h = np.where(mx == b, ((r - gg) / d) + 4, h)
    h6 = h / 6.0 * 6.0
    i = np.floor(h6).astype(int)
    f = h6 - i
    s2 = np.where(s > 0, s * g / (1.0 + (g - 1.0) * s), 0.0)
    p = mx * (1 - s2)
    q = mx * (1 - f * s2)
    t = mx * (1 - (1 - f) * s2)
    z = i % 6
    out = np.stack((mx, p, q), -1).copy()
    for k, val in ((0, (mx, t, p)), (1, (q, mx, p)), (2, (p, mx, t)),
                   (3, (p, q, mx)), (4, (t, p, mx))):
        out = np.where((z == k)[..., None], np.stack(val, -1), out)
    return np.clip(out, 0.0, 1.0)


def hsv_sat(rgb):
    mx = rgb.max(-1)
    mn = rgb.min(-1)
    return float(np.mean(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-12), 0.0)))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('source')
    ap.add_argument('target')
    ap.add_argument('out')
    ap.add_argument('--space', default='rec709')
    ap.add_argument('--gamma', default='gamma24')
    ap.add_argument('--winsor', type=float, default=4.0)
    ap.add_argument('--stride', type=int, default=4)
    ap.add_argument('--sat-gain', type=float, default=1.0)
    ap.add_argument('--title', default='reference pair transfer')
    a = ap.parse_args()

    if a.space != 'rec709' or a.gamma != 'gamma24':
        raise SystemExit('only rec709/gamma24 is supported by this tool')
    if a.winsor <= 0 or a.stride < 1 or a.sat_gain <= 0:
        raise SystemExit('invalid --winsor / --stride / --sat-gain')

    src_lab, _, src_info = sample(pathlib.Path(a.source), a.stride)
    dst_lab, dst_rgb, dst_info = sample(pathlib.Path(a.target), a.stride)
    mu_s = src_lab.mean(axis=0)
    sd_s = np.sqrt(np.diag(np.cov(src_lab, rowvar=False, bias=True)))
    mu_d = dst_lab.mean(axis=0)
    sd_d = np.sqrt(np.diag(np.cov(dst_lab, rowvar=False, bias=True)))
    if np.any(sd_s < 1e-6):
        raise SystemExit('source has a zero-deviation Lab channel')

    axis = np.linspace(0.0, 1.0, SIZE)
    B, G, R = np.meshgrid(axis, axis, axis, indexing='ij')  # red fastest
    grid = np.stack((R, G, B), axis=-1)
    lab = lab_from_code(grid)
    clipped = np.clip(lab, mu_s - a.winsor * sd_s, mu_s + a.winsor * sd_s)
    mapped = mu_d + (sd_d / sd_s) * (clipped - mu_s)
    table = code_from_lab(mapped)
    table = soft_hsv_gain(table, a.sat_gain)
    assert np.isfinite(table).all() and np.all((table >= 0) & (table <= 1))

    out = pathlib.Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    header = (
        f'TITLE "{a.title}"\n'
        '# FPSUP_INPUT_COLOR_SPACE rec709\n'
        '# FPSUP_INPUT_GAMMA gamma24\n'
        f'LUT_3D_SIZE {SIZE}\n'
        'DOMAIN_MIN 0.0 0.0 0.0\n'
        'DOMAIN_MAX 1.0 1.0 1.0\n'
    )
    with out.open('w', encoding='utf-8', newline='\n') as f:
        f.write(header)
        for r, g, b in table.reshape(-1, 3):
            f.write(f'{r:.7f} {g:.7f} {b:.7f}\n')

    # Offline validation: transform the SOURCE pixels and compare to target.
    check = mu_d + (sd_d / sd_s) * (
        np.clip(src_lab, mu_s - a.winsor * sd_s, mu_s + a.winsor * sd_s) - mu_s)
    check_rgb = soft_hsv_gain(code_from_lab(check), a.sat_gain)
    chk_lab = lab_from_code(check_rgb.reshape(-1, 3))
    report = {
        'tool': 'make_cube_from_reference.py', 'card_written': False,
        'source': src_info, 'target': dst_info,
        'winsor_sigma': a.winsor, 'stride': a.stride, 'sat_gain': a.sat_gain,
        'sigma_ratio_Lab': (sd_d / sd_s).tolist(),
        'interpretation': ('L ratio > 1 = more contrast (the usual fix for '
                           '"nhạt"); a/b ratios = chroma spread'),
        'target_hsv_sat': hsv_sat(dst_rgb),
        'predicted_hsv_sat': hsv_sat(check_rgb),
        'predicted_L_mean_sigma': [round(float(chk_lab[:, 0].mean()), 3),
                                   round(float(chk_lab[:, 0].std()), 3)],
        'target_L_mean_sigma': [round(float(mu_d[0]), 3), round(float(sd_d[0]), 3)],
        'output': {'path': str(out), 'bytes': out.stat().st_size,
                   'sha256': sha(out), 'rows': SIZE ** 3},
    }
    rp = out.with_suffix('.json')
    rp.write_text(json.dumps(report, indent=2), encoding='utf-8')

    print('source Lab mean/sigma:', np.round(mu_s, 2), np.round(sd_s, 2))
    print('target Lab mean/sigma:', np.round(mu_d, 2), np.round(sd_d, 2))
    print('sigma ratio L/a/b   :', np.round(sd_d / sd_s, 3))
    print('target HSV sat      :', round(hsv_sat(dst_rgb), 4))
    print('predicted HSV sat   :', round(hsv_sat(check_rgb), 4))
    print('WROTE', out, sha(out), out.stat().st_size)
    print('REPORT', rp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
