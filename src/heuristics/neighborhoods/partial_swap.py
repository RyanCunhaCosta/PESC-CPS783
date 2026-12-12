r"""Troca parcial: troca de quantidades iguais entre dois clientes de duas facilidades.

Definição
---------
Variante do N2 em que, em vez das cargas inteiras, troca-se
$q = \min(x_{c_1 f_1}, x_{c_2 f_2})$ unidades de cada lado. As cargas das
duas facilidades não mudam, então a troca é sempre viável quanto à capacidade,
mesmo com as duas facilidades cheias.

Validade
--------
Como a troca pode ser parcial, um dos clientes pode continuar sendo atendido
pela facilidade de origem. Por isso, na checagem de conflito, $c_2$ só deixa
de contar em $f_2$ se sair de lá por inteiro ($x_{c_2 f_2} = q$), e o
mesmo vale para $c_1$ em $f_1$.

Variação de custo
-----------------
É a do N2 com $q_1 = q_2 = q$ (ver ``swap.py``):

    \Delta = q\,(c_{c_1 f_2} - c_{c_1 f_1} + c_{c_2 f_1} - c_{c_2 f_2})

Por que existe
--------------
Na toy, o PSO sem busca local para em 7962, a 0,4% do ótimo (7932). A diferença
está em trocar 2 unidades entre os clientes 2 e 8 nas facilidades F2 e F3, ambas
cheias: o N1 não consegue (não há capacidade livre) e o N2 também não (trocar as
cargas inteiras estoura a capacidade). Só a troca parcial faz esse movimento.
Ela é usada apenas pela busca local do PSO híbrido
(``src/heuristics/local_search``) e, nas variantes ``n22``, pela Busca Tabu como a vizinhança N2_2. Sem ``n22``, a Busca
Tabu mantém as vizinhanças originais do Renan (N1 e N2).

Na Busca Tabu (N2_2)
--------------------
O movimento é ``(c1, c2, f1, f2, q)``, com ``q = min(x_{c1 f1}, x_{c2 f2})``. Só é gerado quando as duas cargas
diferem (se forem iguais, a troca parcial é a própria troca completa do N2). As cargas das facilidades não mudam,
então só a ausência de conflito precisa ser conferida. O inverso é ``(c1, c2, f2, f1, q)``.
"""

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods._blocks import blocos, entradas, ordenar, troca_parcial_valida
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.neighborhoods.swap import delta_troca


def avaliar_trocas_parciais(estado: EstadoBusca) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Todos os movimentos N2_2 (troca parcial) válidos e seus deltas.

    Args:
        estado: solução corrente com as estruturas auxiliares.

    Returns:
        Matriz ``(n, 5)`` com os movimentos ``(c1, c2, f1, f2, q)`` em ordem lexicográfica e vetor ``(n,)`` com os
        deltas.

    """
    C = estado.inst.custos_transporte
    cli, fac, qtd = entradas(estado)
    partes_mov: list[NDArray[np.int64]] = []
    partes_delta: list[NDArray[np.int64]] = []
    for b in blocos(cli, fac, qtd):
        linhas, colunas = np.nonzero(troca_parcial_valida(estado, b))
        k1, k2 = b.inicio + linhas, colunas
        cliente1, cliente2, fac1, fac2 = cli[k1], cli[k2], fac[k1], fac[k2]
        q = np.minimum(qtd[k1], qtd[k2])
        partes_mov.append(np.column_stack((cliente1, cliente2, fac1, fac2, q)))
        partes_delta.append(delta_troca(q, q, C[cliente1, fac1], C[cliente1, fac2],
                                        C[cliente2, fac1], C[cliente2, fac2]))
    return ordenar(partes_mov, partes_delta, 5)


def aplicar_troca_parcial(estado: EstadoBusca, cliente1: int, cliente2: int, fac1: int, fac2: int, q: int) -> None:
    """Aplica o movimento N2_2 ``(cliente1, cliente2, fac1, fac2, q)`` ao estado.

    ``q`` unidades de ``cliente1`` passam de ``fac1`` para ``fac2`` e ``q`` unidades de ``cliente2`` passam de ``fac2``
    para ``fac1``. As cargas das facilidades não mudam e nenhuma abre ou fecha. O custo do estado não é alterado aqui.
    """
    estado.transferir(cliente1, fac1, fac2, q)
    estado.transferir(cliente2, fac2, fac1, q)
