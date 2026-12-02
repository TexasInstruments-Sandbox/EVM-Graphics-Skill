#!/usr/bin/env python3
"""Sample local SVG/SMIL scenes into single-play GIFs and full-color PNG posters."""
# The encoder adapts the Texas Instruments TOBI artwork renderer.
# Its upstream license is bundled in ../assets/tmds62levm/TOBI-LICENSE.
import argparse
from hashlib import sha256
import json
from math import isclose
import mimetypes
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree

from PIL import Image
from playwright.sync_api import sync_playwright


def input_file(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Missing project file: {name}")
    return path


def serve_inputs(context, paths):
    """Use one local origin so photo layers and SVG symbol references work offline."""
    failures = []

    def serve(route):
        parsed = urlsplit(route.request.url)
        name = unquote(parsed.path).removeprefix("/")
        if parsed.netloc != "evm.invalid" or name not in paths:
            failures.append(route.request.url)
            route.abort()
            return
        path = paths[name]
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        route.fulfill(path=path, content_type=content_type)

    context.route("**/*", serve)
    return failures


def shared_palette(files, size, fps, accent):
    """Keep static photo colors stable and preserve small bright indicators."""
    sample = files[::max(1, fps // 2)] + [files[-1]]
    w = min(384, size[0])
    h = max(1, round(w * size[1] / size[0]))
    swatch = Image.new("RGB", (w, h * len(sample)))
    for row, file in enumerate(sample):
        with Image.open(file) as image:
            swatch.paste(image.convert("RGB").resize((w, h), Image.Resampling.NEAREST), (0, h * row))

    highlights = []
    if accent:
        index = {"red": 0, "green": 1, "blue": 2}[accent]
        # Full-resolution colors capture bright LED packages lost in the thumbnail.
        others = [i for i in range(3) if i != index]
        with Image.open(files[-1]) as last:
            colors = last.convert("RGB").getcolors(size[0] * size[1])
        for _, color in colors:
            value = color[index]
            if value > 175 and value - color[others[0]] > 6 and value - color[others[1]] > 30:
                highlights.append(color)

    reserved = min(24, len(highlights))
    base = swatch.quantize(colors=255 - reserved)
    if reserved:
        lights = Image.new("RGB", (len(highlights), 1))
        lights.putdata(highlights)
        extra = lights.quantize(colors=reserved).getpalette()[:3 * reserved]
        base.putpalette(base.getpalette()[:3 * (255 - reserved)] + extra)
    return base


def encode(files, dest, size, fps, accent):
    palette = shared_palette(files, size, fps, accent)
    indexed = []
    for path in files:
        with Image.open(path) as image:
            indexed.append(image.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE))
    indexed[0].save(dest, save_all=True, append_images=indexed[1:], duration=1000 // fps,
                    disposal=1, optimize=True, palette=palette.getpalette())
    with Image.open(dest) as gif:
        duration = 0
        for frame in range(gif.n_frames):
            gif.seek(frame)
            duration += gif.info["duration"]
        if gif.size != size or "loop" in gif.info or duration != len(files) * (1000 // fps):
            raise ValueError(f"Unexpected GIF geometry, looping or duration: {dest}")


def render_scene(browser, root, spec, files, out, fps, accent):
    name = spec["svg"]
    svg = input_file(root, name)
    seconds = spec["seconds"]
    count = round(seconds * fps)
    if seconds < 0 or not isclose(count, seconds * fps):
        raise ValueError(f"{name}: duration must contain a whole number of frames")
    attrs = ElementTree.parse(svg).getroot().attrib
    w, h = (int(attrs[key]) for key in ("width", "height"))
    if min(w, h) < 1:
        raise ValueError(f"{name}: SVG width and height must be positive")
    with browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1,
                             service_workers="block") as context:
        failures = serve_inputs(context, {**files, name: svg})
        page = context.new_page()
        page.goto("http://evm.invalid/" + quote(name), wait_until="networkidle")
        page.evaluate("document.fonts.ready")
        page.evaluate("document.documentElement.pauseAnimations()")
        with TemporaryDirectory(dir=out) as tmp:
            temp = Path(tmp)
            frames = []
            for index in range(max(count, 1)):
                page.evaluate("""t => {
                    document.documentElement.setCurrentTime(t);
                    return new Promise(resolve => requestAnimationFrame(() => resolve()));
                }""", index / fps)
                frame = temp / f"{index:06d}.png"
                page.screenshot(path=frame)
                frames.append(frame)
            if failures:
                raise ValueError(f"Undeclared scene assets: {', '.join(sorted(set(failures)))}")
            if count:
                gif = temp / (svg.stem + ".gif")
                encode(frames, gif, (w, h), fps, accent)
                gif.replace(out / gif.name)
            poster = out / (svg.stem + ".png")
            frames[-1].replace(poster)
            print(f"{name}: {w} × {h}, {count} animation frames, {poster}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="scene project JSON")
    parser.add_argument("--only", action="append", help="scene key; repeatable (default: all)")
    parser.add_argument("--output", type=Path, required=True, help="directory for GIFs and posters")
    parser.add_argument("--chrome", help="path to an installed Chromium executable")
    args = parser.parse_args()
    root = args.manifest.resolve().parent
    config = json.loads(args.manifest.read_text())
    fps = config.get("fps", 25)
    if not isinstance(fps, int) or fps < 1 or 100 % fps:
        parser.error("fps must divide 100 for whole GIF centiseconds per frame")
    accent = config.get("accent_channel")
    if accent not in (None, "red", "green", "blue"):
        parser.error("accent_channel supports red, green or blue")
    assets = {}
    for name, expected in config.get("assets", {}).items():
        path = input_file(root, name)
        if sha256(path.read_bytes()).hexdigest() != expected:
            parser.error(f"asset SHA-256 mismatch: {name}")
        assets[name] = path
    selected = args.only or config["scenes"]
    unknown = set(selected).difference(config["scenes"])
    if unknown:
        parser.error(f"unknown scene(s): {', '.join(sorted(unknown))}")
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chrome)
        for key in selected:
            render_scene(browser, root, config["scenes"][key], assets, args.output, fps, accent)
        browser.close()


if __name__ == "__main__":
    main()
