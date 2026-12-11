#!/usr/bin/env bash
# Install terminal/web fallback fonts for the current user, without sudo.
set -euo pipefail

if (( EUID == 0 )); then
    printf 'Execute como seu usuário: bash %s\n' "$0" >&2
    exit 1
fi

for command in curl tar sha256sum dnf rpm rpmkeys rpm2cpio cpio fc-list fc-cache; do
    command -v "$command" >/dev/null || {
        printf 'Comando necessário não encontrado: %s\n' "$command" >&2
        exit 1
    }
done

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
config_dir=${XDG_CONFIG_HOME:-$HOME/.config}
backup_suffix=$(date +%Y%m%d-%H%M%S)-$$
source "$repo/scripts/lib/setup.sh"
font_dir=${XDG_DATA_HOME:-$HOME/.local/share}/fonts/dotfiles-fallbacks
work_dir=$(mktemp -d -t dotfiles-fonts.XXXXXXXX)
trap 'rm -rf -- "$work_dir"' EXIT
mkdir -p -- "$font_dir"

list_families() {
    fc-list --format '%{family}\n' | tr ',' '\n' | sort -u
}

has_family() {
    grep -Fxq -- "$1" <<< "$installed_families"
}

installed_families=$(list_families)

# Official Nerd Fonts symbols: preserve Red Hat Mono and supply missing icons.
nerd_version=3.5.1
nerd_checksum=01172f37db8543edb102e5cb5c64101c9f4686630804d49b419aa07b23a69996
nerd_dir=$font_dir/nerd-symbols
if [[ ! -f $nerd_dir/SymbolsNerdFontMono-Regular.ttf \
    || ! -f $nerd_dir/SymbolsNerdFont-Regular.ttf \
    || $(cat "$nerd_dir/version" 2>/dev/null || true) != "$nerd_version" ]]; then
    archive=$work_dir/NerdFontsSymbolsOnly.tar.xz
    curl --fail --location --silent --show-error --retry 3 \
        "https://github.com/ryanoasis/nerd-fonts/releases/download/v$nerd_version/NerdFontsSymbolsOnly.tar.xz" \
        --output "$archive"
    printf '%s  %s\n' "$nerd_checksum" "$archive" | sha256sum --check --status
    mkdir -p -- "$work_dir/nerd" "$nerd_dir"
    tar --extract --xz --file "$archive" --directory "$work_dir/nerd" --no-same-owner
    install -m 644 "$work_dir/nerd/SymbolsNerdFontMono-Regular.ttf" "$nerd_dir/"
    install -m 644 "$work_dir/nerd/SymbolsNerdFont-Regular.ttf" "$nerd_dir/"
    install -m 644 "$work_dir/nerd/LICENSE" "$nerd_dir/"
    printf '%s\n' "$nerd_version" > "$nerd_dir/version"
fi

# Binaries and OFL from Microsoft's Mixed Reality Periodic Table assets.
selawik_revision=b6c0d2c3040d63caee3b9bf2a256d3267c7a9bfb
selawik_dir=$font_dir/selawik
if ! has_family Selawik || [[ -d $selawik_dir && ! -f $selawik_dir/installed-from ]]; then
    mkdir -p -- "$work_dir/selawik"
    (
        cd -- "$work_dir/selawik"
        selawik_url="https://raw.githubusercontent.com/microsoft/MRDL_Unity_PeriodicTable/$selawik_revision/Assets/MRDL_PeriodicTable/Fonts"
        cat > SHA256SUMS <<'EOF'
77b7c2506d4efb22e09c8ccf10159f4956eab3ef7c007fef95de136bcf45300c  LICENSE.txt
e9d98518d8ac2817782a9a382430463a2e0793ea68350b695bb727d9a830ee1c  selawk.ttf
f0db5e174a90e0956ad7d2844bdca1d5e6da92ec65b2c04e57ba9b180668c904  selawkb.ttf
8e19d073091a1e869b5b0d48b925e605c0a4c6ece7df7b22a364fb065314c4c5  selawkl.ttf
0a9e9d0549a10f24bef9b3a29e06fe6e0b5c21e7a784c503b048a307841a7783  selawksb.ttf
8620960344f12093482cded984a1aafa5a57d24cbf7e9299da125ccf0e9d4102  selawksl.ttf
EOF
        while read -r _ file; do
            curl --fail --location --silent --show-error --retry 3 \
                "$selawik_url/$file" --output "$file"
        done < SHA256SUMS
        sha256sum --check --status SHA256SUMS
        install -d -- "$selawik_dir"
        install -m 644 -- LICENSE.txt ./*.ttf "$selawik_dir/"
        printf '%s\n' "$selawik_revision" > "$selawik_dir/installed-from"
    )
fi

# Download Fedora font packages and extract only fonts/licenses into user data.
# Existing families (including Noto Color Emoji) are reused.
font_specs=(
    'google-roboto-fonts|Roboto'
    'google-roboto-condensed-fonts|Roboto Condensed'
    'google-roboto-mono-fonts|Roboto Mono'
    'google-roboto-slab-fonts|Roboto Slab'
    'rsms-inter-fonts|Inter'
    'open-sans-fonts|Open Sans'
    'lato-fonts|Lato'
    'julietaula-montserrat-fonts|Montserrat'
    'adobe-source-sans-pro-fonts|Source Sans 3'
    'urw-base35-nimbus-sans-fonts|Nimbus Sans'
    'liberation-sans-fonts|Liberation Sans'
    'liberation-serif-fonts|Liberation Serif'
    'liberation-mono-fonts|Liberation Mono'
    'google-carlito-fonts|Carlito'
    'google-crosextra-caladea-fonts|Caladea'
    'wine-tahoma-winefonts|Tahoma'
    'cascadia-mono-fonts|Cascadia Mono'
    'google-noto-sans-vf-fonts|Noto Sans'
    'google-noto-serif-vf-fonts|Noto Serif'
    'google-noto-sans-mono-vf-fonts|Noto Sans Mono'
    'google-noto-color-emoji-fonts|Noto Color Emoji'
    'dejavu-sans-fonts|DejaVu Sans'
    'dejavu-serif-fonts|DejaVu Serif'
    'dejavu-sans-mono-fonts|DejaVu Sans Mono'
    'google-noto-sans-symbols-vf-fonts|Noto Sans Symbols'
    'google-noto-sans-symbols-2-fonts|Noto Sans Symbols 2'
    'google-noto-sans-math-fonts|Noto Sans Math'
    'google-noto-music-fonts|Noto Music'
    'gdouros-symbola-fonts|Symbola'
    'google-noto-sans-cjk-vf-fonts|Noto Sans CJK JP'
    'google-noto-sans-mono-cjk-vf-fonts|Noto Sans Mono CJK JP'
    'google-noto-sans-arabic-vf-fonts|Noto Sans Arabic'
    'google-noto-sans-hebrew-vf-fonts|Noto Sans Hebrew'
    'google-noto-sans-devanagari-vf-fonts|Noto Sans Devanagari'
    'google-noto-sans-bengali-vf-fonts|Noto Sans Bengali'
    'google-noto-sans-tamil-vf-fonts|Noto Sans Tamil'
    'google-noto-sans-telugu-vf-fonts|Noto Sans Telugu'
    'google-noto-sans-kannada-vf-fonts|Noto Sans Kannada'
    'google-noto-sans-malayalam-vf-fonts|Noto Sans Malayalam'
    'google-noto-sans-gujarati-vf-fonts|Noto Sans Gujarati'
    'google-noto-sans-gurmukhi-vf-fonts|Noto Sans Gurmukhi'
    'google-noto-sans-sinhala-vf-fonts|Noto Sans Sinhala'
    'google-noto-sans-thai-vf-fonts|Noto Sans Thai'
    'google-noto-sans-khmer-vf-fonts|Noto Sans Khmer'
    'google-noto-sans-lao-vf-fonts|Noto Sans Lao'
    'google-noto-sans-myanmar-vf-fonts|Noto Sans Myanmar'
    'google-noto-sans-ethiopic-vf-fonts|Noto Sans Ethiopic'
    'google-noto-sans-armenian-vf-fonts|Noto Sans Armenian'
    'google-noto-sans-georgian-vf-fonts|Noto Sans Georgian'
    'google-noto-nastaliq-urdu-vf-fonts|Noto Nastaliq Urdu'
    'google-noto-serif-tibetan-vf-fonts|Noto Serif Tibetan'
    'google-noto-sans-mongolian-fonts|Noto Sans Mongolian'
    'google-noto-sans-cherokee-vf-fonts|Noto Sans Cherokee'
    'google-noto-sans-canadian-aboriginal-vf-fonts|Noto Sans Canadian Aboriginal'
    'google-noto-sans-tifinagh-fonts|Noto Sans Tifinagh'
    'google-noto-sans-yi-fonts|Noto Sans Yi'
    'google-noto-sans-vai-fonts|Noto Sans Vai'
    'google-noto-sans-adlam-vf-fonts|Noto Sans Adlam'
    'google-noto-sans-nko-fonts|Noto Sans NKo'
    'google-noto-sans-runic-fonts|Noto Sans Runic'
    'google-noto-sans-gothic-fonts|Noto Sans Gothic'
    'google-noto-sans-deseret-fonts|Noto Sans Deseret'
    'google-noto-sans-ugaritic-fonts|Noto Sans Ugaritic'
)
packages=()
for spec in "${font_specs[@]}"; do
    package=${spec%%|*}
    family=${spec#*|}
    if ! has_family "$family"; then
        packages+=("$package")
    fi
done

if (( ${#packages[@]} )); then
    mkdir -p -- "$work_dir/rpms"
    dnf download --destdir "$work_dir/rpms" "${packages[@]}"
    for archive in "$work_dir/rpms/"*.rpm; do
        rpmkeys --checksig "$archive"
        package=$(rpm -qp --queryformat '%{NAME}' "$archive")
        unpack_dir=$work_dir/$package
        target_dir=$font_dir/$package
        mkdir -p -- "$unpack_dir" "$target_dir/fonts" "$target_dir/licenses"
        (
            cd -- "$unpack_dir"
            rpm2cpio "$archive" | cpio --extract --make-directories --quiet --no-absolute-filenames \
                './usr/share/fonts/*' './usr/share/wine/fonts/*' './usr/share/licenses/*'
        )
        while IFS= read -r -d '' font_file; do
            install -m 644 "$font_file" "$target_dir/fonts/"
        done < <(find "$unpack_dir/usr/share" -type f \
            \( -iname '*.ttf' -o -iname '*.otf' -o -iname '*.ttc' \) -print0)
        if [[ -d $unpack_dir/usr/share/licenses ]]; then
            cp -a -- "$unpack_dir/usr/share/licenses/." "$target_dir/licenses/"
        fi
        rpm -qp --queryformat '%{NAME}-%{VERSION}-%{RELEASE}\n' "$archive" > "$target_dir/installed-from"
    done
fi

fc-cache -f "$font_dir"
installed_families=$(list_families)
for spec in 'Selawik' 'Symbols Nerd Font Mono' 'Symbols Nerd Font' "${font_specs[@]}"; do
    family=${spec#*|}
    if ! has_family "$family"; then
        printf 'Fonte não encontrada após a instalação: %s\n' "$family" >&2
        exit 1
    fi
done

link_file "$repo/fontconfig/conf.d/61-web-compat.conf" "$config_dir/fontconfig/conf.d/61-web-compat.conf"
printf 'Fontes web, emojis, símbolos e cobertura multilíngue disponíveis para o usuário.\n'
