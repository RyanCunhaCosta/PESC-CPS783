"""PSO híbrido com inércia constante (controle negativo).

Hipótese: H6 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: inércia constante em 0,7 (`w_inicial = w_final = 0,7`) em vez de 0,9 a 0,4.
Autor: Ryan Costa, 2026-12-04

Nocional
    Sem queda de inércia, o enxame não passa da exploração ao refino. No artigo de referência, a inércia
    constante ficou entre as piores modificações. Serve como controle: se não for pior, o efeito da inércia no
    problema é pequeno e as hipóteses H4 e H5 perdem força.

Objetivo
    Confirmar que a inércia decrescente supera a constante (H6).

Referências
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A Comparison
      of Selected Modifications of the Particle Swarm.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YPL-w_7_const"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, dinamica=replace(baseline.PARAMETROS.dinamica, w_inicial=0.7, w_final=0.7))
