# Sources and evidence

Imported 2026-12-02 from `beniseman/open-linescale` (private). Only the hardware diagram is carried forward; the other three diagrams are not included.

| Source | Git blob SHA | Use |
| --- | --- | --- |
| [DIAGRAMS.md](https://github.com/beniseman/open-linescale/blob/main/outputs/DIAGRAMS.md) | `31f569525748d2b5ad5b71e72427a63614a335ba` | First diagram: components and interfaces |
| [HARDWARE.md](https://github.com/beniseman/open-linescale/blob/main/outputs/HARDWARE.md) | `cf3788b170045567751dab62df1354de7654b5bd` | Component table, interfaces and routing |
| [STORAGE-AND-BOOT.md](https://github.com/beniseman/open-linescale/blob/main/outputs/linescale-research/STORAGE-AND-BOOT.md) | `25905e318c562cb03402e09abbc65c271dfe0e81` | EEPROM and application boot analysis |
| [DEVICE-EEPROM-CAPTURE.md](https://github.com/beniseman/open-linescale/blob/main/outputs/DEVICE-EEPROM-CAPTURE.md) | `1200d638737bded01f5bb0e386dfd5ce8c41b0b9` | Captured settings, decoding and limitations |

The hardware table is amended for the owner-confirmed power-latch behavior and current OLED command compatibility. Supporting research links point back to the original repository instead of copying unrelated source trees, vendor firmware, or binaries. These links require access to that private repository.

## Additional evidence for the requested diagram update

- **Power latch:** owner confirmed through use on 2026-12-02. Current local `board_hw.c` and `bringup.c` corroborate PC10 high/low and Power qualification. Exact circuit remains unidentified.
- **Button names:** current `bringup.c` handles PA8 as Speed / Up and PC8 as Unit / Down.
- **OLED:** current `oled_hw.c` implements page writes and the FD 12 unlock; see [compatibility](docs/OLED.md).
- **Physical MCU pin numbers:** [GigaDevice GD32F103xx datasheet Rev 2.12](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf), Figure 2-5 (printed page 16) and GD32F103Rx LQFP64 pin table.

The current local firmware had uncommitted changes when inspected. Its observations are recorded separately from the imported remote documents. Historical boot-analysis statements such as “no live calibration values were recovered” refer to that earlier analysis, not the later device capture.

## Drawing conventions

- Pin numbers identify **MCU package pins**, not component connector pins.
- Signal labels are application roles, not a list of MCU alternate functions.
- Solid signal lines describe firmware-derived routes; they are not continuity-test certificates.
- Solid green lines describe the confirmed power-start/hold functions.
- Dashed orange lines describe unresolved power-path topology.
- Fritzing-inspired component illustrations are original SVG symbols. Their stylized pins do not represent exact package pad counts or placement. These are not Fritzing `.fzz` files.

## Later memory evidence

The 2026-12-02 clarification adds current `eeprom_readonly.c` and `log_flash_hw.c` plus the saved 2026-11-23 EEPROM probe results. See [addressing and capacity](docs/MEMORY.md). The owner recalled the larger EEPROM test; the saved diagnostic confirms repeat-read differences 0, 512-byte shift differences 181, and 1,024-byte shift differences 145.

## USB startup layout clarification

On 2026-12-02 the owner reported USB insertion starts the device and suggested it acts through the latch. Current `bringup.c` runs the charging loop with PC10 low and asserts it after button qualification; `board_hw.c` clears PC10 for shutdown. The diagram shows the requested functional USB power/start path and labels its exact electrical route as inferred. USB-A is an illustrative external connector; the source notes still identify the device-side micro-USB port.
