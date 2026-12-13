import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: ClockView {
        Layout.minimumWidth: 160
        Layout.minimumHeight: 160
        Layout.preferredWidth: 224
        Layout.preferredHeight: 224
    }
}
