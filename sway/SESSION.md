# Contrato da sessão Sway

`config` versiona a base efetiva; `config.d` carrega depois e contém os overrides.
Win+L bloqueia, Win+Shift+L alterna split e Win+S captura uma região.
O wallpaper usa `swaybg` pelo PATH, que deve conter `~/.local/bin` para aproveitar
uma instalação local antes do pacote do sistema. Nenhum caminho depende do nome
do usuário.

## Início, reload e encerramento

O XWayland inicia com o compositor (`xwayland force`), antes dos launchers e
serviços gráficos. O Sway mantém o servidor X11 sob seu próprio ciclo de vida;
não há um serviço systemd separado para ele. Essa opção só muda ao iniciar o
Sway: um reload não recupera um servidor que já falhou e perdeu os sockets.
Depois de alterar o modo, salve o trabalho e encerre/abra a sessão para aplicá-lo.

A única entrada automática é `90-session.conf` → `start-session.sh`.
Ela valida o socket e o display, serializa chamadas, importa o ambiente no
systemd e D-Bus e inicia `sway-session.service`. Variáveis de compositor ausentes
são removidas do manager e enviadas vazias ao D-Bus, evitando um DISPLAY antigo.
O hook Fish define tipo/desktop também para os aplicativos filhos do Sway.

O serviço mantém o monitor **nativo** `swaymsg subscribe shutdown`, ligado ao
`graphical-session.target` passivo do systemd. Esse target não deve ser iniciado
manualmente. A saída do monitor encerra os serviços vinculados a ele:

| Serviço | Ordem/estado |
| --- | --- |
| sway-idle | Depois do guardião; quatro relógios permanecem ativos no reload |
| sway-outputs | Depois do guardião; Tick inicial da assinatura e principal antes de READY |
| quickshell | Depois do READY de outputs; sem espera a cada 100 ms |
| ibus-sway | Depois do guardião; reinício supervisionado preservado |
| anyrun | Depois do guardião; aplicativos lançados usam serviços separados |
| xdg-desktop-portal | Ativado com ambiente importado e target gráfico ativo |

Após a confirmação de **Log out** no Anyrun, `sway-logout.service` solicita o
fechamento das janelas Wayland e XWayland. Os aplicativos podem pedir que o
trabalho seja salvo. Se ainda houver janelas após 30 s, o logout é cancelado.
Com as janelas fechadas, o serviço aguarda a parada do `graphical-session.target`
e dos portais, encerra o Sway e limpa os endereços gráficos do systemd e do
D-Bus. O kmscon volta ao Fish que iniciou o compositor.

Kidex e Drive Manager continuam serviços do usuário em `default.target`: indexação
e montagem não dependem da barra ou da existência do compositor. O encerramento
do daemon Anyrun não encerra aplicativos que ele iniciou em seus próprios serviços.

`start` no reload é idempotente e não usa `restart`. Os wrappers antigos
`start-idle`, `start-portals`, `start-ibus`, `start-shell` e `start-anyrun` delegam
à entrada única para permitir migração dos links sem apagar arquivos usados.
Reload não reinicia consumidores já ativos. Para um reinício intencional de
um componente, use explicitamente seu próprio serviço.

Unidades usam `%E` para a raiz de configuração do manager, e wrappers/execs usam
`XDG_CONFIG_HOME` com fallback em `~/.config`. Um perfil alternativo pode ser
preparado sem ativação. Para executá-lo, o manager de usuário e o compositor devem
usar a mesma raiz desde o início da sessão; importar uma variável depois não
migra o manager ativo nem seus diretórios de busca. Os testes não fazem essa migração.

O diretório `sway-outputs` é administrado por `RuntimeDirectory`: conserva estado
em reinícios automáticos do watcher, mas é removido no fim da instância Sway.
Reload conserva preferência; sair/reabrir Sway no mesmo login começa em auto.
A assinatura recebe um tick inicial nativo depois do ACK (o swaymsg omite o ACK
bem-sucedido na saída). Somente então o watcher aplica o principal e avisa READY.
A barra continua lendo o mesmo `primary-output`; não escolhe o principal novamente.

## Workspaces e overflow

Os controles de criação e atalhos numéricos usam 1–9. Uma desconexão pode preservar
um workspace isolado como 10 ou maior se todos os nove estiverem ocupados.
Esses workspaces continuam acessíveis por **Win+Tab / Win+Shift+Tab**, que usam
`workspace next_on_output / prev_on_output` nativos do Sway. Nenhuma janela é
fechada ou descartada para caber nos nove botões.

## Bloqueio e suspensão

TTY real continua sendo requisito: swaylock é a contingência, não uma substituição
funcionalmente equivalente. O helper root mantém seu mutex somente durante o
início, com espera máxima de 1 s; readiness do serviço tem prazo de 2 s.
`lock.sh` limita a tentativa do helper a 3 s em lock/idle/wake e a inicialização do
swaylock a 1 s, deixando margem nominal frente ao inibidor de 5 s observado.
A execução e o escalonamento reais ainda exigem validação em sessão descartável;
nenhum timeout pode garantir proteção diante de travamento do sistema.

`lock.sh suspend` é a via dos pedidos explícitos: primeiro usa a ação root, que
só pede suspensão após READY. Se precisar da contingência, confirma o retorno
bem-sucedido de `swaylock --daemonize` e só depois solicita suspensão. Apenas
existir um processo não conta como readiness. A cache de contingência registra
o PID confirmado e rejeita processos diferentes. O mutex é solto antes de
suspender para não bloquear o callback `before-sleep`.

Ao retornar, `wake` só liga outputs depois de confirmar proteção; uma falha ao
ligá-los conserva o marcador para nova tentativa. A confirmação de proteção no
callback externo continua sujeita ao prazo do inibidor do logind.

O monitor de entrada do Quickshell mantém o mesmo prazo de bloqueio em qualquer
fonte de energia. O serviço verifica a fonte de energia ao aplicar os prazos de
suspensão. Bloqueio e suspensão automáticos que falharem ganham nova tentativa
após 30 s. A atividade encerra o ciclo, e conectar à tomada cancela a pendência
do prazo de bateria enquanto o prazo de uma hora continua contando.

## Instalação e verificação

`bash scripts/setup-session.sh` instala a base, fragmentos, wrappers e unidades
em um perfil. Aplique todos os arquivos antes de ativar a nova arquitetura;
não misture um autostart antigo do watcher com `sway-outputs.service`.

Os links incluem `config`, `config.d/90-session.conf`, `scripts/start-session.sh`,
`scripts/logout.sh`, `systemd/user/sway-outputs.service` e
`systemd/user/sway-logout.service`. O instalador de cursor gera `57-cursor.conf`.
O helper privilegiado é instalado separadamente por `setup-sway-idle.sh`; use
`--no-activate` para preparar seus arquivos sem daemon-reload.

Verificações sem gerenciar serviços:

```sh
python3 -B -m unittest discover -s sway/scripts -p 'test_*.py'
python3 -B -m unittest discover -s fish/tests
bash -n sway/scripts/start-session.sh sway/scripts/lock.sh scripts/setup-sway-idle.sh
```

Os testes do locker usam executáveis simulados, diretórios temporários e nenhum
PAM, D-Bus, bloqueio ou suspensão real. A notificação READY usa socket temporário.
`systemd-analyze --user verify` deve receber uma árvore temporária contendo todas
as unidades candidatas para conferir dependências sem alterar o manager ativo.

Antes de ativar, validar em sessão descartável: reload conserva os relógios;
encerramento para só consumidores gráficos; falha do watcher recupera a barra;
fechar/reabrir Sway limpa preferência; 9 workspaces + monitor desconectado permite
acesso ao overflow; falhas/atrasos no locker não pedem suspensão explícita sem
proteção; retorno da contingência mostra o prompt ainda bloqueado.

## IBus observado

A inspeção do host encontrou 19 reinícios, em grande parte após cerca de três
horas, com saídas limpas (`Result=success`, status 0) e sem RuntimeMax configurado.
Há mensagens `No global engine`, avisos GDK e algumas conexões encerradas.
Isso não prova a causa. Mantemos a supervisão e o painel Wayland, agora vinculados
ao ciclo Sway. Investigar separadamente com logs correlacionados e teste de
Compose, dead keys, troca de layouts, apps GTK/Qt/XWayland antes de trocar backend
ou suprimir reinícios.

Referências do contrato nativo: [ciclo gráfico systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.special.html#graphical-session.target),
[especificador %E](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html#Specifiers),
[inibidor before-sleep](https://github.com/swaywm/swayidle/blob/master/swayidle.1.scd)
e [subscribe/tick no Sway](https://github.com/swaywm/sway/blob/master/sway/ipc-server.c).
