# RULES (5 hard rules — user requires ALWAYS follow)

Generated: 2026-11-26. Source: user message ("hãy ghi nhớ các yêu cầu của tôi thành rule và luôn luôn follow").
Updated: 2026-11-27 per user: "loại bỏ tất cả cac rule nền, chỉ follow 4 rule cứng của tôi".
Updated: 2026-11-29 per user: "thêm rule: tất cả các bản build đều cần được lưu lại trong folder sigma mod".
All background rules are removed. Only R1–R5 below remain.

## R1 — Bám sát fpSup, tuyệt đối không đoán mò
- Mọi địa chỉ, cấu trúc, thuật toán phải có evidence từ `repos_study/fpSup-src`
  hoặc firmware/dump đã chứng minh (`analysis/ROOT_DUMP_20261122.md`,
  `analysis/CEQ_FPL302_SHADOW_MAP.md`, `analysis/FPSUP_RGB_MECHANISM_FPL.md`).
- KHÔNG thử địa chỉ "có vẻ đúng", KHÔNG test đoán (extreme value, in-place write,
  timing hack) khi fpSup có cơ chế đã định nghĩa sẵn.
- Nếu fpSup làm qua `lvb_build` + `lvb_rec` + COL-Share → phải port đúng cơ chế đó,
  kể cả khi phức tạp. Không rút gọn thành write in-place rồi hi vọng nó chạy.
- Mọi build mới phải giải thích rõ: nó làm theo fpSup ở bước nào, evidence ở đâu.

## R2 — Audit + mô phỏng TRƯỚC khi release build
- Trước khi đóng gói/release bất kỳ build nào, bắt buộc có đủ:
  1. **Audit** kết quả kiểm tra build, địa chỉ, cấu trúc, bounds, relocation.
  2. **Mô phỏng**/logic harness hoặc disasm/dump so sánh chứng minh giá trị ghi ra
     đúng trước khi đưa build cho user test.
- Không đưa build cho user khi chưa có cả hai kết quả trên.

## R3 — Cập nhật tiến độ liên tục
- `D:\Setup\sigma mod\HANDOVER.md` phải được cập nhật **ngay** sau mỗi thay đổi,
  mỗi build, mỗi kết quả test của user, mỗi phát hiện mới.
- Mọi trial ghi rõ: mục đích, cơ chế fpSup tương ứng, evidence, audit, mô phỏng,
  kết quả test, bước tiếp theo.

## R4 — MỤC TIÊU SỐ 1: convert 3D `.cube` theo đúng fpSup
- Mục tiêu KHÔNG phải "đọc cube lúc chạy" rồi tự chế công thức fit.
- Mục tiêu là convert `.cube` theo đúng phương pháp fpSup: cube → JFT
  (joint-fit: tone curves 2048×3 + matrix Q9 + CEQ + YGAM + knee), rồi áp dụng
  qua ISP root đúng cơ chế fpSup (`lvb_build` + `lvb_rec`, COL-Share/COLOR list).
- Mọi build phải bám sát đường convert của fpSup (`jft.py` / `jfit.c` / `conv.c`
  / `lvb_fit`); KHÔNG thay bằng matrix fit tự chế, CEQ residual tự chế, hay extreme test.
- Trial 43/60 (cube 2³ tạo sẵn, fit 3×3) chỉ là fallback — KHÔNG phải mục tiêu số 1.

## R5 — Lưu lại MỌI bản build trong `D:\Setup\sigma mod`
- Mọi bản build/trial (COLS.BIN, LUT4.BIN, `.o`, `build_records`, log/audit/
  simulation, script tạo bản đó) phải được ghi ra một thư mục riêng, có tên
  duy nhất, nằm trong `D:\Setup\sigma mod` (hiện tại là `analysis/out_*` và
  `analysis/backups`).
- KHÔNG ghi đè, xóa, dọn dẹp hay tái sử dụng thư mục/build cũ khi tạo bản mới.
  Bản bị loại vẫn giữ lại kèm trạng thái `superseded` trong HANDOVER.
- `E:\fpSup` chỉ là nơi cài để test, KHÔNG phải nơi lưu trữ. Sau mỗi lần cài
  phải còn một bản đối chiếu trong `D:\Setup\sigma mod` và một backup thẻ mới.
- Mọi script cài/rollback cũng phải nằm trong `D:\Setup\sigma mod`.

(No other rules apply.)
