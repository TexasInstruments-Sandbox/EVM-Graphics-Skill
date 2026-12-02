---
name: evm-graphics
description: Create evaluation-board setup GIFs, LED illustrations, boot-mode switch diagrams, and static or animated terminal screenshots from supplied commands and transcripts.
---

# EVM graphics

For terminal screens, use the [terminal renderer](references/terminal.md). Preserve the supplied prompts, output, spacing and line breaks. Use one pane for a session or two for paired consoles. Label simulated output as such. Add typing or a blinking cursor when requested.

For boot-mode settings, follow the [boot-mode switch workflow](references/boot-switches.md). Use the guide’s switch artwork, center the switch wells within each housing, and align bold horizontal bank names above each row. Keep package markings in their board orientation. In the full view, identify the function of every switch. In the selector view, show the primary and backup selections, including any selector split across banks. When a starting preset is known, show the switch changes from that preset.

For photo-based setup and diagnostics, deliver an editable scene, a single-play GIF and a labeled final-frame PNG. If the task calls for a static detail, set its duration to zero to export only the PNG.

1. **Identify the hardware.** Record the exact board, PCB revision, orientation and intended software state. Obtain a clear overhead photograph with a known source. Cross-check connector types and designators, switch orientation and LED nets against the matching schematic, assembly drawing and user guide. Check the running software or its configuration before identifying a software-controlled heartbeat. If revisions or sources disagree, use the evidence for the photographed revision and record how you resolved the difference.
2. **Register the drawing to the photo.** Measure socket mouths, overlay centers and switch positions in the original image’s pixel coordinates, including transparent margins. Keep a record of the source URL, dimensions, SHA-256 and measured locations. Match an annotated or powered-board reference using several fixed landmarks. A cropped or rotated photo needs its own coordinate transform.
3. **Author the motion.** Use a fixed SVG canvas with an opaque background and a stable overhead photograph. Place connector drawings behind the transparent photo so the plug tip enters the socket and the shoulder stops at the housing. With an opaque image, place a clipped copy of the real socket over the tip. Use the same board group for the overview and magnified insets. Leave enough room on the insertion side to see the cable move before contact. For switches, label the printed position and ON direction and show the board in its required power state.
4. **Time the physical events.** Budget time for moving, seating and observing. For a powered cable, the input LED starts at the physical seating frame. Show negotiated power, power good and a software heartbeat only under the corresponding conditions. Use explicit SMIL timestamps for events that drive subsequent visible changes. Check screenshots taken by seeking directly to critical times: a dependent animation can work in live playback yet fail in sampled frames. State when a blink cadence is illustrative. A meaningful final frame should stand on its own as the poster.
5. **Render and inspect the exported GIF.** Use [the renderer](scripts/render.py) and the project format below. Check an early, intermediate, seated and final frame in the decoded GIF. Watch the real-size loop once, then inspect it at the intended documentation width. Small emitters can turn gray during palette reduction even if the SVG and poster are correct. Check the same LED in an off and an on phase. Review the caption against any actual change in the picture. Provide meaningful alt text and offer playback alongside the poster when integrating in a guide.

## Render a scene project

Install Python 3.11+, [the pinned dependencies](scripts/requirements.txt) and a Chromium browser in your working environment. From this skill folder:

```sh
python -m pip install -r scripts/requirements.txt
python -m playwright install chromium
python scripts/render.py assets/tmds62levm/scenes.json --only led-check --output rendered
python scripts/filmstrip.py rendered/tmds62levm-led-check.gif \
  --at 0 1.4 2.64 2.8 3.8 6.7 7.48 11.96 --output rendered/inspection.png
```

Pass `--chrome /path/to/chromium` to use a local browser. Omit `--only` to render every scene. The renderer checks the source-asset digests, serves the listed local files in memory and samples SVG time at the configured frame rate. It verifies the encoded duration, canvas and one-shot playback. The filmstrip utility accepts an optional `--crop LEFT TOP RIGHT BOTTOM` in output pixels.

For a new board, keep its SVGs and assets together and write a manifest based on the [working example](assets/tmds62levm/scenes.json). Each scene maps a short key to `svg` and `seconds`. Set an integer SVG width and height and an explicit viewBox. Paths are relative to the manifest. List every dependent image or external symbol file in `assets` with its SHA-256 and place each scene SVG alongside the manifest. Pick an FPS that divides 100, so the GIF frame delays fit centiseconds. At 25 FPS, use multiples of 0.04 seconds for frame-exact events. The SVG and manifest should cover the final instructional hold.

The optional `accent_channel` reserves part of the palette for small bright red, green or blue features, using their colors in the final frame. For other indicator colors or a state visible only mid-sequence, sample the relevant lit area and frame when building the palette. Check the exported pixels again. See [the TMDS62LEVM sources and calibration](assets/tmds62levm/SOURCES.md) for a complete example of locating connectors and verifying LEDs.
