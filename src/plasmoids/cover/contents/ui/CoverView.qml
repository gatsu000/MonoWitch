import QtQuick
import org.kde.plasma.private.mpris as Mpris
import org.kde.kirigami as Kirigami
import "mw.js" as MW

// Cover card: the artwork of the current player, large. Click toggles play.
Item {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer

    Card {
        anchors.fill: parent
        pad: 8

        Kirigami.ShadowedImage {
            anchors.fill: parent
            radius: MW.radius - 8
            color: MW.pill
            source: root.player ? root.player.artUrl : ""
            fillMode: Image.PreserveAspectCrop
            sourceSize: Qt.size(width * 2, height * 2)
            asynchronous: true

            Image {
                anchors.centerIn: parent
                visible: !root.player || !root.player.artUrl
                source: "hat.svg"
                width: Math.floor(Math.min(parent.width, parent.height) / 32) * 16
                height: width
                smooth: false
                opacity: 0.75
            }
            TapHandler {
                enabled: !!root.player && (root.player.playbackStatus === Mpris.PlaybackStatus.Playing
                    ? root.player.canPause : root.player.canPlay)
                onTapped: root.player.PlayPause()
            }
        }
    }
}
