# Fast PC-only diagnostic report — SIGMA fp Ver5.02 fpSup LUT → SIGMA fp L Ver3.02

## 0. Scope and constraints respected

- Workspace: `D:\Setup\sigma mod` (Windows, Python 3.12, `capstone`, `unicorn`).
- No existing source file was modified. Only **new** `fast_*` files were created.
- SD card and camera were not touched. All results below come from static binary analysis, existing logs, and Unicorn emulation.
- Every conclusion is labelled **CONFIRMED** (directly evidenced), **INFERRED** (strong evidence, not proven), or **SPECULATION**.

---

## 1. Most important correction to the prior working theory

**CONFIRMED:** `test_results.csv` contains a `V63` row with result `hang`, but that is the *base/unpatched* variant, following the same naming pattern as `V60`, `V61`, `V62`.

**CONFIRMED:** The clamp build is named `V63_CLAMP_COUNT`. Running:

```bat
python "D:\Setup\sigma mod\auto_test.py" plan
```

still reports:

```text
V63_CLAMP_COUNT          expect=?     result=-     ?  <== NEXT
V64_SKIP_4CALLS          expect=?     result=-     ?
V65_CLAMP_EXIT_1AB8      expect=?     result=-     ?
```

Therefore the earlier statement “V63 clamp was tested and still hangs” is **wrong**. The count-clamp candidate has **not** had a hardware test yet.

Verified artifact:

```text
stages\V63_CLAMP_COUNT.zip
  files = 14
  fpSup/LOADER.BIN length = 21864
  SHA256 = c371357d1bb34e04ac3c40c68190247d3ce0ace66c3a96af55ac685259050286
  bytes at 0x315C = 40 26 b6 46   ; movs r6,#0x40 ; mov lr,r6
  bytes at 0x194C = 45 f2 46 51   ; original call-site code
  bytes at 0x1A1A = da f8 7c 10   ; original code
```

---

## 2. Hardware evidence already obtained

From `test_results.csv` (`b.w 0x8C2` early-exit patches):

| Variant | Patch point | Result | Meaning |
|---|---:|---|---|
| `V59_FULL_1886` | `0x1886` | boot | Everything before `0x1886` is OK. |
| `V60_FULL_1B22` | `0x1B22` | hang | Failure somewhere in `0x1886..0x1B22`. |
| `V61_FULL_1A1A` | `0x1A1A` | hang | Failure before `0x1A1A`. |
| `V62_FULL_194C` | `0x194C` | boot | Code through `0x194A` is OK. |

**CONFIRMED:** Assuming the early-exit patches behave as unconditional branches to `0x8C2`, the hang is localized to:

```text
0x194C .. 0x1A18
```

That window contains the setup and the four calls:

```text
0x199C: bl #0x3124
0x19C4: bl #0x3124
0x19E8: bl #0x3124
0x1A08: bl #0x3124
```

It does **not** include the later `0x1A1A..0x1B22` record/copy loops, because `V61_FULL_1A1A` hung before reaching `0x1A1A`.

**INFERRED:** The prime suspect is helper `0x3124` and/or the runtime list/context it consumes, not the earlier string-copy loops (those ran successfully in `V62_FULL_194C`).

---

## 3. Differential LOADER analysis

### 3.1 Byte-level comparison

Baseline:

```text
original fp LOADER:  fpsup-lut-v0.1.1test\fpSup\LOADER.BIN
  length  = 21864
  SHA256  = 5aa2be9685433625838495ec13fe5f06fc897d53bb38a9514fd9355a38b563c8

ported fp L LOADER:  fpl_port_v5\fpSup\LOADER.BIN
  length  = 21864
  SHA256  = bca96de1ea1000287e149056d8889ce6ef7c3088c88978eb02c2cc40648a24fa
```

**CONFIRMED:** 219 bytes differ, in 72 contiguous runs.

Using `fast_diff.py` with the address map from `build_v3.py` plus the two v5-specific mappings, all differences inside the hardware-localized failure window are accounted for as expected address remaps:

| Offset | Original fp | Ported fp L | Meaning |
|---:|---|---|---|
| `0x1964..0x1967` | `0xC056461C` | `0xC0560734` | call-1 firmware pointer |
| `0x19A2..0x19A5` | `0xC05E5B58` | `0xC05E1D38` | call-2 firmware pointer |

**CONFIRMED:** Helper `0x3124..0x3384` is **byte-identical** between original fp LOADER and ported fp L LOADER.

Three normalized anomalies remain outside the failure window:

```text
0x268A: low half 0xB6E0 -> 0x9320 (consistent with 0xC002B6E0 -> 0xC0029320)
0x4900: MOVW 0x3F30 -> 0x0078 (no MAP entry; unresolved)
0x4C1C: MOVW 0xCCB9 -> 0x8E99 (no MAP entry; unresolved)
```

**CONFIRMED:** None of these three is inside `0x1886..0x1B30` or helper `0x3124..0x3384`, so they do not affect the present localization. **INFERRED:** they are probably additional address/constant remaps missing from the current MAP, but that is not proven.

### 3.2 No stale-v4 confound in the stage builds

**CONFIRMED:** `make_v60.py`, `make_v61.py`, `make_v62.py`, `make_v63.py`, `make_v64.py`, and `make_v65.py` all read:

```python
orig = open(BASE + "\fpl_port_v5\fpSup\LOADER.BIN", "rb").read()
```

The older `FPL302_FULL_V4.zip` contains a LOADER with 189 stale address bytes versus v5, but those stage builders replace `fpSup/LOADER.BIN` with the patched v5-derived image. Therefore the V60–V65 stage tests are not using the stale v4 LOADER.

### 3.3 Firmware key verification at the four mapped pointers

`fast_fwkeys.py` compared the 4-byte signature at each mapped firmware pointer with the value the LOADER stores at `[sp+0x90]` before the corresponding `bl #0x3124`.

| Call | fp address | fp L address | Expected key | Bytes | Result |
|---:|---:|---:|---:|---|---|
| 1 | `0xC056461C` | `0xC0560734` | `0xEB000005` | `05 00 00 eb` | match |
| 2 | `0xC05E5B58` | `0xC05E1D38` | `0x3FFFF1B1` | `b1 f1 ff 3f` | match |
| 3 | `0xC05E61C8` | `0xC05E23A8` | `0x428A6942` | `42 69 8a 42` | match |
| 4 | `0xC05E61E0` | `0xC05E23C0` | `0x69406902` | `02 69 40 69` | match |

**CONFIRMED:** The four firmware pointers used by the failing calls point to bytes with the expected keys on fp L. No stale key literal was found in the call sites.

---

## 4. Loop analysis

`fast_loops.py` enumerated all backward branches in `0x1886..0x1B40` and `0x3124..0x3384`.

### 4.1 Helper `0x3124`

Main record walk:

```text
0x315C: ldr.w lr, [sl, #0x84]        ; record count
0x316A: add.w  r6, sl, #0x9e        ; records at sl+0x9e + 12*i
0x3178: adds   r6, #0xc
0x317A: subs.w lr, lr, #1
0x317E: beq    0x3244
0x3180: ldrb   r4, [r6]
0x3184: bne    0x3178               ; scan to NUL
0x3198: bhs    0x3178
0x31E0: b      0x3178
```

**CONFIRMED:** The loop count comes from runtime context field `[sl+0x84]`; records are 12-byte entries starting at `sl+0x9e`.

Other helper loops:

```text
0x3226..0x3230  fixed 0x27-byte copy
0x32EE..0x32FA  fixed 0x27-byte copy
0x3272..0x327E  bounded by r2; r2=4 at all four call sites
0x3284..0x328C  bounded by r2
0x3326..0x3332  bounded by r2
```

**CONFIRMED:** Only the `0x3178` walk is data-count-driven without an internal hard ceiling.

### 4.2 The proposed clamp patch

`V63_CLAMP_COUNT.zip` changes exactly four bytes:

```text
0x315C: daf884e0   ldr.w lr, [sl, #0x84]
     -> 4026b646   movs r6,#0x40 ; mov lr,r6
```

**CONFIRMED:** Capstone decodes the replacement exactly as intended. The clobbered `r6` is overwritten at `0x316A` before the record walk, so that side effect appears harmless.

**INFERRED:** If the hardware hang is caused by an oversized/corrupt `[sl+0x84]` count, this patch should let all four helper calls terminate.

---

## 5. Unicorn emulation

`fast_emu_helper.py` was created to emulate helper `0x3124` with:

- real fp L firmware mapped at `0xC0000000`,
- v5 LOADER mapped at `0x00100000`,
- synthetic context at `0x20000000`,
- stack at `0x30000000`,
- stubs for the cache/maintenance calls seen in the prior emulator,
- fuzzed `[sl+0x84]` values and zero/nonzero record contents,
- hot-PC loop detection.

Observed with synthetic context:

| Scenario | Result |
|---|---|
| `count = 0xFFFFFFFF`, zeroed records | PC hotspots at `0x3178`, `0x3180`, `0x3182`, `0x3184`, `0x3198`; run hits the instruction limit |
| same with `4026b646` clamp at `0x315C` | helper returns normally after bounded work |
| small counts (`0`, `1`, `4`, `8`) | helper returns normally |

**CONFIRMED:** The emulator can reproduce a count-driven infinite loop at `0x3178..0x3198`, and the clamp patch terminates it.

**LIMITATION / SPECULATION:** The emulator still uses a synthetic context. It does not reproduce the full hardware state built by `0x6D4..0x8C2`, so it does not prove the real camera hang has the same cause. A full stage-2 emulation would require the actual `[sl+0x84]`, `[sl+0x7C]`, `[sl+0x80]`, `[sl+0x88]`, `[sl+0x8C]`, `[sl+0x90]`, and record bytes from a live or accurately reconstructed context.

---

## 6. Live RAM extraction feasibility

**CONFIRMED:** `fpl302_ptp_report.txt` lists only standard PTP operations (`0x1001`, `0x1002`, `GetDeviceInfo`, etc.) and no RAM-read/vendor memory operation. The captured commands are only `OpenSession` and `GetDeviceInfo`.

**CONFIRMED:** AutoRun sources (`extracted\fpsup-lut-v0.1.1test\AutoRun.txt`, `fpl_port\AutoRun.fpL.txt`) and the workspace tooling use `mem set`, `echo`, and `display osdfile`; no `mem get`, `mem read`, `mem dump`, or equivalent was found.

**INFERRED:** With the camera hung, USB PTP is unlikely to be usable anyway; no existing mechanism in this workspace can read live camera RAM. A custom in-loader diagnostic that writes context fields to `LOAD.LOG` would be new development and would still require a hardware run.

**CONCLUSION:** Live RAM extraction is not available with current tooling. PC-only static/emulation work is the fastest remaining path.

---

## 7. Concrete scripts created

All are new files in `D:\Setup\sigma mod`:

| Script | Purpose |
|---|---|
| `fast_probe.py` | Compute LOADER size/hash and byte-diff runs. |
| `fast_disasm.py` / `fast_disasm.txt` | Disassemble ported/original hang region. |
| `fast_helper.py` / `fast_helper.txt` | Dump helper `0x3124..0x3380`. |
| `fast_fwkeys.py` | Verify firmware bytes at the four mapped key pointers. |
| `fast_context.py` / `fast_context.txt` | Dump context-builder/trampoline `0x6D4..0x8C2`. |
| `fast_diff.py` / `fast_diff.txt` | Normalize LOADER diffs against the address MAP. |
| `fast_zips.py` | Compare v5 against V3/V4/V63 stage ZIP LOADER bytes. |
| `fast_v4v5.py` / `fast_v4v5.txt` | Show the 189 stale v4→v5 address bytes. |
| `fast_addrscan.py` | Enumerate residual `0xC0xxxxxx` pointers/pairs in v5 LOADER. |
| `fast_emu_helper.py` / `fast_emu_helper.txt` | Unicorn helper reproduction and clamp-patch test. |
| `fast_verifyvars.py` | Verify exact patch bytes in V59–V63 stage ZIPs. |
| `fast_loops.py` / `fast_loops.txt` | Enumerate/classify backward branches and verify patch byte prototypes. |
| `fast_logfind.py` | Search for `LOAD.LOG` string references. |
| `fast_fingerprint.py` | Compare normalized firmware code around mapped pointers. |
| `fast_build_clamp_v5.py` | Reproduce/verify the v5-derived clamp candidate. |

---

## 8. Recommended next action — one hardware test

**RECOMMENDATION:** Run the already-built clamp candidate:

```bat
python "D:\Setup\sigma mod\auto_test.py" run V63_CLAMP_COUNT
```

or use the project's normal flash/watch flow, but only with:

```text
D:\Setup\sigma mod\stages\V63_CLAMP_COUNT.zip
```

Do **not** test `V64_SKIP_4CALLS` or `V65_CLAMP_EXIT_1AB8` yet.

Why this is the highest-value single test:

1. Hardware already localizes the hang to the four helper-call window.
2. The only data-count-driven loop in that code is helper `0x3178`, bounded by `[sl+0x84]`.
3. The clamp patch is a four-byte, verified change to the v5 LOADER.
4. The clamp candidate has **not** been tested; `auto_test.py plan` still marks it `NEXT`.
5. Unicorn shows the clamp terminates the only reproducible hot loop.

Interpretation of the single result:

| Result | Conclusion |
|---|---|
| **boots** | **CONFIRMED in hardware:** the hang is caused by the runtime record count/list consumed by helper `0x3124`; the clamp is a viable fix direction. |
| **hangs** | **CONFIRMED:** count alone is not sufficient; the next diagnostic would be `V64_SKIP_4CALLS` (not part of this one-test recommendation). |

No SD-card or camera operation was performed while producing this report.
