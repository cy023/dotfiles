# Swiss / Feynman Visual Archetypes (`1120 × 680` Canvas)

Frameless editorial blueprints: rely on pure geometry, Swiss rules, grayscale weight contrast, and **one focal color (`--focal`)**.

## Standard Swiss Grid Bands
- **Top Rule (`y = 42`)**: Short focal bar `x=64..108` (`stroke="var(--focal)" stroke-width="3"`) + hairline continuation `x=108..1056` (`stroke="var(--line)" stroke-width="1"`).
- **Header (`y = 62..126`)**:
  - Kicker (`x=64, y=64`, `t-kicker`, e.g. `ARCHITECTURE · MENTAL MODEL`)
  - Title (`x=64, y=96`, `t-title`)
  - Insight subtitle (`x=64, y=124`, `t-sub`)
  - Thin divider (`y=142`, `stroke="var(--line)"`)
- **Open Stage (`y = 158..588`)**: Frameless canvas (`x=64..1056`, center `x=560`).
- **Footer (`y = 606..646`)**: Hairline at `y=606`, concise mental-model takeaway at `x=64, y=636`.

---

## Standard Monochrome + 1 Focal Markers
```xml
<defs>
  <marker id="arrow-ink" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="var(--ink)"/>
  </marker>
  <marker id="arrow-muted" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="var(--ink-muted)"/>
  </marker>
  <marker id="arrow-focal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="var(--focal)"/>
  </marker>
</defs>
```

---

## Archetype Guidelines (Frameless)
1. **Contrast / Split**: Separate left/right with a single crisp vertical hairline (`x=560`), or top/bottom with a horizontal hairline (`y=366`). Keep the "old/baseline" side in muted grayscale (`--ink-muted`, dashed) and highlight ONLY the decisive shift on the "new/true" side in `--ink` + `--focal`.
2. **Curves & Signals**: Pure coordinate axes (`--ink-muted`), baseline/problem curve in dashed `--ink-muted`, ideal/key response in solid `--ink` (or `--focal`), mathematical anchors via `B(t)` and `B'(t)` with hairline leaders and `3.5px` dots.
3. **Triangle / Trade-off**: Pure unboxed vertices (crisp circles or bold typographic anchors) + strong geometric edges; use `--focal` ONLY on the unavoidable constraint or decision split.
4. **Feedback Loop**: Clean black/muted arrows around an open center (`+` or `−` typography directly on canvas), with `--focal` strictly marking the leverage / intervention point.
5. **Bottleneck / Flow**: Thin-stroke crisp nodes (`rx=4` or `rx=6`, never heavy rounded SaaS cards); encode flow magnitude in stroke width (`5px` flood vs `2px` trickle) and reserve `--focal` strictly for the control/feedback signal or bottleneck choke point.
