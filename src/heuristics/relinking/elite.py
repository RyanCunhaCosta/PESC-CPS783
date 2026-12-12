"""Lista elite do path relinking e escolha da solução inicial e da guia.

Regras (documento ``Pseudocodigo_Path_Relinking``, seções 3 e 4):

- capacidade máxima 20, sem clones (soluções com o mesmo ``y`` e o mesmo ``X``);
- a busca principal chama ``oferecer`` quando encontra uma solução que melhora o seu melhor custo; se a lista está
  cheia, a nova solução substitui a de maior custo (a primeira, em caso de empate);
- o path relinking só lê a lista.

Cada solução é guardada com ``X`` esparso (``scipy.sparse``): um cliente é atendido por poucas facilidades, e uma
matriz densa da I_1000 ocupa 18 MB, o que tornaria 20 soluções pesadas demais.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import csr_matrix

from src.domain.solution import Solucao


@dataclass
class SolucaoElite:
    """Uma solução da elite, com ``X`` esparso."""

    custo: int
    y: NDArray[np.int64]
    X: csr_matrix


class ListaElite:
    """Conjunto de até ``capacidade`` soluções boas e distintas."""

    def __init__(self, capacidade: int = 20) -> None:
        self.capacidade = capacidade
        self.itens: list[SolucaoElite] = []

    def __len__(self) -> int:
        return len(self.itens)

    def oferecer(self, solucao: Solucao, custo: int) -> bool:
        """Tenta incluir uma solução que melhorou o melhor custo da busca; ``False`` se for clone de uma da lista."""
        X = csr_matrix(solucao.X)
        for item in self.itens:
            if item.custo == custo and np.array_equal(item.y, solucao.y) and (item.X != X).nnz == 0:
                return False
        if len(self.itens) >= self.capacidade:
            pior = max(range(len(self.itens)), key=lambda k: self.itens[k].custo)  # primeiro de maior custo
            del self.itens[pior]
        self.itens.append(SolucaoElite(custo, solucao.y.copy(), X))
        return True

    def solucao(self, k: int) -> Solucao:
        """A k-ésima solução da lista, como ``Solucao`` densa (cópia independente)."""
        item = self.itens[k]
        return Solucao(item.y.copy(), item.X.toarray().astype(np.int64))

    def dif_absoluta(self, a: int, b: int) -> int:
        """``DIF_ABSOLUTA``: soma, sobre clientes e facilidades, de ``|X_a - X_b|``."""
        return int(abs(self.itens[a].X - self.itens[b].X).sum())

    def escolher_inicial_e_guia(self, rng: np.random.Generator | None = None) -> tuple[int, int | None]:
        """Índices da solução inicial (menor custo) e da guia (a mais distante dela; empate: a de maior custo).

        Com ``rng``, a guia é sorteada entre as outras soluções (variante de controle ``pr_rand``).
        Devolve ``guia = None`` quando a lista tem uma só solução.
        """
        inicial = min(range(len(self.itens)), key=lambda k: self.itens[k].custo)
        if len(self.itens) == 1:
            return inicial, None
        if rng is not None:
            outros = [k for k in range(len(self.itens)) if k != inicial]
            return inicial, int(rng.choice(outros))
        guia = 0
        maior = self.dif_absoluta(0, inicial)
        for k in range(1, len(self.itens)):
            d = self.dif_absoluta(k, inicial)
            if d > maior or (d == maior and self.itens[k].custo > self.itens[guia].custo):
                guia, maior = k, d
        return inicial, guia
