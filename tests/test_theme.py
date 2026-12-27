# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise a clean checkout without touching a desktop session."""

import configparser
import gzip
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
THEME = "org.monowitch.desktop"


class ThemeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="mono witch ")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.home = Path(cls.temp.name)
        cls.src = cls.home / "src"
        shutil.copytree(ROOT / "src", cls.src, ignore=shutil.ignore_patterns("__pycache__", "limits"))
        (cls.home / "docs").mkdir()
        for name in ("desktop.png", "splash.png"):
            shutil.copy(ROOT / "docs" / name, cls.home / "docs" / name)
        cls.share = cls.home / "share"
        cls.config = cls.home / "config"
        cls.state = cls.home / "state"
        cls.config.mkdir()
        cls.rc = cls.config / "plasma-org.kde.plasma.desktop-appletsrc"
        cls.rc.write_text('[WeatherStation]\nprovider=test\nplaceInfo=station\nplaceDisplayName=A "quoted" city\n')
        cls.env = dict(os.environ, HOME=str(cls.home), XDG_DATA_HOME=str(cls.share),
                       XDG_CONFIG_HOME=str(cls.config), XDG_STATE_HOME=str(cls.state),
                       XDG_DATA_DIRS=str(cls.home / "empty"), DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null")
        subprocess.run([sys.executable, cls.src / "gen.py"], env=cls.env, check=True)
        cls.default_apps = [p.name for p in cls.config.iterdir() if p.is_dir()]
        subprocess.run([sys.executable, cls.src / "gen.py", "zed", "btop", "t3code", "vesktop", "spotify"], env=cls.env, check=True)
        cls.layout = cls.share / f"plasma/look-and-feel/{THEME}/contents/layouts/org.kde.plasma.desktop-layout.js"

    def test_packages(self):
        packages = list((self.share / "plasma/plasmoids").iterdir())
        self.assertEqual(len(packages), 8)
        for package in packages:
            data = json.loads((package / "metadata.json").read_text())
            self.assertEqual(data["KPlugin"]["Id"], package.name)
            self.assertTrue((package / "contents/ui/main.qml").is_file())
        self.assertTrue((self.share / "plasma/plasmoids/org.monowitch.desktop.resources/contents/ui/ResourcesView.qml").is_file())
        for svg in self.share.rglob("*.svgz"):
            ET.fromstring(gzip.decompress(svg.read_bytes()))
        self.assertTrue((self.share / "icons/MonoWitch/scalable/apps/monowitch-start.svg").is_file())
        with Image.open(self.share / "wallpapers/MonoWitch/contents/images/3840x2160.png") as wall:
            self.assertEqual(wall.size, (3840, 2160))

    def test_metadata(self):
        categories = {"Date and Time", "Environment and Weather", "Multimedia", "System Information", "Utilities",
                      "Windows and Tasks"}
        for package in (self.share / "plasma/plasmoids").iterdir():
            data = json.loads((package / "metadata.json").read_text())
            self.assertEqual(data["KPackageStructure"], "Plasma/Applet")
            self.assertIn(data["KPlugin"]["Category"], categories)
        packages = {
            "plasma/desktoptheme/MonoWitch": ("Plasma/Theme", "MonoWitch"),
            "aurorae/themes/MonoWitch": ("KWin/Aurorae", "MonoWitch"),
            "wallpapers/MonoWitch": ("Wallpaper/Images", "MonoWitch"),
            f"plasma/look-and-feel/{THEME}": ("Plasma/LookAndFeel", THEME),
        }
        for path, (structure, plugin_id) in packages.items():
            data = json.loads((self.share / path / "metadata.json").read_text())
            self.assertEqual(data["KPackageStructure"], structure)
            self.assertEqual(data["KPlugin"]["Id"], plugin_id)
            self.assertEqual(data["KPlugin"]["License"], "GPL-3.0-or-later")
        versions = {json.loads(p.read_text())["KPlugin"]["Version"] for p in self.share.rglob("metadata.json")}
        self.assertEqual(len(versions), 1, versions)
        theme = json.loads((self.share / "plasma/desktoptheme/MonoWitch/metadata.json").read_text())
        self.assertEqual(theme["X-Plasma-API"], "5.0")
        laf = self.share / f"plasma/look-and-feel/{THEME}/contents"
        for name in ("defaults", "layouts/org.kde.plasma.desktop-layout.js", "splash/Splash.qml",
                     "previews/preview.png", "previews/fullscreenpreview.jpg"):
            self.assertTrue((laf / name).is_file(), name)

    @unittest.skipUnless(shutil.which("kpackagetool6"), "KPackage 6 not installed")
    def test_native_packages(self):
        env = dict(self.env, QT_QPA_PLATFORM="offscreen", LC_ALL="C")
        packages = list(self.share.rglob("metadata.json"))
        self.assertEqual(len(packages), 12)
        for path in packages:
            structure = json.loads(path.read_text())["KPackageStructure"]
            with self.subTest(package=path.parent.name):
                result = subprocess.run(["kpackagetool6", "--type", structure, "--show", path.parent],
                                        env=env, text=True, capture_output=True, timeout=10, check=False)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(path.parent.name, result.stdout)

    @unittest.skipUnless(all(shutil.which(tool) for tool in (
        "dbus-run-session", "plasma-apply-lookandfeel", "kwriteconfig6", "dbus-send", "flock")),
        "Plasma 6 session tools not installed")
    def test_native_appearance(self):
        # Only systemctl is simulated. Never connect to an existing bus or display.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            config = home / "config"
            defaults = config / "kdedefaults"
            defaults.mkdir(parents=True)
            (defaults / "package").write_text("previous")
            panels = config / self.rc.name
            panels.write_text("[Containments][1]\nplugin=org.kde.panel\n")
            before = panels.read_bytes()
            systemctl = home / "systemctl"
            systemctl.write_text('#!/bin/sh\necho "$*" >> "$HOME/services"\n')
            systemctl.chmod(0o755)
            env = {"HOME": tmp, "PATH": tmp + os.pathsep + os.environ["PATH"], "QT_QPA_PLATFORM": "offscreen",
                       "XDG_RUNTIME_DIR": tmp, "XDG_CONFIG_HOME": str(config), "XDG_DATA_HOME": str(self.share),
                       "XDG_CONFIG_DIRS": str(defaults) + ":/etc/xdg", "XDG_STATE_HOME": str(home / "state")}

            def session(*args):
                result = subprocess.run(["dbus-run-session", "--", *args], env=env, text=True,
                                        capture_output=True, check=False, timeout=30)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                return result.stdout

            self.assertIn(THEME, session("plasma-apply-lookandfeel", "--list"))
            session(self.src / "apply.sh", "--appearance")
            self.assertEqual((defaults / "package").read_text().strip(), THEME)
            self.assertIn("ColorScheme=MonoWitch", (defaults / "kdeglobals").read_text())
            self.assertEqual(panels.read_bytes(), before)
            self.assertNotIn(" stop ", (home / "services").read_text())
            session(self.src / "revert.sh")
            self.assertEqual((defaults / "package").read_text(), "previous")
            self.assertFalse((defaults / "kdeglobals").exists())
            self.assertEqual(panels.read_bytes(), before)

    def test_previews(self):
        previews = self.layout.parents[1] / "previews"
        with Image.open(previews / "preview.png") as preview:
            self.assertEqual(preview.size, (640, 360))
        with Image.open(previews / "fullscreenpreview.jpg") as full:
            self.assertEqual(full.size, (1920, 1080))
        self.assertEqual((previews / "splash.png").read_bytes(), (ROOT / "docs/splash.png").read_bytes())

    def test_app_themes_need_the_app(self):
        self.assertEqual(self.default_apps, [])

    def test_source_is_publishable(self):
        # A widget hidden by .gitignore works here and breaks every fresh clone.
        if not (ROOT / ".git").exists():
            self.skipTest("not a Git checkout")
        files = [str(p.relative_to(ROOT)) for p in (ROOT / "src").rglob("*")
                 if p.is_file() and not {"limits", "__pycache__"} & set(p.parts)]
        ignored = subprocess.run(["git", "check-ignore", "--stdin"], cwd=ROOT, input="\n".join(files),
                                 capture_output=True, text=True, check=False)
        self.assertEqual(ignored.stdout, "")

    def test_uninstall(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            env = dict(self.env, HOME=directory, XDG_DATA_HOME=str(home / "share"), XDG_CONFIG_HOME=str(home / "config"),
                       XDG_STATE_HOME=str(home / "state"))
            gen = [sys.executable, self.src / "gen.py"]
            subprocess.run([*gen, "colors", "plasma", "aurorae", "konsole", "zed", "btop", "t3code", "vesktop", "spotify", "widgets"],
                           env=env, check=True, capture_output=True)
            own = home / "share/wallpapers/MonoWitch-Collection/mine.png"
            own.parent.mkdir(parents=True)
            own.touch()
            settings = home / "config/kdeglobals"
            settings.write_text(f"[KDE]\nLookAndFeelPackage={THEME}\n")
            active = subprocess.run([*gen, "--uninstall"], env=env, capture_output=True, check=False)
            self.assertNotEqual(active.returncode, 0)
            self.assertTrue((home / "share/color-schemes/MonoWitch.colors").exists())
            settings.unlink()
            subprocess.run([*gen, "--uninstall"], env=env, check=True, capture_output=True)
            self.assertEqual([p for p in home.rglob("*") if p.is_file()], [own])

    def test_zed(self):
        family = json.loads((self.config / "zed/themes/MonoWitch.json").read_text())
        theme, = family["themes"]
        self.assertEqual((family["name"], theme["name"], theme["appearance"]), ("Mono Witch",) * 2 + ("dark",))
        style = theme["style"]
        self.assertEqual(style["editor.background"], "#030303")
        self.assertEqual(style["terminal.ansi.bright_white"], "#ffffff")
        self.assertIn("keyword", style["syntax"])

    def test_btop_and_t3code(self):
        btop = (self.config / "btop/themes/monowitch.theme").read_text()
        self.assertIn('theme[main_bg]="#000000"', btop)
        self.assertIn('theme[temp_end]="#ff7070"', btop)
        t3 = json.loads((self.home / ".t3/userdata/themes/mono-witch.json").read_text())
        self.assertEqual((t3["name"], t3["appearance"], t3["canvas"]), ("Mono Witch", "dark", "#000000"))
        self.assertIn("--diff-addition:", t3["css"])
        self.assertIn("command-dialog-popup", t3["css"])
        self.assertNotIn("backdrop-filter", t3["css"])

    def test_vesktop(self):
        css = (self.config / "vesktop/themes/MonoWitch.theme.css").read_text()
        self.assertTrue(css.startswith("/**\n * @name Mono Witch\n"))  # Vencord reads this header
        self.assertEqual(css.count("{"), css.count("}"))
        # Blank and link buttons carry colorBrand_ too; only filled ones may be painted.
        self.assertNotIn(', button[class*="colorBrand_"]', css)
        self.assertNotIn("@import", css)

    def test_spotify(self):
        theme = self.config / "spicetify/Themes/MonoWitch"
        colors = configparser.ConfigParser()
        colors.read(theme / "color.ini")
        self.assertEqual((colors["Base"]["main"], colors["Base"]["text"]), ("000000", "E8E8E8"))
        css = (theme / "user.css").read_text()
        self.assertEqual(css.count("{"), css.count("}"))
        # An enabled toggle is a light track, so its knob has to be black.
        self.assertIn('input[type="checkbox"]:checked + span > span { background-color: #000', css)

    def test_font_switch(self):
        script = self.share / f"plasma/plasmoids/{THEME}.fonts/contents/ui/switch.sh"
        with tempfile.TemporaryDirectory() as directory:
            bin_dir = Path(directory)
            for command, body in (
                ("kwriteconfig6", 'echo "$@" >> "$XDG_CONFIG_HOME/writes"'),
                ("dbus-send", 'echo "$@" >> "$XDG_CONFIG_HOME/signals"'),
            ):
                path = bin_dir / command
                path.write_text("#!/bin/sh\n" + body + "\n")
                path.chmod(0o755)
            env = dict(self.env, PATH=directory + os.pathsep + os.environ["PATH"],
                       XDG_CONFIG_HOME=directory)
            for mode, font in (("readable", "Noto Sans,10"), ("pixel", "DepartureMono Nerd Font,8.25")):
                subprocess.run(["bash", script, mode], env=env, check=True)
                writes = (bin_dir / "writes").read_text().splitlines()
                self.assertEqual(len(writes), 5)
                self.assertTrue(all(font + "," in line and "--key fixed" not in line for line in writes))
                (bin_dir / "writes").unlink()
            self.assertEqual((bin_dir / "signals").read_text().count("refreshFonts"), 2)

    def test_qml(self):
        # Run against the generated packages, where the shared components are in place.
        runner = shutil.which("qmltestrunner", path=os.environ["PATH"] + ":/usr/lib/qt6/bin:/usr/lib64/qt6/bin")
        if not runner:
            self.skipTest("qmltestrunner is not installed")
        directory = self.share / "plasma/qml tests"
        directory.mkdir()
        for test in (ROOT / "tests").glob("tst_*.qml"):
            shutil.copy(test, directory)
        result = subprocess.run([runner, "-input", directory], capture_output=True, text=True, check=False,
                                env=dict(self.env, QT_QPA_PLATFORM="offscreen"), timeout=60)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_layout(self):
        options = json.loads(self.layout.read_text().split("var options = ")[1].split(";\n")[0])
        self.assertEqual(options["weather"]["placeDisplayName"], 'A "quoted" city')
        self.assertFalse(options["music"] or options["visualizer"] or options["live"])
        self.assertIn("%20", options["wallpaper"])
        subprocess.run(["node", ROOT / "tests/layout.js", self.layout], check=True)

    def test_unknown_step(self):
        result = subprocess.run([sys.executable, self.src / "gen.py", "typo"], env=self.env, capture_output=True, check=False)
        self.assertEqual(result.returncode, 2)

    def test_restore(self):
        # Only mock session commands. Bash still copies and restores real temporary files.
        tools = self.home / "bin"
        tools.mkdir()
        for name, body in {
            "systemctl": 'echo "$*" >> "$HOME/actions"',
            "dbus-send": "exit 0",
            "kwriteconfig6": 'touch "$XDG_CONFIG_HOME/kwinrc"',
            "plasma-apply-lookandfeel": (
                'mkdir -p "$XDG_CONFIG_HOME/kdedefaults"\n'
                'echo org.monowitch.desktop > "$XDG_CONFIG_HOME/kdedefaults/package"\n'
                f'echo "LookAndFeelPackage={THEME}" > "$XDG_CONFIG_HOME/kdeglobals"\n'
                'case "$*" in *--resetLayout*) ;; *) exit 0 ;; esac\n'
                'printf "[Containments][1]\\nplugin=org.kde.panel\\nlocation=3\\nmwScreen=0\\n'
                '[Containments][2]\\nplugin=org.kde.panel\\nlocation=4\\nmwScreen=0\\n" > '
                '"$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc"'
            ),
        }.items():
            path = tools / name
            path.write_text("#!/bin/sh\n" + body + "\n")
            path.chmod(0o755)
        env = dict(self.env, PATH=str(tools) + os.pathsep + self.env["PATH"])
        original = self.rc.read_bytes()
        settings = self.config / "kdeglobals"
        settings.write_text("original")
        package = self.config / "kdedefaults/package"
        package.parent.mkdir()
        package.write_text("original package")
        result = subprocess.run(["bash", self.src / "apply.sh"], env=env, capture_output=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.state / "monowitch/backups").exists())
        subprocess.run(["bash", self.src / "apply.sh", "--layout"], env=env, check=True)
        self.assertTrue((self.config / "kwinrc").exists())
        self.assertIn(THEME, settings.read_text())
        # A second apply must keep the pre-theme snapshot as the restore point.
        subprocess.run(["bash", self.src / "apply.sh", "--layout"], env=env, check=True, capture_output=True)
        subprocess.run(["bash", self.src / "revert.sh"], env=env, check=True)
        self.assertEqual(package.read_text(), "original package")
        self.assertEqual(self.rc.read_bytes(), original)
        self.assertEqual(settings.read_text(), "original")
        self.assertFalse((self.config / "kwinrc").exists())
        self.assertEqual((self.state / "monowitch/backups/latest").parent.stat().st_mode & 0o077, 0)

        subprocess.run(["bash", self.src / "apply.sh", "--appearance"], env=env, check=True)
        self.assertEqual(self.rc.read_bytes(), original)
        self.assertFalse((self.config / "kwinrc").exists())
        self.assertIn(THEME, settings.read_text())
        subprocess.run(["bash", self.src / "revert.sh"], env=env, check=True)
        (tools / "kwriteconfig6").write_text('#!/bin/sh\n[ "$2" != "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" ]\n')
        failed = subprocess.run(["bash", self.src / "apply.sh", "--layout"], env=env, capture_output=True, check=False)
        self.assertNotEqual(failed.returncode, 0)
        self.assertEqual(self.rc.read_bytes(), original)
        self.assertEqual(settings.read_text(), "original")
        self.assertEqual(package.read_text(), "original package")
        actions = (self.home / "actions").read_text().splitlines()
        self.assertIn(" stop ", actions[-2])
        self.assertIn(" start ", actions[-1])
        self.assertIn("Previous settings restored.", failed.stderr.decode())
        apply = tools / "plasma-apply-lookandfeel"
        apply.write_text(apply.read_text().replace("location=4", "location=3"))
        failed = subprocess.run(["bash", self.src / "apply.sh", "--layout"], env=env, capture_output=True, check=False)
        self.assertIn("Expected a top panel and dock", failed.stderr.decode())
        self.assertEqual(self.rc.read_bytes(), original)
        self.assertEqual(package.read_text(), "original package")
