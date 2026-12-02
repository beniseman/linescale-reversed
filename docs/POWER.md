# Power latch and buttons

## What is confirmed

On 2026-12-02 the owner confirmed through use that Power starts the device and PC10 holds the power latch on. This supersedes the older hardware notes' uncertainty about the **functional role** of PC10. It does not establish which transistor, latch IC, regulator, or charger implements that behavior.

| Connection | MCU pin | Role |
| --- | ---: | --- |
| PC10 | 51 | High holds the power latch; sending low turns it off |
| PA12 | 45 | Active-low Power button input; the physical button also starts the latch |
| PA8 | 41 | Active-low Speed / Up button |
| PC8 | 39 | Active-low Unit / Down button |
| PB1 | 27 | Active-low Zero button |

The startup trigger drawn from Power to the latch is a functional connection, not a claim that PA12 itself drives the latch. A pressed button can initiate power before the MCU is executing firmware.

## Current firmware behavior

The inspected local firmware initializes PC10 high, then clears it before qualifying the Power-button hold. It samples the button 81 times, accepts at least 80 pressed samples, or stays in its charging display loop until a qualified press. It then sets PC10 high for normal operation. `ls_board_power_off()` clears PC10. The current button mapping gives PA8 the speed action and PC8 the unit action.

Source: `firmware/src/board_hw.c` and `firmware/src/bringup.c` in the local open-linescale checkout inspected on 2026-12-02. These files had local changes; this is not a claim that the remote main branch contains the same revision.

## Power sources are separate

The USB connection, latch, and Power button are arranged in the left component column directly below the EEPROM. Both USB ports use female micro-B connector drawings. The right port connects to the thumb-drive host; the left connects to the USB-UART bridge and power circuit. D+/D− lead upward to the bridge, while VBUS leads downward into the latch/power circuit. The Power button below also starts the latch.

The owner reports that plugging in USB starts the device and tentatively attributes this to the latch. The current firmware confirms that it can run the charging-screen loop while PC10 is low, and sets PC10 high only after a qualified Power press. Thus USB startup is shown as a functional power/start route; the exact electrical trigger or bypass arrangement remains inferred. Sending PC10 low is the firmware's shutdown action and turns off the latch hold, but does not guarantee removal of USB-supplied power.

Battery voltage sense (PC1, pin 9) and battery correction (PB7, pin 59) are grouped with the battery in the top-right component slot. PC1 and PB7 connect directly to the MCU in the diagram, with the same pin-number/GPIO/role labels as the other components. BAT+ / BAT− remain named power links; regulator, charger, protection and divider topology remain unresolved.

**PC0 (physical MCU pin 8, ADC0 channel 10) is USB power sense.** The current `battery_hw.c` samples this channel for USB supply presence/loss and passes its filtered value to `ls_supply_loss_update()`. Charging indication additionally requires the measured supply to meet the firmware threshold and PA11 to be low.

PC1 (pin 9, ADC channel 11) measures battery voltage. PA11 (pin 44) is the separate charging-status input; PB7 (pin 59) affects the V4 battery estimate. These signal roles are identified; the physical divider and charger components remain unmapped.

[Back to hardware overview](../README.md)

Power-button signal distinction: pressing the switch pulls **PA12 (pin 45) low**. After startup qualification, the **firmware drives PC10 (pin 51) high** to hold the latch on. The initial press starts the hardware power path; the button does not directly drive the PC10 GPIO.

In the diagram, PC0 USB power sense connects directly from the left USB port to the MCU. PA11 charging status is grouped with the battery and connects directly to the MCU; it represents charger status, not a direct wire from the battery cell. The separate USB/charging-status block is removed.
