"""Exercise a clean checkout without touching a desktop session."""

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
        cls.layout = cls.share / f"plasma/look-and-feel/{THEME}/contents/layouts/org.kde.plasma.desktop-layout.js"

    def test_packages(self):
        packages = list((self.share / "plasma/plasmoids").iterdir())
        self.assertEqual(len(packages), 6)
        for package in packages:
            data = json.loads((package / "metadata.json").read_text())
            self.assertEqual(data["KPlugin"]["Id"], package.name)
            self.assertTrue((package / "contents/ui/main.qml").is_file())
        for svg in self.share.rglob("*.svgz"):
            ET.fromstring(gzip.decompress(svg.read_bytes()))
        self.assertTrue((self.share / "icons/MonoWitch/scalable/apps/monowitch-start.svg").is_file())
        with Image.open(self.share / "wallpapers/MonoWitch/contents/images/3840x2160.png") as wall:
            self.assertEqual(wall.size, (3840, 2160))

    def test_metadata(self):
        categories = {"Date and Time", "Environment and Weather", "Multimedia", "Windows and Tasks"}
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
        theme = json.loads((self.share / "plasma/desktoptheme/MonoWitch/metadata.json").read_text())
        self.assertEqual(theme["X-Plasma-API"], "5.0")
        laf = self.share / f"plasma/look-and-feel/{THEME}/contents"
        for name in ("defaults", "layouts/org.kde.plasma.desktop-layout.js", "splash/Splash.qml",
                     "previews/preview.png", "previews/fullscreenpreview.jpg"):
            self.assertTrue((laf / name).is_file(), name)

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
            "qdbus6": "exit 0",
            "kwriteconfig6": 'touch "$XDG_CONFIG_HOME/kwinrc"',
            "plasma-apply-lookandfeel": (
                'echo changed > "$XDG_CONFIG_HOME/kdeglobals"\n'
                'printf "[Containments][1]\\nplugin=org.kde.panel\\nmwScreen=0\\n" > '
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
        result = subprocess.run(["bash", self.src / "apply.sh"], env=env, capture_output=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.state.exists())
        subprocess.run(["bash", self.src / "apply.sh", "--layout"], env=env, check=True)
        self.assertTrue((self.config / "kwinrc").exists())
        self.assertEqual(settings.read_text(), "changed\n")
        subprocess.run(["bash", self.src / "revert.sh"], env=env, check=True)
        self.assertEqual(self.rc.read_bytes(), original)
        self.assertEqual(settings.read_text(), "original")
        self.assertFalse((self.config / "kwinrc").exists())
        self.assertEqual((self.state / "monowitch/backups/latest").parent.stat().st_mode & 0o077, 0)

        (tools / "kwriteconfig6").write_text('#!/bin/sh\n[ "$2" != "$XDG_CONFIG_HOME/plasma-org.kde.plasma.desktop-appletsrc" ]\n')
        failed = subprocess.run(["bash", self.src / "apply.sh", "--layout"], env=env, capture_output=True, check=False)
        self.assertNotEqual(failed.returncode, 0)
        actions = (self.home / "actions").read_text().splitlines()
        self.assertIn(" stop ", actions[-2])
        self.assertIn(" start ", actions[-1])
