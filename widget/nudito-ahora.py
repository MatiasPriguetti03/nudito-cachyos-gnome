#!/usr/bin/env python3
"""
Nudito Ahora · Widget de escritorio GTK4 / Libadwaita para CachyOS GNOME.

Sigue las reglas de Nudito (docs/marca.md):
- Una cosa por pantalla ("Lo próximo").
- Tres respuestas siempre iguales: Hecho, Más tarde, No puedo hoy.
- Sin culpa, sin contadores de atraso, con Deshacer inmediato.
- Agregar en un paso (+ Atar algo).
"""

import json
import os
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk  # noqa: E402

CONFIG_DIR = Path.home() / ".config" / "nudito-widget"
DATA_FILE = CONFIG_DIR / "tareas.json"

DEFAULT_TASKS = [
    {
        "id": 1,
        "titulo": "Sacar la basura",
        "cuando": "Hoy, 20:00 · te toca a vos",
        "estado": "pendiente",
    },
    {
        "id": 2,
        "titulo": "Pagar UTE",
        "cuando": "Mañana · entre los dos",
        "estado": "pendiente",
    },
    {
        "id": 3,
        "titulo": "Comprar yerba y café",
        "cuando": "Esta semana · te toca a vos",
        "estado": "pendiente",
    },
]

CSS = """
window.nudito-card {
  background-color: @card_bg_color;
  border-radius: 24px;
  border: 1.5px solid @headerbar_border_color;
}
.nudito-chip {
  background-color: alpha(@accent_bg_color, 0.14);
  color: @accent_color;
  border-radius: 999px;
  padding: 5px 14px;
  font-family: "DM Sans", sans-serif;
  font-weight: 600;
  font-size: 13px;
}
.nudito-titulo {
  font-family: "Mulish", "DM Sans", sans-serif;
  font-weight: 800;
  font-size: 26px;
}
.nudito-meta {
  font-family: "DM Sans", sans-serif;
  font-size: 14px;
  opacity: 0.72;
}
.nudito-hecho {
  background-color: @accent_bg_color;
  color: @accent_fg_color;
  border-radius: 999px;
  min-height: 48px;
  font-family: "DM Sans", sans-serif;
  font-weight: 700;
  font-size: 15px;
  box-shadow: none;
}
.nudito-sec {
  border-radius: 999px;
  min-height: 46px;
  font-family: "DM Sans", sans-serif;
  font-weight: 600;
  font-size: 14px;
  box-shadow: none;
}
.nudito-pie {
  font-family: "DM Sans", sans-serif;
  font-size: 13px;
  opacity: 0.72;
}
"""


def cargar_tareas():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text(
            json.dumps(DEFAULT_TASKS, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return list(DEFAULT_TASKS)
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except Exception:
        return list(DEFAULT_TASKS)


def guardar_tareas(tareas):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(tareas, ensure_ascii=False, indent=2), encoding="utf-8"
    )


class NuditoAhoraWindow(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Nudito · Ahora")
        self.set_default_size(360, 320)
        self.set_resizable(False)
        self.add_css_class("nudito-card")

        self.tareas = cargar_tareas()
        self.ultimo_cambio = None

        self.toast_overlay = Adw.ToastOverlay()
        self.set_content(self.toast_overlay)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.toast_overlay.set_child(root)

        # Barra superior minimalista para mover/cerrar
        header = Adw.HeaderBar()
        header.set_show_title(False)
        header.add_css_class("flat")

        btn_agregar = Gtk.Button(label="+ Atar")
        btn_agregar.add_css_class("flat")
        btn_agregar.add_css_class("pill")
        btn_agregar.connect("clicked", self.alternar_entrada)
        header.pack_start(btn_agregar)
        root.append(header)

        # Contenido principal
        self.contenido = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=14,
            margin_top=6,
            margin_bottom=22,
            margin_start=24,
            margin_end=24,
        )
        root.append(self.contenido)

        # Entrada rápida en un paso (oculta por defecto)
        self.box_nueva = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.entry_nueva = Gtk.Entry(placeholder_text="¿Qué querés atar?")
        self.entry_nueva.set_hexpand(True)
        self.entry_nueva.connect("activate", self.guardar_nueva)
        btn_ok = Gtk.Button(label="Atar")
        btn_ok.add_css_class("suggested-action")
        btn_ok.add_css_class("pill")
        btn_ok.connect("clicked", self.guardar_nueva)
        self.box_nueva.append(self.entry_nueva)
        self.box_nueva.append(btn_ok)
        self.box_nueva.set_visible(False)
        self.contenido.append(self.box_nueva)

        # Chip "Lo próximo"
        chip_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.lbl_chip = Gtk.Label(label="Lo próximo")
        self.lbl_chip.add_css_class("nudito-chip")
        chip_row.append(self.lbl_chip)
        self.contenido.append(chip_row)

        # Título de la única tarea
        self.lbl_titulo = Gtk.Label(xalign=0, wrap=True)
        self.lbl_titulo.add_css_class("nudito-titulo")
        self.contenido.append(self.lbl_titulo)

        # Subtítulo
        self.lbl_meta = Gtk.Label(xalign=0, wrap=True)
        self.lbl_meta.add_css_class("nudito-meta")
        self.contenido.append(self.lbl_meta)

        # Espaciador
        spacer = Gtk.Box(vexpand=True)
        self.contenido.append(spacer)

        # Botón principal: Hecho
        self.btn_hecho = Gtk.Button(label="✓  Hecho")
        self.btn_hecho.add_css_class("nudito-hecho")
        self.btn_hecho.connect("clicked", lambda *_: self.accion("hecho"))
        self.contenido.append(self.btn_hecho)

        # Botones secundarios: Más tarde / No puedo hoy
        self.box_sec = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL, spacing=10, homogeneous=True
        )
        btn_tarde = Gtk.Button(label="Más tarde")
        btn_tarde.add_css_class("nudito-sec")
        btn_tarde.connect("clicked", lambda *_: self.accion("tarde"))
        btn_no = Gtk.Button(label="No puedo hoy")
        btn_no.add_css_class("nudito-sec")
        btn_no.connect("clicked", lambda *_: self.accion("manana"))
        self.box_sec.append(btn_tarde)
        self.box_sec.append(btn_no)
        self.contenido.append(self.box_sec)

        # Pie discreto
        self.lbl_pie = Gtk.Label(xalign=0.5)
        self.lbl_pie.add_css_class("nudito-pie")
        self.contenido.append(self.lbl_pie)

        self.refrescar()

    def pendientes(self):
        return [t for t in self.tareas if t.get("estado") == "pendiente"]

    def refrescar(self):
        lista = self.pendientes()
        if not lista:
            self.lbl_chip.set_label("Todo atado")
            self.lbl_titulo.set_label("Nada para ahora.")
            self.lbl_meta.set_label("Respirá tranquilo. Cuando haga falta, atás algo arriba.")
            self.btn_hecho.set_visible(False)
            self.box_sec.set_visible(False)
            self.lbl_pie.set_label("Nudito · Se acuerda por los dos.")
            return

        actual = lista[0]
        self.lbl_chip.set_label("Lo próximo")
        self.lbl_titulo.set_label(actual["titulo"])
        self.lbl_meta.set_label(actual.get("cuando", "Hoy · te toca a vos"))
        self.btn_hecho.set_visible(True)
        self.box_sec.set_visible(True)
        resto = len(lista) - 1
        if resto == 0:
            self.lbl_pie.set_label("Es la única para ahora")
        elif resto == 1:
            self.lbl_pie.set_label("Después hay una más")
        else:
            self.lbl_pie.set_label(f"Después hay {resto} más")

    def accion(self, tipo):
        lista = self.pendientes()
        if not lista:
            return
        tarea = lista[0]
        self.ultimo_cambio = json.loads(json.dumps(self.tareas))

        if tipo == "hecho":
            tarea["estado"] = "hecha"
            aviso = "Listo. Quedó hecha."
        elif tipo == "tarde":
            self.tareas.remove(tarea)
            tarea["cuando"] = "Más tarde · en 30 min"
            self.tareas.append(tarea)
            aviso = "La movimos para más tarde."
        else:
            self.tareas.remove(tarea)
            tarea["cuando"] = "Pasa para mañana"
            self.tareas.append(tarea)
            aviso = "Listo, pasa para mañana. Sin drama."

        guardar_tareas(self.tareas)
        self.refrescar()

        toast = Adw.Toast.new(aviso)
        toast.set_button_label("Deshacer")
        toast.set_timeout(5)
        toast.connect("button-clicked", self.deshacer)
        self.toast_overlay.add_toast(toast)

    def deshacer(self, *_):
        if self.ultimo_cambio is not None:
            self.tareas = self.ultimo_cambio
            self.ultimo_cambio = None
            guardar_tareas(self.tareas)
            self.refrescar()

    def alternar_entrada(self, *_):
        visible = not self.box_nueva.get_visible()
        self.box_nueva.set_visible(visible)
        if visible:
            self.entry_nueva.grab_focus()

    def guardar_nueva(self, *_):
        texto = self.entry_nueva.get_text().strip()
        if not texto:
            return
        nuevo_id = max((t.get("id", 0) for t in self.tareas), default=0) + 1
        self.tareas.insert(
            0,
            {
                "id": nuevo_id,
                "titulo": texto,
                "cuando": "Hoy · te toca a vos",
                "estado": "pendiente",
            },
        )
        guardar_tareas(self.tareas)
        self.entry_nueva.set_text("")
        self.box_nueva.set_visible(False)
        self.refrescar()


class NuditoAhoraApp(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id="uy.nudito.AhoraWidget",
            flags=Gio.ApplicationFlags.DEFAULT_FLAGS,
        )

    def do_activate(self):
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS.encode("utf-8"))
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )
        win = self.props.active_window
        if not win:
            win = NuditoAhoraWindow(self)
        win.present()


if __name__ == "__main__":
    app = NuditoAhoraApp()
    raise SystemExit(app.run(None))
