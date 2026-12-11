# Yazi

O Yazi é o explorador padrão para `inode/directory`. O lançador `yazi.desktop`
abre pastas no Foot, tanto pelo Anyrun quanto pelas associações XDG.

`yazi.toml` abre `.txt` no Micro, outros textos no VS Code, áudio e vídeo no
mpv e imagens no swayimg. O Micro usa o terminal atual e devolve o controle ao
Yazi ao fechar. Para aplicar somente essas associações, execute
`bash scripts/setup-file-associations.sh`; detalhes em
[file-associations/README.md](../file-associations/README.md).

`theme.toml` usa a paleta [Zinc do Tailwind CSS](https://v3.tailwindcss.com/docs/customizing-colors),
igual à do Sway: fundo zinc-950, texto zinc-300, bordas zinc-600 e seleção
zinc-50 com texto zinc-950. Modos, permissões e marcadores também usam Zinc.
Os ícones de arquivos, diretórios, autocompletar e notificações estão desativados.
Abas e barra de status usam separadores retos `▐` e `▌`, mantendo o espaço
entre os blocos. O menu de atalhos usa a seta de texto `->`.
Os diálogos nativos do Yazi 25.5.31 têm cantos arredondados fixos, sem opção
de alteração pelo tema.
`zinc.tmTheme` aplica a mesma paleta às prévias de código.

A configuração corresponde ao Yazi 25.5.31 instalado: seção `[mgr]` e
`syntect_theme`. O fundo geral é herdado do Foot (`foot/foot.ini`).

O Foot usa Red Hat Mono Medium (peso 500) de 14 px e padding de 6 px. Foot e Fish usam Zinc nos
elementos neutros e cores do Tailwind para os estados: red para erro,
amber para aviso, green para sucesso e blue para informação. As cores ANSI
normais usam o tom 400 e as variantes bright usam o 500. No Fish, os estados
comuns usam 400; erros de sintaxe e cancelamento usam red-500.
`fish/conf.d/20-zinc.fish` configura o destaque de
sintaxe, o prompt e as sugestões do Fish.

Para instalar os ícones Nerd e os fallbacks de emojis, símbolos, matemática e
outros sistemas de escrita, execute `bash scripts/setup-font-fallbacks.sh`.
Detalhes em [fontconfig/README.md](../fontconfig/README.md).

Para instalar o seletor de arquivos e aplicar os temas do Yazi, btop++, Foot e Fish,
na raiz dos dotfiles:

```sh
bash scripts/setup-tui.sh
```

Com o portal já instalado, `bash scripts/setup-tui.sh --skip-build` reaplica a
configuração sem recompilar. Arquivos substituídos recebem backup `.bak.*`.
Reabra o Yazi e o btop para carregar os temas; novos terminais Foot e sessões
Fish carregam os ajustes. No Fish aberto, use `source ~/.config/fish/conf.d/20-zinc.fish`.
A configuração existente do btop é preservada, alterando somente
`color_theme`, `theme_background` e `truecolor`.

O [portal](../xdg-desktop-portal-termfilechooser/README.md) abre diálogos de abrir,
salvar e selecionar pastas no Yazi. `Enter` confirma o arquivo; `Espaço` marca
vários arquivos antes de confirmar. Para escolher uma pasta, entre nela e use
`q`; `Q` cancela. Ao salvar, o portal cria um arquivo temporário com instruções:
se necessário, renomeie-o com `r` e confirme com `Enter`.
