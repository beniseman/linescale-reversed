# MCU pin reference

MCU pins use GPIO names for the **GD32F103RET6**. Roles describe this board, not all possible alternate functions. TX/RX are named from the MCU.

Pin numbering: [GigaDevice GD32F103xx Rev 2.12, Figure 2-5 and LQFP64 pin table](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf).

| Component | Function | MCU pin | Direction at MCU |
| --- | --- | --- | --- |
| Load-cell ADC | DRDY / DOUT / DIN | PA0 | Bidirectional |
| Load-cell ADC | SCLK | PC3 | Output |
| 128 × 64 OLED | CS# | PB12 | Output |
| 128 × 64 OLED | SCLK | PB13 | Output |
| 128 × 64 OLED | D/C# | PB14 | Output |
| 128 × 64 OLED | SDIN | PB15 | Output |
| 128 × 64 OLED | RESET# | PC6 | Output |
| Temperature sensor | pulse input | PA14 | Input |
| Temperature sensor | control / enable | PA15 | Output |
| Bluetooth module | USART2_TX → module RX | PB10 | Output |
| Bluetooth module | USART2_RX ← module TX | PB11 | Input |
| Bluetooth module | control / reset candidate | PC7 | Output |
| Bluetooth module | control output | PC9 | Output |
| Bluetooth module | status / interrupt input | PA13 | Input |
| Real-time clock | SDA | PC13 | Bidirectional |
| Real-time clock | SCL | PC14 | Output |
| FLASH (log storage) | CS# | PA4 | Output |
| FLASH (log storage) | SPI0_SCK | PA5 | Output |
| FLASH (log storage) | SPI0_MISO ← flash SO | PA6 | Input |
| FLASH (log storage) | SPI0_MOSI → flash SI | PA7 | Output |
| EEPROM (settings) | SDA | PB0 | Bidirectional |
| EEPROM (settings) | SCL | PC5 | Output |
| EEPROM (settings) | write-protect candidate | PC4 | Output |
| USB thumb-drive host | USART1_TX → host RX | PA2 | Output |
| USB thumb-drive host | USART1_RX ← host TX | PA3 | Input |
| USB thumb-drive host | INT# | PA1 | Input |
| USB-UART bridge | USART0_TX → bridge RX | PA9 | Output |
| USB-UART bridge | USART0_RX ← bridge TX | PA10 | Input |
| Battery | ADC_IN11 · battery voltage sense | PC1 | Input |
| Battery | V4 battery correction input | PB7 | Input |
| Battery | Charging status | PA11 | Input |
| USB port (power/programming) | ADC_IN10 · USB power sense | PC0 | Input |
| Power button | Power button | PA12 | Input, active low |
| Speed / Up button | Speed / Up button | PA8 | Input, active low |
| Unit / Down button | Unit / Down button | PC8 | Input, active low |
| Zero button | Zero button | PB1 | Input, active low |
| Power latch | Power latch | PC10 | Output: high holds; low turns power off |

MCU supply pins: VBAT 1; VDDA 13; VDD 19, 32, 48, 64. Ground: VSSA 12; VSS 18, 31, 47, 63. These are package assignments; this overview does not establish board rail routing or VBAT backup wiring.

SDA/SCL for the EEPROM and RTC are software-driven GPIO. The OLED uses GPIO-driven four-wire serial signaling, not a hardware SPI peripheral. CS# and RESET# are active low. Power-monitoring GPIO roles are software observations; resistor values and exact charger circuit connections remain unresolved.
