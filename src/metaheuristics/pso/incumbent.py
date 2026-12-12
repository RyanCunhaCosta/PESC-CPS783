"""Melhor solução da rodada do PSO e curva de convergência.

O gbest é a melhor posição que o enxame conhece, mas não é necessariamente a melhor
solução da rodada: no PSO híbrido (PSO-H), a busca local pode melhorar a solução do
gbest sem que o resultado volte para o enxame. ``MelhorDaRodada`` guarda a melhor
entre todos os gbests e todas as saídas da busca local, de onde ela veio e os
momentos em que melhorou (a curva de convergência do relatório).
"""

import time

from src.domain.result import Melhoria
from src.domain.solution import Solucao
from src.heuristics.decoder.decoder import Aptidao


class MelhorDaRodada:
    """Melhor solução vista na rodada (do enxame ou da busca local) e a curva de convergência.

    Attributes:
        aptidao: aptidão ``(demanda não atendida, custo)`` da melhor solução.
        solucao: a melhor solução.
        origem: ``"PSO"`` ou ``"busca local"``.
        melhorias: momentos em que a melhor solução viável melhorou.

    """

    def __init__(self, aptidao: Aptidao, solucao: Solucao, inicio: float) -> None:
        """Começa com a melhor solução do enxame inicial.

        Args:
            aptidao: aptidão do gbest inicial.
            solucao: solução do gbest inicial.
            inicio: instante de início da rodada (``time.perf_counter()``).

        """
        self.aptidao = aptidao
        self.solucao = solucao
        self.origem = "PSO"
        self.inicio = inicio
        self.melhorias: list[Melhoria] = []
        if aptidao[0] == 0:
            self.melhorias.append(Melhoria(0, time.perf_counter() - inicio, aptidao[1]))

    def registrar(self, aptidao: Aptidao, solucao: Solucao, origem: str, iteracao: int) -> None:
        """Guarda a solução se ela for melhor que a atual (só soluções viáveis entram na curva)."""
        if aptidao >= self.aptidao:
            return
        self.aptidao = aptidao
        self.solucao = solucao
        self.origem = origem
        if aptidao[0] == 0:
            self.melhorias.append(Melhoria(iteracao, time.perf_counter() - self.inicio, aptidao[1]))
