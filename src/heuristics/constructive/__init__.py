"""Heurísticas construtivas, todas com a assinatura ``(inst, semente) -> Solucao``.

Os experimentos (``src/experiments/variants/``) escolhem a construtiva por estas funções:

- ``gulosa`` (``G``): determinística, abre por custo fixo/capacidade e atende por custo de transporte
  (``greedy.py``);
- ``gulosa_desempate`` (``T``): a mesma gulosa, com os empates das ordenações sorteados com a semente
  (``greedy_tiebreak.py``);
- ``demanda`` (``D``): determinística, mesma ordem de abertura, mas atende por demanda decrescente
  (``demand.py``);
- ``aleatoria`` (``R``): solução aleatória viável sorteada com a semente (``randomized.py``).

``Construtiva`` é o tipo dessas funções, usado pelos algoritmos para receber a construtiva.
"""

from collections.abc import Callable

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.demand import demanda
from src.heuristics.constructive.greedy import gulosa
from src.heuristics.constructive.greedy_tiebreak import gulosa_desempate
from src.heuristics.constructive.randomized import aleatoria

Construtiva = Callable[[Instance, int], Solucao]
"""Tipo de uma construtiva: ``(inst, semente) -> Solucao``."""

__all__ = ["Construtiva", "aleatoria", "demanda", "gulosa", "gulosa_desempate"]
