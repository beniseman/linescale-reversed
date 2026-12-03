# LineScale Reversed

Reverse engineering the LineScale 3i: its hardware, user settings, calibration data, and recording storage.

[Hardware diagram](#hardware-block-diagram) · [Block diagram](#simplified-block-diagram) · [Components and pins](#component-names-and-reference-links) · [EEPROM settings](#eeprom-settings) · [Flash storage](#flash-log-storage)

## Hardware block diagram

[![LineScale hardware, power latch and pin connections](assets/hardware.svg)](assets/hardware.svg)


## Simplified block diagram

[![Simplified hardware blocks and signal directions](assets/hardware-blocks.svg)](assets/hardware-blocks.svg)

## Component names and reference links

<table>
<thead><tr><th valign="top">Part</th><th valign="top">Function</th><th valign="top">MCU pin</th></tr></thead>
<tbody>
<tr><td valign="top"><sub>MAIN PROCESSOR</sub><br><strong>GigaDevice GD32F103RET6</strong><br><br><a href="https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf">GD32F103xx — PDF</a></td><td valign="top" colspan="2">LQFP64 · 64 pins<br>MCU connections listed below</td></tr>
<tr><td valign="top" rowspan="5"><sub>128 × 64 OLED</sub><br><strong>SSD1306/SSD1309-style interface</strong><br><br><a href="https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf">SSD1306</a> · <a href="https://seengreat.com/upload/file/2024/158/SSD1309Datasheet.pdf">SSD1309</a><br>Interface references, exact controller unconfirmed.</td><td valign="top">CS#</td><td valign="top"><strong>PB12</strong></td></tr>
<tr><td valign="top">SCLK</td><td valign="top"><strong>PB13</strong></td></tr>
<tr><td valign="top">D/C#</td><td valign="top"><strong>PB14</strong></td></tr>
<tr><td valign="top">SDIN</td><td valign="top"><strong>PB15</strong></td></tr>
<tr><td valign="top">RESET#</td><td valign="top"><strong>PC6</strong></td></tr>
<tr><td valign="top" rowspan="2"><sub>LOAD-CELL ADC</sub><br><strong>Chipsea CS1237-SO</strong><br><br><a href="https://crossic.com/wp-content/uploads/2022/09/DS_CS1237_V1.1_CN_1630303167689.1_CN.zh-CN.en_.pdf">CS1237 — translation</a><br>Machine-translated datasheet.</td><td valign="top">DRDY / DOUT / DIN</td><td valign="top"><strong>PA0</strong></td></tr>
<tr><td valign="top">SCLK</td><td valign="top"><strong>PC3</strong></td></tr>
<tr><td valign="top" rowspan="2"><sub>TEMPERATURE SENSOR</sub><br><strong>NST1001-compatible</strong><br><br><a href="https://www.novosns.com/en/datasheet/NST1001-QTZB/NST1001.pdf">NST1001 — PDF</a><br>Compatibility reference; exact part unconfirmed.</td><td valign="top">pulse input</td><td valign="top"><strong>PA14</strong></td></tr>
<tr><td valign="top">control / enable</td><td valign="top"><strong>PA15</strong></td></tr>
<tr><td valign="top" rowspan="2"><sub>REAL-TIME CLOCK</sub><br><strong>PCF8563-compatible</strong><br><br><a href="https://www.nxp.com/docs/en/data-sheet/PCF8563.pdf">PCF8563 — PDF</a><br>Compatibility reference; exact part unconfirmed.</td><td valign="top">SDA</td><td valign="top"><strong>PC13</strong></td></tr>
<tr><td valign="top">SCL</td><td valign="top"><strong>PC14</strong></td></tr>
<tr><td valign="top" rowspan="3"><sub>EEPROM (settings)</sub><br><strong>Likely 2 KiB · 24Cxx-style EEPROM</strong><br><br>Exact part unknown.</td><td valign="top">SDA</td><td valign="top"><strong>PB0</strong></td></tr>
<tr><td valign="top">SCL</td><td valign="top"><strong>PC5</strong></td></tr>
<tr><td valign="top">write-protect candidate</td><td valign="top"><strong>PC4</strong></td></tr>
<tr><td valign="top" rowspan="3"><sub>BATTERY</sub><br><strong>Rechargeable battery</strong><br><br>Exact pack unknown.</td><td valign="top">Battery voltage · ADC_IN11</td><td valign="top"><strong>PC1</strong></td></tr>
<tr><td valign="top">Battery correction input</td><td valign="top"><strong>PB7</strong></td></tr>
<tr><td valign="top">Charging status</td><td valign="top"><strong>PA11</strong></td></tr>
<tr><td valign="top" rowspan="3"><sub>USB-UART BRIDGE</sub><br><strong>WCH CH340 family</strong><br><br><a href="https://datasheet.lcsc.com/lcsc/2304140030_WCH-Jiangsu-Qin-Heng-CH340C_C84681.pdf">CH340 — PDF</a><br>USB VID:PID <code>1A86:7523</code>; exact variant unknown.</td><td valign="top">USART0_TX → bridge RX</td><td valign="top"><strong>PA9</strong></td></tr>
<tr><td valign="top">USART0_RX ← bridge TX</td><td valign="top"><strong>PA10</strong></td></tr>
<tr><td valign="top">USB power sense · ADC_IN10</td><td valign="top"><strong>PC0</strong></td></tr>
<tr><td valign="top" rowspan="3"><sub>USB THUMB-DRIVE HOST</sub><br><strong>WCH CH376 family</strong><br><br><a href="https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2020/09/CH376S-USB-Module-U-Disk-Read-Write-Module-1.pdf">CH376 — PDF</a><br>Family reference; exact variant unconfirmed.</td><td valign="top">USART1_TX → host RX</td><td valign="top"><strong>PA2</strong></td></tr>
<tr><td valign="top">USART1_RX ← host TX</td><td valign="top"><strong>PA3</strong></td></tr>
<tr><td valign="top">INT#</td><td valign="top"><strong>PA1</strong></td></tr>
<tr><td valign="top" rowspan="5"><sub>BLUETOOTH MODULE</sub><br><strong>HY-40R204PC · CC2640R2F</strong><br><br><a href="https://fccid.io/2ADXE-HY-40R204PC/User-Manual/User-Manual-3632817.pdf">HY-40R204PC — module specifications</a><br><a href="https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf">CC2640R2F — datasheet</a></td><td valign="top">USART2_TX → module RX</td><td valign="top"><strong>PB10</strong></td></tr>
<tr><td valign="top">USART2_RX ← module TX</td><td valign="top"><strong>PB11</strong></td></tr>
<tr><td valign="top">control / reset candidate</td><td valign="top"><strong>PC7</strong></td></tr>
<tr><td valign="top">control output</td><td valign="top"><strong>PC9</strong></td></tr>
<tr><td valign="top">status / interrupt input</td><td valign="top"><strong>PA13</strong></td></tr>
<tr><td valign="top" rowspan="4"><sub>FLASH (log storage)</sub><br><strong>SPI NOR flash · 8 / 16 MiB supported</strong><br><br>Exact part unknown.</td><td valign="top">CS#</td><td valign="top"><strong>PA4</strong></td></tr>
<tr><td valign="top">SPI0_SCK</td><td valign="top"><strong>PA5</strong></td></tr>
<tr><td valign="top">SPI0_MISO ← flash SO</td><td valign="top"><strong>PA6</strong></td></tr>
<tr><td valign="top">SPI0_MOSI → flash SI</td><td valign="top"><strong>PA7</strong></td></tr>
<tr><td valign="top" rowspan="1"><sub>POWER LATCH</sub><br><strong>Latch circuit</strong><br>Active high<br><br>Exact circuit / parts unknown.</td><td valign="top">Latch control</td><td valign="top"><strong>PC10</strong></td></tr>
</tbody>
</table>

## EEPROM (settings)

The EEPROM stores user settings and calibration data.

All multi-byte values are stored little-endian.

| Offset (hex, byte position from zero) | Meaning | Format |
| --- | --- | --- |
| 000–001 | Initialization markers | `uint8_t[2]` · Initialization markers `55 AA` (hexadecimal). |
| 002 | Power-save/lock timeout index | `uint8_t` · Index; not a duration directly. |
| 003–006 | Relative-zero reference, binary32 | `IEEE-754 binary32` · 32-bit float. |
| 007–00A | Calibration acceleration setting | `int32_t` · Two’s complement. |
| 00B–00E | User acceleration setting | `int32_t` · Two’s complement. |
| 00F | Date format index | `uint8_t` · Index / setting. |
| 010 | Power-save level | `uint8_t` · Index / setting. |
| 011 | Auto-zero setting | `uint8_t` · Index / setting. |
| 012 | Auto-off setting | `uint8_t` · Index / setting. |
| 013 | Unit index | `uint8_t` · Index / setting. |
| 014 | Sampling-rate index | `uint8_t` · Index / setting. |
| 015–018 | Absolute-zero baseline, binary32 | `IEEE-754 binary32` · 32-bit float. |
| 019 | Absolute/relative selector | `uint8_t` · Selector. |
| 01A | Log count | `uint8_t` · Count; metadata, not a read of actual logs. |
| 01B | Overwrite index | `uint8_t` · Index. |
| 01C | Logging setting | `uint8_t` · Setting. |
| 01D | Overwrite setting | `uint8_t` · Setting. |
| 01E | UART index | `uint8_t` · Baud-rate index, not the baud rate itself. |
| 03F–04A | Cached Bluetooth address | `char[12]` · Text field. |
| 04B–066 | Seven reference-load calibration entries (kgf), signed 32-bit | `int32_t[7]` · Whole kgf, two’s complement. |
| 067–082 | Seven corresponding raw ADC calibration entries, signed 32-bit | `int32_t[7]` · Two’s complement; paired with the reference loads. |
| 083–086 | Calibration gain, IEEE-754 binary32 | `IEEE-754 binary32` · 32-bit float. |
| 08B | Single/continuous selection | `uint8_t` · Setting. |
| 08C | Peak setting | `uint8_t` · Setting. |
| 08D | Overload selection | `uint8_t` · Setting. |
| 08E | Calibration status | `uint8_t` · Setting. |
| 09F | Checksum | `uint8_t` · Initialize an 8-bit accumulator with the bitwise OR of the low and high bytes of the 16-bit device-code-derived seed. For each offset `i` from `0x000` through `0x09D`, add `(byte[i] XOR i)` modulo 256. Store the result at `0x09F`. `0x09E` and all bytes after `0x09F` are excluded. This weak checksum cannot prove calibration accuracy. |
| 0A0–0A3 | Maximum-load raw value | `int32_t` · Two’s complement. |
| 0A4 | Maximum-load decimal index | `uint8_t` · Index. |
| 0A5 | Maximum-load unit code | `uint8_t` · Unit code. |
| 0A6 | Maximum-load date byte 1 | `uint8_t` · Date byte. |
| 0A7 | Maximum-load date byte 2 | `uint8_t` · Date byte. |
| 0A8 | Maximum-load date byte 3 | `uint8_t` · Date byte. |
| 0A9 | Last-calibration date byte 1 | `uint8_t` · Date byte. |
| 0AA | Last-calibration date byte 2 | `uint8_t` · Date byte. |
| 0AB | Last-calibration date byte 3 | `uint8_t` · Date byte. |
| 0AC | Display rotation | `uint8_t` · Setting. |
| 0AD | Advertising option | `uint8_t` · Option. |
| 0AE | Bluetooth disable flag | `uint8_t` · Flag; zero means Bluetooth enabled. |
| 0B9–0E8 | Load-shift time table, 12 × 32-bit | `12 × 32-bit integer` · Four sampling-rate rows × three unit columns. |
| 0E9–118 | Load-shift threshold table, 12 × 32-bit | `12 × 32-bit integer` · Thresholds; four sampling-rate rows × three unit columns. |
| 119–148 | Capture-start threshold table, 12 × 32-bit | `12 × 32-bit integer` · Thresholds; four sampling-rate rows × three unit columns. |
| 149–178 | Capture-end threshold table, 12 × 32-bit | `12 × 32-bit integer` · Thresholds; four sampling-rate rows × three unit columns. |
| 179–190 | Minimum log duration, 12 × 16-bit | `12 × 16-bit integer` · Durations in seconds; four sampling-rate rows × three unit columns. |
| 191–1A8 | Pre-trigger duration, 12 × 16-bit | `12 × 16-bit integer` · Durations in seconds; four sampling-rate rows × three unit columns. |
| 1A9–1C0 | Maximum log duration, 12 × 16-bit | `12 × 16-bit integer` · Durations in seconds; four sampling-rate rows × three unit columns. |
| Other offsets | Undecoded fields | Preserve unknown bytes. Settings contain log metadata, not the separate stored log data. |

## FLASH (log storage)

External SPI flash is divided into **100 fixed log slots of 72 KiB each**. Each slot spans **18 × 4 KiB erase sectors**. Together they occupy **7,372,800 bytes (7.03125 MiB)**, from `0x000000` through `0x707FFF`. Slot `n` starts at `n × 0x12000`, using zero-based slot numbers 0–99. A short recording still occupies one whole slot.

![100 fixed log slots](assets/flash-slots.svg)

### Inside one slot

**Each slot reserves 4 KiB for the header; the header itself is 56 bytes.** Pre-trigger and active samples start in separate fixed regions; they do not follow immediately after those 56 bytes.

![One slot divided into header, pre-trigger and active recording regions](assets/flash-slot-detail.svg)

| Slot-relative offset | Allocation | Stored content |
| --- | --- | --- |
| `0x00000–0x00FFF` | 4 KiB · sector 0 | Header at `0x00000–0x00037` (56 bytes / 28 words). Remaining 4,040 bytes are outside the header and are not sample storage. |
| `0x01000–0x04FFF` | 16 KiB · sectors 1–4 | Pre-trigger readings, starting at `0x01000`; physical room for 8,192 two-byte samples. |
| `0x05000–0x11FFF` | 52 KiB · sectors 5–17 | Active-recording readings, starting at `0x05000`; physical room for 26,624 two-byte samples. |

The header provides recording context: units, decimal scaling, configured sampling rate, recording settings, pre-trigger and active sample counts, and a header checksum. Counts determine how many samples to read from each region; unused space is not part of the recording. The physical regions can hold **8,192 pre-trigger readings and 26,624 active readings**. Recording uses up to **3,840 pre-trigger readings and 19,200 active readings**, leaving part of each region unused. The active-reading counter stops at `0x4B00` (19,200), and the save routine writes that same count as two-byte samples ([instruction trace](docs/FLASH-LIMITS.md)).

At 3,840 pre-trigger and 19,200 active readings, the pre-trigger allocation has room for **4,352 more readings**, and the active allocation has room for **7,424 more readings**: **11,776 additional two-byte readings** combined. This is physical space, not additional recording capacity enabled by the current format and recording limits. Shorter recordings leave more unused space.

The header allocation leaves **4,040 bytes unused**. That equals 2,020 two-byte readings in size, but it is reserved for the header and is excluded from the additional sample capacity above.

### How readings are stored

Each sample is a **signed 16-bit little-endian integer**, already processed by the measurement pipeline. It is not a raw 24-bit ADC conversion or text. Interpret the signed integer using the header's decimal places and unit: for example, integer `1234` with two decimal places and unit kN means **12.34 kN**. Samples occupy two bytes each, with no observed sample-to-sample compression or individual timestamps. Nominal sample spacing is assumed to be `1 / configured ADC sample rate`, and the actual sample rate is assumed to match that ADC setting.


Sources: [region writer](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800fe96_log_slot_write_words_by_region.c), [region reader](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800fee8_log_slot_read_words_by_region.c), [completed-recording saver](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800ff54_log_save_completed_recording.c), and [logging/storage analysis](https://github.com/beniseman/open-linescale/blob/main/outputs/LOGGING-AND-TRANSFER.md).
