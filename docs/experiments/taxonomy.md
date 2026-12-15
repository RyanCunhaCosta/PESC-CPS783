# Taxonomia das variantes (versão revisada)

## Princípios

1. **A fonte da verdade são os campos, não o texto do nome.** Cada registro de rodada grava
   `construtiva`, `algoritmo`, `estrutura`, `inercia` e `extras` como campos separados. O nome é só um
   rótulo gerado a partir deles. Tabelas e gráficos filtram pelos campos.
2. **Um idioma só (inglês)** nos nomes de arquivos, pastas e tokens. O texto dos documentos segue em português.
3. **Extras em ordem alfabética**, sempre. Qualquer combinação tem um único nome canônico.
4. **Cada eixo é um campo próprio.** A ordem de atendimento do PSO-Y deixou de ser uma letra da
   estrutura (`Yc`) e virou o extra `ord_cost`.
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
arquivos de `src/experiments/variants/` e fica em [`experiments/index.md`](index.md). Para atualizá-la depois de criar ou editar
uma variante, rode `uv run cflp-variants`; um teste avisa quando o arquivo estiver desatualizado.

## O que mudou em relação à versão anterior

| Antes | Agora | Motivo |
|---|---|---|
| `Yc` (letra da estrutura) | `Y` + extra `ord_cost` | a ordem de atendimento é um eixo próprio |
| `rst` | `restart` | um idioma só |
| `fch` | `close` | um idioma só |
| `pr` | `relink` | um idioma só |
| `N22` | `n22` | mesma caixa de todos os extras |
| `w_adapt-fch-rst` | `w_adapt-close-restart` | extras em ordem alfabética |
| nome como fonte da verdade | campos como fonte da verdade | evita decodificar o nome por texto |
| só o nome completo | nome completo e alias curto | legendas de gráfico legíveis |

## Padronização em inglês (2026-12-04)

Os nomes de arquivos e pastas do projeto passaram a ser todos em inglês, inclusive os tokens dos nomes das
variantes (que viram nomes de arquivo e de pasta de resultados).

Tokens dos nomes das variantes:

| Antes | Agora |
|---|---|
| `inr_9to4_lin`, `inr_9to4_exp`, `inr_9to4_quad` | `w_9to4_lin`, `w_9to4_exp`, `w_9to4_quad` (`w` é o peso de inércia) |
| `inr_7_cte` | `w_7_const` |
| `inr_adp` | `w_adapt` |
| `fecha` | `close` |
| `reinicio` | `restart` |
| `ord_custo` | `ord_cost` |

Em consequência, a ordem alfabética dos extras passou a ser `bin_vel`, `close`, `coef_lin`, `n22`, `ord_cost`,
`relink`, `restart`. Os tokens que já eram compreensíveis em inglês ficaram (`G`, `D`, `R`, `Y`, `YP`, `YPL`, `lin`,
`exp`, `quad`, `bin_vel`, `coef_lin`, `n22`, `relink`).

Pastas e arquivos:

| Antes | Agora |
|---|---|
| `src/evaluation/campanha/` | `src/experiments/` (e `variantes.py` virou `variants.py`, hoje `variant_info.py`) |
| `experiments/variantes/` | `src/experiments/variants/` |
| `hipoteses.md`, `experimentos.md`, `taxonomia.md` | `hypotheses.md`, `experiments.md`, `taxonomy.md` |
| `plano_experiments.md`, `diagrama_variacoes.md`, `indice.md` | `plan.md`, `variations_diagram.md`, `index.md` |
| `tests/test_campanha.py`, `test_experimentos.py`, `test_variantes.py` | `test_campaign.py`, `test_variants.py`, `test_variant_info_cli.py` (na v1.1 os testes passaram a espelhar `src/`) |
| `tests/referencia_decodificador.py`, `referencia_renan.py` | `tests/references/decoder.py`, `renan.py` |
| `notebooks/trabalho.ipynb`, `notebooks/historico/` | `notebooks/assignment.ipynb`, `notebooks/history/` (e `busca_tabu_renan*.ipynb` virou `tabu_search_renan*.ipynb`) |
| `docs/moodle/aulas`, `material`, `trabalho` | `docs/moodle/lectures`, `readings`, `assignment` (`enunciado.md` virou `statement.md` e `criterios_avaliacao.md` virou `grading_criteria.md`) |
| `data/outputs/tables/resumo.csv` e `resumo.md` | `summary.csv` e `summary.md` |
| `data/outputs/runs/<nome>/<instância>/semente_NN.json` | `seed_NN.json` |
| `data/outputs/runs_substituidas_2026-12-02/` | `data/outputs/runs/_replaced/2026-12-02/` (unificada com `runs/`; `I_600_cauda_4_processos` virou `I_600_tail_4_processes`) |
| `data/outputs/rodar_pc.log` e `rodar_pc2.log` (logs locais, fora do git) | `run_pc.log` e `run_pc2.log` |

As pastas de resultados das variantes do PSO passaram a `G-PSO-Y-w_9to4_lin`, `G-PSO-YP-w_9to4_lin` e
`G-PSO-YPL-w_9to4_lin`, e o campo `mh` de cada registro acompanhou (650 registros conferidos: todos os outros campos
são idênticos).

Comandos e opções:

| Antes | Agora |
|---|---|
| `cflp-rodar`, `cflp-tabela`, `cflp-variantes`, `cflp-diferenca` | `cflp-run`, `cflp-table`, `cflp-variants`, `cflp-diff` |
| `--instancias`, `--mh`, `--sementes`, `--fator-tempo` | `--instances`, `--variants`, `--seeds`, `--time-factor` |
| `--processos`, `--saida`, `--hipotese`, `--listar`, `--rodadas` | `--processes`, `--output`, `--hypothesis`, `--list`, `--runs` |
| `python -m src.experiments rodar`, `tabela`, `variantes`, `diferenca` | `run`, `table`, `variants`, `diff` |

**Não foram renomeados:** os arquivos de terceiros (PDFs e notebooks do curso em `docs/moodle/lectures`,
`readings` e `assignment`, e os artigos em `docs/articles`, que mantêm o nome original), os identificadores no código
e o texto dos documentos.

## Migração dos resultados já rodados

**Aplicada em 2026-12-04.** As pastas de `data/outputs/runs/` foram renomeadas, e cada registro passou a
gravar o campo `parametros` (o `PARAMETROS` do experimento) além do `mh`, que agora é o nome canônico:

| Pasta antiga | Pasta nova |
|---|---|
| `TS-G` | `G-TS` |
| `TS` | `R-TS` |
| `PSO-Y` | `G-PSO-Y-w_9to4_lin` |
| `PSO-P` | `G-PSO-YP-w_9to4_lin` |
| `PSO-H` | `G-PSO-YPL-w_9to4_lin` |

Conferido nos 650 registros: todos os campos (custos, tempos, solução, curva de convergência, `data_hora`) são
idênticos aos antigos, exceto `mh` e `parametros`. Os parâmetros gravados nos registros migrados são os atuais
dos arquivos de `src/experiments/variants/`, que reproduzem a configuração usada nas rodadas originais (30 partículas, c1 e c2
em 2,0, inércia de 0,9 a 0,4, parada só por tempo). Os números da tabela-resumo não mudaram.

## Validações sugeridas (testes)

- O nome gerado a partir dos campos é único para cada combinação.
- O nome lido de volta dá os mesmos campos (ida e volta).
- Os extras de qualquer nome estão em ordem alfabética.
- Todo nome usa só letras, números, `_` e `-`.
