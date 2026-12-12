"""G-TS-n2flex com o tamanho da lista tabu proporcional à instância.

Hipótese: H16 (experiments/hypotheses.md)
Baseline: G-TS-n2flex
Diferença: a lista tabu tem (J + C)/20 posições, em vez de 8.
Autor: Ryan Costa, 2026-12-07

Nocional
    Com 8 posições, a lista é a mesma da I_50 à I_1000, enquanto a vizinhança cresce de milhares para milhões de
    movimentos. Uma lista proporcional ao tamanho da instância proíbe voltar atrás por mais iterações nas instâncias
    maiores e deve reduzir a ciclagem.

Objetivo
    Verificar se o custo cai em relação ao G-TS-n2flex, principalmente nas instâncias médias (H16).

Implementação
    `divisor_lista_tabu=20`: o tamanho é (J + C)/20 arredondado, com J facilidades e C clientes, fixo durante a
    execução (8 na I_50, 18 na I_100, 50 na I_300 e 165 na I_1000). O restante é igual ao G-TS-n2flex.

Referências
    - Glover, F.; Laguna, M. (1997). Tabu Search. Kluwer.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "G-TS-n2flex-tabu_jc20"

CONSTRUTIVA = gulosa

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
