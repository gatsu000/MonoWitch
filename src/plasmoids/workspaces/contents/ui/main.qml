// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import org.kde.kirigami as Kirigami
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.taskmanager as TaskManager
import "mw.js" as MW

PlasmoidItem {
    id: root

    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation

    TaskManager.VirtualDesktopInfo {
        id: vdi
    }

    P5Support.DataSource {
        id: kwinExec
        engine: "executable"
        connectedSources: []
        onNewData: (source) => disconnectSource(source)
    }

    function switchTo(num) {
        if (num < 1 || num > vdi.numberOfDesktops) return;
        kwinExec.connectSource("dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.setCurrentDesktop int32:" + num);
    }

    function currentIndex() {
        return Math.max(0, vdi.desktopIds.indexOf(vdi.currentDesktop));
    }

    fullRepresentation: Item {
        Layout.fillHeight: true
        Layout.minimumWidth: row.implicitWidth + 8
        Layout.preferredWidth: row.implicitWidth + 8
        Layout.maximumWidth: row.implicitWidth + 8

        WheelHandler {
            // touchpads send many small steps: switch once per full notch (120)
            property real turned: 0
            onWheel: (event) => {
                turned += event.angleDelta.y;
                if (Math.abs(turned) < 120) return;
                root.switchTo(root.currentIndex() + (turned > 0 ? 0 : 2));   // 1-based neighbors
                turned = 0;
            }
        }

        RowLayout {
            id: row
            anchors.centerIn: parent
            spacing: 4

            Repeater {
                model: vdi.desktopIds

                delegate: Rectangle {
                    id: workspace
                    required property var modelData
                    required property int index

                    readonly property bool active: modelData === vdi.currentDesktop
                    readonly property bool occupied: deskTasks.count > 0

                    TaskManager.TasksModel {
                        id: deskTasks
                        groupMode: TaskManager.TasksModel.GroupDisabled
                        filterByVirtualDesktop: true
                        virtualDesktop: workspace.modelData
                    }

                    implicitWidth: 22
                    implicitHeight: 20
                    Accessible.role: Accessible.Button
                    Accessible.name: vdi.desktopNames[index] || String(index + 1)
                    Accessible.onPressAction: root.switchTo(index + 1)
                    color: active ? "#e8e8e8" : "#000000"
                    border.width: 1
                    border.color: active
                        ? "#e8e8e8"
                        : (hover.hovered ? "#cfcfcf" : (occupied ? "#8c8c8c" : "#3a3a3a"))

                    Text {
                        anchors.centerIn: parent
                        text: workspace.index + 1
                        font.family: Kirigami.Theme.defaultFont.family
                        font.pixelSize: MW.small
                        font.weight: workspace.active ? Font.Bold : Font.Normal
                        color: workspace.active ? "#000000" : (workspace.occupied ? "#e8e8e8" : "#8c8c8c")
                    }

                    // Subtle bottom bar on occupied inactive workspaces
                    Rectangle {
                        visible: workspace.occupied && !workspace.active
                        anchors.horizontalCenter: parent.horizontalCenter
                        anchors.bottom: parent.bottom
                        anchors.bottomMargin: 2
                        width: 8
                        height: 1
                        color: "#e8e8e8"
                    }

                    HoverHandler {
                        id: hover
                        cursorShape: Qt.PointingHandCursor
                    }

                    TapHandler {
                        onTapped: root.switchTo(workspace.index + 1)
                    }
                }
            }
        }
    }
}
