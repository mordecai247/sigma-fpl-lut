# Tự làm cube fpSup ra màu "đậm"

## 1. Nguyên tắc quan trọng nhất

Từ vụ 29/11/2026 (xem `HANDOVER.md` K.169): ảnh LUT `SDIM1620` và ảnh
Standard `SDIM1621` **cùng cảnh** có:

| | LUT | Standard |
|---|---|---|
| Lab C (chroma) | 11.26 | 11.41 (gần như bằng nhau) |
| L sigma (contrast) | 14.64 | 25.56 (gấp 1.75) |

Nên "nhạt" trên máy này là **mất contrast**, không phải thiếu saturation.
Muốn đậm: đáp án mặc định là kéo `L sigma`, không phải tăng saturation.
`--sat-gain` chỉ là mức chỉnh phụ sau khi đã khớp contrast.

fpSup không có nút saturation cho JPEG/LV: `lut4.c:367` cap `amount` ở 100
(và đang ở 100), `color_ui.c` không có control saturation, `matrix` chỉ là key
cho tag DNG. **Cube payload là lever duy nhất cho ảnh JPEG.**

## 2. Cách dùng tool (khuyến nghị)

Chụp **2 ảnh cùng cảnh, cùng曝光, cùng khung hình**:

- `SOURCE_LOOK.jpg`: ảnh chụp với **LUT tắt** (hoặc chế độ màu nền bạn sẽ dùng).
- `TARGET_LOOK.jpg`: ảnh có look bạn muốn (ví dụ COLOR=Standard, hoặc ảnh đã
  grade trong Resolve).

> **Bẫy hay gặp**: KHÔNG dùng ảnh đã có LUT (như `SDIM1620.JPG`) làm source
> cho một cube mới. Ảnh đó là **output** của cube cũ, không phải input render
> của camera. Dùng nó làm source sẽ áp transform hai lần. Nếu bạn chỉ muốn
> hiệu chỉnh look đang chạy, hãy compose phép hiệu chỉnh vào cube cũ (cách
> mình làm ở K.169) thay vì build cube mới từ ảnh output.

```powershell
python "D:\Setup\sigma mod\tools\make_cube_from_reference\make_cube_from_reference.py" `
  "SOURCE_LOOK.jpg" "TARGET_LOOK.jpg" `
  "D:\Setup\sigma mod\cube_tu_lam.xml.cube" `
  --winsor 4 --stride 4 --title "my vivid look"
```

Tool ghi **duy nhất** file `.cube` và file `.json` cùng tên. Không đụng thẻ.

Đọc báo cáo:

- `sigma ratio L/a/b` — nếu `L > 1` là cube sẽ tăng contrast. Đây là số bạn
  cần quan tâm.
- `predicted HSV sat` so với `target HSV sat` — nên gần nhau.
- Nếu `L ratio` ~1 mà bạn vẫn thấy nhạt, tăng `--sat-gain 1.3` (tối đa thử
  1.8); soft gain không làm tăng clipping.

## 3. Cài lên thẻ (đúng path native)

1. Copy `.cube` vào `E:\fpSup\LUT\`. **Không tự viết JFT** — camera convert.
2. Tắt/bật nguồn để camera quét row mới.
3. LUT manager → AEL → Further Options → **Color Matrix = Standard** (nếu ảnh
   target chụp ở chế độ màu có màu; để Off nếu target chụp ở COLOR OFF).
   Color space / Gamma phải khớp header: `rec709` / `gamma24`.
4. OK → On → đợi convert xong → pick tile → chụp cặp có nhãn để verify.

## 4. Yêu cầu định dạng cube (để fpSup đọc được)

- `LUT_3D_SIZE 33` → đúng 35937 dòng, thứ tự **red fastest**
  (vòng b → g → r). Tool đã làm đúng.
- 7 chữ số thập phân, giá trị `[0,1]`, không NaN/Inf.
- Header:

```text
TITLE "..."
# FPSUP_INPUT_COLOR_SPACE rec709
# FPSUP_INPUT_GAMMA gamma24
LUT_3D_SIZE 33
DOMAIN_MIN 0.0 0.0 0.0
DOMAIN_MAX 1.0 1.0 1.0
```

- Không tự thêm `FPSUP_COLOR_MATRIX` nếu muốn để UI quyết định; tag này chỉ
  đổi DNG tag, không đổi màu JPEG.

## 5. Cách làm bằng DaVinci Resolve (path chính thức của fpSup)

1. Chụp DNG, mở trong Resolve, đặt Color Space/Gamma đúng với sẽ set trên máy.
2. Grade: chỉnh **Contrast/Pivot** trước, Saturation sau (vừa phải).
3. Export `.cube`, giữ nguyên header author tags ở trên, copy vào `LUT/`.
4. Convert trên máy như mục 3.

Guide: https://ijigen.github.io/fpSup/guide/lut.html

## 6. Kiểm tra lại sau khi chụp

So sánh 2 JPG cùng cảnh bằng script đo Lab/HSV; mục tiêu là `L sigma` của
ảnh LUT tiệm ảnh target, `Lab C` không cần tăng nhiều.
`package_release` vẫn `MUST_STOP` cho tới khi có cặp JPG có nhãn.
