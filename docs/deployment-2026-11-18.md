# Implantação em 18/11/2026

## Resultado

A raiz Fedora foi ampliada de 15 GiB para aproximadamente 475 GiB usando todos
os extents livres existentes no grupo `fedora`, e o XFS foi expandido online.
O contêiner LUKS e as partições existentes foram preservados.

Os arquivos foram aplicados ao repositório original e os serviços de usuário
foram migrados: Sway session/outputs/idle, Anyrun, Kidex, drive-manager, IBus,
Quickshell e portais ficaram ativos. O guardião do Sway manteve PID 1791; os
aplicativos independentes foram preservados na migração. O layout das duas
saídas permaneceu igual. O IBus ativo foi mantido, sem reinício deliberado.

O helper e a unidade do bloqueio foram atualizados. O physlock/PAM não foram
acionados nos testes de implantação. O driver DKMS Acer `9f90d75.1` ficou
instalado para o próximo boot: o módulo antigo em memória e o modo de carga
80% foram preservados. A máquina não foi reiniciada.

## Quickshell instalado

Pacote: `quickshell-0.2.1^git20260209.dacfa9d-5.1.refactor.fc45.x86_64`.
Mesma revisão upstream do pacote Fedora anterior, acrescida do backport
[d4c92973](../quickshell/vendor/quickshell-i3/UPSTREAM.md).

SHA-256 do RPM local:
`63c50fb826f3eca5973257829af4a4d889c2896e65793c7b3fb5480acdc636a4`.

O payload preserva 115 caminhos/modos/symlinks do pacote anterior, excluindo
links de build-id, e seus 36 Provides. A geração nativa `elf.attr` registra as
78 dependências ELF reais. O binário usa PIE, RELRO completo/BIND_NOW, stack
não executável, stack protector forte e Fortify 3; não tem RPATH de sysroot.

O build foi feito com headers/ferramentas de RPMs oficiais extraídos em SDK
isolado, sem instalar dependências de desenvolvimento no sistema. As flags
adicionais de compilação foram:

```text
-fstack-protector-strong -fstack-clash-protection -fcf-protection
-Wp,-U_FORTIFY_SOURCE,-D_FORTIFY_SOURCE=3 -Wp,-D_GLIBCXX_ASSERTIONS
-fno-omit-frame-pointer -mno-omit-leaf-frame-pointer -Wformat -Werror=format-security
```

CMake recebeu `CMAKE_POSITION_INDEPENDENT_CODE=ON`; o link do executável usa
`-Wl,-z,relro,-z,now -pie`. Recursos existentes, incluindo PipeWire, I3, rede,
Wayland, UPower e Polkit, foram mantidos.

O RPM local não tem assinatura OpenPGP. Apenas essa transação usou
`--nosignature`, após comparar SHA-256, digests, payload e dependências; a
política global do RPM foi preservada. O RPM oficial anterior, com assinatura
Fedora válida, está guardado para reversão. O pacote instalado passou em
`rpm -V quickshell`, e a barra foi reiniciada com o novo binário.

## Verificações

- 114 testes Python da preparação, incluindo instaladores, Sway, Fish e USB.
- Build release completo e 55 testes Rust finais, sem falhas; 11 testes de
  interface Rust ficaram ignorados. Duas integrações release passaram.
- Anyrun abriu/fechou pela interface D-Bus real; o Kidex respondeu ao cliente
  instalado. Nenhuma ação de energia foi executada.
- Harness WMI e teste QML de sincronização de carga passaram sem hardware.
- Binário Quickshell final passou em compositor isolado: layout em 1366/1920,
  nove workspaces, dois ciclos de desconexão/reconexão, 20 ciclos de renomeação
  e 40 transições de saída, sem queda.
- Transação RPM testada em cópia consistente do banco e novamente como root.
- Nove serviços relevantes ativos ao concluir; Quickshell novo com zero
  reinícios automáticos na verificação e guardião Sway preservado.

## Backups e reversão

Arquivos e binários anteriores do usuário:
`/home/bhdbh/Documents/dotfiles-refactor-bc4a0wd4/deploy/backup-20261118-131745/`.

Restaurar a configuração de usuário, preservando a árvore substituída:

```sh
python3 -B /home/bhdbh/Documents/dotfiles-refactor-bc4a0wd4/deploy/restore-user.py --apply
```

Reverter o RPM para o pacote oficial anterior:

```sh
sudo bash /var/backups/dotfiles-quickshell.YO9h3ao9/restore.sh
systemctl --user restart quickshell.service
```

Reverter helper/unidade e arquivos DKMS, mantendo o módulo em uso:

```sh
sudo bash /var/backups/dotfiles-refactor-root.eM0NE7p1/restore.sh
```

Backup dos metadados LVM anteriores à ampliação:
`/var/backups/dotfiles-disk-expand.20261118T161441Z/fedora.vg`.
Isso é um backup de metadados, não um procedimento para reduzir o XFS.

Os logs, manifests de artefatos e resultados completos estão em
`/home/bhdbh/Documents/dotfiles-refactor-bc4a0wd4/deploy/`.
Validação física de suspensão/TTY, próximo boot do driver e investigação da
causa dos reinícios do IBus continuam separados; GIO integral e Nix permanecem
nos limites documentados da refatoração.
