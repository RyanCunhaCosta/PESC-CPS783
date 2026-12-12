"""PSO híbrido com coeficientes de aceleração variando no tempo.

Hipótese: H7 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: c1 e c2 variam linearmente no tempo (c1 de 1,5 a 1,2 e c2 de 1,5 a 1,8), em vez de constantes em 2,0.
Autor: Ryan Costa, 2026-12-04

Nocional
    Mais peso cognitivo no início (exploração) e mais peso social no fim (convergência). Cuidado: os valores
    vêm de um artigo com 10 partículas e 10 iterações, e a mudança também reduz o valor médio de c1 e c2, o
    que confunde o efeito do cronograma.

Objetivo
    Verificar se coeficientes variando no tempo melhoram o PSO-YPL (H7).

Implementação
    c1 vai de 1,5 a 1,2 e c2 de 1,5 a 1,8 linearmente no tempo (`c1_final`, `c2_final`; dynamics.py).
    Atenção: os valores médios de c1 e c2 ficam abaixo de 2,0, então o efeito do cronograma se mistura com o do
    tamanho dos coeficientes.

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

NOME = "G-PSO-YPL-w_9to4_lin-coef_lin"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=0.9,
    w_final=0.4,
    forma_inercia='lin',
    c1=1.5,
    c1_final=1.2,
    c2=1.5,
    c2_final=1.8,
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
