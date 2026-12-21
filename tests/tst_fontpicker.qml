// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import "../plasmoids/org.monowitch.desktop.fonts/contents/ui"
import QtQuick
import QtTest
import QtQuick.Controls as Controls
TestCase {
    name: "FontPicker"
    when: windowShown
    width: 420; height: 310; visible: true
    FontPicker {
        id: picker
        currentFont: Qt.font({family: "Noto Sans", pointSize: 10})
        busy: false
        failed: false
    }
    FontMetrics { id: pixel; font.family: "DepartureMono Nerd Font"; font.pointSize: 8.25 }
    SignalSpy { id: spy; target: picker; signalName: "chosen" }
    function test_choices() {
        if (!Qt.fontFamilies().includes("DepartureMono Nerd Font") || !Qt.fontFamilies().includes("Noto Sans"))
            skip("Both preview fonts are needed for the selection test")
        const rows = picker.children.filter(c => c instanceof Controls.ItemDelegate)
        compare(rows.length, 2)
        verify(rows[1].current && !rows[0].current)
        mouseClick(rows[1])
        compare(spy.count, 0)
        mouseClick(rows[0])
        compare(spy.signalArguments[0][0], "pixel")
        picker.currentFont = pixel.font
        verify(rows[0].current && !rows[1].current)
        picker.busy = true
        mouseClick(rows[1])
        compare(spy.count,1)
        picker.busy = false
        mouseClick(rows[1])
        compare(spy.signalArguments[1][0], "readable")
    }
}
