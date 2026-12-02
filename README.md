# Sitara Graphics Skills

Create graphics for Texas Instruments Sitara board guides, software demos, and videos. Each skill comes with its own instructions and reference assets.

<a name="boot-mode-dip-switch-instructions"></a>

| Hardware | Software | Web |
| --- | --- | --- |
| [![TMDS62LEVM boot switches](examples/tmds62levm-add-uart-backup.svg)](examples/hardware/) | [![Linux and Zephyr consoles](examples/software/tmds62levm-terminal.svg)](examples/software/) | [![Sitara demo thumbnail](skills/sitara-thumbnail-generator/assets/reference.png)](examples/web/) |
| **[EVM graphics](skills/evm-graphics/SKILL.md)** draws boot switches, connectors, and LED states for a specific board revision. | **[Terminal graphics](skills/terminal-graphics/SKILL.md)** turns a transcript into a still or a typing animation, with one or two consoles. | **[Sitara Thumbnail Generator](skills/sitara-thumbnail-generator/SKILL.md)** turns a video still and exact headline into a branded 1280 × 720 YouTube thumbnail. |
| [Boot switches](examples/hardware/README.md#boot-mode-dip-switch-instructions) · [Setup animations](examples/hardware/README.md#tmds62levm-setup-animations) | [Terminal examples](examples/software/) · [Play the animation](examples/software/tmds62levm-terminal-typing.gif) | [Thumbnail gallery](examples/web/) · [Reusable prompt](skills/sitara-thumbnail-generator/references/prompt-template.txt) |

## Use a skill

Copy the individual folder from `skills/` into your agent’s skills directory, or point your agent to the folder’s `SKILL.md`. Keep the scripts, assets, and references together. The hardware and terminal galleries include commands you can run yourself. The thumbnail generator uses an image editor or generator that accepts reference images.
