pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Layouts
import org.kde.plasma.workspace.calendar as PlasmaCalendar
import "mw.js" as MW

// Calendar card: agenda (this week / upcoming) on the left, month grid on the
// right. Events come from the Plasma calendar plugins (moon phases, holidays).
Item {
    id: root

    property date now: new Date()
    readonly property date today: new Date(now.getFullYear(), now.getMonth(), now.getDate())
    property var thisWeek: []
    property var upcoming: []
    property var eventDays: ({})

    function dayKey(d) {
        return d.getFullYear() + "-" + d.getMonth() + "-" + d.getDate();
    }

    function addDays(d, n) {
        return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
    }

    // first cell of the 6x7 grid: the week start on or before the 1st
    readonly property date gridStart: {
        const first = new Date(today.getFullYear(), today.getMonth(), 1);
        const fdw = Qt.locale().firstDayOfWeek % 7;   // Qt: 1 = Monday … 7 = Sunday
        return addDays(first, -((first.getDay() - fdw + 7) % 7));
    }

    function refresh() {
        const week = [], later = [], days = {};
        const weekEnd = addDays(today, 7);
        for (let i = 0; i < 42; i++) {
            const d = addDays(gridStart, i);
            // noon: a JS midnight can turn into the previous QDate across time zones
            const noon = new Date(d.getFullYear(), d.getMonth(), d.getDate(), 12);
            const evs = calendar.daysModel.eventsForDate(noon) || [];
            if (evs.length > 0) {
                days[dayKey(d)] = true;
            }
            if (d < today) {
                continue;
            }
            for (let e of evs) {
                const item = { title: e.title, date: d };
                (d < weekEnd ? week : later).push(item);
            }
        }
        thisWeek = week.slice(0, 2);
        upcoming = later.slice(0, 2);
        eventDays = days;
    }

    Timer {
        interval: 60000
        running: root.visible
        triggeredOnStart: true
        repeat: true
        onTriggered: {
            const n = new Date();
            if (root.dayKey(n) !== root.dayKey(root.now)) {
                root.now = n;
                calendar.resetToToday();
                refreshLater.restart();
            }
        }
    }

    PlasmaCalendar.EventPluginsManager {
        id: plugins
        enabledPlugins: ["astronomicalevents", "holidaysevents"]
    }

    PlasmaCalendar.Calendar {
        id: calendar
        days: 7
        weeks: 6
        firstDayOfWeek: Qt.locale().firstDayOfWeek
        today: root.today
        Component.onCompleted: daysModel.setPluginsManager(plugins)
    }

    Connections {
        target: calendar.daysModel
        function onAgendaUpdated() { refreshLater.restart(); }
        function onModelReset() { refreshLater.restart(); }
    }

    Timer {
        id: refreshLater
        interval: 300
        running: true
        onTriggered: root.refresh()
    }

    Card {
        anchors.fill: parent

        RowLayout {
            anchors.fill: parent
            spacing: 14

            // ---- agenda
            ColumnLayout {
                Layout.fillHeight: true
                Layout.preferredWidth: 170
                Layout.maximumWidth: 170
                spacing: 6

                component Heading: Text {
                    color: MW.dim
                    font.family: MW.font
                    font.pixelSize: MW.small
                    font.capitalization: Font.AllUppercase
                }

                component EventRow: Rectangle {
                    id: eventRow
                    required property var modelData
                    Layout.fillWidth: true
                    implicitHeight: 26
                    radius: 8
                    color: MW.pill
                    Rectangle {
                        x: 6
                        width: 3
                        radius: 1.5
                        anchors.verticalCenter: parent.verticalCenter
                        height: parent.height - 10
                        color: MW.ink
                    }
                    Text {
                        anchors.left: parent.left
                        anchors.leftMargin: 16
                        anchors.right: when.left
                        anchors.rightMargin: 6
                        anchors.verticalCenter: parent.verticalCenter
                        text: eventRow.modelData.title
                        elide: Text.ElideRight
                        color: MW.ink
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                    Text {
                        id: when
                        anchors.right: parent.right
                        anchors.rightMargin: 8
                        anchors.verticalCenter: parent.verticalCenter
                        text: Qt.locale().toString(eventRow.modelData.date, "ddd d")
                        color: MW.dim
                        font.family: MW.font
                        font.pixelSize: MW.small
                    }
                }

                Heading { text: MW.tr() ? "Bu hafta" : "This week" }
                Repeater { model: root.thisWeek; delegate: EventRow {} }
                Text {
                    visible: root.thisWeek.length === 0
                    text: MW.tr() ? "etkinlik yok" : "nothing"
                    color: MW.faint
                    font.family: MW.font
                    font.pixelSize: MW.small
                }
                Item { implicitHeight: 4 }
                Heading { text: MW.tr() ? "Yaklaşan" : "Upcoming" }
                Repeater { model: root.upcoming; delegate: EventRow {} }
                Text {
                    visible: root.upcoming.length === 0
                    text: MW.tr() ? "etkinlik yok" : "nothing"
                    color: MW.faint
                    font.family: MW.font
                    font.pixelSize: MW.small
                }
                Item { Layout.fillHeight: true }
            }

            // ---- month grid
            ColumnLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 2

                Text {
                    text: Qt.locale().toString(root.today, "MMMM").toUpperCase()
                    color: MW.ink
                    font.family: MW.font
                    font.pixelSize: MW.small
                    Layout.bottomMargin: 4
                }

                GridLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    columns: 7
                    rowSpacing: 0
                    columnSpacing: 0

                    Repeater {
                        model: 7
                        Text {
                            required property int index
                            Layout.fillWidth: true
                            horizontalAlignment: Text.AlignHCenter
                            text: Qt.locale().dayName((Qt.locale().firstDayOfWeek + index) % 7, Locale.NarrowFormat)
                            color: MW.dim
                            font.family: MW.font
                            font.pixelSize: MW.small
                        }
                    }

                    Repeater {
                        model: 42
                        Item {
                            required property int index
                            readonly property date day: root.addDays(root.gridStart, index)
                            readonly property bool isToday: root.dayKey(day) === root.dayKey(root.today)
                            readonly property bool inMonth: day.getMonth() === root.today.getMonth()
                            readonly property bool hasEvent: root.eventDays[root.dayKey(day)] === true
                            Layout.fillWidth: true
                            Layout.fillHeight: true

                            Rectangle {
                                anchors.centerIn: parent
                                width: 22
                                height: 22
                                radius: 11
                                color: parent.isToday ? MW.ink : "transparent"
                            }
                            Text {
                                anchors.centerIn: parent
                                text: parent.day.getDate()
                                color: parent.isToday ? "#000000" : parent.inMonth ? MW.ink : MW.faint
                                font.family: MW.font
                                font.pixelSize: MW.small
                            }
                            Rectangle {
                                visible: parent.hasEvent && !parent.isToday
                                anchors.horizontalCenter: parent.horizontalCenter
                                anchors.bottom: parent.bottom
                                anchors.bottomMargin: 1
                                width: 4
                                height: 4
                                radius: 2
                                color: MW.dim
                            }
                        }
                    }
                }
            }
        }
    }
}
