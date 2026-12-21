// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Layouts
import org.kde.kirigami as Kirigami

ColumnLayout {
    id: picker
    required property font currentFont
    required property bool busy
    required property bool failed
    signal chosen(string mode)

    Layout.minimumWidth: Math.max(320, implicitWidth)
    Layout.preferredWidth: Layout.minimumWidth
    Layout.minimumHeight: implicitHeight
    Layout.preferredHeight: implicitHeight
    spacing: 6

    RowLayout {
        Layout.fillWidth: true
        Layout.margins: 6
        Controls.Label {
            text: "Desktop font"
            font.bold: true
        }
        Item { Layout.fillWidth: true }
        Controls.Label {
            text: picker.currentFont.family + " · " + picker.currentFont.pointSize + " pt"
            opacity: 0.8
        }
    }

    Repeater {
        model: [
            { mode: "pixel", family: "DepartureMono Nerd Font", size: 8.25 },
            { mode: "readable", family: "Noto Sans", size: 10 }
        ]
        delegate: Controls.ItemDelegate {
            id: choice
            required property var modelData
            readonly property bool installed: Qt.fontFamilies().includes(modelData.family)
            readonly property bool current: picker.currentFont.family === modelData.family
                && Math.abs(picker.currentFont.pointSize - modelData.size) < 0.01
            Layout.fillWidth: true
            padding: 12
            enabled: installed && !picker.busy
            background: Rectangle {
                radius: 5
                color: Qt.alpha(choice.palette.text, choice.hovered || choice.down ? 0.16 : choice.current ? 0.09 : 0.03)
                border.color: Qt.alpha(choice.palette.text, choice.visualFocus ? 1 : choice.current ? 0.55 : 0.15)
            }
            Accessible.name: modelData.family + ", " + modelData.size + " pt"
                + (current ? ", selected" : installed ? "" : ", not installed")
            onClicked: if (!current) picker.chosen(modelData.mode)

            contentItem: RowLayout {
                spacing: 12
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 6
                    RowLayout {
                        Controls.Label {
                            text: choice.modelData.family
                            font.bold: true
                        }
                        Controls.Label {
                            text: choice.modelData.size + " pt"
                            opacity: 0.8
                        }
                    }
                    Controls.Label {
                        text: choice.installed ? "Moonlight   Aa Bb   Il1 O0   0123456789" : "Not installed"
                        font.family: choice.installed ? choice.modelData.family : picker.currentFont.family
                        font.pointSize: choice.installed ? choice.modelData.size : picker.currentFont.pointSize
                    }
                }
                Controls.Label {
                    Layout.preferredWidth: 18
                    text: "✓"
                    font.family: "sans-serif"
                    font.pixelSize: 18
                    opacity: choice.current ? 1 : 0
                }
            }
        }
    }

    Controls.Label {
        Layout.margins: 6
        text: picker.failed ? "Couldn’t change the font. Try again."
            : picker.busy ? "Applying font…" : "Select a row to apply the desktop font."
        color: picker.failed ? Kirigami.Theme.negativeTextColor : palette.windowText
        opacity: picker.failed ? 1 : 0.8
    }
}
