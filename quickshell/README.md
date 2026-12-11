# Quickshell

Barra superior de 30 px no monitor principal, com recuo de 3 px das bordas
superior e laterais da tela. Hora e data local ficam no grupo da direita,
na ordem `DD-MM-AAAA | hh:mm`, atualizadas a cada minuto.
Um divisor externo separa a data e a hora dos demais indicadores. Entre data e
hora, o divisor interno mede 3 × 10 px, fica centralizado verticalmente e tem
8 px de espaço de cada lado.

A fonte Scientifica usa tamanho de 22 px e renderização nativa com hinting nos
dois eixos e antialiasing desativado. Os glifos seguem uma grade de 2 × 2 px
em monitores com escala 1. As maiúsculas ficam centralizadas na altura da barra.
O texto de status compartilha uma linha de base, com descendentes como `y` e
`j` visíveis abaixo dela. O corpo das maiúsculas mede 14 px e deixa 8 px acima
e abaixo. Essa folga também define os gaps e o padding horizontal dos
indicadores.

À esquerda, os workspaces existentes no monitor principal aparecem em ordem
numérica, em botões quadrados de 30 × 30 px. Os botões ocupam toda a altura da
barra, sem padding externo nem gap entre eles. Cada posição reaproveita o
mesmo botão, mantendo o cursor de mão quando um número ocupa o lugar do `+`.
Os glifos são centralizados pelos limites visíveis, com posições em pixels
inteiros. Na Scientifica de 22 px, `3`, `4` e `7` recebem um ajuste horizontal
de 1 px para equilibrar o peso dos traços.

O botão `+` cria o menor número livre entre 1 e 9 nesse monitor e só aparece
quando o workspace atual contém alguma janela. Saltos pelo teclado preservam
os números existentes: `1, 9` passa a `1, 2, 9`, e `1, 4, 9` passa a
`1, 2, 4, 9`. Ao criar um workspace vazio, o `+` desaparece até que ele receba
uma janela. Janelas flutuantes também contam. A cada mudança, a barra atualiza
os botões, o workspace ativo e o estado do `+` com a mesma leitura do Sway.
Enquanto uma janela ocupa duas telas, a barra consulta o Sway a cada 500 ms
para detectar se ela mudou de workspace.
O workspace 9 pode coexistir com o `+` enquanto houver números livres. Quando
todos os nove números estão em uso, o `+` desaparece. Workspaces vazios deixam
de aparecer quando ficam inativos, conforme o comportamento do Sway. Os atalhos
Win+0 e Win+Shift+0 ficam desativados para não criar ou mover janelas para o 10.

Ao trocar o monitor principal, os workspaces numerados acompanham a barra.
Os workspaces isolados que ficam no novo principal recebem números, inclusive
quando estão ocultos. O workspace ativo da barra é o `current_workspace` do
monitor principal, mesmo quando outra saída tem o foco de teclado.

À direita, da esquerda para a direita: `CPU`, `RAM`, `Network`, `Volume`,
`Battery` (quando presente), data e hora. Cada indicador tem um espaço visível de
8 px entre o rótulo e o valor. As caixas usam os limites dos glifos da
fonte, descontando suas margens internas. Entre os indicadores há divisores de
3 × 14 px em zinc-900 (`#18181b`), com 8 px de espaço de cada lado.
Os divisores externos e os quadrados acompanham a altura visível das maiúsculas.
Divisores e quadrados ficam centralizados na altura da barra.
O último indicador fica a 8 px da borda da barra.

À esquerda da CPU, os quadrados de 14 × 14 px indicam gravação de tela, câmera e
microfone em uso, nessa ordem. Os quadrados visíveis têm 8 px entre si. Um único
divisor externo separa o grupo da CPU e aparece quando algum quadrado está visível.
A gravação via Win+R alterna a cada segundo entre red-500 (`#ef4444`) e zinc-900
(`#18181b`) depois que o `wf-recorder` abre o MP4 ao receber o primeiro quadro.
O quadrado some quando o encerramento da gravação começa. A câmera fica
green-500 (`#22c55e`) e o microfone orange-500 (`#f97316`), com cores fixas.
O microfone exige uma conexão ativa no PipeWire. Quando o endereço PCM da
entrada ALSA está disponível, a barra confirma também o estado `RUNNING` da
captura no kernel. Para a webcam Acer integrada e outras câmeras USB UVC
isócronas, a barra consulta a interface de vídeo no sysfs a cada segundo para
detectar transmissão direta via V4L2. Abrir o dispositivo para consultar seus
formatos deixa o indicador apagado. Para os demais tipos de câmera, vale a
detecção pelo PipeWire.

No item CPU, a porcentagem é seguida por um divisor zinc-900 de 3 × 10 px,
centralizado na altura do texto, e pela
temperatura em °C, sem rótulo adicional, com gaps visíveis de 8 px. A temperatura
é atualizada a cada 1 segundo pelo sensor da CPU em sysfs. O driver é identificado
pelo nome (`k10temp` ou `coretemp`), independentemente da numeração `hwmon`;
em AMD, a leitura Tdie tem preferência quando disponível.
A temperatura e as porcentagens de uso de CPU e RAM ficam orange-500 (`#f97316`)
acima de 75 °C ou 75%, respectivamente, e red-500 (`#ef4444`) acima de 85 °C ou 85%.
A porcentagem do Wi-Fi fica orange-500 de 25% até abaixo de 50% e red-500 abaixo
de 25%. Os valores na faixa normal, os rótulos e os valores indisponíveis ficam
em zinc-50.

Quando o notebook está plugado, o item Battery exibe um divisor interno zinc-900
de 3 × 10 px após a porcentagem e um quadrado zinc-800 (`#27272a`) de 14 × 14 px.
O quadrado tem 8 px acima e abaixo e gaps de 8 px. Ao desplugá-lo,
o quadrado e seu divisor somem juntos, sem reservar espaço. O estado acompanha
os eventos do UPower.

Clicar em `Battery:` + porcentagem (incluindo o gap) alterna entre os perfis
`power-saver` e `balanced`, com cursor pointer. Em economia, rótulo e
porcentagem ficam orange-500 (`#f97316`); no balanceado, ficam zinc-50. Somente a
porcentagem recebe as exceções, nesta ordem de prioridade: green-500 (`#22c55e`)
enquanto está carregando, red-500 (`#ef4444`) abaixo de 5%, e a cor do perfil.
Estar plugado, sem carregar, não ativa a cor de carregamento.

Os perfis de energia preservam o brilho escolhido nos monitores. As sobreposições
em `quickshell/tuned/` herdam os perfis do sistema e desativam o plugin `video`,
incluindo a economia adaptativa do painel AMD. Isso vale também para o
balanceado na bateria e o perfil de desempenho. Os demais ajustes de energia
continuam herdados do TuneD.

As cores do perfil e do quadrado respondem ao clique imediatamente. As alterações
são confirmadas em segundo plano. Cliques rápidos preservam a última escolha,
e uma falha faz a barra voltar ao estado confirmado. O estado de carregamento
vem de sysfs, evitando o atraso do cache do UPower. Após mudar o limite de carga,
a barra consulta esse estado a cada 200 ms por 5 segundos; depois volta ao
intervalo de 1 segundo.
Após o helper e a leitura de `health_mode` confirmarem a alteração, a porcentagem
antecipa a cor esperada enquanto o cache ACPI ainda mostra o estado anterior,
como no [controle do Waybar](https://github.com/bhdbh/dotfiles/blob/main/waybar/scripts/battery-control.c).
Essa antecipação dura no máximo 5 segundos e é cancelada por outro clique,
desconexão, bateria cheia, estado inválido ou mudança do modo confirmado.

O instalador também reduz o cache ACPI de 1000 para 100 ms, com persistência por
`/etc/tmpfiles.d/quickshell-battery-cache.conf`. Para aplicar somente esse ajuste
em uma instalação existente, sem reinstalar os controles de energia:

```sh
bash scripts/setup-quickshell-battery-cache.sh
```

O teste da sincronização de cores usa Quickshell sem janela e não altera a bateria:

```sh
python3 quickshell/tests/test-battery-charge-sync.py
```

O quadrado de plugado tem seu próprio clique com cursor pointer e alterna entre
full charge (`health_mode=0`, até 100%, quadrado green-500) e health saver
(`health_mode=1`, até 80%, quadrado zinc-800). Usa o driver
[acer-wmi-battery](https://github.com/frederik-h/acer-wmi-battery), com código
fixado no commit registrado em `vendor/acer-wmi-battery/UPSTREAM.md`. O quadrado
continua visível apenas com o notebook plugado. Se o driver estiver ausente ou
não oferecer suporte, o quadrado fica zinc-800 e o clique fica desabilitado.
As escolhas de limite são restauradas na inicialização; a instalação preserva
o modo já configurado no firmware. A calibração não é acionada.

CPU e RAM atualizam a cada 1 segundo, lendo `/proc/stat` e `/proc/meminfo`.
CPU mede a ocupação entre duas amostras; RAM usa `MemTotal - MemAvailable`.
Network acompanha o NetworkManager. Com Wi-Fi conectado, mostra a intensidade
do sinal em porcentagem, inclusive quando há Ethernet ativa. Com apenas Ethernet
conectada, mostra `Online`. Sem Wi-Fi nem Ethernet, mostra `Offline`.
Volume acompanha a saída padrão do PipeWire e mostra 0% quando silenciada.
Battery acompanha a carga pelo UPower e some por inteiro em PCs sem bateria.
Dados ainda indisponíveis aparecem como `--`.

Clicar no item Network (rótulo, gap ou valor) abre o Foot executando `nmtui`,
a interface interativa de terminal do NetworkManager, com cursor pointer.

No item Volume, quando há mais de uma saída disponível para alternar, a porcentagem
é seguida por um divisor interno de 3 × 10 px e pelo número da saída atual
(`1` para o notebook e `2` para o Headset 2.0). O número usa cursor
pointer; clicar nele alterna entre as saídas conectadas. Os números são fixos,
mesmo ao desconectar e reconectar o headset. A lista usa os nomes estáveis do
PipeWire em `SystemStats.qml`, sem depender dos IDs da sessão. HDMI fica fora
da lista e é desativado pela regra do WirePlumber incluída nestes dotfiles.
A entrada de áudio disponível é o microfone digital integrado do notebook.
A regra `52-disable-headset-inputs.conf` oculta o microfone USB do Headset 2.0
e a entrada analógica do conector.

O rótulo `Volume:` e a porcentagem, incluindo o gap entre eles, usam cursor
pointer. Clicar nessa área alterna o mute da saída atual: mostra `0%` ao silenciar
e restaura o volume ao clicar novamente.
Somente a porcentagem fica zinc-500 (`#71717a`) quando em `0%`; com volume acima
de zero, volta a zinc-50. O mute preserva o volume de cada saída no PipeWire.

Scroll sobre todo o item Volume (incluindo o número da saída) ajusta o volume
em passos de 2 pontos percentuais, entre 0% e 100%.

Cores da [paleta Zinc do Tailwind CSS](https://v3.tailwindcss.com/docs/customizing-colors):
texto zinc-50 (`#fafafa`) sobre fundo zinc-950 (`#09090b`).
O workspace ativo inverte essas cores. O hover usa zinc-800 (`#27272a`) nos
botões inativos e zinc-200 (`#e4e4e7`) no ativo, com cursor pointer e sem transições.

O monitor principal vem de `$XDG_RUNTIME_DIR/sway-outputs/primary-output`,
mantido pelo gerenciador `~/.config/sway/scripts/outputs.py`. Ele preserva as
demais telas em workspaces `isolated:<saída>`, fora da numeração.
Para comparar o tamanho da barra, grave o nome da saída secundária em
`$XDG_RUNTIME_DIR/quickshell-preview-output`. A prévia usa os mesmos indicadores,
altura e recuos da barra principal. Os botões de workspace ficam na tela principal.
Apague esse arquivo para fechar a prévia.

O tema do cursor é Bibata Modern Zinc, em 24 px, incluindo a mão dos itens
clicáveis. O serviço carrega `XCURSOR_THEME` e `XCURSOR_SIZE` diretamente de
`~/.config/environment.d/91-cursor.conf`. A instalação com `bash scripts/setup-cursor.sh`
também configura o ambiente persistente e reinicia a barra para aplicar.
Veja [cursors/README.md](../cursors/README.md).

## Instalação no Fedora com Sway

```sh
sudo dnf install quickshell NetworkManager-tui
```

A partir da raiz destes dotfiles:

```sh
mkdir -p ~/.config/sway/config.d
ln -s "$PWD/quickshell" ~/.config/quickshell
ln -s "$PWD/sway/config.d/95-quickshell.conf" ~/.config/sway/config.d/95-quickshell.conf
mkdir -p ~/.config/systemd/user
ln -s "$PWD/quickshell/system/quickshell.service" ~/.config/systemd/user/quickshell.service
systemctl --user daemon-reload
mkdir -p ~/.config/wireplumber/wireplumber.conf.d
ln -s "$PWD/wireplumber/wireplumber.conf.d/51-disable-hdmi-audio.conf" ~/.config/wireplumber/wireplumber.conf.d/51-disable-hdmi-audio.conf
ln -s "$PWD/wireplumber/wireplumber.conf.d/52-disable-headset-inputs.conf" ~/.config/wireplumber/wireplumber.conf.d/52-disable-headset-inputs.conf
```

Para aplicar as regras de áudio na sessão atual, execute
`systemctl --user restart wireplumber`. A instalação da curva do Headset 2.0
está no [README do WirePlumber](../wireplumber/README.md#volume-do-headset-20).

Para ativar os controles de bateria, execute como seu usuário:

```sh
bash scripts/setup-quickshell-power.sh
```

O instalador solicita sudo uma vez, instala `tuned-ppd`/TuneD, o compilador,
DKMS e os headers do kernel em uso, compila e carrega o driver Acer e configura
sua reconstrução nos próximos kernels. Ele instala um helper de carga como root
e libera sem senha apenas sua ação fixa `toggle` para o usuário da sessão.
O helper confirma o valor lido do firmware antes de salvar a escolha em
`/var/lib/quickshell-battery/health_mode`; o serviço
`quickshell-battery-charge.service` restaura essa escolha no boot.
TuneD fornece a mesma API de perfis ao Quickshell e controla o driver
`acpi-cpufreq` deste Acer. O `power-profiles-daemon` isolado oferece apenas um
backend `placeholder` neste hardware; se instalado, é substituído por `tuned-ppd`.
Para atualizar apenas os perfis de uma instalação existente, execute
`bash scripts/setup-quickshell-power-profiles.sh`.
Depois da instalação, a barra detecta o driver automaticamente. Se estava aberta
antes de instalar o serviço de perfis pela primeira vez, reinicie apenas o
Quickshell com `systemctl --user restart quickshell.service`.

O Sway deve carregar `~/.config/sway/config.d/*.conf`. O único comando de
inicialização fica em `95-quickshell.conf`: em cada início/reload do Sway,
`scripts/start-shell.sh` atualiza o ambiente Wayland do serviço do usuário e
solicita `systemctl --user start quickshell.service`. Essa operação é idempotente.
O serviço aguarda o nome do monitor principal, executa o Quickshell em primeiro
plano com `--no-duplicate` e reinicia após uma saída inesperada, com intervalo de
2 segundos. Se a sessão do Sway terminar, o serviço deixa de reiniciar.
Para abri-la na sessão atual depois de criar o link do serviço:

```sh
~/.config/quickshell/scripts/start-shell.sh
```

Use `systemctl --user restart quickshell.service` para reiniciar a barra e
`systemctl --user stop quickshell.service` para pará-la. Os logs ficam em
`journalctl --user -u quickshell.service`.

Ao retornar da TTY, os monitores podem ser removidos e recriados. A seleção da
tela e os workspaces são calculados fora da criação da janela; a atualização
do modelo de `Variants` é adiada com `Qt.callLater`. Isso evita reconstruir a
barra durante a instanciação de seus componentes, um caso problemático
[documentado no Variants](https://quickshell.org/docs/v0.2.1/types/Quickshell/Variants/).

Edite `shell.qml` para ajustar a barra; o Quickshell recarrega as alterações
automaticamente. Referência: [documentação do Quickshell](https://quickshell.org/docs/v0.2.1/guide/introduction/).

## Teste de troca de monitor

```sh
python3 quickshell/tests/test-monitor-layout.py
python3 -m unittest discover -s sway/scripts -p test_outputs.py
```

O teste da barra usa um Sway headless privado, sem alterar os monitores da sessão.
Verifica o layout em 1920 e 1366 px, inclusive com nove botões e indicadores nos
maiores valores, duas desconexões/reconexões, foco no notebook e no externo,
ativação dos botões, preenchimento dos números livres após saltos pelo teclado
e exibição do `+` ao arrastar janelas lado a lado ou flutuantes entre monitores.

## Estabilidade do backend I3

O diagnóstico dos SEGV observados, a correção upstream fixada e a verificação
sem alteração de fontes estão em
[vendor/quickshell-i3/UPSTREAM.md](vendor/quickshell-i3/UPSTREAM.md).
O patch está preparado para backport no pacote; não altera a barra nem o
binário em execução.
