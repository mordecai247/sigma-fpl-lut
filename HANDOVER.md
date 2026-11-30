

================================================================
11. TRIAL 76 (2 LUT trong 1 the, CHO TEST)
================================================================
Yeu cau user: gop 2 ban thanh 2 LUT trong cung 1 payload de khong phai test nhieu lan.
- 2 cube: 01_Base.cube (goc, W=[-80,-172,1023,...]) va 02_Fit.cube (1 gia tri +0.02,
  W=[-79,-171,1023,...]) - matrix khac biet 1 don vi (vo hinh, du de worker phan biet).
- 2 FITDATA: FITDATA_00.BIN = tone identity (mac dinh, = matrix only),
  FITDATA_01.BIN = tone that tu lvb_fit host port (fpSup).
- Worker: khi matrix khop cube k -> doc FITDATA_0k.BIN -> lvb_build + root write.
- Card: THE_SD/fpSup/LUT/{01_Base,02_Fit}.cube, LUTDATA/FITDATA_00/01.BIN,
  LUTROW.BIN, LOADER.BIN, SUPMGR.BIN, UI/.

audit: worker 8450 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, LUTROW movw 0x2200, WORKER padded 8704.
mo phong (analysis/simulate_trial76.py): 2 matrix khac biet, FITDATA_00 identity,
FITDATA_01 == fpSup lvb_fit, kich thuoc 12310 B.

Test: 1 the, chon LUT 01_Base -> JPG, chon LUT 02_Fit -> JPG (cung canh). So sanh.


================================================================
12. TRIAL 77 (intense 2-LUT, CHO TEST)
================================================================
User: A==B van; yeu cau khac biet intense, khong con mau tim.
- 2 cube 17^3 tao moi, unsigned:
  01_Warm.cube  (R*1.35, B*0.45) -> W=[1023,-113,5,1023,-1,-255,509,-1,-50]
  02_Teal.cube  (R*0.45, G/B*1.3) -> W=[568,-84,-26,1023,60,-248,1023,100,-34]
  matrix L1 distance = 1214 (cu 2 -> 1214; truoc day chi 2). Worker khop chac chan.
- FITDATA_00 tone mid [8160,5859,3066] (Warm, fpSup lvb_fit),
  FITDATA_01 tone mid [2726,7936,8190] (Teal, fpSup lvb_fit);
  tone mean abs diff = 3527 (truoc day gan 0).
- Worker: doc FITDATA_0k.BIN theo cube k -> lvb_build + root write (Trial 74/75).

audit: worker 8450 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, LUTROW 0x2200, WORKER padded 8704.
mo phong: matrix L1=1214, tone diff=3527 -> 2 LUT khac biet ro.

Test: 1 the, chon 01_Warm -> JPG A, chon 02_Teal -> JPG B. Cong canh. So sanh.


================================================================
13. TRIAL 78 (cube THAT cua user, fpSup lvb_fit, CHO TEST)
================================================================
User xac nhan Trial 77: 2 anh KHAC nhau -> co chế chay. Ap dung vao cube that.
- 3 cube 33^3 cua user (21FilmLookLuts):
  00_Kodak_Portra_400.cube   W=[1023,-68,-45,1023,41,-227,997,36,-35]
  01_Fujifilm_Classic_Negative.cube W=[1023,-34,-125,1023,-6,-314,1023,-9,-14]
  02_CineStill_800T_Night_Glow.cube W=[1023,-252,-87,1023,-39,-309,1023,-22,-190]
  min pairwise matrix L1 = 340 -> worker khop chac chan.
- FITDATA_00/01/02.BIN: tone + matrix tu fpSup lvb_fit host port (analysis/
  build_real_fitdata.py), 12310 B moi file. Mat (Q9, 11-bit OK), shift 0.
- Worker giong Trial 77 (doc FITDATA_0k.BIN -> lvb_build + root write).

audit: worker 8450 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, WORKER padded 8704.
mo phong: 3 matrix khac biet (min L1 340), FITDATA 12310 B, mat hop le.

Test: 1 the, chon 3 LUT, chup 3 JPG cung canh. So sanh voi Off va voi nhau.


================================================================
14. TRIAL 80 (cube -> JFT that -> ap, CHO TEST)
================================================================
User: di theo huong "convert cube thanh JFT roi moi ap mau".
- JFT file that (12644 B = header 64 + payload 12580), JFIT v7:
  magic JFT1, version 1, header_len 64, total 12644, fnv1a(payload).
  payload: shift, m2 9xi16, tone 3x2048 u16, ycmat 7xi16, ceq 72u16,
           ygam 18u32, m1 9xi16, cknee 16B.
- Sinh tu 3 cube that cua user qua fpSup lvb_fit host port
  (analysis/make_real_jft.py). CEQ/YGAM = stock tu CEQ0-standard dump.
- Worker: doc JFT 0k.JFT, validate (lvb_jft_in lvb.c:585: magic/version/fnv),
  roi matrix vao TAB0 0xC0B6ED28 + TAB0B 0xC0B6FA9C (duong da chung minh
  Trial 43), va tone curves vao root tables (Standard key 0x23).
- 3 cube: Kodak_Portra_400, Fujifilm_Classic_Negative, CineStill_800T_Night_Glow.

audit: worker 8246 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, WORKER padded 8704.
mo phong: 3 JFT deu valid, fnv dung, mat/tone khac nhau.

Card: fpSup/LUT/{00,01,02}_*.cube, fpSup/LUTDATA/{0,1,2}.JFT, WORKER.BIN,
LUTROW.BIN, LOADER.BIN, SUPMGR.BIN, UI/.
Test: chon 3 LUT, chup 3 JPG cung canh. So sanh.


================================================================
15. TRIAL 81 (matrix -> JFT, bo parse cube, CHO TEST)
================================================================
User LROW3 Trial 80 = 0x203: scan thay 3 cube nhung parse khong xong
(parse 3 cube 1MB x 2 lan qua cham).
Fix: worker KHONG parse cube. Doc matrix hien tai tai 0xC0B6ED28 (UI hook
da ghi luc chon LUT), so voi 3 matrix tinh san tu lutc58.h (camera_matrix.py,
chinh xac Q9 + lutc_rdiv round-to-nearest), tolerance +/-12, roi doc JFT
tuong ung (0/1/2.JFT) va ap (matrix vao TAB0/TAB0B + tone/root tables).
- 3 matrix hardcode:
  00 [575,-33,-22,603,21,-114,498,17,-17]
  01 [606,-17,-62,681,-2,-157,526,-5,-6]
  02 [676,-126,-44,689,-20,-155,631,-11,-96]

audit: worker 1276 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, WORKER padded 8704, 3 JFT files 12644 B.

Test: chon 3 LUT, chup JPG. LROW3 phai co 0x401/402/403 (da ap JFT).


================================================================
16. TRIAL 82 (sua dung R1: JFT path theo fpSup, CHO TEST)
================================================================
R1 evidence (lvb.c:557-583):
  lvb_jpath = \fpSup\LUTDATA\<sha256(cube)[:8] hex>.JFT
  file_read(path, buf, JFT_BYTES=64+12580=12644)
  lvb_jft_in: magic/ver/hlen/total/sha/color/gamma/amount/matrix/jfit/fnv.
Loi cac ban truoc: worker mo "0.JFT" (ten sai) -> fopen that bai -> khong apply.

Fix trial82:
  - worker hardcode 3 SHA cua 3 cube (3dde4862.., 680fb11c.., 9a93b372..),
    mo <sha>.JFT (path dung theo lvb_jpath).
  - JFT chua matrix CUC DOAN [-480,992,0, 0,512,0, 992,0,-480] (row sums 512),
    tone identity, fnv hop le, 12644 B.
  - diagnostic LROW3: 0x700=k fopen fail, 0x710 read fail, 0x720 header fail,
    0x730 fnv fail, 0x74N=applied.

audit: worker 1463 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, AutoRun co, UI 5 file, WORKER padded 8704,
3 JFT ten SHA, 12644 B.
mo phong (sim_trial82_final.py): worker SHA == sha256(cube)[:16], path ton tai,
JFT header (0x3154464A,1,64,12644), matrix row sums 512.

Test: chon LUT bat ky -> JPG so voi stock. LROW3 phai 0x741/742/743.
Neu 0x70N/71N/72N/73N -> biet chinh xac loi o dau.


================================================================
17. TRIAL 83 (fix treo + JFT that, CHO TEST)
================================================================
Trial 82 user: "chon LUT + bam chup => may treo".
Nguyen nhan (khong doan): worker for(;;) goi write_ceq moi 100ms khi matrix khop
=> ghi root+matrix lien tuc trong luc ISP chup => treo. Trial 81 khong treo vi
path JFT sai -> write_ceq return som, khong ghi gi.
Fix: them lastk, chi apply 1 lan khi LUT doi (hit != lastk).

Dong thoi thay matrix cuc doan bang matrix that tu fpSup lvb_fit (host port),
tone that, 3 JFT ten <sha256(cube)[:8]>.JFT (lvb_jpath), 12644 B.

audit: worker 1415 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, AutoRun co, UI 5, WORKER padded 8704, 3 JFT ten SHA.
mo phong (sim_trial83.py): SHA khop, JFT hdr ok, rowsum 512, tone mid khac
nhau, write-once guard co.

Test: chon LUT -> bam chup (khong treo), JPG so voi stock. LROW3 0x74N = applied.


================================================================
18. TRIAL 84 (khoanh vung treo: bo root write, CHO TEST)
================================================================
Trial 83 van treo du write-once. Nguyen nhan kha nang nhat (R1 evidence):
fpSup ghi root qua COL-Share setter + svc->publish() voi thu tu/claim; worker
ghi thang 8 root word, root[18]=slots (dia chi heap bat ky) voi base tinh
tuong doi LVB_CURVES=0xC09A6DBC -> ISP doc curve list sai vung -> treo luc chup.
Fix: BO HOAN root write. Chi ghi matrix vao 0xC0B6ED28 / 0xC0B6FA9C
(duong Trial 43 da chung minh khong treo). JFT van doc theo SHA, write-once.

audit: worker 1111 B (<=8704), entry B800F000, 0 relocs, 0 VFP,
SUPMGR/LOADER golden, AutoRun co, WORKER padded 8704, 3 JFT ten SHA.
mo phong: root writes = False, matrix writes = True, write-once = True.

Test: chon LUT -> bam chup. Neu khong treo -> root write la thu pham; se port
COL-Share that. Neu van treo -> loi o chinh viec ghi 0xC0B6ED28 (hoac JFT read).
LROW3 0x74N = applied.


================================================================
19. TRIAL 85 (no-op worker, khoan vung treo, CHO TEST)
================================================================
Trial 84 (matrix only, khong root) van treo -> loai tru root write.
Trial 85: worker CHI sleep + wlog 0x100, KHONG doc JFT, KHONG ghi matrix,
KHONG root, KHONG parse cube. Giu nguyen LUTROW/LOADER/SUPMGR/UI/AutoRun.

audit: worker 250 B, entry F800F000 (BL 0x4, hop le), 0 relocs, 0 VFP,
SUPMGR/LOADER golden, AutoRun co, UI 5, WORKER padded 8704, JFT/cube giu nguyen.

Test: copy THE_SD -> chon LUT -> bam chup.
- Het treo -> loi nam o write_ceq (doc JFT hoac ghi 0xC0B6ED28).
- Van treo -> loi o payload nen (LUTROW stub / bootstrap / UI), khong phai worker.
LROW3 phai 0x100 neu worker chay.


================================================================
20. RULE VIOLATION REVIEW / RESET (KHONG RELEASE TRIAL 82-86)
================================================================
User: trial vua nay deu la loi do khong follow fpsup; LUON LUON TUAN THU 4 RULES.

Xac nhan sai pham:
- R1: Trial 82-86 thao tac bang phan doan (root write -> matrix only -> noop -> JFT read)
  thay vi port lvb_jft_in -> lvb_build -> lvb_rec -> COL-Share set_record/publish.
- R4: Da bien nhiem vu thanh worker doc JFT roi tu ghi matrix/root. fpSup khong lam vay.
  Payload JFT cung KHONG phai joint-fit jfit.c v7 (chi la lvb_fit host port rut gon).
- R1 (ten file): fpSup khong dung sha256 host. imp_identity = CAM1 + file size
  + 12 date bytes + fnv(name). lvb_jpath/path_for voi CAM1 dung size (sha[4..7])
  + fnv(name) (sha[20..23]). Header b[16..23] phai bang sha[0..8] = CAM1+size.
  Ten cu 3dde4862.. / 680fb11c.. / 9a93b372.. LA SAI.

Ten dung theo evidence (tinh tu file tren the):
  00_Kodak_Portra_400.cube         1078305 B -> fpSup\LUTDATA\21741000bf829425.JFT
  01_Fujifilm_Classic_Negative.cube 1078314 B -> fpSup\LUTDATA\2a7410008f8fc148.JFT
  02_CineStill_800T_Night_Glow.cube 1078314 B -> fpSup\LUTDATA\2a7410004ca4a3ce.JFT
  header sha8 = 43414d31 + size little-endian; 2 file cung size nen bat buoc phan biet bang fnv ten.

Quyet dinh:
- KHONG giao them build nao trong cac trial 82-86. Danh dau la diagnostic, khong phai release.
- Khong build moi cho den khi port duong fpSup: jft.py/jfit.c v7 -> JFT dung key
  -> lvb_jft_in -> lvb_build -> lvb_rec -> COL-Share set_record + publish.
- Moi build sau phai co evidence line-by-line va audit + mo phong that (R2) truoc khi giao.


================================================================
21. TIM KIEM NGUON fpSup DAY DU / HUONG CON LAI (CAP NHAT NGAY)
================================================================
Phat hien moi (ghi ngay theo R3):

A. Clone ban dau la sparse (`core.sparseCheckout=true`, chi `fpSup`). Da kiem tra
   toan bo cay: 57011 file; nhanh `main` = `eda5b215`; chi co `main`/`origin/main`.
   `projects/lut-sup/probes/` co 21 file .py NHUNG KHONG co `lv_fit.py`,
   `lut_batch_eval.py`, `joint_fit_eval.py`. Raw URL tren `main` cho 3 module nay
   tra 404. `build_sup.py:119` xac nhan research tree `projects/lut-sup/probes`
   "is not public". Vay khong the chay `jft.py convert()` / `test_conv_native.py`
   / `test_jfit.py` tai day ma khong thay module — va R1 cam thay module. Khong
   chấp nhận "tai lieu gia" hay tu viet lai cac ham do.

B. Huong con lai da chon (theo y user "di theo huong con lai"): dung TRUC TIEP
   ma nguon C public cua fpSup, khong self-fit:
   - `repos_study/fpSup-src/fpSup/lut/native/conv.c` (qua `conv_compute`):
     2 x `jf_fit` (20 steps) -> `jf_fit_direct` (10 steps, +144 HSV) ->
     `conv_choose` -> `conv_untie` (40 steps, CKNEE) -> `conv_score_chk` ->
     `conv_pack` -> `conv_seal`. `conv_pack` ghi header lines 371..378; payload
     `jf_build_tone`, `lvb_order`, `lvb_in_range`, matrix shift 0..2, tone,
     YCMAT, CEQ, YGAM, m1, CKNEE.
   - `native/jfit.c` la JFIT v7 that (fit/pack/unpack), khong phai ban port
     `analysis/jft_native.py` / `jft_fit_full.py` (chi la tham khao, KHONG release).
   - `lut/checker_q20.bin` co that: `D:\Setup\sigma mod\repos_study\fpSup-src\fpSup\lut\checker_q20.bin`
     (du lieu ColorChecker Q20 ma `build_sup.py checker_q20()` su dung).
   - `native/lvb.c`: `lvb_jpath`, `lvb_jft_in`, `lvb_build`, `lvb_rec`, `lvb_cur`;
     `native/borrow.c`: mo hinh heap borrow (giai thich vi sao trial 82-84 treo
     khi worker ghi thang root/matrix).

C. Kiem tra moi truong host (R2):
   - Python 3.12.10; numpy 2.5.5; unicorn 2.1.4; capstone 5.0.7: DA co.
   - KHONG co clang / gcc / cc / cl / clang-cl tren PATH -> khong build duoc
     host .so tu C bang compiler that; khong tu thay bang Python khac fpSup.
   - Co `fpSup/out/MAIN_c0000000.bin` (25,714,688 B) va cac file firmware
     `FPL_V302.bin*`, `FP__V502.bin*`; KHONG co `fpSup/lut/out/seg1_c2ef6e00.bin`
     ma `test_conv_native.py` / `test_lvb_native.py` can. Do do cac test nay
     chay that duoc khong chay duoc ngay; can xac minh the nao la IMAGE dung
     (seg1 c2ef6e00) truoc khi goi la mo phong hop le.

D. Dang cho ket qua grep lich su toan repo (`sh_218dee3c0001kIVX3Yc0u9NQp0`)
   tim alias ca ten cac ham private (`def saturation`, `def lab709`,
   `def luma_preserve`, `def hue_lerp`, `def sample_sets`, `POST_ID`, `TONE_MAX`).
   Chua co ket qua cuoi; se ghi them ngay khi co. Du co tim thay alias, van phai
   chung minh no la chinh cac module private do (evidence), khong su dung doan.

Quyet dinh hien tai: CHUA build them. Chua co JFT nao duoc sinh bang duong
conv.c/jfit.c that; chua co simulation `lvb_jft_in` hop le. Khong dua file cho
user test. Buoc tiep: tim cach chay/chuan hoa dung ma nguon C public (hoac mo
phong cap byte tu source co evidence) va xac dinh IMAGE seg1 dung cho Unicorn.


================================================================
22. MO DUONG CHAY DUONG CONVERT THAT CUA fpSup (CAP NHAT NGAY)
================================================================
Da tim thay cac dieu kien can thiet (deu co evidence, khong doan):

1. Compiler: `C:\Program Files\LLVM\bin\clang.exe` (clang 23.1.6) CO that,
   chi khong co tren PATH. Dat PATH truoc khi goi python thi `build_sup.py` /
   `jft._lib()` build duoc C that (`clang -O2 -shared -fPIC`). Khong can compiler
   khac, khong viet lai jfit.c.

2. Firmware emulation: `fpSup/out/MAIN_c0000000.bin` ton tai (25,714,688 B).
   `test_lvb_native.SEG1` can `out/seg1_c2ef6e00.bin` (236,032 B, SHA pinned
   `0dcaca8f...` trong `lossless/menu/verify_recipe.py`). File do khong co trong
   out/ NHUNG co san tai `D:\Setup\sigma mod\FP__V502.bin.seg1.bin`:
   do dai 236032 va SHA256 = `0dcaca8f5441fe4ddc6ed801cb888e325df4e76006e4f53a1c3219809b22ce7b`
   -> khop chinh xac fingerprint ma fpSup pin. Copy/set duong dan nay la duoc,
   khong pha onboard fp L (chi la file doc trong emulator).

3. Module private: chi 3 file py thieu. De chay duong ARM that, khong goi
   `jft.convert()` (no can private module); se dung `test_conv_native.Camera`
   va chay worker ARM tu sup binary do `build_sup.py` build. Se tao 3 module
   STUB RONG chi de import khong fail; KHONG goi bat ky ham nao cua chung,
   KHONG dung ket qua cua chung lam oracle (R1: khong thay the thuat toan).
   Mo phong la chinh code ARM cua `native/conv.c` + `native/jfit.c` chay tren
   Unicorn voi firmware/image that cua fpSup.

4. Duong dinh su dung: `LvbNativeTests.setUpClass` -> import 3 cube that vao
   library -> `LN.with_library` -> `C.manager(); C.choose(name, 1)` ->
   `C.run_worker()` -> `C.notify('LC_Key', 90)` -> doc file `.JFT` tu
   `C.files[path]`. Khong set `conv.iters=1` (do chi de test nhanh); de 20/10/40
   that. Kiem tra `jft.unpack` + mo phong `lvb_jft_in`.

Quyet dinh: se viet mot driver chi chay conversion (khong assertions co private
oracle), luu JFT vao `D:\Setup\sigma mod\analysis\jft_fpSup_native\`. Day LA
buoc sinh JFT theo R4; chua pha firmware, chua build payload. Sau khi co JFT
va verify moi xem xet apply path.

Cap nhat them (R3): khi import test harness, thieu tiep `nbr` va `fcntl`.
- `fcntl` chi la file-lock trong `cave.claim`; da them shim Windows (khong doi luat).
- `nbr.py` KHONG private: co trong git tree tai `research/ui/tools/nbr.py`
  (`MAGIC = b"NBR\0\x01\x05"`), chi bi sparse-checkout loai. Dang trich xuat
  `research/ui/tools` + `projects/open-gate/build` tu `git archive HEAD` vao
  `analysis/_fpSup_public_deps/` de import harness that. Khong thay the ham nao.

Doc lai apply path: `lvb_refresh_sets` (lvb.c:740..817) va `lvb_preview_set`
(lvb.c:825..858) xac nhan fpSup luon `lvb_jft` -> `lvb_build` ->
`svc->publish()` -> `api->set_record()`. Ba anchor `SET_A/SET_SEL/SET_B`,
`KEY_MODE`, `POFF_*`, `MEM_*` van chua xac nhan (COLS_SITE_MAP_FPL.md §3-4),
nen CHUA build firmware nao.

them 1 diem quan trong (R3): `fpSup/out/MAIN_c0000000.bin` hien la ban copy cua
`FPL_V302.bin` (SHA `598ae326...`) — KHONG phai firmware fp 5.02 ma harness
fpSup can. Da tim thay firmware dung: `D:\Setup\sigma mod\FP__V502.bin.main.bin`
49,245,696 B, SHA256 `aaa5208a028d9c4aebb9cc8614add723d456e96b2a95914f433079954320e622`
— khop chinh xac `SEG0_SHA` ma `lossless/menu/verify_recipe.py` pin. Pair voi
`FP__V502.bin.seg1.bin` da xac nhan o tren. Driver se override `test_v3.IMAGE`
va `test_lvb_native.SEG1` bang 2 file nay; KHONG ghi de file `out/` cua user.
Do `build_ft6.py` import doc ten co dinh `fpSup-src/out/seg0_c0000000.bin`, da
COPY (khong ghi de MAIN) thanh `fpSup-src/out/seg0_c0000000.bin` va
`out/seg1_c2ef6e00.bin`; ca 2 da verify SHA bang fingerprint pinned. Day la file
mo phong, khong phai firmware can flash.


================================================================
23. SUA DRIVER: INPUT SETTING / SHELL BOOT (CAP NHAT NGAY)
================================================================
R3 cap nhat lian tuc:

A. [BI SUPERSEDED BOI §30 — evidence duoi day la VONG TRON, dung doc lai]
   `LB.configure(..., active=True)` bi tu choi vi 3 cube khong co tag
   `FPSUP_INPUT_COLOR_SPACE` / `FPSUP_INPUT_GAMMA`. Ban dau da dung
   `analysis/make_real_jft.py` dong 46-50 (header indices 6/1/100/0) va
   `library.py:139-143` de chon rec709/gamma24/100%/standard. NHUNG:
   `make_real_jft.py` la script agent viet cho Trial 80 (khong phai card do
   user chuan bi), va `library.py:142` thuc te ghi default matrix = `off`
   (khong phai `standard`). Xem §30: key matrix=0 la SAI so voi default
   camera; JFT se bi `lvb_jft_in` tu choi (why=4).

B. Thu thay shell build bang ban trich HEAD (`git show HEAD:...`) da lam BOOT
   THAT (PC ~0xC504558e, instruction limit, target 0xC072DE64). Da kiem tra:
   - local `build_autorun.py` khac HEAD chi 3 dong: 2 dong help-text va 1 dong
     gioi han overlap (0xC0524DB8 thay 0xC0528704); `ECHO_SLEEP_AT` van la
     0xC04215F4 nhu HEAD -> khong anh huong autorun sinh ra tren emulator.
   - ban trich HEAD vao `out/emul_shell` chi co 79 file, THIEU 26 file co that
     trong shell dang dung (`v3/allsups.c`, `v3/sloader.c`,
     `autorun/fpSup.BIN`, docs, host, ...). Day la nguyen nhan boot fail, khong
     phai firmware. Da BO override `BV4.SHELL_DIR` va bo cac hook diagnostic.
   - diagnostic truoc khi bo: autorun 3382 B, echo=0xC03D99A0,
     LOADER.BIN=20976 B (VBIN count=2); loader chua bao gio quay ve DONE.

Khong co file firmware nao bi doi. Buoc tiep: chay lai smoke voi shell mac dinh
cua repo (ban dang dung, da boot thanh cong truoc do).


================================================================
24. CHAN DOAN BOOT LOADER THAT (CAP NHAT NGAY)
================================================================
Chay lai voi shell mac dinh VAN that o cung mot cho:
`TB.run_autorun -> cam.call(0xC072DE64)` (loader hook do AutoRun tiec vao
`0xC0BAC2F8`), PC dung o `0xC504558e`, `error=None`.

Da loai tru:
- Khong phai shell trich HEAD: loi lap lai nguyen ban.
- Khong phai unmapped memory: `mu.mem_regions()` co `0xC5000000..0xC57fffff`
  (alias cua heap `0x45000000..0x457fffff`).
- `0xC504558e ^ 0x80000000 = 0x4504558e`: loader core (offset 0x63e trong
  LOADER.BIN) co `eorge r6,#0x80000000` de doi heap thanh dia chi alias, nen
  day la dia chi du kien, khong phai gia tri ngau nhien.
- AutoRun co 129 dong, 1 dong `echo`; 69 lenh `mem set` tiec loader hook;
  `LOADER.BIN` 20976 B, header `VBIN/count=2/entry=0x3f8/size=0x5150`.
- Da luu ban sao phan tich `analysis/diag_LOADER.BIN` (KHONG phai file de ghi
  vao the, khong doi file cua user).

Da do xong (do 3 lan voi gioi han lenh khac nhau, khong doi byte nao):
- 2,000,000 lenh: PC `0xC504542E`, dang giua vong copy
  `ldrb r6,[r1],#1 / subs r2,#1 / strb r6,[r3],#1 / bne` (r2 ban dau 0x5E958).
- 20,000,000 lenh: PC `0xC504C8A6` (tien xa hon).
- 200,000,000 lenh: PC `0xC504558E` (diem dung cu).
- 400,000,000 lenh: PC `0x47000000` (= `DONE`), r0=1 → BOOT THANH CONG.

Ket luan: `test_sup_native.Camera.call` hardcode `count=200_000_000`; voi card
va firmware emu hien tai con thieu nguong do. Da thay bang host shim giong het
logic nhung `count=800_000_000` (margin). Day CHI la gioi han mo phong, khong
doi card/firmware/algorithm. Cac hook diagnostic va file `diag_LOADER.BIN` da
duoc bo khoi driver (file phan tich cu van o analysis, khong anh huong output).

Chua co JFT nao duoc sinh. Khong build firmware.


================================================================
25. SMOKE JFT DAT KET QUA (CAP NHAT NGAY)
================================================================
Chay driver sach (khong con diagnostic):
`python analysis\generate_jft_fpSup_native.py --tag smoke --only 00_Kodak_Portra_400.cube --iters 1`
-> thanh cong. Output:
`analysis/jft_fpSup_native/smoke/fpSup/LUTDATA/21741000bf829425.JFT`, 12856 B,
SHA256 `3e6bc29346ad3f27c5c73c725a7daac227b0291d57dd85244e5bdba7203de06d`.

Kiem doc lap bang chinh `jft.py` cua fpSup (khong dung code cua driver):
- `jft.unpack` OK; do dai 12856 = HEADER 64 + PAYLOAD 12580 + CHART 212.
- FNV payload trong header `0xdfcd3ea4` == `jft.fnv(d[64:12644])`.
- `d[16:24] = 43414d3121741000` == sha[0..8] cua identity
  `43414d3121741000000000000000000000000000bf829425`.
- `jft.path_for(identity)` -> `fpSup/LUTDATA/21741000bf829425.JFT` (khop ten file).
- key `(CAM1!t\x10, 6, 1, 100, 0)` = rec709/gamma24/100%/standard; JFIT v7;
  shift 0; stats (0.08, 0.15, 0.22); chart match 99%, 48 patches, chart FNV OK,
  core-FNV trong chart khop header +56.
- Cac gate cua `native/lvb.c:585..626` deu thoa: magic JFT1, version 1,
  header 64, total 12644, sha8, color/gamma/amount/matrix, JFIT=7, payload FNV,
  shift <= 2, CKNEE on <= 1.

Luon chay full 3 cube voi iters mac dinh cua fpSup (20/10/40 trong
`native/conv.c`: CONV_ITERS / CONV_DIRECT_ITERS / CONV_UNTIE_ITERS),
tag `full`. Smoke dung `--iters 1` CHI de thu nghiem, KHONG phai ban cuoi.

Doc lai duong apply (de biet con thieu gi truoc khi nghi den payload):
- `native/lvb.c:573..627` `lvb_jft_in` doc/validate JFT; `lvb.c:745..817`
  `lvb_refresh` goi `lvb_jft -> lvb_build -> svc->publish -> api->set_record`;
  `lvb.c:827..858` `lvb_preview_set` lam tuong tu cho dong con tro.
- `native/cols.c:95..124` `lc_attached` nhan `cols_api` qua `svc->find(COLS_ID)`
  roi goi `dng_install`, `lvb_install`, `lvb_refresh`.
- `COLS_SITE_MAP_FPL.md §3` van con dau ❌/⚠️ cho SET_A/SET_SEL/SET_B, KEY_MODE,
  STOCKPOOL, ITEM, POFF_MGR/POFF_ADD, MEM_HEAP/GET/FREE. Theo §5 CHUA DUOC
  flash/build payload nao. Viec sinh JFT khong doi cac dia chi nay.


================================================================
26. BANG CHUNG GIAI THICH THAT BAI TRIAL 80..86 (CAP NHAT NGAY)
================================================================
Doc 3 file JFT tren card Trial 86 readonly (KHONG doi file):
`builds/trial86_readonly/B_MATRIX_CEQ/THE_SD/fpSup/LUTDATA/`:
- `3dde486240f4ea06.JFT` (Kodak, sha256(cube)[:16]), 12644 B
- `680fb11c6bbde8a8.JFT` (Fuji,  sha256(cube)[:16]), 12644 B
- `9a93b37220b67e66.JFT` (Cine,  sha256(cube)[:16]), 12644 B

`jft.unpack` cua chung: `key[0] = 0000000000000000`, `stats = (0,0,0)`,
khong co chart block. So sanh voi `native/lvb.c`:
- `lvb_jpath` (line 562..570) voi identity `CAM1...` lay byte 4..7 va 20..23
  -> ten bat buoc la `21741000bf829425.JFT` / `2a7410008f8fc148.JFT` /
  `2a7410004ca4a3ce.JFT`. Ba ten cu KHONG khop nen `file_read` that.
- `lvb_jft_in` line 590: `b[16+i] == e->sha[i]`; e->sha la camera identity
  (`43414d31...`), con file cu co 8 byte zero ->那样 thi cung reject (why=3).
- `jft.path_for` (jft.py:584..592) va `native/lvb.c` cung mot quy tac duong dan.

Ket luan co bang chung: JFT cua Trial 80..86 duoc pack voi `sha=0` va ten theo
sha256 cua cube, khong phai camera identity; camera khong the tim thay/doc duoc.
Day la ly do kiem chung truoc day khong the thanh cong, va la ly do chuyen sang
chay `native/conv.c -> jfit.c` de pack dung identity nhu hien tai. Khong suy
doan: chuong trinh doc truc tiep byte header cua 3 file va ma nguon lvb.c de doi
chieu.


================================================================
27. GIORI HAN LENH THU HAI / KIEM GOLDEN (CAP NHAT NGAY)
================================================================
Chay full (3 cube, iters mac dinh) that o `CV.Camera.run_worker`:
`AssertionError: the worker did not come back to its sleep`.
Doc `test_conv_native.py:139..149`: `run_worker` co
`mu.emu_start(..., count=3_000_000_000)`. Cung nhu lan truoc, day la gioi han
mo phong cua host harness (comment dong 5: "conv.iters = 1, the speed of the
emulator"), khong phai loi cua ARM worker. Da them host shim chi doi `count`
thanh 200_000_000_000 va giu nguyen assert PC == DONE (kem dia chi stop de
phan biet neu con thieu nguong). Khong doi byte firmware/card/algorithm.

Dang chay thu 1 cube (`--tag full1 --only Kodak`) voi iters mac dinh de do thoi
gian va xac nhan worker ve DONE truoc khi chay ca 3. Chua co ket qua.

Kiem tra golden (R2, khong doi gi):
`builds/FPL302_TRIAL{43,53,54,59,60}_*/THE_SD/fpSup/` ca 5 Trial co cung:
- LUTROW `530F3A71534C0A062A13B0D6877C72408315A812441743DF203F96FC24E3E141`
- SUPMGR `178AD2C3D61E455EE60DE37A3B423B3228428DDF009CB1A9CF59E4EC27A311FA`
- LOADER `E6084848CB98E327FAE4A14C972B4FD44FBB74517F321180DBE28E2B79164B2C`
(con tim thay ban sao giong het trong `BACK UP\trial 60` va `BACK UP\trial stable`).
Cac Trial 80..86 co LUTROW `8067FC89...` (khac golden) — da co trong lich su,
khong phai hien tai doi; khong can thay doi vi khong build firmware.


================================================================
28. FULL FIT MOT CUBE THANH CONG / VALIDATOR DOC LAP (CAP NHAT NGAY)
================================================================
Chay `--tag full1 --only 00_Kodak_Portra_400.cube` (KHONG truyen --iters)
voi shim `count=200_000_000_000` cho `CV.Camera.run_worker`: thanh cong trong
327.3 s. Output:
`analysis/jft_fpSup_native/full1/fpSup/LUTDATA/21741000bf829425.JFT`
SHA256 `cdb2c1e75ca3abd75efed5160e7e70704f36ade50ba0785d7d7ef512c9ec1fa1`.

Bang chung iters that la mac dinh 20/10/40 (khong phai 1 nhu smoke):
so sanh byte smoke (`--iters 1`) vs full1: 6057/12856 byte khac (header 48,52,
56..59; payload 6043; chart 8). stats smoke (8,15,22) -> full (8,16,24);
payload FNV `0xdfcd3ea4` -> `0x6dc1b2d5`. `conv.c:39..42,474,486,435` xac nhan
`s->conv.iters == 0` thi dung CONV_ITERS=20 / CONV_DIRECT_ITERS=10 /
CONV_UNTIE_ITERS=40.

Da tao `analysis/validate_jft_fpSup.py`: doc doc lap bang `jft.unpack` va cac
gate cua `lvb_jft_in`, so sanh ten duong dan `jft.path_for(camera_identity)` va
SHA256 trong report. Chay thanh cong cho ca smoke va full1. Khong dung lai code
cua generator (chi doc file + module cua fpSup).

Dang chay full 3 cube (`--tag full`, iters mac dinh), du kien ~3 x 327s.
Chua co ket qua cuoi. Khong build firmware, khong cham the/camera.


================================================================
29. HOAN TAT: 3 JFT THAT (CAP NHAT NGAY)
================================================================
[SHAs duoi day la ban key matrix=0 (standard) — DA BI SUPERSEDED boi §31
 (matrix=1, off). Giu lai lam lich su; ban dung la §31.]
Chay `--tag full` thanh cong ca 3 cube, khong truyen `--iters`:
`analysis/jft_fpSup_native/full/report.json`. Tong thoi gian worker
316.4 + 587.4 + 291.6 = 1195.4 s (~20 p). `worker_runs=1` moi cube.

Bang ket qua cuoi (tat ca 12856 B, JFIT v7, shift 0, key 6/1/100/0,
magic JFT1 / version 1 / header 64 / total 12644, payload FNV khop,
chart block 212 B khop ca 2 FNV, ten file = jft.path_for(identity)):

1) `00_Kodak_Portra_400.cube`
   `fpSup/LUTDATA/21741000bf829425.JFT`
   SHA256 `cdb2c1e75ca3abd75efed5160e7e70704f36ade50ba0785d7d7ef512c9ec1fa1`
   stats (0.08, 0.16, 0.24) dE76; chart match 99%; knee off; FNV 0x6dc1b2d5.

2) `01_Fujifilm_Classic_Negative.cube`
   `fpSup/LUTDATA/2a7410008f8fc148.JFT`
   SHA256 `240b793e05b204191e3ffa0fc90993393c0f73824ce08805a1e923caf36c5b1f`
   stats (0.43, 1.14, 1.72); chart match 96%; CKNEE ON
   (knee 111/240/130/316 <= 511, slope 16/17/16/17 <= 31).

3) `02_CineStill_800T_Night_Glow.cube`
   `fpSup/LUTDATA/2a7410004ca4a3ce.JFT`
   SHA256 `33d4d9ca57c16b885432c30f0a428870ff54d25a1a38a39595249fa7d52fa7c2`
   stats (0.20, 0.38, 0.55); chart match 98%; knee off.

`analysis/validate_jft_fpSup.py full smoke full1` -> tat ca OK, bao gom gate
CKNEE cua `lvb_jft_in:612..624`. Day la code kiem doc lap, chi doc file va
dung module cua fpSup (`jft.py`, `library.py`); khong goi ham fit Python nao.

De vi the (user tu lam, agent khong cham the/camera):
- Copy TOAN BO root cua mot card dang boot duoc (Trial 81 la base da bien
  den; luon giu `AutoRun.txt`) roi dat 3 file tren vao `fpSup/LUTDATA/`.
- Giu nguyen 3 file `.cube` trong `fpSup/LUT/` (ten va kich thuoc tao identity).
- File JFT cu cua Trial 80..86 (`3dde...`, `680f...`, `9a93...`, va
  `0/1/2.JFT`) khong khop `lvb_jpath`, se bi bo qua; co the xoa de sach.
- Khong can/s khong duoc build firmware moi. Khong binary nao cua
  LUTROW/SUPMGR/LOADER bi doi. Moi thay doi nam o `analysis/`.

Con lai (khong lam now vi can test tren camera cua user): xac nhan camera
thay 3 dong LUT da convert va ap dung anh len JPG. Neu UI bat convert lai,
native se chay cung `conv.c` va ket qua phai khop SHA o tren.


================================================================
30. AUDIT R1-R4 — PHAT HIEN SAI KEY MATRIX (CAP NHAT NGAY)
================================================================
User yeu cau audit tuan thu R1-R4. Ket qua tung muc:

A. DA TUAN THU
- R1 (thuat toan/duong convert): JFT sinh bang chinh ARM worker cua fpSup
  (`lut4.c -> conv.c -> jfit.c`) chay duoi Unicorn; SEG0/SEG1 pin SHA256;
  khong dung fit Python viet lai. Anchor: `conv.c:374..376` (dong header),
  `conv.c:614..615` (sha/color/gamma/amount/matrix lay tu `e`), `jfit.c`,
  `test_conv_native.py`.
- R2 (khong build firmware): khong build/flash firmware nao. Golden Trial 60
  khop SHA: LUTROW `530F...E141`, SUPMGR `178A...11FA`, LOADER `E608...4B2C`.
  Khong co payload/worker moi nen cac muc entry word 0xB800F000 / 0 relocs /
  0 VFP-NEON / padding khong ap dung. (Luu y: `BACK UP\trial stable\SUPMGR.BIN`
  la 10038 B, SHA `6A3C...6377`, KHAC golden 508 B — ban "stable" do khong
  phai golden; golden la `BACK UP\trial 60`.)
- R3: HANDOVER cap nhat lien tuc den §29 (va §30 nay).
- R4: conversion la native fpSup, khong phai fit viet lai.

B. LOI NGHIEM TRONG (R1 + R4) — KEY MATRIX
- 3 cube KHONG co tag `# FPSUP_COLOR_MATRIX` (grep 4 KiB dau: NONE).
- fpSup resolve matrix cho cube khong co author matrix = **Off (1)**:
  `library.py:142` `... or 'off'` ("no author's: Off (user 11-05)");
  `library4.c:38` `else m=MAT_OFF;`. Enum: `library4.h:12`
  `{ MAT_STANDARD=0, MAT_OFF=1, MAT_CUSTOM=2, MAT_N=3 }`.
- Driver ep `LB.configure(..., color_matrix='standard')` (dong 173-174),
  nen `e->matrix=0` -> header JFT byte 36 = 0. Day chi la layer user trong
  document host; KHONG ghi vao library cua camera.
- Tren camera, import cube khong tag -> entry resolve matrix=Off=1.
  `lvb_jft_in` (`native/lvb.c:591-592`) so `b[36]` voi `e->matrix`;
  0 != 1 -> tra `why=4` -> JFT bi tu choi, LUT khong ap.
- Evidence trich trong §23.A la vong tron: `make_real_jft.py` la script agent
  viet cho Trial 80 (chinh la artifact vi pham R4), khong phai "card do user
  chuan bi"; `library.py:139-143` thuc ra ghi default = `off`.
=> Key 6/1/100/0 chi dung NEU user tu set Color Matrix = Standard trong UI
   truoc khi enable. Mac dinh fpSup la Off, nen ban giao hien tai nhieu kha
   nang bi tu choi.

C. R2 SIMULATION BLIND SPOT
- `validate_jft_fpSup.py` hardcode `EXPECT_KEY=(6,1,100,0)` va doi chieu
  bang cung `configure` doc -> khong the phat hien mismatch. Can doi:
  derive key tu `LB.resolved(LB.import_cubes(...))` (KHONG configure matrix),
  tuc gia lap import that tren camera.

D. HUONG SUA (CHUA LAM — CHO USER DUYET)
- Uu tien: regenerate voi `color_matrix='off'` -> header matrix=1, khop
  default camera. `jft.py:24` ghi "the matrix is key only", nen payload
  khong doi; du kien chi byte 36 doi (phai verify bang smoke/full).
- Hoac giu standard va bat buoc user set Standard trong UI (khong khop
  default, de quen).
- Khong patch byte 36 thu cong (tranh R2).

Chua regenerate, chua build, chua cham the/camera.


================================================================
31. FIX KEY MATRIX -> OFF (CAP NHAT NGAY)
================================================================
Theo khuyen nghi §30.D, da sua code (chua chay):
- `generate_jft_fpSup_native.py`: bo `color_matrix='standard'`; chi set
  `input_space='rec709'`, `input_gamma='gamma24'`; assert
  `resolved['color_matrix']=='off'` va strength 100 (dung import + default
  cua fpSup, khong ep layer).
- `validate_jft_fpSup.py`: bo hardcode `EXPECT_KEY`; them `camera_key(name)`
  derive tu `LB.import_cubes` + `LB.configure(rec709/gamma24)` +
  `LB.resolved`, roi assert ca `jft.unpack` key va raw header offsets
  24/28/32/36/40. Day la gia lap import that tren camera, khong dung lai
  document cua generator.
- Kiem tinh (khong Unicorn): `camera_key` -> `(6,1,100,1)` cho ca 3 cube.

Build sap chay (host-only, KHONG firmware):
1. `--tag smoke_off --only 00_Kodak_Portra_400.cube --iters 1`
   -> so voi `smoke` cu (standard, cung iters): du kien chi byte 36 doi.
2. `--tag full` (20/10/40) -> 3 JFT matrix=1; so byte voi ban standard
   (backup) de xac nhan chi header byte 36 doi.
3. `python analysis/validate_jft_fpSup.py full smoke_off`.

Backup: `analysis/jft_fpSup_native/full` (standard) duoc copy sang
`full_standard_prev` truoc khi regenerate.

KET QUA (da chay):
- `smoke_off`: 31.4 s, 12856 B, SHA `638c65355a9b3114ba271ef800f06974efe241621d52e86e318cf4568d762c7a`,
  key `(6,1,100,1,7)`. So voi `smoke` (standard, cung iters=1): **chi byte 36
  doi (0 -> 1)**; payload/chart y nguyen.
- `full` (20/10/40): 321.0 + 503.3 + 419.9 = 1244.2 s. Ca 3 file 12856 B,
  JFIT v7, shift 0, key `(6,1,100,1,7)`:
  1) `21741000bf829425.JFT` SHA `915bcb0a833762797805cfe0cae0c06a05bf0d9a4fc276943ed7d8f7cc27859c`,
     FNV `0x6dc1b2d5`, stats (0.08,0.16,0.24), match 99%.
  2) `2a7410008f8fc148.JFT` SHA `deddd17dad334d59836fb54d7a1d0a21cf408c770d3aea53d6601eec889b2fd1`,
     FNV `0xa9c32045`, stats (0.43,1.14,1.72), match 96%, CKNEE ON.
  3) `2a7410004ca4a3ce.JFT` SHA `54e5fbf1ce61489adcad276422a1273722d4f2b3deaf498a105bde42cd4dde83`,
     FNV `0xb8cc2d53`, stats (0.20,0.38,0.55), match 98%.
  So byte voi `full_standard_prev`: **moi file chi khac byte 36 (0 -> 1)**.
- `python analysis/validate_jft_fpSup.py full smoke_off` -> OK het. Validator
  da derive key tu `import_cubes` + `resolved` (matrix off), khong con hardcode.
- Backup ban standard: `analysis/jft_fpSup_native/full_standard_prev/`.

HUONG DAN THE (user tu lam, agent khong cham the/camera):
- CANH BAO: 4 muc Input Color Space / Gamma / Matrix / Strength va JFT reader
  CHI co trong fpSup v4 LUT manager (`LUT_v0.1.1test.BIN` + `UI/COLOR.BIN`,
  `FT_LUTSET`). LUTROW golden Trial 60/81 (`530F...`/`8067...`) KHONG co
  (`JFT1`/`LUTDATA`/`FT_LUTSET` = 0 lan trong binary). Xem §32.
- Neu card dang chay v4 manager: dat 3 JFT vao `\fpSup\LUTDATA\`, giu cube
  trong `\fpSup\LUT\`, roi chon rec709/gamma24/100%/Off.
- Neu card dang chay LUTROW golden: KHONG the chon 4 muc nay va KHONG the ap
  JFT; phai hoan tat port v4 (con thieu anchor COL-Share, §3/§4) truoc.
- Khong build/flash firmware; khong binary LUTROW/SUPMGR/LOADER nao bi doi.


================================================================
32. UI LUT: CHUA SUA / PAYLOAD NAO CO SETTINGS PAGE (CAP NHAT NGAY)
================================================================
User hoi: "da sua UI LUT cua camera de chon cac muc kia chua?"
Tra loi: **KHONG**. Agent khong sua UI/firmware nao.

Bang chung (quet byte truc tiep):
- LUTROW golden Trial 60 (`530F...`, 40960 B): `JFT1`=0, `LUTDATA`=0,
  `FT_LUTSET`=0.
- LUTROW Trial 81/86 (`8067...`, 40960 B): `JFT1`=0, `LUTDATA`=0,
  `FT_LUTSET`=0.
- `fpl_port_v4/fpSup/LUT_v0.1.1test.BIN` (597000 B): `JFT1`=3, `LUTDATA`=1,
  `FT_LUTSET`=1, `Color`=3, `Gamma`=3 -> day la fpSup v4 LUT manager co
  settings page + JFT reader.
=> Card golden Trial 60/81 chi co LUT menu kieu cu (Off / ten cube), KHONG
   co 4 muc Input Color Space/Gamma/Matrix/Strength, KHONG doc
   `\fpSup\LUTDATA\*.JFT`. JFT vua tao la data dung, nhung chua co consumer
   duoc xac nhan tren may.

Vi sao chua build v4:
- `fpl_port_v4/README.txt`: "Experimental - use backup SD + battery pull
  recovery"; patch LOADER/COL-Share/LUT tu fp -> fp L.
- `analysis/COLS_SITE_MAP_FPL.md` §3 con ❌/⚠️: SET_A, SET_SEL, SET_B,
  STOCKPOOL, ITEM, KEY_MODE, POFF_MGR/ADD, MEM_HEAP/GET/FREE.
  §4: "Build + test offline truoc khi len the"; §5: "Khong flash khi bang §3
  con ❌/⚠️".
- `build_lutrow_fpl.py` (Trial 43/60) build tu `flip_core.c`/`profile.c`/
  `flip_fpl.c`/`ui_pool.c`/`ui_apply.c` — khong co `lut4.c`/`lvb.c`/`conv.c`/
  `color_ui.c`. Vi vay LUTROW golden khong the doc JFT.

Ket luan:
- Khong the chon 4 muc tren card hien tai; khong the ap JFT.
- Duong duy nhat: hoan tat bang chung cho cac anchor COL-Share con thieu,
  audit R2, roi build v4 LUT manager (`build_v4_lut.py`) cho fp L 3.02.
  Day la firmware build — can user duyet; agent khong flash/cham the.


================================================================
33. R1 TIEP: NO_BACKEND LA CU; KEY_MODE/STOCKPOOL/ITEM DA CO; SET_* CON THIEU
================================================================
Ngay 27/11/2026. Chi doc source/image, KHONG build/flash/cham the.

A. "NO_BACKEND" KHONG CON DUNG CHO SAN PHAM HIEN TAI
- `lut/README.md:273-275` noi ve ban "native lookup/control dev"
  (`LUT4` service), khong phai v4 manager hien tai.
- `native/lvb.c:1-2` (2026-11-04) ghi ro: LUT chay tren ISP cua may,
  Live View + MOV + JPG; DNG giu tag goc. Da do tren may
  (`projects/lut-sup/validation/20261103-lv-isp-01..05`).
- `fpl_port_v4/fpSup/LUT_v0.1.1test.BIN` (597000 B) co `LVB1` (magic
  0x3142564C) va cac hang so lvb: 0xC2F1A064 x2, 0xC0B39CC8 x2,
  0xC0B3AAEC x2, 0xC0B3D670 x2, 0xC010A160 x2, 0xC07D4360 x1,
  0xC0B38B84 x2, 0xC0B3F094 x2. Khong co chuoi `NO_BACKEND`.
=> SESSION_HANDOFF muc "NO_BACKEND" la thong tin cu; pipeline that la
   `lvb.c`, khong phai `LUT4` dev. Nhung xem muc F: pham vi port lon hon
   COLS rat nhieu.

B. KEY_MODE fp L = 0xC3415C34 (da du bang chung)
- fp: `colshare.c:89` KEY_MODE 0xC3414D14; ham `FUN_c02cf490` tai
  0xC02CF490 dung `movw ip,#0x4d10; movt ip,#0xc341` -> base
  0xC3414D10, doc/ghi `[ip,#4]` = 0xC3414D14.
- fp L: ham tuong ung tai 0xC02D11B8 dung `movw ip,#0x5c30;
  movt ip,#0xc341` -> base 0xC3415C30; than ham tu 0xC02D11C0
  trung byte voi fp tu 0xC02CF498 (tim bang byte-match).
=> KEY_MODE fp L = **0xC3415C34** (byte flag = 0xC3415C30).
   Ung vien cu 0xC34157BC (48/76) bi loai.

C. STOCKPOOL fp L = 0xC18D01B4 (da du bang chung)
- fp: STOCKPOOL 0xC18C0474 = NBU base 0xC18C0460 + 0x14.
- fp L: NBU base 0xC18D01A0; ca khoi 176160 byte tai fp 0xC18C0460
  va fp L 0xC18D01A0 **giong het tung byte** (header "NBU\0").
=> STOCKPOOL fp L = 0xC18D01A0 + 0x14 = **0xC18D01B4**.

D. ITEM fp L = 0xC31AB9A8 (da du bang chung; cap nhat 27/11)
- fp ITEM 0xC31ACDC4. Khoi 0xC31A da xac nhan dich -0x141C bang
  11/11 tham chieu movw/movt, phu 0xC31AC47C..0xC31AE3B0.
- Dump V62 (Color Mode Off) cho `[0xC31AB9B4] = 0xC073B078` (duy nhat).
  Bang tinh `0xC073B078+4 = 0xC073B0B0` chua chuoi `MenuItemColorMode`.
  Object ke tiep `0xC31AB9C4` co vtable `0xC073B0E0` -> `MenuItemColorModeEffect`,
  nen khong phai ITEM.
=> ITEM fp L = **0xC31AB9A8**. Khong con la suy doan.

E. SET_A/SET_SEL/SET_B DA XAC NHAN BANG DUMP (cap nhat 27/11)
- fp: SET_A 0xC31B32BC, SET_B 0xC31B8B84, SET_SEL 0xC31B954C;
  OFF_COLOR 0x12C; enum OFF = 0xC.
- fp L: getter `0xC00882F0` cho S = 0xC31ACF94. Code `0xC0086010` va
  `0xC0086078` doc byte chon tai `S+0xB264`, bank A = `S+0x4F54`,
  bank B = `S+0xA880`, copy 0x9DC byte.
- Dump V62: `S+0xB264 = 0`; `S+0x4F54` co `+0x12C = 0x0C`,
  `+0x790 = 0x64`; `S+0xA880` co `+0x12C = 0`, `+0x790 = 0x64`.
  Voi Color Mode Off, `colshare.c:552-555,841` chon bank A va chi active khi
  color_setting() = 0xC => khop chinh xac.
=> **SET_A 0xC31B1EE8, SET_SEL 0xC31B81F8, SET_B 0xC31B7814.**
   Bon ung vien cu tu pattern mau o 0xC31B0584/... bi loai (xem
   `analysis/DUMP_R1_ANALYSIS_20261127.md` §2.3). Khong cong delta cho SET_*.

F. PHAM VI PORT THAT SU: lvb.c, khong chi COLS
`native/lvb.c` can them ~30 anchor fp (ngoai 16 site COLS):
- LVB_ROOT 0xC2F1A064; T08 0xC0B39CC8/35, T10 0xC0B3A010/34,
  T48 0xC0B3AAEC/12, T70 0xC0B3D670/36; T28 0xC2F1AAE8/35,
  T50 0xC0B3AB1C/36; CURVES 0xC0971114.
- KEY/KEY1 = ROOT-0x320/-0x31C (fp L da co: 0xC2F28BAC/0xC2F28BB0);
  CACHE3 = KEY_MODE (da co o muc B).
- Code: CONTRAST 0xC02D25E8, GETTONE 0xC02D2F40, S124 0xC02C5450,
  S12D 0xC02C5E18, S34 0xC02CC1A0, LIVE 0xC02D3A90, YGW 0xC010A160,
  CTXBASE 0xC07D4360, MS 0xC002B920.
- CKNEE (JFIT v6): KN_ACQ 0xC0B38B84, KN_MON 0xC0B3F094,
  KN_MOV 0xC0B3F8F4; KE_ACQ 0xC0B39B04, KE_MON 0xC0B3F6C0,
  KE_MOV 0xC0B3FEF8.
- ROOT fp L da co (0xC2F28ECC, 6 offset khop, dump that). Nhung con tro
  bang stock fp L khac fp: T08 0xC0B6F990, T10 0xC0B6FCD8,
  T48 0xC0B707B4, T70 0xC0B73338 (theo ROOT.DMP 22/11).
- (Da map xong cac dia chi code 0xC02Dxxxx/0xC02Cxxxx/0xC010A160 o §34.)
- Luu y: fit cua lvb duoc hieu chuan cho fp; fp L khac sensor/ISP, nen
  ca khi map dung dia chi, mau van co the lech. Day la rui ro R1/R4
  phai noi ro truoc khi build.

G. BUOC KE TIEP: DUMP RAM READ-ONLY (user tu chay)
Da tao `diagnostics/DUMP_R1/`:
- `AutoRun.txt` chi co `ctrl sleep 3000` + 6 lenh `mem save` (da them D_CK
  o §34): D_SET1 (0xC31A0000,,0x10000), D_SET2 (0xC31B0000,,0x10000),
  D_ROOT (0xC2F28000,,0x8000), D_CK (0xC0B6E000,,0x8000),
  D_KEY (0xC3414000,,0x4000), D_UI (0xC3032000,,0x2000).
- `README_VI.txt`: backup AutoRun cu, chep file nay, boot 10-15 s,
  copy 6 file .DMP ve PC, restore.
- Khong co `mem set`, khong nap BIN, khong sua firmware.
Sau khi co dump:
1. ~~Tim SET_A/SET_B: hai bank cach nhau 0x58C8, byte +0x12C = 0x0C~~ —
   xong o muc E (khoang cach that la 0x9DC, khong phai 0x58C8).
2. ~~Xac nhan SET_SEL (byte 0/1) va vi tri that trong 0xC31B~~ — xong.
3. Fallback UI property tai 0xC303255F: D_UI.DMP toan 0; khong co bang chung,
   khong dung.
4. ~~Map lvb code anchors~~ — xong o §34; CKNEE duoc xac nhan them o §35.

H. TRANG THAI
- JFT deliverable KHONG doi: `analysis/jft_fpSup_native/full/fpSup/LUTDATA/`
  3 file 12856 B, JFIT v7, shift 0, key (6,1,100,1,7).
- Khong build, khong flash, khong chinh LUTROW/SUPMGR/LOADER.
- Golden Trial 43/53/54/59/60 van nguyen hash.


================================================================
34. R1 TIEP: DA MAP TOAN BO ANCHOR CUA lvb.c (code + data + CKNEE)
================================================================
Ngay 27/11/2026. Chi doc 2 image fp/fp L va ROOT.DMP. Khong build/flash/cham the.
Chi tiet: `analysis/LVB_SITE_MAP_FPL.md`.

A. PHUONG PHAP (loi delta)
- Thu +0x1D28 (suyt tu KEY_MODE) cho vung 0xC02C..0xC02D: **sai**, word khop
  1..5/64. Da loai. Khong dung delta tuyet doi.
- Ham code: byte-match cua so 24/32 byte trong than ham; nhan ung vien co
  support ap dao (129..228 cua so, tru MS 39).
- Site BL: offset trong producer fp -> producer fp L; kiem tra word la BL va
  dich BL = callee fp L da map (bang chung kep).
- Du lieu: ROOT.DMP that + noi dung bang giong het fp + chu ky count-word +
  movw/movt trong disassembly.

B. HAM CODE (fp -> fp L)
  CONTRAST 0xC02D25E8 -> 0xC02D4628 (186)   GETTONE 0xC02D2F40 -> 0xC02D4F80 (228)
  LIVE     0xC02D3A90 -> 0xC02D5AD0 (129)   D5DF0   0xC02D5DF0 -> 0xC02D7E00 (228)
  producer 0xC02C5440 -> 0xC02C70B8 (154)   producer 0xC02C5DF0 -> 0xC02C7A68 (192)
  producer 0xC02CC130 -> 0xC02CDF98 (157)   YGW     0xC010A160 -> 0xC0106A00 (221)
  MS       0xC002B920 -> 0xC0029560 (39)
- YGW: word dau 0x4604B4F0 giong het. MS: cung code, khac literal
  0xC2EFABD4 -> 0xC2F09414 (khop diem ket image).

C. SITE DNG (tat ca co BL den callee da map)
  S124 0xC02C5450 -> 0xC02C70C8 (0xEB00434C -> 0xC02D7E00)
  S129 0xC02C55B4 -> 0xC02C722C (0xEB0042F3 -> 0xC02D7E00)
  S12D 0xC02C5E18 -> 0xC02C7A90 (0xEB00353A -> 0xC02D4F80)
  S34  0xC02CC1A0 -> 0xC02CE008 (0xEB001EB0 -> 0xC02D5AD0)
- fp L co dung 2 BL toi root-read va 4 BL toi LIVE, khop lvb.c:22-30.
- BL word cua fp KHONG dung khi tim site fp L.

D. BANG DU LIEU
  ROOT 0xC2F28ECC (dump 6 offset/count); T08 0xC0B6F990; T10 0xC0B6FCD8;
  T28 0xC2F29950 (RAM); T48 0xC0B707B4 (48 byte giong het fp);
  T50 0xC0B707E4; T70 0xC0B73338 (record {0x24,82} trong image).
  CURVES 0xC0971114 -> 0xC09A6D44 (bang {idx, ptr cach 0x1000} giong fp).
  CTXBASE 0xC07D4360 -> 0xC07D1AA4: disasm YGW fp L co
    `movw ip,#0x1aa4; movt ip,#0xc07d` (fp: #0x4360/#0xc07d), cung
    YG_SHADOW 0x30212140 va `ldr.w r2,[ip,r3]`.
  KEY/KEY1/CACHE3 da co o §33.

E. CKNEE (cap nhat 27/11 bang D_CK.DMP)
  KN_ACQ 0xC0B38B84 -> 0xC0B6E790: `{0xC0B6EC94,1}`; ptr xuat hien 1 lan.
  KE_ACQ 0xC0B39B04 -> 0xC0B6F7CC: 64 byte giong het fp.
  KN_MON 0xC0B3F094 -> 0xC0B748A4: `{0xC3425D78,1}`; ptr xuat hien 1 lan.
  KE_MON 0xC0B3F6C0 -> 0xC0B74F18: 64 byte giong het fp.
  KN_MOV 0xC0B3F8F4 -> 0xC0B7514C: `{0xC3426120,1}`; ptr xuat hien 1 lan.
  KE_MOV 0xC0B3FEF8 -> 0xC0B757AC: 64 byte giong het fp.
  Khong con ⚠️ cho CKNEE; xem `analysis/DUMP_R1_ANALYSIS_20261127.md` §4.

F. TRANG THAI / RUI RO (cap nhat 27/11)
- Da co bang chung cho MOI anchor cua lvb.c, ke ca KN/KE Mon-Mov.
- SET_*/ITEM (COLS) cung da xac nhan bang dump — xem §35.
- fp L CHUA BAO GIO chay lvb fit; lvb.c duoc hieu chuan tren fp (sensor/ISP khac).
  Du map dung 100% dia chi, mau JPG van co the lech. Phai bao truoc khi build.
- R2 luc do chua chay; da chay pre-build o §36 (worker-specific van pending).
  Khong build/flash. JFT deliverable va golden binaries khong doi.


================================================================
35. R1 HOAN TAT: DUMP V62 XAC NHAN SET_*/ITEM/KEY/CKNEE; CHUA QUA R2
================================================================
Ngay 27/11/2026. Chi doc 6 file .DMP do user chay tren V62 voi Color Mode = Off.
Khong build, khong flash, khong sua AutoRun, khong cham the. Chi tiet tai
`analysis/DUMP_R1_ANALYSIS_20261127.md`.

A. DUMP DOC DUNG
- `D_SET1 0xC31A0000,,0x10000`, `D_SET2 0xC31B0000,,0x10000`,
  `D_ROOT 0xC2F28000,,0x8000`, `D_CK 0xC0B6E000,,0x8000`,
  `D_KEY 0xC3414000,,0x4000`, `D_UI 0xC3032000,,0x2000`.
- Camera binh thuong; khong co `mem set`, khong nap BIN.

B. SET_* (compact)
- S = 0xC31ACF94 (getter 0xC00882F0).
- Code 0xC0086010/0xC0086078: selector `S+0xB264`, bank A `S+0x4F54`,
  bank B `S+0xA880`, record size 0x9DC.
- Dump: selector = 0; bank A `+0x12C = 0x0C`, bank B `+0x12C = 0`;
  ca hai `+0x790 = 0x64`.
- `colshare.c:552-555,841` khop Off => **SET_A 0xC31B1EE8,
  SET_SEL 0xC31B81F8, SET_B 0xC31B7814**.
- Cac ứng viên mau cu (0xC31B0584, 0xC31B2374, v.v.) bi loai: khong phai
  bank ma code chon va `+0x790` doc 0/1 thay vi 0x64.

C. ITEM (compact)
- `[0xC31AB9B4] = 0xC073B078` (duy nhat trong dump).
- `0xC073B078 + 4 = 0xC073B0B0` = descriptor co chuoi `MenuItemColorMode`.
- Object 0xC31AB9C4 co vtable 0xC073B0E0 -> `MenuItemColorModeEffect`, loai.
=> **ITEM 0xC31AB9A8** (khong con ⚠️).

D. CKNEE / KEY / UI
- D_CK: KN_ACQ `{0xC0B6EC94,1}`, KN_MON `{0xC3425D78,1}`,
  KN_MOV `{0xC3426120,1}`; moi ptr xuat hien dung 1 lan.
- KE_ACQ/MON/MOV 64 byte byte-identical voi fp; bo sung truc tiep cho §34E.
- D_KEY: `0xC3415C34 = 0x24`; `0xC3414D14 = 0`. Khong doi KEY_MODE.
- D_UI quanh 0xC303255F van 0: fallback UI khong co bang chung, khong dung.

E. TRANG THAI
- R1 (address/structure/algorithm): **xong** cho ca COLS va lvb.c.
- R2 pre-build: **xong**, 0 fail (xem §36). R2 worker-specific van **pending**
  vi chua co worker de audit.
- Khong build/flash. JFT 3 file va golden Trial 43/53/54/59/60 giu nguyen.
- Color Mode luc dump = Off; truoc khi dung JPG cuoi phai dat lai **Standard**.
  fp L chua chay lvb fit; mau co the lech vi sensor/ISP khac — can bao truoc
  khi xin phep build/test.


================================================================
36. R2 PRE-BUILD: AUDIT + SIMULATION CHAY XONG; WORKER R2 CON PENDING
================================================================
Ngay 27/11/2026. Script chi doc: `analysis/r2_preflight_20261127.py`.
Bao cao: `analysis/R2_PREFLIGHT_20261127.md`. Khong build, khong flash,
khong cham the/camera. Ket qua: 0 FAIL, cac muc worker-only deu PEND.

A. SIMULATION DOC/IMAGE (R1 doc lai bang code doc thuc)
- SET_SEL 0xC31B81F8 = 0; SET_A 0xC31B1EE8 words 1,1,0x1E,0x708,0xDC,
  +0x12C = 0x0C, +0x790 = 0x64; SET_B 0xC31B7814 words 2,1,0x0F,0x708,0x64,
  +0x12C = 0, +0x790 = 0x64.
- ITEM 0xC31AB9A8: `[+0xC]=0xC073B078`, descriptor chua `MenuItemColorMode`;
  object 0xC31AB9C4 co vtable `MenuItemColorModeEffect` -> loai.
- ROOT 0xC2F28ECC: 6 cap ptr/count `{35,34,35,12,36,36}` khop.
- KEY_MODE 0xC3415C34 = 0x24.
- CKNEE: KN_ACQ/MON/MOV `{ptr,1}` khop; KE_ACQ/MON/MOV 64 byte byte-identical
  voi fp. 4 site BL cua lvb.c (`0xC02C70C8/0xC02C722C/0xC02C7A90/0xC02CE008`)
  doc word va tinh dich den dung callee da map.

B. GOLDEN / JFT / FLAGS
- 15/15 file golden cua Trial 43/53/54/59/60 khop SHA-256 (LUTROW
  `530F...E141`, SUPMGR `178A...11FA`, LOADER `E608...4B2C`); khong file nao
  bi sua. Gioi han bootstrap 0x2200 = 8704 B duoc kiem chung tren LUTROW
  trial76 (khong phai golden).
- `validate_jft_fpSup.py full`: 3 JFT 12856 B, JFIT v7, key Off (6,1,100,1),
  FNV/chart/CKNEE/shift/identity/SHA deu OK.
- Flags nguon: `V3.CFLAGS` = `-mfpu=none -mfloat-abi=soft`, khong `-fPIC`.
  `build_sup.py` co VFP cho `native/jfit.c`/`conv.c` — chi chay host/Unicorn
  de tao JFT, KHONG duoc dua vao payload camera.

C. R2 WORKER-ONLY — CHUA PASS
- Khong co worker ung vien: `build_v4_fpl.py` van la placeholder (`None`).
  Vi vay cac muc sau **PENDING**, khong duoc hieu la pass:
  entry word `0xB800F000`, worker size <= 8704 B + padding, 0 relocation,
  0 VFP/NEON, SUPMGR/LOADER/LUTROW sau dong goi.
- Khong build/flash. USER van la nguoi duy nhat thao tac the/may.


================================================================
37. MO TA BUILD TRUOC KHI BIEN DICH (R3/R1/R2) — CHUA BUILD
================================================================
Ngay 27/11/2026, truoc khi sinh bat ky worker nao. Muc dich: ghi ro cach build
de R1 "moi build phai giai thich ro" va R2 "audit + mo phong truoc release".

A. PHAM VI / NGUON
- Duy nhat target: `FPL_V302.bin.main.bin`, ARM fp L 3.02.
- Khong copy LOADER/SUPMGR/LUTROW cua fp 5.02; 3 file golden Trial
  43/53/54/59/60 giu byte-identical.
- Worker du kien nam o `builds\fpl302_prod_r2\` (chi src + WORKER.BIN + audit),
  KHONG tu dong dong goi thanh the va KHONG flash.
- Nguon phai la port cua `repos_study/fpSup-src/fpSup/lut/native/lvb.c`
  (toan bo, khong chi 16 diem COLOR) va duong COL-Share
  (`colshare/colshare.c`, `lut/native/cols.c`) theo co che `lvb_build` +
  `lvb_rec`; KHONG rut gon thanh ghi in-place.

B. EVIDENCE DA CO (§33-36)
- SET_A/SET_B/SET_SEL, ITEM, ROOT, KEY_MODE, CKNEE: doc lai tu dump/image,
  khop 0 fail o `analysis/R2_PREFLIGHT_20261127.md`.
- lvb.c: cac site BL va callee da map trong `analysis/LVB_SITE_MAP_FPL.md`;
  moi constant dua vao worker phai co dang trong file map hoac dump.
- JFT: 3 file do `native/conv.c` -> `native/jfit.c` (ARM/Unicorn, 20/10/40),
  validate doc lap o §36.B. Khong goi `jft.convert()`/fit rieng.

C. FLAGS / AUDIT DU Kien
- compile: armv7 / cortex-a9 / Thumb, `-mfpu=none -mfloat-abi=soft`,
  khong `-fPIC`, khong VFP/NEON, khong relocation.
- entry word phai `0xB800F000`; worker size <= 8704 (`0x2200`) va padding theo
  bootstrap limit. Script audit da chuan bi: `analysis/audit_fpl_worker.py`
  (kiem tra entry/size/padding, relocation tu ELF, VFP/NEON bang disasm, va
  golden neu co payload dir); da thử tren trial81, khong FAIL.
- simulation: doc lai dump/image + disasm worker, kiem tra moi literal co trong
  bang evidence; so sanh ket qua ghi (root/SET/knee/curve) voi mo hinh fpSup.
- Neu mot muc nao that (hoac khong the port tron ven ma khong doan), DUNG lai,
  bao_cao user; khong "thu" dia chi moi va khong san xuat payload.

E. ROUTE BUILD DA LAM RO (27/11, chi doc code/artifact)
- `loader-v4/build_v4.py` va `fp_usb_shell/v3/build_v3.py` KHONG sinh
  `WORKER.BIN`; chung sinh LOADER/SUPMGR/AutoRun/UI/shell. CFLAGS that la
  `V3.CFLAGS` (`build_v3.py:38-41`): `--target=armv7a-none-eabi -mcpu=cortex-a9
  -mthumb -mfloat-abi=soft -mfpu=none -fropi`, khong `-fPIC`.
- Worker trial (`builds/trial84_matrix_only/src/build.ps1:5-12`) dung
  `-fPIC -Os`, LLD + objcopy; day la duong trial, KHONG dung cho build production
  vi §37.C yeu cau khong -fPIC/relocation.
- `WORKER.BIN` la raw `.text`: word dau tien `0xB800F000` la BL tu entry stub,
  khong phai header FSB. File card duoc padding zero den dung 8704 B
  (trial84: 1111 B -> 8704 B). Khong co script copy/padding nao tim thay; neu build
  production, phai viet ro buoc nay va verify hash.
- Duong strict: `B.compile_unit(tmp, worker.c, 'entry', extra=[...])` (goi
  `build_v4.py:63-77`) hoac `V3.compile_c`, ket hop `elf_text.py` de loai
  relocation/.text relocation. Luu y helper nam tai
  `analysis/_fpSup_public_min/research/ui/tools/arm_text/elf_text.py`, khong phai
  duong ma build_v4.py mong doi (`repos_study/.../research/ui/tools/arm_text`).
- `build_v4_fpl.py` van la placeholder (`64-69`), khong duoc goi.

F. LOAI TRU TRIAL 76-86 LAM NGUON PRODUCTION
- Trial 76-86 deu dung ghi matrix/root truc tiep (in-place), khong di qua
  `lvb_jft_in -> lvb_build -> lvb_rec -> COL-Share set_record/publish`, vi pham
  R1. Trial 82-86 da duoc reset thanh diagnostic/failed.
- Trial 80-86 doc JFT bang ten SHA-256 host (3dde…/680f…/9a93…) thay vi
  identity CAM1 `sha[4..7]=size`, `sha[20..23]=FNV(name)` cua
  `import.c:130-137` / `lvb.c:557-570`; khong dung lai.
- Trial 76/77 `dump_ceq` khong con dinh nghia trong source hien tai (chi co trong
  disassembly), nen khong byte-reproducible.
- Constant `LVB_CURVES 0xC09A6DBCu` trong trial76 SAI so voi evidence
  `0xC09A6D44` (`LVB_SITE_MAP_FPL.md:72`); khong mang sang production.
- Ten JFT dung can doc: `21741000bf829425.JFT`, `2a7410008f8fc148.JFT`,
  `2a7410004ca4a3ce.JFT` (`analysis/jft_fpSup_native/full/report.json`).
- Golden `LUTROW.BIN` khong phai ban COLS/lvb cua fpSup no`i bô: nguon
  `builds/FPL302_TRIAL43_LUT_MANH/src/lutrow_fpl/build_lutrow_fpl.py:37-47`
  la Screen Flip (`fpl_card_init/fpl_task/fpl_changed`, `flip_core.c`, `menu`),
  khong co `cols.c`/`lvb.c`. Vi vay khong the coi no la thanh phan COL-Share da
  chay; production phai port rieng (hoac worker co bo API tuong duong).

G. DEPENDENCY `lvb.c` (chi doc, 27/11)
- `lvb.c` + `cols.c` khong compile rieng: can prelude cua `lut4.c` (types, `USED`,
  `Q`, `FW`, OK/errors, `API_ID`, `struct cfg/lut4_state/lut_area/dng_ctx`,
  `copy`, `usable`) va cac stub `lut_borrow/lut_return`, `lut4_render`,
  `library_same/busy/load_index`, `color_ctx`, `dng_stub`, `conv_ok`, icon stubs.
- Production that chay thuc cua fpSup chi compile `lut4.c`
  (`build_sup.py:43,191`); `B.compile_unit` chi nhan 1 source, nen can mot wrapper
  TU gom: headers + prelude + stub + `#include "cols.c"` + `#include "lvb.c"` +
  entry. Khong include UI/import/conv/day.
- Thu tu bat buoc: `cols.c` truoc `lvb.c` (can `VENEER_IP/PC`, `cl_bl`,
  `lc_row_of`); khai bao `static void lvb_refresh(struct lut4_state *);` truoc
  `cols.c`; define `LUT_BISECT=0`.
- Khong tao global `.data/.bss`: `elf_text.py` loai. Dung pattern `color_ctx_at()`
  trong text nhu `color_ui.c:94-99`.
- Stub `library_busy()=0`, `library_load_index()=NO_ACTIVE`, `lut4_render()=OK`
  de giu duong JFT, bo fallback fit-from-cube (khong parse cube trong worker).
- Moi macro dia chi cua `lvb.c` da co fp L remap day du trong
  `analysis/LVB_SITE_MAP_FPL.md` (root/tables/function/BL/CKNEE); khong dung
  delta tuyet doi.

H. SERVICE / RUNTIME CUA GOLDEN (chi doc, 27/11)
- Golden `LOADER.BIN` co `sl_svc` version 7. Trong luc sup entry chay,
  `[0xC072F6FC] = &st->svc`; loader set truoc entry, clear sau entry
  (`sloader4.c:1107,1111`). Golden LUTROW entry chi nhan `r0`, KHONG nhan
  `svc`/`path` (`entry_fpl.S:8-13,111-116`); mot task sinh ra sau do khong duoc
  gia dinh `SL_SVC_AT` con hop le.
- Field co evidence (`sloader4.h:84-135`, LOADER disasm `0x8D0..0xA56`):
  `claim +0x08`, `claim_res +0x0C`, `chain_next +0x10`, `cave_alloc +0x14`,
  `publish +0x18`, `log +0x1C`, `holder +0x20`, `self +0x24`,
  `uncached +0x2C`, `self_path +0x30`, `file_is +0x34`, `provide +0x38`,
  `find +0x3C`, `sups_list +0x50`, `file_read +0x5C`, `borrow +0x60`,
  `ui_go +0x64`. Con tro la PC-relative: runtime = `res + (static - 0x530)`;
  KHONG goi truc tiep `0x40B7` (`file_read`) hay `0x3959` (`find`).
- Raw firmware calls da co evidence trong golden/trial: heap
  `F_GET 0xC001D740 / F_ADDR 0xC001D7F0 / F_FREE 0xC001D7A0`, task
  `0xC0016A58 / 0xC0016BC0`, sleep `0xC03707F0`, cache
  `0xC000E91C / 0xC000EABC`, file
  `0xC04408B8 / 0xC04408F8 / 0xC03660A8 / 0xC03661C8 / 0xC0366278 /
  0xC0366300 / 0xC0366238 / 0xC03660E8`, directory
  `0xC0366B30 / 0xC0366BA8 / 0xC0366C10 / 0xC0366B58`.
- Golden card KHONG co COLS provider: KHONG tim thay `COLS`/`COLS_ID` tren the,
  chi `SUPMGR.BIN` la FSB4 hop le, LUTROW la raw Screen Flip. Vi vay
  `svc->find(svc, COLS_ID)` tra 0. Khong the chi goi `cols.c`: phai embed
  provider tuong equivalent trong worker/sup, neu khong `lvb_install` tu choi
  (`lvb.c:631-636`) va khong co COLOR row/setter (`cols.c:116-130`).
- JFT tren the `12856 B = 64 header + 12580 payload + 212 chart`; `lvb.c` doc
  `JFT_BYTES=12644 = 64 + 12580` (`lvb.c:99,580-581,589,593`), 212 byte chart
  duoc bo qua. Khong duoc hieu 12856 la ket qua doc cua `lvb_jft_in`.

I. TRANG THAI
- Da mo ta build, lam ro route, loai trial, map dependency va service;
  CHUA compile, CHUA dong goi, CHUA dua file cho user, CHUA cham the/camera.
- Dang kiem tra them: co the embed COL-Share provider that ma van faithfully
  va nam trong 8704 B khong. Neu khong, DUNG va bao user; khong "thu" ngan
  gon bang in-place write.

J. QUYET DINH DUNG (27/11) — KHONG BUILD
- Ket qua rà `colshare.c` (chi doc): `NOT_ENOUGH_EVIDENCE / MUST_STOP`.
  Chi tiet: `analysis/STOP_COL_SHARE_PROVIDER_20261127.md`.
  Khong sinh worker, khong dong goi, khong ghi the/camera.
- Ly do 1 (service): worker boot-bin cua golden LUTROW chi nhan `r0`, khong co
  `sl_svc`/path; `SL_SVC_AT` chi hop le luc sup entry (`entry_fpl.S:8-13,111-116`,
  `sloader4.h:138-139`). Provider can duong `claim/publish/provide/find/file_read`
  khong co duong goi hop le tu raw worker.
- Ly do 2 (size): provider that da lon hon gioi han. `COL-Share_v0.0.1test.BIN`
  dai 21716 B, `section_off=18664` => text ~18604 B
  (`build_colshare.py:98-102`); it hon 8704 B khoang 9900 B, truoc khi cong
  `cols.c`, `lvb.c`, wrapper va du lieu host. Khong duoc phep stub cac phan
  `sync/root_write/csv/icon/table/fpui_stock_apply` vi tro thanh in-place/shortcut,
  vi pham `RULES.md:5-13`.
- Ly do 3 (evidence thieu): FV hook/AI stock (2 ung vien `0xC0159068` /
  `0xC05DE3E0`), `cs_section`/FPUI block/CSV/icons/tiles/labels/probe strings
  chua duoc map va verify cho fp L. Khong duoc chon theo "word nhin co ve dung".
- Ly do 4 (R2): chua co worker nen entry `0xB800F000`, size <=8704, 0 relocs,
  0 VFP/NEON van PEND; khong the release.
- Con lai da PASS: 16 COLOR sites, ROOT/6 cap table, GUITAB/KEY/POOL/ITEM/SET/
  KEY_MODE/MEM, DNG/MakerNote/YGAM/CKNEE deu co evidence; nhung chua du de build
  tron ven mot COL-Share provider theo R1.
- Buoc tiep theo chi co the la thu thap them evidence hoac xin user chon huong
  khac (vi du duong FSB4 COLS provider co service table va host section duoc map).
  Khong tu y doi thanh trial/in-place.

K. HUONG DUOC CHON (27/11, user)
- User chon: tiep tuc `Map FSB4 provider (Recommended)`. Pham vi: chi doc, map
  duong FSB4 COLS provider co `sl_svc` + host section cho fp L 3.02. Khong build,
  khong flash, khong cham the/camera cho den khi co evidence va R2 xong.
- Cac task read-only se rà: (1) loader contract/kich thuoc bo nho cua FSB4 sup
  tren golden LOADER, (2) du lieu host section `cs_section` cua COL-Share tren
  image/dump fp L, (3) duong compile LUT client sup khong VFP.

K.1 HOST SECTION `cs_section` — EVIDENCE COMPLETE (27/11)
- Ket qua read-only: `SECTION_EVIDENCE_COMPLETE`. Chi tiet se ghi vao
  `analysis/STOP_COL_SHARE_PROVIDER_20261127.md` (phu luc). Van CHUA build/flash.
- Cau truc: `colshare.c:101-120`; packer `colshare_ui.py:311-358`; template
  `COL-Share_v0.0.1test.BIN` (`file_len=0x54D4`, `cfg@0x30`,
  `state_off=0x5500`, `section_off=0x48E8`) — fp gia tri cfg khong port nguyen.
- Da verify structure-level tren fp L: CSV 3 file
  `0xC0D6642C/453`, `0xC0D665F4/483`, `0xC0D667D8/452` (byte-identical, unique);
  `csv_field=(56,2,447,1)`; 19 donor icons = fp+$FD40, XCI `XC\0\0` 86x74 va
  ten NBR tim thay moi ten 1 lan; FPUI PAGE set `0xC1D6E7E6`, len `0x82DF`,
  byte-identical; label clip `0xC1D76908` (`tag 0x1000A`, `size 0xD0`,
  16 keys), insert `0x78` tai rel `0x81F2`, text end `0xC1D769FC`.
- FV hook: fp `0xC05E5BEC/0x60681840` -> fp L `0xC05E1DCC`; fragment return
  word phai patch `0xC05E5BF1 -> 0xC05E1DD1` (site+5). AI hook:
  `0xC05DE3E0`, BL -> `0xC05D2D98`, callee 64B byte-identical; loai boi
  `0xC0159068` (chi trung word, BL khac). Cave `0xC072E060/0xC072EFB4` giong.
- Host-owned (khong can firmware evidence): tile 797 B (`'COL'`), RAW-View probe
  strings, log strings, cap words, csv_tail. Khong duoc tim trong image.
- Con thieu ngoai `cs_section`: `recording()` `0xC347D1D4/0xC3476609/0xC347E08F`
  (`colshare.c:556-560`) CHUA co mapping fp L. Khong duoc chon tu do.
- KET LUAN: phan host section khong con ly do `MUST_STOP`; nhung provider build van
  PEND cho den khi rà xong loader FSB4 va compile LUT client.

K.2 LOADER FSB4 — FEASIBLE (27/11)
- Golden `LOADER.BIN` co the enumerate them FSB4 sup: `wanted()` nhan moi `.BIN`
  khong an, khong `LOADER.BIN` (`sloader4.c:587-595`); khong co allowlist.
  `header_ok()` yeu FSB4/48B/`file_len==size`/`block_size<=MAX_BLOCK` va
  `min_svc<=7` (`sloader4.c:710-720`). Entry goi `(run, &st->svc, sp->path)`
  (`sloader4.c:696,789`), nen khong phu thuoc `SL_SVC_AT` cua raw worker.
- Gioi han `0x2200/8704` chi cho patched raw boot-bin worker
  (`audit_fpl_worker.py:18-19`, `R2_PREFLIGHT_20261127.md:60,75-80`).
  FSB4 cap that la `MAX_SUPS 32`, `MAX_SERVICES 16`, `MAX_BLOCK 0x01000000`
  (`sloader4.c:97-104`); golden disasm kiem tra `0x01000000`, khong `0x2200`.
- Golden FSDS disabled count = 0; khong hardcode `COLS`/`LUTR`/`SMGR`; them file
  FSB4 co `sup_id` rieng khong bi chan. Golden LOADER/SUPMGR/LUTROW/UI/AutoRun
  giu nguyen; delta chi la them 2 file FSB4 (`COLS`, `LUT4`) vao `\fpSup`.
- COLS join order-independent: provider `svc->provide(COLS_ID, &api)`
  (`colshare.c:1099-1103`), client late `find(COLS_ID)->add()` (`cols.c:104-124`)
  hoac early `provide(COLS_TAG(API_ID), c)` (`cols.c:122`); provider keo client
  som qua `sups_list + find` (`colshare.c:1153-1160`).
- Con phai verify truoc build: UI pack/`ui_go` v7 va `fpui_stock_apply()`
  (`sloader4.h:126-134`, `colshare.c:1108-1112`); DMA/heap alias cua block moi;
  `recording()` `0xC347D1D4/0xC3476609/0xC347E08F` chua co mapping.
- R2 cua worker cu khong ap dung cho duong FSB4; can dinh nghia audit tuong
  duong cho 2 FSB4 sup (header/entry/block, 0 reloc, 0 VFP, golden byte-identical,
  simulation) truoc khi release.

K.3 COMPILE PATH LUT SUP — EVIDENCE COMPLETE (27/11)
- Shipped LUT la 1 TU: `build_sup.py:43` `SOURCE=native/lut4.c`, `:185-191` compile.
  `lut4.c` include `fpsup_ui.c`, `library4.h/cols.h`, `borrow.c`, `library4.c`,
  `color_ui.c`, `import.c`, `cols.c`, `dng.c`, `lvb.c`, `conv.c` -> `jfit.c`
  (`lut4.c:12-14,36-37,169,451-460`; `library4.c:47`; `conv.c:26`).
- `build_sup.py:110,188-191` bat VFP cho TOAN TU vi `conv.c/jfit.c` dung float
  (`conv.c:65-91,505-524`; `jfit.c:10-13`). Day la camera payload, khong chi host;
  ghi chu truoc do trong `R2_PREFLIGHT_20261127.md:207-209` la intent, khong phai
  evidence compiler. Offline JFT generation van giu nguyen ARM/Unicorn
  (`analysis/jft_fpSup_native/full/report.json:6`).
- Duong moi: `B.compile_unit` (`build_v4.py:63-77`) voi `V3.CFLAGS`
  (`build_v3.py:38-41`), them `-mno-movt`, khong `-fPIC`, khong `conv.c/jfit.c`.
  Dinh nghia `CONV_CAP/CONV_MAGIC` va stub cac API `conv_ok/score/start/finish/
  row/vtext/title/view/chart_up/chart_close/running/busy/hint`. Giu `sup_entry`
  tuong duong `lut4.c:463-528` nhung bo conv/JFT worker.
- Macros unguarded: vi `-Werror` phai `#undef` roi define lai truoc include.
  Da co bang remap LVB/FPUI/MakerNote/CKNEE tu site maps; `colshare.h:40`
  `COLS_ROOT` cung phai thanh `0xC2F28ECC`. Literal `0xC02D5DF0 -> 0xC02D7E00`.
- FSB4 khong gioi han 8704: `MAX_BLOCK 0x01000000` (`sloader4.c:103,710-719`).
  LUT FSB4 hien co file_len 597000, block_size 611392; wrapper bo conv/jfit nen
  size-plausible, nhung chua the noi chinh xac khi chua build.
- CON CHAN truoc build (runtime, khong phai compile): DNG sites `dng.c:18-25,33-38`
  khong co remap; file API `library4.c:51-59,81-105`, `import.c:167-170,330-387`
  phan lon chua verify (chi f_write co ung vien); recording
  `0xC347D1D4/0xC3476609/0xC347E08F` chua map; UI `ui_go` v7 /
  `fpui_stock_apply` va DMA/heap alias can verify. Khong duoc tu chon.
- Trang thai: compile-path evidence xong; van CHUA build. Dang rà tiep cac diem
  con chan truoc khi quyet dinh build/release.

K.4 DNG / FILE API — EVIDENCE COMPLETE (27/11)
- DNG macros co remap fp L verified: `DNG_CM 0xC02C6780`, `DNG_HSM 0xC02C6A70`,
  `DNG_CURVE 0xC02C6BB0`, `DNG_TAB_A 0xC09A4EC4`, `DNG_TAB_D65 0xC09A4E34`,
  `DNG_CM1_MOVW 0xC02C6914`, `DNG_CM2_MOVW 0xC02C69C8`, `DNG_TAB_LEN=72`.
  6 BL sites/stock word verified:
  `0xC02C8CD0/0xEBFFF6AA`, `0xC02C8D00/0xEBFFF75A`, `0xC02C8D10/0xEBFFF7A6`,
  `0xC02C9B08/0xEBFFF31C`, `0xC02C9B84/0xEBFFF3B9`, `0xC02C9B94/0xEBFFF405`.
- Raw file/dir APIs fp L verified: `f_ctor 0xC03660A8`, `f_open 0xC03661C8`,
  `f_seek 0xC03663F8`, `f_read 0xC0366278`, `f_close 0xC0366238`,
  `f_dtor 0xC03660E8`, `f_write 0xC0366300`, `DIR_CTOR 0xC0366B30`,
  `DIR_OPEN 0xC0366BA8`, `DIR_NEXT 0xC0366C10`, `DIR_DTOR 0xC0366B58`.
- DNG la metadata cho DNG (dng.c:1-15), khong nam tren duong JPG
  (`lvb.c:1-2`: "The DNGs keep the stock tags"). `LUT_BISECT=2` KHONG dung vi
  no tat ca DNG va LVB (`cols.c:100-101`); neu bo DNG cho JPG-only phai bo truc
  tiep `dng_install` va giu `lvb_install`. Khong dung bisect de "thu".
- Duong JPG giu `svc->file_read` (`lvb.c:580`, `JFT_BYTES=12644`); co the vo hieu
  `.cube` scan/settings writeback bang `cfg->import_off=0`, `library_busy()=0`,
  nhung phai cung cap buffer 12644 B qua `lut_borrow()` that hoac block-backed;
  stub tra 0 lam `lvb_jft()` fail `0x20000` (`lvb.c:578-582`).
- `library_busy()` RAM gates van NO_EVIDENCE; stub=0 duoc ghi nhan la thay doi
  hanh vi (khong recording), chi chap nhan neu khong recording.
- Trang thai: DNG/file khong con chan; con UI/DMA/recording gates va R2-like
  audit cua FSB4. CHUA build/flash.

K.5 RECORDING / UI / DMA — VERDICT CUOI: MUST_STOP (27/11)
- Recording gates co mapping fp L bang instruction-context: selector
  `0xC347DFE8` (`[obj+0x14]`, `cmp #0x21` tai `0xC0353030`), main byte
  `0xC347EEA3` (`[r4+0x157]` tai `0xC035CBB8`), alternate `0xC347741D`
  (`[r2+0x3D]` tai `0xC03326E0`). Phai GIU gate active; khong hardcode 0.
- DMA/cache/heap/SL_SVC_AT da ro: alias `0x80000000`, cached shift `0x4->0xC`,
  dcache/icache `0xC000E91C/0xC000EABC`, desc/addr `0xC001D740/0xC001D7F0`,
  heap/get/free `0xC001CF78/0xC001D038/0xC001D2B8`, cave `0xC072E064/0xC072EFB4`.
  `0xC072F6F8 = LOAD_DONE_US`, `0xC072F6FC = SL_SVC_AT`; FSB4 entry KHONG can
  SL_SVC_AT vi nhan `svc` truc tiep.
- `fpui_stock_apply()` chi can v6 `borrow`, KHONG can v7 `ui_go`. Nhung LUT
  manager FT page can v7 `ui_go` (`color_ui.c:449-461`, `sloader4.h:126-136`).
- CHAN CUOI: (1) FPUI reader-layout offsets `+0x80/+0x8C/+0x24/+0x24`
  (`fpui_stock.c:116-132`) chua verify tren GUI object fp L; (2) khong co
  `LOADER.BIN` fpL da build/verify voi `FPSUP_UI=1` va `ui_go` v7 chay duoc;
  (3) chua co artifact FT page `FT_Y6 -> FT_LUTMGR`, `FT_Go=0` tren fp L;
  (4) `library_busy()` extras `0xC358E140/0xC35A952C` chua map.
- KET LUAN: **MUST_STOP**. Khong build COLS/LUT4, khong dong goi, khong flash.
  Can them dump/artifact verify cac muc tren (hoac user cho phep mot duong co
  evidence khac). Khong tu y doi sang trial/in-place.

K.6 USER CHON CUNG CAP DUMP/ARTIFACT (27/11)
- Da tao `diagnostics/DUMP_UI_R2/AutoRun.txt` + `README_VI.txt`: chi 6 lenh
  `mem save` (sleep 3000), KHONG `mem set`, KHONG nap BIN. Pham vi:
  `D_GUI 0xC37B6000/0x4000`, `D_NBU 0xC18D0000/0x4000`,
  `D_REC 0xC3477000/0x8000`, `D_LIBBUSY_A 0xC358E000/0x1000`,
  `D_LIBBUSY_B 0xC35A9000/0x1000`.
- User tu backup AutoRun cu, chep file dump, boot 10-15 s, copy 5 .DMP ve
  `diagnostics/DUMP_UI_R2/`, restore AutoRun. Agent khong cham the/may.
- Ngoai dump: can artifact neu co san tu build fp L da test: `LOADER.BIN` voi
  `FPSUP_UI=1` + `UI\FPSUP.BIN`, `UI\SUPMGR.BIN`, `UI\COLOR.BIN` (FT_Y6 ->
  FT_LUTMGR, FT_Go=0). Khong co thi khong tu build tam.
- Trang thai van MUST_STOP; dump/artifact la dieu kien de mo lai, khong phai
  phep build.

K.7 DUMP_UI_R2 — DA PHAN TICH (27/11)
- User da copy 5 .DMP; hash ghi trong `analysis/DUMP_UI_R2_ANALYSIS_20261127.md`.
- Recording gate DORMANT: selector `0xC347DFE8 = 0x20`, main `0xC347EEA3 = 0`,
  alt `0xC347741D = 0`. library_busy extras `0xC358E140/0xC35A952C = 0` va
  hang xom cung 0 (chi xac nhan trang thai, KHONG cap phep stub).
- `0xC18D01A0 = 0x0055424E` ("NBU"), `0xC18D01B4 = 0`.
- FPUI reader layout CHUA PASS: `FST_GUI_OBJECT 0xC37B7048 = 0` (source fp)
  khong co gia tri); `0xC37B6B10 = 0xC6AFF318` (POOL/app candidate, nam ngoai
  vung dump cu) -> khong doc duoc `app+0x80/+0x8C`. Khong co word nao bang
  `NBU_BASE 0xC18D01A0` trong 5 vung dump.
- Da tao `diagnostics/DUMP_UI_R2B/AutoRun.txt` + `README_VI.txt`: chi 1 lenh
  `mem save \\D_APP.DMP 0xC6AFF000,,0x2000`, khong mem set. User se chay va
  copy D_APP.DMP ve; sau do parse tiep. Van MUST_STOP.

K.8 DUMP_UI_R2B — DA PHAN TICH (27/11)
- D_APP hash `baa7491b8a502f0a15c34c6eca3a17cb07bc381af10cfadb78775acba0cb22a4`.
  Bao cao: `analysis/DUMP_UI_R2B_ANALYSIS_20261127.md`.
- `0xC37B6B10 = 0xC6AFF318`; tai app `0xC6AFF318+0x80 = 221`, `+0x8C =
  0xC6C06210`. Hai gia tri nay hop le (count/screens) theo `fpui_stock.c:125-127`.
  Gia tri `0xC6AFF318 = 0xC69FEA40` la word khac, KHONG nhan lam app.
- screens[0] nam ngoai D_APP, nen chua doc duoc; chua co word nao bang NBU_BASE.
  FPUI reader layout van CHUA PASS.
- Da tao `diagnostics/DUMP_UI_R2C/` (4 lenh `mem save`, 0 `mem set`) de doc
  `0xC6C00000/0xC6C04000/0xC6C08000/0xC6C0C000`, moi vung 0x4000. User se copy
  4 .DMP ve; sau do parse tiep `screen+0x24` va `reader+0x24`.
- Trang thai van MUST_STOP, chua build/flash.

K.9 DUMP_UI_R2C — DA PHAN TICH (27/11)
- Bao cao `analysis/DUMP_UI_R2C_ANALYSIS_20261127.md`; hash 4 file da ghi.
- `screens[0] = 0xC6C275BC`; cac phan tu tiep theo stride `0x64`
  (`0xC6C27620`, `0xC6C27684`, ...). Vung dump R2C chi toi `0xC6C10000` nen
  khong doc duoc `screen+0x24`.
- Co dung 1 word `NBU_BASE 0xC18D01A0` tai `0xC6C05E0C` => reader hop le la
  `0xC6C05DE8` (`reader+0x24 = hit`). Gia tri tai chinh reader khong quan trong;
  dieu can chung minh la `screen+0x24 == 0xC6C05DE8`. Cac word tro den reader:
  `0xC37B6C74`, `0xC6C05EA8`. Chua co full chain vi chua doc duoc screen[0].
- Da tao `diagnostics/DUMP_UI_R2D/` (2 lenh `mem save`, khong `mem set`) de doc
  `0xC6C27000/0x2000` va `0xC6C2C000/0x2000`. User se copy 2 .DMP ve.
- FPUI reader layout van CHUA PASS; MUST_STOP giu nguyen, chua build/flash.

K.10 DUMP_UI_R2D — FPUI READER LAYOUT PASS (27/11)
- Bao cao `analysis/DUMP_UI_R2D_ANALYSIS_20261127.md`. Hash D_SCREEN0
  `dbe023de4119db90a04b9528fa4779a1b83abedad912ba027ecf59368979eae6`,
  D_SCREENX `2dcb72095ee5d0d09d90c41f286cdd5f1f27f5f4a7fc0c3519aed22316d2429e`.
- Chain day du theo `fpui_stock.c:121-132`:
  `0xC37B6B10 -> app 0xC6AFF318` (`+0x80 count=221`, `+0x8C screens=0xC6C06210`)
  -> `screens[0]=0xC6C275BC` -> `screen+0x24 (0xC6C275E0)=0xC6C05DE8`
  -> `reader+0x24 (0xC6C05E0C)=0xC18D01A0 = NBU_BASE`. **PASS**.
- Cross-check: 1 word duy nhat bang NBU_BASE, va nhieu screen (stride 0x64)
  deu tro cung reader `0xC6C05DE8`. Khong can dump RAM them.
- Con lai (khong phai dump): artifact `LOADER.BIN` fpL co `FPSUP_UI=1`/`ui_go` v7,
  `UI\\FPSUP.BIN`, `UI\\SUPMGR.BIN`, page pack `FT_Y6 -> FT_LUTMGR`, `FT_Go=0`;
  sau do audit R2-like cho FSB4. MUST_STOP giu nguyen den do.
- Dinh nghia "artifact da test" (de tranh hieu lam): (a) file da chay tren camera
  fp L 3.02 va UI/page LUT mo duoc (user la nguoi duy nhat chay hardware), hoac
  (b) file do mot build fp L tao ra, minh verify cấu trúc offline va ghi ro la
  chua camera-proven; khi do van can user test tren camera truoc release. Khong
  duoc tu nhan "tested" chi vi source co rule `FT_Y6 -> FT_LUTMGR`.

K.11 SCAN LOADER/UI CO SAN (27/11)
- User noi co cac file loader duoc build truoc do. Da scan 141 file `LOADER.BIN`
  (`analysis/LOADER_UI_ARTIFACT_SCAN_20261127.md`): 46 ban la golden copy
  `e6084848...` (khong co fp L UI hook sites), 26 ban la release fp upstream
  `41f3218a...` (size 7260), con lai la cac stage/fpl_port khac. Khong file nao
  chua site/stock/FPUI cua `FPSUP_UI` fp L theo checklist (lit hoac movw/movt).
- `stages/FPL_TEST_UI*` co `UI/COLOR.BIN`, `FPSUP.BIN`, `SUPMGR.BIN` dang
  `FT4S` va co string `FT_Y6`, `FT_LUTMGR`, `FT_Go` (hash giong
  `fpsup-lut-v0.1.1test` upstream fp 5.02, KHONG phai build fp L). LOADER cua
  cac stage nay la VBIN raw-worker (AutoRun toan `mem set`), khong phai FSB4
  loader co `ui_go` v7. Khong duoc chap nhan lam artifact fp L.
- Ket luan: cac file co san KHONG dong 3 blocker con lai. Can user chi ro
  duong dan/file cu the neu co build `FPSUP_UI=1` fp L khac; neu khong, van
  MUST_STOP va chi co the rà tiep (read-only) viec tao artifact.
- User xac nhan: **khong co artifact FPSUP_UI/UI fp L**. Da mo 2 task read-only:
  (1) map duong build `LOADER.BIN` `FPSUP_UI=1` cho fp L; (2) map duong tao UI
  page pack fp L (`FPSUP/SUPMGR/COLOR`, `FT_Y6 -> FT_LUTMGR`, `FT_Go=0`).
  Khong build/flash; se tong hop verdict truoc khi xin phep build.

K.12 LOADER FPSUP_UI=1 — MAP XONG: MUST_STOP (27/11)
- `FPSUP_UI=1` la nhanh compile, khong patch sau link: `build_v4.py:51-77`
  (`ui_stock_defines`, `-DFPSUP_UI=1`); `sloader4.c:987-992` include
  `fpsup_home.c`; `sloader4.c:1040` cai `svc_ui_go`; `sloader4.h:126-134` v7.
- Site/stock fp L da verify truc tiep: `0xC0560734=0xEB000005` (BL den
  `0xC0560750`, 94/96 byte), `0xC05E1D38=0x3FFFF1B1`, `0xC05E23A8=0x428A6942`,
  `0xC05E23C0=0x69406902` (96/96 byte). `MainY5` GUI id = 21 qua M table
  `0xC0D1D8A4`. GUI object/NBU da PASS o R2D.
- Sua loi checklist: `GUI_NEXT0_FPL 0xC056074C` SAI (la `pop {r4,r5,r6,pc}`),
  phai dung BL target `0xC0560750`. `FPUI_SCREENS` phai la `0xC054A1E0`
  (24/24), khong phai `0xC020FDE0` (18/24). Them `FPUI_LANG_APPLY=0xC05DA799`.
- Loader core/dat da co evidence: `tick_us 0xC0029320`, `poff 0xC00239B8/
  0xC0024038`, f_*/dir_* nhu bang K.4, `SL_SVC_AT 0xC072F6FC`, cave/arena
  `0xC072E060/64/EFB4`, LOAD_DONE `0xC072F6F8`.
- CHAN: khong co source tree fp L da port; `build_v4_fpl.py` la placeholder;
  `build_v4.py` van doc `MAIN_c0000000.bin` (fp) va UI_SITES fp; thieu module
  `elf_text.py/nbr.py/sl_pages.py/nbu_probe/nbr_stock.py`; clang khong co PATH;
  working tree dirty; reader offsets `+0x10/+0x14` chua verify; R2 UI simulation
  chua chay. Khong the build duoc phep tu workspace hien tai. Gi MUST_STOP.

K.13 UI PAGE PACK — DONOR EVIDENCE COMPLETE, ARTIFACT CHUA CO (27/11)
- Bao cao day du: `analysis/FPL302_UI_PACK_MAP_20261127.md`. Donor tĩnh fp L da
  VERIFIED: anh `fb8c2096...`; NBU pool `C18D01B4` (221/221 sets); NBR
  `C0D32140` (2259 entries/2005 XCI); `English.nloc C0D9FDEC` hash
  `62024933...`; GUI1 `C0D1D8A4` MainY5 id 21; MainY5 `C218CB2E..C21A8E7D`;
  Y5_1 `C2C61082..C2C7F162`; 19 descriptor sites. Record `FT_Go=0`/`LC_Go=0`
  chi la `VERIFIED_fpL-derived`, chua co runtime proof.
- `stages/FPL_TEST_UI*/UI/*.BIN` bi LOAI: hash trung upstream fp 5.02
  `fpsup-lut-v0.1.1test` (`FPSUP 19ea6cd0...`, `SUPMGR d2c5f1c4...`,
  `COLOR 41f96803...`); LOADER la VBIN raw-worker, khong co ui_go v7.
- Can tao `UI/FPSUP.BIN` (FT_Y6/TransFtTab), `UI/SUPMGR.BIN` (FT_LIST, FT_Go=0),
  `UI/COLOR.BIN` (FT_LUTMGR+FT_LUTSET, FT_Y6->FT_LUTMGR, FT_Go=0/LC_Go=0),
  giu FT4S `0x53345446`, 17-word header. Builder van doc anh fp 5.02; can
  adapter doc `FPL_V302.bin.main.bin` slice `0x2F00000`, StockNbr
  `C0D32140`, verify `English.nloc` hash va `MainY5=21`.
- Sua lai K.12: helper modules khong mat hoan toan — co trong
  `analysis/_fpSup_public_min/...` va `analysis/_fpSup_full_src/...`, nhung thieu
  trong cay `repos_study/fpSup-src`, nen can adapter/sys.path, khong duoc chep
  vao golden tree. Code sites dung bang K.12, khong cong `+0xFD40`.
- CHAN: khong co LOADER `FPSUP_UI=1`; khong co dump/artifact FT page chay voi
  `FT_Go=0`; reader pool `+0x10/+0x14` (`fpsup_home.c:25-26,134-142`) chua verify
  (R2D chi chung minh `+0x80/+0x8C/+0x24/+0x24` den NBU). Gi MUST_STOP.

K.14 FSB4 R2-EQUIVALENT AUDIT — DINH NGHIA XONG, PENDING (27/11)
- Bao cao: `analysis/FSB4_R2_AUDIT_PLAN_20261127.md`; script read-only
  `analysis/audit_fsb4_sup.py`. R2 worker cu khong ap dung: FSB4 co header 48 B,
  entry theo header, `MAX_BLOCK=0x01000000`, loader truyen `svc` truc tiep.
- Audit bat buoc: magic/header_len/file_len/block/entry/min_svc/flags/dma/name;
  `sup_id COLS=0x534C4F43`, `LUT4=0x3454554C`; 0 relocation tu ELF; 0 VFP/NEON
  trong text range do build report khai bao; flags compile khong fPIC; khong
  conv/jfit trong payload; golden byte-identical; delta chi them 2 file (va UI
  neu duoc duyet). Loader UI can kiem tra cac site/stock K.12 va svc.version 7.
- Simulation bat buoc: load order khong bi disabled list chan, COLS provide/find
  hai chieu, apply order `lvb_jpath->file_read->lvb_jft_in->lvb_build->lvb_rec->
  publish->set_record`, bo truc tiep `dng_install`, gate recording con active,
  FT transitions/FT_Go, 3 JFT 12856 B offline.
- Self-test script tren golden SUPMGR: header PASS, 3 golden hash PASS, con PEND
  relocation/VFP/loader vi khong co ELF va khong co ung vien. Khong co
  COLS/LUT4/UI loader de audit => verdict PENDING. Can user duyet route truoc
  khi build; gi MUST_STOP.

K.15 USER CHON PHUONG AN 1 — SOAN STAGED, CHUA BUILD (27/11)
- User xac nhan chon (1): duoc phep **soan adapter/source trong thu muc staged
  moi**, van KHONG build, KHONG dong goi, KHONG flash, KHONG cham card/camera,
  KHONG ghi golden.
- Staged du kien: `builds/fpl302_ui_stage/` (loader-v4 port + ui-adapter).
- Mo 2 task song song, moi task chi write trong staged:
  (a) port loader source `FPSUP_UI=1` theo evidence K.12; (b) adapter UI pack
  doc anh fp L va verify donor theo `FPL302_UI_PACK_MAP_20261127.md`.
- Sau khi co ket qua se cap nhat HANDOVER va van xin phep truoc khi build.

K.16 STAGED LOADER FPSUP_UI=1 — XONG, CHUA BUILD (27/11)
- Thu muc `builds/fpl302_ui_stage/loader-v4/` da co: `sloader4.c/h`,
  `sloader4_entry.S`, `fpsup_home.c`, `fpsup-ui/fpsup_ui.c`, `fpsup-ui/fpui_load.h`,
  `build_v4.py`, `build_v4_fpl_staged.py`, `PORT_NOTES.md`, `_helpers/{build_v3,
  armasm,cave,elf_text}.py`. Khong co `out/`, khong co LOADER.BIN. Khong build.
- Da patch: tick `C0029320`; poff `C00239B8/C0024038`; f_*/dir_* fp L;
  GUI_SITE `C0560734`, GUI_NEXT0 `C0560750`, SITE_RES/OWN/REM `C05E1D38/
  C05E23A8/C05E23C0`; FPUUI theo K.12 gom `SCREENS C054A1E0`,
  `LANG_APPLY C05DA799`. Khong dung giá tri cu `C056074C/C020FDE0`.
- Build wrapper mac dinh dry-run, doc `FPL_V302.bin.main.bin`, verify 4 stock word
  truoc compile, clang ro `C:\Program Files\LLVM\bin\clang.exe`, flags V3 khong
  `-fPIC`, `-mno-movt` chi cho assembly wrapper, ghi duy nhat
  `builds/fpl302_ui_stage/out/LOADER.BIN` neu co `--execute-build`.
- Da them gate fail-closed `assert_evidence_gates()`: `--execute-build` tu choi
  den khi verify duoc reader-pool `+0x10/+0x14` (`fpsup_home.c`) hoac tat string
  hooks. Con NO_EVIDENCE: PL_*/PF_*, MARK_DATA, UI-pack/runtime, R2 UI simulation.
- Verdict staged = SOURCE_READY_FOR_REVIEW, KHONG PHAI BUILD_READY. Gi MUST_STOP.

K.17 STAGED UI ADAPTER — DONOR VERIFY PASS, CHUA GENERATE (27/11)
- Thu muc `builds/fpl302_ui_stage/ui-adapter/`: `fpl_donor.py`, `verify_donors.py`,
  `build_fp4_fpl.py`, `color_ui_fpl.py`, `README.md`. Khong co `out/UI`, khong co
  UI BIN. Khong chay generator/compile/package.
- Da chay read-only `verify_donors.py --verify-only` (lan 2, ket qua giong subagent):
  image hash/size PASS; NBR 2259/2259 + 2005/2005 XCI; English.nloc hash
  `62024933...`; MainY5 id 21 qua GUI1 `C0D1D8A4`; NBU 221/221 sets; MainY5/Y5_1
  hash; 19 descriptor sites; loader sites va BL `C0560734 -> C0560750` PASS.
- Adapter dung sys.path shim tro toi helper co san trong `analysis/_fpSup_public_min`
  va `_fpSup_full_src`, patch tam thoi roi phuc hoi; khong chep vao `repos_study`.
  Khong dung `+0xFD40` cho code site. Giu FT4S `0x53345446`/17-word header.
- `FT_Go=0`/`LC_Go=0` va `FT_Y6 -> FT_LUTMGR` van duoc dan nhan `NO_EVIDENCE` runtime;
  chi la record `VERIFIED_fpL-derived`. `--generate` bi gate va chua chay.
- Con chan: LOADER FPSUP_UI that, runtime FT page, reader-pool `+0x10/+0x14`,
  R2 simulation, va `manager_logo` artwork chua duoc duyet rieng.
- Verdict staged = DONOR_VERIFY_PASS, KHONG PHAI GENERATE_READY. Gi MUST_STOP.

K.18 READ-ONLY DUMP REVIEW — READER POOL +0x10/+0x14 DA DUOC CHUNG MINH (27/11)
- User duyet buoc rà read-only cac dump `DUMP_UI_R2/R2B/R2C/R2D`. Khong build,
  khong generate, khong flash, khong cham the/camera, khong ghi golden.
- Tao `analysis/verify_reader_pool_offsets.py` va
  `analysis/READER_POOL_OFFSET_EVIDENCE_20261127.md`. Khoa 12 hash input; neu dump
  doi se fail-closed. Ket qua: chain `GUI C37B6B10 -> app C6AFF318 ->
  screens C6C06210 -> screen C6C275BC -> reader C6C05DE8`; reader+`0x24` =
  `C18D01A0` PASS; reader+`0x10` = `0x0002B018` (176152 B) PASS; reader+`0x14`
  = `C18D01B4` (`NBU_BASE+0x14`) PASS. Cross-check: 100 lan reader, 1 lan pool
  base, 1 lan pool length trong cac dump. Verdict
  `READER_POOL_OFFSET_EVIDENCE = COMPLETE`.
- Cap nhat staged source: `fpsup_home.c` doi t comment `NO_EVIDENCE` thanh
  `VERIFIED_RAM_DUMP`; them `_helpers/reader_pool_evidence.py` vao gate.
  `assert_evidence_gates()` khong con tu choi vi ly do +0x10/+0x14; no verify
  dump value va hash. Dry-run mac dinh da chay lai: 4 stock word OK, gate
  VERIFIED `0x2b018 / 0xc18d01b4`, khong compile, khong tao `out/`.
- UI adapter: `RUNTIME_PROOF` bo reader-pool, them `STATIC_DUMP_PROOF =
  VERIFIED_RAM_DUMP`. Chay lai `--verify-only`: DONOR CHECKS PASS, STATIC DUMP
  PROOF PASS; runtime van con 4 item `NO_EVIDENCE` (FT_Go, LC_Go,
  FT_Y6->FT_LUTMGR, R2 simulation).
- Danh sach chinh xac 19 file staged va SHA-256 (khong co `out/`, khong co BIN):
  (1) `loader-v4/_helpers/armasm.py` `49ed486dff1d4ec4e5cd495ded482fa4bb0fe9ca62d746a172cda6be8791d40f`
  (2) `loader-v4/_helpers/build_v3.py` `b9e09225518a9401f42ee3b2a55be169539f901f5f3835c82a32e169e8496532`
  (3) `loader-v4/_helpers/cave.py` `2c10c1a5a5113eaecbb7a66f6033728ef0b3530c5672b44688cab00a842bdaa1`
  (4) `loader-v4/_helpers/elf_text.py` `38ae2b95728de32b80562ed065e68164862e175cedf33f9ce4dbf617dd9e2a63`
  (5) `loader-v4/_helpers/reader_pool_evidence.py` `6892e14cfbd663a89f965c72f2368185486460c14c95e9ffca991d567bdbcb12`
  (6) `loader-v4/build_v4.py` `a470f1b57e71d96f9a252002a81bc25aea2249824c34e4195a37037aa461fa88`
  (7) `loader-v4/build_v4_fpl_staged.py` `f6f02254a1aeed7d182dda209730223a340767e2fe23ccc95bb46a7b404a828c`
  (8) `loader-v4/fpsup-ui/fpsup_ui.c` `d5468a50c669b9ff4bdf878c7538a18628d06dc3076a7a64ed8202882a83e725`
  (9) `loader-v4/fpsup-ui/fpui_load.h` `1e7caf04a4e1f97135b69e4fdef8c6db6d986a0499c2486e15a7126389fe38af`
  (10) `loader-v4/fpsup_home.c` `1947f173126727c57c0c8ee2bd679187cefb5b5258677708ec0ce59f97619004`
  (11) `loader-v4/PORT_NOTES.md` `d681881a243e10055cc8d54257c4ee5434817b1d2898a4432cd48500a54a3d3a`
  (12) `loader-v4/sloader4.c` `7173956777571be1345288e13717c3feb87c7dc5bfc908fdd4c66b759892a6f7`
  (13) `loader-v4/sloader4.h` `d05b9039fdf71f79513fbc53f6ef8d4c92042189fe7555c12195143df9429535`
  (14) `loader-v4/sloader4_entry.S` `90013526abc898eac8f7169df5373598d83ae25df1943718c26e7023af5790c4`
  (15) `ui-adapter/build_fp4_fpl.py` `343f41ac409d7589ef8010551def7d65ec234a43fe69f3458665b674657b92a8`
  (16) `ui-adapter/color_ui_fpl.py` `8c030da1d4add10ff24608e05e9da10c40bdfda087f7503d0d0a2a63cab9f973`
  (17) `ui-adapter/fpl_donor.py` `d81090a9221d94d708b47c7708972f77dd70c0b5f177886981d1f048a561e2f2`
  (18) `ui-adapter/README.md` `740e301e9164307bd772f54615d769bd0987924e03d2e74fd86a22f30546de40`
  (19) `ui-adapter/verify_donors.py` `c808494462ed1240105b15d1c4949af7caef02e1612de4a67176141533fea03b`
- Preflight read-only sau cac sua doi: 15 file core cua Trial 43/53/54/59/60
  van byte-identical (5 trial x 3 file LOADER/SUPMGR/LUTROW):
  LOADER `e6084848...64b2c`, SUPMGR `178ad2c3...311fa`, LUTROW
  `530f3a71...e3e141`. Khong file golden nao bi ghi.
- Con chan khong doi: (a) chua co `LOADER.BIN` that `FPSUP_UI=1`/`ui_go` v7;
  (b) chua co artifact chung minh runtime `FT_Go=0`/`LC_Go=0` va
  `FT_Y6 -> FT_LUTMGR`; (c) chua co UI BIN de audit; (d) R2 FSB4/UI simulation
  chua chay; (e) `manager_logo` artwork chua duoc duyet rieng; (f) `PL_*/PF_*`,
  `MARK_DATA` van `NO_EVIDENCE`. Khong build/generate/package/release khi chua
  co phep rieng. Item reader-pool khong con la blocker; tong the van MUST_STOP.

K.19 TIEP TUC — R2 SOURCE PREFLIGHT, VAN CHUA BUILD (27/11)
- User noi "tiep tuc"; hieu la tiep tuc chuan bi read-only, KHONG phai lenh
  build/generate (R2 chua xong nen van cam build). Khong compile, khong package,
  khong cham the/camera, khong ghi golden/staged BIN.
- Chay `analysis/audit_fsb4_sup.py --payload-dir ...FPL302_TRIAL43.../fpSup`:
  golden LOADER/SUPMGR/LUTROW deu PASS; loader UI PEND (khong co --loader);
  verdict `PENDING`. Report `analysis/AUDIT_FSB4_R2_PREFLIGHT_20261127.json`.
- Tao `analysis/audit_fsb4_staged_source.py` (read-only, khong phai R2 release
  audit/simulation). Kiem tra 19 file staged theo hash K.18, khong co `out/` hoac
  BIN, khong constant cu trong code active, flags V3 nguyen ven khong `-fPIC`,
  `-mno-movt` chi trong assembly wrapper, khong VFP/NEON, khong `conv.c/jfit.c`,
  4 stock word, gate reader-pool. Ket qua `SOURCE_PASS_R2_PENDING`, 0 FAIL, 2 PEND.
  Report `analysis/AUDIT_FSB4_STAGED_SOURCE_20261127.json`.
- PEND van la: tao COLS/LUT4 sup (c_sup/test/supmgr van `_not_staged`) va R2
  candidate audit + simulation. Cap nhat `FSB4_R2_AUDIT_PLAN_20261127.md` muc 4.
- 19 file staged khong doi; hash van khop. Tong the van MUST_STOP; can phep rieng
  truoc khi build/generate va can R2 candidate PASS truoc khi release.

K.20 STAGED BUILD/GENERATE DA DUYET — LOADER/UI OFFLINE PASS, VAN MUST_STOP (27/11)
- User tra loi "co" cho phep rieng **build/generate staged**; khong bao gom
  package/release/flash/the/camera. Pham vi ghi chi
  `builds\fpl302_ui_stage\out\`. Golden dirs, BACK UP, extracted, repos_study,
  card va camera khong bi ghi.
- Da build `out\LOADER.BIN`: 19,916 B, sha256
  `52EA05B81927F277C928F1B10D2CBF2E4C9E01E87368B07F74AB8EB364739615`;
  record `out\build_records\loader_build.json` + `sloader4.o` (ELF copy,
  `text_end=19532`, source/output hashes). Lenh `--record-only` rebuild ra cung
  bytes, khong ghi de BIN. C flags van dung nguyen V3, khong `-fPIC`;
  `-mno-movt` chi o assembly wrapper; khong VFP/NEON; khong `conv.c/jfit.c`.
- Da generate UI tu fp L donor:
  `out\UI\FPSUP.BIN` 125,801 B `19EA6CD0D7F5ACD2F2227B2350223185E4D7A477BA648CF8CE1E082C530C670F`;
  `out\UI\SUPMGR.BIN` 112,629 B `D2C5F1C48466F04D69D8B3EB04E4A38258D0CED4019D501EA90BAF86736129E5`;
  `out\UI\COLOR.BIN` 246,845 B `078456D3CDDFB6937423F8E330B47D6198098A690411D12F8FCFEEDAD15B624C`.
  Ca 3 la `VERIFIED_fpL-derived`, `runtime_proof=NO_EVIDENCE`; khong phai
  "artifact da test" tren camera. Artwork `manager_logo` da duoc tiet lo truoc
  khi generate.
- `analysis\audit_fsb4_sup.py --loader ... --loader-elf ... --payload-dir ...TRIAL43...\fpSup`
  = **PASS**, 0 FAIL, 0 PEND; report
  `analysis\AUDIT_FSB4_R2_LOADER_UI_20261127.json`. Constant fp L duoc xac nhan
  bang literal/pair, ELF co symbol boundary, `GUI_NEXT0 = GUI_SITE + 0x1C` tu
  BL target, va source pin cho `FPUI_SCREENS` (khong phat sinh call site trong
  loader page). Day la audit cau truc offline, khong phai runtime proof.
- `analysis\audit_fsb4_staged_source.py` cap nhat hash 19 file nguon (mot so file
  tai lieu/helper doi sau K.18; bang hash hien hanh nam trong script/report) va
  them hash 6 output/record. Ket qua `SOURCE_PASS_R2_PENDING`, 0 FAIL, 2 PEND;
  report `analysis\AUDIT_FSB4_STAGED_SOURCE_20261127.json`.
- Kiem tra lai 15/15 core BIN cua Trial 43/53/54/59/60: LOADER
  `E6084848...79164B2C`, SUPMGR `178AD2C3...27A311FA`, LUTROW
  `530F3A71...FC24E3E141` van byte-identical. 3 JFT final trong
  `analysis\jft_fpSup_native\full\fpSup\LUTDATA\` van khop report.json (20/10/40,
  JFIT v7, shift 0): `915BCB0A...CC27859C`, `DEDDD17D...C889B2FD1`,
  `54E5FBF1...DE42CD4DDE83`.
- Tao `analysis\r2_simulation_prep.py` (read-only, **khong phai simulation PASS**):
  `PREP_PASS_R2_PENDING`, 0 FAIL, 7 PEND; report
  `analysis\R2_SIMULATION_PREP_20261127.json`. Da xac nhan offline: 2 report truoc
  do, golden 15/15, 6 hash output/record, 3 JFT, marker tinh cua UI pack, va cac
  pin nguon cho apply order/DNG/gate. 7 PEND: FSB4 header+hygiene COLS/LUT4,
  load order, COLS join order, JPG apply execution, DNG execution, gate runtime,
  UI runtime `FT_Y6 -> FT_LUTMGR` + `FT_Go=0`/`LC_Go=0`.
- Review read-only duong build COLS/LUT4: khong dung truc tiep upstream
  `build_colshare.py`/`build_sup.py` (hard-code fp 5.02, `-mno-movt` trong C
  flags hoac VFP flags, ghi ca card set). Can wrapper staged moi nhung van chan
  vi 4 literal `0xC2DF0210 / 0xC2DF01A8 / 0xC2DF0168 / 0xC2DF017C` trong
  `colshare.c:420,425,728-729` luc do chua co anh xa fp L; cam doan. Khong co
  `COLS.BIN`/`LUT4.BIN`. (4 literal da duoc map offline sau do, xem K.21.)
- Tong the van **MUST_STOP** cho package/release: chua co runtime proof
  `FT_Y6 -> FT_LUTMGR`, `FT_Go=0`, `LC_Go=0`; chua co COLS/LUT4 candidate va R2
  simulation day du; `PL_*/PF_*`/`MARK_DATA` van `NO_EVIDENCE`; can phep rieng
  cuoi cung truoc khi dong goi/phat hanh.

K.21 BON LITERAL COLSHARE DA CO ANH XA FP L — VAN CAM BUILD (27/11)
- User chon tiep tuc "Ra 4 literal". Chi doc image/dump/source; khong compile,
  khong generate, khong package, khong cham the/camera, khong ghi golden.
- Tao `analysis\verify_c2df_literals_fpl.py`; report
  `analysis\C2DF_LITERAL_EVIDENCE_20261127.json` =
  `MAPPING_COMPLETE_R2_PENDING`, 0 FAIL, 2 PEND. Hash 2 image duoc pin:
  fp `AAA5208A...954320E622`, fp L `FB8C2096...1106D4B9`.
- 4 literal la con tro chuoi bien GUI, khong phia code:
  `colshare.c:420 0xC2DF0210 = CM_COLAJ_Effect`,
  `:425 0xC2DF01A8 = CM_COLFIX_Effect`,
  `:728 0xC2DF0168 = CM_COLFIX_ColorMode`,
  `:729 0xC2DF017C = CM_COLAJ_ColorMode`.
- Anh xa fp L (chi cho data string, khong ap cho code site):
  `0xC2DFFE60`, `0xC2DFFDF8`, `0xC2DFFDB8`, `0xC2DFFDCC` tuong ung. Bang chung:
  cung chuoi NUL-terminated, 0x400 byte window byte-identical, va trong tat ca
  lan xuat hien cua chuoi trong image fp L chi co 1 dia chi co window khop.
  Delta quan sat la `+0xFC50`; day la bang chứng data, khong suy theo delta code.
- Callee `POST_INT`: fp `0xC0593F30` -> fp L `0xC0590078` (da verify 10/10 trong
  `LOADER_V4_FPL_REMAP_CHECKLIST.md:45`); ca 2 bat dau bang `0xE92D4070`.
- 2 PEND giu nguyen: chua co runtime proof viec post cursor/effect, va chua co
  COLS/LUT4 staged build + R2 candidate audit. Khong co lenh build nao duoc chap
  hanh; van **MUST_STOP** cho package/release.

K.22 WRAPPER/PLAN COLS+LUT4 CHI DOC — CHUA CO LENH BUILD (27/11)
- User chon "Thiet ke wrapper read-only". Tao 3 file moi trong
  `builds\fpl302_ui_stage\cols-lut4-stage\`: `PINNED_SOURCES.json` (20 source pin,
  78 gate dia chi, 52 word allowlist), `README_PLAN.md`, va
  `stage_cols_lut4_readonly.py`. Wrapper chi co `--format text|json`, khong co co
  build/execute; khong compile, khong ghi BIN/record/report, khong cham
  golden/the/camera.
- Chay dry-run: `PLAN_READ_ONLY_R2_PENDING`, 0 FAIL, 10 BLOCK (9 gate
  NO_EVIDENCE + 1 do chua co candidate). Da kiem tra hash 20 source, hash anh
  `FB8C2096...1106D4B9`, 4 stock word, reader-pool `+0x10/+0x14`, 4 report
  audit/prep, golden 15/15 + staged output, 3 JFT 12856 B / 12644 B frame /
  JFIT v7 / Off / 20-10-40, va moi literal song cua `colshare.c`/`lvb.c` deu co pin.
- Quyet dinh flag: loader giu nguyen; `-mno-movt` chi o assembly adapter. Neu duoc
  phep build COLS/LUT4 sau nay, flag nay la ngoai le rieng cho C TU COLS/LUT4,
  khong them vao `V3.CFLAGS`; cam `-fPIC`, VFP/NEON.
- Payload LUT4 tuong lai: bo `conv.c`/`jfit.c`/`dng.c`, stub `conv_*` theo 3
  identity JFT pin, giu `lvb_install`, bo `dng_install`, cam `LUT_BISECT=2`, JFT
  block-backed; apply order JPG giu nguyen.
- Cap nhat `analysis\COLS_SITE_MAP_FPL.md` muc 6 va hash 3 file moi vao
  `analysis\audit_fsb4_staged_source.py` `EXPECTED_HASHES` (19 -> 22 file).
- Van **MUST_STOP**: chua co COLS/LUT4 candidate, chua R2 audit/simulation day du,
  chua runtime proof `FT_Y6 -> FT_LUTMGR` + `FT_Go=0`/`LC_Go=0`, va chua co phep
  build/generate/package/release rieng bang tu "co".

K.23 USER CAP PHEP "CO" — HOAN TAT ANH XA 3 LITERAL RECORDING (27/11)
- User gui `có`: da ghi nhan la phep rieng. Van chi doc; khong compile/generate,
  khong cham the/camera/golden trong buoc nay.
- `analysis\RECORDING_LITERAL_EVIDENCE_20261127.json` =
  `MAPPING_COMPLETE_R2_PENDING`, 0 FAIL, 1 PEND (runtime). Ba literal
  `0xC347D1D4/0xC3476609/0xC347E08F` duoc map that bang cau truc, khong doan:
  selector base `C347D1C0 -> C347DFD4`, alt base `C34765CC -> C34773E0`, main
  base `C347DF38 -> C347ED4C`; ca 3 cung delta RAM `+0xE14`, offset
  `+0x14/+0x3D/+0x157` va delta code `+0x218` (cmp/strb/ldrb word-identical).
- Dia chi fp L ket qua: `C347DFE8` (selector, dump=0x20), `C347741D` (alt byte,
  dump=0), `C347EEA3` (main byte, dump=0). Khop phu luc 5 cua STOP va
  `DUMP_UI_R2_ANALYSIS`. Gate van giu active; khong hardcode 0.
- Da cap nhat 3 gate trong `PINNED_SOURCES.json` tu `NO_EVIDENCE` sang `REMAP`,
  them report vao `reports`, cap nhat README plan va `COLS_SITE_MAP_FPL.md`.
- Con lai: chua build COLS/LUT4, chua R2 candidate audit/simulation, chua runtime
  proof. Phep "có" khong tu dong cho package/release.

K.24 PHAM VI "CO" CHO STAGED BUILD/GENERATE COLS+LUT4 (27/11)
- Ghi nhan lai phep `có` cua user: cho phep **build/generate staged, offline**
  cho COLS/LUT4, ghi duy nhat trong `builds\fpl302_ui_stage\out\`. Khong bao gom
  package/release, flash, the/camera, hoac ghi golden/BACK UP/extracted/repos.
- `PINNED_SOURCES.json` them truong `staged_build_generate_authorized=true`, giu
  `dry_run_only=true` va `build_authorized=false` de wrapper read-only khong bao
  gio tu bien dich. `future_gate` duoc sua thanh can phep rieng truoc
  package/release (khong con "build/generate/package/release" chung).
- `README_PLAN.md` cap nhat trang thai: wrapper van chi doc; staged offline
  build duoc phep; package/release van MUST_STOP. `stage_cols_lut4_readonly.py`
  doi ten kiem tra `check_no_candidates` thanh `check_candidate_state` de chi
  xac nhan duong dan nam trong `out/`, khong con bao "build unauthorized".
- Hash 3 file plan duoc cap nhat vao `audit_fsb4_staged_source.py`
  `EXPECTED_HASHES`. Chua compile/generate COLS/LUT4 trong buoc ghi nhan nay.

K.25 BONG CHUNG BANG CHUNG R1 CHO COLOR_UI + FILE/DIR API (27/11)
- Chi doc/phan tich them; **khong compile, khong generate, khong dong goi**, khong
  cham the/camera/golden. Khong co `COLS.BIN`/`LUT4.BIN` duoc tao.
- `analysis\COLOR_UI_LITERAL_EVIDENCE_20261127.json` =
  `MAPPING_COMPLETE_R2_PENDING`, 0 FAIL, 2 PEND. 11 literal con song cua
  `color_ui.c` deu co anh xa truc tiep: 5 interface word modelCSV
  (`C05F4861/4879/4929/4941/4959`) va 6 code site
  (`C05E0321`, `C05D8BD9/8B79/8BF9`, `C05D8359`, `C05D83A9`). Khong can
  fallback cosmetically. Runtime duong model CSV van `NO_EVIDENCE`.
- `analysis\FILE_DIR_API_LITERAL_EVIDENCE_20261127.json` =
  `PARTIAL_MAPPING_BLOCKED_R2_PENDING`, 0 FAIL, 3 PEND. 11 literal file/DIR API
  cua `lut4.c`/`library4.c`/`import.c` duoc xac nhan 16/16 normalized instruction
  voi delta code `+0x218`; extras `C358E140 -> C358EF80` cung co bang chung ham
  `C0396698 == C03968B0` (48/48 normalized). Luu y `C03660E8` co hai vai tro:
  file-write source `-> C0366300` va target cua `C0365ED0 -> C03660E8`.
- `C35A952C` van `NO_EVIDENCE`, duoc ghi ro trong `address_gates` va
  `blocked_items`. Cam map theo delta vung `+0xE40`, cam gia tri noi suy
  `C35AA36C`, cam stub 0. Day la blocker fail-closed cua wrapper.
- `PINNED_SOURCES.json` cap nhat `reports` va `address_gates`; `README_PLAN.md`
  cap nhat danh sach bang chung va gate. Hash moi cua 2 file duoc ghi vao
  `audit_fsb4_staged_source.py` `EXPECTED_HASHES`.
- Chay lai read-only gates: staged-source audit `SOURCE_PASS_R2_PENDING`, 0 FAIL;
  wrapper `PLAN_READ_ONLY_R2_PENDING`, 0 FAIL, `blocks=1` (chi `C35A952C`).
- Tong the van **MUST_STOP** cho package/release: chua R2 candidate audit/simulation
  day du, chua runtime proof, va chua phep rieng cuoi cung bang tu "co".
- Hop dong stub/layout LUT4 JPG-only duoc luu rieng tai
  `analysis\LUT4_JPG_STUB_CONTRACT_20261127.md` de dung khi (va chi khi) blocker
  `C35A952C` duoc mo bang bang chung truc tiep hoac phep rieng moi.

K.26 QUYET DINH CUA USER: GIU C35A952C BLOCKED (27/11)
- User chon phuong an **giu blocked** cho `0xC35A952C`. Ghi nhan la quyet dinh
  co hieu luc ngay: khong build/generate `COLS.BIN`/`LUT4.BIN`, khong map theo
  delta vung, khong stub 0, va khong bo clause MOV-path trong source tam.
- Muon mo lai blocker nay can (a) bang chứng fp L truc tiep hoac (b) phep rieng
  moi bang tu "co" cho viec thay doi hanh vi da duoc mo ta ro. Phep
  staged build/generate truoc do khong tu dong ap dung sau quyet dinh nay.
- `PINNED_SOURCES.json` them `c35a952c_decision=KEEP_BLOCKED_NO_BUILD` va mot
  `blocked_items` tuong ung; `README_PLAN.md` ghi ro trang thai `blocks=1`.
- Khong co file nao duoc compile/generate/package/flash; khong cham the/camera,
  khong ghi golden/AutoRun. Tong the van **MUST_STOP** cho package/release.

K.27 BANG CHUNG TINH CHO FPUI_STOCK + DONOR SHIM COLS (27/11)
- Chi doc/image/dump; **khong compile/generate/package/flash**. Khong co
  `COLS.BIN`/`LUT4.BIN`.
- `analysis\COLS_FPUI_DONOR_EVIDENCE_20261127.json` =
  `MAPPING_COMPLETE_WITH_SHIM_GAPS_R2_PENDING`, 0 FAIL, 4 PEND. `fpui_stock.c`
  (33,945 B, sha256 `2F53AC1F…A1C4`) co dung 7 literal song: `C18C0460 →
  C18D01A0`, `C37B7048 → C37B6B10`, va 5 literal giu nguyen
  (`C0000000`, `C000E91C`, `C000EABC`, `C001D740`, `C001D7F0`). Bon helper/cache
  co window 128 B byte-identical; NBU co window 64 B byte-identical; GUI object
  duoc chung minh bang RAM dump `C37B6B10 -> app C6AFF318`, khong phai image window.
- Da pin them `fpsup-ui/fpui_stock.c` vao `source_files` va 7 gate vao
  `address_gates` cua `PINNED_SOURCES.json`. Report duoc them vao `reports`.
- Correction quan trong: phu luc 1 cua STOP noi window 16 B cua FV hook
  byte-identical la **khong duoc ho tro boi raw bytes** (`40186860…` vs
  `4ff68c70…`); chi co normalized Thumb 19/19. Staged builder phai thay unique
  return word `0xC05E5BF1 -> 0xC05E1DD1` va fail neu so lan khac 1.
- Donor/CVS/float/label constants da verify byte-for-byte. Tuy nhien
  `donor_context()` hien chua patch `ui.options.IMAGE/_IMAGE/NBU_BASE/SETS/COLOR`;
  chua goi `resource_set.cache_clear()` va chua implement FV return patch. Day la
  cac shim gap bat buoc truoc moi generate sau nay.
- Font/icon `COL` duoc pin nhu host asset offline: `C:\Windows\Fonts\ARIALN.TTF`,
  175,956 B, sha256 `CAD55255…E0A`; render/encode 797 B, sha256
  `5D804672…195B9E`. Khong duoc goi day la stock OFF icon `0xC14E4F98`.
- Tong the van **MUST_STOP**. Blocker `C35A952C` van giu nguyen theo K.26.

K.28 TIM BANG CHUNG TRUC TIEP CHO C35A952C — KET QUA AM (27/11)
- User yeu cau tim bang chứng fp L trực tiếp. Chi doc/scan; **khong compile,
  generate, package, flash**, khong cham the/camera/golden.
- `analysis\C35A952C_DIRECT_EVIDENCE_SEARCH_20261127.json` =
  `NO_DIRECT_EVIDENCE`, 0 FAIL, 2 PEND. Khong co raw word `2C 95 5A C3` trong
  hai anh chinh; khong co cap MOVW/MOVT nao tao `C35A952C` hoac `C35AA36C`.
- Quet 33,888 file va 1,518 file binary: cac hit `C35A952C` chi nam trong zip,
  ban LUT test chua co remap (`C358E140` van con), git pack va cac ban copy.
  Day la bang chung source live, **khong phai** bang chứng fp L.
- Dump `D_LIBBUSY_B` chi cho gia tri 0 tai `C35A952C` va vung lan can; khong
  chung minh ngu nghia, va khong phu `C35AA36C`. Cac semantic hit
  (`logger.S`, `profilegen.S`, `lifecycle.inc.S`) chi co tren fp/historical.
- Khong pin `C35A952C`, khong thay bang `C35AA36C`, khong stub 0, khong bo
  clause. Da them report vao `PINNED_SOURCES.json`, `README_PLAN.md` va
  `blocked_items`. Tong the van **MUST_STOP**; can bang chứng bên ngoai hoac
  phep rieng moi de mo blocker.

K.29 PHE DUYET RIENG MOI — LAM DEN BAN BUILD THU NGHIEM (27/11)
- User cap phep nguyen van: `có. hãy làm tới khi ra được bản build thử nghiệm`.
  Day la phep rieng moi, thay the K.26 `KEEP_BLOCKED_NO_BUILD` **chi cho pham vi
  staged offline trial build**; khong phai phep package/release/flash/the/camera.
- Pham vi duoc phep: tao `COLS.BIN`, `LUT4.BIN` va build records trong
  `builds\fpl302_ui_stage\out\` bang builder rieng, mac dinh dry-run, chi ghi khi
  truyen `--generate`. Wrapper `stage_cols_lut4_readonly.py` giu nguyen khong co
  co moi build/execute va khong goi compiler.
- `0xC35A952C` van la `NO_DIRECT_EVIDENCE`. Phep nay cho phep **bo/neutralise
  clause `library_busy()` trong ban sao source tam** de ra build thu nghiem, va
  phai ghi ro la trial-only/runtime `NO_EVIDENCE`. Cam map theo delta vung, cam
  thay bang `0xC35AA36C`, cam stub dia chi ve 0, va cam dung hanh vi nay de
  khang dinh camera da test.
- `PINNED_SOURCES.json` cap nhat `c35a952c_decision` va `blocked_items`;
  `README_PLAN.md` cap nhat muc 6. Cac golden, `AutoRun.txt`, loader/UI da duyet
  van khong duoc ghi de. Khong cham the/camera.
- Tong the van **MUST_STOP** cho package/release cho den khi co R2 audit + simulation
  PASS, cap nhat HANDOVER va user cap mot phep rieng cuoi cung bang tu "có".

K.30 BAN BUILD THU NGHIEM OFFLINE DA RA - VAN KHONG PACKAGE/RELEASE (27/11)
- Theo phep rieng K.29 (`có. hãy làm tới khi ra được bản build thử nghiệm`),
  `build_cols_lut4_fpl.py --generate` da chay xong. Day la **staged offline trial
  build**, khong phai ban da test camera/the. Khong goi card/camera, khong ghi
  golden, `AutoRun.txt`, `LOADER.BIN`, `SUPMGR.BIN`, `LUTROW.BIN` hay `UI\*`.
- Chi co 6 file moi duoc tao trong `builds\fpl302_ui_stage\out\`:
  - `COLS.BIN`: 21,676 B, sha256
    `5829DF30851AF98F3AAB3BF0822227A3D729D79AAF75AC473D10800D8FBC2AB8`.
  - `LUT4.BIN`: 60,612 B, sha256
    `84372F613A39C5A2247E93571E47BF001229A6238FEE5A4E24E1FA1AFE7D03FF`.
  - `build_records/cols.o`: 22,124 B, sha256
    `34312086EB7C7592B45CD6B23BC487CD06FCF3E88D0CF5824D44AAD22188A122`.
  - `build_records/lut4.o`: 59,364 B, sha256
    `217EC041A403160AF9D00CA0524B124B8174A7743C717B8BC9CB5E732E59493B`.
  - `build_records/cols_build.json`: 2,824 B, sha256
    `EB741337AA2B402058E46DBEE6687E9ED5A54D2D32CDEB58A5158DD5F14ABAEE`.
  - `build_records/lut4_build.json`: 2,287 B, sha256
    `8DDFCD9B7049148BA632038131002BF8EBC344FDE5EF8018A078D6F65A8D37CA`.
- Loader/UI staged giu nguyen: `LOADER.BIN` 19,916 B
  `52EA05B8.364739615`; `UI/FPSUP.BIN` `19EA6CD0.670F`;
  `UI/SUPMGR.BIN` `D2C5F1C4.29E5`; `UI/COLOR.BIN` `078456D3.624C`. Golden 15/15
  byte-identical.
- CFlags: `--target=armv7a-none-eabi -mcpu=cortex-a9 -mthumb -mfloat-abi=soft
  -mfpu=none -mstackrealign -ffreestanding -fno-builtin -nostdlib
  -fno-jump-tables -fropi -fno-addrsig -O2 -std=c11 -Wall -Wextra -Werror
  -Wno-unused-function`, khong `-fPIC`. Rieng COLS/LUT4 them `-mno-movt`;
  loader giu nguyen. LUT4 la route JPG-only: bo `conv.c/jfit.c/dng.c`, stub
  `conv_*` danh tinh, giam `conv_off=chk_off=import_off=asset_off=0`, JFT do
  `lut_borrow()` chap blk, giu `lvb_install`, bo `dng_install`, khong
  `LUT_BISECT=2`. Thu tu apply van `lvb_jpath` → `file_read` → `lvb_jft_in` →
  `lvb_build` → `lvb_rec` → `publish` → `set_record`. Record gates
  `0xC347DFE8`, `0xC347EEA3`, `0xC347741D` van active.
- Clause `library_busy()` chua `0xC35A952C` chi bi bo trong **ban sao source
  tam** de ra trial build; danh dau
  `CLAUSE_REMOVED_TRIAL_ONLY_NO_DIRECT_EVIDENCE`. Khong map sang `0xC35AA36C`,
  khong stub 0, va khong khang dinh runtime.
- `analysis\AUDIT_FSB4_R2_COLS_LUT4_20261127.json` = **PASS**, 0 FAIL, 0 PEND,
  sha256 `EF916F395CE754EBE45B2423A363EE8CB68E097A1E4669E721356F52C817DB43`:
  header/entry/sup_id/min_svc/flags/dma/name hop le; `.text` relocations 0
  (chi con metadata `.ARM.exidx` 35/115, khong nam trong code copy); VFP/NEON 0;
  loader UI constants va 3 golden hash PASS.
- `analysis\AUDIT_FSB4_STAGED_SOURCE_20261127.json` =
  `SOURCE_PASS_R2_PENDING`, 0 FAIL, 2 PEND, sha256
  `21473B76C90367F82A9DC21C66E0ED726DA42EFBD5D3ADC6B9B0D196D640C365`.
  `analysis\R2_SIMULATION_PREP_20261127.json` = `PREP_PASS_R2_PENDING`, 0 FAIL,
  7 PEND, sha256
  `BB2EC6D070B996327BC771B295A02B62D60C29D3D90B28145C8CCD7DAF3B0413`.
  Wrapper doc `stage_cols_lut4_readonly.py` van khong build/ghi va tra
  `PLAN_READ_ONLY_R2_PENDING`, 0 FAIL, `blocks=1`. Builder dry-run tra
  `DRY_RUN_NO_WRITE`.
- Runtime proof van **NO_EVIDENCE**: chua co `FT_Y6 → FT_LUTMGR`, `FT_Go=0`,
  `LC_Go=0`, `library_busy()` camera test, model CSV, recording gate runtime hay
  UI runtime. Day **khong phai** "artifact đã test" theo nghia fp L 3.02.
- Tong the van **MUST_STOP** cho package/release. Can (1) R2 simulation day du
  7 muc dang PEND tro thanh PASS, (2) giu nguyen HANDOVER/manifest da cap nhat,
  va (3) phep rieng **moi** cua user chua tu "có" cho package/release. Khong
  tu dong plan sang flash/card/camera.


K.31 OFFLINE LOGIC SIMULATION DA CHAY - CON 3 PEND RUNTIME (27/11)
- User chon option tiep tuc simulation offline. Script moi
  `analysis\r2_simulation_offline.py` chay **khong build, khong ghi output staged,
  khong cham the/camera**, chi mo hinh logic trung thanh voi source va doi chieu
  artifact da pin. Report:
  `analysis\R2_SIMULATION_OFFLINE_20261127.json` =
  `OFFLINE_SIM_PASS_RUNTIME_PENDING`, 0 FAIL, 3 PEND, sha256
  `930B41D2759ACDEBCD9E8557E479435FF7F0E4D52FBF5D1F0C7DB1CFF846BB6B`.
- PASS: loader enum + disabled list (COLS/LUT4 id moi, disabled list trong);
  COL-Share join order-independent (mo hinh Python trung thanh
  `colshare.c:1099-1160` + `cols.c:105-124`, ca provider-first va client-first
  deu attached, `ncl=1`, `clist_result=0`, `lvb_install=1`, `dng_result=0x99`);
  JPG apply order + JFT block-backed (`lvb.c` function-span order va
  `lut4_build.json` route khop); DNG omission (`dng_install=false`, sentinel
  `0x99`, `conv/chk/import/asset_off=0`); 3 JFT offline hash/report; cross-check
  candidate audit `PASS`.
- CON PEND (khong the mo hinh offline thanh runtime proof):
  (a) SupManager sort/paging runtime, (b) recording gate runtime tai
  `0xC347DFE8/0xC347EEA3/0xC347741D` (chi co static remap),
  (c) UI runtime `FT_Y6 -> FT_LUTMGR` voi `FT_Go=0`/`LC_Go=0`.
- Report duoc them vao `reports` cua `PINNED_SOURCES.json`; manifest hash hien
  `12234EA2D3678620F877077F79099D2EFE13A211A88675A05C1B0AD02F0BF2E3`.
  Source audit da chay lai van `SOURCE_PASS_R2_PENDING`, 0 FAIL, 2 PEND, hash
  khong doi `21473B76.640C365`. Builder dry-run va wrapper read-only van PASS.
- Day **khong phai** simulation PASS day du va **khong phai** runtime proof.
  Tong the van **MUST_STOP** cho package/release cho den khi 3 PEND tren duoc
  chung minh va user cap phep rieng **moi** chua tu "có".

K.32 LOAD.LOG THAT RUNTIME - LVB STOCK WORD BUG FOUND AND FIXED (27/11)
- User allowed read access to E:\ and supplied `E:\fpSup\LOAD.LOG`. Decode
  (sloader4.c enum 0x0A L_LOADED, 0x0C L_REPAIRED, 0x0D L_SUP, 0x0E L_DONE):
  COLS.BIN loaded with 24 claims + 11 repairs; LUT4.BIN loaded with **0
  claims**; SUPMGR.BIN loaded; LUTROW.BIN is the old golden FSB1 file and its
  stub logs 0x0D; loader finished. This is real camera evidence, but it is
  NOT a pass: LUT4 entered and stayed, yet installed nothing.
- Root cause: `lvb.c:638-639` compares four BL stock words before any
  `svc->claim()`. The staged build remapped only the four fp addresses to
  fp L but left the fp BL WORDS. Target image actually holds
  S124 `C02C70C8=EB00434C`, S129 `C02C722C=EB0042F3`,
  S12D `C02C7A90=EB00353A`, S34 `C02CE008=EB001EB0` (YGW already matched).
  `lvb_install()` therefore returned 4, produced zero claims, no COLOR rows,
  no LUT -> photos looked like Color Off. Evidence:
  `LVB_SITE_MAP_FPL.md:48-59`, `R2_PREFLIGHT_20261127.md:39-42`,
  `FPL_V302.bin.main.bin` direct words. Earlier source-audit "four stock
  words" checked unrelated COLS GUI words; it is now nine words and includes
  all four LVB words.
- Fixed offline only: four word gates added to `PINNED_SOURCES.json`; builder
  asserts the fp L words in the patched temporary lvb.c; builder gained
  `--replace` gated by `trial_rebuild_note` (still confined to staged out/).
  Regenerated `out/LUT4.BIN` =
  `F753A11EAC00C1B926364C2CACEA9EA527B2FBED73B3F0EA22C5BE46C8097D46`;
  `lut4.o` = `818EC989711D4244DCABB85F38718C3605B33BCC60CBE05D059B04C990F86BA9`;
  build JSON = `0E4427DA...F0961`; COLS.BIN unchanged. Candidate FSB4 audit
  still PASS; source audit `SOURCE_PASS_R2_PENDING`, 0 FAIL, 2 PEND, report
  `5D7021E585A380E5088662C8969136A9C998E1427E10FCD12E67A7DA98184805`;
  manifest `9D2172F92075184ECDBA64055F62E684E47BF8E3D5A0D787D25E436C0EED0AE19`
  (bốn word fp cũ chỉ còn trong `word_allowlist` làm bản gốc bị remap).
  Builder dry-run, wrapper read-only và offline simulation đều chạy lại PASS.
- New package `TRIAL_PACKAGE_FPL302_20261127_FIX1\` (old package kept for
  history). With user's permission, FIX1 files were copied to the root of E:
  (actual card layout is `E:\fpSup`, NOT `E:\THE_SD\fpSup`); all eight checked
  file hashes on the card verified OK afterwards. Checker/copy/collector
  scripts were corrected for this layout.
- User must power-cycle the camera and shoot again. Expected change in the
  next `LOAD.LOG`: the `LUT4.BIN` L_LOADED line should show 11 claims, not 0,
  and COLOR rows should appear. Until that runtime evidence arrives, the
  three old PEND items stay PEND and package/release remains MUST_STOP.

K.33 AUDIT SO VỚI REPO fpsup — TÌM RA LỖI THỨ HAI (27/11)
- User chụp lại sau FIX1, ảnh vẫn như trial trước. Đọc lại `E:\fpSup\LOAD.LOG`:
  `COLS.BIN` vẫn 0x18 claim; `LUT4.BIN` giờ là **0x0B (11) claim**. Như vậy lỗi
  bốn BL stock word đã sửa xong: `lvb_install()` chạy trọn vẹn 5 site + 3 CKNEE
  descriptor + 3 CKNEE pointer, `s->lvb.ready=1`.
- Audit đối chiếu repo (`native/import.c:250-269`, `library4.c:112-129,245-284`,
  `cols.c:34-60`, `lvb.c:740-817`) tìm ra lý do ảnh vẫn stock: gói FIX1 chỉ có
  3 file JFT + 3 file .cube cũ 247 B, **thiếu 3 file .cube nguồn** mà fpSup
  yêu cầu nằm trong `\fpSup\LUT\`. `imp_scan()` đánh dấu mọi entry không tìm
  thấy file cùng tên là `ORIGIN_GONE`, đặt `active=LIB_NONE`; `library_partition()`
  đẩy các entry đó vào hidden; `lc_rows()` trả về 0 dòng; `lvb_refresh_sets()`
  thấy `row=0` nên chỉ ghi record stock. JFT đúng nhưng không có dòng nào để bật.
- Kiểm tra các phần còn lại đều khớp repo: JFT 12,856 B = 64 header + 12,580
  payload + 212 chart (đúng `JFT_BYTES`); cả 3 JFT qua `lvb_jft_in` (magic,
  version, sha CAM1, key 6/1/100/1, JFIT 7, FNV); tên JFT khớp `lvb_jpath`;
  catalogue `library_init` hợp lệ; T08/T10/T70 trên ảnh fp L có đúng một OFF
  entry Q9 / {0x24,82}. `lvb_build()` không bị chặn.
- Giải thích cho user: JFT nhỏ là đúng vì đã là bảng fit sẵn; conversion chạy
  offline bằng `test_conv_native.Camera` (20/10/40) lúc build, không chạy lại
  trên camera. `.cube` ~1 MB vẫn phải có trên thẻ để fpSup nhận diện và giữ dòng.
- FIX2 = FIX1 + 3 file .cube gốc, không đổi BIN nào. Đã copy vào `E:\fpSup\LUT\`
  và đối chiếu SHA-256 OK:
  `00_Kodak_Portra_400.cube` 1,078,305 B `3DDE4862.67319D2`;
  `01_Fujifilm_Classic_Negative.cube` 1,078,314 B `680FB11C.C08F7F44`;
  `02_CineStill_800T_Night_Glow.cube` 1,078,314 B `9A93B372.51D9D2A3`.
- Báo cáo mới: `analysis/AUDIT_FPSUP_PARITY_FIX2_20261127.json`
  verdict `ROOT_CAUSE_FOUND_DATA_FIX_APPLIED_RUNTIME_PENDING`, 0 FAIL, 3 PEND.
- User cần bật camera, vào fpSup/COLOR, **chọn một dòng LUT**, chụp 2 JPG, tắt
  camera, cắm lại thẻ và báo. Chưa có runtime PASS cho 3 mục cũ; package/release
  vẫn MUST_STOP cho đến khi có evidence và phê duyệt riêng chứa "có".


K.34 USER HOI CONVERT TREN MAY — DA AUDIT VA TIM LAI LOI MATRIX (27/11)
- User noi anh van nhu truoc va nghi buoc quan trong la convert truc tiep tren
  camera, hoi tai sao lam tren PC va cho la trai rule 1. Chi doc source/image/card;
  khong build/generate/package/flash, khong ghi golden.
- Giai thich bang evidence: `conv.c:1-25,138-156,657-671` cho thay convert tren
  camera chi la cach tao file .JFT roi enable dong; con buoc lam doi mau JPG la
  `lvb.c:740-817` (`lvb_jft_in -> lvb_build -> publish -> set_record`) va da duoc
  port nguyen ven. RULES R1/R4 yeu cau port co che va tao JFT dung thuat toan,
  khong bat bam nut Convert tren may. JFT duoc tao bang chinh `conv.c -> jfit.c`
  qua `test_conv_native.Camera` (20/10/40), khong phai fit tu che.
- Ly do khong dem `conv.c/jfit.c` len payload: `jfit.c:9-11` can VFP
  (`-mfloat-abi=softfp -mfpu=vfpv3-d16`) trong khi `RULES.md:43` cam VFP/NEON;
  `conv.c` can them task/GUI/file-write chua co bang chứng fp L, R1 cam doan.
  Muon lam convert that tren camera can phep rieng noi rule no-VFP.
- Tim ra nguyen nhan that cua lan chup sau FIX2: `E:\fpSup\LUT4.BIN` da bi
  `library_save()` viet lai. Hash tro thanh `B9216DA1...`; chi 6 byte doi:
  checksum catalogue va dong Kodak active co `matrix/user_matrix` doi tu 1 (OFF)
  thanh 0 (Standard). `lvb.c:591-592` so sanh color/gamma/amount/matrix; JFT co
  matrix=1 nen bi loai `why=4`, rott ve record stock. `library4.c:189-194,28-40`
  giai thich viec chon Standard ghi user_matrix=0.
- Da sua tren the bang script `analysis/fix_card_lut4_matrix_off_20261127.py`:
  dua matrix/user_matrix ve 1, tinh lai checksum `library_hash()`, backup tai
  `analysis/BACKUP_LUT4_BEFORE_MATRIX_FIX_20261127.bin`. Sau khi sua,
  `E:\fpSup\LUT4.BIN` khop chinh xac build FIX1
  `F753A11EAC00C1B926364C2CACEA9EA527B2FBED73B3F0EA22C5BE46C8097D46`.
- Bao cao moi: `analysis/AUDIT_MATRIX_MISMATCH_20261127.json`, verdict
  `ROOT_CAUSE_2_FOUND_AND_DATA_FIXED_RUNTIME_PENDING`, 0 FAIL, 3 PEND.
- User can bat camera, **KHONG doi Matrix (de OFF)**, chon dong Kodak/Fuji/Cine,
  chup 2 JPG, tat va cam lai thẻ. Package/release van MUST_STOP cho den khi co
  runtime evidence va phep rieng moi chua "có".


K.35 USER YEU CAU CONVERT TREN MAY — DA BUILD BAN THU NGHIEM (27/11)
- User: "kết quả vẫn giống lần trước. tôi vẫn muốn convert trên camera, hãy
  thêm tính năng này vào camera." Da xac nhan them: "có, bỏ rule cấm này đi,
  tôi chỉ có 4 rule cứng thôi". Day la phep rieng: cho VFP trong rieng
  conv.c/jfit.c; NEON van cam; khong tu dong cho package/release.
- Cap nhat `RULES.md`: rule nen "khong VFP/NEON" va R2 "0 VFP/NEON" duoc sua
  thanh "0 NEON; VFP chi cho module convert da duyet rieng".
- Tao `analysis/patch_manifest_conv_20261127.py`, them 2 source pin
  (`conv.c` 49642 B `238A4E89...`, `jfit.c` 62082 B `28EE895F...`) va 7 gate
  dia chi convert. Bang chứng fp L: task `C0016A58/C0016BC0`, sleep
  `C01F8D00`, wake `C01F8ED4`, `FS_DISK C0407E20`, `GUI_APPSTATE C055D470`
  deu co prologue unique trong anh; `GUI_FUNCTION C054DD38 -> C020FDE0`
  (LOADER_V4_FPL_REMAP_CHECKLIST.md:47); `MS_CLOCK C002B920 -> C0029560`;
  file/DIR API dung lai +0x218 pins, `C03660E8 -> C0366300` cho file-write.
  Kernel fp L co VFP save tai `C0000D24/C0000E78` (`vstmia/vpush d0-d15`
  + `vmrs fpscr`), dung nhu jfit.c:9-11.
- Tao builder moi `builds/fpl302_ui_stage/cols-lut4-stage/
  build_cols_lut4_conv_fpl.py`, ghi rieng vao
  `builds\fpl302_ui_stage\out_conv\`. Dry-run va `--generate` deu PASS.
  Lua chon VFP: `-mfloat-abi=softfp -mfpu=vfpv3-d16 -fno-math-errno` them sau
  cac flag cu; van `-mno-movt`, khong `-fPIC`, khong NEON.
- Output: `COLS.BIN` khong doi `5829DF30...`; `LUT4.BIN` 116,488 B
  `F87B7861AFBA7A363667378D451C42F3E59F5FA3B62536AB3C4103651C750999`;
  `lut4.o` `3501C1B5...`; `lut4_build.json` `A3C44C30...`.
  cfg: state 116544, io 120640, icons/lvb 128832, checker 105348 (2880 B),
  conv 129856 (0x400), catalogue 108228, block 130880.
- Audit: `analysis/AUDIT_ON_CAMERA_CONV_TRIAL_20261127.json`
  `OFFLINE_TRIAL_AUDIT_PASS_RUNTIME_PENDING`, 0 FAIL, 4 PEND. ELF .text
  relocation 0 (chi .ARM.exidx), khong `__aeabi`, VFP 3160 lenh, NEON 0.
  Catalogue 3 dong, active 0, checksum `75680BF0` hop le.
- Goi `TRIAL_PACKAGE_FPL302_20261127_CONV\` (23 file) da tao; chỉ thay
  `LUT4.BIN`. Da copy file nay vao `E:\fpSup\LUT4.BIN`, hash OK; backup tai
  `analysis/BACKUP_LUT4_BEFORE_ONCAMERA_CONV_20261127.bin`.
- User can bat camera, vao LUT Manager, dat ColorChecker, bam Convert, doi
  xong, enable/chon dong, chup 2 JPG, tat/cam lai va bao. Runtime PEND:
  Convert that tren may, JFT moi duoc chap nhan va doi mau, 3 gate record,
  va UI `FT_Y6 -> FT_LUTMGR`. Package/release van MUST_STOP.


K.36 DOC fpSup CHINH — KHONG CO NUT CONVERT RIENG, DA DON JFT CU (27/11)
- User: "trong menu lut chỉ có on/off, khi chọn on thì không hiện ra phần
  convert. hãy tham khảo lại: https://ijigen.github.io/fpSup/guide/lut.html".
  Da doc guide that. Guide muc 4.4-4.5: **khong co nut Convert rieng**; chon
  dong, set Color space/Gamma/Color matrix trong AEL -> Further Options, roi
  OK -> On. Lan dau bat On se **tu dong convert** va hien ColorChecker / % match.
- Ly do khong hien convert: `color_ui.c:392-393` chi goi `conv_start()` khi
  `!conv_ok()`; `conv_ok()`/conv_score() (`conv.c:139-156`) thay JFT hop le co san
  thi bao da convert. 3 JFT offline van nam trong `E:\fpSup\LUTDATA\` nen fpSup
  nghi la da convert va chi enable dong, khong chay worker.
- Da dọn (copy backup roi xoa tren the) 3 JFT cu:
  `21741000bf829425.JFT`, `2a7410008f8fc148.JFT`, `2a7410004ca4a3ce.JFT`,
  moi 12,856 B. Backup tai
  `analysis/JFT_BACKUP_BEFORE_ONCAMERA_CONV_20261127\`. `E:\fpSup\LUTDATA\`
  hien khong con JFT; lan bat On se ep conversion that tren may.
- Guide yeu cau Color space/Gamma khop cach decode DNG luc lam cube. 3 cube hien
  co la display-referred 2.2, khong co dong author FPSUP_INPUT_*; giu
  Rec.709 / Gamma 2.4 / Color matrix OFF nhu da thiet lap.
- Cap nhat `TRIAL_PACKAGE_FPL302_20261127_CONV\README_COPY.txt` bo nut Convert,
  huong dan dung AEL -> Further Options va OK -> On. Runtime van PEND; package/
  release van MUST_STOP.


K.37 CONVERT FAILED + TREO MAY — DA BO GUI APPSTATE VA THEM DIAG (27/11)
- User: "khi tôi chọn on, máy hiện convert failed và treo máy". Da doc lai guide
  va xac nhan truoc do khong co nut Convert rieng; da dọn JFT cu o K.36.
- Nghi ngay: `conv_busy()` (conv.c:188) va cuoi `conv_compute()` (conv.c:503) goi
  `GUI_APPSTATE(GUI_FUNCTION(), CONV_BEGIN/CONV_EVENT)`. `GUI_FUNCTION` fp
  `0xC054DD38` duoc map sang `0xC020FDE0` theo checklist nhung day la
  FPUI_SCREENS, khong co bang chứng no la GUI function object dung cho
  appStateEvent; goi sai co the treo. Day la trial-only, khong khang dinh.
- Da patch builder `build_cols_lut4_conv_fpl.py` (bo trong file nguon tam):
  (1) bo 2 lenh GUI_APPSTATE, de lan phim tiep theo / mo lai manager goi
      `conv_finish()` nhu fpSup van lam;
  (2) them `conv_diag(s,code)` viet 4 byte vao `\fpSup\LUT\CD.TXT` bang file API
      fp L da pin:
      `A0000000` = vao nhanh On/convert;
      `B0000000|rc` = `conv_start()` tra rc (CVE_STATE 1, TASK 2, FIT 3,
      RANGE 4, YCMAT 5, WRITE 6, ENABLE 7, MEMORY 8, HUE 9);
      `D0000000|rc` = worker ket thuc;
      `C0000000|rc` = `conv_finish()` ket thuc.
  Patcher ban dau dung static const path lam phat sinh .text relocation; da sua
  thanh ghi byte truc tiep vao io area, rebuild PASS.
- Output moi: `LUT4.BIN` 116,864 B
  `3438D7B17C79DE55BBDFA2B1D87D1FA5E8046591FB1DC62253056D8FE694894E`;
  `lut4.o` `5A0AFC92...`; `lut4_build.json` `22FFC1D4...`. Da copy vao
  `E:\fpSup\LUT4.BIN`, hash OK; backup
  `analysis/BACKUP_LUT4_BEFORE_CONV_DIAG_20261127.bin`.
- User phai tat may han toan (thay pin/ngat nguon), cam lai the, bat lai, vao
  LUT manager, chon dong, OK -> On. Sau do cam the vao PC va bao gia tri
  `E:\fpSup\LUT\CD.TXT` (4 byte hex). Neu khong co file, hung truoc conv_start.
- Runtime van PEND; package/release van MUST_STOP.


K.38 CONVERT TREN MAY TREO LAN 2 — DA STOP VA ROLLBACK VE OFFLINE JFT (27/11)
- User: "máy vẫn treo, lần này thậm chí còn không hiện convert failed". Da doc
  lai the (chi doc) truoc khi thay doi:
  `E:\fpSup\LUT4.BIN` = `3438D7B1...` (ban diag K.37), khong co
  `E:\fpSup\LUT\CD.TXT`, `E:\fpSup\LUTDATA\` khong co JFT, LOAD.LOG van ghi
  `LUT4.BIN 0000000B` va `COLS.BIN 00000018` => loader/install van on.
- Khong hien "convert failed" khong phai la tot: o K.37 em da bo 2 lenh
  GUI_APPSTATE de tranh treo, nen cung bo luon thong bao ket thuc cua worker.
  Im lang khong chung minh convert chay xong.
- Tim ra loi that cua viec thieu `CD.TXT`: `conv_diag()` duoc chen vao source
  SAU khi `remap_source()` chay. Cac literal file ben trong no van la dia chi fp
  (`C0365E90/C0365FB0/C03660E8/C0366020/C0365ED0`) thay vi fp L
  (`C03660A8/C03661C8/C0366300/C0366238/C03660E8`). Day la loi thu tu builder
  va vi pham R1; khong duoc su dung ket qua `khong co CD.TXT` de khang dinh
  gi ve luong convert.
- Ngoai ra, cac entry point `TK_CRE_TSK/TK_STA_TSK/TK_SLP_TSK/TK_WUP_TSK/
  FS_DISK/GUI_FUNCTION/GUI_APPSTATE` moi chi co bang chứng prologue tong quat
  hoac map suy dien, chua co chain R1 day du tren fp L. R1 cam tiep tuc thu
  doan. Quyet dinh: DUNG cac build convert tren may; khong build them.
- Da rollback the ve trang thaioffline-JFT FIX1/FIX2 bang
  `analysis/rollback_oncamera_conv_to_safe_fix2_20261127.py`:
  * backup ban treo: `analysis/BACKUP_LUT4_ONCAMERA_HANG_20261127.bin`
    (`3438D7B1...`);
  * `E:\fpSup\LUT4.BIN` tro lai `F753A11E...`;
  * 3 JFT duoc phuc hoi, hash khop chinh xac cac pin cu;
  * khong ghi golden, khong flash firmware.
- Bao cao moi: `analysis/AUDIT_ONCAMERA_CONV_HANG_ROLLBACK_20261127.json`
  verdict `ON_CAMERA_CONV_RUNTIME_FAILED_CARD_ROLLED_BACK_TO_SAFE_OFFLINE_JFT`,
  2 FAIL (R1/entry-point, builder-order diag), 3 PEND runtime.
- Goi `TRIAL_PACKAGE_FPL302_20261127_CONV\` danh dau `KHONG SU DUNG` trong
  README. Package/release van MUST_STOP.
- User can tat may han, bat lai, giu Color matrix = OFF, chon dong trong COLOR,
  chup 2 JPG, cam the lai. Lan nay test duong APPLY (offline JFT), khong phai
  convert tren may. Neu van khong doi mau, em se tiep tuc audit duong
  `lvb_jft_in -> lvb_build -> lvb_rec -> publish -> set_record`, khong quay lai
  convert tren may khi chua co R1 evidence.


K.39 USER BO RULES NEN — CHI GIU 4 RULE CUNG; ANH TEST ROLLBACK VAN KHONG DOI MAU (27/11)
- User: "đã làm xong, ảnh vẫn không đổi màu. loại bỏ tất cả cac rule nền, chỉ
  follow 4 rule cứng của tôi. tiếp tục convert cube trong camera theo chính xác
  cơ chế của fpsup".
- Da viet lai `RULES.md` chi con R1/R2/R3/R4. Xoa toan bo phan "Rule nền" va
  cac dieu kien bo sung (firmware duy nhat, khong cham camera, golden byte-identical,
  no-VFP/NEON, JPG-only, build khong luu Temp, cam convert khi chua co phep rieng).
  Khong con rule nao khac ngoai 4 rule.
- Da doc lai the sau test rollback cua user:
  * `E:\fpSup\LUT4.BIN` = `F753A11E...` (ban safe offline-JFT, khong doi);
  * LOAD.LOG van `COLS 00000018`, `LUT4 0000000B`, `LUTROW STUB`;
  * LROW.TXT: `N=3`, `A=1`, `M=02780000`;
  * catalogue count=3, active=0, flags=0xF, color=6, gamma=1, amount=100,
    matrix/user_matrix=1, checksum `75680BF0` (khong con drift);
  * 3 JFT co hash pin, tong 12,856 B moi file;
  * anh chup `SDIM1568.JPG` (72.46,73.54,72.95) va `SDIM1569.JPG`
    (83.29,82.54,79.94) — van gan cac anh stock truoc do, khong co dau hieu ap mau.
- Ket luan: loader/install/onboarding dong, nhung duong APPLY van khong hien ra.
  Khong duoc tiep tuc doan dia chi. Da mo 2 task doc/phan tich song song:
  (a) bang chứng R1 cho moi literal cua conv.c/jfit.c tren fp L, phan biet bang
  chung that vs prologue suy dien; (b) root-cause duong apply lvb_jft_in ->
  lvb_build -> publish -> set_record va cac gate record.
- Chua build/generate/package/flash them. Chua dua build moi cho user. Chua co
  ket R1 day du nen chua the lam convert tren may "chinh xac fpsup" duoc.


K.40 BANG CHUNG R1 CHO conv.c — GUI_FUNCTION CHUA CO ROLE PROOF (27/11)
- Da nhan ket qua task dieu tra (doc/phan tich tinh, khong doi file). Bao cao
  moi: `analysis/AUDIT_CONV_ABI_R1_EVIDENCE_20261127.json`.
- Xac nhan R1-DIRECT/R1-PIN: TK_CRE `0xC0016A58`, TK_STA `0xC0016BC0`,
  TK_SLP `0xC01F5580` (khong phai SAME), TK_WUP `0xC01F5754` (khong phai SAME),
  FS_DISK `0xC0408038` (khong phai SAME), DIR_CTOR `0xC0366B30`,
  DIR_MAKE `0xC0366BD8` (khong phai `0xC0366C10`), DIR_DTOR `0xC0366B58`,
  GUI_APPSTATE `0xC0559588` (khong phai SAME), MS_CLOCK `0xC0029560`.
- 5 literal ghi file: `0xC0365E90→0xC03660A8`, `0xC0365FB0→0xC03661C8`,
  `0xC03660E8→0xC0366300` (write), `0xC0366020→0xC0366238`,
  `0xC0365ED0→0xC03660E8` (dtor; khong nhan nhan vai tro write).
- GUI_FUNCTION `0xC054DD38`: `0xC020FDE0` bi loai (la FPUI_SCREENS);
  `0xC054A1E0` chi la ung vien tinh, build object `0xC3785C88`, khong giong
  object `0xC3786188` ma fp stub tra cho GUI_APPSTATE. Khong co bang chung no
  tra UicGuiFunction object => ROLE-UNPROVEN / BLOCKED.
- Dia chi trong `test_conv_native.py` la hook Unicorn cua fp, khong phai dia chi
  fp L; khong duoc copy sang fp L.
- Loi builder diag da xac nhan: helper duoc chen sau `remap_source()` nen giu
  dia chi fp; `CD.TXT` khong the xuat hien. Must inject before remap hoac dung
  thang 5 gia tri fp L o tren theo dung thu tu.
- Khong build/generate/package/flash/cap nhat the. Khong yeu cau user test lai.
  Da mo tiep task tim role proof cho GUI_FUNCTION trong anh fp L (offline-only);
  van cho ket qua task root-cause duong APPLY.
- Luong regenerate JFT ten ngan van chay background; chua copy len the.


K.41 LROW.TXT CO THE STALE — KHONG DUNG LAM BANG CHUNG APPLY (27/11)
- User hoi: da tim ra ly do anh van khong doi mau chua. Chua co ket cuoi; task
  root-cause duong APPLY van chay.
- Kiem tra `build_cols_lut4_fpl.py` va `PINNED_SOURCES.json`: ban LUT4 safe hien
  tai KHONG chua worker viet `LROW.TXT`; loader-v4 chi viet `LOAD.LOG`.
- `LROW.TXT` tren the (`N=3`, `V=0`, `A=1`, `S=0`, `R=1`, `I=0x103`...) co nguon
  tu worker cu `builds/FPL302_TRIAL43_LUT_MANH/src/lutrow_fpl/native/
  flip_fpl_t41.c:186-196`, khong duoc build hien tai refresh. Khong duoc dung
  cac truong V/A/S/R/I/N lam bang chung runtime cho build hien tai.
- Bang chung con lai van la: `LOAD.LOG` `COLS 0x18` / `LUT4 0x0B`, 3 JFT pin
  dung hash, catalogue `matrix/user_matrix=1`. Loi van nam trong duong
  `lvb_jft_in -> lvb_build -> publish -> set_record`; chua doan dia chi moi.


K.42 GUI_FUNCTION R1 PROOF + NOI BANG CHUNG CONV TRIAL (27/11)
- Task tim GUI_FUNCTION ban dau hoan tat: **PROVED**.
- Bp lai gui: fp L getter `0xC054A1E0`; no van may `GUI_FUNCTION`.
- He tao object: getter load vtable `0xC0D17734 -> 0xC0D1D810`, luu object `0xC3785C88`.
- Vtable slot 3: `0xC0D1D81C -> 0xC0559588` = `GUI_APPSTATE`.
- Call site: fp L `0xC0459FE8` chay `GUI_APPSTATE(GUI_FUNCTION(), string)` qua
  `bl 0xC054A1E0`, vtable slot 3, chuoi app-state (vd `ProcessingComplete`).
- Ket qua nay **khong phai cau hoi GUI FUNCTION nua** ma user moi hoi. Trial treo
  cu phai do lay do tu cac loi khac: (a) helper `conv_diag` chen sau `remap_source()`;
  (b) trial xoa GUI posts o muc trial nen khong dat la "unproved".
- `build_cols_lut4_fpl.py` van giu comment/muot TRIAL cho GUI posts; truoc build moi
  convert tren may phai cap nhat cho dung `GUI_FUNCTION=0xC054A1E0` + `GUI_APPSTATE=0xC0559588`
  va inject diag truoc khi remap (hoac dung literal fp L da remap).
- Van cho task apply-path root cause; R2 audit+simulation truoc release. Khong tao ban moi.


K.43 APPLY-CHAIN DIAGNOSIS FROM fpSup REPO (27/11)
- Task nay xong phan 2: tim doan sai o `lvb_jft_in -> lvb_build -> lvb_rec -> publish -> set_record`.
- Bottom line: sau FIX1/FIX2, JPG van ngung mau **khong phai** loi loader/BL/missing cube/matrix.
- Cai moi da OK: BL stock-word gates, missing source cube, matrix drift, static JFT keys/FNV.
- Đang ước tính bước APPLY delivery; chưa có runtime status.
- No card evidence file for JFT/why/build/set_record/shown/installed; only LOAD.LOG and stale LROW.TXT.
- Proposed next diagnostic: write `\fpSup\LUT\APPLY.TXT` with fixed tags G/R/P/F/W/B/K/S/H/I/L/C; design only, no files changed.
- Do not guess write/open addresses, recording gates, or matrix; matrix must stay 1 (OFF).


K.44 SHORTNAME JFT GENERATION COMPLETED (27/11)
- Background job: `python -B analysis/generate_jft_fpSup_native_shortnames.py --tag shortnames`.
- Result: done -> `analysis/jft_fpSup_native/shortnames`.
- New short-name JFT identities:
  * `00_KODAK.cube` -> `217410008342e4f0.JFT`, 12,856 B, match 99%.
  * `01_FUJI.cube` -> `2a74100092ac3487.JFT`, 12,856 B, match 96%.
  * `02_CINE.cube` -> `2a7410003c2c4ae0.JFT`, 12,856 B, match 98%.
- These JFTs were generated by fpSup native `conv.c -> jfit.c`; not copied to the card yet.
- Next catalogue/build for short names must use the new names + new identities together.


K.45 OFFLINE TEST ATTEMPT FOR APPLY PATH (27/11)
- Attempted: `cd fpSup/lut && python -B -m unittest test_lvb_native.JftNativeTests -v`.
- Result: blocked by environment before reaching fpSup logic: `ModuleNotFoundError: No module named 'fcntl'` via `build_sup -> build_v4 -> cave`.
- Platform: Windows/local host; not an fpSup source defect.
- Conclusion: cannot run that native test in current host setup; no source behavior conclusion.
- Next: continue via source-level design and R2 simulation prerequisites; no camera action.


K.46 FP SUP EXACT SOURCE PREP RESTORE IN CONV BUILDER (28/11)
- User hoi: "neu nhu chúng ta di chinh xac nhu fpsup thi khong the co chuyen mau
  anh khong thay doi. Vậy chúng ta đã lam khac o dau? hãy sua lai cho giua fpsup". -> restored
  fpSup source semantics in build_cols_lut4_conv_fpl.py.
- Changes made (all in builds/fpl302_ui_stage/cols-lut4-stage/build_cols_lut4_conv_fpl.py):
  * library4.c: keep library_busy() clause as fpSup shipped (MOV-active 0xC35A952C kept);
    removed trial LIB_BUSY_REPLACEMENT + clause-removal.
  * cols.c: keep lc_attached() DNG/LVB clause as fpSup shipped (LUT_BISECT 2/3 + dng_install +
    lvb_install + lvb_refresh); removed trial LUT4_REPLACEMENT (dng_result=0x99 skip).
  * lut4.c: keep `#include "dng.c"` and `#include "conv.c"` as shipped; removed DNG_VENEER stub.
  * conv.c: keep fpSup GUI posts verbatim (CONV_BEGIN via `if (on)`, CONV_EVENT via `if (s->ui)`);
    removed trial conv_diag injection + GUI no-op.
  * color_ui.c: restored stock On/Off logic (no diag helper, no conv_start conv_diag wrap).
  * checks: required = fpSup source literals (dng/conv includes, dng_install/lvb_install clause,
    lvb_refresh, conv.magic, GUI posts, conv_start/finish); forbidden = trial leftovers only.
  * remap_source: NO_EVIDENCE literals now pass through verbatim (fpSup-exact keep-as-shipped).
  * lut4_facts: dng_install=True, c35a952c='KEPT_AS_SHIPPED_NO_DIRECT_EVIDENCE'.
- Validation: python -m py_compile OK; builder DRY-RUN -> all pins PASS, verdict=DRY_RUN_NO_WRITE;
  prepare_lut4_sources() runs clean; patched-vs-original diff shows ONLY approved fp L address
  remaps (LVB_ROOT/CURVES/KEY..., file API 0xC036xxx, GUI_FUNCTION 0xC020FDE0, colshare COLS_ROOT,
  color_ui M_* / M_GUI_OBJECT...) and no trial edit.
- Note: `dng_stub` is fpSup's OWN DNG veneer (dng.c + lvb.c) and is correctly allowed.
- Note: GUI_FUNCTION remap in conv.c shows 0xC020FDE0u for fp L; audit record GUI_FUNCTION R1 PROOF
  remains source-level (getter 0xC054A1E0, object 0xC3785C88, vtable 0xC0D1D81C -> GUI_APPSTATE
  0xC0559588, call site 0xC0459FE8).
- Next: complete R2 audit + offline simulation for the fpSup-exact conversion build; no camera
  flash/build/test until R2 conditions met and user approves.


K.47 R2 OFFLINE SIMULATION FOR FP SUP EXACT CONVERSION SOURCE STATE (28/11)
- User keo noi: "tiến hành bước R2".
- Action: ran analysis/r2_simulation_offline_fp_sup_exact.py (new, 2026-11-28) against the
  fpSup-exact conversion source state restored in K.46; wrote report
  analysis/R2_SIMULATION_OFFLINE_FP_SUP_EXACT_20261128.json.
- Result: all source-level rows PASS (source exactness, no trial diagnostics, join order,
  apply order + conv_write JFT path, offline JFT check, pinned structural audit);
  verdict=OFFLINE_SIM_PASS failures=0 pending=0 within this focused scope.  Real camera
  execution / recording-gate runtime / UI runtime remain outside this focused run.
- Note: previous R2_SIMULATION_OFFLINE_20261127.json (JPG-route trial scope) re-run -> PASS
  source model, verdict=OFFLINE_SIM_PASS_RUNTIME_PENDING failures=0 pending=3 (runtime only).
- No camera flash/build/test performed.  Release still MUST_STOP until R2 sign-off + user
  approval.


K.48 R1 ABI GATE FIX BEFORE ANY ON-CAMERA STEP (28/11)
- User: "chạy build và tiến tới thử trên camera" then "tiếp tục".  Offline --generate was run
  first (first A7010CC5... build), but BEFORE any card/camera write a source audit found a
  known defect: the conv.c address gates in PINNED_SOURCES.json still used the superseded
  checklist/prologue values, so the new build still had the same wrong ABI that caused both
  camera hangs.  K.42 had already required GUI_FUNCTION=0xC054A1E0 and GUI_APPSTATE=0xC0559588
  for any new camera conversion build; K.46 did not apply it.
- Fixed six conv.c gates from AUDIT_CONV_ABI_R1_EVIDENCE_20261127.json (R1-DIRECT /
  R1-PROVEN_STATIC), backup at analysis/BACKUP_PINNED_SOURCES_BEFORE_R1_ABI_FIX_20261128.json:
  TK_SLP C01F8D00 -> C01F5580; TK_WUP C01F8ED4 -> C01F5754; FS_DISK C0407E20 -> C0408038;
  GUI_FUNCTION C054DD38 -> C054A1E0 (C020FDE0 rejected); GUI_APPSTATE C055D470 -> C0559588;
  FS_DIR_MAKE C03669C0 -> C0366BD8 (C0366C10 belongs to fp C03669F8).
- Added a conv.c R1 ABI remap check to analysis/r2_simulation_offline_fp_sup_exact.py so a
  source-faithful run can no longer pass with stale ABI values.  Re-ran: 7/7 PASS,
  verdict=OFFLINE_SIM_PASS failures=0 pending=0 (focused offline scope only).
- Deleted out_conv write-once outputs and rebuilt with --generate: LUT4.BIN 119112 B
  FE7B61C3A352488AE17C8619D53E251DC71D3595586BDDE726EE6A0417BDDF70 (previous A7010CC5...
  is obsolete); COLS.BIN unchanged 5829DF30...D8FBC2AB8.  verdict=OFFLINE_STAGED_TRIAL_GENERATED,
  runtime_proof=NO_EVIDENCE, package_release=MUST_STOP.
- NO card write, no package delivery, no flash, no camera test performed.  The apply-path
  root cause (lvb_jft_in -> lvb_build -> lvb_rec -> publish -> set_record) is still pending;
  do not present this as a camera-ready release.  Next requires user review of the R1 fix and
  a fresh explicit approval, with the user operating the camera and rollback ready.


K.49 USER CHOOSES OPTION 2 — CARD PREPARED FOR USER-CONTROLLED CONVERSION TRIAL (28/11)
- User: "cứ thử 2 trước đã" = try the camera trial now with the R1-ABI-corrected build,
  accepting that the apply-path root cause is still open.
- Verified card was at safe FIX2 state (LUT4 F753A11E..., three pinned JFTs) before any write.
- Prepared analysis/prepare_oncamera_conv_r1abi_20261128.py + report
  analysis/PREP_ONCAMERA_CONV_R1ABI_20261128.json:
  * full safe-state backup: analysis/BACKUP_CARD_BEFORE_CONV_R1ABI_20261128/;
  * fresh package TRIAL_PACKAGE_FPL302_20261128_CONV_R1ABI/ from FIX2 with new
    LUT4.BIN FE7B61C3...; README + SHA256SUMS regenerated;
  * E:\fpSup\LUT4.BIN now FE7B61C3... (verified);
  * the three old .JFTs removed from the card AFTER backup, so fpSup cannot report
    "already converted" and must actually run conv_start() on first On.
- Rollback ready: analysis/rollback_conv_r1abi_to_safe_20261128.py restores LUT4 + three
  JFTs and preserves any generated JFTs in analysis/GENERATED_JFT_FROM_R1ABI_TRIAL_20261128/.
- NO firmware flash, NO golden write, NO camera action by the assistant.  Awaiting the
  user's camera result (message shown, ColorChecker appearance, hang or success), then
  card reinsertion for read-only evidence capture.  Still NOT a release.


K.50 FIRST RUNTIME RESULT: NO HANG, "CONVERT FAILED" — DIAGNOSTIC BUILD PREPARED (28/11)
- User result: camera did NOT hang; On showed "convert failed".  Card read-only check:
  LUT4 FE7B61C3... still installed, LOAD.LOG normal (COLS 0x18 / LUT4 0x0B), LUTDATA empty
  (no JFT produced).  This confirms the corrected GUI_FUNCTION/GUI_APPSTATE no longer hangs.
- User confirmed: no ColorChecker and no % shown, and all three LUT rows behave the same.
  In fpSup conv.c, conv_chart_open()/conv_busy() run only AFTER conv_start() returns OK, so
  the failure is inside conv_start() (CVE_STATE / CVE_TASK / CVE_FIT / CVE_MEMORY) before the
  chart opens; it is NOT the JFT file-write stage.
- Built a DIAGNOSTIC-ONLY variant via analysis/build_conv_evidence_20261128.py: wraps the
  fpSup-exact builder unchanged; adds one evidence file write at the color_ui On path using
  only already-pinned fp L file API literals (C03660A8/C03661C8/C0366300/C0366238/C03660E8),
  injected AFTER remap_source so no unpinned literal enters remap.  Path is written byte by
  byte into the uncached io scratch to avoid .text relocation.  Codes:
  A0000000 = On entered, B0000000|rc = conv_start return code, file \\fpSup\\LUT\\CD.TXT.
- Audit analysis/AUDIT_CONV_EVIDENCE_BUILD_20261128.json: 6/6 PASS (pinned literals only,
  conv decision preserved, hash 4BD7A1C6..., no NEON, VFP confined, R2 still PASS).
- Card swapped to diagnostic build 4BD7A1C6... after backup at
  analysis/BACKUP_CARD_BEFORE_CONV_EVIDENCE_20261128/; previous FE7B61C3... is preserved.
  JFTs remain absent so conversion is still forced.  Awaiting one more user On press and
  read-only capture of CD.TXT.  Still NOT a release; rollback script from K.49 remains valid.



K.52 DIAGNOSTIC UPGRADE: NARROW THE CONV_START FAILURE STAGE (28/11)
- User asked: audit source diff vs fpSup; audit SOURCE_DIFF_AUDIT_CONV_20261128.json -> SOURCE_DIFF_AUDIT_PASS; only pinned fp L remaps + trial evidence diag differ from fpSup.
- From CD.TXT of build 4BD7A1C6: final code 0xB0000003 -> conv_start returned CVE_FIT=3 -> failure is in the conv_inputs rc != OK branch (not state/task/write).
- Upgraded diagnostic (build 2 = out_conv_evidence, LUT4.ECD9866E...): added conv_diag2() writing to /fpSup/LUT/STG.TXT, stage writes in conv_inputs after library_load_index (stage=load, code=rc) and after lvb_fit (stage=fit, code=0x100|rc). CD.TXT still holds conv_start result (0xB0000000|cr).
- Audit AUDIT_CONV_EVIDENCE_BUILD_20261128.json re-run: AUDIT_PASS_TRIAL_EVIDENCE_BUILD 6/6 PASS.
- Card swapped back to the upgraded diag build (ECD9866E...); backup kept at analysis/BACKUP_CARD_BEFORE_CONV_EVIDENCE_20261128/ (holds FE7B61C3... safe state).

- Next camera step: one more On press, then power off, reinsert card, report; I read STG.TXT + CD.TXT.



K.53 DIAGNOSTIC UPGRADE 2: BRANCH-LEVEL LIBRARY LOAD DIAGNOSTIC (28/11)
- Audit re-run after rebuilding diagnostic LUT4 993486A9...: AUDIT_CONV_EVIDENCE_BUILD_20261128.json
  -> AUDIT_PASS_TRIAL_EVIDENCE_BUILD (6/6 PASS, hash 993486A9..., R2 still PASS).
- Card swapped to diag build 993486A9... (backup kept at analysis/BACKUP_CARD_BEFORE_CONV_EVIDENCE_20261128/).
- New diagnostic writes branch codes in library_load_index via lib4_diag():
  B0001000=no lib/count, B0002000=entry GONE, B0003000=flags not LIB_ALL, B0004000=borrow fail,
  B0005000|rc=imp_asset/load rc fail.
- Previous run (build ECD9866E...): STG=0xB0000003 -> library_load_index returned rc=3 (stage=load).

- Next camera step: one more On press, then power off, reinsert card, report; I read STG.TXT + CD.TXT.



K.54 ROOT CAUSE: BUILDER LUT4 IMPORT SECTION OFF=0 (28/11, FINAL)
- User decision: stop further instrumentation; go to fix step (accepted).
- Root cause found via source audit of fpSup build_sup.py vs staged builder:
  * fpSup build_sup.py: with collection -> sets catalogue_off, then
    import_off = SL4_HEADER_LEN+len(body) AFTER extending the import section;
    cfg field 11 (import_off) written from that value; imp_sec() returns NULL if
    cfg->import_off==0 -> library_load_index NO_FILE.
  * Staged builder (builds/fpl302_ui_stage/cols-lut4-stage/build_cols_lut4_conv_fpl.py):
    make()/pack_cfg() had import_off hard-wired to 0 -> EVERY staged LUT4.BIN built
    via this path had cfg->import_off==0 -> imp_sec() NULL -> library_load_index
    NO_FILE -> conv CVE_FIT=3 -> "Convert failed" (exactly the latest camera symptom).
- Fix applied (mirror of fpSup logic, still fpSup-exact layout): pack_cfg()/make() now
  take import_off param; computed import_off=(chk_off+72*12+7)&~7 after checker extend;
  want_cfg verified against packed cfg (drift check intact).
- Post-fix rebuild: verdict=OFFLINE_STAGED_TRIAL_GENERATED; LUT4.BIN hash now
  821BD4A92E94DF8036DA9D9CF23059A3A4606796D4B4249636BEAB1642AD3ADC (119112 B,
  library_offset=110852, import_offset=108840 -> valid).
- Card E:/fpSup/LUT4.BIN now holds the FIXED build (backup of the failing trial state:
  analysis/BACKUP_LUT4_ONCARD_BEFORE_CONV_IMPORT_FIX_20261128.bin = 993486A9..., 120116 B).
- R1 audit re-ran: source diff of patched sources vs fpSup still SOURCE_DIFF_AUDIT_PASS
  (only pinned fp L remaps + builder import_off fix; no trial/fp-literal bytes).
- R2 offline sim still PASS (no source-semantics change).
- Release state unchanged: package_release=MUST_STOP, runtime_proof=NO_EVIDENCE.

NEXT STEP (camera, user-operated):
- On -> convert should now find the import section and pass library_load_index;
  if NO_FILE persists, next suspect is the .cube filename/entry name vs library entry.
- Then: power off FULLY -> reinsert card -> report; I read E:/fpSup/LUT/CD.TXT and
  E:/fpSup/LUT/STG.TXT.  Rollback: analysis/rollback_conv_r1abi_to_safe_20261128.py.

K.55 STILL FAILED: STALENESS FOUND + REAL ROOT CAUSE — IMPORT SECTION NEVER WRITTEN (28/11)
- User: "still fail".  Read CD.TXT=0xB0000003, STG.TXT=0xFFFFFFF6, but file mtimes 22:40 vs
  LUT4.BIN 23:02 -> LOGS WERE STALE (old diagnostic build); no fresh evidence from the fix.
- User asked "fail vi ten LUT qua dai?" -> checked: name[64], longest 33 chars, library_path[96],
  folder '\fpSup\LUT' (10) + '\' + name -> fits.  NOT the cause.  Library entries match the three
  big .cube files on the card exactly (name + source_len), flags=0x0F, origin=1.
- Deeper root cause: staged builder NEVER emitted import_ui.section() (fpSup build_sup.py does it
  after catalogue whenever collection is not None).  My K.54 cfg-only fix pointed import_off at
  108840 = inside checker_q20.bin (2880 B, not 72*12=864) — no IMP_MAGIC there, so imp_sec() still
  returned 0 -> NO_FILE persists.
- Fix: builder now imports pinned import_ui.py (SOURCE_ROOT/fpSup/lut), aligns after catalogue,
  computes import_off=HEADER_LEN+len(body), appends IU.section(import_off); font path remapped from
  macOS '/System/Library/.../Arial Narrow.ttf' to C:\Windows\Fonts\ARIALN.TTF (glyph atlas/COLOR
  icons only; no conversion/apply change), under donor windows_fcntl_shim (host fcntl limitation).
- Verified fixed staged LUT4 29559DF4... (650992 B): cfg import_off=119112, IMP1 magic OK,
  folder='\fpSup\LUT', library count=3 with correct names.
- Restored B0005000 diag branch in analysis/build_conv_evidence_20261128.py and fixed two stale
  anchors (fopen cast, validate gamma/amount).  New diagnostic LUT4 61995590... (652320 B);
  audit_conv_evidence_build_20261128.py -> AUDIT_PASS_TRIAL_EVIDENCE_BUILD 7/7 PASS.
- Card E:/fpSup/LUT4.BIN now holds the new DIAGNOSTIC build 61995590... (backup of 821BD4A9... at
  analysis/BACKUP_LUT4_ONCARD_BEFORE_CONV_IMPORT_SECTION_20261128.bin).
- NEXT (user, camera): On -> convert, then power off fully -> reinsert -> report; read fresh
  CD.TXT/STG.TXT (expected B0007000 if fopen path bug, B0008000|r if validate, or B5 rc if load).
- Release state unchanged: package_release=MUST_STOP, runtime_proof=NO_EVIDENCE.

K.56 CONVERT OK — USER MISREADS MATCH%; RUNTIME STATE READ FROM CARD (28/11)
- User: "convert được nhưng màu không đổi"; argued that Match ~100% with identical top/bottom
  means no change and Match should be lower.  Refuted from source: conv.c:190-192,209-212,232-251
  -> top = conv_target() = the .cube's render of the 0 EV checker (C->chki); bottom =
  jf_chain_t(P) = the camera's fitted render; Match = 100*mean dE76 between them.  Low Match
  = camera FAILED to reproduce the cube; high Match = SUCCESS.  The comparison is cube-target
  vs camera-fit, never stock vs cube (guide/lut.html:181-186).
- Parsed chart blocks from the two on-card JFTs (JFC1 at +12644, 212 B):
  Kodak 21741000bf829425.JFT MATCH=99%, dE mean/p95/max x100=(8,16,24), FNV OK;
  Fuji 2a7410008f8fc148.JFT MATCH=96%, dE=(43,114,172), FNV OK.  Patches are the film look
  (Kodak #C29B87 warm tan, #D1863F orange, #70819C blue), not stock neutrals.  An identity fit
  would yield a LOW match, not a high one.  JFT tone curves are strongly non-identity.
- Card LUT4.BIN was rewritten by the camera (FFA03B6B... vs build 61995590..., same size):
  library count 6 (camera added the 3 short test cubes), active=0 (Kodak), the 3 big entries
  flags=0x0F = LIB_ALL (ON), checksum DA61F2C9.  COLS.BIN hash matches the build.  Runtime state
  is consistent with "LUT On + active"; no loader/COLS defect indicated.
- Photos SDIM1570 (23:25:10) / SDIM1571 (23:27:44) after conversion show a warm shift vs older
  stock photos (center R79.6/G74.8/B78.5 and R95.5/G85.7/B88.9 vs stock B>G>R), but scenes
  differ -> not conclusive alone.
- Official guide (guide/lut.html:197-201): colour applies to live view / JPG / MOV only after
  picking the LUT tile in the camera's own COLOR list (right after OFF); DNG/CinemaDNG stay RAW.
  Next: ask user what they view (JPG vs DNG, COLOR tile picked); if needed a controlled A/B of
  the same scene COLOR=OFF vs COLOR=LUT.
- No build/flash/package/release.  runtime_proof=NO_EVIDENCE (apply path still unproven),
  package_release=MUST_STOP.

K.57 APPLY-PATH DIAGNOSTIC BUILT + AUDITED (28/11)
- User answered: (1) viewing JPG, (2) LUT tile picked in COLOR list, yet colour ~= COLOR Off.
  So convert/loader/COLS explanations are excluded; fault is between LVB build and set_record.
- Ruled out: LUT_BISECT=0 (build default, so lvb_install IS called); COLS_SITE_MAP_FPL.md section 3
  SET_A/SET_SEL/SET_B all confirmed by dump; lvb_install gates already known OK.
- Extended analysis/build_conv_evidence_20261128.py with lvb_diag() (same pinned fp L file
  literals C03660A8/C03661C8/C0366300/C0366238/C03660E8): E1 install results
  (dng/lvb/clist), E2 refresh gate bits, E3 row/n, E4 jft_why, E5 lvb_build rc, E6 err,
  E7 installed, E8 set_record chosen (1=crec, 0=stock), E9 preview (0x8000=fail).
- IMPORTANT: file mode 7 overwrites but does NOT truncate (fp_usb_shell autorun note), so
  lvb_diag derives the filename from code>>24: AP1.TXT..AP9.TXT, one code family per file.
  A single AP.TXT would have kept only the last write and hidden the real failure.
- New diagnostic LUT4 9AD6DF39... (653096 B, COLS.BIN unchanged 5829DF30...);
  audit_conv_evidence_build_20261128.py -> AUDIT_PASS_TRIAL_EVIDENCE_BUILD 10/10 PASS,
  added checks: all E1..E9 injected, per-code files, fpSup apply decisions preserved,
  R2 still OFFLINE_SIM_PASS, no NEON, VFP vfpv3-d16 only.
- Card E:/fpSup/LUT4.BIN replaced with 9AD6DF39... (verified hash); previous camera-rewritten
  FFA03B6B... backed up to analysis/BACKUP_LUT4_ONCARD_BEFORE_APPLY_DIAG_20261128.bin.
  No AP*.TXT existed on card before the swap.
- NEXT (user, camera): power off, reinsert card, power on, pick LUT tile in COLOR, take a JPG,
  then report AP1..AP9.TXT from \fpSup\LUT\.  Decisive codes: E1 (install), E2 bit16
  (library_busy), E3 row, E5 build rc, E8 record=0 -> stock published.
- Release unchanged: runtime_proof=NO_EVIDENCE for apply, package_release=MUST_STOP.

K.58 APPLY DIAGNOSTIC READ BACK — fpSup CHAIN REPORTS SUCCESS (28/11)
- User ran the diagnostic build, then reported back; card was readable at first read (later unmounted
  before the JPG-stat check, so no new SDIM1572 statistics were computed this round).
- Decoded AP files (LE u32):
  AP1=E1000002 -> dng_result=2, lvb_result=0, clist_result=0 (lvb_install OK).
  AP2=E2000009 -> early refresh call with !ready + !attached (bits 0x09), before COL-Share attach;
                  NOT a steady-state blocker (later refresh reached E3..E8, busy bit 0x10 never set).
  AP3=E3030001 -> n=3, row=1 (active row found).
  AP4=E4000000 -> lvb_jft used, jft_why=0 (header/FNV/table slots all valid).
  AP5=E5000000 -> lvb_build rc=0.  AP6=E6000000 -> err=0.
  AP7=E7000001 -> lvb.installed=1.  AP8=E8000001 -> set_record received &keep->crec (NOT stock).
  AP9 absent -> the COLOR-list cursor preview callback (lc_preview -> lvb_preview_set) never wrote;
               active apply does not depend on it.
- CD.TXT=B0000000 / STG.TXT=B0008000 at 23:44:18 -> conversion again successful on this build.
- Conclusion per fpSup source: every apply gate and delivery step is green.  lvb_jft_in filled
  non-identity mat/tone/ycm/ceq from the JFT; lvb_build produced a non-stock crec; publish ran;
  set_record got that crec; api->shown reported our row -> installed=1.  There is NO source-visible
  defect in the staged apply chain; the only unproven link is whether COL-Share's setter actually
  moved the root words (+0x10/+0x08) after set_record (lvb_cur()==1) and whether the user's
  OFF-vs-LUT comparison was a controlled same-scene A/B.
- dng_result=2 = one of the 6 DNG sites was already non-stock at install (dng.c:127-130); DNG-only,
  JPG path unaffected.  Do not use it as JPG evidence.
- NEXT: controlled same-scene JPG pair (COLOR=OFF then COLOR=LUT, fixed framing/settings); if still
  equal, add one extra diagnostic AP0.TXT = lvb_cur()/shown key/sup after set_record (build+audit+
  card swap, no release) to prove/disprove root-word delivery.
- Release unchanged: runtime_proof=NO_EVIDENCE for apply, package_release=MUST_STOP.

K.59 CONTROLLED A/B CONFIRMS NO VISIBLE CHANGE — ROOT-WORD PROBE ADDED (28/11)
- User took 4 JPGs (SDIM1573..1576, 23:50:04..23:50:46) nominally OFF vs LUT, and reports they
  look the same.  Measured center-50% means: 1575=(103.00,92.92,94.50), 1576=(100.86,92.82,94.18);
  all four are within ~4/255 of each other.  No JPG shows a film-look shift.  EXIF carries only
  Make/Model/DateTime (no COLOR mode tag), so the pair cannot be labelled from the file itself.
- Re-read AP files after the A/B: E1/E4/E5/E6/E7/E8 unchanged (install=0, jft ok, rc=0, err=0,
  installed=1, crec used).  AP3 became E3010001 -> n=1, row=1.  Card library still count=6,
  active=0; entries 1/2/3-5 now flags=0x0E/0x08 (not LIB_ALL), so only Kodak is a full COLOR row:
  n=1 is consistent, not a defect.
- Remaining unproven link: whether COL-Share's setter actually wrote root+0x10/+0x08 after
  set_record.  Added one source-grounded diagnostic: in lvb_refresh_sets, right after
  `s->lvb.installed = shown && shown == row && keep;`, write AP0.TXT =
  0xE0000000 | (lvb_cur(s)?1:0) | ((key&0xFFFF)<<8) | ((sup&0xFF)<<16).
  lvb_cur() reads root+0x08 and compares it with our set's mat08 (lvb.c:431-436).
- New diagnostic LUT4 093AF487... (653248 B, COLS.BIN unchanged); audit 10/10 PASS
  (E0..E9 injected, per-code files, fpSup decisions preserved, R2 PASS, no NEON, VFP vfpv3-d16).
- Card backup before swap: analysis/BACKUP_LUT4_ONCARD_BEFORE_ROOT_DIAG_20261128.bin
  (old camera-rewritten 88B082C8...).  Run-1 AP logs archived to analysis/AP_DIAG_RUN1_20261128/;
  card AP*.TXT cleared so the next run is unambiguous.  Card now holds 093AF487... (hash verified).
- NEXT (user): power cycle, On -> pick LUT -> JPG, report AP0.TXT (plus AP7/AP8 if different).
  AP0 bit0=1 -> root words point at our tables (apply live); bit0=0 -> COL-Share did not move the
  roots -> exact failure point.  key/sup in bits 8..23 identify the shown row.
- Release unchanged: package_release=MUST_STOP, runtime_proof=NO_EVIDENCE.

K.60 ROOT-WORD PROBE GREEN — fpSup APPLY CHAIN FULLY PROVEN LIVE (28/11)
- User ran the 093AF487 build; AP0.TXT = hex `01 00 4c e0` = LE 0xE04C0001.
  Decode: lvb_cur()=1, shown key=0 (library index 0 = Kodak), sup=0x4C (= API_ID).
  lvb_cur() (lvb.c:431-436) compares root+0x08 with our set's mat08, so COL-Share's setter
  DID move the root word onto our LUT tables.  Together with E7/E8 this proves the whole
  fpSup apply chain end-to-end: JFT -> lvb_build -> crec -> set_record -> root words -> shown.
  There is no remaining source-visible defect in the staged apply path.
- All other AP codes unchanged (E1 install=0, E4 jft ok, E5 rc=0, E6 err=0, E7 installed=1,
  E8 crec used); AP3=E3030001 (n=3, row=1) after the user re-enabled the three big cubes.
  Card library rewritten again (0CB06511..., count=6, active=0, entries 0/1/2 flags=0x0F).
- Yet the controlled A/B JPGs are indistinguishable (1575/1576 center means differ <2.2/255).
- New observation: R-B over the center crop is ~-4..+1 on ALL pre-conversion JPGs (SDIM1560..1569,
  27/11) and consistently +6..+10 on ALL post-conversion JPGs (SDIM1570..1577, 28/11), with the
  user reporting OFF and LUT shots look alike.  This suggests both A/B shots may have had the
  LUT effectively on, or that another installed module is producing the warm shift.  Scene/time
  differ, so this is suggestive, not conclusive; EXIF has no COLOR-mode tag.
- NEXT (no new build): ask user to turn the LUT Off in the LUT MANAGER (not the COLOR list),
  take one JPG, and report its name plus AP0/AP7/AP3.  If installed becomes 0 and the JPG turns
  cool again, apply works and the earlier A/B never disengaged OFF; if the JPG stays warm with
  the LUT manager Off, a foreign module/state is overriding colour and must be identified.
- Release unchanged: package_release=MUST_STOP; apply-chain runtime proof is now positive for
  fpSup's own path, but visible-colour proof is still unresolved -> no package/flash/golden.

K.61 "OFF IN LUT MANAGER" DID NOT REGISTER — BASELINE STILL NOT STOCK (29/11)
- User reports the baseline photo after "Off in LUT manager" still looks like the previous warm ones
  (SDIM1578..1580 at 00:01:10..00:01:36, R-B ~7.1..7.6, same as LUT shots).
- Card check: LUT4.BIN hash 0CB06511... and mtime 23:55:40 UNCHANGED by this test; library count=6,
  active=0, entries 0/1/2 still flags=0x0F (LIB_ALL/On).  AP0/AP7 were rewritten at 00:01:00 but
  with the SAME values (AP0=E04C0001, AP7=E7000001, AP3=E3030001, AP8=E8000001).
- Per library4.c:196-205, item_enabled_set -> library_enabled -> library_update -> library_apply,
  and library_apply:172-176 does library_save() then choices() + refresh().  So a real LUT-manager
  Off MUST change flags bit0 and make the next AP7 = 0 / AP3 row = 0.  None of that happened:
  the Off action never reached our module (wrong menu / wrong row / not confirmed).
- Guide lut.html:150-177: in the LUT MANAGER list, highlight the cube row, press OK, choose Off;
  the title counts how many are on (3/12 before, should read 2/12 after turning one Off).
- NEXT (user): repeat and report the exact title count and the exact menu item text they select.
  Only after the title count drops will the baseline JPG be a valid stock reference.
- Release unchanged: package_release=MUST_STOP, runtime_proof for visible apply unresolved.

K.62 FULL RE-AUDIT OF fpSup — NO SOURCE DEFECT; ERROR IS THE OFF TEST (29/11)
- User asked to re-audit fpSup until the wrong point is found.  Two independent source diffs were run:
  (1) original fpSup source vs staged 3.02 build: 384 diff lines, **all** pinned literal/address
      remaps (file API, library_busy, color_ui, COLS_ROOT, LVB_ROOT/tables/sites, GUI_FUNCTION,
      MS_CLOCK).  No fpSup decision, order or clause was changed.
  (2) staged build vs diagnostic evidence build: new
      `analysis/AUDIT_DIAG_VS_STAGED_20261129.json` = **AUDIT_DIAG_VS_STAGED_PASS**, 0 FAIL.
      6 files / 17 hunks changed; every hunk carries a diagnostic marker
      (TRIAL EVIDENCE / conv_diag2 / lib4_diag / lvb_diag / cr), and all apply/convert decision
      anchors are still present.  Existing `AUDIT_CONV_EVIDENCE_BUILD` re-run: **10/10 PASS**;
      R2 offline simulation still **OFFLINE_SIM_PASS**, 0 fail, 0 pending.
- Therefore there is **no source-visible defect in fpSup or the staged/diagnostic delta**.
  The confirmed wrong point is the baseline test itself: the reported "Off in LUT manager"
  never reached the module.  Evidence: `LUT4.BIN` mtime stayed 23:55:40, entries 0/1/2 still
  flags=0x0F, and AP0/AP7 written at 00:01:00 still `lvb_cur()=1` / `installed=1`.
  A real `library_enabled(...off)` must save bit0=0 (`library4.c:196-205,164-176`) and make
  AP7=0; none happened, so the comparison JPG was not a stock reference.
- A foreign module is still loaded: golden `LUTROW.BIN` sha `530F3A71...E141` (unchanged).
  Its old polling worker writes `LROW.TXT` and 9 matrix words at `0xC0B6ED28/0xC0B6EDxx`
  (`builds/FPL302_TRIAL43_LUT_MANH/src/lutrow_fpl/native/flip_fpl_t41.c:219-257,473-601`);
  the 00:01:04 line shows `M=02780000` = its stock matrix.  This build's fpSup does **not**
  use that matrix table, so it is a contamination candidate, not a proven JPG cause.
  No golden file, card module or camera state was changed.
- Fixed two remaining inaccurate comments in `build_conv_evidence_20261128.py`:
  "no fpSup control flow changed" -> "no fpSup decision changed; instrumentation adds diag
  writes and one gate block".  Both audits re-run PASS after the edit.
- NEXT (user, camera operation only): use the camera's native **COLOR list OFF tile**, or repeat
  LUT-manager Off and confirm the title count drops; then check AP7 becomes `E7000000` and
  `LUT4.BIN` mtime changes.  Only then is the stock JPG a valid baseline.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write by assistant.

K.63 NEXT USER TEST — TWO-LUT A/B, NO OFF REQUIRED (29/11)
- User asked what to do next.  Direct test for the open question ("does apply reach JPG?")
  is an A/B between two opposite LUT tiles on the SAME scene, not another Off attempt:
  (1) COLOR tile beginning `00_Kodak` -> shoot one JPG.
  (2) COLOR tile beginning `02_Cine` -> shoot one JPG, same framing/exposure, no conversion,
      no LUT-manager change, wait ~2 s after each selection.
- User reports the two filenames; assistant reads E:/DCIM, compares centre mean R-G/R-B.
  Different => apply reaches JPG; identical => root/ISP path not reaching JPG, continue source audit.
- Off baseline remains optional only: if used, must be the native COLOR OFF tile and AP7 must
  change to E7000000 plus LUT4.BIN mtime change before the shot counts as stock.
- No package/flash/golden-write; release still MUST_STOP.

K.64 DIAGNOSTIC CUBE PREPARED ON CARD — ZZ_RBSWAP.cube (29/11)
- User said the two newest JPGs (SDIM1581/1582) are visually identical and suspects the LUT.
  A second read-only subagent was launched to investigate why JPG colour does not change
  (session ses_ddcd5aff4ffeIMJ91CAMT5py5x); no camera/third-party/flash/package action by assistant.
- Created `analysis/ZZ_RBSWAP.cube` and copied ONLY that file to `E:/fpSup/LUT/ZZ_RBSWAP.cube`.
  bytes=1078332, rows=33^3=35937,
  sha256=`63C5CD07382CECC259261FCEF3493AD9E776B3D37E3ED854285F5755F13D751F`.
  Existing 6 cubes unchanged; LUT4.BIN/COLS.BIN untouched.
- Format evidence: `fpSup/lut/ole2026.py:138-141` (file order blue outer / red inner),
  `fpSup/lut/cube.py:21,170` (table3d [blue,green,red]), `import.c:332-388`
  (TITLE / LUT_3D_SIZE / DOMAIN_MIN/MAX / rows), `guide/lut.html:117-126` (author lines).
  Generator+validator: `analysis/make_test_cube_zz_rbswap_20261129.py`; PASS on format,
  exact anchor rows and fpSup host `Cube.parse`/`Cube.apply`.
- Transform: out=(0.12+0.80*B, 0.55*G, 0.12+0.80*R). Grey 0.5 -> (0.52,0.275,0.52)
  (magenta); warm scene -> strongly blue. No author matrix, only the two supported
  `# FPSUP_INPUT_COLOR_SPACE rec709` / `# FPSUP_INPUT_GAMMA gamma24` lines.
- USER TEST: open LUT manager; new tile label should be `ZZ_RBSWA`. Turn it On ONCE
  (first pick converts; wait for the chart to finish; Match value is not the verdict).
  Then in COLOR list pick `ZZ_RBSWA`, wait ~2 s, shoot one JPG on a COLOURFUL/warm scene.
  Compare with SDIM1581/1582 or the `00_Kodak` tile.
  - Obvious magenta/blue change => apply reaches JPG; previous pair failed for selection/look subtlety.
  - Still identical => source/runtime apply defect; continue with subagent findings.
- Rollback = delete `E:/fpSup/LUT/ZZ_RBSWAP.cube`; no golden/card binary was replaced.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.65 SUBAGENT RESULT — CẶP ẢNH TRƯỚC KHÔNG PHẢI A/B THẬT (29/11)
- Subagent `ses_ddcd5aff4ffeIMJ91CAMT5py5x` đã xong (read-only). Kết luận: không có bằng
  chứng JPG bỏ qua LUT; **lần chọn `02_CineStill` gần như chắc chắn không bao giờ tới module**,
  nên cả 2 ảnh SDIM1581/1582 nhiều khả năng cùng ở trạng thái `00_Kodak`.
- Bằng chứng:
  * AP0/AP1/AP3…AP8 đều ghi lúc **00:15:12**, trước 2 ảnh **00:15:58 / 00:16:16**; không có
    lần ghi AP nào sau khi bấm shutter.
  * Catalogue trên thẻ vẫn `count=6, active=0`; AP0 `key=0x00` (Kodak), AP3 `row=1`;
    `LUT4.BIN` mtime vẫn **23:55:40**, hash `0CB06511…`.
  * Nếu `02` (index 2) thật sự được chọn, `active` phải thành `2`, AP0 `key=0x02`, AP3 `row=3`
    và `LUT4.BIN` phải được `library_save()` ghi lại. Không có gì trong số đó xảy ra.
  * 2 JPG không giống hệt byte (scene motion) nhưng cân bằng màu gần như nhau; script riêng:
    SDIM1581 `R-B=+6.32 R-G=+7.18`, SDIM1582 `R-B=+5.84 R-G=+6.31`. Subagent đo độc lập
    cũng ra kết luận tương tự. 3 JFT có tone khác nhau rõ, nên nếu CineStill thật sự active
    thì ảnh phải khác.
- Xếp hạng nguyên nhân (subagent):
  1. **HIGH** — COLOR pick không được deliver (`cols.c lc_on_pick` → `library_pick` → `choices`
     → `lvb_refresh` → `set_record`); không có `changed` nên client `on_pick` không chạy.
  2. **MED** — đường tiêu thụ root words ở JPG lúc shutter vẫn chưa có bằng chứng; AP chỉ là
     refresh state, không phải shutter instant.
  3. **MED-LOW** — worker cũ `LUTROW.BIN` ghi ma trận stock vào vùng có chồng lấp một phần,
     nhưng không trùng root/set đang dùng; là nhiễu, chưa là nguyên nhân được chứng minh.
  4. **LOW** — JFT collision / stale cube / missing row đã loại: hash JFT riêng, FNV đúng.
  5. **LOW** — baseline Off trước đó vô hiệu nên không giải thích được cặp ảnh này.
- `NO_EVIDENCE`: không có bằng chứng root+0x08/0x10 còn trỏ tới set fpSup **tại lúc chụp**;
  không có EXIF COLOR tag để biết tile active; không có bằng chứng worker LUTROW gây ra cặp ảnh.
- Tạo công cụ đọc thẻ **read-only** `analysis/check_ap_catalog_jpg_20261129.py`: in AP0..AP9
  decoded, catalogue count/active/entries, hash+mtime LUT4.BIN và R−G/R−B của 6 JPG mới nhất.
  Baseline hiện tại đúng như trên: AP0 `key=0x00 sup=0x4C lvb_cur=1`, AP3 `row=1`, AP7/8 `1`.
- Decisive test với `ZZ_RBSWAP.cube`:
  * Sau khi On + chọn tile `ZZ_RBSWA` + chụp: AP0 `key` phải đổi từ `0x00` sang index mới
    (thường `0x06` nếu catalogue thêm cuối), AP3 `row` từ `1` sang `7`, `LUT4.BIN` mtime/hash
    và `active` đổi, ảnh ngả tím/xanh rõ.
  * AP không đổi => lỗi selection path (cause #1), không phải LUT/JPG.
  * AP đổi mà ảnh vẫn y hệt => lỗi shutter-time JPG path (cause #2).
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write by assistant.

K.66 ZZ TILE WAS ENABLED BUT NOT SELECTED — ACTIVE STILL 0/KODAK (29/11)
- User report: "bấm color -> chọn zz bấm chụp -> bấm color: hiện đang chọn kodak"; JPG still
  looks like the old warm/Off-like image. This is the decisive selection-path failure.
- Readback after the test (read-only `analysis/check_ap_catalog_jpg_20261129.py`):
  * `LUT4.BIN` sha `AD873DA6CD285C877E9446BDE49E9B0B415527478DCF13D88B1CEE3E2D2F2684`,
    mtime **00:35:52** (so the card was rewritten).
  * catalogue `count=7`, `active=0`; entry [6] `ZZ_RBSWAP.cube flags=0x0F color=6 gamma=1
    amount=100 matrix=1` => the new cube was scanned and turned On, but it did NOT become active.
  * AP0 `0xE04C0001` at 00:35:52 => `key=0x00`, `sup=0x4C`, `lvb_cur=1`;
    AP3 `0xE3040001` => `row=1`; AP7/AP8 still `1`. No AP evidence of key=6/row=7.
  * New JPGs `SDIM1583` 00:36:16 `R-B=+12.74 R-G=+15.40`, `SDIM1584` 00:36:22
    `R-B=+11.40 R-G=+13.52`; no magenta/blue ZZ effect.
- Conclusion: the ZZ cube itself is valid and installed; the defect is that a COLOR-list pick
  is not delivered/persisted as `active` (nor as the shown key/row). This confirms K.65 cause #1.
- Re-opened subagent session `ses_ddcd5aff4ffeIMJ91CAMT5py5x` with this evidence to pinpoint
  the exact source line and the moment of revert (pick / menu close / shutter). No writes by assistant.
- Next user test (no card change): select ZZ in COLOR list, close menu, reopen COLOR **without shooting**.
  If it already shows Kodak, revert happens on menu close; if still ZZ until shutter, revert is at capture.
- USER RESULT (same day): after selecting ZZ, closing the COLOR menu and reopening it **without shooting**,
  the screen already shows `Kodak`. Therefore the revert happens at **menu close**, not at shutter.
  No further shooting needed for this branch. Subagent follow-up is still running to identify the
  exact source line that restores the stock/client pick on menu close.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.68 ROOT CAUSE CONFIRMED — PICK NEVER REACHED library_pick() (29/11)
- Subagent follow-up completed with high confidence. The ZZ pick **never reached fpSup's
  `on_pick` / `library_pick()`**. Enabling the cube (`library_enabled` -> `library_apply` ->
  `library_save`, `library4.c:196-205,164-176,76-91`) explains the 00:35:52 LUT4.BIN write but
  does NOT set `active`; only `library_pick()` does (`library4.c:207-224`).
- Revert chain at **menu close**: `cs_stub_mx` -> `cs_closed()` (`colshare.c:454-461`) ->
  `pend_pick` from `L->changed` (`colshare.c:962-965`) -> `deliver()`/`on_pick()`
  (`colshare.c:762-775`) -> `lc_on_pick()` (`cols.c:73-77`) -> `library_pick()` ->
  `choices()` (`lut4.c:289-308`) -> `lvb_refresh()` (`lvb.c:739-746`).
  Because `changed` was never registered, this chain did not run: no post-enable AP write,
  AP0 key stayed 0, AP3 row stayed 1, AP9 never appeared.
- Why Kodak came back: `sync()` recomputes `L->active` from the client's `picked()`
  (`colshare.c:837-849`), gated by `color_setting()==0xC` (`colshare.c:552-554`).
  `lc_picked()` returns `library.active+1` (`cols.c:69-71`); with `active=0` that is row 1 =
  Kodak. `sync()` then posts that row (`colshare.c:864-870`, `post()` 726-730,
  `show()` 585-592). Matches the user's no-shoot close/reopen result.
- Ruled out: recording deferral (would keep ZZ, not revert), `keys()` cache invalidation
  (does not touch `library.active`), JFT collision, cube validity, shutter-time path.
- `NO_EVIDENCE`: which upstream GUI gate failed (`cs_stub_mc` not invoked / `r4 != ITEM` /
  `r6 != 0xC`, `colshare.c:276-289`); the camera's real `color_setting()` at close.
- Decisive user test (no card modification): open COLOR, move the cursor onto the `ZZ_RBSWA`
  tile **without committing** (do not press OK / do not shoot), close the menu. Then assistant
  reads `E:/fpSup/LUT/AP9.TXT` only.
  * AP9 appears as `0xE9000006` => cursor/row hook is alive; fault isolated to `cs_closed()`
    delivery (`colshare.c:962-965`).
  * AP9 still absent => `cs_stub_mc` GUI->enum/setter hook does not reach the row path at all
    (`colshare.c:366-372,949-958`).
- USER RESULT: AP9 is **still absent**. AP0..AP8 were rewritten at 00:45:48 but still
  `key=0x00 / row=1 / installed=1`; LUT4.BIN unchanged from 00:35:52 (`active=0`, entry 6 On).
  => The cursor/row hook path never ran. This rules out `cs_closed()` delivery as the only
  fault and isolates the failure further upstream: hook not installed/not invoked, or
  `r4 != ITEM`, or `r6 != 0xC` (`colshare.c:276-289`).
- Re-opened subagent session `ses_ddcd5aff4ffeIMJ91CAMT5py5x` to narrow that gate using
  COLS.BIN install pins + LOAD.LOG + colshare.c. No writes by assistant.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.69 WHY "COPY THE WHOLE fpSup SOURCE" IS ALREADY DONE AND STILL NOT ENOUGH (29/11)
- User asked why not copy the whole fpSup code to avoid these bugs. Answer: it IS already copied
  at `analysis/_fpSup_full_src/fpSup/` and compiled by the staged builder. Audits prove:
  original fpSup vs staged = only pinned address/ABI remaps; staged vs diagnostic = only AP
  instrumentation. No fpSup decision/order/clause was rewritten. So the current failure is NOT
  a source-copy omission or a logic edit.
- A verbatim binary from another firmware still cannot run: every service call, table pointer
  and GUI hook is a hard-coded address that must be remapped for fp L 3.02
  (`PINNED_SOURCES.json`). Those remaps are mandatory, not optional "changes".
- The remaining bug is at the firmware boundary: the camera's stock COLOR-menu code must CALL
  our `cs_stub_mc`/`cs_stub_mx` hooks. Copying fpSup source does not patch the camera ROM.
  AP9 absence proves that call path never ran. Fix must be the correct hook address/signature
  or an evidence-backed alternative, still diagnostic-only until visible proof.
- No flash/package/golden-write; package_release=MUST_STOP.

K.70 HOOK INSTALL/PINS ARE CORRECT — FAILURE IS RUNTIME INVOCATION (29/11)
- Subagent third pass completed. Leading gate: the patched `cs_stub_mc` row path is **not
  invoked** by fp L 3.02's stock COLOR UI for the added LUT rows. Confidence ~0.75
  (moderate-high). High confidence that pins/install are correct; runtime r4/r6 unobserved.
- Install/pin evidence:
  * staged compiler applies `PINNED_SOURCES.json` gates to temporary sources
    (`build_cols_lut4_conv_fpl.py:260-292,305-335`);
  * `S_MC` `0xC0075CF4 → 0xC00739BC` (pins 46-50) matches `COLS_SITE_MAP_FPL.md:44`;
  * `ITEM` `0xC31ACDC4 → 0xC31AB9A8` (pins 242-247) matches site map :74;
  * V25/V26 `0xC0D119FC/1A00 → 0xC0D21738/3C` (pins 94-107) matches site map :51-52;
  * `sup_entry()` installs `cs_stub_mc` and `cs_stub_mx` unconditionally
    (`colshare.c:1117-1119,1145,1147`);
  * card `COLS.BIN` hash equals staged build record `5829DF30…FBC2AB8`
    (`out_conv/build_records/cols_build.json:107`).
- LOAD.LOG line `0A C53532C0 00000018 COLS.BIN` = loaded with 24 claims (`sloader4.c:114-121`);
  24 = 16 sites + FV + 6 root pairs + AI (`colshare.c:1081-1097`). It proves install tail ran,
  NOT that the camera later calls the stubs.
- Source design still expects added rows to be enum `0xC` with GUI indices >=15 and the stock
  setter patched (`colshare.c:1124-1125,864-867,1145`); `cs_stub_mc` maps `r6==0xC` to
  `L->active/changed` (`:273-294`) and calls `cs_cursor()` (`:366-372`), the only path to the
  LUT preview (`:944-958`). No source line proves a separate bypassing native setter; the
  "installed but not invoked" claim is a runtime firmware-boundary claim.
- Ruled out as leading cause: wrong pin, missing install, missing COLS load, wrong build hash.
- `NO_EVIDENCE`: runtime `r4`, `r6`, `pend`, `r0/r2`, `L->changed`; whether `r6==0xC` for ZZ;
  whether `cs_stub_mx` ran at close; whether `cs_cursor()` exited early; whether
  `lvb_preview_set()` exited early.
- Minimal diagnostic-only idea (NOT applied): add two markers at the top of `cs_stub_mc`
  (stub entered + `r4==ITEM` + low byte of `r6`) and immediately before `blx cs_cursor`
  (row-preview reached), using the existing AP marker convention. This changes no fpSup decision.
  Requires user approval before replacing COLS.BIN on the card; keep current
  `5829DF30…FBC2AB8` as rollback. No package/flash/golden.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write by assistant.

K.71 DIAGNOSTIC-ONLY COLS.BIN GUI PROBE BUILT + AUDITED (29/11)
- User explicitly approved replacing only E:/fpSup/COLS.BIN with a diagnostic build for this
  gate measurement; rollback is the current card file, hash
  5829DF30851AF98F3AAB3BF0822227A3D729D79AAF75AC473D10800D8FBC2AB8.
- New offline-only builder: `analysis/build_cols_gui_probe_20261129.py`. Output directory:
  `analysis/out_cols_gui_probe_20261129/`. It wraps the staged builder and injects ONLY
  diagnostic writes into `colshare.c`; LUT4 sources are byte-identical to staged.
- Probe markers (separate files because fp L mode 7 overwrites but does not truncate):
  * `\fpSup\LUT\GUIE.TXT` = `0xEA000000 | (r4 == PINNED_ITEM ? 0x100 : 0) | (r6 & 0xFF)`.
    Written at the very top of `cs_stub_mc`, immediately after the stock `cmp r4, ip`.
    Meaning: stub invoked? correct ITEM? low byte of the setter enum?
  * `\fpSup\LUT\GUIC.TXT` = `0xEB000000 | (L->active & 0xFF)`.
    Written at `cs_stub_mc` label 17, just before `blx ip` to `O_ON_CURSOR`.
    Meaning: did the row/root branch actually reach its client preview?
- Scratch: C entry allocates `0x1000+32` bytes via the pinned fp L firmware heap
  (`MEM_HEAP`/`MEM_GET`) and stores the uncached pointer at `L + 2044`; `_Static_assert`
  proves it does not overlap `struct cols`. The inline asm uses the already-proven
  `conv_diag2` file-API pattern (`C03660A8/C03661C8/C0366300/C0366238/C03660E8`).
  All touched registers r0-r7/r12/lr and the original `cmp` flags are restored before
  the untouched fpSup flow continues. No fpSup decision/order/clause was changed.
- Diagnostic COLS.BIN SHA256:
  44AFDC25F35BB9BEC598DB9A6F32983940E15E04D300133AC8506E65D68EF40A
  (22172 bytes; object B038AB84040C3496C26BB0E708CF5C3B290E77955380E28DCC3A11E0AD088E75).
- Diagnostic LUT4.BIN SHA256 (NOT to be copied to card):
  29559DF4C83EEA002A19ADA3D31167E4CF5A0A43CF9A916D8140ECA3C1B87C89.
- Audit `analysis/AUDIT_COLS_GUI_PROBE_20261129.json` = `AUDIT_COLS_GUI_PROBE_PASS`,
  0 failures: only `colshare.c` changed, in 4 marked hunks; LUT4 sources identical;
  fpSup anchors (`cs_stub_mc`, `r4==ITEM`, label 17, `blx ip`, install tail, cave alloc)
  all preserved. Staged builder checks also passed (pins, golden, R2 report, golden 15/15).
- No E:/card write yet at this point. Next step after this log: backup card COLS.BIN,
  copy the diagnostic COLS.BIN, verify hash, then ask for two no-shoot menu tests.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.72 DIAGNOSTIC COLS.BIN INSTALLED ON CARD (29/11)
- Backup taken first: `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_20261129.bak`,
  21676 bytes, SHA256 5829DF30851AF98F3AAB3BF0822227A3D729D79AAF75AC473D10800D8FBC2AB8
  (identical to pre-write E:/fpSup/COLS.BIN).
- Only `E:/fpSup/COLS.BIN` was replaced. Post-write SHA256 verified:
  44AFDC25F35BB9BEC598DB9A6F32983940E15E04D300133AC8506E65D68EF40A (22172 bytes).
  LUT4.BIN, cube files, AP files, LOAD.LOG, DCIM and golden tree were untouched.
- Camera must power-cycle once so the loader installs this diagnostic COLS.BIN.
- Pending user tests (no shutter / no shooting):
  * A: open COLOR, move cursor to `ZZ_RBSWA` WITHOUT committing (no OK), close menu.
  * B: open COLOR, commit `ZZ_RBSWA` (OK), close menu, reopen COLOR.
  Assistant then reads only `GUIE.TXT`, `GUIC.TXT`, AP diagnostics and catalogue state.
- Expected marker meanings:
  * `GUIE.TXT` absent = `cs_stub_mc` never invoked.
  * `0xEA000000` + low byte xx = invoked but `r4 != ITEM`; xx = `r6 & 0xFF`.
  * `0xEA0001xx` = invoked with correct ITEM; xx = `r6 & 0xFF` (0x0C expected).
  * `GUIC.TXT` present (`0xEB0000aa`) = label-17 row preview reached; aa = `L->active`.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.73 TEST A v1 INCONCLUSIVE: PROBE CALL-STATE BUG FOUND; v2 BUILT (29/11)
- USER TEST A done: COLOR opened, cursor moved to ZZ_RBSWA without OK, menu closed.
  Readback: GUIE.TXT and GUIC.TXT both absent. AP0..AP8 rewritten at 01:02:12 but still
  AP0=0xE04C0001, AP3=0xE3040001, AP9 absent; LUT4.BIN unchanged (AD873DA6...).
- The camera DID load v1 diagnostic COLS: LOAD.LOG mtime 01:02:12, new 0C COLS.BIN claim
  lines, and card hash 44AFDC25... verified before/after. So absent markers cannot be
  read as "stub not invoked" yet.
- Root cause found in the probe itself: `cs_stub_mc` runs in ARM state, but v1 used
  `blx r12` to call the pinned file APIs. In ARM state BLX register enters Thumb state;
  those APIs are ARM functions (C calls them from Thumb with even function pointers, i.e.
  BLX to ARM). Correct ARM-state sequence is `mov lr, pc; bx r12` per call.
- v2 builder reuses the same wrapper but outputs to
  `analysis/out_cols_gui_probe_v2_20261129/` (v1 kept as evidence) and adds GUIB.TXT:
  written from sup_entry with the same scratch/file API/path convention, code
  0xEC000001. If GUIB appears after boot, the write mechanism is proven and later
  GUIE/GUIC absence becomes decisive evidence about cs_stub_mc invocation.
- v2 COLS.BIN SHA256:
  9C89B0CDDBC524B69DCCAD0EE9B880BA7FC8BDB5B5154B2258C20C534714CF55 (22388 bytes).
- Audit rerun `AUDIT_COLS_GUI_PROBE_20261129.json` = PASS, 0 failures, 5 marked hunks;
  no `blx r12` remains in the builder; staged checks still PASS.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.74 v2 DIAGNOSTIC COLS.BIN INSTALLED ON CARD (29/11)
- v1 card file backed up first:
  `analysis/backups/COLS_BIN_GUI_PROBE_V1_BEFORE_V2_20261129.bak`,
  SHA256 44AFDC25F35BB9BEC598DB9A6F32983940E15E04D300133AC8506E65D68EF40A.
- Original stock/staged rollback remains:
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_20261129.bak`,
  SHA256 5829DF30851AF98F3AAB3BF0822227A3D729D79AAF75AC473D10800D8FBC2AB8.
- Only `E:/fpSup/COLS.BIN` replaced; post-write SHA256 verified:
  9C89B0CDDBC524B69DCCAD0EE9B880BA7FC8BDB5B5154B2258C20C534714CF55 (22388 bytes).
- Pending: power-cycle, then repeat cursor-only Test A. Assistant reads GUIB.TXT first
  (boot-path proof), then GUIE.TXT/GUIC.TXT (hook invocation/preview proof).
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.75 TEST A2: WRITE PATH PROVEN; cs_stub_mc NOT INVOKED (29/11)
- USER TEST A2 done (power-cycle, open COLOR, cursor to ZZ_RBSWA without OK, close).
- Readback at 10:20:48-50:
  * GUIB.TXT = 0xEC000001 -> boot marker written; scratch + pinned file API + path work.
  * GUIE.TXT absent -> the patched `cs_stub_mc` entry probe never ran.
  * GUIC.TXT absent -> label-17 preview probe never ran.
  * AP0..AP8 rewritten, AP0=0xE04C0001, AP3=0xE3040001, AP9 absent; LUT4.BIN unchanged
    (AD873DA6...). LOAD.LOG mtime 10:20:50 with COLS.BIN 0x18 claims.
- v2 card hash verified 9C89B0CD...; disassembly of cols.o confirms the probe is inside
  `cs_stub_mc` and uses `mov lr,pc; bx r12` for the ARM file APIs. So the negative is
  not a probe-write artifact: fp L 3.02 does not call the patched S_MC setter site for
  this COLOR cursor move.
- Next diagnostic v3 adds entry probes to the v25/v26 menu vtable stubs:
  * MOPN.TXT = 0xED000001 at `cs_stub_mo` entry (menu open)
  * MCLS.TXT = 0xED000002 at `cs_stub_mx` entry (menu close)
  This distinguishes "no vtable hooks called" from "vtable hooks work, only S_MC is dead".
- v3 output: `analysis/out_cols_gui_probe_v3_20261129/`, COLS.BIN SHA256
  6A863E07C638874D9CBBA6BE35B2DFDDBAFFAAA28AF763CB8B273D248555BF5B (22820 bytes).
  Audit PASS, 0 failures, 7 marked hunks; LUT4 sources identical.
- v2 card backup path for rollback:
  `analysis/backups/COLS_BIN_GUI_PROBE_V2_BEFORE_V3_20261129.bak` (to be created).
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.76 TEST A3: v25/v26 HOOKS ALSO NOT CALLED — UI LAYER QUESTION (29/11)
- v3 card file installed and verified 6A863E07...; v2 backup
  `analysis/backups/COLS_BIN_GUI_PROBE_V2_BEFORE_V3_20261129.bak` matches 9C89B0CD...
- USER TEST A3 done (power-cycle, open COLOR, cursor to ZZ_RBSWA without OK, close).
- Readback at 10:24:08-10:
  * GUIB.TXT = 0xEC000001 -> boot/write path still works.
  * MOPN.TXT absent -> cs_stub_mo (v25 menu-open) not called.
  * MCLS.TXT absent -> cs_stub_mx (v26 menu-close) not called.
  * GUIE/GUIC still absent; AP0=0xE04C0001, AP3=0xE3040001, AP9 absent;
    LUT4.BIN unchanged AD873DA6...
- Static check: fp L `S_MC` is 0xC00739BC (`cmp sl,r6` inside setter 0xC00738B0);
  only one direct caller at 0xC006526C. The v25/v26 function pointers occur once each
  in the image, at 0xC0D21738/0xC0D2173C, next to `UiCGuiMenuColorButtonMenu`.
- Therefore either (a) the screen the user calls COLOR is the LUT manager page
  (`FT_LUTMGR`, title `LUT (on/cap)`), not the stock ColorButtonMenu, or (b) the
  ColorButtonMenu object uses a runtime copy/other vtable, or (c) the user did not
  actually enter the stock COLOR list. Runtime evidence cannot distinguish yet.
- Next: ask user to identify the screen/title and entry path. Do NOT build another
  binary until that is clear; no guessed pin changes.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.77 USER CONFIRMS STOCK COLOR LIST VIA COLOR BUTTON; MENU-PATH TEST NEXT (29/11)
- User answered: the list is the stock COLOR list (Standard/Kodak/Off/... with ZZ at the
  end), opened by the camera's COLOR button, not the LUT manager page.
- Therefore the A3 negative is not a wrong-screen artifact. Remaining candidates:
  (a) fp L 3.02's COLOR button uses a different code path than the pinned v25/v26
  ColorButtonMenu vtable; (b) the runtime object uses a copied/other vtable so the static
  vtable writes at 0xC0D21738/0xC0D2173C do not affect it; (c) the v25/v26/setter pins are
  not the active sites on this firmware.
- Cheap next test, no card change: open the same stock COLOR list through MENU > Color
  instead of the COLOR button, move cursor to ZZ without OK, close. Read MOPN/MCLS/GUIE/GUIC.
  If markers appear, the COLOR-button path is different; if still absent, the vtable/site
  hypothesis is strengthened.
- Release unchanged: package_release=MUST_STOP; no flash/package/golden-write.

K.78 FULL SOURCE AUDIT AGAINST fpSup — BUG #1 CONFIRMED, BUG #2 RETRACTED (29/11)
- Method (read-only): re-ran the staged source preparation from
  `build_cols_lut4_conv_fpl.py` + `PINNED_SOURCES.json` with `prepare_cols_sources()` /
  `prepare_lut4_sources()`, then unified-diffed every generated file against
  `analysis/_fpSup_full_src/fpSup`. Output `analysis/AUDIT_FPSUP_DIFF_20261129/`
  (`SUMMARY.json` + 14 `.diff` files). No build, no card, no camera write.
  Result: cols `colshare.c` 65 edits, `colshare.h` 1, `fpui_stock.c` 7; lut4
  `lut4.c` 7, `library4.c` 18, `cols.c` 0, `borrow.c` 3 (0 textual diff),
  `color_ui.c` 12, `import.c` 16, `lvb.c` 35, `conv.c` 16, `jfit.c` 0,
  `cube4.c` 0, `colshare.h` 1. Every textual change is an address remap; no
  fpSup decision logic was altered.
- BUG #1 (CONFIRMED, real defect): `remap_source()` rewrites only tokens present in
  `address_gates`; the 11 fp instruction words live in `site()` and are merely listed
  in `word_allowlist`, so they pass through UNCHANGED into `COLS.BIN`.
  Evidence chain:
  * `PINNED_SOURCES.json` has the correct 16 fp-L words in `cols_stock_words`, but
    `word_allowlist` contains the 11 fp words `EB055F70 EB054DBA EB04FB96 EB055F8E
    EB04AC0B EB048B51 EB0560B7 EB04AD18 EB04AD6E E30122BC E34C22E4`.
  * Staged diff hunk `@@ -1008,8 +1008,8 @@` shows `site()` cases 0..11 unchanged;
    only V25/V26 (cases 13/14) have explicit word gates and were corrected.
  * `LOAD.LOG` has exactly 11 `0C` = `L_REPAIRED` records at the 11 differing sites.
  * Card `COLS.BIN` word census: fp words each count 1, fp-L words each count 0.
  * `svc_claim()` (`loader-v4/sloader4.c:254-286`) writes the passed `stock` into
    memory when it differs and journals that SAME `stock` for power-off restore.
  * Consequence: at claim time the loader writes fp BL words into fp L code and
    journals fp words. `sup_entry()` later writes the correct veneers at runtime,
    so in-RAM hooks still work, but power-off/rollback restores fp instructions
    into fp L firmware. This is real rollback corruption and must be fixed before
    ANY further COLS.BIN is installed.
  * Fix list (do not deploy until rebuilt+audited): add 11 `address_gates` entries
    `{literal=<fp word>, source="colshare.c", status="REMAP", value=<fp-L word>,
    evidence="COLS_SITE_MAP_FPL.md section 2"}`:
    MA1 EB055F70->EB0565FE, MA2 EB054DBA->EB055448, MA3 EB04FB96->EB050224,
    MJ EB055F8E->EB05661C, MB EB04AC0B->EB04B28D, ML EB048B51->EB0491D3,
    EF EB0560B7->EB056745, EN EB04AD18->EB04B39A, ENF EB04AD6E->EB04B3F0,
    GMOVW E30122BC->E3002F34, GMOVT E34C22E4->E34C22E5.
    Resolution chosen: keep the 11 fp words in `word_allowlist` as pinned ORIGINAL
    literals (same precedent as the 4 LVB words already in both lists) and make
    the new gates win in `remap_source()`; additionally assert in the builder
    that every word returned by `site()` equals `cols_stock_words`.
- BUG #2 (earlier hypothesis) RETRACTED AS UNPROVEN: the claim "pinned vtable
  C0D216D4 is never constructed, therefore dead" used static literal/movw+movt
  scanning of `FPL_V302.bin.main.bin` (0 hits). Control scan of the KNOWN-GOOD
  fp 5.02 vtable (`UicGuiMenuColorButtonMenu` at vptr `C0D11998`, slots 25/26
  `C05687E0`/`C0568888`, name at `C0D11A14`) gives the same 0 literal and 0
  movw/movt hits in all six local firmware images. The scan method therefore
  cannot detect vptr construction; absence of static refs is NOT evidence that
  the pin is dead. A3/M1 negatives remain unexplained; need runtime evidence,
  not another guessed pin change.
- Confirmation from fpSup source: `cs_stub_mo` = v25 = ColorButtonMenu OPEN and
  `cs_stub_mx` = v26 = CLOSE (`colshare.c:445-463`). So A3/M1 really did miss
  the menu lifecycle hooks, assuming the patched vtable is the live one.
- Remaining explicitly unverified literal: `0xC35A952C` in `library4.c` is the
  single `NO_EVIDENCE` gate; kept fpSup-exact by prior decision, not changed.
- Release unchanged: `package_release=MUST_STOP`; no package/flash/golden-write;
  rollback backups remain in `analysis/backups/`.

K.79 SITE-WORD FIX APPLIED OFFLINE + DIRECT A/B EVIDENCE FROM EXISTING TRIAL (29/11)
- User approved applying the K.78 fix and focusing on COLOR LUT selection.
- Backup before edit: `analysis/backups/PINNED_SOURCES_BEFORE_SITE_WORD_FIX_20261129.json`
  SHA256 0D2C9DD5EB9E3F583C0C75E3918D58417653566B49A4287E788D3265756DE4BF.
- `PINNED_SOURCES.json`: `address_gates` 127 -> 138 (11 new word gates listed in
  K.78). `word_allowlist` unchanged (58), matching the existing LVB precedent;
  gates now take precedence over the allowlist in `remap_source()`.
- `build_cols_lut4_conv_fpl.py`: new `verify_site_words()` parses the 16
  `case N: a = S_*; w = 0x...u;` lines plus their `S_*` defines in the generated
  `colshare.c` and requires every `(address, word)` pair to equal
  `cols_stock_words`. Called at the end of `prepare_cols_sources()`, so a future
  regression cannot reach a binary.
- Dry-run builder: all 19 checks PASS, `verdict=DRY_RUN_NO_WRITE`.
- Regenerated audit (`analysis/AUDIT_FPSUP_DIFF_20261129/`): only `colshare.c`
  changed from the previous audit, 65 -> 78 remap edits; all 16 `site()` words
  now match the fp L pins; the 2 extra edits are the `movw_of()` encoding bases,
  proven numerically insensitive to the remap (same Rd/opcode mask result).
- Offline clean build: `analysis/out_cols_site_word_fix_20261129/COLS.BIN`,
  21676 B, SHA256 0B4E33AC1B5D736271B5155533753C3EF377DCE3A11AA13DABF173366F83DF0D.
  Diff vs old staged `builds/fpl302_ui_stage/out/COLS.BIN`: 19 bytes in 9 literal
  slots (compiler pools the remaining constants); no other byte changed.
- Offline diagnostic build: `analysis/out_cols_site_word_fix_probe_20261129/COLS.BIN`,
  22820 B, SHA256 3D66FB9DEA8B40DFE591F982D5D4AC612C225609D13B3ADE9CD124A3E3A95C9F.
  This is BYTE-IDENTICAL to `other agent/fpSup-trial 87/COLS.BIN` (same hash),
  an already-tested build. That trial's card dump has `GUIB.TXT`, `GMOPNTXT`
  (`0xED000001`) and `GMCLSTXT` (`0xED000002`) with LOAD.LOG showing NO `0C`
  `L_REPAIRED` lines. Our earlier v3 diagnostic with the 11 WRONG words produced
  no new MO/MX markers. Same probe code, only the stock words differ => direct
  A/B evidence that the K.78 fix restores the v25/v26 menu lifecycle hooks.
  NOTE ON FILENAMES: the probe writes `\\fpSup\\LUT\\GMOPNTXT` / `GMCLSTXT`
  (no dot) because the path word for those two markers lacks the '.' nibble;
  earlier checks looked for `MOPN.TXT` / `MCLS.TXT` and were therefore negative
  even when the markers existed.
- Still NOT proven: `GUIE.TXT` / `GUIC.TXT` (the `cs_stub_mc` setter/cursor hook)
  are absent even in the corrected trial, and its catalogue still has
  `active=0`. So menu open/close now works, but a committed COLOR pick has not
  yet been shown to reach `library_pick()`.
- Card state observed read-only before any write: `E:/fpSup/COLS.BIN` is 32468 B,
  SHA256 1C06DBD2C7B68167FF572537B77F2F116CE4995AA3E06C18885D49F49F88D869,
  which matches NONE of our builds; `LOAD.LOG` is absent. DO NOT overwrite
  without explicit user approval and a fresh backup.
- Next user test (after approval + installing the clean fixed COLS.BIN): power
  cycle, LUT manager On, in the stock COLOR list commit `ZZ_RBSWA` with OK,
  close and reopen COLOR, then read AP0 key / catalogue `active`. No shutter
  needed for the selection check.
- Release unchanged: `package_release=MUST_STOP`; no package/flash/golden-write
  by assistant; only offline analysis and offline build outputs so far.

K.80 USER APPROVED FIXED COLS.BIN INSTALL ON CARD (29/11)
- Backup FIRST: `analysis/backups/COLS_BIN_CARD_BEFORE_SITE_WORD_FIX_20261129.bak`,
  32468 B, SHA256 1C06DBD2C7B68167FF572537B77F2F116CE4995AA3E06C18885D49F49F88D869
  (= the pre-write card file; backup hash verified identical to source).
- Only `E:/fpSup/COLS.BIN` was replaced, with the offline clean fixed build from
  `analysis/out_cols_site_word_fix_20261129/COLS.BIN`. Post-write card hash verified:
  SHA256 0B4E33AC1B5D736271B5155533753C3EF377DCE3A11AA13DABF173366F83DF0D,
  21676 B; source and card hashes identical.
- Untouched: `E:/fpSup/LUT4.BIN` SHA256 C59F92BC5AFC034EBED64AC38DADE42A32BE5A612293B606211E454E8C50237A,
  all cubes, UI files, LOADER.BIN, and the existing `GMOPNTXT` / `GMCLSTXT` markers.
- Camera must power-cycle once so the loader installs the fixed COLS.BIN; the
  next LOAD.LOG should show NO `0C` `L_REPAIRED` lines for the 16 COLOR sites.
- Pending USER TEST (no shutter): LUT manager On, open stock COLOR list, commit
  `ZZ_RBSWA` with OK, close and reopen COLOR. Assistant then reads AP0 key,
  catalogue `active`, and LOAD.LOG. `active` changing to the ZZ index is the
  first direct proof that a COLOR pick reaches `library_pick()`.
- Rollback: restore `analysis/backups/COLS_BIN_CARD_BEFORE_SITE_WORD_FIX_20261129.bak`.
- Release unchanged: `package_release=MUST_STOP`; no flash/package/golden-write.

K.81 FINAL PRE-FINALIZE AUDIT — NO FURTHER CODE CHANGE NEEDED (29/11)
- User asked to re-check for latent defects and fpSup fidelity before finalizing.
- `analysis/final_token_gate_audit_20261129.py`: every `0xXXXXXXXX` token whose
  count changes between any fpSup original and its regenerated staged source must
  be explained by a pinned `address_gate` (plus the documented `colshare.h`
  `C2F1A064` special case in `remap_source()`). Result: 0 unexplained changes,
  all 11 new site-word gates consumed, zero fp site words left in staged
  `colshare.c`. `verdict=PASS`.
- `analysis/test_site_word_guard_regression_20261129.py`: re-running
  `prepare_cols_sources()` with the PRE-FIX manifest is rejected with
  `site 0 (0xC0564A68) stock word 0xEB055F70 != pinned 0xEB0565FE`.
  `verdict=GUARD_WORKS` — the new guard demonstrably catches the original bug.
- Manifest hygiene: 138 gates all have `evidence`; statuses 119 REMAP, 18 SAME,
  1 NO_EVIDENCE (`C35A952C`, kept fpSup-exact by earlier decision); every SAME
  gate has `value == literal`.
- Binary fidelity: the installed COLS.BIN differs from the prior staged build in
  only 19 bytes / 9 literal slots. `llvm-objdump` of `build_records/cols.o`
  confirms the remaining two fixed words are formed by constant reuse
  (`MJ = MA1 + 0x1E`, `ENF = EN + 0x56`), so their absence as standalone `.word`
  literals is a compiler artefact, NOT a missing fix.
- Risk explicitly avoided: the card's `LUT4.BIN` (SHA C59F92BC..., 653248 B) has
  7 catalogue entries INCLUDING `ZZ_RBSWAP.cube`, while this repo's offline staged
  `LUT4.BIN` (SHA 29559DF4..., 650992 B) has only the 3 golden entries. Only
  COLS.BIN was installed; deploying the repo LUT4.BIN would delete the ZZ entry.
  The installed COLS.BIN is byte-identical (in its diagnostic form) to the build
  paired with this card LUT4 in trial 87, so the tested pairing is preserved.
- Conclusion: no further source/manifest/binary change identified; the remaining
  unknown is behavioural — whether a committed COLOR pick now reaches
  `library_pick()`. That requires the pending user OK-selection test.
- Release unchanged: `package_release=MUST_STOP`; no flash/package/golden-write;
  rollback backup retained.

K.82 USER OK-SELECTION TEST FAILED — PICK STILL NOT COMMITTED (29/11)
- User result after the K.80 fixed COLS.BIN install and power-cycle:
  "không được, khi đóng lại và mở ra thì vẫn trở về color off". In English:
  OK-selecting `ZZ_RBSWA` in the stock COLOR list did not survive close/reopen;
  the menu showed `color off` again. No shutter was needed/used for this check.
- Read-only card evidence after that test (no write by assistant):
  * `E:/fpSup/LOAD.LOG` mtime 14:55:46: `0A ... COLS.BIN 00000018`,
    `0A ... LUT4.BIN 0000000B`, `0D ... LUTROW STUB START`,
    `0D ... LUTROW OPEN FAIL`, `0A ... SUPMGR.BIN`, `0E 00000004 00000004`.
    There are NO `0C` / `L_REPAIRED` lines for COLOR sites, so the K.78/K.79
    site-word fix is confirmed active at runtime.
  * `LUTROW OPEN FAIL` is explained by the pre-existing disabled path:
    `LUTROW.BIN.DISABLED` exists, `LUTROW.BIN` is absent. It is not caused by
    the installed COLS.BIN.
  * AP0=`0xE0FFFF00` (`key=0xFF`, `sup=0xFF`, `lvb_cur=0`);
    AP1=`0xE1000002`; AP2=`0xE2000009`; AP3=`0xE3010000` (`row=0`);
    AP6/7/8=`0xE6000000`/`0xE7000000`/`0xE8000000`; AP4/5/9 missing.
    ALL present AP files have mtime 14:55:46, i.e. boot-time only. There is
    no fresh marker proving a new apply/pick ran during the user's menu test.
  * `E:/fpSup/LUT4.BIN` SHA256 is now
    `3FC6B7791E08629C4707ACC3B5459B1F53B3B89D0C1120CA7F44B79CE42EA587`
    (653248 B), mtime 14:55:44. Compared with the trial-87 file
    (`C59F92BC...`, same size) there are exactly 18 differing bytes:
    the catalogue checksum at `0x1B9F0..0x1B9F3` plus two bytes in each
    7 catalogue records. The record changes are the expected fpSup
    `library_init()` gamma migration (`user_gamma 7 -> 6`), not a pick.
  * Catalogue decode: `count=7 active=0 checksum=0xB5023DA4`. Entry [6] is
    `ZZ_RBSWAP.cube flags=0x0F color=6 gamma=1 amount=100 matrix=1`.
    `active=0` after the OK test: no completed `library_pick()`/`library_save()`
    was observed.
  * Diagnostic marker files `GUIE.TXT` / `GUIC.TXT` (setter probes) are still
    absent; `GMOPNTXT` / `GMCLSTXT` and AP0..AP8 are boot-time only. This
    means the menu lifecycle hooks work, but the setter/commit path is still
    unproven.
- Interpretation: the remaining failure is behavioural in the pick/commit path,
  not a new binary mismatch. Candidate stages still to separate by evidence:
  (1) `cs_stub_mc` setter hook not reached for the COLOR ITEM;
  (2) `L->changed` not set when OK is pressed;
  (3) `cs_closed()` -> `deliver()` -> `lc_on_pick()` -> `library_pick()` not
       called or rejected;
  (4) `sync()` not keeping the row after reopen. No source change is proven yet.
- fpSup source chain being audited (read-only): `cs_closed()` sets `pend_pick`
  only when `changed`; `deliver()` calls `lc_on_pick(key)`; `lc_on_pick()` calls
  `library_pick()` only when `want != h.active`; `library_pick()` writes the
  catalogue through `library_save()`; `sync()` defers while the menu is open
  and only keeps a row when `color_setting()==0xC` with `pend_pick` or
  `still_picked()`.
- S_MC evidence currently retained: fp L `0xC00739BC` is the `cmp sl,r6`
  inside setter function `0xC00738B0`; the fp L ITEM object is `0xC31AB9A8`
  from `D_SET1.DMP` structural evidence (`+0xC` -> vtable `0xC073B078`, whose
  descriptor text is `MenuItemColorMode`). A static literal scan alone shows
  no direct `0xC00738B0` literal in the firmware image; that absence is NOT
  treated as proof the vtable is dead (Bug #2 was retracted). Further tracing
  must use structural/dump evidence, not guessed addresses.
- Next action: offline-only re-audit of the S_MC / `changed` / `deliver()` path
  against fpSup, then decide whether a corrected diagnostic COLS.BIN install is
  needed. Any card write still requires explicit user approval and a fresh
  backup. Rollback remains
  `analysis/backups/COLS_BIN_CARD_BEFORE_SITE_WORD_FIX_20261129.bak`.
- Release unchanged: `package_release=MUST_STOP`; no package/flash/golden-write
  by assistant; no LUT4.BIN replacement (the card copy uniquely has 7 entries).

K.83 OFFLINE RE-AUDIT OF S_MC — MAPPING HOLDS, NO SOURCE CHANGE PROVEN (29/11)
- User asked for offline-only checking before any further card action. All work
  below is READ-ONLY: firmware image, dumps and existing build outputs only.
- `analysis/compare_mc_functions_20261129.py`: fp 5.02 setter `0xC0075BE8` and
  fp L 3.02 setter `0xC00738B0` have identical normalized instruction shape
  (83/83 instructions, site offset `0x10C` in both). The pinned site
  `0xC00739BC` is the same `cmp sl,r6` in the same setter body. This confirms
  COLS_SITE_MAP_FPL.md §2 row 6; the mapping is not a delta guess.
- `analysis/dump_mc_caller_and_item_20261129.py`: the one direct BL to the fp L
  setter is `0xC006526C` inside wrapper `0xC00651C8`; the setter takes `r0=this`.
  `D_SET1.DMP` (base `0xC31A0000`) confirms `0xC31AB9A8` is the COLOR item:
  `[ITEM+0xC]=0xC073B078`, whose descriptor text is `MenuItemColorMode`.
- `analysis/trace_wrapper_callers_20261129.py` and
  `analysis/find_setter_chain_callers_20261129.py`: the wrapper is reached by
  blue callers in the fp L GUI (`0xC0058198`, `0xC0058230`), and those are
  called from several real menu-building/setting functions including the large
  `0xC04AF5D0` UI setup routine. The setter chain is live UI code.
- Retraction/confirmation: earlier static scans finding ZERO literal
  references to `0xC00738B0`, `0xC00651C8`, `0xC0058198`/`0xC0058230` were
  methodologically incomplete (ARM BL encodes a relative target, not a 32-bit
  literal). This is NOT evidence of a dead vtable/setter, and Bug #2 stays
  retracted. No pin is changed on this basis.
- `cs_stub_mc` logic remains fpSup-exact: it compares `r4` to the remapped ITEM,
  sets `L->changed` only after `r6==0xC` and a real active-row change, and
  returns with Z=0 so the stock `beq` notifies the client. `cs_closed()` sets
  `pend_pick` only from `changed`; `deliver()` calls `lc_on_pick()`;
  `lc_on_pick()` calls `library_pick()` only for a different key; `library_pick()`
  alone writes the catalogue via `library_save()`. All of those are consistent
  with `active=0` after a failed test: no committed pick reached delivery.
- Conclusion: there is still NO offline-proven source/manifest/binary defect.
  The cheapest decisive evidence is a diagnostic COLS.BIN that records whether
  `cs_stub_mc` is entered, whether `r4==ITEM`, the setter enum `r6`, and whether
  the cursor/preview label 17 fires with a nonzero `L->active`.
- Recommended diagnostic (requires user approval before any card write):
  `analysis/out_cols_site_word_fix_probe_20261129/COLS.BIN`, SHA256
  `3D66FB9DEA8B40DFE591F982D5D4AC612C225609D13B3ADE9CD124A3E3A95C9F`,
  22820 B. It is byte-identical to the already-tested trial-87 probe and its
  probe-only diff was audited (`AUDIT_COLS_GUI_PROBE_PASS`, 7 marked hunks in
  colshare.c, LUT4 sources unchanged). It contains the K.78/K.79 site-word fix,
  so no `L_REPAIRED` regression is expected.
- Proposed readback after a user OK-press test: `LUT/GUIE.TXT`
  (`0xEA00_00ee`; bit 8 = `r4==ITEM`, low byte = setter enum), `LUT/GUIC.TXT`
  (`0xEB00_00active`), `LUT/GMOPNTXT`, `LUT/GMCLSTXT`, AP0 key/catalogue
  `active`, and LOAD.LOG. Absence of `GUIE.TXT` would prove the setter stub is
  not entered; presence with bit 8 clear would prove the ITEM compare is wrong;
  presence with `active=0` would isolate `changed`/`deliver()`/`library_pick()`.
- Rollback if approved/installed: back up current card `COLS.BIN`
  (`0B4E33AC...`) first; restore from that fresh backup afterwards. The older
  `1C06DBD2...` backup remains the rollback to the pre-site-word-fix state.
- Release unchanged: `package_release=MUST_STOP`; no flash/package/golden-write.

K.84 DIAGNOSTIC COLS.BIN INSTALLED WITH USER APPROVAL (29/11)
- User approved replacing only `E:/fpSup/COLS.BIN` with the audited
  GUIE/GUIC diagnostic probe.
- Script: `analysis/install_cols_guie_guic_probe_20261129.py`.
- Fresh rollback backup created first:
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUIE_GUIC_PROBE_20261129.bak`,
  21676 B, SHA256
  `0B4E33AC1B5D736271B5155533753C3EF377DCE3A11AA13DABF173366F83DF0D`.
  Verified byte-identical to the card build it replaced.
- Card now: `E:/fpSup/COLS.BIN`, 22820 B, SHA256
  `3D66FB9DEA8B40DFE591F982D5D4AC612C225609D13B3ADE9CD124A3E3A95C9F`
  (post-write verified). This is the probe built in
  `analysis/out_cols_site_word_fix_probe_20261129/COLS.BIN`.
- No LUT4.BIN, .cube, golden file, UI, AP file, marker file, package or camera
  setting was written by the assistant.
- Next required user action (camera operated by user): power-cycle, open COLOR,
  select `ZZ_RBSWA`, press OK, close and reopen COLOR, then report done. No
  shutter/shooting is needed. Assistant will read `LUT/GUIE.TXT`, `LUT/GUIC.TXT`,
  `LUT/GMOPNTXT`, `LUT/GMCLSTXT`, AP0/AP3, catalogue `active`, and LOAD.LOG.
- After readback, restore card COLS.BIN from the fresh K.84 backup before any
  further normal-state test. Older rollback `1C06DBD2...` remains untouched.
- Release unchanged: `package_release=MUST_STOP`; no flash/package/golden-write.

K.85 GUIE/GUIC READBACK — SETTER STUB NOT REACHED (29/11)
- User completed the power-cycle / OK / close-reopen test; assistant read the
  card read-only via `analysis/readback_cols_guie_guic_probe_20261129.py`.
- Card `COLS.BIN` still equals the probe (`3D66FB9D…95C9F`, 22820 B).
- `E:/fpSup/LUT/GUIE.TXT`: MISSING. `GUIC.TXT`: MISSING.
- `GMOPNTXT` = `0xED000001`, `GMCLSTXT` = `0xED000002`, both freshly written at
  card time `15:25:30` (after boot-time AP files at `15:25:08`). Therefore the
  ColorButtonMenu open and close vtable stubs DID run and the probe file-write
  helper works; only the setter stub did not fire.
- Interpretation: on this OK test the patched `cs_stub_mc` was never entered.
  The failure is BEFORE `L->changed` is set — not in `cs_closed()` → `deliver()`
  → `lc_on_pick()` → `library_pick()`/`library_save()`. This is why catalogue
  `active` stayed 0 and no LUT was committed.
- AP files unchanged from boot: AP0=`0xE0FFFF00`, AP1=`0xE1000002`,
  AP2=`0xE2000009`, AP3=`0xE3010000`, AP6/7/8=`0xE6/07/08000000`; AP4/5/9
  missing. `LUT4.BIN` hash unchanged (`3FC6B779…EA587`), `count=7 active=0`,
  and `LOAD.LOG` has no `0C` / `L_REPAIRED` line. `GUIB.TXT` is boot-time only.
- New offline caveat that changes how K.83 must be read:
  `analysis/find_all_mc_shape_sites_20261129.py` found 119 `cmp sl,r6` words in
  fp L; about 100 have the same normalized 83-instruction shape as fpSup's fp
  setter at the same `0x10C` offset, including the pinned `0xC00739BC`. Shape
  equality is therefore NOT a unique identity proof. The correct S_MC must be
  tied to the COLOR ITEM's descriptor/vtable (`0xC31AB9A8` → descriptor
  `0xC073B078` → vtable `0xC073B0B0`), not chosen by shape alone.
- No source/manifest change is made from this readback alone. Next step is
  offline-only: finish tracing that descriptor's vtable to the actual setter
  wrapper, then decide whether the probe needs a second ITEM/GUI→enum marker.
- Card is still on the diagnostic build. Do not leave it in normal use; restore
  from `analysis/backups/COLS_BIN_CARD_BEFORE_GUIE_GUIC_PROBE_20261129.bak`
  only with user approval. Release remains `package_release=MUST_STOP`.

K.86 V2 GUI PROBE BUILT + AUDITED OFFLINE (29/11)
- Offline-only follow-up after K.85. No card/camera/package write in K.86.
- `analysis/find_all_mc_shape_sites_20261129.py` proved the setter shape is
  NOT unique: 119 `cmp sl,r6` words, about 100 normalized shape matches.
  `analysis/trace_color_vtable_to_setter_fast_20261129.py` then corrected the
  descriptor function-list offsets (fp5 descriptor `0xC073D4FC` +`0x44`;
  fp L descriptor `0xC073B078` +`0x08`). Neither a direct BL/B nor a depth-4
  call-graph walk (`analysis/bfs_color_to_setter_20261129.py`) reached any
  setter-shaped function. Therefore the pinned setter cannot be claimed as the
  live COLOR setter from static shape/descriptor tracing alone; the runtime
  marker evidence stays decisive and no pin was changed.
- Built a second diagnostic-only COLS.BIN that keeps GUIE/GUIC/GMOPN/GMCLS and
  adds GUI-value markers at the GUI→enum stubs:
  `LUT/GUMA.TXT` = `0xEE00_00gui` from `cs_stub_ma`,
  `LUT/GUMJ.TXT` = `0xEE00_00gui` from `cs_stub_mj`.
- Script: `analysis/build_cols_gui_probe_v2_20261129.py`.
  Output: `analysis/out_cols_gui_probe_v2b_20261129/COLS.BIN`, 23252 B,
  SHA256 `E418CD39480DE0ECABBE2F58B8E376FE41C069A1764C1906CDCE61982C81DFE5`.
  The first output directory already held different bytes and the builder
  correctly refused to overwrite it; a fresh `v2b` directory was used instead.
- Audit: `analysis/audit_cols_gui_probe_v2_20261129.py` →
  `AUDIT_COLS_GUI_PROBE_PASS`, 0 failures, 9 marked hunks in `colshare.c`;
  LUT4 sources unchanged; report `AUDIT_COLS_GUI_PROBE_V2_20261129.json`.
- Decision table for the next user test:
  * GUMA/GUMJ absent → the GUI→enum stubs were not reached; OK did not enter
    the COLOR row mapping at all.
  * GUMA/GUMJ present but GUIE absent → GUI value registered, but the root
    setter stub was not invoked (wrong site or different UI path).
  * GUIE present with item bit clear → setter reached with a different ITEM.
  * GUIE present with enum `0xC` but GUIC `active=0` → setter reached, but
    `pend`/`changed`/`deliver()`/pick path failed.
- Installing this v2 probe on the card requires fresh user approval. If
  approved, first back up the current v1-probe COLS.BIN (`3D66FB9D…`) to a NEW
  backup name; keep the K.84 clean backup (`0B4E33AC…`) as final rollback.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.87 V2 GUI PROBE INSTALLED WITH USER APPROVAL (29/11)
- User approved replacing only `E:/fpSup/COLS.BIN` with the audited v2 probe.
- Script: `analysis/install_cols_gui_probe_v2_20261129.py`.
- Fresh rollback of the v1 probe created first:
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_V2_20261129.bak`,
  22820 B, SHA256 `3D66FB9DEA8B40DFE591F982D5D4AC612C225609D13B3ADE9CD124A3E3A95C9F`.
- Card now: `E:/fpSup/COLS.BIN`, 23252 B, SHA256
  `E418CD39480DE0ECABBE2F58B8E376FE41C069A1764C1906CDCE61982C81DFE5`
  (post-write verified).
- No LUT4.BIN, .cube, golden, UI, AP file, marker file, package or camera
  setting was written by the assistant.
- Next user action: power-cycle, open COLOR, select `ZZ_RBSWA`, press OK, close
  and reopen COLOR, then report done. No shutter/shooting needed. Assistant
  will read `GUIE.TXT`, `GUIC.TXT`, `GUMA.TXT`, `GUMJ.TXT`, `GMOPNTXT`,
  `GMCLSTXT`, AP0/AP3, catalogue `active`, and LOAD.LOG.
- Rollback order after readback: K.87 backup restores the v1 probe; K.84 backup
  (`0B4E33AC…`) restores the clean fixed build. Final target is the clean build.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.88 ROOT CAUSE FOUND BY ORDINAL CLUSTER MAPPING (29/11)
- V2 readback: `GUMA.TXT=0xEE000010` (GUI 16 = first COLOR row) and
  `GUMJ.TXT=0xEE000000` (later GUI 0 reset) were freshly written; `GUIE.TXT`
  and `GUIC.TXT` were still MISSING; catalogue `active` stayed 0. So the GUI→enum
  stub DID register a LUT row, but the pinned root setter stub was never
  entered; a later GUI→enum event then cleared `pend` and the UI returned to
  `color standard`. This matches the user's observation.
- New R1 evidence: `analysis/compare_setter_cluster_offset_20261129.py` shows
  the fp L setter cluster is an exact uniform ordinal copy of the fp5 cluster:
  105/105 starts, one constant delta `0x29C8`. fpSup's fp5 COLOR setter
  `0xC0075BE8` (site `0xC0075CF4`, used as the R1 source anchor) therefore maps
  by ordinal to fp L start `0xC0073220`, site **`0xC007332C`**. The current pin
  `0xC00739BC` is cluster index 80 and maps back to fp5 `0xC0076384`, a
  DIFFERENT setting — not COLOR. Shape equality at index 80 was a false match.
- This explains all prior runtime evidence: the patch was installed at the
  wrong one of ~100 identical setters, so `cs_stub_mc` could never run.
- No pin/manifest/card change is made in K.88 itself. Next: build an offline
  diagnostic-only COLS.BIN with S_MC = `0xC007332C`, keep all GUI markers,
  audit it, then ask user approval before replacing the card COLS.BIN.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.89 V3 DIAGNOSTIC BUILT + AUDITED OFFLINE (29/11)
- Built with `analysis/build_cols_gui_probe_v3_20261129.py`. The real manifest
  was NOT modified: `wrapped_prepare()` deep-copies it in memory and changes
  only the S_MC address gate (`C0075CF4`: `C00739BC` → `C007332C`) and the
  matching `cols_stock_words` row (word stays verified `E15A0006`). It also
  asserts that the fp L image really has `E15A0006` at `0xC007332C`.
- The first output directory `out_cols_gui_probe_v3_20261129` already held
  different bytes; the builder correctly refused to overwrite. Fresh output:
  `analysis/out_cols_gui_probe_v3b_20261129/COLS.BIN`, 23252 B, SHA256
  `0DEFBA7167BE6487A7126C82B021B20149139DA3071418F18C943DEF28296B48`.
  `LUT4.BIN` is byte-identical to v2 (`29559DF4…C1B87C89`).
- Binary diff v2 → v3 is only 6 bytes / 3 words:
  `0x1D60` and `0x2428`: `C00739BC` → `C007332C`;
  `0x2484`: BL target `03F8C67C` → `03F8CD0C` (the new stub site).
  All GUI markers and fpSup decision anchors are unchanged.
- Audit: `analysis/audit_cols_gui_probe_v3_20261129.py` →
  `AUDIT_COLS_GUI_PROBE_PASS`, 0 failures, 10 marked hunks in `colshare.c`;
  report `AUDIT_COLS_GUI_PROBE_V3_20261129.json`.
- No card/camera/package/golden write. Installing requires fresh user approval;
  if approved, first back up the current v2 COLS.BIN (`E418CD39…`) to a NEW
  backup name, then install `0DEFBA71…` and verify post-write SHA256.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.90 V3 GUI PROBE INSTALLED WITH USER APPROVAL (29/11)
- User approved replacing only `E:/fpSup/COLS.BIN` with the audited v3 probe.
- Script: `analysis/install_cols_gui_probe_v3_20261129.py`.
- Fresh rollback of the v2 probe created first:
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_V3_20261129.bak`,
  23252 B, SHA256 `E418CD39480DE0ECABBE2F58B8E376FE41C069A1764C1906CDCE61982C81DFE5`.
- Card now: `E:/fpSup/COLS.BIN`, 23252 B, SHA256
  `0DEFBA7167BE6487A7126C82B021B20149139DA3071418F18C943DEF28296B48`
  (post-write verified).
- No LUT4.BIN, .cube, golden, UI, AP file, marker file, package or camera
  setting was written by the assistant.
- Next user action: power-cycle, open COLOR, select `ZZ_RBSWA`, press OK, close
  and reopen COLOR, then report done. No shutter/shooting needed. Assistant
  will read `GUIE.TXT`, `GUIC.TXT`, `GUMA.TXT`, `GUMJ.TXT`, `GMOPNTXT`,
  `GMCLSTXT`, AP0/AP3, catalogue `active`, and LOAD.LOG.
- Rollback order after readback: K.90 backup → v2 probe; K.87 backup → v1 probe;
  K.84 backup (`0B4E33AC…`) → clean fixed build. Final target is the clean build.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.91 V3 READBACK: SETTER NOW REACHED, BUT NEW ENUM IS 0 (29/11)
- Card remained v3 (`0DEFBA71…`); user repeated power-cycle → COLOR →
  `ZZ_RBSWA` → OK → close/reopen; still returned to `color standard`.
- Fresh markers at 15:53:24..26:
  `GUIE.TXT=0xEA000100` → the corrected S_MC stub WAS invoked, `r4 == ITEM`,
  but the setter's new enum `r6 = 0x00` (not fpSup's OFF enum `0xC`).
  `GUIC.TXT` is still MISSING, so the `r6 == 0xC` branch never ran and neither
  `active` nor `changed` was set.
  `GUMA.TXT=GUMJ.TXT=0xEE000010` → GUI value 16 did reach both GUI→enum stubs.
  `GMOPNTXT/GMCLSTXT` fresh; AP0/AP3 still boot-time only; AP3 `row=0`;
  catalogue `active=0`; no `0C`/`L_REPAIRED` in LOAD.LOG.
- R1 interpretation from `colshare.c:229..252, 273..295, 1124..1142`:
  GUI 16 should be translated through `L->guitab` to enum `0xC`; `cs_stub_mc`
  then maps that to a LUT row. Seeing `r6=0` means the GUI→enum lookup returned
  the stock default instead of our patched table entry. The prime suspect is
  the getter count patch `S_GCNT` (`0xC06BE328`): stock word `E3A02010` (16)
  must become `E3A0201C` (CS_GUI_N = 28) for the lookup to reach GUI 16..27.
  fp L ROM confirms the stock word at that exact pinned address.
- No pin/manifest/card change in K.91. Next: offline diagnostic-only v4 that
  marks the live `S_GCNT` word and records whether `r6==0xC` ever occurred
  (separate files, so mode-7 overwrite cannot hide an earlier 0xC).
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.92 V4 DIAGNOSTIC BUILT + AUDITED OFFLINE (29/11)
- Built `analysis/build_cols_gui_probe_v4_20261129.py` on top of v3. It adds
  only diagnostic file writes; the in-memory manifest override for S_MC stays
  exactly as in K.89 and the real pin file was not touched.
- New marker files:
  `LUT/GSCT.TXT` = `0xF000_00xx`, the low byte of live word at `0xC06BE328`
    (`0x10` = stock count 16, `0x1C` = fpSup `CS_GUI_N` 28);
  `LUT/GE0C.TXT` = `0xF100_cccc_0C` when setter enum was `0xC`;
  `LUT/GE00.TXT` = `0xF100_cccc_00` when setter enum was `0`;
  `LUT/GENO.TXT` = `0xF200_cccc_ee` for any other enum.
  (`cccc` = `L->changed`, `ee` = enum.) Separate files prevent mode-7 overwrite
  from hiding an earlier `0xC`.
- Output: `analysis/out_cols_gui_probe_v4_20261129/COLS.BIN`, 24196 B, SHA256
  `FB037F4C481745B264F6B74289AC85AE325B42474E3EE1C8B8E87580657B95F8`.
  `LUT4.BIN` remains byte-identical (`29559DF4…C1B87C89`).
- Two build attempts failed before success and wrote no usable COLS.BIN:
  first had single-escaped `\n` in inline asm (compile error), second had
  double-escaped trailing newline (C string concatenation error). Both were
  repaired in the diagnostic script; final Python compile, audit and build all
  pass. No card was touched by either failed attempt.
- Audit: `analysis/audit_cols_gui_probe_v4_20261129.py` →
  `AUDIT_COLS_GUI_PROBE_PASS`, 0 failures, 10 marked hunks in `colshare.c`;
  report `AUDIT_COLS_GUI_PROBE_V4_20261129.json`.
- Installing requires fresh user approval; if approved, first back up the
  current v3 COLS.BIN (`0DEFBA71…`) to a NEW backup name, then install
  `FB037F4C…` and verify post-write SHA256.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.93 V4 GUI PROBE INSTALLED WITH USER APPROVAL (29/11)
- User approved replacing only `E:/fpSup/COLS.BIN` with the audited v4 probe.
- Script: `analysis/install_cols_gui_probe_v4_20261129.py`.
- Fresh rollback of the v3 probe created first:
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_V4_20261129.bak`,
  23252 B, SHA256 `0DEFBA7167BE6487A7126C82B021B20149139DA3071418F18C943DEF28296B48`.
- Card now: `E:/fpSup/COLS.BIN`, 24196 B, SHA256
  `FB037F4C481745B264F6B74289AC85AE325B42474E3EE1C8B8E87580657B95F8`
  (post-write verified).
- No LUT4.BIN, .cube, golden, UI, AP file, marker file, package or camera
  setting was written by the assistant.
- Next user action: power-cycle, open COLOR, select `ZZ_RBSWA`, press OK, close
  and reopen COLOR, then report done. No shutter/shooting needed. Assistant
  will read `GSCT.TXT`, `GE0C.TXT`, `GE00.TXT`, `GENO.TXT` plus the existing v3
  markers, AP0/AP3, catalogue `active`, and LOAD.LOG.
- Rollback order after readback: K.93 backup → v3 probe; K.90 backup → v2 probe;
  K.87 backup → v1 probe; K.84 backup (`0B4E33AC…`) → clean fixed build.
  Final target is the clean build.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.94 USER INSTRUCTIONS ISSUED FOR V4 READBACK (29/11)
- User was told to power-cycle, open COLOR, select `ZZ_RBSWA`, press OK, close
  and reopen COLOR, then report `xong`; no shutter/shooting required.
- Pending readback: GSCT/GE0C/GE00/GENO plus existing v3 markers, AP0/AP3,
  catalogue `active`, and LOAD.LOG.
- A background read-only trace completed: fp5 COLOR vtable `0xC073D4FC` and
  fp L vtable `0xC073B078` both expose 117 setters / 113 wrappers with matching
  ordinal layout. This independently reinforces K.88's ordinal site mapping;
  it is static evidence only and does not replace the pending v4 runtime read.
- No card/camera write in K.94.



K.95 V4 READBACK + ROOT-CAUSE NARROWING (29/11)
- Readback after the v4 test (user: "xong"; assistant self-read on card):
  * COLS.BIN = `FB037F4C…` (24196 B, v4) - post-write verified install.
  * GSCT.TXT = `0xF000001C` -> live word at pinned S_GCNT relocated site
    `0xC06BE328` = `0x1C` = CS_GUI_N(28) -> THE GUI-TABLE FIX IS LIVE AND EFFECTIVE.
    (fp Sup full src keeps S_GCNT `0xC06C07D8`; the staged fp L build relocated it
    to `0xC06BE328` and patched to `0xE3A0201C`; live value confirms the patch.)
  * GUIE.TXT = `0xEA000100` -> item_hit=True, enum=0x00 (fresh 16:02:52).
  * GUIC.TXT MISSING -> the `r6==0xC` apply/root branch never taken.
  * GUMA.TXT = GUMJ.TXT = `0xEE000010` -> GUI->enum stubs received gui=0x10.
  * GE0C.TXT MISSING (enum never 0xC); GE00.TXT = `0xF1000000` (r6==0 branch taken,
    changed=0, enum=0); GENO.TXT = `0xF2000000`.
  * AP0 lvb_cur=0; AP3 row=0; catalogue active=0; no `0C`/`L_REPAIRED` in LOAD.LOG.
- Interpretation: with the GUI-table fix now PROVEN live (0x1C), the picker DID reach
  the patched setter (item hit) and the GUI->enum stubs DID see gui=0x10, yet the value
  reaching the setter r6 was 0 (never 0xC). Setter tail: r2 (new row) computed from
  pend, `cmp r6,#0xC; movne r2,#0`, then `cmp r2,r0; beq 9f` -> defer to stock
  (`cmp sl,r6; bx lr`) with sl==r6==0 -> no-op -> back to standard. The defer path was
  taken and the bogus enum (0) made the stock continuation a no-op.
- Conclusion so far: NOT the GUI table count; NOT the S_MC pin; the GUI->enum computation
  is the remaining suspect (bound check `gui < n+16` vs context check `lr == QS marker`).
- Next: build diagnostic v5 that writes the GUI->enum COMPUTED enum (packed with gui) to
  GUMJ.TXT from the shared stub tail, before the QS context short-circuit zeroes it.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.96 V5 COMPUTED-ENUM DIAGNOSTIC BUILT + AUDITED OFFLINE (29/11)
- Fixed the generated v5 builder before compile. The injection anchor is now the
  relocated QS marker line `"3: ldr     ip, =0xC057D9D4u\n"` in the staged fp L
  colshare.c, and the probe is inserted BEFORE `cmp lr, ip`. This matters: putting
  the probe between `cmp` and `moveq` would destroy the condition flags and alter
  stock behaviour. Earlier generated text also had single-escaped `\n` inside C
  string literals; that was corrected to literal backslash-n for the inline asm.
- v5 marker: GUMJ.TXT = `0xEE000000 | gui | computed_enum<<8`. The existing
  entry-probe write to GUMJ.TXT is overwritten later by this richer value, so the
  final file shows both the GUI value and the computed enum before the QS zeroing.
  All other v3/v4 markers remain unchanged.
- Audit: `analysis/audit_cols_gui_probe_v5_20261129.py` ->
  `AUDIT_COLS_GUI_PROBE_V5_PASS`, 0 failures, 11 marked hunks in `colshare.c`;
  report `analysis/AUDIT_COLS_GUI_PROBE_V5_20261129.json`. LUT4 sources are
  byte-identical to the plain staged build.
- Build: `analysis/out_cols_gui_probe_v5_20261129/COLS.BIN`, 24428 B, SHA256
  `51C6F1DEF9128BE6FF0FBEF3A56426704C92F1CBF59DD753D4DC14D3F23298DA`.
  `LUT4.BIN` remains `29559DF4...C1B87C89`. `runtime_proof=NO_EVIDENCE`,
  `package_release=MUST_STOP`.
- Prepared but NOT RUN: `analysis/install_cols_gui_probe_v5_20261129.py`
  (expects current card v4 `FB037F4C...`, backs it up to
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_V5_20261129.bak`, installs v5,
  verifies hash) and `analysis/readback_cols_gui_probe_v5_20261129.py`
  (read-only, decodes packed GUMJ.TXT). Both require fresh user approval before
  the installer may be run. No card/camera/package/golden write in K.96.
- Expected interpretation after install/test: if GUMJ shows `computed_enum=0x00`,
  the QS context check is zeroing it; if it shows `0x02` for gui 0x10, the
  `gui-14` computation is the cause and the setter correctly rejects enum != 0xC.

K.97 V5 GUI PROBE INSTALLED WITH USER APPROVAL (29/11)
- User explicitly approved "Cài v5 (Recommended)".
- Script: `analysis/install_cols_gui_probe_v5_20261129.py`.
- Fresh rollback of the v4 probe created first:
  `analysis/backups/COLS_BIN_CARD_BEFORE_GUI_PROBE_V5_20261129.bak`,
  24196 B, SHA256 `FB037F4C481745B264F6B74289AC85AE325B42474E3EE1C8B8E87580657B95F8`.
- Card now: `E:/fpSup/COLS.BIN`, 24428 B, SHA256
  `51C6F1DEF9128BE6FF0FBEF3A56426704C92F1CBF59DD753D4DC14D3F23298DA`
  (post-write verified).
- No LUT4.BIN, .cube, golden, UI, AP file, marker file, package or camera
  setting was written by the assistant.
- Next user action: power-cycle, open COLOR, select `ZZ_RBSWA`, press OK, close
  and reopen COLOR, then report `xong`. No shutter/shooting needed. Assistant
  will run `analysis/readback_cols_gui_probe_v5_20261129.py` (read-only) and decode
  packed `GUMJ.TXT` as `gui | computed_enum<<8`.
- Rollback order after readback: K.97 backup -> v4 probe; K.93 backup -> v3;
  K.90 backup -> v2; K.87 backup -> v1; K.84 backup (`0B4E33AC...`) -> clean.
  Final target remains the clean build.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.98 V5 HANG + IMMEDIATE CLEAN ROLLBACK (29/11)
- User reported: "máy treo sau khi bấm nút color" after installing v5. User was told to
  power off first; no further camera operation was requested while hung.
- Offline code review found a real v5 bug: inside the computed-enum probe,
  `ldr r2, =0xEE000000` overwrote the computed enum before `probe_asm`. Since
  `probe_asm` saves/restores r2 to its value AT CALL TIME, r2 came back as
  0xEE000000 instead of the enum; the later `str r2, [r3, #12]` could store a
  bogus enum. v5 is therefore UNSAFE/DEPRECATED and must not be reinstalled.
  This is independent of the exact hang mechanism; R1 does not claim the hang is
  fully explained by this bug alone.
- User explicitly approved "Khôi phục sạch (Recommended)".
- Script: `analysis/restore_cols_clean_after_v5_hang_20261129.py`.
- Fresh backup of the hung v5 card build created first:
  `analysis/backups/COLS_BIN_CARD_BEFORE_CLEAN_RESTORE_AFTER_V5_HANG_20261129.bak`,
  24428 B, SHA256 `51C6F1DEF9128BE6FF0FBEF3A56426704C92F1CBF59DD753D4DC14D3F23298DA`.
- Card now: `E:/fpSup/COLS.BIN`, 21676 B, SHA256
  `0B4E33AC1B5D736271B5155533753C3EF377DCE3A11AA13DABF173366F83DF0D`
  (post-rollback verified) = the known-good clean fixed build from K.84.
- No LUT4.BIN, .cube, golden, UI, AP file, marker file, package or camera
  setting was written by the assistant.
- Next user action: power-cycle once and confirm COLOR opens without hanging.
  No shutter/shooting needed. Assistant will not write anything further without
  fresh approval.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.99 USER CLOSED THE DIAGNOSTIC SESSION AFTER CLEAN ROLLBACK (29/11)
- User said: "nếu quay về bản trước thì không cần test nữa". Interpreted as: the
  clean rollback is the final state for this session; no further COLOR test,
  no v6 diagnostic build/install, and no additional card write is requested.
- Card remains at the verified clean build `0B4E33AC...` (21676 B) from K.98.
- v5 is deprecated/unsafe and must not be reinstalled. All rollback backups are
  preserved under `analysis/backups/`; latest ones are K.97 (v4) and K.98 (v5).
- No camera operation, package, flash, golden write or LUT4 change was performed.
- `package_release=MUST_STOP` remains unchanged. Any future diagnostic requires
  a fresh explicit user request and approval before any card write.

K.100 FP SUP R1 RECHECK: HOW IT MAKES A COLOR ROW VISIBLE (29/11)
- User asked to re-check fpSup itself. Evidence read directly from
  `analysis/_fpSup_full_src/fpSup/colshare/colshare.c` and `DESIGN.md`:
  * `DESIGN.md:109` - "每一列在原廠眼中都是 OFF(0xC) + active" (every added row
    is seen by stock as OFF(0xC) plus the active index).
  * `colshare.c:1124..1125` - the published `guitab` copies the 16 stock entries,
    then for GUI 16..27 sets the ENUM field to `0xCu` and the GUI field to g.
    So fpSup explicitly publishes every added COLOR row as stock enum 0xC.
  * `colshare.c:288` - setter stub accepts a row only when `r6 == 0xC`;
    `r2 = pend-1` otherwise forced to 0 (no row).
  * `colshare.c:841` - `sync()` sets `active` only while `color_setting() == 0xCu`;
    `colshare.c:439` - effect getter also gates on `r7 == 0xC`.
  * `colshare.c:238..251` - the GUI->enum stubs compute `pend = gui - 14` for
    GUI >= 16 and store it at `L+12`. They do NOT produce the setter enum.
    This explains the earlier GUMA/GUMJ=0x10 evidence: GUI 16 -> pend 2 (row 1),
    while the setter's r6 must independently be 0xC.
- Runtime evidence from K.95: on our fp L camera the setter stub was reached
  (GUIE item_hit) but r6 was 0x00, never 0xC. Therefore the R1 hypothesis is:
  fp L's stock "standard/OFF" enum may be 0, not fpSup's 0xC. This is NOT yet
  confirmed; a separate read-only ROM/stock check is running. No code changed
  and no card write in K.100.
- If confirmed, the minimal semantic port is to replace all four fpSup `0xC`
  OFF-enum literals (`guitab` enum field, `cmp r6`, `cmp r7`, `color_setting()`)
  with the fp L value, not to guess a new site or add more file probes.
- Release remains `package_release=MUST_STOP`; no flash/package/golden-write.

K.101 R1 CONFIRMED: FP L STANDARD ENUM = 0, OFF ENUM = 0xC (29/11)
- Read-only ROM/source check completed. fp L stock COLOR has TWO distinct values:
  standard = `0`, Off = `0xC`. `OFF_COLOR 0x12C` is only the bank offset holding
  the enum, not the enum itself.
- Direct fp L ROM evidence: stock GUI table at `0xC2E50F34` has pair
  (enum=0, gui=0); pair at `0xC2E50FAC` is (enum=0xC, gui=0xF). Disassembly at
  `analysis/disasm_gui_enum_helper_20261129.out:53-65` confirms the helper returns
  the stored enum and defaults to 0.
- Dump evidence `DUMP_R1_ANALYSIS_20261127.md:54-67`: with Color Mode=Off,
  SET_SEL byte=0, bank A +0x12C = 0x0C, bank B +0x12C = 0x00. So
  `color_setting()` on fp L returns 0xC in Off and 0 in standard.
- Runtime evidence K.95: setter stub reached with r6=0 (standard), never 0xC;
  `GE00.TXT` proves the r6==0 branch, `GE0C.TXT` missing. Stock site
  `0xC007332C` is only `cmp sl, r6`; the `cmp r6,#0xC` check is fpSup's inject.
- Conclusion: fpSup's `0xC` gates are correct for fp5 but wrong for this fp L
  port. The fp L semantic equivalent of "our rows are the stock plain mode" is
  enum `0`. No address/site change is implicated.
- Planned minimal port (offline only at this point): replace the fpSup OFF-enum
  literals with `0` in `guitab` publish, setter gate, effect gate,
  `color_setting()` gate, and the `cs_stub_mb` compare that highlights the active
  row. No card write in K.101.

K.102 SECOND R1 GAP: THE OFF PAIR INDEX MUST MOVE FROM 15 TO 0 (29/11)
- Re-reading fpSup `colshare.c` shows `0xC` is not only a compare value. Index 15
  of the copied stock GUI table is the stock Off entry (ROM pair at fp L
  `C2E50FAC` = enum 0xC, gui 0xF). fpSup reorders THAT pair when a row is picked:
  * `colshare.c:295`: setter writes `O_GUITAB + 15*8 + 4` (gui of pair 15).
  * `colshare.c:864-867`: `sync()` writes `L->guitab[2*15+1]` then refills
    GUI slots 15..27.
  * `colshare.c:259`: `cs_stub_mb` compares the getter result with 15 and adds
    `active + 15` to show the active row's GUI.
- Direct ROM helper disassembly (`disasm_gui_enum_helper_20261129.out:78-108`)
  iterates pairs from index 0 upward and returns the FIRST matching GUI's enum.
  Therefore simply changing the published enum to 0 while leaving the reorder at
  pair 15 would create a stale duplicate GUI 16 at pair 15 (enum 0xC). The helper
  would find it before our enum-0 row and the setter would see 0xC again.
- Correct fp L semantic port = seven literal changes, all tied to the two R1
  facts (standard enum 0 at stock GUI/pair 0; Off enum 0xC at pair 15):
  1 published row enum `0xC -> 0`; 2 setter gate `r6,#0xC -> #0`; 3 effect gate
  `r7,#0xC -> #0`; 4 `color_setting()==0xC -> ==0`; 5 mb compare `#15 -> #0`;
  6 setter pair index `15*8+4 -> 0*8+4`; 7 sync pair index `2*15+1 -> 2*0+1`.
  The GUI base 15 and `add/sub r2,#15` stay: added rows still live in GUI slots
  15..27; only the enum ownership moves from pair 15 to pair 0.
- The functional builder must also carry the already-proven K.88 site pin
  (`S_MC C0075CF4 -> C007332C`); the base manifest still has the old pin. No
  diagnostic markers or file probes are added. No card write in K.102.

K.103 THIRD R1 GAP: ACTIVE=0 MUST MAP TO STOCK GUI 0, NOT GUI 15 (29/11)
- Offline walkthrough of the seven-edit draft found one more semantic difference.
  fpSup computes `first = 15 + active` (setter `add r2,r2,#15`, sync
  `u32 first = 15u + active`) because GUI 15 is stock Off. On fp L, GUI 0 is stock
  standard. When no row is active, enum 0 must resolve to GUI 0; GUI 15 is only
  the first added-row slot.
- Required fp L form:
  * setter: `cmp r2,#0; addne r2,r2,#15` before the table write, and
    `cmp r2,#0; subne r2,r2,#15` afterwards (otherwise active 0 underflows when
    restoring the row index for the root write);
  * `sync()`: `u32 first = active ? 15u + active : 0u;`.
  The loop still fills GUI slots 15..27, excluding `first` only when active > 0.
- `cs_stub_mb`'s `addne r0,r1,#15` is already conditional on active != 0, so it
  needs no further edit: with active 0 the stock helper now returns GUI 0.
- The first offline build (`8A0D04E2...`) is superseded and must not be installed.
  A corrected ten-edit build was built as `0572E3B1...` but the behavioural
  simulation then found another overflow, so it is also superseded.

K.104 FOURTH R1 GAP: THE GUI-SLOT LOOP MUST START AT 16 WHEN ACTIVE=0 (29/11)
- Offline simulation of the ten-edit build exposed an out-of-bounds write:
  `sync()`'s loop `for (g = 15; g < 28; g++)` writes 13 GUI values into the 12
  entry slots 16..27 when `first = 0` is outside 15..27. The same issue exists in
  the setter's `mov ip,#15` loop start.
- Correct sets (always 12 writes):
  * active = 0: owner pair 0 holds GUI 0; entries 16..27 hold GUI 16..27.
  * active > 0: owner pair 0 holds GUI 15+active; entries 16..27 hold
    `{15..27} \ {15+active}` (GUI 15 remains the first added row's alias).
- Therefore two more literal edits are required:
  * setter `mov ip,#15` -> `cmp r2,#0; moveq ip,#16; movne ip,#15`;
  * `sync()` `for (u32 g = 15u; ...)` -> `for (u32 g = active ? 15u : 16u; ...)`.
- Total complete port = twelve literal edits. Both earlier builds
  (`8A0D04E2...`, `0572E3B1...`) are superseded and must not be installed.
  No card write in K.104.

K.105 OFFLINE AUDIT + SIMULATION + FINAL CANDIDATE (29/11)
- `analysis/audit_cols_off_enum_zero_fix_20261129.py` PASS:
  `AUDIT_OFF_ENUM_ZERO_FIX_PASS`, 0 failures, 12 marked literal edits vs the
  K.88-corrected staged base; every other COLS file and all LUT4 sources are
  byte-identical; no v4/v5 diagnostic marker survived; `S_MC=0xC007332C`.
- `analysis/offline_sim_cols_off_enum_zero_v3_20261129.py` PASS:
  `OFFLINE_SIM_OFF_ENUM_ZERO_V3_PASS`, 16/16 checks. It models fp L stock GUI
  pairs, the first-match GUI helper, GUI 15 = stock Off (0xC), added rows at
  GUI 16..27, the active row, re-pick, clear-back-to-standard, and row 12.
  The earlier ten-edit candidate failed this simulation with a 13-into-12 slot
  overflow; the twelve-edit candidate passes.
- Final offline candidate (NOT installed):
  `analysis/out_cols_off_enum_zero_fix_v3_20261129/COLS.BIN`,
  21516 B, SHA256
  `ACBE4C8019D9E3002FCA0E4BA89BA54D959FB9BC55AEF93500CE393B7CF5960B`.
  Object disassembly confirms the compiled setter contains
  `cmp r2,#0 / addne r2,r2,#15`, the loop start `moveq r12,#16 / movne r12,#15`,
  and `cmp r2,#0 / subne r2,r2,#15`; `cmp r6,#0` is present.
  Built LUT4 is byte-identical to the known fixed staged build
  `29559DF4...C1B87C89` (650992 B).
- Card was only read, never written: `E:/fpSup/COLS.BIN` remains the clean
  rollback build `0B4E33AC...F83DF0D` (21676 B). `E:/fpSup/LUT4.BIN` remains
  the camera-migrated `3FC6B779...42EA587` (653248 B); installing this fix must
  replace ONLY `COLS.BIN`, not LUT4, cube, golden, UI, AP or marker files.
- `package_release=MUST_STOP` unchanged. Await explicit user approval before any
  card write; after install, the proof is a controlled COLOR menu check that a
  LUT row stays selected instead of returning to `standard`. Visible JPG proof
  is still a separate later gate.

K.106 USER APPROVED INSTALL OF OFF-ENUM-ZERO-FIX V3 (29/11)
- User wrote "Cho phép" twice. Interpreted as explicit approval for the
  narrowly scoped card write described in K.105: back up the clean COLS.BIN,
  install ONLY `ACBE4C80...` COLS.BIN, verify hash, then let the user test COLOR.
- Installer script: `analysis/install_cols_off_enum_zero_fix_v3_20261129.py`.
- Pre-install card gate: `E:/fpSup/COLS.BIN` must still be `0B4E33AC...`
  (21676 B). Source must be `ACBE4C80...` (21516 B). Audit and simulation
  reports must both be PASS. If any gate fails, the script aborts before write.
- Rollback script prepared: `analysis/restore_cols_clean_after_off_enum_zero_fix_v3_20261129.py`
  (restores the clean `0B4E33AC...` from the new pre-install backup).
- No LUT4.BIN, cube, golden, UI, AP, marker, package or camera write is in scope.

K.107 OFF-ENUM-ZERO-FIX V3 INSTALLED (29/11)
- Installer: `analysis/install_cols_off_enum_zero_fix_v3_20261129.py`. All
  pre-install gates passed: audit PASS, simulation PASS, card COLS was clean
  `0B4E33AC...`, source was `ACBE4C80...`, card LUT4 was the camera-migrated
  `3FC6B779...` hash.
- Fresh backup created and verified before write:
  `analysis/backups/COLS_BIN_CARD_BEFORE_OFF_ENUM_ZERO_FIX_V3_20261129.bak`,
  21676 B, SHA256 `0B4E33AC1B5D736271B5155533753C3EF377DCE3A11AA13DABF173366F83DF0D`.
- Card after write (independently re-read): `E:/fpSup/COLS.BIN`, 21516 B,
  SHA256 `ACBE4C8019D9E3002FCA0E4BA89BA54D959FB9BC55AEF93500CE393B7CF5960B`.
- `E:/fpSup/LUT4.BIN` remained `3FC6B7791E08629C4707ACC3B5459B1F53B3B89D0C1120CA7F44B79CE42EA587`
  (653248 B); no cube/golden/UI/AP/marker/package/camera write occurred.
- Rollback is ready: `analysis/restore_cols_clean_after_off_enum_zero_fix_v3_20261129.py`
  (restores `0B4E33AC...` from the pre-install backup). Do not use the older v5
  rollback chain for this build.
- User action: power-cycle once if needed, open COLOR, select a LUT row, close
  and reopen COLOR. Report whether the row stays selected instead of returning
  to `color standard`. No shutter/shooting needed for this menu check.
- `package_release=MUST_STOP` unchanged; visible OFF-vs-LUT JPG proof is still
  required before any package/release action.

K.108 USER RESULT: ROW RETAINED, BUT STOCK COLOR MODES COLLAPSE (29/11)
- User reported: `đã giữ row nhưng có 1 vấn đề: mọi color từ standard đến fov yellow đều cho màu giống nhau, chỉ monotone và monochrome cho màu khác`.
- Good news: the retained row confirms the enum-0 GUI/table ownership fix is
  active; the original "does not pick" bug is solved at the menu level.
- New defect: aliasing added rows to enum 0 also affects the stock normal-color
  family. Only `monotone` / `monochrome` still render differently, so enum 0 is
  likely a shared normal-color family selector, not a unique `standard` mode.
- Read-only checks performed (no card write):
  * `FPL_V302.bin.main.bin` GUI table at `0xC2E50F34` has enum 0 only at pair 0
    and GUI 0; pairs 1..15 hold distinct enums 1..0xC. This does NOT by itself
    explain the shared rendering, so the collapse must happen downstream in the
    color-effect/root-record path.
  * `E:/fpSup/LOAD.LOG` tail: `0A ... COLS.BIN 00000018`, `0A ... LUT4.BIN 0000000B`,
    `0D ... LUTROW STUB START`, `0D ... LUTROW OPEN FAIL`, `0A ... SUPMGR.BIN`,
    `0E 00000004 00000004`. No `0C`/`L_REPAIRED` lines.
  * Fresh AP files at 17:15:24/17:15:06: `AP0=0xE0FFFF00`, `AP1=0xE1000002`,
    `AP2=0xE2000009`, `AP3=0xE3010000` (row=0), `AP6/7/8=0`, `AP9=0x060000E9`.
- R1 investigation launched (read-only): source/ROM evidence for which root
  words are shared by the normal-color family and which enum is safe to alias.
- No file/card/camera/package write in K.108. Card COLS.BIN remains the v3 fix
  `ACBE4C80...`; clean rollback remains available. `package_release=MUST_STOP`.

K.109 WORKING HYPOTHESIS: HYBRID OFF-ENUM FIX (29/11)
- Re-reading K.91/K.95 changes the interpretation. The v4 diagnostic ALREADY
  had the S_GCNT fix live (`GSCT=0x1C`) and still recorded `r6=0` at the setter
  (`GUIE=0xEA000100`, `GE00=0xF1000000`, `GE0C`/`GUIC` missing). Therefore on
  this fp L body the value reaching `cs_stub_mc` is 0 regardless of the
  published `guitab` enum. K.100/K.101 concluded "standard enum = 0" but that
  only proves the setter's observed enum, not that the added rows must become
  standard in the GUI table and colour-mode bank.
- Source evidence for why full 0xC->0 is unsafe:
  * `lvb.c:1-20`: the LUT modifies only the stock table's OFF (`0x24`) entries;
    the root pointers are switched while a row is active. fpSup deliberately
    makes every added row "stock OFF + active" (`DESIGN.md:109`,
    `colshare.c:1124-1125`) so other stock colour modes keep their own entries.
  * `lvb.c:403-426`: `lvb_build()` copies the whole stock tables and changes
    only the OFF entry, then publishes a record for the root pointers.
  * `colshare.c:552-555` + dump `DUMP_R1_ANALYSIS_20261127.md:54-67`:
    `color_setting()` reads the selected bank's `+0x12C`; OFF bank = `0xC`,
    standard/normal bank = 0. Changing the active gate to `==0` moves the LUT
    root override into the normal-colour family, matching the user's report.
- Safer hybrid to audit next: keep ALL fpSup OFF semantics (published enum
  `0xC`, pair 15, GUI 15, `sync()` gate `color_setting()==0xC`, effect gate
  `r7==0xC`, mb compare `#15`, original loops) and change ONLY the setter gate
  `cmp r6,#0xC -> #0`, because runtime r6 is proven 0. Then COLOR stays OFF, so
  stock modes standard..FOV Yellow keep their own entries; monotone/monochrome
  are untouched too.
- Offline check only: `analysis/offline_sim_cols_hybrid_off_r6_zero_20261129.py`
  → `OFFLINE_SIM_HYBRID_OFF_R6_ZERO_PASS`, 8/8. It models the observed r6=0 and
  shows: original fpSup gate fails on fp L; v3 retains the row but moves the
  root override into the normal-colour family; hybrid retains the row while
  keeping the override in the OFF family.
- This is a hypothesis, not yet an audited build. No card write in K.109. R1
  subagents are checking the effect/mb gates before any builder is written.

K.110 USER CHOICE + HYBRID OFFLINE BUILD READY (29/11)
- User chose `Giữ v3, chờ hybrid`: do NOT write the card again until the hybrid
  candidate is audited and the user gives fresh explicit approval. Current card
  remains v3 `ACBE4C80...`; no rollback in K.110.
- Builder: `analysis/build_cols_hybrid_off_r6_zero_20261129.py`. It changes
  exactly ONE literal from the K.88-corrected staged base: `cmp r6,#0xC -> #0`.
  All OFF isolation literals are asserted preserved.
- Audit: `analysis/audit_cols_hybrid_off_r6_zero_20261129.py` →
  `AUDIT_HYBRID_OFF_R6_ZERO_PASS`, 0 failures, 1 edit. LUT4 sources identical;
  no diagnostic markers; S_MC carried as `0xC007332C`.
- Offline simulation: `OFFLINE_SIM_HYBRID_OFF_R6_ZERO_PASS`, 8/8 checks
  (`analysis/OFFLINE_SIM_HYBRID_OFF_R6_ZERO_20261129.json`).
- Built candidate (NOT installed):
  `analysis/out_cols_hybrid_off_r6_zero_20261129/COLS.BIN`, 21676 B, SHA256
  `B317142B8041E968347E4FCDBDF5F30C865D09D78CF8B487862F9472602EA051`.
  LUT4 built is byte-identical to the known fixed staged build
  `29559DF4...C1B87C89`.
- Byte diff vs the clean rollback build: only 7 bytes / 4 words:
  `0x0104: 0C->00` (setter gate immediate), `0x1810/0x1811: BC39->2C33`,
  `0x1EA8/0x1EA9: BC39->2C33`, `0x1F04/0x1F05: 7CC6->0CCD` (K.88 S_MC site
  and BL target, needed for the functional COLOR map). No massive table/LUT
  rewrite like v3 (19949 differing bytes).
- Object disassembly confirms `cs_stub_mc` has `cmp r6,#0` while `cs_stub_en`
  still has `cmp r7,#12`; OFF effect isolation is preserved.
- `package_release=MUST_STOP` unchanged. Await fresh approval before any card
  write. If approved, install ONLY this COLS.BIN, backing up the current v3
  COLS first; keep the existing clean `0B4E33AC...` backup for final rollback.
- Installer ready but NOT run: `analysis/install_cols_hybrid_off_r6_zero_20261129.py`
  (gates: card=v3 `ACBE4C80...`, source=`B317142B...`, audit/sim PASS, LUT4
  unchanged; fresh backup `COLS_BIN_CARD_BEFORE_HYBRID_OFF_R6_ZERO_20261129.bak`).
- Direct clean rollback from hybrid ready but NOT run:
  `analysis/restore_cols_clean_after_hybrid_off_r6_zero_20261129.py`.

K.111 NEW USER RULE R5: ARCHIVE EVERY BUILD IN `sigma mod` (29/11)
- User: "thêm rule: tất cả các bản build đều cần được lưu lại trong folder sigma mod".
- Added R5 to `RULES.md`: every trial build (COLS.BIN, LUT4.BIN, `.o`,
  `build_records`, audit/simulation logs and its builder script) must be saved
  in a unique folder under `D:\Setup\sigma mod`; old/superseded builds must
  never be overwritten or deleted; `E:\fpSup` is install/test only, not an
  archive; install/rollback scripts also live in `sigma mod`.
- Verified existing compliance: 13 COLS build folders under
  `analysis/out_*` (including all v1..v5 probes, off-enum-zero v1/v2/v3 and
  hybrid) plus 9 card backups under `analysis/backups` are all inside
  `D:\Setup\sigma mod`. Nothing was moved or deleted.
- Rule takes effect immediately for the hybrid candidate and all future builds.
  No card write in K.111; card still v3 `ACBE4C80...`, `package_release=MUST_STOP`.

K.112 HYBRID INSTALL ABORTED SAFELY: CAMERA-MIGRATED LUT4 CHANGED (29/11)
- User approved installing hybrid `B317142B...`. Installer ran all read-only
  gates, then ABORTED before creating a backup or writing any file because the
  LUT4 gate was too strict:
  `E:/fpSup/LUT4.BIN` = `5A46478D12FBF3EBC4D626BFF0386D70CA8732BCC9D58FCC0E1512CAA4A59AA0`
  (653248 B, mtime 17:15:24) != the old camera-migrated hash
  `3FC6B779...42EA587` recorded at the v3 install.
- No card write occurred. Card COLS.BIN is still v3 `ACBE4C80...` (21516 B,
  mtime 17:10:46). No new backup file was created. `LOAD.LOG`/AP files were only
  read; they remain the 17:15:06/17:15:24 boot/test set.
- Interpretation: LUT4.BIN is camera-managed (the user's COLOR test rewrote it
  after the install). The correct safety gate is NOT "LUT4 must equal an old
  hash" but "LUT4 must be unchanged by the installer itself". The installer will
  record the current hash, write ONLY COLS.BIN, then verify LUT4 is byte-for-byte
  the same as immediately before. This keeps the original scope: no assistant
  write to LUT4/cube/golden/UI/AP/marker/package.
- Rule R5 applies: the corrected installer stays in `D:\Setup\sigma mod`.

K.113 R1 SUBAGENT RESULT + GATE CORRECTION (29/11)
- R1 subagent `ses_dd92fe4fcffe0tHGUoejRJfgrn` completed. It confirms:
  * v3's collapse of `standard..fov yellow` is real and caused by hijacking the
    enum-0 normal-colour family, not by the GUI table alone
    (`FPL_V302.bin.main.bin` `0xC2E50F34`, helper `0xC06CD968` first-match).
  * fpSup's OFF(`0xC`)+active design exists precisely to keep stock colour
    modes on their own table entries (`colshare.c` `cs_stub_mc` `cmp r6,#0xC`,
    `sync()` `color_setting()==0xC`, `DESIGN.md:109`).
  * the LUT root surface switched by an active row is
    `+0x08,+0x10,+0x28,+0x48,+0x50,+0x70` (`lvb.c:1-20,403-426`), so driving it
    from the normal family explains the reported identical colours.
- Its caution about "accept r6=0" option conflates the **setter argument r6**
  with `color_setting()`. R1 fact K.95 disproves that conflation: v4 published
  enum `0xC` and had `S_GCNT=28` live, yet `r6=0` at the setter. Therefore r6=0
  is not proof that COLOR mode is standard. The hybrid keeps BOTH the published
  enum `0xC` and `color_setting()==0xC`, so it does NOT enter the normal-family
  path that broke v3; it only lets the observed r6 value through the setter.
- Installer gate corrected: `E:/fpSup/LUT4.BIN` is camera-managed and changed
  from `3FC6B779...` to `5A46478D...` during the user's v3 test. The installer
  now records the current LUT4 hash and verifies only that **the installer
  itself does not change it across the COLS copy**. No LUT4 write is performed.
  Installer file (R5): `analysis/install_cols_hybrid_off_r6_zero_20261129.py`.

K.114 HYBRID INSTALLED + VERIFIED (29/11)
- Installer rerun with corrected LUT4 gate. All gates passed: card COLS was v3
  `ACBE4C80...`, source was `B317142B...`, audit/sim PASS, LUT4 read-only.
- Fresh backup created and verified before write (R5, inside sigma mod):
  `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID_OFF_R6_ZERO_20261129.bak`,
  21516 B, SHA256 `ACBE4C8019D9E3002FCA0E4BA89BA54D959FB9BC55AEF93500CE393B7CF5960B`.
- Card after write (independently re-read): `E:/fpSup/COLS.BIN`, 21676 B,
  SHA256 `B317142B8041E968347E4FCDBDF5F30C865D09D78CF8B487862F9472602EA051`.
- `E:/fpSup/LUT4.BIN` remained `5A46478D12FBF3EBC4D626BFF0386D70CA8732BCC9D58FCC0E1512CAA4A59AA0`
  (653248 B, mtime 17:15:24); no cube/golden/UI/AP/marker/package/camera write.
- Rollback ready: `analysis/restore_cols_clean_after_hybrid_off_r6_zero_20261129.py`
  (restores the clean `0B4E33AC...` build from the new pre-v3 backup). The
  v3-only rollback chain must NOT be used now because the card is not v3.
- User test: power-cycle once if needed, open COLOR, check that stock modes
  `standard..fov yellow` are distinct again and that a LUT row still stays
  selected after close/reopen. No shutter/shooting needed.
- `package_release=MUST_STOP` unchanged. Need controlled OFF vs LUT visible JPG
  proof before any release action.

K.115 SECOND R1 SUBAGENT: SITE/HELPER CONFIRMATION + EVIDENCE LIMIT (29/11)
- R1 subagent `ses_dd92fe4faffeYUwi0BDd8MrJH0` completed (read-only). Confirms:
  * K.88 site: fp L `0xC007332C` contains `cmp sl,r6` bytes `06 00 5A E1`;
    `0xC00739BC` is the wrong old pin. Evidence:
    `analysis/compare_setter_cluster_offset_20261129.py`,
    `analysis/AUDIT_OFF_ENUM_ZERO_FIX_20261129.json`.
  * fp L enum→GUI call sites: S_MB = `0xC059187C` (`BL → 0xC06BE2B8`,
    word `EB04B28D`), S_ML = `0xC0599B64` (`BL → 0xC06BE2B8`, word
    `EB0491D3`), from `analysis/COLS_SITE_MAP_FPL.md` + dumped disasm.
  * S_GCNT relocated site `0xC06BE328` stock word is `mov r2,#0x10`;
    v4 proved the live patched value `0x1C`. The shared converter at
    `0xC06CD968` is a first-match pair scan returning enum or default 0.
  * fp L GUI table `0xC2E50F34` again matches the 28-pair dump; pair 0 =
    `(0,0)`, pair 15 = `(0xC,15)` Off.
- It also reports an explicit evidence limit: no labelled constants/branch table
  for `FOV Yellow`/`monotone`/`monochrome` and no per-word map of which of
  `+0x08,+0x10,+0x28,+0x48,+0x50,+0x70` differ for mono modes was found in the
  inspected files. Do NOT claim those details as proven.
- Net effect: nothing contradicts the hybrid reasoning. The proven facts remain
  (1) r6=0 at the setter with Off published, (2) v3's enum-0 hijack collapses
  the normal-colour family, (3) hybrid preserves Off `0xC` semantics.
- `package_release=MUST_STOP` unchanged; user test of the installed hybrid is
  still pending.

K.116 HYBRID USER TEST: COLOURS RESTORED, ROW NOT RETAINED (29/11)
- User report: "màu các mode đã trở lại nhưng row LUT không giữ lại".
- Read-only readback after the test (no card write):
  * `E:/fpSup/COLS.BIN` still hybrid `B317142B...` (21676 B, mtime 17:22:58).
  * `E:/fpSup/LUT4.BIN` still `5A46478D...` (653248 B, mtime 17:15:24).
  * Fresh AP files at 17:27:54: `AP0=0xE0FFFF00`, `AP1=0xE1000002`,
    `AP2=0xE2000009`, `AP3=0xE3010000` (row=0), `AP6/7/8=0`; AP9 unchanged.
    This confirms the active row was 0 when COLOR was closed/reopened.
  * Fresh `LOAD.LOG` (17:27:54) again shows `COLS.BIN 18`, `LUT4.BIN 0B`,
    `LUTROW STUB START`, `LUTROW OPEN FAIL`; no `0C`/`L_REPAIRED`.
- Code-level hypothesis (to verify against fpSup repo, NOT yet a build change):
  `cs_stub_mc` returns through its handled path `movs r0,#1; bx lr`
  (`colshare.c:375-376`) and does NOT fall through to the stock continuation
  `9: cmp sl,r6; bx lr` (`colshare.c:377-378`). On fp L the GUI→enum path gives
  r6=0, so the bank selected before/around the setter is the normal bank;
  `sync()` only keeps an active row when `color_setting() == 0xCu`
  (`colshare.c:841`, `color_setting()` at `:552-555`). That would clear the row
  on close/reopen. The setter argument `r6` is NOT the same as the bank state
  read by `color_setting()`.
- Two read-only R1 subagents launched to recheck the fpSup repo for the exact
  Off-bank mechanism (`SET_SEL`/bank writes, `picked()/on_pick`, menu deferral)
  before any candidate is built. No card write, no build, no package.
- `package_release=MUST_STOP` unchanged.

K.117 R1 RECHECK #1: fpSup NEVER WRITES THE BANK; STOCK SETTER DOES (29/11)
- Read-only subagent `ses_dd9257a11ffevVwRosN4zZC3j6` completed. Key evidence:
  * `color_setting()` (`colshare.c:552-555`) only READS selector `SET_SEL` and
    the selected bank's `+0x12C`; there is no fpSup write to either.
  * Added rows are published as stock Off (`colshare.c:1124-1125`,
    `DESIGN.md:107-115`), so on a normal fpSup path the STOCK COLOR setter has
    already written `0xC` into the bank before `cs_stub_mc` runs. `sync()`
    (`colshare.c:838-849`) then sees `color_setting()==0xC` and keeps the row.
  * fp L stock ROM chain for that bank write: item `0xC31AB9A8` → descriptor
    `0xC073B078` → `+0x2C = 0xC00966D8` → store `0xC0096704` into
    `bank + 0x12C`; bank resolved via `0xC0086E78` from selector
    `S+0xB264` (`DUMP_R1_ANALYSIS_20261127.md:38-67`). This happens before the
    patched setter comparison at `0xC007332C`.
  * fp5 source constants: `SET_SEL 0xC31B954C`, banks `0xC31B32BC` /
    `0xC31B8B84`; fp L pinned equivalents `0xC31B81F8`, `0xC31B1EE8`,
    `0xC31B7814` (`PINNED_SOURCES.json:137-155`).
- Therefore K.116's failure mechanism is now evidence-backed: the hybrid lets
  `cs_stub_mc` handle the row with r6=0, so the stock descriptor writes `0` (not
  `0xC`) to the selected bank; at close/reopen `sync()` sees a non-Off bank and
  clears `L->active` (`colshare.c:849`). No fresh bank dump exists after K.116,
  so this remains a code-path conclusion, not a new runtime dump fact.
- Important separation: setter argument `r6` ≠ `color_setting()` bank value.
  Relaxing only the setter gate cannot make `sync()` accept the row.
- No file/card/camera write by this check. The second R1 subagent is still
  checking the GUI→enum/pending path; no candidate build until it reports.
- `package_release=MUST_STOP` unchanged.

K.118 R1 RECHECK #2: r6 IS THE POST-WRITE BANK VALUE; NEXT CANDIDATE (29/11)
- Read-only subagent `ses_dd9257a13ffeRtoh9V3HzOG4Qk` completed. Decisive
  evidence:
  * In the fp L stock setter, `sl` is the selected bank's `+0x12C` BEFORE the
    descriptor write; `r6` is the same cell AFTER descriptor `+0x2C` writes it
    (`C0073288` call → `C0096704 str r5,[r3]` → `C007332C cmp sl,r6`).
    Therefore `r6==0` means the stock setter just stored `0`, not `0xC`.
  * `cs_stub_mj/ma` only stores pending GUI/row (`colshare.c:229-252`);
    `cs_stub_mc:288-304` computes and applies the added row; the handled path
    returns at `:375-376` without re-running the stock descriptor.
  * On close: `cs_stub_mx` (`colshare.c:454-463`) → `cs_closed` (`:962-969`)
    → `deliver()` (`:762-784`) → LUT `on_pick()` (`cols.c:73-77`) → `sync()`
    (`:787-849`). The row survives `sync()` only if `color_setting()==0xC`
    (`:841`), otherwise `L->active=0` (`:849`).
  * Selector writers exist in ROM (`C00864E8`, `C008A990`) but their exact
    trigger/order vs the COLOR setter is not proven. Do NOT depend on rewriting
    `SET_SEL`; fpSup itself never writes it.
- Conclusion: the installed hybrid is explanatory but NOT final. It restores
  colours yet leaves the bank at `0`, so `sync()` clears the row.
- Next candidate (NOT built, NOT installed): `hybrid2` / conditional bank
  repair. Keep every fpSup OFF semantic and the measured setter gate
  `cmp r6,#0`; additionally, only inside `cs_stub_mc`'s row-handled branch
  (`r2 != 0`), write `0xC` into the same selected bank that `color_setting()`
  reads:
  `bank = (*(u8*)SET_SEL ? SET_BANK_B : SET_BANK_A); *(u32*)(bank+0x12C)=0xC;`
  with fp L constants `SET_SEL=0xC31B81F8`, `SET_A=0xC31B1EE8`,
  `SET_B=0xC31B7814`. This mirrors the stock store at `C0096704`, but uses
  fpSup's Off value. It must not touch normal stock paths, GUI tables,
  `S_GCNT`, LUT4, cube/golden, selector code or stock descriptors.
- Expected proof if ever installed: stock modes remain distinct, LUT row stays
  after close/reopen, and `AP3 row != 0`. Fresh explicit approval is required
  before any card write. Offline builder/audit still to be prepared only if the
  user wants to continue.
- `package_release=MUST_STOP` unchanged. No build, install, rollback, card,
  camera or package action in K.118.

K.119 HYBRID2 OFFLINE BUILD + USER INSTALL APPROVAL (29/11)
- User approved preparing hybrid2 offline, then explicitly added: "làm xong thì
  cứ ghi vào thẻ luôn cho tôi". This is fresh approval to install the final
  audited hybrid2 COLS after offline checks, with a fresh backup.
- Builder: `analysis/build_cols_hybrid2_bank_repair_20261129.py`. It keeps the
  hybrid setter gate `cmp r6,#0` and inserts ONE conditional block in
  `cs_stub_mc`, after the power-off guard and only when row `r2 != 0`:
  read selector `S(SET_SEL)=0xC31B81F8`, choose `S(SET_BANK_A)=0xC31B1EE8` or
  `S(SET_BANK_B)=0xC31B7814`, write `0xC` to `bank + 0x12C`. This mirrors the
  stock store at `C0096704` but uses fpSup's Off value. It uses the existing C
  macros, not new hard-coded duplicate constants.
- Audit: `analysis/audit_cols_hybrid2_bank_repair_20261129.py` →
  `AUDIT_HYBRID2_BANK_REPAIR_PASS`, 0 failures. Exactly two semantic deltas vs
  the K.88-corrected base: measured r6 setter gate + row-only Off bank repair.
  All OFF isolation literals, LUT4 sources, GUI tables, `S_GCNT`, cube/golden
  and diagnostic-marker bans are preserved.
- Simulation: `analysis/offline_sim_cols_hybrid2_bank_repair_20261129.py` →
  `OFFLINE_SIM_HYBRID2_BANK_REPAIR_PASS`, 13/13. It models fpsup fail, v3
  colour collapse, hybrid colours restored but row lost (matching K.116), and
  hybrid2 row retained with the Off family intact. The earlier hybrid-only
  simulation is kept as a historical artifact; it wrongly assumed row retention.
- Built candidate (NOT yet installed at time of writing this section):
  `analysis/out_cols_hybrid2_bank_repair_20261129/COLS.BIN`, 21732 B, SHA256
  `7E719335250D47C430333794BF7ECF843C8072FB7A6E5A5A1784C46A37E14176`.
  LUT4 built is byte-identical to the known fixed staged build
  `29559DF4...C1B87C89`.
- Object disassembly confirms `cs_stub_mc` has `cmp r6,#0`, the bank literals
  `0xC31B1EE8 / 0xC31B7814 / 0xC31B81F8`, and `str r6,[r1,#0x12C]`; the effect
  gate still has `cmp r7,#12`.
- R5 compliance: all scripts, reports, build output and backups remain under
  `D:\\Setup\\sigma mod`. Card write to follow only via the gated installer.

K.120 HYBRID2 INSTALLED + VERIFIED (29/11)
- User gave fresh explicit approval to install after offline completion.
- Installer `analysis/install_cols_hybrid2_bank_repair_20261129.py` passed all
  gates: audit PASS, simulation PASS, card COLS was hybrid `B317142B...`,
  source was `7E719335...`, LUT4 read-only.
- Fresh backup created and verified before write (R5):
  `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID2_BANK_REPAIR_20261129.bak`,
  21676 B, SHA256 `B317142B8041E968347E4FCDBDF5F30C865D09D78CF8B487862F9472602EA051`.
- Card after write (independently re-read): `E:/fpSup/COLS.BIN`, 21732 B,
  SHA256 `7E719335250D47C430333794BF7ECF843C8072FB7A6E5A5A1784C46A37E14176`.
- `E:/fpSup/LUT4.BIN` remained `5A46478D...CAA4A59AA0` (653248 B); no cube,
  golden, UI, AP, marker, package or camera write.
- Direct clean rollback ready:
  `analysis/restore_cols_clean_after_hybrid2_20261129.py` (restores
  `0B4E33AC...`). To return to the previous hybrid, use the fresh
  `COLS_BIN_CARD_BEFORE_HYBRID2_BANK_REPAIR_20261129.bak`.
- User test requested: power-cycle if needed; verify stock COLOR modes
  `standard..fov yellow` are distinct; select one LUT row, close and reopen
  COLOR, verify the row stays; report `ổn / vẫn mất row / vẫn giống màu / treo`.
  No shutter/shooting needed. After the test, assistant will read AP0/AP3
  read-only; success requires `AP3 row != 0`.
- `package_release=MUST_STOP` unchanged. Need controlled labelled OFF vs LUT
  visible JPG proof before any release action.

K.127 HYBRID3 USER TEST FAILED + R1 SELECTION RECHECK (29/11)
- User test of installed hybrid3: `màu vẫn trở về off` (colour still reverts to
  Off / row not retained). Read-only readback after the test: card COLS still
  `F0873B43...F865` (21740 B), LUT4 still `5A46478D...A59AA0`; fresh AP files
  at 18:33:50 with `AP3=0xE3010000` (row=0). No card write in K.127.
- Earlier diagnostic build markers decoded again (they belong to COLS
  `CC8E6CDB...8965`, not to hybrid3): `GUIE=0xEA000100` =
  setter reached with ITEM and `r6=0x00`; `GE00.TXT` present, `GE0C.TXT`
  MISSING; `GUIC.TXT` MISSING (row-handled/root branch never entered);
  `GUMA=0xEE000010` (GUI 16 seen), `GUMJ=0xEE000000` (GUI 0 later),
  `GSCT=0xF000001C` (patched GUI-table count 28 live), `GE00=0xF1000000`,
  `GENO=0xF2000000`, menu-open/close markers present.
- Main-thread R1 recheck started: `cs_stub_ma/mj` do NOT return the setter
  enum. They store `pend = gui - 14` into `L+12`, then tail to the stock
  GUI->enum helper (`cs_stub_ma` literal `0xC06BE268`, `cs_stub_mj`
  `0xC06BE338`; `ldr pc,[sp],#4` returns to that literal). The helper scans
  the patched `guitab` (count 28) and returns the enum in r0. Therefore the
  setter's `r6` is the value the stock helper returned / bank the stock
  descriptor wrote, not `pend`.
- Subagent result (Tools-path integration): the old `TOOLS > LUT` row really
  changed JPG colour, but by direct writes to the nine Q9 matrix words at
  `0xC0B6ED28` / `0xC0B6FA9C` (`flip_fpl_t41.c:139-145,228-258`), bypassing
  `cube -> JFT -> lvb_build -> lvb_rec -> publish -> set_record`. Under R1/R4
  it is diagnostic-only and must NOT be folded into the release build. No
  writes from that subagent.
- Second subagent (alternative COLOR-selection path) still pending.
- `package_release=MUST_STOP` unchanged; no controlled labelled OFF vs LUT
  visible-JPG proof yet.

K.126 HYBRID3 (QS-CONTEXT FIX) INSTALLED (29/11)
- User approved installing hybrid3 after offline build.
- Installer `analysis/install_cols_hybrid3_qs_context_20261129.py` passed all gates.
- Fresh backup created and verified:
  `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID3_QS_CONTEXT_20261129.bak`,
  24252 B, SHA256 `CC8E6CDB6BBE0C6A0837CF14669AF6EE91726FB2368436A2C14444E2FA08965A`
  (the diagnostic build).
- Card after write (independently re-read): `E:/fpSup/COLS.BIN`, 21740 B,
  SHA256 `F0873B43E9D6DC5A39CE8626BCA95C0A4D5CB14A8C5C1A46FEBD1CBB8533F865`.
- `E:/fpSup/LUT4.BIN` unchanged `5A46478D...CAA4A59AA0`.
- No cube/golden/UI/AP/marker/package/camera write beyond the COLS install.
- Rollback to hybrid2 ready:
  `analysis/restore_cols_hybrid2_after_hybrid3_20261129.py`.
- User test requested: power-cycle if needed; open COLOR; select one LUT row;
  press OK; close COLOR; report `ổn / vẫn mất row / vẫn giống màu / treo`.
  No shutter/shooting needed.
- `package_release=MUST_STOP` unchanged.

K.125 HYBRID3 QS-CONTEXT BUILD READY (29/11)
- Main thread continued the bug fix while a separate subagent handles the
  alternative-selection question.
- Root cause narrowed further: in `cs_stub_ma/mj`, the QS-context check
  (`lr == 0xC057D9D4`) zeroed `pend` for EVERY GUI value, including real LUT
  rows (GUI >= 16). The QS list's own GUI 15 is the only value that should be
  treated as a resync.
- Builder: `analysis/build_cols_hybrid3_qs_context_20261129.py`. It keeps
  hybrid2 (setter gate + bank repair) and changes the QS check to zero `pend`
  only when `r2 == 1` (GUI 15). Disassembly confirms:
  `cmp lr,ip; bne 4f; cmp r2,#1; moveq r2,#0; 4:`.
- Built candidate (NOT installed):
  `analysis/out_cols_hybrid3_qs_context_20261129/COLS.BIN`, 21740 B, SHA256
  `F0873B43E9D6DC5A39CE8626BCA95C0A4D5CB14A8C5C1A46FEBD1CBB8533F865`.
  LUT4 built is byte-identical to `29559DF4...C1B87C89`.
- This is the next mainline candidate. Awaiting fresh explicit approval before
  installing it over the diagnostic COLS.
- `package_release=MUST_STOP` unchanged.

K.124 HYBRID2 DIAGNOSTIC INSTALLED (29/11)
- User approved installing the diagnostic build after offline preparation.
- Installer `analysis/install_cols_hybrid2_diag_20261129.py` passed all gates.
- Fresh backup created and verified:
  `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID2_DIAG_20261129.bak`,
  21732 B, SHA256 `7E719335250D47C430333794BF7ECF843C8072FB7A6E5A5A1784C46A37E14176`.
- Card after write (independently re-read): `E:/fpSup/COLS.BIN`, 24252 B,
  SHA256 `CC8E6CDB6BBE0C6A0837CF14669AF6EE91726FB2368436A2C14444E2FA08965A`.
- `E:/fpSup/LUT4.BIN` unchanged `5A46478D...CAA4A59AA0`.
- Diagnostic markers will be written under `E:/fpSup/LUT/*.TXT` when the user
  operates COLOR: `GUIE`, `GUIC`, `GSCT`, `GE0C`/`GE00`/`GENO`, `GUMA`,
  `GUMJ`, `MOPN`, `MCLS`, `GUIB`. No cube/golden/UI/AP/package write.
- Rollback to hybrid2 ready:
  `analysis/restore_cols_hybrid2_after_diag_20261129.py`.
- User test requested: power-cycle if needed; open COLOR; select one LUT row;
  close COLOR; report `xong`. Assistant will then read all markers/AP read-only.
- `package_release=MUST_STOP` unchanged.

K.123 HYBRID2 DIAGNOSTIC BUILD READY (29/11)
- User requested a diagnostic build while the main fix continues.
- Builder: `analysis/build_cols_hybrid2_diag_20261129.py`. It starts from the
  proven v4 diagnostic base and adds the two hybrid2 semantic changes:
  1. setter gate `cmp r6,#0xC -> #0`;
  2. conditional Off-bank repair in `cs_stub_mc`'s row-handled path.
  All v4 diagnostic markers remain: `GUIE`, `GUIC`, `GSCT`, `GE0C`, `GE00`,
  `GENO`, `GUMA`, `GUMJ`, `MOPN`, `MCLS`, plus scratch allocation.
- Built candidate (NOT installed):
  `analysis/out_cols_hybrid2_diag_20261129/COLS.BIN`, 24252 B, SHA256
  `CC8E6CDB6BBE0C6A0837CF14669AF6EE91726FB2368436A2C14444E2FA08965A`.
  LUT4 built is byte-identical to `29559DF4...C1B87C89`.
- The builder's own assertions passed. It will write diagnostic marker files to
  `E:/fpSup/LUT/*.TXT` only; no cube/golden/UI/AP/marker/package write beyond
  the existing diagnostic file API, and no card write yet.
- Awaiting fresh explicit approval before installing this diagnostic COLS.
- `package_release=MUST_STOP` unchanged.

K.122 HYBRID2 SECOND READBACK: AP STALE, NO NEW SYNC EVIDENCE (29/11)
- User selected a LUT row, kept COLOR open, then closed it. Assistant read
  AP/LOAD.LOG after close.
- AP files did not change from the 18:04:30 boot snapshot:
  `AP0=0xE0FFFF00`, `AP3=0xE3010000` (row=0). `LOAD.LOG` also unchanged.
  This means either the menu action did not trigger the staged build's AP writes,
  or sync did not run / did not update them. The values alone do not prove the
  setter branch failed.
- Disassembly still proves the hybrid2 repair block is in `cs_stub_mc`'s
  row-handled path (`cmp r2,#0; beq 19f; ...; str r6,[r1,#0x12C]`).
- Remaining hypotheses:
  1. `cs_stub_mc` is not reached, or `pend` is 0/1 so `r2` becomes 0.
  2. the bank written at setter time is not the bank read by `color_setting()`
     at sync time (selector/bank mapping or selector changes).
  3. `still_picked()` / `lc_picked()` no longer reports the selected row at
     sync time.
- Next useful step is a diagnostic-only build that writes setter/sync state to
  marker files. This requires a new audited offline build and fresh install
  approval. No card write in K.122.
- `package_release=MUST_STOP` unchanged.

K.121 HYBRID2 USER TEST: STILL ROW LOST (29/11)
- User report: "kết quả vẫn giống lần trước" = stock colours are distinct, but
  the LUT row is still not retained after close/reopen.
- Read-only readback after the test:
  * `E:/fpSup/COLS.BIN` still hybrid2 `7E719335...` (21732 B, mtime 17:58:42).
  * `E:/fpSup/LUT4.BIN` still `5A46478D...` (653248 B).
  * Fresh AP files at 18:01:14: `AP0=0xE0FFFF00`, `AP1=0xE1000002`,
    `AP2=0xE2000009`, `AP3=0xE3010000` (row=0), `AP6/7/8=0`; AP9 unchanged.
  * Fresh `LOAD.LOG` (18:01:14) has the normal COLS/LUT4 loads and
    `LUTROW STUB START/OPEN FAIL`; no `0C`/`L_REPAIRED`.
- Therefore the conditional bank repair did not make `sync()` retain the row.
  Disassembly proves the repair block is compiled in the row-handled path
  (`str r6,[r1,#0x12C]` at `cs_stub_mc+0xAC` in
  `out_cols_hybrid2.../cols.o`), so either:
  1. the setter's row-handled branch did not run for the user's selection
     (GUI->enum/pending path still does not produce a nonzero row), or
  2. the bank written at setter time is not the bank read by `color_setting()`
     at sync time (selector changed, or `SET_SEL`/bank constants differ at
     runtime), or
  3. `still_picked()`/client `picked()` no longer reports the row at sync
     time even though the bank is Off.
- No conclusion yet; need a controlled read-only menu-open AP read and/or a
  diagnostic build. No card write in K.121.
- `package_release=MUST_STOP` unchanged.

K.128 OFFLINE CANDIDATES + THE MISSING R1 FACT (29/11)
- fpSup selection chain restated from source (no guessing):
  1. install publishes the 16 stock GUI/enum pairs, then GUI 16..27 as enum
     `0xC` (`colshare.c:1124-1125`), raises the table count to 28, and redirects
     the GUI helpers to the patched table;
  2. a row pick reaches `cs_stub_ma/mj`, which store `pend = gui - 14` at
     `L+12` and tail-call the stock GUI->enum converter. The converter scans
     the patched pair table and should return `0xC` for GUI 16..27;
  3. `cs_stub_mc` consumes `pend` only when the setter's `r6 == 0xC`, sets
     `active`, rewrites pair 15's GUI to `15+active`, writes the root, and posts
     the cursor;
  4. on menu close `deliver()` calls the active client's `on_pick`;
     `cols.c:69-77` maps that to `library_pick()` in the LUT client;
  5. `sync()` keeps the row only while `color_setting() == 0xC` and the client
     still reports it via `picked()`; `cs_stub_mb` maps enum `0xC` back to GUI
     `15+active` so the cursor does not fall to Off.
- The K.95/K.127 diagnostic therefore isolates the divergence: the table count
  is live (`GSCT=0x1C`) and GUI 16 reached `cs_stub_ma`, but the later
  GUI->enum call saw GUI 0 (`GUMJ=0x00`), the setter saw `r6=0` (`GE00.TXT`,
  no `GE0C.TXT`), `pend` was zero at `cs_stub_mc` (`GUIC.TXT` missing). The
  missing R1 fact is the value returned by `cs_stub_mb`'s enum->GUI helper on
  fp L; it was never logged.
- `build_cols_hybrid4_mb_enum_zero_20261129.py` was built offline
  (`out_cols_hybrid4_mb_enum_zero_20261129`, COLS sha256
  `F101EEDDCEE11B466CEAB21736731A9CEB51624CAB55CC67C9DA35F376F9969D`,
  21740 B) and passed `AUDIT_HYBRID4_MB_ENUM_ZERO_PASS`. It changes only
  `cs_stub_mb`'s compare `#15 -> #0`. It is NOT promoted as a fix: there is no
  R1 evidence that fp L returns GUI 0 for enum `0xC`; if the helper still
  returns GUI 15 the change does nothing, and if it returns 0 for standard
  enum 0 it could hide the standard row. Not installed.
- To obtain that fact, built
  `out_cols_hybrid3_diag_v6_20261129` (COLS sha256
  `238900135F5CCFE08814D68FA984CD83568AAA9D51FB003C39DF1AB06C0D664A`,
  25100 B). It adds only two diagnostic markers to the audited hybrid3
  diagnostic: `MBG.TXT` = enum->GUI helper result after `cs_stub_mb`, and
  `PEND.TXT` = `L->pend` at `cs_stub_mc` top. Audit
  `AUDIT_HYBRID3_DIAG_V6_PASS`; `.text` relocations 0, VFP/NEON 0. Not
  installed; no card/camera/package/golden write in K.128.
- Next step requires fresh explicit approval for a diagnostic-only COLS install.
  Then a menu-open/close cycle without shutter should show whether pend was
  zeroed by a later GUI-0 call or whether the enum->GUI helper misreported the
  row. `package_release=MUST_STOP` unchanged.

K.129 DIAGNOSTIC v6 RUN + HYBRID5 REJECTED + DIRECTION-4 SUBAGENT (29/11)
- Fresh explicit approval was given for a diagnostic-only COLS install.
  `install_cols_hybrid3_diag_v6_20261129.py` backed up the hybrid3 COLS
  (`backups/COLS_BIN_CARD_BEFORE_DIAG_V6_20261129.bak`, sha256
  `F0873B43...F865`) and installed COLS sha256
  `238900135F5CCFE08814D68FA984CD83568AAA9D51FB003C39DF1AB06C0D664A`
  (25100 B). LUT4.BIN stayed `5A46478D...A59AA0`. Rollback script:
  `restore_cols_hybrid3_after_diag_v6_20261129.py`.
- User performed one COLOR pick on the camera (no shutter, no other files)
  and reinserted the card. Fresh readback at 18:58:
  * `GUMJ.TXT=0xEE000010`, `GUMA.TXT=0xEE000010`: GUI 16 entered both GUI->enum
    stubs (the GUI value at entry, not the returned enum).
  * `GPENDTXT=0xF4000000`: `L->pend == 0` at the top of the ITEM-gated
    `cs_stub_mc`. This is the new COLOR-specific fact.
  * `GMBGTXT=0xF5000000`: the enum->GUI helper behind `cs_stub_mb` returned GUI
    0 for the value it was given; `GMOPNTXT=0xED000001`,
    `GMCLSTXT=0xED000002`, `GSCT.TXT=0xF000001C`.
  * `GUIE.TXT=0xEA000000`, `GE00.TXT=0xF1000000`, `GE0C.TXT` MISSING,
    `GENO.TXT=0xF2000000`. NOTE: GUIE/GE00/GE0C/GENO are written before the
    ITEM compare, so a later non-COLOR setter call can overwrite them; only
    GPENDTXT is ITEM-gated. AP3=0xE3010000 (row=0) at 18:57:58.
- R1 correction to K.128 step 3: on fp L the ported setter gate is
  `cmp r6,#0` (`movne r2,#0`), not fpSup's `cmp r6,#0xC`. fp L's OFF/new-enum
  is 0. Therefore the observed r6=0 is the value the gate EXPECTS; the failure
  is `pend=0`, not the gate.
- `build_cols_hybrid5_direct_gui_enum_20261129.py` was built offline (COLS
  `789F71759E62CDF4A89314040C66F04DE333FFDDD56A7F554D560D20C55ABB9C`,
  21788 B) and audited `AUDIT_HYBRID5_DIRECT_GUI_ENUM_PASS`; disassembly has
  0 `.text` relocations and 0 VFP/NEON instructions. It is REJECTED, not a
  candidate: scanning the patched table directly returns `0xC` for GUI 16..27,
  which would flip the setter's r6 from the observed 0 to `0xC` and make the
  live `cmp r6,#0` gate drop the row. Simulation verdict
  `OFFLINE_SIM_HYBRID5_REJECTED`. Not installed.
- Open R1 question is now narrow: why `pend` is 0 at the setter when GUI 16
  reached both `cs_stub_mj` and `cs_stub_ma`. The stock GUI->enum tail call is
  the prime suspect, but this is NOT yet proven; no fix is promoted from it.
- At the user's request, a read-only subagent
  (`ses_dd8d21d19ffeHSfei0QMRIXbdV`) is researching DIRECTION 4: using the old
  proven `TOOLS > LUT` row only as a selector/bridge into the staged
  `library_pick -> lvb_build/lvb_rec -> publish -> set_record` path, with no
  direct Q9 matrix writes. It must not write files, card, camera or package.
  No implementation or install is pending from that research.
- Card remains diagnostic v6. `package_release=MUST_STOP` unchanged.

K.130 DIRECTION-4 SUBAGENT RESULT: NOT FEASIBLE AS REUSE (29/11)
- Read-only report returned (`DIRECTION_4 = NOT_FEASIBLE_AS_INCREMENTAL_REUSE`).
  No files, card, camera, package, golden or `E:/` were touched by it.
- Hard conflict 1 (ABI): proven Trial 43 `LUTROW.BIN` entry takes one argument
  (`r0 = own address`, `entry_fpl.S:6-13`) with no service table and no claim
  table; staged FSB4 sups use `entry(block, svc, path)`
  (`loader-v4/sloader4.h:16,24-45`). The proven binary cannot be reused as a
  peer of COLS/LUT4 and has no legal `svc->find()`.
- Hard conflict 2 (loader): Trial 43 needs a custom SUPMGR/stage2 arrangement
  (`trial58.../BUILD.txt:13-20`); staged loader-v4 owns `SUPMGR.BIN` with
  `page_add`/`sups_list`/`disabled_set` (`supmgr.c:364-380`). One slot cannot be
  both; duplicate `sup_id` is skipped (`sloader4.c:432`).
- Hard conflict 3 (claims): Trial 43 writes two matrices directly with no
  runtime claim table (`flip_fpl_t41.c:139-145,219-258`); staged claims every
  site with overlap refusal (`sloader4.c:247-278`) and LUT4 claims DNG/YGAM/knee
  (`lvb.c:642-656`). `0xC0B6FA9C` is a record inside stock T08 `0xC0B6F990`,
  which staged `lvb_build()` copies into a private set (`lvb.c:404-414`): two
  independent colour providers, not selector + provider.
- Hard conflict 4 (API): COL-Share public API has no "select this key" method
  (`colshare.h:93-105`). `api_changed()` takes no key (`colshare.c:893-898`);
  `api_set_record()` shows only when `j == L->active` (`colshare.c:917-923`).
  Calling LUT4 `pick()` alone cannot move the visible COLOR row/root without
  reimplementing `pend`/`active`/bank/`post`/`show` — an R1/R4 shortcut.
- Hard conflict 5 (snapshot/pins): Trial 43's adapted snapshot is not
  faithfully rebuildable (`BUILD.txt:6-11`); surviving `ui_apply.c` targets fp
  5.02 NBU `0xC18C0460`, not fp L `0xC18D01A0`. The live fp L setter gate also
  expects `r6=0`, not fpSup's published `0xC` (K.129).
- A brand-new FSB4 selector using only `LUT4_SERVICE_ID.pick()` and no
  matrix/root writes is conceivable, but still cannot guarantee the visible
  COLOR row. It would need a full marker set (`library_pick` rc/active, JFT
  path/got/why, `lvb_build` rc, `set_record` rc, `shown`, `installed`, `L->pend`,
  `L->active`, GUI->enum and enum->GUI values) plus the pending fields in
  `AUDIT_APPLY_PATH_ROOTCAUSE_20261127.json:36-63`.
- Decision: do NOT build/install/write a card for direction 4. Keep diagnostic
  v6 on the card; finish the missing R1 apply-chain facts and the `pend=0`
  root cause on the mainline COLOR path first. Controlled labelled OFF vs LUT
  visible-JPG proof still absent; `package_release=MUST_STOP` unchanged.

K.131 V7 STICKY-PEND DIAGNOSTIC BUILT OFFLINE — AWAITING INSTALL APPROVAL (29/11)
- R1 correction to K.129: `PEND.TXT`, `GUIE.TXT`, `GE00.TXT`, `GE0C.TXT` and
  `GENO.TXT` are all OVERWRITTEN on every setter call. The final `pend=0` is
  therefore not proof that the COLOR pick's own setter call saw `pend=0`; a
  later non-COLOR setter call can hide it. `GUMA/GUMJ` are sticky in practice
  only because the last GUI value happened to be 16.
- Also confirmed from source: `cs_stub_mj` jumps into `cs_stub_ma`'s common
  block, so there is exactly ONE `str r2,[r3,#12]` (pend store) for both GUI
  entry paths; the fp L stub count guard uses `L->n` at `L+4`.
- Built `out_cols_hybrid3_diag_v7_20261129` (COLS sha256
  `00766F9C17EB0D4087055D095747B773E5BF6B73A0368C0A05C25A07FFDB48D6`,
  25956 B). It adds only three sticky markers to diagnostic v6:
  * `P2ST.TXT = 0xF90000pp` when the shared GUI->enum store wrote `pend >= 2`;
  * `P2OK.TXT = 0xF7nnppcc` at the ITEM-gated setter when `pend >= 2`;
  * `P0OK.TXT = 0xF7nnppcc` at the ITEM-gated setter when `pend == 0`
    (`nn = L->n`, `pp = pend`, `cc = L->cur`).
  Each file has its own name, so a later call cannot erase an earlier hit.
- Audit `AUDIT_HYBRID3_DIAG_V7_PASS` (0 failures): only colshare.c changed vs
  v6, LUT4 sources identical to staged, all hybrid3 semantics preserved.
  `.text` relocations 0; VFP/NEON instructions 0. Literal pools inserted only
  behind unconditional branches (`.ltorg`).
- Install script `install_cols_hybrid3_diag_v7_20261129.py` and rollback
  `restore_cols_v6_after_v7_20261129.py` prepared but NOT RUN. Card remains
  diagnostic v6 (`23890013...64A`). Fresh explicit approval is required before
  any card write. `package_release=MUST_STOP` unchanged.

K.132 V7 READBACK — ROOT CAUSE: `L->n=0` LÚC GUI PICK, `n=1` LÚC SETTER (29/11)
- User approved card write; `install_cols_hybrid3_diag_v7_20261129.py` ran OK.
  Only `E:/fpSup/COLS.BIN` changed to v7 (`00766F9C...48D6`, 25956 B).
  Backup `analysis/backups/COLS_BIN_CARD_BEFORE_DIAG_V7_20261129.bak` =
  diagnostic v6 `23890013...64A`. LUT4 stayed
  `5A46478D...59AA0` (653248 B); no cube/golden/AP write by assistant.
- User operated the camera: COLOR -> pick one LUT row -> close menu -> power off
  -> card back to PC. No shutter. User also reported this build "does not keep
  the LUT and does not keep other color modes" — see note below.
- Filename correction: the probe path is `\fpSup\LUT\G` + code + `TXT`, so the
  real files are `GP2STTXT`, `GP2OKTXT`, `GP0OKTXT`, `GPENDTXT` (no dot, G prefix),
  not the `.TXT` names written in the K.131 docstring.
- Readback 19:38:
  * `GUMA.TXT = GUMJ.TXT = 0xEE000010` -> GUI 16 reached both GUI->enum stubs.
  * `GP2STTXT` and `GP2OKTXT` ABSENT -> no stub ever stored `pend >= 2`, and no
    ITEM setter ever saw `pend >= 2`.
  * `GP0OKTXT = 0xF7010010` -> at the ITEM setter `n=1, pend=0, cur=16`.
  * `GPENDTXT = 0xF4000000` (overwritten marker), `GE00.TXT = 0xF1000000`,
    `GUIE.TXT = 0xEA000000`, `AP3.TXT = 0xE3010000` row=0.
- R1 binary proof: `llvm-objdump -d` of v7 `cs_stub_ma` shows
  `+0x1c0 ldr r2,[r3,#4]` (`L->n`), `+0x1c4 add r2,r2,#16`,
  `+0x1d8 sub r2,r1,#14`, `+0x1fc str r2,[r3,#12]`, and `+0x200..0x208` only
  writes `P2ST` when the stored pend is `>= 2`. With GUI=16, a `pend>=2` is
  impossible only if `L->n` was 0 in that stub call. Therefore:
  **lúc pick: n=0 -> pend=0; lúc setter: n=1**.
- Source reason: `sync()` (`colshare.c:790`) returns immediately while
  `L->menu` is open and only sets `L->n` at line 834 after the menu closes.
  The GUI->enum conversion happens before that refresh, so the row count is
  too late for the pend calculation. This is the direct `pend=0` root cause.
- Note on the user's color report: v7's added markers are read-only and the
  row branch never ran (`GP2OKTXT` absent, AP3 row=0), so v7 did not newly
  rewrite the stock banks. The unresolved "other color modes" symptom belongs
  to the earlier hybrid3 baseline and must be checked again after the row path
  is fixed; no assumption is made here.
- Release unchanged: no visible labelled OFF vs LUT JPG proof;
  `package_release=MUST_STOP`.

K.133 HYBRID6 OFFLINE CANDIDATE — `cur` FALLBACK, AWAITING INSTALL APPROVAL (29/11)
- Built `out_cols_hybrid6_cur_fallback_20261129` (COLS sha256
  `91012D0C4AEF41E610A410987CF7B9951FEBBC7FE5AEDC07B5093BA94D1F13C4`,
  25444 B). It is diagnostic v6 + ONE guarded fallback in `cs_stub_mc`:
  when `pend==0`, `cur` is in `[16,16+n)` and `rec[cur-15] != 0`, recover
  `row = cur-15`. It still requires observed fp L `r6==0`, still uses the
  client's record, still goes through the stock setter/root write, and still
  repairs the bank to `0xC` only in the row branch. A sticky `GF6OKTXT`
  (`0xF7nnrrcc`) records n/row/cur on a hit.
- Guards that must NOT create a row: stock GUI 0..15, OFF `pend==1`, normal
  `pend>=2`, QS resync (no `cur` write), `n==0` at setter, no record, and
  `cur >= 16+n`.
- Audit `AUDIT_HYBRID6_CUR_FALLBACK_PASS` (0 failures): only colshare.c differs
  from v6; LUT4 sources identical to staged; all hybrid3/v6 semantic literals
  preserved; `.text` relocations 0; VFP/NEON 0.
- Offline sim `OFFLINE_SIM_HYBRID6_CUR_FALLBACK_PASS` 13/13: hybrid3 row stays 0,
  hybrid6 recovers row 1 and keeps it after bank `0xC`; all six guard cases
  refuse. No direct matrix write, no LUT4 change, no camera/card write.
- Install script `install_cols_hybrid6_cur_fallback_20261129.py` and rollback
  `restore_cols_v7_after_hybrid6_20261129.py` prepared but NOT RUN. Card is
  still v7 (`00766F9C...48D6`). Fresh explicit approval required before any
  further card write. `package_release=MUST_STOP` unchanged.

K.134 OFFLINE CHECK — HYBRID6 KHÔNG DÙNG LẠI LỖI ENUM-0 CỦA v3 (29/11)
- User declined the hybrid6 install. No card write; v7 remains installed.
- Re-checked K.108/K.109: the "standard..FOV Yellow collapse" was caused by
  **v3**, which aliased added rows to stock enum 0. hybrid2/hybrid3/hybrid6 do
  NOT do that: they keep the published OFF row (`0xC`), only change the setter
  gate to the measured fp L `r6==0`, and repair the bank to `0xC` only in the
  row branch. So hybrid6 does not inherit the v3 stock-family collapse.
- Caveat from R1: on this fp L body `r6==0` is observed even for non-row setter
  calls, so the gate alone cannot distinguish a stock pick. hybrid6 therefore
  relies on `cur` being in `[16,16+n)` **and** `rec[row]!=0`. K.127 already
  observed a GUI->enum call with GUI 0, so a normal stock pick updates `cur`
  away from 16; the fallback is not entered. This is an offline argument only;
  it still needs the user's controlled check after install.
- No files/card/camera/package/golden/cube/AP were written in K.134.

K.135 HYBRID6 INSTALLED AFTER FRESH EXPLICIT APPROVAL (29/11)
- User said "cài hybrid6". `install_cols_hybrid6_cur_fallback_20261129.py`
  ran OK. Only `E:/fpSup/COLS.BIN` changed:
  * new COLS sha256 `91012D0C4AEF41E610A410987CF7B9951FEBBC7FE5AEDC07B5093BA94D1F13C4`
    (25444 B);
  * backup `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID6_20261129.bak` =
    diagnostic v7 `00766F9C17EB0D4087055D095747B773E5BF6B73A0368C0A05C25A07FFDB48D6`;
  * LUT4.BIN unchanged `5A46478D12FBF3EBC4D626BFF0386D70CA8732BCC9D58FCC0E1512CAA4A59AA0`.
- Rollback ready: `restore_cols_v7_after_hybrid6_20261129.py`.
- Next user step (camera only, no card write, no shutter needed for this menu check):
  power on -> COLOR -> pick ONE LUT row -> close menu -> power off -> card back
  to PC. Assistant will read `GF6OKTXT`, `GP0OKTXT`, GUI/MB/PEND markers and AP3.
- Release unchanged: no controlled labelled OFF vs LUT visible-JPG proof;
  `package_release=MUST_STOP`.

K.136 HYBRID6 CAMERA RESULT — FALLBACK KHÔNG CHẠY, `cur` BỊ GHI ĐÈ BỞI GUI 0 (29/11)
- User said: "đã xong, LUT không được giữ, các mode khác có màu giống nhau".
  No assistant card write. Card COLS stayed hybrid6
  `91012D0C...93C4`.
- Readback 20:02 (file mtime):
  * `GUMA.TXT = 0xEE000010` (20:02:30): GUI 16 entered `cs_stub_ma`.
  * `GUMJ.TXT = 0xEE000000` (20:02:32): a LATER GUI-to-enum call entered
    `cs_stub_mj` with GUI 0. This is the fp L stock re-query already seen in
    K.127; it overwrites `L->cur` away from 16 before the ITEM setter.
  * `GPENDTXT = 0xF4000000` (20:02:32): `L->pend == 0` at ITEM setter.
  * `GF6OKTXT` ABSENT, `AP3.TXT = 0xE3010000` row=0: hybrid6's `cur`-based
    fallback never fired, so no row/root write happened. The failure is now
    explained, not a new unknown.
  * `GE00.TXT = 0xF1000000`, `GENO.TXT = 0xF2000000`,
    `GMBG.TXT = 0xF5000000`: the setter still saw enum 0 / r6==0 and the
    enum->GUI helper returned GUI 0 for the value it was given.
  * `GP0OKTXT` still has the OLD 19:38 mtime/value from v7; hybrid6 is based on
    v6 and does not emit that marker. It is stale and must NOT be read as the
    hybrid6 setter state.
  * `LUT4.BIN` on the card now hashes `DE21B872697EE3F9E5F39477DC5F2333FD9EA210`
    (was `5A46478D...A59AA0` at install). The camera rewrote it during the
    user's menu session; assistant did not touch it. Any future builder must
    treat this hash as the new camera-owned baseline, not overwrite it.
- Conclusion: the intended `cur` signal is not durable across the fp L re-query.
  Next offline candidate must latch "GUI 16 was picked while `n==0`" at the
  GUI-to-enum stub itself (a reserved state slot, not `cur`), then consume that
  latch in `cs_stub_mc`. No card/package/golden/cube write in K.136.
- Release unchanged: `package_release=MUST_STOP`.

K.137 USER CLARIFICATION + HYBRID7 v2 OFFLINE (29/11)
- User added: "ở trial trước, lut nhảy về off, còn trial này thì lut nhảy về
  standard". This matches the K.136 markers: hybrid6 had `pend=0`, row=0,
  `GE00=0xF1000000` and `GMBG=0xF5000000`, so the COLOR tile/bank sat at
  standard (`0`) instead of the fpSup Off bank (`0xC`). The row-handled bank
  repair never ran because `GF6OKTXT` was absent. Hybrid6 therefore cannot be
  blamed for a NEW stock-mode regression: its row branch never executed.
- First hybrid7 build is archived at `analysis/out_cols_hybrid7_latch_20261129`
  (COLS `72D01802D86E26563D69C08CA3596967A967AB673CD56B8707D6AD5B24CC189D`,
  26116 B). It was superseded before install: a latch set during a normal
  `pend>=2` pick could remain and wrongly affect a later stock pick.
- Corrected `hybrid7 v2` is offline at
  `analysis/out_cols_hybrid7_latch_v2_20261129` (COLS
  `6E6358D9E8C8DE3F934B3AB77D2D3D546759B6F6A95AE72150992EB1C15BBFA0`,
  26108 B). Changes vs v6 only:
  * `cs_stub_ma`/`cs_stub_mj` latch `row=gui-15` into the already proven COLS
    scratch (`L+DAP_CAVE_OFF` -> `cave+0x40`) when GUI is in `[16,16+CS_MAX)`
    and the call is NOT the QS resync context. The later GUI 0 re-query cannot
    clear it. Sticky `GLATS.TXT` = `0xF8_00_row_gui`.
  * `cs_stub_mc` reads and CLEARS that latch on every ITEM setter, but uses it
    only when `pend==0` and `n>=row` and `rec[row]!=0`. Sticky `GLAOK.TXT` =
    `0xF9_nn_rr_gg`. On a hit it follows the unchanged row -> bank repair
    (`0xC` only in the row branch) -> stock root write path.
  * Stock GUI 0..15, OFF (`pend==1`), normal rows (`pend>=2`), QS and empty
    rows do not create a row. No matrix/LUT4/selector rewrite.
- Audit `AUDIT_HYBRID7_LATCH_V2_PASS` (0 failures): only colshare.c differs from
  v6, LUT4 sources identical to staged, all hybrid3/v6 semantic literals kept,
  `.text` relocations 0, VFP/NEON 0.
- Offline sim `OFFLINE_SIM_HYBRID7_LATCH_V2_PASS` 19/19: reproduces hybrid6's
  row=0/standard tile, shows hybrid7 row=1/off-bank/retained after the GUI 0
  re-query, and proves the latch is cleared on a normal `pend>=2` setter so a
  later stock pick does not inherit it.
- Installer `install_cols_hybrid7_v2_20261129.py` and rollback
  `restore_cols_hybrid6_after_hybrid7_v2_20261129.py` prepared but NOT RUN.
  Card remains hybrid6 `91012D0C...93C4`. LUT4.BIN is camera-owned at
  `DE21B872697EE3F9E5F39477DC5F2333FD9EA210`; the installer records and only
  verifies it unchanged, never writes it. Fresh explicit approval is required.
  `package_release=MUST_STOP` unchanged.

K.138 HYBRID7 v2 INSTALLED AFTER FRESH EXPLICIT APPROVAL (29/11)
- User selected "Cho cài hybrid7 v2". Installer
  `install_cols_hybrid7_v2_20261129.py` ran OK. Only `E:/fpSup/COLS.BIN`
  changed:
  * new COLS sha256 `6E6358D9E8C8DE3F934B3AB77D2D3D546759B6F6A95AE72150992EB1C15BBFA0`
    (26108 B);
  * backup `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID7_V2_20261129.bak` =
    hybrid6 `91012D0C4AEF41E610A410987CF7B9951FEBBC7FE5AEDC07B5093BA94D1F13C4`;
  * LUT4.BIN unchanged during install:
    `DE21B872697EE3F9E5F39477DC5F2333FD9EA21078F1D009F259BDF0559C0A17`.
- Rollback ready: `restore_cols_hybrid6_after_hybrid7_v2_20261129.py`.
- Next user step (camera only; no shutter needed for this menu check): power
  on -> COLOR -> pick ONE LUT row -> close menu -> power off -> card back to
  PC. Assistant will read `GLATSTXT`, `GLAOKTXT`, `GUMA/GUMJ`, `GPENDTXT`,
  `GE00/GENO`, `GMBGTXT` and `AP3`. Success needs `GLAOKTXT` present and
  `AP3 row != 0`; Off-bank evidence is `GMBGTXT`/`GE00` plus the row repair.
- Also please report whether stock modes standard..FOV Yellow are distinct
  again and whether the COLOR tile stays Off with the row selected.
- Release unchanged: no controlled labelled OFF vs LUT visible-JPG proof;
  `package_release=MUST_STOP`.

K.139 INCIDENT: HYBRID7 v2 HANGS CAMERA ON COLOR BUTTON — DO NOT REINSTALL (29/11)
- User result: "đã xong, máy treo sau khi bấm nút color". No assistant card
  write after the K.138 install. Card COLS is still hybrid7 v2
  `6E6358D9...BBFA0`; LUT4 still `DE21B872...`.
- Readback 20:13:
  * boot markers fresh: AP0/1/3/6/7/8 at 20:13:26-28, GUIB/STG at 20:13:26;
  * `GMOPNTXT` and `GMBGTXT` fresh at 20:13:42 -> menu-open stub and the
    enum->GUI helper ran;
  * `GUMJ.TXT = 0xEE000000` fresh at 20:13:42 -> the GUI->enum stub ran with
    GUI 0;
  * `GLATSTXT` and `GLAOKTXT` ABSENT -> no added-row GUI 16 and no ITEM
    setter happened before the hang;
  * GE00/GENO/GUIE/GPEND/GSCT/GUMA are stale from the earlier hybrid6 session.
- Therefore the hang occurred on the STOCK GUI-0 path, before the row/latch
  logic could be used. hybrid7 v2's new latch block in `cs_stub_ma/mj` runs on
  EVERY GUI call and touches `r0/r2/r5/r6` WITHOUT saving/restoring them. The
  stock stub's common block does not use those registers, but the original
  caller may: unlike the existing probe_asm, this new block has no push/pop.
  This is the leading code-level suspect; exact runtime hang mechanism is NOT
  yet proven (do not claim proof).
- Decision: hybrid7 v2 is UNSAFE / DO NOT REINSTALL. Do not write COLS again
  without fresh explicit approval. Rollback script
  `restore_cols_hybrid6_after_hybrid7_v2_20261129.py` remains ready; hybrid6
  is the last build that completed a COLOR pick without hanging. No package,
  flash, golden, cube or AP action.
- Next offline fix candidate must preserve every touched register around the
  latch block (push/pop {r0,r2,r5,r6} inside cs_stub_ma/mj) before any further
  install is considered. `package_release=MUST_STOP` unchanged.

K.140 R1 DISASSEMBLY PROOF + HYBRID7 v3 SAFE OFFLINE (29/11)
- R1 code evidence from `out_cols_hybrid7_latch_v2_20261129/build_records/cols.o`:
  * `cs_stub_mj` is a tail-call stub: probe_asm pushes `{r0,r1,r2,r3,r4,r5,r6,
    r7,r12,lr}` at 0x10 and pops it at 0xd4, then the v2 latch begins at 0xd8.
  * On the GUI-0 path the object executes `mov r5, r1` at 0xe4 and `blo 0x228`
    at 0xec, i.e. it leaves callee-saved `r5` clobbered for the stock function
    entered via `pop {pc}`. There is NO `pop {r0,r2,r5,r6}` anywhere in the
    object. This is direct code evidence, not a guess: it matches the hang on
    the stock GUI-0 path where `GUMJ=0xEE000000` was fresh and `GLATSTXT`/
    `GLAOKTXT` were absent.
- An initial push/pop draft of v3 was rejected before build: its early branches
  jumped to a label AFTER the pop, producing a stack imbalance on the same
  GUI-0 path. It was never installed.
- Corrected offline build `out_cols_hybrid7_latch_v3_20261129`: COLS
  `2CA5E9ADE9DBE5788DBD1259445F2B579E351C2E0ACDD4C743C6583C26FED9D9`
  (26124 B). Only colshare.c differs from v6; staged LUT4 source is unchanged
  and no cube/golden/AP/card write occurred.
  * `cs_stub_ma`/`cs_stub_mj` now push `{r0,r2,r5,r6}` at latch entry and use a
    SINGLE common exit (`72:` for ma, `73:` for mj) that carries the pop. Every
    one of the five early paths (no scratch, GUI<16, GUI>=28, QS context, and
    the taken path through `mov r1,r5`) reaches that pop.
- Audit `AUDIT_HYBRID7_LATCH_V3_SAFE_PASS` (0 failures): source delta limited to
  colshare.c, all hybrid3/v6 semantic literals retained, `.text` relocations 0,
  VFP/NEON 0, exactly 2 register saves and 2 restores in the object.
- Offline sim `OFFLINE_SIM_HYBRID7_LATCH_V3_SAFE_PASS` 19/19 (same semantics as
  v2; register safety is not a semantic change).
- R1 disassembly verification `VERIFY_H7_V3_COMMON_EXIT_PASS`: `cs_stub_mj`
  `blo@0xf0 -> 0x228 = common_pop@0x228`; `cs_stub_ma` `blo@0x328 -> 0x468 =
  common_pop@0x468`. The GUI-0 branch cannot skip the pop.
- NO INSTALL. Card still holds the unsafe/hanging hybrid7 v2
  `6E6358D9...BBFA0`. Fresh explicit approval is required for any card write.
  Two options await the user: (a) rollback now to hybrid6 (last build known to
  complete a COLOR pick) via
  `restore_cols_hybrid6_after_hybrid7_v2_20261129.py`, or (b) install v3 safe
  after rollback. `package_release=MUST_STOP` unchanged.

K.141 USER DECISION: KEEP v2 ON CARD — NO CARD WRITE (29/11)
- Offered three card actions (rollback to hybrid6 / rollback+install v3 safe /
  keep v2). User selected "Giữ nguyên v2". No installer, rollback script or
  any card write was run after this decision.
- Read-only hash check after the decision: COLS.BIN still
  `6E6358D9E8C8DE3F934B3AB77D2D3D546759B6F6A95AE72150992EB1C15BBFA0`
  (26108 B, unsafe/hangs on COLOR); LUT4.BIN still
  `DE21B872697EE3F9E5F39477DC5F2333FD9EA21078F1D009F259BDF0559C0A17`.
- Prepared but NOT RUN and still valid whenever approval is given:
  `restore_cols_hybrid6_after_hybrid7_v2_20261129.py`,
  `install_cols_hybrid7_v3_safe_20261129.py` (refuses unless card is hybrid6),
  `restore_cols_hybrid6_after_hybrid7_v3_safe_20261129.py`.
- Work continues OFFLINE only. `package_release=MUST_STOP` unchanged.

K.142 R1 SOURCE CHECK: STOCK MODES LOOKING THE SAME (29/11, offline only)
- Proven from `_fpSup_full_src/fpSup/colshare/colshare.c`:
  * `color_setting()` = `rd((*SET_SEL ? SET_B : SET_A) + OFF_COLOR)` with
    `OFF_COLOR = 0x12C` (lines 552-555, 87).
  * `sync()` sets `L->active` ONLY inside `if (color_setting() == 0xCu)`
    (line 841). With any other bank value, active stays 0, so
    `guitab[2*15+1] = 15 + active = 15` and `show(L, active)` calls
    `root_write(L, 0, 0)` (lines 864-870).
  * Added rows exist only under enum 0xC: init writes
    `L->guitab[2*g] = 0xCu` for `g >= CS_STOCK` (line 1125).
  * `root_write()` restores ONLY the words of the previous `shown_rec` from
    `root_stock`, then publishes (lines 572-583). `show()` returns early if
    `L->down` is set (line 586), and power-off sets `down=1` after
    `root_write(L,0,0)` (lines 975-976).
- Proven from `DUMP_R1_ANALYSIS_20261127.md`/`COLS_SITE_MAP_FPL.md`: on this
  camera `SET_SEL=0xC31B81F8` byte `0x00`, `SET_A=0xC31B1EE8` with
  `+0x12C=0x0C`, `SET_B=0xC31B7814` with `+0x12C=0x00`. So selector 0 = Off
  bank; selector 1 = standard bank.
- Applying the hybrid6 readback (K.136): `AP3 row=0`, `GF6OKTXT` absent. The
  bank repair lives only in the `r2 != 0` row branch, so it never ran and the
  selected bank was left at `0`, i.e. `color_setting()!=0xC`. By the source
  above `sync()` then keeps `active=0` for every stock mode. This is consistent
  with the user's "LUT fell to standard" and "stock modes look the same" on
  hybrid6, and it does NOT require a new fpSup matrix defect.
- NOT proven (do not claim): the exact per-pixel reason the stock modes became
  indistinguishable, and whether hybrid7 v3 removes that symptom. Both need a
  controlled labelled OFF vs LUT JPG pair on a build that completes a COLOR
  pick without hanging. `package_release=MUST_STOP` unchanged; no card write.

K.143 HYBRID8 FIXED BOUND: ROOT-CAUSE CANDIDATE, OFFLINE ONLY (29/11)
- Direct R1 chain for the failed COLOR pick (no new matrix defect claimed):
  the shared GUI->enum tail in `cs_stub_ma`/`cs_stub_mj` rejects `gui >= L->n+16`.
  `sync()` does not run while the COLOR menu is open, so at GUI pick 16 `L->n`
  was still 0 (K.129/K.136); the pick produced `pend=0` (`GP0OKTXT 0xF7010010`
  showed `n=1` only afterwards at the setter). With `pend=0` the hybrid6/v6
  setter kept the old row 0, wrote the stock root and left the bank at standard
  (`AP3 row=0`, `GF6OKTXT` absent). Per K.142 that leaves `sync()`'s `active=0`
  for stock modes and reproduces "fell to standard / modes look alike".
  hybrid6's `L->cur` fallback never fired because the later stock GUI-0 query
  overwrote `cur` (K.136), but `pend` was already lost.
- Candidate `analysis/out_cols_hybrid8_fixed_bound_20261129/COLS.BIN`:
  25092 B, SHA256 `BC28F17F516831FED36032D2818BE438383A6226A768DEBC5721ED43239689B8`.
  Built from the v6 diagnostic base (the hybrid6 core WITHOUT the `cur`
  fallback) with exactly one semantic change in the shared GUI->enum tail:
  `L->n + 16` -> fixed `16 + CS_MAX` = 28, matching `CS_GUI_N`/`S_GCNT=0x1C`.
  Thus GUI 16..27 always map to `pend=2..13` and row 1..12. No latch, no
  scratch/cave, no new registers; QS context gate, `r6==0` setter gate, `rec`
  handling, bank repair (`0xC` only in the row branch), root path and LUT4
  sources are unchanged.
- Checks: `AUDIT_HYBRID8_FIXED_BOUND_PASS` (0 failures, `.text` relocations 0,
  VFP/NEON 0, LUT4 source identical to staged); `OFFLINE_SIM_HYBRID8_FIXED_BOUND_PASS`
  50/50 (reproduces hybrid6 `pend=0/row=0/standard`, then hybrid8 `pend=2/row=1/
  off-bank/retained`, plus stock 0..14, OFF 15, QS 15, last row 27, out of range,
  empty record, wrong enum, no stale state); `VERIFY_H8_FIXED_BOUND_VS_V6_PASS`
  whole-object R1 diff against the v6 object that completed COLOR picks: the
  ONLY instruction change is `[ldr r2,[r3,#4]; add r2,r2,#16]` -> `[mov r2,#28]`;
  probe push/pop counts stay 12/12 and no v2 latch pattern (`mov r5,r1`,
  `cmp r5,#16`, `push/pop {r0,r2,r5,r6}`) is introduced.
- Prepared but NOT RUN: `install_cols_hybrid8_fixed_bound_20261129.py` (refuses
  unless the card is hybrid6 `91012D0C...93C4` and all three PASS reports are
  present; backs up COLS, verifies LUT4 unchanged) and
  `restore_cols_hybrid6_after_hybrid8_fixed_bound_20261129.py`. Both compile
  cleanly (`py_compile`). No install, flash, golden, cube, AP or package write.
- Read-only card check after preparation: COLS still unsafe hybrid7 v2
  `6E6358D9...BBFA0` (26108 B); LUT4 still camera-owned `DE21B872...`.
  Approval sequence if requested: (1) existing
  `restore_cols_hybrid6_after_hybrid7_v2_20261129.py` from v2 -> hybrid6,
  (2) `install_cols_hybrid8_fixed_bound_20261129.py`. Fresh explicit approval
  is required before step 1. `package_release=MUST_STOP` unchanged until a
  labelled OFF vs LUT JPG pair proves the visible result.

K.144 APPROVED STEP 1: v2 -> HYBRID6 ROLLBACK RAN (29/11)
- User replied "ok" to the proposed sequence, treated as fresh approval for
  exactly: rollback v2 -> hybrid6, then install hybrid8. Read-only precheck
  passed: card COLS was v2 `6E6358D9...BBFA0`, rollback source was hybrid6
  `91012D0C...93C4`, hybrid8 source/reports all present, install backups absent.
- Ran `analysis/restore_cols_hybrid6_after_hybrid7_v2_20261129.py` ->
  `ROLLBACK_OK_HYBRID6`. Only `E:/fpSup/COLS.BIN` changed:
  * card COLS now 25444 B, `91012D0C4AEF41E610A410987CF7B9951FEBBC7FE5AEDC07B5093BA94D1F13C4` (hybrid6);
  * v2 safely backed up to
    `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID7_V2_ROLLBACK_20261129.bak`
    = `6E6358D9E8C8DE3F934B3AB77D2D3D546759B6F6A95AE72150992EB1C15BBFA0`;
  * LUT4.BIN unchanged during rollback:
    `DE21B872697EE3F9E5F39477DC5F2333FD9EA21078F1D009F259BDF0559C0A17`.
- Next approved step only: run `install_cols_hybrid8_fixed_bound_20261129.py`.
  No flash/golden/cube/AP/package action. `package_release=MUST_STOP` unchanged.

K.145 APPROVED STEP 2: HYBRID8 INSTALLED (29/11)
- Ran `analysis/install_cols_hybrid8_fixed_bound_20261129.py` ->
  `INSTALL_OK_HYBRID8_FIXED_BOUND`. It backed up the hybrid6 COLS first and
  changed only `E:/fpSup/COLS.BIN`:
  * card COLS now 25092 B,
    `BC28F17F516831FED36032D2818BE438383A6226A768DEBC5721ED43239689B8`
    (hybrid8 fixed bound);
  * backup `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID8_FIXED_BOUND_20261129.bak`
    = hybrid6 `91012D0C4AEF41E610A410987CF7B9951FEBBC7FE5AEDC07B5093BA94D1F13C4`;
  * LUT4.BIN unchanged during install:
    `DE21B872697EE3F9E5F39477DC5F2333FD9EA21078F1D009F259BDF0559C0A17`.
- Read-only post-install card check confirms the hashes above. All `*.TXT`
  markers are still stale from the 20:13 hybrid7 v2 session; no camera power-on
  or COLOR pick has happened on hybrid8 yet, so they are NOT evidence for or
  against this build.
- Rollback ready: `analysis/restore_cols_hybrid6_after_hybrid8_fixed_bound_20261129.py`
  (backs up hybrid8 COLS, restores the hybrid6 backup). No flash/golden/cube/AP/
  package action. `package_release=MUST_STOP` unchanged.
- Next user step (camera only, no shutter needed for this menu check): power on
  -> COLOR -> pick ONE LUT row -> close menu -> power off -> card back to PC.
  Assistant will read fresh `GUMA/GUMJ`, `GPENDTXT`, `GE00/GENO`, `GMBGTXT`,
  `AP3`, `GSCT` and any new markers. Success needs a fresh row path with
  `AP3 row != 0` and Off bank; also report whether stock modes are distinct
  again and whether the COLOR tile stays Off. Release still additionally needs
  a labelled OFF vs LUT visible-JPG pair.

K.146 HYBRID8 RUNTIME FAILURE — R1 ROOT CAUSE FOUND (29/11, no card write)
- User result after the hybrid8 COLOR test: still no retained LUT and stock
  modes look alike. Read-only card check (20:42 markers, all fresh):
  * `GUMA.TXT = GUMJ.TXT = 0xEE000010` -> both GUI->enum stubs ran;
  * `GPENDTXT = 0xF4000000` -> `L->pend == 0` at the ITEM-gated setter;
  * `GE00.TXT = 0xF1000000`, `GENO.TXT`, `GUIE.TXT = 0xEA000000`, `GMBG.TXT`
    fresh, `GE0C.TXT` absent -> setter enum was 0, not 0xC;
  * `AP3.TXT = 0xE3010000` (row=0), `GSCT.TXT = 0xF000001C`.
  So the fixed bound did NOT create `pend=2`; the row path still never ran.
- R1 source proof from `H8_PATCHED_COLSHARE_20261129.c` (generated source of the
  installed binary):
  * `cs_stub_mj` lines 234-238 and `cs_stub_ma` lines 315-318 compute the
    diagnostic marker `r1 = 0xEE000000 | (gui & 0xFF)` BEFORE
    `push {r0-r7, r12, lr}`. The pushed value of `r1` is therefore the MARKER,
    not the GUI. The matching `pop` at lines 310 / 390 restores that marker.
  * `cs_stub_mj` then loads `ip = 0xC06BE338u` and branches to the common bound
    block inside `cs_stub_ma` (lines 311-312, 392-408). That block compares the
    restored `r1` with `15` and `28`. With the observed `r1 = 0xEE000010`
    (unsigned > 28), `bhs 2f` is taken, `r2 = 0`, then `str r2,[r3,#12]` stores
    `pend = 0` (`strne r1,[r3,#16]` also stores the marker into `cur`).
  * This is direct source+marker evidence, not speculation: the fresh
    `GUMJ=0xEE000010` is exactly the value the bound block sees. The v6
    diagnostic probe itself corrupted the GUI argument and made every hybrid
    derived from v6 ignore added rows; changing `L->n+16` to 28 could not help.
- NOT claimed: the exact per-pixel cause of identical stock modes. The proven
  chain (`pend=0` -> row 0 -> stock root/bank 0 -> `sync()` active 0 per K.142)
  remains the explanation; K.142 already ties it to standard-looking output.
- Card is unchanged hybrid8 `BC28F17F...B8`; LUT4 unchanged. No install,
  rollback, flash, golden, cube, AP or package action. `package_release=MUST_STOP`.
- Required next offline fix: move the two GUI marker computations AFTER the
  `push` in `cs_stub_mj`/`cs_stub_ma`, so `pop` restores the original GUI for
  the bound/pend logic. Rebuild + audit + sim + R1 object check before asking
  for any new approval.

K.147 HYBRID9 OFFLINE BUILD (29/11, no card write)
- Built `analysis/build_cols_hybrid9_preserve_gui_20261129.py` on top of
  hybrid8. The only source delta is in `cs_stub_mj`/`cs_stub_ma`: the three
  diagnostic marker instructions (`and r1,r1,#0xFF`, `ldr r2,=0xEE000000`,
  `orr r1,r1,r2`) now sit AFTER `push {r0-r7,r12,lr}`, immediately before the
  existing `str r1,[r5]`. The saved/original GUI is thus restored by `pop`.
- Output `analysis/out_cols_hybrid9_preserve_gui_20261129/COLS.BIN`: 25092 B,
  SHA256 `964E3C97E10D23A0413439BCF842F885F32E3E6C78190A4490C6000792E1E041`.
  Builder reported `OFFLINE_STAGED_TRIAL_GENERATED`, `runtime_proof=NO_EVIDENCE`,
  `package_release=MUST_STOP`. No install. Audit/sim/R1 object verification next.

K.148 HYBRID9 OFFLINE CHECKS PASS — READY, NOT INSTALLED (29/11)
- `AUDIT_HYBRID9_PRESERVE_GUI_PASS`: only colshare.c differs from hybrid8 and
  exactly as intended; every other COLS file and all LUT4 sources unchanged;
  `.text` relocations 0; VFP/NEON 0; fixed bound, QS gate, `r6==0`, bank repair,
  root path and all diagnostic setters retained; no latch/cur/stale-bound literal.
- `OFFLINE_SIM_HYBRID9_PRESERVE_GUI_PASS` 69/69: reproduces hybrid8's observed
  `0xEE000010 -> pend=0 -> row=0 -> standard`, then hybrid9's `GUI 16 -> pend=2
  -> row=1 -> off bank -> retained` even after the later GUI-0 re-query. Stock
  GUI 0..14, OFF 15, QS 15, row 27, out-of-range, empty record, wrong enum and
  no-stale-state checks all pass.
- R1 `VERIFY_H9_GUI_AFTER_PUSH_PASS` on compiled objects:
  * instruction multiset is IDENTICAL to hybrid8 (only ORDER changed);
  * `cs_stub_mj`: hybrid8 `and@0x4 < push@0x10`; hybrid9 `push@0x4 < and@0x20 <
    orr@0x28 < write@0x2c < pop@0xd4`;
  * `cs_stub_ma`: hybrid8 `and@0xe4 < push@0xf0`; hybrid9 `push@0xe4 < and@0x100
    < orr@0x108 < write@0x10c < pop@0x1b4`;
  * zero pre-push GUI markers in both stubs, zero latch patterns, fixed bound
    `mov r2,#28` and `cmp r1,#15` still present.
  This directly removes the K.146 cause without adding/removing instructions.
- Prepared but NOT RUN: `install_cols_hybrid9_preserve_gui_20261129.py` (accepts
  only the current hybrid8 COLS `BC28F17F...B8`, backs it up, verifies LUT4
  unchanged) and `restore_cols_hybrid8_after_hybrid9_preserve_gui_20261129.py`.
  Both compile cleanly. Card remains hybrid8; LUT4 remains `DE21B872...`.
  Fresh explicit approval is required. `package_release=MUST_STOP` unchanged.
- After approval, the camera test is the same: COLOR -> pick ONE LUT row ->
  close -> power off -> card back. Required fresh evidence: `GUMA/GUMJ=0xEE000010`
  AND `GPENDTXT` no longer `0xF4000000`, `AP3 row != 0`, Off bank, and user
  confirmation that stock modes differ. Release still needs labelled JPG proof.

K.149 APPROVED INSTALL: HYBRID9 ON CARD (29/11)
- User selected "Cài hybrid9 (Recommended)" in response to the K.148 question.
  Read-only precheck passed: card COLS was hybrid8 `BC28F17F...B8`, source was
  hybrid9 `964E3C97...E041`, LUT4 unchanged, both install/rollback backup names
  absent, all three PASS reports present.
- Ran `analysis/install_cols_hybrid9_preserve_gui_20261129.py` ->
  `INSTALL_OK_HYBRID9_PRESERVE_GUI`. Only `E:/fpSup/COLS.BIN` changed:
  * card COLS now 25092 B,
    `964E3C97E10D23A0413439BCF842F885F32E3E6C78190A4490C6000792E1E041`;
  * backup `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID9_PRESERVE_GUI_20261129.bak`
    = hybrid8 `BC28F17F516831FED36032D2818BE438383A6226A768DEBC5721ED43239689B8`;
  * LUT4.BIN unchanged during install:
    `DE21B872697EE3F9E5F39477DC5F2333FD9EA21078F1D009F259BDF0559C0A17`.
- Read-only post-install check confirms the hashes. Current `*.TXT` markers are
  still stale from the 20:42 hybrid8 session; no camera power-on/COLOR pick has
  happened on hybrid9 yet, so they are not evidence for or against hybrid9.
- Rollback ready:
  `analysis/restore_cols_hybrid8_after_hybrid9_preserve_gui_20261129.py`, then
  the existing hybrid8 -> hybrid6 rollback if needed. No flash/golden/cube/AP/
  package action. `package_release=MUST_STOP` unchanged.
- Next user step: power on -> COLOR -> pick ONE LUT row -> close menu -> power
  off -> card back to PC. Then read fresh markers. Key discriminator: with the
  same GUI 16 pick, `GUMA/GUMJ=0xEE000010` should now coexist with a pend that
  is NOT 0 (`GPENDTXT` no longer `0xF4000000`) and `AP3 row != 0`.

K.150 HYBRID9 RUNTIME: PEND FIXED, SETTER GATE NOW REJECTS 0xC (29/11)
- User result: "LUT nhảy lại về color off". Read-only card check (fresh 20:50):
  * boot markers AP0..AP8 20:50:24; `AP3=0xE3010000` remains a BOOT-time
    snapshot (row=0 before the pick), not evidence about the later setter.
  * `GUMA.TXT = GUMJ.TXT = 0xEE000010` (20:50:42) -> GUI 16 reached both stubs.
  * `GPENDTXT = 0xF4000002` (20:50:42) -> `pend=2` at the ITEM setter. The
    K.146/K.148 GUI-marker bug is FIXED; the row was computed.
  * `GE0C.TXT = 0xF1000C0C`, `GENO.TXT = 0xF2000C0C` (20:50:42) -> the relevant
    setter call had `r6 == 0xC` (fpSup's OFF/new-enum). `GE00.TXT = 0xF1000000`
    at 20:50:32 is from an earlier setter call with `r6 == 0`.
  * `GMBG.TXT = 0xF500000F` (20:50:44) is the RAW enum->GUI helper result,
    written BEFORE `cs_stub_mb`'s `cmp r0,#15 / addne r0,r1,#15` remap
    (source lines 417-498), so by itself it does not prove the final tile.
- R1 source proof from `H8_PATCHED_COLSHARE_20261129.c` (same setter in hybrid9),
  lines 995-1008: `pend=2` computes `r2 = pend-1 = 1`, but the hybrid2-era gate
  `cmp r6,#0; movne r2,#0` (lines 1004-1005) zeroes `r2` whenever the enum is
  not 0. With the GUI value now preserved, the GUI->enum path returns `0xC`, so
  the row is discarded: `str r2,[r3,#8]` writes active=0, the row/root/bank
  branch is skipped, and `cs_stub_mb` sees active=0 so it cannot remap raw OFF
  GUI 15 to the row GUI. This directly explains the user's "nhảy về color off".
- The `r6==0` gate was adopted in K.128 only because the diagnostic probe bug
  made the setter LOOK like it saw 0. That premise is now disproved by the
  fresh `GE0C=...0C` marker; no matrix/LUT4 defect is claimed.
- Card remains hybrid9 `964E3C97...E041`; LUT4 unchanged. No install, rollback,
  flash, golden, cube, AP or package action. `package_release=MUST_STOP`.
- Required next offline fix: in `cs_stub_mc` accept BOTH observed OFF encodings
  (`r6==0` and `r6==0xC`) instead of only `0`, leaving pend mapping, bank repair,
  root write and all matrix/apply semantics untouched. Rebuild + audit + sim +
  R1 object check before asking for approval.

K.151 HYBRID10 OFFLINE BUILD (29/11, no card write)
- Built `analysis/build_cols_hybrid10_accept_both_gate_20261129.py`. The only
  source delta from hybrid9 is in `cs_stub_mc`: the setter gate now accepts
  `r6==0` OR `r6==0xC` (`cmp r6,#0; cmpne r6,#0xC; movne r2,#0`).
- Output `analysis/out_cols_hybrid10_accept_both_gate_20261129/COLS.BIN`:
  25100 B, SHA256 `3883E2AE577CF1FEC658E2EA302192DFB3BA470C822A38E52A793494A6554928`.
  Builder reported `OFFLINE_STAGED_TRIAL_GENERATED`, `runtime_proof=NO_EVIDENCE`,
  `package_release=MUST_STOP`. No install. Audit/sim/R1 object check next.

K.152 HYBRID10 AUDIT PASS (29/11, no card write)
- First audit run reported `FAIL semantic_literal_lost: 0xF200000C`. This was an
  AUDIT-SCRIPT expectation error, not a binary defect: the proven `GENO` marker
  `0xF2000C0C` is formed by `orr r1,r1,0xF2000000`, so the source literal is
  `0xF2000000` (same as hybrid8/9). Corrected the audit expectation only; the
  already-built COLS hash `3883E2AE...4928` is unchanged.
- `AUDIT_HYBRID10_ACCEPT_BOTH_GATE_PASS`: only colshare.c differs from hybrid9
  and exactly by the dual OFF gate; every other COLS file and all LUT4 sources
  unchanged; `.text` relocations 0; VFP/NEON 0; fixed bound 28, GUI-preserve
  marker order, bank repair, root write, QS gate and all setter/effect gates
  retained; no latch/cur/stale-bound literal. Next: sim + R1 object check.

K.153 HYBRID10 SIM + R1 OBJECT PASS (29/11, no card write)
- First sim run failed one EXPECTATION, not the candidate: it labelled the
  hybrid9 failed state as `bank=0xC/tile=off`. Source `cs_stub_mb:493-498`
  shows bank (root/effect) and displayed GUI tile are different: with enum
  `0xC` raw GUI is 15 and is remapped to `15+row` ONLY when a row is active.
  Corrected the R2 model; binary hash unchanged `3883E2AE...4928`.
- `OFFLINE_SIM_HYBRID10_ACCEPT_BOTH_GATE_PASS` 85/85:
  * reproduces hybrid8 `0xEE000010 -> pend=0`;
  * reproduces hybrid9 `pend=2` but `r6==0xC` rejected -> raw GUI 15, row 0,
    tile OFF, not retained (matches the user's report);
  * hybrid10 `r6==0xC` accepted -> row 1, bank Off, `tile_gui=16`, retained
    even after a later GUI-0 re-query;
  * old `r6==0` reading also accepted and retained; other enums refused;
  * stock GUI 0..14, OFF 15, QS 15, row 27, out-of-range, empty record and
    no-stale-state checks pass.
- R1 `VERIFY_H10_DUAL_GATE_PASS` on compiled objects: complete normalized
  mnemonic stream of hybrid10 == hybrid9 + exactly ONE inserted instruction
  `cmpne r6,#12`, placed between `cmp r6,#0` and `movne r2,#0`. Instruction
  count 7562 -> 7563; branch/literal-pool address shifts normalized. Fixed
  bound 28, GUI bound 15, bank Off 0xC, bank write +0x12C, no latch patterns
  and both GUI-after-push stubs survive. No matrix/LUT4/apply change.
- Card remains hybrid9 `964E3C97...E041`; LUT4 remains `DE21B872...`.
  `package_release=MUST_STOP`. Installer/rollback being prepared, not run.

K.154 HYBRID10 INSTALL/ROLLBACK PREPARED — NOT RUN (29/11)
- Created and py_compile-checked:
  * `analysis/install_cols_hybrid10_accept_both_gate_20261129.py` — accepts only
    the current hybrid9 COLS `964E3C97...E041`, backs it up, requires all three
    PASS reports, writes hybrid10 `3883E2AE...4928`, and verifies LUT4 unchanged;
  * `analysis/restore_cols_hybrid9_after_hybrid10_accept_both_gate_20261129.py`
    — rollback hybrid10 -> hybrid9 with its own pre-rollback backup.
- Read-only precheck: card COLS is hybrid9, source is hybrid10, LUT4 is
  `DE21B872...`, both backup names absent, all reports present. No install.
- Card remains hybrid9; LUT4 unchanged. Fresh explicit approval is required.
  `package_release=MUST_STOP` unchanged.
- After approval the camera test is the same pick-one-LUT-row flow. Expected
  discriminator: fresh `GE0C`/`GENO` still `...0C`, `GPENDTXT=0xF4000002`, and
  now `AP3 row != 0` plus a LUT-row COLOR tile (not OFF). Final release still
  requires labelled JPG OFF vs LUT proof.

K.155 APPROVED INSTALL: HYBRID10 ON CARD (29/11)
- User selected "Cài hybrid10 (Recommended)" in response to the K.154 question.
  Ran `analysis/install_cols_hybrid10_accept_both_gate_20261129.py` ->
  `INSTALL_OK_HYBRID10_ACCEPT_BOTH_GATE`. Only `E:/fpSup/COLS.BIN` changed:
  * card COLS now 25100 B,
    `3883E2AE577CF1FEC658E2EA302192DFB3BA470C822A38E52A793494A6554928`;
  * backup `analysis/backups/COLS_BIN_CARD_BEFORE_HYBRID10_ACCEPT_BOTH_GATE_20261129.bak`
    = hybrid9 `964E3C97E10D23A0413439BCF842F885F32E3E6C78190A4490C6000792E1E041`;
  * LUT4.BIN unchanged:
    `DE21B872697EE3F9E5F39477DC5F2333FD9EA21078F1D009F259BDF0559C0A17`.
- Read-only post-install hashes confirm all three values above. Existing `*.TXT`
  markers are still from the hybrid9 20:50 session; no hybrid10 camera test yet.
- Rollback chain ready: hybrid10 -> hybrid9 (K.154 script), then hybrid9 -> H8
  -> H6 if needed. No flash/golden/cube/AP/package action.
  `package_release=MUST_STOP` unchanged.
- Next user step: power on -> COLOR -> pick ONE LUT row -> close menu -> power
  off -> card back. Required fresh evidence: `GUMA/GUMJ=0xEE000010`,
  `GPENDTXT=0xF4000002`, `GE0C/GENO` with `...0C`, `AP3 row != 0`, and user
  confirmation the COLOR tile shows the LUT row (not OFF) and stock modes differ.

K.156 LOW-SATURATION REPORT — SELECTED KODAK LUT IS THE CAUSE (29/11)
- User report after hybrid10 test: LUT persisted and colour changed, but "màu đổi
  rất ít và saturation rất thấp". Read-only card audit (no write):
  * markers AP0=`0xE04C0001` -> key=0, sup=0x4C, lvb_cur=1;
    AP3=`0xE3030001` -> n=3, row=1; AP7/AP8=1, CD=`B0000000`,
    STG=`B0008000`, GE0C/GENO=`...0C`, GPENDTXT=`F4000002`.
  * `LUT4.BIN` is camera-owned and now `449DF99CD77469EE2F4417FCC9C564AC63DBB2AC1212D0B624984D04B1C76E67`
    (653248 B), not the installed `29559DF4...`/earlier `DE21B872...` snapshot.
    Catalogue now count=7, active=0, checksum=`0x11EAACC3` (camera imported the
    four extra .cube files and rewrote its own catalogue). Entry 0 is unchanged:
    `00_Kodak_Portra_400.cube`, flags=0x0F, color=6, gamma=1, amount=100,
    matrix=1 (Off), user color/gamma/matrix=6/1/1.
- New offline script `analysis/audit_selected_lut_saturation_20261129.py`
  (py_compile OK) reads the selected JFT and chart in fpSup's interleaved
  target/fit order (`jft.py chart_values`, `lvb.c JFC1`):
  * `21741000bf829425.JFT` for the selected Kodak row: color=6, gamma=1,
    amount=100, matrix=1, JFIT=7, match 99%. Chart mean HSV saturation
    target/fit = 0.573/0.573; independent sRGB-Lab dE mean 0.39, max 3.56.
    There is NO fit/apply desaturation: the hardware tables reproduce the
    cube target's saturation.
  * Direct evaluation of the user's `.cube` on the same 24 ColorChecker sRGB
    inputs: mean HSV saturation input 0.424 -> Kodak output 0.391 (delta
    -0.033). Fuji is 0.429 (delta +0.005); CineStill 800T is 0.487
    (delta +0.063). So the weak saturation matches the chosen Portra-400
    creative look, not a hybrid10 gate/conversion defect.
- Hybrid10 remains installed; no COLS/LUT4/cube/marker write by the assistant in
  K.156. To judge a stronger look, pick `02_CineStill_800T_Night_Glow` (or Fuji)
  as a *new controlled test* and compare against OFF. `package_release=MUST_STOP`
  unchanged: final release still needs the labelled JPG OFF vs LUT pair.

K.157 CINESTILL TEST CHOICE — AUDITED JFT MISSING ON CARD (29/11)
- User chose CineStill 800T for the next saturation comparison. Read-only check
  before any instruction to pick it:
  * Catalogue row 2 is `02_CineStill_800T_Night_Glow.cube`, identity
    `43414d312a741000...4ca4a3ce`; fpSup `jft.path_for` / `lvb_jpath` maps it to
    `E:/fpSup/LUTDATA/2a7410004ca4a3ce.JFT`.
  * That file is ABSENT on the card. The three present JFTs are Kodak
    `21741000bf829425`, Fuji `2a7410008f8fc148`, and the diagnostic
    `ZZ_RBSWAP` `3c7410006c67249b`. Picking CineStill now would take
    `library_load_index`'s non-JFT branch (`imp_asset` + in-camera fit), NOT the
    audited `.cube -> JFT -> apply` path required by R4.
- Audited source exists offline:
  `analysis/jft_fpSup_native/full/fpSup/LUTDATA/2a7410004ca4a3ce.JFT`,
  12856 B, SHA256
  `54E5FBF1CE61489ADCAD276422A1273722D4F2B3DEAF498A105BDE42CD4DDE83`,
  JFIT header key `(color=6, gamma=1, amount=100, matrix=1, JFIT=7)`, stats
  `(20,38,55)`, chart 98%; the same bytes are in the pre-conv backups.
- Prepared and py_compile-checked, NOT RUN:
  * `analysis/install_jft_cinestill_missing_20261129.py` — requires hybrid10
    COLS, absence of the destination, PASS audit report, catalogue name/path
    match and exact source hash; writes only that one JFT;
  * `analysis/restore_jft_cinestill_missing_20261129.py` — moves it off-card to
    `analysis/backups/...` to restore the exact pre-install state.
- Card unchanged: COLS hybrid10 `3883E2AE...`, LUT4 `449DF99C...`, CineStill
  JFT still absent. No approval yet for this JFT write.
  `package_release=MUST_STOP` unchanged.

K.158 APPROVED JFT RESTORE — CINESTILL JFT BACK ON CARD (29/11)
- User selected "Cài JFT CineStill (Recommended)" in the K.157 question. Ran
  `analysis/install_jft_cinestill_missing_20261129.py` ->
  `INSTALL_OK_CINESTILL_JFT_MISSING_RESTORED`. Only one card file was created:
  `E:/fpSup/LUTDATA/2a7410004ca4a3ce.JFT`, 12856 B, SHA256
  `54E5FBF1CE61489ADCAD276422A1273722D4F2B3DEAF498A105BDE42CD4DDE83`.
- Read-only post-check: COLS unchanged hybrid10 `3883E2AE...4928`; LUT4 unchanged
  camera-owned `449DF99C...E67`; rollback park file absent. Rollback script
  `analysis/restore_jft_cinestill_missing_20261129.py` moves this JFT off-card
  to restore the exact pre-install state.
- Fixed `analysis/audit_selected_lut_saturation_20261129.py` `jft_for()` to use
  fpSup's real naming rule (`sha[4..7] + sha[20..23]`, `jft.path_for`), which is
  now unambiguous because Fuji and CineStill share `sha[0..7]`. Re-ran it:
  still selects the Kodak row (`AP0 key=0`, `AP3 row=1`) and reports the same
  fit-faithful result. No card write in this script.
- User next: power on -> COLOR -> pick `02_CineStill_800T_Night_Glow` (expect
  `AP0 key=2`, `AP3 row=3`, catalogue `active=2`) -> close menu -> power off ->
  card back. Then the saturation audit should report the CineStill JFT chart
  (`3c...` is ZZ_RBSWAP; CineStill is `2a7410004ca4a3ce`) and cube delta
  +0.063. `package_release=MUST_STOP` unchanged.

K.159 USER WANTS LUT OVER STANDARD COLOR MATRIX — SOURCE AUDIT (29/11)
- User: "LUT đang áp lên màu color off, tôi cần LUT áp lên màu standard".
  Read-only R1 audit (`analysis/audit_standard_matrix_path_20261129.py`,
  py_compile OK, report `analysis/AUDIT_STANDARD_MATRIX_20261129.txt`):
  * `library4.h:12` enum `MAT_STANDARD=0, MAT_OFF=1, MAT_CUSTOM=2`.
  * `library4.c:38` untagged cube resolves `MAT_OFF` unless the user layer sets
    LIB_MATRIX. `library_set_matrix()` (189-194) is the native UI writer via
    `lib_choose(&want,LIB_MATRIX,m,...)`; `color_ui.c:408-410` reaches it from
    the settings row.
  * `conv.c:615,376` writes the resolved `e->matrix` into JFT header byte 36;
    `lvb.c:591-592` rejects a file whose byte 36 != `e->matrix` (`why=4`).
  * `dng.c:7,16-17,87` proves the real effect: a COLOR row is stock DNG OFF
    (`0x24`); with `MAT_STANDARD` the DNG writer word becomes 0 and the stock
    ColorMatrix/HueSatMap/ToneCurve Standard set is selected. This is the
    user's requested change, not a COLS/gate issue.
  * `jft.py:24`/§31: the matrix is a KEY ONLY; the host fit target and the JFT
    payload are identical for Off/Standard. Three audited standard/off pairs
    in `jft_fpSup_native/full_standard_prev` vs `full` differ ONLY at offset
    0x24: Kodak `915BCB0A...` -> `CDB2C1E7...`, CineStill `54E5FBF1...` ->
    `33D4D9CA...`, Fuji `DEDDD17D...` -> `240B793E...`.
- Prepared and py_compile-checked, NOT RUN:
  * `analysis/install_jft_standard_matrix_20261129.py` — requires the PASS
    report, hybrid10 COLS and exact Off hashes, backs up all three Off JFTs,
    writes only the three Standard JFTs, verifies COLS/LUT4 unchanged;
  * `analysis/restore_jft_off_matrix_20261129.py` — parks the Standard files
    off-card and restores the exact Off backups.
- Two ways to make the catalogue resolve Standard:
  1. NATIVE UI (preferred): in LUT settings set Color Matrix = Standard on each
     row to be used. fpSup then writes `user_flags LIB_MATRIX`,
     `user_matrix=0`, effective `matrix=0` into its own LUT4; no assistant
     catalogue write.
  2. Offline LUT4 catalogue patch (not prepared/run): faster but bypasses the
     native setter and rewrites the camera-owned file; needs separate approval.
- Card unchanged: JFTs still Off, COLS hybrid10 `3883E2AE...`, LUT4
  `449DF99C...`. No approval yet for the JFT write or catalogue change.
  `package_release=MUST_STOP` unchanged.

K.160 APPROVED STANDARD-MATRIX JFT INSTALL — CATALOGUE STILL Off (29/11)
- User selected "Native UI trên camera" (catalogue) + "Cài JFT Standard"
  (JFT write). First install attempt failed because
  `AUDIT_STANDARD_MATRIX_20261129.txt` was UTF-16 (Tee-Object default); rewrote
  it as UTF-8 and re-ran. `analysis/install_jft_standard_matrix_20261129.py`
  -> `INSTALL_OK_JFT_STANDARD_MATRIX`.
- Only three JFT files changed; Off originals backed up to
  `analysis/backups/JFT_OFF_BEFORE_STANDARD_20261129/`:
  `21741000bf829425` `915BCB0A...` -> `CDB2C1E7...`; `2a7410004ca4a3ce`
  `54E5FBF1...` -> `33D4D9CA...`; `2a7410008f8fc148` `DEDDD17D...` ->
  `240B793E...`. All three now header key `(6,1,100,matrix=0,JFIT=7)`;
  ZZ_RBSWAP `3c7410006c67249b` intentionally untouched (`matrix=1`).
- Rollback: `analysis/restore_jft_off_matrix_20261129.py` parks the Standard
  files and restores the exact Off backups.
- Card state read after install: COLS unchanged hybrid10 `3883E2AE...4928`.
  LUT4 had changed independently to `5B01DEDD3DC334E61C9CC1BE89E3E3FAAED7DA9928B17F4E7A0F1B2DBC03E01C`
  (count=7, active=6, checksum `0x5008F1E9`) — camera-owned write; all 7 rows
  STILL resolve `matrix=1`, `user_flags=0x0E`, `user_matrix=1`. Markers:
  `AP0=0xE04C0601` (key=6), `AP3=0xE3040004` (n=4,row=4),
  `AP9=0xE9000006` (preview of key 6 succeeded), `AP1=0xE1000002`,
  `AP2=0xE2000009`, `AP7/AP8=1`, `GENO=0xF2000000`, `GE0C=0xF1000C0C`.
- CONSEQUENCE: until the user sets Color Matrix = Standard in the native LUT
  settings, `lvb.c:591-592` rejects the matrix=0 JFTs (`why=4`) and
  `lvb_refresh_sets` falls back to `library_load_index` + in-camera fit.
  Do NOT select Kodak/Fuji/CineStill for a shoot before that UI change.
  `package_release=MUST_STOP` unchanged.

K.161 STANDARD-BASE CONTINUATION — VERIFY GATE PREPARED, AWAIT UI (29/11)
- User: "tiếp tục công việc áp lut màu trên base standard color". Read-only
  re-check of the card (no write): LUT4 still
  `5B01DEDD3DC334E61C9CC1BE89E3E3FAAED7DA9928B17F4E7A0F1B2DBC03E01C`,
  count=7, active=6, checksum `0x5008F1E9`; COLS still hybrid10
  `3883E2AE...4928`; AP0=`0xE04C0601` key=6, AP3=`0xE3040004`.
- New read-only gate `analysis/verify_standard_matrix_state_20261129.py`
  (py_compile OK; report `analysis/VERIFY_STANDARD_MATRIX_20261129.txt`, UTF-8)
  recomputes fpSup's `library_disk` FNV (header checksum word zeroed + entries):
  stored `0x5008F1E9` == calculated `0x5008F1E9` -> catalog is intact.
  It resolves each row's JFT via `lvb_jpath` (size+name-hash, `f'{v:02x}'`
  needed or leading zeros are dropped) and compares the JFT byte-36 matrix with
  the row's effective matrix:
  * rows 0/1/2 (`00_Kodak...`, `01_Fujifilm...`, `02_CineStill...`):
    catalog `matrix=1`, `user_flags=0x0E`, `user_matrix=1`; JFT `matrix=0`
    -> MISMATCH. `lvb.c:591-592` will reject them (why=4) and
    `lvb_refresh_sets` falls back to in-camera cube fit.
  * row 6 (`ZZ_RBSWAP`) catalog `matrix=1`, JFT `matrix=1` -> MATCH; leave it
    on Off, do NOT set Standard on this diagnostic row.
  * rows 3/4/5 have no JFT (Off, no cube conversion); untouched.
- Verdict `VERDICT_AWAITING_NATIVE_UI_STANDARD` (the script prints FAIL only
  because the 3 deliberate key mismatches are still present). No assistant card
  write: the catalogue stays camera-owned; user chose the native UI path in
  K.159.
- Exact remaining camera step (guide fpSup 4.4-4.5, K.36): COLOR/LUT manager
  -> focus row 0 (or 1/2) -> AEL -> Further Options -> Color Matrix -> Standard
  -> OK/On. Repeat for every converted row to be used; fpSup's
  `settings_choice(row=2)` -> `library_set_matrix` -> `lib_choose(LIB_MATRIX)`
  writes `user_flags|=8`, `user_matrix=0`, effective `matrix=0` and syncs COLS.
  Then pick the row, close menu, power off, return the card; re-run the verify
  script and require `VERDICT_STANDARD_BASE_LUT_ACTIVE`.
- No JFT/COLS/LUT4/marker write by the assistant in K.161.
  `package_release=MUST_STOP` unchanged.

K.163 STANDARD BASE IS ACTIVE BUT NOT VISIBLE — ROOT CAUSE (29/11)
- User: "màu ảnh vẫn không khác lúc trước". Read-only re-check: the native UI
  step was done correctly. LUT4 is now
  `2CEEF2C0E99BC088E841984693BB221B7658EE539F74C4DC2DA4AAF342259F98`,
  count=7, active=2, recomputed checksum `0x1545315D` OK. Rows 0/1/2 are
  `matrix=0`, `user_flags=0x0E`, `user_matrix=0`; each matching JFT is also
  `matrix=0`. Row 6 ZZ_RBSWAP still `matrix=1`/JFT `matrix=1`. Markers:
  AP0=`0xE04C0201` key=2, AP3=`0xE3040003` n=4 row=3, AP9=`0xE9000002`,
  AP7/AP8=1, GENO=`0xF2000C0C`, GE0C=`0xF1000C0C`.
  `verify_standard_matrix_state_20261129.py` -> `VERDICT_STANDARD_BASE_LUT_ACTIVE`.
  So the gate/fit/apply chain and the Standard key are both in place.
- R1 source proof why the picture is unchanged:
  * `fpSup/lut/jft.py:24` and `:508`: "the matrix is key only" — the host fit
    target equals the camera render, and `lvb_render` does not read matrix.
    K.159 already proved each Off/Standard JFT pair differs ONLY in byte
    `0x24`; the payload tables (matrix, YCMAT, CEQ, tone, YGAM, CKNEE) are
    byte-identical. The LUT applied to pixels is therefore the same.
  * `fpSup/lut/native/dng.c:1-17,78-105`: `dng_wrap` touches only six DNG
    writer call sites (two writers x ColorMatrix1/2 `FUN_c02c4a50`, HueSatMap
    `FUN_c02c4d40`, ToneCurve `FUN_c02c4e80`). For the duration of each call it
    flips the writer context's color-mode word at `p3+0x30+4*sel` from `0x24`
    (Off) to `0` (Standard) and restores it afterwards. It does NOT change the
    camera's live/JPEG colour mode and does NOT change any LVB record.
  => Expected: JPEG / LV / camera display pixels are unchanged; only DNG tags
    (ColorMatrix1/2, HueSatMap, ToneCurve) now select the Standard set.
    A raw converter that ignores those tags (or applies its own profile) will
    also show no difference.
- Need user clarification before any further build/write: are they comparing
  JPEG or DNG, and in which viewer/converter, and were the files shot after the
  matrix change? If the actual goal is "LUT over Standard base in JPEG", that
  is a different feature (force the stills/JPEG colour-mode word while a LUT
  row is active), not implemented by the matrix key; it needs a new R1 audit,
  offline simulation, build and separate approval.
- No assistant card write in K.163; `package_release=MUST_STOP` unchanged.

K.164 USER CITES LUT GUIDE — MATRIX IS THE DNG PROFILE, NOT A JPEG TOGGLE (29/11)
- User: JPEG comparison, newly shot files; cited fpSup guide step 4: "Color
  matrix: OFF if the LUT was made from a clip shot in COLOR OFF, Standard if
  it was shot in one of the colour modes." Fetched the live guide
  (https://ijigen.github.io/fpSup/guide/lut.html) and read it in full: the same
  page states the LUT is applied to live view/JPG/MOV while DNG/CinemaDNG stay
  RAW, and that changing Color space/Gamma/Color matrix later makes the LUT
  convert again.
- R1 resolution (guide line is about metadata, not pixels):
  * `library4.h:12` labels the enum "the DNG profile the LUT was made on";
    `library.py:39` says the same.
  * `jft.py:508-509`: "the matrix is part of the key only: the camera's render
    (lvb_render, the asset) does not read it -- it goes to the DNG (dng.c) --
    so the host target is the same for all three."
  * Exhaustive grep of `e->matrix`, `->matrix`, `MAT_STANDARD`, `MAT_OFF` in
    `fpSup/lut/native/` finds ONLY: color_ui.c 236/238/409 (display + setter),
    conv.c 133/148/376/615/739 (JFT key/header), dng.c 50/51/53/87 (the six
    DNG writer calls), library4.c 38/39 (resolve), lvb.c 592/755/839 (JFT key).
    NO JPEG / live-view / LVB-record path reads it.
  * Post-UI card check: the three JFT hashes are unchanged from the installed
    Standard set (`CDB2C1E75...`, `33D4D9CA...`, `240B793E...`), so the UI
    change only rewrote LUT4's key; even a full re-conversion would produce the
    same payload because `F.make_target(Cube.read(...), space, gamma)` at
    `jft.py:512` does not take `matrix`.
- Conclusion: JPEG pixels cannot change from flipping matrix Off->Standard;
  the visible look lives in the cube/JFT payload. The correct comparison is
  COLOR OFF vs a LUT tile on the SAME scene, not Off-matrix LUT vs
  Standard-matrix LUT. The two new offline cubes (`K.162`) are the payload
  change that can actually alter JPEG.
- No card write; `package_release=MUST_STOP` unchanged.

K.165 APPROVED INSTALL OF BOTH NEW COLOUR-TRANSFER CUBES (29/11)
- User answered "cả 2" to the K.164 install question. Preflight
  `analysis/audit_convert_new_cubes_20261129.py` (py_compile OK) re-verified
  both cubes: exact SHA256, `rec709`/`gamma24` author lines, no matrix tag,
  35937 rows, finite, clamped -> `AUDIT_PREFLIGHT_PASS_NATIVE_CAMERA_CONVERSION`.
  The full offline `jft.convert` is NOT runnable in this snapshot
  (`lv_fit`, `lut_batch_eval`, `joint_fit_eval` absent), so the camera will do
  the native `cube -> JFT -> apply` conversion on first On (guide step 4).
- Prepared and py_compile-checked:
  * `analysis/install_new_cubes_20261129.py` — requires PASS preflight, hybrid10
    COLS, catalog count + 2 <= LIB_MAX(32), absence of both destinations and
    exact source hashes; writes ONLY the two `.cube` files;
  * `analysis/restore_new_cubes_20261129.py` — moves both cube files off-card
    to `analysis/backups/CUBES_AFTER_ROLLBACK_20261129/` without deleting bytes
    (camera-owned LUT4/JFT are not touched).
- Ran installer -> `INSTALL_OK_TWO_NEW_CUBES`. Card now contains:
  * `E:/fpSup/LUT/1_to_2.cube` 1078269 B SHA256
    `F26CB73A48509D8617D78D195492C101698EFF842E571792562100BA2696D7D5`;
  * `E:/fpSup/LUT/1_to_3.cube` 1078269 B SHA256
    `B4E8CC82C17DAD8253CE9E8D88C939F8DD2FAB4FFC2A928D2BACE33A9C1102D3`.
- Post-check read-only: COLS unchanged `3883E2AE...4928`; LUT4 unchanged
  `2CEEF2C0...F98` (catalog still count=7 — the camera adds the two rows on its
  next scan after power cycle). No JFT/marker write by the assistant.
- User next: power cycle -> LUT manager -> on the two new rows set Color Matrix =
  Standard via AEL -> Further Options (native setter), then OK -> On so the
  camera converts; pick a tile; shoot a labelled JPG pair OFF vs LUT on the
  same scene with fixed framing/settings, power off, return card. Only then
  can `package_release` be revisited (currently `MUST_STOP`).

K.162 OFFLINE COLOR-TRANSFER CUBES 1->2 / 1->3 CREATED - NO CARD WRITE (29/11)
- Two new .cube files only in
  `D:\Setup\sigma mod\analysis\color_transfer_cubes_20261129\`:
  `1_to_2.cube` and `1_to_3.cube`. Nothing installed on the card.
- Input SHA256 (all read-only):
  * `1.jfif` 229281 bytes `3ba3fb7907d6d3766a337206710332c70b958c773d8e30a6871ab7eae1357c2f`
  * `2.jfif` 450796 bytes `2ec000e186dce9179d0cf696b5efc3a61ec0bcfcac23667d2a66abd06a67d9ae`
  * `3.jfif` 425423 bytes `a71b1c363ffea4f166d6e6a58a9823a3776836499b30027e0199b84167ff9d78`
- Output SHA256 / bytes:
  * `1_to_2.cube` 1078269 bytes `f26cb73a48509d8617d78d195492c101698eff842e571792562100ba2696d7d5`
  * `1_to_3.cube` 1078269 bytes `b4e8cc82c17dad8253ce9e8d88c939f8dd2fab4ffc2a928d2bace33a9c1102d3`
- Method: Reinhard-style diagonal-covariance transfer in CIELAB(D65); Rec.709
  gamma24 code -> linear -> XYZ -> Lab; per-channel mean/sigma mapping with
  4-sigma source winsorisation; inverse to gamma24 code clipped to [0,1];
  evaluated on the 33^3 red-fastest fpSup grid (`cube.py:1-5,107-113,150-170`,
  `import.c:371-383`). Same scene is proven quantitatively (gray corr 0.9500 /
  0.9240, ORB homography inliers 339 / 304), but a global transfer was chosen
  deliberately for stable extrapolation over the whole LUT; no camera trial.
- Header exactly `TITLE`, `# FPSUP_INPUT_COLOR_SPACE rec709`,
  `# FPSUP_INPUT_GAMMA gamma24`, `LUT_3D_SIZE 33`, `DOMAIN_MIN`, `DOMAIN_MAX`,
  then 35937 seven-decimal rows. No `FPSUP_COLOR_MATRIX` tag is present:
  untagged cubes resolve matrix=Off (`library4.c:38`), preserving semantics.
- Verdict PASS. Independent `audit_cubes.py` + `REPORT.json` / `REPORT.txt`:
  all structural checks true, no NaN/Inf, all values in [0,1], 35937 rows,
  order probes pass; dE76(mean Lab applied,target) = 0.591 / 0.226;
  patch dE76(mean Lab) mean = 8.159 / 6.675. `py_compile` OK for all scripts;
  fpSup `Cube.read` accepts both files, shape (33,33,33,3), author tags only
  rec709/gamma24, no matrix key.
- NO card write: E:\fpSup untouched (COLS, LUT4, JFT, TXT markers unchanged);
  no flash, golden-write, package or release; no user row selection requested.
  `package_release=MUST_STOP` unchanged.

K.166 USER: JPEG STILL PALE — VERIFIED APPLY OK, VIVID CUBES GENERATED OFFLINE (29/11)
- User: "đã xong, màu vẫn nhạt. cần làm gì để màu đậm?". Read-only re-check:
  LUT4 `6F52175527F304DB1C2C67669855BDB442373C840EEEA75D10F505E883588595`,
  count=9, checksum `0xD032F16F` calc OK, active=`0x8` = row 8 `1_to_3.cube`;
  AP0=`0xE04C0801` key=8 matches active. Both new JFTs exist with matrix=0 and
  MATCH: `fd7310004cf9425a.JFT` `E2504653E404DD54` (row 7) and
  `fd731000b913d260.JFT` `5924FAC8F2AE5F5C` (row 8), created by the camera
  21:47/21:50. So `cube -> JFT -> apply` completed natively on the correct tile;
  `AP3 row=6` is a UI marker, not the active LUT selector.
- Root cause = the target payload, not the pipeline: `REPORT.txt` shows for
  `1_to_3` target HSV sat 0.3970 but applied 0.3324; `1_to_2` target 0.306 but
  applied 0.320, i.e. both transferred images are inherently low-saturation.
  Grep confirms no JPEG/live-view saturation control in fpSup native source
  (only fit weights at `jfit.c:941`, `jfit_two.c:741`, `lvb.c:373`).
- Offline-only fix prepared in
  `analysis/color_transfer_cubes_vivid_20261129/` (no card write):
  `make_vivid_cubes.py` applies soft HSV gain `s' = s*g/(1+(g-1)*s)` to the
  existing 1_to_2/1_to_3 grid row-by-row. This maps [0,1]->[0,1], preserves hue
  and value (max channel), and adds ZERO clipping: grid clip fraction stays
  0.13149/0.13285, identical to the originals. Four variants:
  * `1_to_2_vivid18.cube` 86F91C687BB3F543 (g=1.8, sat 0.6837)
  * `1_to_3_vivid18.cube` 2A9E6476FAAB4580 (g=1.8, sat 0.7485)
  * `1_to_2_vivid26.cube` 33F7A022B47F999A (g=2.6, sat 0.7455)
  * `1_to_3_vivid26.cube` A7EC50843765DF5E (g=2.6, sat 0.7987)
  `audit_vivid_cubes.py` -> `VIVID_AUDIT_PASS`: header, 35937 rows, finite,
  clamped, seven decimals, and row-order/hue/value preserved vs the originals.
- Awaiting user choice of gain before any install. No card write in K.166;
  `package_release=MUST_STOP` unchanged.

K.167 APPROVED INSTALL OF BOTH VIVID26 CUBES (29/11)
- User chose "vivid26 (Recommended)" from the K.166 gain question. Installer
  `analysis/install_vivid26_cubes_20261129.py` (py_compile OK) required:
  `VIVID_AUDIT_PASS` with exact per-file hashes, hybrid10 COLS, catalog count
  9 + 2 <= LIB_MAX 32, and absence of both destinations; it writes ONLY the
  two .cube files. Rollback `analysis/restore_vivid26_cubes_20261129.py`
  (py_compile OK) moves them to `analysis/backups/VIVID26_CUBES_AFTER_ROLLBACK_20261129/`.
- Ran installer -> `INSTALL_OK_VIVID26_CUBES`. Card now has:
  * `E:/fpSup/LUT/1_to_2_vivid26.cube` 1078290 B SHA256
    `33F7A022B47F999AD82BB98CDE4F594039BEFCEAACEBC8D30C52929ED57B1C52`;
  * `E:/fpSup/LUT/1_to_3_vivid26.cube` 1078290 B SHA256
    `A7EC50843765DF5E584264AF77FEEE6C9175EF49019C777C9014B90E9D263E1E`.
- Post-check read-only: COLS unchanged `3883E2AE...4928`; LUT4 unchanged
  `6F521755...8595`, catalog still count=9 (camera adds 2 rows on next scan).
  Original `1_to_2.cube`/`1_to_3.cube` untouched. No JFT/marker/package write.
- User next: power cycle -> LUT manager -> set Color Matrix = Standard on the
  two vivid26 rows -> OK -> On to let camera convert -> pick the vivid26 tile ->
  shoot a labelled OFF vs LUT JPG pair on the same scene, power off, return card.
  `package_release=MUST_STOP` unchanged until that labelled pair exists.

K.168 USER ASKS IF CUBE IS THE ONLY SATURATION LEVER — SOURCE CONFIRMED (29/11)
- User: "màu đã đậm hơn nhưng vẫn nhạt hơn khá nhiều so với standard" then
  "như vậy biện pháp duy nhất để màu đậm là phải thay đổi cube à?".
- R1 exhaustive lever check in `fpSup/lut/native/`:
  * `lut4.c:367` `if(amount>100 || amount%25u) return SL_BADARG` and
    `library4.c:180` `amount>100u` -> amount is capped at 100. All four JFTs
    already have `amount=100`; `lut4.c:426` shows amount is only a baseline->LUT
    blend (`baseline + whole*amount + rem*amount/100`), so it cannot over-drive
    saturation. No headroom.
  * `color_ui.c` grep `sat|Sat|SAT` -> NO JPEG/live-view saturation control.
  * `matrix` is a DNG-tag key only (K.163/K.164); Color space and Gamma are
    input decode settings, not saturation knobs, and changing them breaks the
    cube's authoring match.
  => Within fpSup, the cube/JFT payload is the ONLY lever for JPEG/LV colour.
  The camera's own COLOR-menu Saturation (firmware, outside fpSup source) is
  UNPROVEN to stack with an active LUT tile; not claimed here.
- Offline pixel-saturation study (source image 1 HSV sat 0.3788):
  target 2 = 0.306 (transfer 0.3197), target 3 = 0.3976 (transfer 0.3328);
  soft gains g=2.6 -> 0.4547/0.4615 (currently installed vivid26),
  g=3.5 -> 0.4973/0.5049, g=4.5 -> 0.5330/0.5422, g=6.0 -> 0.5734/0.5853.
  Soft gain adds zero clipping at every level. vivid26 already exceeds both
  targets but user still sees it paler than the camera's Standard mode, so the
  next candidate is g=3.5 or g=4.5, pending user choice or a labelled Standard
  JPEG of the same scene for an exact measured match.
- No card write, no new cube built yet in K.168. `package_release=MUST_STOP`.

K.169 FOUND THE REAL REFERENCE — SDIM1620(LUT) vs SDIM1621(Standard), CONTRAST NOT SAT (29/11)
- User: "standard chính là sdim1621 trong thẻ. không chỉnh saturation đè lên LUT được".
  Found `E:/DCIM/965SIGMA/SDIM1621.JPG` (10278799 B, SIGMA fp L, 2026:11:29
  22:01:22) and its 8-second-earlier neighbour `SDIM1620.JPG` (7726039 B,
  22:01:14). Same scene proven by 579 ORB good matches. Card state: active row
  10 = `1_to_3_vivid26.cube` (key 10), its JFT `12741000806c1e2b.JFT`
  `CD0BB8920331D4CC` created 22:00:56 -> SDIM1620 is the LUT output and
  SDIM1621 is COLOR=Standard.
- R1 measurement (this is the decisive correction to K.166/K.168):
  * SDIM1620 (LUT): L 36.24 +/- 14.64, a -1.06 +/- 12.76, b 0.32 +/- 7.24,
    Lab C 11.26, HSV sat 0.2183, Y std 0.130.
  * SDIM1621 (Standard): L 35.02 +/- 25.56, a 1.66 +/- 13.85, b -0.22 +/- 9.16,
    Lab C 11.41, HSV sat 0.3142, Y std 0.234.
  => Lab chroma is essentially IDENTICAL (11.26 vs 11.41). The perceived
     "nhạt" is a 1.746x luminance-contrast loss, not a saturation deficit.
     Boosting saturation further was therefore the wrong lever.
- Offline build in `analysis/match_standard_cube_20261129/`:
  `build_match_standard_cube.py` composes a Lab mean/sigma transfer
  (4-sigma winsorisation, same method as make_cubes.py) from SDIM1620 stats to
  SDIM1621 stats onto the vivid26 grid: `final(x) = correct(vivid26(x))`.
  Sigma ratio L/a/b = 1.746 / 1.085 / 1.265. Output
  `1_to_3_matchstd.cube` 1078300 B SHA256
  `C4F03C5066388FCDD52EEEC3F76BB149294DB0AF6C3CBB13211F0D76DB754FA8`.
- `audit_match_standard_cube.py` -> `MATCHSTD_AUDIT_PASS`: hash, header, 35937
  rows, 7 decimals, finite, clamped, row count, no matrix tag; applying the
  same transform to the LUT shot predicts Standard stats within
  dL_mean 0.729, dL_sigma -1.093, dLabC -0.364, dHSV -0.0066.
- AWAITING approval to install (no card write in K.169). If installed, user
  must re-scan, set Color Matrix = Standard on that row, OK -> On to convert,
  then shoot a new labelled LUT vs Standard pair. `package_release=MUST_STOP`.

K.170 APPROVED INSTALL OF 1_to_3_matchstd CUBE (29/11)
- User chose "Cài 1_to_3_matchstd (Recommended)". Installer
  `analysis/install_matchstd_cube_20261129.py` (py_compile OK) required
  `MATCHSTD_AUDIT_PASS` + exact hash + `standard_stats_reproduced`, hybrid10
  COLS, catalog 11 + 1 <= 32, and destination absence; writes ONLY the cube.
  Rollback `analysis/restore_matchstd_cube_20261129.py` (py_compile OK) parks
  the file in `analysis/backups/MATCHSTD_CUBE_AFTER_ROLLBACK_20261129/`.
- Ran installer -> `INSTALL_OK_MATCHSTD_CUBE`. Card now has
  `E:/fpSup/LUT/1_to_3_matchstd.cube` 1078300 B SHA256
  `C4F03C5066388FCDD52EEEC3F76BB149294DB0AF6C3CBB13211F0D76DB754FA8`.
- Post-check read-only: COLS unchanged `3883E2AE...4928`; LUT4 unchanged
  `9FEC94F0...28D5`; catalog still count=11 (camera adds row 12 on next scan).
  All earlier cubes/JFTs/markers untouched. No package/release write.
- User next: power cycle -> LUT manager -> set Color Matrix = Standard on
  `1_to_3_matchstd` -> OK -> On to convert -> pick that tile -> shoot a NEW
  labelled LUT-vs-Standard JPG pair on the same scene as SDIM1620/1621, power
  off, return card. Only then can the contrast match be verified from pixels.
  `package_release=MUST_STOP` unchanged.

K.171 USER ASKS HOW TO AUTHOR THEIR OWN VIVID CUBE — REUSABLE TOOL BUILT (29/11)
- User: "nếu tôi muốn tự làm 1 cube mà có thể ra được màu ảnh đậm thì cần làm
  như thế nào". Created a self-contained reusable tool (no card access):
  * `tools/make_cube_from_reference/make_cube_from_reference.py` — takes a
    same-scene SOURCE (LUT OFF / base render) and TARGET (desired look) JPEG,
    measures CIELAB(D65) mean/sigma, builds a 33^3 rec709/gamma24 red-fastest
    cube via mean/sigma transfer, optional soft HSV `--sat-gain`, writes only
    the .cube + .json report.
  * `tools/make_cube_from_reference/README.md` — workflow, fpSup header rules,
    install steps, and the key lesson: target L-sigma (contrast) first, not
    saturation (K.169 showed Lab C 11.26 vs 11.41 but L sigma 14.64 vs 25.56).
  * WARNING documented in the README: never use a LUT-output JPEG (e.g.
    SDIM1620) as SOURCE for a new cube — that double-applies the transform;
    compose the correction onto the existing cube instead (K.169 method).
- py_compile OK. Selftest with SDIM1620->SDIM1621 produced
  `_selftest_matchstd.cube` (3EF8A10F..., 1078266 B) with sigma ratio
  1.746/1.085/1.265 and predicted HSV sat 0.3076 vs target 0.3142 — matching
  the previously audited correction (K.169). Note the selftest cube hash
  differs from the installed `1_to_3_matchstd.cube` because the installed one
  was composed onto the vivid26 grid; both reproduce the same target stats.
- Fixed a validation bug during selftest: validation must transform the SOURCE
  pixels, not the target pixels (initial run wrongly reported sat 0.196).
- No card write in K.171; `package_release=MUST_STOP` unchanged.

K.172 DEEP CUBE AUTHORING TOOL (cube_studio) BUILT AND VERIFIED (29/11)
- User: "tôi muốn 1 tool tạo cube cho phép can thiệp sâu vào màu mà không cần
  davinci resolve". Created `tools/cube_studio/` (all offline, no card access,
  no JFT, no Resolve):
  * `cube_studio.py` — config-driven 33^3 cube builder with 15 ops applied in
    order: exposure, white_balance, contrast, tone_curve, saturation (hsv/lab,
    soft), vibrance, hue_shift, hsl (selective ranges), color_balance,
    split_tone, channel_mixer (3x3), gamut_compress, lab_adjust, lab_transfer,
    lab_transfer_from_images. Outputs .cube + .json audit + optional preview JPG
    and comparison stats. Trilinear preview is chunked (1M px) so a 6240x4144
    JPEG does not exhaust memory.
  * `presets/01_vivid_standard.json`, `02_punchy_film.json`,
    `03_warm_grade.json`, `04_neutral_base.json`; `README.md` documents every
    op, the fpSup header rules, install flow, and the L-sigma-first principle.
- Bugs found and fixed during selftest (all offline):
  * `apply_cube` allocated 25.8M int64 indices at once -> MemoryError; chunked.
  * Boundary index 33 when code=1.0 -> IndexError; clamped i0/i1 correctly.
  * `gamut_compress` formula lifted everything below threshold to ~0.93, making
    the cube nearly white (grid L_mean 96, L_sigma 1.8); now soft-clips ONLY
    values above threshold.
- Calibration finding: a plain `contrast` S-curve at amount 8 / pivot 0.3 gives
  L_sigma 25.40 (target 25.56) but brightens this dark scene by +21 L*
  (L_mean 36 -> 58). Replaced preset 01's main op with `lab_transfer` (K.169
  mean/sigma method, 4-sigma winsorisation) so both mean and sigma are matched.
- Final selftests (preview SDIM1620 through cube vs SDIM1621):
  * preset 01 `5D18DD54A0F797D5...E25A119`, 1078285 B: delta L_mean +0.701,
    L_sigma -1.077, LabC -0.373, HSV +0.013, Y_mean +0.003 — same as the
    K.169 audit.
  * `lab_transfer_from_images` auto-measured src [36.19,-1.10,0.35] sigma
    [14.65,12.77,7.25], dst [34.97,1.62,-0.18] sigma [25.55,13.85,9.16];
    auto cube `04D0564877D1C6192...F931`, deltas within 0.01 of preset 01.
  * presets 02/03 built without error (grid-only smoke test).
- README warns: `source` for `lab_transfer_from_images` MUST be the base render
  (LUT OFF), never a LUT-output JPEG, or the transform is applied twice. It
  also clarifies that `grid_stats` is measured on a uniform grid and must not be
  compared directly with `comparison.stats`; use `preview.output_stats`.
- No card write in K.172; `package_release=MUST_STOP` unchanged.

K.173 CARD-CLEANUP REQUEST — READ-ONLY AUDIT, NOTHING DELETED (29/11)
- User: "hãy dọn thẻ nhớ, xóa các file không cần thiết". Per R2/R5 no delete or
  move was performed; this entry is audit only.
- Card inventory (read-only): `E:/DCIM` 25 files / 203,899,306 B; `E:/fpSup` 61
  files / 13,094,627 B; volume 31,902,400,512 B total, 31,682,985,984 B free
  (99.3%). There is no storage pressure; this is housekeeping only.
- NEW STATE discovered after the user's camera session: `LUT4.BIN`
  `167A1BA82E0338ECBD7BBFFEFB3E530CB570259DBBEB8843702FCE456232B91D`,
  count=12, active=0xb, catalog checksum `0x3ae56c16` OK. Row 11
  `1_to_3_matchstd.cube` matrix=0, JFT `1c74100080877923.JFT` (created
  22:11:44) matrix=0 MATCH; AP0=`0xe04c0b01` key=11. Verdict
  `VERDICT_STANDARD_BASE_LUT_ACTIVE`. All 8 JFT files present are referenced;
  the 4 "missing" JFTs belong to matrix=1 marker rows 3/4/5/9 and are normal.
- Two new JPGs appeared: `SDIM1622.JPG` (22:12:08) and `SDIM1623.JPG`
  (22:12:16). They are same-room (375 ORB inliers) but NOT a clean same-frame
  verification pair: mean abs RGB diff 0.41/0.51/0.54 and L mean 52.30/60.55
  vs the SDIM1620/1621 reference scene's ~35. Stats: 1622 L 52.30 +/- 30.66,
  LabC 13.41, HSV 0.2024, Ystd 0.287; 1623 L 60.55 +/- 32.64, LabC 12.79,
  HSV 0.2150, Ystd 0.314. Do not use them to conclude the contrast match.
- Only clearly redundant file: `E:/fpSup/LUTDATA.zip` 1,797,309 B SHA256
  `5C550CC11607AAD905F2A0512E3875032708086076057C49D226E7C8FA542BA4`,
  byte-identical to an existing PC copy
  `D:/Setup/sigma mod/other agent/fpSup-trial 87/LUTDATA.zip`.
- MUST KEEP (do not delete): all `DCIM/*.JPG` (user photos + the only labelled
  evidence pair SDIM1620/1621); `COLS.BIN` (hybrid10), `LUT4.BIN`, all 8 JFTs,
  all 11 cubes (every one is a catalog row — deleting a file leaves a broken
  tile), `LOADER.BIN`, `UI/*`, `SUPMGR.BIN`, `AutoRun.txt`; all `LUT/AP*.TXT`
  and `LUT/G*.TXT` (camera runtime state); `LUTROW.BIN.DISABLED` (pre-existing
  disabled path documented earlier, not our artefact). `LOAD.LOG` is only 8 KB
  and is useful diagnostic evidence, so keep unless explicitly approved.
- AWAITING user choice: safe archive-off-card of LUTDATA.zip only, optionally
  LOAD.LOG, or no change. Any removal must first copy to
  `D:/Setup/sigma mod/analysis/backups/CARD_CLEANUP_20261129/` and verify hash
  before the card file is removed, so rollback stays clean.

K.174 APPROVED D: RUBBISH CLEANUP, THEN CARD CLEANUP WITH CLEAN ROLLBACK (29/11)
- User: "xóa các file không cần thiết khỏi ổ D", then approved "Xóa 4
  tmp_pack_* (Recommended)". Found D: nearly full (225,280 B free) because of
  four ABANDONED git temp packs in
  `repos_study/fpSup-src/.git/objects/pack/`:
  * `tmp_pack_8JmaUd` 7,243,382,783 B
  * `tmp_pack_lGPxf3` 10,642,145,279 B
  * `tmp_pack_ssJN5t` 8,478,146,559 B
  * `tmp_pack_w4XSxg` 10,277,044,223 B
  Total 36,406,718,844 B. Verified NO git process and no `index.lock`; files
  had the ReadOnly attribute (cleared before unlink). All four official
  `pack-*.pack/.idx/.promisor/.rev` files and the source tree were untouched.
  D: free went 225,280 B -> 36,640,976,896 B.
- First card-cleanup attempt failed safely: the script tried to copy the whole
  fpSup tree (13 MB) into backup and hit WinError 112; the partial backup dir
  was deleted by the script's own author before retrying. Script corrected to
  back up ONLY the three approved files.
- `analysis/cleanup_card_20261129.py` then ran `CARD_CLEANUP_OK`:
  * Backup dir `analysis/backups/CARD_CLEANUP_20261129/` (fresh) holds
    `LUTDATA.zip` 1,797,309 B `5C550CC1...42BA4`,
    `LOAD.LOG` 8,192 B `83863451...8480AB`,
    `LUTROW.BIN.DISABLED` 40,960 B `530F3A71...24E3E141`, plus
    `CARD_CLEANUP_MANIFEST.json`. All three backup hashes re-verified.
  * Full hash snapshot of `E:/DCIM` + `E:/fpSup` taken before/after: 83 kept
    files byte-identical; only those three files removed from the card.
  * Rollback script `analysis/restore_card_cleanup_20261129.py` (py_compile OK)
    restores all three from the manifest with hash verification.
- Post-check read-only: `verify_standard_matrix_state_20261129.py` still
  `VERDICT_STANDARD_BASE_LUT_ACTIVE`; COLS `3883E2AE...4928`, LUT4
  `167A1BA8...232B91D` count=12 active=0xb checksum OK; all 12 rows and 8 JFTs
  present; row 11 `1_to_3_matchstd` matrix=0 MATCH; AP0 key=11. Card now:
  DCIM 25 files / 203,899,306 B, fpSup 58 files / 11,248,166 B. D: free
  36,639,125,504 B.
- `package_release=MUST_STOP` unchanged: SDIM1622/1623 are not a usable
  same-frame labelled pair (K.173), so the contrast match is still unverified
  from pixels.

K.175 SOURCE TRACE: AEL CONTRAST / SATURATION / SHARPNESS UNDER AN ACTIVE LUT (29/11)
- User observed: after selecting a LUT, changing camera Contrast / Saturation /
  Sharpness does not change the image. Source-only audit (no camera test, no
  card write). Authority: `analysis/_fpSup_full_src/fpSup/lut/native/` and
  `fpSup/lut/test_lvb_native.py`.
- PROVEN: the LUT tile is not an overlay on a stock colour mode; it rewrites
  the stock OFF (0x24) record. `lvb.c:1-2` ("Live View, and ... MOV and JPG
  too. The DNGs keep the stock tags"), `lvb.c:16-18` ("Only the OFF (0x24)
  entries of copies of the stock tables change ... while a LUT row of the
  COLOR list ... is active").
- PROVEN (contrast): `lvb.c:415-417` fills 33 slots with
  `S->tone[j % 3u]` and sets `base = ... + 15u` with the comment
  `idx = base + 3 contrast + ch`; `lvb.c:420-422` replaces the OFF base 82 with
  that `base`. Since 15 % 3 == 0, every contrast key lands on tone[0..2].
  `test_lvb_native.py:217-227` checks all 11 contrast-table keys at
  `0xC0B3D790 + 8*i` and asserts `tone_tables(k) == got` for each. So AEL
  Contrast cannot change the JPEG/LV tone curve while the tile is active.
- PROVEN: AEL inside the fpSup LUT manager opens cube settings, not the stock
  AEL trio. `color_ui.c:364-370` `key==AEL_KEY -> open_settings(s,(u32)f)`;
  `color_ui.c:229-238` exposes color space, gamma, matrix only; guide
  `guide/lut.html:153-163` matches.
- PROVEN: fpSup's own "strength" is only a capped baseline->LUT blend, not
  AEL Saturation. `lut4.c:366-368` `if(amount>100 || amount%25u) return
  SL_BADARG`; `library4.c:178-180` also caps amount; `lut4.c:425-426`
  `out = baseline + delta*amount/100`. `cols.c:84-90` maps -5..0 to
  amount 100+20*v. The `sat` in `lvb.c:342-347`, `jfit.c:941`, `jfit_two.c:741`
  is a fitting weight, not a user control. Matrix is a DNG-tag/JFT key only
  (`library4.h:12`, `jft.py:508-512`).
- PROVEN absence: no `sharp|SHARP|unsharp|peaking` match anywhere in
  `lut/native/`; no JPEG/LV sharpness record or blend exists in fpSup.
  `guide/raw-view.html:147-149` "Sharpness is held at 0" for RAW.
- UNPROVEN (do not claim): that the camera's native COLOR-menu Saturation or
  Sharpness is actively cancelled by the LUT. That is firmware outside fpSup
  source; K.R1 already marked Saturation stacking UNPROVEN
  (`HANDOVER.md:5239-5241`). No source path was found for sharpness either.
- Consistent with K.R1/K.R2: within fpSup the cube/JFT payload is the only
  JPEG/LV colour lever, and the measured pale-vs-Standard gap was contrast
  (L sigma 14.64 -> 25.56) not chroma (Lab C 11.26 -> 11.41). This trace does
  not change `package_release=MUST_STOP`.

K.176 OFFLINE AUDIT: +50% HSV SATURATION ON SFL ULTRAMAX400 CUBE (30/11)
- User supplied `SFL_Negative_1/Ultramax400.cube` (Kodak Ultramax 400 > Kodak
  Supra Endura Paper, Spectral Film LUT by Jan Lohse, MIT), 7,329,931 B, SHA256
  `70204EF7EE4C5F7EEF42BEEBD4330C9FF35181A56E67D4242FB948E586E9ADD1`.
  Header: input `p3-d60` / `linear`, output Rec.709 gamma 2.4, `LUT_3D_SIZE 65`
  = 274,625 vertices, 30 header lines (incl. full license).
- User chose "HSV S x1.5, clip" explicitly over the studio soft gain and Lab
  chroma options. Semantics: `S' = min(1, 1.5*S)`, H and V (= max channel)
  unchanged. `soft:false`, no other op, no header/metadata/grid edit.
- New audit script `analysis/saturate_cube_ultramax_20261130.py` imports the
  exact `hsv()` / `rgb_from_hsv()` / `apply_cube()` / `lab_from_code()` from
  `tools/cube_studio/cube_studio.py`; `cube_studio` CLI itself always emits a
  fresh 33^3 cube with its own header so it cannot edit this 65^3 file.
- Audit mode (diagnostic only, no cube written, no card access):
  `ULTRAMAX_SAT150_AUDIT_PASS`. Verify: HSV round-trip identity max delta
  `2.7e-14`; Hue max delta `2.687e-14`; V max delta `0.000e+00`;
  33,629 / 274,625 vertices clip (`12.2454%`); channel min/max after
  `0.0434 / 0.9529` (inside [0,1]).
  * grid HSV sat mean `0.3049 -> 0.4323`, p90 `0.7265 -> 1.0000`.
  * SIDE EFFECT (inherent to HSV-with-V-fixed, NOT a separate setting):
    grid luma mean `0.7481 -> 0.7016` (-0.0465). No exposure/contrast op used.
  * Offline patch simulation, 864 P3-D60 linear patches through both cubes:
    HSV sat `0.1868 -> 0.2800`, Lab C `17.5947 -> 25.7652`, clip fraction
    unchanged `0.0000`.
  * Predicted output payload SHA256 `F086A3F44EDBF8A56B2CBF21DFBAC4D61CDA0654791B779CFBEA7A204B2008FD`;
    full report `analysis/ultramax_sat150_audit_20261130.json`.
- Build is deliberately gated on the prior audit report matching this source
  hash and predicted hash. No build, card write, JFT or release action yet.

K.177 BUILT: `Ultramax400_sat150.cube` (30/11)
- First build attempt self-aborted at its own verify step: it compared the
  `%.6g`-formatted re-read against in-memory doubles with an over-strict
  `1e-9` tolerance. The script deleted the output itself; no bad cube remained.
  Verify tolerance corrected to `1e-6` (format precision), rebuild then
  `ULTRAMAX_SAT150_BUILD_OK`.
- Wrote new file `SFL_Negative_1/Ultramax400_sat150.cube`, 7,102,145 B, SHA256
  `F086A3F44EDBF8A56B2CBF21DFBAC4D61CDA0654791B779CFBEA7A204B2008FD`
  = audited prediction. Source cube untouched at
  `70204EF7EE4C5F7EEF42BEEBD4330C9FF35181A56E67D4242FB948E586E9ADD1`.
- Independent post-check re-read from disk with a fresh parser: header identical
  (30 lines incl. full MIT license); data line indices identical; 274,625
  finite vertices in [0, 0.953301]; report mode `build`, built hash == actual.
  Max formatted delta `5.000e-07 <= 1e-6`. Hue delta in memory `2.7e-14`;
  after `%.6g` file formatting, max re-derived hue delta `1.270e-04` on
  near-gray vertices. V (max channel) delta exactly `0.000e+00`.
- Effect measured from the written file: HSV sat mean `0.3049 -> 0.4323`, p90
  `0.7265 -> 1.0000`; luma mean `0.7481 -> 0.7016`, std `0.1477 -> 0.1794`.
  The luma/std move is the geometric consequence of raising S while holding V
  fixed (min channel falls); no exposure/contrast/tone op was applied.
- Scope: offline file build only. No card copy, no camera conversion, no JFT,
  no tile install, no `package_release` change. If installed later, the cube
  must go through the camera's own `cube -> JFT -> apply` path and be verified
  with a labelled OFF-vs-LUT same-scene pair.
- Delivery (user asked "gửi tôi file"): copied byte-identical into the session
  workspace as `output/Ultramax400_sat150.cube` and opened in the OpenCode file
  panel. Copy SHA256 re-verified equal to the built file
  `F086A3F44EDBF8A56B2CBF21DFBAC4D61CDA0654791B779CFBEA7A204B2008FD`.
  The master copy stays at `SFL_Negative_1/Ultramax400_sat150.cube`.

K.179 SOURCE TRACE: LOADING ARBITRARY INTERNET CUBES (30/11)
- Source-only, no card access. Authority `analysis/_fpSup_full_src/fpSup/lut/`.
- Import accepts any `.cube` by suffix alone: `native/import.c:114-125`
  `imp_is_cube()` checks only the filename; the asset identity is
  `CAM1 | size | 12 date bytes | FNV(name)` (`import.c:130-136`).
- The ONLY colour metadata read from a cube are FPSUP author lines in the first
  4 KiB: `native/import.c:157-160` (`# FPSUP_INPUT_COLOR_SPACE`,
  `# FPSUP_INPUT_GAMMA`, `# FPSUP_COLOR_MATRIX standard|off|custom`),
  parsed at `import.c:177-196`. Ordinary `.cube` text is data only:
  `import.c:347` skips `#`, `import.c:351` uses `TITLE` only as the display
  title, `import.c:395` writes the already-resolved choices into `h[12..14]`.
- PROVEN ABSENCE of auto-detection: `lut/color.py:3` "No sensor calibration or
  display rendering is inferred from a `.cube`"; `test_library.py:25-31`
  `test_filename_is_label_not_inferred_input` (a file named
  `Portrait_Rec709_G24.cube` stays `configured == False`); `lut/README.md:53-57`
  "檔名是顯示名稱，不是色域判定來源 / 程式不從名稱猜輸入設定";
  `lut/fplut.py:22` `--input-space` "explicit LUT input space; `.cube` does not
  identify it". No tool in the authority tree infers it from TITLE, comments,
  filename, size, domain or numeric table shape.
- Resolution is user > author > family fallback: `native/library4.c:28-40`.
  An untagged cube resolves to numeric `color=6, gamma=0, matrix=MAT_OFF`, but
  the LIB_SPACE/LIB_GAMMA flags stay unset, so `LIB_READY` (`library4.h:9`) is
  false; UI shows `Setup required` (`build_sup.py:150`, `color_ui.c:231-238`)
  and On is refused (`color_ui.c:121`, `390-393`).
- User rows are Color space / Gamma / Color matrix (`settings_y51.py:62-69`);
  they are persisted in the user layer, "the `.cube` is never written"
  (`library4.c:172`; host `library.py:204-205`). Guide `guide/lut.html:72-74`
  "set the same two in the camera" as the DNG decode; `153-163` set before
  conversion, matrix Off/Standard by how the source clip was shot; `181-190`
  changed settings reconvert.
- Wrong-but-valid pairs are NOT detected: `conv.c:614-615` simply copies
  `e->color/e->gamma/e->amount/e->matrix`; `conv.c:133` key
  `color | gamma<<4 | matrix<<8`, so changing them invalidates the cached JFT.
  Match is a fit error (`conv.c:119-123`), not a semantic verdict
  (`HANDOVER.md:2562-2564`). A wrong pair still makes a JFT with a Match number.
- Supported values `lut/cinemadng.py:35-55`: spaces aces, adobe-rgb,
  blackmagic-design, p3-d60, p3-d65, rec2020, rec709, srgb; gammas adobe-rgb,
  gamma24, gamma26, linear, rec709, srgb (+ blackmagic-film for BMD only).
  `lut4.c:130-138`: BMD gamma family is 6/non-BMD 0..5; Rec.709 gamma index 4
  has no model.
- Practical conclusion: an internet cube CAN be dropped into `\fpSup\LUT\` and
  will get a row, but is NOT usable until space/gamma are supplied. Since fpSup
  never guesses, the low-friction path is offline pre-tagging: add the three
  FPSUP author lines to a COPY of the cube (data untouched), then the camera
  needs no setup. This must be a separate tool/script in `D:\Setup\sigma mod`;
  no card write, and any guessed pair stays labelled as a proposal requiring
  user confirmation. `cube_studio` (our tool) does not infer either: it only
  supports rec709/gamma24 and writes those tags (`cube_studio.py:367-378,401-403`).

K.180 AUDIT OF USER-SUPPLIED BEFORE/AFTER PAIR (30/11)
- User attached `C:/Users/minhm/Downloads/before.jfif` and `after.jfif` and
  asked for a LUT that turns before into after. Both 2048x1361 RGB JPEG:
  before 165,565 B SHA256 `04932B72...84B34`, after 239,165 B SHA256
  `05A46B46...9F34BC`.
- New read-only audit `analysis/audit_before_after_20261130.py` (uses
  cube_studio's own colour functions). Report
  `analysis/before_after_audit_20261130.json`.
- Same-scene check PASS: ORB 345 homography inliers, aligned grayscale
  correlation 0.9066 (`same_scene=True`). So a statistical Lab transfer is
  justified; this is not a claim of pixel-exact identity.
- Lab mean before `[25.68, 0.65, 0.94]` -> after `[35.65, 1.73, 2.96]`;
  Lab sigma `[23.38, 5.77, 7.56]` -> `[33.44, 15.05, 19.65]`;
  LabC mean `5.92 -> 14.38`; HSV sat `0.1910 -> 0.3222`;
  luma mean `0.2814 -> 0.3633`, sigma `0.2051 -> 0.3087`.
  The target is brighter, higher-contrast AND more chromatic, so the existing
  `lab_transfer` (mean+sigma on L,a,b) is the right op; no extra sat-gain needed.
- No cube built yet at this point; no card access.

K.181 OFFLINE SIMULATION BEFORE BUILD (30/11)
- Diagnostic-only `analysis/simulate_before_after_20261130.py`: builds the
  33^3 table in memory, applies it to the FULL 2048x1361 `before` with
  cube_studio's chunked trilinear `apply_cube`, compares with `after`.
  `BEFORE_AFTER_SIM_PASS`, `cube_written=False`. Report
  `analysis/before_after_simulation_20261130.json`.
- Sigma ratio L/a/b = `1.431 / 2.608 / 2.598`.
- Predicted vs actual target stats: Lab mean `[35.565,1.917,2.493]` vs
  `[35.649,1.726,2.956]`; Lab sigma `[33.509,14.774,19.217]` vs
  `[33.445,15.050,19.651]`; LabC `14.899` vs `14.383`; luma mean `0.3640` vs
  `0.3633`, sigma `0.3068` vs `0.3087`.
- HSV sat predicted `0.4950` vs target `0.3222` — an overshoot caused by the
  lifted/changed black point after chroma expansion (predicted 4.3% pixels at
  min-channel 0 vs target 0.1%). A parameter sweep of an extra code-space lift
  (k=0..0.04) reduced HSV but raised L mean by up to +1.9; user decided the
  saturation overshoot is acceptable, so NO extra lift/op was added. The final
  cube is the plain `lab_transfer` mean+sigma transfer with `sat_gain=1.0`.
- Preview images saved for reference under the session workspace `output/`:
  `before_1024.jpg`, `after_1024.jpg`, `before_to_after_sim_preview.jpg`.

K.182 BUILT + DELIVERED before->after LUT (30/11)
- `tools/make_cube_from_reference/make_cube_from_reference.py` with
  source=`before.jfif`, target=`after.jfif`, `--stride 4 --winsor 4.0
  --sat-gain 1.0`, title "before to after Lab transfer". Output
  `analysis/before_after_lut_20261130/before_to_after.cube`, 1,078,269 B,
  SHA256 `9E6668618ABE11878E63085A01C103C61ECD46351B36E3376B33092316C19D4B`;
  sibling report `before_to_after.json`, `card_written=False`, report hash
  matches the built file.
- Header: `TITLE "before to after Lab transfer"`,
  `# FPSUP_INPUT_COLOR_SPACE rec709`, `# FPSUP_INPUT_GAMMA gamma24`,
  `LUT_3D_SIZE 33`, DOMAIN 0..1. 35,937 finite vertices in [0,1].
- Post-check re-read from disk and applied with cube_studio trilinear to the
  full `before`: L `35.5648` vs `35.6488`, L sigma `33.5090` vs `33.4449`,
  LabC `14.8994` vs `14.3826`, HSV `0.4950` vs `0.3222` (user accepted this
  overshoot), luma mean `0.3640` vs `0.3633`, sigma `0.3068` vs `0.3087`.
  Matches K.181 simulation exactly; no extra lift/op was added.
- Delivered a byte-identical copy into the session workspace as
  `output/before_to_after.cube`, hash re-verified, opened in the OpenCode file
  panel. Preview `output/before_to_after_preview.jpg`.
- No card write, no JFT, no install, no `package_release` change. To use on the
  camera later: copy to `E:\fpSup\LUT\`, set Color space `Rec.709` / Gamma
  `Gamma 2.4`, choose Color matrix per the source clip (Off if shot in COLOR
  OFF, Standard if shot in a colour mode), then On to let the camera convert.

K.183 USER REPORT: APPLIED SATURATION TOO LOW, MATCH ONLY 55% (30/11)
- User feedback after the K.182 delivery: "match quá thấp, chỉ 55%" and
  "nhìn chung tôi thấy các LUT sau khi áp dụng thì có độ bão hòa rất thấp, tôi
  cần có độ bão hòa cao hơn sau khi convert và áp dụng".
- Interpretation to verify, not yet concluded: the high saturation present in
  the .cube payload (K.181 predicted HSV 0.495 / LabC 14.90) is not surviving
  fpSup's cube -> JFT -> apply path. fpSup's own Match number is a fit error
  (`conv.c:119-123`), not a saturation percentage (`HANDOVER.md:2562-2564`).
- A source-only sub-agent investigation was launched (no camera test, no card
  write, no file write) into lvb_weight saturation down-weighting, jfit basis
  limitation, Q9/matrix/tone-model gamut limits, amount blending, the meaning
  of Match, and all recorded cube-vs-applied saturation ratios. Findings will
  be appended as K.184 when received. No build/package/install in this step.

K.184 MAIN-THREAD SOURCE TRACE: MATCH 55% AND APPLIED SATURATION (30/11)
- The background sub-agent was stopped; investigation was redone in the main
  thread. Source-only: no card access, no camera test, no build, no file
  rewrite outside this HANDOVER.
- MATCH IS NOT SATURATION. `native/conv.c:119-123` `conv_pct()`:
  `Match = 100 - round(10 * mean Lab dE76)`; `conv.c:232-251` `conv_chart()`
  sums CIE76 dE over the 72 checker Lab samples, top = cube render
  (`conv.c:209-212`), bottom = camera fit (`jf_chain_t`). Guide
  `guide/lut.html:181-186` "Match is how close they are"; `279-281` low Match
  => check Color space / Gamma / Color matrix. So **55% means mean dE ~4.5**,
  i.e. the fit FAILED to reproduce the cube; it does NOT mean 55% saturation.
- The direct on-card evidence AGAINST a generic fit/apply desaturation:
  K.156 `21741000bf829425.JFT`, amount=100, JFIT=7, Match 99%, chart mean HSV
  saturation **target 0.573 / fit 0.573**, independent dE mean 0.39. When the
  fit is good, the hardware tables reproduce the cube target's chroma.
- The old "target 0.397 vs applied 0.332" (K.166) was an OFFLINE cube-render
  comparison, not JFT-vs-JPEG; ratio 0.837. `1_to_2` was 0.306 -> 0.320
  (ratio 1.046). Those numbers describe how a global Lab transfer maps a
  particular source image, not pipeline loss. K.169's SDIM1620(LUT) vs
  SDIM1621(Standard) showed Lab C 11.26 vs 11.41 but L sigma 14.64 vs 25.56:
  the perceived paleness was mainly CONTRAST, not chroma.
- `lvb_weight()` IS real and IS used by the JFT fit, but it is not the sole
  cause. `native/lvb.c:342-349`: `w = (1 - 0.3125*sat)^8` in Q16, from the
  amount-0 stock render (`lvb.c:372-379`). Fit residual is multiplied by
  `sqrt(w)` (`jfit.c:52,273`), so residual weight at sat 0.2/0.5/0.8 =
  0.772/0.507/0.316; squared sample weights = 0.597/0.257/0.100.
  `conv.c:31-36,541,575-583` routes the 11^3 grid (1331) + grey axis (168) +
  dense CAM/GREY (2720+340) through that weight. BUT the 144 HSV samples
  (`jfit.c:940-947`, s=0.40/0.75) and 297 dense HSV samples
  (`jfit.c:960-973,996-998`) are explicitly **weight 1** (`conv.c:581-583,566`).
  Patching the exponent would need a new build (vfpv3-d16 only, no NEON) and
  could trade off global Match; UNPROVEN as the user's root cause.
- The applied model is richer than "3x3 + tone only" for a JFT: `jfit.c:3-5`
  chain includes RGBLMAT M1/M2, tone tables, YCMAT, CEQ, YGAM; `lvb.c:403-426`
  points the OFF records at the JFT's own `ycm/ceq` when `S->jft`. Q9 matrix
  range is checked at `lvb.c:334-339,411-413`, and quantisation/packing can
  choose a cheaper fit (`conv.c:14-20`), so extreme looks can still lose
  fidelity, but K.156 shows it need not desaturate.
- amount is not a hidden desaturator: `lut4.c:366-368` caps at 100;
  `lut4.c:421-426` `out = baseline + delta*amount/100`, so amount=100 gives the
  full look. No JPEG/LV saturation control exists in fpSup (`color_ui.c` grep
  from K.168), and Color space/Gamma remain decode/JFT-key metadata, not
  saturation knobs.
- Concrete verdict/levers: (1) FIRST fix Match: for `before_to_after.cube` use
  Rec.709 + Gamma 2.4 (its tags at K.182), set Color matrix per source clip,
  reconvert; low Match must be treated as a failed fit. (2) If Match is high
  but chroma is still too low, pre-emphasise the CUBE PAYLOAD before
  conversion: empirical offline soft HSV gain from K.168, `s'=s*g/(1+(g-1)s)`,
  gave applied-image sat ratios ~1.36x at g=2.6, ~1.49x at g=3.5, ~1.60x at
  g=4.5. This is the only proven fpSup lever. (3) Patch lvb_weight / add
  high-sat fit samples only after a labelled camera test proves a good-Match
  high-sat error; UNPROVEN now. No cube build/install/package in K.184.

K.185 SUB-AGENT REPORT: ISSUE 1 — WHY MATCH 55% (30/11)
- Sub-agent `explore` (`ses_dd7744137ffeWaYAiUI6D5g6FJ`) ran SOURCE-ONLY +
  read-only card dumps. NO card write, NO camera test, NO cube build, NO JFT
  write. Authority: `native/conv.c`, `native/jfit.c`, `native/lvb.c`,
  `guide/lut.html`, `E:/fpSup/LUTDATA/*.JFT`, `E:/fpSup/LUT/*.cube`.
- IDENTITY PROVEN: card cube `E:/fpSup/LUT/before_to_after.cube` == master
  `analysis/before_after_lut_20261130/before_to_after.cube`, SHA256
  `9E666861...19D4B`. JFT `E:/fpSup/LUTDATA/fd731000025e8a5c.JFT` carries
  `CAM1` + size `0x001073fd` (1,078,269) + FNV(name) `0x5C8A5E02` —
  `conv.c:135-137` — so it is definitively that cube's conversion.
- MATCH IS FIT ERROR, NOT SATURATION. `conv.c:119-123` `Match=100-round(10*dE)`;
  `conv.c:232-251` sums CIE76 dE over 72 checker samples (-1/0/+1 EV), top =
  cube render, bottom = `jf_chain_t`. Header: color=6, gamma=1, amount=100,
  matrix=1, JFIT=7, dE mean/p95/max = 4.48/9.83/18.87 ⇒ 55%. Guide
  `lut.html:181-186` "Match is how close they are"; `279-281` settings check.
  The settings are the expected Rec.709 / Gamma 2.4 / Off — no settings error.
- FIT PATH: `cube -> lvb_fit samples/grey -> jf_fit -> jf_fit_direct ->
  jf_fit_untied -> quantise/pack -> chart score` (`conv.c:456-494,531-593`).
  The 72 checker samples are SCORE-ONLY, never appended to fit inputs
  (`conv.c:543-545,575-586`). `lvb_weight()` down-weights saturated grid
  samples (`lvb.c:342-349`) but the 144 HSV + 297 dense HSV samples stay
  weight 1 (`conv.c:566,581-583`), so weight cannot be the whole cause.
- HARD LIMITS: Q9 matrices pass (M2 max 338/512, M1 max 401/512, shift 0,
  `lvb.c:334-339`); YCMAT yr=437,yb=319,yg=3340 inside hinge; CEQ hue min forward
  step 830 words ≈ 4.55° > 683-word floor. BUT CEQ S hits its upper bound 4.0
  (word 2732 = 4×683, `jfit.c:307-317`), 1367/6144 tone entries sit at
  LVB_TMAX 8190, and CKNEE is on but nearly flat.
- EXTREME TARGET: pre-clip inverse Lab→RGB (`make_cube_from_reference.py:70-76,150-156`)
  gives 29,331/35,937 rows (81.6%) with ≥1 channel outside [0,1]; 41,093/107,811
  channels (38.1%) outside; max 1.723, min -0.947. After clip 30,638 channels
  are exactly 1. Winsor 4σ clips 43.8% of Lab channels. Comparison: older
  `1_to_2`/`1_to_3` cubes had 13% clipped channels and Match 91%; shipped film
  cubes 0% and Match 96-100%. `1_to_3_matchstd` 27.6% / Match 35%.
- VERDICT: 55% is a genuine failed-fit metric caused by an extremely clipped,
  gamut-aggressive target plus bounded ISP fit capacity and score-only checker;
  it is NOT a saturation percentage and NOT a settings/import failure.
- RANKED OFFLINE LEVERS: (1) add `gamut_compress(threshold=0.90, strength=0.35)`
  AFTER the existing Lab transfer (`cube_studio.py:241-251`, ops in config order
  `:385`): simulated clipped rows 81.6%→15.0%, grid sat 0.6393→0.5016; (2)
  gentler transfer, a/b ×0.7 and L ×0.85 then the same compression: rows 6.9%;
  (3) lower winsor σ (weaker fidelity); (4) fit-weight source patch (needs
  native rebuild, unproven); (5) settings change (not supported). Variant 1 is
  the recommended first offline rebuild; Variant 2 only if Variant 1 still
  scores <80. UNPROVEN: actual Match gain and visual acceptability until a
  labelled camera conversion. No build/install/package in K.185.

K.186 ISSUE 2 — CONVERSION SATURATION AUDIT + POST-CONVERT LEVER (30/11)
- New read-only audit `analysis/postconvert_sat_jft_20261130/audit_postconvert_sat.py`
  and report `postconvert_sat_report.json`. NO card/JFT/cube write; only those
  two analysis files were written. JFT audited SHA256
  `DF2F45C60FC1F15CEC25833652EAC06AEFCC837985AE81FDF66A9BF4250C985D`.
- PROVEN: conversion does NOT systematically desaturate. Chart target/fit mean
  HSV S 0.4842/0.4718 (ratio 0.974), Lab C 49.92/49.52 (ratio 0.992),
  L 72.14/72.27. Per patch: 7 fit<target by >0.02, 7 fit>target by >0.02,
  10 within ±0.02. High-Match control `21741000bf829425.JFT` has chart
  target/fit HSV ratio 1.000 at Match 99 (also K.156/K.184). So the user's
  "low saturation after apply" is a fit/fidelity + clipping issue, not a
  converter bug that scales chroma down.
- POST-CONVERT LEVER WITHOUT CUBE EDIT: the JFT's CEQ-S plane. `jfit.c:224-227`
  `c2 = ch * lerp(gs)` where `gs` is the 24-word CEQ S table; `jft.py:344-355`
  packs planes L,S,H; `lvb.c:585-609` loads them. File offset 12440 (24×u16
  little-endian, original min/mean/max 645/1352/2732). Scaling these words is
  after conversion and leaves the `.cube` untouched. Any such patch MUST
  recompute FNV at file offset 56 and the chart block's core FNV (+12656) and
  chart FNV (+12852) (`lvb.c:593`, `jft.py:309-329`); Match/dE header numbers
  would become STALE because no native refit was run. Camera native COLOR-menu
  Saturation remains UNPROVEN inside fpSup (K.175).
- OFFLINE EMULATOR: direct Python port of `jfit.c:197-239` + `1017-1046`; fed the
  0-EV checker inputs from `checker_q20.bin:24:48` (`build_sup.py:116-134`).
  Validation against stored chart fits: max RGB delta 0.0103 (≤3 u8), dE 4.09
  vs header 4.48 — difference is quantisation (stored chart is pre-pack P).
- SIMULATED CEQ-S GAIN (24-patch checker, proxy only — NOT official Match):
  g=1.0 HSV 0.470 / LabC 49.36 / dE 4.09 / proxyMatch 59;
  g=1.1 HSV 0.497 (+5.8%) / LabC 52.25 / dE 4.58 / proxyMatch 54;
  g=1.2 HSV 0.524 (+11.4%) / LabC 54.79 / dE 6.61 / proxyMatch 34;
  g=1.4 HSV 0.571 / dE 10.98 / proxyMatch 0; g=1.6 HSV 0.606 / dE 14.68.
  Raw out-of-range fraction rises 54.2%→62.5%→75.0%, so clipping grows.
  TRADE-OFF: saturation rises, fidelity falls. g=1.1 is the only modest
  candidate; g=1.2+ is too destructive. In-memory candidate SHA256 for g=1.1
  `B6D6D8B4...D4AD9E86`, g=1.2 `753976B0...B92512B36` — NO JFT was written.
- DECISION: do NOT patch/deploy any JFT, do NOT rebuild cube, do NOT install,
  do NOT change `package_release=MUST_STOP` until user approval and a labelled
  COLOR OFF vs LUT same-scene pair. If the user wants a post-convert-only
  saturation lift, the approved procedure would be: patch CEQ-S by g≈1.1 in a
  COPY, refresh both FNV fields, then verify on camera — with the explicit
  warning that displayed Match will no longer be valid until reconverted.

K.187 OFFLINE MATCH-FIX VARIANT AUDIT — V1 CHOSEN, CHUA BUILD (30/11)
- New `analysis/before_after_match_fix_20261130/audit_match_variants.py`
  + report `match_variants_audit.json`. OFFLINE ONLY: `card_written=false`,
  `cube_written=false`, `jft_written=false`. Report is the corrected one: it
  mirrors `cube_studio.main()` (np.clip after EACH op) and measures OUT-OF-RANGE
  before the first clip separately from EXACT 0/1 clipping of the final table.
- Source baseline re-measured: 81.618% rows / 38.116% channels of the Lab
  inverse are outside [0,1] before clipping (min -0.946515, max 1.722874);
  the delivered cube then has the SAME 81.618% rows / 38.116% channels pinned
  to 0 or 1. Grid HSV 0.6393, grid LabC 64.433; before-image HSV 0.4950,
  dE vs after 7.939.
- V1 `lab transfer + gamut_compress(0.90, 0.35)`: clip rows 81.618% -> 15.010%
  (channels 38.116% -> 5.916%), grid HSV 0.5016, grid LabC 49.961, checker
  0EV HSV 0.7461 -> 0.7200, applied-before HSV 0.4918, dE vs after 7.906,
  dE vs original applied 0.259. This reproduces K.185's 15.0% / 0.5016.
- Stronger V1 sweeps: (0.85,0.50) -> 13.435% rows / HSV 0.4342 /
  applied HSV 0.4870 / dE vs after 7.917 / look dE 0.653;
  (0.80,0.65) -> 11.926% rows / HSV 0.3629 / applied HSV 0.4786 /
  dE vs after 8.064 / look dE 1.322. They buy little extra clip reduction
  while visibly desaturating the payload, so they are fallbacks only.
- V2 gentler transfer (a/b x0.7, L x0.85) + same compress: pre-clip already
  lower (49.793% rows / 21.252% channels), final clip 6.865% rows / 2.377%
  channels, but applied HSV collapses to 0.2242 vs target 0.3222 and
  dE vs after rises to 11.027 (look dE 7.859). REJECTED as the first try.
- DECISION: build V1 only, into `analysis/before_after_match_fix_20261130/`,
  with a NEW filename. Do NOT overwrite the delivered cube. Do NOT copy to
  E:, do NOT convert/write JFT, do NOT install, do NOT change
  `package_release=MUST_STOP`. Actual Match gain is still UNPROVEN until a
  labelled camera conversion of this staged cube; the offline numbers are
  fit-risk reduction and look-preservation, not a Match prediction.

K.188 STAGED V1 CUBE BUILT + VERIFIED, VAN CHUA CONVERT/INSTALL (30/11)
- Built with `tools/cube_studio/cube_studio.py` from
  `config_v1_gamut90_35.json` into the NEW file
  `analysis/before_after_match_fix_20261130/before_to_after_gamut90_35.cube`,
  1,078,292 B, SHA256
  `8B2F5887B70F542D4604F3B074082F20A60E69C0B55CFAE374EAFD57D8AC4375`.
  Sibling report `before_to_after_gamut90_35.json` records the same hash.
- New read-only `verify_built_v1.py` -> `verify_built_v1.json`:
  `card_written=false, jft_written=false, installed=false`; report hash
  matches; OLD cube still `9E666861...19D4B` and unchanged; header still
  rec709/gamma24/size 33; 35,937 finite rows all inside [0,1].
- Re-read from disk: grid stats IDENTICAL to K.187 simulation
  (clip 0.05916, HSV 0.5016, LabC 49.961); applied-before HSV 0.4918,
  L 35.656/33.634, LabC 14.687, dE vs after 7.906,
  dE vs original applied 0.259. So the build did not drift from the audit.
- STILL BLOCKED: no copy to `E:`, no JFT, no install, no `package_release`
  change, and no claim that camera Match improved. Next required evidence is
  a labelled COLOR OFF vs LUT same-scene pair after a fresh fpSup conversion;
  only then can a real Match number be stated.

K.189 USER ASKED "EXPECTED MATCH?" — NO DEFENSIBLE NUMBER (30/11)
- Trả lời: KHÔNG có số Match dự kiến nào có thể kết luận từ evidence hiện có.
  `Match = 100 - round(10 * mean dE76 over 72 checker samples)` after fpSup's
  OWN fit (`conv.c:119-123,232-251`); K.187/K.188 only measure cube gamut
  clipping and look preservation, not the new fitted JFT's dE.
- Host `jft.convert()` would need private `lv_fit/lut_batch_eval/joint_fit_eval`
  modules; they are absent from `_fpSup_full_src`, `_fpSup_public_min` and the
  rest of D:\Setup. Running the native Unicorn converter would write a JFT,
  which is not approved. So no offline refit score can be computed now.
- Closest dump evidence is only circumstantial: `1_to_2`/`1_to_3` ~13% clipped
  channels had Match 91, shipped film cubes 0% had Match 96-100, but
  `1_to_3_matchstd` 27.6% had Match 35 and the original 81.6% had Match 55.
  Clipping is therefore NOT a monotonic predictor; do not convert those into
  "V1 will be X%".
- QUALITATIVE EXPECTATION ONLY: moving 81.618% -> 15.010% clipped rows should
  remove the main fit blocker, so a clear rise above 55% is plausible; whether
  it reaches 80/90 depends on CEQ/tone/Q9 bounds after a real refit. Must read
  the new JFT header's dE mean and displayed Match after camera conversion.

K.190 ROOT TIDY-UP — REVERSIBLE MOVE ONLY, NO DELETE (30/11)
- User said `Folder sigma mod bừa bộn quá, sắp xếp lại đi`. New one-off script
  `analysis/organize_sigma_mod_20261130.py` moved ONLY loose files in the
  `D:/Setup/sigma mod` root into `_ARCHIVE/<bucket>/`. It never deleted,
  overwrote, renamed content, touched subdirectories, card `E:`, JFT or camera.
- Root before: 349 loose files (plus HANDOVER.md). Root after: 28 files:
  HANDOVER/RULES/REPO_LESSONS/SESSION_HANDOFF/FINAL_REPORT/fast_report,
  new `README_LAYOUT.md` + `PATH_MAP.tsv`, 4 ops/util files, and the 18 files
  still referenced by HANDOVER or other scripts. All top-level DIRS unchanged.
- Moved 324 files into 6 buckets: `legacy_probes` 211,
  `legacy_build_and_verify` 68, `legacy_scripts` 19, `legacy_reports` 11,
  `legacy_archives` 9, `legacy_captures` 6. `_ARCHIVE/README.md` explains
  rollback; `PATH_MAP.tsv` has old_name -> new_relative_path, bytes and SHA256
  for every moved file. Spot-check first/middle/last rows: all exist and hashes
  match. HANDOVER.md was not modified by the tidy script (SHA256
  `F38A6552D3F376D81963D96841C7FF7C97AE226590405F2686EEDE6F9167BA13`
  after K.189, before this K.190 append).
- Active paths preserved: analysis/builds/tools/BACK UP/etc unchanged;
  `RULES.md`, `build_v3.py`, `FP__V502.bin*`, `FPL_V302.bin*`, `sd_tools.py`
  and ops .ps1 stay at root. The V1 LUT candidate path in K.188 is unchanged.
- Rollback: for any row in `PATH_MAP.tsv`, move `_ARCHIVE/<path>` back to the
  root under `old_name`; verify size/hash from the map. Do NOT delete `_ARCHIVE`.

K.191 GITHUB SHARING PREFLIGHT — READ-ONLY, CHUA TAO REPO/PUSH (30/11)
- User asked how to share the project on GitHub. No repo created, no `git init`,
  no remote/push, no credential request. Official GitHub limits checked: warn
  >50 MiB, hard block >100 MiB per regular Git object; repos ideally <1 GB,
  strongly <5 GB; 25 MiB browser upload; LFS max file 2 GB Free/Pro, 4 GB Team,
  5 GB Enterprise Cloud; use Releases for large binaries.
- Local tools: `git 2.56.0.windows.4` present; `gh` CLI NOT installed; no global
  git user.name/email returned. So `winget install --id GitHub.cli` + `gh auth
  login` + git identity are prerequisites before any publish.
- Nested git state: `repos_study/fpSup-src/.git` and
  `repos_study/sigma-fpl-og3.2k/.git` are real repos; `analysis/_fpSup_full_src/.git`
  is a gitfile/worktree pointer. Do NOT treat the whole `sigma mod` folder as
  one clean repo; that would drag third-party history and licensing into the
  publication.
- Size: `repos_study` ~12 GB, `software` ~1.5 GB, `ghidra` ~866 MB, `analysis`
  ~497 MB, `builds` ~182 MB. Only 2 single files exceed 100 MiB:
  `software/ghidra_12.2_PUBLIC_20261016.zip` 543.3 MiB and
  `software/OpenJDK25U-jdk_x64_windows_hotspot_25.0.5_8.msi` 110.7 MiB.
- Conservative text-only secret-pattern scan found 72 candidate files, mostly
  Ghidra docs/typestubs and fpSup card-composer HTML placeholders; NO token
  value was printed. This is NOT a clean bill of health: use a real scanner
  (gitleaks/trufflehog) on the curated publish folder before pushing.
- RECOMMENDED SCOPE: publish a NEW curated folder, not `sigma mod` itself.
  Include README, HANDOVER/RULES/REPO_LESSONS/SESSION_HANDOFF, selected small
  analysis scripts/reports and `tools/`, plus the staged V1 cube/reports if
  wanted. EXCLUDE `repos_study/`, `ghidra/`, `software/`, `BACK UP/`,
  `extracted/`, `diagnostics/`, `_ARCHIVE/`, `TRIAL_PACKAGE_*`, all card dumps,
  `.JFT`, `LUT4.BIN`, firmware/vendor binaries, PTP captures, labelled JPGs,
  and any third-party/licence-restricted LUT/source trees. Large binaries go
  to GitHub Releases or Git LFS, not normal Git history.

K.192 CURATED GITHUB STAGING FOLDER CREATED — NO REPO/PUSH (30/11)
- User: "Hãy tạo cho mình folder, chỉ up những file quan trọng". New script
  `analysis/create_github_publish_staging_20261130.py` created
  `D:/Setup/sigma-github-publish/` with 34 files, 2.554 MB total. It copies
  explicit files only; no `git init`, no remote, no push, no credential use.
- Included: HANDOVER/RULES/REPO_LESSONS/SESSION_HANDOFF/FINAL_REPORT/fast_report;
  `tools/make_cube_from_reference` (README + .py only);
  `tools/cube_studio` (README, .py, .bat, 4 presets only — no `out/` or
  `__pycache__`); four before/after audit+simulation files;
  `analysis/before_after_lut_20261130/`, `analysis/before_after_match_fix_20261130/`
  and `analysis/postconvert_sat_jft_20261130/` (small reports/configs/scripts
  plus the two 1 MB cubes).
- Generated `README.md` (status MUST_STOP, included/excluded list, license TBD)
  and `.gitignore` (excludes third-party trees, binaries, JPG/JFT/LUT4, dumps).
  `MANIFEST.tsv` records 33 copied files with size+SHA256 (the manifest itself
  is the 34th file and is not self-hashed).
- Verification: all 33 manifest hashes match; forbidden extension count 0
  (`.JFT/.bin/.pcapng/.zip/.msi/.jpg/.jpeg/.png/.dng`); conservative text
  secret-pattern scan candidate count 0 inside the staging folder. This is NOT
  a formal gitleaks run; run one before making the repo public.
- Still blocked: choose license, install/Auth `gh`, then user must approve
  repo visibility and push. Nothing has been uploaded anywhere.

K.193 CAMERA CANDIDATE PACKAGE ADDED TO STAGING — STILL MUST_STOP (30/11)
- User: "Bỏ Các script/report audit + simulation before/after. Cần có bộ để cài
  vào thẻ nhớ và tạo hướng dẫn để người dùng khác có thể tải và áp dụng vào
  máy ảnh của họ". New script
  `analysis/update_github_publish_camera_package_20261130.py` updated ONLY
  `D:/Setup/sigma-github-publish/`; no git init/push, no card `E:`, no JFT, no
  LUT4.BIN, no install on camera.
- Removed from STAGING (not from the source workspace): the four before/after
  audit/simulation files listed in K.192. They remain intact under
  `D:/Setup/sigma mod/analysis/`.
- Added `camera_install_CANDIDATE/` with:
  `fpSup/LUT/before_to_after_gamut90_35.cube` (copy of the K.188 candidate,
  SHA256 `8B2F5887...AC4375`), bilingual VI/EN `INSTALL.md`, and
  `SHA256SUMS.txt`. Also added downloadable `camera_install_CANDIDATE.zip`
  (SHA256 `ABB12681DB1E5515BCAD01A9EED42B9069E552913C0713A77CC08F5A95A88BC2`,
  3 members, zip test OK). `.gitignore` got an exception for that one zip.
- `INSTALL.md` states CANDIDATE, not verified on camera; backup card first;
  copy only the `.cube` into `fpSup/LUT/`; do not overwrite, do not hand-edit
  `.JFT` or `LUT4.BIN`; settings Rec.709 / Gamma 2.4 / Amount 100 / matrix
  Off for COLOR OFF footage or Standard (sdim1621 on the card) for Standard
  footage; do NOT raise camera Saturation to override the LUT; record Match/dE;
  shoot labelled COLOR OFF vs LUT pair; rollback by turning LUT Off and
  removing only the copied cube.
- README rewritten to describe the candidate package and the removed files.
  Initial manifest regeneration accidentally included the previous
  `MANIFEST.tsv` itself, so verification showed a false mismatch; the script
  was fixed to exclude the manifest and it was regenerated cleanly. Final:
  34 files, 3.883 MB; `MANIFEST.tsv` has 33 data rows and all hashes match;
  forbidden extensions 0 (except the allowed download zip); secret-pattern
  scan 0 candidates. NOT a formal gitleaks run.
- `package_release=MUST_STOP` unchanged. Still no labelled verification pair,
  so no claim of improved camera Match and no official release.

K.194 USER CLARIFIED: NEED ADD-LUT CARD PACKAGE, NOT CUBE-ONLY (30/11)
- User: "Không, ý tôi là bộ cài để copy vào thẻ nhớ thêm tính năng add LUT".
  Replaced the K.193 cube-only `camera_install_CANDIDATE/` and its zip in the
  GitHub STAGING folder with `add_lut_CANDIDATE/` + `add_lut_CANDIDATE.zip`.
  No git init/push, no card write, no JFT/LUT4 write, no camera action.
- Target is the camera actually in hand: **SIGMA fp L firmware 3.02**. Evidence
  read-only from `E:/fpSup`: LOADER `52EA05B8...63739615` (19,916 B), COLS
  `3883E2AE...6494928` (25,100 B, hybrid10 K.155), SUPMGR `178AD2C3...A311FA`,
  UI 0/1/2/3 `89CD.../48DD.../D556.../C1A5...`, COLOR `078456D3...15B624C`,
  FPSUP `19EA6CD0...530C670F`, SUPMGR UI `D2C5F1C4...36129E5`, MENU
  `3E53322A...81C74F27`, AutoRun `F67DEC7C...3151FB`.
- New script `analysis/create_add_lut_package_20261130.py` copied each file from
  a verified workspace source (not from the card), compared its SHA256 to the
  read-only card copy for 12 non-cube files, and added the V1 cube
  `8B2F5887...AC4375` as the only new payload. All 12 card/source hashes match.
- Package tree: `AutoRun.txt`, `fpSup/{LOADER.BIN,COLS.BIN,SUPMGR.BIN}`,
  `fpSup/UI/{0,1,2,3,COLOR,FPSUP,MENU,SUPMGR}.BIN`, and
  `fpSup/LUT/before_to_after_gamut90_35.cube`, plus `INSTALL.md` (VI/EN),
  `SHA256SUMS.txt` (13 rows) and `SOURCES.tsv` (13 rows, 12 `YES` card checks,
  cube `N/A_CANDIDATE_CUBE`).
- Deliberately EXCLUDED: `LUT4.BIN` (camera-managed), all `LUTDATA/*.JFT`,
  `LUTROW.BIN` (absent on current card; loader logs OPEN FAIL but harmless),
  marker `.TXT` files, existing user LUTs, and any third-party/licence tree.
- `INSTALL.md` says SIGMA fp L 3.02 only; CANDIDATE / MUST_STOP; backup card;
  copy only `AutoRun.txt` + `fpSup/` to card root; remove old v3 `NN*.BIN`;
  do not touch `LUT4.BIN`/JFT; Instant Start/Fast Start OFF and fpSup page ON;
  settings Rec.709 / Gamma 2.4 / Amount 100 / matrix Off for COLOR OFF or
  Standard (`sdim1621`) for Standard footage; no saturation override; record
  Match/dE; shoot labelled OFF vs LUT pair; rollback by restoring backup or
  removing only the copied cube.
- Final staging: 47 files, 4.766 MB; `MANIFEST.tsv` 46 data rows, all hashes
  match; old cube-only package and zip removed; `.gitignore` exception changed
  to `!add_lut_CANDIDATE.zip`; download zip SHA256
  `4501B71F2FFEC4B002D51BC314A04EC2D3E14352F7317ECF3D17CD6855CA0385`, 16
  members, zip test OK, no LUT4/JFT inside; forbidden files 0; secret-pattern
  candidates 0 (NOT a formal gitleaks run).
- Still blocked: choose license, real secret scan, install/auth `gh`, user
  approval of visibility/push, and labelled camera proof before any release.
  No claim that Match improved.

K.195 USER APPROVED GITHUB PUBLISH — DECISIONS LOCKED, gh INSTALL RUNNING (30/11)
- User asked "Bạn có thể up lên github cho tôi không", then answered the
  preflight questions: repo name **"Sigma fpL LUT"**, visibility **public**;
  GitHub CLI install + browser/device auth **approved**; license **MIT**.
- GitHub repo slug will be `sigma-fpl-lut` (spaces cannot be used in a repo
  name). This is a PUBLISH decision only; `package_release=MUST_STOP` is
  unchanged and no camera Match claim is made.
- Added `D:/Setup/sigma-github-publish/LICENSE` (MIT, copyright "2026 sigma mod
  contributors") and updated README to state MIT + target public repo.
  Regenerated `MANIFEST.tsv`: 47 data rows, all hashes match. No git init yet.
- Preflight recheck: `gh` NOT installed at the time, git global user.name/email
  empty, no `GH_TOKEN/GITHUB_TOKEN`, staging not a git repo, winget available.
- Started `winget install --id GitHub.cli -e --accept-source-agreements
  --accept-package-agreements --disable-interactivity`. It downloaded and
  verified `gh_2.106.0_windows_amd64.msi` and reached "Starting package
  install...", then exceeded the 600 s foreground timeout and moved to
  background shell `sh_22a65a557001JnBvJUEfWHE5Dw`. Not polled further; waiting
  for automatic completion notification before continuing.
- NEXT after gh install: confirm `gh --version`; run device-code auth with
  output redirected to a temp log, read the user code from that log and give it
  to the user; after auth completes set local git identity from `gh api user`,
  `git init -b main`, `git add`, commit, create public repo `sigma-fpl-lut`,
  push. Do not print any token. If auth cannot be completed without user
  action, stop and hand the code/URL to the user.

K.196 GITHUB PUBLISH COMPLETED — REPO PUBLIC, PUSH VERIFIED (30/11)
- Winget MSI install failed with exit code 1603 and only "Install server not
  responding" in its log. Fell back to the OFFICIAL PORTABLE zip
  `gh_2.106.0_windows_amd64.zip`, SHA256
  `D406F442CA0BAA3D3E9C695E9CDED1AA48E67DAD3294B8947E5AB84F980B4844`,
  matching GitHub's published checksums. Extracted to
  `C:/Users/minhm/AppData/Local/Temp/opencode/gh_portable/bin/gh.exe`; no
  system-wide install.
- Device-code auth: gave user code `177D-8DC6` + https://github.com/login/device.
  The background shell exited 1 only because PowerShell treated gh's normal
  progress output on stderr as an error record; the log showed
  `Authentication complete` and `Logged in as mordecai247`.
  `gh auth status`: github.com account `mordecai247`, git protocol https,
  token scopes `gist, read:org, repo`. No token value printed.
- `gh api user` returned empty name/email, so local repo identity was set to
  `mordecai247` / `mordecai247@users.noreply.github.com`. `git init -b main`
  ran in `D:/Setup/sigma-github-publish`; `gh repo view` confirmed the target
  slug did not exist before creation.
- IMPORTANT FIX before commit: `.gitignore`'s `*.bin` rule was silently
  excluding all package `.BIN` files. Added
  `!add_lut_CANDIDATE/fpSup/**/*.BIN`; final staged set is 48 files including
  LOADER/COLS/SUPMGR and all 8 UI BINs. Regenerated `MANIFEST.tsv` (47 data
  rows, all hashes match) and staged it.
- Root commit `d81acb17e6d2c331a79353bacf56c3f73defc2ab`:
  `Curated Sigma fp L add-LUT candidate package and audit snapshot`.
- `gh repo create sigma-fpl-lut --public --source=. --remote=origin --push`
  created `https://github.com/mordecai247/sigma-fpl-lut`, visibility PUBLIC,
  default branch main. `git ls-remote origin HEAD` matches the local commit.
  `gh api ...git/trees/main?recursive=1` confirms all add_lut package BINs,
  cube, INSTALL/SHA/SOURCES and the zip are present on the remote.
- License MIT is in the repo. `package_release=MUST_STOP` is UNCHANGED: this
  publish is a research/candidate snapshot, not an approved LUT release, and no
  camera Match improvement is claimed. No labelled OFF vs LUT pair yet.

K.197 REVIEW OF EXTERNAL 3-TIER IMPROVEMENT PROPOSAL — MOSTLY ALREADY EXISTS (30/11)
- User asked to judge another agent's proposal (cube_adapter, PC-side fit,
  richer model). Diagnostic only: no build, no card write, no JFT/LUT4 write,
  no camera action. Evidence gathered read-only.
- DECISIVE: card `E:/fpSup/LUTDATA/21741000bf829425.JFT` SHA256
  `CDB2C1E75CA3ABD75EFED5160E7E70704F36ADE50BA0785D7D7EF512C9EC1FA1` equals the
  PC/Unicorn-fit KODAK JFT in §29 (`cdb2c1e7...`); `2a7410008f8fc148.JFT`
  `240B793E05B204191E3FFA0FC90993393C0F73824CE08805A1E923CAF36C5B1F` equals
  the §29 Fuji JFT. So PC-side fit ALREADY reproduces camera JFT byte-for-byte
  on the real card — Tier 2's "gate" is already passed.
- Parser: `analysis/_fpSup_full_src/fpSup/lut/cube.py` already handles BOM
  (`utf-8-sig`), comments via `shlex` (including a `#` inside a quoted TITLE),
  LUT_1D+3D shaper, DOMAIN_MIN/MAX vs LUT_*_INPUT_RANGE exclusivity, unknown
  headers, nan/huge domains; `test_import_native.py` covers BOM/CRLF/domain/
  shaper; `native/import.c` is the camera-side counterpart (16 MiB cap).
  Writing a third parser would only add divergence risk.
- Double-transform risk: the camera already carries declared per-LUT input
  space/gamma (`# FPSUP_USER_INPUT_COLOR_SPACE`, `# FPSUP_USER_INPUT_GAMMA`,
  `# FPSUP_OUTPUT_COLOR_SPACE rec709`, `# FPSUP_OUTPUT_GAMMA gamma24`,
  `# FPSUP_COLOR_MATRIX` in build_sup.py), and `lut4.c:410` builds the matrix
  from `s->color` while `lut4.c:419` applies `curve(gamma_id(s->color,s->gamma))`.
  Baking the input transform into the cube therefore applies it twice.
- Host fit already exists: `native/host/jfit_host.c` + `test_jfit.py` +
  `jft.py` ctypes loaders (`jf_host_fit/direct/untied`). The 5-8 min/cube figure
  is Unicorn overhead, not inherent to PC fitting.
- `jfit.c:307-318 jf_bound`: CEQ S and L bounds are 0..4.0 (q in [30,78));
  `conv.c:341` packs S as 683*S, so S=4.0 = 2732 words in a 16-bit field.
  4.0 is an fpSup fit bound, not a proven hardware limit; ISP behaviour above
  2732 is unverified.
- `jfit.c:33-42`: hue floor (GAP 3.75 deg / SAFE 3.8) is documented as an ISP
  interpolation requirement (camera 2026-11-10 magenta-in-greens when
  dest[17] < dest[16]). Not arbitrary — must NOT be loosened.
- `lvb.c:2`: the LUT already applies to MOV and JPG; `dng.py` already embeds a
  LUT into DNG RGBTables (offline reference for a future camera writer).
- Match shown = 100 - 10*mean dE76 (`conv.c conv_pct`, `jft.py match_percent`);
  the dE lives in the JFT header, so a PC-written JFT can carry a manufactured
  Match unless the result is independently re-rendered through the ISP model.
- Verdict: Tier 1 parser ~already done (reuse `cube.py`); Tier 1 baked input
  transform conflicts with camera metadata; Tier 1 grey-axis detection is
  unsound for creative LUTs (they intentionally move grey); clip%/grid-stats
  report is useful, Match prediction is not defensible. Tier 2 premise already
  proven; its byte-parity gate contradicts "improved fit" (two separate
  tracks); dE2000 optimises a different objective than the displayed dE76
  Match, so Match can drop. Tier 3: S=4.0 worth a camera-test-only probe; hue
  floor must not be loosened; extra tables speculative; post-capture JPEG is
  already covered by the ISP path and `dng.py`.
- Fundamental ceiling not addressed: model capacity (per-channel tone + 3x3
  matrix + 24-node CEQ), not optimiser iterations, caps Match on hard cubes.
  KODAK is already 99% (dE 0.08-0.24), so more iterations cannot help easy
  cubes and cannot exceed capacity on hard ones.
- Recommended order: (1) reuse `cube.py` for adapter + clip/grid diagnostics;
  (2) optionally ship pre-generated byte-identical JFTs, labelled "same as
  camera", keyed by (sha,color,gamma,amount,matrix) with the CAM1 name/size
  caveat; (3) only then evaluate fit changes on a separate track validated by
  independent render, not by the header. `package_release=MUST_STOP` unchanged.

K.198 USER APPROVED ITEM 1 — OFFLINE MATCH PREDICTOR BUILT (30/11)
- User: "Ok làm mục 1 đi". Built `tools/predict_match/predict_match.py` +
  `README.md`. Diagnostic only: no card write, no JFT install, no camera, no
  LUT4.BIN. Writes only under `analysis/predict_match_runs/`.
- Design decision: do NOT reimplement the ISP fit or read Match from a
  heuristic. The tool runs fpSup's own ARM worker (`conv.c -> jfit.c`) under
  Unicorn on the pinned SEG0 `AAA5208A...` / SEG1 `0DCACA8F...` images (hashes
  re-verified), so Match is the camera's own `conv_pct()` number. Reuses the
  proven setup from `generate_jft_fpSup_native.py` (import stubs, boot-dir shim,
  worker instruction-limit shim). Settings `--space/--gamma/--amount/--matrix`
  map to `library.configure`; omitted matrix = fpSup default `off`.
- Two modes: `--cube` = full prediction with a produced JFT; `--jft` = inspect
  an existing JFT, explicitly flagged `match_is_independently_recomputed=false`
  because Match comes from the camera-written header.
- Report adds JFT payload diagnostics that directly explain a low Match:
  `tone_at_max` (vs 8190), `ceq_s_at_bound` (vs 4.0 = 2732 words), minimum
  forward hue step (vs 3.752 deg floor), knee/shift, plus cube pre-clip rows/
  channels and HSV saturation.
- Fast validation already done in `--jft` mode on the card, read-only:
  `fd731000025e8a5c.JFT` (the 55% cube) → Match 55, dE 4.48/9.83/18.87,
  tone_at_max **1367/6144**, ceq_s_at_bound 1, min hue step 4.559 deg, knee on.
  These reproduce K.185's independent numbers exactly. KODAK
  `21741000bf829425.JFT` → Match 99, dE 0.08/0.16/0.24, tone_at_max 0,
  ceq_s_at_bound 0, min hue step 14.947 deg. Note: the card's KODAK JFT has
  matrix 0 (standard) and SHA `CDB2C1E7...`; the `--tag full` report in the
  workspace is the matrix-1 (off) variant `915BCB0A...`, so calibration must
  pass `--matrix standard` to reproduce that particular file.
- Full `--cube` calibration on the master `before_to_after.cube` (tag
  `calib_before`) COMPLETED: produced JFT SHA256
  `DF2F45C60FC1F15CEC25833652EAC06AEFCC837985AE81FDF66A9BF4250C985D`,
  byte-identical to `E:/fpSup/LUTDATA/fd731000025e8a5c.JFT`, Match **55**,
  516.6 s. This proves the predictor is the camera's own conversion, not a
  heuristic estimate. Full V1 prediction is still running in background.

K.199 HELD-OUT EVALUATOR BUILT WHILE V1 PREDICTION RUNS (30/11)
- User: "Tiếp tục chờ chạy nền, trong lúc chờ chạy nền thì làm gì đó để tiết
  kiệm thời gian". Built `tools/predict_match/holdout_eval.py` + updated
  `tools/predict_match/README.md`. Diagnostic only: no card/JFT/LUT4/camera
  writes. Writes only `analysis/predict_match_runs/holdout_runs/<tag>/`.
- Purpose: the JFT header Match is scored on the same 72 patches the fit can
  learn indirectly, so a high Match alone could hide overfit. This tool
  independently renders a JFT's packed tables and scores them on a deterministic
  random camera-RGB set that is not in the 11^3 grid, grey axis or 144 HSV
  fit samples. Also added `tools/predict_match/sweep_v1.py` to run step 2a
  settings sweeps (off/standard) sequentially with the hold-out gate attached;
  it reuses existing reports and never overwrites them.
- Implementation note: `jft.packed_lab()` needs a host ctypes build of
  `native/host/jfit_host.c`, but this Windows machine's clang has no MSVC/
  MinGW headers (`stdlib.h` missing, `-fPIC` rejected). So the tool ports
  `jf_unpack` + `jf_chain_t` + `jf_rgb_lab` from `native/jfit.c` directly to
  NumPy, using only public `jft.unpack` words. No rewritten fit is involved:
  it only replays the already-produced JFT's own tables.
- Validation of the port against the camera's own header numbers:
  - KODAK card JFT + its source cube → checker 72 mean dE **0.1009** vs header
    0.08, hold-out 1024 samples mean **0.1293**, p95 0.2779, max 0.3518.
  - 55% card JFT + master cube → checker mean **4.5594** vs header 4.48,
    p95 10.2765, max 18.681; hold-out mean **7.2358**, p95 19.855, max
    32.1378. The ~0.02-0.08 dE offset is float32/rounding in the camera's
    integer replay; the ordering and scale are correct.
- The hold-out number is a host cube-vs-JFT fit error, NOT a camera Match
  prediction or proof of displayed Match. It is the gate for step 2b: if a
  custom fit raises Match but worsens hold-out dE, it is overfit and rejected.
- `package_release=MUST_STOP` unchanged.

K.200 V1 GAMUT-COMPRESSED CUBE PREDICTED — MATCH DROPS 55 → 32 (30/11)
- Background full prediction of
  `analysis/before_after_match_fix_20261130/before_to_after_gamut90_35.cube`
  (SHA `8B2F5887B70F542D4604F3B074082F20A60E69C0B55CFAE374EAFD57D8AC4375`)
  completed in 593.9 s, read-only. Generated JFT
  `analysis/predict_match_runs/v1_candidate/fpSup/LUTDATA/1474100053f8dc16.JFT`
  SHA `6B7636BA2F5312EE1AC5436F185D1B3C1F87A1F4860A81A4E053B5A488EB92E7`.
- Camera-computed Match from that JFT: **32** (stats mean/p95/max dE
  `6.75 / 14.52 / 18.81`) versus baseline master-cube JFT **55**
  (`4.48 / 9.83 / 18.87`). V1 is rejected as a Match-improvement candidate.
- Independent hold-out gate: checker mean **6.8563** vs baseline **4.5594**
  (worse); 1024-sample hold-out mean **7.6896** vs **7.2358** (slightly worse),
  p95 **17.1563** vs **19.855** and max **27.4864** vs **32.1378** (tail better).
  Overall: gamut compression moved the fit away from the camera chain on the
  72 patches, so it cannot be claimed as better Match.
- Diagnostics (V1 vs baseline): `tone_at_max 1152/6144` vs `1367/6144`,
  `ceq_s_at_bound 1/24` vs `1/24`, min hue step `4.351°` vs `4.559°` (both above
  the `3.752°` floor), knee on, shift 1. Cube diagnostics: saturation mean
  `0.5016` vs `0.6393`, `final_at_edge_rows_pct 15.01` vs `81.618`, no pre-clip.
  Lower saturation/edge occupancy did not help the camera's own fit metric.
- IMPORTANT interpretation: Match is a fit-error number, not a picture-quality
  number. It must not be used to justify adding saturation on top of the LUT;
  the user's constraint stands: the card's `sdim1621` matrix is the standard and
  saturation must not be adjusted to override the LUT.
- The `--matrix standard` check for the same V1 cube is recorded in K.202; it
  did not change Match.
- `package_release=MUST_STOP` unchanged; no card/JFT/LUT4/camera/install write.
- Added `tools/predict_match/compare_runs.py`; it reads only prediction/hold-out
  reports and writes `analysis/predict_match_runs/summary.json`. It matches
  hold-out reports by JFT SHA, so `calib_before` correctly pairs with
  `baseline_55` despite the different tag names.

K.201 STEP-2b PATCH PLAN PREPARED, NOT APPLIED (30/11)
- Inspected `native/conv.c` to prepare the optional custom-fit experiment.
  NO source file was modified.
- The camera's Match is `100 - 10 × mean dE76` over 72 ColorChecker patches
  (`conv.c:390-405`, `conv_pct` at `:119-123`). Those 72 patches are loaded into
  `C->chk`/`C->chki`, rendered by `lvb_render`, and their Lab targets stored in
  `C->chkw` (`conv.c:543-545`, `:585-586`) but they are NOT part of the fit
  sample arrays (`CONV_N` grid+grey, `CONV_NX` +HSV, `CONV_ND` +dense extras).
- Least-invasive experiment: in a COPY of `conv.c`, after the dense targets are
  built, overwrite the first 72 `CONV_NX + j` entries of `C->xs/want/w` with
  `C->chk/chkw` and a chosen weight. `CONV_ND = CONV_NX + 3357` and
  `CONV_XW = 3060`, so no array needs resizing and all existing `CONV_ND` loops
  still run; the cost of this choice is that the dense selection metric also
  sees those 72 entries, which is acceptable only if the held-out gate passes.
- Keep `vfpv3-d16`, no NEON, unchanged `jfit.c` numerics. Build the patched
  native worker into a separate analysis-only path; never replace pinned `fpSup`.
- Any JFT from this variant is NOT byte-identical to a camera-generated JFT and
  must be labelled CANDIDATE. Pass criterion: higher camera Match AND no worse
  held-out mean/p95/max than the `off` baseline (7.2358/19.855/32.1378). If it
  only raises Match, it is rejected as overfit.
- `package_release=MUST_STOP` unchanged.

K.202 MATRIX STANDARD DOES NOT RECOVER V1 MATCH (30/11)
- Background prediction of the same V1 cube with `--matrix standard` completed
  in 551.1 s. JFT
  `analysis/predict_match_runs/v1_matrix_standard/fpSup/LUTDATA/1474100053f8dc16.JFT`
  SHA `DCE77114737394823AEDAC9FD8888B4A5A4E202F8C2B601BAC065AAA05F0CFE0`.
- Match is still **32**; header stats `6.75 / 14.52 / 18.81`, all JFT diagnostics
  identical to the `--matrix off` run (tone 1152/6144, CEQ bound 1/24, hue step
  `4.351°`, knee on, shift 1). Hold-out is also identical:
  checker `6.8563`, 1024-sample mean `7.6896`, p95 `17.1563`, max `27.4864`.
- Therefore the V1 loss is caused by the cube's gamut/contrast content, not by
  the `off` vs `standard` input-matrix setting. Step 2a gives no recovery; the
  only remaining offline route is the CANDIDATE custom-fit experiment in K.201,
  which still needs an explicit user decision before any code is patched.
- `compare_runs.py` summary now lists all three runs: baseline `55`, V1/off `32`,
  V1/standard `32`. `package_release=MUST_STOP` unchanged.

K.203 USER APPROVED 2b — CANDIDATE CHECKER-FIT SOURCE BUILT, RUNS STARTED (30/11)
- User chose "Thử 2b CANDIDATE". Built `tools/predict_match/build_candidate_native.py`
  and created a NEW analysis-only source tree
  `analysis/predict_match_runs/custom_fit_sources/checker_w4/native/`. The pinned
  fpSup `native/` directory was copied, never modified.
- Patch is confined to a copy of `conv.c`: after the 72 checker targets are
  loaded into `C->chk`/`C->chkw`, the first 72 entries of the dense fit set
  (`CONV_NX + j`, inside `CONV_ND`) are replaced by those checker samples with
  weight `4.0`. No array grows (`CONV_ND = CONV_NX + 3357`, `CONV_XW = 3060`),
  `jfit.c` numerics are untouched, VFP stays `vfpv3-d16`, no NEON token appears.
  Stock `conv.c` SHA `238A4E89...`; patched `conv.c` SHA
  `1179FAB0888951849AEC864A0E74F9C148CF141F36EE5CE32B7312BE28DF3EE7`.
- Compile was validated offline with fpSup's own `build_sup.build_sup()` on the
  patched `lut4.c`: a valid 110,968-byte LUT4 blob was produced in a temporary
  directory. No card/JFT/LUT4/camera write; the compiled blob was discarded.
- `predict_match.py` gained `--native-source`, which sets
  `test_library_native.MUTANT_SOURCE` before the card is booted. Reports from
  this mode are explicitly marked `candidate_fit: true` and
  `release_status: CANDIDATE — custom fit, NOT a camera-byte-identical JFT`.
- Two background predictions started in parallel on 6 cores, both read-only:
  V1 cube (`v1_checker_w4`) and the master cube (`master_checker_w4`). The first
  pair was killed by a mistaken 120 s shell timeout (exit 143) before any JFT or
  report was written; both PIDs were confirmed stopped and the output dirs were
  empty. Relaunched with a 1800 s timeout. Both will be followed by
  `holdout_eval.py`; a candidate is accepted only if Match rises and hold-out
  mean/p95/max do not get worse than the stock baseline.
- `package_release=MUST_STOP` unchanged; nothing from this experiment may be
  installed or published as a camera-equivalent match.

K.204 CANDIDATE CHECKER-FIT ON MASTER CUBE — MATCH 79, HOLD-OUT p95 FAILS GATE (30/11)
- `master_checker_w4` completed in 522.7 s. Generated JFT
  `analysis/predict_match_runs/master_checker_w4/fpSup/LUTDATA/fd731000025e8a5c.JFT`
  SHA `8CE2E5B008E234499D3E668863F0CDA6B9AA1F33039A318E7C91A59CC7130DE1`.
  Report correctly marks `candidate_fit: true`, `release_status: CANDIDATE`.
- Camera-computed Match rose **55 → 79** (stats mean/p95/max dE
  `2.13 / 5.10 / 8.22` versus stock `4.48 / 9.83 / 18.87`). JFT diagnostics:
  tone-at-max `1553/6144` vs `1367/6144`, hue step `4.603°` vs `4.559°`
  (above the `3.752°` floor), CEQ bound `1/24`, knee on, shift 0.
- Independent hold-out: checker mean `2.3533` (vs `4.5594`), 1024-sample mean
  **6.8717** (better than stock 7.2358), max **30.236** (better than 32.1378),
  but p95 **21.5146** is WORSE than stock **19.855**. Under the K.201 rule
  (mean, p95 and max all must not get worse), weight 4.0 is REJECTED as
  overfitting even though Match is higher.
- This is the expected trade-off: fitting the 72 scored patches more tightly
  improves the displayed Match metric but perturbs the tail of unseen samples.
  Next experiment: lower checker weights (2.0 and 1.0) to find whether Match
  still rises while hold-out p95 stays at or below the stock 19.855.
- `v1_checker_w4` completed in 561.7 s: Match **50** (vs V1 stock 32), JFT SHA
  `808664BFC737DA09DAC8D9611641BCCDB97CDEDCDF29C3690EA8BCB562BDE20D`, stats
  `4.99 / 10.13 / 16.51`, tone-at-max 0, CEQ bound 4/24, hue step `4.323°`.
  Hold-out: checker `5.4939`, mean **8.0092** (worse than V1 stock 7.6896 and
  master stock 7.2358), p95 `18.8085`, max `31.5439`. It improves V1's Match
  but fails the mean gate; V1 remains rejected.
- `package_release=MUST_STOP` unchanged; no JFT from this path may be installed
  or called camera-equivalent.

K.205 LOWER CHECKER WEIGHTS LAUNCHED (30/11)
- To test whether w4's p95 regression is weight-driven, created two further
  analysis-only source copies: `checker_w2` (`conv.c` SHA
  `5BFF0ACFB44492387BA0DA10BA49046B892C912C13EAAB4A098054FC86CBACAE`) and
  `checker_w1` (`1B93AD522AF2A96DC11714A0F9075AC162AF77495102B0CE1A16E01B9849E3BB`).
  Same patch, weights 2.0 and 1.0; no NEON, VFP unchanged.
- Background master-cube predictions `master_checker_w2` and `master_checker_w1`
  started in parallel with 1800 s timeouts, followed by hold-out gates when done.

K.206 CHECKER WEIGHTS 1.0 AND 2.0 — BOTH REJECTED BY HOLD-OUT p95 (30/11)
- `master_checker_w1` finished in 524.2 s. JFT SHA
  `41F0D695CBAAE3ECB23CEA19922D1387329A49B49D4C704012208281B1947FAA`,
  Match **67** (stock 55), header dE `3.34 / 8.61 / 11.27`, tone-at-max
  `1169/6144`, CEQ bound `0/24`, hue step `4.592°` (> floor `3.752°`).
  Hold-out: checker `3.4331`, mean **6.7767** (better), max **28.7035**
  (better), p95 **21.111** WORSE than stock **19.855** → REJECTED.
- `master_checker_w2` finished in 524.6 s. JFT SHA
  `926F8D3F9AE9D3E178B94A98BC3C4ACDBCB0A6D9082802C336A09B1B49823785`,
  Match **72**, header dE `2.78 / 6.95 / 11.34`, tone-at-max `172/6144`,
  CEQ bound `1/24`, hue step `4.521°`. Hold-out: checker `2.9198`, mean
  **6.5709** (best of the sweep), max **29.0636** (better), p95 **21.4275**
  WORSE than stock **19.855** → REJECTED. The first hold-out command had a
  mistyped cube path and exited with `FileNotFoundError` before writing any
  report; the corrected command completed normally.
- Combined with w4 (Match 79, p95 21.5146), every tested weight raises Match
  and improves hold-out mean/max but keeps p95 above the stock gate. Lowering
  weight from 4 → 1 only moves p95 `21.5146 → 21.111`; the tail regression is
  not eliminated by these weights.
- `compare_runs.py` summary now lists seven runs; `package_release=MUST_STOP`
  unchanged. No JFT from this path is camera-equivalent or installable.

K.207 SUB-UNIT CHECKER WEIGHTS LAUNCHED (30/11)
- To test whether the p95 regression disappears below weight 1.0, fixed
  `build_candidate_native.py` formatting from `:.1f` to `:g` so `0.25` is not
  truncated to `0.2` in the patched C literal. Re-audited: no NEON, VFP and
  `jfit.c` untouched, pinned source never modified.
- Two new analysis-only copies: `checker_w05` (`conv.c` SHA
  `F12DAD2A36AA14A2442CFB349A9432606CA85F990E9CC82FF1C55BAE66C9388E`) and
  `checker_w025` (`F67004ACB88A75D4974F17FAEC01DBAB077B2C7636242D7CED6F52A15ACCFFF9`).
- Background predictions `master_checker_w05` and `master_checker_w025` started
  in parallel on the master cube with 1800 s timeouts. Same accept rule: Match
  must rise AND hold-out mean/p95/max must all be no worse than stock
  `7.2358 / 19.855 / 32.1378`; otherwise the variant is overfit and rejected.

K.208 SUB-UNIT WEIGHTS 0.5 AND 0.25 — STILL REJECTED, 0.25 NEARLY PASSES (30/11)
- `master_checker_w05` finished in 529.4 s. JFT SHA
  `A6E08C3A7AE98763100F6A8BBFC23BA304A368030DE3B689C44F913BB5EAB0F0`, Match
  **64**, header dE `3.57 / 9.23 / 12.24`, tone-at-max `1895/6144`, CEQ bound
  `0/24`, hue step `4.570°`. Hold-out: checker `3.6702`, mean `6.7662`,
  p95 **20.7593** (worse than 19.855), max `29.535` (better) → REJECTED.
- `master_checker_w025` finished in 531.8 s. JFT SHA
  `53E50A625382DBA3B374EA37369D248D9B3826E0889FA2E53FEDC97D71441AAB`, Match
  **62**, header dE `3.75 / 9.37 / 16.50`, tone-at-max `1502/6144`, CEQ bound
  `0/24`, hue step `4.576°`. Hold-out: checker `3.9057`, mean `6.7149`
  (better), p95 **19.9372** (only `+0.0822` above stock), max `28.6073`
  (better) → REJECTED by the strict gate, but closest so far.
- p95 versus weight shows a monotonic approach to the stock gate:
  `w4 21.5146`, `w2 21.4275`, `w1 21.111`, `w0.5 20.7593`, `w0.25 19.9372`,
  stock `19.855`. Match falls with weight (`79 → 72 → 67 → 64 → 62 → 55`), so
  the passing window, if any, is narrow and just below weight 0.25.
- `compare_runs.py` summary now lists nine runs. `package_release=MUST_STOP`
  unchanged; no candidate JFT is camera-equivalent or installable.

K.209 FINAL LOW-WEIGHT PROBE LAUNCHED (30/11)
- Created two further analysis-only copies with the same audited patch:
  `checker_w02` (`conv.c` SHA
  `73D45839A4E647C97983C31E864EA27AEB9A81BB19699B4B460C530AB61B4826`) and
  `checker_w015` (`951A3AD1F1FAD29F6C008926C0BA305DE52BB6452023BF7652D60D0E7C183D70`).
- Background predictions `master_checker_w02` and `master_checker_w015` started
  in parallel with 1800 s timeouts. If either gives Match > 55 with hold-out
  p95 `<= 19.855` and mean/max no worse than stock, it becomes the first
  CANDIDATE that passes the pre-registered anti-overfit gate. Otherwise the
  checker-fit direction is closed and reported as a negative result.

K.210 FINAL PROBE — w015 IS FIRST OFFLINE GATE-PASSING CANDIDATE (30/11)
- `master_checker_w015` finished in 529.9 s. JFT SHA
  `EE5F7DC5B58AB6EDEC088B4427BF42388D33A810991A299B6303132DEA1EE30B`. Report
  marks `candidate_fit: true`, `release_status: CANDIDATE`. Camera-computed
  Match **62** versus stock **55**; header dE `3.76 / 9.06 / 15.65` versus stock
  `4.48 / 9.83 / 18.87`. Diagnostics: tone-at-max `1313/6144`, CEQ bound `0/24`,
  hue step `4.537°` (> floor `3.752°`), knee on, shift 0, no NEON.
- Independent hold-out: checker mean `3.8945` (stock `4.5594`), 1024-sample
  mean **6.8839** (stock `7.2358`), p95 **19.7494** (stock `19.855`), max
  **28.8471** (stock `32.1378`). All four pre-registered conditions pass:
  Match `+7`; mean `-0.3519`; p95 `-0.1056`; max `-3.2907`.
- `master_checker_w02` finished in 531.5 s: Match still **55**, JFT SHA
  `9CD011F1531A21536A102ED7B337A05F08E458A84F600655BFB40B35C95EF2BB`, hold-out
  mean `7.2503`, p95 `20.3526`, max `32.0416`. It fails both the Match-rise and
  p95 conditions, so it is rejected.
- `compare_runs.py` now writes machine-readable `gate_status` / `gate_checks`
  against the `calib_before` baseline. Across all eleven runs, only
  `master_checker_w015` is marked `PASS`; w4/w2/w1/w0.5/w0.25/w0.02 fail p95
  (or Match), V1 runs remain rejected, and baseline/diagnostic runs are
  `NOT EVALUATED`.
- Selected offline CANDIDATE source:
  `analysis/predict_match_runs/custom_fit_sources/checker_w015/native/lut4.c`
  (`conv.c` SHA `951A3AD1F1FAD29F6C008926C0BA305DE52BB6452023BF7652D60D0E7C183D70`).
  It is still NOT byte-identical to a camera-generated JFT and is NOT an
  installed or release candidate. `package_release=MUST_STOP` is unchanged:
  the labelled COLOR OFF vs LUT same-scene JPG pair and real-camera verification
  remain required before any release claim. No card/JFT-install/LUT4/camera
  write was made.
- Final source audit: all five predictor tools pass `py_compile`; stock `conv.c`
  SHA is unchanged `238A4E89...`, patched `conv.c` SHA matches its manifest
  `951A3AD1...`. The only `neon` token in the patched tree is the pre-existing
  `jfit.c:11` comment present verbatim in the pinned stock tree (NEON registers
  are not saved); no NEON code or intrinsic was introduced.

K.211 PUBLISH SYNC COMPLETED (30/11)
- The earlier background `git push` failures were environmental: the background
  shell could not resolve `git` and later could not open an auth dialog. Used the
  absolute `C:\Program Files\Git\cmd\git.exe` and the already-authenticated
  portable `gh` (`gh auth setup-git`); no token was printed or stored in the
  repo.
- Pushed local commits `a2de523` and `ee6ce92` to
  `https://github.com/mordecai247/sigma-fpl-lut.git`. Verified
  `refs/heads/main = ee6ce92e631ea5f2f9e615a1711f74152e905691` and a clean
  working tree. The published HANDOVER now includes K.203–K.210 (the offline
  checker-fit sweep and the w015 CANDIDATE gate result).
- Publication is a handover/evidence sync only. The installer remains
  `add_lut_CANDIDATE`; `package_release=MUST_STOP` is unchanged and no camera
  Match gain is claimed without the labelled COLOR OFF vs LUT same-scene JPG
  pair and real-camera verification.

K.212 SPACE/GAMMA ADVICE — Ricoh_GR_Positive_Film.cube (30/11)
- User asked which space/gamma to use for
  `21FilmLookLuts/LUTs/Ricoh_GR_Positive_Film.cube`. Read-only inspection only;
  the cube was NOT modified.
- Evidence: header says "Virtual LUT Lab 2.2 color-only export" (2.2 is the
  pack/app version, NOT a gamma value) and "Display-referred RGB input,
  not V-Log"; no `FPSUP_INPUT_*` author lines.
  The neutral axis is essentially same-domain/encoded
  (`0.25→0.1992`, `0.50→0.5044`, `0.75→0.8095`, `0.875→0.9614`, clipping near
  `0.94`), i.e. it expects gamma-encoded display RGB in and out, not linear or
  log input. K.36 already fixed the same 21-look pack family at Rec.709 /
  Gamma 2.4 / Color matrix OFF.
- Recommendation: `input_space=rec709`, `input_gamma=gamma24`,
  `color_matrix=off`. Do NOT use `linear`, `gamma26`, `srgb`/`srgb`, or the
  `rec709` gamma menu item (fpSup marks it as "pending; no numerical
  substitute"); do not apply Standard/saturation on top of the LUT.
- If tags are ever baked into a COPY for import, the lines are
  `# FPSUP_INPUT_COLOR_SPACE rec709`, `# FPSUP_INPUT_GAMMA gamma24`,
  `# FPSUP_COLOR_MATRIX off`; otherwise set the same values in the UI/override.
  `package_release=MUST_STOP` and all no-write constraints remain unchanged.

