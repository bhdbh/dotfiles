# Cursores

O tema ativo é **Bibata Modern Zinc**, em **24 px**, também usado por padrão
pelo instalador. Para reaplicar o tema já instalado:

```sh
bash scripts/setup-cursor.sh --skip-build
```

## Pixelarticons

As versões clara e escura, em **32 px**,
dos [cursores gratuitos do Pixelarticons](https://pixelarticons.com/free/svg-cursors/),
de Gerrit Halfmann (Halfmage), ficam instaladas lado a lado com o Bibata Modern
Zinc. O Bibata é preservado e serve de fallback para nomes sem equivalente.

Na raiz dos dotfiles, execute:

```sh
bash scripts/setup-cursor.sh --theme Pixelarticons-Dark
```

O instalador baixa os 51 desenhos disponíveis em PNG e SVG (102 arquivos) para
`~/.cache/pixelarticons-cursors/source`, verificando os SHA-256 registrados em
`pixelarticons/manifest.json`. `build-pixelarticons.py` usa Python 3 e PyCairo,
sem precisar do clickgen, para converter os PNGs originais para XCursor.
O tema inclui os PNGs originais de 32 px e versões reduzidas para 16 px por
vizinho mais próximo, sem suavização: cada bloco de 2 × 2 px vira 1 × 1 px.
As transparências originais são preservadas.
Os hotspots acompanham as pontas visíveis e os aliases atendem Sway, GTK,
Qt e XWayland. Os cursores de espera são estáticos, como os arquivos originais.

São instalados 38 cursores em cada tema, em
`~/.local/share/icons/Pixelarticons-Dark` e `Pixelarticons-Light`. A versão escura
usa os desenhos `-dark` onde o autor os oferece; setas de redimensionamento e
outros desenhos compartilhados mantêm suas cores originais.

Para reaplicar ou alternar entre temas já instalados:

```sh
bash scripts/setup-cursor.sh --skip-build --theme Pixelarticons-Dark
bash scripts/setup-cursor.sh --skip-build --theme Pixelarticons-Light
bash scripts/setup-cursor.sh --skip-build --theme Bibata-Modern-Zinc
```

O instalador sincroniza GTK 3/4, GSettings, Sway, XWayland, o fallback `default`
e o ambiente dos serviços do usuário; reinicia a Quickshell para aplicar as
mesmas preferências. Outros aplicativos já abertos podem precisar ser reabertos.
Preferências anteriores ficam em `~/.cache/cursor-settings/`; temas substituídos
recebem backup. Alternar para outro tema não remove os demais.

## Bibata Modern Zinc

Variante do [Bibata Modern](https://github.com/ful1e5/Bibata_Cursor), com borda
zinc-400 (`#a1a1aa`) e preenchimento zinc-600 (`#52525b`), seguindo a paleta Zinc
já usada nestes dotfiles. O fundo do relógio também usa zinc-600; os segmentos
coloridos das animações originais são preservados.

O tamanho da sessão é **24 px**. O tema inclui os tamanhos 16, 20, 24, 28, 32,
40, 48 e 64 px, os hotspots, aliases e tempos de animação do projeto original.

Na raiz dos dotfiles, execute:

```sh
bash scripts/setup-cursor.sh --theme Bibata-Modern-Zinc
```

O instalador usa Python 3, venv, PyGObject, Cairo e librsvg, disponíveis nesta
máquina Fedora. Em outra instalação, as dependências de renderização são
`python3-gobject`, `python3-cairo` e `librsvg2`. O clickgen 2.2.5 e suas dependências
são instalados em um venv no cache do usuário, sem modificar o Python do sistema.

Os fontes são fixados no commit `ddb09273cde49faeb6a32282660ff4293f52d6e0`
do Bibata, com SHA-256 do arquivo verificado antes da extração. `render-bibata.py`
substitui as três cores de personalização nos SVGs e gera PNGs de 256 × 256 px;
o clickgen usa o manifesto XCursor oficial para gerar o tema. O tema instalado
inclui a licença GPL-3.0 do Bibata.

O tema fica em `~/.local/share/icons/Bibata-Modern-Zinc`, com link em `~/.icons`
para clientes antigos. O `default/index.theme` instalado define o fallback; GTK 3/4 e GSettings
recebem as mesmas preferências. `57-cursor.conf` configura o Sway e o XWayland.
`environment.conf` define `XCURSOR_THEME` e `XCURSOR_SIZE` para serviços do usuário.

A Quickshell carrega essas variáveis pelo arquivo de ambiente do próprio serviço,
incluindo os cursores de mão dos itens clicáveis. O instalador recarrega
o Sway e reinicia a barra para aplicar o tema na sessão atual. Outros aplicativos
já abertos podem precisar ser reabertos. Os arquivos substituídos recebem backup.

Para reaplicar as preferências sem baixar ou reconstruir o tema:

```sh
bash scripts/setup-cursor.sh --skip-build --theme Bibata-Modern-Zinc
```

## Compilação e configuração gerada

`bash scripts/build-cursor.sh --theme NOME` prepara os artefatos no cache sem
selecionar ou instalar o tema. `setup-cursor.sh --from-build --theme NOME`
instala esses artefatos; `--skip-build` reaplica um tema já instalado.
`--no-activate` prepara os arquivos sem GSettings, importação de ambiente,
reload do compositor ou restart da barra.

`cursors/environment.conf` define o padrão do repositório. A escolha instalada
fica em `~/.config/environment.d/91-cursor.conf`; GTK 3/4, o fragmento Sway
`57-cursor.conf` e os índices `default/index.theme` são gerados no perfil.
Os antigos arquivos-fonte desses dois últimos destinos foram eliminados.
O instalador nunca reescreve os fontes do repositório; a aplicação de fontes
preserva a escolha instalada do cursor.
