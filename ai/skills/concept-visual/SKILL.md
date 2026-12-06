---
name: concept-visual
description: >
  Distill any abstract concept, technical principle, control-theory intuition,
  architecture trade-off, or cause-and-effect idea into a single-screen,
  frameless Swiss / Feynman minimalist visual diagram (monochrome ink + one
  focal color) as a standalone offline HTML page with Light/Dark toggle and
  SVG / 2x PNG export (plus optional resolved standalone .svg for Markdown KB
  notes). Use this skill whenever the user wants to capture ONE core insight or
  mental model visually—even for repo-agnostic software architecture or system
  concepts—and even if they don't mention HTML or SVG. Do NOT use this skill
  for code-backed repository architecture, multi-module system topologies,
  detailed API sequence traces, ERDs, or multi-panel technical explainers:
  route those to `archify` instead.
---

# Concept Visual — 費曼書籍／瑞士極簡概念圖解

Turn complex or abstract ideas into **one crisp, frameless, book-grade visual mental model**—inspired by Richard Feynman's lectures, Edward Tufte's data-ink discipline, and Swiss editorial typography. Every diagram should give the viewer an immediate *"aha!"* understanding in under 5 seconds.

## Boundary With `archify`
- Use **`concept-visual`** when the goal is **one single-screen mental model** that distills a core principle, trade-off, contrast, feedback loop, or intuition (not tied to reading a codebase).
- Use **`archify`** when the goal is a multi-module system topology, code-backed repository architecture, ERD, detailed API sequence diagram, PR walkthrough, or multi-panel Explainer page.

## Aesthetic Philosophy: Swiss / Feynman Minimalism
- **Frameless over boxed**: Do NOT wrap every section in nested rounded SaaS cards or colored pill badges. Let elements breathe directly on pure canvas, separated by generous whitespace and thin `1px` Swiss structural rules.
- **Monochrome + 1 Focal Accent**: Build 85–90% of the diagram in crisp monochrome grayscale (deep ink `#111315`, muted ink `#6C7480`, hairlines `#D8DCE2`, subtle wash `#F5F6F8`). Reserve the **single focal color** (`--focal`) exclusively for the ONE "aha!" mechanism, breaking point, or decisive insight.
  - Default `--focal vermilion` (`#D9381E`): highest editorial contrast, great for tension, control responses, leverage points, and general concepts.
  - Optional `--focal cobalt` (`#0052CC`): calmer precision tone for structural software mechanics.
  - Optional `--focal forest` (`#0D7A5F`): organic/equilibrium systems or positive growth loops.
- **High data-ink ratio**: Every line, weight change, and dash pattern must carry meaning—no decorative bars, no gratuitous icons, no shadow clutter.

## Workflow

### Step 1: Distill Before Drawing (先蒸餾，再動筆)
Before writing any SVG, distill the concept into three crisp elements:

1. **Core Insight（一句頓悟結論，≤ 26 中文字）**: The single non-obvious truth the viewer should remember a week later.
2. **The One Focal Point（唯一的視覺焦點）**: Decide the *single* thing on canvas that earns `--focal`. Everything else stays refined black, gray, and white.
3. **One Visual Archetype（單一視覺骨架）**: Pick **one** archetype matching the concept's real geometry (read [references/archetypes.md](references/archetypes.md) for layout coordinates and markers):
   - **Contrast / Shift（對比轉折）**: Side-by-side or top/bottom contrast separated by a single clean Swiss rule.
   - **Triangle / Matrix / Spectrum（約束與權衡）**: Pure geometric axes or triangle with crisp typographic poles.
   - **Feedback Loop / Cycle（因果迴圈）**: Open circle/ellipse of bold black curves + one `--focal` breaker or driver.
   - **Signal / Curve / Distribution（曲線與物理直覺）**: Clean coordinate axes + solid ink vs. dashed muted vs. `--focal` curve with mathematically exact annotations.
   - **Flow / Bottleneck / Layers（分層與瓶頸）**: Minimal geometric blocks where stroke width and spacing encode throughput or abstraction depth.

### Step 2: Design the Minimalist SVG (`viewBox="0 0 1120 680"`)

#### Structural Grid & Breathing Room
- Outer margin: `x = 64..1056` (`992px` grid width), `y = 40..644`.
- **Header (`y = 40..124`)**:
  - Top Swiss rule: short focal bar `x1="64" x2="112"` (`stroke="var(--focal)" stroke-width="3"`) + hairline continuation `x1="112" x2="1056"`.
  - Monospace kicker (`class="t-kicker"`, e.g. `CONTROL SYSTEMS · FIG. 01`) at `y = 64`.
  - Main title (`class="t-title"`, `28px` bold) at `y = 96`.
  - One-line insight (`class="t-sub"`) at `y = 124`.
  - Thin hairline divider at `y = 142`.
- **Visual Stage (`y = 158..590`)**: Target **≥ 45% pure open whitespace**.
- **Takeaway Footer (`y = 604..646`)**: Hairline at `y = 604`, single-line mental model takeaway (`class="t-footer"`) at `y = 636`.

#### Theme-Aware Color Tokens
Always use semantic CSS variables so Light (Crisp Monograph) and Dark (Obsidian Ink) switch cleanly:

| Token | Role | Light | Dark |
|---|---|---|---|
| `--bg` | Pure canvas | `#FFFFFF` | `#14171C` |
| `--surface-soft` | Subtle neutral wash (unbordered or hairline) | `#F5F6F8` | `#1F242C` |
| `--ink` | Primary text, bold structure, main curves | `#111315` | `#F1F3F5` |
| `--ink-secondary` | Subtitle, takeaways, secondary headings | `#3A4049` | `#C5CBD3` |
| `--ink-muted` | Captions, axes, secondary dashed paths | `#6C7480` | `#8B93A0` |
| `--line` | Structural hairlines & subtle dividers | `#D8DCE2` | `#2E3540` |
| `--line-strong` | Heavy Swiss rules & primary outlines | `#111315` | `#E6E9ED` |
| `--focal` | **THE single chromatic accent** (`vermilion` / `cobalt` / `forest`) | `#D9381E` | `#F05A3E` |
| `--focal-soft` | Subtle wash strictly paired with `--focal` | `#FDF0ED` | `#2D1C19` |

#### Typography & Fill Override Rule (繁體中文零破字)
- Always use Traditional Chinese (Taiwan usage) unless asked otherwise.
- Use shared typography classes: `t-kicker`, `t-title`, `t-sub`, `t-node`, `t-cap`, `t-micro`, `t-mono`, `t-footer`.
- **CSS fill rule**: Because typography classes set default `fill`, never put `fill="..."` on a `.t-*` element; combine with a semantic fill class instead: `f-ink`, `f-secondary`, `f-muted`, `f-focal`, `f-white`, `f-bg` (e.g., `class="t-node f-focal"`, `class="t-mono f-white"`).
- Budget `~20px` per CJK char at `16px` font and `~10px` per ASCII char; never allow text to crowd or touch borders.

#### Arrow Harmony & Mathematical Precision
- **Arrow shaft and arrowhead MUST share the exact same color token**: `stroke="var(--ink)"` → `url(#arrow-ink)`, `stroke="var(--ink-muted)"` → `url(#arrow-muted)`, `stroke="var(--focal)"` → `url(#arrow-focal)`.
- **Zero eyeballing on geometry**:
  - Align forked/connecting arrows strictly to exact shape centers (`cx = x + width / 2`) or clean symmetry trunks.
  - When shading areas under curves, placing tangent lines, or attaching callout dots onto Bezier paths, **compute exact coordinates in Python** (`B(t)` and `B'(t)`) so shaded regions hug curves with zero gap and dots sit dead-center on the stroke.
  - Anchor every annotation unambiguously to its target feature via clean hairlines and tiny `3–4px` dots.

### Step 3: Build With the Bundled Script (Portable Relative Path)
Resolve `scripts/build_html.py` relative to **this skill's directory** (never hardcode a user- or agent-specific home path like `~/.gemini/...`):

```bash
python3 <this-skill-dir>/scripts/build_html.py \
  --title "<概念標題>" \
  --focal vermilion \
  --svg <input.svg> \
  --output <output.html> \
  [--emit-svg <output.svg>] \
  [--screenshot <preview.png>]
```

- `build_html.py` enforces valid XML and `viewBox`, and emits non-blocking `[WARN]` messages to stderr if it detects arrow shaft/head color mismatches, `.t-*` elements using `fill=`, or hardcoded hex colors. Review and resolve warnings before finishing.
- `--emit-svg <path>` resolves all CSS tokens into a self-contained standalone `.svg` (default Light theme, or `--svg-theme dark`) ready for Markdown viewers without a browser.
- `--screenshot <png>` optionally captures a headless Chrome/Chromium screenshot for visual self-check (skips gracefully with `[WARN]` if Chrome is absent).

### Step 4: Output Location & KB Integration
- **Default (ad-hoc / workspace exploration)**: Save a single `./concept-<slug>.html` in the current working directory. Keep directories clean—do not emit extra `.svg` files unless needed.
- **Knowledge Base mode (when the user asks to save to KB or is working inside `~/dev/kb`)**:
  - Emit BOTH `~/dev/kb/concepts/assets/<slug>.html` AND `~/dev/kb/concepts/assets/<slug>.svg` (via `--emit-svg`).
  - Include the ready-to-paste Markdown embed snippet in your reply: `![<概念標題>](./assets/<slug>.svg)`.
- **Explicit path**: If the user specifies a path, always honor it.

### Step 5: Visual Self-Check Before Delivery
1. Confirm `build_html.py` exited with code `0` and check stderr for any `[WARN]` lint items.
2. When headless Chrome/Chromium is available, pass `--screenshot <scratch-png>` and visually inspect the rendered image to verify zero text overlap, exact curve/anchor alignment, arrow color parity, and frameless whitespace balance.
3. Verify all text uses Traditional Chinese (Taiwan usage) with zero Simplified characters or Mainland idioms.
4. Return a clickable `file://` link (and Markdown embed snippet if saved to KB).
