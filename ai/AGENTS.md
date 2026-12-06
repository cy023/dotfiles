# Global Machine & Workspace Rules

## Language & Communication
- 無論輸入為簡體中文或繁體中文，所有回覆、文件、圖表、UI 標註與產出物請一律使用繁體中文（台灣慣用語與語境），避免簡體字與中國大陸慣用語（如「水合」、「沙盒」、「命令行」、「零拷貝」等）。
- 呼叫工具或 CLI（例如 Archify）時，支援 `zh-TW` 就使用 `zh-TW`；若工具或子模組僅提供 `en` 與 `zh-CN`（例如 Archify Code Analysis），請保留產物的 `zh-TW` 並讓該子模組維持 `en`，切勿傳入 `--locale zh-CN`。

## Directory Boundaries
- **Active Development (`~/dev/work`, `~/dev/lab`, `~/dev/tools`)**: Primary workspace for code, builds, scripts, and tooling.
- **Knowledge Base (`~/dev/kb`)**: Markdown notes (`concepts/`, `playbooks/`, `decisions/`). Draft new notes to `~/dev/kb/inbox/`.
- **Heavy Artifacts (`~/heavy/`)**: VM/QEMU images, binary dumps, raw logs, and large datasets. Never commit to Git or place in `~/` root.
- **Restricted / Off-Limits (`~/personal/`, `~/archive/`, `~/.ssh/`, `~/.gnupg/`)**: Do NOT read, scan, or modify unless explicitly instructed with an exact file path.

## Engineering & File Hygiene
- Keep changes minimal, self-contained, and reversible.
- Respect XDG directories (`~/.config`, `~/.local/share`, `~/.local/state`, `~/.cache`).
- Keep project-specific instructions in each project's own `AGENTS.md` or `STATUS.md`.

## Decision Documentation Workflow
When asked to document a decision:
1. **Determine Target Path**:
   - System, environment, or cross-project decision -> `~/dev/kb/decisions/YYYY-MM-DD-<kebab-case-slug>.md`
   - Project-specific decision -> `<project-root>/docs/decisions/YYYY-MM-DD-<kebab-case-slug>.md`
   - Unsure or draft -> `~/dev/kb/inbox/YYYY-MM-DD-<kebab-case-slug>.md`
2. **Use Lightweight ADR Format**:
   - Include metadata (`Date`, `Status: Accepted`, `Scope`) and four concise sections:
     - `## 1. Context`
     - `## 2. Decision`
     - `## 3. Trade-offs & Rationale`
     - `## 4. Verification & Next Steps`
3. **Update Index (If Present)**:
   - Append a one-line link entry to `~/dev/kb/decisions/README.md` or the project's decision index if one exists.
