#!/usr/bin/env bash
# Manzar installer for macOS / Linux.   usage: bash install.sh [--qwen] [--no-setup] [--link]
# Copies (or --link symlinks) every skill in skills/ to ~/.claude/skills/<name> and ~/.agents/skills/<name>, adds /manzar
# commands where supported (Gemini CLI, Codex prompts, Cursor), then runs setup. Never overwrites an existing learnings/ folder,
# installed node_modules or the generated SFX kit (assets/sfx/*.wav).
# The specialist skills run on the core skill "manzar", so it is always installed.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"; QWEN=""; SETUP=1; LINK=0
for a in "$@"; do case "$a" in --qwen) QWEN=--qwen;; --no-setup) SETUP=0;; --link) LINK=1;; esac; done
# Upgrading from the old name (XIYOR, v1.x): carry over your learnings and downloaded models, then retire the old folders
# (moved, never deleted, to ~/.cache/manzar/retired-xiyor). The Python venv is rebuilt by setup rather than moved.
OLDC="$HOME/.cache/xiyor"; NEWC="$HOME/.cache/manzar"; RET="$NEWC/retired-xiyor"; STAMP="$(date +%Y%m%d-%H%M%S)"
retire() { mkdir -p "$RET/$2"; local t="$RET/$2/$(basename "$1")"; [ -e "$t" ] && t="$t-$STAMP"; mv "$1" "$t"; echo "retired -> $t"; }
if [ -d "$OLDC" ]; then mkdir -p "$NEWC"; for x in "$OLDC"/* "$OLDC"/.[!.]*; do [ -e "$x" ] || continue; b="$(basename "$x")"; [ "$b" = venv ] || [ -e "$NEWC/$b" ] || mv "$x" "$NEWC/"; done; fi
for R in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  [ -d "$R" ] || continue; TAG="$(basename "$(dirname "$R")")"
  if [ -d "$R/xiyor/learnings" ] && [ ! -d "$R/manzar/learnings" ]; then mkdir -p "$R/manzar"; cp -R "$R/xiyor/learnings" "$R/manzar/learnings"; echo "learnings -> $R/manzar/learnings"; fi
  for O in "$R"/xiyor "$R"/xiyor-*; do [ -e "$O" ] || [ -L "$O" ] || continue; retire "$O" "$TAG"; done
done
for F in "$HOME/.gemini/commands/xiyor.toml" "$HOME/.codex/prompts/xiyor.md" "$HOME/.cursor/commands/xiyor.md"; do
  [ -e "$F" ] && retire "$F" "commands-$(basename "$(dirname "$(dirname "$F")")")"; done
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
put "$HOME/.gemini/commands" integrations/gemini/manzar.toml manzar.toml
put "$HOME/.codex/prompts" integrations/codex/manzar.md manzar.md
put "$HOME/.cursor/commands" integrations/cursor/manzar.md manzar.md
[ $SETUP = 1 ] && bash "$HOME/.claude/skills/manzar/scripts/setup.sh" $QWEN
echo; echo "Done. Claude Code: /manzar …   Codex: \$manzar …   Gemini CLI: /manzar …"
