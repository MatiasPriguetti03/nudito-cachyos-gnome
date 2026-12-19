// Nudito Bloqueo · mantiene el tema de GNOME Shell en la pantalla de bloqueo.
//
// Al bloquear, GNOME apaga las extensiones que no declaran el modo
// «unlock-dialog», y User Themes no lo declara: el Shell vuelve al tema por
// defecto. Esta extensión sí queda activa con la sesión bloqueada y, en ese
// momento, vuelve a cargar el tema elegido en User Themes. Al desbloquear no
// hace nada: User Themes se reactiva y retoma el control.

import GLib from 'gi://GLib';
import Gio from 'gi://Gio';

import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

const USER_THEME_SCHEMA = 'org.gnome.shell.extensions.user-theme';

export default class NuditoBloqueo extends Extension {
    enable() {
        this._sessionId = Main.sessionMode.connect('updated', () => this._schedule());
        this._schedule();
    }

    disable() {
        if (this._sessionId) {
            Main.sessionMode.disconnect(this._sessionId);
            this._sessionId = 0;
        }
        if (this._idleId) {
            GLib.source_remove(this._idleId);
            this._idleId = 0;
        }
    }

    // Se aplica después de que GNOME termine de apagar User Themes,
    // que también reacciona al cambio de modo.
    _schedule() {
        if (this._idleId)
            return;
        this._idleId = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
            this._idleId = 0;
            this._apply();
            return GLib.SOURCE_REMOVE;
        });
    }

    _apply() {
        if (!Main.sessionMode.isLocked)
            return;

        const stylesheet = this._findStylesheet(this._themeName());
        if (!stylesheet)
            return;

        Main.setThemeStylesheet(stylesheet);
        Main.loadTheme();
    }

    _themeName() {
        const source = Gio.SettingsSchemaSource.get_default();
        if (source?.lookup(USER_THEME_SCHEMA, true)) {
            const name = new Gio.Settings({schema_id: USER_THEME_SCHEMA}).get_string('name');
            if (name)
                return name;
        }
        // Sin User Themes: elegir Nudito según el modo claro u oscuro.
        const scheme = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'})
            .get_string('color-scheme');
        return scheme === 'prefer-dark' ? 'Nudito-Dark' : 'Nudito-Light';
    }

    _findStylesheet(name) {
        const dirs = [
            GLib.build_filenamev([GLib.get_home_dir(), '.themes']),
            GLib.build_filenamev([GLib.get_user_data_dir(), 'themes']),
            ...GLib.get_system_data_dirs().map(d => GLib.build_filenamev([d, 'themes'])),
        ];
        for (const dir of dirs) {
            const path = GLib.build_filenamev([dir, name, 'gnome-shell', 'gnome-shell.css']);
            if (GLib.file_test(path, GLib.FileTest.EXISTS))
                return path;
        }
        return null;
    }
}
