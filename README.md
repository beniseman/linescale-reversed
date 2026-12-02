# LineScale hardware

Hardware exploration of the LineScale 3i: components, processor connections, power control, and calibration/settings storage.

## Hardware block diagram

[![LineScale hardware, power latch and pin connections](assets/hardware.svg)](assets/hardware.svg)


## Component names and reference links

| Part | Pins | Datasheet |
| --- | --- | --- |
| <sub>MAIN PROCESSOR</sub><br>**GigaDevice GD32F103RET6** | LQFP64 · 64 pins<br>MCU connections listed below | [GD32F103xx — English PDF](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf) |
| <sub>128 × 64 OLED</sub><br>**SSD1306/SSD1309-style interface** | 33 · PB12 · CS#<br>34 · PB13 · SCLK<br>35 · PB14 · D/C#<br>36 · PB15 · SDIN<br>37 · PC6 · RESET# | [SSD1306](https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf) · [SSD1309](https://seengreat.com/upload/file/2024/158/SSD1309Datasheet.pdf)<br>English PDFs; interface references, exact controller unconfirmed. |
| <sub>LOAD-CELL ADC</sub><br>**Chipsea CS1237-SO** | 14 · PA0 · DRDY / DOUT / DIN<br>11 · PC3 · SCLK | [CS1237 — English translation](https://crossic.com/wp-content/uploads/2022/09/DS_CS1237_V1.1_CN_1630303167689.1_CN.zh-CN.en_.pdf)<br>Machine translation of the manufacturer’s datasheet. |
| <sub>TEMPERATURE SENSOR</sub><br>**NST1001-compatible** | 49 · PA14 · pulse input<br>50 · PA15 · control / enable | [NST1001 — English PDF](https://www.novosns.com/en/datasheet/NST1001-QTZB/NST1001.pdf)<br>Compatibility reference; exact part unconfirmed. |
| <sub>REAL-TIME CLOCK</sub><br>**PCF8563-compatible** | 2 · PC13 · SDA<br>3 · PC14 · SCL | [PCF8563 — English PDF](https://www.nxp.com/docs/en/data-sheet/PCF8563.pdf)<br>Compatibility reference; exact part unconfirmed. |
| <sub>CALIBRATION / SETTINGS</sub><br>**Likely 2 KiB · 24Cxx-style EEPROM** | 26 · PB0 · SDA<br>25 · PC5 · SCL<br>24 · PC4 · write-protect candidate | — Exact part unknown. |
| <sub>BATTERY</sub><br>**Rechargeable battery** | BAT+ / BAT−<br>9 · PC1 · ADC_IN11 · battery voltage sense<br>59 · PB7 · V4 battery correction input<br>44 · PA11 · charging status | — Exact pack unknown. |
| <sub>USB-UART BRIDGE</sub><br>**Exact bridge IC unknown** | 42 · PA9 · USART0_TX → bridge RX<br>43 · PA10 · USART0_RX ← bridge TX | — Exact part unknown. |
| <sub>BLUETOOTH MODULE</sub><br>**HY-40R204PC · CC2640R2F** | 29 · PB10 · USART2_TX → module RX<br>30 · PB11 · USART2_RX ← module TX<br>38 · PC7 · control / reset candidate<br>40 · PC9 · control output<br>46 · PA13 · status / interrupt input | [HY-40R204PC — English module specifications](https://fccid.io/2ADXE-HY-40R204PC/User-Manual/User-Manual-3632817.pdf)<br>[CC2640R2F — English datasheet](https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf) |
| <sub>USB PORT</sub><br>**Micro-B receptacle** | D+ / D− → USB-UART bridge<br>VBUS → power latch · latch high<br>8 · PC0 · ADC_IN10 · USB power sense | — Exact connector unknown. |
| <sub>LOG STORAGE</sub><br>**SPI NOR flash · 8 / 16 MiB supported** | 20 · PA4 · CS#<br>21 · PA5 · SPI0_SCK<br>22 · PA6 · SPI0_MISO ← flash SO<br>23 · PA7 · SPI0_MOSI → flash SI | — Exact part unknown. |
| <sub>POWER LATCH</sub><br>**Latch circuit** | 51 · PC10 · MCU output<br>Latch low · power off<br>Latch high · power on | — Exact circuit / parts unknown. |
| <sub>USB THUMB-DRIVE HOST</sub><br>**WCH CH376 family** | 16 · PA2 · USART1_TX → host RX<br>17 · PA3 · USART1_RX ← host TX<br>15 · PA1 · status / INT# candidate | [CH376 — English PDF](https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2020/09/CH376S-USB-Module-U-Disk-Read-Write-Module-1.pdf)<br>Family reference; exact variant unconfirmed. |
| <sub>USB PORT FOR THUMB DRIVE</sub><br>**Micro-B receptacle** | D+ / D− → USB thumb-drive host<br>supplies 5v | — Exact connector unknown. |
| <sub>POWER BUTTON</sub><br>**Push button** | 45 · PA12 · low<br>Press → latch high | — Exact switch unknown. |
| <sub>SPEED / UP</sub><br>**Push button** | 41 · PA8 · low | — Exact switch unknown. |
| <sub>UNIT / DOWN</sub><br>**Push button** | 39 · PC8 · low | — Exact switch unknown. |
| <sub>ZERO</sub><br>**Push button** | 27 · PB1 · low | — Exact switch unknown. |

## Power latch and four buttons

The female micro-B USB port, power latch, and Power button sit in the left component column directly below the EEPROM. USB D+/D− go up to the USB-to-UART bridge; VBUS goes down into the latch/power circuit. USB insertion starts the device, while the exact electrical startup route remains inferred. The battery is in the top-right component slot with internal pin labels for PC1 voltage sense and PB7 battery correction. **Power starts the latch; PC10 high holds it on and sending low turns it off.** This behavior was confirmed by the owner through use. PC10 is **LQFP64 pin 51**; high holds and low turns the latch off. The same Power button is read by the MCU on **PA12, pin 45**.

The other three buttons are **Speed / Up (PA8, pin 41)**, **Unit / Down (PC8, pin 39)**, and **Zero (PB1, pin 27)**. All four are active low. Dashed power routes describe functional relationships, not a recovered transistor-level circuit or verified USB/battery switching arrangement.

[Power behavior and evidence](docs/POWER.md) · [Complete MCU pin reference](PINOUT.md) · [OLED compatibility](docs/OLED.md)

## EEPROM: calibration and settings

The scale stores calibration and settings in an **external serial EEPROM**, separate from MCU application flash and SPI log storage. The recovered V4.240 block is **477 bytes**, offsets **0x000–0x1DC**. The likely chip capacity is **2 KiB (2,048 bytes)**, supported by the later repeated reads and shift comparisons. The 477-byte span is the vendor settings block, not the whole chip.

The current firmware explicitly uses **7-bit I²C base address `0x50`**, with the upper memory-address bits selecting bank addresses **`0x50–0x57`**. Each bank has a one-byte offset. [Addressing, probe results, and flash capacity](docs/MEMORY.md).

- **SDA:** PB0, physical MCU pin 26.
- **SCL:** PC5, physical MCU pin 25.
- **Write-control candidate:** PC4, physical MCU pin 24; low during writes and high afterward. Physical write-protect wiring remains unconfirmed.

The block includes zero references, calibration tables and gain, display and communications settings, and logging configuration. Multi-byte integers are little-endian; the identified zero references and gain use IEEE-754 binary32. Unknown bytes must be preserved.

| Range | Purpose |
| --- | --- |
| 0x000–0x001 | Initialization markers |
| 0x04B–0x066 | Seven reference-load calibration entries |
| 0x067–0x082 | Seven corresponding raw ADC entries |
| 0x083–0x086 | Calibration gain |
| 0x09F | Vendor checksum; covers 0x000–0x09D |
| 0x0A9–0x0AB | Last-calibration date fields |
| 0x0B9–0x1C0 | Logging threshold and duration tables |

[Device EEPROM capture and decoded fields](DEVICE-EEPROM-CAPTURE.md) records two matching diagnostic reads from 2026-11-16. It includes the exact captured bytes and their limitations: matching reads do not establish calibration accuracy, and the captured checksum has not been independently verified. Device-specific material remains private.

[Storage and boot analysis](STORAGE-AND-BOOT.md) explains how the settings block is loaded, checked, and saved. An MCU-flash backup does not include external EEPROM; startup repair/default paths can write EEPROM even when a firmware update only writes MCU flash.

## Detailed hardware notes

[Hardware identification and routing](HARDWARE.md) · [Pin reference](PINOUT.md) · [Sources and evidence](SOURCES.md)

Only the original **physical components and interfaces** diagram is developed here. Startup, runtime, and button-dispatch flowcharts remain in the firmware project.

## Editing the drawings

The SVG and component illustrations are editable vector artwork. Rebuild them and the pin table with Python 3 (standard library only):

```sh
python3 tools/build_diagram.py
```

The generator contains the pin map and component signal definitions. Physical pin assignments follow the manufacturer's LQFP64 table; signal roles follow the inspected firmware. Original photos and measured component drawings can replace the illustrative symbols as they become available.

Power-button signal distinction: pressing the switch pulls **PA12 (pin 45) low**. After startup qualification, the **firmware drives PC10 (pin 51) high** to hold the latch on. The initial press starts the hardware power path; the button does not directly drive the PC10 GPIO.
