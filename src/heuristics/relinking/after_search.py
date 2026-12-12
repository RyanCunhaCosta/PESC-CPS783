"""Path relinking depois da metaheurística (seção 9 do documento).

A Busca Tabu ou o PSO roda pelo prazo ``J`` completo; em seguida o path relinking pode usar até ``J/10`` segundos a
mais, então a rodada dura até ``1,1 J``. A melhor solução da metaheurística em ``J`` e a do path relinking ficam
registradas separadamente, para medir o ganho do procedimento sobre a mesma rodada.
"""

from typing import Any

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.relinking.allocation_space.path import path_relinking
from src.heuristics.relinking.elite import ListaElite

FRACAO_DO_PRAZO = 0.1


def relinking_final(
    inst: Instance,
    elite: ListaElite,
    solucao: Solucao,
    custo: int,
    tempo_limite: float | None,
    rng: np.random.Generator | None = None,
) -> tuple[Solucao, int, dict[str, Any]]:
    """Roda o path relinking e devolve a melhor entre a solução da metaheurística e a do caminho.

    Args:
        inst: instância.
        elite: elite montada durante a busca.
        solucao: melhor solução da metaheurística ao fim do prazo.
        custo: custo dela.
        tempo_limite: prazo ``J`` da metaheurística (o path relinking recebe ``J/10``); ``None`` = sem prazo.
        rng: se informado, a guia é sorteada (ver ``ListaElite.escolher_inicial_e_guia``).

    Returns:
        A melhor solução, o custo dela e o dicionário ``pr`` para ``extras`` (custo da metaheurística, custo após o
        path relinking, tempo, iterações, motivo de parada, tamanho da elite e distância até a guia).

    """
    limite = tempo_limite * FRACAO_DO_PRAZO if tempo_limite is not None else None
    resultado = path_relinking(inst, elite, limite, rng)
    info: dict[str, Any] = {"custo_mh": custo, "custo_pr": custo, "tempo": 0.0, "iteracoes": 0}
    if resultado is None:
        return solucao, custo, info | {"parada": "elite vazia", "tamanho_elite": 0, "dif_inicial": 0}
    info |= {
        "custo_pr": resultado.custo,
        "tempo": resultado.tempo,
        "iteracoes": resultado.iteracoes,
        "parada": resultado.parada,
        "tamanho_elite": resultado.tamanho_elite,
        "dif_inicial": resultado.dif_inicial,
    }
    if resultado.custo < custo:
        return resultado.solucao, resultado.custo, info
    return solucao, custo, info
