"""Vizinhança da Busca Tabu: união de N1 e N2.

A vizinhança completa de uma solução é a lista de todos os movimentos N1
(``relocation.py``) seguidos de todos os N2 (``swap.py``), cada um com o seu delta.
A ordem é a mesma da função ``vizinhos_avaliados`` do notebook
``busca_tabu_renan_v2.ipynb``, o que importa porque a Busca Tabu desempata vizinhos
de mesmo custo pela ordem de geração. Os testes (``tests/test_neighborhoods.py``)
conferem movimentos, custos e ordem contra uma cópia daquela função.

Todos os movimentos preservam a viabilidade: um movimento que violaria
capacidade ou conflito não é gerado. Assim as buscas andam só por soluções
viáveis e não precisam de penalidades.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.heuristics.neighborhoods.moves import Movimento
from src.heuristics.neighborhoods.relocation import aplicar_realocacao, avaliar_realocacoes
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.neighborhoods.swap import aplicar_troca, avaliar_trocas


@dataclass
class VizinhancaAvaliada:
    """Todos os vizinhos válidos de uma solução, com seus deltas.

    Attributes:
        n1: matriz ``(n1, 3)`` com os movimentos N1, na ordem de geração.
        n2: matriz ``(n2, 4)`` com os movimentos N2, na ordem de geração.
        delta: vetor ``(n1 + n2,)`` com a variação de custo de cada movimento
            (primeiro os N1, depois os N2).

    """

    n1: NDArray[np.int64]
    n2: NDArray[np.int64]
    delta: NDArray[np.int64]

    def __len__(self) -> int:
        return len(self.delta)

    def movimento(self, k: int) -> Movimento:
        """Devolve o ``k``-ésimo movimento como tupla de inteiros."""
        if k < len(self.n1):
            c, f1, f2 = self.n1[k]
            return (int(c), int(f1), int(f2))
        c1, c2, f1, f2 = self.n2[k - len(self.n1)]
        return (int(c1), int(c2), int(f1), int(f2))


def avaliar_vizinhanca(estado: EstadoBusca) -> VizinhancaAvaliada:
    """Avalia todos os vizinhos N1 e N2 da solução corrente.

    Args:
        estado: solução corrente com as estruturas auxiliares.

    Returns:
        Movimentos válidos e deltas, na ordem do notebook original.

    """
    n1, delta1 = avaliar_realocacoes(estado)
    n2, delta2 = avaliar_trocas(estado)
    return VizinhancaAvaliada(n1=n1, n2=n2, delta=np.concatenate((delta1, delta2)))


def aplicar_movimento(estado: EstadoBusca, movimento: Movimento, delta: int) -> None:
    """Aplica um movimento N1 ou N2 e atualiza o custo do estado.

    Args:
        estado: solução corrente (alterada no lugar).
        movimento: movimento válido no estado atual.
        delta: variação de custo do movimento, já calculada na avaliação.

    """
    if len(movimento) == 3:
        cliente, origem, destino = movimento
        aplicar_realocacao(estado, cliente, origem, destino)
    else:
        cliente1, cliente2, fac1, fac2 = movimento
        aplicar_troca(estado, cliente1, cliente2, fac1, fac2)
    estado.custo += int(delta)
