# fpSup LUT port: fp 5.02 → fp L 3.02 — kết luận cuối

## Kết quả biện pháp cuối (V64)

`V64_SKIP_4CALLS` = bỏ hẳn 4 lời gọi helper `0x3124` (thay bằng `movs r0,#0 ; nop`
tại `0x199C / 0x19C4 / 0x19E8 / 0x1A08`), giữ nguyên `0x1A0C cmp r0,#0`,
`0x1A0E beq.w 0x26E2` và exit thường `0x1B22`.

**Kết quả hardware: TREO.**

Suy luận:

| Bản | Chạy helper? | Kết quả |
|---|---|---|
| V62 | Không (exit tại `0x194C`) | **BOOT** |
| V64 | Không (4 call site bị thay) | treo |
| V66 | Có, clamp count `0x5F` ở `0x315C` | treo |
| V67 | Có, mọi loop clamp + force success | treo |

V64 treo dù helper hoàn toàn không chạy → **helper không phải nguyên nhân**.
Điểm chung giữa V64/V66/V67 mà V62 không có là: đoạn `0x194C..0x1A0E` +
success path `0x26E2..0x2752` + exit `0x1B22..`. Trong đó tại `0x1B3A` có
`blx r0` với `r0 = [sp+0x38]` (con trỏ callback lấy từ stack frame), chạy ngay
sau cache flush `blx 0xC000E91C` tại `0x1B36`. Đây là điểm lỗi khả dĩ nhất.

## Kết luận

- Không thể dùng hook/stage2 tail hiện tại trên fp L 3.02. Mọi bản chạy qua
  `0x194C` đều treo, bất kể clamp count, nop nhánh lỗi hay force success path.
- Đã thử đủ 3 cơ chế độc lập: clamp (`0x40`, `0x5F`), triệt tiêu nhánh lỗi,
  bỏ hoàn toàn helper. Không còn thông số nào để chỉnh.
- **Bản giao duy nhất có bằng chứng hardware là `V62_FULL_194C.zip`** — đã boot
  thật trên máy, đúng 14 file, zip integrity OK.

## Bản giao

```
D:\Setup\sigma mod\stages\V62_FULL_194C.zip
sha256 78eca6050fbbe38bc58b27b7a7b0636a4e77a58e9ce871e7396123f1d240567d
LOADER.BIN @0x194C = fef7b9bf  (b.w 0x8C2 — early exit, fake success r0=0)
```

### Giới hạn phải nói rõ

- V62 **chỉ chứng minh máy boot / USB enumerate**. Early-exit có nghĩa là toàn bộ
  tail (`0x194C..`) không chạy.
- **Chưa validate tính năng LUT** (menu fpSup, nạp `.cube`, đổi màu). Không nên
  coi V62 là bản "LUT chạy được".
- Nếu bắt buộc phải có LUT, cần đổi hướng hoàn toàn: tìm hook point khác hoặc
  xây lại cấu trúc context `sl` cho fp L — không phải tiếp tục bisection ở vùng
  `0x1886..0x1B22`.

## Dữ liệu liên quan

- `auto_test.py` / `test_results.csv` — toàn bộ lịch sử test.
- `fast_report.md` — audit: helper `0x3124..0x3384` byte-identical fp↔fp L,
  2 address remap hợp lệ trong vùng treo, 4 firmware key khớp.
- `make_v67.py`, `make_v66.py`, `make_v63.py` — các bản đã thử, để đối chiếu.
- `build_v3.py` — MAP địa chỉ và logic patch gốc.
