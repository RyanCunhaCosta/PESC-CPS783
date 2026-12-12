"""Estado do enxame: posições, velocidades, pbest e gbest.

O PSO usa a topologia global (*gbest*): todas as partículas são atraídas pela
melhor posição já encontrada pelo enxame inteiro. É a topologia do algoritmo
básico da aula; converge mais rápido que topologias locais (*lbest*), ao custo
de mais risco de convergência prematura.

pbest e gbest são atualizados assim que uma partícula melhora (atualização
assíncrona), então as partículas seguintes na mesma iteração já são atraídas
pelo novo gbest.
"""

import numpy as np
from numpy.typing import NDArray

from src.domain.solution import Solucao
from src.heuristics.decoder.decoder import Aptidao


class Enxame:
    """Posições, velocidades e memórias (pbest, gbest) das partículas.

    Attributes:
        x: posições, matriz ``(N, D)``.
        v: velocidades, matriz ``(N, D)``.
        solucoes: solução decodificada atual de cada partícula.
        aptidoes: aptidão atual de cada partícula.
        pbest_x: melhor posição de cada partícula.
        pbest_apt: aptidão de cada pbest.
        gbest_x: melhor posição do enxame.
        gbest_apt: aptidão do gbest.
        gbest_sol: solução do gbest.
        melhoras_pbest: quantas partículas melhoraram o pbest desde a última vez que o contador foi zerado
            (o laço o zera a cada iteração; a inércia adaptativa usa a fração).

    """

    def __init__(
        self,
        x: NDArray[np.float64],
        v: NDArray[np.float64],
        decodificadas: list[tuple[Solucao, Aptidao]],
    ) -> None:
        """Monta o enxame inicial; cada pbest é a própria posição inicial.

        Args:
            x: posições iniciais.
            v: velocidades iniciais.
            decodificadas: solução e aptidão de cada posição inicial.

        """
        self.x, self.v = x, v
        self.solucoes: list[Solucao] = []
        self.aptidoes: list[Aptidao] = []
        for solucao, aptidao in decodificadas:
            self.solucoes.append(solucao)
            self.aptidoes.append(aptidao)
        self.pbest_x = x.copy()
        self.pbest_apt = list(self.aptidoes)
        # gbest inicial: a partícula de menor aptidão (a primeira, em caso de empate)
        g = 0
        for k in range(1, len(x)):
            if self.pbest_apt[k] < self.pbest_apt[g]:
                g = k
        self.gbest_x = x[g].copy()
        self.gbest_apt = self.pbest_apt[g]
        self.gbest_sol = self.solucoes[g]
        self.melhoras_pbest = 0

    def atualizar(self, k: int, solucao: Solucao, aptidao: Aptidao) -> bool:
        """Registra a nova solução da partícula ``k`` e atualiza pbest e gbest.

        Args:
            k: índice da partícula (cuja posição ``x[k]`` já foi atualizada).
            solucao: solução decodificada de ``x[k]``.
            aptidao: aptidão dessa solução.

        Returns:
            ``True`` se o gbest melhorou.

        """
        self.solucoes[k], self.aptidoes[k] = solucao, aptidao
        if aptidao >= self.pbest_apt[k]:
            return False
        self.pbest_x[k], self.pbest_apt[k] = self.x[k].copy(), aptidao
        self.melhoras_pbest += 1
        if aptidao >= self.gbest_apt:
            return False
        self.gbest_x, self.gbest_apt, self.gbest_sol = self.x[k].copy(), aptidao, solucao
        return True

    def reiniciar(
        self,
        indices: list[int],
        x: NDArray[np.float64],
        v: NDArray[np.float64],
        decodificadas: list[tuple[Solucao, Aptidao]],
    ) -> None:
        """Reinicializa as partículas ``indices`` com novas posições e velocidades.

        A partícula passa a ter como pbest a própria posição nova. O gbest não muda, mesmo que a partícula que o
        gerou seja reinicializada, porque ele é guardado à parte.

        Args:
            indices: partículas a reinicializar.
            x: novas posições, uma linha por índice.
            v: novas velocidades, uma linha por índice.
            decodificadas: solução e aptidão de cada nova posição.

        """
        for linha, k in enumerate(indices):
            self.x[k], self.v[k] = x[linha], v[linha]
            solucao, aptidao = decodificadas[linha]
            self.solucoes[k], self.aptidoes[k] = solucao, aptidao
            self.pbest_x[k], self.pbest_apt[k] = x[linha].copy(), aptidao

    def substituir_pior(self, x: NDArray[np.float64], solucao: Solucao, aptidao: Aptidao) -> None:
        """Põe uma solução de fora (melhor que o gbest) no lugar da pior partícula, com velocidade zero.

        A solução vira a posição, o pbest e o gbest dessa partícula.

        Args:
            x: posição da solução.
            solucao: a solução.
            aptidao: aptidão dela, menor que a do gbest.

        """
        pior = max(range(len(self.aptidoes)), key=lambda k: self.aptidoes[k])
        self.x[pior], self.v[pior] = x, np.zeros_like(x)
        self.solucoes[pior], self.aptidoes[pior] = solucao, aptidao
        self.pbest_x[pior], self.pbest_apt[pior] = x.copy(), aptidao
        self.gbest_x, self.gbest_apt, self.gbest_sol = x.copy(), aptidao, solucao

    def custo_medio(self) -> float:
        """Custo médio das soluções atuais (para a curva de convergência)."""
        custos = [apt[1] for apt in self.aptidoes]
        return float(np.mean(custos))

    def inviaveis(self) -> int:
        """Quantas partículas estão com demanda não atendida."""
        total = 0
        for apt in self.aptidoes:
            if apt[0] > 0:
                total += 1
        return total
