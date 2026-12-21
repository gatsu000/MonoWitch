import org.kde.plasma.configuration
import "../ui/mw.js" as MW

ConfigModel {
    ConfigCategory {
        name: MW.tr("Location", "Konum")
        icon: "mark-location"
        source: "ConfigLocation.qml"
    }
}
