"""Busca Tabu partindo de uma solução aleatória viável.

Hipótese: H3 (experiments/hypotheses.md)
Baseline: G-TS
Diferença: construtiva aleatória (sorteada com a semente) em vez da gulosa.
Autor: equipe do projeto (repositório inicial); migrado para experiments/ em 2026-12-04

Nocional
    Como a Busca Tabu é determinística, partir sempre da gulosa faria as 10 rodadas idênticas.
    Partir de uma solução aleatória sorteada com a semente da rodada dá a diversidade de pontos de
    partida que as estatísticas (Avg, Std) pressupõem. O preço é um BIni bem pior que o da gulosa.

Objetivo
    Medir o efeito do ponto de partida aleatório sobre a Busca Tabu (H3) e fornecer rodadas com
    variabilidade entre sementes.

Referências
    - Glover, F. (1986). Future paths for integer programming and links to artificial intelligence.
      Computers & Operations Research, 13(5), 533-549.
    - Glover, F.; Laguna, M. (1997). Tabu Search. Kluwer.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import aleatoria
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "R-TS"

CONSTRUTIVA = aleatoria

PARAMETROS = ParametrosTS(
    tamanho_lista_tabu=8,
    divisor_lista_tabu=None,
    max_iter=None,
    max_iter_sem_melhoria=None,
    vizinhanca_n22=False,
    troca_flexivel=False,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
