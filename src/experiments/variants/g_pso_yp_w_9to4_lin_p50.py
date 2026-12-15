"""G-PSO-YP com 50 partículas, em vez de 30.

Hipótese: H17 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin
Diferença: o enxame tem 50 partículas (n_particulas passa de 30 para 50).
Autor: Ryan Costa, 2026-12-09

Nocional
    Com o mesmo tempo limite, mais partículas exploram mais o espaço por iteração, mas fazem menos iterações.
    Sem busca local (YP), o efeito do tamanho do enxame aparece isolado, sem a ajuda do gbest refinado.

Objetivo
    Medir o efeito do número de partículas (50 contra 30) no PSO-YP, com o tempo fixo. Roda só em algumas
    instâncias (I_50, I_300, I_500, I_700 e I_1000), como permitido pela professora.

Referências
    - Kennedy, J.; Eberhart, R. (1995). Particle swarm optimization. Proc. IEEE ICNN, 1942-1948.
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YP-w_9to4_lin-p50"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, n_particulas=50)
