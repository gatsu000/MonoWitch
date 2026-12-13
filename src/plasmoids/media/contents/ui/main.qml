import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: MediaView {
        Layout.minimumWidth: 320
        Layout.minimumHeight: 150
        Layout.preferredWidth: 448
        Layout.preferredHeight: 224
    }
}
