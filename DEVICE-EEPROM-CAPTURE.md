# Device EEPROM capture and encoding

> **Later evidence:** repeated 2,048-byte reads support a likely 2 KiB EEPROM with 0x50–0x57 banked addressing. See [current memory findings](docs/MEMORY.md). The historical analysis below retains its original capture scope.

> Source: [outputs/DEVICE-EEPROM-CAPTURE.md](https://github.com/beniseman/open-linescale/blob/main/outputs/DEVICE-EEPROM-CAPTURE.md). Imported 2026-12-02; linked supporting research remains in the source repository.

> **Private device data.** This page and its linked files include the exact device-specific settings, calibration, cached identifiers and potentially credentials. Keep them private; review before publishing, sharing or committing to a public repository.

Captured on 2026-11-16 using the custom read-only diagnostic firmware. The original serial output reports two matching reads and includes every offset from `0x000` through `0x1DC` once. The capture covers the **477-byte V4.240 settings block**; the EEPROM’s total capacity has not been identified.

- [Exact binary capture](https://github.com/beniseman/open-linescale/blob/main/outputs/device-eeprom-2026-11-16/settings-477.bin) — 477 bytes, SHA-256 `2c2a96fec7df6c5a002be8885b5dd04bafd4a59eabede09946813b0ceea19edd`.
- [Original serial capture](https://github.com/beniseman/open-linescale/blob/main/outputs/device-eeprom-2026-11-16/serial-capture.txt) — the supplied text, unchanged, including status and heartbeat lines.
- [Detailed settings lifecycle and vendor call sites](https://github.com/beniseman/open-linescale/blob/main/outputs/SETTINGS-LIFECYCLE.md).

These are records of what the diagnostic reported, not proof that every byte was correctly read or that calibration is accurate. Repeated matching reads improve confidence but can repeat the same addressing or electrical error. Vendor firmware was reported functional and calibrated after a prior restore; this captured block has not been independently verified against an external EEPROM backup.

## How to read the data

Offsets below are byte positions in the EEPROM settings block, starting at zero. Multi-byte integers are **little-endian**; signed fields use two’s complement. The identified zero references and gain are IEEE-754 32-bit little-endian floats. Single-byte settings often store an index or flag, not the displayed value. The 12-entry log tables are four sampling-rate rows by three unit columns; thresholds are 32-bit integers and durations are 16-bit seconds. Unknown bytes must be preserved.

For example, the first nonzero calibration reference at `0x04F–0x052` is `F4 01 00 00`, which decodes to the integer 500. The gain bytes at `0x083–0x086` are `00 00 80 3F`, which decode to the float 1.0. Reference-load unit/scaling and some settings indexes remain unresolved.

## Decoded fields

| Offset | Meaning | Captured value |
|---|---|---|
| 000–001 | Initialization markers | 55 AA, as expected by the vendor initialization path |
| 002 | Power-save/lock timeout index | 0 |
| 003–006 | Relative-zero reference, binary32 | -0.0292205810546875; unit/scaling requires further tracing |
| 007–00A / 00B–00E | Calibration / user acceleration settings, signed 32-bit | 9792 / 9807; exact display scaling needs verification |
| 00F–014 | Date format, power-save level, auto-zero, auto-off, unit, rate indexes | 1, 0, 2, 0, 2, 3 respectively; menu option labels need decoding |
| 015–018 | Absolute-zero baseline, binary32 | -123.89522552490234; unit/scaling requires further tracing |
| 019–01E | Absolute/relative selector, log count, overwrite index, logging, overwrite, UART index | 1, 4, 0, 0, 0, 3 respectively. Count is metadata, not a read of actual logs. |
| 03F–04A | Cached Bluetooth address | 12-byte text field exists; omitted here to avoid exposing an identifier. It need not equal the current module address. |
| 04B–066 | Seven reference-load calibration entries, signed 32-bit | 0, 500, 1000, 1500, 2000, 2500, 3000; exact unit/scale not yet confirmed |
| 067–082 | Seven corresponding raw ADC calibration entries, signed 32-bit | 38856, 141713, 244571, 347696, 451027, 554625, 658260 |
| 083–086 | Calibration gain, IEEE-754 binary32 | 1.0 |
| 08B–08E | Single/continuous, peak, overload selection, calibration status | 1, 0, 0, 0; numeric status meaning remains uncertain |
| 09F | Vendor checksum | 01. A matching checksum would require an 8-bit seed contribution CB; actual MCU-derived seed unavailable, so checksum is unverified. Check covers 000–09D only and is weak. |
| 0A0–0A8 | Maximum-load record and metadata | Raw signed value 553; decimal index 2, unit code 2, date bytes 25/3/13. Exact display and year interpretation require code mapping. |
| 0A9–0AB | Last-calibration date bytes | 0/0/0; not a valid calendar date. Unknown whether device lacks a stored date or uses a sentinel. |
| 0AC–0AE | Display rotation, advertising option, Bluetooth disable flag | 0, 0, 0; zero disable flag means Bluetooth enabled. |
| 0B9–0E8 | Load-shift time table, 12 × 32-bit | All zero |
| 0E9–118 | Load-shift threshold table, 12 × 32-bit | All zero |
| 119–148 | Capture-start threshold table, 12 × 32-bit | All one |
| 149–178 | Capture-end threshold table, 12 × 32-bit | All zero |
| 179–190 | Minimum log duration, 12 × 16-bit | All one second |
| 191–1A8 | Pre-trigger duration, 12 × 16-bit | All zero seconds |
| 1A9–1C0 | Maximum log duration, 12 × 16-bit | All one second; investigate configuration/version before assigning operational meaning. |


Other bytes, including credential/service-related fields and `0x1C1–0x1DC`, are retained in the exact capture but are not confidently decoded. The settings block contains log metadata, not the separate stored log data.

## Checksum

V4.240 computes an 8-bit accumulator initialized from the bitwise OR of the low and high bytes of a 16-bit device-code-derived seed. For each offset `i` from `0x000` through `0x09D`, it adds `(byte[i] XOR i)` modulo 256. The result is stored at `0x09F`; `0x09E` and the bytes after `0x09F` are outside this checksum. The captured checksum is `0x01`. A match would require seed contribution `0xCB`, but the actual MCU-derived seed was not captured, so **the checksum has not been verified**. A match would not prove calibration accuracy. See [checksum and recovery analysis](https://github.com/beniseman/open-linescale/blob/main/outputs/EEPROM-AND-PROTECTION.md).

## Exact extracted bytes

Each line is labelled with its starting offset; the final line has 13 bytes. This is the same byte sequence as the binary capture.

```text
000: 55 AA 00 00 60 EF BC 40 26 00 00 4F 26 00 00 01
010: 00 02 00 02 03 5B CA F7 C2 01 04 00 00 00 03 6A
020: 00 00 00 E9 00 00 00 68 00 00 00 00 00 00 00 00
030: 00 00 00 00 00 00 00 0F 00 0F 00 0F 00 0F 00 36
040: 43 42 32 46 44 38 36 36 42 30 46 00 00 00 00 F4
050: 01 00 00 E8 03 00 00 DC 05 00 00 D0 07 00 00 C4
060: 09 00 00 B8 0B 00 00 C8 97 00 00 91 29 02 00 5B
070: BB 03 00 30 4E 05 00 D3 E1 06 00 81 76 08 00 54
080: 0B 0A 00 00 00 80 3F 40 3F 03 00 01 00 00 00 05
090: 00 02 00 05 00 05 00 03 00 01 00 03 00 03 00 01
0A0: 29 02 00 00 02 02 19 03 0D 00 00 00 00 00 00 00
0B0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0C0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0D0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0E0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
0F0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
100: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
110: 00 00 00 00 00 00 00 00 00 01 00 00 00 01 00 00
120: 00 01 00 00 00 01 00 00 00 01 00 00 00 01 00 00
130: 00 01 00 00 00 01 00 00 00 01 00 00 00 01 00 00
140: 00 01 00 00 00 01 00 00 00 00 00 00 00 00 00 00
150: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
160: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
170: 00 00 00 00 00 00 00 00 00 01 00 01 00 01 00 01
180: 00 01 00 01 00 01 00 01 00 01 00 01 00 01 00 01
190: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
1A0: 00 00 00 00 00 00 00 00 00 01 00 01 00 01 00 01
1B0: 00 01 00 01 00 01 00 01 00 01 00 01 00 01 00 01
1C0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
1D0: 00 00 00 00 00 00 00 00 00 00 00 00 00
```

## Evidence and limitations

Field meanings come from the V4.240 settings pointer map and recovered routines, including [calibration](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800020c_calibration_run_procedure.c), [settings load](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/08004baa_settings_load_eeprom.c), and [range validation](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/08005140_settings_validate_ranges.c). Function names are analytical labels. Date, service fields, unit scaling and several option labels remain uncertain. No device writes were performed to create this document.
