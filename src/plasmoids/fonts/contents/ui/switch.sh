#!/usr/bin/env bash
set -euo pipefail

case "${1:-}" in
    readable) font="Noto Sans,10" ;;
    pixel) font="DepartureMono Nerd Font,8.25" ;;
    *) exit 2 ;;
esac
spec="$font,-1,5,400,0,0,0,0,0,0,0,0,0,0,1"
for key in font menuFont toolBarFont smallestReadableFont; do
    kwriteconfig6 --file kdeglobals --group General --key "$key" "$spec"
done
kwriteconfig6 --file kdeglobals --group WM --key activeFont "$spec"
dbus-send --session --type=signal /KDEPlatformTheme org.kde.KDEPlatformTheme.refreshFonts
