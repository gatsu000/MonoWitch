// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import "../plasmoids/org.monowitch.desktop.weather/contents/ui"
import QtTest
TestCase {
    name: "ConfigLocation"
    ConfigLocation { id: page }
    function test_results() {
        page.addResults("bbc|valid|multiple|place|London, GB|extra|2643743|place|Leeds|extra|")
        compare(page.view.count, 2)
        compare(page.view.model.get(0).info, "London, GB|2643743")
        compare(page.view.model.get(1).info, "Leeds")
        page.addResults("bbc|invalid|multiple|Nowhere")
        compare(page.view.count, 2)
    }
}
