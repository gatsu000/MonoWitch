// SPDX-FileCopyrightText: 2026 Mono Witch contributors
// SPDX-License-Identifier: GPL-3.0-or-later
import QtQuick
import QtQuick.Effects
import "mw.js" as MW

// Frosted glass card: the wallpaper behind the card, blurred, under a dark
// tint, rounded, with a thin light rim. The blur source is a still capture of
// the containment's wallpaper item: re-taken when the card moves and once a
// minute (slideshow changes), so a ticking card never re-runs the blur.
Item {
    id: card
    default property alias content: inner.data
    property int pad: 14
    property real radius: MW.radius
    readonly property int margin: 32       // blur reach outside the card
    property Item backdrop: null

    // Plasma adds this property to the containment at runtime.
    function wallpaperOf(item: var): var {
        return item.wallpaper;
    }

    function findBackdrop() {
        for (let a = card.parent; a; a = a.parent) {
            const wallpaper = wallpaperOf(a);
            if (wallpaper) {
                return wallpaper;
            }
        }
        return null;
    }

    function track() {
        if (!visible || !backdrop || width <= 0 || height <= 0) {
            return;
        }
        const p = card.mapToItem(backdrop, 0, 0);
        snap.sourceRect = Qt.rect(Math.round(p.x) - margin, Math.round(p.y) - margin,
                                  width + 2 * margin, height + 2 * margin);
        snap.scheduleUpdate();
    }

    Timer {
        interval: 60000
        running: card.visible && !!card.backdrop
        repeat: true
        onTriggered: snap.scheduleUpdate()
    }

    // Collapse ancestor moves and resize signals into one capture per frame.
    function queueCapture() {
        Qt.callLater(track);
    }
    onVisibleChanged: queueCapture()
    onWidthChanged: queueCapture()
    onHeightChanged: queueCapture()

    // A card added to a running desktop is created before it is placed on the
    // containment, so look again until the wallpaper is within reach.
    Timer {
        property int tries: 0
        interval: 250
        running: !card.backdrop && tries < 40
        repeat: true
        triggeredOnStart: true
        onTriggered: {
            tries++;
            card.connectBackdrop();
        }
    }

    function connectBackdrop() {
        const found = findBackdrop();
        if (!found) {
            return;
        }
        backdrop = found;
        // a widget move changes an ancestor's x/y, never the card's own
        for (let a = card.parent; a && a !== backdrop; a = a.parent) {
            a.xChanged.connect(queueCapture);
            a.yChanged.connect(queueCapture);
        }
        track();
    }

    ShaderEffectSource {
        id: snap
        x: -card.margin
        y: -card.margin
        width: card.width + 2 * card.margin
        height: card.height + 2 * card.margin
        textureSize: Qt.size(Math.max(1, Math.ceil(width / 2)), Math.max(1, Math.ceil(height / 2)))
        smooth: true
        sourceItem: card.backdrop
        live: false
        visible: false
    }

    Item {
        id: mask
        x: -card.margin
        y: -card.margin
        width: snap.width
        height: snap.height
        visible: false
        layer.enabled: true
        Rectangle {
            x: card.margin
            y: card.margin
            width: card.width
            height: card.height
            radius: card.radius
        }
    }

    MultiEffect {
        visible: !!card.backdrop
        x: -card.margin
        y: -card.margin
        width: snap.width
        height: snap.height
        source: snap
        autoPaddingEnabled: false
        blurEnabled: true
        blur: 1.0
        blurMax: 48
        saturation: 0.25
        maskEnabled: true
        maskSource: mask
        maskThresholdMin: 0.5
        maskSpreadAtMin: 1.0
    }

    Rectangle {
        anchors.fill: parent
        radius: card.radius
        color: card.backdrop ? MW.tint : MW.solid
        border.color: MW.rim
        border.width: 1

        Item {
            id: inner
            anchors.fill: parent
            anchors.margins: card.pad
        }
    }
}
