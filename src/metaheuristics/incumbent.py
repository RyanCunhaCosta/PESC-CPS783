"""Melhor solução da rodada e curva de convergência, comuns à Busca Tabu e ao PSO.

A melhor solução da rodada nem sempre é a solução corrente da busca. Na Busca Tabu, a corrente pode piorar (o
movimento é aplicado mesmo assim) e o relink nas aberturas pode achar um ponto melhor fora da trajetória. No PSO, o
gbest é a melhor posição que o enxame conhece, mas a busca local do PSO-YPL e os relinkings podem melhorar a solução
sem que o resultado volte para o enxame. ``MelhorDaRodada`` guarda a melhor entre todas essas fontes, de onde ela veio
e os momentos em que melhorou (a curva de convergência do relatório).

A qualidade de uma solução é a aptidão ``(demanda não atendida, custo)``, comparada em ordem lexicográfica: uma
solução viável (demanda não atendida zero) sempre vence uma inviável. As soluções da Busca Tabu são sempre viáveis,
então a aptidão delas é ``(0, custo)``.
"""

import time

from src.domain.result import Melhoria
from src.domain.solution import Solucao
from src.heuristics.decoder.decoder import Aptidao


class MelhorDaRodada:
    """Melhor solução vista na rodada, de onde ela veio e a curva de convergência.

    Attributes:
        aptidao: aptidão ``(demanda não atendida, custo)`` da melhor solução.
        solucao: a melhor solução.
        origem: de onde ela veio (``"Busca Tabu"``, ``"PSO"``, ``"busca local"``, ``"relink"`` ou
            ``"path relinking"``).
        inicio: instante de início da rodada (``time.perf_counter()``).
        melhorias: momentos em que a melhor solução viável melhorou.

    """

    def __init__(self, aptidao: Aptidao, solucao: Solucao, inicio: float, origem: str) -> None:
        """Começa na primeira solução da rodada (a inicial da Busca Tabu ou o gbest do enxame inicial).

        Args:
            aptidao: aptidão da solução.
            solucao: a solução (guardada como está; quem chama faz a cópia, se precisar).
            inicio: instante de início da rodada (``time.perf_counter()``).
            origem: de onde ela veio.

        """
        self.aptidao = aptidao
        self.solucao = solucao
        self.origem = origem
        self.inicio = inicio
        self.melhorias: list[Melhoria] = []
        if aptidao[0] == 0:
            self.melhorias.append(Melhoria(0, time.perf_counter() - inicio, aptidao[1]))

    @property
    def custo(self) -> int:
        """Custo da melhor solução."""
        return self.aptidao[1]

    def registrar(self, aptidao: Aptidao, solucao: Solucao, origem: str, iteracao: int) -> bool:
        """Guarda a solução se ela for melhor que a atual; só as viáveis entram na curva.

        Returns:
            ``True`` se a solução foi guardada.

        """
        if aptidao >= self.aptidao:
            return False
        self.aptidao = aptidao
        self.solucao = solucao
        self.origem = origem
        if aptidao[0] == 0:
            self.melhorias.append(Melhoria(iteracao, time.perf_counter() - self.inicio, aptidao[1]))
        return True
