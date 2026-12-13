import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasma5support as P5Support
import org.kde.kirigami as Kirigami
import "mw.js" as MW

// Weather card: place, big temperature, condition icon, high/low, conditions
// and wind. Data from the Plasma weather engine (same station config as the
// stock weather widget: provider + placeInfo).
Item {
    id: root

    property string provider
    property string placeInfo
    property string placeDisplayName
    readonly property string source: provider && placeInfo ? provider + "|weather|" + placeInfo : ""
    readonly property var d: source && engine.data[source] ? engine.data[source] : ({})
    // "Short Forecast Day 0" = day|icon|summary|high|low|precipitation
    readonly property var today: (d["Short Forecast Day 0"] || "").split("|")

    function num(v) {
        const n = parseFloat(v);
        return isNaN(n) ? "" : Math.round(n);
    }

    // KUnitConversion ids: 6000 K, 6001 °C, 6002 °F
    function celsius(v) {
        const n = parseFloat(v);
        if (isNaN(n)) {
            return "–";
        }
        const u = Number(d["Temperature Unit"]);
        return Math.round(u === 6002 ? (n - 32) * 5 / 9 : u === 6000 ? n - 273.15 : n) + "°";
    }

    // 9000 m/s, 9001 km/h, 9002 mph, 9005 kn, 9008 Beaufort
    function wind() {
        const n = parseFloat(d["Wind Speed"]);
        if (isNaN(n)) {
            return "–";
        }
        const u = Number(d["Wind Speed Unit"]);
        const kmh = u === 9000 ? n * 3.6 : u === 9002 ? n * 1.609344 : u === 9005 ? n * 1.852 : n;
        return (u === 9008 ? n + " bft" : Math.round(kmh) + " km/h") + " " + (d["Wind Direction"] || "");
    }

    P5Support.DataSource {
        id: engine
        engine: "weather"
        connectedSources: root.source ? [root.source] : []
        interval: 30 * 60 * 1000
    }

    Card {
        anchors.fill: parent

        Text {
            visible: !root.source
            anchors.centerIn: parent
            width: parent.width
            wrapMode: Text.Wrap
            horizontalAlignment: Text.AlignHCenter
            text: MW.tr() ? "Panelde konum seçin, ardından weather.py çalıştırın."
                          : "Set a station in the panel, then run weather.py."
            color: MW.faint
            font.family: MW.font
            font.pixelSize: MW.small
        }

        ColumnLayout {
            visible: !!root.source
            anchors.fill: parent
            spacing: 2

            Text {
                Layout.fillWidth: true
                text: ((root.d["Place"] || root.placeDisplayName || "").split(",")[0]) + " ➤"
                elide: Text.ElideRight
                color: MW.ink
                font.family: MW.font
                font.pixelSize: MW.small
            }

            RowLayout {
                Layout.fillWidth: true
                Text {
                    Layout.fillWidth: true
                    Layout.minimumWidth: 0
                    fontSizeMode: Text.Fit
                    minimumPixelSize: MW.mid
                    text: root.celsius(root.d["Temperature"])
                    color: MW.ink
                    font.family: MW.font
                    font.pixelSize: MW.huge
                    Layout.alignment: Qt.AlignTop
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
                    Text {
                        Layout.alignment: Qt.AlignRight
                        text: "↑ " + root.celsius(root.today[3])
                        color: MW.ink
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                    Text {
                        Layout.alignment: Qt.AlignRight
                        text: "↓ " + root.celsius(root.today[4])
                        color: MW.dim
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                }
            }

            Item { Layout.fillHeight: true }

            component Label: Text {
                Layout.fillWidth: true
                elide: Text.ElideRight
                font.family: MW.font
                font.pixelSize: MW.small
            }

            Label { text: MW.tr() ? "Durum" : "Conditions"; color: MW.ink }
            Label {
                color: MW.dim
                // precipitation chance is the last field of the day forecast
                text: (root.d["Current Conditions"] || root.today[2] || "–") + (root.num(root.today[5]) !== "" ? " · " + root.num(root.today[5]) + "%" : "")
            }
            Label { text: MW.tr() ? "Rüzgar" : "Wind"; color: MW.ink; Layout.topMargin: 4 }
            Label {
                color: MW.dim
                text: root.wind()
            }
        }
    }
}
