<!-- Gerado por `uv run python docs/presentation/scripts/make_presentation_tables.py` a partir de data/outputs/tables/summary.csv. Não edite à mão. -->

# Resultados para a apresentação

Desvio = (valor − melhor conhecido) / melhor conhecido, em média sobre as instâncias, onde o melhor conhecido é o menor Best entre **todas** as 40 variantes naquela instância. Best = melhor custo em 10 rodadas; Avg = média das 10 rodadas. Vitórias contam empates para todas as empatadas.

## Busca Tabu: aleatoriedade na gulosa e tamanho da lista

| Variante | Desvio do Best | Desvio do Avg | Vitórias Best | Vitórias Avg |
|---|---:|---:|---:|---:|
| TS gulosa, lista 8 (`G-TS-n2flex`) | 10.81% | 11.24% | 1/13 | 5/13 |
| TS gulosa, lista (J+C)/20 (`G-TS-n2flex-tabu_jc20`) | 11.01% | 11.27% | 0/13 | 5/13 |
| TS desempate aleatório, lista 8 (`T-TS-n2flex`) | 9.43% | 10.99% | 6/13 | 4/13 |
| TS desempate aleatório, lista (J+C)/20 (`T-TS-n2flex-tabu_jc20`) | 9.29% | 10.95% | 10/13 | 3/13 |

## PSO: o que a partícula codifica

| Variante | Desvio do Best | Desvio do Avg | Vitórias Best | Vitórias Avg |
|---|---:|---:|---:|---:|
| PSO-Y (`G-PSO-Y-w_9to4_lin`) | 6.32% | 8.58% | 0/13 | 0/13 |
| PSO-YP (`G-PSO-YP-w_9to4_lin`) | 4.04% | 6.99% | 0/13 | 0/13 |
| PSO-YPL (`G-PSO-YPL-w_9to4_lin`) | 1.37% | 3.26% | 1/13 | 1/13 |
| PSO-YPL + fechamento (`G-PSO-YPL-w_9to4_lin-close`) | 0.32% | 2.21% | 12/13 | 12/13 |

## PSO-YP: número de partículas

| Variante | Desvio do Best | Desvio do Avg | Vitórias Best | Vitórias Avg |
|---|---:|---:|---:|---:|
| 30 partículas (`G-PSO-YP-w_9to4_lin`) | 4.04% | 6.99% | 6/13 | 4/13 |
| 50 partículas (`G-PSO-YP-w_9to4_lin-p50`) | 4.24% | 6.72% | 5/13 | 7/13 |
| 100 partículas (`G-PSO-YP-w_9to4_lin-p100`) | 4.91% | 7.45% | 2/13 | 2/13 |

## Melhor de cada família

| Variante | Desvio do Best | Desvio do Avg | Vitórias Best | Vitórias Avg |
|---|---:|---:|---:|---:|
| TS desempate aleatório, lista 8 (`T-TS-n2flex`) | 9.43% | 10.99% | 0/13 | 0/13 |
| TS gulosa, lista 8 (`G-TS-n2flex`) | 10.81% | 11.24% | 0/13 | 0/13 |
| PSO-YPL + fechamento (`G-PSO-YPL-w_9to4_lin-close`) | 0.32% | 2.21% | 13/13 | 13/13 |

## Path relinking (mesma rodada, antes e depois)

Fonte: `docs/experiments/path_relinking_mh_vs_pr.md`.

| Metaheurística | Rodadas | Melhorou | Piorou | Ganho médio | Maior ganho médio (instância) |
|---|---:|---:|---:|---:|---|
| PSO-YP + PR | 130 | 115 | 0 | 0.101% | 0.163% (I_400) |
| TS + PR | 40 | 3 | 0 | 0.000% | 0.000% (I_50) |

## Ablações (cada mudança contra o seu baseline)

Δ Avg < 0 é melhora.

| Mudança | Variante | Baseline | Inst. | Δ Avg médio | Vitórias Avg |
|---|---|---|---:|---:|---:|
| inércia constante 0,7 | `G-PSO-YPL-w_7_const` | `G-PSO-YPL-w_9to4_lin` | 13 | +0.82% | 2/13 |
| inércia 0,9→0,4 exponencial | `G-PSO-YPL-w_9to4_exp` | `G-PSO-YPL-w_9to4_lin` | 13 | +0.44% | 0/13 |
| inércia 0,9→0,4 quadrática | `G-PSO-YPL-w_9to4_quad` | `G-PSO-YPL-w_9to4_lin` | 13 | -0.08% | 7/13 |
| inércia adaptativa | `G-PSO-YPL-w_adapt` | `G-PSO-YPL-w_9to4_lin` | 13 | +1.28% | 1/13 |
| c1, c2 variando no tempo | `G-PSO-YPL-w_9to4_lin-coef_lin` | `G-PSO-YPL-w_9to4_lin` | 13 | +0.42% | 4/13 |
| reinício do enxame | `G-PSO-YPL-w_9to4_lin-restart` | `G-PSO-YPL-w_9to4_lin` | 13 | +0.56% | 1/13 |
| abertura pela sig(v) (PSO binário) | `G-PSO-YPL-w_9to4_lin-bin_vel` | `G-PSO-YPL-w_9to4_lin` | 13 | +2.43% | 2/13 |
| relink nas aberturas durante a busca | `G-PSO-YPL-w_9to4_lin-relink` | `G-PSO-YPL-w_9to4_lin` | 13 | +0.11% | 4/13 |
| adaptativa + fechamento + reinício | `G-PSO-YPL-w_adapt-close-restart` | `G-PSO-YPL-w_9to4_lin` | 13 | -0.05% | 7/13 |
| semente gulosa por demanda (D) | `D-PSO-YPL-w_9to4_lin` | `G-PSO-YPL-w_9to4_lin` | 13 | +1.54% | 1/13 |
| semente aleatória (R) | `R-PSO-YPL-w_9to4_lin` | `G-PSO-YPL-w_9to4_lin` | 13 | +3.06% | 0/13 |
| PSO-Y: ordem por custo, não por demanda | `G-PSO-Y-w_9to4_lin-ord_cost` | `G-PSO-Y-w_9to4_lin` | 13 | -1.05% | 12/13 |
| PSO-YP com 1,1·J s (tempo do PR) | `G-PSO-YP-w_9to4_lin-t110` | `G-PSO-YP-w_9to4_lin` | 13 | +0.13% | 6/13 |
| PSO-YP + path relinking | `G-PSO-YP-w_9to4_lin-pr` | `G-PSO-YP-w_9to4_lin` | 13 | -0.04% | 8/13 |
| PSO-YP + PR contra PSO-YP com 1,1·J s | `G-PSO-YP-w_9to4_lin-pr` | `G-PSO-YP-w_9to4_lin-t110` | 13 | -0.17% | 7/13 |
| PR periódico (1/4, 2/4, 3/4 e fim) | `G-PSO-YP-w_9to4_lin-pr_per` | `G-PSO-YP-w_9to4_lin-pr` | 3 | -1.66% | 3/3 |
| PR com guia sorteada | `G-PSO-YP-w_9to4_lin-pr_rand` | `G-PSO-YP-w_9to4_lin-pr` | 3 | -0.22% | 2/3 |
| elite de 5 | `G-PSO-YP-w_9to4_lin-pr_e5` | `G-PSO-YP-w_9to4_lin-pr` | 3 | -0.51% | 2/3 |
| elite de 50 | `G-PSO-YP-w_9to4_lin-pr_e50` | `G-PSO-YP-w_9to4_lin-pr` | 3 | -0.58% | 2/3 |
| TS com N2 só total | `G-TS` | `G-TS-n2flex` | 13 | +2.26% | 2/13 |
| TS com N2 total e parcial separados | `G-TS-n22` | `G-TS-n2flex` | 13 | +0.06% | 0/13 |
| TS partindo da gulosa por demanda (D) | `D-TS` | `G-TS` | 13 | +18.41% | 1/13 |
| TS partindo de solução aleatória (R) | `R-TS` | `G-TS` | 13 | +25.89% | 1/13 |
| TS + relink nas aberturas | `G-TS-relink` | `G-TS` | 13 | +2.05% | 0/13 |

## Apêndice: Best por instância

| Instância | TS desempate aleatório, lista 8 | TS gulosa, lista 8 | PSO-YPL + fechamento | PSO-Y | PSO-YP | PSO-YPL |
|---|---:|---:|---:|---:|---:|---:|
| I_50 | 35925 | 36462 | 29323 | 30464 | 29541 | **29173** |
| I_100 | 62696 | 65784 | **55008** | 57699 | 56290 | 55248 |
| I_150 | 75805 | 76795 | **67191** | 70561 | 68196 | 67866 |
| I_200 | 95552 | 100396 | **90643** | 94918 | 92749 | 91020 |
| I_250 | 118638 | 118689 | **110342** | 116733 | 113906 | 111735 |
| I_300 | 125886 | 128022 | **120490** | 126158 | 124734 | 121403 |
| I_400 | 184684 | 185936 | **172668** | 187293 | 181172 | 176861 |
| I_500 | 219106 | 220103 | **205342** | 216129 | 215328 | 205785 |
| I_600 | 250437 | 255040 | **237159** | 257799 | 247781 | 241817 |
| I_700 | 285918 | 287620 | **265381** | 279023 | 276881 | 268729 |
| I_800 | 332966 | 333186 | **309179** | 334424 | 326569 | 312639 |
| I_900 | 340794 | 338293 | **318366** | 336543 | 335155 | 323093 |
| I_1000 | 374424 | 369936 | **342044** | 366926 | 359207 | 348135 |
