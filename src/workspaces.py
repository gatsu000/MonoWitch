#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Numbered workspaces for KDE Plasma 6.

Creates the desktops in one row, then binds Meta+1…9 to switch and
Meta+Shift+1…9 to move the active window. The bindings that were there
before are saved, and --revert puts them back.
"""
import argparse
import json
import os
from pathlib import Path

import dbus

META, SHIFT, CTRL = 0x10000000, 0x02000000, 0x04000000
KEY_0, KEY_F1 = 0x30, 0x01000030
STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "monowitch/shortcuts.json"
VDM = "org.kde.KWin.VirtualDesktopManager"


def wanted_shortcuts():
    keys = {}
    for n in range(1, 10):
        keys["plasmashell", f"activate task manager entry {n}"] = []
        keys["kwin", f"Switch to Desktop {n}"] = [META | (KEY_0 + n)]
        keys["kwin", f"Window to Desktop {n}"] = [META | SHIFT | (KEY_0 + n)]
    return keys


def default_shortcuts():
    keys = {}
    for n in range(1, 10):
        f_key = KEY_F1 + n - 1
        keys["kwin", f"Window to Desktop {n}"] = []
        keys["kwin", f"Switch to Desktop {n}"] = [META | f_key, CTRL | f_key] if n <= 4 else []
        keys["plasmashell", f"activate task manager entry {n}"] = [META | (KEY_0 + n)]
    return keys


class Shortcuts:
    def __init__(self, bus):
        self.accel = dbus.Interface(bus.get_object("org.kde.kglobalaccel", "/kglobalaccel"), "org.kde.KGlobalAccel")
        self.actions = {(component, str(action[1])): action
                        for component in ("plasmashell", "kwin")
                        for action in self.accel.allActionsForComponent([component, "", "", ""])}

    def read(self, names):
        """Current keys per action. A key sequence is four ints padded with zeros."""
        return {name: [int(seq[0][0]) for seq in self.accel.shortcutKeys(self.actions[name]) if seq[0][0]]
                for name in names if name in self.actions}

    def write(self, keys):
        # Free every key first. An action cannot take a key that another one still holds.
        for codes_of in (lambda name: [], keys.get):
            for name in keys:
                if name in self.actions:
                    sequences = [dbus.Struct((dbus.Array([code, 0, 0, 0], signature="i"),)) for code in codes_of(name)]
                    self.accel.setForeignShortcutKeys(self.actions[name], dbus.Array(sequences, signature="(ai)"))


def set_desktops(bus, count):
    """Raise the number of desktops to count. Never removes one."""
    manager = bus.get_object("org.kde.KWin", "/VirtualDesktopManager")
    props = dbus.Interface(manager, "org.freedesktop.DBus.Properties")
    existing = int(props.Get(VDM, "count"))
    for i in range(existing, count):
        dbus.Interface(manager, VDM).createDesktop(dbus.UInt32(i), f"Desktop {i + 1}")
    props.Set(VDM, "rows", dbus.UInt32(1))
    return max(existing, count)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--count", type=int, default=5, choices=range(1, 10), metavar="1-9",
                        help="minimum number of desktops (default: 5)")
    parser.add_argument("--revert", action="store_true", help="restore the previous shortcuts")
    args = parser.parse_args()
    try:
        bus = dbus.SessionBus()
        shortcuts = Shortcuts(bus)
        if args.revert:
            if STATE.is_file():
                shortcuts.write({(c, name): keys for c, name, keys in json.loads(STATE.read_text())})
                STATE.unlink()
                print("Previous workspace shortcuts restored.")
            else:
                shortcuts.write(default_shortcuts())
                print("No saved shortcuts found. Plasma defaults restored.")
            return
        total = set_desktops(bus, args.count)
        wanted = wanted_shortcuts()
        previous = shortcuts.read(wanted)
        # A second run must not save our own bindings as the previous ones.
        if not STATE.exists() and any(wanted[name] != keys for name, keys in previous.items()):
            STATE.parent.mkdir(parents=True, exist_ok=True)
            STATE.write_text(json.dumps([[*name, keys] for name, keys in previous.items()]))
        shortcuts.write(wanted)
        print(f"{total} desktops. Meta+1…9 switches, Meta+Shift+1…9 moves the active window.")
    except dbus.DBusException as error:
        raise SystemExit(f"Could not reach KWin or the shortcut service: {error.get_dbus_message()}") from None


if __name__ == "__main__":
    main()
