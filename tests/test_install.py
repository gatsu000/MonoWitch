# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise upgrades, failed builds and uninstall in a private XDG tree."""
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="mono witch ")
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.src = self.home / "src"
        shutil.copytree(ROOT / "src", self.src, ignore=shutil.ignore_patterns("__pycache__"))
        self.data = self.home / "data"
        self.env = dict(os.environ, HOME=str(self.home), XDG_DATA_HOME=str(self.data),
                        XDG_CONFIG_HOME=str(self.home / "config"), XDG_STATE_HOME=str(self.home / "state"),
                        XDG_DATA_DIRS=str(self.home / "empty"), DBUS_SESSION_BUS_ADDRESS="unix:path=/dev/null")
        self.colors = self.data / "color-schemes/MonoWitch.colors"

    def gen(self, *args, ok=True):
        result = subprocess.run([sys.executable, self.src / "gen.py", *args], env=self.env,
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_failed_build_keeps_previous_release(self):
        self.gen("colors", "widgets")
        original = self.colors.read_bytes()
        (self.src / "MonoWitch.colors").write_text("new")
        shutil.rmtree(self.src / "plasmoids/fonts")
        self.gen("colors", "widgets", ok=False)
        self.assertEqual(self.colors.read_bytes(), original)
        self.assertTrue((self.data / "plasma/plasmoids/org.monowitch.desktop.fonts/metadata.json").exists())

    def test_uninstall_respects_kde_defaults(self):
        self.gen("colors")
        defaults = self.home / "config/kdedefaults"
        defaults.mkdir(parents=True)
        (defaults / "kdeglobals").write_text("[General]\nColorScheme=MonoWitch\n")
        self.gen("--uninstall", ok=False)
        self.assertTrue(self.colors.exists())

    def test_dry_run_check_and_noop(self):
        self.gen("--dry-run", "colors")
        self.assertFalse(self.data.exists())
        self.assertFalse((self.home / "state").exists())
        self.gen("colors")
        before = self.colors.stat()
        self.gen("colors")
        self.assertEqual(self.colors.stat().st_ino, before.st_ino)
        self.assertEqual(self.colors.stat().st_mtime_ns, before.st_mtime_ns)
        self.gen("--check", "colors")
        self.colors.write_text("mine")
        self.gen("--check", "colors", ok=False)
        self.gen("colors", ok=False)
        self.gen("--uninstall", ok=False)
        self.assertEqual(self.colors.read_text(), "mine")
        self.gen("--replace", "colors")
        backup, = (self.home / "state/monowitch").glob("replaced-*")
        self.assertEqual((backup / self.colors.relative_to("/")).read_text(), "mine")
        self.gen("--check", "colors")

    def test_unknown_files_and_symlinks(self):
        self.gen("colors")
        live = self.data / "wallpapers/MonoWitch-Live/personal.mp4"
        live.parent.mkdir(parents=True)
        live.touch()
        zed = self.home / "config/zed/themes/MonoWitch.json"
        zed.parent.mkdir(parents=True)
        zed.symlink_to(live)
        self.gen("zed", ok=False)
        self.gen("--uninstall")
        self.assertTrue(zed.is_symlink())
        self.assertEqual(live.read_bytes(), b"")

    def test_bad_package_rejected_before_publish(self):
        meta = self.src / "plasmoids/fonts/metadata.json"
        obj = json.loads(meta.read_text())
        obj["KPlugin"]["Id"] = "wrong"
        meta.write_text(json.dumps(obj))
        self.gen("widgets", ok=False)
        self.assertFalse(self.data.exists())

    def test_busy_install_leaves_no_output(self):
        fd = os.open(self.home, os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        self.assertIn("Another Mono Witch operation", self.gen("colors", ok=False))
        self.assertFalse(self.data.exists())

    def test_rollback_after_second_publish_fails(self):
        # Inject a filesystem error after one package was replaced and the second moved aside.
        self.gen("colors", "konsole")
        original = self.colors.read_bytes()
        profile = self.data / "konsole/MonoWitch.profile"
        previous = profile.read_bytes()
        (self.src / "MonoWitch.colors").write_text("changed")
        (self.src / "konsole/MonoWitch.profile").write_text("changed")
        (self.src / "simulate_failure.py").write_text("""
from pathlib import Path
import gen
rename = Path.rename
def fail(self, target):
    if self.name == "new" and target.name == "MonoWitch.profile":
        raise OSError("simulated rename error")
    return rename(self, target)
Path.rename = fail
gen.main()
""")
        result = subprocess.run([sys.executable, self.src / "simulate_failure.py", "colors", "konsole"],
                                env=self.env, text=True, capture_output=True, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("simulated rename error", result.stderr)
        self.assertEqual(self.colors.read_bytes(), original)
        self.assertEqual(profile.read_bytes(), previous)
        self.assertFalse(list(self.data.rglob(".monowitch-*")))
        self.gen("--check", "colors", "konsole")
