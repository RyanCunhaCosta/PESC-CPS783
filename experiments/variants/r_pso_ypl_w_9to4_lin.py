"""PSO híbrido com partícula semente aleatória.

Hipótese: H3 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a partícula semente é uma solução aleatória viável, em vez da gulosa.
Autor: Ryan Costa, 2026-12-04

Nocional
    A semente gulosa garante que o PSO nunca termina pior que a construtiva e dá um bom ponto de partida ao gbest.
    Trocá-la por uma solução aleatória viável mede o peso dessa semente. O BIni passa a ser o custo da solução
    aleatória, como no R-TS. O enxame continua com as demais partículas sorteadas ao acaso.
    Observação: `aleatoria` e o enxame usam geradores independentes, ambos iniciados com a mesma semente
    (`default_rng(semente)`); não esperamos efeito, mas isso não foi medido.

Objetivo
    Medir o efeito de tirar a semente gulosa do PSO (H3). Espera-se piora do Avg, maior nas instâncias grandes.

Referências
    - Proposta do planejamento das variações do projeto (Ryan Costa, 2026-12-04); a construtiva aleatória vem do
      notebook do Renan (ver src/heuristics/constructive/randomized.py).
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import aleatoria
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "R-PSO-YPL-w_9to4_lin"

CONSTRUTIVA = aleatoria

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
