"""Formato comum do resultado de uma rodada de qualquer metaheurística.

Ter um formato único permite que a execução dos experimentos e as tabelas
tratem a Busca Tabu e as variantes do PSO da mesma forma. As grandezas
guardadas são as que a tabela do trabalho pede: o custo da construtiva
(BIni), o melhor custo (Best) e o tempo até a melhor solução (AvgT), além da
curva de convergência, usada nos gráficos do relatório.
"""

from dataclasses import dataclass, field
from typing import Any

from src.domain.solution import Solucao


@dataclass(frozen=True)
class Melhoria:
    """Momento em que a melhor solução da rodada melhorou.

    Attributes:
        iteracao: iteração em que a melhora aconteceu (0 = solução inicial).
        tempo: segundos desde o início da rodada.
        custo: novo melhor custo.

    """

    iteracao: int
    tempo: float
    custo: int


@dataclass
class ResultadoBusca:
    """Resultado de uma rodada.

    Attributes:
        solucao: melhor solução encontrada.
        custo: custo da melhor solução.
        custo_inicial: custo da solução da heurística construtiva usada na rodada
            (é a base do BIni da tabela).
        nao_atendida: demanda sem atendimento na melhor solução (0 = viável).
        iteracoes: número de iterações executadas.
        tempo_total: duração da rodada, em segundos.
        tempo_ate_melhor: segundos até encontrar a melhor solução.
        melhorias: histórico das melhoras do melhor custo (curva de convergência).
        historico: registro por iteração (opcional; útil em instâncias pequenas).
        extras: informações específicas de cada metaheurística.

    """

    solucao: Solucao
    custo: int
    custo_inicial: int
    nao_atendida: int
    iteracoes: int
    tempo_total: float
    tempo_ate_melhor: float
    melhorias: list[Melhoria] = field(default_factory=list)
    historico: list[dict[str, Any]] = field(default_factory=list)
    extras: dict[str, Any] = field(default_factory=dict)

    @property
    def viavel(self) -> bool:
        """``True`` se a melhor solução atende toda a demanda."""
        return self.nao_atendida == 0
