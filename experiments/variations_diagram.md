# Diagrama das variações a testar

Cada seta sai da variante base e leva à variante que muda um único fator, com o rótulo da hipótese
testada (ver `experiments/hypotheses.md` e `experiments/experiments.md`).

- Verde: já rodado. Azul: planejado. Amarelo tracejado: a definir.
- Setas cheias: uma hipótese que muda um fator a partir da base.
- Setas tracejadas: H13, que combina as variantes aprovadas. As variantes da combinação (`adapt`, `restart`
  e `close`) são só um exemplo; as que entram de fato dependem dos resultados de H4 a H10.

```mermaid
flowchart TD
    classDef rodado fill:#d4edda,stroke:#2e7d32,color:#000
    classDef plan fill:#e3f2fd,stroke:#1565c0,color:#000
    classDef final fill:#fff3cd,stroke:#b58900,color:#000,stroke-dasharray: 4 3

    subgraph TSG["Busca Tabu"]
        TS0["G-TS"]:::rodado
        TS1["D-TS"]:::plan
        TS2["R-TS"]:::rodado
        TS3["G-TS-n22"]:::plan
        TS4["G-TS-relink"]:::plan
        TS5["G-TS-n2flex"]:::plan
        TS6["T-TS"]:::plan
        TS0 -->|H1 construtiva| TS1
        TS0 -->|H3 construtiva| TS2
        TS0 -->|H11 vizinhança| TS3
        TS0 -->|H12 path relinking| TS4
        TS3 -->|H14 troca única| TS5
        TS0 -->|H15 desempate| TS6
        TS7["G-TS-tabu_jc20"]:::plan
        TS8["T-TS-tabu_jc20"]:::plan
        TS9["G-TS-n2flex-tabu_jc20"]:::plan
        TS0 -->|H16 lista tabu| TS7
        TS6 -->|H16 lista tabu| TS8
        TS5 -->|H16 lista tabu| TS9
        TS10["T-TS-n2flex"]:::plan
        TS11["T-TS-n2flex-tabu_jc20"]:::plan
        TS5 -->|H15 desempate| TS10
        TS10 -->|H16 lista tabu| TS11
    end

    subgraph ABL["PSO: ablação da estrutura"]
        Y["G-PSO-Y-w_9to4_lin"]:::rodado
        YP["G-PSO-YP-w_9to4_lin"]:::rodado
        YC["G-PSO-Y-w_9to4_lin-ord_cost"]:::plan
        Y -->|prioridade| YP
        Y -->|H2 ordem por custo| YC
    end

    subgraph PSO["PSO-YPL: base e variações"]
        B["G-PSO-YPL-w_9to4_lin"]:::rodado
        YP -->|busca local| B

        subgraph CON["Construtiva"]
            D["D-PSO-YPL-w_9to4_lin"]:::plan
            R["R-PSO-YPL-w_9to4_lin"]:::plan
        end

        subgraph INR["Inércia"]
            ADP["G-PSO-YPL-w_adapt"]:::plan
            EXP["G-PSO-YPL-w_9to4_exp"]:::plan
            QUAD["G-PSO-YPL-w_9to4_quad"]:::plan
            CTE["G-PSO-YPL-w_7_const"]:::plan
        end

        subgraph MEC["Mecanismos"]
            COEF["...-coef_lin"]:::plan
            RST["...-restart"]:::plan
            FCH["...-close"]:::plan
            BIN["...-bin_vel"]:::plan
            PR["...-relink"]:::plan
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

        FIN["G-PSO-YPL-w_adapt-close-restart (a definir)"]:::final
        ADP -.->|H13| FIN
        RST -.->|H13| FIN
        FCH -.->|H13| FIN
    end
```

Pré-requisitos de código: `D-PSO-YPL` e `D-TS` dependem da gulosa por demanda, e `G-TS-n22` depende de
confirmar o que é o N2_2 (ver `experiments/experiments.md`).
