// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import "mw.js" as MW

// Clock card: hours and minutes in the middle, 60 second ticks along the card
// edge. Ticks up to the current second are lit. One repaint per second.
Item {
    id: root

    property date now: new Date()
    readonly property bool twelveHour: /ap/i.test(Qt.locale().timeFormat(Locale.ShortFormat))
    readonly property int hours: twelveHour ? (now.getHours() + 11) % 12 + 1 : now.getHours()

    Timer {
        interval: 1000
        running: root.visible
        repeat: true
        triggeredOnStart: true
        onTriggered: root.now = new Date()
    }

    Card {
        anchors.fill: parent
        id: card
        pad: 12

        Item {
            id: ring
            anchors.fill: parent
            readonly property real side: Math.min(width, height)
            readonly property int sec: root.now.getSeconds()

            Repeater {
                model: 60
                Rectangle {
                    required property int index
                    readonly property real s: ring.side
                    readonly property real d: index / 60 * 4 * s
                    readonly property bool major: index % 5 === 0
                    readonly property int len: major ? 10 : 6
                    // 0 = top, 1 = right, 2 = bottom, 3 = left (clockwise from top centre)
                    readonly property int edge: d < s / 2 ? 0 : d < 1.5 * s ? 1 : d < 2.5 * s ? 2 : d < 3.5 * s ? 3 : 0
                    readonly property real px: edge === 0 ? (d < s / 2 ? s / 2 + d : d - 3.5 * s)
                                             : edge === 1 ? s : edge === 2 ? s - (d - 1.5 * s) : 0
                    readonly property real py: edge === 0 ? 0 : edge === 1 ? d - s / 2
                                             : edge === 2 ? s : s - (d - 2.5 * s)
                    width: edge % 2 === 0 ? 2 : len
                    height: edge % 2 === 0 ? len : 2
                    radius: 1
                    x: (ring.width - s) / 2 + Math.round(px - (edge === 1 ? len : edge === 3 ? 0 : 1))
                    y: (ring.height - s) / 2 + Math.round(py - (edge === 2 ? len : edge === 0 ? 0 : 1))
                    color: index <= ring.sec ? MW.ink : (major ? MW.faint : MW.edge)
                }
            }

            Label {
                anchors.centerIn: parent
                text: root.hours + ":" + MW.pad2(root.now.getMinutes())
                elide: Text.ElideNone
                width: ring.width - 28
                horizontalAlignment: Text.AlignHCenter
                fontSizeMode: Text.Fit
                minimumPixelSize: MW.mid
                font.pixelSize: MW.huge
            }
        }
    }
}
