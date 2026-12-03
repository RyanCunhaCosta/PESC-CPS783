r"""Solução corrente de uma busca por vizinhança, com estruturas auxiliares.

Para saber se um movimento é válido, é preciso a carga de cada facilidade e
quais facilidades um cliente não pode usar por causa de conflitos. Recalcular
isso a cada iteração custaria $O(I \cdot J)$ para as cargas e
$O(I^2 J)$ para os conflitos. ``EstadoBusca`` calcula as duas estruturas
uma vez e as atualiza a cada transferência de carga, com custo proporcional ao
número de clientes em conflito com o cliente movido.

A matriz de bloqueio é

    B_{ij} = \#\{k : (i, k) \in P \text{ e } x_{kj} > 0\},

o número de clientes em conflito com $i$ que a facilidade $j$ atende.
O cliente $i$ pode receber carga de $j$ se e só se $B_{ij} = 0$.
Na inicialização, $B = A \cdot \mathbb{1}[X > 0]$, em que $A$ é a
matriz de adjacência dos conflitos.
"""

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.evaluation.solution.objective import avaliacao


class EstadoBusca:
    """Solução corrente, seu custo e estruturas auxiliares.

    Attributes:
        inst: instância.
        solucao: solução corrente (alterada no lugar pelos movimentos).
        custo: custo da solução corrente.
        carga: vetor ``(J,)`` com a carga de cada facilidade.
        bloqueio: matriz ``(I, J)``; ``bloqueio[i, j]`` é o número de clientes em
            conflito com ``i`` que a facilidade ``j`` atende.

    """

    def __init__(self, inst: Instance, solucao: Solucao) -> None:
        """Monta o estado a partir de uma solução (que é copiada).

        Args:
            inst: instância.
            solucao: solução inicial.

        """
        self.inst = inst
        self.solucao = solucao.copia()
        self.custo: int = avaliacao(self.solucao, inst)
        self.carga: NDArray[np.int64] = self.solucao.cargas()
        atende = (self.solucao.X > 0).astype(np.float32)
        conflito = inst.matriz_conflitos.astype(np.float32)
        # produto em float32 (rápido, via BLAS); os valores são contagens pequenas e exatas
        self.bloqueio: NDArray[np.int64] = np.rint(conflito @ atende).astype(np.int64)

    def transferir(self, cliente: int, origem: int, destino: int, quantidade: int) -> None:
        """Move ``quantidade`` unidades de ``cliente`` de ``origem`` para ``destino``.

        Atualiza ``X``, as cargas e a matriz de bloqueio. Não mexe em ``y`` nem no
        custo: isso fica a cargo de cada movimento.
        """
        X = self.solucao.X
        conflitantes = self.inst.conflitos_vetor[cliente]
        ja_atendia_destino = X[cliente, destino] > 0
        X[cliente, origem] -= quantidade
        X[cliente, destino] += quantidade
        self.carga[origem] -= quantidade
        self.carga[destino] += quantidade
        if X[cliente, origem] == 0:
            self.bloqueio[conflitantes, origem] -= 1
        if not ja_atendia_destino:
            self.bloqueio[conflitantes, destino] += 1
