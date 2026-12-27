# Mono Witch

**A monochrome theme for KDE Plasma 6, built around pixel art and a moonlit desktop.** A thin silver line frames each window. Frosted cards pick up the landscape behind them, while album covers keep their original colors.

[Install](#install) · [Gallery](#gallery) · [Customize](#customize) · [Restore](#restore) · [License](#license) · [4K wallpaper](docs/moonrise-4k.png)

[![Mono Witch trailer: a pixel moon rises over a lake, then the top bar, dock, frosted cards and windows appear](docs/trailer.webp)](docs/trailer.mp4)

*Click the preview for the full trailer in 1080p with sound (30 seconds).*

## What changes on your desktop

**Every screen gets a top bar and a floating dock.** Click a workspace number or scroll over the switcher to change desktops. A small underline marks other desktops with open windows. The 30 px bar also holds weather, the window list, system tray, clock and session controls. The 46 px dock keeps the application launcher, pinned apps and Show Desktop within reach.

**The first screen holds six cards.** The calendar pairs a six-week month grid with upcoming events from Plasma. The clock, weather, music player, album cover and system resources card share the same translucent surface. Click the playback line to seek, or the load history to switch between CPU and RAM. Each card blurs a still capture of the wallpaper, so a clock tick doesn’t require a fresh capture.

**You can keep your current layout.** Install the appearance from System Settings, add individual cards through Add Widgets, or apply the full layout with the included backup helper. The generator runs offline and installs everything under your user account.

**Zed, btop, T3 Code, Vesktop and Spotify can match too.** These extra themes are optional. The generator adds a theme file only for apps that already have a configuration directory. It never changes which theme the app uses. Pick Mono Witch in the app: `theme selector: toggle` in Zed, the options menu in btop, the appearance settings in T3 Code, `Vencord > Themes` in the Vesktop settings. Spotify needs [Spicetify](https://spicetify.app): run `spicetify config current_theme MonoWitch color_scheme Base inject_css 1 replace_colors 1`, then `spicetify apply`.

## Gallery

### Full desktop

![Mono Witch on Plasma 6 with the top bar, dock, six cards, Konsole and Dolphin over a moonlit lake](docs/desktop.png)

The folder and app icons are the optional [Pixora](https://github.com/tsora1603/pixora-icons) set.

### Clock, weather and playback

| Clock and forecast | Media player |
| --- | --- |
| ![Square clock with second markers beside a forecast showing the temperature, daily range and wind](docs/clock-weather.png) | ![Playback controls with a pixel-art sample cover, elapsed time and track length](docs/media.png) |
| Sixty ticks trace the clock’s edge. Weather uses the location you choose in the card settings. | Control an MPRIS player from the card, or click the large album cover to pause and resume. |

### Startup and terminal

| Plasma splash | Konsole profile |
| --- | --- |
| ![Pixel witch hat above the words summoning desktop and seven progress squares](docs/splash.png) | ![Konsole showing the witch hat in block characters and two rows of grayscale ANSI colors](docs/konsole.png) |
| The launcher’s pixel hat returns at sign-in, above a seven-step progress indicator. | The profile pairs a black background with a grayscale ANSI palette. The terminal artwork is sample output. |

### Card layouts

When the screen has at least 814 logical pixels of height, playback controls sit below the clock and weather. On shorter screens they move beside the calendar. Cards that cannot fit remain available in Add Widgets. These previews leave out the top bar and dock.

![Stacked card arrangement with playback controls below the clock and the system resources card below the album cover](docs/preview.png)

![Compact Mono Witch layout with calendar, clock, weather, playback, a dusk forest album cover and system resources over a moonlit lake](docs/compact.png)

*Compact layout at 1366 × 768.*

### Moonrise wallpaper

The [landscape generator](src/night.py) draws the moon, mountain ridges, pine trees and lake reflections from a fixed seed. Each clean installation produces the same scene without downloading artwork. [Open the unadorned 3840 × 2160 PNG](docs/moonrise-4k.png) to use it on its own.

## Before you install

Third-party Plasma themes can run code with your user permissions. [KDE asks people to be careful with them](https://discuss.kde.org/t/12714), so here is what this one runs:

- `src/gen.py` writes theme files to your data directory, plus theme files for Zed, btop, T3 Code, Vesktop and Spicetify if you have them. It records installed paths and checksums in your state directory. It does not edit your desktop settings, use the network or need root.
- The optional [appearance](#keep-your-panels) and [layout](#apply-the-full-desktop) commands save a [snapshot](#restore) before editing KDE settings. Only the layout command resets your panels.
- Two panel widgets run local commands when you click them. The workspace switcher calls KWin with `dbus-send`. The font switch runs [switch.sh](src/plasmoids/fonts/contents/ui/switch.sh).
- The theme sends no telemetry. The weather widgets contact providers through Plasma.

**Tested on:** Plasma 6.8.4, Wayland, CachyOS (Arch-based). Other Plasma 6 releases and X11 are untested. Plasma 5 is not supported.

**Known limits:**

- The media cards use Plasma's private MPRIS module. A Plasma update can break them until the theme catches up.
- Weather, the font switch and the workspace switcher use Plasma 5 Support, KDE's compatibility module for data engines.
- The cards are dark only, and their text is in English.
- Mono Witch is not on the KDE Store. Get it from this repository.

## Install

Use a regular desktop account. You need Plasma 6, Breeze, Aurorae, Python 3.10+ and Pillow 9.1+. The cards use Qt Quick Effects, Kirigami, Plasma 5 Support, KSysGuard sensors, the Plasma calendar and MPRIS modules. Install your distribution's Plasma weather widget for forecasts.

On Arch-based systems with Plasma already installed, install the Python dependencies with `sudo pacman -S python-pillow python-dbus`. The D-Bus bindings are only needed for the optional workspace command.

```bash
git clone https://github.com/gatsu000/MonoWitch.git
cd MonoWitch
python3 src/gen.py --dry-run
python3 src/gen.py
python3 src/gen.py --check
```

The dry run builds a plan in a temporary directory. Running the generator without flags installs the packages under `$XDG_DATA_HOME` (normally `~/.local/share`). The final command checks package IDs, entry points and recorded checksums. Your desktop stays as it was until you select a theme.

The installer validates the entire selection before publishing. It keeps unchanged files in place and rolls back earlier replacements if a later rename fails. During updates, allow room for the old and new copies. An abrupt power loss or forced process termination can still interrupt the operation.

| Part | Folder | Choose it in System Settings |
| --- | --- | --- |
| Global theme and splash | `plasma/look-and-feel/org.monowitch.desktop` | Global Theme, Splash Screen |
| Plasma style | `plasma/desktoptheme/MonoWitch` | Plasma Style |
| Color scheme | `color-schemes/MonoWitch.colors` | Colors |
| Window decoration | `aurorae/themes/MonoWitch` | Window Decorations |
| Icons | `icons/MonoWitch` | Icons |
| Wallpaper | `wallpapers/MonoWitch` | Wallpaper |
| Eight widgets | `plasma/plasmoids/org.monowitch.desktop.*` | Add Widgets, on the desktop or a panel |
| Konsole colors and profile | `konsole/MonoWitch.*` | Konsole's own settings |

You can use each part on its own. `kpackagetool6 --type Plasma/Applet --list` shows the installed widgets, and the same tool can remove them.

### Upgrade an existing installation

Run the same three commands as above. Identical copies from older releases are registered automatically. If you see `conflict`, review the listed paths. To keep your edits, move them into the source first. To accept the generated version, limit the replacement to the affected steps. For example, to upgrade the global theme and its wallpaper, run

```bash
python3 src/gen.py --dry-run --replace laf
python3 src/gen.py --replace laf
```

Conflicting originals are copied into a private `replaced-*` folder beside `$XDG_STATE_HOME/monowitch/install.json` (default state root `~/.local/state`). The backup mirrors the original absolute paths. Keep this record and your backups private. Installation and session changes take the same exclusive lock.

### Keep your panels

In **System Settings → Colors & Themes → Global Theme**, choose **Mono Witch** and leave the desktop layout option unchecked. The preview shows the example desktop with optional Pixora icons. Your wallpaper, fonts and installed extras may differ.

For the same appearance with a configuration snapshot, run

```bash
./src/apply.sh --appearance
```

This invokes Plasma’s global theme tool without resetting the layout. It skips the additional font, button, lock screen and Konsole overrides. Both apply modes and restore require a running Plasma session managed by systemd, Bash, `flock` and `dbus-send`. Applying also requires Python, `kwriteconfig6` and `plasma-apply-lookandfeel`.

### Apply the full desktop

> **This replaces existing panels and desktop widgets.** It also changes window buttons, the lock screen image, Konsole's default profile and, if installed, the DepartureMono fonts. Save your work first.

```bash
./src/apply.sh --layout
```

The helper saves a timestamped configuration snapshot before changing settings. It restarts Plasma Shell to assign the panels to their screens. If the panel pairs are incomplete or a command fails during application, it attempts to restore the immediate snapshot. It leaves your workspace shortcuts alone.

### Restore

```bash
./src/revert.sh
```

This restores the configuration files from before Mono Witch was applied, even if you applied it more than once. It also saves a snapshot of the current settings first. To restore an older snapshot, pass its printed directory as the only argument. Sign out and back in to reload all settings.

Snapshots live under `$XDG_STATE_HOME/monowitch/backups` (normally `~/.local/state/monowitch/backups`). A snapshot covers `kdeglobals`, `kwinrc`, `konsolerc`, `kscreenlockerrc`, `plasmarc`, `plasmashellrc`, `plasma-org.kde.plasma.desktop-appletsrc`, `kcminputrc`, `ksplashrc`, `kglobalshortcutsrc` and the GTK 3 and 4 `settings.ini` files. It also covers the `package`, `kdeglobals`, `kwinrc`, `kcminputrc`, `ksplashrc` and `plasmarc` files in `kdedefaults/`. Older snapshots lack these defaults and leave them untouched. Restoring replaces each of these files entirely, including later edits. Installed theme packages stay in place until you uninstall them. Changes made through System Settings alone do not create a script snapshot.

### Uninstall

Restore your previous desktop first. The command stops if it finds active Mono Witch settings, including remaining widgets, decoration, lock screen image or Konsole profile.

```bash
python3 src/gen.py --dry-run --uninstall
python3 src/gen.py --uninstall
```

Only registered files and package directories are removed. If a package was modified locally, removal stops before deleting anything. Your slideshow collection, unregistered videos and backups stay. For older installations without a record, follow [Upgrade](#upgrade-an-existing-installation) first.

## Customize

| Feature | How to enable it |
| --- | --- |
| Weather | Right-click the weather card, open its settings and search for a city. The panel widget has its own setting. A full apply copies the panel location to the card. Units follow your region. |
| Workspace keys | Run `python3 src/workspaces.py --count 5` for at least five desktops in one row. Meta+1…9 switches desktops. Meta+Shift+1…9 moves the active window. This replaces task-manager bindings. `--revert` restores the bindings you had before, but keeps the desktops. |
| Font switch | Click **Aa** beside the top-bar tray to preview DepartureMono Nerd Font (8.25 pt) and Noto Sans (10 pt). The checkmark shows the current choice. Select a row to apply it. KDE saves the choice. Terminal fonts stay unchanged. |
| Pixel font | Install DepartureMono Nerd Font and its Mono variant before applying. Cards fall back to monospace and standard playback symbols. |
| Pixel icons | Clone [Pixora](https://github.com/tsora1603/pixora-icons) into `sources/pixora` and run `python3 src/gen.py icons`. The generator recolors folder and action icons in the installed copy. Missing icons come from Tela-circle-dark if you have it, then Breeze Dark. |
| Static wallpaper | Put your own `sources/wall.png` in the checkout. The generator crops it to 16∶9 and converts it to grayscale. |
| Slideshow | Place images under `$XDG_DATA_HOME/wallpapers/MonoWitch-Collection/`. Use `~/.local/share` if the variable is unset. |
| Video | Install Smart Video Wallpaper Reborn and place MP4 files in `sources/live-wallpapers/`. Videos take priority over the slideshow and static image. |
| Panel extras | Install PlasMusic Toolbar or Audio Visualizer with cava before generating the layout. Missing extras are skipped. |

After changing wallpaper or panel options, run `python3 src/gen.py laf`. This rebuilds the layout template. A full apply replaces your current layout again. For a single background change, use Plasma's desktop settings.

## Develop and contribute

Bug reports and pull requests are welcome in [Issues](https://github.com/gatsu000/MonoWitch/issues). Include your Plasma version (`plasmashell --version`), your distribution and whether you use Wayland or X11.

```bash
python3 src/gen.py widgets           # rebuild card packages
python3 src/gen.py colors konsole    # rebuild only selected components
python3 -m unittest discover -s tests -v
```

Tests require Python, Pillow, Bash, flock, Git and Node.js. Keep `docs/desktop.png` and `docs/splash.png` in the checkout for the System Settings previews. The tests generate packages in a temporary home, check two-screen layouts at five sizes and exercise backup, restore and uninstall with simulated session commands. The QML tests also run when `qmltestrunner` is installed. With Plasma 6 tools available, the suite checks all twelve KPackages with `kpackagetool6` and applies the appearance on a private D-Bus session using an offscreen Qt platform and a stand-in for systemctl.

KDE references include [Plasma 6 theme packaging](https://develop.kde.org/docs/plasma/theme/theme-porting-to-plasma6/), [Plasma style metadata](https://develop.kde.org/docs/plasma/theme/theme-details/), [widget setup](https://develop.kde.org/docs/plasma/widget/setup/) and the [desktop scripting API](https://develop.kde.org/docs/plasma/scripting/api/). The scripting API lists panel screen assignment as read-only. The layout records the intended output so the helper can set `lastScreen` while the shell is stopped.

Shared card parts live in [common](src/plasmoids/common): colors and sizes in [mw.js](src/plasmoids/common/mw.js), the glass surface in [Card.qml](src/plasmoids/common/Card.qml). The Zed, btop, T3 Code, Vesktop and Spotify themes are plain files in [src/apps](src/apps). [layout.js](src/layout.js) controls placement. Raise `VERSION` in [gen.py](src/gen.py) and the version in each metadata file when you change an SVG, because Plasma uses it to refresh its cache. The blur uses a half-resolution still capture. Position polling stops for hidden media cards, paused players and live streams.

## Privacy

If you fork this repository, publish only the source checkout. **Keep generated layouts, snapshots and personal media private.** Generated layouts can contain local paths and the selected weather station. Weather providers receive your city search and forecast requests through Plasma.

## License

Mono Witch is free software under the [GNU General Public License, version 3 or later](LICENSE). This covers the code, colors, wallpaper, widgets, trailer and its music, except the third-party work listed below.

You can use it, change it, add to it, share it and sell it. Forks and new themes based on it are welcome, and you don't have to ask. If you share your version, keep the copyright and license notices, say that you changed it, and offer its source under the same license.

**Third-party work:**

- The trailer and desktop screenshot show [Pixora](https://github.com/tsora1603/pixora-icons) icons, some of them recolored, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The icon set is not part of this repository.
- The images use the [Departure Mono](https://departuremono.com/) typeface in its Nerd Font version, under the SIL Open Font License. The font files are not included.
- Optional fonts, icon packs, wallpapers and widgets that you download keep their own licenses.

The trailer, desktop and Konsole images come from a temporary Plasma session. The card and splash previews are isolated Qt renders. Weather, playback and system readings are sample data, and the album cover was drawn for this project.

Mono Witch is an independent project. It is not affiliated with or endorsed by KDE.
