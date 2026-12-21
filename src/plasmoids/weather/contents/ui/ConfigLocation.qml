// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
pragma ComponentBehavior: Bound
import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Layouts
import org.kde.kcmutils as KCM
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5Support
import "mw.js" as MW

// Station search through the providers of the Plasma weather engine.
KCM.ScrollViewKCM {
    id: page
    property string cfg_provider
    property string cfg_placeInfo
    property string cfg_placeDisplayName
    property var providers: ({})   // ion id -> display name
    property int pending: 0
    property bool searched: false

    function search(): void {
        const text = field.text.trim();
        if (!text) return;
        results.clear();
        finder.connectedSources = [];
        const sources = Object.keys(providers).map(ion => ion + "|validate|" + text);
        pending = sources.length;
        searched = true;
        finder.connectedSources = sources;
    }

    // provider|valid|single or multiple|place|NAME|extra|ID|place|NAME|extra|ID…
    function addResults(answer: string): void {
        const part = answer.split("|");
        if (part[1] !== "valid") return;
        for (let i = 3; i < part.length; i += 2) {
            if (part[i] !== "place" || !part[i + 1]) continue;
            const extra = part[i + 2] === "extra" ? part[i + 3] : "";
            results.append({ provider: part[0], place: part[i + 1], info: part[i + 1] + (extra ? "|" + extra : "") });
        }
    }

    ListModel { id: results }

    P5Support.DataSource {
        engine: "weather"
        connectedSources: ["ions"]
        onNewData: (source, data) => {
            const found = {};
            for (const key in data) {
                const [name, ion] = String(data[key]).split("|");
                if (ion) found[ion] = name;
            }
            page.providers = found;
        }
    }

    P5Support.DataSource {
        id: finder
        engine: "weather"
        onNewData: (source, data) => {
            if (!data["validate"]) return;
            page.addResults(data["validate"]);
            page.pending = Math.max(0, page.pending - 1);
            disconnectSource(source);
        }
    }

    // a provider that never answers must not keep the search busy
    Timer {
        running: page.pending > 0
        interval: 15000
        onTriggered: page.pending = 0
    }

    header: ColumnLayout {
        spacing: Kirigami.Units.smallSpacing
        RowLayout {
            Layout.fillWidth: true
            Controls.TextField {
                id: field
                Layout.fillWidth: true
                focus: true
                placeholderText: MW.tr("City", "Şehir")
                onAccepted: page.search()
            }
            Controls.Button {
                text: MW.tr("Search", "Ara")
                icon.name: "search"
                enabled: field.text.trim().length > 0 && page.pending === 0
                onClicked: page.search()
            }
        }
        Controls.Label {
            Layout.fillWidth: true
            elide: Text.ElideRight
            textFormat: Text.PlainText
            text: page.cfg_placeInfo ? MW.tr("Selected: ", "Seçili: ") + (page.cfg_placeDisplayName || page.cfg_placeInfo)
                                     : MW.tr("No location selected", "Konum seçilmedi")
        }
    }

    view: ListView {
        model: results
        clip: true
        delegate: Controls.ItemDelegate {
            id: row
            required property string provider
            required property string place
            required property string info
            width: ListView.view.width
            text: place + " · " + (page.providers[provider] || provider)
            highlighted: page.cfg_provider === provider && page.cfg_placeInfo === info
            onClicked: {
                page.cfg_provider = provider;
                page.cfg_placeInfo = info;
                page.cfg_placeDisplayName = place;
            }
        }
        Kirigami.PlaceholderMessage {
            anchors.centerIn: parent
            visible: results.count === 0
            text: page.pending > 0 ? MW.tr("Searching…", "Aranıyor…")
                : page.searched ? MW.tr("No match", "Sonuç yok") : MW.tr("Search for a city", "Bir şehir arayın")
        }
    }
}
