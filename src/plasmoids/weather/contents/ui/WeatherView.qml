// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import "mw.js" as MW

// Weather card: place, big temperature, condition icon, high/low, conditions
// and wind. Data comes from the Plasma weather engine, in the units of the
// desktop region. The keys match the stock weather widget.
Item {
    id: root

    property string provider
    property string placeInfo
    property string placeDisplayName
    readonly property string source: provider && placeInfo ? provider + "|weather|" + placeInfo : ""
    readonly property var d: source && engine.data[source] ? engine.data[source] : ({})
    // "Short Forecast Day 0" = day|icon|summary|high|low|precipitation
    readonly property var today: (d["Short Forecast Day 0"] || "").split("|")
    readonly property int system: Qt.locale().measurementSystem

    // KUnitConversion ids: 6000 K, 6001 °C, 6002 °F
    function temperature(v) {
        const n = parseFloat(v);
        if (isNaN(n)) {
            return "–";
        }
        const u = Number(d["Temperature Unit"]);
        const c = u === 6002 ? (n - 32) * 5 / 9 : u === 6000 ? n - 273.15 : n;
        return Math.round(system === Locale.ImperialUSSystem ? c * 9 / 5 + 32 : c) + "°";
    }

    // 9000 m/s, 9001 km/h, 9002 mph, 9005 kn, 9008 Beaufort
    function wind() {
        const n = parseFloat(d["Wind Speed"]);
        if (isNaN(n)) {
            return "–";
        }
        const u = Number(d["Wind Speed Unit"]);
        const kmh = u === 9000 ? n * 3.6 : u === 9002 ? n * 1.609344 : u === 9005 ? n * 1.852 : n;
        const speed = u === 9008 ? n + " bft"
            : system === Locale.MetricSystem ? Math.round(kmh) + " km/h" : Math.round(kmh / 1.609344) + " mph";
        return speed + " " + (d["Wind Direction"] || "");
    }

    function conditions() {
        const rain = parseInt(today[5]);
        return (d["Current Conditions"] || today[2] || "–") + (isNaN(rain) ? "" : " · " + rain + "%");
    }

    P5Support.DataSource {
        id: engine
        engine: "weather"
        connectedSources: root.source ? [root.source] : []
        interval: 30 * 60 * 1000
    }

    Card {
        anchors.fill: parent

        Label {
            visible: !root.source
            anchors.centerIn: parent
            width: parent.width
            wrapMode: Text.Wrap
            horizontalAlignment: Text.AlignHCenter
            text: MW.tr("Right-click and open the settings to choose a location.",
                        "Konum seçmek için sağ tıklayıp ayarları açın.")
            color: MW.dim
        }

        ColumnLayout {
            visible: !!root.source
            anchors.fill: parent
            spacing: 2

            Label {
                Layout.fillWidth: true
                text: (root.d["Place"] || root.placeDisplayName || "").split(",")[0] + " ➤"
            }

            RowLayout {
                Layout.fillWidth: true
                Label {
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    Layout.alignment: Qt.AlignTop
                    elide: Text.ElideNone
                    fontSizeMode: Text.Fit
                    minimumPixelSize: MW.mid
                    font.pixelSize: MW.huge
                    text: root.temperature(root.d["Temperature"])
                }
                ColumnLayout {
                    spacing: 2
                    Layout.alignment: Qt.AlignTop
                    Kirigami.Icon {
                        Layout.alignment: Qt.AlignRight
                        implicitWidth: 44
                        implicitHeight: 44
                        source: root.d["Condition Icon"] || root.today[1] || "weather-none-available"
                    }
                    Label {
                        Layout.alignment: Qt.AlignRight
                        text: "↑ " + root.temperature(root.today[3])
                    }
                    Label {
                        Layout.alignment: Qt.AlignRight
                        text: "↓ " + root.temperature(root.today[4])
                        color: MW.dim
                    }
                }
            }

            Item { Layout.fillHeight: true }

            Label { text: MW.tr("Conditions", "Durum") }
            Label { Layout.fillWidth: true; color: MW.dim; text: root.conditions() }
            Label { text: MW.tr("Wind", "Rüzgar"); Layout.topMargin: 4 }
            Label { Layout.fillWidth: true; color: MW.dim; text: root.wind() }
        }
    }
}
