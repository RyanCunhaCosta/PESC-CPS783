"""Heurísticas construtivas, todas com a assinatura ``(inst, semente) -> Solucao``.

As variantes (``src/experiments/variants/``) escolhem a construtiva por estas funções, e a letra é o primeiro token
do nome da variante:

- ``gulosa`` (``G``): a do enunciado; abre por custo fixo/capacidade e atende por custo de transporte;
- ``gulosa_desempate`` (``T``): a mesma, com os empates das ordenações sorteados com a semente;
- ``demanda`` (``D``): mesma ordem de abertura, atendendo por demanda decrescente;
- ``aleatoria`` (``R``): solução aleatória viável sorteada com a semente (``randomized.py``).

As três primeiras estão em ``greedy.py``. ``Construtiva`` é o tipo dessas funções.
"""

from collections.abc import Callable

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.greedy import demanda, gulosa, gulosa_desempate
from src.heuristics.constructive.randomized import aleatoria

Construtiva = Callable[[Instance, int], Solucao]
"""Tipo de uma construtiva: ``(inst, semente) -> Solucao``."""

__all__ = ["Construtiva", "aleatoria", "demanda", "gulosa", "gulosa_desempate"]
