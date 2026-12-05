r"""Heurística construtiva gulosa por demanda decrescente (``D``).

Variação da gulosa do enunciado (``greedy.py``): abre as facilidades na mesma ordem (custo fixo por unidade de
capacidade, crescente), mas em cada facilidade atende os clientes por **demanda decrescente**, em vez de pelo custo
mínimo de transporte, sem juntar clientes em conflito, até esgotar a capacidade.

Justificativa: a gulosa por custo é míope quanto à capacidade, pois pode esgotar facilidades baratas com clientes
pequenos e dividir os grandes entre várias facilidades. Atender primeiro os clientes de maior demanda ocupa
melhor a capacidade e divide menos clientes (a mesma ordem que o PSO-Y usa no decodificador). O preço é ignorar o
custo de transporte na construção, então a solução inicial tende a ter transporte mais caro.

Como a gulosa, é determinística: a semente não é usada.
"""

import warnings

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.allocation import construir_por_ordem


def demanda(inst: Instance, semente: int) -> Solucao:
    """Construtiva por demanda no formato dos experimentos, ``(inst, semente) -> Solucao``.

    A semente não é usada (a construção é determinística); ela existe só para que todas as construtivas tenham a
    mesma assinatura.
    """
    return solucao_demanda(inst)


def solucao_demanda(inst: Instance) -> Solucao:
    """Solução gulosa por demanda decrescente.

    Args:
        inst: instância.

    Returns:
        A solução. Se não conseguir atender toda a demanda (possível por causa dos conflitos), a solução volta
        incompleta e um aviso é emitido.

    """
    ordem_facilidades = np.argsort(inst.razao_custo_capacidade, kind="stable").tolist()
    ordem_clientes = np.argsort(-inst.demandas, kind="stable").tolist()

    def clientes_maiores_primeiro(j: int) -> list[int]:
        return ordem_clientes

    solucao, falta = construir_por_ordem(inst, ordem_facilidades, clientes_maiores_primeiro)
    if falta > 0:
        warnings.warn(f"Gulosa por demanda: {falta} unidades de demanda ficaram sem atendimento.", stacklevel=2)
    return solucao
