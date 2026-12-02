# Power latch and buttons

## What is confirmed

On 2026-12-02 the owner confirmed through use that Power starts the device and PC10 holds the power latch on. This supersedes the older hardware notes' uncertainty about the **functional role** of PC10. It does not establish which transistor, latch IC, regulator, or charger implements that behavior.

| Connection | MCU pin | Role |
| --- | ---: | --- |
| PC10 | 51 | High holds the power latch; low releases |
| PA12 | 45 | Active-low Power button input; the physical button also starts the latch |
| PA8 | 41 | Active-low Speed / Up button |
| PC8 | 39 | Active-low Unit / Down button |
| PB1 | 27 | Active-low Zero button |

The startup trigger drawn from Power to the latch is a functional connection, not a claim that PA12 itself drives the latch. A pressed button can initiate power before the MCU is executing firmware.

## Current firmware behavior

The inspected local firmware initializes PC10 high, then clears it before qualifying the Power-button hold. It samples the button 81 times, accepts at least 80 pressed samples, or stays in its charging display loop until a qualified press. It then sets PC10 high for normal operation. `ls_board_power_off()` clears PC10. The current button mapping gives PA8 the speed action and PC8 the unit action.

Source: `firmware/src/board_hw.c` and `firmware/src/bringup.c` in the local open-linescale checkout inspected on 2026-12-02. These files had local changes; this is not a claim that the remote main branch contains the same revision.

## Power sources are separate

Battery and PC USB VBUS feed the diagram's functional charging/power-path block. The latch and system supply are separate blocks. The diagram does not specify USB bypass, battery isolation, regulator sequencing, component values, or which peripherals lose power when the latch releases. A USB-connected device may remain powered after a hold signal is released; that case is not established by the source documents.

**PC0 (physical MCU pin 8, ADC0 channel 10) is USB power sense.** The current `battery_hw.c` samples this channel for USB supply presence/loss and passes its filtered value to `ls_supply_loss_update()`. Charging indication additionally requires the measured supply to meet the firmware threshold and PA11 to be low.

PC1 (pin 9, ADC channel 11) measures battery voltage. PA11 (pin 44) is the separate charging-status input; PB7 (pin 59) affects the V4 battery estimate. These signal roles are identified; the physical divider and charger components remain unmapped.

[Back to hardware overview](../README.md)
