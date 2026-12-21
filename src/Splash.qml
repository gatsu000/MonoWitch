// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick

Rectangle {
    id: root
    color: "#000000"
    property int stage

    Column {
        anchors.centerIn: parent
        spacing: 22

        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            source: "images/hat.svg"
            sourceSize.width: 96
            sourceSize.height: 96
            smooth: false
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "summoning desktop" + (blink.on ? "_" : " ")
            color: "#e8e8e8"
            font.family: "DepartureMono Nerd Font"
            font.pixelSize: 22
        }

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 6
            Repeater {
                model: 7
                Rectangle {
                    required property int index
                    width: 11; height: 11
                    color: index < root.stage ? "#e8e8e8" : "transparent"
                    border.color: "#8c8c8c"
                    border.width: 1
                }
            }
        }
    }

    Timer {
        id: blink
        property bool on: true
        interval: 450; running: true; repeat: true
        onTriggered: on = !on
    }
}
