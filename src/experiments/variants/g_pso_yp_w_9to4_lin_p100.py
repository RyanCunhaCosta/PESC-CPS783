"""G-PSO-YP com 100 partículas, em vez de 30.

Hipótese: H17 (experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin
Diferença: o enxame tem 100 partículas (n_particulas passa de 30 para 100).
Autor: Ryan Costa, 2026-12-09

Nocional
    Com o mesmo tempo limite, mais partículas exploram mais o espaço por iteração, mas fazem menos iterações.
    Sem busca local (YP), o efeito do tamanho do enxame aparece isolado, sem a ajuda do gbest refinado.

Objetivo
    Medir o efeito do número de partículas (100 contra 30) no PSO-YP, com o tempo fixo. Roda só em algumas
    instâncias (I_50, I_300, I_500, I_700 e I_1000), como permitido pela professora.

Referências
    - Kennedy, J.; Eberhart, R. (1995). Particle swarm optimization. Proc. IEEE ICNN, 1942-1948.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YP-w_9to4_lin-p100"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=100,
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
    busca_local=False,
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
