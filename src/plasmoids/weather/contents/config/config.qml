// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import org.kde.plasma.configuration
import "../ui/mw.js" as MW

ConfigModel {
    ConfigCategory {
        name: MW.tr("Location", "Konum")
        icon: "mark-location"
        source: "ConfigLocation.qml"
    }
}
