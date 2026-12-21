// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.private.mpris as Mpris
import "mw.js" as MW

// Media card: cover on the left, title / artist / controls on the right,
// a progress line with times at the bottom. Click the line to seek.
Item {
    id: root

    Mpris.Mpris2Model { id: mpris }
    readonly property var player: mpris.currentPlayer
    // streams report no length (0) or int64 max: treat both as live
    readonly property bool timed: !!player && player.length > 0 && player.length < 24 * 3600 * 1e6
    readonly property bool playing: !!player && player.playbackStatus === Mpris.PlaybackStatus.Playing

    function clock(us) {
        const s = Math.max(0, Math.floor((us || 0) / 1000000));
        const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
        return (h > 0 ? h + ":" + MW.pad2(m) : m) + ":" + MW.pad2(s % 60);
    }

    // MPRIS only pushes position on seeks; poll once a second while playing
    Timer {
        interval: 1000
        repeat: true
        running: root.visible && root.playing && root.timed
        onTriggered: root.player.updatePosition()
    }

    component Glyph: Text {
        id: g
        required property string label
        signal clicked()
        color: !enabled ? MW.edge : hover.hovered ? MW.ink : MW.dim
        font.family: MW.font
        font.pixelSize: MW.mid
        Accessible.role: Accessible.Button
        Accessible.name: label
        Accessible.onPressAction: g.clicked()
        HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
        TapHandler { onTapped: g.clicked() }
    }

    Card {
        anchors.fill: parent

        ColumnLayout {
            anchors.fill: parent
            spacing: 8

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 14

                Artwork {
                    Layout.fillHeight: true
                    Layout.preferredWidth: height
                    radius: 12
                    player: root.player
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: 4

                    Item { Layout.fillHeight: true }
                    Label {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        text: root.player && root.player.track ? root.player.track : "no signal"
                        font.pixelSize: MW.mid
                    }
                    Label {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        text: root.player ? (root.player.artist || root.player.identity || "") : ""
                        color: MW.dim
                    }
                    RowLayout {
                        Layout.alignment: Qt.AlignHCenter
                        Layout.topMargin: 6
                        spacing: 22
                        Glyph {
                            label: MW.tr("Previous", "Önceki")
                            text: MW.nerd ? String.fromCodePoint(0xF04AE) : "|◀"   // md skip-previous
                            enabled: !!root.player && root.player.canGoPrevious
                            onClicked: root.player.Previous()
                        }
                        Glyph {
                            label: root.playing ? MW.tr("Pause", "Duraklat") : MW.tr("Play", "Oynat")
                            text: MW.nerd ? String.fromCodePoint(root.playing ? 0xF03E4 : 0xF040A) : (root.playing ? "Ⅱ" : "▶")   // pause / play
                            enabled: !!root.player && (root.playing ? root.player.canPause : root.player.canPlay)
                            onClicked: root.player.PlayPause()
                        }
                        Glyph {
                            label: MW.tr("Next", "Sonraki")
                            text: MW.nerd ? String.fromCodePoint(0xF04AD) : "▶|"   // md skip-next
                            enabled: !!root.player && root.player.canGoNext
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
                    id: bar
                    Layout.fillWidth: true
                    implicitHeight: 4
                    radius: 2
                    color: MW.edge
                    Rectangle {
                        height: parent.height
                        radius: 2
                        color: MW.ink
                        width: root.timed ? parent.width * Math.max(0, Math.min(1, root.player.position / root.player.length))
                                          : root.playing ? parent.width : 0
                    }
                    // taller than the line, so it is easy to hit
                    Item {
                        anchors.fill: parent
                        anchors.margins: -6
                        enabled: root.timed && root.player.canSeek
                        HoverHandler { cursorShape: Qt.PointingHandCursor }
                        TapHandler {
                            onTapped: point => {
                                const x = Math.max(0, Math.min(bar.width, point.position.x - 6));
                                root.player.position = Math.round(x / bar.width * root.player.length);
                            }
                        }
                    }
                }
                RowLayout {
                    Layout.fillWidth: true
                    Label {
                        text: root.player ? root.clock(root.player.position) : ""
                        color: MW.dim
                    }
                    Item { Layout.fillWidth: true }
                    Label {
                        text: root.timed ? root.clock(root.player.length) : root.playing ? MW.tr("LIVE", "CANLI") : ""
                        color: MW.dim
                    }
                }
            }
        }
    }
}
