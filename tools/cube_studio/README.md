# cube_studio — tạo cube fpSup "can thiệp sâu" không cần DaVinci Resolve

Chạy hoàn toàn offline trong `D:\Setup\sigma mod`. Không đọc/ghi thẻ, không
viết JFT, không cần Resolve. Chỉ xuất `.cube` + `.json` + preview JPG.

## Chạy nhanh

```powershell
python "D:\Setup\sigma mod\tools\cube_studio\cube_studio.py" `
  --config "D:\Setup\sigma mod\tools\cube_studio\presets\01_vivid_standard.json" `
  --out "D:\Setup\sigma mod\tools\cube_studio\out\my_look.cube" `
  --preview "E:\DCIM\965SIGMA\SDIM1620.JPG" `
  --compare  "E:\DCIM\965SIGMA\SDIM1621.JPG"
```

Kết quả:

- `my_look.cube` — chuẩn fpSup: 33³, red-fastest, 7 decimals, header
  `rec709`/`gamma24`, không tag matrix.
- `my_look.json` — toàn bộ config + stats + hash.
- `my_look_preview.jpg` — ảnh sau khi đi qua cube (nếu dùng `--preview`).

## Nguyên tắc quan trọng (từ K.169)

Muốn màu "đậm" trên máy này là **kéo contrast (`L sigma`)**, không phải tăng
saturation. Cặp cùng cảnh `SDIM1620` (LUT) vs `SDIM1621` (Standard):

| | LUT | Standard |
|---|---|---|
| Lab C (chroma) | 11.26 | 11.41 (gần như bằng) |
| L sigma | 14.64 | 25.56 (gấp 1.75) |

Preset `01_vivid_standard` dùng op `lab_transfer` — truyền **cả mean lẫn sigma**
của Lab, nên khớp reference tốt hơn S-curve thường.

**Bẫy đã đo được**: dùng `contrast` S-curve cho ra `L sigma 25.40` (khớp target
25.56) nhưng làm ảnh tối này sáng thêm `+21 L*` (`L_mean 36 → 58`). Vì vậy
preset chuyển sang `lab_transfer`. Kết quả selftest (cube → ảnh → so với
SDIM1621): `ΔL_mean +0.70, ΔL_sigma −1.08, ΔLabC −0.37, ΔHSV +0.013`.

`saturation`/`hsl` chỉ nên dùng khi bạn thật sự muốn đổi hue/chroma, không
phải để chữa "nhạt". `contrast` vẫn hữu ích cho grade sáng tạo; nếu dùng,
chọn `pivot 0.3` thay vì `0.18` (cùng cường độ thì `0.18` clip ~6% so với 1.2%).

Muốn **tự đo từ 2 JPG** thay vì gõ tay stats, dùng op
`lab_transfer_from_images` — xem mục tiếp theo. Tool anh em
`tools/make_cube_from_reference/make_cube_from_reference.py` (K.171) làm cùng
việc nhưng chỉ có mỗi phép transfer này.

## Các phép xử lý (_ops_)

Config là JSON: `{"title":..., "size":33, "ops":[ {...}, {...} ]}`. Các op
được áp **theo thứ tự**.

| op | tham số | tác dụng |
|---|---|---|
| `exposure` | `stops` | tăng/giảm sáng ở linear light |
| `white_balance` | `temperature` (-100..100), `tint` (-100..100) | cân bằng trắng |
| `contrast` | `amount`, `pivot` (0..1), `per_channel` | S-curve quanh pivot; **lực chính cho "đậm"** |
| `tone_curve` | `points: [[x,y],...]` tăng dần | curve tổng hoặc từng kênh |
| `saturation` | `gain`, `method: hsv\|lab`, `soft` | soft gain không tăng clipping |
| `vibrance` | `amount` | đẩy màu đã nhạt, giữ màu đã đậm |
| `hue_shift` | `degrees` | quay toàn bộ hue |
| `hsl` | `ranges: [{hue_center, hue_width, hue_delta, sat_gain, light_delta}]` | chỉnh chọn lọc từng dải màu (cam, xanh lá, da...) |
| `color_balance` | `lift, gamma, gain` (mỗi cái `[r,g,b]`) | grade kiểu ASC/CDL |
| `split_tone` | `shadow, highlight, balance, amount` | nhuộm bóng/highlight |
| `channel_mixer` | `matrix` 3×3 | trộn kênh (matrix màu tuỳ ý) |
| `gamut_compress` | `threshold, strength` | nén highlight quá gắt, giảm chroma vùng quá sáng |
| `lab_adjust` | `l_gamma, a_gain, b_gain, chroma_gain` | chỉnh trực tiếp Lab |
| `lab_transfer` | `src_mean, src_sigma, dst_mean, dst_sigma` (mỗi cái `[L,a,b]`), `winsor` | khớp **chính xác** mean/sigma của ảnh reference (phương pháp K.169) |
| `lab_transfer_from_images` | `source`, `target` (đường dẫn JPG), `winsor`, `stride` | tự đo stats từ 2 ảnh cùng cảnh rồi transfer |

### Khớp ảnh reference mà không gõ số

```json
{
  "title": "auto match my reference",
  "ops": [
    {"op": "lab_transfer_from_images",
     "source": "E:/DCIM/965SIGMA/SDIM1620.JPG",
     "target": "E:/DCIM/965SIGMA/SDIM1621.JPG",
     "winsor": 4, "stride": 4}
  ]
}
```

> Ảnh `source` phải là **input render** (LUT tắt / chế độ nền), không phải ảnh
> output của cube cũ — nếu không phép transfer sẽ bị áp hai lần.

### Ví dụ config tự do

```json
{
  "title": "my custom punch",
  "size": 33,
  "ops": [
    {"op": "contrast", "amount": 9, "pivot": 0.18},
    {"op": "hsl", "ranges": [
      {"hue_center": 30, "hue_width": 28, "sat_gain": 1.3},
      {"hue_center": 205, "hue_width": 35, "sat_gain": 0.85}
    ]},
    {"op": "split_tone", "shadow": [0.02,0.01,0.05],
     "highlight": [0.05,0.03,0], "amount": 0.3},
    {"op": "gamut_compress", "threshold": 0.92, "strength": 0.3}
  ]
}
```

## Đọc report để chỉnh

Trong `my_look.json` có 3 nhóm stats:

- `preview.input_stats` / `preview.output_stats` / `comparison.stats` —
  **đây là số để so sánh**, vì nó đo trên ảnh thật. Chạy với `--preview` và
  `--compare` rồi so `output_stats` với `comparison.stats`:
  `L_sigma` quyết định đậm/nhạt, `LabC_mean` là chroma, `HSV_sat` là saturation,
  `clip_frac` là tỉ lệ kênh chạm 0/1.
- `grid_stats.*` — đo trên **grid đồng nhất** `[0,1]³`, phân bố không giống ảnh
  nên **không so trực tiếp** với `comparison.stats`. Chỉ dùng để nhận diện cube
  bị hỏng (ví dụ `L_mean` ~96 / `L_sigma` ~2 là cube gần như trắng — từng xảy ra
  do bug `gamut_compress`, đã sửa).
- `output.*` — hash, số dòng, `finite`, `clamped` để audit trước khi cài.

## Cài lên thẻ

1. Copy `.cube` vào `E:\fpSup\LUT\`.
2. Tắt/bật nguồn → camera quét row mới.
3. LUT manager → AEL → Further Options → Color Matrix = **Standard** (hoặc Off
   nếu ảnh nguồn chụp COLOR OFF) → Color space `rec709` / Gamma `gamma24`.
4. OK → On → đợi camera convert → pick tile → chụp cặp có nhãn để verify.

Không tự viết JFT. fpSup `amount` bị cap ở 100 (`lut4.c:367`) và đang ở 100,
`color_ui.c` không có nút saturation — **cube payload là lever duy nhất**.

`package_release` vẫn `MUST_STOP` cho tới khi có cặp JPG có nhãn.
