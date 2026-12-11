# Anyrun

Launcher customizado com paleta Zinc, Scientifica em 22 px, painel de 480 px e
grade de 3 px. Abre no monitor do ponteiro, com
HDMI-A-1 preferido e eDP-1 como alternativa quando o ponteiro não está disponível.

**Win+D** abre; **Esc** fecha; **Tab / Shift+Tab** navegam; **Enter** seleciona.
Digitar **?** mostra a referência dos prefixos.

| Entrada | Função |
| --- | --- |
| Sem prefixo | Busca de aplicativos e arquivos |
| `>` | Aplicativos mais usados; `> nome` pesquisa aplicativos |
| `#` | Pastas mais usadas; `# nome` pesquisa pastas |
| `@` | Arquivos mais usados; `@ nome` pesquisa arquivos |
| `:` | Suspender, sair, reiniciar e desligar, com confirmação |
| `$` | Comandos mais usados; `$ comando` executa no shell |
| `=` | Histórico de cálculos; `= expressão` calcula com Enter |
| `?` | Ajuda dos prefixos |

Espaços depois do prefixo são opcionais. São exibidos até seis resultados;
a ajuda tem sete linhas. Enter calcula no próprio campo sem fechar o launcher.
O resultado pode ser usado para continuar a conta. O histórico apresenta
`expressão = resultado`, com a expressão e o sinal de igual em Medium (500)
e o resultado em Bold (700).
Busca, prefixos e descrições também usam peso 500; as descrições mantêm o itálico.

A calculadora aceita funções como `log(2)`, `ln(2)`, `sqrt(2)`, `sin(90 deg)`
e `fac(5)`, mantendo a saída decimal simples. `log(x)` usa base 10 e
`log(x, base)` permite outra base. Exemplos em [docs/calculator.md](docs/calculator.md).

O histórico geral e os históricos por prefixo ficam em `~/.local/state/anyrun/`.
Ao abrir, os itens recentes permanecem visíveis até começar uma busca.
Apagar uma busca já digitada esvazia a lista.
Arquivos e pastas têm submenu para abrir e copiar caminhos. O Kidex acompanha
alterações na home e montagens USB acessíveis. Ocultos, dependências, caches
e arquivos temporários são excluídos por `config/search.ignore`.
Abrir usa as associações atuais do `xdg-open`.

## Instalação

Na raiz dos dotfiles:

```sh
bash scripts/build-anyrun.sh                         # somente compila
bash scripts/setup-anyrun.sh --skip-build --no-activate # instala sem ativar
```

`build-anyrun.sh` compila os três projetos com seus lockfiles, sem instalar ou
ativar serviços. `setup-anyrun.sh` instala apenas os cinco plugins configurados;
sem `--skip-build`, também prepara dependências e chama a compilação.
`--no-activate` preserva a sessão e os serviços; a ativação ocorre no próximo login.
Sem essas opções, o instalador mantém a aplicação imediata documentada abaixo.
Preserva configurações anteriores com backup, cria os links, habilita o Kidex,
inicia o daemon e recarrega o Sway. Reaplicar um build existente:

```sh
CARGO_TARGET_DIR="$HOME/.cache/anyrun-build" bash scripts/setup-anyrun.sh --skip-build
```

`ANYRUN_SYSROOT` permite usar dependências GTK extraídas de RPMs oficiais,
sem instalação como root. Nesse modo a biblioteca `libgtk4-layer-shell.so.0`
é instalada em `~/.local/lib/anyrun`, carregada pelo RPATH relativo do executável.
Rust/Cargo e o compilador C precisam estar disponíveis.

`config.ron` e `kidex-indexer.ron` são templates: o instalador substitui
`@HOME@` e `@CONFIG_HOME@` pelos caminhos locais. As outras configurações,
incluindo `style.css`, são links diretos. Depois de alterar o CSS:

```sh
systemctl --user restart anyrun.service
```

Diagnóstico: `systemctl --user status anyrun.service kidex.service` e
`journalctl --user -u anyrun.service -u kidex.service`.
A origem dos fontes e as adaptações estão em [UPSTREAM.md](UPSTREAM.md).

## Validação

Instalação conferida com 103 verificações de integração dos prefixos, 30 testes
unitários e testes da calculadora, busca e confirmação de ações em Sway isolado.
Também foram verificados as exclusões e a recarga do índice e os limites dos
históricos. A configuração atual usa peso 500 na busca, expressões, iguais,
prefixos e descrições, com peso 700 nos títulos e resultados.

Os scripts de interface em `../anyrun-prefix-provider/tests/` aceitam
`CARGO_TARGET_DIR` e, opcionalmente, `ANYRUN_TEST_BINARY` para executar um
binário de testes já compilado sem refazer o build dentro do compositor.

## Simplificação e limites

As correções de IPC, indexação, lançamento de aplicativos e cache de moedas,
com seus limites e decisões pendentes, estão em
[docs/architecture-refactor.md](docs/architecture-refactor.md).
