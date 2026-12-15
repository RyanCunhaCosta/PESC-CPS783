"""PSO híbrido combinando as melhores variações isoladas.

Hipótese: H13 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: combina inércia adaptativa, fechamento de facilidade e reinício (exemplo; depende dos resultados).
Autor: Ryan Costa, 2026-12-04

Nocional
    Os componentes atuam em partes diferentes (inércia, busca local, diversidade), então os ganhos tendem a
    se somar, embora possa haver interações negativas. Há risco de ajuste excessivo às 3 instâncias do
    piloto.

Objetivo
    Verificar se a combinação supera cada ganho isolado (H13). Compara com cada variação isolada e com o
    baseline.

Implementação
    Junta as três implementações: inércia adaptativa, fechamento na busca local e reinício por estagnação (ver as
    variantes isoladas). A combinação é um exemplo e deve ser reavaliada com os resultados de H4 a H10.

Referências
    - Al-Arbo, A. A.; Al-Arbo, Y. (2026). Adaptive Random-key Particle Swarm Optimization with DC-closure
      Local Search for a Two-stage Fixed-charge Transportation Benchmark. Int. J. of Intelligent Engineering
      and Systems, 19(4). Arquivo: docs/articles/Adaptive Random-key Particle Swarm Optimization with
      DC-closure LocalSearch for a Two-stage Fixed-charge Transportation Benchmar.pdf
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A
      Comparison of Selected Modifications of the Particle Swarm.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.parameters import BuscaLocalGbest, Reinicio

NOME = "G-PSO-YPL-w_adapt-close-restart"

CONSTRUTIVA = gulosa

PARAMETROS = replace(
    baseline.PARAMETROS,
    dinamica=replace(baseline.PARAMETROS.dinamica, w_inicial=1.0, w_final=0.0, forma_inercia="adapt"),
    busca_local=BuscaLocalGbest(passadas=5, fechamento=True),
    reinicio=Reinicio(limite=100, fracao=0.4),
)
