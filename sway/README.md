Veja [SESSION.md](SESSION.md) para o ciclo unificado, instalação, overflow,
contingência e verificações da arquitetura candidata.

# Sway

## Fontes

Red Hat Text é a fonte padrão do Sway, do GTK e dos aliases `sans-serif` e
`system-ui` do Fontconfig. O Sway usa 10 pt, a interface GTK usa 11 pt e a
preferência de documentos usa 12 pt. Red Hat Mono é a fonte padrão do alias
`monospace`.

Para instalar as fontes e aplicar os links e as preferências da sessão:

```sh
bash scripts/setup-fonts.sh
```

O script instala os pacotes `redhat-text-fonts` e `redhat-mono-fonts` no Fedora
se as famílias ainda não estiverem disponíveis. Também faz backup de
configurações substituídas e recarrega o Sway.
Aplicativos já abertos podem precisar ser reabertos para adotar a nova fonte.

## Cores

`55-colors.conf` substitui as cores padrão das decorações do Sway pela
[paleta Zinc do Tailwind CSS](https://v3.tailwindcss.com/docs/customizing-colors),
com variáveis de `$zinc50` a `$zinc950`, iguais às cores da barra e do wallpaper.

| Estado da janela | Fundo do título | Texto |
| --- | --- | --- |
| Em foco | zinc-50 | zinc-950 |
| Foco inativo ou título de aba ancestral | zinc-800 | zinc-50 |
| Sem foco | zinc-950 | zinc-400 |
| Urgente | zinc-200 | zinc-950 |

Bordas e indicadores de divisão também usam Zinc. Essas cores aparecem quando
há decorações, por exemplo em layouts com abas ou pilhas; `70-windows.conf`
continua mantendo as janelas comuns sem bordas e sem barras de título.
`client.background` é ignorado pelo Sway; o fundo das telas já usa Zinc em
`85-background.conf`.

`swaynag.conf` aplica Zinc aos avisos e erros do Sway, incluindo textos, botões,
bordas e detalhes, com Red Hat Text em 11 pt. O fundo usa zinc-950 e o texto
zinc-50. A linha inferior distingue avisos (zinc-500) de erros (zinc-400).

## Seletor de arquivos e sessão gráfica

`90-session.conf` inicia `start-session.sh`, entrada única que importa o ambiente
do Sway para systemd/D-Bus antes dos consumidores e dos portais. `sway-session.service` acompanha o IPC do compositor
e mantém `graphical-session.target` ativo enquanto ele está aberto. O Fedora
exige esse target para iniciar `xdg-desktop-portal.service`.

O seletor de arquivos usa Yazi no Foot pelo termfilechooser. Instalação e temas
Zinc do Yazi e do btop++: `bash scripts/setup-tui.sh`. Detalhes em
[xdg-desktop-portal-termfilechooser/README.md](../xdg-desktop-portal-termfilechooser/README.md).

## Cursor

O cursor usa Bibata Modern Zinc em 24 px.
Os temas Pixelarticons continuam instalados como alternativas.
`57-cursor.conf` aplica o tema ao Sway e ao XWayland; GTK e Quickshell recebem
as mesmas preferências.

Instalação e reaplicação: `bash scripts/setup-cursor.sh`.
Os detalhes estão em [cursors/README.md](../cursors/README.md).

## Atalhos

Os controles de criação e atalhos numéricos usam 1 a 9. Win+0 e Win+Shift+0 são
desativados. A migração de monitores preserva workspaces excedentes; Win+Tab e
Win+Shift+Tab percorrem todos os workspaces da saída, inclusive 10 ou maiores.

`60-hotkeys.conf` ativa as funções especiais do Acer Aspire A315-24P. Usa os
símbolos enviados pelo teclado; a necessidade de segurar Fn depende da BIOS.

| Tecla ou ícone | Ação |
| --- | --- |
| Win+D | Abre o Anyrun; `?` mostra os prefixos disponíveis |
| Mudo | Alterna o mute da saída de áudio padrão |
| Volume − / + | Passos de 2%, entre 0% e 100%, como na barra |
| Microfone | Alterna o mute da entrada de áudio padrão |
| Brilho − / + | Passos de 5% no painel do notebook, com mínimo de 1% |
| Alternar telas / Win+P | Alterna entre ambas, só externo e só notebook |
| Bloquear / Win+L | Bloqueia em uma TTY real, com autenticação pelo PAM |
| Touchpad | Liga ou desliga o touchpad |
| Print Screen / Win+S / Recorte | Seleciona uma região para captura |
| Shift+Print Screen / Win+Shift+S | Captura a tela sob o cursor |
| Win+R | Inicia ou encerra a gravação da tela sob o cursor com áudio do sistema |

Os atalhos de captura disparam ao pressionar a tecla, com `--no-repeat`.
Isso permite que a liberação da tecla chegue ao IBus e evita o S preso em
repetição ao usar Win+Shift+S.

As capturas de região e de tela são salvas em `~/Images/Screenshots` e
copiadas para a área de transferência como PNG. O seletor escurece apenas o exterior do
recorte com zinc-950 a 75% de opacidade, como o fundo do Anyrun. A área selecionada
fica transparente, com borda zinc-600 de 3 px. A captura de uma tela usa a saída
em foco do Sway, que acompanha o cursor com o comportamento padrão de
`focus_follows_mouse`. O atalho de alternar o layout passou de Win+L para
**Win+Shift+L**, liberando Win+L para a tecla de bloqueio do Acer.

`screenshot.sh` mantém apenas uma captura em andamento, evitando overlays
sobrepostos ao repetir ou combinar atalhos. `bash scripts/setup-screenshot.sh`
instala uma cópia local do Slurp com a correção da falha de inicialização do
teclado observada nesta sessão, sem substituir o pacote do sistema. Detalhes em
[vendor/slurp/UPSTREAM.md](vendor/slurp/UPSTREAM.md).

Win+R grava a saída em foco do Sway com o áudio da saída padrão do sistema.
Pressionar Win+R de novo encerra a gravação e finaliza o arquivo em
`~/Videos/Records`, no formato MP4 (H.264 a 30 fps e AAC), com o mesmo padrão
de data e hora no nome das capturas PNG. No Fedora, a gravação usa o pacote
`wf-recorder` com `pipewire-pulseaudio` e OpenH264.
Os logs ficam em `journalctl --user -u sway-screen-recording.service`.

## Gestos do touchpad

| Gesto | Ação |
| --- | --- |
| Toque com um dedo | Clique esquerdo |
| Toque com dois dedos | Clique direito |
| Toque com três dedos | Clique do meio |
| Dois toques com um dedo, mantendo o segundo | Arrasta a seleção ou o item sob o cursor |
| Deslize com dois dedos | Rolagem natural, vertical ou horizontal |
| Aproxime ou afaste dois dedos | Zoom em aplicativos compatíveis |
| Deslize com três dedos para a esquerda ou direita | Vai para o próximo workspace ou para o anterior no monitor em foco, respectivamente |

## Idle e bloqueio em TTY

O serviço de usuário `sway-idle.service` bloqueia e apaga as telas após **5 minutos**
de inatividade em qualquer fonte de energia. A suspensão ocorre após **1 hora na
tomada** ou **15 minutos na bateria**, contando desde a última atividade, inclusive
o período em que a tela já está bloqueada. Desconectar o carregador depois de
15 minutos de inatividade aplica o prazo da bateria na próxima verificação.

Os temporizadores usam os eventos de entrada do Sway pelo monitor Wayland do
Quickshell. Inibidores genéricos de idle ficam fora dessa contagem. Reprodução
ativa anunciada via MPRIS por um aplicativo com uma janela visível conta como
atividade. Pausar, encerrar ou ocultar o player inicia uma nova contagem. O retorno
da suspensão também inicia um novo ciclo.

O `swayidle` trata os eventos de bloqueio e de suspensão do logind. O bloqueio
ocorre antes de dormir, e as telas acordam no prompt de senha ao retornar.

O physlock adaptado troca para uma TTY real, impede a troca de console e usa o
PAM do Fedora para autenticar o usuário da sessão. O prompt é exatamente:

```text
Password: 
```

O [visual do kmscon e do Plymouth](../boot-console/README.md) acompanha a fonte
bitmap e as cores desse console. No desbloqueio do disco o texto é
`Disk Password: `; no bloqueio da sessão permanece `Password: `.

Não há eco nem asteriscos. Erros são apresentados em inglês, seguidos de um novo
prompt. A política de tentativas e bloqueio temporário da conta permanece a do
PAM do sistema. A sessão do Sway continua em execução e volta após a senha correta.

Ao entrar em idle, o console aplica DPMS de desligamento. **Uma tecla acorda a
TTY**; essa primeira tecla é descartada, e a senha pode então ser digitada.
Movimentos do mouse não acordam uma TTY. Durante o bloqueio, o timer de
apagamento do console também acompanha tomada/bateria. Os atalhos de volume,
brilho e touchpad pertencem ao Sway e só funcionam quando sua TTY está ativa.

O serviço privilegiado `sway-tty-lock.service` só confirma que iniciou depois
que o console está protegido e o prompt está pronto. A senha é lida pelo PAM,
sem passar por scripts ou logs. O código e as alterações estão registrados em
`vendor/physlock/UPSTREAM.md`. O binário instalado não usa setuid; quatro regras de
sudo permitem apenas os comandos literais `lock`, `idle`, `wake` e `suspend` do wrapper
root em `/usr/local/libexec/sway-tty-lock`.

Se o serviço de TTY não puder iniciar, `lock.sh` mantém o swaylock como proteção
de contingência. Diagnóstico: `systemctl status sway-tty-lock.service`,
`journalctl -u sway-tty-lock.service` e `journalctl --user -u sway-idle.service`.
Uma interrupção do locker depois de bloquear o console mantém o bloqueio;
a recuperação administrativa é `sudo /usr/local/bin/physlock-sway -L`,
seguida de `sudo chvt 1`, em outro acesso administrativo.

### Instalação do idle

O helper root e a integração do usuário são instalados separadamente:

```sh
bash scripts/setup-sway-idle.sh
bash scripts/setup-session.sh
```

O instalador pede sudo, instala swayidle, Quickshell e os headers de compilação, compila uma
cópia dos fontes, instala o serviço e o PAM, e valida as quatro regras de sudo.
Ele não aciona o bloqueio durante a instalação. Os links e serviços de usuário são preparados por `setup-session.sh`; use
`--no-activate` para criar um perfil sem iniciá-los. O reload idempotente conserva
os relógios. Os comandos manuais antigos de links não são o instalador completo.

O modo avião já é tratado pelo handler `rfkill` do kernel. Insert mantém seu
comportamento nativo. Este notebook não expõe retroiluminação de teclado em
`/sys/class/leds`, portanto não há controle de iluminação do teclado a configurar.

`80-outputs.conf` e `scripts/outputs.py`, supervisionado por `sway-outputs.service`, mantêm o monitor Acer preferido, os
workspaces do notebook isolados e as telas alinhadas pela borda inferior. A
preferência escolhida pela tecla de telas dura até encerrar a sessão. Ao fechar
a tampa, uma tela externa conectada tem prioridade; ao desconectá-la, o painel
interno é reativado, inclusive se a preferência era usar apenas o externo.
Na mudança de monitor principal, todos os workspaces numerados são movidos para
ele. Workspaces isolados que ficam nesse monitor recebem números mesmo quando
ocultos, para continuarem acessíveis pelos controles da Quickshell.

`70-windows.conf` mantém gaps de 3 px nas extremidades e entre janelas, sem
somá-los nas divisões. Remove as bordas e barras de título do Sway de novas
janelas, inclusive flutuantes. Nas divisões horizontais de janelas quase iguais,
`outputs.py` encaixa cada vão na linha da grade do wallpaper mais próxima da
divisão uniforme.

`85-background.conf` usa o processo de fundo gerenciado pelo Sway (`swaybg`).
O arquivo ativo, `wallpapers/wallpaper-zinc-2.png`, tem 1920 × 1080 pixels e
foi ampliado em 3× por vizinho mais próximo a partir de
`wallpapers/wallpaper-zinc-source-2.png` (640 × 360), sem suavização.
O modo `center` mantém esse tamanho em cada monitor: telas menores recortam as
extremidades e telas maiores preenchem a área restante com zinc-950 (`#09090b`).
O fundo funciona sem o pendrive.

A versão 2 preserva o desenho da source original e troca apenas seus cinco tons,
usando a [paleta Zinc do Tailwind CSS](https://v3.tailwindcss.com/docs/customizing-colors):

| Tom original | Tom da versão 2 | Cor |
| --- | --- | --- |
| zinc-900 | zinc-950 | `#09090b` |
| zinc-800 | zinc-800 | `#27272a` |
| zinc-700 | zinc-700 | `#3f3f46` |
| zinc-600 | zinc-500 | `#71717a` |
| zinc-500 | zinc-400 | `#a1a1aa` |

As duas imagens da versão 2 também foram salvas em `images/wallpapers` no
DataTraveler. Os arquivos originais foram preservados; a cópia local original
continua em `wallpapers/wallpaper-zinc.png`.

## Instalação

O launcher Anyrun é instalado por `bash scripts/setup-anyrun.sh` e integrado
por `75-anyrun.conf`. A configuração customizada, os prefixos e os serviços
estão documentados em [anyrun/README.md](../anyrun/README.md).

O Sway deve carregar `include ~/.config/sway/config.d/*.conf`. Os atalhos usam
`wpctl`, `busctl`, `flock`, `grim`, `slurp`, `swaymsg`, `jq`,
`swaylock` e `wl-copy`.
Nesta máquina faltavam apenas `swaylock` e `wl-clipboard`, instalados com:

```sh
sudo dnf install swaylock wl-clipboard
```

O brilho usa o método `SetBrightness` do logind, autorizado para a sessão local
ativa, sem precisar de `brightnessctl` ou privilégios de administrador.

Em outra máquina, instale também `swaybg` com `sudo dnf install swaybg`. O comando
é resolvido pelo PATH, incluindo uma instalação local em `~/.local/bin`. A partir da raiz destes dotfiles, use o instalador da sessão descrito em
[SESSION.md](SESSION.md). Para preparar arquivos sem ativar serviços:

```sh
bash scripts/setup-session.sh --no-activate
```

Nesta máquina, `swaybg` 1.2.2 foi instalado em `~/.local/bin/swaybg` a partir do
RPM assinado do Fedora, sem privilégios de administrador. Não é uma instalação
registrada no gerenciador de pacotes; as bibliotecas necessárias já estão no sistema.
