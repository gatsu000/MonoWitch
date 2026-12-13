#!/usr/bin/env python3
"""Mono Witch — monochrome KDE Plasma 6 global theme generator.

Builds and installs (user level, ~/.local/share):
  plasma/desktoptheme/MonoWitch      square, 1px-bordered black Plasma style
  aurorae/themes/MonoWitch           square black window decoration
  icons/MonoWitch                    Pixora pixel icons (colored), Tela-circle-dark fallback
  wallpapers/MonoWitch               grayscale pixel-art wallpaper
  konsole/MonoWitch.*                terminal scheme + profile
  plasma/plasmoids/org.monowitch.desktop.*     glass desktop cards and top-bar workspace switcher
  plasma/look-and-feel/org.monowitch.desktop   global theme (layout, splash)
  color-schemes/MonoWitch.colors
"""
import argparse
import gzip
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = Path.home()
SHARE = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
DATA_DIRS = [SHARE, *map(Path, (os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share").split(":"))]
SRC = HERE.parent / "sources"            # pixora, wall.png, plasmoids
FONT = "DepartureMono Nerd Font"
FONT_MONO = "DepartureMono Nerd Font Mono"

BG = "#000000"
FG = "#e8e8e8"
LINE = "#8c8c8c"      # panel / widget border
LINE_HI = "#cfcfcf"   # dialogs / active window border
LINE_LO = "#3a3a3a"   # inactive window border


# ---------------------------------------------------------------- helpers
def write(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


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


# ---------------------------------------------------------------- colors
def install_colors():
    dst = SHARE / "color-schemes/MonoWitch.colors"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "MonoWitch.colors", dst)


# ---------------------------------------------------------------- plasma style
def build_desktoptheme():
    root = SHARE / "plasma/desktoptheme/MonoWitch"
    shutil.rmtree(root, ignore_errors=True)
    write(root / "metadata.json", """{
  "KPackageStructure": "Plasma/Theme",
  "KPlugin": {
    "Authors": [{ "Name": "Mono Witch contributors" }],
    "Category": "",
    "Description": "Monochrome, square, 1px-bordered Plasma style",
    "EnabledByDefault": true,
    "Id": "MonoWitch",
    "License": "GPL-3.0-or-later",
    "Name": "Mono Witch",
    "Version": "1.0"
  },
  "X-Plasma-API": "5.0"
}
""")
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


def build_aurorae():
    root = SHARE / "aurorae/themes/MonoWitch"
    shutil.rmtree(root, ignore_errors=True)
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

    write(root / "MonoWitchrc", """[General]
ActiveTextColor=232,232,232
InactiveTextColor=110,110,110
TitleAlignment=Left
TitleVerticalAlignment=Center
UseTextShadow=false
Shadow=false
Animation=0

[Layout]
BorderLeft=1
BorderRight=1
BorderBottom=1
TitleEdgeTop=6
TitleEdgeBottom=6
TitleEdgeLeft=10
TitleEdgeRight=8
TitleBorderLeft=6
TitleBorderRight=6
TitleHeight=16
ButtonWidth=16
ButtonHeight=16
ButtonSpacing=6
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop=0
PaddingBottom=0
PaddingRight=0
PaddingLeft=0
TitleEdgeTopMaximized=6
TitleEdgeBottomMaximized=6
TitleEdgeLeftMaximized=10
TitleEdgeRightMaximized=8
""")
    write(root / "metadata.json", """{
    "KPackageStructure": "KWin/Aurorae",
    "KPlugin": {
        "Authors": [{ "Name": "Mono Witch contributors" }],
        "Category": "Plasma 6 Window Decorations",
        "Description": "Square monochrome decoration",
        "EnabledByDefault": true,
        "Id": "MonoWitch",
        "License": "GPL-3.0-or-later",
        "Name": "Mono Witch",
        "Version": "1.0"
    }
}
""")
    write(root / "metadata.desktop", "[Desktop Entry]\nName=Mono Witch\nComment=Square monochrome decoration\n"
          "X-KDE-PluginInfo-Name=MonoWitch\nX-KDE-PluginInfo-Author=Mono Witch contributors\n"
          "X-KDE-PluginInfo-Version=1.0\nX-KDE-PluginInfo-License=GPL-3.0-or-later\n"
          "X-KDE-PluginInfo-EnabledByDefault=true\n")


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


def build_icons():
    """Colored Pixora pixel icons; missing icons fall back to colored Tela-circle-dark."""
    icons = SHARE / "icons"
    # main layer: Pixora pixel icons
    main = icons / "MonoWitch"
    top = SRC / "pixora/pixora"
    if top.is_dir():
        idx = (SRC / "pixora/pixora-dark/index.theme").read_text()
        # 16/ (PNG) is not in index.theme Directories, so icon lookup never reaches
        # it: skip the dead weight. scalable/distributor-logo is not listed either,
        # but apps/cachy-hello.svg links into it, so it stays.
        shutil.rmtree(main, ignore_errors=True)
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
        shutil.rmtree(main, ignore_errors=True)
        (main / "scalable/apps").mkdir(parents=True)
    idx = re.sub(r"^Name=.*$", "Name=Mono Witch", idx, count=1, flags=re.MULTILINE)
    idx = re.sub(r"^Inherits=.*$", "Inherits=Tela-circle-dark,breeze-dark,hicolor", idx, count=1, flags=re.MULTILINE)
    (main / "index.theme").write_text(idx)
    # launcher icon: pixel witch hat
    hat = (HERE / "hat.svg").read_text()
    (main / "scalable/apps/monowitch-hat.svg").write_text(hat)
    # start button: Pixora's pixel CachyOS logo. distributor-logo/ is not in
    # index.theme Directories, so it gets a name lookup can reach.
    logo = main / "scalable/distributor-logo/distributor-logo-cachy.svg"
    shutil.copy(logo if logo.is_file() else HERE / "hat.svg", main / "scalable/apps/monowitch-start.svg")
    if shutil.which("gtk-update-icon-cache"):
        subprocess.run(["gtk-update-icon-cache", "-f", "-q", "-t", str(main)], check=False)



# ---------------------------------------------------------------- wallpaper
def install_live_wallpaper():
    """Copy the animated wallpapers (sources/live-wallpapers, motionbgs.com HD)
    into ~/.local/share and return the plugin's VideoUrls JSON ("" when the
    Smart Video Wallpaper Reborn plugin is not installed)."""
    plugin = "luisbocanegra.smart.video.wallpaper.reborn"
    if not any((d / "plasma/wallpapers" / plugin).is_dir() for d in DATA_DIRS):
        return ""
    first = "musashi-dual-katana.1920x1080.mp4"   # animated wallhaven-21d6g9
    dst = SHARE / "wallpapers/MonoWitch-Live"
    dst.mkdir(parents=True, exist_ok=True)
    videos = []
    for src in sorted((SRC / "live-wallpapers").glob("*.mp4"),
                      key=lambda f: (f.name != first, f.name)):
        target = dst / src.name
        if (not target.exists() or target.stat().st_size != src.stat().st_size
                or target.stat().st_mtime_ns != src.stat().st_mtime_ns):
            shutil.copy2(src, target)
        videos.append({"filename": target.as_uri(), "enabled": True,
                       "duration": 0, "customDuration": 0, "playbackRate": 0,
                       "alternativePlaybackRate": 0, "loop": False, "dayNightPhase": 0})
    return json.dumps(videos) if videos else ""


def build_wallpaper():
    from PIL import Image, ImageOps

    from night import landscape

    custom = SRC / "wall.png"
    if custom.is_file():
        with Image.open(custom) as image:
            im = ImageOps.autocontrast(image.convert("L"), cutoff=0.5)
        im = ImageOps.fit(im, (3840, 2160), method=Image.Resampling.LANCZOS)
    else:
        im = landscape()
    root = SHARE / "wallpapers/MonoWitch"
    shutil.rmtree(root, ignore_errors=True)
    img_dir = root / "contents/images"
    img_dir.mkdir(parents=True)
    im.save(img_dir / "3840x2160.png")
    im.resize((1920, 1080), Image.Resampling.LANCZOS).save(img_dir / "1920x1080.png")
    im.resize((480, 270), Image.Resampling.LANCZOS).save(root / "contents/screenshot.png")
    write(root / "metadata.json", """{
  "KPackageStructure": "Wallpaper/Images",
  "KPlugin": {
    "Authors": [{ "Name": "Mono Witch contributors" }],
    "Id": "MonoWitch",
    "License": "GPL-3.0-or-later",
    "Name": "Mono Witch"
  }
}
""")
    return img_dir / "3840x2160.png"


# ---------------------------------------------------------------- konsole
def build_konsole():
    k = SHARE / "konsole"
    cs = ["[General]", "Description=Mono Witch", "Opacity=0.92", "Blur=false", ""]
    def c(name, rgb):
        cs.extend([f"[{name}]", f"Color={rgb}", ""])
    c("Background", "0,0,0")
    c("BackgroundIntense", "20,20,20")
    c("BackgroundFaint", "0,0,0")
    c("Foreground", "232,232,232")
    c("ForegroundIntense", "255,255,255")
    c("ForegroundFaint", "150,150,150")
    pal = ["30,30,30", "200,200,200", "170,170,170", "220,220,220",
           "140,140,140", "190,190,190", "160,160,160", "232,232,232"]
    pali = ["88,88,88", "240,240,240", "210,210,210", "255,255,255",
            "180,180,180", "225,225,225", "200,200,200", "255,255,255"]
    for i in range(8):
        c(f"Color{i}", pal[i])
        c(f"Color{i}Intense", pali[i])
        c(f"Color{i}Faint", pal[i])
    write(k / "MonoWitch.colorscheme", "\n".join(cs))
    write(k / "MonoWitch.profile", f"""[Appearance]
ColorScheme=MonoWitch
Font={FONT_MONO},12,-1,5,400,0,0,0,0,0,0,0,0,0,0,1

[General]
Name=MonoWitch
Parent=FALLBACK/
TerminalMargin=12

[Scrolling]
ScrollBarPosition=2
""")


# ---------------------------------------------------------------- desktop cards
WIDGETS = ("calendar", "clock", "weather", "media", "cover", "workspaces")


def build_widgets():
    """Mono Witch glass cards: each package gets the shared Card.qml and mw.js."""
    src = HERE / "plasmoids"
    for name in WIDGETS:
        dst = SHARE / f"plasma/plasmoids/org.monowitch.desktop.{name}"
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src / name, dst)
        if name in ("media", "cover"):
            shutil.copy(HERE / "hat.svg", dst / "contents/ui/hat.svg")
        for f in (src / "common").iterdir():
            shutil.copy(f, dst / "contents/ui" / f.name)


# ---------------------------------------------------------------- global theme
def weather_station(*, panel_only=False):
    """Keep the weather location across re-layouts: read it from the current
    Mono Witch weather card ([General]) or a stock weather widget ([WeatherStation])."""
    rc = CONFIG / "plasma-org.kde.plasma.desktop-appletsrc"
    if not rc.is_file():
        return {}
    groups = ("[WeatherStation]",) if panel_only else ("[WeatherStation]", "[General]")
    group, found = "", {}
    for line in rc.read_text(errors="ignore").splitlines():
        if line.startswith("["):
            group = line
            continue
        key, _, val = line.partition("=")
        if key in ("provider", "placeInfo", "placeDisplayName") and val and group.endswith(groups):
            found.setdefault(group, {})[key] = val
    for group in sorted(found, key=lambda g: not g.endswith("[WeatherStation]")):
        kv = found[group]
        if kv.get("provider") and kv.get("placeInfo"):
            return {key: kv.get(key, "") for key in ("provider", "placeInfo", "placeDisplayName")}
    return {}


def build_lookandfeel(wall: Path):
    root = SHARE / "plasma/look-and-feel/org.monowitch.desktop"
    shutil.rmtree(root, ignore_errors=True)
    c = root / "contents"
    write(root / "metadata.json", """{
  "KPackageStructure": "Plasma/LookAndFeel",
  "KPlugin": {
    "Authors": [{ "Name": "Mono Witch contributors" }],
    "Category": "",
    "Description": "Monochrome pixel desktop: top bar, floating bottom dock, Pixora pixel icons",
    "Id": "org.monowitch.desktop",
    "License": "GPL-3.0-or-later",
    "Name": "Mono Witch",
    "Version": "1.0"
  },
  "X-Plasma-APIVersion": "2"
}
""")
    defaults = """[kdeglobals][KDE]
widgetStyle=Breeze

[kdeglobals][General]
ColorScheme=MonoWitch

[kdeglobals][Icons]
Theme=MonoWitch

[plasmarc][Theme]
name=MonoWitch

[kcminputrc][Mouse]
cursorTheme=capitaine-cursors-light

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__MonoWitch

[ksplashrc][KSplash]
Theme=org.monowitch.desktop
"""
    if not any((d / "icons/capitaine-cursors-light").is_dir() for d in DATA_DIRS):
        defaults = defaults.replace("[kcminputrc][Mouse]\ncursorTheme=capitaine-cursors-light\n", "")
    write(c / "defaults", defaults)
    station = weather_station()
    layout = (HERE / "layout.js").read_text()
    slides = SHARE / "wallpapers/MonoWitch-Collection"
    options = {
        "wallpaper": wall.as_uri(),
        "slides": str(slides) + "/" if slides.is_dir() and any(slides.iterdir()) else "",
        "live": install_live_wallpaper(),
        "weather": {k: station.get(k, "") for k in ("provider", "placeInfo", "placeDisplayName")},
        "music": any((d / "plasma/plasmoids/plasmusic-toolbar").is_dir() for d in DATA_DIRS),
        "visualizer": bool(shutil.which("cava")) and any(
            (d / "plasma/plasmoids/luisbocanegra.audio.visualizer").is_dir() for d in DATA_DIRS),
        "terminal": "applications:kitty.desktop," if shutil.which("kitty") else "",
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
    with Image.open(wall.parent / "1920x1080.png") as im:
        im.resize((640, 360), Image.Resampling.LANCZOS).save(c / "previews/preview.png")
        im.save(c / "previews/fullscreenpreview.jpg", quality=88)


if __name__ == "__main__":
    tasks = {"colors": install_colors, "plasma": build_desktoptheme, "aurorae": build_aurorae,
             "icons": build_icons, "konsole": build_konsole, "widgets": build_widgets,
             "laf": lambda: build_lookandfeel(build_wallpaper())}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("steps", nargs="*", metavar="STEP", help=", ".join(tasks))
    steps = parser.parse_args().steps or list(tasks)
    for step in steps:
        if step not in tasks:
            parser.error(f"unknown step: {step}")
    if not SHARE.is_absolute() or not CONFIG.is_absolute():
        parser.error("XDG paths must be absolute")
    for step in dict.fromkeys(steps):
        tasks[step]()
        print(f"{step} ok")
