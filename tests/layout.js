// Exercise the generated script with Plasma's layout calls replaced by recorders.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const script = fs.readFileSync(process.argv[2], "utf8");

for (const [width, height, expected] of [
    [1920, 1080, 5], [1366, 768, 5], [1280, 720, 5], [1024, 600, 4], [800, 600, 3],
]) {
    const panels = [];
    class Container {
        constructor(screen) {
            this.screen = screen;
            this.widgets = [];
            this.config = {};
        }
        writeConfig(k, v) { this.config[k] = v; }
        addWidget(name, x, y, w, h) {
            const item = Object.assign(new Container(this.screen), { name, x, y, w, h });
            this.widgets.push(item);
            return item;
        }
    }
    const desks = [new Container(0), new Container(1)];
    vm.runInNewContext(script, {
        screenCount: 2, screenGeometry: () => ({ width, height }),
        desktopsForActivity: () => desks, currentActivity: () => "test",
        Panel: class extends Container { constructor() { super(); panels.push(this); } },
    }, { timeout: 2000 });
    assert.deepEqual(panels.map(p => p.config.mwScreen), [0, 0, 1, 1]);
    assert.equal(desks[1].widgets.length, 0);
    assert.equal(desks[0].wallpaperPlugin, "org.kde.image");
    assert.equal(desks[0].widgets.length, expected);
    for (const card of desks[0].widgets) {
        assert(card.x + card.w <= width && card.y + card.h <= height - 64);
        for (const other of desks[0].widgets) {
            if (card === other) continue;
            assert(card.x + card.w <= other.x || other.x + other.w <= card.x ||
                   card.y + card.h <= other.y || other.y + other.h <= card.y);
        }
    }
}
