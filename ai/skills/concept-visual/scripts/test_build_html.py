import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent / "build_html.py"
spec = importlib.util.spec_from_file_location("build_html", SCRIPT_PATH)
build_html = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(build_html)


SAMPLE_SVG = """<svg viewBox="0 0 1120 680" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <marker id="arrow-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="var(--ink)"/>
    </marker>
    <marker id="arrow-focal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="var(--focal)"/>
    </marker>
  </defs>
  <line x1="64" y1="100" x2="300" y2="100" stroke="var(--ink)" stroke-width="2" marker-end="url(#arrow-ink)"/>
  <text x="64" y="80" class="t-title f-focal">測試概念</text>
</svg>"""


class TestBuildHtml(unittest.TestCase):
    def test_focal_presets_applied_to_html(self):
        with tempfile.TemporaryDirectory() as td:
            for preset, expected_hex in [
                ("vermilion", "#D9381E"),
                ("cobalt", "#0052CC"),
                ("forest", "#0D7A5F"),
            ]:
                out = Path(td) / f"{preset}.html"
                rc = build_html.main(
                    ["--title", "測試", "--focal", preset, "--svg", "-", "--output", str(out)]
                ) if False else None
                # Call API directly with focal preset
                build_html.build_html("測試", "", SAMPLE_SVG, out, focal=preset)
                content = out.read_text(encoding="utf-8")
                self.assertIn(expected_hex, content)

    def test_emit_svg_resolves_css_variables_and_embeds_bg(self):
        with tempfile.TemporaryDirectory() as td:
            html_out = Path(td) / "concept.html"
            svg_out = Path(td) / "concept.svg"
            res = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT_PATH),
                    "--title",
                    "測試概念",
                    "--focal",
                    "cobalt",
                    "--svg",
                    "-",
                    "--output",
                    str(html_out),
                    "--emit-svg",
                    str(svg_out),
                ],
                input=SAMPLE_SVG,
                text=True,
                capture_output=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(svg_out.exists())
            svg_text = svg_out.read_text(encoding="utf-8")
            # Valid XML
            root = ET.fromstring(svg_text)
            self.assertEqual(root.tag.split("}")[-1], "svg")
            # No unresolved var(--...) left in standalone SVG
            self.assertNotIn("var(--", svg_text)
            # Cobalt focal hex resolved
            self.assertIn("#0052CC", svg_text)
            # Solid light paper background embedded
            self.assertIn('fill="#FFFFFF"', svg_text)

    def test_lint_warns_on_arrow_color_mismatch_without_blocking(self):
        bad_arrow_svg = """<svg viewBox="0 0 1120 680" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arrow-focal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6">
              <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="var(--focal)"/>
            </marker>
          </defs>
          <line x1="10" y1="10" x2="100" y2="10" stroke="var(--ink-muted)" marker-end="url(#arrow-focal)"/>
        </svg>"""
        warnings = build_html.lint_svg(bad_arrow_svg)
        self.assertTrue(any("箭桿" in w or "marker" in w for w in warnings), warnings)

        # Verify CLI warns on stderr yet still succeeds (exit 0)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out.html"
            res = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), "--title", "測試", "--svg", "-", "--output", str(out)],
                input=bad_arrow_svg,
                text=True,
                capture_output=True,
            )
            self.assertEqual(res.returncode, 0)
            self.assertIn("[WARN]", res.stderr)
            self.assertTrue(out.exists())

    def test_lint_warns_on_t_class_with_fill_attribute(self):
        bad_fill_svg = """<svg viewBox="0 0 1120 680" xmlns="http://www.w3.org/2000/svg">
          <text x="50" y="50" class="t-node" fill="var(--focal)">標題</text>
        </svg>"""
        warnings = build_html.lint_svg(bad_fill_svg)
        self.assertTrue(any("fill=" in w for w in warnings), warnings)

    def test_lint_warns_on_hardcoded_hex_color(self):
        hex_svg = """<svg viewBox="0 0 1120 680" xmlns="http://www.w3.org/2000/svg">
          <rect x="10" y="10" width="50" height="50" fill="#123456"/>
        </svg>"""
        warnings = build_html.lint_svg(hex_svg)
        self.assertTrue(any("#123456" in w for w in warnings), warnings)

    def test_lint_clean_svg_produces_zero_warnings(self):
        self.assertEqual(build_html.lint_svg(SAMPLE_SVG), [])

    def test_invalid_xml_and_missing_viewbox_still_fail_hard(self):
        with self.assertRaises(ValueError):
            build_html.validate_svg("<svg><rect/></svg>")
        with self.assertRaises(ValueError):
            build_html.validate_svg("<svg viewBox='0 0 10 10'><rect></svg>")


if __name__ == "__main__":
    unittest.main()
