#!/bin/sh
# AI Arcade Player build installer for Linux. Run:  sh install.sh
# Installs for the current user only (no sudo). Your data and settings stay in ~/.local/share/ai-arcade.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
APPS="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$APPS/ai-arcade-app"

echo "Installing AI Arcade to $DEST ..."
rm -rf "$DEST/svc" "$DEST/web" "$DEST/launcher" "$DEST/python"
mkdir -p "$DEST" "$HOME/.local/bin" "$APPS/applications"
cp -a "$HERE/AIArcade/." "$DEST/"

cat > "$HOME/.local/bin/ai-arcade" <<EOF
#!/bin/sh
exec "$DEST/python/bin/python3" "$DEST/launcher/launcher.py" "\$@"
EOF
chmod +x "$HOME/.local/bin/ai-arcade"

cat > "$APPS/applications/ai-arcade.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=AI Arcade
Comment=Three AI games in your browser
Exec=$HOME/.local/bin/ai-arcade
Terminal=false
Categories=Game;
EOF

echo "Done. Open 'AI Arcade' from your applications menu, or run: ~/.local/bin/ai-arcade"
echo "To remove it: rm -rf \"$DEST\" ~/.local/bin/ai-arcade \"$APPS/applications/ai-arcade.desktop\""
