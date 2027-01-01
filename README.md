# Custom Mechanical Keyboard PCB (KB84)

KB84 is a custom **84-key wireless TKL mechanical keyboard**, designed in KiCad. The nRF52840 wireless module is soldered straight onto the board, so there is no separate dev board inside.

![Top of the KB84 main board](images/main-board-top.png)

> **Status: work in progress.** The main board is designed and routed, but it hasn't been manufactured or tested yet. The firmware isn't written yet. Please don't order this board until it has been proven to work.

**Jump to:** [Skills I learned](#skills-i-learned) · [Features](#features) · [How it works](#how-it-works) · [Schematic](#schematic) · [PCB layout](#pcb-layout) · [Parts list](#parts-list) · [Files](#whats-in-this-repo) · [Progress](#progress)

## Skills I learned

| Skill | What I did |
|---|---|
| **Hardware requirements and system design** | Defined the product: 84 keys, Bluetooth and USB-C, battery power, per-key backlight and add-on connectors |
| **PCB design verification (KiCad)** | Ran the electrical (ERC) and design rule (DRC) checks in KiCad 10 and followed the results through to 0 errors and 0 unconnected items |
| **Design for manufacturing** | Worked through a board assembly quote using Gerber, BOM and placement files, checking part numbers, stock, cost and substitutes |
| **Digital interfaces (SPI, I2C, GPIO)** | Learned how three shift registers on SPI scan 84 keys with few pins, and how I2C controls the LED driver |
| **Battery and power circuits** | Learned how the charger, power switching and 3.3 V regulator work together to run the board from USB or a battery |
| **Technical documentation** | Published the schematic, layout images, parts list and safety notes so others can review the design |

Claude, an AI assistant, generated the KiCad schematic, layout and case model from my requirements. I directed the design and ran the final checks.

## Features

**On the main board**

- 84 keys in a TKL layout, for soldered Cherry MX switches and PCB-mount stabilizers
- Bluetooth from an nRF52840 module, with a planned 2.4 GHz USB dongle mode
- Rechargeable lithium battery, with charging over USB-C
- White backlight with a separate LED under every key

**Add-ons the main board has connections for**

- Fingerprint sensor that types a stored password when it recognizes you
- nice!view display in the top-right corner
- Light sensor for automatic backlight brightness
- Numpad that attaches magnetically
- Small separate board for the USB-C port, power switch and mode switch (needed for charging and wired use)

**Planned in firmware (ZMK)**

- Automatic Mac and Windows detection, so the bottom row matches the computer
- Alt works as Command on a Mac
- Web app for controlling the backlight

## How it works

```mermaid
flowchart LR
    USB[USB-C board] --> CHG[Charger<br>BQ24079]
    BAT[Lithium battery] <--> CHG
    CHG --> REG[3.3 V regulator<br>RT9080]
    REG --> MCU[Wireless module<br>E73, nRF52840]
    USB <-->|USB data| MCU
    CHG --> LED[LED driver<br>IS31FL3737B]
    MCU -->|I2C| LED --> LEDS[84 white LEDs]
    MCU -->|SPI| SR[3 shift registers<br>74HC595] --> KEYS[84 keys<br>6 rows x 17 columns]
    KEYS --> MCU
    MCU <--> ADD[Add-ons: fingerprint, display,<br>light sensor, numpad]
```

The module doesn't have enough free pins for a full key matrix. Three shift registers drive the 17 columns, so the keys need only 6 row inputs and 3 control lines.

## Schematic

The schematic is split into 7 sheets. Wires join by name, so two labels with the same name are connected. Click a picture to zoom in, or open the [full PDF](KB84_Main/fab/schematic.pdf).

### Wireless module

The nRF52840 module, reset button and programming header.

![Wireless module schematic](images/schematic/mcu.png)

### Power

Battery charging, the 3.3 V supply and the connector to the USB-C board.

![Power schematic](images/schematic/power.png)

### Key matrix

84 switches, each with a diode, and the three shift registers that drive the columns.

![Key matrix schematic](images/schematic/matrix.png)

### Backlight

84 white LEDs and the driver chip that sets the brightness of each one.

![Backlight schematic](images/schematic/leds.png)

### Fingerprint sensor

Connector, plus a switch that cuts the sensor's power to save battery.

![Fingerprint sensor schematic](images/schematic/fingerprint.png)

### Display and light sensor

Socket for the nice!view and the ambient light sensor.

![Display and light sensor schematic](images/schematic/display-sensor.png)

### Numpad port

Connector, static protection and a buffer so the numpad can be attached while the keyboard is on. `J_NP1` shares its symbol with the fingerprint connector, so go by the red net labels, not the pin names inside the box.

![Numpad port schematic](images/schematic/numpad-port.png)

## PCB layout

The board is 353 × 129 mm with 4 layers: signals, ground, 3.3 V, signals. All the surface-mount parts are on the bottom, except the light sensor and its capacitor.

**The board open in KiCad**

![KB84 main board in the KiCad PCB Editor](images/pcb/kicad-pcb-editor.png)

**Finished board, top and bottom**

![Top of the KB84 main board](images/main-board-top.png)
![Bottom of the KB84 main board](images/main-board-bottom.png)

In the wiring pictures, the solid color is ground copper. The bare strip at the top left is left empty on purpose, because metal there would block the wireless antenna.

**Top copper wiring**

![Top copper layer](images/pcb/top-copper.png)

**Bottom copper wiring**, seen through the board from the top

![Bottom copper layer](images/pcb/bottom-copper.png)

## Parts list

These are all the parts on the main board. The same list, without the stabilizers, is in [`BOM.csv`](KB84_Main/fab/BOM.csv). The JLCPCB column links to the exact part. Always check stock before ordering.

### Chips and modules

| Part | What it does | Qty | Label on board | JLCPCB |
|---|---|---|---|---|
| 74HC595D | Shift register, drives the key columns | 3 | U_SR1, U_SR2, U_SR3 | [C5947](https://jlcpcb.com/partdetail/C5947) |
| TPS22918DBVR | Power switch for the fingerprint sensor and numpad | 2 | U_FPSW1, U_NPSW1 | [C131941](https://jlcpcb.com/partdetail/C131941) |
| VEML7700-TT | Light sensor | 1 | U_ALS1 | [C1850416](https://jlcpcb.com/partdetail/C1850416) |
| TPD6E05U06RVZR | Static protection for the numpad port | 1 | U_NPESD1 | – |
| BQ24079RGTR | Battery charger and power switching | 1 | U_CHG1 | [C140287](https://jlcpcb.com/partdetail/C140287) |
| TCA4307DGKR | I2C buffer for the numpad | 1 | U_NPBUF1 | [C880333](https://jlcpcb.com/partdetail/C880333) |
| E73-2G4M08S1C | Wireless module (nRF52840) | 1 | U_MCU1 | [C356849](https://jlcpcb.com/partdetail/C356849) |
| RT9080-33GJ5 | 3.3 V regulator | 1 | U_REG1 | [C841192](https://jlcpcb.com/partdetail/C841192) |
| IS31FL3737B-QFLS4-TR | LED driver | 1 | U_LED1 | [C2940515](https://jlcpcb.com/partdetail/C2940515) |

### Keys and backlight

| Part | What it does | Qty | Label on board | JLCPCB |
|---|---|---|---|---|
| Cherry MX, 5-pin | Cherry MX key switch | 84 | `SW_R0C00` to `SW_R5C16` | – |
| 1N4148W | Diode, one per key | 84 | `D_R0C00` to `D_R5C16` | [C81598](https://jlcpcb.com/partdetail/C81598) |
| XL-3216UWC-FB | White backlight LED, one per key | 84 | `LED_S1C01` to `LED_S7C12` | [C3646935](https://jlcpcb.com/partdetail/C3646935) |
| PCB-mount stabilizers | Four 2u (Backspace, Enter, both Shifts) and one 6.25u (Space) | 5 | ST1 to ST5 | – |

### Connectors and button

| Part | What it does | Qty | Label on board | JLCPCB |
|---|---|---|---|---|
| SM06B-SRSS-TB | Connectors for the fingerprint sensor and numpad | 2 | J_FP1, J_NP1 | [C160405](https://jlcpcb.com/partdetail/C160405) |
| 1×5 pin socket, 2.54 mm | Socket for the display | 1 | J_VIEW1 | – |
| 1×5 pin header, 2.54 mm | Programming header | 1 | J_SWD1 | – |
| S2B-PH-SM4-TB | Battery connector | 1 | J_BAT1 | [C295747](https://jlcpcb.com/partdetail/C295747) |
| SM08B-SRSS-TB | Connector to the USB-C board | 1 | J_USB1 | [C160407](https://jlcpcb.com/partdetail/C160407) |
| TS-1187A-B-A-B | Reset button | 1 | SW_RST1 | [C318884](https://jlcpcb.com/partdetail/C318884) |

### Resistors

| Value | Size | Qty | Label on board | JLCPCB |
|---|---|---|---|---|
| 2 kΩ | 0402 | 4 | R1, R2, R10, R11 | [C4109](https://jlcpcb.com/partdetail/C4109) |
| 4.7 kΩ | 0402 | 2 | R17, R18 | [C25900](https://jlcpcb.com/partdetail/C25900) |
| 10 kΩ | 0402 | 1 | R4 | [C25744](https://jlcpcb.com/partdetail/C25744) |
| 20 kΩ | 0402 | 1 | R9 | [C25765](https://jlcpcb.com/partdetail/C25765) |
| 68 kΩ | 0402 | 1 | R3 | [C36871](https://jlcpcb.com/partdetail/C36871) |
| 100 kΩ | 0402 | 10 | R5, R6, R12, R13, R14, R15, R16, R19, R20, R21 | [C25741](https://jlcpcb.com/partdetail/C25741) |
| 1 MΩ | 0402 | 2 | R7, R8 | [C26083](https://jlcpcb.com/partdetail/C26083) |

### Capacitors

| Value | Size | Qty | Label on board | JLCPCB |
|---|---|---|---|---|
| 1 nF | 0402 | 1 | C25 | [C1523](https://jlcpcb.com/partdetail/C1523) |
| 100 nF | 0402 | 12 | C8, C10, C11, C12, C13, C14, C15, C16, C18, C20, C21, C22 | [C1525](https://jlcpcb.com/partdetail/C1525) |
| 1 µF | 0402 | 6 | C1, C4, C5, C19, C23, C24 | [C52923](https://jlcpcb.com/partdetail/C52923) |
| 4.7 µF | 0603 | 3 | C2, C3, C9 | [C19666](https://jlcpcb.com/partdetail/C19666) |
| 10 µF | 0603 | 3 | C6, C7, C17 | [C19702](https://jlcpcb.com/partdetail/C19702) |

## What's in this repo

| Path | Contents |
|---|---|
| [`KB84_Main/`](KB84_Main) | KiCad project: schematic, board, symbols and footprints |
| [`KB84_Main/fab/schematic.pdf`](KB84_Main/fab/schematic.pdf) | Schematic you can read without KiCad |
| [`KB84_Main/fab/`](KB84_Main/fab) | Gerbers, parts lists (BOM) and placement files (CPL) |
| [`paper_fit_check_1to1.pdf`](KB84_Main/fab/paper_fit_check_1to1.pdf) | Full-size paper print for checking that parts fit |
| [`firmware/KB84_firmware_prompt.md`](firmware/KB84_firmware_prompt.md) | Firmware brief for Claude Code: pin map, key and LED table, keymap and milestones. No firmware code yet |
| [`case/`](case) | 3D case: STEP, print files and switch plate |

The `_first_test` parts list and placement file leave out most of the add-on parts, for testing the main board by itself.

To open the design, use KiCad 7 or newer and open `KB84_Main/KB84_Main.kicad_pro`.

## Firmware development

The firmware is being developed in **VS Code** with **Claude Code**, Anthropic's AI coding tool. It will be based on [ZMK](https://zmk.dev), an open-source wireless keyboard firmware.

Claude Code works from [`firmware/KB84_firmware_prompt.md`](firmware/KB84_firmware_prompt.md), which describes the hardware, pin map, key and LED layout, shortcuts and milestones. The main board comes first. The USB board, numpad, fingerprint sensor and 2.4 GHz dongle come later.

### How the tools are used

| Tool | Job |
|---|---|
| **VS Code** | The editor: holds the project files, shows each code change, and has the terminal for building and flashing |
| **Claude Code** | Runs inside VS Code: reads the prompt and the board data, writes the code, runs builds and fixes errors |
| **ZMK** | The keyboard firmware that the KB84 code is built on |
| **Raspberry Pi Pico 2 W** | The programmer that loads the firmware onto the keyboard |

The plan for each milestone:

1. **Plan:** Claude Code reads the prompt and proposes a plan. Matthew reviews it before any code is written.
2. **Write:** Claude Code writes the code, and the changes are reviewed in VS Code.
3. **Build and check:** Claude Code compiles the firmware and runs a script that compares all 84 keys and LEDs with the PCB's own data.
4. **Flash and test:** Matthew loads it onto the real board and tests it.
5. **Fix:** test results and logs go back to Claude Code, and the steps repeat until the milestone works.

Steps 1 to 3 can be done before the board arrives. Steps 4 and 5 need the real board.

No firmware code has been published yet, and nothing has been tested on hardware.

## Case (first version)

![KB84 case: front, back and exploded view](case/KB84_Case_preview.png)

A 3D-printable, gasket-mounted case built around the real board files. It measures 375 x 177 mm, is 21 mm tall at the front and 36.5 mm at the back, and tilts 5 degrees. It has openings for USB-C, both slide switches, the screen, a fingerprint sensor and the programming header.

| File | Use |
|---|---|
| [`KB84_Case.step`](case/KB84_Case.step) | Editable case parts for Fusion 360 or other CAD programs |
| [`KB84_Full_Assembly_Reference.step`](case/KB84_Full_Assembly_Reference.step) | The same case with simplified boards, switches, keycaps and battery inside |
| `Print_*.stl` | Print files. The case is split into 4 pieces for a 220 x 220 mm bed, plus a plug for the sensor hole |
| [`Switch_Plate_1.5mm.dxf`](case/Switch_Plate_1.5mm.dxf) | Switch plate to cut from 1.5 mm FR4 or polycarbonate |
| [`case_source.py`](case/case_source.py) | CadQuery script that generates the model |

Hardware: 12 M3 x 10 screws, 12 M3 heat-set inserts, 2 M2 screws and 3 mm foam strips. Use plastic, not metal, so Bluetooth isn't blocked.

> **Not test-fitted yet.** It passed collision checks in CAD, but the connectors, battery and screen are modelled as simple blocks. Measure the real boards before printing. There is no numpad connector in this version.

## Progress

- [x] Main board schematic
- [x] Main board layout and routing
- [x] Electrical (ERC) and design rule (DRC) checks in KiCad 10: 0 errors, 0 unconnected
- [ ] Order and test the main board
- [ ] USB-C board, numpad and numpad port
- [ ] ZMK firmware (VS Code + Claude Code)
- [ ] Case (first 3D model done, not printed or test-fitted)
- [ ] Backlight web app

## Safety

Lithium battery plugs aren't all wired the same way. On `J_BAT1`, pin 1 is **positive**. Check your battery with a multimeter before plugging it in.
