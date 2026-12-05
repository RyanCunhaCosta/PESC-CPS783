"""Heurística construtiva aleatória (do notebook do Renan).

Mesmo esquema da gulosa, mas com as facilidades e os clientes em ordem aleatória.
Por causa dos conflitos, a ordem aleatória pode deixar demanda sem atender; por
isso ``solucao_aleatoria_viavel`` sorteia de novo até obter uma solução viável
(na toy, cerca de 1 em cada 4 sorteios falha; nas instâncias do trabalho, que
têm mais folga de capacidade, as falhas são raras).

Papel nos experimentos: é a construtiva do ``R-TS``. Como a Busca Tabu é
determinística, partir sempre da gulosa faria as 10 rodadas idênticas; partir de
uma solução aleatória sorteada com a semente da rodada dá a diversidade de
pontos de partida que as estatísticas (Avg, Std) pressupõem. O preço é um BIni
pior que o da gulosa.
"""

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.allocation import construir_por_ordem


def aleatoria(inst: Instance, semente: int) -> Solucao:
    """Construtiva aleatória viável no formato dos experimentos, ``(inst, semente) -> Solucao``."""
    return solucao_aleatoria_viavel(inst, np.random.default_rng(semente))


def solucao_aleatoria(inst: Instance, rng: np.random.Generator) -> tuple[Solucao, int]:
    """Uma tentativa de construção em ordem aleatória.

    Args:
        inst: instância.
        rng: gerador de números aleatórios (controla a semente).

    Returns:
        A solução e a demanda que ficou sem atendimento (0 se viável).

    """
    ordem_facilidades = rng.permutation(inst.J).tolist()

    def clientes_em_ordem_aleatoria(j: int) -> list[int]:
        # uma permutação nova a cada facilidade aberta (o j não é usado)
        return rng.permutation(inst.I).tolist()

    return construir_por_ordem(inst, ordem_facilidades, clientes_em_ordem_aleatoria)


def solucao_aleatoria_viavel(inst: Instance, rng: np.random.Generator, max_tentativas: int = 100) -> Solucao:
    """Repete ``solucao_aleatoria`` até obter uma solução que atenda toda a demanda.

    Args:
        inst: instância.
        rng: gerador de números aleatórios.
        max_tentativas: número máximo de sorteios.

    Returns:
        A primeira solução viável sorteada.

    Raises:
        RuntimeError: se nenhuma das tentativas for viável.

    """
    for _ in range(max_tentativas):
        solucao, falta = solucao_aleatoria(inst, rng)
        if falta == 0:
            solucao.fechar_vazias()
            return solucao
    raise RuntimeError(f"Nenhuma solução aleatória viável em {max_tentativas} tentativas ({inst.nome}).")
