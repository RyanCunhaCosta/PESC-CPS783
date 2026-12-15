# Taxonomia das variantes

## Princípios

1. **O nome descreve os campos.** Ele é montado a partir de `construtiva`, `algoritmo`, `estrutura`, `inercia` e
   `extras`, e `tests/test_variants.py` confere que o nome de cada arquivo bate com os parâmetros que ele declara.
   Cada registro de rodada grava o nome e os parâmetros completos.
2. **Um idioma só (inglês)** nos nomes de arquivos, pastas e tokens. O texto dos documentos segue em português.
3. **Extras em ordem alfabética**, sempre. Qualquer combinação tem um único nome canônico.
4. **Cada eixo é um campo próprio.** Por exemplo, a ordem de atendimento do PSO-Y por custo é o extra `ord_cost`,
   e não uma letra a mais na estrutura.
5. **Nomes seguros como nome de pasta:** só letras, números, `_` e `-`, sem espaço nem `:`.

## Campos

| Campo | Valores | Padrão | Vale para |
|---|---|---|---|
| `construtiva` | `G` gulosa por custo de transporte; `T` a mesma gulosa com os empates sorteados (usada só no TS); `D` gulosa por demanda decrescente; `R` aleatória viável | `G` | TS e PSO |
| `algoritmo` | `TS`, `PSO` | n/a | todos |
| `estrutura` | `Y` só abertura (`y`); `YP` abertura e prioridade; `YPL` abertura, prioridade e busca local | n/a | só PSO |
| `inercia` | `w_9to4_lin`, `w_9to4_exp`, `w_9to4_quad`, `w_7_const`, `w_adapt` | `w_9to4_lin` | só PSO |
| `extras` | conjunto de tokens (tabela abaixo) | vazio | conforme o token |

## Regra de montagem do nome

```
<construtiva>-<algoritmo>[-<estrutura>-<inercia>][-<extra>-<extra>...]
```

- O hífen separa campos; o `_` fica dentro de um campo.
- Para o PSO, `estrutura` e `inercia` sempre aparecem, mesmo no valor padrão. Para o TS, não existem.
- Os extras vêm depois, em ordem alfabética.
- A construtiva aparece sempre no início, mesmo sendo `G`.

## Tokens dos extras

| Token | Significado | Vale para | Hipótese |
|---|---|---|---|
| `bin_vel` | abertura sorteada por `sig(v)`, em vez de `sig(x)` | PSO | H10 |
| `coef_lin` | c1 e c2 variando linearmente no tempo | PSO | H7 |
| `close` | busca local com movimento de fechar uma facilidade | PSO (YPL) | H9 |
| `n22` | vizinhança N2_2 (troca parcial) além de N1 e N2, como movimentos separados | TS | H11 |
| `n2flex` | troca única por par de clientes, total ou parcial (a melhor das duas) | TS | H14 |
| `pr` | path relinking sobre a elite ao fim do prazo, com até J/10 segundos a mais | TS e PSO | H18 |
| `pr_e5`, `pr_e50` | path relinking com elite de 5 ou 50 soluções, em vez de 20 | PSO | H21 |
| `pr_mix` | path relinking sobre a elite de três configurações da Busca Tabu (J/3 cada) | TS | H20 |
| `pr_per` | além do final, três path relinkings dentro do prazo J, cujo resultado entra no enxame | PSO | H22 |
| `pr_pso` | path relinking sobre a elite da Busca Tabu (J/2) e do PSO-YP (J/2) | TS (híbrida) | H20 |
| `pr_rand` | path relinking com a guia sorteada, em vez da mais distante | PSO | H21 |
| `t110` | prazo de 1,1 J, sem path relinking (controle de tempo do `pr`) | TS e PSO | H19 |
| `p50`, `p100` | enxame com 50 ou 100 partículas, em vez de 30 | PSO | H17 |
| `ord_cost` | ordem fixa de atendimento por custo, em vez de demanda | PSO (só `Y`) | H2 |
| `restart` | reinício dos piores por estagnação | PSO | H8 |
| `relink` | path relinking entre soluções elite | PSO e TS | H12 |
| `tabu_jc20` | lista tabu com (J + C)/20 posições, em vez de 8 | TS | H16 |

## Alias curto, para gráficos e legendas

Regra: `<algoritmo>[-<estrutura>]` seguido, entre parênteses, só do que **difere do padrão**
(construtiva diferente de `G`, inércia diferente de `w_9to4_lin`, extras), separado por `+`.
O nome completo fica nas tabelas e nos arquivos.

## Tabela de nomes

A tabela com todas as variantes (nome, alias, campos, hipótese, baseline e status) é **gerada** a partir dos
arquivos de `src/experiments/variants/` e fica em [`docs/experiments/index.md`](index.md). Para atualizá-la depois de criar ou editar
uma variante, rode `uv run cflp-variants`; um teste avisa quando o arquivo estiver desatualizado.
