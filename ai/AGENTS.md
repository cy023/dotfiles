# Global Machine & Workspace Rules

## Directory Boundaries
- **Active Development (`~/dev/work`, `~/dev/lab`, `~/dev/tools`)**: Primary workspace for code, builds, scripts, and tooling.
- **Knowledge Base (`~/dev/kb`)**: Markdown notes (`concepts/`, `playbooks/`, `decisions/`). Draft new notes to `~/dev/kb/inbox/`.
- **Heavy Artifacts (`~/heavy/`)**: VM/QEMU images, binary dumps, raw logs, and large datasets. Never commit to Git or place in `~/` root.
- **Restricted / Off-Limits (`~/personal/`, `~/archive/`, `~/.ssh/`, `~/.gnupg/`)**: Do NOT read, scan, or modify unless explicitly instructed with an exact file path.

## Engineering & File Hygiene
- Keep changes minimal, self-contained, and reversible.
- Respect XDG directories (`~/.config`, `~/.local/share`, `~/.local/state`, `~/.cache`).
- Keep project-specific instructions in each project's own `AGENTS.md` or `STATUS.md`.
