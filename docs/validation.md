# Validação da refatoração

Implementação preparada em cópia isolada em 18/11/2026. A árvore original e os
serviços em execução não são destinos dos testes ou dos builds.

## Correções e contratos exercitados

- Driver Acer: fonte real compilada com WMI simulado e buffers junto a páginas
  inacessíveis; comprimentos inválidos, erros e readback são verificados. O módulo
  também foi compilado contra os headers do kernel instalado, sem carregá-lo.
- Bloqueio: funções externas simuladas; retorno da contingência, confirmação antes
  de suspensão, falhas, prazos e tentativas posteriores sem repetição indevida.
- Sessão: importação anterior ao início, startup idempotente, encerramento por
  dependências e prontidão do watcher. `systemd-analyze verify` usa staging,
  sem recarregar o manager do usuário.
- Monitores: transições de layout, preservação dos workspaces excedentes, acesso
  pelo compositor, estado por instância e publicação do monitor principal.
- Launcher: mensagens IPC fragmentadas/canceladas, EOF e seleção usando a
  configuração real do monitor, além dos testes unitários dos componentes.
- Kidex: tipos especiais, clientes lentos/malformados, resposta limitada,
  recuperação de overflow e espera orientada a eventos.
- USB: callbacks antigos, erros recuperáveis, desmontagem manual, reinício do bus
  ou manager, nova conexão física e persistência atômica.
- Instalação: perfil com espaços no caminho, reaplicação idempotente, preservação
  da base local, source GTK imutável, temas alternativos preservados e instalação
  do portal com `--no-rebuild` após compilação separada.

Os números e resultados finais de execução constam no relatório de entrega.
Código compilado com sysroot de RPMs oficiais requer bibliotecas compatíveis ao
ser instalado; o sysroot usado nos testes não é uma dependência nova da sessão.

## Decisões condicionadas

A migração completa de Applications para GIO exige equivalência de terminal,
ativação D-Bus, cwd, ambiente e cgroup; a avaliação está no domínio do launcher.
A recuperação periódica de montagens e reindexação completa em mudanças de raiz
permanece até existir cobertura suficiente para atualização apenas da raiz USB.

O patch do backend I3 do Quickshell foi identificado e sua aplicação à fonte
instalada foi verificada. O binário ativo continua sendo o pacote anterior.
Os reinícios limpos do IBus foram observados; não há causa estabelecida que
justifique remover o mecanismo de recuperação.

## Validações posteriores no ambiente de uso

1. Atualizar o pacote Quickshell com a correção identificada e exercitar hotplug,
   migração/renomeação, passagem pela TTY e múltiplos ciclos sem queda.
2. Instalar o módulo Acer preparado e verificar limite de carga e restauração no
   boot. O harness não substitui a interação com o firmware.
3. Verificar proteção antes de suspensão externa com atrasos/falhas do locker e
   o orçamento real do logind; depois confirmar prompt visível no retorno.
4. Exercitar entrada Wayland/Qt/GTK/XWayland, Compose e alternância US/ABNT2.
5. Testar logout/login, falha do compositor e reload, preservando os temporizadores
   e os aplicativos lançados em cgroups independentes.
6. Usar volume USB descartável para conferir remontagem, desmontagem manual,
   reinício do UDisks, reconexão e atualização dos resultados de busca.

Essas operações não fazem parte de `scripts/check.sh` e não foram acionadas na
sessão em uso. Cada implantação deve preservar o backup do componente anterior;
uma falha deve permitir reverter apenas aquele componente.
