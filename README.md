# Dotfiles Fedora / Sway

Configuração de uma sessão Sway iniciada pelo Fish no kmscon, com Quickshell,
IBus Wayland, Anyrun/Kidex, montagem USB por UDisks e bloqueio em TTY real.
Os READMEs de cada componente descrevem seus comportamentos e dependências.

## Responsabilidades

| Fonte | Responsabilidade |
| --- | --- |
| `sway/config` e `sway/config.d/` | Base reproduzível e políticas do compositor |
| `sway/system/` e `sway/scripts/start-session.sh` | Ambiente, início e término dos serviços gráficos |
| `sway/scripts/idle.py`, locker e PAM | Temporizadores, proteção e suspensão |
| `quickshell/` | Apresentação e integrações de áudio, rede, métricas e energia |
| `anyrun/config/` | Configurações canônicas do launcher e dos plugins |
| `anyrun-prefix-provider/` | Prefixos, históricos e transporte do launcher |
| `kidex/` | Indexação e consulta; observa arquivos e raízes USB |
| `drive-manager/` | Montagem UDisks e propriedade dos links em `~/Drives` |
| `input/` | IBus, XKB e Compose |
| `cursors/environment.conf` | Tema/tamanho padrão; preferências instaladas são arquivos gerados |
| `scripts/` | Compilação, instalação e verificação explícitas |

A montagem pertence ao drive-manager; o índice pertence ao Kidex. O monitor
principal pertence ao gerenciador de saídas do Sway e é consumido pela barra.
Serviços transitórios mantêm aplicativos abertos independentes do launcher.

## Preparação, instalação e ativação

Os builds independentes não instalam no perfil nem ativam serviços:

```sh
bash scripts/build-anyrun.sh
bash scripts/build-filechooser.sh
bash scripts/build-cursor.sh --theme Bibata-Modern-Zinc
```

Os artefatos ficam em `CARGO_TARGET_DIR` ou `XDG_CACHE_HOME` (padrão: cache do
usuário). O build exige ferramentas de desenvolvimento previamente disponíveis.
Os instaladores existentes continuam podendo preparar dependências e chamar o
build quando necessário.

Aplicar artefatos já preparados, mantendo ações de sessão separadas:

```sh
bash scripts/setup-anyrun.sh --skip-build --no-activate
bash scripts/setup-filechooser.sh --from-build --no-activate
bash scripts/setup-cursor.sh --from-build --theme Bibata-Modern-Zinc --no-activate
bash scripts/setup-session.sh --no-activate
```

`--skip-build` de portal/cursor reaplica o componente **já instalado**;
`--from-build` instala o artefato existente no cache. Anyrun preserva seu contrato:
`--skip-build` instala os binários já compilados. Os instaladores de componente
aplicam apenas o bootstrap compartilhado da sessão, preservando aparência e
atalhos locais. O instalador completo da sessão instala os fragmentos do repo.

A base local existente é preservada. `setup-session.sh --replace-base` seleciona
a base versionada, com backup. Os helpers compartilham criação idempotente de
links, backups sem sobrescrita e escrita atômica de arquivos gerados, sem seguir
links para reescrever fontes.

`--no-activate` impede ações de serviço/reload e alterações via GSettings/dconf;
a instalação continua escrevendo os arquivos do perfil. Para IBus, executar
posteriormente `bash scripts/setup-input.sh` sem a flag aplica `ibus.dconf` e
reinicia o componente conforme seu contrato. Só entrar novamente não aplica
preferências dconf pendentes. A ativação coordenada da sessão usa
`bash scripts/setup-session.sh --activate`, após preparar seus componentes.

Configurações ligadas por symlink podem ser acompanhadas por aplicativos ativos,
especialmente QML. Prepare e valide alterações numa cópia antes de apontar a
sessão para a nova árvore. Unidades com `%E` exigem o mesmo `XDG_CONFIG_HOME` no
manager do usuário e na sessão; preparar um perfil alternativo não altera o
manager já em execução. Detalhes em [sway/SESSION.md](sway/SESSION.md).

## Validação e limites

```sh
bash scripts/check.sh
bash scripts/check.sh --qml
bash scripts/check.sh --rust
```

O conjunto padrão usa perfis temporários, mocks e um harness WMI em userspace.
`--qml` testa o componente de transição de carga em offscreen, com runtime e bus
isolados. `--rust` usa lockfiles e modo offline; exige os crates e as dependências
de desenvolvimento disponíveis. Não executa os testes gráficos marcados ignored.

O backport identificado para o Quickshell instalado está documentado em
[quickshell/vendor/quickshell-i3/UPSTREAM.md](quickshell/vendor/quickshell-i3/UPSTREAM.md).
A implantação local está registrada em [docs/deployment-2026-11-18.md](docs/deployment-2026-11-18.md).
[docs/validation.md](docs/validation.md)
registra o escopo dos testes e o que exige validação posterior no hardware.
