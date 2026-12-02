#!/usr/bin/env python3
"""Render a pasted terminal transcript, command list or pane manifest as SVG."""

import argparse
import json
from pathlib import Path
import re
import sys

from terminal_svg import columns, expand_tabs, render_svg


# Recognize conventional prompts only at the start of a line. Arbitrary prompts
# and output that resembles a prompt can be specified explicitly in JSON.
PROMPT = re.compile(r"^((?:(?:[^\s@]+@[^\s#$%]+|[\w.-]+:~[^\s#$%]*)?[$#%]|=>|U-Boot>)(?: |$))")
SGR = re.compile(r"\x1b\[([0-9;]*)m")
INVALID = re.compile(r"[^\x09\x20-\x7e\xa0-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")
PALETTE = (
    "#6e7681", "#ff7b72", "#3fb950", "#d29922", "#58a6ff", "#bc8cff", "#39c5cf", "#b1bac4",
    "#8b949e", "#ffa198", "#7ee787", "#e3b341", "#79c0ff", "#d2a8ff", "#56d4dd", "#f0f6fc",
)


def indexed_color(n):
    if n < 16:
        return PALETTE[n]
    if n < 232:
        levels = (0, 95, 135, 175, 215, 255)
        n -= 16
        rgb = (levels[n // 36], levels[n // 6 % 6], levels[n % 6])
    else:
        rgb = (8 + (n - 232) * 10,) * 3
    return "#%02x%02x%02x" % rgb


def foreground(params, current):
    codes = iter(int(s or 0) for s in params.split(";"))
    for code in codes:
        if code in (0, 39):
            current = None
        elif 30 <= code <= 37 or 90 <= code <= 97:
            current = PALETTE[code - 30] if code < 90 else PALETTE[8 + code - 90]
        elif code in (38, 48, 58):
            mode = next(codes, None)
            count = {2: 3, 5: 1}.get(mode, 0)
            parts = [next(codes, -1) for _ in range(count)]
            if code == 38 and parts and all(0 <= n <= 255 for n in parts):
                current = indexed_color(parts[0]) if mode == 5 else "#%02x%02x%02x" % tuple(parts)
    return current


def row_text(value, color=None, column=0):
    """Remove SGR, expand tabs at terminal stops and locate foreground spans."""
    if not isinstance(value, str):
        raise ValueError("terminal rows and labels must be strings")
    parts, spans = [], []
    start = length = 0
    for match in SGR.finditer(value):
        parts.append((value[start:match.start()], color))
        color = foreground(match[1], color)
        start = match.end()
    parts.append((value[start:], color))
    visible = []
    for part, ink in parts:
        if INVALID.search(part):
            raise ValueError("expected one printable line; export a text snapshot for screen-control sequences")
        text = expand_tabs(part, column)
        column += columns(text)
        if ink and text:
            spans.append((length, length + len(text), ink))
        length += len(text)
        visible.append(text)
    return "".join(visible), spans, color, column


def output_row(text, spans):
    return {"output": text, "colors": spans} if spans else {"output": text}


def text_panel(raw, title, command_prompt):
    if not raw:
        raise ValueError("the terminal input is empty")
    lines = raw.removesuffix("\n").split("\n")
    rows = []
    color = None
    if command_prompt is not None:
        command_prompt, _, _, column = row_text(command_prompt)
    for line in lines:
        if command_prompt is not None:
            command, _, color, _ = row_text(line, color, column)
            rows.append({"prompt": command_prompt, "command": command})
            continue
        text, spans, color, _ = row_text(line, color)
        match = PROMPT.match(text)
        if match:
            rows.append({"prompt": match[1], "command": text[match.end():]})
        else:
            rows.append(output_row(text, spans))
    return [{"title": row_text(title)[0], "lines": rows}]


def manifest_panels(raw):
    project = json.loads(raw)
    if not isinstance(project, dict) or set(project) != {"panels"}:
        raise ValueError("a terminal manifest must contain a panels list")
    panels = project["panels"]
    if not isinstance(panels, list) or not 1 <= len(panels) <= 2:
        raise ValueError("provide one or two terminal panels")
    result = []
    for number, panel in enumerate(panels, 1):
        if not isinstance(panel, dict) or set(panel) != {"title", "lines"}:
            raise ValueError(f"panel {number} requires title and lines")
        title, _, _, _ = row_text(panel["title"])
        if not isinstance(panel["lines"], list) or not panel["lines"]:
            raise ValueError(f"panel {number} requires a non-empty lines list")
        rows = []
        color = None
        for index, line in enumerate(panel["lines"], 1):
            if isinstance(line, dict) and set(line) == {"output"}:
                text, spans, color, _ = row_text(line["output"], color)
                rows.append(output_row(text, spans))
            elif isinstance(line, dict) and set(line) == {"prompt", "command"}:
                prompt, _, color, column = row_text(line["prompt"], color)
                command, _, color, _ = row_text(line["command"], color, column)
                rows.append({"prompt": prompt, "command": command})
            else:
                raise ValueError(f"panel {number}, row {index} requires output or both prompt and command")
        result.append({"title": title, "lines": rows})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="UTF-8 text or JSON file, or - for stdin")
    parser.add_argument("--output", required=True, type=Path, help="destination .svg")
    parser.add_argument("--format", choices=("text", "commands", "json"),
                        help="default: json for .json files, otherwise text")
    parser.add_argument("--title", help="window title for text or commands (default: Terminal)")
    parser.add_argument("--prompt", help="prompt for a command list, including its trailing space (default: '$ ')")
    parser.add_argument("--animate", action="store_true", help="type commands and reveal output line by line")
    parser.add_argument("--cursor", choices=("none", "steady", "blink"), default="steady")
    parser.add_argument("--speed", type=int, default=24, help="typing speed in characters per second (default: 24)")
    args = parser.parse_args()
    source = Path(args.input)
    kind = args.format or ("json" if source.suffix.lower() == ".json" else "text")
    if args.output.suffix.lower() != ".svg":
        parser.error("--output must name an SVG file")
    if args.input != "-" and source.resolve() == args.output.resolve():
        parser.error("choose separate input and output files")
    if args.speed <= 0:
        parser.error("--speed must be positive")
    if args.prompt is not None and kind != "commands":
        parser.error("--prompt is for --format commands")
    if args.title is not None and kind == "json":
        parser.error("set each pane title in the JSON manifest")
    try:
        data = sys.stdin.buffer.read() if args.input == "-" else source.read_bytes()
        raw = data.decode("utf-8-sig").replace("\r\n", "\n")
        if kind == "json":
            panels = manifest_panels(raw)
        else:
            prompt = (args.prompt if args.prompt is not None else "$ ") if kind == "commands" else None
            panels = text_panel(raw, args.title or "Terminal", prompt)
        svg = render_svg(panels, animate=args.animate, cursor=args.cursor, speed=args.speed)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(svg, encoding="utf-8")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
