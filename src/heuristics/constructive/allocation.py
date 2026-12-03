r"""Procedimento de alocação comum às construtivas gulosa e aleatória.

As duas heurísticas do grupo seguem o mesmo esquema e só mudam as ordens:

1. abrir as facilidades, uma de cada vez, numa ordem dada;
2. a facilidade recém-aberta atende clientes, também numa ordem dada, enquanto
   tiver capacidade, sem atender dois clientes em conflito;
3. parar quando toda a demanda estiver atendida.

=========================  ========================================  ================================
Construtiva                Ordem das facilidades                     Ordem dos clientes
=========================  ========================================  ================================
gulosa (enunciado)         crescente em custo fixo / capacidade      crescente em custo de transporte
aleatória (Renan)          aleatória                                 aleatória
=========================  ========================================  ================================

O conflito é checado contra os clientes que a facilidade já atende, o que
garante que a solução construída nunca viola a restrição de conflito. Como cada
facilidade é "esgotada" antes de abrir a próxima, a construção abre poucas
facilidades, mas pode terminar sem atender toda a demanda quando os clientes que
sobram estão em conflito com os já atendidos nas facilidades com capacidade
livre. Quem chama decide o que fazer nesse caso (avisar, sortear de novo...).

Complexidade: $O(J \cdot I)$ no pior caso (cada facilidade aberta percorre
a lista de clientes uma vez), mais o custo dos testes de conflito.
"""

from collections.abc import Callable

from src.domain.instance import Instance
from src.domain.solution import Solucao


def construir_por_ordem(
    inst: Instance,
    ordem_facilidades: list[int],
    ordem_clientes: Callable[[int], list[int]],
) -> tuple[Solucao, int]:
    """Constrói uma solução abrindo facilidades e atendendo clientes nas ordens dadas.

    Args:
        inst: instância.
        ordem_facilidades: ordem em que as facilidades são abertas.
        ordem_clientes: função que recebe a facilidade ``j`` e devolve a ordem em
            que ela tenta atender os clientes. É uma função (e não uma lista pronta)
            porque a construtiva aleatória sorteia a ordem só quando a facilidade
            abre; sortear antes mudaria a sequência de números aleatórios.

    Returns:
        A solução construída e a demanda que ficou sem atendimento (0 se viável).

    """
    solucao = Solucao.vazia(inst)
    demanda_residual: list[int] = inst.demandas.tolist()
    capacidade_residual: list[int] = inst.capacidades.tolist()
    falta_total = sum(demanda_residual)
    # atendidos[j]: clientes que a facilidade j já atende (para checar conflitos)
    atendidos: list[set[int]] = []
    for _ in range(inst.J):
        atendidos.append(set())

    for j in ordem_facilidades:
        solucao.y[j] = 1
        for c in ordem_clientes(j):
            if capacidade_residual[j] == 0:
                break
            ja_atendido = demanda_residual[c] == 0
            tem_conflito = len(inst.conflitos[c] & atendidos[j]) > 0
            if ja_atendido or tem_conflito:
                continue
            quantidade = min(demanda_residual[c], capacidade_residual[j])
            demanda_residual[c] -= quantidade
            capacidade_residual[j] -= quantidade
            falta_total -= quantidade
            atendidos[j].add(c)
            solucao.X[c, j] += quantidade
        if falta_total == 0:
            break
    return solucao, falta_total
