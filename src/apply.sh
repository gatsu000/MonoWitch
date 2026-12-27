#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Apply Mono Witch. Back up the current session before changing any settings.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
source "$here/session.sh"

[[ $# == 1 && ( $1 == --layout || $1 == --appearance ) ]] ||
    fail "Usage: src/apply.sh --appearance | --layout (replaces panels and desktop widgets)"
theme=org.monowitch.desktop
wall="$share/wallpapers/MonoWitch/contents/images/3840x2160.png"
parts=(colors plasma aurorae icons laf)
if [[ $1 == --layout ]]; then
    parts+=(widgets konsole)
fi
python3 "$here/gen.py" --check "${parts[@]}"
check_session plasma-apply-lookandfeel kwriteconfig6 python3
snapshot
save_latest=true
if [[ -s $backups/latest ]] && grep -Fxq "LookAndFeelPackage=$theme" "$config/kdeglobals"; then
    read -r previous < "$backups/latest"
    if (validate_snapshot "$previous") 2>/dev/null; then
        save_latest=false
    fi
fi
trap finish_session EXIT
rollback=$snapshot_dir

apply_layout() {
    local FS FM k url A i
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
    python3 "$here/panels.py" "$A"
    start_shell
}

if [[ $1 == --layout ]]; then
    apply_layout
else
    plasma-apply-lookandfeel -a "$theme"
fi
grep -Fxq "LookAndFeelPackage=$theme" "$config/kdeglobals" || fail "Plasma did not select Mono Witch."
if $save_latest; then
    printf '%s\n' "$snapshot_dir" > "$backups/.latest-$$"
    mv -- "$backups/.latest-$$" "$backups/latest"
fi
rollback=
echo "Mono Witch applied. Restore the previous settings with src/revert.sh."
