# Console e senha do disco

O kmscon usa a mesma fonte bitmap `eurlatgr` 8×16 de `/etc/vconsole.conf`,
paleta VGA (cinza `#aaaaaa` sobre preto) e nenhum cursor de mouse. A altura é
fixa, sem a seleção automática de tamanho por resolução. O kmscon continua
responsável pelo console e mantém o login e o fallback para getty do Fedora.

O tema Plymouth `tty-rice` apresenta no canto superior esquerdo:

```text
Disk Password: 
```

O texto usa pixels da própria fonte do console, com cursor de sublinhado
piscante. A digitação fica invisível: o tema ignora a contagem de caracteres,
sem eco, asteriscos ou avanço do cursor. A coleta e a entrega da senha
continuam com o Plymouth e o systemd-cryptsetup.

Perguntas que não são senhas e mensagens enviadas ao Plymouth continuam
visíveis, em fonte monoespaçada cinza. Mensagens ficam duas linhas abaixo do
prompt. Não há logotipo, animação ou barra de progresso. Esc continua sendo
o mecanismo do Plymouth para mostrar os detalhes e o prompt de contingência
do sistema; esse modo não recebe o texto personalizado do tema.

## Instalação

Na raiz dos dotfiles:

```sh
bash scripts/setup-boot-console.sh
```

O instalador pede sudo, instala os plugins `script` e `label` do Plymouth,
gera as imagens a partir da fonte instalada e seleciona o tema. Uma configuração
do dracut mantém o módulo Plymouth nas próximas imagens geradas.

Todos os kernels regulares que têm imagem em `/boot` são reconstruídos em
arquivos temporários e verificados antes da substituição. As imagens de rescue
são preservadas. O script não reinicia o kmscon nem a máquina, pois reiniciar
o console poderia encerrar a sessão gráfica. O visual completo entra no
próximo boot.

As configurações anteriores, o tema anterior com esse nome (se existir) e os
initramfs ficam em `/var/backups/console-rice.XXXXXXXX`. O caminho exato é
impresso junto ao comando de restauração:

```sh
sudo bash /var/backups/console-rice.XXXXXXXX/restore.sh
```

Uma falha na instalação restaura automaticamente esses arquivos. Pacotes
instalados permanecem disponíveis. Para restaurar depois, use o backup da
instalação mais recente; ele contém as imagens dos kernels daquela instalação.

## Arquivos e validação

- `kmscon.conf`: fonte PSF e paleta VGA do console.
- `plymouth/`: tema e callbacks de apresentação do Plymouth.
- `render-prompt.py`: gerador de PNG sem dependências externas, usando a
  tabela Unicode do PSF1 para localizar cada glifo.

É possível gerar os dois PNGs sem sudo e sem tocar no boot:

```sh
python3 boot-console/render-prompt.py --output-dir /tmp/tty-rice-preview
bash -n scripts/setup-boot-console.sh
```

O instalador inclui o aviso de autoria de `eurlatgr` e a licença GPL fornecidos
pelo pacote `kbd` junto aos PNGs gerados. Referências:
[configuração do kmscon](https://github.com/kmscon/kmscon/blob/main/scripts/etc/kmscon.conf.example)
e [scripts do Plymouth](https://wiki.freedesktop.org/www/Software/Plymouth/Scripts/).

## Manutenção de GRUB e kernels

O visual não exige remover kernels. `scripts/setup-boot.sh timeout` configura
somente o tempo do menu, sem trocar o kernel padrão. Para remover uma versão
explicitamente escolhida, use `scripts/setup-boot.sh remove-kernel VERSAO`.
O comando legado `scripts/setup-boot.sh VERSAO` continua disponível e combina
as duas operações, incluindo selecionar o kernel em uso como padrão.

As operações fazem backup da configuração do GRUB e listam os kernels
anteriores; esse backup não reinstala pacotes removidos. Todos os modos de
alteração exigem root. `--help` apenas mostra a interface, sem pedir sudo.
