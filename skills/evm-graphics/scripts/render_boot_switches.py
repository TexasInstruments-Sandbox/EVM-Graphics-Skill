#!/usr/bin/env python3
"""Render board-oriented DIP switch diagrams and their written settings."""

import argparse
import json
import math
from pathlib import Path
import re
import textwrap
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


PACKAGE_HEIGHT = 156
POSITION_PITCH = 40
PACKAGE_PADDING = 32
TRAVEL_HEIGHT = 72
MARK_SIZE = 20
REFDES_SIZE = 20
MARGIN = 24
SVG_NS = "http://www.w3.org/2000/svg"
FONT_FAMILY = "Arial, Helvetica, sans-serif"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_object(value, path, required, optional=()):
    require(isinstance(value, dict), f"{path} must be an object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    require(not missing, f"{path} is missing {', '.join(sorted(missing))}")
    require(not extra, f"{path} has unknown fields: {', '.join(sorted(extra))}")


def check_text(value, path):
    require(
        isinstance(value, str) and bool(value.strip()) and value == value.strip()
        and all(32 <= ord(char) < 0xD800 or 0xE000 <= ord(char) <= 0xFFFD
                or 0x10000 <= ord(char) for char in value),
        f"{path} must be a nonempty single line of text",
    )


def check_list(value, path, *, empty_ok=False):
    require(isinstance(value, list) and (empty_ok or len(value) > 0),
            f"{path} must be {'an' if empty_ok else 'a nonempty'} array")


def check_pose(value, path):
    for axis in ("x", "y", "rotation"):
        number = value.get(axis, 0)
        require(
            type(number) in (int, float) and -1_000_000 <= number <= 1_000_000,
            f"{path}.{axis} must be a finite number between -1000000 and 1000000",
        )


def check_markings(marks, path, *, empty_ok=False):
    check_list(marks, path, empty_ok=empty_ok)
    for index, mark in enumerate(marks):
        mark_path = f"{path}[{index}]"
        check_object(mark, mark_path, ("text", "x", "y"), ("rotation",))
        check_text(mark["text"], f"{mark_path}.text")
        check_pose(mark, mark_path)


def check_bank(bank, path):
    check_object(bank, path, ("id", "x", "y", "rotation", "positions", "on_edge", "markings"),
                 ("number_edge", "refdes", "silkscreen", "bits"))
    check_text(bank["id"], f"{path}.id")
    check_pose(bank, path)
    check_list(bank["positions"], f"{path}.positions")
    for index, position in enumerate(bank["positions"]):
        check_text(position, f"{path}.positions[{index}]")
    require(len(set(bank["positions"])) == len(bank["positions"]),
            f"{path}.positions has duplicate labels")

    require(bank["on_edge"] in ("top", "bottom"), f"{path}.on_edge must be top or bottom")
    if "number_edge" in bank:
        require(bank["number_edge"] in ("top", "bottom"),
                f"{path}.number_edge must be top or bottom")

    check_markings(bank["markings"], f"{path}.markings")
    if "silkscreen" in bank:
        check_markings(bank["silkscreen"], f"{path}.silkscreen", empty_ok=True)
    on_marks = [mark for mark in bank["markings"] if mark["text"] == "ON"]
    require(len(on_marks) == 1, f"{path}.markings must contain exactly one explicit ON label")
    require(
        on_marks[0]["y"] * edge_sign(bank["on_edge"]) >= TRAVEL_HEIGHT / 2,
        f"{path} ON marking must be on its on_edge side of the switch tracks",
    )

    if "refdes" in bank:
        check_object(bank["refdes"], f"{path}.refdes", ("x", "y"), ("rotation",))
        check_pose(bank["refdes"], f"{path}.refdes")
    if "bits" in bank:
        bits = bank["bits"]
        require(isinstance(bits, dict) and bits.keys() <= set(bank["positions"]),
                f"{path}.bits must map printed position labels to bit identifiers")
        for position, bit in bits.items():
            if type(bit) is not int:
                check_text(bit, f"{path}.bits.{position}")


def check_mode(mode, path, banks):
    check_object(mode, path, ("id", "title", "settings"), ("notes",))
    check_text(mode["id"], f"{path}.id")
    check_text(mode["title"], f"{path}.title")
    require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", mode["id"]),
            f"{path}.id must use lowercase letters, digits and single separating hyphens")
    settings = mode["settings"]
    check_object(settings, f"{path}.settings", banks.keys())
    for bank_id, positions in banks.items():
        states = settings[bank_id]
        check_object(states, f"{path}.settings.{bank_id}", positions)
        for position, state in states.items():
            require(state in ("ON", "OFF"),
                    f"{path}.settings.{bank_id}.{position} must be ON or OFF")
    if "notes" in mode:
        check_list(mode["notes"], f"{path}.notes", empty_ok=True)
        for index, note in enumerate(mode["notes"]):
            check_text(note, f"{path}.notes[{index}]")


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_manifest(path):
    document = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_keys)
    check_object(document, "manifest", ("board", "revision", "view", "sources", "banks", "modes"))
    for name in ("board", "revision", "view"):
        check_text(document[name], name)

    check_list(document["sources"], "sources")
    for index, source in enumerate(document["sources"]):
        source_path = f"sources[{index}]"
        check_object(source, source_path, ("label",), ("url",))
        check_text(source["label"], f"{source_path}.label")
        if "url" in source:
            url = source["url"]
            check_text(url, f"{source_path}.url")
            parts = urlsplit(url)
            require(parts.scheme in ("http", "https") and parts.hostname
                    and not any(char in "<>\\" or char.isspace() for char in url),
                    f"{source_path}.url must be an HTTP or HTTPS URL")

    check_list(document["banks"], "banks")
    banks = {}
    for index, bank in enumerate(document["banks"]):
        check_bank(bank, f"banks[{index}]")
        require(bank["id"] not in banks, f"duplicate bank id: {bank['id']}")
        banks[bank["id"]] = bank["positions"]

    check_list(document["modes"], "modes")
    mode_ids = set()
    for index, mode in enumerate(document["modes"]):
        check_mode(mode, f"modes[{index}]", banks)
        require(mode["id"] not in mode_ids, f"duplicate mode id: {mode['id']}")
        mode_ids.add(mode["id"])
    return document


def edge_sign(side):
    return -1 if side == "top" else 1


def package_width(bank):
    return POSITION_PITCH * len(bank["positions"]) + PACKAGE_PADDING


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".") if value else "0"


def rotation(angle, x=0, y=0):
    return f"rotate({number(angle)} {number(x)} {number(y)})"


def world_point(pose, x, y):
    radians = math.radians(pose.get("rotation", 0))
    cosine, sine = math.cos(radians), math.sin(radians)
    return pose["x"] + x * cosine - y * sine, pose["y"] + x * sine + y * cosine


def rectangle_corners(width, height):
    return [(x, y) for x in (-width / 2, width / 2) for y in (-height / 2, height / 2)]


def text_corners(value, size):
    return rectangle_corners(max(2, len(value)) * size, 1.5 * size)


def refdes_pose(bank):
    if "refdes" in bank:
        return bank["refdes"]
    markings = [*bank["markings"], *bank.get("silkscreen", [])]
    if any(mark["text"] == bank["id"] for mark in markings):
        return None
    corners = (world_point(bank, *point)
               for point in rectangle_corners(package_width(bank), PACKAGE_HEIGHT))
    top = min(y for _, y in corners)
    return {"x": bank["x"], "y": top - 25, "callout": True}


def diagram_bounds(banks):
    points = []
    for bank in banks:
        body = rectangle_corners(package_width(bank) + 4, PACKAGE_HEIGHT + 4)
        points.extend(world_point(bank, *point) for point in body)
        for mark in bank["markings"]:
            corners = text_corners(mark["text"], MARK_SIZE)
            points.extend(world_point(bank, *world_point(mark, *point)) for point in corners)
        for mark in bank.get("silkscreen", []):
            corners = text_corners(mark["text"], MARK_SIZE)
            points.extend(world_point(mark, *point) for point in corners)
        refdes = refdes_pose(bank)
        if refdes:
            corners = text_corners(bank["id"], REFDES_SIZE)
            points.extend(world_point(refdes, *point) for point in corners)
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def svg_element(parent, tag, **attributes):
    formatted = {key.replace("_", "-"): number(value) if isinstance(value, (int, float)) else value
                 for key, value in attributes.items()}
    return ET.SubElement(parent, tag, formatted)


def svg_text(parent, value, x, y, size, weight="normal", **attributes):
    svg_element(parent, "text", x=x, y=y, font_size=size, font_weight=weight,
                dominant_baseline="central", **attributes).text = value


def draw_bank(parent, bank, states):
    width = package_width(bank)
    group = svg_element(parent, "g", data_bank=bank["id"],
                        transform=f"translate({number(bank['x'])} {number(bank['y'])}) "
                                  f"{rotation(bank['rotation'])}")
    ET.SubElement(group, "title").text = bank["id"]
    svg_element(group, "rect", x=-width / 2, y=-PACKAGE_HEIGHT / 2, width=width,
                height=PACKAGE_HEIGHT, rx=5, fill="#e4e7eb", stroke="#182332",
                stroke_width=2.5)

    on_direction = edge_sign(bank["on_edge"])
    default_number_edge = "bottom" if bank["on_edge"] == "top" else "top"
    number_y = edge_sign(bank.get("number_edge", default_number_edge)) * 57
    for index, label in enumerate(bank["positions"]):
        state = states[label]
        x = POSITION_PITCH * (index - (len(bank["positions"]) - 1) / 2)
        position = svg_element(group, "g", data_position=label, data_state=state)
        ET.SubElement(position, "title").text = f"{bank['id']}, position {label}, {state}"
        svg_element(position, "rect", x=x - 13, y=-TRAVEL_HEIGHT / 2, width=26,
                    height=TRAVEL_HEIGHT, rx=3, fill="#ab200f", stroke="#182332",
                    stroke_width=2)
        svg_element(position, "line", x1=x - 11, x2=x + 11, y1=0, y2=0,
                    stroke="#fff", stroke_dasharray="2 2")
        travel = on_direction * (1 if state == "ON" else -1)
        tab_y = travel * 18
        svg_element(position, "rect", x=x - 11, y=tab_y - 12, width=22, height=24, rx=2,
                    fill="#fff", stroke="#182332", stroke_width=2)
        size = min(19, 44 / len(label))
        svg_text(position, label, x, number_y, size, "bold", text_anchor="middle")

    for mark in bank["markings"]:
        svg_text(group, mark["text"], mark["x"], mark["y"], MARK_SIZE, "bold",
                 text_anchor="middle",
                 transform=rotation(mark.get("rotation", 0), mark["x"], mark["y"]))


def draw_silkscreen(parent, bank):
    for mark in bank.get("silkscreen", []):
        x, y = mark["x"], mark["y"]
        svg_text(parent, mark["text"], x, y, MARK_SIZE, "bold", text_anchor="middle",
                 data_silkscreen=bank["id"], transform=rotation(mark.get("rotation", 0), x, y))


def draw_refdes(parent, bank):
    refdes = refdes_pose(bank)
    if not refdes:
        return
    x, y = refdes["x"], refdes["y"]
    if refdes.get("callout"):
        width = max(2, len(bank["id"])) * 13 + 14
        svg_element(parent, "rect", x=x - width / 2, y=y - 15, width=width, height=30,
                    rx=5, fill="#eef4f8", stroke="#98a9b8")
    svg_text(parent, bank["id"], x, y, REFDES_SIZE, "bold", text_anchor="middle",
             data_refdes=bank["id"], transform=rotation(refdes.get("rotation", 0), x, y))


def wrap(text, width, size):
    max_characters = max(16, int((width - 2 * MARGIN) / (0.58 * size)))
    return textwrap.wrap(text, max_characters, break_long_words=False, break_on_hyphens=False)


def bit_notes(banks):
    for bank in banks:
        bits = bank.get("bits", {})
        if bits:
            labels = [f"{position}→{bits[position]}" for position in bank["positions"]
                      if position in bits]
            yield f"{bank['id']} position → boot bit  " + " · ".join(labels)


def positions_in_state(bank, states, state):
    return [label for label in bank["positions"] if states[label] == state]


def render_svg(document, mode):
    left, top, right, bottom = diagram_bounds(document["banks"])
    width = max(480, math.ceil(right - left + 2 * MARGIN))
    title_lines = wrap(mode["title"], width, 27)
    board_lines = wrap(f"{document['board']} · {document['revision']}", width, 17)
    view_lines = wrap(document["view"], width, 15)
    notes = [*bit_notes(document["banks"]), *mode.get("notes", [])]
    footer = [line for note in notes for line in wrap(note, width, 15)]
    diagram_top = MARGIN + 34 * len(title_lines) + 22 * (len(board_lines) + len(view_lines)) + 8
    diagram_bottom = diagram_top + bottom - top
    height = math.ceil(diagram_bottom + 2 * MARGIN + 23 * (1 + len(footer)))
    root = ET.Element("svg", {"xmlns": SVG_NS, "width": str(width), "height": str(height),
                             "viewBox": f"0 0 {width} {height}", "role": "img",
                             "aria-labelledby": "diagram-title diagram-description"})
    ET.SubElement(root, "title", {"id": "diagram-title"}).text = mode["title"]
    description = [f"{document['board']}, {document['revision']}.", document["view"]]
    for bank in document["banks"]:
        states = mode["settings"][bank["id"]]
        on = positions_in_state(bank, states, "ON")
        off = positions_in_state(bank, states, "OFF")
        description.append(
            f"{bank['id']}. ON positions {', '.join(on) or 'none'}. "
            f"OFF positions {', '.join(off) or 'none'}."
        )
    ET.SubElement(root, "desc", {"id": "diagram-description"}).text = " ".join(description)
    svg_element(root, "rect", width=width, height=height, fill="#fff")
    content = svg_element(root, "g", font_family=FONT_FAMILY, fill="#182332")

    y = MARGIN + 10
    for line in title_lines:
        svg_text(content, line, MARGIN, y, 27, "bold")
        y += 34
    for line in board_lines:
        svg_text(content, line, MARGIN, y, 17, "bold")
        y += 22
    for line in view_lines:
        svg_text(content, line, MARGIN, y, 15)
        y += 22

    offset_x = (width - (right - left)) / 2 - left
    board = svg_element(content, "g", transform=f"translate({number(offset_x)} {number(diagram_top - top)})")
    for bank in document["banks"]:
        draw_bank(board, bank, mode["settings"][bank["id"]])
    for bank in document["banks"]:
        draw_silkscreen(board, bank)
        draw_refdes(board, bank)

    y = diagram_bottom + MARGIN
    svg_text(content, "Toward ON = ON    ·    Away from ON = OFF", MARGIN, y, 15, "bold")
    for line in footer:
        y += 23
        svg_text(content, line, MARGIN, y, 15)
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def markdown_text(value):
    return re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", value)


def render_markdown(document, mode):
    lines = [
        f"# {markdown_text(mode['title'])}",
        "",
        f"{markdown_text(document['board'])} · {markdown_text(document['revision'])}",
        "",
        markdown_text(document["view"]),
        "",
        f"![Switch positions for {markdown_text(mode['title'])}]({mode['id']}.svg)",
        "",
        "Match the board view and the printed bank and position labels. Slide each actuator toward",
        "the bank's ON mark for ON, or away from it for OFF.",
        "",
        "| Bank | ON positions | OFF positions |",
        "| --- | --- | --- |",
    ]
    for bank in document["banks"]:
        states = mode["settings"][bank["id"]]
        on = ", ".join(map(markdown_text, positions_in_state(bank, states, "ON")))
        off = ", ".join(map(markdown_text, positions_in_state(bank, states, "OFF")))
        lines.append(f"| {markdown_text(bank['id'])} | {on or 'None'} | {off or 'None'} |")

    for note in [*bit_notes(document["banks"]), *mode.get("notes", [])]:
        lines.extend(("", markdown_text(note)))
    lines.extend(("", "## Sources", ""))
    for source in document["sources"]:
        label = markdown_text(source["label"])
        reference = f"[{label}](<{source['url']}>)" if "url" in source else label
        lines.append(f"- {reference}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="JSON file with board, banks and boot modes")
    parser.add_argument("--output", required=True, type=Path, help="directory for SVG and Markdown")
    parser.add_argument("--only", metavar="MODE", help="render only the selected mode ID")
    args = parser.parse_args()

    try:
        document = load_manifest(args.manifest)
        modes = [mode for mode in document["modes"] if args.only is None or mode["id"] == args.only]
        require(modes, f"unknown mode: {args.only}")
        rendered = [
            (mode["id"], render_svg(document, mode), render_markdown(document, mode))
            for mode in modes
        ]
        args.output.mkdir(parents=True, exist_ok=True)
        for mode_id, svg, instructions in rendered:
            (args.output / f"{mode_id}.svg").write_text(svg, encoding="utf-8")
            (args.output / f"{mode_id}.md").write_text(instructions, encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    main()
