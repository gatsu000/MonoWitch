# Mono Witch

A monochrome desktop for **KDE Plasma 6**. Thin silver borders, a floating dock, a clock that counts seconds around its edge, and a moonlit pixel landscape drawn locally.

![Mono Witch desktop cards over a pixel-art lake and mountains at night](docs/preview.png)

*Offscreen Qt render of the desktop cards with sample weather and media. Plasma adds the panels and wallpaper blur in a desktop session.*

## What you get

- **On every screen** — a 30 px top bar with numbered workspaces, weather, window list, system tray and clock. A floating 46 px dock holds the launcher, pinned apps and Show Desktop.
- **On the first screen** — calendar and agenda, clock, weather, playback controls and album art. On shorter screens, media moves beside the calendar. Cards that cannot fit stay available in Add Widgets.
- **Across applications** — a Plasma style, color scheme, Aurorae decoration, Konsole profile, icon theme and startup splash.

The generator works offline. It draws the wallpaper from a fixed seed and uses Breeze icons when Pixora is absent.

## Install

Use a regular desktop account. You need Plasma 6, Breeze, Aurorae, Python 3.10+ and Pillow 9.1+. The cards use Qt Quick Effects, Kirigami, Plasma 5 Support, the Plasma calendar and MPRIS modules. Install your distribution's Plasma weather widget for forecasts.

On Arch-based systems with Plasma already installed, install the Python dependencies with `sudo pacman -S python-pillow python-dbus`. The D-Bus bindings are only needed for the optional weather and workspace commands.

Run from the checkout root.

```bash
python3 src/gen.py
```

This writes theme packages under `$XDG_DATA_HOME` (normally `~/.local/share`). It leaves your active panel layout alone. To try the appearance first, open **System Settings → Colors & Themes → Global Theme**, choose **Mono Witch**, and leave the desktop layout option unchecked.

### Apply the full desktop

> **This replaces existing panels and desktop widgets.** It also changes window buttons, the lock screen image, Konsole's default profile and, if installed, the DepartureMono fonts. Save your work first.

The helper requires a running Plasma session managed by the systemd user service, Bash, KDE configuration tools and `plasma-apply-lookandfeel`.

```bash
./src/apply.sh --layout
```

The helper saves a timestamped configuration snapshot before changing settings. It restarts Plasma Shell to assign the panels to their screens. It leaves your workspace shortcuts alone.

### Restore

```bash
./src/revert.sh
```

This restores the configuration files from the latest full apply. It also saves a snapshot of the current settings first. To restore an older snapshot, pass its printed directory as the only argument. Sign out and back in to reload all settings.

Snapshots live under `$XDG_STATE_HOME/monowitch/backups` (normally `~/.local/state/monowitch/backups`). Restoring replaces entire saved files, including later edits to those files. Installed theme packages stay in place. Changes made through System Settings alone do not create a script snapshot.

## Customize

| Feature | How to enable it |
| --- | --- |
| Weather | Select a location in the stock panel widget. Run `python3 src/weather.py` to copy it to the current activity's cards without resetting the layout. |
| Workspace keys | Run `python3 src/workspaces.py --count 5` for at least five desktops in one row. Meta+1…9 switches desktops. Meta+Shift+1…9 moves the active window. This replaces task-manager bindings. `--revert` resets those keys to Plasma defaults. It cannot recover custom bindings. |
| Pixel font | Install DepartureMono Nerd Font and its Mono variant before applying. Cards fall back to monospace and standard playback symbols. |
| Pixel icons | Clone [Pixora](https://github.com/tsora1603/pixora-icons) into `sources/pixora` and run `python3 src/gen.py icons`. The generator recolors folder and action icons in the installed copy. |
| Static wallpaper | Put your own `sources/wall.png` in the checkout. The generator crops it to 16∶9 and converts it to grayscale. |
| Slideshow | Place images under `$XDG_DATA_HOME/wallpapers/MonoWitch-Collection/`. Use `~/.local/share` if the variable is unset. |
| Video | Install Smart Video Wallpaper Reborn and place MP4 files in `sources/live-wallpapers/`. Videos take priority over the slideshow and static image. |
| Panel extras | Install PlasMusic Toolbar or Audio Visualizer with cava before generating the layout. Missing extras are skipped. |

After changing wallpaper or panel options, run `python3 src/gen.py laf`. This rebuilds the layout template. A full apply replaces your current layout again. For a single background change, use Plasma's desktop settings.

## Development

```bash
python3 src/gen.py widgets           # rebuild card packages
python3 src/gen.py colors konsole    # rebuild only selected components
python3 -m unittest discover -s tests -v
```

Tests require Python, Pillow, Bash and Node.js. They generate packages in a temporary home, check two-screen layouts at five sizes and exercise backup and restore with simulated session commands.

Shared card styles live in [mw.js](src/plasmoids/common/mw.js) and [Card.qml](src/plasmoids/common/Card.qml). [layout.js](src/layout.js) controls placement. The blur uses a half-resolution still capture. Position polling stops for hidden media cards, paused players and live streams.

## Privacy and attribution

Only publish the source checkout. **Keep generated layouts, snapshots and personal media private.** Generated layouts can contain local paths and the selected weather station. The weather provider receives requests through Plasma. The preview uses sample data and contains no desktop capture.

Optional fonts, icon packs, media and third-party widgets are separate downloads. Their respective licenses apply. Existing KDE package metadata declares licenses per component.
