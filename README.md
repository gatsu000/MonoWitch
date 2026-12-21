# Mono Witch

**A monochrome theme for KDE Plasma 6, built around pixel art and a moonlit desktop.** A thin silver line frames each window. Frosted cards pick up the landscape behind them, while album covers keep their original colors.

[Install](#install) · [Gallery](#gallery) · [Customize](#customize) · [Restore](#restore) · [4K wallpaper](docs/moonrise-4k.png)

[![Mono Witch trailer: a pixel moon rises over a lake, then the top bar, dock, frosted cards and windows appear](docs/trailer.webp)](docs/trailer.mp4)

*Click the preview for the full trailer in 1080p with sound (30 seconds).*

## What changes on your desktop

**Every screen gets a top bar and a floating dock.** Click a workspace number or scroll over the switcher to change desktops. A small underline marks other desktops with open windows. The 30 px bar also holds weather, the window list, system tray, clock and session controls. The 46 px dock keeps the application launcher, pinned apps and Show Desktop within reach.

**The first screen holds six cards.** The calendar pairs a six-week month grid with upcoming events from Plasma. The clock, weather, music player, album cover and system resources card share the same translucent surface. Click the playback line to seek, or the load history to switch between CPU and RAM. Each card blurs a still capture of the wallpaper, so a clock tick doesn’t require a fresh capture.

**You can keep your current layout.** Install the appearance from System Settings, add individual cards through Add Widgets, or apply the full layout with the included backup helper. The generator runs offline and installs everything under your user account.

**Zed, btop and T3 Code get matching themes.** The generator adds a theme file for each of these apps that has a configuration directory. It never changes which theme the app uses. Pick Mono Witch in the app: `theme selector: toggle` in Zed, the options menu in btop, the appearance settings in T3 Code.

## Gallery

### Full desktop

![Mono Witch on Plasma 6 with the top bar, dock, six cards, Konsole and Dolphin over a moonlit lake](docs/desktop.png)

The folder and app icons are the optional [Pixora](https://github.com/tsora1603/pixora-icons) set.

### Clock, weather and playback

| Clock and forecast | Media player |
| --- | --- |
| ![Square clock with second markers beside a forecast showing the temperature, daily range and wind](docs/clock-weather.png) | ![Playback controls with sample cover art, elapsed time and track length](docs/media.png) |
| Sixty ticks trace the clock’s edge. Weather uses the location you choose in the card settings. | Control an MPRIS player from the card, or click the large album cover to pause and resume. |

### Startup and terminal

| Plasma splash | Konsole profile |
| --- | --- |
| ![Pixel witch hat above the words summoning desktop and seven progress squares](docs/splash.png) | ![Konsole showing the witch hat in block characters and two rows of grayscale ANSI colors](docs/konsole.png) |
| The launcher’s pixel hat returns at sign-in, above a seven-step progress indicator. | The profile pairs a black background with a grayscale ANSI palette. The terminal artwork is sample output. |

### Card layouts

When the screen has at least 814 logical pixels of height, playback controls sit below the clock and weather. On shorter screens they move beside the calendar. Cards that cannot fit remain available in Add Widgets. These previews leave out the top bar and dock.

![Stacked card arrangement with playback controls below the clock and the system resources card below the album cover](docs/preview.png)

![Compact Mono Witch layout with calendar, clock, weather, playback, orange album artwork and system resources over a moonlit lake](docs/compact.png)

*Compact layout at 1366 × 768.*

### Moonrise wallpaper

The [landscape generator](src/night.py) draws the moon, mountain ridges, pine trees and lake reflections from a fixed seed. Each clean installation produces the same scene without downloading artwork. [Open the unadorned 3840 × 2160 PNG](docs/moonrise-4k.png) to use it on its own.

## Install

Use a regular desktop account. You need Plasma 6, Breeze, Aurorae, Python 3.10+ and Pillow 9.1+. The cards use Qt Quick Effects, Kirigami, Plasma 5 Support, KSysGuard sensors, the Plasma calendar and MPRIS modules. Install your distribution's Plasma weather widget for forecasts.

On Arch-based systems with Plasma already installed, install the Python dependencies with `sudo pacman -S python-pillow python-dbus`. The D-Bus bindings are only needed for the optional workspace command.

```bash
git clone https://github.com/gatsu000/MonoWitch.git
cd MonoWitch
python3 src/gen.py
```

This writes theme packages under `$XDG_DATA_HOME` (normally `~/.local/share`). It leaves your active panel layout alone. To try the appearance first, open **System Settings → Colors & Themes → Global Theme**, choose **Mono Witch**, and leave the desktop layout option unchecked.

### Apply the full desktop

> **This replaces existing panels and desktop widgets.** It also changes window buttons, the lock screen image, Konsole's default profile and, if installed, the DepartureMono fonts. Save your work first.

The helper requires a running Plasma session managed by the systemd user service, Bash, `dbus-send`, KDE configuration tools and `plasma-apply-lookandfeel`.

```bash
./src/apply.sh --layout
```

The helper saves a timestamped configuration snapshot before changing settings. It restarts Plasma Shell to assign the panels to their screens. It leaves your workspace shortcuts alone.

### Restore

```bash
./src/revert.sh
```

This restores the configuration files from before Mono Witch was applied, even if you applied it more than once. It also saves a snapshot of the current settings first. To restore an older snapshot, pass its printed directory as the only argument. Sign out and back in to reload all settings.

Snapshots live under `$XDG_STATE_HOME/monowitch/backups` (normally `~/.local/state/monowitch/backups`). Restoring replaces entire saved files, including later edits to those files. Installed theme packages stay in place until you uninstall them. Changes made through System Settings alone do not create a script snapshot.

### Uninstall

Restore your previous desktop or choose another global theme, colors, icons and Plasma style first. The command stops if Mono Witch is still in use.

```bash
python3 src/gen.py --uninstall
```

This removes every file the generator installed. Your slideshow images and the snapshots stay.

## Customize

| Feature | How to enable it |
| --- | --- |
| Weather | Right-click the weather card, open its settings and search for a city. The panel widget has its own setting. A full apply copies the panel location to the card. Units follow your region. |
| Workspace keys | Run `python3 src/workspaces.py --count 5` for at least five desktops in one row. Meta+1…9 switches desktops. Meta+Shift+1…9 moves the active window. This replaces task-manager bindings. `--revert` restores the bindings you had before, but keeps the desktops. |
| Font switch | Click **Aa** beside the top-bar tray to preview DepartureMono Nerd Font (8.25 pt) and Noto Sans (10 pt). The checkmark shows the current choice. Select a row to apply it. KDE saves the choice. Terminal fonts stay unchanged. |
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

Tests require Python, Pillow, Bash, Git and Node.js. They generate packages in a temporary home, check two-screen layouts at five sizes and exercise backup, restore and uninstall with simulated session commands. The QML tests also run when `qmltestrunner` is installed.

Shared card parts live in [common](src/plasmoids/common): colors and sizes in [mw.js](src/plasmoids/common/mw.js), the glass surface in [Card.qml](src/plasmoids/common/Card.qml). The Zed, btop and T3 Code themes are plain files in [src/apps](src/apps). [layout.js](src/layout.js) controls placement. The blur uses a half-resolution still capture. Position polling stops for hidden media cards, paused players and live streams.

## Privacy and attribution

If you fork this repository, publish only the source checkout. **Keep generated layouts, snapshots and personal media private.** Generated layouts can contain local paths and the selected weather station. Weather providers receive your city search and forecast requests through Plasma. The trailer, desktop and Konsole images come from a temporary Plasma session, and the card and splash previews are isolated Qt renders. Weather, playback and system readings are sample data. The trailer music was made for this project.

Optional fonts, icon packs, media and third-party widgets are separate downloads. Their respective licenses apply. The trailer and desktop screenshot show Pixora icons, some of them recolored, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mono Witch is licensed under [GPL-3.0-or-later](LICENSE).
