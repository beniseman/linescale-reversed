# LineScale hardware

Hardware exploration of the LineScale 3i: components, processor connections, power control, and calibration/settings storage. This repository extracts the hardware story from [open-linescale](https://github.com/beniseman/open-linescale), with an updated illustrated connectivity diagram.

## Hardware block diagram

[![LineScale hardware, power latch and pin connections](assets/hardware.svg)](assets/hardware.svg)

Open the diagram at full size to read the signal labels. Each bubble lists **physical MCU pin number · GPIO · signal role**. MCU wires are omitted; the remaining lines connect related component bubbles. The component drawings are original Fritzing-inspired illustrations, not measured footprints or a verified electrical schematic. Peripheral package pin numbers are omitted where the installed part or package is unknown.

## Component names and reference links

Component inventory from 2026-11-15; latch and OLED interpretation updated 2026-12-02. **Documented** means identified by the stated source, not physically verified on this sealed unit. **Inferred** means firmware behavior matches the named family. Unknown parts remain unknown; the table does not substitute a convenient chip for an unidentified one.

| Function | Part name / identification | Evidence status | Reference and relevance to code |
|---|---|---|---|
| Main processor | **GigaDevice GD32F103RET6** | Documented in vendor programming guide; register use agrees with this family | [GigaDevice product page](https://www.gigadevice.com/product/mcu/mcus-product-selector/gd32f103ret6), [GD32F103 datasheet](https://gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf), [vendor update guide](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/references/official-update-guide.pdf). Determines startup, memory/linker layout, interrupts, GPIO and peripheral drivers. |
| Load-cell ADC | **Chipsea CS1237-SO** | User-supplied exact identification; firmware serial/configuration behavior corroborates CS1237 | [Chipsea CS1237 datasheet](https://s3.amazonaws.com/snapeda/datasheet/CS1237_CHIPSEA.pdf), [ADC timing analysis](https://github.com/beniseman/open-linescale/blob/main/outputs/ADC-TIMING.md). Determines clock/data timing, configuration, rates and data-ready handling. |
| Bluetooth module | **HY-40R204PC** | Listed explicitly in LineGrip’s electronic specifications; installed module firmware/configuration unverified | [LineGrip electronic specifications](https://www.linegrip.com/linescale-3/), [module manufacturer's specifications](https://www.tuner168.com/list_178/677.html), [module FCC manual](https://fccid.io/2ADXE-HY-40R204PC/User-Manual/User-Manual-3632817.pdf), [Bluetooth design](https://github.com/beniseman/open-linescale/blob/main/outputs/BLUETOOTH-DESIGN.md). Its AT commands and actual installed firmware determine transport limits; the MCU UART alone does not. |
| Radio chip inside that module | **Texas Instruments CC2640R2F** | Module manufacturer explicitly specifies this chip; not separately read from this device | [TI product page and datasheet](https://www.ti.com/product/CC2640R2F). Reference for the radio silicon; it does not establish which module firmware features are enabled. |
| USB thumb-drive host controller | **WCH CH376 family**; exact CH376S/CH376T variant **not established** | Strong inference from serial command framing and filesystem commands; marking unreadable | [WCH CH376 product page](https://www.wch-ic.com/products/CH376.html), [CH376T datasheet reference](https://www.lcsc.com/datasheet/C21282.pdf), [protocol/photo evidence](https://github.com/beniseman/open-linescale/blob/main/outputs/PCB-PHOTO-AUDIT.md). Requires host-controller commands and status handling over the separate UART. The T document is a family reference, not an installed-part identification. |
| Displayed-temperature sensor | **Novosense NST1001-compatible**; exact part/suffix **not established** | Strong match to pulse-count conversion and control timing; no readable marking | [Manufacturer NST1001 datasheet](https://www.novosns.com/en/datasheet/NST1001-QTZB/NST1001.pdf), [identification evidence](https://github.com/beniseman/open-linescale/blob/main/outputs/PCB-PHOTO-AUDIT.md). Guides pulse counting and conversion; the linked QTZB document does not establish this device's package. |
| Real-time clock | **PCF8563-compatible RTC**; manufacturer and exact part **not established** | Register/address behavior matches this interface; not a physical identification | [NXP PCF8563 datasheet](https://www.nxp.com/docs/en/data-sheet/PCF8563.pdf), [RTC call-context evidence](https://github.com/beniseman/open-linescale/blob/main/outputs/CALL-CONTEXT-ANALYSIS.md). Reference for BCD fields, voltage-low flag and register transactions. |
| Calibration/settings EEPROM | **Likely 2 KiB (2,048 bytes), 24Cxx-style EEPROM; exact part unknown** | Base 7-bit I²C address 0x50; bank addresses 0x50–0x57. Two matching 2,048-byte reads and nonmatching 512/1,024-byte shifts support likely 2 KiB capacity. Exact marking unverified | [EEPROM behavior and layout](https://github.com/beniseman/open-linescale/blob/main/outputs/EEPROM-AND-PROTECTION.md), [driver ownership](https://github.com/beniseman/open-linescale/blob/main/outputs/PIN-OWNERSHIP.md). [Addressing and capacity evidence](docs/MEMORY.md). Preserve the observed banked address format and PC4 control; exact page geometry and part number remain unconfirmed. |
| Log storage | **SPI NOR flash; exact part unknown** | Driver reads IDs and accepts 8/16 MiB devices; no saved installed-ID result located. Known allocation: 100 × 72 KiB = 7,372,800 bytes | [Storage layout](https://github.com/beniseman/open-linescale/blob/main/outputs/LOGGING-AND-TRANSFER.md), [identified flash routines](https://github.com/beniseman/open-linescale/blob/main/outputs/CALL-CONTEXT-ANALYSIS.md). Commands/page/sector behavior are recovered; larger capacity and part-specific features remain unverified. |
| OLED | **128×64 monochrome OLED; SSD1306/SSD1309-style command interface; exact controller unconfirmed** | Current custom driver uses SSD1306-compatible page addressing and an SSD1309-style FD 12 unlock; no confirmed controller marking | [Display GPIO and initialization](https://github.com/beniseman/open-linescale/blob/main/outputs/GPIO-BEHAVIOR.md), [compiled display fragments](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/reconstruction/README.md). See [OLED compatibility](docs/OLED.md). Compatibility describes the used command subset, not a confirmed controller identity or drop-in driver replacement. |
| USB-to-UART bridge | **Exact bridge IC unknown** | USB serial workflow and MCU UART route established; vendor driver package does not by itself establish the installed chip | [Vendor update guide](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/references/official-update-guide.pdf), [serial-output investigation](https://github.com/beniseman/open-linescale/blob/main/outputs/SERIAL-DEBUG.md). Keep USB bridge behavior separate from MCU UART signaling. |
| Charger and battery protection | **Exact parts unknown** | PA11/PC0/PC1/PB7 status and telemetry recovered; circuit endpoints unmeasured | [Power and battery behavior](https://github.com/beniseman/open-linescale/blob/main/outputs/GPIO-BEHAVIOR.md), [shutdown/recovery requirements](https://github.com/beniseman/open-linescale/blob/main/outputs/FLASH-TEST-PLAN.md). Charger circuitry and exact device identities remain unresolved. Power-latch behavior is separately confirmed below. |
| Battery | Rechargeable battery; exact pack specification not established here | Separate source in the diagram | Battery estimate uses PC1 / ADC_IN11; pack and protection details remain unresolved. |
| PC USB power | USB VBUS, distinct from the USB data path and thumb-drive host port | Separate input in the diagram | **PC0, MCU pin 8 / ADC_IN10: USB power sense.** Firmware detects USB supply presence/loss from this input; exact divider components remain unidentified. |
| Power latch | Exact discrete circuit / IC unknown | **Power starts it and PC10 holds it on: owner-confirmed through use, 2026-12-02** | [Power and buttons](docs/POWER.md). PC10 high holds; low releases. Confirmation does not identify the transistor-level circuit. |
| Four physical buttons | Power, Speed / Up, Unit / Down, Zero | Active-low GPIO inputs in current firmware | PA12 pin 45; PA8 pin 41; PC8 pin 39; PB1 pin 27. Power also triggers startup of the hardware latch. |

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
