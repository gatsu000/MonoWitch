import QtQuick
import org.kde.kirigami as Kirigami
import "mw.js" as MW

// Card text in the desktop font.
Text {
    color: MW.ink
    textFormat: Text.PlainText
    elide: Text.ElideRight
    font.family: Kirigami.Theme.defaultFont.family
    font.pixelSize: MW.small
}
