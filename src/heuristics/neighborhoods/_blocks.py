r"""Partes comuns às trocas (N2, N2_2 e troca flexível): pares de entradas por blocos, validade e ordenação.

As três trocas olham os pares de entradas com carga ``(c1, f1)`` e ``(c2, f2)``. Os pares são avaliados em blocos de
``TAMANHO_BLOCO`` entradas contra todas as outras: cada condição vira uma matriz ``(bloco, todas)`` calculada por
*broadcasting* (vetor-coluna contra vetor-linha), o que limita a memória a $O(\text{bloco} \cdot |S|)$.
"""

from collections.abc import Iterator
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.state import EstadoBusca

TAMANHO_BLOCO = 256
"""Número de entradas ``(c1, f1)`` processadas por vez."""


@dataclass
class Bloco:
    """Um bloco de pares: as linhas são as entradas ``(c1, f1)`` do bloco e as colunas, todas as ``(c2, f2)``.

    Os campos ``c1, f1, q1`` são vetores-coluna ``(bloco, 1)`` e ``c2, f2, q2`` vetores-linha ``(1, |S|)``; ``inicio``
    é o índice da primeira entrada do bloco.
    """

    inicio: int
    c1: NDArray[np.int64]
    f1: NDArray[np.int64]
    q1: NDArray[np.int64]
    c2: NDArray[np.int64]
    f2: NDArray[np.int64]
    q2: NDArray[np.int64]


def entradas(estado: EstadoBusca) -> tuple[NDArray[np.int64], NDArray[np.int64], NDArray[np.int64]]:
    """Entradas com carga, em ordem: o cliente ``cli[k]`` recebe ``qtd[k]`` unidades da facilidade ``fac[k]``."""
    X = estado.solucao.X
    cli, fac = np.nonzero(X)
    return cli, fac, X[cli, fac]


def blocos(cli: NDArray[np.int64], fac: NDArray[np.int64], qtd: NDArray[np.int64]) -> Iterator[Bloco]:
    """Percorre os pares de entradas em blocos de ``TAMANHO_BLOCO`` linhas."""
    for inicio in range(0, len(cli), TAMANHO_BLOCO):
        fim = inicio + TAMANHO_BLOCO
        yield Bloco(
            inicio,
            cli[inicio:fim, None],
            fac[inicio:fim, None],
            qtd[inicio:fim, None],
            cli[None, :],
            fac[None, :],
            qtd[None, :],
        )


def troca_total_valida(estado: EstadoBusca, b: Bloco) -> NDArray[np.bool_]:
    """Pares em que a troca total (N2) é válida: capacidades e conflitos (o outro cliente sai por inteiro)."""
    cap, carga, bloqueio = estado.inst.capacidades, estado.carga, estado.bloqueio
    em_conflito = estado.inst.matriz_conflitos[b.c1, b.c2]
    valido = (b.c1 < b.c2) & (b.f1 != b.f2)
    valido &= bloqueio[b.c1, b.f2] - em_conflito == 0  # c1 cabe em f2 sem conflito
    valido &= bloqueio[b.c2, b.f1] - em_conflito == 0  # c2 cabe em f1 sem conflito
    valido &= carga[b.f1] - b.q1 + b.q2 <= cap[b.f1]
    valido &= carga[b.f2] - b.q2 + b.q1 <= cap[b.f2]
    return valido


def troca_parcial_valida(estado: EstadoBusca, b: Bloco) -> NDArray[np.bool_]:
    """Pares em que a troca parcial (N2_2, ``min(q1, q2)`` unidades) é válida.

    As cargas não mudam, então só os conflitos importam: ``c2`` só deixa de contar em ``f2`` se sair por inteiro
    (``q2 == q``), e o mesmo para ``c1`` em ``f1``. Pares com ``q1 == q2`` são trocas totais e ficam de fora.
    """
    bloqueio = estado.bloqueio
    em_conflito = estado.inst.matriz_conflitos[b.c1, b.c2]
    q = np.minimum(b.q1, b.q2)
    valido = (b.c1 < b.c2) & (b.f1 != b.f2) & (b.q1 != b.q2)
    valido &= bloqueio[b.c1, b.f2] - (b.q2 == q) * em_conflito == 0
    valido &= bloqueio[b.c2, b.f1] - (b.q1 == q) * em_conflito == 0
    return valido


def ordenar(
    partes: list[NDArray[np.int64]], deltas: list[NDArray[np.int64]], colunas: int
) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Junta os blocos e ordena por ``c1, c2, f1, f2`` (a ordem do notebook original).

    ``np.lexsort`` usa a última chave como a principal.
    """
    if not partes:
        return np.empty((0, colunas), dtype=np.int64), np.empty(0, dtype=np.int64)
    movimentos = np.concatenate(partes).astype(np.int64)
    delta = np.concatenate(deltas).astype(np.int64)
    ordem = np.lexsort((movimentos[:, 3], movimentos[:, 2], movimentos[:, 1], movimentos[:, 0]))
    return movimentos[ordem], delta[ordem]
