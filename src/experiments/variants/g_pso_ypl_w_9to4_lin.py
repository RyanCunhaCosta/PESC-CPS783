"""PSO híbrido: abertura, prioridade e busca local no gbest.

Hipótese: nenhuma (ablação da estrutura: efeito da busca local)
Baseline: G-PSO-YP-w_9to4_lin
Diferença: aplica busca local (N1, N2 e troca parcial, primeira melhora) ao gbest quando ele melhora.
Autor: equipe do projeto (repositório inicial); migrado para experiments/ em 2026-12-04

Nocional
    Sempre que o gbest melhora (e é viável), a busca local de primeira melhora é aplicada à solução
    dele. O resultado não volta para o enxame: só entra na melhor solução da rodada, de modo que o
    enxame mantém a sua dinâmica e a busca local funciona como refinamento. Na toy, chega ao ótimo.

Objetivo
    Medir o efeito da busca local sobre o PSO (YP → YPL). É a base de comparação de quase todas as
    variações planejadas (H4 a H12).

Referências
    - Kennedy, J.; Eberhart, R. (1995). Particle swarm optimization. Proc. IEEE ICNN, 1942-1948.
    - Kennedy, J.; Eberhart, R. (1997). A discrete binary version of the particle swarm algorithm.
      Proc. IEEE SMC, 4104-4108.
    - Shi, Y.; Eberhart, R. (1998). A modified particle swarm optimizer. Proc. IEEE ICEC, 69-73.
    - Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and optimization.
      ORSA Journal on Computing, 6(2), 154-160.
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.parameters import BuscaLocalGbest

NOME = "G-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, busca_local=BuscaLocalGbest(passadas=5, fechamento=False))
