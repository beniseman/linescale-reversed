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

| Offset (hex, byte position from zero) | Meaning | Captured value | How to read |
| --- | --- | --- | --- |
| 000–001 | Initialization markers | 55 AA, as expected by the vendor initialization path | Two literal marker bytes, hexadecimal. |
| 002 | Power-save/lock timeout index | 0 | Single-byte index; not a duration directly. |
| 003–006 | Relative-zero reference, binary32 | -0.0292205810546875; unit/scaling requires further tracing | IEEE-754 binary32, little-endian. |
| 007–00A / 00B–00E | Calibration / user acceleration settings, signed 32-bit | 9792 / 9807; exact display scaling needs verification | Two signed 32-bit little-endian integers; two’s complement. |
| 00F–014 | Date format, power-save level, auto-zero, auto-off, unit, rate indexes | 1, 0, 2, 0, 2, 3 respectively; menu option labels need decoding | Six single-byte indexes / flags, in the listed order. |
| 015–018 | Absolute-zero baseline, binary32 | -123.89522552490234; unit/scaling requires further tracing | IEEE-754 binary32, little-endian. |
| 019–01E | Absolute/relative selector, log count, overwrite index, logging, overwrite, UART index | 1, 4, 0, 0, 0, 3 respectively. Count is metadata, not a read of actual logs. | Six single-byte fields, in the listed order; indexes / flags are not necessarily displayed values. |
| 03F–04A | Cached Bluetooth address | 12-byte text field exists; omitted here to avoid exposing an identifier. It need not equal the current module address. | 12-byte text field. |
| 04B–066 | Seven reference-load calibration entries, signed 32-bit | 0, 500, 1000, 1500, 2000, 2500, 3000; exact unit/scale not yet confirmed | Seven signed 32-bit little-endian integers; two’s complement. Example: `F4 01 00 00` at `0x04F–0x052` = 500. |
| 067–082 | Seven corresponding raw ADC calibration entries, signed 32-bit | 38856, 141713, 244571, 347696, 451027, 554625, 658260 | Seven signed 32-bit little-endian integers; two’s complement, paired with the reference loads. |
| 083–086 | Calibration gain, IEEE-754 binary32 | 1.0 | IEEE-754 binary32, little-endian: `00 00 80 3F` = 1.0. |
| 08B–08E | Single/continuous, peak, overload selection, calibration status | 1, 0, 0, 0; numeric status meaning remains uncertain | Four single-byte settings, in the listed order. |
| 09F | Vendor checksum | `0x01`. Matching it requires seed contribution `0xCB`; the actual MCU-derived seed was not captured, so **checksum unverified**. | Initialize an 8-bit accumulator with the bitwise OR of the low and high bytes of the 16-bit device-code-derived seed. For each offset `i` from `0x000` through `0x09D`, add `(byte[i] XOR i)` modulo 256. Store the result at `0x09F`. `0x09E` and all bytes after `0x09F` are excluded. This weak checksum cannot prove calibration accuracy. |
| 0A0–0A8 | Maximum-load record and metadata | Raw signed value 553; decimal index 2, unit code 2, date bytes 25/3/13. Exact display and year interpretation require code mapping. | Signed 32-bit little-endian load, followed by single-byte decimal index, unit code and three date bytes. |
| 0A9–0AB | Last-calibration date bytes | 0/0/0; not a valid calendar date. Unknown whether device lacks a stored date or uses a sentinel. | Three individual date bytes; calendar mapping / sentinel interpretation unconfirmed. |
| 0AC–0AE | Display rotation, advertising option, Bluetooth disable flag | 0, 0, 0; zero disable flag means Bluetooth enabled. | Three single-byte settings, in the listed order. |
| 0B9–0E8 | Load-shift time table, 12 × 32-bit | All zero | 12 × 32-bit little-endian integers; four sampling-rate rows × three unit columns. Time unit not established here. |
| 0E9–118 | Load-shift threshold table, 12 × 32-bit | All zero | 12 × 32-bit little-endian integer thresholds; four sampling-rate rows × three unit columns. |
| 119–148 | Capture-start threshold table, 12 × 32-bit | All one | 12 × 32-bit little-endian integer thresholds; four sampling-rate rows × three unit columns. |
| 149–178 | Capture-end threshold table, 12 × 32-bit | All zero | 12 × 32-bit little-endian integer thresholds; four sampling-rate rows × three unit columns. |
| 179–190 | Minimum log duration, 12 × 16-bit | All one second | 12 × 16-bit little-endian durations in seconds; four sampling-rate rows × three unit columns. |
| 191–1A8 | Pre-trigger duration, 12 × 16-bit | All zero seconds | 12 × 16-bit little-endian durations in seconds; four sampling-rate rows × three unit columns. |
| 1A9–1C0 | Maximum log duration, 12 × 16-bit | All one second; investigate configuration/version before assigning operational meaning. | 12 × 16-bit little-endian durations in seconds; four sampling-rate rows × three unit columns. |
| Other offsets | Undecoded fields | Retained in the exact capture, including `0x1C1–0x1DC`. | Preserve unknown bytes. Settings contain log metadata, not the separate stored log data. |
