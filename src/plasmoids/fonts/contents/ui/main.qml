// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.plasma5support as P5Support

PlasmoidItem {
    id: root
    readonly property font currentFont: Kirigami.Theme.defaultFont
    readonly property bool busy: runner.connectedSources.length > 0
    property bool failed: false
    preferredRepresentation: compactRepresentation
    toolTipMainText: "Desktop font"
    toolTipSubText: currentFont.family + " · " + currentFont.pointSize + " pt"

    function applyFont(mode: string): void {
        if (busy) return
        failed = false
        const path = decodeURIComponent(Qt.resolvedUrl("switch.sh").toString().slice(7))
        runner.connectSource("bash '" + path.replace(/'/g, "'\\''") + "' " + mode)
    }

    P5Support.DataSource {
        id: runner
        engine: "executable"
        connectedSources: []
        onNewData: (source, data) => {
            root.failed = data["exit code"] !== 0
            disconnectSource(source)
            if (!root.failed) root.expanded = false
        }
    }

    compactRepresentation: Controls.ToolButton {
        Layout.minimumWidth: 46
        Layout.preferredWidth: 46
        Layout.maximumWidth: 46
        Layout.fillHeight: true
        text: "Aa"
        font.pixelSize: 15
        icon.name: root.expanded ? "arrow-up" : "arrow-down"
        icon.width: 12
        icon.height: 12
        display: Controls.AbstractButton.TextBesideIcon
        LayoutMirroring.enabled: true
        checked: root.expanded
        Accessible.name: root.toolTipMainText + ", " + root.toolTipSubText
        onClicked: root.expanded = !root.expanded
    }

    fullRepresentation: FontPicker {
        currentFont: root.currentFont
        busy: root.busy
        failed: root.failed
        onChosen: mode => root.applyFont(mode)
    }
}
