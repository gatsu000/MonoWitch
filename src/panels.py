# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Assign generated panels to outputs while Plasma Shell is stopped."""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path


def panel_screens(text):
    # Only root containment groups count. Ignore applet and nested config groups.
    panels = {}
    groups = re.split(r"^\[", text, flags=re.MULTILINE)
    for group in groups:
        header, _, body = group.partition("\n")
        match = re.fullmatch(r"Containments\]\[(\d+)\]", header)
        if not match:
            continue
        values = dict(line.split("=", 1) for line in body.splitlines() if "=" in line)
        if values.get("plugin") == "org.kde.panel" and "mwScreen" in values:
            panels[match[1]] = int(values["mwScreen"]), values.get("location")
    # Plasma::Types::TopEdge = 3, BottomEdge = 4. Validate before the first write.
    expected = Counter((screen, edge) for screen in range(len(panels) // 2) for edge in ("3", "4"))
    if not panels or Counter(panels.values()) != expected:
        raise ValueError("Expected a top panel and dock on each screen. Layout was not applied.")
    return {cid: screen for cid, (screen, _) in panels.items()}


def main(path):
    try:
        panels = panel_screens(path.read_text())
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    for cid, screen in panels.items():
        subprocess.run(["kwriteconfig6", "--file", path, "--group", "Containments",
                        "--group", cid, "--key", "lastScreen", str(screen)], check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
