# Slurp para as capturas

Fonte: [emersion/slurp v1.5.0](https://github.com/emersion/slurp/releases/tag/v1.5.0),
licença MIT. O arquivo oficial `slurp-1.5.0.tar.gz` tem SHA-256
`eeb282b2adc8db5614b852596340b69da6f3954cf6cfbdc4392da509c934208a`.

`keyboard-init.patch` ignora eventos de teclas e modificadores enquanto o mapa
do teclado ainda não foi recebido. Isso evita a falha em `xkb_state_update_mask`
observada nesta sessão, quando o Sway envia modificadores antes do keymap.
O problema é descrito em [sway#8169](https://github.com/swaywm/sway/issues/8169)
e [slurp#124](https://github.com/emersion/slurp/pull/124).

Instalação: `bash scripts/setup-screenshot.sh`. O binário e a licença ficam em
`~/.local/libexec/sway-screenshot`, sem substituir `/usr/bin/slurp`.
O script usa headers locais, ou extrai os RPMs assinados de desenvolvimento
do Fedora no cache, sem instalar pacotes no sistema.

A exclusão entre capturas é feita com `flock` em `screenshot.sh`, antes de abrir
qualquer overlay. O descritor do lock é fechado ao chamar `wl-copy`, para que
o processo que mantém o clipboard não impeça as capturas seguintes.
