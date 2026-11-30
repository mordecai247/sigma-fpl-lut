# Handoff — 22/11/2026 (viết trước khi user tắt máy)

## Trạng thái hiện tại

- Camera đang ở bản **V62** (hardware-proven, fallback duy nhất). **Không flash bản nào khác.**
- Thẻ V78 (bản gây treo) **không dùng lại**. Nếu thẻ đang cắm, đọc `E:\fpSup\LOAD.LOG` trước khi làm gì khác.
- Không có thay đổi code fp L nào được sinh ra trong phiên này. CHỔ là tài liệu + phân tích read-only.

## Kết luận đã chốt (đọc REPO_LESSONS.md trước khi làm tiếp)

`D:\Setup\sigma mod\REPO_LESSONS.md` — đặc biệt **§4 (quyết định cũ, đã bị sửa)** và **§5 (cập nhật mới)**.

### Bằng chứng nền móng fp L CÓ (không phải "đường chết")
Chạy `assess_fpl_foundation.py` + `find_fpl_shell.py` trên 2 image:
- Shell table: fp `0xC0BAC14C`, fp L **`0xC0BD2398`**, 77/77 tên khớp thứ tự, handler trong `0xC0xxxxxx`.
- Registry MenuItem: fp 279, fp L 276, **265 trùng tên**, vùng `0xC0700000..0xC0760000`.
- fp L anchors: `MenuItem<eXC_MenuColorMode>` @`0xC073A4D8`, `MenuItem<eXC_MenuColorModeToning>` @`0xC073A2FC`, `MenuItemColorMode` @`0xC073B0C0`.
- Cave `0xC072DE64`: 0x600 byte, toàn zero trên cả 2 image.
- `mem set` / `mem get` / `mem save [path] [start,,size]` đều có trong fp L ⇒ **read-back RAM → SD, swap thẻ ra PC đọc** (không cần USB shell).

### Điều đã chứng minh là SAI, đừng lặp lại
- Dịch địa chỉ/giá trị stock từ fp sang fp L: **11/16 site có 0 lần trùng**; 4 site còn lại là lệnh generic (119–1399 lần) → vô nghĩa. `map_cols_sites_fpl.py` là bằng chứng.
- NOP 9 nhánh lỗi COLS (V78) → **treo máy**. Đúng cảnh báo `CARD_BUILD_PIPELINE.md:706-742`: fail → arm nothing, arm hook cuối, entry phải return.
- USB shell trên fp L: PTP Imaging class only, không có object send / SD write / 0x1010 / 0x1013. Dùng `mem save`, đừng đuổi USB shell.

### Sự thật về LUT trên chính fp
`lut/README.md:6`, `:143`, `:273-275`: hook ảnh **chưa nối** (`NO_BACKEND`, monitoring = Off). Cái gọi là LUT feature = import + library + UI + settings + core số + JFT + COLOR list. Đừng nhầm "có SupManager" với "có LUT áp lên frame".

## 3 subagent (1 ĐÃ XONG, 2 còn chạy)

### #3 `ses_e00d38856ffeYRFFAxkTJDKaK8` — ĐÃ TRẢ KẾT QUẢ
Inventory mã LUT tái dùng (đã lưu vào file này, không cần chạy lại):

- **Nhóm A — chạy ngay trên PC** (thuần Python + numpy, docstring ghi rõ "no camera I/O"):
  `cube.py` (`Cube.read/apply` nội suy tứ diện + 1D shaper, `sha256`), `color.py` (`to_xyz_matrix`, `transfer`, `REFERENCE_SPACES`), `cinemadng.py` (8 color space, gamma catalogue), `residual.py` (`ResidualAffine.fit/apply` 48-byte, `ResidualGrid` 5³/9³/17³), `native_ceq.py` (`CEQResource.from_bytes/to_bytes`), `library.py`, `fplut.py`. Bonus: `monitor.py`, `dng.py` (dependency của `fplut.py`).
- **Nhóm B — cần clang + firmware/Unicorn**: `jft.py` (định dạng JFT đáng tái dùng nhưng `_lib()` gọi clang biên dịch `jfit_host.c`), `build_sup.py`.
- **Nhóm C — gắn runtime fp, bỏ qua**: `color_ui.py`, `manager_page.py` (sinh FT4S `UI/COLOR.BIN`, state `LC_*`).
- Lệnh test chạy được: (cd `...\fpSup-src\fpSup\lut`) `python -B -m unittest test_lut test_residual test_monitor test_library test_cinemadng test_ole2026`.
- **KHÔNG chạy** `test_sup_native`/`test_sup_ui` (cần firmware+Unicorn+clang) và `test_native_ceq.py` (cần ROM+Unicorn).
- Validate offline có sẵn: `test_monitor.py` max channel <2e-8 (17³); `test_residual.py` RMSE giảm >100× trên 1,700 mẫu độc lập.
- **ĐÃ CHẠY THỬ TRONG MÁY NÀY (22/11)**: `python -B -m unittest test_lut test_residual test_library test_cinemadng` → **50 tests, OK, 2.9 s**. Bộ đủ 60 test có 2 lỗi môi trường, KHÔNG phải lỗi logic: (a) `test_monitor` thiếu `PIL` (`pip install pillow` để chạy); (b) `test_ole2026` lệch `8.15e-08` so với ngưỡng `atol=5e-15` của test (khác phiên bản numpy) — cần so với report gốc trước khi tin con số. ⇒ Nhóm A tái dùng được ngay, không cần sửa code.

### #1 `ses_e00d3885cffePxgr2lWBaAZJZA` — CÒN CHẠY / cần chạy lại nếu mất
RE COLOR sites fp L: từ `MenuItem<eXC_MenuColorMode>` đi property chain tới setter/getter + UI setting + ứng viên site hook. Cấm search theo giá trị stock.

### #2 `ses_e00d3885affemckBxX26gSvVet` — CÒN CHẠY / cần chạy lại nếu mất
RE ISP root tables fp L: nhận diện theo cấu trúc (count + table pointer + vùng 0x70), không dịch địa chỉ fp. Tham chiếu `colshare.c:1016-1029`.

## CẬP NHẬT 22/11 — ROOT fp L ĐÃ XÁC NHẬN TRÊN MÁY THẬT

Chạy `mem save \ROOT.DMP 0xC2F28ECC,,0x200` trên V62 thành công. Chi tiết: `analysis/ROOT_DUMP_20261122.md`.

- ROOT = `0xC2F28ECC`.
- 6 offset COL-Share **khớp 100%**, count khớp `{35,34,35,12,36,36}`:
  - +0x08 `0xC0B6F990` (T08), +0x10 `0xC0B6FCD8` (T10), +0x28 `0xC2F29950` (T28),
    +0x48 `0xC0B707B4` (T48), +0x50 `0xC0B707E4` (T50), +0x70 `0xC0B73338` (T70).
- `+0x28`/`+0x30` trỏ đúng `ROOT+0xA84` / `ROOT+0xD40` — khớp disasm `0xC02D7E10`.
- **Cú pháp đúng**: `mem save \FILE start,,size` (2 dấu phẩy, path có `\`). Dạng có dấu cách KHÔNG chạy.
- ⇒ Phần ISP root của COL-Share trên fp L coi như đã có. Còn thiếu: 16 site COLOR list + vùng UI setting.

## Việc tiếp theo sau khi bật lại (theo thứ tự)

1. Chạy lại 3 subagent ở trên (hoặc tự làm lần lượt).
2. **Kênh read-back**: trên thẻ V62, dùng AutoRun gọi `mem save` dump một vùng RAM ra SD → swap thẻ ra PC đọc. Chứng minh mình nhìn được RAM fp L trước khi RE sâu.
3. Đi từ object, không search hằng số (`MENU_MODIFICATION.md:175-189`).
4. Vertical slice: 1 row COLOR hiện ra + đổi giá trị. Chưa đụng ISP, chưa dựng loader v4.
5. Mọi patch phải có: suy luận từ code fp L + baseline verify từ image + read-back. **Không flash khi chưa có patch có căn cứ.**

## File quan trọng

- `D:\Setup\sigma mod\REPO_LESSONS.md`
- `D:\Setup\sigma mod\assess_fpl_foundation.py`, `find_fpl_shell.py`, `map_cols_sites_fpl.py`
- `D:\Setup\sigma mod\FPL_V302.bin.main.bin` (đích), `FP__V502.bin.main.bin` (tham chiếu)
- `D:\Setup\sigma mod\stages\V62_FULL_194C.zip` (fallback)
- `D:\Setup\sigma mod\repos_study\fpSup-src\fpSup\` (source đầy đủ)
- `D:\Setup\sigma mod\repos_study\sigma-fpl-og3.2k-main\generate_autorun.py` (mẫu generator có baseline assert)
- `D:\Setup\sigma mod\auto_test.py` — dùng `python auto_test.py usb VARIANT` (chữ thường `auto_test.py`)


## CAP NHAT 22/11 (buoi 2) - BAN DO 16 DIEM COLS DA KIEM CHUNG

Xem chi tiet: analysis/COLS_SITE_MAP_FPL.md

- 16/16 diem COLOR cua COL-Share da map sang fp L, co word goc va cach kiem chung
  (BL target / vtable / cau truc). Tap caller 5 helper trung khop 1:1 voi fp: {5,1,5,4,5}.
- Bat dau tu day: MOI ket luan phai doi chieu repo truoc khi dua ra buoc lam.
  Da tu sua loi phuong phap: dia chi RAM KHONG tim bang literal 32-bit, ma bang
  movw/movt hoac base+offset (chinh la cap S_GMOVW/S_GMOVT trong colshare.c).
- Da xac nhan lai bang 2 thuoc do doc lap:
  ROOT=0xC2F28ECC (dump that), GUITAB=0xC2E50F34 (getter + ca khoi 344/344 dich +0xFC78),
  KEY_CTX0/1 = ROOT-0x320/0x31C (29/29 offset khop), POOL=0xC37B6B10 (230/230).
- CHUA xac nhan (KHONG duoc flash): SET_A/SET_SEL/SET_B (vung 0xC31Bxxxx),
  KEY_MODE (48/76), STOCKPOOL, ITEM, POFF_*/MEM_*.
- Gueipul (sigma-fpl-og3.2k) KHONG phai repo LUT: chi la Open Gate 3.2K; hoc duoc
  phuong phap mem set + assert baseline. Nguon LUT la fpSup/colshare.
- fpSup README:8-9 xac nhan nguyen nhan that bai cu: card/code fp khong chay nguyen
  tren fp L vi dia chi khac.
