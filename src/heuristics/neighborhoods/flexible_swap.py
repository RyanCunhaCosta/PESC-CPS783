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

from src.heuristics.neighborhoods._blocks import (
    blocos,
    entradas,
    ordenar,
    troca_parcial_valida,
    troca_total_valida,
)
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.neighborhoods.swap import delta_troca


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
    C = estado.inst.custos_transporte
    cli, fac, qtd = entradas(estado)
    totais: list[NDArray[np.int64]] = []
    delta_totais: list[NDArray[np.int64]] = []
    parciais: list[NDArray[np.int64]] = []
    delta_parciais: list[NDArray[np.int64]] = []
    for b in blocos(cli, fac, qtd):
        total_valida, parcial_valida = troca_total_valida(estado, b), troca_parcial_valida(estado, b)
        linhas, colunas = np.nonzero(total_valida | parcial_valida)
        k1, k2 = b.inicio + linhas, colunas
        cliente1, cliente2, fac1, fac2 = cli[k1], cli[k2], fac[k1], fac[k2]
        q1, q2 = qtd[k1], qtd[k2]
        q = np.minimum(q1, q2)
        c1_f1, c1_f2, c2_f1, c2_f2 = C[cliente1, fac1], C[cliente1, fac2], C[cliente2, fac1], C[cliente2, fac2]
        d_total = delta_troca(q1, q2, c1_f1, c1_f2, c2_f1, c2_f2)
        d_parcial = delta_troca(q, q, c1_f1, c1_f2, c2_f1, c2_f2)

        # para cada par, a parcial só fica se a total for inválida ou pior
        usar_parcial = parcial_valida[linhas, colunas] & (~total_valida[linhas, colunas] | (d_parcial < d_total))
        usar_total = ~usar_parcial
        totais.append(np.column_stack((cliente1, cliente2, fac1, fac2))[usar_total])
        delta_totais.append(d_total[usar_total])
        parciais.append(np.column_stack((cliente1, cliente2, fac1, fac2, q))[usar_parcial])
        delta_parciais.append(d_parcial[usar_parcial])

    return (*ordenar(totais, delta_totais, 4), *ordenar(parciais, delta_parciais, 5))
