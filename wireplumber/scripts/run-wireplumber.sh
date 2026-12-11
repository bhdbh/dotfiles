#!/bin/sh
set -eu

source_file=$(readlink -f -- "$0")
vendor=$(dirname -- "$source_file")/../vendor/pipewire-bluez
local_plugins=${XDG_DATA_HOME:-$HOME/.local/share}/wireplumber/spa-0.2
if [ -r "$local_plugins/bluez5/libspa-bluez5.so" ] &&
    sha256sum --check --status "$vendor/fedora-plugin.sha256"; then
    export SPA_PLUGIN_DIR="$local_plugins:${SPA_PLUGIN_DIR:-/usr/lib64/spa-0.2}"
fi
exec /usr/bin/wireplumber "$@"
