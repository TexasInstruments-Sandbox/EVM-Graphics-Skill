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


GUIDE_FACE_HEIGHT = 202
POSITION_PITCH = 40
PACKAGE_PADDING = 32
PACKAGE_SHADOW_MARGIN = 12
PACKAGE_MARK_SIZE = 25
TRACK_WIDTH = 24
TRAVEL_HEIGHT = 112
TAB_HEIGHT = 34
TAB_TRAVEL = 24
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
                 ("number_edge", "refdes", "silkscreen", "bits", "height"))
    check_text(bank["id"], f"{path}.id")
    check_pose(bank, path)
    height = package_height(bank)
    require(type(height) in (int, float) and 0 < height <= 1_000_000,
            f"{path}.height must be a positive finite drawing height")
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
        on_marks[0]["y"] * edge_sign(bank["on_edge"]) >= (36 / 156) * height,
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


def check_fields(fields, path, banks):
    check_object(fields, path, (), banks.keys())
    for bank_id, entries in fields.items():
        printed_positions = banks[bank_id]
        field_path = f"{path}.{bank_id}"
        check_list(entries, field_path)
        used = set()
        for index, field in enumerate(entries):
            entry_path = f"{field_path}[{index}]"
            check_object(field, entry_path, ("positions", "label", "value"), ("role",))
            check_text(field["label"], f"{entry_path}.label")
            check_text(field["value"], f"{entry_path}.value")
            if "role" in field:
                require(field["role"] in ("primary", "backup"),
                        f"{entry_path}.role must be primary or backup")
            check_list(field["positions"], f"{entry_path}.positions")
            indices = []
            for position in field["positions"]:
                require(position in printed_positions, f"{entry_path}: unknown position {position!r}")
                require(position not in used, f"{entry_path}: repeated position {position!r}")
                used.add(position)
                indices.append(printed_positions.index(position))
            require(max(indices) - min(indices) + 1 == len(indices),
                    f"{entry_path}.positions must form a contiguous group on the package")


def check_mode(mode, path, banks):
    check_object(mode, path, ("id", "title", "settings"), ("notes", "fields", "selector_note"))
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
    if "fields" in mode:
        check_fields(mode["fields"], f"{path}.fields", banks)
    if "selector_note" in mode:
        check_text(mode["selector_note"], f"{path}.selector_note")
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


def package_height(bank):
    return bank.get("height", 156)  # Height used by existing measured board layouts.


def position_x(bank, index):
    return POSITION_PITCH * (index - (len(bank["positions"]) - 1) / 2)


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
               for point in rectangle_corners(package_width(bank), package_height(bank)))
    top = min(y for _, y in corners)
    return {"x": bank["x"], "y": top - 25, "callout": True}


def align_bank_headings(banks):
    # Share a baseline within each board row, including banks of different heights or rotations.
    poses = [refdes_pose(bank) for bank in banks]
    row_y = {}
    for bank, pose in zip(banks, poses):
        if pose and pose.get("callout"):
            row = bank["y"]
            row_y[row] = min(pose["y"], row_y.get(row, pose["y"]))
    return [
        {**bank, "refdes": {**pose, "y": row_y[bank["y"]]}} if pose and pose.get("callout") else bank
        for bank, pose in zip(banks, poses)
    ]


def contiguous_bit_label(bank, positions):
    mapping = bank.get("bits", {})
    bits = [mapping.get(position) for position in positions]
    if not all(type(bit) is int for bit in bits):
        return None
    first, last = bits[0], bits[-1]
    step = 1 if last >= first else -1
    if any(bit != first + index * step for index, bit in enumerate(bits)):
        return None
    return str(first) if first == last else f"{first}:{last}"


def bit_field_layout(bank, mode):
    entries = mode.get("fields", {}).get(bank["id"], [])
    positions = bank["positions"]
    half_height = package_height(bank) / 2
    first = position_x(bank, 0)
    last = position_x(bank, len(positions) - 1)
    refdes = refdes_pose(bank)
    has_heading = entries or bank["id"] in mode.get("_selector_headings", ())
    if has_heading and not (refdes and refdes.get("callout")):
        heading = bank["id"]
        bit_range = contiguous_bit_label(bank, positions) if "_selector_headings" not in mode else None
        if bit_range:
            name = "bit" if len(positions) == 1 else "bits"
            heading += f" · Bootmode {name} {bit_range}"
        top = -half_height - 9
        yield first - 15, last + 15, top, -1, [(heading, top - 24, 15, "bold")]
    if not entries:
        return

    spans = []
    for field in entries:
        indices = [positions.index(position) for position in field["positions"]]
        spans.append((min(indices), max(indices), field))
    spans.sort(key=lambda span: span[0])
    centers = [(position_x(bank, start) + position_x(bank, end)) / 2 for start, end, _ in spans]
    multi_centers = [center for center, (start, end, _) in zip(centers, spans) if start != end]
    size = 13
    bottom = half_height + 9
    captions = []
    occupied = []
    for center, (start, end, field) in zip(centers, spans):
        single = start == end
        gaps = [abs(center - other) for other in multi_centers if center != other]
        width = 95 if single else min([max(95, package_width(bank)), *gaps]) - 6
        characters = max(4, math.floor(width / (size * 0.46)))
        field_bits = contiguous_bit_label(bank, positions[start:end + 1])
        value = f"[{field_bits}] {field['value']}" if field_bits else field["value"]
        lines = [(line, weight) for content, weight in ((field["label"], "bold"), (value, "normal"))
                 for line in textwrap.wrap(content, characters, break_on_hyphens=False)]
        text_width = max(len(line) * size * 0.53 for line, _ in lines)
        captions.append((start, end, center, lines, text_width))
        if not single:
            occupied.append((0, center, text_width))

    row_height = 15 * max(len(lines) for _, _, _, lines, _ in captions) + 4
    for start, end, center, lines, width in captions:
        row = 0
        if start == end:
            while any(row == other_row and abs(center - other) < (width + other_width) / 2 + 6
                      for other_row, other, other_width in occupied):
                row += 1
            occupied.append((row, center, width))
        placed = [(line, bottom + 24 + row * row_height + index * 15, size, weight)
                  for index, (line, weight) in enumerate(lines)]
        yield position_x(bank, start) - 15, position_x(bank, end) + 15, bottom, 1, placed


def draw_bit_fields(parent, banks, mode):
    for bank in banks:
        layout = list(bit_field_layout(bank, mode))
        if not layout:
            continue
        transform = f"translate({number(bank['x'])} {number(bank['y'])}) {rotation(bank['rotation'])}"
        group = svg_element(parent, "g", data_fields=bank["id"], transform=transform)
        for left, right, y, direction, lines in layout:
            center = (left + right) / 2
            if direction > 0 and right - left < POSITION_PITCH:
                leader_end = lines[0][1] - 10
                svg_element(group, "line", x1=center, y1=y, x2=center, y2=leader_end,
                            stroke="#000", stroke_width=1.2)
                svg_element(group, "polygon",
                            points=f"{center},{y} {center - 3},{y + 6} {center + 3},{y + 6}",
                            fill="#000")
            else:
                level = y + 6 * direction
                tip = y + 12 * direction
                points = [(left, y), (left + 4, level), (center - 4, level), (center, tip),
                          (center + 4, level), (right - 4, level), (right, y)]
                coordinates = " ".join(f"{number(x)},{number(ordinate)}" for x, ordinate in points)
                svg_element(group, "polyline", points=coordinates, fill="none", stroke="#000",
                            stroke_width=1.5, stroke_linejoin="round", stroke_linecap="round")
            for line, line_y, size, weight in lines:
                svg_text(group, line, center, line_y, size, weight, text_anchor="middle")


def diagram_bounds(banks, mode=None):
    points = []
    for bank in banks:
        body = rectangle_corners(package_width(bank) + 2 * PACKAGE_SHADOW_MARGIN,
                                 package_height(bank) + 2 * PACKAGE_SHADOW_MARGIN)
        points.extend(world_point(bank, *point) for point in body)
        for mark in bank["markings"]:
            corners = text_corners(mark["text"], PACKAGE_MARK_SIZE)
            points.extend(world_point(bank, *world_point(mark, *point)) for point in corners)
        for mark in bank.get("silkscreen", []):
            corners = text_corners(mark["text"], MARK_SIZE)
            points.extend(world_point(mark, *point) for point in corners)
        refdes = refdes_pose(bank)
        if refdes:
            corners = text_corners(bank["id"], REFDES_SIZE)
            points.extend(world_point(refdes, *point) for point in corners)
        for left, right, y, direction, lines in bit_field_layout(bank, mode or {}):
            for x in (left - 1, right + 1):
                points.extend(world_point(bank, x, level) for level in (y, y + 13 * direction))
            center = (left + right) / 2
            for line, line_y, size, _ in lines:
                corners = rectangle_corners(len(line) * size * 0.8, size * 1.5)
                points.extend(world_point(bank, x + center, y + line_y) for x, y in corners)
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs), max(ys)


def svg_element(parent, tag, **attributes):
    formatted = {key.replace("_", "-"): number(value) if isinstance(value, (int, float)) else value
                 for key, value in attributes.items()}
    return ET.SubElement(parent, tag, formatted)


def svg_text(parent, value, x, y, size, weight="normal", **attributes):
    svg_element(parent, "text", x=x, y=y, font_size=size, font_weight=weight,
                dominant_baseline="central", **attributes).text = value


def draw_definitions(root):
    defs = svg_element(root, "defs")
    shadows = (
        ("package-shadow", 4, 4, 2.5, 0.45),
        ("tab-shadow", 1.4, 2, 1.4, 0.45),
    )
    for name, dx, dy, blur, opacity in shadows:
        shadow = svg_element(defs, "filter", id=name, x="-30%", y="-30%",
                             width="160%", height="160%")
        svg_element(shadow, "feDropShadow", dx=dx, dy=dy, stdDeviation=blur,
                    flood_color="#000", flood_opacity=opacity)

    well = svg_element(defs, "linearGradient", id="well-red")
    for offset, color in (("0%", "#870000"), ("22%", "#da0500"), ("55%", "#ea0900"),
                          ("83%", "#d40600"), ("100%", "#830000")):
        svg_element(well, "stop", offset=offset, stop_color=color)

    recess = svg_element(defs, "linearGradient", id="well-recess", x2="0%", y2="100%")
    for offset, opacity in (("0%", 0.45), ("10%", 0), ("90%", 0), ("100%", 0.55)):
        svg_element(recess, "stop", offset=offset, stop_color="#400000", stop_opacity=opacity)

    bevel = svg_element(defs, "linearGradient", id="corner-bevel", x2="100%", y2="100%")
    for offset, color in (("0%", "#d5d5d5"), ("50%", "#b8b8b8"), ("100%", "#777")):
        svg_element(bevel, "stop", offset=offset, stop_color=color)


def draw_bank(parent, bank, states):
    width = package_width(bank)
    group = svg_element(parent, "g", data_bank=bank["id"],
                        transform=f"translate({number(bank['x'])} {number(bank['y'])}) "
                                  f"{rotation(bank['rotation'])}", fill="#000")
    ET.SubElement(group, "title").text = bank["id"]
    left, right = -width / 2, width / 2
    height = package_height(bank)
    scale_y = height / GUIDE_FACE_HEIGHT
    top, bottom = -height / 2, height / 2
    svg_element(group, "rect", x=left, y=top, width=width, height=height,
                fill="#aaa", filter="url(#package-shadow)")
    upper = min(39, width / 3)
    lower = min(30, width / 3)
    svg_element(group, "path", d=f"M{right - upper} {top} H{right} V{top + upper} Z",
                fill="url(#corner-bevel)")
    svg_element(group, "path", d=f"M{left} {bottom - lower} V{bottom} H{left + lower} Z",
                fill="url(#corner-bevel)")
    svg_element(group, "line", x1=right - upper, y1=top, x2=right, y2=top + upper,
                stroke="#000", stroke_width=2.8)
    svg_element(group, "line", x1=left, y1=bottom - lower, x2=left + lower, y2=bottom,
                stroke="#000", stroke_width=2.8)
    svg_element(group, "rect", x=left, y=top, width=width, height=height,
                fill="none", stroke="#000", stroke_width=4)

    on_direction = edge_sign(bank["on_edge"])
    default_number_edge = "bottom" if bank["on_edge"] == "top" else "top"
    number_y = edge_sign(bank.get("number_edge", default_number_edge)) * 80 * scale_y
    track_top = -TRAVEL_HEIGHT * scale_y / 2
    for index, label in enumerate(bank["positions"]):
        state = states.get(label)
        x = position_x(bank, index)
        position = svg_element(group, "g", data_position=label)
        name = f"{bank['id']}, position {label}"
        track = {"x": x - TRACK_WIDTH / 2, "y": track_top, "width": TRACK_WIDTH,
                 "height": TRAVEL_HEIGHT * scale_y}
        ET.SubElement(position, "title").text = f"{name}, {state or 'position locator'}"
        if state is None:
            svg_element(position, "rect", **track, fill="#c3c3c3", stroke="#747474",
                        stroke_width=2)
        else:
            position.set("data-state", state)
            svg_element(position, "rect", **track, fill="url(#well-red)")
            svg_element(position, "rect", **track, fill="url(#well-recess)", stroke="#000",
                        stroke_width=2.8)
            travel = on_direction * (1 if state == "ON" else -1)
            tab_y = (travel * TAB_TRAVEL - TAB_HEIGHT / 2) * scale_y
            svg_element(position, "rect", x=x - TRACK_WIDTH / 2, y=tab_y, width=TRACK_WIDTH,
                        height=TAB_HEIGHT * scale_y, fill="#fff", stroke="#000", stroke_width=3,
                        filter="url(#tab-shadow)")
        size = min(25, 25 * scale_y, 44 / len(label))
        svg_text(position, label, x, number_y, size, "bold", text_anchor="middle")

    svg_element(group, "line", x1=position_x(bank, 0) - TRACK_WIDTH / 2,
                x2=position_x(bank, len(bank["positions"]) - 1) + TRACK_WIDTH / 2,
                y1=0, y2=0, stroke="#000", stroke_width=0.75,
                stroke_dasharray="6 3")
    for mark in bank["markings"]:
        weight = "normal" if mark["text"] == "WE" else "bold"
        svg_text(group, mark["text"], mark["x"], mark["y"], min(PACKAGE_MARK_SIZE, PACKAGE_MARK_SIZE * scale_y), weight,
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
    svg_text(parent, bank["id"], x, y, REFDES_SIZE, "bold", text_anchor="middle",
             data_refdes=bank["id"], transform=rotation(refdes.get("rotation", 0), x, y))


def wrap(text, width, size):
    max_characters = max(16, int((width - 2 * MARGIN) / (0.58 * size)))
    return textwrap.wrap(text, max_characters, break_long_words=False, break_on_hyphens=False)


def positions_in_state(bank, states, state):
    return [label for label in bank["positions"] if states.get(label) == state]


def has_selectors(mode):
    return any("role" in field for fields in mode.get("fields", {}).values() for field in fields)


def changed_field_runs(bank, field, states, baseline):
    positions = set(field["positions"])
    runs = []
    run = []
    for position in bank["positions"]:
        if position in positions and states[position] != baseline[position]:
            run.append(position)
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    for run in runs:
        value = states[run[0]] if len(run) == 1 else ", ".join(f"{pos} {states[pos]}" for pos in run)
        yield {**field, "positions": run, "value": value}


def selector_mode(banks, mode, baseline):
    settings = {}
    fields = {}
    other_changes = False
    for bank in banks:
        bank_id = bank["id"]
        states = mode["settings"][bank_id]
        entries = [field for field in mode.get("fields", {}).get(bank_id, []) if "role" in field]
        if baseline is not None:
            previous = baseline["settings"][bank_id]
            selectors = {pos for field in entries for pos in field["positions"]}
            other_changes = other_changes or any(previous[pos] != states[pos] for pos in states.keys() - selectors)
            entries = [run for field in entries for run in changed_field_runs(bank, field, states, previous)]
        fields[bank_id] = entries
        settings[bank_id] = {pos: states[pos] for field in entries for pos in field["positions"]}

    if baseline is None:
        notes = [mode["selector_note"]] if "selector_note" in mode else []
    else:
        notes = [] if any(settings.values()) else ["The boot selector settings already match."]
        if other_changes:
            notes.append("Other switch positions also differ. Consult the full mode settings.")
    return {
        "id": mode["id"], "title": mode["title"], "settings": settings, "fields": fields,
        "_selector_headings": settings.keys(), "_selector_notes": notes, "notes": mode.get("notes", []),
    }


def view_label(mode, *, selectors, baseline):
    if baseline is not None:
        return f"Boot selector changes from {baseline['title']}"
    if selectors:
        return "Boot selector settings"
    return "Full switch settings" if has_selectors(mode) else ""


def diagram_notes(mode, selectors):
    if selectors:
        return mode["_selector_notes"]
    return [mode["selector_note"]] if "selector_note" in mode else []


def render_svg(document, modes, *, selectors=False, baseline=None):
    banks = align_bank_headings(document["banks"])
    bounds = [diagram_bounds(banks, mode) for mode in modes]
    left = min(box[0] for box in bounds)
    right = max(box[2] for box in bounds)
    width = max(480, math.ceil(right - left + 2 * MARGIN))
    board_x = (width - (right - left)) / 2 - left
    face_left = min(world_point(bank, x, y)[0] for bank in banks
                    for x, y in rectangle_corners(package_width(bank), package_height(bank)))
    heading_x = max(MARGIN, min(board_x + face_left, width / 4))
    board_label = f"{document['board']} {document['revision']}"
    title = " / ".join(mode["title"] for mode in modes)
    root = ET.Element("svg", {"xmlns": SVG_NS, "width": str(width), "role": "img",
                              "data-view": "selectors" if selectors else "full",
                              "aria-labelledby": "diagram-title diagram-description"})
    if baseline is not None:
        root.set("data-from-mode", baseline["id"])
    ET.SubElement(root, "title", {"id": "diagram-title"}).text = f"{board_label} — {title}"
    description = [document["view"]]
    for mode in modes:
        description.append(mode["title"])
        label = view_label(mode, selectors=selectors, baseline=baseline)
        if label:
            description.append(label + ".")
        description.extend(diagram_notes(mode, selectors))
        for bank in banks:
            states = mode["settings"][bank["id"]]
            if not states:
                continue
            on = positions_in_state(bank, states, "ON")
            off = positions_in_state(bank, states, "OFF")
            description.append(f"{bank['id']}. ON: {', '.join(on) or 'none'}. "
                               f"OFF: {', '.join(off) or 'none'}.")
    ET.SubElement(root, "desc", {"id": "diagram-description"}).text = " ".join(description)
    draw_definitions(root)
    background = svg_element(root, "rect", width=width, fill="#fff")

    y = MARGIN
    for mode, (_, top, _, bottom) in zip(modes, bounds):
        panel = svg_element(root, "g", data_mode=mode["id"], font_family=FONT_FAMILY, fill="#000")
        heading = f"{mode['title']} – {board_label}"
        for line in wrap(heading, width - heading_x + MARGIN, 21):
            svg_text(panel, line, heading_x, y + 9, 21, "bold", text_decoration="underline")
            y += 26
        label = view_label(mode, selectors=selectors, baseline=baseline)
        if label:
            for line in wrap(label, width - heading_x + MARGIN, 15):
                svg_text(panel, line, heading_x, y + 6, 15, "bold")
                y += 19
        for note in diagram_notes(mode, selectors):
            for line in wrap(note, width - heading_x + MARGIN, 14):
                svg_text(panel, line, heading_x, y + 6, 14)
                y += 18
        y += 5
        board = svg_element(panel, "g", transform=f"translate({number(board_x)} {number(y - top)})")
        for bank in banks:
            draw_bank(board, bank, mode["settings"][bank["id"]])
        for bank in banks:
            draw_silkscreen(board, bank)
            draw_refdes(board, bank)
        draw_bit_fields(board, banks, mode)
        y += bottom - top + MARGIN

    height = math.ceil(y)
    root.set("height", str(height))
    root.set("viewBox", f"0 0 {width} {height}")
    background.set("height", str(height))
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def markdown_text(value):
    return re.sub(r"([\\`*_{}\[\]<>|])", r"\\\1", value)


def render_markdown(document, mode, *, stem=None, selectors=False, baseline=None):
    stem = stem if stem is not None else mode["id"]
    lines = [
        f"# {markdown_text(mode['title'])}",
        "",
        f"{markdown_text(document['board'])} {markdown_text(document['revision'])} · "
        f"{markdown_text(document['view'])}",
        "",
    ]
    label = view_label(mode, selectors=selectors, baseline=baseline)
    if label:
        lines.extend((f"**{markdown_text(label)}**", ""))
    notes = [*mode.get("notes", []), *diagram_notes(mode, selectors)]
    for note in notes:
        lines.extend((markdown_text(note), ""))
    if selectors and any(mode["settings"].values()):
        lines.extend(("Gray slots are position locators.", ""))
    alt = f"{mode['title']} switch positions"
    if label:
        alt += f" · {label}"
    lines.extend((f"![{markdown_text(alt)}]({stem}.svg)", ""))
    if any(mode["settings"].values()):
        lines.extend(("| Bank | ON positions | OFF positions |", "| --- | --- | --- |"))
    for bank in document["banks"]:
        states = mode["settings"][bank["id"]]
        if not states:
            continue
        on = ", ".join(map(markdown_text, positions_in_state(bank, states, "ON")))
        off = ", ".join(map(markdown_text, positions_in_state(bank, states, "OFF")))
        lines.append(f"| {markdown_text(bank['id'])} | {on or 'None'} | {off or 'None'} |")

    lines.extend(("", "<details><summary>References</summary>", ""))
    for bank in document["banks"]:
        bits = bank.get("bits", {})
        states = mode["settings"][bank["id"]]
        pairs = [f"{markdown_text(pos)}→{markdown_text(str(bits[pos]))}"
                 for pos in bank["positions"] if pos in bits and pos in states]
        if pairs:
            lines.extend((f"{markdown_text(bank['id'])} position → boot bit: " + ", ".join(pairs), ""))
    for source in document["sources"]:
        label = markdown_text(source["label"])
        reference = f"[{label}](<{source['url']}>)" if "url" in source else label
        lines.append(f"- {reference}")
    lines.extend(("", "</details>"))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="JSON file with board, banks and boot modes")
    parser.add_argument("--output", required=True, type=Path, help="directory for SVG and Markdown")
    parser.add_argument("--only", metavar="MODE", help="render only the selected mode ID")
    parser.add_argument("--sheet", action="store_true", help="also write a combined SVG for each selected view")
    parser.add_argument("--view", choices=("full", "selectors", "both"), default="both",
                        help="render full settings, boot selectors, or both where available (default)")
    parser.add_argument("--from-mode", metavar="MODE",
                        help="show selector changes from this mode (requires --only and --view selectors)")
    args = parser.parse_args()

    try:
        document = load_manifest(args.manifest)
        modes = [mode for mode in document["modes"] if args.only is None or mode["id"] == args.only]
        require(modes, f"unknown mode: {args.only}")
        baseline = None
        if args.from_mode is not None:
            require(args.only and args.view == "selectors",
                    "--from-mode requires --only and --view selectors")
            baseline = next((mode for mode in document["modes"] if mode["id"] == args.from_mode), None)
            require(baseline is not None, f"unknown baseline mode: {args.from_mode}")

        views = []
        if args.view != "selectors":
            views.append(("", False, modes))
        if args.view != "full":
            focused = [selector_mode(document["banks"], mode, baseline)
                       for mode in modes if has_selectors(mode)]
            require(focused or args.view != "selectors",
                    "selector view requires fields with a primary or backup role in a selected mode")
            if focused:
                suffix = f"_from_{baseline['id']}_selectors" if baseline is not None else "_selectors"
                views.append((suffix, True, focused))

        rendered = {}
        for suffix, selectors, view_modes in views:
            view_options = {"selectors": selectors, "baseline": baseline}
            for mode in view_modes:
                stem = mode["id"] + suffix
                rendered[f"{stem}.svg"] = render_svg(document, [mode], **view_options)
                rendered[f"{stem}.md"] = render_markdown(document, mode, stem=stem, **view_options)
            if args.sheet:
                rendered[f"boot_modes{suffix}.svg"] = render_svg(document, view_modes, **view_options)
        args.output.mkdir(parents=True, exist_ok=True)
        for filename, content in rendered.items():
            (args.output / filename).write_text(content, encoding="utf-8")
    except (ValueError, OSError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    main()
