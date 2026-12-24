# Build the ZMK firmware for my KB84 keyboard

You are writing firmware for a custom keyboard PCB I designed. I'm an EE student, so explain what I need to do in plain steps, but do the coding yourself. I'm on a Mac, using Claude Code in VS Code.

**The board is not built yet.** Everything must compile now and be ready to test when it arrives. Don't tell me something works on hardware until I've tested it and told you the result.

**Scope right now: the main board only (Milestones 0 to 5).** Do not start the "Later" section until I say so.

## How to work

1. Start in plan mode. Read this whole file, look at the current ZMK source, then show me a short plan before writing code.
2. Do one milestone at a time. Stop at the end of each, tell me what you built, what you verified, and what I need to do.
3. The pin and LED tables below come from the finished PCB and can't change. If something conflicts with them, stop and ask me.
4. Don't guess ZMK or Zephyr names. Check them in the source you downloaded. Many online guides use the old board format.
5. Commit locally after each milestone. Push only when I ask.
6. Ask before installing anything system-wide or erasing/flashing a chip.
7. Save the hardware facts and commands in a `CLAUDE.md` so later sessions remember them.

Design files for reference: https://github.com/Mattdabest123/75-Keyboard-PCB (folder `KB84_Main`). The full key/LED/position table is `KB84_Main/fab/keymap_led_map.csv`. Copy that CSV into the firmware project.

## Hardware facts

- **Module:** Ebyte E73-2G4M08S1C (nRF52840, 1 MB flash, 256 KB RAM). This is a bare custom board, not a nice!nano. It may arrive blank or with Ebyte's own firmware, and it has no UF2 bootloader.
- **Power:** VDD and VDDH are both tied to 3.3 V. DCCH is not connected, so never enable the high-voltage regulator's DC/DC (REG0). Leave the normal DC/DC (REG1) **off** too, until you have confirmed from Ebyte's manual that the module contains its inductors. Enabling it wrongly can stop the chip running.
- **Clock:** 32.768 kHz crystal on P0.00/P0.01. Those pins are not usable as GPIO.
- **Battery:** one LiPo cell, charged to about **4.1 V** (not 4.2 V), so 4.1 V must read as 100%.
- **Main board alone:** no USB connector and no status LED. Until I add the small USB board, the only ways to see what it's doing are SWD (RTT logs) and Bluetooth.
- **The backlight LEDs may not be fitted on the first board.** Firmware must work normally without them.

### Pin map

| Signal | nRF pin | Notes |
|---|---|---|
| ROW0 to ROW5 | P0.28, P0.29, P0.30, P0.31, P0.02, P0.03 (in that order) | Inputs, active high, internal pull-down |
| SPI SCK | P0.17 | Shared by shift registers and screen |
| SPI MOSI | P0.20 | Shared. There is no MISO |
| COL_LATCH | P0.22 | 74HC595 latch (RCLK), rising edge latches |
| DISP_CS | P0.24 | Screen chip select, **active high**, 100k pull-down |
| I2C SDA / SCL | P0.13 / P0.15 | 2k pull-ups fitted |
| LED_SDB | P1.00 | LED driver enable, high = on, pull-down fitted |
| BAT_SENSE | P0.04 (AIN2) | 1M / 1M divider + 100 nF, always connected |
| CHG_N | P1.04 | Low = charging, 100k pull-up fitted |
| MODE | P1.06 | Slide switch on USB board: closed to GND or open. Needs internal pull-up. Open = Bluetooth |
| FP_TX (nRF to sensor) | P0.06 | UART 57600 |
| FP_RX (sensor to nRF) | P0.08 | UART |
| FP_WAKE | P0.12 | Fingerprint touch interrupt |
| FP_EN | P1.02 | Fingerprint power, high = on, pull-down fitted |
| NP_DET | P1.09 | Low = numpad attached, pull-up fitted |
| NP_INT | P1.10 | Numpad key interrupt, active low, pull-up fitted |
| NP_EN | P0.07 | Numpad power, high = on, pull-down fitted |
| RESET | P0.18 | Reset button. Set the UICR so this pin is reset (`gpio-as-nreset`) |
| USB D+/D-, VBUS | dedicated pins | Go to the USB board |
| Unused | P0.05, P0.26, P1.11, P1.13, P0.09, P0.10 | Leave alone |

FP_EN and NP_EN must stay low for now.

### Key matrix

- 6 rows x 17 columns, 84 keys, one diode per key. Current flows column -> switch -> diode -> row, so `diode-direction = "col2row"`.
- Columns come from three daisy-chained 74HC595s (`ngpios = <24>`). COL0-7 = first chip QA-QH, COL8-15 = second chip, COL16 = third chip QA. OE is tied low and MR high.
- ZMK's `zmk,gpio-595` driver sends the lowest byte to the first chip in the chain, most significant bit first, so `&shifter N` should equal COL N. Confirm this in `gpio_595.c`.
- The latch is the SPI chip select, active low. The rising edge at the end of a transfer latches the outputs.
- The screen shares SCK/MOSI. Screen traffic shifts junk into the 595s, but they don't show it because the latch doesn't move. Keep the latch idle-high.
- ZMK's docs example uses 200 kHz SPI, which is too slow for 3 chained chips. Start around 4 MHz, calculate the full scan time, and tell me the number. Also work out how long a screen refresh blocks scanning.
- Rows must wake the chip from sleep (`wakeup-source`). Make sure all columns are held high while sleeping.
- Don't use an SPI and an I2C instance that share the same nRF peripheral (for example spi0 and i2c0).

### LED driver

- IS31FL3737B at I2C address **0x50** (ADDR to GND). ISET resistor 20k. INTB not connected.
- 84 white LEDs. **CS pins feed the anode, SW pins sink the cathode.** SW1-SW7 and CS1-CS12 are used.
- PWM register address, as used by QMK's `is31fl3737` driver: `(SW-1)*0x10 + offset`, where offset is 0-5 for CS1-CS6 and **8-13 for CS7-CS12** (there's a gap). Confirm this against the IS31FL3737B datasheet.
- Zephyr has a driver for the related IS31FL3733 (16 columns, no gap). Use it as a starting point, don't use it unchanged. ZMK has no built-in per-key lighting for this chip.

### Other I2C device

- VEML7700 ambient light sensor at **0x10**. Check whether this ZMK's Zephyr version includes its driver.

### Screen

- nice!view module in a 5-pin socket (Sharp memory LCD, 160 x 68). ZMK has a `nice_view` shield that expects an SPI node labelled `nice_view_spi`. Give it a `cs-gpios` list where index 0 is the screen and index 1 is the shift registers, and set each child's `reg` to match.

### Key and LED table

Format: `key=column/SW.CS`. Example: `Esc=0/1.1` is column 0, LED on SW1 and CS1. Generate code from the CSV with a script instead of retyping this.

```
ROW0: Esc=0/1.1 F1=2/1.2 F2=3/1.3 F3=4/1.4 F4=5/1.5 F5=6/1.6 F6=7/1.7 F7=8/1.8 F8=9/1.9 F9=11/1.10 F10=12/1.11 F11=13/1.12 F12=14/2.1
ROW1: Grave=0/2.2 1=1/2.3 2=2/2.4 3=3/2.5 4=4/2.6 5=5/2.7 6=6/2.8 7=7/2.9 8=8/2.10 9=9/2.11 0=10/2.12 Minus=11/3.1 Equal=12/3.2 Backspace=13/3.3 Insert=14/3.4 Home=15/3.5 PgUp=16/3.6
ROW2: Tab=0/3.7 Q=1/3.8 W=2/3.9 E=3/3.10 R=4/3.11 T=5/3.12 Y=6/4.1 U=7/4.2 I=8/4.3 O=9/4.4 P=10/4.5 LBracket=11/4.6 RBracket=12/4.7 Backslash=13/4.8 Delete=14/4.9 End=15/4.10 PgDn=16/4.11
ROW3: Caps=0/4.12 A=2/5.1 S=3/5.2 D=4/5.3 F=5/5.4 G=6/5.5 H=7/5.6 J=8/5.7 K=9/5.8 L=10/5.9 Semicolon=11/5.10 Quote=12/5.11 Enter=13/5.12
ROW4: LShift=1/6.1 Z=2/6.2 X=3/6.3 C=4/6.4 V=5/6.5 B=6/6.6 N=7/6.7 M=8/6.8 Comma=9/6.9 Period=10/6.10 Slash=11/6.11 RShift=13/6.12 Up=15/7.1
ROW5: LCtrl=0/7.2 LFn=1/7.3 LAlt_Cmd=3/7.4 Space=6/7.5 RAlt_Opt=10/7.6 RFn=11/7.7 Menu=12/7.8 RCtrl=13/7.9 Left=14/7.10 Down=15/7.11 Right=16/7.12
```

## Firmware base

- **ZMK**, `main` branch, pinned to an exact commit in `west.yml`. It was on **Zephyr 4.1** at commit `603bc3c` (6 Dec 2026). Zephyr 4.1 uses the new board format: `board.yml`, `Kconfig.<board>`, `<board>_nrf52840_zmk.dts`, and builds with `-b kb84//zmk`.
- Make KB84 a **board**, not a shield. The in-tree `nice60` board is a good current example of an nRF52840 keyboard with a col2row matrix. Don't copy its DC/DC setting or its UF2 bootloader flash layout.
- Put everything in its own project folder, `kb84-firmware`, laid out as a ZMK config plus Zephyr module, with a GitHub Actions build as well as a local Mac build.
- **Flash layout:** start with no bootloader. The app sits at address 0x0 and is flashed over SWD, with a settings partition at the end of flash. Keep the layout in one file so a UF2 bootloader can be added when the USB board exists.

## Keymap

**Bottom row:** LCtrl, Fn, Alt, Space, Alt, Fn, Menu, RCtrl, Left, Down, Right. There are no Windows keys. Every other key is a standard US layout.

| Physical key | Windows layer | Mac layer |
|---|---|---|
| Left Alt | Left Alt | Left GUI (Command) |
| Right Alt | Right Alt | Right Alt (Option) |
| Fn + Left Alt | Left GUI (Win) | Left Alt (Option) |

Both Fn keys open the Fn layer:

| Combo | Does |
|---|---|
| Fn+1 to Fn+5 | Select Bluetooth slot 1 to 5 |
| Fn+Backspace, held 2 s | Clear the current Bluetooth slot |
| Fn+M / Fn+W | Mac mode / Windows mode |
| Fn+Ins / Home / PgUp | PrtSc / Scroll Lock / Pause |
| Fn+Up / Fn+Down | Backlight brighter / dimmer |
| Fn+Space | Backlight on / off |
| Fn+L | Auto-brightness on / off |

Mac/Windows mode must be remembered separately for each Bluetooth slot after a restart. If ZMK can't do that directly, write a small custom behavior and explain it.

## Milestones

**0. Setup.** Install tools, create the project, pin ZMK, and build an existing board (`nice60//zmk`) to prove the toolchain works.

**1. Bring-up test firmware.** A separate small Zephyr app that uses the same board files and logs over SEGGER RTT. It should:
- print the chip ID, reset reason and 3.3 V supply reading
- scan I2C and say whether 0x50 and 0x10 were found
- print battery voltage and charging state
- print the name, row and column of any key pressed, and warn about stuck keys
- advertise on Bluetooth as "KB84 TEST"
- have an LED test that lights one LED at a time at low current, off by default

I don't have switches yet, so I'll press "keys" by touching tweezers across a switch's two solder pads.

**2. Main keyboard firmware.** Matrix, keymap, Bluetooth, battery level and deep sleep. Include a script that checks the matrix map, key names and LED map against the CSV and fails if any of the 84 keys is wrong, missing or duplicated. Run it in CI.

**3. Backlight.** An IS31FL3737B driver, connected to brightness keys. Limit global current to a low value at first and make it one setting I can raise. Use the chip's de-ghost settings. Turn off after 45 s idle and in sleep, and reduce below 20% battery. If the chip doesn't answer, log it and carry on.

**4. Screen and light sensor.** Show battery, charging, Bluetooth slot, Mac/Windows and Caps Lock. Auto-brightness: read the sensor every 5 s with smoothing. Dark = 40%, indoor = 15%, daylight = off. Both must be optional at runtime, because the screen may be unplugged.

**5. Flashing and test guide.** Write `BRINGUP.md`, a step-by-step guide for board day. My programmer is a **Raspberry Pi Pico 2 W** running Raspberry Pi's `debugprobe` firmware, with OpenOCD or pyOCD. Check which debugprobe build suits the Pico 2 W and what pins it uses. The keyboard's SWD header is: 1 = 3V3, 2 = SWDIO, 3 = SWDCLK, 4 = RESET, 5 = GND. The guide must include:
- power the keyboard from its own supply and **leave header pin 1 unconnected** to the Pico
- how to connect, how to recover a read-protected chip (this erases it), flash, and view RTT logs
- a pass/fail table for each test, with what to check if it fails

## Later: do not start yet

- **USB board:** USB keyboard mode, UF2 bootloader, and automatic Mac/Windows detection.
- **Magnetic numpad:** when NP_DET goes low, turn on NP_EN. TCA9555 at 0x20 (rows on P00-P04, columns on P10-P13, LED enable on P17) and a second IS31FL3737B at 0x5F.
- **Fingerprint (Grow R503):** on a match while Fn is held, type a stored password. This needs a security review first. Never put a real password in code, logs, commits or this chat.
- **2.4 GHz dongle**, chosen by the MODE switch at boot. LED configuration web app. ZMK Studio.

## Never do

- Don't turn on read-out protection (APPROTECT) during development.
- Don't drive the I2C, charger or numpad pins in ways the table doesn't list.
- Don't hide build warnings or skip a failing check to finish a milestone.

Begin with the plan for Milestones 0 and 1.
