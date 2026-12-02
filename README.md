# Sitara Graphics Skills

Create graphics for Texas Instruments Sitara board guides, software demos, and videos. Each skill comes with its own instructions and reference assets.

<a name="boot-mode-dip-switch-instructions"></a>

| Hardware | Software | Web |
| --- | --- | --- |
| [![USB-C power and LED sequence on the TMDS62LEVM](examples/tmds62levm-led-check.gif)](examples/hardware/README.md#apply-power-and-check-the-leds)<br>[![TMDS62LEVM boot switches to enable UART backup](examples/tmds62levm-add-uart-backup.svg)](examples/hardware/README.md#boot-mode-dip-switch-instructions) | [![Linux and Zephyr consoles](examples/software/tmds62levm-terminal.svg)](examples/software/) | [![Sitara demo thumbnail](skills/sitara-thumbnail-generator/assets/reference.png)](examples/web/) |
| **[EVM graphics](skills/evm-graphics/SKILL.md)** draws boot switches, connectors, and LED states for a specific board revision. | **[Terminal graphics](skills/terminal-graphics/SKILL.md)** turns a transcript into a still or a typing animation, with one or two consoles. | **[Sitara Thumbnail Generator](skills/sitara-thumbnail-generator/SKILL.md)** turns a video still and exact headline into a branded 1280 × 720 YouTube thumbnail. |
| [Boot switches](examples/hardware/README.md#boot-mode-dip-switch-instructions) · [Setup animations](examples/hardware/README.md#tmds62levm-setup-animations) | [Terminal examples](examples/software/) · [Play the animation](examples/software/tmds62levm-terminal-typing.gif) | [Thumbnail gallery](examples/web/) · [Reusable prompt](skills/sitara-thumbnail-generator/references/prompt-template.txt) |

## Use a skill

```sh
git clone https://github.com/TexasInstruments-Sandbox/Sitara-Graphics-Skill.git
```

Copy the individual folder from `skills/` into your agent’s skills directory, or point your agent to the folder’s `SKILL.md`. Keep the scripts, assets, and references together. The hardware and terminal galleries include commands you can run yourself. The thumbnail generator uses an image editor or generator that accepts reference images.

## Animated examples

### Connect Ethernet and power

[![An Ethernet cable seats in the lower RJ45 socket on the TMDS62LEVM, followed by USB-C power.](examples/tmds62levm-connections.gif)](examples/tmds62levm-connections.gif?raw=1)

### Connect an HDMI display and keyboard

[![HDMI and USB keyboard cables connect to the TMDS62LEVM before power is applied.](examples/tmds62levm-hdmi-keyboard.gif)](examples/tmds62levm-hdmi-keyboard.gif?raw=1)

### Follow a Linux and Zephyr console session

[![Commands are typed in a simulated Linux terminal beside a Zephyr console showing heartbeat messages.](examples/software/tmds62levm-terminal-typing.gif)](examples/software/tmds62levm-terminal-typing.gif?raw=1)
