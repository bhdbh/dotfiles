# WirePlumber no Fedora

A placa `acp6x` é um dispositivo vinculado no ALSA UCM deste notebook. A placa
HDA já usa sua entrada digital no perfil Mic1. O fragmento `53-skip-linked-acp-card.conf`
evita tentar cadastrar a placa vinculada como uma segunda placa independente.

## Volume do Headset 2.0

O perfil ALSA fixa o mixer USB em 0 dB na saída estéreo. O fragmento
`54-headset-volume.conf` aplica o ganho e o mute no PipeWire. A curva
mantém os passos de 2,25 dB entre 2% e 16% e suaviza as transições em
ambos os canais durante a reprodução.

A partir da raiz dos dotfiles, vincule o perfil, o caminho do mixer e o
fragmento do WirePlumber.

```sh
config_home="${XDG_CONFIG_HOME:-$HOME/.config}"
acp="$config_home/alsa-card-profile"
wp="$config_home/wireplumber/wireplumber.conf.d"
mkdir -p "$acp/profile-sets" "$acp/paths/headset" "$wp"
ln -s "$PWD/wireplumber/alsa-card-profile/profile-sets/headset-fixed-volume.conf" "$acp/profile-sets/"
ln -s "$PWD/wireplumber/alsa-card-profile/paths/headset/analog-output.conf" "$acp/paths/headset/"
ln -s "$PWD/wireplumber/wireplumber.conf.d/54-headset-volume.conf" "$wp/"
systemctl --user restart wireplumber.service
```

## Volume do alto-falante interno

O perfil UCM mantém o mixer do alto-falante do Acer A315-24P em 0 dB.
O fragmento `55-speaker-volume.conf` suaviza as transições no PipeWire
e conserva o ganho cúbico do controle de volume. Ele reproduz o piso de
ganho do mixer anterior, cerca de −65,6 dB abaixo de 9%. Em 0%, a saída
fica em silêncio.

Na raiz dos dotfiles, prepare o diretório UCM usado pelo serviço de usuário.
Os demais arquivos UCM são vínculos para os arquivos distribuídos pelo Fedora.

```sh
config_home="${XDG_CONFIG_HOME:-$HOME/.config}"
stock=/usr/share/alsa/ucm2
ucm="$config_home/wireplumber/ucm2"
wp="$config_home/wireplumber/wireplumber.conf.d"
service="$config_home/systemd/user/wireplumber.service.d"
mkdir -p "$ucm/HDA" "$wp" "$service"
for file in "$stock"/* "$stock/HDA"/*; do
    relative=${file#"$stock"/}
    case "$relative" in HDA|HDA/HiFi-spk.conf) continue ;; esac
    ln -s "$file" "$ucm/$relative"
done
ln -s "$PWD/wireplumber/alsa-ucm/HiFi-spk.conf" "$ucm/HDA/HiFi-spk.conf"
ln -s "$PWD/wireplumber/system/55-speaker-ucm.conf" "$service/"
ln -s "$PWD/wireplumber/wireplumber.conf.d/55-speaker-volume.conf" "$wp/"
systemctl --user daemon-reload
systemctl --user restart wireplumber.service
```

## Ajuste MIDI no BlueZ

No PipeWire 1.6.11, o enumerador MIDI usa uma conexão D-Bus compartilhada
para registrar `/midi` no BlueZ. Ao parar o enumerador, a conexão ainda existe e
o BlueZ conserva o registro. O patch abre uma conexão por enumerador e a fecha
ao encerrar. Os demais plugins e codecs são carregados do Fedora.

O build usa Meson, Ninja, patchelf e os pacotes de desenvolvimento GLib, D-Bus, BlueZ,
libusb, SBC, LC3 e ModemManager. Execute `bash scripts/build-wireplumber-bluez-fix.sh`.
Para ativar no usuário, vincule `scripts/run-wireplumber.sh` deste diretório a
`~/.config/wireplumber/run-wireplumber.sh` e `system/50-bluez-midi.conf` a
`~/.config/systemd/user/wireplumber.service.d/50-bluez-midi.conf`. Os fragmentos
`wireplumber.conf.d/` ficam em `~/.config/wireplumber/wireplumber.conf.d/`.
Depois recarregue as unidades do usuário e reinicie apenas `wireplumber.service`.

O módulo local é selecionado somente para a compilação original do Fedora
identificada pelo SHA-256. Uma atualização que troque esse módulo passa a usar
o plugin distribuído pelo sistema.
