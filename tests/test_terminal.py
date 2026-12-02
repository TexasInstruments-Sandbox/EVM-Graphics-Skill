"""Transcript content must survive coloring, timing markup and XML serialization."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


SCRIPT = Path(__file__).resolve().parents[1] / "skills/terminal-graphics/scripts/render_terminal.py"
SVG = "{http://www.w3.org/2000/svg}"
SPACE = "{http://www.w3.org/XML/1998/namespace}space"


def render(transcript, *flags):
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "console.svg"
        subprocess.run([sys.executable, str(SCRIPT), "-", "--output", str(output), *flags],
                       input=transcript.encode(), check=True, capture_output=True)
        return ET.parse(output).getroot()


def transcript_rows(svg):
    return [row for row in svg.iter(SVG + "text") if row.get(SPACE) == "preserve"]


class TerminalTest(unittest.TestCase):
    def test_animated_text_matches_static_fallback(self):
        transcript = "=> echo  界 & <ready>\n    .-\t-.  \n\n\x1b[38;2;50;140;210mok\nnext\x1b[0m"
        expected = ["=> echo  界 & <ready>", "    .-  -.  ", "", "ok", "next"]
        for flags in [(), ("--animate", "--cursor", "blink")]:
            with self.subTest(flags=flags):
                rows = transcript_rows(render(transcript, *flags))
                self.assertEqual(["".join(row.itertext()) for row in rows], expected)
                for row in rows[-2:]:
                    self.assertEqual(row.find(SVG + "tspan").get("fill"), "#328cd2")

    def test_explicit_output_is_never_typed(self):
        panel = {"title": "Serial", "lines": [{"output": "# console ready"}]}
        svg = render(json.dumps({"panels": [panel]}), "--format", "json", "--animate", "--cursor", "none")
        row, = transcript_rows(svg)
        self.assertEqual("".join(row.itertext()), "# console ready")
        self.assertEqual(list(row.iter(SVG + "set")), [row.find(SVG + "set")])


if __name__ == "__main__":
    unittest.main()
