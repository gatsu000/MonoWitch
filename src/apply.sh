#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Apply Mono Witch. Back up the current session before changing any settings.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
source "$here/session.sh"

[[ $# == 1 && $1 == --layout ]] || fail "Usage: src/apply.sh --layout (replaces panels and desktop widgets)"
check_session plasma-apply-lookandfeel
theme=org.monowitch.desktop
layout="$share/plasma/look-and-feel/$theme/contents/layouts/org.kde.plasma.desktop-layout.js"
wall="$share/wallpapers/MonoWitch/contents/images/3840x2160.png"
[[ -s $layout && -s $wall ]] || fail "Run python3 src/gen.py first."
snapshot
# Applying twice must not turn Mono Witch itself into the state that revert.sh restores.
if [[ ! -s $backups/latest ]] || ! grep -Fxq "LookAndFeelPackage=$theme" "$config/kdeglobals"; then
    printf '%s\n' "$snapshot_dir" > "$backups/.latest-$$"
    mv -- "$backups/.latest-$$" "$backups/latest"
fi

kw() { kwriteconfig6 --file "$1" --group "$2" --key "$3" "$4"; }
if command -v fc-match >/dev/null && [[ $(fc-match -f '%{family}' "DepartureMono Nerd Font") == *"DepartureMono Nerd Font"* ]]; then
    FS="DepartureMono Nerd Font,8.25,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    FM="DepartureMono Nerd Font Mono,8.25,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
    for k in font menuFont toolBarFont smallestReadableFont; do
        kw kdeglobals General "$k" "$FS"
    done
    kw kdeglobals General fixed "$FM"
    kw kdeglobals WM activeFont "$FS"
fi
kw kwinrc org.kde.kdecoration2 ButtonsOnLeft ""
kw kwinrc org.kde.kdecoration2 ButtonsOnRight "IAX"
kw kwinrc org.kde.kdecoration2 BorderSize Tiny
kw konsolerc "Desktop Entry" DefaultProfile MonoWitch.profile
url=$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).as_uri())' "$wall")
kwriteconfig6 --file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image "$url"

plasma-apply-lookandfeel -a "$theme" --resetLayout
# Every panel created by layout.js carries its screen index in "mwScreen".
# plasmashell rewrites lastScreen on exit, so set it while the shell is stopped.
A="$config/plasma-org.kde.plasma.desktop-appletsrc"
for ((i=0; i<40; i++)); do
    if grep -q '^mwScreen=' "$A" 2>/dev/null; then break; fi
    sleep 0.25
done
stop_shell
python3 - "$A" <<'PY'
import re, subprocess, sys
txt = open(sys.argv[1]).read()
# body = lines up to the next group header (blank lines included)
for cid, body in re.findall(r"^\[Containments\]\[(\d+)\]\n((?:[^\[\n].*\n|\n)*)", txt, re.M):
    m = re.search(r"^mwScreen=(\d+)$", body, re.M)
    if m and re.search(r"^plugin=org\.kde\.panel$", body, re.M):
        subprocess.run(["kwriteconfig6", "--file", sys.argv[1], "--group", "Containments",
                        "--group", cid, "--key", "lastScreen", m.group(1)], check=True)
PY
start_shell
reload_kwin
echo "Mono Witch applied. Restore the previous layout with src/revert.sh."
