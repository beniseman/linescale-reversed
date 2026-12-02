# OLED command compatibility

**128×64 monochrome OLED with an SSD1306/SSD1309-style command interface. Exact controller unconfirmed.**

The current firmware uses its own GPIO-driven four-wire serial driver, not an SSD1306 library. `oled_hw.c` selects each page with `0xB0 + page`, sets the column with `0x00` and `0x10`, and sends 128 data bytes for each of eight pages. That is SSD1306-compatible page addressing. Contrast (`0x81`), segment mapping (`0xA0` / `0xA1`), scan direction (`0xC0` / `0xC8`), and display on/off (`0xAF` / `0xAE`) also follow that command family.

Initialization begins with **`0xFD, 0x12`**, the SSD1309 command-unlock sequence. The custom driver preserves the observed initialization rather than assuming a generic SSD1306 module setup. Shared commands do not identify the chip or establish that an unmodified SSD1306 library will initialize the display correctly.

| Signal | GPIO | LQFP64 pin |
| --- | --- | ---: |
| CS# | PB12 | 33 |
| SCLK | PB13 | 34 |
| D/C# | PB14 | 35 |
| SDIN | PB15 | 36 |
| RESET# | PC6 | 37 |

The illustration is a generic display symbol, not a claim about the actual panel connector or its pad order.

Sources: current local `firmware/src/oled_hw.c` inspected 2026-12-02; [Solomon Systech SSD1306 datasheet](https://www.digikey.com/htmldatasheets/production/2097726/0/0/1/ssd1306.pdf), addressing command table; [Solomon Systech SSD1309 datasheet](https://seengreat.com/upload/file/2024/158/SSD1309Datasheet.pdf), section 10.22. Datasheets are manufacturer documents hosted by distributors/module suppliers.

[Back to hardware overview](../README.md)
