"""PSO híbrido combinando as melhores variações isoladas.

Hipótese: H13 (experiments/hypotheses.md)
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

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_adapt-close-restart"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=1.0,
    w_final=0.0,
    forma_inercia='adapt',
    c1=2.0,
    c1_final=2.0,
    c2=2.0,
    c2_final=2.0,
    vmax=4.0,
    xlim=10.0,
    usar_prioridade=True,
    ordem_fixa='demanda',
    abertura_por_velocidade=False,
    busca_local=True,
    fechamento_na_busca_local=True,
    passadas_busca_local=5,
    reinicio_limite=100,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
