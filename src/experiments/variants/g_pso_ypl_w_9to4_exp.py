"""PSO híbrido com inércia exponencial.

Hipótese: H5 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a inércia cai de 0,9 a 0,4 de forma exponencial no tempo, em vez de linear.
Autor: Ryan Costa, 2026-12-04

Nocional
    Uma queda exponencial concentra a diversificação no início e refina mais cedo. A direção do efeito não é
    óbvia, por isso a hipótese é exploratória. O artigo de referência encontrou bons resultados com perfis
    não lineares no tempo.

Objetivo
    Verificar se um perfil exponencial de inércia melhora o PSO-YPL (H5).

Implementação
    `forma_inercia="exp"` (dynamics.py): w = w_f + (w_i - w_f)(e^(-kf) - e^(-k))/(1 - e^(-k)), com k = 3 e f a fração
    do tempo; cai rápido no início e refina cedo.

Referências
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A
      Comparison of Selected Modifications of the Particle Swarm.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YPL-w_9to4_exp"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, dinamica=replace(baseline.PARAMETROS.dinamica, forma_inercia="exp"))
