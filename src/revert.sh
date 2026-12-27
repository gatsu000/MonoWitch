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
validate_snapshot "$saved"
trap finish_session EXIT
stop_shell
snapshot
rollback=$snapshot_dir
restore_files_from "$saved" "${restore_files[@]}"
start_shell
rollback=
echo "Restored $saved. Sign out and back in to reload all settings."
