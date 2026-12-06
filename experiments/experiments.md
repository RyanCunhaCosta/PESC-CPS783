# Fichas de experimentos

Cada experimento aponta para uma hipótese de `experiments/hypotheses.md` (coluna **Hipótese**, que é a chave).
Todos estão com status **planejado**, exceto o E3.2, que já tem dados.

Cada variante planejada tem um arquivo-esqueleto em `experiments/variants/` (`IMPLEMENTADO = False`), com o nocional, a
configuração prevista e o que falta implementar; ver `experiments/plan.md`.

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
| E1.1 | H1 | `D-TS` | `G-TS` | nova gulosa por demanda em `constructive/greedy.py`; registrar em `catalog.py` | I_50, I_300, I_1000 | 1 | 22 min | Best, BIni | gulosa `D` implementada | rodado no piloto: **refutada** (`D-TS` muito pior nas instâncias grandes) |
| E1.2 | H1 | `D-PSO-YPL-w_9to4_lin` | `G-PSO-YPL-w_9to4_lin` | mesma gulosa `D` como semente em `pso/algorithm.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best, BIni | E1.1 (gulosa `D`) | rodado no piloto: **rejeitada** |
| E2.1 | H2 | `G-PSO-Y-w_9to4_lin-ord_cost` | `G-PSO-Y-w_9to4_lin` | ordem fixa por custo em `pso/representation.py` e `pso/decoder.py`; nova entrada em `variants.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | definir a ordem por facilidade | piloto aceito; **validado** nas 13 instâncias × 10 sementes (−1,05%, 12/13, p = 0,0002) |
| E3.1 | H3 | `R-PSO-YPL-w_9to4_lin` | `G-PSO-YPL-w_9to4_lin` | opção de início aleatório em `pso/algorithm.py` (sem partícula gulosa); regra de BIni | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Std, Best, BIni | regra do BIni em `R` | rodado no piloto: **confirmada** (partida aleatória é pior) |
| E3.2 | H3 | `R-TS` | `G-TS` | nenhuma | 13 instâncias | 10 | já rodado | Avg, Std | nenhum | **já rodado** |
| E4.1 | H4 | `G-PSO-YPL-w_adapt` | `G-PSO-YPL-w_9to4_lin` | inércia adaptativa em `pso/dynamics.py` e `parameters.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | fórmula do artigo | rodado no piloto: **rejeitada** |
| E5.1 | H5 | `G-PSO-YPL-w_9to4_exp` | `G-PSO-YPL-w_9to4_lin` | forma `exp` em `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | nenhum | rodado no piloto: **rejeitada** |
| E5.2 | H5 | `G-PSO-YPL-w_9to4_quad` | `G-PSO-YPL-w_9to4_lin` | forma `quad` em `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | nenhum | rodado no piloto: **rejeitada** |
| E6.1 | H6 | `G-PSO-YPL-w_7_const` | `G-PSO-YPL-w_9to4_lin` | forma `cte` em `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg | nenhum | rodado no piloto: **rejeitada** |
| E7.1 | H7 | `G-PSO-YPL-w_9to4_lin-coef_lin` | `G-PSO-YPL-w_9to4_lin` | cronograma de c1 e c2 em `dynamics.py` e `parameters.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg | nenhum | rodado no piloto: **inconclusiva** (resultado misto) |
| E8.1 | H8 | `G-PSO-YPL-w_9to4_lin-restart` | `G-PSO-YPL-w_9to4_lin` | contador de estagnação e reinício dos 40% piores em `pso/algorithm.py` e `swarm.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Std, nº de reinícios | piloto para medir a estagnação | rodado no piloto: **rejeitada** (o limite de 100 dispara ~310× por rodada na I_50) |
| E9.1 | H9 | `G-PSO-YPL-w_9to4_lin-close` | `G-PSO-YPL-w_9to4_lin` | novo movimento de fechamento em `neighborhoods/` e uso em `local_search/first_improvement.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best, nº de facilidades abertas | definir o movimento | piloto aceito; **validado** nas 13 instâncias × 10 sementes (−1,01%, 12/13, p = 0,0006) |
| E10.1 | H10 | `G-PSO-YPL-w_9to4_lin-bin_vel` | `G-PSO-YPL-w_9to4_lin` | sorteio da abertura por `sig(v)` em `pso/representation.py` e `dynamics.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg | possível recalibrar `vmax` e `xlim` | rodado no piloto: **rejeitada** |
| E11.1 | H11 | `G-TS-n22` | `G-TS` | incluir a vizinhança N2_2 em `tabu_search/algorithm.py` | I_50, I_300, I_1000 | 1 | 22 min | Best | confirmar o que é o N2_2 | rodado no piloto: **parcial** (melhora I_50 −3,4% e I_300 −4,8%; piora I_1000 +1,4%) |
| E12.1 | H12 | `G-PSO-YPL-w_9to4_lin-relink` | `G-PSO-YPL-w_9to4_lin` | novo módulo de path relinking, aplicado ao gbest | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | resto do plano fechado | rodado no piloto: **rejeitada** (o relink quase nunca melhora) |
| E12.2 | H12 | `G-TS-relink` | `G-TS` | path relinking entre soluções elite do TS | I_50, I_300, I_1000 | 1 | 22 min | Best | E12.1 | rodado no piloto: **rejeitada** (sem efeito) |
| E13.1 | H13 | `G-PSO-YPL-w_adapt-close-restart` (a definir) | cada ganho isolado | combinação das variantes aprovadas | I_50, I_300, I_1000 | 5 | 1 h 53 | Avg, Best | resultados de E4 a E10 | rodado no piloto: **rejeitada** (não supera o `close` sozinho) |
| E14.1 | H14 | `G-TS-n2flex` | `G-TS-n22` (e `G-TS`) | troca única em `neighborhoods/flexible_swap.py` e `neighborhood.py`; campo `troca_flexivel` em `tabu_search/parameters.py` | I_50, I_300, I_1000 | 1 | 22 min | Best | H11 (n22) já rodada | rodado no piloto: **parcial** (igual ao `n22` na I_50 e na I_300; −1,6% na I_1000; critério de 2 de 3 não atingido) |
| E15.1 | H15 | `T-TS` | `G-TS` | construtiva `gulosa_desempate` em `constructive/greedy_tiebreak.py` | I_50, I_300, I_1000 | 5 | 1 h 53 | Best, Avg | nenhum | rodado no piloto: **Best aceito** (3 de 3), **Avg sem efeito** (+0,16%, −0,03%, +0,03%); o Best de 5 sementes é favorecido por ser mínimo |

## Custo total

- Variantes de PSO (13 experimentos): cerca de 24,4 h de CPU.
- Variantes de TS (3 experimentos): cerca de 1,1 h de CPU.
- Total: cerca de 25,5 h de CPU, ou perto de 4,3 h de relógio com 6 processos (use o mesmo número de processos em todas as rodadas, porque a parada é por tempo).
- Esses números são estimativas e supõem as 3 instâncias e 5 sementes acima. O E13.1 só entra depois dos outros.
