"""PSO híbrido com reinício por estagnação.

Hipótese: H8 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: reinicializa os 40% piores quando o gbest não melhora por L iterações, em vez de nunca reiniciar.
Autor: Ryan Costa, 2026-12-04

Nocional
    Com parada por tempo há muitas iterações, e o enxame tende a estagnar. O reinício das piores partículas
    (preservando a melhor) devolve diversidade. O artigo de referência usa L = 10 iterações e 40% das
    partículas.

Objetivo
    Verificar se o reinício melhora o Avg e reduz o Std (H8), principalmente nas instâncias pequenas.

Implementação
    `reinicio.limite=100` e `reinicio.fracao=0,4`: quando o gbest passa 100 iterações sem melhorar, 40% das piores
    partículas (a de melhor pbest é preservada) são sorteadas de novo, com a distribuição inicial. O limite de 100
    vem de um piloto: com parada por tempo o gbest passa mais de 99% das iterações em sequências sem melhoria de
    10 ou mais (I_50 e I_300), então o limite de 10 do artigo reiniciaria quase sempre. O número de reinícios
    fica em `extras["reinicios"]`.

Referências
    - Al-Arbo, A. A.; Al-Arbo, Y. (2026). Adaptive Random-key Particle Swarm Optimization with DC-closure
      Local Search for a Two-stage Fixed-charge Transportation Benchmark. Int. J. of Intelligent Engineering
      and Systems, 19(4). Arquivo: docs/articles/Adaptive Random-key Particle Swarm Optimization with
      DC-closure LocalSearch for a Two-stage Fixed-charge Transportation Benchmar.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.parameters import Reinicio

NOME = "G-PSO-YPL-w_9to4_lin-restart"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, reinicio=Reinicio(limite=100, fracao=0.4))
