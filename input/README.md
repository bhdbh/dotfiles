Configuração persistente do IBus no Sway, com input-method-v2 nativo do Wayland.

- Padrão: `xkb:us:intl:eng`, US International com dead keys.
- Segunda opção: `xkb:br::por`, Português (Brasil), ABNT2.
- Troca: `Super+Espaço`.
- US: `'` seguido de `c/C` produz `ç/Ç`.
- US: `Shift+'` produz `"` imediatamente; `AltGr+Shift+'` mantém o trema como dead key.

Na raiz destes dotfiles, execute:

```sh
bash scripts/setup-input.sh
```

O instalador cria todos os links, carrega as preferências e aplica a configuração
na sessão atual. Só usa sudo se faltarem pacotes. Arquivos e links anteriores são
preservados com sufixo `.bak.DATA-PID`; executar novamente não duplica os links.
Os arquivos em `~/Projects/dotfiles/input` deixam de ser usados pelos links ativos.

A entrada única `sway/scripts/start-session.sh` importa o ambiente antes dos
serviços e inicia `ibus-sway.service` como parte do ciclo Sway. Reload conserva
o processo já ativo. O serviço supervisiona o painel Wayland e seu daemon,
reiniciando-os se encerrarem enquanto o Sway continua ativo. As regras de Compose
são instaladas tanto em `~/.XCompose` quanto em `~/.config/ibus/Compose` para os
aplicativos e o IBus usarem a mesma cedilha. O layout XKB personalizado fica em
`~/.config/xkb`, sem alterar arquivos da distribuição.

Para verificar:

```sh
systemctl --user status ibus-sway.service
ibus engine
journalctl --user -u ibus-sway.service -b
```

Uma nova sessão garante que todos os aplicativos recebam as variáveis de ambiente.

Referências:
- https://github.com/ibus/ibus/wiki/WaylandDesktop#sway-desktop-environment
- https://xkbcommon.org/doc/current/custom-configuration.html

O diagnóstico dos reinícios observados e os limites da investigação estão em
[SESSION.md](../sway/SESSION.md#ibus-observado). Não há evidência suficiente para
atribuir sua causa aos avisos de engine/GDK ou remover a supervisão.

`setup-input.sh --no-activate` instala arquivos sem aplicar preferências dconf
ou reiniciar IBus. Execute depois `setup-input.sh` sem a flag para aplicar
`ibus.dconf` e ativar o componente; somente entrar novamente não aplica esse
estado dconf pendente.
