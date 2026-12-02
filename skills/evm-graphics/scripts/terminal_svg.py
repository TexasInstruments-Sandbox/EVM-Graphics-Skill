"""Draw editable SVG terminal windows from normalized transcript rows."""

from dataclasses import dataclass
import math
import re
import unicodedata
import xml.etree.ElementTree as ET


SVG_NS = "http://www.w3.org/2000/svg"
FONT = "'JetBrains Mono','SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
TITLE_FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
FONT_SIZE = 20
CELL = 12
ROW = 29
BAR = 40
PADDING = 22
MARGIN = 24
GAP = 26
RADIUS = 13
OUTPUT = "#e0dfd8"
PROMPT = "#65d6cb"
COMMAND = "#f4ecd7"
TIMESTAMP = re.compile(r"\[\s*(?:\d+\.\d+|\d{2}:\d{2}:\d{2}(?:\.\d+(?:,\d+)?)?)\]")
LEVEL = re.compile(r"\s*(<inf>|<wrn>|<err>|\[\s*(OK)\s*\])")
LEVEL_COLORS = {"<inf>": "#72cfc6", "<wrn>": "#dfbd73", "<err>": "#ef8d8d", "OK": "#7bd2a1"}


@dataclass(frozen=True)
class Row:
    body: str
    prompt: str | None = None
    colors: tuple = ()

    @property
    def text(self):
        return (self.prompt or "") + self.body


def character_units(text):
    unit = ""
    for char in text:
        joins_previous = (unicodedata.category(char)[0] == "M" or char == "\u200d"
                          or unit.endswith("\u200d") or "\U0001F3FB" <= char <= "\U0001F3FF")
        if unit and not joins_previous:
            yield unit
            unit = ""
        unit += char
    if unit:
        yield unit


def character_columns(char):
    if unicodedata.category(char) in ("Mn", "Mc", "Me", "Cf"):
        return 0
    return 2 if unicodedata.east_asian_width(char) in ("F", "W") else 1


def columns(text):
    return sum(max(character_columns(char) for char in unit) for unit in character_units(text))


def expand_tabs(text, start=0):
    if "\t" not in text:
        return text
    first, *rest = text.split("\t")
    pieces = [first]
    column = start + columns(first)
    for tail in rest:
        spaces = 8 - column % 8
        pieces.extend((" " * spaces, tail))
        column += spaces + columns(tail)
    return "".join(pieces)


def rows_for(panel):
    rows = []
    for line in panel["lines"]:
        if "command" in line:
            prompt = expand_tabs(line["prompt"])
            rows.append(Row(expand_tabs(line["command"], columns(prompt)), prompt))
        else:
            rows.append(Row(expand_tabs(line["output"]), colors=tuple(line.get("colors", ()))))
    return rows


def svg(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {key.replace("_", "-"): str(value) for key, value in attrs.items()})


def seconds(value):
    return f"{value:.6f}".rstrip("0").rstrip(".") + "s"


def reveal(element, at):
    element.set("class", "terminal-reveal")
    svg(element, "set", attributeName="opacity", to=0, begin="0s", dur=seconds(at))


def log_spans(value):
    spans = []
    timestamp = TIMESTAMP.match(value)
    start = 0
    if timestamp:
        start = timestamp.end()
        spans.append((0, start, "#8994a1"))
    level = LEVEL.match(value, start)
    if level:
        group = 2 if level.group(2) else 1
        spans.append((*level.span(group), LEVEL_COLORS[level.group(group)]))
    return spans


def add_colored_output(text, value, colors):
    if not colors:
        text.text = value
        return
    previous = 0
    for start, end, color in colors:
        if not 0 <= previous <= start < end <= len(value) or not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
            raise ValueError("invalid terminal color span")
        if start > previous:
            svg(text, "tspan").text = value[previous:start]
        svg(text, "tspan", fill=color).text = value[start:end]
        previous = end
    if previous < len(value):
        svg(text, "tspan").text = value[previous:]


def draw_row(parent, row, index, at=None, speed=24):
    text = svg(parent, "text", x=PADDING, y=baseline(index), fill=OUTPUT)
    text.set("xml:space", "preserve")
    width = columns(row.text) * CELL
    if width:
        text.set("textLength", str(width))
        text.set("lengthAdjust", "spacingAndGlyphs")
    if at is not None:
        reveal(text, at)
    if row.prompt is None:
        add_colored_output(text, row.body, row.colors or log_spans(row.body))
        return []

    if row.prompt:
        svg(text, "tspan", fill=PROMPT).text = row.prompt
    if at is None:
        svg(text, "tspan", fill=COMMAND).text = row.body
        return []

    command = svg(text, "tspan", fill=COMMAND)
    column = columns(row.prompt)
    moves = [(at, column, index)]
    for step, unit in enumerate(character_units(row.body), 1):
        when = at + step / speed
        span = svg(command, "tspan")
        span.text = unit
        reveal(span, when)
        column += columns(unit)
        moves.append((when, column, index))
    return moves


def baseline(row):
    return BAR + PADDING + FONT_SIZE + row * ROW


def final_cursor(rows):
    if not rows or rows[-1].prompt is None:
        return 0, len(rows) - 1 if rows and not rows[-1].body else len(rows)
    return columns(rows[-1].text), len(rows) - 1


def draw_definitions(root):
    defs = svg(root, "defs")
    gradient = svg(defs, "linearGradient", id="terminal-background", x2="100%", y2="100%")
    svg(gradient, "stop", offset="0%", stop_color="#090c10")
    svg(gradient, "stop", offset="100%", stop_color="#181e27")
    washes = (("cool", "4%", "0%", "#3263a0", 0.22), ("warm", "96%", "100%", "#a62a38", 0.26))
    for name, cx, cy, color, opacity in washes:
        wash = svg(defs, "radialGradient", id=f"terminal-{name}", cx=cx, cy=cy, r="64%")
        svg(wash, "stop", offset="0%", stop_color=color, stop_opacity=opacity)
        svg(wash, "stop", offset="100%", stop_color=color, stop_opacity=0)
    shadow = svg(defs, "filter", id="terminal-shadow", x="-15%", y="-25%", width="130%", height="155%")
    svg(shadow, "feDropShadow", dx=0, dy=5, stdDeviation=7, flood_color="#000", flood_opacity=0.42)
    ET.SubElement(defs, "style").text = """
@media (prefers-reduced-motion: reduce) {
  .terminal-reveal, .terminal-cursor { opacity: 1 !important; }
  .terminal-cursor { transform: translate(var(--rest-x), var(--rest-y)) !important; }
}
"""


def draw_window(parent, title, x, width, height):
    group = svg(parent, "g", transform=f"translate({x} {MARGIN})")
    svg(group, "rect", width=width, height=height, rx=RADIUS, fill="#0d1117",
        filter="url(#terminal-shadow)")
    header = (f"M0 {BAR} V{RADIUS} Q0 0 {RADIUS} 0 H{width - RADIUS} "
              f"Q{width} 0 {width} {RADIUS} V{BAR} Z")
    svg(group, "path", d=header, fill="#161b22")
    svg(group, "rect", width=width, height=height, rx=RADIUS, fill="none", stroke="#333c46")
    svg(group, "line", x1=0, x2=width, y1=BAR, y2=BAR, stroke="#333c46")
    for offset, color in enumerate(("#ff655c", "#ffbd42", "#38c955")):
        svg(group, "circle", cx=PADDING + 19 * offset, cy=BAR / 2, r=5, fill=color)
    svg(group, "text", x=width / 2, y=25, fill="#a4adb7", text_anchor="middle",
        font_family=TITLE_FONT, font_size=15).text = title
    return svg(group, "g", font_family=FONT, font_size=FONT_SIZE, font_variant_ligatures="none")


def draw_cursor(parent, rows, events, mode, duration):
    def coordinates(column, row):
        return PADDING + column * CELL, baseline(row) - 16

    final_x, final_y = coordinates(*final_cursor(rows))
    cursor = svg(parent, "rect", width=CELL - 1, height=FONT_SIZE, fill=PROMPT,
                 transform=f"translate({final_x} {final_y})",
                 style=f"--rest-x:{final_x}px;--rest-y:{final_y}px")
    cursor.set("class", "terminal-cursor")
    if events and duration > 0:
        timeline = {at: coordinates(column, row) for at, column, row in events}
        timeline[duration] = final_x, final_y
        key_times = ";".join(f"{at / duration:.8f}" for at in sorted(timeline))
        positions = ";".join(f"{x} {y}" for _, (x, y) in sorted(timeline.items()))
        svg(cursor, "animateTransform", attributeName="transform", type="translate",
            begin="0s", dur=seconds(duration), calcMode="discrete", keyTimes=key_times,
            values=positions, fill="freeze")
    if mode == "blink":
        svg(cursor, "animate", attributeName="opacity", values="1;0;1", keyTimes="0;0.55;1",
            calcMode="discrete", begin=seconds(duration), dur="1.1s", repeatCount="indefinite")


def draw_session(parent, rows, animate, cursor, speed):
    at = 0.2
    moves = [(0, 0, 0)]
    for index, row in enumerate(rows):
        typed_moves = draw_row(parent, row, index, at if animate else None, speed)
        if animate:
            if typed_moves:
                moves.extend(typed_moves)
                at = typed_moves[-1][0] + 0.24
            else:
                at += 0.09
            if index < len(rows) - 1:
                moves.append((at, 0, index + 1))
    duration = at if animate and rows else 0
    if cursor != "none":
        draw_cursor(parent, rows, moves if animate else [], cursor, duration)
    return duration


def indent_without_text_spaces(root):
    # XML pretty-printing otherwise inserts visible spaces between terminal color spans.
    inline_content = [[(node, node.text, node.tail) for node in text.iter()]
                      for text in root.iter("text")]
    ET.indent(root)
    for elements in inline_content:
        row, text, _ = elements[0]
        row.text = text
        for node, content, tail in elements[1:]:
            node.text = content
            node.tail = tail


def render_svg(panels, *, animate=False, cursor="steady", speed=24):
    """Render one or two windows, optionally typing commands and replaying output."""
    if len(panels) not in (1, 2):
        raise ValueError("terminal artwork needs one or two panels")
    if cursor not in ("none", "steady", "blink"):
        raise ValueError("cursor must be none, steady, or blink")
    if animate and (not isinstance(speed, (int, float)) or not math.isfinite(speed) or speed <= 0):
        raise ValueError("typing speed must be positive and finite")

    sessions = [rows_for(panel) for panel in panels]
    widths = []
    row_counts = []
    for panel, rows in zip(panels, sessions):
        transcript_columns = max((columns(row.text) for row in rows), default=0)
        text_width = (transcript_columns + (cursor != "none")) * CELL + 2 * PADDING
        title_width = columns(panel["title"]) * 10 + 152
        widths.append(max(240, text_width, title_width))
        row_counts.append(max(len(rows), final_cursor(rows)[1] + 1 if cursor != "none" else 0, 1))

    window_height = baseline(max(row_counts) - 1) + PADDING
    width = sum(widths) + 2 * MARGIN + GAP * (len(widths) - 1)
    height = window_height + 2 * MARGIN
    root = ET.Element("svg", {
        "xmlns": SVG_NS, "width": str(width), "height": str(height),
        "viewBox": f"0 0 {width} {height}", "role": "img", "aria-labelledby": "terminal-title terminal-desc",
    })
    ET.SubElement(root, "title", id="terminal-title").text = " · ".join(panel["title"] for panel in panels)
    ET.SubElement(root, "desc", id="terminal-desc").text = "\n\n".join(
        panel["title"] + "\n" + "\n".join(row.text for row in rows)
        for panel, rows in zip(panels, sessions)
    )
    draw_definitions(root)
    for paint in ("background", "cool", "warm"):
        svg(root, "rect", width=width, height=height, rx=18, fill=f"url(#terminal-{paint})")

    x = MARGIN
    durations = []
    for panel, rows, panel_width in zip(panels, sessions, widths):
        content = draw_window(root, panel["title"], x, panel_width, window_height)
        durations.append(draw_session(content, rows, animate, cursor, speed))
        x += panel_width + GAP
    root.set("data-duration", seconds(max(durations))[:-1])
    indent_without_text_spaces(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"
