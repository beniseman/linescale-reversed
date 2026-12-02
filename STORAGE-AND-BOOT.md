# Boot path and calibration storage — V4.240

> **Later evidence:** repeated 2,048-byte reads support a likely 2 KiB EEPROM with 0x50–0x57 banked addressing. See [current memory findings](docs/MEMORY.md). The historical analysis below retains its original capture scope.

> Source: [outputs/linescale-research/STORAGE-AND-BOOT.md](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/STORAGE-AND-BOOT.md). Imported 2026-12-02; linked supporting research remains in the source repository.

## Findings and confidence

**The firmware contains an external serial EEPROM read/write driver and loads calibration/settings into a 477-byte RAM shadow. Calibration is not merely an unidentified address somewhere in MCU application flash.** This conclusion is supported by the driver's I2C transactions, startup load/save calls, recovered pointer table and calibration code. The exact physical EEPROM part and its complete capacity remain unconfirmed.

The user-supplied screenshot independently agrees with the saved official guide: GD32F103RET6, application address `0x08000000`, **Erase necessary pages**, verify enabled, option-byte download unchecked. This supports the existing update model but is not a substitute for a device backup.

## How application code is loaded

1. The official procedure inserts the firmware dongle with the unit switched off and invokes GigaDevice MCU ISP Programmer through the USB-to-UART connection.
2. GigaDevice's documentation describes the factory loader in separate system ROM, selected by boot configuration. The application HEX does not contain that ROM. The adapter's exact boot-select wiring is still unknown.
3. The file supplies application data at `0x08000000–0x0801988B`. Its first words are the initial stack `0x2000FD68` and reset vector `0x08012935` (Thumb entry at `0x08012934`). The HEX start-linear address `0x08000131` is runtime entry metadata, not the reset vector.
4. Reset code calls initialization at `0x08003CB2`, then transfers to `0x08000130`. Runtime code initializes SRAM and calls the main loop at `0x080029B4`. Initialization sets VTOR at `0xE000ED08` to `0x08000000`.

The 32-byte scatter-load table is at `0x08019730–0x0801974F`:

| ROM source | RAM destination | Output bytes | Routine |
|---|---|---:|---|
| 0x08019750 | 0x20000000 | 0x318 (792) | Decompressor at 0x0800016C |
| 0x0801988C | 0x20000318 | 0xFA50 | Zero initializer at 0x080001C8; source not read |

These are C-runtime initialized data and zeroed data, not a firmware-update bootloader or live device calibration values. The compressed input ends one alignment byte before the file ends.

I reconstructed the initialized RAM image and independently executed the original Thumb decompressor in Unicorn 2.1.4. All 792 initialized bytes matched. This resolves the pointer cells used by the calibration and EEPROM code without guessing their values.

No separate custom flash bootloader was identified in these startup paths. This does not constitute an exhaustive proof that no custom loader or integrity check exists anywhere. The inspected application has one literal reference to the internal flash controller, in startup configuration; raw searches found neither conventional flash-unlock key constant. That limited negative result is not proof that firmware can never program internal flash.

## EEPROM driver and RAM shadow

The driver at `0x08004A48` reads a byte by sending a control byte based on `0xA0`, a low address byte, then a repeated START and read control byte based on `0xA1`. High offset bits are incorporated into the control byte. `0x08004AA2` writes using the corresponding protocol. This is consistent with a 24Cxx-style EEPROM with block-address bits, not an MCU flash-memory load/store.

| Routine | Address | Evidence |
|---|---|---|
| Read EEPROM byte | 0x08004A48 | I2C device/address/read sequence |
| Write EEPROM byte | 0x08004AA2 | I2C device/address/data sequence |
| Read block | 0x08004B3C | Repeated byte reads into RAM |
| Write block | 0x08004B5C | Repeated byte writes; toggles an extra GPIO around transfer |
| Load persistent block | 0x08004BAA | Reads EEPROM offset 0, length 0x1DD into 0x2000D5E8 |
| Save persistent block | 0x08004B8C | Recomputes checksum, writes offset 0, length 0x1DD |
| Startup load/check/repair | 0x080057A2 | Calls loader, validates stored checksum, may initialize/repair and save |

Inferred bus GPIOs from bit-band aliases: **SDA PB0**, **SCL PC5**. Bulk writes also drive **PC4 low before writing and high afterwards**, consistent with write protection; its physical purpose requires PCB confirmation.

The used block is EEPROM offsets **0x000–0x1DC inclusive (477 bytes)**, mirrored at **0x2000D5E8–0x2000D7C4**. This used span does not establish the chip's complete capacity.

## Calibration fields within that block

Offsets below refer to the external EEPROM, NOT addresses in MCU program flash.

| EEPROM offsets | Bytes | Recovered purpose | Pointer cell in initialized SRAM |
|---|---:|---|---|
| 0x000 / 0x001 | 1 each | Initialization markers assigned 0x55 / 0xAA | 0x2000012C / 0x20000130 |
| 0x003–0x006 | 4 | Zero/reference field A; exact physical meaning still being traced | 0x20000138 |
| 0x007–0x00A | 4 | Scale/reference constant A, default 0x2640 | 0x2000013C |
| 0x00B–0x00E | 4 | Scale/reference constant B, default 0x2640 | 0x20000140 |
| 0x015–0x018 | 4 | Zero/reference field B; exact physical meaning still being traced | 0x2000015C |
| 0x019 | 1 | Absolute/relative mode | 0x20000160 |
| **0x04B–0x066** | **28** | **Seven reference-load calibration entries, 32 bits each** | **0x20000188** |
| **0x067–0x082** | **28** | **Seven averaged raw-ADC calibration entries, 32 bits each** | **0x200001A4** |
| **0x083–0x086** | **4** | **Calibration gain/correction** | **0x200001C0** |
| 0x08B / 0x08C / 0x08D | 1 each | Single/continuous logging / peak display / overload threshold selection; corrected earlier date inference | 0x200001C8 / 0x200001CC / 0x200001D0 |
| 0x0A9 / 0x0AA / 0x0AB | 1 each | Last-calibration year/month/day, confirmed from calibration procedure stores | 0x200001FC / 0x20000200 / 0x20000204 |
| 0x08E | 1 | Calibration status/count field | 0x200001D4 |
| 0x09F | 1 | Stored checksum used at startup | 0x200001E0 |

Calibration procedure entry is `0x0800020C`, reached from the service menu at `0x08002368`. It writes the reference and ADC arrays, gain, reference/zero state and date/status fields. Those changes become persistent through the common save path used by menu/power handling. The ADC interrupt handler consumes the same calibration-related state.

The early Ghidra export incorrectly merged some runtime fall-through and calibration code in the function beginning at 0x080001EC. Use the actual procedure entry 0x0800020C and instruction listing for this distinction; the source export is not fully recovered source.

Checksum helper `0x0800480C` seeds its accumulator from a 16-bit RAM value at `0x20000034`, ORing its low and high bytes, then adds `(data[i] XOR i)` modulo 256 for `i < length-1`. With argument 0x9F, the loop covers offsets 0x000–0x09D and the saved field is at 0x09F. Offset 0x09E is not included by that loop. Do not replace this with an assumed conventional sum or CRC. Preserve the entire block, including unused/unknown fields and the remainder beyond 0x09F.

## What this means for safe flashing

The manufacturer ROM bootloader and external EEPROM occupy different storage from application flash. A correctly bounded MCU application-flash write should not itself rewrite the external EEPROM. **However, newly booted firmware can overwrite EEPROM through the driver**, and startup has repair/default paths that save changes. Preserving the flash write range alone is therefore insufficient: preserve the EEPROM layout, checks and runtime behavior too.

For the CURRENT 104,588-byte file, a 2 KiB page model implies application pages 0–51, covering `0x08000000–0x08019FFF`. The final page extends beyond the HEX end. This is an arithmetic footprint, not a verified programmer erase log or a declaration that the entire page is dispensable. An expanded image changes that footprint.

A meaningful backup must include the external EEPROM block, ideally the whole EEPROM, in addition to MCU flash and a read-only record of option/protection state. The programmer's ordinary MCU-flash upload must NOT be assumed to include external EEPROM. A RAM-shadow capture is also not automatically a verified EEPROM backup: confirm consistency, timing and physical readback.

No live calibration values were recovered. `analysis/startup-initialized-sram.bin` is only the firmware's default SRAM initialization, and `analysis/storage-map.json` contains addresses, not a device backup. No device operations, reset, protection changes, calibration calls, erase or flashing were performed.

## Reproduce and evidence

Run `tools/analyze_storage.py`; use `--verify` with optional `unicorn==2.1.4` to execute the original decompressor and check the mapping. The script pins the firmware hash and outputs a machine-readable storage map.

Original disassembly and existing decompiled functions provide the software evidence. Documentary references:

- https://www.linegrip.com/downloads/linescale/step-by-step-instructions-v2_ls3_firmware_update_w_windows-10.pdf
- https://www.linegrip.com/linescale-3-knowledge-base/updating-firmware-dongle/
- https://www.linegrip.com/linescale-3-knowledge-base/usb-connection/
- https://gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf
- https://www.gd32mcu.com/data/documents/userManual/GD32F1_AN002_Programming_Flash_Memory_Manual_Rev3.0.pdf

## Follow-up: device-ID seed and ten-image protection audit

User confirms the programming adapter is supplied by the vendor. The device-ID-derived seed is reproducible and participates in an 8-bit EEPROM checksum; it does not authenticate firmware. UID derivation and checksum behaviour agree across the three inspected releases. All ten archived vendor images start at application flash base, contain no option-byte data, and change the first 4 KiB between adjacent releases. If the documented generic update succeeds without changing protection, V4.240 requires pages 0–51 / write-protection groups 0–25 to permit update; protection above that footprint remains unknown. This is conditional inference, not a live protection readout. See [detailed investigation](https://github.com/beniseman/open-linescale/blob/main/outputs/EEPROM-AND-PROTECTION.md) and [ten-image audit](https://github.com/beniseman/open-linescale/blob/main/outputs/update-range-audit.json).

## Deeper checksum verification across three releases

Original-instruction emulation confirms that with checksum mismatch, successful EEPROM marker write/read and marker byte 1 equal to 0xAA, startup preserves the loaded calibration bytes and saves a newly calculated checksum. This is not an effective device-ownership lock. The same MCU-derived code separately participates in a service/menu password mechanism. All three versions passed 363 isolated UID/checksum/startup checks in total, with hardware I/O and defaults/range-validation routines intercepted. See [detailed follow-up and limitations](https://github.com/beniseman/open-linescale/blob/main/outputs/EEPROM-AND-PROTECTION.md) and [execution results](https://github.com/beniseman/open-linescale/blob/main/outputs/eeprom-seed-verification.json). The V4.240 transfer length is 0x1DD = 477 bytes; older decimal prose said 479 incorrectly.

## Follow-up: EEPROM overwrite risk and cached Bluetooth address

The EEPROM stores the module-reported MAC as 12 ASCII hex characters at offsets 0x03F–0x04A in all three inspected versions. It is queried via AT+DEVID=?, cached in RAM and persisted on a subsequent settings save. This address is separate from the GD32 ID used for the checksum seed. Original-instruction simulations now also execute the defaults routine: blank EEPROM or an initial read returning FF followed by successful marker I/O can cause generic calibration fallback values to overwrite stored calibration. Six cases passed across three releases; these demonstrate conditional code behaviour, not hardware fault likelihood. See [detailed analysis](https://github.com/beniseman/open-linescale/blob/main/outputs/EEPROM-AND-PROTECTION.md) and [failure-test results](https://github.com/beniseman/open-linescale/blob/main/outputs/eeprom-failure-verification.json).

## Settings lifecycle follow-up

A setting usually becomes active in the RAM shadow on editor acceptance; physical persistence also happens when leaving or timing out of the top-level menu, not only on shutdown. Recovered menu_main at 0x08002738 contains four additional previously unexported save calls. Common save still rewrites all 477 bytes, including calibration. See [full lifecycle, fields and source reference inventory](https://github.com/beniseman/open-linescale/blob/main/outputs/SETTINGS-LIFECYCLE.md). Actual last-calibration date fields are 0x0A9–0x0AB in V3/V4; the former 0x08B–0x08D candidate interpretation is superseded.
