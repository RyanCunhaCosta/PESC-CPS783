"""PSO híbrido com inércia quadrática.

Hipótese: H5 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a inércia cai de 0,9 a 0,4 de forma quadrática no tempo, em vez de linear.
Autor: Ryan Costa, 2026-12-04

Nocional
    Uma queda quadrática mantém a inércia alta por mais tempo e refina só no fim (ou o contrário, conforme a
    forma). A direção do efeito não é óbvia, por isso a hipótese é exploratória.

Objetivo
    Verificar se um perfil quadrático de inércia melhora o PSO-YPL (H5).

Implementação
    `forma_inercia="quad"` (dynamics.py): w = w_i + (w_f - w_i) f^2, com f a fração do tempo; mantém a inércia alta
    por mais tempo e cai rápido no fim.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A
      Comparison of Selected Modifications of the Particle Swarm.pdf
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_9to4_quad"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=0.9,
    w_final=0.4,
    forma_inercia='quad',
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
