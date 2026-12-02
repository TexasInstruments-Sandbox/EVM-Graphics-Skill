# Boot-mode DIP switch instructions

## Establish the board view and settings

- Identify the EVM orderable part number, PCB revision and assembly variant where relevant. Use a clear top-side photograph or assembly view for physical evidence and the matching EVM user guide or schematic for boot settings. Record the source and a connector or PCB edge that lets a reader align the diagram with the board.
- In that view, record each bank's center and angle, its local printed order, the side toward which its actuators move for ON, and the locations of the case markings. Use bold, horizontal SW headings centered above each bank on a shared baseline. Include external PCB legends only when the requested view needs them. Keep relative bank placement, spacing and rotation in the same coordinate system.
- Enter the desired physical ON or OFF for every printed position, including reserved positions with documented settings. If the source is an electrical bit table, establish each printed position's BOOTMODE bit and the board's switch-to-logic polarity before converting it. Specify the order when reading a bit string. Use the local printed labels as keys even when the same labels appear in other banks.
- Resolve source conflicts against the exact PCB and preset. If a photo or drawing leaves the ON mark, numbering, bank identity or settings unclear, ask for the missing evidence or identify the unresolved item before issuing actionable settings. Use cropped close-ups or an annotated orientation view when identical banks would otherwise be hard to locate.

## Enter the layout and modes

Copy the [SK-AM62 Rev E2 manifest](../assets/sk-am62-e2/boot-switches.json) as a starting point. Use the guide illustration's view when reproducing a guide figure. For instructions aligned to a board photograph, measure the layout against that photograph.

| Field | Contents |
| --- | --- |
| `board`, `revision`, `view` | Exact board and revision, plus the viewing direction and a visible orientation landmark. |
| `sources` | Array of objects with `label` and an optional `url`. Name supplied attachments and link public layout and mode sources to the relevant page, figure or table where possible. |
| `banks` | Array of switch packages in the order you want them listed in the written instructions. Each has a unique `id`, center `x` and `y` in a common drawing coordinate system, and `rotation` in clockwise degrees. +x points right and +y points down. The plot is fitted to the bank positions. |
| Bank `positions` | Array of printed position labels, as strings, read left to right **before** applying the bank rotation. Length determines the number of actuators. Use the actual order. For example, in a portrait bank that reads 4, 3, 2, 1 from top to bottom, use `rotation: 90` and `positions: ["4", "3", "2", "1"]` if its local top edge faces right. |
| Bank `on_edge`, `number_edge` | The package's local `top` or `bottom` ON edge, and optionally the edge where its number labels appear. The number edge defaults to the edge opposite ON. Both edges rotate with the package. |
| Bank `markings` | Array of case text objects with `text`, `x`, `y` and optional clockwise `rotation`. Measure in pixels from the package center. The face is `40 × number of positions + 32` pixels wide. Set bank `height` to match the housing (202 px for the illustrated eight-position part, default 156 px). Include the observed `ON` marking on the ON edge. Add other identification marks that help the reader align the diagram. |
| Bank `refdes` | Omit for the standard horizontal heading. To reproduce the physical PCB designator, specify its location. Supply absolute view `x`, `y`, and optional clockwise `rotation`. An illustration may instead carry the designator as a local marking if that is how the chosen source labels the bank. |
| Bank `silkscreen` | Optional PCB markings for a physical silkscreen view. Omit BMODE legends in standard instructions. Use the markings format with absolute view coordinates. |
| Bank `bits` | Optional map from printed label to BOOTMODE bit label. This records electrical correspondence for display. |
| Mode `fields` | Group contiguous printed positions by function with `positions`, `label` and `value`. Cover every switch for a full reference, including reserved positions. Set `role` to `primary` or `backup` on each segment of a device selector. Clock, port and media settings normally appear only in the full view. |
| Mode `selector_note` | Optional short explanation shared by the reference and selector diagrams. For a selector split over banks, give the combined code in documented bit order, identify its physical switches and state when ROM uses the selected backup. |
| `modes` | Array of `id`, `title`, `settings` and optional `notes`. Use a lowercase filename slug for the ID. Under `settings`, map each bank ID to its printed labels and explicit `"ON"` or `"OFF"` states. Use `notes` for verified configuration details and board-specific power or reset instructions. |

Allow clearance for package labels from neighboring banks. To scale a measured layout into the drawing, choose one scale for bank centers and review the resulting diagram against the same landmarks in the reference. Use a 180° rotation for a bank that is physically upside down so that its markings and actuators turn together.

## Render and check

Run this command from the skill folder with Python 3.11 or later.

```sh
python3 scripts/render_boot_switches.py assets/sk-am62-e2/boot-switches.json --output rendered/boot-switches
```

Use `--only MODE` for one preset and `--sheet` to align multiple presets in one SVG. Export the edited SVG at documentation width when a PNG is needed.

- **Full reference** (`--view full`) shows every actuator setting and its documented function.
- **Primary and backup** (`--view selectors`) keeps the same housings and printed positions and shows states only for the device selectors. With `--only TARGET --from-mode START`, it shows only selector positions that differ between the two presets. Use this comparison when giving someone a list of switches to move.

The default `--view both` generates the full reference and, for presets with selector roles, a companion `*_selectors.svg` and checklist. A known source preset is required to claim that a physical switch needs to move.

1. Open the exported diagram at documentation width. Align its view to the physical reference. Check bank order, printed identifiers, the `ON` marks and the first and last number in every bank. Confirm rotated packages and independent silkscreen labels read in the same direction as the source.
2. Starting from the original settings source, compare every actuator to the numbered position in the SVG and the written checklist. An ON actuator must sit toward the physical ON mark in the selected view. Recheck revision, preset, and any backup, clock or power sequencing notes.
3. Deliver the SVG and checklist with their source links. Describe the board orientation and the mode in the guide caption or alt text. Use an overview or a crop when the drawing needs a physical location reference.

## SK-AM62 Rev E2 example

The manifest uses the PCB view with the two blue pushbuttons above the DIP banks. In this view, SW2 is on the left and SW1 is on the right. The switch case markings follow the close-up photo. Horizontal headings identify the banks. [TI quick-start close-up](https://dev.ti.com/tirex/explore/content/tirex-product-tree/processors-devtools_1_00_02/images/am62x/am62x_sk_evm_E2_sdcard_boot_mode.jpg) · [TI Rev E2 design files, schematic sheet 26 and top assembly](https://www.ti.com/lit/zip/SPRR448)

Figure 2-9 labels the BMODE 0–7 bank SW3. The Rev E2 schematic identifies that bank as SW1 and the top assembly identifies SW3 as a pushbutton. The microSD example uses the Figure 2-9 Ethernet backup setting. The No Boot example uses SW1 position 8 ON, as specified by the TRM and MCU+ SDK. The lower panel of Figure 2-9 shows that position OFF, which selects Development Boot with the other positions shown. [TI EVM guide, Figure 2-9](https://www.ti.com/lit/ug/spruj40f/spruj40f.pdf#page=15) · [TI Rev E2 design files](https://www.ti.com/lit/zip/SPRR448) · [TI TRM, Table 5-39](https://www.ti.com/lit/pdf/spruiv7#page=476) · [TI MCU+ SDK No Boot preset](https://software-dl.ti.com/mcu-plus-sdk/esd/AM62X/latest/exports/docs/api_guide_am62x/getting_started/am62x_evm_setup.html#noboot-mode)

## TMDS62LEVM microSD and UART backup

In full-pincount mode SW4.4–7 select the primary boot device. The backup selector crosses the boundary between SW2 and SW3. In descending bit order, SW3.1 is bit 12, SW2.4 is bit 11 and SW2.3 is bit 10. With `011`, ROM tries UART if primary boot fails. [TI AM62L EVM guide, device selection tables](https://www.ti.com/lit/ug/sprujg8b/sprujg8b.pdf#page=11) · [TI UART-backup preset](https://www.ti.com/lit/ug/sprujg8b/sprujg8b.pdf#page=14)

The `microsd-no-backup` baseline uses the SDK's printed SW2/SW3/SW4 position strings and the EVM guide's pin mapping. To move from that preset (`0x0243`) to UART backup (`0x0E43`), turn ON SW2.3 and SW2.4. [TI SDK SD-card preset](https://software-dl.ti.com/zephyr-sdk/esd/AM62L/01_00_00_02/exports/ti-zephyr/am62l/getting_started/am62l/board_setup.html#sd-card-boot-mode)

```sh
python3 scripts/render_boot_switches.py assets/tmds62levm/boot-switches.json \
  --output rendered/boot-switches --view selectors --only microsd-uart --from-mode microsd-no-backup
```
