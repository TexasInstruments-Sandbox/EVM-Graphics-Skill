#!/usr/bin/env python3
"""Extract timestamped inspection frames from a decoded GIF, including its holds."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gif", type=Path)
    cli.add_argument("--at", nargs="+", type=float, required=True, metavar="SECONDS")
    cli.add_argument("--crop", nargs=4, type=int, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"))
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    if min(args.at) < 0:
        cli.error("sample times must be nonnegative")
    samples = sorted(set(round(t * 1000) for t in args.at))
    with Image.open(args.gif) as gif:
        box = args.crop or (0, 0, *gif.size)
        x0, y0, x1, y1 = box
        if not (0 <= x0 < x1 <= gif.width and 0 <= y0 < y1 <= gif.height):
            cli.error("crop must lie inside the GIF")
        frames = []
        start = 0
        for index in range(gif.n_frames):
            gif.seek(index)
            end = start + gif.info["duration"]
            while len(frames) < len(samples) and samples[len(frames)] < end:
                frames.append(gif.convert("RGB").crop(box))
            start = end
        if len(frames) != len(samples):
            cli.error(f"all sample times must be less than {start / 1000:g}s")
    thumb_w = min(420, x1 - x0)
    thumb_h = max(1, round(thumb_w * (y1 - y0) / (x1 - x0)))
    cols = min(3, len(samples))
    rows = (len(samples) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + 25)), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (timestamp, frame) in enumerate(zip(samples, frames)):
        x, y = i % cols * thumb_w, i // cols * (thumb_h + 25)
        draw.text((x + 5, y + 5), f"{timestamp / 1000:g} s", fill="black")
        sheet.paste(frame.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS), (x, y + 25))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)


if __name__ == "__main__":
    main()
