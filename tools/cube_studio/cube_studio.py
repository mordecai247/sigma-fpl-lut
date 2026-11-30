#!/usr/bin/env python3
"""cube_studio — deep, config-driven .cube authoring for fpSup, no Resolve.

USAGE
  python cube_studio.py --config PRESET.json --out OUT.cube
      [--size 33] [--preview INPUT.jpg] [--compare REFERENCE.jpg]
      [--space rec709] [--gamma gamma24]

The config is a JSON object:
  {
    "title": "my look",
    "size": 33,
    "space": "rec709",
    "gamma": "gamma24",
    "ops": [ {"op": "...", ...params}, ... ]
  }

Operations are applied IN ORDER to the identity grid.  Every op works on
float RGB code values in [0,1] unless it says otherwise.  Supported ops:

  exposure       {stops: float}                       stops in linear light
  white_balance  {temperature: -100..100, tint: -100..100}
  contrast       {amount: float, pivot: 0..1, per_channel: bool}
  tone_curve     {points: [[x,y],...], per_channel: bool}
  saturation     {gain: float, method: "hsv"|"lab", soft: bool}
  vibrance       {amount: float}
  hue_shift      {degrees: float}
  hsl            {ranges: [{hue_center: deg, hue_width: deg,
                             hue_delta: deg, sat_gain: float,
                             light_delta: float}]}
  color_balance  {lift:[r,g,b], gamma:[r,g,b], gain:[r,g,b]}
  split_tone     {shadow:[r,g,b], highlight:[r,g,b], balance: 0..1, amount}
  channel_mixer  {matrix: [[...],[...],[...]]}
  gamut_compress {threshold: 0..1, strength: 0..1}
  lab_adjust     {l_gamma: float, a_gain: float, b_gain: float,
                   chroma_gain: float}
  lab_transfer   {src_mean: [L,a,b], src_sigma: [L,a,b],
                   dst_mean: [L,a,b], dst_sigma: [L,a,b], winsor: 4}
  lab_transfer_from_images
                 {source: JPG, target: JPG, winsor: 4, stride: 4}

Writes ONLY the output .cube, an audit .json, and optional preview images.
No card access, no JFT write, no camera action.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib

import numpy as np
from PIL import Image

# fpSup lut/color.py to_xyz_matrix('709').
RGB2XYZ = np.array([
    (0.41239079926595923, 0.35758433938387801, 0.18048078840183429),
    (0.21263900587151022, 0.71516867876775603, 0.072192315360733714),
    (0.019330818715591818, 0.11919477979462598, 0.9505321522496607),
], dtype=np.float64)
XYZ2RGB = np.linalg.inv(RGB2XYZ)
WHITE = RGB2XYZ.sum(axis=1)
EPS = 6.0 / 29.0


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def to_linear(x):
    x = np.asarray(x, dtype=np.float64)
    return np.sign(x) * np.abs(x) ** 2.4


def to_gamma(x):
    x = np.asarray(x, dtype=np.float64)
    return np.sign(x) * np.abs(x) ** (1.0 / 2.4)


def lab_from_code(code):
    lin = to_linear(code)
    xyz = lin @ RGB2XYZ.T / WHITE
    f = np.where(xyz > EPS ** 3, np.cbrt(xyz), xyz / (3 * EPS ** 2) + 4 / 29)
    return np.stack((116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])), -1)


def code_from_lab(lab):
    L, a, b = np.moveaxis(np.asarray(lab, dtype=np.float64), -1, 0)
    y = (L + 16) / 116
    t = np.stack((y + a / 500, y, y - b / 200), -1)
    fi = np.where(t > EPS, t ** 3, 3 * EPS ** 2 * (t - 4 / 29))
    return np.clip(to_gamma((fi * WHITE) @ XYZ2RGB.T), 0, 1)


def luma(code):
    return 0.2126 * code[..., 0] + 0.7152 * code[..., 1] + 0.0722 * code[..., 2]


def hsv(code):
    mx, mn = code.max(-1), code.min(-1)
    d = np.maximum(mx - mn, 1e-12)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-12), 0.0)
    r, g, b = code[..., 0], code[..., 1], code[..., 2]
    h = np.zeros_like(mx)
    nz = mx - mn > 1e-12
    h = np.where(nz & (mx == r), ((g - b) / d) % 6, h)
    h = np.where(nz & (mx == g), ((b - r) / d) + 2, h)
    h = np.where(nz & (mx == b), ((r - g) / d) + 4, h)
    return h / 6.0, s, mx


def rgb_from_hsv(h, s, v):
    h6 = np.mod(h, 1.0) * 6.0
    i = np.floor(h6).astype(int)
    f = h6 - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    z = i % 6
    out = np.stack((v, p, q), -1).copy()
    for k, val in ((0, (v, t, p)), (1, (q, v, p)), (2, (p, v, t)),
                   (3, (p, q, v)), (4, (t, p, v))):
        out = np.where((z == k)[..., None], np.stack(val, -1), out)
    return np.clip(out, 0, 1)


def apply_luma_curve(code, fn, per_channel=False):
    if per_channel:
        return np.clip(fn(code), 0, 1)
    Y = luma(code)
    newY = np.clip(fn(Y), 0, 1)
    scale = np.where(Y > 1e-9, newY / np.maximum(Y, 1e-9), 1.0)
    return np.clip(code * scale[..., None], 0, 1)


def apply_op(code, op):
    name = op.get('op')
    if not isinstance(name, str):
        raise ValueError(f'bad op: {op}')

    if name == 'exposure':
        return np.clip(to_gamma(to_linear(code) * (2.0 ** float(op['stops']))), 0, 1)

    if name == 'white_balance':
        temp = float(op.get('temperature', 0)) / 100.0
        tint = float(op.get('tint', 0)) / 100.0
        m = np.array([1.0 + 0.25 * temp, 1.0, 1.0 - 0.25 * temp])
        m = m * np.array([1.0, 1.0 - 0.20 * tint, 1.0 + 0.20 * tint])
        return np.clip(to_gamma(to_linear(code) * m), 0, 1)

    if name == 'contrast':
        k = float(op.get('amount', 0))
        pivot = float(op.get('pivot', 0.18))
        if k == 0:
            return code
        def f(x):
            a = 1 / (1 + np.exp(-k * (x - pivot)))
            lo = 1 / (1 + np.exp(k * pivot))
            hi = 1 / (1 + np.exp(-k * (1 - pivot)))
            return (a - lo) / (hi - lo)
        return apply_luma_curve(code, f, bool(op.get('per_channel', False)))

    if name == 'tone_curve':
        pts = np.asarray(op['points'], dtype=np.float64)
        if pts.ndim != 2 or pts.shape[1] != 2 or len(pts) < 2:
            raise ValueError('tone_curve needs points [[x,y],...]')
        if not np.all(np.diff(pts[:, 0]) > 0):
            raise ValueError('tone_curve x must be strictly increasing')
        return apply_luma_curve(code,
                                lambda x: np.interp(x, pts[:, 0], pts[:, 1]),
                                bool(op.get('per_channel', False)))

    if name == 'saturation':
        gain = float(op['gain'])
        method = op.get('method', 'hsv')
        soft = bool(op.get('soft', True))
        if method == 'lab':
            lab = lab_from_code(code)
            if soft:
                lab[..., 1:] = lab[..., 1:] * gain / (
                    1 + (gain - 1) * np.minimum(1, np.abs(lab[..., 1:]) / 100))
            else:
                lab[..., 1:] = lab[..., 1:] * gain
            return code_from_lab(lab)
        h, s, v = hsv(code)
        s2 = s * gain / (1 + (gain - 1) * s) if soft else np.clip(s * gain, 0, 1)
        return rgb_from_hsv(h, s2, v)

    if name == 'vibrance':
        amt = float(op['amount'])
        h, s, v = hsv(code)
        return rgb_from_hsv(h, np.clip(s * (1 + amt * (1 - s)), 0, 1), v)

    if name == 'hue_shift':
        h, s, v = hsv(code)
        return rgb_from_hsv(h + float(op['degrees']) / 360.0, s, v)

    if name == 'hsl':
        out = code.copy()
        for rng in op['ranges']:
            center = (float(rng['hue_center']) % 360) / 360.0
            width = float(rng.get('hue_width', 30)) / 360.0
            h, s, v = hsv(out)
            d = np.abs(h - center)
            d = np.minimum(d, 1 - d)
            w = np.clip(1 - d / max(width, 1e-6), 0, 1)[..., None]
            hd = float(rng.get('hue_delta', 0)) / 360.0
            sg = float(rng.get('sat_gain', 1))
            ld = float(rng.get('light_delta', 0))
            hs = np.mod(h + hd * w[..., 0], 1.0)
            ss = np.clip(s * (1 + (sg - 1) * w[..., 0]), 0, 1)
            vv = np.clip(v + ld * w[..., 0], 0, 1)
            mod = rgb_from_hsv(hs, ss, vv)
            out = np.clip(out * (1 - w) + mod * w, 0, 1)
        return out

    if name == 'color_balance':
        lift = np.asarray(op.get('lift', [0, 0, 0]), float)
        gam = np.asarray(op.get('gamma', [0, 0, 0]), float)
        gain = np.asarray(op.get('gain', [1, 1, 1]), float)
        x = code * gain + lift * (1 - code)
        return np.clip(np.power(np.maximum(x, 0), 1 / (1 + gam)), 0, 1)

    if name == 'split_tone':
        sh = np.asarray(op.get('shadow', [0, 0, 0]), float)
        hi = np.asarray(op.get('highlight', [0, 0, 0]), float)
        bal = float(op.get('balance', 0.5))
        amt = float(op.get('amount', 0))
        Y = luma(code)
        ws = np.clip((1 - Y) / max(1 - bal, 1e-6), 0, 1)
        wh = np.clip(Y / max(bal, 1e-6), 0, 1)
        return np.clip(code + amt * (ws[..., None] * sh + wh[..., None] * hi), 0, 1)

    if name == 'channel_mixer':
        m = np.asarray(op['matrix'], dtype=np.float64)
        if m.shape != (3, 3):
            raise ValueError('channel_mixer matrix must be 3x3')
        return np.clip(code @ m.T, 0, 1)

    if name == 'gamut_compress':
        thr = float(op.get('threshold', 0.9))
        st = float(op.get('strength', 0.5))
        mx = code.max(-1)
        over = np.clip((mx - thr) / max(1 - thr, 1e-6), 0, 1)
        # Soft-clip ONLY values above the threshold; leave the rest untouched.
        out = np.where(code <= thr, code,
                       thr + (1 - thr) * np.tanh((code - thr) / max(1 - thr, 1e-6)))
        h, s, v = hsv(np.clip(out, 0, 1))
        s2 = s * (1 - st * over)
        return rgb_from_hsv(h, s2, np.maximum(v, 0))

    if name == 'lab_adjust':
        lab = lab_from_code(code)
        lab[..., 0] = 100 * (lab[..., 0] / 100) ** float(op.get('l_gamma', 1))
        lab[..., 1] *= float(op.get('a_gain', 1))
        lab[..., 2] *= float(op.get('b_gain', 1))
        cg = float(op.get('chroma_gain', 1))
        if cg != 1:
            c = np.sqrt(lab[..., 1] ** 2 + lab[..., 2] ** 2)
            f = np.where(c > 1e-6, cg * c / np.maximum(c, 1e-6), 1)
            lab[..., 1] *= f
            lab[..., 2] *= f
        return code_from_lab(lab)

    if name == 'lab_transfer':
        return lab_transfer(code, op['src_mean'], op['src_sigma'],
                            op['dst_mean'], op['dst_sigma'],
                            float(op.get('winsor', 4.0)))

    if name == 'lab_transfer_from_images':
        src_p, dst_p = pathlib.Path(op['source']), pathlib.Path(op['target'])
        stride = int(op.get('stride', 4))
        if stride < 1:
            raise ValueError('stride must be >= 1')
        sm, ss = lab_image_stats(src_p, stride)
        dm, ds = lab_image_stats(dst_p, stride)
        print(f'  lab_transfer_from_images src mean={np.round(sm,2)} '
              f'sigma={np.round(ss,2)}')
        print(f'  lab_transfer_from_images dst mean={np.round(dm,2)} '
              f'sigma={np.round(ds,2)}')
        return lab_transfer(code, sm, ss, dm, ds, float(op.get('winsor', 4.0)))

    raise ValueError(f'unknown op: {name}')


KNOWN_OPS = {'exposure', 'white_balance', 'contrast', 'tone_curve', 'saturation',
             'vibrance', 'hue_shift', 'hsl', 'color_balance', 'split_tone',
             'channel_mixer', 'gamut_compress', 'lab_adjust', 'lab_transfer',
             'lab_transfer_from_images'}


def apply_cube(table, code, chunk=1_000_000):
    """Trilinear interpolation of a size^3 cube over an (...,3) code array.

    Processes in chunks so a full 6240x4144 JPEG does not exhaust memory.
    """
    n = table.shape[0] - 1
    sh = code.shape[:-1]
    flat = code.reshape(-1, 3)
    out = np.empty_like(flat)
    for start in range(0, len(flat), chunk):
        part = flat[start:start + chunk]
        pos = np.clip(part * n, 0, n)
        i0 = np.clip(np.floor(pos).astype(np.int32), 0, n - 1)
        i1 = np.minimum(i0 + 1, n)
        f = pos - i0
        acc = np.zeros_like(part)
        for dr in (0, 1):
            ri = i1[:, 0] if dr else i0[:, 0]
            for dg in (0, 1):
                gi = i1[:, 1] if dg else i0[:, 1]
                for db in (0, 1):
                    bi = i1[:, 2] if db else i0[:, 2]
                    wr = f[:, 0] if dr else 1 - f[:, 0]
                    wg = f[:, 1] if dg else 1 - f[:, 1]
                    wb = f[:, 2] if db else 1 - f[:, 2]
                    w = (wr * wg * wb)[:, None]
                    acc += w * table[bi, gi, ri]
        out[start:start + chunk] = acc
    return np.clip(out.reshape(sh + (3,)), 0, 1)


def lab_image_stats(path, stride=4):
    """Lab mean/sigma of a JPEG, sampled every `stride` pixels."""
    rgb = np.asarray(Image.open(path).convert('RGB'), dtype=np.float64)[::stride, ::stride] / 255.0
    lab = lab_from_code(rgb.reshape(-1, 3))
    return (lab.mean(axis=0),
            np.sqrt(np.diag(np.cov(lab, rowvar=False, bias=True))))


def lab_transfer(code, sm, ss, dm, ds, winsor=4.0):
    """The K.169 method: winsorised Lab mean/sigma transfer, then RGB back."""
    sm = np.asarray(sm, dtype=np.float64)
    ss = np.asarray(ss, dtype=np.float64)
    dm = np.asarray(dm, dtype=np.float64)
    ds = np.asarray(ds, dtype=np.float64)
    if sm.shape != (3,) or ss.shape != (3,) or dm.shape != (3,) or ds.shape != (3,):
        raise ValueError('lab_transfer needs three-element Lab vectors')
    if np.any(ss < 1e-6):
        raise ValueError('lab_transfer source sigma has a near-zero channel')
    clipped = np.clip(lab_from_code(code), sm - winsor * ss, sm + winsor * ss)
    return code_from_lab(dm + (ds / ss) * (clipped - sm))


def stats(code):
    lab = lab_from_code(code.reshape(-1, 3))
    C = np.sqrt(lab[:, 1] ** 2 + lab[:, 2] ** 2)
    h, s, v = hsv(np.clip(code, 0, 1))
    Y = luma(np.clip(code, 0, 1))
    return {
        'L_mean': round(float(lab[:, 0].mean()), 3),
        'L_sigma': round(float(lab[:, 0].std()), 3),
        'LabC_mean': round(float(C.mean()), 3),
        'HSV_sat': round(float(np.asarray(s).mean()), 4),
        'Y_mean': round(float(np.asarray(Y).mean()), 4),
        'Y_sigma': round(float(np.asarray(Y).std()), 4),
        'clip_frac': round(float(np.mean((code <= 1e-9) | (code >= 1 - 1e-9))), 5),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--size', type=int, default=None)
    ap.add_argument('--space', default=None)
    ap.add_argument('--gamma', default=None)
    ap.add_argument('--preview', help='JPEG to run the cube through')
    ap.add_argument('--compare', help='reference JPEG for stats comparison')
    a = ap.parse_args()

    cfg = json.loads(pathlib.Path(a.config).read_text(encoding='utf-8'))
    size = int(a.size or cfg.get('size', 33))
    space = a.space or cfg.get('space', 'rec709')
    gamma = a.gamma or cfg.get('gamma', 'gamma24')
    if space != 'rec709' or gamma != 'gamma24':
        raise SystemExit('only rec709/gamma24 supported')
    if size < 2 or size > 65:
        raise SystemExit('size must be between 2 and 65')

    ops = cfg.get('ops', [])
    if not isinstance(ops, list) or not ops:
        raise SystemExit('config needs a non-empty ops list')
    for op in ops:
        if op.get('op') not in KNOWN_OPS:
            raise SystemExit(f'unknown op: {op.get("op")}')

    axis = np.linspace(0, 1, size)
    B, G, R = np.meshgrid(axis, axis, axis, indexing='ij')  # red fastest
    table = np.stack((R, G, B), -1)
    for idx, op in enumerate(ops):
        table = np.clip(apply_op(table, op), 0, 1)
        if not np.isfinite(table).all():
            raise SystemExit(f'non-finite values after op {idx}: {op}')

    out = pathlib.Path(a.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    title = str(cfg.get('title', 'cube_studio look')).replace('"', '')
    header = (
        f'TITLE "{title}"\n'
        '# FPSUP_INPUT_COLOR_SPACE rec709\n'
        '# FPSUP_INPUT_GAMMA gamma24\n'
        f'LUT_3D_SIZE {size}\n'
        'DOMAIN_MIN 0.0 0.0 0.0\n'
        'DOMAIN_MAX 1.0 1.0 1.0\n'
    )
    with out.open('w', encoding='utf-8', newline='\n') as f:
        f.write(header)
        for r, g, b in table.reshape(-1, 3):
            f.write(f'{r:.7f} {g:.7f} {b:.7f}\n')

    report = {
        'tool': 'cube_studio.py', 'card_written': False,
        'config': str(pathlib.Path(a.config).resolve()),
        'config_sha256': sha(pathlib.Path(a.config)),
        'ops': ops, 'size': size, 'space': space, 'gamma': gamma,
        'output': {'path': str(out), 'bytes': out.stat().st_size,
                   'sha256': sha(out), 'rows': size ** 3,
                   'finite': bool(np.isfinite(table).all()),
                   'clamped': bool(np.all((table >= 0) & (table <= 1)))},
        'grid_stats': stats(table),
    }
    if a.preview:
        p = pathlib.Path(a.preview)
        src = np.asarray(Image.open(p).convert('RGB'), float) / 255.0
        dst = apply_cube(table, src)
        pv = out.with_name(out.stem + '_preview.jpg')
        Image.fromarray(np.uint8(np.clip(dst * 255, 0, 255))).save(pv, quality=92)
        report['preview'] = {'input': str(p), 'output': str(pv),
                             'input_stats': stats(src), 'output_stats': stats(dst)}
        print('PREVIEW', pv)
    if a.compare:
        p = pathlib.Path(a.compare)
        ref = np.asarray(Image.open(p).convert('RGB'), float) / 255.0
        report['comparison'] = {'path': str(p), 'stats': stats(ref)}
        print('COMPARE stats', report['comparison']['stats'])

    rp = out.with_suffix('.json')
    rp.write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('size', size, 'rows', size ** 3, 'ops', len(ops))
    print('grid stats', report['grid_stats'])
    print('WROTE', out, sha(out), out.stat().st_size)
    print('REPORT', rp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
