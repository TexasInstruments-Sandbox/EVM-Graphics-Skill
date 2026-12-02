# Terminal screens

Use `scripts/render_terminal.py` with Python 3.11 or later. It writes a self-contained SVG with selectable text. Commands are displayed literally. Keep a pasted transcript’s values and blank lines, including the padding in ASCII art and process tables.

## Input

- **Transcript:** Pass a UTF-8 file or `-` for stdin. The renderer recognizes shell prompts such as `$ ` and `root@board:~# `, U-Boot’s `=> ` and Zephyr’s `uart:~$ `. Other lines are output.
- **Commands only:** Use `--format commands` for a list without prompts. Each line receives `$ ` or the literal `--prompt` you supply. Include its trailing space. To illustrate a result, supply its output in a transcript.
- **Explicit or paired consoles:** Pass a `.json` file (or `--format json` on stdin). Use one or two panels in left-to-right order. Declare unusual prompts, output beginning with a prompt character, and commandless serial logs explicitly.

```json
{
  "panels": [{
    "title": "Serial console",
    "lines": [
      {"prompt": "# ", "command": "printf 'ready\\n'"},
      {"output": "ready"}
    ]
  }]
}
```

Each row is one line. Use an empty output string for a blank line. Tabs expand to eight-column stops. ANSI foreground colors in output are preserved for common 16-color, 256-color and RGB SGR sequences. For interactive programs such as `htop`, supply the visible text of a single frame. The [two-pane example](../assets/tmds62levm/terminal-session.json) contains excerpts from a simulated Linux and Zephyr session.

## Playback

The default is a complete still with a steady block cursor. Add `--animate` to type command text and reveal each output row as a unit. `--speed 24` sets the typing rate in characters per second. Choose `--cursor none`, `steady` or `blink` independently. Save a still and an animated copy under separate filenames if the guide needs both.

```sh
python3 scripts/render_terminal.py transcript.txt --title 'Serial console' --output terminal.svg
python3 scripts/render_terminal.py assets/tmds62levm/terminal-session.json \
  --animate --cursor blink --output terminal-typing.svg
```

The animated SVG displays the completed transcript for viewers that request reduced motion. For a GIF, pass the SVG to the skill’s [scene renderer](../SKILL.md#render-a-scene-project). The SVG’s `data-duration` gives the time to reveal the transcript in seconds. Allow another second or two in the scene duration to hold the final result.
