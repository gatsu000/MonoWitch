#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Mono Witch contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# Restore the KDE config that existed before Mono Witch.
set -euo pipefail
source "$(dirname -- "$0")/session.sh"
[[ $# -le 1 ]] || fail "Usage: src/revert.sh [snapshot-directory]"
check_session
if [[ $# == 1 ]]; then
    saved=$1
else
    [[ -s $backups/latest ]] || fail "No Mono Witch snapshot found."
    read -r saved < "$backups/latest"
fi
[[ $(dirname -- "$saved") == "$backups" && ! -L $saved && -f $saved/complete ]] || fail "Invalid snapshot."
for file in "${files[@]}"; do
    [[ -f $saved/$file && ! -L $saved/$file ]] || grep -Fxq "$file" "$saved/absent" || fail "Incomplete snapshot: $file"
done
stop_shell
snapshot
for file in "${files[@]}"; do
    if [[ -f $saved/$file ]]; then
        mkdir -p "$config/$(dirname "$file")"
        cp -p -- "$saved/$file" "$config/$file"
    else
        rm -f -- "$config/$file"
    fi
done
start_shell
reload_kwin
echo "Restored $saved. Sign out and back in to reload all settings."
