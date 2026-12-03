"""Catálogo das metaheurísticas comparadas e como cada uma é executada.

Toda metaheurística é chamada do mesmo jeito: ``executar_metaheuristica(sigla,
instância, semente, tempo_limite)``, que devolve um ``ResultadoBusca``
(``src/domain/result.py``). Com ``tempo_limite``, a parada é só por tempo, como
pede o trabalho; sem ele, valem os limites de iterações padrão (útil para testes
rápidos).

Construtiva de cada metaheurística (base do BIni):

- **TS**: solução aleatória viável sorteada com a semente da rodada. Partir da
  gulosa tornaria as 10 rodadas idênticas, porque a Busca Tabu é determinística.
- **PSO-***: solução gulosa, colocada como uma das partículas do enxame inicial.

Para acrescentar uma variante do PSO, basta uma entrada em ``VARIANTES_PSO``
(``src/metaheuristics/pso/variants.py``). Para outra metaheurística, acrescente a
sigla em ``METAHEURISTICAS`` e o caso correspondente em ``executar_metaheuristica``.
"""

from dataclasses import replace

import numpy as np

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive.randomized import solucao_aleatoria_viavel
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.variants import VARIANTES_PSO
from src.metaheuristics.tabu_search.algorithm import busca_tabu

METAHEURISTICAS: list[str] = ["TS"] + list(VARIANTES_PSO)
"""Siglas das metaheurísticas, na ordem usada nas tabelas e nos nomes de pasta."""


def executar_ts(inst: Instance, semente: int, tempo_limite: float | None) -> ResultadoBusca:
    """Busca Tabu a partir de uma solução aleatória viável sorteada com a semente."""
    inicial = solucao_aleatoria_viavel(inst, np.random.default_rng(semente))
    if tempo_limite is None:
        return busca_tabu(inst, inicial)
    return busca_tabu(inst, inicial, max_iter=None, max_iter_sem_melhoria=None, tempo_limite=tempo_limite)


def executar_pso(sigla: str, inst: Instance, semente: int, tempo_limite: float | None) -> ResultadoBusca:
    """Uma variante do PSO; com limite de tempo, desliga os limites de iterações."""
    parametros = VARIANTES_PSO[sigla]
    if tempo_limite is not None:
        parametros = replace(parametros, max_iter=None, max_sem_melhoria=None)
    return pso(inst, parametros, semente=semente, tempo_limite=tempo_limite)


def executar_metaheuristica(
    sigla: str, inst: Instance, semente: int, tempo_limite: float | None = None
) -> ResultadoBusca:
    """Executa uma metaheurística do catálogo pela sigla.

    Raises:
        KeyError: se a sigla não estiver no catálogo.

    """
    if sigla == "TS":
        return executar_ts(inst, semente, tempo_limite)
    if sigla in VARIANTES_PSO:
        return executar_pso(sigla, inst, semente, tempo_limite)
    raise KeyError(f"Metaheurística desconhecida: {sigla}. Opções: {', '.join(METAHEURISTICAS)}")
