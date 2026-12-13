import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore

PlasmoidItem {
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    preferredRepresentation: fullRepresentation
    fullRepresentation: CoverView {
        Layout.minimumWidth: 160
        Layout.minimumHeight: 160
        Layout.preferredWidth: 288
        Layout.preferredHeight: 384
    }
}
