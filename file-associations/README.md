# Aplicativos padrão

As mesmas escolhas valem no Yazi e no Anyrun:

| Tipo | Aplicativo |
| --- | --- |
| `.txt`, inclusive `.TXT` | Micro |
| Outros textos, código e configurações | VS Code |
| Áudio, vídeo e playlists | mpv |
| Imagens | swayimg |

Para aplicar na raiz dos dotfiles:

```sh
bash scripts/setup-file-associations.sh
```

O script instala Micro, mpv e swayimg pelo DNF se necessário. O VS Code e o Foot
já fazem parte do setup. Ele vincula `yazi/yazi.toml`, instala o lançador do Micro
no Foot e atualiza as associações em `~/.config/mimeapps.list`, preservando
configurações de outros tipos e os handlers HTTP/HTTPS. Arquivos substituídos
recebem backup `.bak.*`.

O Anyrun abre arquivos por `xdg-open`, portanto usa essas associações XDG.
No Yazi, Micro usa o terminal atual e retorna ao explorador ao fechar; os
aplicativos gráficos abrem de forma independente.

`open-text.sh`, instalado como `~/.local/bin/dotfiles-open-text`, verifica a
extensão antes de abrir textos. Isso distingue `.txt` de outros textos
identificados como `text/plain`, como `README`, `.log` e configurações, e também
funciona com arquivos vazios. A entrada oculta `dotfiles-text-editor.desktop`
encaminha os formatos textuais para essa regra; `--terminal` permite ao Yazi
usar o Micro sem abrir outro Foot. Seleções mistas separam `.txt` dos demais
arquivos e abrem cada grupo no editor correspondente.

Os formatos textuais são identificados pela base
[Shared MIME-info](https://specifications.freedesktop.org/shared-mime-info/latest-single/)
instalada, incluindo JSON, XML, YAML e TOML. As associações de imagem e mídia
têm prioridade sobre a herança textual de SVGs e playlists.

`scripts/setup-tui.sh` também aplica estas associações. Reabra o Yazi após
alterar `yazi.toml`. O Anyrun consulta as associações ao abrir arquivos; aplicar
essa configuração não reinicia seu daemon.
