"""Parâmetros dos dois path relinkings, comuns à Busca Tabu e ao PSO.

- ``RelinkAberturas`` (token ``relink`` da taxonomia): de tempos em tempos, durante a busca, caminho no vetor de
  abertura entre soluções elite (``opening_space.py``).
- ``PathRelinking`` (token ``pr``): depois do prazo ``J``, caminho nas alocações entre a melhor solução da elite e a
  mais distante dela (``after_search.py`` e ``allocation_space/``).

Nos parâmetros das metaheurísticas, cada um é opcional: ``None`` desliga o recurso.
"""

from dataclasses import dataclass
from typing import Literal, get_args

GuiaPR = Literal["distante", "aleatoria"]
"""Como o path relinking escolhe a guia: a mais distante da inicial (documento do grupo) ou sorteada (controle)."""

GUIAS_PR: tuple[str, ...] = get_args(GuiaPR)


@dataclass(frozen=True)
class RelinkAberturas:
    """Path relinking periódico no vetor de abertura.

    Attributes:
        periodo: a cada tantas iterações, faz um caminho entre soluções elite.
        elites: tamanho do conjunto de soluções elite.
        pontos: máximo de soluções intermediárias avaliadas em cada caminho.

    """

    periodo: int
    elites: int = 5
    pontos: int = 10

    def __post_init__(self) -> None:
        """Confere que os três valores são positivos."""
        if min(self.periodo, self.elites, self.pontos) < 1:
            raise ValueError(f"RelinkAberturas precisa de valores positivos: {self}")


@dataclass(frozen=True)
class PathRelinking:
    """Path relinking nas alocações sobre a lista elite.

    Attributes:
        elite: capacidade da lista elite (20, o valor do documento do grupo).
        guia: ``"distante"`` (a mais distante da inicial) ou ``"aleatoria"`` (sorteada entre as outras da elite).
        periodicos: só no PSO: quantos path relinkings extras rodam dentro do prazo ``J`` (0 = só o final); o
            i-ésimo começa em ``i/(n+1)`` de ``J`` e usa até ``J/10/(n+1)`` segundos, que saem do tempo do enxame.

    """

    elite: int = 20
    guia: GuiaPR = "distante"
    periodicos: int = 0

    def __post_init__(self) -> None:
        """Confere a guia e os tamanhos."""
        if self.guia not in GUIAS_PR:
            raise ValueError(f"guia do path relinking deve ser uma de {GUIAS_PR}, não {self.guia!r}")
        if self.elite < 1 or self.periodicos < 0:
            raise ValueError(f"PathRelinking com elite < 1 ou periodicos < 0: {self}")
