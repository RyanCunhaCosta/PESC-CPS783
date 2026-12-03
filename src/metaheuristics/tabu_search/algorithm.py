"""Laço principal da Busca Tabu (versão v2 do Renan, com avaliação vetorizada).

Pseudocódigo::

    s <- solução inicial; melhor <- s; T <- lista tabu vazia
    enquanto o critério de parada não for atingido:
        V <- N1(s) ∪ N2(s), cada vizinho com seu delta          # neighborhoods/
        m <- primeiro de V, em ordem de custo, que
               melhora `melhor` (aspiração) ou não está em T     # selection.py
             (se todos estiverem em T: o de menor custo)
        s <- aplicar m a s;  T <- T + inverso(m)                 # tabu_list.py
        se custo(s) < custo(melhor): melhor <- s
    devolve melhor

A parada fica em ``src/metaheuristics/stopping.py``.

Em relação ao notebook ``busca_tabu_renan_v2.ipynb``, a sequência de soluções
visitadas é idêntica (``tests/test_metaheuristics.py`` compara iteração a
iteração). O que muda é a velocidade: a avaliação da vizinhança é vetorizada e
as estruturas auxiliares são atualizadas incrementalmente, o que leva a
iteração na I_1000 para cerca de 0,4 s.

Parâmetros padrão: lista tabu de tamanho 8, 300 iterações ou 50 sem melhora
(valores da v2). Nos experimentos, a parada é só por tempo.

Referências: Glover, F. (1986). Future paths for integer programming and links
to artificial intelligence. *Computers & Operations Research*, 13(5), 533-549.
Glover, F.; Laguna, M. (1997). *Tabu Search*. Kluwer.
"""

import time
from typing import Any

from src.domain.instance import Instance
from src.domain.result import Melhoria, ResultadoBusca
from src.domain.solution import Solucao
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca
from src.heuristics.neighborhoods.state import EstadoBusca
from src.metaheuristics.stopping import CriterioParada
from src.metaheuristics.tabu_search.selection import escolher_movimento
from src.metaheuristics.tabu_search.tabu_list import ListaTabu


def busca_tabu(
    inst: Instance,
    solucao_inicial: Solucao,
    tamanho_lista_tabu: int = 8,
    max_iter: int | None = 300,
    max_iter_sem_melhoria: int | None = 50,
    tempo_limite: float | None = None,
    guardar_historico: bool = False,
) -> ResultadoBusca:
    """Executa a Busca Tabu a partir de uma solução viável.

    Args:
        inst: instância.
        solucao_inicial: ponto de partida (viável).
        tamanho_lista_tabu: por quantas iterações um movimento fica proibido.
        max_iter: limite de iterações (``None`` = sem limite).
        max_iter_sem_melhoria: para após tantas iterações sem melhorar o melhor
            custo (``None`` = sem limite).
        tempo_limite: limite de tempo em segundos (``None`` = sem limite).
        guardar_historico: se ``True``, registra o custo corrente e o melhor em
            todas as iterações (para gráficos).

    Returns:
        O resultado da rodada. ``extras["parada"]`` informa o critério que parou a busca.

    Raises:
        ValueError: se nenhum critério de parada for informado.

    """
    parada = CriterioParada(max_iter, max_iter_sem_melhoria, tempo_limite)
    inicio = time.perf_counter()
    estado = EstadoBusca(inst, solucao_inicial)
    custo_inicial = estado.custo
    melhor_solucao = estado.solucao.copia()
    melhor_custo = estado.custo
    melhorias = [Melhoria(0, 0.0, melhor_custo)]
    historico: list[dict[str, Any]] = []
    if guardar_historico:
        historico.append({"iteracao": 0, "tempo": 0.0, "atual": estado.custo, "melhor": melhor_custo})
    lista_tabu = ListaTabu(tamanho_lista_tabu)
    iteracao = 0
    sem_melhoria = 0

    while True:
        motivo = parada.motivo_parada(iteracao, sem_melhoria, time.perf_counter() - inicio)
        if motivo is not None:
            break
        vizinhanca = avaliar_vizinhanca(estado)
        if len(vizinhanca) == 0:
            motivo = "sem vizinhos"
            break
        iteracao += 1

        movimento, delta = escolher_movimento(vizinhanca, estado.custo, melhor_custo, lista_tabu)
        lista_tabu.registrar(movimento)
        aplicar_movimento(estado, movimento, delta)

        if estado.custo < melhor_custo:
            melhor_solucao = estado.solucao.copia()
            melhor_custo = estado.custo
            melhorias.append(Melhoria(iteracao, time.perf_counter() - inicio, melhor_custo))
            sem_melhoria = 0
        else:
            sem_melhoria += 1
        if guardar_historico:
            historico.append(
                {
                    "iteracao": iteracao,
                    "tempo": time.perf_counter() - inicio,
                    "atual": estado.custo,
                    "melhor": melhor_custo,
                }
            )

    return ResultadoBusca(
        solucao=melhor_solucao,
        custo=melhor_custo,
        custo_inicial=custo_inicial,
        nao_atendida=melhor_solucao.demanda_nao_atendida(inst),
        iteracoes=iteracao,
        tempo_total=time.perf_counter() - inicio,
        tempo_ate_melhor=melhorias[-1].tempo,
        melhorias=melhorias,
        historico=historico,
        extras={"parada": motivo, "tamanho_lista_tabu": tamanho_lista_tabu},
    )
