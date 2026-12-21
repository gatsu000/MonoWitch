// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import org.kde.plasma.private.mpris as Mpris
import "mw.js" as MW

// Cover card: the artwork of the current player, large. Click toggles play.
Item {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer

    Card {
        anchors.fill: parent
        pad: 8

        Artwork {
            anchors.fill: parent
            radius: MW.radius - 8
            player: root.player
            TapHandler {
                enabled: !!root.player && (root.player.playbackStatus === Mpris.PlaybackStatus.Playing
                    ? root.player.canPause : root.player.canPlay)
                onTapped: root.player.PlayPause()
            }
        }
    }
}
