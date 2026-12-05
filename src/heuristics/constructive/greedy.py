r"""Heurística construtiva gulosa do enunciado.

Abre as facilidades em ordem crescente de custo fixo por unidade de capacidade.
Cada facilidade aberta atende os clientes do mais barato para o mais caro (custo
de transporte), sem juntar clientes em conflito, até esgotar a capacidade.
É a mesma regra do notebook do Renan (``tabu_search_renan_v2.ipynb``).

Justificativa: $f_j / s_j$ é o custo fixo por unidade de capacidade, então
abrir primeiro as facilidades com a menor razão tende a pagar pouco custo fixo
para cobrir a demanda; e, dentro de cada facilidade, atender primeiro os
clientes mais próximos reduz o custo de transporte. A regra é míope: ignora que
um cliente barato para uma facilidade pode ser ainda mais barato para outra que
abrirá depois, e não planeja os conflitos. Por isso serve de ponto de partida,
não de solução final.

A gulosa é determinística. Nos experimentos, ela é a construtiva do PSO (uma das
partículas do enxame inicial é a solução gulosa).
"""

import warnings

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.allocation import construir_por_ordem


def gulosa(inst: Instance, semente: int) -> Solucao:
    """Construtiva gulosa no formato dos experimentos, ``(inst, semente) -> Solucao``.

    A gulosa é determinística, então a semente não é usada; ela existe só para que
    todas as construtivas tenham a mesma assinatura.
    """
    return solucao_gulosa(inst)


def solucao_gulosa(inst: Instance) -> Solucao:
    """Solução gulosa determinística.

    Args:
        inst: instância.

    Returns:
        A solução. Se a gulosa não conseguir atender toda a demanda (possível por
        causa dos conflitos), a solução volta incompleta e um aviso é emitido.

    """
    ordem_facilidades = np.argsort(inst.razao_custo_capacidade, kind="stable").tolist()
    # ordem_por_custo[:, j]: clientes do mais barato para o mais caro para a facilidade j
    ordem_por_custo = np.argsort(inst.custos_transporte, axis=0, kind="stable")

    def clientes_mais_baratos_primeiro(j: int) -> list[int]:
        return ordem_por_custo[:, j].tolist()

    solucao, falta = construir_por_ordem(inst, ordem_facilidades, clientes_mais_baratos_primeiro)
    if falta > 0:
        warnings.warn(f"Gulosa: {falta} unidades de demanda ficaram sem atendimento.", stacklevel=2)
    return solucao
