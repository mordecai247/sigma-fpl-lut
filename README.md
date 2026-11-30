# sigma mod — curated snapshot + ADD LUT card package (CANDIDATE)

Curated copy from `D:\Setup\sigma mod`, updated 2026-11-30. Not the whole
machine workspace.

**TRẠNG THÁI / STATUS: CANDIDATE, chưa phải release.** `package_release=MUST_STOP`
vẫn giữ nguyên vì chưa có cặp JPG có nhãn COLOR OFF vs LUT cùng cảnh để xác nhận
Match thực tế trên camera.

## Nội dung

- `HANDOVER.md`, `RULES.md`, `REPO_LESSONS.md`, `SESSION_HANDOFF.md`,
  `FINAL_REPORT.md`, `fast_report.md`: lịch sử audit/quy tắc.
- `tools/`: tool build/verify LUT.
- `analysis/before_after_lut_20261130/`, `analysis/before_after_match_fix_20261130/`,
  `analysis/postconvert_sat_jft_20261130/`: bằng chứng offline và cube ứng viên V1.
- `add_lut_CANDIDATE/`: **bộ copy vào thẻ để thêm tính năng LUT** cho
  SIGMA fp L firmware 3.02 + `INSTALL.md` song ngữ Việt/Anh + `SOURCES.tsv`.
- `add_lut_CANDIDATE.zip`: bản đóng gói để tải về. Giải nén giữ nguyên cấu trúc.

Package trước đó chỉ chứa cube (`camera_install_CANDIDATE`) đã được thay bằng
bộ ADD LUT này. Các file audit/simulation before/after đã được bỏ khỏi staging.

## Cố tình không đưa vào

`repos_study/`, `ghidra/`, `software/`, `BACK UP/`, `extracted/`, `diagnostics/`,
`_ARCHIVE/`, `TRIAL_PACKAGE_*`, source/LUT bên thứ ba, `.JFT`, `LUT4.BIN`,
`.bin` dump thẻ, `.zip` khác, `.msi`, `.pcapng`, ảnh JPG/JPEG/PNG/DNG.
`LUT4.BIN` do camera quản lý; JFT do camera convert từ cube.

## Verification

- `MANIFEST.tsv`: mọi file trong staging kèm size + SHA256.
- `add_lut_CANDIDATE/SHA256SUMS.txt`: checksum riêng cho bộ cài.
- `add_lut_CANDIDATE/SOURCES.tsv`: ánh xạ từng file cài về nguồn trong workspace
  và kết quả so sánh read-only với thẻ fp L 3.02 đang audit.

License: **MIT** (`LICENSE`). Published at
https://github.com/mordecai247/sigma-fpl-lut (public, branch `main`).

`package_release` vẫn là `MUST_STOP`; public repo không có nghĩa là LUT đã
được xác nhận trên camera. Chưa có cặp JPG có nhãn COLOR OFF vs LUT cùng cảnh,
nên không khẳng định Match tăng.
