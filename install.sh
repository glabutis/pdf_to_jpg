#!/usr/bin/env bash
# Install pdf_to_jpg as a global command.
# Symlinks pdf_to_jpg.py into ~/.local/bin/pdf_to_jpg and ensures ~/.local/bin is on PATH.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$SCRIPT_DIR/pdf_to_jpg.py"
BIN_DIR="$HOME/.local/bin"
LINK="$BIN_DIR/pdf_to_jpg"

if [[ ! -f "$SOURCE" ]]; then
  echo "error: $SOURCE not found" >&2
  exit 1
fi

chmod +x "$SOURCE"
mkdir -p "$BIN_DIR"

if [[ -e "$LINK" || -L "$LINK" ]]; then
  echo "Replacing existing $LINK"
  rm -f "$LINK"
fi
ln -s "$SOURCE" "$LINK"
echo "Installed: $LINK -> $SOURCE"

# Ensure ~/.local/bin is on PATH for the user's shell.
add_path_line='export PATH="$HOME/.local/bin:$PATH"'
configured=0

update_rc() {
  local rc="$1"
  [[ -f "$rc" ]] || touch "$rc"
  if ! grep -Fq '.local/bin' "$rc"; then
    {
      echo ""
      echo "# Added by pdf_to_jpg install.sh"
      echo "$add_path_line"
    } >> "$rc"
    echo "Added ~/.local/bin to PATH in $rc"
    configured=1
  fi
}

case "${SHELL:-}" in
  */zsh)  update_rc "$HOME/.zshrc" ;;
  */bash) update_rc "$HOME/.bash_profile" ;;
  *)      update_rc "$HOME/.profile" ;;
esac

echo
if [[ ":$PATH:" == *":$BIN_DIR:"* ]]; then
  echo "Ready. Run: pdf_to_jpg --help"
elif [[ "$configured" -eq 1 ]]; then
  echo "Open a new terminal (or 'source' your shell rc), then run: pdf_to_jpg --help"
else
  echo "Add this to your shell rc and reload it:"
  echo "  $add_path_line"
fi
