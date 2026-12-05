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

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_9to4_lin"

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
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
