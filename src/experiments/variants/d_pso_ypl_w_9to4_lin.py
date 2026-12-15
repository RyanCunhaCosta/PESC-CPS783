"""PSO híbrido partindo da gulosa por demanda decrescente.

Hipótese: H1 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).
Autor: Ryan Costa, 2026-12-04

Nocional
    A gulosa atual atende os clientes do mais barato ao mais caro, o que é míope quanto à capacidade: pode
    esgotar facilidades baratas com clientes pequenos e dividir os grandes. Atender primeiro os clientes de
    maior demanda reduz o desperdício de capacidade e a divisão de clientes entre facilidades.

Objetivo
    Medir se a partícula semente e o BIni vindos da gulosa por demanda melhoram o PSO-YPL (H1).

Implementação
    Construtiva `demanda` (src/heuristics/constructive/greedy.py), que é a partícula semente e o BIni. Mesmos
    parâmetros do baseline.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
"""

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import demanda

NOME = "D-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = demanda

PARAMETROS = baseline.PARAMETROS
