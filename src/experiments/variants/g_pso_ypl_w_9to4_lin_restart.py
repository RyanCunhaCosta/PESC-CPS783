"""PSO híbrido com reinício por estagnação.

Hipótese: H8 (experiments/hypotheses.md)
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
    `reinicio_limite=100` e `reinicio_fracao=0,4`: quando o gbest passa 100 iterações sem melhorar, 40% das piores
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

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_9to4_lin-restart"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=0.9,
    w_final=0.4,
    forma_inercia='lin',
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
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=100,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
