#!/usr/bin/env python3
"""Configure Hyprland-style workspaces and shortcuts for KDE Plasma 6.

Apply (default):
  - Ensures at least N virtual desktops (default 5) in 1 row (kwinrc + live KWin DBus)
  - Unbinds Plasma's Meta+1..9 task manager entry shortcuts
  - Binds Super+1..9       -> KWin Switch to Desktop 1..9
  - Binds Super+Shift+1..9 -> KWin Window to Desktop 1..9

Revert (--revert):
  - Restores Plasma's default Meta+1..9 task manager entry shortcuts
  - Restores KWin's default Ctrl+F1..F4 / Meta+F1..F4 desktop shortcuts
  - Clears Window to Desktop 1..9 shortcuts
"""
import argparse
import subprocess
import sys

QT_META = 0x10000000
QT_SHIFT = 0x02000000
QT_CTRL = 0x04000000
QT_KEY_0 = 0x30
QT_KEY_F1 = 0x01000030


def key_seq(*codes):
    """Build a KGlobalAccel a(ai) shortcut list from Qt key codes."""
    import dbus
    return dbus.Array(
        [dbus.Struct((dbus.Array([c, 0, 0, 0], signature="i"),)) for c in codes],
        signature="(ai)",
    )


def set_virtual_desktops(count: int, rows: int = 1):
    import dbus

    current = subprocess.check_output(
        ["kreadconfig6", "--file", "kwinrc", "--group", "Desktops", "--key", "Number", "--default", "1"],
        text=True,
    ).strip()
    count = max(count, int(current))
    subprocess.run(
        ["kwriteconfig6", "--file", "kwinrc", "--group", "Desktops", "--key", "Number", str(count)],
        check=True,
    )
    subprocess.run(
        ["kwriteconfig6", "--file", "kwinrc", "--group", "Desktops", "--key", "Rows", str(rows)],
        check=True,
    )
    try:
        bus = dbus.SessionBus()
        obj = bus.get_object("org.kde.KWin", "/VirtualDesktopManager")
        vdm = dbus.Interface(obj, "org.kde.KWin.VirtualDesktopManager")
        props = dbus.Interface(obj, "org.freedesktop.DBus.Properties")

        desktops = list(props.Get("org.kde.KWin.VirtualDesktopManager", "desktops"))
        for i in range(len(desktops), count):
            vdm.createDesktop(dbus.UInt32(i), f"Desktop {i + 1}")
        props.Set("org.kde.KWin.VirtualDesktopManager", "rows", dbus.UInt32(rows))
    except dbus.DBusException as e:
        print(f"note: live VirtualDesktopManager update skipped ({e})", file=sys.stderr)


def load_actions(iface, component: str) -> dict:
    actions = iface.allActionsForComponent([component, "", "", ""])
    return {str(a[1]): a for a in actions}


def apply_shortcuts():
    import dbus
    bus = dbus.SessionBus()
    ga = dbus.Interface(
        bus.get_object("org.kde.kglobalaccel", "/kglobalaccel"),
        "org.kde.KGlobalAccel",
    )

    plasma = load_actions(ga, "plasmashell")
    kwin = load_actions(ga, "kwin")

    # 1. Free Meta+1..9 from Plasma task manager entries
    for n in range(1, 10):
        act = plasma.get(f"activate task manager entry {n}")
        if act is not None:
            ga.setForeignShortcutKeys(act, key_seq())

    # 2. Bind Super+1..9 -> Switch to Desktop 1..9
    #    and Super+Shift+1..9 -> Window to Desktop 1..9
    for n in range(1, 10):
        sw = kwin.get(f"Switch to Desktop {n}")
        if sw is not None:
            ga.setForeignShortcutKeys(sw, key_seq(QT_META | (QT_KEY_0 + n)))
        mv = kwin.get(f"Window to Desktop {n}")
        if mv is not None:
            ga.setForeignShortcutKeys(mv, key_seq(QT_META | QT_SHIFT | (QT_KEY_0 + n)))


def revert_shortcuts():
    import dbus
    bus = dbus.SessionBus()
    ga = dbus.Interface(
        bus.get_object("org.kde.kglobalaccel", "/kglobalaccel"),
        "org.kde.KGlobalAccel",
    )

    plasma = load_actions(ga, "plasmashell")
    kwin = load_actions(ga, "kwin")

    for n in range(1, 10):
        mv = kwin.get(f"Window to Desktop {n}")
        if mv is not None:
            ga.setForeignShortcutKeys(mv, key_seq())
        sw = kwin.get(f"Switch to Desktop {n}")
        if sw is not None:
            if n <= 4:
                f_key = QT_KEY_F1 + (n - 1)
                ga.setForeignShortcutKeys(sw, key_seq(QT_META | f_key, QT_CTRL | f_key))
            else:
                ga.setForeignShortcutKeys(sw, key_seq())

    for n in range(1, 10):
        act = plasma.get(f"activate task manager entry {n}")
        if act is not None:
            ga.setForeignShortcutKeys(act, key_seq(QT_META | (QT_KEY_0 + n)))


def main():
    p = argparse.ArgumentParser(description="Mono Witch Hyprland-style workspaces")
    p.add_argument("--count", type=int, default=5, help="minimum number of virtual desktops (default: 5)")
    p.add_argument("--revert", action="store_true", help="restore default Plasma shortcuts")
    args = p.parse_args()

    if args.revert:
        revert_shortcuts()
        print("Workspace shortcuts reverted to Plasma defaults.")
    else:
        set_virtual_desktops(max(1, min(args.count, 9)))
        apply_shortcuts()
        print(f"Workspaces configured ({args.count} desktops, Super+1..9 switch, Super+Shift+1..9 move window).")


if __name__ == "__main__":
    main()
