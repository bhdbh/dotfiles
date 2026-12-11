# Fontes para terminal e web

A interface usa Red Hat Text e o alias `monospace` usa Red Hat Mono.
O Foot tem configuração própria em `foot/foot.ini` e usa **Symbols Nerd Font
Mono** como fallback para ícones dos aplicativos de terminal.
No Yazi, os ícones estão desativados para manter a interface minimalista.

Os fallbacks do Fontconfig também atendem navegadores e aplicativos que usam
as famílias `sans-serif`, `serif`, `system-ui`, `monospace` e `emoji`.

- Noto Color Emoji fornece emojis coloridos. O instalador aproveita a versão
  existente quando disponível.
- Noto Sans Symbols, Symbols 2, Noto Sans Math, Noto Music e Symbola oferecem
  símbolos, caracteres matemáticos e notação musical.
- Noto Sans CJK e Noto Sans Mono CJK cobrem chinês, japonês e coreano.
- As famílias Noto Sans cobrem escritas árabe, hebraica, indianas, do sudeste
  asiático, etíope, armênia, georgiana, mongol, cherokee e outras. O conjunto
  também inclui Noto Serif Tibetan e Noto Nastaliq Urdu.
- DejaVu Sans, Serif e Sans Mono ampliam a cobertura para texto e terminal.

Para a web, o instalador inclui Roboto, Inter, Open Sans, Lato, Montserrat e
Source Sans 3. Os aliases do Fontconfig usam alternativas livres para nomes
comuns do Windows e do macOS.

| Família pedida pelo site | Fonte usada |
| --- | --- |
| Segoe UI | Selawik |
| Arial, Times New Roman, Courier New | Liberation Sans, Serif e Mono |
| Helvetica Neue | Nimbus Sans |
| Verdana, Georgia, Trebuchet MS | DejaVu Sans, Noto Serif e Source Sans 3 |
| Tahoma | Tahoma do Wine |
| Calibri, Cambria, Consolas | Carlito, Caladea e Cascadia Mono |
| Apple Color Emoji, Segoe UI Emoji | Noto Color Emoji |
| Segoe UI Symbol | Noto Sans Symbols 2 |

O comando instala as fontes extras no perfil do usuário, sem sudo.

```sh
bash scripts/setup-font-fallbacks.sh
```

O script baixa Symbols Nerd Font e Symbols Nerd Font Mono do release oficial
Nerd Fonts 3.5.1 e Selawik do repositório da Microsoft, com SHA-256 fixado.
Para as demais fontes, baixa RPMs dos repositórios configurados do Fedora,
verifica suas assinaturas e extrai as fontes e licenças em
`~/.local/share/fonts/dotfiles-fallbacks`.
Famílias já instaladas são reutilizadas. O script instala
`61-web-compat.conf` no perfil e atualiza o cache do Fontconfig. Para atualizar
os arquivos extraídos do Fedora, remova o subdiretório da família
correspondente em `dotfiles-fallbacks` e execute o script novamente.

`bash scripts/setup-fonts.sh` instala os extras junto com a configuração
completa de fontes da interface, Foot e Sway. Para carregar os ajustes,
reabra os terminais e reinicie os navegadores. Sites com fontes próprias
continuam controlando sua tipografia.
