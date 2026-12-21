// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.kirigami as Kirigami
import "mw.js" as MW

// Album cover in its own colors, or the witch hat when there is none.
Kirigami.ShadowedImage {
    id: art
    property var player: null

    color: MW.pill
    source: player ? player.artUrl : ""
    fillMode: Image.PreserveAspectCrop
    sourceSize: Qt.size(width * 2, height * 2)
    asynchronous: true

    Image {
        anchors.centerIn: parent
        visible: art.status !== Image.Ready
        source: "hat.svg"
        // whole multiples of the 16px art keep the pixels square
        width: Math.floor(Math.min(parent.width, parent.height) / 32) * 16
        height: width
        smooth: false
        opacity: 0.75
    }
}
