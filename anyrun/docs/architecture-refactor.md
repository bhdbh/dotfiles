# Fronteiras e validação da simplificação

As fontes canônicas das configurações dos plugins ficam em `anyrun/config/`.
Os arquivos correspondentes de `anyrun-prefix-provider/config/` são links para
essa fonte. Anyrun/provider compartilham `anyrun-provider-ipc`; plugin, daemon e
cliente Kidex compartilham agora o crate local `kidex/kidex-common`. Os três
workspaces continuam separados e são compilados com seus lockfiles.

O framing de IPC do provider mantém mensagens parciais ao cancelar uma leitura e
reconhece EOF. O transporte é fechado antes de aguardar o subprocesso e um canal
encerrado não mantém o worker em loop. O lançamento de aplicativos continua usando serviços
transitórios independentes: encerrar o launcher não deve encerrar seus aplicativos.

O Kidex espera eventos inotify de forma assíncrona; o timer de 10 ms foi removido.
A reconciliação de montagens, links e regras continua a cada segundo. Uma alteração
nessas entradas ainda reconstrói o índice completo: atualização parcial de raízes
não foi adotada sem testes suficientes de remontagem, symlinks e exclusões.
Overflow da fila dispara reconstrução antes dos filtros de watcher/nome. FIFO e
outros tipos especiais são ignorados sem abrir seu conteúdo.

Clientes IPC são atendidos separadamente, com até 32 conexões simultâneas, prazo de
10 segundos por conexão e requisições de até 64 KiB. O cliente compartilhado limita
a resposta a 256 MiB e a espera a 10 segundos. Esses limites devem ser reavaliados
se um índice legitimamente exceder esse tamanho. O socket padrão do Kidex permanece
compatível; `SOCKET_PATH` permite um socket isolado em testes.

O plugin Applications passa argv diretamente, sem interpretar `Exec` por shell;
`sh -c` explícito continua disponível quando declarado pelo aplicativo. Field codes
são expandidos depois da tokenização e `%%` preserva um percentual literal. O Foot
recebe argumentos separados e o diretório solicitado pelo aplicativo. O hook de
pré-processamento, quando configurado, recebe `term`/`no-term` seguido do argv do
aplicativo, e retorna uma nova linha Exec. A configuração atual não usa esse hook.
Overrides são resolvidos pelo ID do arquivo `.desktop`, inclusive `Hidden=true`;
`OnlyShowIn`, `NotShowIn`, `NoDisplay` e `TryExec` são considerados.

A migração completa para GIO foi adiada: a equivalência de terminal configurado,
ativação D-Bus, ambiente, diretório e isolamento de cgroup exige testes gráficos e
de sessão dedicados. O parser atual continua parcial; não é apresentado como uma
implementação completa da especificação Desktop Entry.

As moedas permanecem habilitadas. Taxas válidas ficam no cache
`$XDG_CACHE_HOME/anyrun/rink-currency.ron` (padrão `~/.cache`), por uma hora.
Uma atualização usa timeout de três segundos e resposta de até 1 MiB; falhas são
limitadas a uma tentativa a cada 15 minutos. Taxas anteriores válidas permitem
conversões offline. Sem taxas prévias, permanece a limitação original do Rink:
as definições incluídas não fornecem cotações por si mesmas.

Os testes Rust cobrem fragmentação/cancelamento/EOF, escolha de
monitor pela configuração real, argv literal, Foot/cwd, visibilidade/overrides,
cache e conversão de moedas, FIFO, overflow, clientes lentos/malformados e limites
do transporte. Os testes de interface marcados `ignore` não foram executados na
sessão real. O verificador `verify_search_ignore.py` foi executado com daemon,
configuração e socket descartáveis.

As derivations Nix foram ajustadas estruturalmente para incluir os três diretórios
irmãos e usar `cargoRoot = "anyrun"`. Isso pressupõe a fonte completa do monorepo
(por exemplo URI `path:RAIZ?dir=anyrun`), não uma cópia isolada da pasta Anyrun.
Nix não estava disponível para validação. O input remoto `anyrun-provider` do flake
é legado e pode divergir do protocolo customizado; o caminho Fedora usa o provider
local construído por `scripts/build-anyrun.sh`. Não tratar a integração Nix como
validada nesta refatoração.
