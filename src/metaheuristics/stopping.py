"""Critério de parada comum às metaheurísticas.

O trabalho fixa uma única condição de parada para todos os grupos: o tempo,
igual ao número de facilidades da instância em segundos (I_50 → 50 s). Parar por
tempo, e não por iterações, torna a comparação justa entre métodos com custo por
iteração muito diferente (uma iteração da Busca Tabu avalia a vizinhança
inteira; uma do PSO decodifica 30 partículas).

Fora dos experimentos (testes, notebook), também se usam os critérios clássicos
de número máximo de iterações e de iterações sem melhora. Os três podem ser
combinados; a busca para no primeiro que for atingido.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CriterioParada:
    """Limites de uma rodada. ``None`` desliga o limite correspondente.

    Attributes:
        max_iter: número máximo de iterações.
        max_sem_melhoria: número máximo de iterações seguidas sem melhorar a melhor solução.
        tempo_limite: tempo máximo, em segundos.

    """

    max_iter: int | None = None
    max_sem_melhoria: int | None = None
    tempo_limite: float | None = None

    def __post_init__(self) -> None:
        """Exige pelo menos um limite, para a busca não rodar para sempre."""
        if self.max_iter is None and self.max_sem_melhoria is None and self.tempo_limite is None:
            raise ValueError("Informe ao menos um critério de parada.")

    def motivo_parada(self, iteracao: int, sem_melhoria: int, decorrido: float) -> str | None:
        """Diz se a busca deve parar e por quê.

        Args:
            iteracao: iterações já feitas.
            sem_melhoria: iterações seguidas sem melhorar a melhor solução.
            decorrido: segundos desde o início da rodada.

        Returns:
            ``"tempo"``, ``"iterações"`` ou ``"sem melhoria"``, ou ``None`` para continuar.

        """
        if self.tempo_limite is not None and decorrido >= self.tempo_limite:
            return "tempo"
        if self.max_iter is not None and iteracao >= self.max_iter:
            return "iterações"
        if self.max_sem_melhoria is not None and sem_melhoria >= self.max_sem_melhoria:
            return "sem melhoria"
        return None

    def fracao_decorrida(self, iteracao: int, decorrido: float) -> float:
        """Fração do orçamento já usada, entre 0 e 1.

        Usa o tempo quando há limite de tempo e, sem ele, as iterações. Serve
        para parâmetros que variam ao longo da busca, como a inércia do PSO.
        """
        if self.tempo_limite is not None:
            return min(1.0, decorrido / self.tempo_limite)
        if self.max_iter is not None and self.max_iter > 1:
            return (iteracao - 1) / (self.max_iter - 1)
        return 0.0
