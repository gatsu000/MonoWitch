import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: CalendarView {
        Layout.minimumWidth: 380
        Layout.minimumHeight: 190
        Layout.preferredWidth: 448
        Layout.preferredHeight: 224
    }
}
