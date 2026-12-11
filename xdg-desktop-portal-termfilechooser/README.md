# Seletor de arquivos no terminal

O [xdg-desktop-portal-termfilechooser](https://github.com/hunkyburrito/xdg-desktop-portal-termfilechooser)
usa o Yazi no Foot para abrir e salvar arquivos, selecionar vários arquivos e
escolher pastas. A configuração de `xdg-desktop-portal/portals.conf` encaminha
`FileChooser` para `termfilechooser`; captura de tela e compartilhamento usam
`wlr`, os demais diálogos usam `gtk` e o portal de segredos usa `oo7`.

Instalação no Fedora, como usuário da sessão Sway:

```sh
bash scripts/setup-filechooser.sh
```

O script requer Yazi, Foot, Python com venv/pip, compilador C, pkg-config e
`systemd-devel`, já disponíveis neste setup. Compila o commit
`ed89c164c28f353d636a8ac68c7e35ce37f882bd` (1.5.0) com inih r62 estático;
verifica os arquivos baixados com SHA-256. Meson, Ninja e inih ficam em
`~/.cache/termfilechooser-build`. O executável é instalado em
`~/.local/libexec`, e as definições do portal e do D-Bus em `~/.local/share`.
O xdg-desktop-portal 1.22.1 do Fedora descobre essas definições por usuário.

A unidade de usuário é vinculada em `~/.config/systemd/user`, sem precisar de
`sudo` ou de habilitação manual: o D-Bus ativa o serviço quando necessário.
`sway/config.d/90-session.conf` chama a entrada central, que importa o ambiente
do compositor e inicia `sway-session.service`. Esse monitor mantém `graphical-session.target` ativo,
exigido pelo portal principal do Fedora, e encerra junto com o IPC do Sway.
Isso também permite encerrar os portais quando a sessão gráfica termina.

Para reaplicar sem compilar: `bash scripts/setup-filechooser.sh --skip-build`.
Para instalar também os temas Zinc: `bash scripts/setup-tui.sh`.

Aplicativos que usam o portal passam a abrir o Yazi. Nos que ainda exibirem um
diálogo próprio, a [documentação de compatibilidade do projeto](https://github.com/hunkyburrito/xdg-desktop-portal-termfilechooser/blob/main/Compatibility.md)
descreve os ajustes. No Firefox, por exemplo,
`widget.use-xdg-desktop-portal.file-picker = 1` em `about:config` força o portal.
Reinicie o aplicativo depois de mudar essa opção.

Logs:

```sh
journalctl --user -u xdg-desktop-portal-termfilechooser.service -b
journalctl --user -u xdg-desktop-portal.service -b
```

## Build separado

`bash scripts/build-filechooser.sh` compila no cache sem instalar o portal.
`bash scripts/setup-filechooser.sh --from-build --no-activate` instala o build
existente sem recompilar, iniciar portais ou recarregar o manager. O comando de
instalação usa `meson install --no-rebuild` e independe de Ninja no PATH da sessão.
`--skip-build` continua reaplicando a configuração do portal já instalado.
