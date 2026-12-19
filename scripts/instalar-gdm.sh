#!/usr/bin/env bash
set -euo pipefail

# ==========================================================================
# Nudito · Configurador opcional de pantalla de inicio de sesión (GDM)
# Aplica el wallpaper de bloqueo de dos carretes y modo oscuro en GDM.
# Requiere permisos de administrador (sudo) solo para la base de dconf de GDM.
# ==========================================================================

WALL_SRC="${XDG_DATA_HOME:-$HOME/.local/share}/backgrounds/nudito/nudito-lockscreen.jpg"
WALL_DEST="/usr/share/backgrounds/nudito/nudito-lockscreen.jpg"

if [[ ! -f "$WALL_SRC" ]]; then
  echo "Primero ejecutá ./install.sh para instalar los fondos de Nudito."
  exit 1
fi

echo "──● Copiando fondo de pantalla de bloqueo para GDM..."
sudo mkdir -p /usr/share/backgrounds/nudito
sudo cp "$WALL_SRC" "$WALL_DEST"
sudo chmod 644 "$WALL_DEST"

echo "──● Configurando perfil dconf de GDM (Nudito Oscuro + DM Sans)..."
sudo mkdir -p /etc/dconf/profile /etc/dconf/db/gdm.d

sudo tee /etc/dconf/profile/gdm >/dev/null <<'EOF'
user-db:user
system-db:gdm
file-db:/usr/share/gdm/greeter-dconf-defaults
EOF

sudo tee /etc/dconf/db/gdm.d/01-nudito >/dev/null <<EOF
[org/gnome/desktop/interface]
color-scheme='prefer-dark'
accent-color='red'
font-name='DM Sans 11'
icon-theme='Nudito'

[org/gnome/desktop/background]
picture-uri='file://$WALL_DEST'
picture-uri-dark='file://$WALL_DEST'
picture-options='zoom'
primary-color='#1B1416'
EOF

sudo dconf update
echo "✓ Listo. En el próximo inicio de sesión, GDM usará la estética Nudito."
echo "  Para revertirlo: sudo rm -f /etc/dconf/db/gdm.d/01-nudito && sudo dconf update"
