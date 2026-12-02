# Software examples

## Terminal screens

Save the prompts and output in `transcript.txt`. Run this from the repository root with Python 3.11 or later to create an editable SVG.

```sh
python3 skills/terminal-graphics/scripts/render_terminal.py transcript.txt \
  --title 'Serial console' --output rendered/console.svg
```

Add `--animate --cursor blink` for typed commands, or use `--format commands` if you have only command lines. For paired consoles, supply a title and rows for each pane. [Input formats and options](../../skills/terminal-graphics/references/terminal.md)

![Simulated TMDS62LEVM Linux serial console and Zephyr log side by side](tmds62levm-terminal.svg)

[Play the typing animation](tmds62levm-terminal-typing.gif) · [Animated SVG](tmds62levm-terminal-typing.svg) · [Editable session](../../skills/terminal-graphics/assets/tmds62levm/terminal-session.json)
