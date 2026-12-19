#!/usr/bin/env bash
set -euo pipefail

# ==========================================================================
# Desinstalador de Nudito Theme para CachyOS GNOME
# Revierte GNOME, GTK4/GTK3, Shell, íconos y herramientas a sus valores por defecto.
# ==========================================================================

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN_DIR="$HOME/.local/bin"

echo "──● Desinstalando Nudito GNOME..."

rm -f "$CONFIG_DIR/gtk-4.0/gtk.css" "$CONFIG_DIR/gtk-4.0/gtk-dark.css"
rm -f "$CONFIG_DIR/gtk-3.0/gtk.css"
rm -rf "$HOME/.themes/Nudito-Light" "$HOME/.themes/Nudito-Dark" \
       "$DATA_DIR/themes/Nudito-Light" "$DATA_DIR/themes/Nudito-Dark"
if command -v dconf >/dev/null 2>&1; then
  dconf reset /org/gnome/shell/extensions/user-theme/name 2>/dev/null || true
fi
gnome-extensions disable nudito-bloqueo@nudito 2>/dev/null || true
rm -rf "$DATA_DIR/gnome-shell/extensions/nudito-bloqueo@nudito"
rm -rf "$DATA_DIR/icons/Nudito" "$DATA_DIR/icons/Nudito-Cursor"
rm -rf "$DATA_DIR/backgrounds/nudito"
rm -f "$DATA_DIR/gnome-background-properties/nudito.xml"
rm -rf "$DATA_DIR/nudito-gnome"
rm -f "$DATA_DIR/applications/nudito-ahora.desktop"
rm -f "$DATA_DIR/org.gnome.Ptyxis/palettes/nudito.palette"
rm -f "$DATA_DIR/gtksourceview-5/styles/nudito-claro.xml" "$DATA_DIR/gtksourceview-5/styles/nudito-oscuro.xml"
rm -f "$BIN_DIR/nudito-tema" "$BIN_DIR/nudito-ahora"

if command -v gsettings >/dev/null 2>&1; then
  gsettings reset org.gnome.desktop.interface color-scheme || true
  gsettings reset org.gnome.desktop.interface gtk-theme || true
  gsettings reset org.gnome.desktop.interface icon-theme || true
  gsettings reset org.gnome.desktop.interface cursor-theme || true
  gsettings reset org.gnome.desktop.interface accent-color 2>/dev/null || true
  gsettings reset org.gnome.desktop.interface font-name || true
  gsettings reset org.gnome.desktop.interface document-font-name || true
  gsettings reset org.gnome.desktop.wm.preferences titlebar-font || true
  gsettings reset org.gnome.shell.extensions.user-theme name 2>/dev/null || true
  gsettings reset org.gnome.desktop.background picture-uri || true
  gsettings reset org.gnome.desktop.background picture-uri-dark || true
  gsettings reset org.gnome.desktop.screensaver picture-uri || true
fi

echo "✓ Nudito GNOME fue removido. Si querés restaurar un respaldo anterior,"
echo "  revisá tus carpetas ~/.nudito-gnome-backup-*"
