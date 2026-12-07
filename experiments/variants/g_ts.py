"""Busca Tabu partindo da solução gulosa por custo de transporte (base do TS).

Hipótese: nenhuma (base)
Baseline: n/a
Diferença: n/a (base)
Autor: Ryan Costa, 2026-12-03

Nocional
    A Busca Tabu (vizinhanças N1 e N2, lista tabu curta, critério de aspiração) é determinística.
    Partir da gulosa dá o mesmo BIni do PSO, o que torna a comparação entre os dois algoritmos justa
    em relação ao ponto de partida. Como não há sorteio, as 10 rodadas dão o mesmo resultado (Std = 0).

Objetivo
    Servir de base do TS e de referência de comparação com o PSO (mesma construtiva).

Referências
    - Glover, F. (1986). Future paths for integer programming and links to artificial intelligence.
      Computers & Operations Research, 13(5), 533-549.
    - Glover, F.; Laguna, M. (1997). Tabu Search. Kluwer.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "G-TS"

CONSTRUTIVA = gulosa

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
