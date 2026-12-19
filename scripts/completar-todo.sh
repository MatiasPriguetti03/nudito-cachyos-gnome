#!/usr/bin/env bash
set -euo pipefail

# ==========================================================================
# Nudito · Completa el resto de la tematización en CachyOS GNOME
# Aplica lo que install.sh dejó como opcional:
#   1. Paquetes recomendados de CachyOS (User Themes, Papirus, Fastfetch, GTK4)
#   2. Prompt Starship de Nudito
#   3. Paleta Nudito en Ptyxis / Ghostty / Alacritty / VS Code / Cursor
#   4. Inicio automático del widget "Nudito · Ahora"
#   5. Pantalla de inicio de sesión GDM (opcional con --con-gdm)
#
# Uso: ./scripts/completar-todo.sh [claro|oscuro] [--con-gdm]
# ==========================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MODO="${1:-claro}"
CON_GDM="${2:-}"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}"
BACKUP_DIR="$HOME/.nudito-gnome-backup-extra-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$BACKUP_DIR"

echo "──● Completando el resto de Nudito en CachyOS GNOME (modo: $MODO)..."

# 1. Dependencias en CachyOS / Arch
if command -v pacman >/dev/null 2>&1; then
  echo "──● Verificando paquetes recomendados (puede pedir tu contraseña)..."
  sudo pacman -S --needed --noconfirm \
    gnome-shell-extensions papirus-icon-theme fastfetch python-gobject libadwaita || true
fi

# 2. Activar prompt Starship de Nudito
if [[ -f "$CONFIG_DIR/starship-nudito.toml" ]]; then
  [[ -f "$CONFIG_DIR/starship.toml" ]] && cp -a "$CONFIG_DIR/starship.toml" "$BACKUP_DIR/"
  cp "$CONFIG_DIR/starship-nudito.toml" "$CONFIG_DIR/starship.toml"
  echo "  ✓ Starship actualizado (~/.config/starship.toml)"
fi

# 3. Configurar Alacritty si está instalado
if [[ -d "$CONFIG_DIR/alacritty" ]]; then
  if [[ "$MODO" == "oscuro" ]]; then
    cp "$SCRIPT_DIR/alacritty/nudito-oscuro.toml" "$CONFIG_DIR/alacritty/nudito-theme.toml"
  else
    cp "$SCRIPT_DIR/alacritty/nudito-claro.toml" "$CONFIG_DIR/alacritty/nudito-theme.toml"
  fi
  if [[ -f "$CONFIG_DIR/alacritty/alacritty.toml" ]] && ! grep -q "nudito-theme.toml" "$CONFIG_DIR/alacritty/alacritty.toml"; then
    cp -a "$CONFIG_DIR/alacritty/alacritty.toml" "$BACKUP_DIR/"
    printf '\n[general]\nimport = ["~/.config/alacritty/nudito-theme.toml"]\n' >> "$CONFIG_DIR/alacritty/alacritty.toml"
  fi
  echo "  ✓ Alacritty configurado"
fi

# 4. Configurar Ghostty si está instalado
if [[ -d "$CONFIG_DIR/ghostty" ]]; then
  TEMA_GHOSTTY="nudito-claro"
  [[ "$MODO" == "oscuro" ]] && TEMA_GHOSTTY="nudito-oscuro"
  GHOSTTY_CFG="$CONFIG_DIR/ghostty/config"
  [[ -f "$GHOSTTY_CFG" ]] && cp -a "$GHOSTTY_CFG" "$BACKUP_DIR/"
  if [[ -f "$GHOSTTY_CFG" ]] && grep -q '^theme[[:space:]]*=' "$GHOSTTY_CFG"; then
    sed -i "s|^theme[[:space:]]*=.*|theme = $TEMA_GHOSTTY|" "$GHOSTTY_CFG"
  else
    printf '\ntheme = %s\n' "$TEMA_GHOSTTY" >> "$GHOSTTY_CFG"
  fi
  echo "  ✓ Ghostty configurado ($TEMA_GHOSTTY)"
fi

# 5. Activar tema Nudito en VS Code / VSCodium / Cursor si existen
TEMA_VSCODE="Nudito Claro"
[[ "$MODO" == "oscuro" ]] && TEMA_VSCODE="Nudito Oscuro"
for cfg in \
  "$CONFIG_DIR/Code/User/settings.json" \
  "$CONFIG_DIR/VSCodium/User/settings.json" \
  "$CONFIG_DIR/Cursor/User/settings.json"; do
  if [[ -f "$cfg" ]] && command -v python3 >/dev/null 2>&1; then
    cp -a "$cfg" "$BACKUP_DIR/$(basename "$(dirname "$(dirname "$cfg")")")-settings.json"
    python3 - "$cfg" "$TEMA_VSCODE" <<'PY' || true
import json, sys
path, theme = sys.argv[1], sys.argv[2]
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)
data["workbench.colorTheme"] = theme
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
PY
    echo "  ✓ Editor actualizado: $cfg ($TEMA_VSCODE)"
  fi
done

# 6. Activar paleta Nudito en Ptyxis (terminal moderna de GNOME) si existe perfil
if command -v gsettings >/dev/null 2>&1 && gsettings list-schemas 2>/dev/null | grep -q "org.gnome.Ptyxis"; then
  PERFIL="$(gsettings get org.gnome.Ptyxis default-profile-uuid 2>/dev/null | tr -d "'")"
  if [[ -n "$PERFIL" ]]; then
    gsettings set "org.gnome.Ptyxis.Profile:/org/gnome/Ptyxis/Profiles/${PERFIL}/" palette 'Nudito' 2>/dev/null || true
    echo "  ✓ Paleta Nudito activada en Ptyxis"
  fi
fi

# 7. Autostart del widget "Nudito · Ahora"
mkdir -p "$CONFIG_DIR/autostart"
cp "$SCRIPT_DIR/widget/nudito-ahora.desktop" "$CONFIG_DIR/autostart/nudito-ahora.desktop"
echo "  ✓ Widget Nudito · Ahora agregado al inicio automático"

# 8. Sincronizar temas de GNOME Shell (barra superior + pantalla de bloqueo) y nudito-tema
mkdir -p "$HOME/.themes" "$DATA_DIR/themes" "$DATA_DIR/backgrounds/nudito" "$HOME/.local/bin"
cp "$SCRIPT_DIR/wallpapers/"*.jpg "$DATA_DIR/backgrounds/nudito/"
rm -rf "$HOME/.themes/Nudito-Light" "$HOME/.themes/Nudito-Dark" \
       "$DATA_DIR/themes/Nudito-Light" "$DATA_DIR/themes/Nudito-Dark"
cp -r "$SCRIPT_DIR/themes/Nudito-Light" "$HOME/.themes/"
cp -r "$SCRIPT_DIR/themes/Nudito-Dark" "$HOME/.themes/"
cp -r "$SCRIPT_DIR/themes/Nudito-Light" "$DATA_DIR/themes/"
cp -r "$SCRIPT_DIR/themes/Nudito-Dark" "$DATA_DIR/themes/"
install -m 755 "$SCRIPT_DIR/bin/nudito-tema" "$HOME/.local/bin/nudito-tema"

"$HOME/.local/bin/nudito-tema" "$MODO"

# 9. GDM opcional
if [[ "$CON_GDM" == "--con-gdm" ]]; then
  "$SCRIPT_DIR/scripts/instalar-gdm.sh"
fi

echo ""
echo "──● Verificación de GNOME Shell (barra superior + pantalla de bloqueo):"
if command -v gnome-extensions >/dev/null 2>&1; then
  gnome-extensions info user-theme@gnome-shell-extensions.gcampax.github.com 2>/dev/null | grep -E "Name|State|Enabled" || echo "  (User Themes no encontrado)"
fi
if command -v dconf >/dev/null 2>&1; then
  echo "  Tema Shell en dconf: $(dconf read /org/gnome/shell/extensions/user-theme/name)"
fi
echo ""
echo "✓ Listo. Probá bloquear con Super+L para ver la pantalla de bloqueo Nudito."
echo "  Si la barra superior todavía no cambió, cerrá sesión y volvé a entrar una vez."
