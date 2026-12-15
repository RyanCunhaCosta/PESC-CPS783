"""PSO híbrido com partícula semente aleatória.

Hipótese: H3 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a partícula semente é uma solução aleatória viável, em vez da gulosa.
Autor: Ryan Costa, 2026-12-04

Nocional
    A semente gulosa garante que o PSO nunca termina pior que a construtiva e dá um bom ponto de partida ao gbest.
    Trocá-la por uma solução aleatória viável mede o peso dessa semente. O BIni passa a ser o custo da solução
    aleatória, como no R-TS. O enxame continua com as demais partículas sorteadas ao acaso.
    Observação: `aleatoria` e o enxame usam geradores independentes, ambos iniciados com a mesma semente
    (`default_rng(semente)`); não esperamos efeito, mas isso não foi medido.

Objetivo
    Medir o efeito de tirar a semente gulosa do PSO (H3). Espera-se piora do Avg, maior nas instâncias grandes.

Referências
    - Proposta do planejamento das variações do projeto (Ryan Costa, 2026-12-04); a construtiva aleatória vem do
      notebook do Renan (ver src/heuristics/constructive/randomized.py).
"""

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import aleatoria

NOME = "R-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = aleatoria

PARAMETROS = baseline.PARAMETROS
