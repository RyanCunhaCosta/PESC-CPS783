# Fichas de experimentos

Cada experimento aponta para uma hipótese de `docs/experiments/hypotheses.md` (coluna **Hipótese**, que é a chave).
Todos já foram rodados; a coluna **Status** resume o resultado. Os de path relinking (E18 a E22) estão detalhados
em `docs/experiments/path_relinking_results.md`.

Cada variante tem um arquivo em `src/experiments/variants/` (molde em `_modelo.py`); a lista gerada está em
`docs/experiments/index.md`.

## Protocolo comum

- **Instâncias do piloto:** I_50, I_300 e I_1000 (pequena, média e grande).
- **Tempo por rodada:** J segundos, com J igual ao número do nome da instância (50, 300 e 1000 s). São 1350 s por semente e por variante nas três instâncias.
- **Sementes:** 0 a 4 no PSO. No TS determinístico, 1 semente basta.
- **Baseline:** as rodadas já gravadas, usando só as sementes 0 a 4 das mesmas instâncias, para a comparação ser pareada.
- **Execução:** `uv run cflp-run --instances I_50 I_300 I_1000 --variants <NOME> --seeds 5 --processes 6`. Os registros ficam em `data/outputs/runs/<NOME>/`.
- **Decisão:** uma hipótese é aceita se a variante tiver Avg menor que o baseline em pelo menos 2 das 3 instâncias e vencer na maioria das sementes. Com 5 sementes o teste de Wilcoxon tem pouco poder: usar como apoio, junto com Avg, Std e contagem de vitórias.
- **Custo:** 1350 s × 5 sementes = 6750 s (1 h 53 min) de CPU por variante de PSO e 1350 s (22 min) por variante de TS.

## Tabela de experimentos

| Exp | Hipótese | Variante testada | Baseline | O que muda no código (arquivos) | Instâncias | Sementes | CPU estimada | Métricas | Pré-requisito | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| E1.1 | H1 | `D-TS` | `G-TS` | nova gulosa por demanda em `constructive/greedy.py` | I_50, I_300, I_1000 | 1 | 22 min | Best, BIni | gulosa `D` implementada | rodado no piloto: **refutada** (`D-TS` muito pior nas instâncias grandes) |
| E1.2 | H1 | `D-PSO-YPL-w_9to4_lin` | `G-PSO-YPL-w_9to4_lin` | mesma gulosa `D` como semente em `pso/algorithm.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best, BIni | E1.1 (gulosa `D`) | rodado no piloto: **rejeitada** |
| E2.1 | H2 | `G-PSO-Y-w_9to4_lin-ord_cost` | `G-PSO-Y-w_9to4_lin` | ordem fixa por custo em `heuristics/decoder/representation.py` e `decoder.py`; arquivo novo em `src/experiments/variants/` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | definir a ordem por facilidade | piloto aceito; **validado** nas 13 instâncias × 10 sementes (−1,05%, 12/13, p = 0,0002) |
| E3.1 | H3 | `R-PSO-YPL-w_9to4_lin` | `G-PSO-YPL-w_9to4_lin` | opção de início aleatório em `pso/algorithm.py` (sem partícula gulosa); regra de BIni | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Std, Best, BIni | regra do BIni em `R` | rodado no piloto: **confirmada** (partida aleatória é pior) |
| E3.2 | H3 | `R-TS` | `G-TS` | nenhuma | 13 instâncias | 10 | já rodado | Avg, Std | nenhum | **já rodado** |
| E4.1 | H4 | `G-PSO-YPL-w_adapt` | `G-PSO-YPL-w_9to4_lin` | inércia adaptativa em `pso/dynamics.py` e `parameters.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | fórmula do artigo | rodado no piloto: **rejeitada** |
| E5.1 | H5 | `G-PSO-YPL-w_9to4_exp` | `G-PSO-YPL-w_9to4_lin` | forma `exp` em `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | nenhum | rodado no piloto: **rejeitada** |
| E5.2 | H5 | `G-PSO-YPL-w_9to4_quad` | `G-PSO-YPL-w_9to4_lin` | forma `quad` em `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | nenhum | rodado no piloto: **rejeitada** |
| E6.1 | H6 | `G-PSO-YPL-w_7_const` | `G-PSO-YPL-w_9to4_lin` | forma `cte` em `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg | nenhum | rodado no piloto: **rejeitada** |
| E7.1 | H7 | `G-PSO-YPL-w_9to4_lin-coef_lin` | `G-PSO-YPL-w_9to4_lin` | cronograma de c1 e c2 em `dynamics.py` e `parameters.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg | nenhum | **rejeitada** na validação (13 instâncias × 10 sementes: Avg +0,42%, melhor em 4 de 13, p = 0,09) |
| E8.1 | H8 | `G-PSO-YPL-w_9to4_lin-restart` | `G-PSO-YPL-w_9to4_lin` | contador de estagnação e reinício dos 40% piores em `pso/extensions.py` e `swarm.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Std, nº de reinícios | piloto para medir a estagnação | rodado no piloto: **rejeitada** (o limite de 100 dispara ~310× por rodada na I_50) |
| E9.1 | H9 | `G-PSO-YPL-w_9to4_lin-close` | `G-PSO-YPL-w_9to4_lin` | novo movimento de fechamento em `neighborhoods/` e uso em `local_search/first_improvement.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best, nº de facilidades abertas | definir o movimento | piloto aceito; **validado** nas 13 instâncias × 10 sementes (−1,01%, 12/13, p = 0,0006) |
| E10.1 | H10 | `G-PSO-YPL-w_9to4_lin-bin_vel` | `G-PSO-YPL-w_9to4_lin` | sorteio da abertura por `sig(v)` em `pso/encoding.py` e `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg | possível recalibrar `vmax` e `xlim` | rodado no piloto: **rejeitada** |
| E11.1 | H11 | `G-TS-n22` | `G-TS` | vizinhança N2_2 em `neighborhoods/partial_swap.py`, ligada em `neighborhood.py` | I_50, I_300, I_1000 | 1 | 22 min | Best | confirmar o que é o N2_2 | piloto parcial; **aceita** na validação em 13 instâncias × 1 semente (−2,29%, 11/13, p = 0,003); perde na I_900 e na I_1000 |
| E12.1 | H12 | `G-PSO-YPL-w_9to4_lin-relink` | `G-PSO-YPL-w_9to4_lin` | relink no vetor de abertura (`heuristics/relinking/opening_space.py`), aplicado ao gbest | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | resto do plano fechado | rodado no piloto: **rejeitada** (o relink quase nunca melhora) |
| E12.2 | H12 | `G-TS-relink` | `G-TS` | path relinking entre soluções elite do TS | I_50, I_300, I_1000 | 1 | 22 min | Best | E12.1 | rodado no piloto: **rejeitada** (sem efeito) |
| E13.1 | H13 | `G-PSO-YPL-w_adapt-close-restart` | cada ganho isolado | combinação das variantes aprovadas | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | resultados de E4 a E10 | rodado no piloto: **rejeitada** (não supera o `close` sozinho) |
| E14.1 | H14 | `G-TS-n2flex` | `G-TS-n22` (e `G-TS`) | troca única em `neighborhoods/flexible_swap.py` e `neighborhood.py`; campo `troca_flexivel` em `tabu_search/parameters.py` | I_50, I_300, I_1000 | 1 | 22 min | Best | H11 (n22) já rodada | piloto parcial; **aceita** na validação em 13 instâncias × 1 semente (vs `n22`: melhor em 7, igual em 6, pior em 0, −0,25%, p = 0,016; vs `G-TS`: −2,54%, 12/13) |
| E15.1 | H15 | `T-TS` | `G-TS` | construtiva `gulosa_desempate` em `constructive/greedy.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Best, Avg | nenhum | validação em 13 instâncias × 10 sementes: **Avg sem efeito** (−0,05%); Best melhor em 11/13 (−1,45%), favorecido por ser o mínimo de 10 rodadas contra uma só do `G-TS` |
| E15.2 | H15 | `T-TS-n2flex` | `G-TS-n2flex` | combina `gulosa_desempate` com `troca_flexivel` | as 13 | 10 | 16 h 30 | Avg, Best | nenhum | rodado nas 13 instâncias × 10 sementes (resultado em `data/outputs/tables/summary.md`) |
| E16.1 | H16 | `G-TS-tabu_jc20` | `G-TS` | campo `divisor_lista_tabu` em `tabu_search/parameters.py` | as 13 | 1 | 1 h 40 | Avg, Best | nenhum | **sem efeito prático** (13 instâncias × 1 semente: −0,05%; melhor em 6, igual em 6, pior em 1) |
| E16.2 | H16 | `T-TS-tabu_jc20` | `T-TS` | campo `divisor_lista_tabu` em `tabu_search/parameters.py` | as 13 | 10 | 16 h 30 | Avg, Best | nenhum | **sem efeito prático** (13 instâncias × 10 sementes: −0,03%; melhor em 11, igual em 1, pior em 1, p = 0,016) |
| E16.3 | H16 | `G-TS-n2flex-tabu_jc20` | `G-TS-n2flex` | campo `divisor_lista_tabu` em `tabu_search/parameters.py` | as 13 | 1 | 1 h 40 | Avg, Best | nenhum | **rejeitada** (13 instâncias × 1 semente: +0,18%; piora na I_900 +0,9% e na I_1000 +1,7%) |
| E16.4 | H16 | `T-TS-n2flex-tabu_jc20` | `T-TS-n2flex` | combina as três mudanças | as 13 | 10 | 16 h 30 | Avg, Best | E15.2 | rodado nas 13 instâncias × 10 sementes (resultado em `data/outputs/tables/summary.md`) |
| E17.1 | H17 | `G-PSO-YP-w_9to4_lin-p50` | `G-PSO-YP-w_9to4_lin` | `n_particulas = 50` | as 13 | 10 | 16 h 30 | Avg, Best | nenhum | rodado nas 13 instâncias × 10 sementes (resultado em `data/outputs/tables/summary.md`) |
| E17.2 | H17 | `G-PSO-YP-w_9to4_lin-p100` | `G-PSO-YP-w_9to4_lin` | `n_particulas = 100` | as 13 | 10 | 16 h 30 | Avg, Best | nenhum | rodado nas 13 instâncias × 10 sementes (resultado em `data/outputs/tables/summary.md`) |
| E18.1 | H18 | `G-PSO-YP-w_9to4_lin-pr` | `G-PSO-YP-w_9to4_lin` | elite e PR final em `heuristics/relinking/` (`after_search.py`, `allocation_space/`); grupo `path_relinking` | as 13 | 10 | 18 h 10 | custo em J e depois do PR | nenhum | rodado: o PR final melhora o custo em J em todas as instâncias (0,03% a 0,16%), mas não vence o controle `t110` de forma consistente |
| E18.2 | H18 | `G-TS-n2flex-pr` | `G-TS-n2flex` | o mesmo PR final na Busca Tabu | as 13 | 1 | 1 h 50 | custo em J e depois do PR | nenhum | rodado: quase sem efeito (muda só a I_800 e a I_900) |
| E19.1 | H19 | `G-PSO-YP-w_9to4_lin-t110` | `G-PSO-YP-w_9to4_lin` (comparado com `-pr`) | prazo de 1,1 J sem PR (`PROTOCOLO`) | as 13 | 10 | 18 h 10 | Avg | nenhum | rodado: `pr` vence em 7 instâncias e perde em 5 |
| E19.2 | H19 | `G-TS-n2flex-t110` | `G-TS-n2flex` (comparado com `-pr`) | prazo de 1,1 J sem PR (`PROTOCOLO`) | as 13 | 1 | 1 h 50 | custo | nenhum | rodado: `t110` é melhor que `pr` em quase todas as instâncias grandes |
| E20.1 | H20 | `G-TS-n2flex-pr_mix` | `G-TS-n2flex-pr` | três etapas da Busca Tabu com elite compartilhada (`metaheuristics/stages.py`) | I_500, I_700, I_1000 | 1 | 40 min | custo | E18.2 | rodado: pior que a Busca Tabu base nas três instâncias |
| E20.2 | H20 | `G-TS-n2flex-pr_pso` | `G-TS-n2flex-pr` | Busca Tabu e PSO-YP (J/2 cada) com elite compartilhada | I_500, I_700, I_1000 | 10 | 6 h 40 | custo | E18.1, E18.2 | rodado: fica entre a Busca Tabu e o PSO, pior que a Busca Tabu base |
| E21.1 | H21 | `G-PSO-YP-w_9to4_lin-pr_e5` | `G-PSO-YP-w_9to4_lin-pr` | `path_relinking.elite = 5` | I_500, I_700, I_1000 | 5 | 3 h 20 | Avg | E18.1 | rodado: muda pouco o custo |
| E21.2 | H21 | `G-PSO-YP-w_9to4_lin-pr_e50` | `G-PSO-YP-w_9to4_lin-pr` | `path_relinking.elite = 50` | I_500, I_700, I_1000 | 5 | 3 h 20 | Avg | E18.1 | rodado: muda pouco o custo |
| E21.3 | H21 | `G-PSO-YP-w_9to4_lin-pr_rand` | `G-PSO-YP-w_9to4_lin-pr` | `path_relinking.guia = "aleatoria"` | I_500, I_700, I_1000 | 5 | 3 h 20 | Avg | E18.1 | rodado: muda pouco o custo; a guia mais distante não se mostra necessária |
| E22.1 | H22 | `G-PSO-YP-w_9to4_lin-pr_per` | `G-PSO-YP-w_9to4_lin-pr` | `path_relinking.periodicos = 3` (PR dentro do prazo; a solução entra no enxame) | I_500, I_700, I_1000 | 10 | 6 h 40 | Avg | E18.1 | rodado: o melhor PSO, cerca de 1,5% abaixo de `pr` nas três instâncias |

## Decisões de implementação das variantes

- **N2_2 (`n22`)** é a troca parcial (`partial_swap.py`), uma variante do N2. Movimento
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
- **Combinação (`w_adapt-close-restart`)**: junta `adapt`, `close` e `restart` como exemplo de
  combinação.
- **`n2flex` (H14, 2026-12-05)**: troca única por par de clientes (a melhor entre a total e a parcial), avaliada numa só
  passada (`flexible_swap.py`); usa os mesmos movimentos de 4 e 5 posições e não pode ser usada com `n22`.
- **Construtiva `T` (H15, 2026-12-05)**: a gulosa com os empates das duas ordenações sorteados com a semente
  (`greedy.py`). Os custos de transporte são inteiros e muito repetidos, então 10 sementes dão 10 custos iniciais
  distintos, na faixa de ±1% do custo da gulosa. Na toy não há efeito (não há empates que importem). Só o TS usa a `T`: o PSO já tem muitas partes aleatórias, e a diferença ficaria dentro da margem de erro.
- **`tabu_jc20` (H16, 2026-12-07)**: lista tabu com (J + C)/20 posições, fixa durante a execução (campo
  `divisor_lista_tabu`), aplicada a `G-TS`, `T-TS` e `G-TS-n2flex`.
