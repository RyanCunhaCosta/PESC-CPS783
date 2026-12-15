# Diagrama das variações testadas

Cada seta sai da variante base e leva à variante que muda um único fator, com o rótulo da hipótese
testada (ver `docs/experiments/hypotheses.md` e `docs/experiments/experiments.md`).

- Todas as 40 variantes já foram rodadas (verde); os resultados estão em `docs/experiments/experiments.md`.
- Setas cheias: uma hipótese que muda um fator a partir da base.
- Setas tracejadas: H13, que combina as variantes `adapt`, `restart` e `close`.
- Pontilhado: comparação de controle (o `t110` tem o mesmo prazo que o `pr`, sem path relinking).

```mermaid
flowchart TD
    classDef rodado fill:#d4edda,stroke:#2e7d32,color:#000

    subgraph TSG["Busca Tabu"]
        TS0["G-TS"]:::rodado
        TS1["D-TS"]:::rodado
        TS2["R-TS"]:::rodado
        TS3["G-TS-n22"]:::rodado
        TS4["G-TS-relink"]:::rodado
        TS5["G-TS-n2flex"]:::rodado
        TS6["T-TS"]:::rodado
        TS0 -->|H1 construtiva| TS1
        TS0 -->|H3 construtiva| TS2
        TS0 -->|H11 vizinhança| TS3
        TS0 -->|H12 path relinking| TS4
        TS3 -->|H14 troca única| TS5
        TS0 -->|H15 desempate| TS6
        TS7["G-TS-tabu_jc20"]:::rodado
        TS8["T-TS-tabu_jc20"]:::rodado
        TS9["G-TS-n2flex-tabu_jc20"]:::rodado
        TS0 -->|H16 lista tabu| TS7
        TS6 -->|H16 lista tabu| TS8
        TS5 -->|H16 lista tabu| TS9
        TS10["T-TS-n2flex"]:::rodado
        TS11["T-TS-n2flex-tabu_jc20"]:::rodado
        TS5 -->|H15 desempate| TS10
        TS10 -->|H16 lista tabu| TS11
        TSPR["G-TS-n2flex-pr"]:::rodado
        TST110["G-TS-n2flex-t110"]:::rodado
        TSMIX["G-TS-n2flex-pr_mix"]:::rodado
        TSPSO["G-TS-n2flex-pr_pso"]:::rodado
        TS5 -->|H18 path relinking| TSPR
        TS5 -->|H19 prazo 1,1 J| TST110
        TST110 -.- TSPR
        TSPR -->|H20 elite diversa| TSMIX
        TSPR -->|H20 elite com PSO| TSPSO
    end

    subgraph ABL["PSO: ablação da estrutura"]
        Y["G-PSO-Y-w_9to4_lin"]:::rodado
        YP["G-PSO-YP-w_9to4_lin"]:::rodado
        YC["G-PSO-Y-w_9to4_lin-ord_cost"]:::rodado
        Y -->|prioridade| YP
        Y -->|H2 ordem por custo| YC
    end

    subgraph YPR["PSO-YP: partículas e path relinking"]
        P50["G-PSO-YP-w_9to4_lin-p50"]:::rodado
        P100["G-PSO-YP-w_9to4_lin-p100"]:::rodado
        YPPR["G-PSO-YP-w_9to4_lin-pr"]:::rodado
        YPT110["G-PSO-YP-w_9to4_lin-t110"]:::rodado
        E5["...-pr_e5"]:::rodado
        E50["...-pr_e50"]:::rodado
        RAND["...-pr_rand"]:::rodado
        PER["...-pr_per"]:::rodado
        YP -->|H17| P50
        YP -->|H17| P100
        YP -->|H18 path relinking| YPPR
        YP -->|H19 prazo 1,1 J| YPT110
        YPT110 -.- YPPR
        YPPR -->|H21 elite| E5
        YPPR -->|H21 elite| E50
        YPPR -->|H21 guia| RAND
        YPPR -->|H22 dentro da busca| PER
    end

    subgraph PSO["PSO-YPL: base e variações"]
        B["G-PSO-YPL-w_9to4_lin"]:::rodado
        YP -->|busca local| B

        subgraph CON["Construtiva"]
            D["D-PSO-YPL-w_9to4_lin"]:::rodado
            R["R-PSO-YPL-w_9to4_lin"]:::rodado
        end

        subgraph INR["Inércia"]
            ADP["G-PSO-YPL-w_adapt"]:::rodado
            EXP["G-PSO-YPL-w_9to4_exp"]:::rodado
            QUAD["G-PSO-YPL-w_9to4_quad"]:::rodado
            CTE["G-PSO-YPL-w_7_const"]:::rodado
        end

        subgraph MEC["Mecanismos"]
            COEF["...-coef_lin"]:::rodado
            RST["...-restart"]:::rodado
            FCH["...-close"]:::rodado
            BIN["...-bin_vel"]:::rodado
            PR["...-relink"]:::rodado
        end

        B -->|H1| D
        B -->|H3| R
        B -->|H4| ADP
        B -->|H5| EXP
        B -->|H5| QUAD
        B -->|H6 controle| CTE
        B -->|H7| COEF
        B -->|H8| RST
        B -->|H9| FCH
        B -->|H10| BIN
        B -->|H12| PR

        FIN["G-PSO-YPL-w_adapt-close-restart"]:::rodado
        ADP -.->|H13| FIN
        RST -.->|H13| FIN
        FCH -.->|H13| FIN
    end
```

`G-TS-n2flex-pr_pso` usa o PSO-YP (`G-PSO-YP-w_9to4_lin-pr`) na segunda metade do prazo.
