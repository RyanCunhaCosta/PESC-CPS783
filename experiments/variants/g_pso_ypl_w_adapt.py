"""PSO híbrido com inércia adaptativa.

Hipótese: H4 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: inércia adaptativa (ajustada pela taxa de partículas que melhoram), em vez do cronograma linear.
Autor: Ryan Costa, 2026-12-04

Nocional
    A inércia reage ao progresso do enxame, em vez de seguir um cronograma fixo. No artigo de referência foi
    a melhor das nove modificações comparadas (ajuste de Nickabadi et al., citado no artigo). Os testes de
    lá são em funções contínuas, não em localização.

Objetivo
    Verificar se a inércia adaptativa supera a linear (H4).

Implementação
    `forma_inercia="adapt"` (dynamics.py): w = (w_max - w_min) Ps + w_min, com a faixa [0, 1] do artigo
    (`w_inicial=1,0` e `w_final=0,0`) e Ps a fração de partículas que melhoraram o pbest na iteração anterior
    (Ps = 0 na primeira iteração).

Referências
    - Jakubcová, M.; Máca, P.; Pech, P. (2014). A Comparison of Selected Modifications of the Particle Swarm
      Optimization Algorithm. Journal of Applied Mathematics, 2014, 293087. Arquivo: docs/articles/A
      Comparison of Selected Modifications of the Particle Swarm.pdf
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_adapt"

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
