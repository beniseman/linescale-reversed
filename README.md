# LineScale Reversed

Reverse engineering the LineScale 3i: its hardware, user settings, calibration data, and recording storage.

[Hardware diagram](#hardware-block-diagram) · [Block diagram](#simplified-block-diagram) · [Components and pins](#component-names-and-reference-links) · [EEPROM settings](#eeprom-settings) · [Flash storage](#flash-log-storage)

## Hardware block diagram

[![LineScale hardware, power latch and pin connections](assets/hardware.svg)](assets/hardware.svg)


## Simplified block diagram

[![Simplified hardware blocks and signal directions](assets/hardware-blocks.svg)](assets/hardware-blocks.svg)

## Component names and reference links

| Part | Pins | Datasheet |
| --- | --- | --- |
| <sub>MAIN PROCESSOR</sub><br>**GigaDevice GD32F103RET6** | LQFP64 · 64 pins<br>MCU connections listed below | [GD32F103xx — PDF](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf) |
| <sub>128 × 64 OLED</sub><br>**SSD1306/SSD1309-style interface** | <img src="assets/pin-tables/oled.svg" width="390" alt="PB12 · CS#; PB13 · SCLK; PB14 · D/C#; PB15 · SDIN; PC6 · RESET#"> | [SSD1306](https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf) · [SSD1309](https://seengreat.com/upload/file/2024/158/SSD1309Datasheet.pdf)<br>Interface references, exact controller unconfirmed. |
| <sub>LOAD-CELL ADC</sub><br>**Chipsea CS1237-SO** | <img src="assets/pin-tables/adc.svg" width="390" alt="PA0 · DRDY / DOUT / DIN; PC3 · SCLK"> | [CS1237 — translation](https://crossic.com/wp-content/uploads/2022/09/DS_CS1237_V1.1_CN_1630303167689.1_CN.zh-CN.en_.pdf)<br>Machine-translated datasheet. |
| <sub>TEMPERATURE SENSOR</sub><br>**NST1001-compatible** | <img src="assets/pin-tables/temp.svg" width="390" alt="PA14 · pulse input; PA15 · control / enable"> | [NST1001 — PDF](https://www.novosns.com/en/datasheet/NST1001-QTZB/NST1001.pdf)<br>Compatibility reference; exact part unconfirmed. |
| <sub>REAL-TIME CLOCK</sub><br>**PCF8563-compatible** | <img src="assets/pin-tables/rtc.svg" width="390" alt="PC13 · SDA; PC14 · SCL"> | [PCF8563 — PDF](https://www.nxp.com/docs/en/data-sheet/PCF8563.pdf)<br>Compatibility reference; exact part unconfirmed. |
| <sub>EEPROM (settings)</sub><br>**Likely 2 KiB · 24Cxx-style EEPROM** | <img src="assets/pin-tables/eeprom.svg" width="390" alt="PB0 · SDA; PC5 · SCL; PC4 · write-protect candidate"> | Exact part unknown. |
| <sub>BATTERY</sub><br>**Rechargeable battery** | <img src="assets/pin-tables/battery.svg" width="390" alt="PC1 · ADC_IN11 · battery voltage sense; PB7 · V4 battery correction input; PA11 · charging status"> | Exact pack unknown. |
| <sub>USB-UART BRIDGE</sub><br>**WCH CH340 family** | <img src="assets/pin-tables/bridge.svg" width="390" alt="PA9 · USART0_TX → bridge RX; PA10 · USART0_RX ← bridge TX; PC0 · USB power sense · ADC_IN10"> | [CH340 — PDF](https://datasheet.lcsc.com/lcsc/2304140030_WCH-Jiangsu-Qin-Heng-CH340C_C84681.pdf)<br>USB VID:PID `1A86:7523`; exact variant unknown. |
| <sub>USB THUMB-DRIVE HOST</sub><br>**WCH CH376 family** | <img src="assets/pin-tables/host.svg" width="390" alt="PA2 · USART1_TX → host RX; PA3 · USART1_RX ← host TX; PA1 · INT#"> | [CH376 — PDF](https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2020/09/CH376S-USB-Module-U-Disk-Read-Write-Module-1.pdf)<br>Family reference; exact variant unconfirmed. |
| <sub>BLUETOOTH MODULE</sub><br>**HY-40R204PC · CC2640R2F** | <img src="assets/pin-tables/bt.svg" width="390" alt="PB10 · USART2_TX → module RX; PB11 · USART2_RX ← module TX; PC7 · control / reset candidate; PC9 · control output; PA13 · status / interrupt input"> | [HY-40R204PC — module specifications](https://fccid.io/2ADXE-HY-40R204PC/User-Manual/User-Manual-3632817.pdf)<br>[CC2640R2F — datasheet](https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf) |
| <sub>FLASH (log storage)</sub><br>**SPI NOR flash · 8 / 16 MiB supported** | <img src="assets/pin-tables/flash.svg" width="390" alt="PA4 · CS#; PA5 · SPI0_SCK; PA6 · SPI0_MISO ← flash SO; PA7 · SPI0_MOSI → flash SI"> | Exact part unknown. |
| <sub>POWER LATCH</sub><br>**Latch circuit**<br>Active high | <img src="assets/pin-tables/latch.svg" width="390" alt="Latch control: PC10"> | Exact circuit / parts unknown. |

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
