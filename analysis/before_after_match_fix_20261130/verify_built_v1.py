"""Read-only post-build verification of the staged V1 candidate cube.

Checks the built file against the offline simulation, re-reads it from disk,
and confirms the delivered cube is unchanged. Writes only its own JSON report.
No card/JFT/install/package access.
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
NEW = HERE / "before_to_after_gamut90_35.cube"
NEW_REPORT = HERE / "before_to_after_gamut90_35.json"
OLD = pathlib.Path("D:/Setup/GRKit-1.6.3-GR-III-20261118-2106/output/before_to_after.cube")
AUDIT = HERE / "match_variants_audit.json"
BEFORE = pathlib.Path("C:/Users/minhm/Downloads/before.jfif")
AFTER = pathlib.Path("C:/Users/minhm/Downloads/after.jfif")
OUT = HERE / "verify_built_v1.json"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cs = load("cube_studio_verify_v1", ROOT / "tools/cube_studio/cube_studio.py")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def read_cube(path):
    raw = path.read_text(encoding='utf-8').splitlines()
    header = [ln for ln in raw if ln.startswith('#') or ln.startswith('TITLE')
              or ln.startswith('LUT_3D_SIZE') or ln.startswith('DOMAIN')]
    lines = [ln.strip() for ln in raw if ln.strip() and not ln.startswith('#')
             and not ln.startswith('TITLE') and not ln.startswith('LUT_3D_SIZE')
             and not ln.startswith('DOMAIN')]
    tab = np.array([[float(v) for v in ln.split()] for ln in lines], float)
    assert tab.shape == (35937, 3) and np.isfinite(tab).all()
    assert ((tab >= 0) & (tab <= 1)).all()
    return header, np.clip(tab.reshape(33, 33, 33, 3), 0, 1)


def stats(code):
    lab = cs.lab_from_code(code.reshape(-1, 3))
    return dict(L_mean=round(float(lab[:, 0].mean()), 3),
                L_sigma=round(float(lab[:, 0].std()), 3),
                LabC=round(float(np.linalg.norm(lab[:, 1:], axis=-1).mean()), 3),
                HSV=round(float(cs.hsv(np.clip(code, 0, 1))[1].mean()), 4),
                Y_mean=round(float(cs.luma(np.clip(code, 0, 1)).mean()), 4))


def main():
    src = np.asarray(Image.open(BEFORE).convert('RGB'), float)[::4, ::4] / 255
    dst = np.asarray(Image.open(AFTER).convert('RGB'), float)[::4, ::4] / 255
    header, new = read_cube(NEW)
    _, old = read_cube(OLD)
    new_hash, old_hash = sha(NEW), sha(OLD)
    rep = json.loads(NEW_REPORT.read_text(encoding='utf-8'))
    audit = json.loads(AUDIT.read_text(encoding='utf-8'))
    applied = cs.apply_cube(new, src)
    applied_old = cs.apply_cube(old, src)
    sim = audit['variants']['v1_gamut90_35']
    out = dict(card_written=False, jft_written=False, installed=False,
               new_cube=str(NEW), new_sha256=new_hash,
               report_hash_matches=new_hash == rep['output']['sha256'],
               old_cube_sha256=old_hash,
               old_unchanged=old_hash == audit['original_sha256'],
               header=header,
               grid=cs.stats(new),
               grid_matches_simulation=cs.stats(new) == sim['grid'],
               applied_before=stats(applied),
               dE_vs_after=round(float(np.linalg.norm(
                   cs.lab_from_code(applied.reshape(-1, 3)) - cs.lab_from_code(dst.reshape(-1, 3)), axis=-1).mean()), 3),
               dE_vs_original_applied=round(float(np.linalg.norm(
                   cs.lab_from_code(applied.reshape(-1, 3)) - cs.lab_from_code(applied_old.reshape(-1, 3)), axis=-1).mean()), 3),
               note='Offline only. Camera Match of this candidate is UNPROVEN.')
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
