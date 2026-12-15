"""PSO híbrido com coeficientes de aceleração variando no tempo.

Hipótese: H7 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: c1 e c2 variam linearmente no tempo (c1 de 1,5 a 1,2 e c2 de 1,5 a 1,8), em vez de constantes em 2,0.
Autor: Ryan Costa, 2026-12-04

Nocional
    Mais peso cognitivo no início (exploração) e mais peso social no fim (convergência). Cuidado: os valores
    vêm de um artigo com 10 partículas e 10 iterações, e a mudança também reduz o valor médio de c1 e c2, o
    que confunde o efeito do cronograma.

Objetivo
    Verificar se coeficientes variando no tempo melhoram o PSO-YPL (H7).

Implementação
    c1 vai de 1,5 a 1,2 e c2 de 1,5 a 1,8 linearmente no tempo (`c1_final`, `c2_final`; dynamics.py).
    Atenção: os valores médios de c1 e c2 ficam abaixo de 2,0, então o efeito do cronograma se mistura com o do
    tamanho dos coeficientes.

Referências
    - Al-Arbo, A. A.; Al-Arbo, Y. (2026). Adaptive Random-key Particle Swarm Optimization with DC-closure
      Local Search for a Two-stage Fixed-charge Transportation Benchmark. Int. J. of Intelligent Engineering
      and Systems, 19(4). Arquivo: docs/articles/Adaptive Random-key Particle Swarm Optimization with
      DC-closure LocalSearch for a Two-stage Fixed-charge Transportation Benchmar.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YPL-w_9to4_lin-coef_lin"

CONSTRUTIVA = gulosa

PARAMETROS = replace(
    baseline.PARAMETROS,
    dinamica=replace(baseline.PARAMETROS.dinamica, c1=1.5, c1_final=1.2, c2=1.5, c2_final=1.8),
)
