import QtQuick
import QtQuick.Layouts
import org.kde.plasma.private.mpris as Mpris
import org.kde.kirigami as Kirigami
import "mw.js" as MW

// Media card: cover on the left, title / artist / controls on the right,
// a 2px progress line with times at the bottom. The cover keeps its colors.
Item {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    // streams report no length (0) or int64 max: treat both as live
    readonly property bool timed: !!player && player.length > 0 && player.length < 24 * 3600 * 1e6
    readonly property bool playing: !!player && player.playbackStatus === Mpris.PlaybackStatus.Playing

    function clock(us) {
        const s = Math.max(0, Math.floor((us || 0) / 1000000));
        return Math.floor(s / 60) + ":" + MW.pad2(s % 60);
    }

    // MPRIS only pushes position on seeks; poll once a second while playing
    Timer {
        interval: 1000
        repeat: true
        running: root.visible && root.playing && root.timed
        onTriggered: root.player.updatePosition()
    }

    Card {
        anchors.fill: parent

        component Glyph: Text {
            id: g
            signal clicked()
            property bool active: true
            color: !active ? MW.faint : hover.hovered ? MW.white : MW.ink
            font.family: MW.font
            font.pixelSize: MW.mid
            HoverHandler { id: hover }
            TapHandler { enabled: g.active; onTapped: g.clicked() }
        }

        ColumnLayout {
            anchors.fill: parent
            spacing: 8

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 14

                Kirigami.ShadowedImage {
                    Layout.fillHeight: true
                    Layout.preferredWidth: height
                    radius: 12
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
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: 4

                    Item { Layout.fillHeight: true }
                    Text {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        textFormat: Text.PlainText
                        text: root.player && root.player.track ? root.player.track : "no signal"
                        elide: Text.ElideRight
                        color: MW.ink
                        font.family: MW.font
                        font.pixelSize: MW.mid
                    }
                    Text {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        textFormat: Text.PlainText
                        text: root.player ? (root.player.artist || root.player.identity || "") : ""
                        elide: Text.ElideRight
                        color: MW.dim
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                    RowLayout {
                        Layout.alignment: Qt.AlignHCenter
                        Layout.topMargin: 6
                        spacing: 22
                        Glyph {
                            text: MW.nerd ? String.fromCodePoint(0xF04AE) : "|◀"   // md skip-previous
                            active: !!root.player && root.player.canGoPrevious
                            onClicked: root.player.Previous()
                        }
                        Glyph {
                            text: MW.nerd ? String.fromCodePoint(root.playing ? 0xF03E4 : 0xF040A) : (root.playing ? "Ⅱ" : "▶")   // pause / play
                            active: !!root.player && (root.playing ? root.player.canPause : root.player.canPlay)
                            onClicked: root.player.PlayPause()
                        }
                        Glyph {
                            text: MW.nerd ? String.fromCodePoint(0xF04AD) : "▶|"   // md skip-next
                            active: !!root.player && root.player.canGoNext
                            onClicked: root.player.Next()
                        }
                    }
                    Item { Layout.fillHeight: true }
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 3
                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 4
                    radius: 2
                    color: MW.edge
                    Rectangle {
                        height: parent.height
                        radius: 2
                        color: MW.ink
                        width: root.timed ? parent.width * Math.max(0, Math.min(1, root.player.position / root.player.length))
                                          : root.player ? parent.width : 0
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Text {
                        text: root.clock(root.player ? root.player.position : 0)
                        color: MW.dim
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                    Item { Layout.fillWidth: true }
                    Text {
                        text: root.timed ? root.clock(root.player.length) : root.player ? "LIVE" : ""
                        color: MW.dim
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                }
            }
        }
    }
}
