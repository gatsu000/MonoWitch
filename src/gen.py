#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build Mono Witch and install it for the current user.

Without arguments every step runs. Zed, btop, T3 Code, Vesktop and Spotify themes are skipped
when the app has no configuration directory; name the step to write one anyway.
"""
import argparse
import gzip
import json
import os
import platform
import re
import shutil
import subprocess
from functools import partial
from pathlib import Path

import installer

HERE = Path(__file__).resolve().parent
HOME = Path.home()
SHARE = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
STATE = Path(os.environ.get("XDG_STATE_HOME") or HOME / ".local/state")
RECEIPT = STATE / "monowitch/install.json"
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
DATA_DIRS = [SHARE, *map(Path, (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"))]
SRC = HERE.parent / "sources"            # optional artwork: pixora, wall.png, live-wallpapers
THEME = "org.monowitch.desktop"
WALL = SHARE / "wallpapers/MonoWitch"
LIVE = SHARE / "wallpapers/MonoWitch-Live"
LAF = SHARE / "plasma/look-and-feel" / THEME
VERSION = "1.1"  # Plasma refreshes its SVG cache when the style version changes
WEBSITE = "https://github.com/gatsu000/MonoWitch"
ZED = CONFIG / "zed/themes/MonoWitch.json"
BTOP = CONFIG / "btop/themes/monowitch.theme"
T3CODE = HOME / ".t3/userdata/themes/mono-witch.json"
VESKTOP = CONFIG / "vesktop/themes/MonoWitch.theme.css"
SPOTIFY = CONFIG / "spicetify/Themes/MonoWitch"

BG = "#000000"
FG = "#e8e8e8"
LINE = "#8c8c8c"      # panel / widget border
LINE_HI = "#cfcfcf"   # dialogs / active window border
LINE_LO = "#3a3a3a"   # inactive window border


# ---------------------------------------------------------------- helpers
def installed(path: str) -> bool:
    return any((d / path).is_dir() for d in DATA_DIRS)


def distribution() -> str:
    try:
        return platform.freedesktop_os_release().get("ID", "")
    except OSError:
        return ""


def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def write_metadata(root: Path, structure: str, plugin_id: str, description="", **extra):
    """KPackage metadata. Extra keys land next to KPlugin, as Plasma expects."""
    plugin = {"Authors": [{"Name": "Mono Witch contributors"}], "Id": plugin_id,
              "License": "GPL-3.0-or-later", "Name": "Mono Witch", "Version": VERSION,
              "Website": WEBSITE, "BugReportUrl": WEBSITE + "/issues"}
    if description:
        plugin["Description"] = description
    data = {"KPackageStructure": structure, "KPlugin": plugin, **extra}
    write(root / "metadata.json", json.dumps(data, indent=2) + "\n")


def write_svgz(p: Path, svg: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    # mtime=0: same input gives byte-identical output, so installed/ diffs stay clean
    p.write_bytes(gzip.compress(svg.encode(), mtime=0))


def svg_doc(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}">\n{body}\n</svg>\n')


def rect(id_, x, y, w, h, fill, op=1.0):
    if fill is None:
        fill, op = "#000000", 0.0
    return (f'<rect id="{id_}" x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{fill}" fill-opacity="{op}"/>')


class Sheet:
    """Lays out 9-slice frames for Plasma / Aurorae SVGs."""

    def __init__(self):
        self.parts, self.y = [], 0

    def frame(self, prefix, border=(1, 1, 1, 1), edge=LINE, center=BG,
              center_op=1.0, edge_op=1.0, edges=None, inner=8, margins=None,
              hint_prefix=None):
        t, r, b, l = border
        edges = edges or {}
        col = {k: edges.get(k, (edge, edge_op)) for k in ("top", "right", "bottom", "left")}
        x0, y0 = 0, self.y
        p = prefix
        def add(name, x, y, w, h, c):
            if w > 0 and h > 0:
                self.parts.append(rect(p + name, x, y, w, h, c[0], c[1]))
        cen = (center, center_op)
        add("topleft", x0, y0, l, t, col["top"])
        add("top", x0 + l, y0, inner, t, col["top"])
        add("topright", x0 + l + inner, y0, r, t, col["top"])
        add("left", x0, y0 + t, l, inner, col["left"])
        add("center", x0 + l, y0 + t, inner, inner, cen)
        add("right", x0 + l + inner, y0 + t, r, inner, col["right"])
        add("bottomleft", x0, y0 + t + inner, l, b, col["bottom"])
        add("bottom", x0 + l, y0 + t + inner, inner, b, col["bottom"])
        add("bottomright", x0 + l + inner, y0 + t + inner, r, b, col["bottom"])
        self.y += t + inner + b + 4
        if margins is not None:
            hp = p if hint_prefix is None else hint_prefix
            mt, mr, mb, ml = margins
            xx = 40
            for name, w, h in (("top", 1, mt), ("right", mr, 1), ("bottom", 1, mb), ("left", ml, 1)):
                self.parts.append(rect(f"{hp}hint-{name}-margin", xx, y0, w, h, None))
                xx += 20

    def svg(self):
        return svg_doc(120, max(self.y, 20), "\n".join(self.parts))


def solid_frame(path, edge, margins, center=BG, center_op=1.0, mask=True):
    s = Sheet()
    s.frame("", edge=edge, center=center, center_op=center_op, margins=margins)
    if mask:
        s.frame("mask-", edge="#000000", center="#000000")
    write_svgz(path, s.svg())


# ---------------------------------------------------------------- plasma style
def build_desktoptheme(root):
    write_metadata(root, "Plasma/Theme", "MonoWitch", "Monochrome, square, 1px-bordered Plasma style",
                   **{"X-Plasma-API": "5.0"})
    write(root / "plasmarc", "[ContrastEffect]\nenabled=false\n[BlurBehindEffect]\nenabled=false\n"
          "[AdaptiveTransparency]\nenabled=false\n")
    shutil.copy(HERE / "MonoWitch.colors", root / "colors")
    w = root / "widgets"
    d = root / "dialogs"
    # panels: black with 1px gray line; edges touching the screen are hidden by Plasma
    solid_frame(w / "panel-background.svgz", LINE, (3, 6, 3, 6))
    solid_frame(d / "background.svgz", LINE_HI, (10, 10, 10, 10))
    solid_frame(w / "tooltip.svgz", LINE_HI, (8, 10, 8, 10))
    solid_frame(w / "background.svgz", LINE, (12, 12, 12, 12), center_op=0.88, mask=False)
    solid_frame(w / "translucentbackground.svgz", LINE, (12, 12, 12, 12), center_op=0.80, mask=False)

    # task manager states: square cells with an underline indicator
    s = Sheet()
    m = (3, 3, 3, 3)
    def st(name, center, cop, under, uop, b=2):
        s.frame(name + "-", border=(1, 1, b, 1), center=center, center_op=cop,
                edges={"top": (None, 0), "left": (None, 0), "right": (None, 0),
                       "bottom": (under, uop)}, margins=m)
    st("normal", None, 0, "#6a6a6a", 1)
    st("focus", "#ffffff", 0.10, FG, 1)
    st("hover", "#ffffff", 0.16, "#b0b0b0", 1)
    st("attention", "#ffffff", 0.28, "#ffffff", 1, b=3)
    st("minimized", None, 0, "#3a3a3a", 1)
    st("progress", "#ffffff", 0.22, "#ffffff", 0)
    write_svgz(w / "tasks.svgz", s.svg())

    # generic hover / selection highlight (viewitem) — inverted, square
    s = Sheet()
    for name, op in (("normal", 0), ("hover", 0.14), ("selected", 0.24),
                     ("selected+hover", 0.32)):
        s.frame(name + "-", center="#ffffff", center_op=op, edge="#ffffff",
                edge_op=min(1, op * 2.5), margins=(4, 6, 4, 6))
    write_svgz(w / "viewitem.svgz", s.svg())

    # buttons and text fields: square like everything else. Plasma draws focus and
    # hover frames outside the control by their margins, so those have none.
    s = Sheet()
    m = (5, 7, 5, 7)
    s.frame("normal-", center="#0a0a0a", edge=LINE_LO, margins=m)
    s.frame("hover-", center="#ffffff", center_op=0.08, edge=LINE_HI)
    s.frame("pressed-", center="#3a3a3a", edge=FG, margins=m)
    s.frame("focus-", center=None, edge=FG)
    s.frame("toolbutton-hover-", center="#ffffff", center_op=0.12, edge=LINE, margins=m)
    s.frame("toolbutton-pressed-", center="#ffffff", center_op=0.24, edge=FG, margins=m)
    s.frame("toolbutton-focus-", center=None, edge=FG)
    write_svgz(w / "button.svgz", s.svg())

    s = Sheet()
    s.frame("base-", center="#0a0a0a", edge=LINE_LO, margins=m)
    s.frame("hover-", center=None, edge=LINE)
    s.frame("focus-", center=None, edge=FG)
    s.frame("focusframe-", center=None, edge=FG)
    write_svgz(w / "lineedit.svgz", s.svg())


# ---------------------------------------------------------------- aurorae
GLYPH = {
    "close": '<path d="M5 5 L11 11 M11 5 L5 11" stroke="{c}" stroke-width="1.6" fill="none" stroke-linecap="square"/>',
    "maximize": '<rect x="4.5" y="4.5" width="7" height="7" stroke="{c}" stroke-width="1.2" fill="none"/>',
    "restore": '<rect x="4.5" y="6.5" width="5" height="5" stroke="{c}" stroke-width="1.2" fill="none"/>'
               '<path d="M6.5 4.5 H11.5 V9.5" stroke="{c}" stroke-width="1.2" fill="none"/>',
    "minimize": '<rect x="4" y="10" width="8" height="1.6" fill="{c}"/>',
    "alldesktops": '<rect x="6.5" y="6.5" width="3" height="3" fill="{c}"/>',
    "keepabove": '<path d="M4.5 10 L8 6.5 L11.5 10" stroke="{c}" stroke-width="1.4" fill="none"/>',
    "keepbelow": '<path d="M4.5 6.5 L8 10 L11.5 6.5" stroke="{c}" stroke-width="1.4" fill="none"/>',
    "shade": '<rect x="4" y="5" width="8" height="1.6" fill="{c}"/>',
    "help": '<text x="8" y="12" font-family="monospace" font-size="10" text-anchor="middle" fill="{c}">?</text>',
}


def build_aurorae(root):
    s = Sheet()
    s.frame("decoration-", edge=LINE_HI, inner=12)
    s.frame("decoration-inactive-", edge=LINE_LO, inner=12)
    s.frame("decoration-maximized-", border=(0, 0, 0, 0), inner=12)
    s.frame("decoration-maximized-inactive-", border=(0, 0, 0, 0), inner=12)
    s.frame("mask-", edge="#000", center="#000", inner=12)
    write(root / "decoration.svg", s.svg())

    states = {  # state: (bg, bg_opacity, glyph color)
        "active": (BG, 0, FG),
        "hover": (FG, 1, BG),
        "pressed": ("#8c8c8c", 1, BG),
        "inactive": (BG, 0, "#6e6e6e"),
        "deactivated": (BG, 0, "#3a3a3a"),
    }
    for name, g in GLYPH.items():
        body = []
        for i, (state, (bg, op, c)) in enumerate(states.items()):
            x = i * 20
            body.append(f'<g id="{state}-center" transform="translate({x},0)">'
                        f'<rect width="16" height="16" fill="{bg}" fill-opacity="{op}"/>'
                        f'{g.format(c=c)}</g>')
        write(root / f"{name}.svg", svg_doc(100, 16, "\n".join(body)))

    for src in (HERE / "aurorae").iterdir():
        install(src, root / src.name)


# ---------------------------------------------------------------- icons
# File manager harmony: Places and Devices use the beige Pixora folder family
# (body E3C896, shade AB947A, glyph 966C6C, outline 3E3546). Off-family accents
# (teal trash, blue USB stick, multicolor desktop screen) are remapped to it.
FOLDER_FAMILY = {
    "places/user-trash.svg": {"#625565": "#AB947A", "#0B5E65": "#E3C896"},
    "places/user-trash-full.svg": {"#625565": "#AB947A", "#0B8A8F": "#AB947A",
                                   "#91DB69": "#E3C896"},
    "devices/drive-removable-media.svg": {"#484a77": "#966C6C", "#4d65b4": "#AB947A",
                                          "#4d9be6": "#E3C896", "#8fd3ff": "#fff"},
    "devices/drive-partition.svg": {"#4d9be6": "#AB947A", "#8fd3ff": "#E3C896"},
}

# Desktop: the plain Pixora folder with a monitor glyph, like the other XDG folders.
DESKTOP_GLYPH = """
<path transform="translate(160,224)" d="m0 0h192v128h-192zm32 32v64h128v-64z" fill="#3E3546"/>
<path transform="translate(192,256)" d="m0 0h128v64h-128z" fill="#AB947A"/>
<path transform="translate(192,256)" d="m0 0h32v32h-32z" fill="#966C6C"/>
<path transform="translate(240,352)" d="m0 0h32v32h-32z" fill="#3E3546"/>
<path transform="translate(192,384)" d="m0 0h128v32h-128z" fill="#3E3546"/>
"""


def recolor(t: str, mapping: dict) -> str:
    for a, b in mapping.items():
        t = re.sub(f'fill="{re.escape(a)}"', f'fill="{b}"', t, flags=re.IGNORECASE)
    return t


def mono_action(t: str) -> str:
    """Action icons sit next to monochrome Tela/Breeze toolbar glyphs: map every
    color to a light gray by luminance, dark outlines become mid gray so they
    stay visible on black."""
    def lum(r, gg, b):
        y = 0.299 * r + 0.587 * gg + 0.114 * b
        return round(110 + y / 255 * 135)      # 110 … 245

    def g(m):
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        v = lum(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))
        return "#" + f"{v:02x}" * 3

    def png(m):  # some Pixora art is an embedded 16px PNG
        import base64
        import io

        from PIL import Image
        raw = re.sub(r"\s|&#1[03];", "", m.group(1))
        try:
            im = Image.open(io.BytesIO(base64.b64decode(raw))).convert("RGBA")
        except (ValueError, OSError):
            return m.group(0)
        px = im.load()
        for yy in range(im.height):
            for xx in range(im.width):
                r, gg, b, a = px[xx, yy]
                v = lum(r, gg, b)
                px[xx, yy] = (v, v, v, a)
        buf = io.BytesIO()
        im.save(buf, "PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

    t = re.sub(r"data:image/png;base64,((?:[A-Za-z0-9+/=\s]|&#1[03];)+)", png, t)
    # only recolor paint, never ids or sodipodi metadata
    return re.sub(r'((?:fill|stroke|stop-color|color)\s*[:=]\s*"?)#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b',
                  lambda m: m.group(1) + g(re.match(r"#(\w+)", "#" + m.group(2))), t)


def harmonize_icons(main: Path):
    sc = main / "scalable"
    for rel, mapping in FOLDER_FAMILY.items():
        p = sc / rel
        if p.is_file() and not p.is_symlink():
            p.write_text(recolor(p.read_text(), mapping))
    folder = (sc / "places/folder.svg").read_text()
    desk = sc / "places/folder-desktop.svg"
    desk.unlink()
    desk.write_text(folder.replace("</svg>", DESKTOP_GLYPH.strip() + "\n</svg>"))
    # Pixora actions are aliases of colored app/status art; folder aliases
    # (document-open-recent, bookmarks…) stay, the rest become gray copies.
    for p in sorted((sc / "actions").glob("*.svg")):
        target = p.resolve()
        if target.parent.name == "places" or not target.is_file():
            continue
        text = target.read_text()
        p.unlink()
        p.write_text(mono_action(text))


def build_icons(main):
    top = SRC / "pixora/pixora"
    if top.is_dir():
        idx = (SRC / "pixora/pixora-dark/index.theme").read_text()
        # 16/ (PNG) is not in index.theme Directories, so icon lookup never reaches
        # it: skip the dead weight. scalable/distributor-logo is not listed either,
        # but apps/cachy-hello.svg links into it, so it stays.
        shutil.copytree(top, main, symlinks=True,
                        ignore=lambda d, names: {"16"} if Path(d) == top else set())
        harmonize_icons(main)
    else:
        idx = """[Icon Theme]
Name=Mono Witch
Comment=Witch hat and Breeze icons
Inherits=breeze-dark,hicolor
Directories=scalable/apps

[scalable/apps]
Size=16
Type=Scalable
Context=Applications
MinSize=8
MaxSize=512
"""
        (main / "scalable/apps").mkdir(parents=True)
    idx = re.sub(r"^Name=.*$", "Name=Mono Witch", idx, count=1, flags=re.MULTILINE)
    idx = re.sub(r"^Inherits=.*$", "Inherits=Tela-circle-dark,breeze-dark,hicolor", idx, count=1, flags=re.MULTILINE)
    (main / "index.theme").write_text(idx)
    # launcher icon: pixel witch hat
    hat = (HERE / "hat.svg").read_text()
    (main / "scalable/apps/monowitch-hat.svg").write_text(hat)
    # start button: the hat, or Pixora's pixel logo on CachyOS. distributor-logo/ is
    # not in index.theme Directories, so it gets a name lookup can reach.
    logo = main / "scalable/distributor-logo/distributor-logo-cachy.svg"
    start = logo if logo.is_file() and distribution() == "cachyos" else HERE / "hat.svg"
    shutil.copy(start, main / "scalable/apps/monowitch-start.svg")
    if shutil.which("gtk-update-icon-cache"):
        subprocess.run(["gtk-update-icon-cache", "-f", "-q", "-t", str(main)], check=False)



# ---------------------------------------------------------------- wallpaper
def live_sources():
    if installed("plasma/wallpapers/luisbocanegra.smart.video.wallpaper.reborn"):
        return sorted((SRC / "live-wallpapers").glob("*.mp4"))
    return []


def video_urls():
    videos = []
    for src in live_sources():
        target = LIVE / src.name
        videos.append({"filename": target.as_uri(), "enabled": True,
                       "duration": 0, "customDuration": 0, "playbackRate": 0,
                       "alternativePlaybackRate": 0, "loop": False, "dayNightPhase": 0})
    return json.dumps(videos) if videos else ""


def build_wallpaper(root):
    from PIL import Image, ImageOps

    from night import landscape

    custom = SRC / "wall.png"
    if custom.is_file():
        with Image.open(custom) as image:
            im = ImageOps.autocontrast(image.convert("L"), cutoff=0.5)
        im = ImageOps.fit(im, (3840, 2160), method=Image.Resampling.LANCZOS)
    else:
        im = landscape()
    img_dir = root / "contents/images"
    img_dir.mkdir(parents=True)
    im.save(img_dir / "3840x2160.png")
    im.resize((1920, 1080), Image.Resampling.LANCZOS).save(img_dir / "1920x1080.png")
    im.resize((480, 270), Image.Resampling.LANCZOS).save(root / "contents/screenshot.png")
    write_metadata(root, "Wallpaper/Images", "MonoWitch")


# ---------------------------------------------------------------- static themes
def install(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def install_t3code(dst):
    # T3 Code reads one JSON file. The stylesheet stays separate here so it can be edited as CSS.
    theme = json.loads((HERE / "apps/t3code.json").read_text())
    theme["css"] = (HERE / "apps/t3code.css").read_text().rstrip("\n")
    write(dst, json.dumps(theme, indent=2) + "\n")


# ---------------------------------------------------------------- desktop cards
WIDGETS = ("calendar", "clock", "weather", "media", "cover", "resources", "workspaces", "fonts")


def build_widget(name, dst):
    src = HERE / "plasmoids"
    shutil.copytree(src / name, dst)
    if name in ("media", "cover"):
        shutil.copy(HERE / "hat.svg", dst / "contents/ui/hat.svg")
    for f in (src / "common").iterdir():
        shutil.copy(f, dst / "contents/ui" / f.name)


# ---------------------------------------------------------------- global theme
WEATHER_KEYS = ("provider", "placeInfo", "placeDisplayName")


def weather_station():
    """Carry the weather location over to a new layout: the panel widget's
    [WeatherStation] group first, then a Mono Witch card's [General] group."""
    rc = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"
    if not rc.is_file():
        return {}
    group, found = "", {}
    for line in rc.read_text(errors="ignore").splitlines():
        if line.startswith("["):
            group = line
            continue
        key, _, val = line.partition("=")
        if key in WEATHER_KEYS and val and group.endswith(("[WeatherStation]", "[General]")):
            found.setdefault(group, {})[key] = val
    for group in sorted(found, key=lambda g: not g.endswith("[WeatherStation]")):
        if found[group].get("provider") and found[group].get("placeInfo"):
            return found[group]
    return {}


def build_lookandfeel(root):
    c = root / "contents"
    write_metadata(root, "Plasma/LookAndFeel", THEME,
                   "Monochrome pixel desktop with a top bar, a floating dock and glass cards",
                   **{"X-Plasma-APIVersion": "2"})
    defaults = """[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme=MonoWitch

[kdeglobals][Icons]
Theme=MonoWitch

[plasmarc][Theme]
name=MonoWitch

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__MonoWitch

[ksplashrc][KSplash]
Theme=org.monowitch.desktop

[Wallpaper]
Image=MonoWitch
"""
    if installed("icons/capitaine-cursors-light"):
        defaults += "\n[kcminputrc][Mouse]\ncursorTheme=capitaine-cursors-light\n"
    write(c / "defaults", defaults)
    station = weather_station()
    layout = (HERE / "layout.js").read_text()
    slides = SHARE / "wallpapers/MonoWitch-Collection"
    options = {
        "wallpaper": (WALL / "contents/images/3840x2160.png").as_uri(),
        "slides": str(slides) + "/" if slides.is_dir() and any(slides.iterdir()) else "",
        "live": video_urls(),
        "weather": {k: station.get(k, "") for k in WEATHER_KEYS},
        "music": installed("plasma/plasmoids/plasmusic-toolbar"),
        "visualizer": bool(shutil.which("cava")) and installed("plasma/plasmoids/luisbocanegra.audio.visualizer"),
        "launchers": [*(f"applications:{desktop}.desktop" for command, desktop in
                        (("kitty", "kitty"), ("konsole", "org.kde.konsole")) if shutil.which(command))][:1]
        + ["preferred://filemanager", "preferred://browser", "applications:systemsettings.desktop"]
        + ["applications:t3code.desktop"] * bool(shutil.which("t3code")),
    }
    layout = layout.replace("/* OPTIONS */ {}", json.dumps(options))
    # Generated layouts may contain a weather station and absolute local paths.
    layout_path = c / "layouts/org.kde.plasma.desktop-layout.js"
    layout_path.parent.mkdir(parents=True, exist_ok=True)
    layout_path.touch(mode=0o600)
    layout_path.write_text(layout)
    (c / "splash/images").mkdir(parents=True)
    shutil.copy(HERE / "Splash.qml", c / "splash/Splash.qml")
    shutil.copy(HERE / "hat.svg", c / "splash/images/hat.svg")
    (c / "previews").mkdir(parents=True)
    from PIL import Image
    docs = HERE.parent / "docs"
    # Show the desktop, including its panels and decoration, in System Settings.
    with Image.open(docs / "desktop.png") as im:
        im.resize((640, 360), Image.Resampling.LANCZOS).save(c / "previews/preview.png")
        im.convert("RGB").save(c / "previews/fullscreenpreview.jpg", quality=92)
    install(docs / "splash.png", c / "previews/splash.png")


# ---------------------------------------------------------------- package inventory
APPS = {"zed": ZED.parents[1], "btop": BTOP.parents[1], "t3code": T3CODE.parents[1],
        "vesktop": VESKTOP.parents[1], "spotify": SPOTIFY.parents[1]}
STEPS = {
    "colors": {SHARE / "color-schemes/MonoWitch.colors": partial(install, HERE / "MonoWitch.colors")},
    "plasma": {SHARE / "plasma/desktoptheme/MonoWitch": build_desktoptheme},
    "aurorae": {SHARE / "aurorae/themes/MonoWitch": build_aurorae},
    "icons": {SHARE / "icons/MonoWitch": build_icons},
    "konsole": {SHARE / "konsole" / name: partial(install, HERE / "konsole" / name)
                for name in ("MonoWitch.colorscheme", "MonoWitch.profile")},
    "zed": {ZED: partial(install, HERE / "apps/zed.json")},
    "btop": {BTOP: partial(install, HERE / "apps/btop.theme")},
    "t3code": {T3CODE: install_t3code},
    "vesktop": {VESKTOP: partial(install, HERE / "apps/vesktop.css")},
    "spotify": {SPOTIFY / name: partial(install, HERE / "apps/spotify" / name)
                for name in ("color.ini", "user.css")},
    "widgets": {SHARE / f"plasma/plasmoids/{THEME}.{name}": partial(build_widget, name) for name in WIDGETS},
    "laf": {WALL: build_wallpaper, LAF: build_lookandfeel},
}

# Index by exact destination. App theme files can also live in a directory named themes.
PACKAGE_TYPES = {
    SHARE / "plasma/desktoptheme/MonoWitch": (
        "Plasma/Theme", ("plasmarc", "colors", "widgets/panel-background.svgz")),
    SHARE / "aurorae/themes/MonoWitch": ("KWin/Aurorae", ("MonoWitchrc", "decoration.svg")),
    WALL: ("Wallpaper/Images", ("contents/images/3840x2160.png", "contents/images/1920x1080.png")),
    LAF: ("Plasma/LookAndFeel", ("contents/defaults", "contents/splash/Splash.qml",
                                "contents/layouts/org.kde.plasma.desktop-layout.js",
                                "contents/previews/preview.png", "contents/previews/fullscreenpreview.jpg")),
    **{path: ("Plasma/Applet", ("contents/ui/main.qml",)) for path in STEPS["widgets"]},
}


def validate(target: Path, path: Path):
    if not path.exists():
        raise ValueError(f"Missing: {target}")
    if target in STEPS["icons"]:
        files = ("index.theme", "scalable/apps/monowitch-start.svg")
    elif target in PACKAGE_TYPES:
        structure, files = PACKAGE_TYPES[target]
        metadata = json.loads((path / "metadata.json").read_text())
        if (not isinstance(metadata, dict) or metadata.get("KPackageStructure") != structure
                or not isinstance(metadata.get("KPlugin"), dict) or metadata["KPlugin"].get("Id") != target.name
                or (structure == "Plasma/Applet" and metadata.get("X-Plasma-API-Minimum-Version") != "6.0")):
            raise ValueError(f"Invalid {structure} metadata: {target}")
        if any(p.is_symlink() for p in path.rglob("*")):
            raise ValueError(f"Symlink in KPackage: {target}")
    else:
        files = ("",)
    for name in files:
        if not (path / name).is_file() or not (path / name).stat().st_size:
            raise ValueError(f"Missing or empty: {target / name}")


def safe_target(path: Path):
    # Allow the XDG root itself to be relocated, but never follow links below it.
    root = next(base for base in (SHARE, CONFIG, STATE, HOME) if path.is_relative_to(base))
    for item in (path, *path.parents):
        if item == root:
            break
        if item.is_symlink():
            raise ValueError(f"Refusing symlink: {item}")


def active_theme():
    keys = {f"LookAndFeelPackage={THEME}", "ColorScheme=MonoWitch", "Theme=MonoWitch",
            "name=MonoWitch", f"Theme={THEME}", "theme=__aurorae__svg__MonoWitch",
            "DefaultProfile=MonoWitch.profile", THEME}
    for base in (CONFIG, CONFIG / "kdedefaults"):
        for name in ("kdeglobals", "plasmarc", "kwinrc", "ksplashrc", "konsolerc", "package",
                     "kscreenlockerrc", "plasma-org.kde.plasma.desktop-appletsrc"):
            path = base / name
            if path.is_file():
                for line in path.read_text(errors="replace").splitlines():
                    if (line in keys or line.startswith(f"plugin={THEME}.")
                            or line.startswith("Image=") and "/wallpapers/MonoWitch/" in line
                            or line.startswith("VideoUrls=") and "/wallpapers/MonoWitch-Live/" in line):
                        return path
    return None


def run(args):
    safe_target(RECEIPT)
    if args.uninstall:
        if path := active_theme():
            raise ValueError(f"Mono Witch is active in {path}. Restore your desktop before uninstalling.")
        known = {target for group in STEPS.values() for target in group}

        def allowed(path):
            if path not in known and not (path.parent == LIVE and path.suffix == ".mp4"):
                return False
            safe_target(path)
            return True

        return installer.uninstall(RECEIPT, allowed, args.dry_run)

    record = installer.load_receipt(RECEIPT)
    selected = args.steps
    if not selected:
        selected = [key for key in STEPS if key not in APPS]
        for key, directory in APPS.items():
            registered = any(path in record for path in STEPS[key])
            include = registered if args.check else directory.is_dir()
            if include:
                selected.append(key)
    builders = {path: build for key in selected for path, build in STEPS[key].items()}
    if "laf" in selected:
        if args.check:
            builders.update({p: None for p in record if p.parent == LIVE and p.suffix == ".mp4"})
        else:
            builders.update({LIVE / src.name: src for src in live_sources()})
    for path in builders:
        safe_target(path)
    if args.check:
        for target in builders:
            validate(target, target)
            if target in record and installer.fingerprint(target) != record[target]:
                raise ValueError(f"Modified since installation: {target}")
            print(f"ok: {target}")
        return
    installer.install(builders, RECEIPT, record, validate, dry_run=args.dry_run, replace=args.replace)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("steps", nargs="*", metavar="STEP", help=", ".join(STEPS))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--uninstall", action="store_true", help="remove only recorded, unmodified files")
    mode.add_argument("--check", action="store_true", help="verify installed components without writing")
    mode.add_argument("--replace", action="store_true", help="back up and replace conflicting local packages")
    parser.add_argument("--dry-run", action="store_true", help="show planned changes without installing or removing")
    args = parser.parse_args()
    for step in args.steps:
        if step not in STEPS:
            parser.error(f"unknown step: {step}")
    if args.uninstall and args.steps:
        parser.error("--uninstall takes no steps")
    if args.check and args.dry_run:
        parser.error("--check does not need --dry-run")
    if not all(p.is_absolute() and ".." not in p.parts for p in (HOME, SHARE, CONFIG, STATE)):
        parser.error("XDG paths must be absolute without .. components")
    try:
        with installer.exclusive(HOME):
            run(args)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(1, f"Mono Witch: {error}\n")


if __name__ == "__main__":
    main()
