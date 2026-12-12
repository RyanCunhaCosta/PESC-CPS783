"""N1_R: transferência de carga em direção à guia (seção 6 do documento do path relinking).

Escolhe-se um cliente ``c`` e duas facilidades ``f1`` (origem) e ``f2`` (destino) com ``X[c,f1] > guia[c,f1]`` e
``X[c,f2] < guia[c,f2]``. A quantidade é ``q = min(X[c,f1] - guia[c,f1], capacidade livre de f2)``, sem limitar pela
diferença do destino até a guia. O movimento exige que ``c`` possa ir para ``f2`` sem conflito. Se ``f2`` estava
fechada, é aberta; se ``f1`` fica sem carga, é fechada. Por construção o vizinho é viável.

Em vez de montar todos os vizinhos, só as posições em que a corrente difere da guia são enumeradas (as demais não
satisfazem as condições direcionais) e o custo de cada vizinho vem de uma fórmula de delta, em operações de vetor.
A ordem das combinações é a do documento: cliente, ``f1``, ``f2``, em ordem crescente; o empate de custo fica com a
primeira.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.relocation import delta_realocacao
from src.heuristics.neighborhoods.state import EstadoBusca

SEM_VIZINHO = np.iinfo(np.int64).max // 4


@dataclass
class Passo:
    """Um movimento escolhido: variação de custo e transferências ``(cliente, origem, destino, quantidade)``."""

    delta: int
    transferencias: list[tuple[int, int, int, int]]


@dataclass
class ParesDirecionais:
    """Combinações ``(c, f1, f2)`` com ``f1`` acima e ``f2`` abaixo da guia, e o excesso do cliente em ``f1``."""

    c: NDArray[np.int64]
    f1: NDArray[np.int64]
    f2: NDArray[np.int64]
    excesso: NDArray[np.int64]


def pares_direcionais(X: NDArray[np.int64], guia: NDArray[np.int64]) -> ParesDirecionais | None:
    """Todas as combinações (cliente, origem acima, destino abaixo), em ordem ``(c, f1, f2)``; ``None`` se não há."""
    dif = X - guia
    acima = np.argwhere(dif > 0)
    abaixo = np.argwhere(dif < 0)
    if len(acima) == 0 or len(abaixo) == 0:
        return None
    excesso = dif[acima[:, 0], acima[:, 1]]
    n_abaixo = np.bincount(abaixo[:, 0], minlength=X.shape[0])
    inicio_abaixo = np.cumsum(n_abaixo) - n_abaixo
    repeticoes = n_abaixo[acima[:, 0]]
    total = int(repeticoes.sum())
    if total == 0:
        return None
    origem = np.repeat(np.arange(len(acima)), repeticoes)
    dentro = np.arange(total) - np.repeat(np.cumsum(repeticoes) - repeticoes, repeticoes)
    destino = inicio_abaixo[acima[origem, 0]] + dentro
    return ParesDirecionais(acima[origem, 0], acima[origem, 1], abaixo[destino, 1], excesso[origem])


def melhor_n1(estado: EstadoBusca, pares: ParesDirecionais) -> Passo | None:
    """O vizinho de menor custo de N1_R, ou ``None`` se nenhum movimento for possível."""
    inst, X, y = estado.inst, estado.solucao.X, estado.solucao.y
    c, f1, f2 = pares.c, pares.f1, pares.f2
    q = np.minimum(pares.excesso, inst.capacidades[f2] - estado.carga[f2])
    valido = (q > 0) & ((X[c, f2] > 0) | (estado.bloqueio[c, f2] == 0))
    if not valido.any():
        return None
    ct, fixo = inst.custos_transporte, inst.custos_fixos
    delta = delta_realocacao(q, ct[c, f2], ct[c, f1], fixo[f2], fixo[f1], y[f2] == 0, estado.carga[f1] - q == 0)
    k = int(np.argmin(np.where(valido, delta, SEM_VIZINHO)))
    return Passo(int(delta[k]), [(int(c[k]), int(f1[k]), int(f2[k]), int(q[k]))])
