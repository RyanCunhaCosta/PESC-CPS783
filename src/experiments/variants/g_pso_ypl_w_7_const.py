"""PSO híbrido com inércia constante (controle negativo).

Hipótese: H6 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: inércia constante em 0,7 (`w_inicial = w_final = 0,7`) em vez de 0,9 a 0,4.
Autor: Ryan Costa, 2026-12-04

Nocional
    Sem queda de inércia, o enxame não passa da exploração ao refino. No artigo de referência, a inércia
    constante ficou entre as piores modificações. Serve como controle: se não for pior, o efeito da inércia no
    problema é pequeno e as hipóteses H4 e H5 perdem força.

Objetivo
    Confirmar que a inércia decrescente supera a constante (H6).

Referências
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A Comparison
      of Selected Modifications of the Particle Swarm.pdf
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_7_const"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=0.7,
    w_final=0.7,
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
