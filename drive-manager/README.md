# Drive manager

Monta automaticamente sistemas de arquivos USB usando UDisks2 e mantém links
em `~/Drives`, com o nome do volume. Um volume sem nome usa seu UUID.
Os discos internos ficam fora da montagem automática. Desmontagens manuais são
respeitadas até reconectar o dispositivo, inclusive após reiniciar o manager
ou o UDisks; somente links criados pelo serviço
são removidos quando o volume é desmontado ou desconectado.

Instale como usuário da sessão:

```sh
bash ~/Documents/dotfiles/scripts/setup-drive-manager.sh
```

O serviço `drive-manager.service` inicia no login. O Kidex já está configurado
para acompanhar `~/Drives`, incluindo os volumes na busca do Anyrun.

Verificação:

```sh
python3 ~/Documents/dotfiles/drive-manager/test_drive_manager.py
systemctl --user status drive-manager.service
journalctl --user -u drive-manager.service
```

Implementação e verificadores importados de
[bhdbh/dotfiles](https://github.com/bhdbh/dotfiles/tree/795a06aa41afa72488310acf40de560c5c970a8e/drive-manager).

Para remover um kernel antigo específico e zerar o tempo do GRUB no Fedora:

```sh
bash ~/Documents/dotfiles/scripts/setup-boot.sh VERSAO_DO_KERNEL_ANTIGO
```

Esse comando pede sudo, recusa remover o kernel em uso, mantém a entrada de
resgate e salva a configuração anterior em `/var/backups/grub-no-delay.*`.

## Reconciliação e recuperação

A identidade da conexão combina dispositivo/UUID, o `boot_id` e o `diskseq`
do disco físico em sysfs, inclusive para volumes desbloqueados sobre USB.
`diskseq` permanece estável ao reiniciar os daemons e muda ao reconectar o
dispositivo. Montagens observadas ou confirmadas ficam em
`$XDG_STATE_HOME/drive-manager/mounts.json` (padrão `~/.local/state`), gravado por
substituição atômica. Uma conexão já montada não é montada automaticamente de
novo: uma desmontagem manual continua valendo. No próximo boot, o histórico
do boot anterior é descartado. Estado inválido causa erro explícito em vez
de sobrescrever a informação que evita remontagens.

Uma montagem pendente não é duplicada por novos sinais. Falhas permitem até
seis tentativas por conexão/processo, com esperas de 5, 10, 20, 40 e 60 segundos;
erros permanentes conhecidos não são repetidos. Uma nova conexão ou mudança
do proprietário D-Bus reinicia o orçamento de falhas, sem apagar o histórico
de montagens. Respostas atrasadas de tentativas antigas são descartadas.
As tentativas continuam sem diálogo de autenticação. Um comando de montagem
manual segue disponível independentemente desse orçamento.

Os sinais do UDisks são agrupados por 150 ms; a reconciliação de cinco em cinco
segundos permanece como recuperação de sinais perdidos e alterações locais
nos links. A montagem e a publicação do link não formam uma transação com o
Kidex: o indexador deve reagir à raiz disponível sem reconstruir a home.

Fedora atual oferece `diskseq`. Em kernels sem esse atributo, o fallback usa
`TimeMediaDetected` do UDisks, cuja estabilidade entre reinícios do daemon não
é garantida para toda mídia removível. Esse fallback não foi promovido a uma
garantia equivalente ao mecanismo do Fedora auditado.

Os testes usam montagens, D-Bus e relógio simulados e diretórios temporários:

```sh
python3 -B drive-manager/test_drive_manager.py
```

Referências: [diskseq no ABI do Linux](https://www.kernel.org/doc/Documentation/ABI/stable/sysfs-block),
[TimeMediaDetected do UDisks](https://storaged.org/doc/udisks2-api/latest/gdbus-org.freedesktop.UDisks2.Drive.html).
