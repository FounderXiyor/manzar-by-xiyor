#!/usr/bin/env bash
# XIYOR installer for macOS / Linux.   usage: bash install.sh [--qwen] [--no-setup] [--link]
# Copies (or --link symlinks) every skill in skills/ to ~/.claude/skills/<name> and ~/.agents/skills/<name>, adds /xiyor
# commands where supported (Gemini CLI, Codex prompts, Cursor), then runs setup. Never overwrites an existing learnings/ folder,
# installed node_modules or the generated SFX kit (assets/sfx/*.wav).
# The specialist skills run on the core skill "xiyor", so it is always installed.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; QWEN=""; SETUP=1; LINK=0
for a in "$@"; do case "$a" in --qwen) QWEN=--qwen;; --no-setup) SETUP=0;; --link) LINK=1;; esac; done
for R in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  mkdir -p "$R"
  for S in "$SRC"/skills/*/; do
    S="${S%/}"; N="$(basename "$S")"; [ -f "$S/SKILL.md" ] || continue; T="$R/$N"
    [ "$S" = "$T" ] && continue
    if [ $LINK = 1 ]; then rm -rf "$T"; ln -s "$S" "$T"; echo "linked -> $T"; continue; fi
    mkdir -p "$T"
    EXCL=(--exclude .git --exclude node_modules --exclude __pycache__ --exclude '/assets/sfx/*.wav'); [ -d "$T/learnings" ] && EXCL+=(--exclude learnings)
    if command -v rsync >/dev/null; then rsync -a --delete "${EXCL[@]}" "$S/" "$T/"; else cp -R "$S/." "$T/"; fi
    echo "skill -> $T"
  done
done
put() { [ -d "$(dirname "$1")" ] && { mkdir -p "$1"; cp "$SRC/$2" "$1/$3"; echo "command -> $1/$3"; } || true; }
put "$HOME/.gemini/commands" integrations/gemini/xiyor.toml xiyor.toml
put "$HOME/.codex/prompts" integrations/codex/xiyor.md xiyor.md
put "$HOME/.cursor/commands" integrations/cursor/xiyor.md xiyor.md
[ $SETUP = 1 ] && bash "$HOME/.claude/skills/xiyor/scripts/setup.sh" $QWEN
echo; echo "Done. Claude Code: /xiyor …   Codex: \$xiyor …   Gemini CLI: /xiyor …"
