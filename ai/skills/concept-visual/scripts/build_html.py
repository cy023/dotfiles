#!/usr/bin/env python3
"""Wrap a validated SVG concept diagram into a standalone Swiss / Feynman editorial HTML viewer
with Light/Dark toggle, SVG/PNG export, non-blocking SVG linter, standalone SVG emission, and optional screenshot."""

from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

FOCAL_PRESETS: dict[str, dict[str, tuple[str, str]]] = {
    "vermilion": {
        "light": ("#D9381E", "#FDF0ED"),
        "dark": ("#F05A3E", "#2D1C19"),
    },
    "cobalt": {
        "light": ("#0052CC", "#EDF3FD"),
        "dark": ("#5B9BFF", "#1B2840"),
    },
    "forest": {
        "light": ("#0D7A5F", "#EBF6F2"),
        "dark": ("#45B89A", "#192F2A"),
    },
}

FONT_SANS = '"Noto Sans TC", "PingFang TC", "Helvetica Neue", "Microsoft JhengHei", system-ui, sans-serif'
FONT_MONO = '"JetBrains Mono", "SFMono-Regular", "Fira Code", Consolas, monospace'

_T_CLASS_RE = re.compile(r"\bt-(?:kicker|title|sub|node|cap|micro|mono|footer)\b")
_URL_ID_RE = re.compile(r"url\(\s*#([^)\s]+)\s*\)")
_HEX_COLOR_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
_ALLOWED_HEX = {"#fff", "#ffffff", "#000", "#000000"}


def _palette_tokens(focal: str = "vermilion", theme: str = "light") -> dict[str, str]:
    if focal not in FOCAL_PRESETS:
        raise ValueError(f"不支援的 focal 預設：{focal}（可選：{', '.join(FOCAL_PRESETS)}）")
    focal_hex, focal_soft = FOCAL_PRESETS[focal][theme]
    if theme == "dark":
        base = {
            "--font-sans": FONT_SANS,
            "--font-mono": FONT_MONO,
            "--bg": "#14171C",
            "--surface": "#1A1E25",
            "--surface-soft": "#1F242C",
            "--ink": "#F1F3F5",
            "--ink-secondary": "#C5CBD3",
            "--ink-muted": "#8B93A0",
            "--line": "#2E3540",
            "--line-strong": "#E6E9ED",
            "--focal": focal_hex,
            "--focal-soft": focal_soft,
        }
    else:
        base = {
            "--font-sans": FONT_SANS,
            "--font-mono": FONT_MONO,
            "--bg": "#FFFFFF",
            "--surface": "#FFFFFF",
            "--surface-soft": "#F5F6F8",
            "--ink": "#111315",
            "--ink-secondary": "#3A4049",
            "--ink-muted": "#6C7480",
            "--line": "#D8DCE2",
            "--line-strong": "#111315",
            "--focal": focal_hex,
            "--focal-soft": focal_soft,
        }
    base["--accent"] = base["--focal"]
    base["--accent-soft"] = base["--focal-soft"]
    base["--warm"] = base["--focal"]
    base["--warm-soft"] = base["--focal-soft"]
    base["--teal"] = base["--ink"]
    base["--teal-soft"] = base["--surface-soft"]
    return base


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-Hant" data-theme="light">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{page_title}</title>
  <style>
    :root {{
      --font-sans: {font_sans};
      --font-mono: {font_mono};

      /* Swiss / Feynman Monochrome + Single Focal Accent ({focal_name}, Light: Crisp Monograph) */
      --page-bg: #F1F2F4;
      --bg: #FFFFFF;
      --surface: #FFFFFF;
      --surface-soft: #F5F6F8;
      --ink: #111315;
      --ink-secondary: #3A4049;
      --ink-muted: #6C7480;
      --line: #D8DCE2;
      --line-strong: #111315;
      --focal: {focal_light};
      --focal-soft: {focal_soft_light};

      --accent: var(--focal);
      --accent-soft: var(--focal-soft);
      --warm: var(--focal);
      --warm-soft: var(--focal-soft);
      --teal: var(--ink);
      --teal-soft: var(--surface-soft);

      --shadow: 0 10px 32px rgba(17, 19, 21, 0.06);
    }}

    [data-theme="dark"] {{
      /* Swiss / Feynman Monochrome + Single Focal Accent ({focal_name}, Dark: Obsidian Ink) */
      --page-bg: #0D0F12;
      --bg: #14171C;
      --surface: #1A1E25;
      --surface-soft: #1F242C;
      --ink: #F1F3F5;
      --ink-secondary: #C5CBD3;
      --ink-muted: #8B93A0;
      --line: #2E3540;
      --line-strong: #E6E9ED;
      --focal: {focal_dark};
      --focal-soft: {focal_soft_dark};

      --accent: var(--focal);
      --accent-soft: var(--focal-soft);
      --warm: var(--focal);
      --warm-soft: var(--focal-soft);
      --teal: var(--ink);
      --teal-soft: var(--surface-soft);

      --shadow: 0 18px 48px rgba(0, 0, 0, 0.45);
    }}

    * {{ box-sizing: border-box; }}

    body {{
      margin: 0;
      min-height: 100vh;
      background: var(--page-bg);
      color: var(--ink);
      font-family: var(--font-sans);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 24px 20px 32px;
      transition: background 0.2s ease, color 0.2s ease;
    }}

    .toolbar {{
      width: 100%;
      max-width: 1120px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 12px;
      flex-wrap: wrap;
    }}

    .meta-title {{
      font-family: var(--font-mono);
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-muted);
      letter-spacing: 0.04em;
      text-transform: uppercase;
    }}

    .actions {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    button {{
      appearance: none;
      border: 1px solid var(--line);
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 12.5px;
      font-weight: 500;
      padding: 6px 12px;
      border-radius: 6px;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, transform 0.1s ease;
    }}

    button:hover {{
      border-color: var(--ink);
    }}

    button:active {{
      transform: translateY(1px);
    }}

    .stage {{
      width: 100%;
      max-width: 1120px;
      background: var(--bg);
      border: 1px solid var(--line);
      border-radius: 6px;
      box-shadow: var(--shadow);
      overflow: hidden;
      transition: background 0.2s ease, border-color 0.2s ease;
    }}

    .stage svg {{
      display: block;
      width: 100%;
      height: auto;
      font-family: var(--font-sans);
    }}

    /* Swiss / Feynman Editorial Typography Classes */
    .t-kicker {{ font-family: var(--font-mono); font-size: 11px; font-weight: 600; letter-spacing: 0.12em; fill: var(--ink-muted); }}
    .t-title  {{ font-family: var(--font-sans); font-size: 28px; font-weight: 700; letter-spacing: -0.01em; fill: var(--ink); }}
    .t-sub    {{ font-family: var(--font-sans); font-size: 15.5px; font-weight: 400; fill: var(--ink-secondary); }}
    .t-node   {{ font-family: var(--font-sans); font-size: 17px; font-weight: 700; fill: var(--ink); }}
    .t-cap    {{ font-family: var(--font-sans); font-size: 13.5px; font-weight: 400; fill: var(--ink-muted); }}
    .t-micro  {{ font-family: var(--font-sans); font-size: 12px; font-weight: 600; fill: var(--ink-muted); }}
    .t-mono   {{ font-family: var(--font-mono); font-size: 12.5px; font-weight: 500; fill: var(--ink); }}
    .t-footer {{ font-family: var(--font-sans); font-size: 13.5px; font-weight: 400; fill: var(--ink-secondary); }}

    /* Semantic fill overrides (always win over typography defaults) */
    .f-ink       {{ fill: var(--ink); }}
    .f-secondary {{ fill: var(--ink-secondary); }}
    .f-muted     {{ fill: var(--ink-muted); }}
    .f-focal     {{ fill: var(--focal); }}
    .f-accent    {{ fill: var(--focal); }}
    .f-warm      {{ fill: var(--focal); }}
    .f-teal      {{ fill: var(--ink); }}
    .f-white     {{ fill: #FFFFFF; }}
    .f-bg        {{ fill: var(--bg); }}
  </style>
</head>
<body>
  <header class="toolbar">
    <div class="meta-title">CONCEPT VISUAL · {page_title}</div>
    <div class="actions">
      <button id="btn-theme" type="button" title="切換淺色／深色模式">深色模式</button>
      <button id="btn-svg" type="button" title="匯出獨立向量 SVG">下載 SVG</button>
      <button id="btn-png" type="button" title="匯出 2x 高解析度 PNG">下載 PNG (2x)</button>
    </div>
  </header>

  <main class="stage" id="stage">
    {svg_markup}
  </main>

  <script>
    const root = document.documentElement;
    const themeBtn = document.getElementById("btn-theme");
    const slug = {slug_js};

    function syncThemeLabel() {{
      const dark = root.getAttribute("data-theme") === "dark";
      themeBtn.textContent = dark ? "淺色模式" : "深色模式";
    }}

    if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {{
      root.setAttribute("data-theme", "dark");
    }}
    syncThemeLabel();

    themeBtn.addEventListener("click", () => {{
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      syncThemeLabel();
    }});

    function buildStandaloneSvgString() {{
      const orig = document.querySelector("#stage svg");
      const clone = orig.cloneNode(true);
      clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");

      const cs = getComputedStyle(root);
      const vars = [
        "--font-sans", "--font-mono",
        "--bg", "--surface", "--surface-soft",
        "--ink", "--ink-secondary", "--ink-muted",
        "--line", "--line-strong",
        "--focal", "--focal-soft",
        "--accent", "--accent-soft",
        "--warm", "--warm-soft",
        "--teal", "--teal-soft"
      ];
      const varMap = {{}};
      for (const v of vars) {{
        varMap[v] = cs.getPropertyValue(v).trim();
      }}

      const styleEl = document.createElementNS("http://www.w3.org/2000/svg", "style");
      styleEl.textContent = `
        svg {{ font-family: ${{varMap["--font-sans"]}}; background: ${{varMap["--bg"]}}; }}
        .t-kicker {{ font-family: ${{varMap["--font-mono"]}}; font-size: 11px; font-weight: 600; letter-spacing: 0.12em; fill: ${{varMap["--ink-muted"]}}; }}
        .t-title  {{ font-family: ${{varMap["--font-sans"]}}; font-size: 28px; font-weight: 700; letter-spacing: -0.01em; fill: ${{varMap["--ink"]}}; }}
        .t-sub    {{ font-family: ${{varMap["--font-sans"]}}; font-size: 15.5px; font-weight: 400; fill: ${{varMap["--ink-secondary"]}}; }}
        .t-node   {{ font-family: ${{varMap["--font-sans"]}}; font-size: 17px; font-weight: 700; fill: ${{varMap["--ink"]}}; }}
        .t-cap    {{ font-family: ${{varMap["--font-sans"]}}; font-size: 13.5px; font-weight: 400; fill: ${{varMap["--ink-muted"]}}; }}
        .t-micro  {{ font-family: ${{varMap["--font-sans"]}}; font-size: 12px; font-weight: 600; fill: ${{varMap["--ink-muted"]}}; }}
        .t-mono   {{ font-family: ${{varMap["--font-mono"]}}; font-size: 12.5px; font-weight: 500; fill: ${{varMap["--ink"]}}; }}
        .t-footer {{ font-family: ${{varMap["--font-sans"]}}; font-size: 13.5px; font-weight: 400; fill: ${{varMap["--ink-secondary"]}}; }}
        .f-ink       {{ fill: ${{varMap["--ink"]}}; }}
        .f-secondary {{ fill: ${{varMap["--ink-secondary"]}}; }}
        .f-muted     {{ fill: ${{varMap["--ink-muted"]}}; }}
        .f-focal     {{ fill: ${{varMap["--focal"]}}; }}
        .f-accent    {{ fill: ${{varMap["--focal"]}}; }}
        .f-warm      {{ fill: ${{varMap["--focal"]}}; }}
        .f-teal      {{ fill: ${{varMap["--ink"]}}; }}
        .f-white     {{ fill: #FFFFFF; }}
        .f-bg        {{ fill: ${{varMap["--bg"]}}; }}
      `;
      clone.insertBefore(styleEl, clone.firstChild);

      const vb = (clone.getAttribute("viewBox") || "0 0 1120 680").trim().split(/[\\s,]+/).map(Number);
      const bgRect = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      bgRect.setAttribute("x", String(vb[0] || 0));
      bgRect.setAttribute("y", String(vb[1] || 0));
      bgRect.setAttribute("width", String(vb[2] || 1120));
      bgRect.setAttribute("height", String(vb[3] || 680));
      bgRect.setAttribute("fill", varMap["--bg"]);
      clone.insertBefore(bgRect, styleEl.nextSibling);

      let xml = new XMLSerializer().serializeToString(clone);
      xml = xml.replace(/var\\((--[a-z-]+)\\)/g, (_, name) => varMap[name] || _);
      return xml;
    }}

    function triggerDownload(blob, filename) {{
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }}

    document.getElementById("btn-svg").addEventListener("click", () => {{
      const xml = buildStandaloneSvgString();
      triggerDownload(new Blob([xml], {{ type: "image/svg+xml;charset=utf-8" }}), `${{slug}}.svg`);
    }});

    document.getElementById("btn-png").addEventListener("click", () => {{
      const xml = buildStandaloneSvgString();
      const orig = document.querySelector("#stage svg");
      const vb = (orig.getAttribute("viewBox") || "0 0 1120 680").trim().split(/[\\s,]+/).map(Number);
      const w = vb[2] || 1120;
      const h = vb[3] || 680;
      const scale = 2;

      const svgBlob = new Blob([xml], {{ type: "image/svg+xml;charset=utf-8" }});
      const url = URL.createObjectURL(svgBlob);
      const img = new Image();
      img.onload = () => {{
        const canvas = document.createElement("canvas");
        canvas.width = w * scale;
        canvas.height = h * scale;
        const ctx = canvas.getContext("2d");
        ctx.scale(scale, scale);
        ctx.drawImage(img, 0, 0, w, h);
        URL.revokeObjectURL(url);
        canvas.toBlob((pngBlob) => {{
          if (pngBlob) triggerDownload(pngBlob, `${{slug}}.png`);
        }}, "image/png");
      }};
      img.src = url;
    }});
  </script>
</body>
</html>
"""


def validate_svg(svg_text: str) -> str:
    stripped = svg_text.strip()
    if stripped.startswith("<?xml"):
        stripped = re.sub(r"^<\?xml[^>]*\?>\s*", "", stripped)
    try:
        root = ET.fromstring(stripped)
    except ET.ParseError as exc:
        raise ValueError(f"SVG XML 語法錯誤：{exc}") from exc

    tag = root.tag.split("}")[-1]
    if tag != "svg":
        raise ValueError(f"根節點必須是 <svg>，目前為 <{tag}>")
    if "viewBox" not in root.attrib:
        raise ValueError('<svg> 缺少 viewBox 屬性（建議 viewBox="0 0 1120 680"）')
    return stripped


def lint_svg(svg_text: str) -> list[str]:
    """Non-blocking static quality checks for common SVG visual pitfalls."""
    warnings: list[str] = []
    root = ET.fromstring(validate_svg(svg_text))

    # Map marker id -> fill token/color
    marker_fills: dict[str, str] = {}
    for elem in root.iter():
        if elem.tag.split("}")[-1] == "marker" and "id" in elem.attrib:
            mid = elem.attrib["id"]
            for child in elem.iter():
                if child is not elem and child.attrib.get("fill"):
                    marker_fills[mid] = child.attrib["fill"].strip()
                    break

    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        cls = elem.attrib.get("class", "")
        stroke = elem.attrib.get("stroke", "").strip()
        fill = elem.attrib.get("fill", "").strip()

        # 1. Arrow shaft vs marker color parity
        for m_attr in ("marker-start", "marker-end"):
            m_val = elem.attrib.get(m_attr, "")
            if m_val:
                m_match = _URL_ID_RE.search(m_val)
                if m_match:
                    mid = m_match.group(1)
                    m_fill = marker_fills.get(mid)
                    if m_fill and stroke and stroke != m_fill:
                        warnings.append(
                            f"箭桿與箭頭顏色不一致：<{tag}> stroke='{stroke}' 但 {m_attr}='#{mid}' 的 fill='{m_fill}'"
                        )

        # 2. Typography class overridden by presentation fill=
        if tag in ("text", "tspan") and _T_CLASS_RE.search(cls) and fill:
            warnings.append(
                f"文字 <{tag} class='{cls}'> 同時設定 fill='{fill}'（CSS class 會蓋掉 fill 屬性，請改用 f-focal / f-ink / f-white 等 class）"
            )

        # 3. Hardcoded non-B/W hex color instead of semantic CSS var
        for attr_name, val in (("fill", fill), ("stroke", stroke)):
            if _HEX_COLOR_RE.match(val) and val.lower() not in _ALLOWED_HEX:
                warnings.append(
                    f"<{tag}> 使用硬編碼色碼 {attr_name}='{val}'（深淺色模式無法自動切換，建議改用 var(--focal) 等語意變數）"
                )

    return warnings


def render_standalone_svg(svg_text: str, focal: str = "vermilion", theme: str = "light") -> str:
    """Resolve CSS variables and embed typography + background so standalone SVG renders everywhere."""
    clean = validate_svg(svg_text)
    tokens = _palette_tokens(focal=focal, theme=theme)

    root = ET.fromstring(clean)
    vb_parts = re.split(r"[\s,]+", root.attrib.get("viewBox", "0 0 1120 680").strip())
    vx = vb_parts[0] if len(vb_parts) > 0 else "0"
    vy = vb_parts[1] if len(vb_parts) > 1 else "0"
    vw = vb_parts[2] if len(vb_parts) > 2 else "1120"
    vh = vb_parts[3] if len(vb_parts) > 3 else "680"

    style_block = (
        "<style>"
        f"svg {{ font-family: {tokens['--font-sans']}; background: {tokens['--bg']}; }}"
        f".t-kicker {{ font-family: {tokens['--font-mono']}; font-size: 11px; font-weight: 600; letter-spacing: 0.12em; fill: {tokens['--ink-muted']}; }}"
        f".t-title {{ font-family: {tokens['--font-sans']}; font-size: 28px; font-weight: 700; letter-spacing: -0.01em; fill: {tokens['--ink']}; }}"
        f".t-sub {{ font-family: {tokens['--font-sans']}; font-size: 15.5px; font-weight: 400; fill: {tokens['--ink-secondary']}; }}"
        f".t-node {{ font-family: {tokens['--font-sans']}; font-size: 17px; font-weight: 700; fill: {tokens['--ink']}; }}"
        f".t-cap {{ font-family: {tokens['--font-sans']}; font-size: 13.5px; font-weight: 400; fill: {tokens['--ink-muted']}; }}"
        f".t-micro {{ font-family: {tokens['--font-sans']}; font-size: 12px; font-weight: 600; fill: {tokens['--ink-muted']}; }}"
        f".t-mono {{ font-family: {tokens['--font-mono']}; font-size: 12.5px; font-weight: 500; fill: {tokens['--ink']}; }}"
        f".t-footer {{ font-family: {tokens['--font-sans']}; font-size: 13.5px; font-weight: 400; fill: {tokens['--ink-secondary']}; }}"
        f".f-ink {{ fill: {tokens['--ink']}; }}"
        f".f-secondary {{ fill: {tokens['--ink-secondary']}; }}"
        f".f-muted {{ fill: {tokens['--ink-muted']}; }}"
        f".f-focal, .f-accent, .f-warm {{ fill: {tokens['--focal']}; }}"
        f".f-teal {{ fill: {tokens['--ink']}; }}"
        f".f-white {{ fill: #FFFFFF; }}"
        f".f-bg {{ fill: {tokens['--bg']}; }}"
        "</style>"
    )
    bg_rect = f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{tokens["--bg"]}"/>'

    # Ensure xmlns attribute exists on opening <svg ...>
    m = re.match(r"^(<svg\b[^>]*>)", clean, re.DOTALL)
    assert m is not None
    open_tag = m.group(1)
    if "xmlns=" not in open_tag:
        open_tag = open_tag[:-1] + ' xmlns="http://www.w3.org/2000/svg">'
    rest = clean[m.end():]
    combined = f"{open_tag}\n  {style_block}\n  {bg_rect}\n{rest}"

    resolved = re.sub(
        r"var\(\s*(--[a-z-]+)\s*\)",
        lambda match: tokens.get(match.group(1), match.group(0)),
        combined,
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + resolved + "\n"


def make_slug(output_path: Path) -> str:
    stem = output_path.stem
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", stem).strip("-")
    return safe or "concept-visual"


def build_html(
    title: str,
    subtitle: str,
    svg_text: str,
    output_path: Path,
    focal: str = "vermilion",
) -> None:
    clean_svg = validate_svg(svg_text)
    if focal not in FOCAL_PRESETS:
        raise ValueError(f"不支援的 focal 預設：{focal}（可選：{', '.join(FOCAL_PRESETS)}）")

    focal_light, focal_soft_light = FOCAL_PRESETS[focal]["light"]
    focal_dark, focal_soft_dark = FOCAL_PRESETS[focal]["dark"]

    rendered = HTML_TEMPLATE.format(
        page_title=html.escape(title),
        svg_markup=clean_svg,
        slug_js=repr(make_slug(output_path)),
        font_sans=FONT_SANS,
        font_mono=FONT_MONO,
        focal_name=focal,
        focal_light=focal_light,
        focal_soft_light=focal_soft_light,
        focal_dark=focal_dark,
        focal_soft_dark=focal_soft_dark,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")


def render_screenshot(html_path: Path, png_path: Path) -> bool:
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not chrome:
        print("[WARN] 找不到 google-chrome / chromium，已略過截圖檢查。", file=sys.stderr)
        return False
    png_path.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [
            chrome,
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--window-size=1240,860",
            f"--screenshot={png_path.resolve()}",
            f"file://{html_path.resolve()}",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    if res.returncode != 0:
        print(f"[WARN] 無頭截圖失敗（exit {res.returncode}），請改以瀏覽器目視確認。", file=sys.stderr)
        return False
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build standalone Swiss/Feynman Concept Visual HTML from SVG")
    parser.add_argument("--title", required=True, help="Diagram title")
    parser.add_argument("--subtitle", default="", help="Optional subtitle metadata")
    parser.add_argument(
        "--focal",
        default="vermilion",
        choices=tuple(FOCAL_PRESETS.keys()),
        help="Single focal accent preset (default: vermilion)",
    )
    parser.add_argument("--svg", required=True, help="Path to input SVG file, or '-' for stdin")
    parser.add_argument("--output", required=True, type=Path, help="Output HTML path")
    parser.add_argument("--emit-svg", type=Path, default=None, help="Also write a standalone resolved .svg file")
    parser.add_argument(
        "--svg-theme",
        default="light",
        choices=("light", "dark"),
        help="Theme to resolve when using --emit-svg (default: light)",
    )
    parser.add_argument(
        "--screenshot",
        type=Path,
        default=None,
        help="Optional headless Chrome PNG screenshot path for visual self-check",
    )
    args = parser.parse_args(argv)

    if args.svg == "-":
        svg_text = sys.stdin.read()
    else:
        svg_text = Path(args.svg).read_text(encoding="utf-8")

    try:
        build_html(args.title, args.subtitle, svg_text, args.output, focal=args.focal)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    for warn in lint_svg(svg_text):
        print(f"[WARN] {warn}", file=sys.stderr)

    print(f"Wrote {args.output}")

    if args.emit_svg is not None:
        standalone = render_standalone_svg(svg_text, focal=args.focal, theme=args.svg_theme)
        args.emit_svg.parent.mkdir(parents=True, exist_ok=True)
        args.emit_svg.write_text(standalone, encoding="utf-8")
        print(f"Wrote {args.emit_svg}")

    if args.screenshot is not None:
        if render_screenshot(args.output, args.screenshot):
            print(f"Screenshot {args.screenshot}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
