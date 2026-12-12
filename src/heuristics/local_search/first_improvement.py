r"""Busca local de primeira melhora, usada pelo PSO híbrido (PSO-H).

Método
------
Percorre três vizinhanças e aplica cada movimento assim que ele reduz o custo
(primeira melhora, em vez de varrer tudo e aplicar o melhor):

1. realocação (N1), ``neighborhoods/relocation.py``;
2. troca completa (N2), ``neighborhoods/swap.py``;
3. troca parcial, ``neighborhoods/partial_swap.py``;
4. opcionalmente, fechamento de facilidade (``fechar_facilidade``): realoca toda a demanda de uma facilidade para as
   outras abertas e a fecha, se isso reduzir o custo (custo fixo menos o aumento de transporte).

As passadas se repetem até nenhuma melhorar ou até ``max_passadas``. O resultado
é um ótimo local em relação às três vizinhanças (se a busca não parar antes por
passadas ou por prazo).

Por que primeira melhora
------------------------
A busca local roda dentro do laço do PSO, toda vez que o gbest melhora. A
primeira melhora aplica movimentos sem avaliar a vizinhança inteira antes, o que
dá progresso mais cedo por unidade de tempo. Como ela só aceita movimentos que
melhoram, não precisa de memória como a da Busca Tabu.

Hibridização
------------
Combinar uma metaheurística populacional com uma busca local (às vezes chamado
de algoritmo memético) une a exploração do espaço feita pelo enxame com a
intensificação fina ao redor da melhor solução. Ver Talbi, E.-G. (2009),
*Metaheuristics: From Design to Implementation*, Wiley, cap. 5.

Custo e prazo
-------------
Uma passada custa $O(I J^2)$ na realocação e $O(J^2 \bar{n}^2)$ nas
trocas, em que $\bar{n}$ é o número médio de clientes por facilidade. Nas
instâncias grandes uma passada pode levar segundos (na versão em Python puro,
cerca de 50 s na I_500), então a busca confere um prazo a cada
cliente (N1) e a cada facilidade (trocas) e para no meio da passada se ele vencer.

Implementação
-------------
Os laços rodam compilados com numba (``first_improvement_kernel.py``);
esta função só prepara as estruturas, chama os núcleos e confere o prazo entre uma
chamada e outra. Dentro de uma passada, os clientes e as facilidades são percorridos
em ordem crescente de índice.
"""

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.local_search.first_improvement_kernel import fechar_facilidade, realocar_cliente, trocar_a_partir_de
from src.utils.timing import passou_do_prazo

Estruturas = tuple[NDArray[np.int64], NDArray[np.int64], NDArray[np.int64], NDArray[np.int64], NDArray[np.int64]]


def _estruturas_auxiliares(X: NDArray[np.int64], conflito: NDArray[np.bool_], J: int, I: int) -> Estruturas:
    """Carga, bloqueio e listas de membros de cada facilidade, no formato do núcleo compilado.

    ``membros[j, :n_membros[j]]`` são os clientes que ``j`` atende, e ``posicao[i, j]`` é o lugar de ``i`` nessa
    lista (``-1`` se ``j`` não atende ``i``); ver ``first_improvement_kernel.py``.
    """
    atende = X > 0
    carga = X.sum(axis=0)
    bloqueio = conflito.astype(np.int64) @ atende.astype(np.int64)
    n_membros = atende.sum(axis=0).astype(np.int64)
    membros = np.zeros((J, I), dtype=np.int64)
    posicao = np.full((I, J), -1, dtype=np.int64)
    for j in range(J):
        clientes = np.flatnonzero(atende[:, j])
        membros[j, : clientes.size] = clientes
        posicao[clientes, j] = np.arange(clientes.size)
    return carga, bloqueio, membros, n_membros, posicao


def busca_local(
    solucao: Solucao,
    inst: Instance,
    max_passadas: int = 5,
    prazo: float | None = None,
    fechamento: bool = False,
) -> Solucao:
    """Melhora uma solução viável com N1, N2 e troca parcial (primeira melhora), e opcionalmente fechamento.

    Args:
        solucao: solução viável de partida (não é alterada).
        inst: instância.
        max_passadas: número máximo de passadas pelas vizinhanças.
        prazo: instante (``time.perf_counter()``) em que a busca deve parar,
            mesmo no meio de uma passada. ``None`` desliga o prazo.
        fechamento: se ``True``, cada passada termina tentando fechar cada facilidade aberta
            (``fechar_facilidade``, no núcleo compilado).

    Returns:
        Uma nova solução, viável e com custo menor ou igual ao da entrada.

    """
    # cópias contíguas em int64, o formato que o código compilado espera
    y = solucao.y.astype(np.int64).copy()
    X = np.ascontiguousarray(solucao.X, dtype=np.int64).copy()
    C = np.ascontiguousarray(inst.custos_transporte, dtype=np.int64)
    F = np.ascontiguousarray(inst.custos_fixos, dtype=np.int64)
    cap = np.ascontiguousarray(inst.capacidades, dtype=np.int64)
    conflito = np.ascontiguousarray(inst.matriz_conflitos)
    vizinhos, n_vizinhos = inst.vizinhos_conflito, inst.n_vizinhos_conflito
    carga, bloqueio, membros, n_membros, posicao = _estruturas_auxiliares(X, conflito, inst.J, inst.I)

    for _ in range(max_passadas):
        melhorou = False
        for c in range(inst.I):  # N1: realocação do cliente c de f1 para f2
            if passou_do_prazo(prazo):
                return Solucao(y, X)
            if realocar_cliente(c, y, X, C, F, cap, carga, bloqueio, membros, n_membros, posicao,
                                vizinhos, n_vizinhos):
                melhorou = True
        for f1 in range(inst.J):  # N2 e troca parcial entre (c1, f1) e (c2, f2)
            if passou_do_prazo(prazo):
                return Solucao(y, X)
            if trocar_a_partir_de(f1, X, C, cap, carga, bloqueio, conflito, membros, n_membros, posicao,
                                  vizinhos, n_vizinhos):
                melhorou = True
        if fechamento:
            for f in range(inst.J):  # fechamento: realoca toda a demanda de f e a fecha, se compensar
                if passou_do_prazo(prazo):
                    return Solucao(y, X)
                if fechar_facilidade(f, y, X, C, F, cap, carga, bloqueio, membros, n_membros, posicao,
                                     vizinhos, n_vizinhos):
                    melhorou = True
        if not melhorou:
            break
    return Solucao(y, X)
