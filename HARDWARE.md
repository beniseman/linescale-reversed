# Hardware breakdown

> Source: [outputs/HARDWARE.md](https://github.com/beniseman/open-linescale/blob/main/outputs/HARDWARE.md). Imported 2026-12-02; linked supporting research remains in the source repository.

[Open block diagrams and sequencing](https://github.com/beniseman/open-linescale/blob/main/outputs/DIAGRAMS.md): components, startup, sampling, logging, transmission and buttons.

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

## How these identifications constrain the code

Exact chip identity informs the board drivers; recovered GPIO/protocol behavior remains a requirement even where the part marking is unknown. Keep the identification status beside the driver assumptions so inferred-compatible parts never silently become confirmed hardware.

The reconstructed modules are not yet a complete board-driver implementation. New initialization must preserve unknown EEPROM fields, device-control sequencing and power behavior. Pin transitions already owned by a device driver belong there, rather than duplicated around application calls. See [pin ownership](https://github.com/beniseman/open-linescale/blob/main/outputs/PIN-OWNERSHIP.md) and [current build scope](https://github.com/beniseman/open-linescale/blob/main/outputs/SOFTWARE.md).

Machine-readable component status: [hardware-components.json](https://github.com/beniseman/open-linescale/blob/main/outputs/hardware-components.json). The links below and in the table identify reference devices; they are not a purchase-ready bill of materials.

**Additional early baseline:** V2.211 has now been selectively inspected; see [earliest-firmware comparison](https://github.com/beniseman/open-linescale/blob/main/outputs/EARLIEST-FIRMWARE.md). The original three-version results below retain their original scope.

No complete schematic or PCB continuity survey exists. Component references and identification status are listed above.

Cross-version evidence and settings-layout differences: [corroboration report](https://github.com/beniseman/open-linescale/blob/main/outputs/CORROBORATION.md).

## PCB photo evidence

The [photo audit and gallery](https://github.com/beniseman/open-linescale/blob/main/outputs/PCB-PHOTO-AUDIT.md) identifies an LS3 header labelled 5V/RXD/TXD/0V and separates older LS2/2013 board pictures from current evidence. Combining the photos with the original code and manufacturer datasheets gives two strong functional candidates: CH376-family USB host (PA1 probably INT#) and NST1001-compatible pulse temperature sensor (PA14/PA15). These are not photographed part-number or continuity confirmations. PC10's power-hold behavior is confirmed through use; latch components and charger/protection circuitry remain physically unresolved. Later code tracing identifies PC6 as the OLED reset/control output; the photographs themselves do not resolve its net.

## GPIO compatibility and unresolved roles

See the [three-version GPIO preservation record](https://github.com/beniseman/open-linescale/blob/main/outputs/GPIO-BEHAVIOR.md) for exact initialization, pulls, output levels, Bluetooth/USB control sequences, temperature timing, power behavior, source addresses and passive hardware tests. It includes 87 isolated original-code simulation cases. These are documented behavior requirements, not integrated replacement firmware.

PC6 is now strongly identified as OLED reset/control: all three OLED initializers drive it low, wait about 200 ms, then high before sending commands. The earlier unknown-role statement missed GPIO register-helper calls; see [runtime audit](https://github.com/beniseman/open-linescale/blob/main/outputs/RUNTIME-COMPATIBILITY.md). PC4 is a probable EEPROM write-protect signal; PC7/PC9/PA13 are Bluetooth control signals of uncertain electrical identity; PA1 is a USB-host status candidate; PA11/PB7 and PC0/PC1 participate in battery/supply handling. PA14/PA15 implement a pulse-temperature path. Preserve them until tested; none is established as spare. PB7 initialization and its +300 battery correction appear in V4.240 but not the corresponding V3.220/V2.640 paths.

## Processor-side routing

Names below use GD32 USART numbering. Earlier analysis exports sometimes use STM32 USART numbers, which are one higher.

| Function | MCU GPIO | Status |
|---|---|---|
| ADC DRDY/data | PA0 | Strong firmware inference |
| ADC clock | PC3 | Strong firmware inference |
| Bluetooth transmit/receive | PB10 / PB11, USART2 | Strong firmware inference; requested UART baud 256,000 |
| PC/programming serial | PA9 / PA10, USART0 | Application serial route; physical bridge routing not continuity-tested |
| USB-host controller serial | PA2 / PA3, USART1 | CH376-family protocol strongly inferred; exact variant unconfirmed |
| Settings EEPROM data / clock | PB0 / PC5 | Software-controlled I²C inference |
| Possible EEPROM write protection | PC4 | Low during writes, high afterward; electrical role unconfirmed |
| OLED select / clock / command-data / data | PB12 / PB13 / PB14 / PB15 | Recovered GPIO operations |
| OLED reset/control | PC6 | Low, millisecond delay(200), high in all three OLED initializers |
| Power / navigation / navigation / zero buttons | PA12 / PA8 / PC8 / PB1 | Active-low inputs inferred from scanning code |
| Temperature pulse / control | PA14 / PA15 | Corroborated in three releases; NST1001-compatible transfer function; exact part unconfirmed |
| Battery / USB power sense | PC1 (pin 9) / PC0 (pin 8) | ADC channels 11 / 10; USB presence/loss uses PC0. Actual divider components unverified |
| Charging display / V4 battery correction inputs | PA11 / PB7 | PA11 display branch in all three; PB7 correction only in V4 |
| Power-latch hold | PC10 (LQFP64 pin 51) | High holds power; low releases. Owner confirmed behavior through use on 2026-12-02; transistor-level circuit and parts are unidentified |
| RTC software-I2C data / clock | PC13 / PC14 | V4 GPIO operations and 0xA2/0xA3 transactions; device address 0x51, exact part unconfirmed |
| Log flash chip select | PA4 | V4 SPI flash read/program/erase paths |
| Log flash serial peripheral | SPI0, 0x40013000 | V4 initialization configures PA5/PA6/PA7; preserve raw configuration pending complete electrical map |

## Ports and programming

There are two female micro-USB connectors: one accepts a thumb drive for logging/export; the other provides PC serial/charging/programming. The special adapter selects programming behavior. Its exact wiring has not been measured. Do not treat USB D+/D− as bare MCU UART pins.

The MCU has a manufacturer ROM serial loader selected through boot pin states at reset. This is separate from application firmware. The official update procedure loads an image beginning at 0x08000000. Actual boot wiring, option bytes, read protection and recovery behavior have not been read from this device.

## Storage and calibration

The supplied application occupies 0x08000000–0x0801988B. That is the image extent, not proof that remaining flash is unused.

A 477-byte external EEPROM block contains settings and calibration. Its checksum/default-repair behavior is traced in the original code. Preserving the supplied HEX does not back up this device-specific EEPROM. Internal SPI log memory is a separate storage path.

See [storage analysis](STORAGE-AND-BOOT.md) for field offsets and evidence. Hardware part markings and continuity measurements remain unresolved in this source inventory. A later [device EEPROM capture](DEVICE-EEPROM-CAPTURE.md) records diagnostic reads of the 477-byte settings block; it is not an independently verified full-chip backup.
