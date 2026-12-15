r"""Núcleo compilado (numba) do decodificador do PSO.

Por que numba
-------------
O decodificador ocupa de 98,7% a 99,8% do tempo do PSO. Ele é um laço sequencial
(cada cliente depende das capacidades e bloqueios deixados pelos anteriores), então
não dá para vetorizar com NumPy. Compilado com numba, o mesmo laço ficou de 50 a 67
vezes mais rápido nas medições feitas durante o desenvolvimento, gerando exatamente
as mesmas soluções. Como o critério de parada é por tempo, isso se traduz em muito
mais iterações do PSO dentro dos mesmos $J$ segundos.

O que fica aqui
---------------
Só os passos 2, 4 e 5 do decodificador (reparo de capacidade, alocação gulosa e
limpeza), que são os laços. O sorteio da abertura e a ordem dos clientes usam o
gerador de números aleatórios do NumPy e continuam em
``decoder.py``, para manter a mesma sequência de sorteios.

Empates
-------
``np.argmin`` devolve o primeiro índice de menor valor. Os laços abaixo percorrem as
facilidades em ordem crescente e só trocam a escolhida com ``<`` estrito, o que dá o
mesmo desempate.
"""

import numba
import numpy as np
from numpy.typing import NDArray


@numba.njit(cache=True)
def alocar(
    aberta: NDArray[np.bool_],
    ordem_clientes: NDArray[np.int64],
    ordem_reparo: NDArray[np.int64],
    demandas: NDArray[np.int64],
    capacidades: NDArray[np.int64],
    custos_transporte: NDArray[np.int64],
    custos_fixos: NDArray[np.int64],
    custo_abrir: NDArray[np.float64],
    vizinhos: NDArray[np.int64],
    n_vizinhos: NDArray[np.int64],
) -> tuple[NDArray[np.int64], NDArray[np.int64], int, int]:
    """Repara a capacidade, aloca os clientes na ordem dada e calcula o custo.

    Args:
        aberta: abertura sorteada (alterada no lugar pelo reparo e pelas aberturas extras).
        ordem_clientes: ordem em que os clientes são atendidos.
        ordem_reparo: facilidades em ordem crescente de $f_j / s_j$.
        demandas: $d_i$.
        capacidades: $s_j$.
        custos_transporte: matriz $c_{ij}$, ``(I, J)``.
        custos_fixos: $f_j$.
        custo_abrir: matriz $c_{ij} + f_j / s_j$, ``(I, J)``, para abrir uma fechada.
        vizinhos: tabela de conflitos; linha $i$ = clientes em conflito com $i$
            (``Instance.vizinhos_conflito``).
        n_vizinhos: quantos valores de cada linha de ``vizinhos`` valem.

    Returns:
        ``(y, X, demanda não atendida, custo)``.

    """
    n_clientes, n_facilidades = custos_transporte.shape
    demanda_total = demandas.sum()

    # passo 2: reparo de capacidade
    capacidade_aberta = 0
    for j in range(n_facilidades):
        if aberta[j]:
            capacidade_aberta += capacidades[j]
    for j in ordem_reparo:
        if capacidade_aberta >= demanda_total:
            break
        if not aberta[j]:
            aberta[j] = True
            capacidade_aberta += capacidades[j]

    # passo 4: alocação gulosa com múltiplas fontes
    X = np.zeros((n_clientes, n_facilidades), dtype=np.int64)
    falta = demandas.copy()
    sobra = capacidades.copy()
    bloqueado = np.zeros((n_clientes, n_facilidades), dtype=np.bool_)
    for i in ordem_clientes:
        while falta[i] > 0:
            # a aberta de menor c_ij que ainda tem folga e não atende ninguém em conflito com i
            escolhida = -1
            menor = np.iinfo(np.int64).max
            for j in range(n_facilidades):
                if aberta[j] and sobra[j] > 0 and not bloqueado[i, j] and custos_transporte[i, j] < menor:
                    menor = custos_transporte[i, j]
                    escolhida = j
            if escolhida < 0:
                # nenhuma aberta serve: abre a fechada de menor c_ij + f_j / s_j
                menor_abrir = np.inf
                for j in range(n_facilidades):
                    if not aberta[j] and sobra[j] > 0 and not bloqueado[i, j] and custo_abrir[i, j] < menor_abrir:
                        menor_abrir = custo_abrir[i, j]
                        escolhida = j
                if escolhida < 0:
                    break  # nenhuma facilidade pode atender o cliente
                aberta[escolhida] = True
            q = min(falta[i], sobra[escolhida])
            X[i, escolhida] += q
            falta[i] -= q
            sobra[escolhida] -= q
            # conflito: daqui em diante, os clientes em conflito com i não podem usar a escolhida
            for p in range(n_vizinhos[i]):
                bloqueado[vizinhos[i, p], escolhida] = True

    # passo 5: limpeza e custo
    y = np.zeros(n_facilidades, dtype=np.int64)
    custo = 0
    for j in range(n_facilidades):
        if aberta[j] and sobra[j] < capacidades[j]:
            y[j] = 1
            custo += custos_fixos[j]
    for i in range(n_clientes):
        for j in range(n_facilidades):
            custo += custos_transporte[i, j] * X[i, j]
    return y, X, int(falta.sum()), custo
