"""Regra de escolha do próximo movimento da Busca Tabu.

Regra (a mesma do notebook do Renan):

1. ordenar os vizinhos pelo custo, mantendo a ordem de geração nos empates;
2. escolher o primeiro que **melhora a melhor solução já encontrada**, mesmo que
   seja tabu (critério de aspiração), ou que **não é tabu**;
3. se todos os vizinhos forem tabu e nenhum satisfizer a aspiração, escolher o
   de menor custo.

O movimento escolhido é aplicado mesmo que piore a solução corrente. É isso que
permite à Busca Tabu sair de ótimos locais, enquanto a lista tabu impede que ela
volte imediatamente.

Eficiência
----------
Nas instâncias grandes a vizinhança tem mais de um milhão de vizinhos, e
ordená-la inteira a cada iteração seria caro. Como cada entrada da lista tabu
bloqueia no máximo um vizinho, basta ordenar os $k = |T| + 1$ menores (com
todos os empates do k-ésimo): entre eles há pelo menos um não tabu, e a escolha
é exatamente a mesma que se obteria ordenando tudo.
"""

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.moves import Movimento
from src.heuristics.neighborhoods.neighborhood import VizinhancaAvaliada
from src.metaheuristics.tabu_search.tabu_list import ListaTabu


def primeiros_em_ordem(delta: NDArray[np.int64], k: int) -> NDArray[np.int64]:
    """Índices dos ``k`` menores deltas (com empates), em ordem estável de delta.

    Args:
        delta: variação de custo de cada vizinho.
        k: quantos vizinhos, no mínimo, devem vir ordenados.

    Returns:
        Índices dos vizinhos em ordem crescente de ``delta``; nos empates, pela
        ordem de geração.

    """
    if len(delta) <= k:
        return np.argsort(delta, kind="stable")
    limiar = np.partition(delta, k - 1)[k - 1]
    candidatos = np.flatnonzero(delta <= limiar)
    return candidatos[np.argsort(delta[candidatos], kind="stable")]


def escolher_movimento(
    vizinhanca: VizinhancaAvaliada, custo_atual: int, melhor_custo: int, lista_tabu: ListaTabu
) -> tuple[Movimento, int]:
    """Aplica a regra de escolha.

    Args:
        vizinhanca: vizinhos avaliados (não vazia).
        custo_atual: custo da solução corrente.
        melhor_custo: custo da melhor solução já encontrada.
        lista_tabu: movimentos proibidos.

    Returns:
        O movimento escolhido e o seu delta.

    """
    ordem = primeiros_em_ordem(vizinhanca.delta, len(lista_tabu) + 1)
    for k in ordem:
        delta = int(vizinhanca.delta[k])
        movimento = vizinhanca.movimento(int(k))
        if custo_atual + delta < melhor_custo or not lista_tabu.eh_tabu(movimento):
            return movimento, delta
    k = int(ordem[0])  # todos tabu: fica com o de menor custo
    return vizinhanca.movimento(k), int(vizinhanca.delta[k])
