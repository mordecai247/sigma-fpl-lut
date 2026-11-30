# Bài học từ 2 repo GitHub (check lại 22/11/2026)

Nguồn đã tải về máy:

- `ijigen/fpSup` (main, commit `eda5b21` ngày 19/11/2026): docs tại `repos_study/fpSup_docs/`.
- `gueipul/sigma-fpl-og3.2k` (main, 1 commit ngày 20/11/2026): `repos_study/sigma-fpl-og3.2k-main/`.

## 1. fpSup từ chối fp L — dứt khoát

`repos_study/fpSup_docs/README.md` + trang `guide.html`:

> "SIGMA fp only. Not the fp L — it has a different sensor, and nothing here works on it."
> "Ver.5.02 only — not '5.02 or newer'. The card writes to fixed addresses in Ver.5.02; on any other version those addresses are wrong."

=> Không có bản fp L để copy. Dịch địa chỉ fp + delta sang fp L là đi ngược lại tài liệu của chính tác giả. Đây là nguồn gốc của vụ `install failed` / treo.

## 2. Cách Gueipul làm trên đúng fp L 3.02

`repos_study/sigma-fpl-og3.2k-main/generate_autorun.py`:

- AutoRun chỉ có `display monitor`, các dòng `mem set`, rồi `echo`.
- **Không** loader, **không** BIN, **không** hook, **không** entry.
- Mỗi patch là `(địa chỉ fp L, expected_old, new_value)`; `read_u32()` đọc `firmware` và soát `expected_old` trước khi ghi.
- Chạy trên đúng model + đúng firmware; sai là treo (README dòng 28).

=> Đây là khuôn mẫu phải dùng cho fp L: patch trực tiếp cấu trúc native của `FPL_V302.bin.main.bin`, sinh bởi script có baseline verify, không dịch binary của fp.

## 3. Luật load của fpSup — V78 vi phạm trực tiếp

`repos_study/fpSup_docs/research/SUP_BUILD_RULES.md` dòng 14-17, 29-30, 47-51, 65, 69:

1. Tính năng mới nằm trong BIN, dùng chung loader; không nhân bản loader/stage2.
2. **entry phải return**; việc resident nằm ở worker/task riêng.
3. Giữ 2 pass + ABI cũ; không thêm pass 3, không tự giải nghĩa r0.
4. Update tương thích chỉ thay BIN; không thêm hash/version/pair ID.
5. `r0` của entry là **địa chỉ thực thi của chính nó**, không phải config/pool/success flag.
6. "entry được gọi" **không** nghĩa là mọi sup đều chạy xong; chain không đọc r0.

`repos_study/fpSup_docs/projects/usb-shell-sup/notes/CARD_BUILD_PIPELINE.md` dòng 706-742:

```
loader: config staging (fail => làm gì cũng không)
stage2 pass1: đặt section firmware -> publish -> CALL entry
entry: config riêng -> publish pool -> ghi pointer -> **arm hook CUỐI CÙNG** -> RETURN
stage2 pass2: đặt section offset pool -> publish -> provision -> arm abort
```

> "**配置失敗就什麼都不 arm。** 半個能用的卡比不能用的更糟" — cấp phát fail thì **không arm cái gì**.
> "**arm hook 放最後。**" — arm hook ở bước cuối, sau khi mọi thứ đã sẵn sàng.
> "entry không return: ... không ai còn sống để báo cáo."

=> V78 NOP 9 nhánh lỗi trong COLS = ép chạy tiếp với state hỏng rồi arm hook => **treo đúng như repo cảnh báo**. Bỏ V78. Không NOP nhánh lỗi nữa.

`JOURNEY.md` dòng 210-215:

> "measure the same thing with two independent rulers, bisect step by step, and read back after writing to confirm."
> "When it hangs, preserve the evidence first. Read the card first, then reboot."

=> Mọi patch sau này phải có (a) suy luận từ code fp L, (b) verify baseline từ firmware image, (c) read-back; khi treo thì đọc thẻ trước.

## 4. Quyết định

- Dừng mọi thử nghiệm phần cứng trên bản dịch binary fp (V73-V78). Fallback = V62.
- Không flash bản nào cho đến khi có patch native fp L được suy ra từ `FPL_V302.bin.main.bin` và verify bởi script kiểu Gueipul.
- Hướng làm: RE COLOR list + đường vào color hardware **trên chính fp L 3.02**, rồi sinh AutoRun `mem set` thuần như repo Gueipul. Không dùng loader/COLS/SUPMGR của fp.
- Nếu không tìm được cấu trúc native có căn cứ => báo dừng, không tự dựng patch.

## 5. Cập nhật cùng ngày — fp L CÓ nền móng (sửa kết luận ở §4)

Chạy `assess_fpl_foundation.py` + `find_fpl_shell.py` trên 2 image (read-only):

- **Bảng shell 77 lệnh**: fp @`0xC0BAC14C`, fp L @`0xC0BD2398`. **77/77 tên khớp đúng thứ tự**, handler đều nằm trong `0xC0xxxxxx`. Cấu trúc `{char name[0x14]; u32 handler}` giữ nguyên.
- **Registry MenuItem**: fp 279 item, fp L 276 item trong `0xC0700000..0xC0760000`; **265 tên trùng**. fp L có `MenuItem<eXC_MenuColorMode>` @`0xC073A4D8`, `MenuItem<eXC_MenuColorModeToning>` @`0xC073A2FC`, `MenuItemColorMode` @`0xC073B0C0`.
- **Cave `0xC072DE64`**: 0x600 byte, **0 byte khác 0 trên cả 2 image**.
- **Read-back**: chuỗi usage `mem set` / `mem get` / `mem save [path] [start,,size]` đều có trong fp L (offset `0xBE2FBA`/`0xBE2FBE`/`0xBE2FCA`). `mem save` ghi RAM → SD = kênh đọc lại **không cần USB shell**, chỉ cần swap thẻ vật lý.

=> Sửa §4: **không phải "không có đường đi"**. Đường "dịch binary fp sang fp L" vẫn chết (đã chứng minh), nhưng đường **"xây lại bằng chính phương pháp fpSup trên fp L"** là khả thi về mặt nền móng: lớp 0 (AutoRun + mem set) và lớp 1 (RE có read-back) đã có sẵn. Còn lớp 2 (loader/claim) và lớp 3 (LUT: site COLOR, root ISP, JFT, UI) phải dựng mới bằng RE trên firmware fp L — đây là dự án lớn, không phải một patch. Ngay cả fpSup cũng chưa nối xong hook áp ảnh (`lut/README.md:273-275`: `NO_BACKEND`).


## Quy tac quy trinh (user, 22/11/2026)

Truoc khi yeu cau user lam bat ky buoc nao (dac biet la cam the / flash / boot):

1. Doi chieu voi repo hoac dump that; neu chua co can cu thi noi ro la gia thuyet va KHONG yeu cau lam.
2. Khong dua huong dan mang tinh doan: moi buoc phai co (a) muc dich, (b) can cu (file:line hoac dump),
   (c) cach doc ket qua, (d) fallback.
3. Uu tien kiem chung offline (doc image, doi chieu source, unicorn) truoc khi dung den phan cung.
4. Dia chi RAM: khong scan literal 32-bit; dung movw/movt, base+offset, hoac read-back.


## V62 LOADER note (2026-11-22)
- V62 `LOADER.BIN` (extracted at `C:\Users\minhm\AppData\Local\Temp\opencode\v62\fpSup\LOADER.BIN`) contains **no** fpSup page/UI hook addresses present in repo (`fpsup_home.c`, `fpsup-ui/*`) and no `fpsup_ui`/`fpui_load` list from prior analysis -> built without `FPSUP_UI`. This explains "SupManager never appears" on V62 (observed) while boot may still occur.
- Verified address moves for that loader: use `compare_loader_addrs.py` and `pattern_match.py` against `FP__V502.bin.main.bin` vs `FPL_V302.bin.main.bin` (measured offsets). Do **not** port this binary blindly; remap all `TO MAP`/`NO_MATCH`/`MULTI` entries with evidence first.
- `mem save` syntax is `\FILE start,,size` (two commas). Prefer offline image analysis + `mem save` readbacks over guessing RAM constants.
