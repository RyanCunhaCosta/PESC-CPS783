# custo_mh contra custo_pr, na mesma rodada

`custo_mh` é o melhor custo da metaheurística em J e `custo_pr` o melhor depois do path relinking (até 1,1 J), lidos de `extras.path_relinking` de cada rodada. Médias sobre as rodadas de cada variante (PSO: 10 sementes; TS: 1 semente nas instâncias fora de I_500, I_700 e I_1000, e 10 nelas; o TS é determinístico, então as rodadas só diferem pela parada por tempo). "Melhorou" conta as rodadas em que `custo_pr < custo_mh`; "piorou" conta `custo_pr > custo_mh` e é sempre 0.

| Instância | Variante | Rodadas | custo_mh (média) | custo_pr (média) | Ganho | Melhorou | Piorou |
|---|---|---:|---:|---:|---:|---:|---:|
| I_50 | TS | 1 | 36462 | 36462 | 0.000% | 0 | 0 |
| I_50 | PSO | 10 | 30510 | 30509 | 0.003% | 2 | 0 |
| I_100 | TS | 1 | 65784 | 65784 | 0.000% | 0 | 0 |
| I_100 | PSO | 10 | 57737 | 57715 | 0.039% | 8 | 0 |
| I_150 | TS | 1 | 76795 | 76795 | 0.000% | 0 | 0 |
| I_150 | PSO | 10 | 70372 | 70350 | 0.031% | 6 | 0 |
| I_200 | TS | 1 | 100396 | 100396 | 0.000% | 0 | 0 |
| I_200 | PSO | 10 | 95425 | 95331 | 0.098% | 10 | 0 |
| I_250 | TS | 1 | 118689 | 118689 | 0.000% | 0 | 0 |
| I_250 | PSO | 10 | 117077 | 116984 | 0.079% | 9 | 0 |
| I_300 | TS | 1 | 128022 | 128022 | 0.000% | 0 | 0 |
| I_300 | PSO | 10 | 128299 | 128145 | 0.119% | 10 | 0 |
| I_400 | TS | 1 | 185938 | 185938 | 0.000% | 0 | 0 |
| I_400 | PSO | 10 | 185505 | 185203 | 0.163% | 10 | 0 |
| I_500 | TS | 10 | 220353 | 220353 | 0.000% | 0 | 0 |
| I_500 | PSO | 10 | 220044 | 219780 | 0.120% | 10 | 0 |
| I_600 | TS | 1 | 255001 | 255001 | 0.000% | 0 | 0 |
| I_600 | PSO | 10 | 258104 | 257751 | 0.137% | 10 | 0 |
| I_700 | TS | 10 | 287477 | 287477 | 0.000% | 0 | 0 |
| I_700 | PSO | 10 | 286678 | 286296 | 0.133% | 10 | 0 |
| I_800 | TS | 1 | 332637 | 332636 | 0.000% | 1 | 0 |
| I_800 | PSO | 10 | 331367 | 330847 | 0.157% | 10 | 0 |
| I_900 | TS | 1 | 338683 | 338683 | 0.000% | 0 | 0 |
| I_900 | PSO | 10 | 340320 | 339938 | 0.112% | 10 | 0 |
| I_1000 | TS | 10 | 382072 | 382071 | 0.000% | 2 | 0 |
| I_1000 | PSO | 10 | 376675 | 376237 | 0.116% | 10 | 0 |

Rodadas em que o path relinking piorou o custo: **0**.
