r"""Heurísticas construtivas gulosas: a do enunciado (``G``) e duas variações (``T`` e ``D``).

As três abrem as facilidades em ordem crescente de custo fixo por unidade de capacidade ($f_j / s_j$) e, em cada
facilidade aberta, atendem clientes numa ordem dada, sem juntar clientes em conflito, até esgotar a capacidade
(``allocation.py``). Só muda a ordem:

==================  ==========================================  =============================================
Construtiva         Empates em $f_j / s_j$                      Ordem dos clientes em cada facilidade
==================  ==========================================  =============================================
``gulosa`` (G)      pelo índice                                 custo de transporte crescente (empate: índice)
``gulosa_desempate``  sorteados com a semente                   custo de transporte crescente (empate: sorteio)
(T)
``demanda`` (D)     pelo índice                                 demanda decrescente
==================  ==========================================  =============================================

**Gulosa do enunciado.** Abrir primeiro as facilidades com a menor razão $f_j / s_j$ tende a pagar pouco custo fixo
para cobrir a demanda; dentro de cada facilidade, atender primeiro os clientes mais próximos reduz o transporte. A
regra é míope: ignora que um cliente barato para uma facilidade pode ser ainda mais barato para outra que abrirá
depois, e não planeja os conflitos. É a mesma regra do notebook do Renan
(``notebooks/history/tabu_search_renan_v2.ipynb``) e é a construtiva do PSO (uma das partículas do enxame inicial).

**Desempate aleatório.** Os custos de transporte são inteiros e se repetem muito, então a gulosa resolve a maioria
dos empates pelo índice. Sortear os empates dá soluções iniciais tão boas quanto a gulosa (o critério é o mesmo),
mas diferentes entre si: o meio-termo entre a gulosa (boa, sempre a mesma) e a aleatória (diversa, bem pior).

**Demanda decrescente.** A gulosa por custo pode esgotar facilidades baratas com clientes pequenos e dividir os
grandes entre várias facilidades. Atender primeiro os de maior demanda ocupa melhor a capacidade (é a ordem fixa do
PSO-Y), ao preço de ignorar o transporte na construção.

As três podem terminar sem atender toda a demanda (por causa dos conflitos): nesse caso a solução volta incompleta e
um aviso é emitido. Diferente da aleatória (``randomized.py``), elas não fecham facilidades vazias.
"""

import warnings
from collections.abc import Callable

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.constructive.allocation import construir_por_ordem


def _construir_gulosa(
    inst: Instance,
    ordem_facilidades: NDArray[np.int64],
    clientes_de: Callable[[int], list[int]],
    rotulo: str,
) -> Solucao:
    """Esquema comum: constrói na ordem dada e avisa se faltou atender demanda."""
    solucao, falta = construir_por_ordem(inst, ordem_facilidades.tolist(), clientes_de)
    if falta > 0:
        warnings.warn(f"{rotulo}: {falta} unidades de demanda ficaram sem atendimento.", stacklevel=3)
    return solucao


def _por_coluna(ordem_por_facilidade: NDArray[np.int64]) -> Callable[[int], list[int]]:
    """``ordem_por_facilidade[:, j]`` é a ordem dos clientes da facilidade ``j``."""

    def clientes_de(j: int) -> list[int]:
        return ordem_por_facilidade[:, j].tolist()

    return clientes_de


def solucao_gulosa(inst: Instance) -> Solucao:
    """Solução da gulosa do enunciado (determinística)."""
    ordem_facilidades = np.argsort(inst.razao_custo_capacidade, kind="stable")
    ordem_por_custo = np.argsort(inst.custos_transporte, axis=0, kind="stable")
    return _construir_gulosa(inst, ordem_facilidades, _por_coluna(ordem_por_custo), "Gulosa")


def gulosa(inst: Instance, semente: int) -> Solucao:
    """Gulosa do enunciado, ``(inst, semente) -> Solucao``; a semente não é usada (a gulosa é determinística)."""
    return solucao_gulosa(inst)


def gulosa_desempate(inst: Instance, semente: int) -> Solucao:
    """Gulosa com os empates das duas ordenações sorteados com a semente, ``(inst, semente) -> Solucao``."""
    rng = np.random.default_rng(semente)
    # np.lexsort ordena pela última chave primeiro; a primeira é o desempate aleatório
    ordem_facilidades = np.lexsort((rng.random(inst.J), inst.razao_custo_capacidade))
    ordem_por_custo = np.lexsort((rng.random(inst.custos_transporte.shape), inst.custos_transporte), axis=0)
    return _construir_gulosa(inst, ordem_facilidades, _por_coluna(ordem_por_custo), "Gulosa com desempate")


def demanda(inst: Instance, semente: int) -> Solucao:
    """Gulosa que atende os clientes por demanda decrescente, ``(inst, semente) -> Solucao``; a semente não é usada."""
    ordem_facilidades = np.argsort(inst.razao_custo_capacidade, kind="stable")
    ordem_clientes = np.argsort(-inst.demandas, kind="stable").tolist()
    return _construir_gulosa(inst, ordem_facilidades, lambda j: ordem_clientes, "Gulosa por demanda")
