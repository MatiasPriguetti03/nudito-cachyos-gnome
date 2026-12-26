# Nudito × CachyOS GNOME

Temática integral para **GNOME (probado en GNOME 51 / Libadwaita)** en **CachyOS**, inspirada fielmente en la identidad visual y las reglas de diseño para TDAH de **[Nudito](https://github.com/MatiasPriguetti03/nudito)**: superficies planas y cálidas, sin sombras decorativas ni degradados, tipografía **Mulish + DM Sans**, mucho aire y un único hilo rojo como acento.

> *«El nudito para acordarse. El hilo rojo que los une.»*

---

## Vistas previas

### Modo Claro (`#FAF5F0` · Hilo `#CC2336`)
![Escritorio CachyOS GNOME — Nudito Claro](previews/desktop-claro.jpg)

### Modo Oscuro (`#1B1416` · Hilo `#E8485C`)
![Escritorio CachyOS GNOME — Nudito Oscuro](previews/desktop-oscuro.jpg)

### Antes y después en GNOME 51
Capturas reales del Shell: a la izquierda el tema anterior y a la derecha el actual.

![Comparación del tema en claro y oscuro](previews/antes-despues.png)

### Cursor «Hilo»
![Cursor Nudito sobre Claro y Oscuro](previews/cursores.png)

### Wallpapers generados con Google IA
| Claro | Oscuro (automático) | Pantalla de bloqueo / GDM |
| :---: | :---: | :---: |
| ![Claro](wallpapers/nudito-claro.jpg) | ![Oscuro](wallpapers/nudito-oscuro.jpg) | ![Lockscreen](wallpapers/nudito-lockscreen.jpg) |

---

## Qué incluye este repositorio

| Capa | Carpeta / Archivo | Detalle |
| :--- | :--- | :--- |
| **Wallpapers + XML dinámico** | `wallpapers/` | Claro, Oscuro coincidente (cambia solo con GNOME) y Pantalla de bloqueo de dos carretes |
| **GTK4 / Libadwaita + GTK3** | `gtk-4.0/`, `gtk-3.0/` | Ventanas planas, bordes de `1.5px`, botones píldora y todos los tokens de Nudito |
| **GNOME Shell** | `themes/Nudito-Light/`, `themes/Nudito-Dark/` | Barra superior flotante en píldora, Quick Settings, notificaciones «La voz de Nudito», calendario almanaque, dock flotante y pantalla de bloqueo con reloj y contraseña en tarjetas (el hilo rojo bajo la hora). La extensión `gnome-shell/nudito-bloqueo@nudito` mantiene el tema al bloquear, porque GNOME apaga User Themes en ese momento |
| **Íconos SVG** | `icons/Nudito/` | Carpetas en papel cálido atadas con hilo rojo, logo oficial (claro y oscuro invertido) e ícono simbólico de 2 px (hereda `Papirus` y `Adwaita`) |
| **Cursor «Hilo»** | `cursors/build.py` | Cursor plano en Tinta con borde Papel y el hilo rojo como detalle: la puntita que cuelga, el nudito atado en el dedo y el hilo que da la vuelta mientras espera. Se genera desde SVG al instalar (necesita `librsvg` y `python-pillow`) |
| **Widget nativo GTK4** | `widget/nudito-ahora.py` | **Nudito · Ahora**: una sola tarea por vez, `Hecho` / `Más tarde` / `No puedo hoy`, `Deshacer` y `+ Atar` en un paso |
| **Colores de persona** | `bin/nudito-tema` | Soporte para los 6 acentos de Nudito: `hilo`, `noche`, `miel`, `musgo`, `violeta`, `petroleo` y `cacao` |
| **Shell y Terminales** | `fish/`, `terminal/`, `alacritty/`, `ghostty/`, `fastfetch/`, `starship/` | Temas Claro y Oscuro para **Fish** (defecto en CachyOS), **Ptyxis**, **Kitty**, **Alacritty**, **Ghostty**, **Fastfetch** con logo ASCII y **Starship** |
| **Editores** | `gtksourceview-5/`, `vscode/nudito-theme/` | Esquemas para **GNOME Text Editor / Builder** y extensión local para **VS Code / VSCodium / Cursor** |
| **Presets calmos + GDM** | `dconf/`, `scripts/instalar-gdm.sh` | Presets `dconf` para **Dash to Dock** y GNOME calmo sin distracciones + script opcional para pantalla de login **GDM** |
| **Simulador interactivo** | `previews/simulador.html` | Abrilo en el navegador para probar el escritorio antes de instalar |

---

## Instalación rápida en CachyOS GNOME

```bash
git clone https://github.com/MatiasPriguetti03/nudito-cachyos-gnome.git
cd nudito-cachyos-gnome

# Dependencias recomendadas en CachyOS / Arch
sudo pacman -S --needed gnome-shell-extensions papirus-icon-theme fastfetch python-gobject libadwaita librsvg python-pillow

# Instalar en modo claro (o cambiá "claro" por "oscuro")
./install.sh claro
```

> El instalador crea un respaldo automático de tus archivos previos en `~/.nudito-gnome-backup-<fecha>`.

### Comandos incluidos

```bash
# Alternar entre Nudito Claro y Nudito Oscuro
nudito-tema toggle

# Probar cualquiera de los colores de persona de Nudito
nudito-tema claro noche
nudito-tema oscuro miel
nudito-tema oscuro musgo

# Abrir el widget flotante de tareas "Nudito · Ahora"
nudito-ahora

# (Opcional) Aplicar la pantalla de bloqueo en GDM
./scripts/instalar-gdm.sh

# Revertir todos los cambios
./uninstall.sh
```

### Extensiones recomendadas en GNOME

1. **User Themes** (`gnome-shell-extensions`) — activa `Nudito-Light` y `Nudito-Dark` en la barra superior, Quick Settings y notificaciones.
2. **Dash to Dock** — deja el dock flotante inferior estilo píldora (`install.sh` ya carga su preset `dconf`).
3. **Logo Menu** *(opcional)* — permite mostrar el ícono simbólico de Nudito (`start-here-symbolic`) en la esquina superior izquierda.
