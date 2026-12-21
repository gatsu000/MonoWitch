// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: ResourcesView {
        Layout.minimumWidth: 224
        Layout.minimumHeight: 208
        Layout.preferredWidth: 320
        Layout.preferredHeight: 320
    }
}
