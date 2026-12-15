"""PSO híbrido com inércia adaptativa.

Hipótese: H4 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: inércia adaptativa (ajustada pela taxa de partículas que melhoram), em vez do cronograma linear.
Autor: Ryan Costa, 2026-12-04

Nocional
    A inércia reage ao progresso do enxame, em vez de seguir um cronograma fixo. No artigo de referência foi
    a melhor das nove modificações comparadas (ajuste de Nickabadi et al., citado no artigo). Os testes de
    lá são em funções contínuas, não em localização.

Objetivo
    Verificar se a inércia adaptativa supera a linear (H4).

Implementação
    `forma_inercia="adapt"` (dynamics.py): w = (w_max - w_min) Ps + w_min, com a faixa [0, 1] do artigo
    (`w_inicial=1,0` e `w_final=0,0`) e Ps a fração de partículas que melhoraram o pbest na iteração anterior
    (Ps = 0 na primeira iteração).

Referências
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A
      Comparison of Selected Modifications of the Particle Swarm.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YPL-w_adapt"

CONSTRUTIVA = gulosa

PARAMETROS = replace(
    baseline.PARAMETROS,
    dinamica=replace(baseline.PARAMETROS.dinamica, w_inicial=1.0, w_final=0.0, forma_inercia="adapt"),
)
