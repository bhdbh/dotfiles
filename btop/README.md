# btop++ Zinc

`themes/zinc.theme` cobre todas as cores do btop++ 1.4.7, incluindo gráficos,
medidores e estados de processos. Usa os mesmos tons Zinc do Yazi e do Sway:
fundo zinc-950, texto zinc-300, bordas zinc-600 e seleção zinc-50 com texto
zinc-950. Nos gráficos de carga, valores maiores ficam mais claros.

Execute `bash scripts/setup-tui.sh` na raiz dos dotfiles. O tema é vinculado em
`~/.config/btop/themes/zinc.theme`, e o arquivo de configuração existente recebe
`color_theme = "zinc"`, `theme_background = true` e `truecolor = true`.
As demais preferências são preservadas. Reabra o btop para carregar o tema.
