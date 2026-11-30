"""Read-only audit: does cube->JFT conversion desaturate, and what can raise saturation AFTER convert?

Authority / source lines used:
- native/jfit.c:197-239  jf_chain_t: the applied chain; CEQ S plane multiplies chroma at :224-227.
- native/jfit.c:1017-1046 jf_unpack: packed JFT -> chain P; payload offsets.
- native/lvb.c:585-609   lvb_jft_in: the camera accepts a JFT only with key + payload FNV valid.
- native/lvb.c:593       payload FNV check at file offset 56.
- native/conv.c:232-251  conv_chart: Match = dE over 72 checker samples; chart block stores 24 fits.
- lut/jft.py:344-365     payload()/pack(): plane order L,S,H; header/chart FNV locations.

This script NEVER writes the card, NEVER writes a .JFT, NEVER rebuilds a cube.
It writes only its own JSON report next to this file.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import struct

import numpy as np

ROOT = pathlib.Path("D:/Setup/sigma mod")
JFT_PATH = pathlib.Path("E:/fpSup/LUTDATA/fd731000025e8a5c.JFT")
CHECKER = ROOT / "analysis/_fpSup_full_src/fpSup/lut/checker_q20.bin"
OUT = pathlib.Path(__file__).with_name("postconvert_sat_report.json")
GAINS = (1.0, 1.1, 1.2, 1.4, 1.6)


def _load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


jft = _load("jft_audit", ROOT / "analysis/_fpSup_full_src/fpSup/lut/jft.py")
cs = _load("cube_studio_audit", ROOT / "tools/cube_studio/cube_studio.py")


def hsv_s(x: np.ndarray) -> np.ndarray:
    mx, mn = np.asarray(x).max(-1), np.asarray(x).min(-1)
    return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-12), 0.0)


def lab_stats(x: np.ndarray) -> tuple[float, float, float]:
    lab = cs.lab_from_code(np.asarray(x))
    return float(np.linalg.norm(lab[..., 1:], axis=-1).mean()), float(lab[..., 0].mean()), float(lab[..., 0].std())


class PackedChain:
    """Direct Python port of jfit.c jf_unpack() + jf_chain_t() on a packed JFT core."""

    def __init__(self, hw: dict):
        self.hw = hw
        self.org = np.asarray(jft.ORG_H, float)
        self.m2 = self._rows(hw["m2"])
        self.m1 = self._rows(hw["m1"])
        self.tone = hw["tone"].astype(float) / 8190.0
        w = hw["ygam"]
        # jfit.c:1039-1041: node 0, then low/high words w1..w8, then node 16.
        self.nodes = np.asarray(
            [w[0] >> 16]
            + [(w[1 + i // 2] & 0xFFFF) if i % 2 == 0 else (w[1 + i // 2] >> 16) for i in range(15)]
            + [(w[8] & 0xFFFF) + (w[16] >> 16) + w[17] - 1],
            float,
        ) / 4095.0
        self.knee = None
        if hw["knee"]:
            den = np.array([1024, 16, 1024, 16, 1024, 16, 1024, 16], float)
            self.knee = np.asarray(hw["knee"], float) / den

    @staticmethod
    def _rows(t) -> np.ndarray:
        # jfit.c:1020-1022 table-order -> rows, /512.
        o = list(t)
        return np.array([o[0:3], [o[4], o[3], o[5]], [o[7], o[8], o[6]]], float) / 512.0

    def __call__(self, xs, sat_gain: float = 1.0, return_raw: bool = False):
        def through(m):
            idx = np.clip(np.asarray(xs, float) @ m.T * 1918.0, 0, 2047)
            return np.stack([np.interp(idx[..., k], np.arange(2048), self.tone[k]) for k in range(3)], -1)

        rgb = through(self.m2)
        if not np.allclose(self.m1, self.m2):
            t1 = through(self.m1)
            sh = 0.299 * (t1[..., 0] - rgb[..., 0]) + 0.587 * (t1[..., 1] - rgb[..., 1]) + 0.114 * (t1[..., 2] - rgb[..., 2])
            rgb = np.clip(rgb + sh[..., None], 0, 1)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        yr, yb = self.hw["ycmat"][0] / 4096.0, self.hw["ycmat"][2] / 4096.0
        y = yr * r + (1 - yr - yb) * g + yb * b
        cb = self.hw["ycmat"][3] / 512.0 * (r - g) + self.hw["ycmat"][4] / 512.0 * (b - g)
        cr = self.hw["ycmat"][5] / 512.0 * (r - g) + self.hw["ycmat"][6] / 512.0 * (b - g)
        if self.knee is not None:
            def bend(v, k):
                neg = v < 0
                kk = np.where(neg, k[2], k[0])
                mm = np.where(neg, k[3], k[1])
                x = np.abs(v)
                return np.sign(v) * np.where(x > kk, kk + (x - kk) * mm, x)
            cb, cr = bend(cb, self.knee[:4]), bend(cr, self.knee[4:])
        th = np.degrees(np.arctan2(cr, cb)) % 360.0
        ch = np.hypot(cb, cr)
        t = th / 15.0
        a = np.minimum(np.floor(t).astype(int), 23)
        f = t - a
        a1 = (a + 1) % 24
        dh = ((np.asarray(self.hw["ceq"][2], float) - self.org + 32768) % 65536) - 32768
        dh = dh * 360.0 / 65536.0
        dd = dh[a1] - dh[a]
        dd = np.where(dd < -15.0, dd + 360.0, dd)  # jfit.c:127-130
        sw = np.clip(np.round(np.asarray(self.hw["ceq"][1], float) * sat_gain), 0, 65535)
        gs = sw / 683.0
        gl = np.asarray(self.hw["ceq"][0], float) / 512.0
        c2 = ch * (gs[a] + (gs[a1] - gs[a]) * f)
        h2 = th + dh[a] + dd * f
        y2 = y + (gl[a] + (gl[a1] - gl[a]) * f - 1.0) * ch
        y2 = np.interp(y2, np.linspace(0, 1, 17), self.nodes)
        cb2, cr2 = c2 * np.cos(np.radians(h2)), c2 * np.sin(np.radians(h2))
        r2 = y2 + 2 * (1 - 0.299) * cr2
        b2 = y2 + 2 * (1 - 0.114) * cb2
        g2 = (y2 - 0.299 * r2 - 0.114 * b2) / 0.587
        raw = np.stack([r2, g2, b2], -1)
        return (np.clip(raw, 0, 1), raw) if return_raw else np.clip(raw, 0, 1)


def candidate_hashes(data: bytes, gains) -> dict:
    """In-memory only: scale the CEQ-S plane and refresh both FNV fields. No JFT is written."""
    s_off = 64 + 24 + 3 * 2048 * 2 + 16 + 24 * 2  # jft.py:344-349: plane L(24), then S(24)
    orig = list(struct.unpack_from("<24H", data, s_off))
    out = {}
    for g in gains:
        nb = bytearray(data)
        words = [max(0, min(65535, int(round(v * g)))) for v in orig]
        struct.pack_into("<24H", nb, s_off, *words)
        pay = bytes(nb[64:64 + jft.PAYLOAD])
        pf = jft.fnv(pay)
        struct.pack_into("<I", nb, 56, pf)                 # lvb.c:593
        struct.pack_into("<I", nb, 12656, pf)              # chart block core FNV (jft.py:314)
        cf = jft.fnv(bytes(nb[12644:12644 + 208]))
        struct.pack_into("<I", nb, 12852, cf)              # chart block FNV
        out[str(g)] = dict(min=min(words), mean=float(np.mean(words)), max=max(words),
                           payload_fnv=f"{pf:08x}", chart_fnv=f"{cf:08x}",
                           sha256=hashlib.sha256(nb).hexdigest().upper())
    return dict(offset=s_off, original=dict(min=min(orig), mean=float(np.mean(orig)), max=max(orig)), scaled=out)


def main():
    data = JFT_PATH.read_bytes()
    u = jft.unpack(data)
    chain = PackedChain(u["hw"])
    pats = np.array([[(v >> 24) & 255, (v >> 16) & 255, (v >> 8) & 255] for v in u["chart"]["patches"]], float) / 255
    target, stored_fit = pats[0::2], pats[1::2]
    st, sf = hsv_s(target), hsv_s(stored_fit)
    ct, lt, _ = lab_stats(target)
    cf, lf, _ = lab_stats(stored_fit)
    de = np.linalg.norm(cs.lab_from_code(target) - cs.lab_from_code(stored_fit), axis=-1)
    conversion = dict(
        match_header=u["chart"]["match"], stats_header=list(u["stats"]),
        chart_target_hsv=float(st.mean()), chart_fit_hsv=float(sf.mean()),
        chart_hsv_ratio=float(sf.mean() / st.mean()),
        chart_target_labc=ct, chart_fit_labc=cf, chart_labc_ratio=cf / ct,
        chart_target_L=lt, chart_fit_L=lf,
        dE_mean_24=float(de.mean()), patches_desat_gt_02=int((sf - st < -0.02).sum()),
        patches_oversat_gt_02=int((sf - st > 0.02).sum()),
        patches_within_002=int((np.abs(sf - st) <= 0.02).sum()),
    )
    # checker_q20.bin: 72 x 3 Q20 samples, rows 24:48 = the 0 EV set (build_sup.py:116-134).
    chk = np.fromfile(CHECKER, dtype="<i4").reshape(-1, 3)[:72] / 2 ** 20
    x0 = chk[24:48]
    out0, _ = chain(x0, 1.0, True)
    q = np.floor(np.clip(out0, 0, 1) * 255 + 0.5)
    validation = dict(max_abs_rgb=float(np.abs(out0 - stored_fit).max()),
                      max_u8_diff=int(np.abs(q - np.round(stored_fit * 255)).max()))
    variants = {}
    for g in GAINS:
        out, raw = chain(x0, g, True)
        lab = cs.lab_from_code(out)
        d = np.linalg.norm(lab - cs.lab_from_code(target), axis=-1)
        variants[str(g)] = dict(hsv=float(hsv_s(out).mean()), labc=float(np.linalg.norm(lab[..., 1:], axis=-1).mean()),
                                L=float(lab[..., 0].mean()), dE_vs_cube_24=float(d.mean()),
                                proxy_match=max(0, 100 - round(10 * float(d.mean()))),
                                raw_clip_pct=float(100 * np.mean(np.any((raw < 0) | (raw > 1), axis=-1))))
    report = dict(jft=str(JFT_PATH), jft_sha256=hashlib.sha256(data).hexdigest().upper(),
                  card_written=False, cube_written=False, jft_written=False,
                  conversion=conversion, emulator_validation=validation,
                  ceq_s_variants=variants, candidate_hashes=candidate_hashes(data, GAINS))
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
