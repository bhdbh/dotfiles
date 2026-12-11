#!/bin/sh
set -eu
# sway-outputs.service signals READY only after publishing primary-output.
primary_file="${XDG_RUNTIME_DIR:?}/sway-outputs/primary-output"
[ -S "${SWAYSOCK:?}" ] && [ -s "$primary_file" ] || exit 1
config=${XDG_CONFIG_HOME:-$HOME/.config}/quickshell
keymap_fix=${XDG_DATA_HOME:-$HOME/.local/share}/quickshell/qt-wayland-keymap-fix.so
if [ -r "$keymap_fix" ] && sha256sum --check --status "$config/vendor/qt-wayland/keymap-fd.sha256"; then
    export LD_PRELOAD="$keymap_fix${LD_PRELOAD:+:$LD_PRELOAD}"
fi
exec /usr/bin/quickshell --path "$config" --no-duplicate
