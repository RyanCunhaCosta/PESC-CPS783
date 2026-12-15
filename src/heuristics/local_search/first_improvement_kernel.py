r"""Núcleo compilado (numba) da busca local de primeira melhora.

Por que numba
-------------
No PSO híbrido a busca local ocupa a maior parte do tempo (86% na I_200, em medição
feita durante o desenvolvimento). Ela é sequencial por natureza (cada movimento
aplicado muda as cargas e os conflitos que o próximo consulta), então não há o que
vetorizar; compilada, roda dezenas de vezes mais rápido que em Python puro.

Estruturas mantidas durante a busca
-----------------------------------
- ``carga[j]``: soma das quantidades enviadas por $j$;
- ``bloqueio[i, j]``: quantos clientes em conflito com $i$ a facilidade $j$
  atende ($B_{ij}$ de ``neighborhoods/state.py``). O cliente $i$ pode
  ser atendido por $j$ se e só se $B_{ij} = 0$;
- ``membros[j, :n_membros[j]]``: os clientes atendidos por $j$, com
  ``posicao[i, j]`` (índice de $i$ nessa lista, ou $-1$) para remover em $O(1)$:
  quem sai troca de lugar com o último da lista (por isso a ordem da lista muda);
- ``vizinhos[i, :n_vizinhos[i]]``: os clientes em conflito com $i$
  (``Instance.vizinhos_conflito``), só lidos.

Fórmulas
--------
As mesmas de ``neighborhoods/relocation.py``,
``neighborhoods/swap.py`` e
``neighborhoods/partial_swap.py``,
escritas aqui de novo porque o código compilado não chama funções Python.

Prazo
-----
O código compilado não consulta o relógio. Por isso cada chamada faz só um pedaço
da passada (um cliente no N1, uma facilidade $f_1$ nas trocas) e o laço em Python
(``first_improvement.py``) confere o prazo entre os pedaços.
"""

import numba
import numpy as np
from numpy.typing import NDArray


@numba.njit(cache=True)
def _entrar(
    i: int,
    j: int,
    membros: NDArray[np.int64],
    n_membros: NDArray[np.int64],
    posicao: NDArray[np.int64],
    bloqueio: NDArray[np.int64],
    vizinhos: NDArray[np.int64],
    n_vizinhos: NDArray[np.int64],
) -> None:
    """Registra que ``j`` passou a atender ``i`` (se ainda não atendia)."""
    if posicao[i, j] >= 0:
        return
    posicao[i, j] = n_membros[j]
    membros[j, n_membros[j]] = i
    n_membros[j] += 1
    for p in range(n_vizinhos[i]):
        bloqueio[vizinhos[i, p], j] += 1


@numba.njit(cache=True)
def _sair(
    i: int,
    j: int,
    membros: NDArray[np.int64],
    n_membros: NDArray[np.int64],
    posicao: NDArray[np.int64],
    bloqueio: NDArray[np.int64],
    vizinhos: NDArray[np.int64],
    n_vizinhos: NDArray[np.int64],
) -> None:
    """Registra que ``j`` deixou de atender ``i`` (troca com o último da lista)."""
    k = posicao[i, j]
    ultimo = membros[j, n_membros[j] - 1]
    membros[j, k] = ultimo
    posicao[ultimo, j] = k
    n_membros[j] -= 1
    posicao[i, j] = -1
    for p in range(n_vizinhos[i]):
        bloqueio[vizinhos[i, p], j] -= 1


@numba.njit(cache=True)
def realocar_cliente(
    c: int,
    y: NDArray[np.int64],
    X: NDArray[np.int64],
    custos_transporte: NDArray[np.int64],
    custos_fixos: NDArray[np.int64],
    capacidades: NDArray[np.int64],
    carga: NDArray[np.int64],
    bloqueio: NDArray[np.int64],
    membros: NDArray[np.int64],
    n_membros: NDArray[np.int64],
    posicao: NDArray[np.int64],
    vizinhos: NDArray[np.int64],
    n_vizinhos: NDArray[np.int64],
) -> bool:
    """N1 para o cliente ``c``: aplica toda realocação ``f1 → f2`` que melhora.

    Returns:
        ``True`` se algum movimento foi aplicado.

    """
    n_facilidades = y.shape[0]
    melhorou = False
    for f1 in range(n_facilidades):
        if X[c, f1] == 0:
            continue
        for f2 in range(n_facilidades):
            if f1 == f2 or X[c, f1] == 0 or bloqueio[c, f2] > 0:
                continue
            t = min(X[c, f1], capacidades[f2] - carga[f2])  # o que cabe na folga de f2
            if t <= 0:
                continue
            abre = 1 if y[f2] == 0 else 0
            fecha = 1 if carga[f1] == t else 0  # f1 tem carga, logo está aberta (ver relocation.py)
            # delta = variação do transporte + custo fixo de abrir f2 - custo fixo economizado ao esvaziar f1
            delta = (
                t * (custos_transporte[c, f2] - custos_transporte[c, f1])
                + custos_fixos[f2] * abre
                - custos_fixos[f1] * fecha
            )
            if delta < 0:  # primeira melhora: aplica na hora e continua a varredura
                X[c, f1] -= t
                X[c, f2] += t
                carga[f1] -= t
                carga[f2] += t
                y[f2] = 1
                _entrar(c, f2, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
                if X[c, f1] == 0:
                    _sair(c, f1, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
                if carga[f1] == 0:
                    y[f1] = 0
                melhorou = True
    return melhorou


@numba.njit(cache=True)
def trocar_a_partir_de(
    f1: int,
    X: NDArray[np.int64],
    custos_transporte: NDArray[np.int64],
    capacidades: NDArray[np.int64],
    carga: NDArray[np.int64],
    bloqueio: NDArray[np.int64],
    conflito: NDArray[np.bool_],
    membros: NDArray[np.int64],
    n_membros: NDArray[np.int64],
    posicao: NDArray[np.int64],
    vizinhos: NDArray[np.int64],
    n_vizinhos: NDArray[np.int64],
) -> bool:
    """N2 (troca completa) e troca parcial entre ``(c1, f1)`` e ``(c2, f2)``, para todo ``f2 > f1``.

    Para cada par de clientes tenta primeiro a troca completa e, se ela não servir,
    a parcial. As listas de clientes de ``f1`` e ``f2`` são copiadas antes de
    percorrê-las, porque os movimentos aplicados as alteram.

    Returns:
        ``True`` se algum movimento foi aplicado.

    """
    n_facilidades = carga.shape[0]
    melhorou = False
    for f2 in range(f1 + 1, n_facilidades):
        lista1 = membros[f1, : n_membros[f1]].copy()
        for c1 in lista1:
            lista2 = membros[f2, : n_membros[f2]].copy()
            for c2 in lista2:
                a = X[c1, f1]
                b = X[c2, f2]
                if a == 0 or b == 0 or c1 == c2:
                    continue
                q = min(a, b)
                for tentativa in range(2):  # 0: troca completa (N2); 1: parcial
                    qa = a if tentativa == 0 else q
                    qb = b if tentativa == 0 else q
                    # c1 manda qa de f1 para f2 e c2 manda qb de f2 para f1 (sem custo fixo: ninguém abre ou fecha)
                    delta = qa * (custos_transporte[c1, f2] - custos_transporte[c1, f1]) + qb * (
                        custos_transporte[c2, f1] - custos_transporte[c2, f2]
                    )
                    if delta >= 0:
                        continue
                    # as cargas depois da troca precisam caber nas capacidades
                    if carga[f1] - qa + qb > capacidades[f1] or carga[f2] - qb + qa > capacidades[f2]:
                        continue
                    # c2 só deixa de contar em f2 se sair por inteiro (idem c1 em f1)
                    sai_c2 = X[c2, f2] == qb and conflito[c1, c2]
                    sai_c1 = X[c1, f1] == qa and conflito[c2, c1]
                    if bloqueio[c1, f2] - (1 if sai_c2 else 0) > 0:
                        continue
                    if bloqueio[c2, f1] - (1 if sai_c1 else 0) > 0:
                        continue
                    X[c1, f1] -= qa
                    X[c1, f2] += qa
                    X[c2, f2] -= qb
                    X[c2, f1] += qb
                    carga[f1] += qb - qa
                    carga[f2] += qa - qb
                    if X[c1, f1] == 0:
                        _sair(c1, f1, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
                    if X[c2, f2] == 0:
                        _sair(c2, f2, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
                    _entrar(c1, f2, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
                    _entrar(c2, f1, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
                    melhorou = True
                    break
    return melhorou


@numba.njit(cache=True)
def fechar_facilidade(
    f: int,
    y: NDArray[np.int64],
    X: NDArray[np.int64],
    custos_transporte: NDArray[np.int64],
    custos_fixos: NDArray[np.int64],
    capacidades: NDArray[np.int64],
    carga: NDArray[np.int64],
    bloqueio: NDArray[np.int64],
    membros: NDArray[np.int64],
    n_membros: NDArray[np.int64],
    posicao: NDArray[np.int64],
    vizinhos: NDArray[np.int64],
    n_vizinhos: NDArray[np.int64],
) -> bool:
    """Fechamento: tenta realocar toda a demanda da facilidade ``f`` para as outras abertas e fechá-la.

    É um movimento composto: a realocação cliente a cliente (N1) só reduz o custo fixo quando a facilidade
    esvazia, passando por estados piores que a primeira melhora rejeita. Aqui a demanda de cada cliente de ``f`` vai,
    em partes se preciso, para as facilidades já abertas de menor custo de transporte que tenham capacidade livre e
    nenhum cliente em conflito. O movimento só vale se toda a demanda coube e o custo total diminuiu
    (``custo fixo de f`` menos o aumento de transporte). Caso contrário, tudo é desfeito.

    Returns:
        ``True`` se a facilidade foi fechada.

    """
    if y[f] == 0 or carga[f] == 0:
        return False
    n_facilidades = y.shape[0]
    clientes = membros[f, : n_membros[f]].copy()
    n = clientes.shape[0]
    mov_c = np.empty(n * n_facilidades, dtype=np.int64)
    mov_g = np.empty(n * n_facilidades, dtype=np.int64)
    mov_q = np.empty(n * n_facilidades, dtype=np.int64)
    n_mov = 0
    delta = -custos_fixos[f]
    coube = True
    for idx in range(n):
        c = clientes[idx]
        resto = X[c, f]
        while resto > 0:  # manda a carga de c para a aberta mais barata com folga e sem conflito, em partes
            destino = -1
            custo_destino = 0
            for g in range(n_facilidades):
                if g == f or y[g] == 0 or carga[g] >= capacidades[g] or bloqueio[c, g] > 0:
                    continue
                if destino < 0 or custos_transporte[c, g] < custo_destino:
                    destino = g
                    custo_destino = custos_transporte[c, g]
            if destino < 0:
                coube = False
                break
            q = min(resto, capacidades[destino] - carga[destino])
            X[c, f] -= q
            X[c, destino] += q
            carga[f] -= q
            carga[destino] += q
            _entrar(c, destino, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
            if X[c, f] == 0:
                _sair(c, f, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
            mov_c[n_mov] = c
            mov_g[n_mov] = destino
            mov_q[n_mov] = q
            n_mov += 1
            delta += q * (custos_transporte[c, destino] - custos_transporte[c, f])
            resto -= q
        if not coube:
            break
    if coube and delta < 0:
        y[f] = 0
        return True
    for m in range(n_mov - 1, -1, -1):  # desfaz, do último movimento para o primeiro
        c = mov_c[m]
        g = mov_g[m]
        q = mov_q[m]
        X[c, g] -= q
        X[c, f] += q
        carga[g] -= q
        carga[f] += q
        if X[c, g] == 0:
            _sair(c, g, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
        _entrar(c, f, membros, n_membros, posicao, bloqueio, vizinhos, n_vizinhos)
    return False
