# EVM Graphics Skill

Create hardware setup GIFs and boot-mode DIP switch instructions that match a real evaluation board. Setup animations use a verified overhead photograph, editable SVG motion and sampled LED states.

## Use the skill

Copy [the evm-graphics folder](skills/evm-graphics) into the skills directory your AI agent reads, or give it the path to [SKILL.md](skills/evm-graphics/SKILL.md). Keep the scripts and assets alongside the instructions. An agent can use the included TMDS62LEVM project as a starting point for another board.

> Use the evm-graphics skill to make a USB serial setup GIF for my EVM. Match the connector designators to this revision’s schematic. Show the powered USB-C plug seating and the expected indicator lights. Deliver the editable scene, GIF and final poster.

## Boot-mode DIP switch instructions

Generate guide-style switch diagrams and ON/OFF checklists with the bank sizes, markings and orientations of the selected board revision.

![SK-AM62 Rev E2 microSD boot and No Boot switch settings](examples/sk-am62-e2-boot-modes.svg)

Run this from the repository root with Python 3.11 or later to generate the SK-AM62 Rev E2 microSD and No Boot examples.

```sh
skill=skills/evm-graphics
python3 "$skill/scripts/render_boot_switches.py" "$skill/assets/sk-am62-e2/boot-switches.json" --output rendered/boot-switches --sheet
```

The TMDS62LEVM example has a [full switch reference](examples/tmds62levm-microsd-boot.svg) and a [primary/backup selector view](examples/tmds62levm-microsd-selectors.svg). To add UART backup to the SDK’s microSD preset, turn ON SW2.3 and SW2.4. [Switch changes from the SDK preset](examples/tmds62levm-add-uart-backup.svg)

```sh
python3 "$skill/scripts/render_boot_switches.py" "$skill/assets/tmds62levm/boot-switches.json" \
  --output rendered/boot-switches --only microsd-uart
```

See the [boot-mode workflow](skills/evm-graphics/references/boot-switches.md) for sources, board views and how to define another layout.

## Real TMDS62LEVM examples

These are the animations from the Texas Instruments Out of Box Installer board guide. The upper USB-C socket, J17, is the power input used in all four sequences. The gallery images play once. [TOBI project](https://github.com/TexasInstruments/TOBI) · [board artwork, dimensions and hardware references](skills/evm-graphics/assets/tmds62levm/SOURCES.md)

### Apply power and check the LEDs

The overview and enlarged socket show the same plug entering J17. LD8 lights as power arrives, followed by LD5 after negotiation and LD6 for board power good. LD9 blinks once Linux enables the heartbeat. Its cadence is illustrative.

![A powered cable seats in J17. LD8, LD5 and LD6 light in sequence and stay on while LD9 blinks.](examples/tmds62levm-led-check.gif)

### Connect Ethernet and power

Connect Ethernet to the lower RJ45 socket, J9, then plug the powered USB-C cable into J17.

![A blue Ethernet plug enters J9 on the right. A USB-C power lead enters J17 on the left and the board LEDs light.](examples/tmds62levm-connections.gif)

### Use an HDMI display and keyboard

Connect the display to HDMI J13 and the keyboard to USB-A J15, then power the board.

![An HDMI plug enters J13 on the left, a keyboard connects to J15 on the right, and a powered cable enters J17.](examples/tmds62levm-hdmi-keyboard.gif)

### Use a USB serial console

Connect a data cable to J7 UART. Open the first FTDI channel with 115200 baud, 8 data bits, no parity, one stop bit and flow control off. The powered J17 cable goes in last.

![The host data cable enters J7 UART, the serial settings appear, then J17 power is connected and the LEDs light.](examples/tmds62levm-usb-serial.gif)

## Reproduce the examples

From a clone of this repository, use Python 3.11 or later. The project bundles the original source photograph, indicator symbols and editable scenes. Installing the dependencies and Chromium requires network access. Rendering uses local assets.

```sh
python3 -m venv .venv
. .venv/bin/activate
skill=skills/evm-graphics
python -m pip install -r "$skill/scripts/requirements.txt"
python -m playwright install chromium
python "$skill/scripts/render.py" "$skill/assets/tmds62levm/scenes.json" --output rendered
```

The command writes four 1000 × 640 GIFs at 25 fps, their final-frame PNG posters and a static J19 power detail. To render only the troubleshooting animation, add `--only led-check`. For an existing Chromium installation, pass `--chrome /path/to/chromium`.

To inspect the encoded GIF before and after the powered plug seats, extract a filmstrip of the J17 close-up:

```sh
python "$skill/scripts/filmstrip.py" rendered/tmds62levm-led-check.gif \
  --at 0 1.4 2.64 2.8 3.8 --crop 500 75 785 245 --output rendered/j17-inspection.png
```

The [skill instructions](skills/evm-graphics/SKILL.md) explain how to calibrate a different photograph, prepare its manifest, register hardware callouts and validate a moving connector or small blinking LED.

## Credits

The board photograph is from the [Texas Instruments TMDS62LEVM product gallery](https://www.ti.com/tool/TMDS62LEVM). The example scenes, gallery GIFs and the basis for the renderer’s encoder come from [Texas Instruments TOBI](https://github.com/TexasInstruments/TOBI), with its [upstream license](skills/evm-graphics/assets/tmds62levm/TOBI-LICENSE) preserved alongside the imported material. See also the [repository license](LICENSE).
