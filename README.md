# LineScale hardware

Hardware exploration of the LineScale 3i: components, processor connections, power control, and calibration/settings storage.

## Hardware block diagram

[![LineScale hardware, power latch and pin connections](assets/hardware.svg)](assets/hardware.svg)


## Component names and reference links

| Part | Pins | Datasheet |
| --- | --- | --- |
| <sub>MAIN PROCESSOR</sub><br>**GigaDevice GD32F103RET6** | LQFP64 · 64 pins<br>MCU connections listed below | [GD32F103xx — PDF](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf) |
| <sub>128 × 64 OLED</sub><br>**SSD1306/SSD1309-style interface** | 33 · PB12 · CS#<br>34 · PB13 · SCLK<br>35 · PB14 · D/C#<br>36 · PB15 · SDIN<br>37 · PC6 · RESET# | [SSD1306](https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf) · [SSD1309](https://seengreat.com/upload/file/2024/158/SSD1309Datasheet.pdf)<br>Interface references, exact controller unconfirmed. |
| <sub>LOAD-CELL ADC</sub><br>**Chipsea CS1237-SO** | 14 · PA0 · DRDY / DOUT / DIN<br>11 · PC3 · SCLK | [CS1237 — translation](https://crossic.com/wp-content/uploads/2022/09/DS_CS1237_V1.1_CN_1630303167689.1_CN.zh-CN.en_.pdf)<br>Machine translation of the manufacturer’s datasheet. |
| <sub>TEMPERATURE SENSOR</sub><br>**NST1001-compatible** | 49 · PA14 · pulse input<br>50 · PA15 · control / enable | [NST1001 — PDF](https://www.novosns.com/en/datasheet/NST1001-QTZB/NST1001.pdf)<br>Compatibility reference; exact part unconfirmed. |
| <sub>REAL-TIME CLOCK</sub><br>**PCF8563-compatible** | 2 · PC13 · SDA<br>3 · PC14 · SCL | [PCF8563 — PDF](https://www.nxp.com/docs/en/data-sheet/PCF8563.pdf)<br>Compatibility reference; exact part unconfirmed. |
| <sub>EEPROM (settings)</sub><br>**Likely 2 KiB · 24Cxx-style EEPROM** | 26 · PB0 · SDA<br>25 · PC5 · SCL<br>24 · PC4 · write-protect candidate | Exact part unknown. |
| <sub>BATTERY</sub><br>**Rechargeable battery** | 9 · PC1 · ADC_IN11 · battery voltage sense<br>59 · PB7 · V4 battery correction input<br>44 · PA11 · charging status | Exact pack unknown. |
| <sub>USB-UART BRIDGE</sub><br>**WCH CH340 family** | 42 · PA9 · USART0_TX → bridge RX<br>43 · PA10 · USART0_RX ← bridge TX | [CH340 — PDF](https://datasheet.lcsc.com/lcsc/2304140030_WCH-Jiangsu-Qin-Heng-CH340C_C84681.pdf)<br>USB VID:PID `1A86:7523`; exact variant unknown. |
| <sub>USB THUMB-DRIVE HOST</sub><br>**WCH CH376 family** | 16 · PA2 · USART1_TX → host RX<br>17 · PA3 · USART1_RX ← host TX<br>15 · PA1 · status / INT# candidate | [CH376 — PDF](https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2020/09/CH376S-USB-Module-U-Disk-Read-Write-Module-1.pdf)<br>Family reference; exact variant unconfirmed. |
| <sub>BLUETOOTH MODULE</sub><br>**HY-40R204PC · CC2640R2F** | 29 · PB10 · USART2_TX → module RX<br>30 · PB11 · USART2_RX ← module TX<br>38 · PC7 · control / reset candidate<br>40 · PC9 · control output<br>46 · PA13 · status / interrupt input | [HY-40R204PC — module specifications](https://fccid.io/2ADXE-HY-40R204PC/User-Manual/User-Manual-3632817.pdf)<br>[CC2640R2F — datasheet](https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf) |
| <sub>FLASH (log storage)</sub><br>**SPI NOR flash · 8 / 16 MiB supported** | 20 · PA4 · CS#<br>21 · PA5 · SPI0_SCK<br>22 · PA6 · SPI0_MISO ← flash SO<br>23 · PA7 · SPI0_MOSI → flash SI | Exact part unknown. |
| <sub>POWER LATCH</sub><br>**Latch circuit** | 51 · PC10 · MCU output<br>Latch low · power off<br>Latch high · power on | Exact circuit / parts unknown. |

## EEPROM (settings)

| Offset (hex, byte position from zero) | Meaning | Format |
| --- | --- | --- |
| 000–001 | Initialization markers | `uint8_t[2]` · Initialization markers `55 AA` (hexadecimal). |
| 002 | Power-save/lock timeout index | `uint8_t` · Index; not a duration directly. |
| 003–006 | Relative-zero reference, binary32 | `IEEE-754 binary32` · 32-bit float, little-endian. |
| 007–00A | Calibration acceleration setting | `int32_t` · Little-endian, two’s complement. Display scaling needs verification. |
| 00B–00E | User acceleration setting | `int32_t` · Little-endian, two’s complement. Display scaling needs verification. |
| 00F | Date format index | `uint8_t` · Index / setting; menu option mapping needs decoding. |
| 010 | Power-save level | `uint8_t` · Index / setting; menu option mapping needs decoding. |
| 011 | Auto-zero setting | `uint8_t` · Index / setting; menu option mapping needs decoding. |
| 012 | Auto-off setting | `uint8_t` · Index / setting; menu option mapping needs decoding. |
| 013 | Unit index | `uint8_t` · Index / setting; menu option mapping needs decoding. |
| 014 | Sampling-rate index | `uint8_t` · Index / setting; menu option mapping needs decoding. |
| 015–018 | Absolute-zero baseline, binary32 | `IEEE-754 binary32` · 32-bit float, little-endian. |
| 019 | Absolute/relative selector | `uint8_t` · Selector; option mapping needs decoding. |
| 01A | Log count | `uint8_t` · Count; metadata, not a read of actual logs. |
| 01B | Overwrite index | `uint8_t` · Index. |
| 01C | Logging setting | `uint8_t` · Setting; option mapping needs decoding. |
| 01D | Overwrite setting | `uint8_t` · Setting; option mapping needs decoding. |
| 01E | UART index | `uint8_t` · Baud-rate index, not the baud rate itself. |
| 03F–04A | Cached Bluetooth address | `char[12]` · Text field. |
| 04B–066 | Seven reference-load calibration entries (kgf), signed 32-bit | `int32_t[7]` · Whole kgf, little-endian, two’s complement. The vendor calibration prompt displays kgf with no decimal places and saves the entered values directly. |
| 067–082 | Seven corresponding raw ADC calibration entries, signed 32-bit | `int32_t[7]` · Little-endian, two’s complement; paired with the reference loads. |
| 083–086 | Calibration gain, IEEE-754 binary32 | `IEEE-754 binary32` · 32-bit float, little-endian. |
| 08B | Single/continuous selection | `uint8_t` · Setting; numeric meaning remains uncertain. |
| 08C | Peak setting | `uint8_t` · Setting; numeric meaning remains uncertain. |
| 08D | Overload selection | `uint8_t` · Setting; numeric meaning remains uncertain. |
| 08E | Calibration status | `uint8_t` · Setting; numeric meaning remains uncertain. |
| 09F | Vendor checksum | `uint8_t` · Initialize an 8-bit accumulator with the bitwise OR of the low and high bytes of the 16-bit device-code-derived seed. For each offset `i` from `0x000` through `0x09D`, add `(byte[i] XOR i)` modulo 256. Store the result at `0x09F`. `0x09E` and all bytes after `0x09F` are excluded. This weak checksum cannot prove calibration accuracy. |
| 0A0–0A3 | Maximum-load raw value | `int32_t` · Little-endian, two’s complement. Display scaling needs code mapping. |
| 0A4 | Maximum-load decimal index | `uint8_t` · Index; display mapping needs verification. |
| 0A5 | Maximum-load unit code | `uint8_t` · Unit code; unit mapping needs verification. |
| 0A6 | Maximum-load date byte 1 | `uint8_t` · calendar / year interpretation needs code mapping. |
| 0A7 | Maximum-load date byte 2 | `uint8_t` · calendar / year interpretation needs code mapping. |
| 0A8 | Maximum-load date byte 3 | `uint8_t` · calendar / year interpretation needs code mapping. |
| 0A9 | Last-calibration date byte 1 | `uint8_t` · Date byte; calendar / sentinel interpretation unconfirmed. |
| 0AA | Last-calibration date byte 2 | `uint8_t` · Date byte; calendar / sentinel interpretation unconfirmed. |
| 0AB | Last-calibration date byte 3 | `uint8_t` · Date byte; calendar / sentinel interpretation unconfirmed. |
| 0AC | Display rotation | `uint8_t` · Setting; rotation mapping unconfirmed. |
| 0AD | Advertising option | `uint8_t` · Option; numeric meaning unconfirmed. |
| 0AE | Bluetooth disable flag | `uint8_t` · Flag; zero means Bluetooth enabled. |
| 0B9–0E8 | Load-shift time table, 12 × 32-bit | `12 × 32-bit integer` · Little-endian; four sampling-rate rows × three unit columns. Time unit not established here. |
| 0E9–118 | Load-shift threshold table, 12 × 32-bit | `12 × 32-bit integer` · Little-endian thresholds; four sampling-rate rows × three unit columns. |
| 119–148 | Capture-start threshold table, 12 × 32-bit | `12 × 32-bit integer` · Little-endian thresholds; four sampling-rate rows × three unit columns. |
| 149–178 | Capture-end threshold table, 12 × 32-bit | `12 × 32-bit integer` · Little-endian thresholds; four sampling-rate rows × three unit columns. |
| 179–190 | Minimum log duration, 12 × 16-bit | `12 × 16-bit integer` · Little-endian durations in seconds; four sampling-rate rows × three unit columns. |
| 191–1A8 | Pre-trigger duration, 12 × 16-bit | `12 × 16-bit integer` · Little-endian durations in seconds; four sampling-rate rows × three unit columns. |
| 1A9–1C0 | Maximum log duration, 12 × 16-bit | `12 × 16-bit integer` · Little-endian durations in seconds; four sampling-rate rows × three unit columns. |
| Other offsets | Undecoded fields | Preserve unknown bytes. Settings contain log metadata, not the separate stored log data. |

## FLASH (log storage)

The vendor V4.240 firmware divides external SPI flash into **100 fixed log slots of 72 KiB each**. Each slot spans **18 × 4 KiB erase sectors**. Together they occupy **7,372,800 bytes (7.03125 MiB)**, from `0x000000` through `0x707FFF`. Slot `n` starts at `n × 0x12000`, using zero-based slot numbers 0–99. A short recording still occupies one whole slot; a larger supported flash chip does not increase the slot count.

![100 fixed vendor log slots](assets/flash-slots.svg)

### Inside one slot

**Each slot reserves 4 KiB for the header; the V4.240 header itself is 56 bytes.** Pre-trigger and active samples start in separate fixed regions; they do not follow immediately after those 56 bytes.

![One slot divided into header, pre-trigger and active recording regions](assets/flash-slot-detail.svg)

| Slot-relative offset | Allocation | Stored content |
| --- | --- | --- |
| `0x00000–0x00FFF` | 4 KiB · sector 0 | Header at `0x00000–0x00037` (56 bytes / 28 words). Remaining 4,040 bytes are outside the header and are not sample storage. |
| `0x01000–0x04FFF` | 16 KiB · sectors 1–4 | Pre-trigger readings, starting at `0x01000`; physical room for 8,192 two-byte samples. |
| `0x05000–0x11FFF` | 52 KiB · sectors 5–17 | Active-recording readings, starting at `0x05000`; physical room for 26,624 two-byte samples. |

The header provides recording context: units, decimal scaling, configured sampling rate, recording settings, pre-trigger and active sample counts, and a header checksum. Counts determine how many samples to read from each region; unused space is not part of the recording. The regions' physical capacities exceed the inspected vendor RAM buffers: **3,840 pre-trigger readings and approximately 19,200 active readings**. Those buffer limits are separate from the flash allocation.

### How readings are stored

Each vendor sample is a **signed 16-bit little-endian integer**, already processed by the measurement pipeline. It is not a raw 24-bit ADC conversion or text. Interpret the signed integer using the header's decimal places and unit: for example, integer `1234` with two decimal places and unit kN means **12.34 kN**. Samples occupy two bytes each, with no observed sample-to-sample compression or individual timestamps; nominal sample spacing comes from the stored sampling rate.

Before a trigger, the vendor retains recent samples in a circular RAM buffer. It collects active samples in a separate RAM buffer, then saves the completed recording as header, pre-trigger data and active data. The recovered saver writes these three regions in that order. Flash programming uses 256-byte pages and sector-preserving write helpers for 4 KiB erases. An unfinished recording remains dependent on RAM and can be lost on power-off.

The vendor fills up to 100 slots. With overwrite disabled it stops allocating new slots when full; with overwrite enabled its replacement index cycles through the slots. EEPROM holds the log-count and overwrite-index metadata; the recordings themselves live in SPI flash. UART and thumb-drive exports read the stored integers and format them as decimal text using the saved unit/scaling metadata.

Sources: [vendor region writer](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800fe96_log_slot_write_words_by_region.c), [region reader](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800fee8_log_slot_read_words_by_region.c), [completed-recording saver](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/decompiled/0800ff54_log_save_completed_recording.c), and [logging/storage analysis](https://github.com/beniseman/open-linescale/blob/main/outputs/LOGGING-AND-TRANSFER.md). This section describes the recovered vendor format, not later custom-firmware extensions.
