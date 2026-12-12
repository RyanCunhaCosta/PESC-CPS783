"""Busca Tabu com troca única, partindo da gulosa com desempate aleatório, e lista proporcional.

Hipótese: H16 (experiments/hypotheses.md)
Baseline: T-TS-n2flex
Diferença: a lista tabu tem (J + C)/20 posições, em vez de 8.
Autor: Ryan Costa, 2026-12-07

Nocional
    Combina a troca única, total ou parcial (`n2flex`), com a partida gulosa de empates sorteados (`T`), que dá
    soluções iniciais diferentes entre as sementes.

Objetivo
    Verificar se a lista proporcional muda o resultado, combinada com a troca única e a partida `T` (H16).

Implementação
    `troca_flexivel=True`, construtiva `gulosa_desempate` e lista tabu com
    (J + C)/20 posições (`divisor_lista_tabu=20`).

Referências
    - Glover, F.; Laguna, M. (1997). Tabu Search. Kluwer.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa_desempate
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "T-TS-n2flex-tabu_jc20"

CONSTRUTIVA = gulosa_desempate

PARAMETROS = ParametrosTS(
    tamanho_lista_tabu=None,
    divisor_lista_tabu=20,
    max_iter=None,
    max_iter_sem_melhoria=None,
    vizinhanca_n22=False,
    troca_flexivel=True,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
