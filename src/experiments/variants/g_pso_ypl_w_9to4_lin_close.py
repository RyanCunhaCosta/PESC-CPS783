"""PSO híbrido com busca local de fechamento de facilidade.

Hipótese: H9 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a busca local ganha o movimento de fechar uma facilidade e realocar toda a sua demanda.
Autor: Ryan Costa, 2026-12-04

Nocional
    A busca local atual (N1, N2 e troca parcial, em primeira melhora) só reduz o custo fixo ao esvaziar uma
    facilidade cliente a cliente, passando por estados piores que ela rejeita. O fechamento é um movimento
    composto, que atravessa esse vale.

Objetivo
    Verificar se o fechamento reduz o número de facilidades abertas e melhora o Avg do PSO-YPL (H9).

Implementação
    `fechamento_na_busca_local=True`: a busca local tenta, no fim de cada passada, fechar cada facilidade aberta
    (`fechar_facilidade`, first_improvement_kernel.py). A demanda de cada cliente vai, em partes se preciso, para
    as facilidades abertas de menor custo de transporte com capacidade livre e sem conflito; o fechamento só vale
    se toda a demanda coube e o custo total diminuiu, senão é desfeito.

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

NOME = "G-PSO-YPL-w_9to4_lin-close"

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
    fechamento_na_busca_local=True,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
