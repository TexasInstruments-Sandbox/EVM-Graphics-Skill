# EVM Graphics Skill

Create hardware setup GIFs, boot-mode DIP switch instructions and terminal screens for evaluation-board guides. Render pasted commands or console logs as a still or a typing animation.

## Use the skill

Copy [the evm-graphics folder](skills/evm-graphics) into the skills directory your AI agent reads, or give it the path to [SKILL.md](skills/evm-graphics/SKILL.md). Keep the scripts and assets alongside the instructions. An agent can use the included TMDS62LEVM project as a starting point for another board.

> Use the evm-graphics skill to make a USB serial setup GIF for my EVM. Match the connector designators to this revision’s schematic. Show the powered USB-C plug seating and the expected indicator lights. Deliver the editable scene, GIF and final poster.

## Terminal screens

Paste a transcript into a text file, including its prompts and output. This command creates an editable SVG with Python 3.11 or later and the standard library.

```sh
python3 skills/evm-graphics/scripts/render_terminal.py transcript.txt \
  --title 'Serial console' --output rendered/console.svg
```

Add `--animate --cursor blink` for typed commands, or use `--format commands` if you have only command lines. For paired consoles, supply a title and rows for each pane. [Input formats and options](skills/evm-graphics/references/terminal.md)

![Simulated TMDS62LEVM Linux serial console and Zephyr log side by side](examples/tmds62levm-terminal.svg)

[Play the typing animation](examples/tmds62levm-terminal-typing.gif) · [Animated SVG](examples/tmds62levm-terminal-typing.svg) · [Editable session](skills/evm-graphics/assets/tmds62levm/terminal-session.json)

## Boot-mode DIP switch instructions

Generate editable SVG diagrams and Markdown ON/OFF checklists. Each diagram preserves the board revision’s bank sizes, switch order, package orientation and printed `ON` markings.

On the TMDS62LEVM, microSD is the primary boot device. **SW3.1 OFF, SW2.4 ON and SW2.3 ON** encode `011`, which tells the boot ROM to try UART if microSD boot fails. [TI boot selection tables](https://www.ti.com/lit/ug/sprujg8b/sprujg8b.pdf#page=12)

| Full switch reference | Primary and backup switches |
| --- | --- |
| ![All 16 TMDS62LEVM switches and their functions](examples/tmds62levm-microsd-boot.svg) | ![Only SW2.3 and SW2.4 highlighted toward ON](examples/tmds62levm-add-uart-backup.svg) |
| Shows what each switch does and how to set it. | From [TI’s microSD preset with backup disabled](https://software-dl.ti.com/zephyr-sdk/esd/AM62L/01_00_00_02/exports/ti-zephyr/am62l/getting_started/am62l/board_setup.html#sd-card-boot-mode), power off and turn **SW2.3 and SW2.4 ON**. Gray switches stay in place. |

Run from the repository root with Python 3.11 or later. The first command renders the full reference and [all seven primary/backup selector positions](examples/tmds62levm-microsd-selectors.svg). The second shows only the selector positions that change from the named preset.

```sh
skill=skills/evm-graphics
board="$skill/assets/tmds62levm/boot-switches.json"
python3 "$skill/scripts/render_boot_switches.py" "$board" \
  --output rendered/boot-switches --only microsd-uart
python3 "$skill/scripts/render_boot_switches.py" "$board" \
  --output rendered/boot-switches --only microsd-uart --view selectors --from-mode microsd-no-backup
```

Use `--sheet` to stack presets in one diagram, as in the [SK-AM62 Rev E2 microSD and No Boot example](examples/sk-am62-e2-boot-modes.svg). The [boot-mode workflow](skills/evm-graphics/references/boot-switches.md) covers source verification and adding a board layout.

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
