# Fish

`conf.d/sway-login.fish` inicia o Sway no login interativo do kmscon na VT1,
definindo `XDG_CURRENT_DESKTOP=sway` e `XDG_SESSION_TYPE=wayland` apenas no processo
lançado. O shell de console conserva seu próprio ambiente.
Exige um terminal e ausência de uma sessão gráfica. A consulta de ambiente do
VS Code (`fish -i -l`, com `VSCODE_RESOLVING_ENVIRONMENT`) não inicia o desktop.
Isso evita compositores aninhados, divisões mostrando apenas wallpaper e o aviso
`Unable to resolve your shell environment in a reasonable time`.

Para instalar a partir da raiz dos dotfiles, preservando o arquivo anterior:

```sh
mkdir -p ~/.config/fish/conf.d
if test -e ~/.config/fish/conf.d/sway-login.fish; then
    mv ~/.config/fish/conf.d/sway-login.fish ~/.config/fish/conf.d/sway-login.fish.bak.$(date +%Y%m%d-%H%M%S)
fi
ln -s "$PWD/fish/conf.d/sway-login.fish" ~/.config/fish/conf.d/sway-login.fish
```

A mudança vale para novos shells. Não é necessário reiniciar o Sway.
Os testes usam um launcher simulado, sem abrir uma sessão gráfica:

```sh
fish --no-execute fish/conf.d/sway-login.fish
python3 -m unittest discover -s fish/tests -v
```
