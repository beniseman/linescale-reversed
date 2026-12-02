# EEPROM addressing and flash capacity

Updated 2026-12-02 from the current local firmware and saved diagnostic evidence.

## EEPROM: likely 2 KiB

The current driver knows the EEPROM addressing protocol. Its 7-bit base address is **0x50**. It transmits the write control byte `0xA0 | ((address >> 7) & 0x0E)` or read control byte `0xA1 | ((address >> 7) & 0x0E)`, followed by the low byte of the memory offset when setting the address.

This selects 7-bit bank addresses **0x50–0x57**, each addressing 256 bytes: an addressable span of **0x000–0x7FF (2,048 bytes)**. The 8-bit 0xA0/0xA1 values include the I²C read/write bit; they are not different 7-bit device addresses.

The saved 2026-11-23 diagnostic reports:

```text
EEPROM PROBE: repeat-read differences=0; 512-byte shift differences=181; 1024-byte shift differences=145. Equal data is not proof of aliasing; no writes.
EEPROM DUMP BEGIN 2048
...
EEPROM DUMP END 2048
```

The two full reads match. The differing shifted data rules out simple 512-byte or 1,024-byte repetition in the captured span. Together with the addressing format, this supports labeling the EEPROM **likely 2 KiB / 16 Kbit, 24C16-style addressing**. It does not identify the exact chip, guarantee every offset is independent, or establish write-page geometry. The earlier 477-byte capture covers only the vendor settings block.

Evidence inspected: local `outputs/device-eeprom-recovery-2026-11-23/diagnostic-serial.txt`, `before-repair-serial.txt`, and `firmware/src/eeprom_readonly.c`. These later local artifacts are separate from the earlier imported capture document. No new device operations were performed for this update.

## SPI log flash: known allocation, installed capacity not recorded here

The current driver reads manufacturer/device IDs using command **0x90**. It accepts manufacturers **0xEF / 0xC8** and device IDs **0x16 / 0x17**, corresponding to the supported **8 MiB / 16 MiB** families recorded in the firmware research. It uses the ID to permit writes and validate SPI speed changes, but does not retain or expose a decoded capacity in this driver.

Both erase and program operations are limited to **100 × 18 × 4,096 = 7,372,800 bytes**: **7.37 MB / 7.03125 MiB**, or 100 slots of 72 KiB. This allocation is known regardless of which supported chip is fitted. The read function's 16 MiB address limit is a software bound, not a measurement of installed capacity.

No saved installed flash-ID result was located in this review, so the diagram distinguishes **8/16 MiB supported** from **7.37 MB allocated**. The interface is ordinary single-bit SPI0: PA4 CS#, PA5 SCK, PA6 MISO, PA7 MOSI.

Evidence: current local `firmware/src/log_flash_hw.c` and [logging/storage research](https://github.com/beniseman/open-linescale/blob/main/outputs/LOGGING-AND-TRANSFER.md).

[Back to overview](../README.md)
