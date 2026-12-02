# MCU pin reference

Physical pin numbers are for **GD32F103RET6, LQFP64**. Roles describe this board, not all possible alternate functions. TX/RX are named from the MCU. Peripheral package pad numbers are not guessed.

Pin numbering: [GigaDevice GD32F103xx Rev 2.12, Figure 2-5 and LQFP64 pin table](https://www.gd32mcu.com/data/documents/datasheet/GD32F103xx_Datasheet_Rev2.12.pdf).

| Component | MCU pin | GPIO | Signal / role | Direction at MCU |
| --- | ---: | --- | --- | --- |
| Load-cell ADC | 14 | PA0 | DRDY / DOUT / DIN | Bidirectional |
| Load-cell ADC | 11 | PC3 | SCLK | Output |
| 128 × 64 OLED | 33 | PB12 | CS# | Output |
| 128 × 64 OLED | 34 | PB13 | SCLK | Output |
| 128 × 64 OLED | 35 | PB14 | D/C# | Output |
| 128 × 64 OLED | 36 | PB15 | SDIN | Output |
| 128 × 64 OLED | 37 | PC6 | RESET# | Output |
| Temperature sensor | 49 | PA14 | pulse input | Input |
| Temperature sensor | 50 | PA15 | control / enable | Output |
| Bluetooth module | 29 | PB10 | USART2_TX → module RX | Output |
| Bluetooth module | 30 | PB11 | USART2_RX ← module TX | Input |
| Bluetooth module | 38 | PC7 | control / reset candidate | Output |
| Bluetooth module | 40 | PC9 | control output | Output |
| Bluetooth module | 46 | PA13 | status / interrupt input | Input |
| Real-time clock | 2 | PC13 | SDA | Bidirectional |
| Real-time clock | 3 | PC14 | SCL | Output |
| Log storage | 20 | PA4 | CS# | Output |
| Log storage | 21 | PA5 | SPI0_SCK | Output |
| Log storage | 22 | PA6 | SPI0_MISO ← flash SO | Input |
| Log storage | 23 | PA7 | SPI0_MOSI → flash SI | Output |
| Calibration / settings | 26 | PB0 | SDA | Bidirectional |
| Calibration / settings | 25 | PC5 | SCL | Output |
| Calibration / settings | 24 | PC4 | write-protect candidate | Output |
| USB thumb-drive host | 16 | PA2 | USART1_TX → host RX | Output |
| USB thumb-drive host | 17 | PA3 | USART1_RX ← host TX | Input |
| USB thumb-drive host | 15 | PA1 | status / INT# candidate | Input |
| PC USB-to-UART bridge | 42 | PA9 | USART0_TX → bridge RX | Output |
| PC USB-to-UART bridge | 43 | PA10 | USART0_RX ← bridge TX | Input |
| USB / charging status | 8 | PC0 | ADC_IN10 · USB power sense | Input |
| USB / charging status | 44 | PA11 | charging status | Input |
| Battery | 9 | PC1 | ADC_IN11 · battery voltage sense | Input |
| Battery | 59 | PB7 | V4 battery correction input | Input |
| Power button | 45 | PA12 | Power button | Input, active low |
| Speed / Up button | 41 | PA8 | Speed / Up button | Input, active low |
| Unit / Down button | 39 | PC8 | Unit / Down button | Input, active low |
| Zero button | 27 | PB1 | Zero button | Input, active low |
| Power latch | 51 | PC10 | Power latch | Output: high holds; low turns power off |

MCU supply pins: VBAT 1; VDDA 13; VDD 19, 32, 48, 64. Ground: VSSA 12; VSS 18, 31, 47, 63. These are package assignments; this overview does not establish board rail routing or VBAT backup wiring.

SDA/SCL for the EEPROM and RTC are software-driven GPIO. The OLED uses GPIO-driven four-wire serial signaling, not a hardware SPI peripheral. CS# and RESET# are active low. Power-monitoring GPIO roles are software observations; resistor values and exact charger circuit connections remain unresolved.
