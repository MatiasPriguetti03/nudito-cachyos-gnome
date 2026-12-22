#!/usr/bin/env bash
set -euo pipefail

# ==========================================================================
# Instalador de Nudito Theme para CachyOS GNOME (GNOME 46–49)
# Hace respaldo automático antes de tocar nada en ~/.config.
# Uso: ./install.sh [claro|oscuro] [hilo|noche|miel|musgo|violeta|petroleo|cacao]
# ==========================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODO_INICIAL="${1:-claro}"
COLOR_INICIAL="${2:-hilo}"

CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}"
BIN_DIR="$HOME/.local/bin"
NUDITO_DATA="$DATA_DIR/nudito-gnome"
WALL_DIR="$DATA_DIR/backgrounds/nudito"
BACKUP_DIR="$HOME/.nudito-gnome-backup-$(date +%Y%m%d-%H%M%S)"

echo "──● Instalando Nudito GNOME para CachyOS (modo: $MODO_INICIAL · color: $COLOR_INICIAL)"
echo "    Respaldo de archivos previos en: $BACKUP_DIR"
mkdir -p "$BACKUP_DIR" "$NUDITO_DATA" "$WALL_DIR" "$BIN_DIR" \
         "$DATA_DIR/gnome-background-properties" \
         "$DATA_DIR/gtksourceview-5/styles" \
         "$DATA_DIR/org.gnome.Ptyxis/palettes" \
         "$HOME/.themes" "$DATA_DIR/icons" "$DATA_DIR/applications" \
         "$DATA_DIR/fonts/Nudito"

respaldar_si_existe() {
  local ruta="$1"
  if [[ -e "$ruta" ]]; then
    cp -a "$ruta" "$BACKUP_DIR/"
  fi
}

# 1. Guardar copia de los archivos fuente en ~/.local/share/nudito-gnome
cp -r "$SCRIPT_DIR/gtk-4.0" "$SCRIPT_DIR/gtk-3.0" "$SCRIPT_DIR/terminal" \
      "$SCRIPT_DIR/alacritty" "$SCRIPT_DIR/ghostty" "$NUDITO_DATA/"

# 2. Fondos de pantalla dinámicos (Claro / Oscuro + Pantalla de bloqueo)
cp "$SCRIPT_DIR/wallpapers/"*.jpg "$WALL_DIR/"
sed "s|__WALLPAPER_DIR__|$WALL_DIR|g" \
  "$SCRIPT_DIR/wallpapers/nudito-wallpaper.xml.template" \
  > "$DATA_DIR/gnome-background-properties/nudito.xml"

# 3. Temas de GNOME Shell (Nudito-Light y Nudito-Dark en ~/.themes y ~/.local/share/themes)
mkdir -p "$HOME/.themes" "$DATA_DIR/themes"
rm -rf "$HOME/.themes/Nudito-Light" "$HOME/.themes/Nudito-Dark" \
       "$DATA_DIR/themes/Nudito-Light" "$DATA_DIR/themes/Nudito-Dark"
cp -r "$SCRIPT_DIR/themes/Nudito-Light" "$HOME/.themes/"
cp -r "$SCRIPT_DIR/themes/Nudito-Dark" "$HOME/.themes/"
cp -r "$SCRIPT_DIR/themes/Nudito-Light" "$DATA_DIR/themes/"
cp -r "$SCRIPT_DIR/themes/Nudito-Dark" "$DATA_DIR/themes/"

# 4. Pack de íconos Nudito (carpetas con hilo rojo + símbolo Nudito)
rm -rf "$DATA_DIR/icons/Nudito"
cp -r "$SCRIPT_DIR/icons/Nudito" "$DATA_DIR/icons/"
for carpeta in folder-pictures folder-music folder-videos folder-publicshare folder-templates inode-directory; do
  ln -sf folder.svg "$DATA_DIR/icons/Nudito/scalable/places/${carpeta}.svg"
done
ln -sf user-trash.svg "$DATA_DIR/icons/Nudito/scalable/places/user-trash-full.svg"
gtk-update-icon-cache -f -t "$DATA_DIR/icons/Nudito" 2>/dev/null || true

# 4b. Cursor Nudito «Hilo» (se genera desde SVG con rsvg-convert)
if command -v rsvg-convert >/dev/null 2>&1 && python3 -c "import PIL" 2>/dev/null; then
  echo "──● Generando el cursor Nudito..."
  python3 "$SCRIPT_DIR/cursors/build.py" "$DATA_DIR/icons/Nudito-Cursor" || true
else
  echo "⚠ Para el cursor Nudito hacen falta librsvg y python-pillow:"
  echo "  sudo pacman -S --needed librsvg python-pillow"
fi

# 5. Fuentes de marca: Mulish y DM Sans (descarga directa si hay red)
if command -v curl >/dev/null 2>&1; then
  echo "──● Descargando tipografías Mulish y DM Sans (Google Fonts)..."
  curl -fsSL "https://github.com/google/fonts/raw/main/ofl/mulish/Mulish%5Bwght%5D.ttf" \
    -o "$DATA_DIR/fonts/Nudito/Mulish.ttf" || true
  curl -fsSL "https://github.com/google/fonts/raw/main/ofl/dmsans/DMSans%5Bopsz,wght%5D.ttf" \
    -o "$DATA_DIR/fonts/Nudito/DMSans.ttf" || true
  fc-cache -f "$DATA_DIR/fonts/Nudito" 2>/dev/null || true
fi

# 6. GNOME Text Editor / GtkSourceView 5
cp "$SCRIPT_DIR/gtksourceview-5/"*.xml "$DATA_DIR/gtksourceview-5/styles/"

# 7. Terminales y Shell (Ptyxis, Kitty, Alacritty, Ghostty, Fish, Fastfetch, Starship)
cp "$SCRIPT_DIR/terminal/nudito.palette" "$DATA_DIR/org.gnome.Ptyxis/palettes/"

mkdir -p "$CONFIG_DIR/kitty"
cp "$SCRIPT_DIR/terminal/kitty-nudito-claro.conf" "$CONFIG_DIR/kitty/"
cp "$SCRIPT_DIR/terminal/kitty-nudito-oscuro.conf" "$CONFIG_DIR/kitty/"
if [[ -f "$CONFIG_DIR/kitty/kitty.conf" ]] && ! grep -q "nudito-theme.conf" "$CONFIG_DIR/kitty/kitty.conf"; then
  respaldar_si_existe "$CONFIG_DIR/kitty/kitty.conf"
  printf '\n# Tema Nudito\ninclude nudito-theme.conf\n' >> "$CONFIG_DIR/kitty/kitty.conf"
fi

mkdir -p "$CONFIG_DIR/alacritty"
cp "$SCRIPT_DIR/alacritty/nudito-claro.toml" "$CONFIG_DIR/alacritty/"
cp "$SCRIPT_DIR/alacritty/nudito-oscuro.toml" "$CONFIG_DIR/alacritty/"

mkdir -p "$CONFIG_DIR/ghostty/themes"
cp "$SCRIPT_DIR/ghostty/nudito-claro" "$CONFIG_DIR/ghostty/themes/"
cp "$SCRIPT_DIR/ghostty/nudito-oscuro" "$CONFIG_DIR/ghostty/themes/"

mkdir -p "$CONFIG_DIR/fish/themes"
cp "$SCRIPT_DIR/fish/"*.theme "$CONFIG_DIR/fish/themes/"

respaldar_si_existe "$CONFIG_DIR/fastfetch"
mkdir -p "$CONFIG_DIR/fastfetch"
cp "$SCRIPT_DIR/fastfetch/config.jsonc" "$CONFIG_DIR/fastfetch/config.jsonc"
cp "$SCRIPT_DIR/fastfetch/nudito-logo.txt" "$CONFIG_DIR/fastfetch/nudito-logo.txt"

if [[ -f "$CONFIG_DIR/starship.toml" ]]; then
  respaldar_si_existe "$CONFIG_DIR/starship.toml"
fi
cp "$SCRIPT_DIR/starship/nudito.toml" "$CONFIG_DIR/starship-nudito.toml"

# 8. VS Code / VSCodium / Cursor (instala si existe la carpeta de extensiones)
for ext_dir in "$HOME/.vscode/extensions" "$HOME/.vscode-oss/extensions" "$HOME/.cursor/extensions"; do
  if [[ -d "$ext_dir" ]]; then
    rm -rf "$ext_dir/nudito.nudito-theme-1.0.0"
    cp -r "$SCRIPT_DIR/vscode/nudito-theme" "$ext_dir/nudito.nudito-theme-1.0.0"
  fi
done

# 9. Widget GTK4 "Nudito · Ahora" + CLI "nudito-tema"
install -m 755 "$SCRIPT_DIR/widget/nudito-ahora.py" "$BIN_DIR/nudito-ahora"
install -m 755 "$SCRIPT_DIR/bin/nudito-tema" "$BIN_DIR/nudito-tema"
cp "$SCRIPT_DIR/widget/nudito-ahora.desktop" "$DATA_DIR/applications/nudito-ahora.desktop"

# 10. Respaldar GTK4/GTK3 y aplicar configuración GNOME + presets calmos
respaldar_si_existe "$CONFIG_DIR/gtk-4.0/gtk.css"
respaldar_si_existe "$CONFIG_DIR/gtk-3.0/gtk.css"

if command -v gsettings >/dev/null 2>&1; then
  echo "──● Aplicando preferencias de GNOME..."
  gsettings set org.gnome.desktop.background picture-uri "file://$WALL_DIR/nudito-claro.jpg" || true
  gsettings set org.gnome.desktop.background picture-uri-dark "file://$WALL_DIR/nudito-oscuro.jpg" || true
  gsettings set org.gnome.desktop.background picture-options 'zoom' || true
  gsettings set org.gnome.desktop.screensaver picture-uri "file://$WALL_DIR/nudito-lockscreen.jpg" || true

  gsettings set org.gnome.desktop.interface icon-theme 'Nudito' || true
  if [[ -f "$DATA_DIR/icons/Nudito-Cursor/index.theme" ]]; then
    gsettings set org.gnome.desktop.interface cursor-theme 'Nudito-Cursor' || true
  fi
  gsettings set org.gnome.desktop.interface font-name 'DM Sans 11' || true
  gsettings set org.gnome.desktop.interface document-font-name 'DM Sans 11' || true
  gsettings set org.gnome.desktop.interface enable-hot-corners true || true
  gsettings set org.gnome.desktop.wm.preferences titlebar-font 'Mulish Bold 11' || true

  gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com 2>/dev/null || true

  # Nudito Bloqueo: GNOME apaga User Themes al bloquear; esta extensión
  # mantiene el tema Nudito en la pantalla de bloqueo.
  EXT_UUID="nudito-bloqueo@nudito"
  EXT_DEST="$DATA_DIR/gnome-shell/extensions/$EXT_UUID"
  rm -rf "$EXT_DEST"
  mkdir -p "$(dirname "$EXT_DEST")"
  cp -r "$SCRIPT_DIR/gnome-shell/$EXT_UUID" "$EXT_DEST"
  if ! gnome-extensions enable "$EXT_UUID" 2>/dev/null; then
    # En Wayland GNOME detecta extensiones nuevas recién al volver a iniciar
    # sesión: la dejamos anotada como activa para ese momento.
    ACTIVAS="$(gsettings get org.gnome.shell enabled-extensions)"
    if [[ "$ACTIVAS" != *"$EXT_UUID"* ]]; then
      if [[ "$ACTIVAS" == "@as []" || "$ACTIVAS" == "[]" ]]; then
        gsettings set org.gnome.shell enabled-extensions "['$EXT_UUID']" || true
      else
        gsettings set org.gnome.shell enabled-extensions "${ACTIVAS%]}, '$EXT_UUID']" || true
      fi
    fi
    echo "  (La pantalla de bloqueo con tema Nudito se activa al volver a iniciar sesión)"
  fi

  # Dash to Dock: instalar (Arch/CachyOS) y activar la extensión
  if ! gnome-extensions list 2>/dev/null | grep -q "dash-to-dock@micxgx.gmail.com"; then
    if command -v pacman >/dev/null 2>&1; then
      echo "──● Instalando Dash to Dock..."
      sudo pacman -S --needed --noconfirm gnome-shell-extension-dash-to-dock || true
    fi
  fi
  gnome-extensions enable dash-to-dock@micxgx.gmail.com 2>/dev/null || true

  # Preset calmo de GNOME y Dash to Dock si dconf está disponible
  if command -v dconf >/dev/null 2>&1; then
    dconf load / < "$SCRIPT_DIR/dconf/gnome-tdah-calmo.ini" || true
    dconf load /org/gnome/shell/extensions/dash-to-dock/ < "$SCRIPT_DIR/dconf/dash-to-dock.ini" 2>/dev/null || true
  fi

  "$BIN_DIR/nudito-tema" "$MODO_INICIAL" "$COLOR_INICIAL"
fi

echo ""
echo "✓ Listo. Todo atado en tu CachyOS GNOME."
echo ""
echo "Comandos útiles:"
echo "  nudito-tema toggle           # Cambia entre Claro y Oscuro"
echo "  nudito-tema oscuro miel      # Probá acentos: hilo, noche, miel, musgo, violeta, petroleo, cacao"
echo "  nudito-ahora                 # Abre el widget flotante de tareas Nudito"
echo "  ./scripts/instalar-gdm.sh    # (Opcional) Aplica el fondo de bloqueo en GDM"
echo "  ./uninstall.sh               # Revierte todos los cambios"
