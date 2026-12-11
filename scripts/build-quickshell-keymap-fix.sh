#!/usr/bin/env bash
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
source_dir=$repo/quickshell/vendor/qt-wayland
destination=${XDG_DATA_HOME:-$HOME/.local/share}/quickshell

if ! sha256sum --check --status "$source_dir/keymap-fd.sha256"; then
    printf 'O Qt Wayland instalado não corresponde ao build com vazamento conhecido.\n' >&2
    exit 1
fi

mkdir -p -- "$destination"
artifact=$(mktemp "$destination/.qt-wayland-keymap-fix.XXXXXX")
trap 'rm -f -- "$artifact"' EXIT
"${CC:-cc}" -O2 -Wall -Wextra -Werror -fPIC -shared -fstack-protector-strong \
    -D_FORTIFY_SOURCE=3 -Wl,-z,relro,-z,now -Wl,--no-undefined \
    -o "$artifact" "$source_dir/keymap-fd.c" -ldl
chmod 0644 "$artifact"
mv -Tf -- "$artifact" "$destination/qt-wayland-keymap-fix.so"
