"""Representação de uma solução do CFLP com conflitos.

Uma solução é o par ``(y, X)`` usado desde o primeiro notebook do grupo:

- ``y``: vetor ``(J,)`` de 0/1, com ``y[j] = 1`` se a facilidade ``j`` está aberta;
- ``X``: matriz ``(I, J)`` de inteiros, com ``X[i, j]`` = unidades que a facilidade
  ``j`` envia ao cliente ``i``.

Como o problema é de múltiplas fontes, um cliente pode ser atendido por mais de
uma facilidade.

A representação é direta (as próprias variáveis de decisão do modelo), o que
deixa a avaliação e a verificação simples. A Busca Tabu trabalha nela; o PSO
trabalha num espaço contínuo e usa um decodificador para chegar a ela (ver
``src/metaheuristics/pso/decoder.py``).
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance


@dataclass
class Solucao:
    """Par ``(y, X)`` que descreve aberturas e alocações.

    Attributes:
        y: vetor ``(J,)`` de inteiros 0/1 (facilidade aberta ou fechada).
        X: matriz ``(I, J)`` de inteiros não negativos (quantidade enviada).

    """

    y: NDArray[np.int64]
    X: NDArray[np.int64]

    @classmethod
    def vazia(cls, inst: Instance) -> "Solucao":
        """Solução com todas as facilidades fechadas e nenhuma alocação."""
        return cls(np.zeros(inst.J, dtype=np.int64), np.zeros((inst.I, inst.J), dtype=np.int64))

    @classmethod
    def de_listas(cls, y: list[int], X: list[list[int]]) -> "Solucao":
        """Monta uma solução a partir de listas Python (formato ``[y, X]`` dos notebooks)."""
        return cls(np.array(y, dtype=np.int64), np.array(X, dtype=np.int64))

    def copia(self) -> "Solucao":
        """Cópia independente (alterar a cópia não altera o original)."""
        return Solucao(self.y.copy(), self.X.copy())

    def cargas(self) -> NDArray[np.int64]:
        """Carga total enviada por cada facilidade (vetor ``(J,)``)."""
        return self.X.sum(axis=0)

    def demanda_nao_atendida(self, inst: Instance) -> int:
        """Total de unidades de demanda que nenhuma facilidade atende."""
        return int(np.maximum(inst.demandas - self.X.sum(axis=1), 0).sum())

    def fechar_vazias(self) -> None:
        """Fecha (``y = 0``) as facilidades abertas que não atendem ninguém."""
        self.y[self.cargas() == 0] = 0

    def como_listas(self) -> tuple[list[int], list[list[int]]]:
        """Converte para listas Python (formato dos notebooks antigos e do JSON)."""
        return self.y.tolist(), self.X.tolist()
