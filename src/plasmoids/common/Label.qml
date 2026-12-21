// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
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
