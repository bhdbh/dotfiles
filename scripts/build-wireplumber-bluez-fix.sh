#!/usr/bin/env bash
# Build the patched SPA module without replacing any Fedora files.
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
vendor=$repo/wireplumber/vendor/pipewire-bluez
destination=${XDG_DATA_HOME:-$HOME/.local/share}/wireplumber/spa-0.2/bluez5
version=1.6.11

if ! sha256sum --check --status "$vendor/fedora-plugin.sha256"; then
    printf 'O módulo BlueZ instalado não corresponde ao build validado.\n' >&2
    exit 1
fi

work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
archive=$work/pipewire.tar.gz
curl --fail --location --silent --show-error --retry 2 \
    "https://gitlab.freedesktop.org/pipewire/pipewire/-/archive/$version/pipewire-$version.tar.gz" \
    -o "$archive"
printf '%s  %s\n' f3f70c4af173cc93d05070a9d412efe3ef5889bdf4ac32298e2c0d9ae1350559 "$archive" \
    | sha256sum --check --status
tar -xzf "$archive" -C "$work"
source_dir=$work/pipewire-$version
patch --batch --forward -d "$source_dir" -p1 < "$vendor/midi-registration.patch"
meson setup "$work/build" "$source_dir" --prefix=/usr --libdir=lib64 \
    --buildtype=release -Dauto_features=disabled \
    -Ddbus=enabled -Dlibusb=enabled -Dbluez5=enabled \
    -Dbluez5-backend-hsp-native=enabled -Dbluez5-backend-hfp-native=enabled \
    -Dbluez5-backend-native-mm=enabled -Dbluez5-backend-ofono=enabled \
    -Dbluez5-backend-hsphfpd=enabled -Dbluez5-codec-lc3=enabled \
    -Dc_args='-fstack-protector-strong -fstack-clash-protection -fcf-protection -D_FORTIFY_SOURCE=3' \
    -Dc_link_args='-Wl,-z,relro,-z,now'
ninja -C "$work/build" spa/plugins/bluez5/libspa-bluez5.so

mkdir -p -- "$destination"
artifact=$(mktemp "$destination/.libspa-bluez5.XXXXXX")
trap 'rm -f -- "$artifact"; rm -rf -- "$work"' EXIT
install -m 0644 "$work/build/spa/plugins/bluez5/libspa-bluez5.so" "$artifact"
patchelf --remove-rpath "$artifact"
mv -Tf -- "$artifact" "$destination/libspa-bluez5.so"
