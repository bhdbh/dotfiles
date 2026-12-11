# Calculadora do Anyrun

O plugin Rink exibe resultados com até seis casas decimais, arredondados,
sem zeros desnecessários, colchetes de dízimas, frações alternativas ou
rótulos de grandezas. Valores muito pequenos ou grandes usam `e`.

Exemplos de entrada (após o prefixo `=`):

| Entrada | Resultado |
| --- | --- |
| `3/2` | `1.5` |
| `16/3` | `5.333333` |
| `2/3` | `0.666667` |
| `2+2` | `4` |
| `200 * 15%` | `30` |
| `sqrt(2)` | `1.414214` |
| `log(2)` | `0.30103` |
| `ln(2)` | `0.693147` |
| `log(8, 2)` | `3` |
| `log2(8)` | `3` |
| `log10(1000)` | `3` |
| `sin(90 deg)` | `1` |
| `asin(1) to deg` | `90 degree` |
| `fac(5)` | `120` |
| `2^10` | `1024` |
| `1 meter to cm` | `100 centimeter` |

`log(x)` usa base 10; `ln(x)` usa base e; `log(x, base)` permite escolher a base.
As funções podem aparecer dentro de outras expressões, como `sqrt(log(10000))`.
Trigonometria aceita radianos e unidades explícitas como `deg`.
As funções e conversões nativas do Rink continuam disponíveis: a simplificação
se aplica à apresentação do resultado, sem uma lista de expressões permitidas.

Os resultados continuam editáveis no mesmo campo. Continuar uma conta usa
o valor arredondado exibido. Formatos pedidos explicitamente, como
`16/3 to fraction`, `255 to hex` e `1/11 to digits 10`, são preservados.

O arredondamento decimal usa os números racionais do Rink diretamente,
sem converter contas exatas para ponto flutuante. As conversões preservam
a escala e a unidade de destino.

Código: `anyrun/plugins/rink/src/lib.rs` e `everyday.rs`.

Validação a partir da raiz dos dotfiles:

```sh
cargo test --locked --release --manifest-path anyrun/Cargo.toml --package rink
bash scripts/setup-anyrun.sh
```
