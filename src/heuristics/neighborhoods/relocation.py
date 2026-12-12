r"""N1: realocação de carga de um cliente para outra facilidade.

Definição
---------
O movimento $(c, f_1, f_2)$ transfere

    t = \min\bigl(x_{c f_1},\; s_{f_2} - \text{carga}_{f_2}\bigr)

unidades do cliente $c$ da facilidade $f_1$ para $f_2$, ou seja, o
máximo que cabe no destino. Se $f_2$ estava fechada, ela é aberta; se
$f_1$ fica sem carga, ela é fechada.

Validade
--------
O movimento existe se $x_{c f_1} > 0$, $f_1 \ne f_2$, $t > 0$ e
$f_2$ não atende nenhum cliente em conflito com $c$
($B_{c f_2} = 0$, ver ``state.py``).

Variação de custo
-----------------

    \Delta = t\,(c_{c f_2} - c_{c f_1})
             + f_{f_2}\,[y_{f_2} = 0]
             - f_{f_1}\,[\text{carga}_{f_1} - t = 0 \text{ e } y_{f_1} = 1]

Papel na busca
--------------
É o movimento que abre e fecha facilidades, e portanto o único que altera o
custo fixo. Uma realocação parcial (quando $t < x_{c f_1}$) divide o
cliente entre duas facilidades, o que é permitido por o problema ser de
múltiplas fontes.

Avaliação vetorizada
--------------------
Há $|S| \cdot J$ candidatos, em que $S$ é o conjunto de pares
$(c, f_1)$ com carga (na I_1000, cerca de 1,5 milhão). Todos são avaliados
de uma vez com operações matriciais $|S| \times J$, em vez de laços em
Python.
"""

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.state import EstadoBusca


def delta_realocacao(
    transferencia: NDArray[np.int64],
    custo_destino: NDArray[np.int64],
    custo_origem: NDArray[np.int64],
    fixo_destino: NDArray[np.int64],
    fixo_origem: NDArray[np.int64],
    abre_destino: NDArray[np.int64],
    fecha_origem: NDArray[np.int64],
) -> NDArray[np.int64]:
    r"""Variação de custo de uma realocação (N1).

    Recebe vetores NumPy (todos os candidatos de uma vez) e usa só aritmética
    elemento a elemento.

    Args:
        transferencia: unidades transferidas, $t$.
        custo_destino: $c_{c f_2}$.
        custo_origem: $c_{c f_1}$.
        fixo_destino: $f_{f_2}$.
        fixo_origem: $f_{f_1}$.
        abre_destino: 1 se $f_2$ estava fechada, 0 caso contrário.
        fecha_origem: 1 se $f_1$ fica sem carga, 0 caso contrário.

    Returns:
        $\Delta$ (negativo = o movimento melhora a solução).

    """
    return (transferencia * (custo_destino - custo_origem)
            + fixo_destino * abre_destino
            - fixo_origem * fecha_origem)


def avaliar_realocacoes(estado: EstadoBusca) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Todos os movimentos N1 válidos e seus deltas.

    Args:
        estado: solução corrente com as estruturas auxiliares.

    Returns:
        Matriz ``(n, 3)`` com os movimentos ``(c, f1, f2)`` em ordem
        lexicográfica (a ordem do notebook original) e vetor ``(n,)`` com os deltas.

    """
    inst, y, X = estado.inst, estado.solucao.y, estado.solucao.X
    C, F = inst.custos_transporte, inst.custos_fixos
    clientes, origens = np.nonzero(X)                    # pares (c, f1) com carga, em ordem
    quantidade = X[clientes, origens]
    folga = inst.capacidades - estado.carga              # capacidade livre de cada f2

    # transferencia[s, f2]: quanto da entrada s = (c, f1) cabe em f2
    transferencia = np.minimum(quantidade[:, None], folga[None, :])
    valido = (transferencia > 0) & (estado.bloqueio[clientes] == 0)
    valido[np.arange(len(clientes)), origens] = False    # f2 diferente de f1

    delta = delta_realocacao(
        transferencia,
        C[clientes],
        C[clientes, origens][:, None],
        F[None, :],
        F[origens][:, None],
        (y == 0)[None, :].astype(np.int64),
        # fecha f1 se ela fica sem carga; o teste de y[f1] é redundante numa solução coerente (aberta = com carga),
        # por isso o núcleo da busca local (first_improvement_kernel.realocar_cliente) não o faz e dá o mesmo delta
        ((estado.carga[origens][:, None] - transferencia == 0) & (y[origens] == 1)[:, None]).astype(np.int64),
    )
    s, destinos = np.nonzero(valido)
    movimentos = np.column_stack((clientes[s], origens[s], destinos)).astype(np.int64)
    return movimentos, delta[s, destinos].astype(np.int64)


def aplicar_realocacao(estado: EstadoBusca, cliente: int, origem: int, destino: int) -> None:
    """Aplica o movimento N1 ``(cliente, origem, destino)`` ao estado.

    O custo do estado não é alterado aqui (quem aplica soma o delta já calculado).
    """
    inst, X, y = estado.inst, estado.solucao.X, estado.solucao.y
    quantidade = int(min(X[cliente, origem], inst.capacidades[destino] - estado.carga[destino]))
    estado.transferir(cliente, origem, destino, quantidade)
    y[destino] = 1
    if estado.carga[origem] == 0:
        y[origem] = 0
