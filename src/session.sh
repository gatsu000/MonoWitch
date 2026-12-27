# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Shared by apply.sh and revert.sh. Each snapshot belongs to one user.
set -euo pipefail
config=${XDG_CONFIG_HOME:-"$HOME/.config"}
share=${XDG_DATA_HOME:-"$HOME/.local/share"}
backups=${XDG_STATE_HOME:-"$HOME/.local/state"}/monowitch/backups
service=plasma-plasmashell.service
legacy=(kdeglobals kwinrc konsolerc kscreenlockerrc plasmarc plasmashellrc
        plasma-org.kde.plasma.desktop-appletsrc kcminputrc ksplashrc kglobalshortcutsrc
        gtk-3.0/settings.ini gtk-4.0/settings.ini)
files=("${legacy[@]}" kdedefaults/{package,kdeglobals,kwinrc,kcminputrc,ksplashrc,plasmarc})
stopped=false
rollback=

fail() { echo "$*" >&2; exit 1; }

check_session() {
    local tool file
    [[ $EUID != 0 ]] || fail "Run as your desktop user."
    [[ $config = /* && $share = /* && $backups = /* ]] || fail "XDG paths must be absolute."
    for tool in systemctl flock dbus-send "$@"; do
        command -v "$tool" >/dev/null || fail "Missing command: $tool"
    done
    exec {lock_fd}<"$HOME"
    flock -n "$lock_fd" || fail "Another Mono Witch operation is running."
    systemctl --user is-active --quiet "$service" || fail "Start a Plasma 6 session with systemd first."
    for file in "${files[@]}"; do
        [[ ! -L "$config/$file" && ! -L "$config/${file%%/*}" ]] || fail "Refusing symlink: $file"
        [[ ! -e "$config/$file" || -f "$config/$file" ]] || fail "Expected a file: $file"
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
    printf '2\n' > "$dir/complete"
    printf 'Config snapshot: %s\n' "$dir"
    snapshot_dir=$dir
}

validate_snapshot() {
    local dir=$1 file
    [[ $(dirname -- "$dir") == "$backups" && ! -L $dir && -f $dir/complete &&
       ! -L $dir/complete && ! -L $dir/absent ]] || fail "Invalid snapshot."
    restore_files=("${files[@]}")
    if [[ ! -s $dir/complete ]]; then
        echo "Legacy snapshot. KDE defaults were not recorded and will be left unchanged." >&2
        restore_files=("${legacy[@]}")
    elif [[ $(<"$dir/complete") != 2 ]]; then
        fail "Unsupported snapshot format."
    fi
    for file in "${restore_files[@]}"; do
        [[ ! -L "$dir/$file" && ! -L "$dir/${file%%/*}" ]] || fail "Snapshot contains a symlink: $file"
        [[ -f $dir/$file ]] || grep -Fxq "$file" "$dir/absent" || fail "Incomplete snapshot: $file"
    done
}

restore_files_from() {
    local dir=$1 file
    shift
    for file in "$@"; do
        if [[ -f $dir/$file ]]; then
            mkdir -p "$config/$(dirname "$file")" || return 1
            cp -p --remove-destination -- "$dir/$file" "$config/$file" || return 1
        else
            rm -f -- "$config/$file" || return 1
        fi
    done
}

reload_kwin() {
    dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure || true
    dbus-send --session --type=signal /KDEPlatformTheme org.kde.KDEPlatformTheme.refreshFonts || true
}

stop_shell() {
    systemctl --user stop "$service" || return 1
    stopped=true
}

start_shell() {
    systemctl --user start "$service" || return 1
    stopped=false
}

# On failure, restore the immediate pre-operation state, even on a second apply.
finish_session() {
    local status=$?
    trap - EXIT
    if [[ -n $rollback ]]; then
        echo "Operation failed. Restoring $rollback" >&2
        if { $stopped || stop_shell; } && restore_files_from "$rollback" "${files[@]}"; then
            echo "Previous settings restored." >&2
        else
            echo "Automatic recovery failed. Keep this snapshot: $rollback" >&2
        fi
        status=1
    fi
    if $stopped; then
        start_shell || { echo "Could not start $service" >&2; status=1; }
    fi
    reload_kwin
    exit "$status"
}
