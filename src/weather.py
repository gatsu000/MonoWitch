#!/usr/bin/env python3
"""Copy the panel's weather station to Mono Witch cards without resetting Plasma."""

import json

from gen import weather_station


def main():
    import dbus

    station = weather_station(panel_only=True)
    if not station:
        raise SystemExit("Choose a station in the Plasma weather panel first.")
    shell = dbus.SessionBus().get_object("org.kde.plasmashell", "/PlasmaShell")
    script = "var station = " + json.dumps(station) + ";\n" + """
    var screens = desktopsForActivity(currentActivity());
    var count = 0;
    for (var i = 0; i < screens.length; i++) {
        var cards = screens[i].widgets("org.monowitch.desktop.weather");
        for (var j = 0; j < cards.length; j++) {
            if (cards[j].type !== "org.monowitch.desktop.weather") continue;
            cards[j].currentConfigGroup = ["General"];
            for (var k in station) cards[j].writeConfig(k, station[k]);
            count++;
        }
    }
    print(count);
    """
    result = shell.evaluateScript(script, dbus_interface="org.kde.PlasmaShell")
    if not str(result).strip().isdigit() or not int(result):
        raise SystemExit("No weather cards updated. Check the current Plasma activity.")
    print(f"Weather cards updated: {int(result)}")


if __name__ == "__main__":
    main()
