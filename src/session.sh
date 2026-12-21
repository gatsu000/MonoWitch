# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Shared by apply.sh and revert.sh. Each snapshot belongs to one user.
set -euo pipefail
config=${XDG_CONFIG_HOME:-"$HOME/.config"}
share=${XDG_DATA_HOME:-"$HOME/.local/share"}
backups=${XDG_STATE_HOME:-"$HOME/.local/state"}/monowitch/backups
service=plasma-plasmashell.service
files=(kdeglobals kwinrc konsolerc kscreenlockerrc plasmarc plasmashellrc
       plasma-org.kde.plasma.desktop-appletsrc kcminputrc ksplashrc kglobalshortcutsrc
       gtk-3.0/settings.ini gtk-4.0/settings.ini)

fail() { echo "$*" >&2; exit 1; }

check_session() {
    [[ $EUID != 0 ]] || fail "Run as your desktop user."
    [[ $config = /* && $share = /* && $backups = /* ]] || fail "XDG paths must be absolute."
    for tool in systemctl kwriteconfig6 dbus-send python3 "$@"; do
        command -v "$tool" >/dev/null || fail "Missing command: $tool"
    done
    systemctl --user is-active --quiet "$service" || fail "Start a Plasma 6 session with systemd first."
    for file in "${files[@]}"; do
        [[ ! -L "$config/$file" ]] || fail "Refusing to overwrite symlink: $file"
    done
}

snapshot() {
    local file dir
    mkdir -p -m 700 "$backups"
    dir=$(mktemp -d "$backups/$(date +%Y%m%d-%H%M%S)-XXXXXXXX")
    for file in "${files[@]}"; do
        if [[ -f "$config/$file" ]]; then
            mkdir -p "$dir/$(dirname "$file")"
            cp -p -- "$config/$file" "$dir/$file"
        else
            printf '%s\n' "$file" >> "$dir/absent"
        fi
    done
    touch "$dir/complete"
    printf 'Config snapshot: %s\n' "$dir"
    snapshot_dir=$dir
}

reload_kwin() {
    dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure || true
}

start_shell() {
    systemctl --user start "$service"
    trap - EXIT
}

stop_shell() {
    trap start_shell EXIT
    systemctl --user stop "$service"
}
