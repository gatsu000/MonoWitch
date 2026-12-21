// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    id: root
    readonly property var station: Plasmoid.configuration
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: WeatherView {
        Layout.minimumWidth: 160
        Layout.minimumHeight: 160
        Layout.preferredWidth: 208
        Layout.preferredHeight: 224
        provider: root.station["provider"]
        placeInfo: root.station["placeInfo"]
        placeDisplayName: root.station["placeDisplayName"]
    }
}
