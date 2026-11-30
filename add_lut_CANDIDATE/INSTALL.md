# ADD LUT CARD PACKAGE — CANDIDATE

## Phiên bản hỗ trợ / Supported camera

**SIGMA fp L — firmware 3.02 only.** Không dùng cho SIGMA fp 5.02 hay firmware
khác. Package này dựng lại đúng trạng thái thẻ đã audit: loader `52EA05B8...`,
COLS hybrid10 `3883E2AE...`, UI fp L. Đây là **CANDIDATE**, không phải release.

`package_release=MUST_STOP` cho đến khi có cặp JPG có nhãn COLOR OFF vs LUT
cùng cảnh. Chưa có bằng chứng rằng camera Match tăng từ 55%.

---

## VIỆT NAM

### Những gì được copy vào thẻ

Chỉ copy hai mục này vào **root của thẻ**:

- `AutoRun.txt`
- `fpSup/` (giữ nguyên cấu trúc con `UI/` và `LUT/`)

Không copy `INSTALL.md`, `SHA256SUMS.txt`, `SOURCES.tsv` hay file zip vào thẻ.

**KHÔNG** ghi đè/xóa `fpSup\LUT4.BIN`. Camera tự quản lý file này.
**KHÔNG** tạo/sửa `fpSup\LUTDATA\*.JFT`; camera tự convert từ `.cube`.

### Cài đặt

1. Tắt máy, tháo thẻ, cắm vào PC. **Backup toàn bộ thẻ** trước khi làm.
2. Nếu thẻ còn các sup v3 cũ `fpSup\NN*.BIN`, xóa chúng (loader v4 không nạp
   và có thể bị lẫn). Giữ nguyên mọi file khác.
3. Copy `AutoRun.txt` và thư mục `fpSup/` từ package vào root thẻ. Nếu trùng
   tên, backup bản cũ trước; không ghi đè mù quáng.
4. Vào camera: Instant Start **OFF**, Fast Start **OFF**, trang fpSup **ON**
   (tab SYSTEM, sau trang cuối). Khởi động lại nếu cần.
5. Mở SupManager → bật fpSup. Vào COLOR / LUT manager, chọn
   `before_to_after_gamut90_35`.
6. Settings: Color space **Rec.709**, Gamma **Gamma 2.4**, Amount **100**.
   Color matrix: **Off** nếu footage gốc quay COLOR OFF; **Standard
   (`sdim1621` trong thẻ)** nếu quay chế độ Standard.
   **Không tăng Saturation trong menu máy để đè lên LUT.**
7. Bật **On**, đợi camera tự convert. Ghi lại số Match/dE nếu máy hiển thị.
8. Chụp thử cùng một cảnh: một ảnh COLOR OFF, một ảnh đã bật LUT, đặt tên
   có nhãn. Đây là điều kiện bắt buộc trước khi gọi là release.

### Rollback

- Tắt LUT (Off) trong LUT manager.
- Khôi phục bản backup thẻ nếu cần.
- Nếu chỉ muốn gỡ LUT ứng viên: xóa đúng
  `fpSup\LUT\before_to_after_gamut90_35.cube`; **không xóa `LUT4.BIN`**.
- Nếu máy treo: tắt nguồn hẳn, tháo pin, cắm lại thẻ, rồi khôi phục backup.

---

## ENGLISH

- Supported: **SIGMA fp L firmware 3.02 only**. Not for SIGMA fp 5.02.
- CANDIDATE, not a release. Backup the whole card first.
- Copy only `AutoRun.txt` and the `fpSup/` folder to the card root. Do not copy
  the docs or zip. Do not overwrite `fpSup\LUT4.BIN` and do not hand-edit
  `fpSup\LUTDATA\*.JFT`; the camera manages both.
- Remove old v3 sup files `fpSup\NN*.BIN` if present.
- Camera: Instant Start OFF, Fast Start OFF, fpSup page ON (SYSTEM tab).
- Select the cube, set Rec.709 / Gamma 2.4 / Amount 100 / matrix Off for
  COLOR OFF footage or Standard (`sdim1621` on the card) for Standard footage.
  Do not increase camera Saturation to compensate for the LUT.
- Turn On, let the camera convert, record Match/dE, then shoot a labelled
  COLOR OFF vs LUT pair before calling this a release.
- Rollback: turn LUT Off, restore the card backup, or remove only the copied
  cube. Never delete `LUT4.BIN`.
