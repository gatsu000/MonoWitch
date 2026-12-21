// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import org.kde.ksysguard.sensors as Sensors
import "mw.js" as MW

// System resources card, fed by Plasma's ksystemstats sensors. Polling stops
// while the card is hidden. Values stay white until they reach a warning level.
Item {
    id: root

    readonly property bool compact: height < 300   // no details, no history
    readonly property int historySize: 28
    property var history: []        // [{ cpu, ram }], oldest first
    property string shown: "cpu"    // history on display: "cpu" or "ram"

    component Reading: Sensors.Sensor {
        readonly property bool ready: status === Sensors.Sensor.Ready && isFinite(Number(value))
        readonly property real num: ready ? Number(value) : 0
        enabled: root.visible
        updateRateLimit: 2000
    }

    Reading { id: cpu; sensorId: "cpu/all/usage" }
    Reading { id: cpuTemp; sensorId: "cpu/all/averageTemperature" }
    Reading { id: cpuFreq; sensorId: "cpu/all/averageFrequency" }   // MHz
    Reading { id: ram; sensorId: "memory/physical/usedPercent" }
    Reading { id: ramUsed; sensorId: "memory/physical/used" }
    Reading { id: ramTotal; sensorId: "memory/physical/total" }
    Reading { id: swap; sensorId: "memory/swap/usedPercent" }
    Reading { id: swapTotal; sensorId: "memory/swap/total" }
    Reading { id: gpu; sensorId: "gpu/all/usage" }
    Reading { id: vramUsed; sensorId: "gpu/all/usedVram" }
    Reading { id: vramTotal; sensorId: "gpu/all/totalVram" }
    Reading { id: disk; sensorId: "disk/all/usedPercent"; updateRateLimit: 10000 }
    Reading { id: diskUsed; sensorId: "disk/all/used"; updateRateLimit: 10000 }
    Reading { id: diskTotal; sensorId: "disk/all/total"; updateRateLimit: 10000 }
    Reading { id: diskFree; sensorId: "disk/all/free"; updateRateLimit: 10000 }
    Reading { id: diskRead; sensorId: "disk/all/read" }
    Reading { id: diskWrite; sensorId: "disk/all/write" }
    Reading { id: netDown; sensorId: "network/all/download" }
    Reading { id: netUp; sensorId: "network/all/upload" }
    Reading { id: uptime; sensorId: "os/system/uptime"; updateRateLimit: 30000 }

    function percent(v: real): string {
        const n = Math.round(Math.max(0, Math.min(100, v)));
        return MW.tr(n + "%", "%" + n);
    }

    function bytes(v: real): string {
        const units = ["B", "K", "M", "G", "T"];
        let i = 0;
        for (; v >= 1024 && i < units.length - 1; i++) {
            v /= 1024;
        }
        return (i < 3 || v >= 100 ? Math.round(v) : v.toFixed(1)) + units[i];
    }

    function rate(sensor: var): string {
        return sensor.ready ? bytes(sensor.num) + "/s" : "–";
    }

    function usage(used: var, total: var): string {
        return used.ready && total.num > 0 ? bytes(used.num) + "/" + bytes(total.num) : used.num > 0 ? bytes(used.num) : "";
    }

    function duration(seconds: real): string {
        const m = Math.floor(seconds / 60), h = Math.floor(m / 60), d = Math.floor(h / 24);
        const min = MW.tr("m", "dk"), hour = MW.tr("h", "s"), day = MW.tr("d", "g");
        return d > 0 ? d + day + " " + h % 24 + hour : h > 0 ? h + hour + " " + m % 60 + min : m + min;
    }

    function tone(value: real, warnAt: real, critAt: real, normal: string): string {
        return value >= critAt ? MW.crit : value >= warnAt ? MW.warn : normal;
    }

    Timer {
        interval: 2000
        running: root.visible && !root.compact
        repeat: true
        onTriggered: if (cpu.ready && ram.ready)
            root.history = root.history.concat({ cpu: cpu.num, ram: ram.num }).slice(-root.historySize)
    }

    // Title and badge, percentage, optional detail line, 12-segment meter
    component Tile: Rectangle {
        id: tile
        required property string title
        required property var sensor
        property string badge
        property string badgeColor: MW.dim
        property string detail
        property real warnAt: 75
        property real critAt: 90
        readonly property string accent: sensor.ready ? root.tone(sensor.num, warnAt, critAt, MW.ink) : MW.faint

        Layout.fillWidth: true
        Layout.preferredWidth: 1    // equal columns
        implicitHeight: body.implicitHeight + 12
        radius: 10
        color: MW.pill
        border.color: sensor.ready && sensor.num >= warnAt ? Qt.alpha(accent, 0.55) : MW.edge

        ColumnLayout {
            id: body
            anchors.fill: parent
            anchors.margins: 6
            anchors.leftMargin: 9
            anchors.rightMargin: 9
            spacing: 2

            RowLayout {
                Layout.fillWidth: true
                Label { text: tile.title; color: MW.dim }
                Label {
                    Layout.fillWidth: true
                    horizontalAlignment: Text.AlignRight
                    text: tile.badge
                    color: tile.badgeColor
                }
            }
            Label {
                text: tile.sensor.ready ? root.percent(tile.sensor.num) : "–"
                color: tile.accent
                font.pixelSize: MW.mid
            }
            Label {
                visible: !root.compact
                Layout.fillWidth: true
                text: tile.detail
                color: MW.dim
            }
            RowLayout {
                Layout.fillWidth: true
                spacing: 2
                Repeater {
                    model: 12
                    Rectangle {
                        required property int index
                        Layout.fillWidth: true
                        implicitHeight: 4
                        radius: 1
                        color: index < Math.round(tile.sensor.num / 100 * 12) ? tile.accent : MW.edge
                    }
                }
            }
        }
    }

    Card {
        anchors.fill: parent

        ColumnLayout {
            anchors.fill: parent
            spacing: root.compact ? 5 : 8

            RowLayout {
                Layout.fillWidth: true
                Label {
                    Layout.fillWidth: true
                    text: MW.tr("SYSTEM", "SİSTEM")
                }
                Label {
                    visible: uptime.ready
                    text: MW.tr("UP ", "AÇIK ") + root.duration(uptime.num)
                    color: MW.dim
                }
            }

            GridLayout {
                Layout.fillWidth: true
                columns: 2
                rowSpacing: root.compact ? 5 : 8
                columnSpacing: 8

                Tile {
                    title: "CPU"
                    sensor: cpu
                    badge: cpuTemp.num > 0 ? Math.round(cpuTemp.num) + "°C" : ""
                    badgeColor: root.tone(cpuTemp.num, 75, 88, MW.dim)
                    detail: cpuFreq.num > 0 ? (cpuFreq.num / 1000).toFixed(1) + " GHz" : ""
                }
                Tile {
                    title: "RAM"
                    sensor: ram
                    badge: root.compact && ramUsed.ready ? root.bytes(ramUsed.num) : ""
                    detail: root.usage(ramUsed, ramTotal)
                }
                Tile {
                    title: "GPU"
                    sensor: gpu
                    warnAt: 80
                    critAt: 95
                    detail: vramUsed.num > 0 ? "VRAM " + root.usage(vramUsed, vramTotal) : ""
                }
                Tile {
                    title: MW.tr("DISK", "DİSK")
                    sensor: disk
                    warnAt: 85
                    critAt: 92
                    badge: diskFree.ready ? root.bytes(diskFree.num) + MW.tr(" free", " boş") : ""
                    detail: root.usage(diskUsed, diskTotal)
                }
            }

            // Load history: one bar every two seconds. Click to switch between CPU and RAM.
            Rectangle {
                visible: !root.compact
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: 10
                color: MW.pill
                border.color: hover.hovered ? MW.rim : MW.edge

                HoverHandler { id: hover; cursorShape: Qt.PointingHandCursor }
                TapHandler { onTapped: root.shown = root.shown === "cpu" ? "ram" : "cpu" }

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 6
                    anchors.leftMargin: 9
                    anchors.rightMargin: 9
                    spacing: 4

                    Label {
                        text: root.shown.toUpperCase() + MW.tr(" HISTORY", " GEÇMİŞİ")
                        color: MW.dim
                    }
                    Item {
                        id: bars
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        Repeater {
                            model: root.historySize
                            Rectangle {
                                required property int index
                                readonly property var sample: root.history[index - root.historySize + root.history.length]
                                readonly property real value: sample ? sample[root.shown] : 0
                                readonly property real step: (bars.width + 2) / root.historySize
                                x: index * step
                                width: step - 2
                                height: Math.max(2, bars.height * value / 100)
                                anchors.bottom: parent.bottom
                                radius: 1
                                color: sample ? root.tone(value, 75, 90, MW.dim) : MW.edge
                            }
                        }
                    }
                }
            }

            RowLayout {
                visible: !root.compact
                Layout.fillWidth: true
                spacing: 8
                Label { text: MW.tr("DISK", "DİSK"); color: MW.faint }
                Label { text: MW.tr("R ", "O ") + root.rate(diskRead); color: MW.dim }
                Label { text: MW.tr("W ", "Y ") + root.rate(diskWrite); color: MW.dim }
                Item { Layout.fillWidth: true }
            }
            RowLayout {
                Layout.fillWidth: true
                spacing: 8
                Label { text: MW.tr("NET", "AĞ"); color: MW.faint }
                Label { text: "↓ " + root.rate(netDown); color: MW.dim }
                Label { text: "↑ " + root.rate(netUp); color: MW.dim }
                Item { Layout.fillWidth: true }
                Label {
                    visible: swapTotal.num > 0
                    text: MW.tr("SWAP ", "TAKAS ") + root.percent(swap.num)
                    color: root.tone(swap.num, 75, 90, MW.dim)
                }
            }
        }
    }
}
