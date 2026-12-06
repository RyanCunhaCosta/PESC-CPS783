r"""Troca única, total ou parcial (``n2flex``): a melhor das duas trocas para cada par de clientes.

Definição
---------
Para cada par de entradas com carga $(c_1, f_1)$ e $(c_2, f_2)$, com $c_1 < c_2$ e $f_1 \ne f_2$, há duas trocas
possíveis (ver ``swap.py`` e ``partial_swap.py``):

- **total** (N2): $c_1$ e $c_2$ trocam toda a carga, $q_1 = x_{c_1 f_1}$ e $q_2 = x_{c_2 f_2}$;
- **parcial** (N2_2): trocam $q = \min(q_1, q_2)$ unidades de cada lado, só quando $q_1 \ne q_2$.

Na troca única, o par só tem **um** movimento: a mais barata entre as que são válidas (empate: a total). Quando só uma
é válida (por exemplo, a total estoura uma capacidade e a parcial não, ou a parcial é válida e a total tem conflito),
fica a que existe. O movimento mantém a notação já usada: 4 posições para a total e 5 para a parcial
(``moves.py``), de modo que a lista tabu e a aplicação do movimento não mudam.

Diferença em relação a usar N2 e N2_2 juntos (``vizinhanca_n22``)
------------------------------------------------------------------
Com os dois separados, um par de cargas diferentes tem até dois movimentos. Aqui tem no máximo um, então a vizinhança
é menor e a escolha do próximo movimento ordena menos candidatos. O que se perde é a segunda melhor opção
do par (por exemplo, quando a melhor é tabu e a outra não seria).

Avaliação
---------
A mesma avaliação em blocos de ``swap.py``, mas as duas trocas são avaliadas numa só passada: as consultas ao bloqueio e
aos conflitos são feitas uma vez por par, e os deltas só são calculados para os pares com alguma troca válida.
"""

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.neighborhoods.swap import TAMANHO_BLOCO, delta_troca


def avaliar_trocas_flexiveis(
    estado: EstadoBusca,
) -> tuple[NDArray[np.int64], NDArray[np.int64], NDArray[np.int64], NDArray[np.int64]]:
    """Troca única: para cada par, a melhor entre a total e a parcial.

    Args:
        estado: solução corrente com as estruturas auxiliares.

    Returns:
        ``(n2, delta2, n22, delta22)``: as trocas totais escolhidas (matriz ``(n, 4)``) e as parciais escolhidas (matriz
        ``(m, 5)``), cada uma em ordem lexicográfica, com os deltas. Nenhum par aparece nas duas.

    """
    inst, X = estado.inst, estado.solucao.X
    C, cap, carga, bloqueio = inst.custos_transporte, inst.capacidades, estado.carga, estado.bloqueio
    conflito = inst.matriz_conflitos
    cli, fac = np.nonzero(X)
    qtd = X[cli, fac]

    totais: list[NDArray[np.int64]] = []
    delta_totais: list[NDArray[np.int64]] = []
    parciais: list[NDArray[np.int64]] = []
    delta_parciais: list[NDArray[np.int64]] = []
    for inicio in range(0, len(cli), TAMANHO_BLOCO):
        fim = inicio + TAMANHO_BLOCO
        c1, f1, q1 = cli[inicio:fim, None], fac[inicio:fim, None], qtd[inicio:fim, None]
        c2, f2, q2 = cli[None, :], fac[None, :], qtd[None, :]

        par = (c1 < c2) & (f1 != f2)
        bloqueio_c1_f2, bloqueio_c2_f1, em_conflito = bloqueio[c1, f2], bloqueio[c2, f1], conflito[c1, c2]
        q = np.minimum(q1, q2)

        total_valida = par & (bloqueio_c1_f2 - em_conflito == 0) & (bloqueio_c2_f1 - em_conflito == 0)
        total_valida &= (carga[f1] - q1 + q2 <= cap[f1]) & (carga[f2] - q2 + q1 <= cap[f2])
        # parcial: c2 só deixa de contar em f2 se sair por inteiro (q2 == q), e o mesmo para c1 em f1
        parcial_valida = par & (q1 != q2)
        parcial_valida &= bloqueio_c1_f2 - ((q2 == q) * em_conflito) == 0
        parcial_valida &= bloqueio_c2_f1 - ((q1 == q) * em_conflito) == 0

        linhas, colunas = np.nonzero(total_valida | parcial_valida)
        k1, k2 = inicio + linhas, colunas
        cliente1, cliente2, fac1, fac2 = cli[k1], cli[k2], fac[k1], fac[k2]
        a, b = qtd[k1], qtd[k2]
        menor = np.minimum(a, b)
        c1_f1, c1_f2, c2_f1, c2_f2 = C[cliente1, fac1], C[cliente1, fac2], C[cliente2, fac1], C[cliente2, fac2]
        d_total = delta_troca(a, b, c1_f1, c1_f2, c2_f1, c2_f2)
        d_parcial = delta_troca(menor, menor, c1_f1, c1_f2, c2_f1, c2_f2)

        tv, pv = total_valida[linhas, colunas], parcial_valida[linhas, colunas]
        usar_parcial = pv & (~tv | (d_parcial < d_total))
        usar_total = ~usar_parcial
        totais.append(np.column_stack((cliente1, cliente2, fac1, fac2))[usar_total])
        delta_totais.append(d_total[usar_total])
        parciais.append(np.column_stack((cliente1, cliente2, fac1, fac2, menor))[usar_parcial])
        delta_parciais.append(d_parcial[usar_parcial])

    return (*_ordenar(totais, delta_totais, 4), *_ordenar(parciais, delta_parciais, 5))


def _ordenar(
    partes: list[NDArray[np.int64]], deltas: list[NDArray[np.int64]], colunas: int
) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Junta os blocos e ordena por ``c1, c2, f1, f2`` (a ordem de geração das outras trocas)."""
    if not partes:
        return np.empty((0, colunas), dtype=np.int64), np.empty(0, dtype=np.int64)
    movimentos = np.concatenate(partes).astype(np.int64)
    delta = np.concatenate(deltas).astype(np.int64)
    ordem = np.lexsort((movimentos[:, 3], movimentos[:, 2], movimentos[:, 1], movimentos[:, 0]))
    return movimentos[ordem], delta[ordem]
