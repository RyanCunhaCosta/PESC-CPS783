r"""N2: troca completa das cargas de dois clientes entre duas facilidades.

Definição
---------
O movimento $(c_1, c_2, f_1, f_2)$ faz toda a carga que $f_1$ envia
a $c_1$ passar a vir de $f_2$, e toda a carga que $f_2$ envia a
$c_2$ passar a vir de $f_1$. Com $q_1 = x_{c_1 f_1}$ e
$q_2 = x_{c_2 f_2}$:

    x_{c_1 f_1} \leftarrow 0,\quad x_{c_1 f_2} \mathrel{+}= q_1,\qquad
    x_{c_2 f_2} \leftarrow 0,\quad x_{c_2 f_1} \mathrel{+}= q_2.

As duas facilidades continuam com carga, então nenhuma abre ou fecha. Os
movimentos $(c_1, c_2, f_1, f_2)$ e $(c_2, c_1, f_2, f_1)$ são o mesmo,
e só o primeiro (com $c_1 < c_2$) é gerado.

Validade
--------
- $f_1 \ne f_2$, $q_1 > 0$ e $q_2 > 0$;
- capacidades: $\text{carga}_{f_1} - q_1 + q_2 \le s_{f_1}$ e
  $\text{carga}_{f_2} - q_2 + q_1 \le s_{f_2}$;
- conflitos: $f_2$ não atende ninguém em conflito com $c_1$, com
  exceção do próprio $c_2$, que sai de $f_2$
  ($B_{c_1 f_2} - A_{c_1 c_2} = 0$), e o mesmo para $c_2$ em $f_1$.

Variação de custo
-----------------

    \Delta = q_1\,(c_{c_1 f_2} - c_{c_1 f_1}) + q_2\,(c_{c_2 f_1} - c_{c_2 f_2})

Papel na busca
--------------
Quando as facilidades estão cheias, o N1 não consegue mover nada. A troca
mantém as cargas quase iguais e permite reorganizar quem atende quem sem
precisar de capacidade livre.

Avaliação vetorizada
--------------------
Os candidatos são os pares de entradas com carga, $O(|S|^2)$. Eles são
avaliados em blocos de ``TAMANHO_BLOCO`` entradas contra todas as outras,
para limitar a memória a $O(\text{bloco} \cdot |S|)$.
"""

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.state import EstadoBusca

TAMANHO_BLOCO = 256
"""Número de entradas ``(c1, f1)`` processadas por vez."""


def delta_troca(
    q1: NDArray[np.int64],
    q2: NDArray[np.int64],
    c1_f1: NDArray[np.int64],
    c1_f2: NDArray[np.int64],
    c2_f1: NDArray[np.int64],
    c2_f2: NDArray[np.int64],
) -> NDArray[np.int64]:
    r"""Variação de custo de uma troca (N2 ou troca parcial).

    Args:
        q1: unidades de $c_1$ que saem de $f_1$ para $f_2$.
        q2: unidades de $c_2$ que saem de $f_2$ para $f_1$.
        c1_f1: $c_{c_1 f_1}$.
        c1_f2: $c_{c_1 f_2}$.
        c2_f1: $c_{c_2 f_1}$.
        c2_f2: $c_{c_2 f_2}$.

    Returns:
        $\Delta$ (negativo = melhora), elemento a elemento.

    """
    return q1 * (c1_f2 - c1_f1) + q2 * (c2_f1 - c2_f2)


def avaliar_trocas(estado: EstadoBusca) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Todos os movimentos N2 válidos e seus deltas.

    Args:
        estado: solução corrente com as estruturas auxiliares.

    Returns:
        Matriz ``(n, 4)`` com os movimentos ``(c1, c2, f1, f2)`` em ordem
        lexicográfica (a ordem do notebook original) e vetor ``(n,)`` com os deltas.

    """
    inst, X = estado.inst, estado.solucao.X
    C, cap, carga, bloqueio = inst.custos_transporte, inst.capacidades, estado.carga, estado.bloqueio
    conflito = inst.matriz_conflitos
    # entradas com carga: o cliente cli[k] recebe qtd[k] unidades da facilidade fac[k]
    cli, fac = np.nonzero(X)
    qtd = X[cli, fac]

    partes_mov: list[NDArray[np.int64]] = []
    partes_delta: list[NDArray[np.int64]] = []
    for inicio in range(0, len(cli), TAMANHO_BLOCO):
        fim = inicio + TAMANHO_BLOCO
        # Matrizes (bloco x todas): a linha é a entrada (c1, f1) do bloco e a coluna é
        # a entrada (c2, f2). O NumPy "estica" vetor-coluna contra vetor-linha
        # (broadcasting), então cada condição abaixo é calculada para todos os pares.
        c1, f1, q1 = cli[inicio:fim, None], fac[inicio:fim, None], qtd[inicio:fim, None]
        c2, f2, q2 = cli[None, :], fac[None, :], qtd[None, :]

        valido = (c1 < c2) & (f1 != f2)
        valido &= bloqueio[c1, f2] - conflito[c1, c2] == 0      # c1 cabe em f2 sem conflito
        valido &= bloqueio[c2, f1] - conflito[c2, c1] == 0      # c2 cabe em f1 sem conflito
        valido &= carga[f1] - q1 + q2 <= cap[f1]
        valido &= carga[f2] - q2 + q1 <= cap[f2]

        linhas, colunas = np.nonzero(valido)
        k1 = inicio + linhas          # índice da entrada (c1, f1)
        k2 = colunas                  # índice da entrada (c2, f2)
        cliente1, cliente2 = cli[k1], cli[k2]
        fac1, fac2 = fac[k1], fac[k2]
        partes_mov.append(np.column_stack((cliente1, cliente2, fac1, fac2)))
        partes_delta.append(delta_troca(qtd[k1], qtd[k2], C[cliente1, fac1], C[cliente1, fac2],
                                        C[cliente2, fac1], C[cliente2, fac2]))

    if not partes_mov:
        return np.empty((0, 4), dtype=np.int64), np.empty(0, dtype=np.int64)
    movimentos = np.concatenate(partes_mov).astype(np.int64)
    delta = np.concatenate(partes_delta).astype(np.int64)
    # ordena por c1, depois c2, f1, f2 (np.lexsort usa a última chave como a principal)
    ordem = np.lexsort((movimentos[:, 3], movimentos[:, 2], movimentos[:, 1], movimentos[:, 0]))
    return movimentos[ordem], delta[ordem]


def aplicar_troca(estado: EstadoBusca, cliente1: int, cliente2: int, fac1: int, fac2: int) -> None:
    """Aplica o movimento N2 ``(cliente1, cliente2, fac1, fac2)`` ao estado.

    O custo do estado não é alterado aqui (quem aplica soma o delta já calculado).
    """
    X = estado.solucao.X
    q1, q2 = int(X[cliente1, fac1]), int(X[cliente2, fac2])
    estado.transferir(cliente1, fac1, fac2, q1)
    estado.transferir(cliente2, fac2, fac1, q2)
