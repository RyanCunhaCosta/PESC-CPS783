r"""Heurística construtiva gulosa com desempate aleatório (``T``).

Mesma regra da gulosa do enunciado (``greedy.py``), mas os **empates** das duas ordenações são desfeitos ao acaso,
em vez de pelo índice:

- as facilidades são abertas em ordem crescente de $f_j / s_j$ (custo fixo por unidade de capacidade); facilidades com a
  mesma razão saem em ordem aleatória;
- cada facilidade atende os clientes do mais barato para o mais caro (custo de transporte); clientes com o mesmo custo
  saem em ordem aleatória (uma ordem sorteada para cada facilidade).

Por que isso importa: os custos de transporte são inteiros e se repetem muito (de 45% das entradas na I_50 a 95% na
I_1000, e de 20% a 82% das facilidades têm a razão $f_j / s_j$ repetida), então a gulosa comum resolve a maioria dos
empates pelo índice. Sortear os empates dá várias soluções iniciais **tão boas quanto a gulosa** (o critério de
ordenação é o mesmo, só muda o desempate), mas diferentes entre si. É o meio-termo entre a gulosa (boa, mas sempre a
mesma) e a aleatória (diversa, mas bem pior).

O desempate é sorteado com a semente da rodada, então a solução é reprodutível. Nos experimentos, só a Busca Tabu usa
esta construtiva (variante ``T-TS``): o PSO já tem muitas partes aleatórias.
"""

import warnings

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.allocation import construir_por_ordem


def gulosa_desempate(inst: Instance, semente: int) -> Solucao:
    """Construtiva gulosa com desempate aleatório no formato dos experimentos, ``(inst, semente) -> Solucao``."""
    return solucao_gulosa_desempate(inst, np.random.default_rng(semente))


def solucao_gulosa_desempate(inst: Instance, rng: np.random.Generator) -> Solucao:
    """Solução gulosa em que os empates das duas ordenações são sorteados.

    Args:
        inst: instância.
        rng: gerador dos desempates.

    Returns:
        A solução. Se não conseguir atender toda a demanda (possível por causa dos conflitos), a solução volta
        incompleta e um aviso é emitido.

    """
    # np.lexsort ordena pela última chave primeiro; a primeira é o desempate aleatório
    ordem_facilidades = np.lexsort((rng.random(inst.J), inst.razao_custo_capacidade)).tolist()
    # ordem_por_custo[:, j]: clientes do mais barato para o mais caro para a facilidade j, empates sorteados
    ordem_por_custo = np.lexsort((rng.random(inst.custos_transporte.shape), inst.custos_transporte), axis=0)

    def clientes_mais_baratos_primeiro(j: int) -> list[int]:
        return ordem_por_custo[:, j].tolist()

    solucao, falta = construir_por_ordem(inst, ordem_facilidades, clientes_mais_baratos_primeiro)
    if falta > 0:
        warnings.warn(f"Gulosa com desempate: {falta} unidades de demanda ficaram sem atendimento.", stacklevel=2)
    return solucao
