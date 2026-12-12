r"""Função objetivo.

    \text{custo}(y, X) = \sum_j f_j y_j + \sum_i \sum_j c_{ij} x_{ij}

O cálculo completo custa $O(I \cdot J)$. Dentro das buscas, o custo de um
vizinho não é recalculado assim: cada movimento tem uma fórmula de variação
(delta) que só envolve as poucas posições alteradas (ver ``src/heuristics/neighborhoods``).
Esta função é usada para a solução inicial, para conferir resultados e nos testes.
"""

from src.domain.instance import Instance
from src.domain.solution import Solucao


def avaliacao(solucao: Solucao, inst: Instance) -> int:
    """Custo total: custos fixos das facilidades abertas mais custos de transporte.

    Args:
        solucao: solução ``(y, X)``.
        inst: instância.

    Returns:
        O custo, como inteiro. Não verifica se a solução é viável.

    """
    custo_fixo = inst.custos_fixos @ solucao.y
    custo_transporte = (inst.custos_transporte * solucao.X).sum()
    return int(custo_fixo + custo_transporte)
