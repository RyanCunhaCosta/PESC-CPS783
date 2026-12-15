"""PSO híbrido com inércia quadrática.

Hipótese: H5 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a inércia cai de 0,9 a 0,4 de forma quadrática no tempo, em vez de linear.
Autor: Ryan Costa, 2026-12-04

Nocional
    Uma queda quadrática mantém a inércia alta por mais tempo e refina só no fim (ou o contrário, conforme a
    forma). A direção do efeito não é óbvia, por isso a hipótese é exploratória.

Objetivo
    Verificar se um perfil quadrático de inércia melhora o PSO-YPL (H5).

Implementação
    `forma_inercia="quad"` (dynamics.py): w = w_i + (w_f - w_i) f^2, com f a fração do tempo; mantém a inércia alta
    por mais tempo e cai rápido no fim.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A
      Comparison of Selected Modifications of the Particle Swarm.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YPL-w_9to4_quad"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, dinamica=replace(baseline.PARAMETROS.dinamica, forma_inercia="quad"))
