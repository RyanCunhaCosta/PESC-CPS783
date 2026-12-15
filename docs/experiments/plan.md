# Plano: um arquivo por experimento em `src/experiments/variants/`

## Decisões

1. **Um arquivo por variante (combinação)**, na pasta `src/experiments/variants/` da raiz. O nome do arquivo é o nome
   canônico (ver `experiments/taxonomy.md`) em minúsculas, com `-` trocado por `_`.
2. **Sem camada `Variante`.** O arquivo importa os pedaços e monta a configuração, tudo explícito.
3. **Molde fixo**, igual em todos os arquivos:
   - docstring com `Hipótese`, `Baseline`, `Diferença`, `Autor` e as seções `Nocional`, `Objetivo` e
     `Referências`;
   - `NOME`: nome canônico da taxonomia;
   - `CONSTRUTIVA`: `gulosa`, `demanda` ou `aleatoria`, todas com a assinatura `(inst, semente)`;
   - `PARAMETROS`: `ParametrosTS(...)` ou `ParametrosPSO(...)`, **sem valores padrão**, tudo declarado;
   - `executar(inst, semente, tempo_limite)`: só junta as peças.
4. **TS e PSO recebem a construtiva e a semente** e constroem a solução inicial por dentro, o que deixa os
   dois `executar` com a mesma forma:
   - TS: `busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)`
   - PSO: `pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)`
5. **Construtiva e BIni:** a construtiva produz a solução inicial do TS e a **partícula semente** do PSO. O
   BIni é o custo dessa solução nos dois algoritmos. Em `R-PSO-YPL`, a semente é uma solução aleatória viável.
   Um enxame sem nenhuma semente seria outra variante, com outro nome.
6. **Pasta renomeada:** `src/evaluation/experiments` virou `src/evaluation/campaign`.
7. **Registro:** o carregador guarda `NOME → módulo`. Cada rodada grava `NOME` e `PARAMETROS` (via `asdict`).

## Exemplo de arquivo (alvo, depois da Fase 2)

```python
"""PSO híbrido com busca local de fechamento de facilidade.

Hipótese: H9 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: busca_local passa de N1+N2+troca parcial para essas três mais o fechamento.
Autor: Ryan Costa, 2026-12-04

Nocional
    ...
Objetivo
    ...
Referências
    - Al-Arbo e Al-Arbo (2026), IJIES 19(4), seção 3.2. docs/articles/Adaptive Random-key ... .pdf
"""

NOME = "G-PSO-YPL-w_9to4_lin-close"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, busca_local=BuscaLocalGbest(passadas=5, fechamento=True))
```

Na v1.1 os parâmetros ficaram agrupados (`dinamica`, `codificacao` e os recursos opcionais `busca_local`,
`reinicio`, `relink`, `path_relinking`), cada variante deriva do baseline com `dataclasses.replace` e
`executar` só é declarado quando a variante tem protocolo próprio; ver `CONTRIBUTING.md`.

## Fases

| Fase | O que fazer | Status |
|---|---|---|
| 0 | Fechar as decisões acima. | **feita** |
| 1 | Renomear `src/evaluation/experiments` para `campaign` (código, testes, `pyproject.toml`, README, CONTRIBUTING). | **feita** (testes passam; sem commit) |
| 2 | Refatorar os algoritmos: `ParametrosTS`; `ParametrosPSO` sem padrões; `pso()` e `busca_tabu()` recebem `construtiva` e `semente`; construtivas com a assinatura `(inst, semente)`; parada só por tempo. Criar `src/experiments/variants/`, o carregador, o `_modelo.py` e os arquivos das 5 variantes já rodadas. | **feita** (80 testes passam; sem commit) |
| 3 | Migrar `data/outputs/runs/` para os nomes novos e gravar `NOME` e `PARAMETROS` em cada registro. | **feita** (650 registros conferidos; sem commit) |
| 4 | Criar um arquivo-esqueleto para cada variante planejada (docstring e parâmetros previstos), marcado como não implementado e fora do `--variants` padrão. | **feita** (16 esqueletos; 198 testes passam; sem commit) |
| 5 | Gerar a tabela de nomes e a de experimentos a partir dos arquivos; `cflp-run --list` e `--hypothesis`; `cflp-diff A B`. | **feita** (`experiments/index.md` gerado; sem commit) |
| 6 | Implementar as variantes, uma a uma. | **feita** (as 16 implementadas em 2026-12-04; rodadas do piloto das 14 últimas em andamento; sem commit) |

## Esqueletos (Fase 4, removidos na v1.1)

Cada variante planejada tem um arquivo em `src/experiments/variants/` com `IMPLEMENTADO = False`. O arquivo tem o docstring
completo (hipótese, baseline, diferença, nocional, objetivo, referências), a seção `Configuração prevista` (o que
a variante vai declarar) e a seção `Pendente` (o que falta no código), mas não tem `CONSTRUTIVA`, `PARAMETROS`
nem `executar`, porque dependem de código que ainda não existe. O catálogo os lista em `PLANEJADOS` e não os
roda; `cflp-run --variants <planejada>` dá erro. Como todas as variantes foram implementadas, a v1.1 removeu
`IMPLEMENTADO`, `PLANEJADOS` e os testes de esqueleto.

Duas variantes não precisavam de código novo e já foram implementadas (2026-12-04): `G-PSO-YPL-w_7_const` (`w_inicial =
w_final = 0,7`) e `R-PSO-YPL-w_9to4_lin` (construtiva `aleatoria`). Os arquivos delas têm o molde completo e não têm
`IMPLEMENTADO = False`; falta rodar as rodadas do piloto.

## Ajustes de configuração previstos

- `ruff`: ignorar `D103` em `experiments/**` (a função `executar` não precisa de docstring).
- `pyproject.toml`: incluir `experiments` em `packages` se a pasta precisar ir no pacote instalado.
- Criar `experiments/__init__.py`.

## Testes de estrutura (Fase 2)

- Todo arquivo de `src/experiments/variants/` define `NOME`, `CONSTRUTIVA`, `PARAMETROS` e `executar`.
- O nome do arquivo bate com `NOME`, e `NOME` segue a taxonomia (ida e volta).
- `PARAMETROS` é do tipo certo para o algoritmo do nome.
- O docstring tem as linhas `Hipótese:`, `Baseline:`, `Diferença:` e `Autor:` e as seções `Nocional`, `Objetivo`
  e `Referências`.
- O baseline citado existe como outro arquivo.
- Os nomes são únicos.

## Decisões da implementação (Fase 6)

- **N2_2 (`n22`)** é a troca parcial (`partial_swap.py`), a variante do N2 que o repositório já tinha. Movimento
  `(c1, c2, f1, f2, q)`, gerado só quando as duas cargas diferem (se forem iguais, é o N2).
- **Construtiva `D` (`demanda`)**: mesma ordem de abertura da gulosa, clientes por demanda decrescente. É viável nas 13
  instâncias, mas o BIni é bem pior que o da gulosa (próximo ao da aleatória).
- **`ord_cost`**: ordem global por `min_j c_ij`, uma aproximação da gulosa (que ordena por custo para cada facilidade).
- **Inércia**: `exp` usa taxa 3; `quad` é `w_i + (w_f - w_i) f²`; `adapt` usa a faixa [0, 1] do artigo (`w_inicial=1,0`,
  `w_final=0,0`) e a fração de partículas que melhoraram o pbest na iteração anterior.
- **`bin_vel`**: PSO binário clássico no bloco de abertura (bit sorteado com `sig(v)`), sem recalibrar `vmax` e `xlim`.
- **`restart`**: limite de 100 iterações (o do artigo, 10, reiniciaria quase sempre: o gbest passa mais de 99% das
  iterações em sequências sem melhoria de 10 ou mais, medido na I_50 e na I_300) e 40% das partículas.
- **`close`**: fechamento de facilidade na busca local, no núcleo numba (`fechar_facilidade`).
- **`relink`**: período de 10 iterações, 5 elites e até 10 pontos por caminho, no vetor de abertura
  (`src/heuristics/relinking/opening_space.py`); no PSO o melhor ponto só entra na melhor solução da rodada, e na Busca Tabu a busca
  continua do ponto se ele superar a melhor solução.
- **Combinação (`w_adapt-close-restart`)**: junta `adapt`, `close` e `restart` como exemplo; deve ser reavaliada com os
  resultados de H4 a H10.

- **`n2flex` (H14, 2026-12-05)**: troca única por par de clientes (a melhor entre a total e a parcial), avaliada numa só
  passada (`flexible_swap.py`); usa os mesmos movimentos de 4 e 5 posições e não pode ser usada com `n22`.

- **Construtiva `T` (H15, 2026-12-05)**: a gulosa com os empates das duas ordenações sorteados com a semente
  (`greedy.py`). Os custos de transporte são inteiros e muito repetidos, então 10 sementes dão 10 custos iniciais
  distintos, na faixa de ±1% do custo da gulosa. Na toy não há efeito (não há empates que importem). Só o TS usa a `T`: o PSO já tem muitas partes aleatórias, e a diferença ficaria dentro da margem de erro.

- **`tabu_jc20` (H16, 2026-12-07)**: lista tabu com (J + C)/20 posições, fixa durante a execução (campo
  `divisor_lista_tabu`), aplicada a `G-TS`, `T-TS` e `G-TS-n2flex`.
