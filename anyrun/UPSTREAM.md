# Origem

Fontes recuperados de [bhdbh/dotfiles](https://github.com/bhdbh/dotfiles/tree/795a06aa41afa72488310acf40de560c5c970a8e/anyrun),
commit `795a06aa41afa72488310acf40de560c5c970a8e`.

Os diretórios `anyrun`, `anyrun-prefix-provider` e `kidex` formam o setup
customizado anterior. O Anyrun e o provider compartilham o crate local
`anyrun-provider-ipc`; devem ser compilados e instalados juntos.
As licenças dos três projetos foram preservadas nos respectivos diretórios.

As configurações vieram de `home/.config/anyrun` e `home/.config/kidex.ron`
no mesmo commit. As adaptações locais ficam em `config/`, `system/`,
`scripts/` e `../scripts/setup-anyrun.sh`:

- Busca, expressão e sinal de igual do histórico usam peso 500, como os prefixos
  e descrições. Títulos e resultados usam peso 600.
- A lista ativa contém apenas Applications, Rink, Shell, Actions e Kidex,
  nessa ordem.
- Suspender usa o helper de bloqueio em TTY deste setup; sair usa `swaymsg exit`.
- Executáveis ficam em `~/.local/bin`, provider em `~/.local/libexec` e plugins
  em `~/.config/anyrun/plugins`.
- O Sway inicia os serviços e abre o launcher com Win+D.
- Notificações redundantes do campo vazio na abertura preservam o histórico
  inicial; apagar uma busca digitada continua esvaziando a lista.
- A calculadora aceita `log(x)` em base 10, inclusive em expressões aninhadas,
  preservando `log(x, base)` e as demais funções do Rink. O ajuste usa a árvore
  da expressão, sem converter números para texto antes de calcular.
- Os testes usam os caminhos deste repositório, o submenu atual `Confirm` /
  `Back`, a fonte de 15 px e as bordas de 3 px da configuração recuperada.
