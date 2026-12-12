"""Verificador de viabilidade, independente dos algoritmos.

Os algoritmos foram escritos para nunca produzir soluções inviáveis (a Busca
Tabu só gera movimentos que mantêm a viabilidade, e o decodificador do PSO
respeita capacidade e conflitos por construção). Mesmo assim, toda solução final
passa por este verificador antes de ser registrada: ele recalcula as restrições
a partir de ``(y, X)``, sem usar nenhuma estrutura auxiliar dos algoritmos, e
por isso detecta erros de implementação que os próprios algoritmos não veriam.
"""

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao


def verificar_viabilidade(solucao: Solucao, inst: Instance) -> list[str]:
    """Lista as restrições violadas pela solução.

    Confere dimensões, integralidade e sinal, atendimento exato da demanda,
    capacidade das facilidades abertas (e carga zero nas fechadas) e os pares
    conflitantes (dois clientes em conflito não podem ser atendidos pela mesma
    facilidade).

    Args:
        solucao: solução ``(y, X)``.
        inst: instância.

    Returns:
        Mensagens de violação, com clientes e facilidades numerados a partir de 1.
        Lista vazia significa solução viável.

    """
    y, X = np.asarray(solucao.y), np.asarray(solucao.X)
    if y.shape != (inst.J,) or X.shape != (inst.I, inst.J):
        return [f"dimensões erradas: y {y.shape}, X {X.shape}; esperado ({inst.J},), ({inst.I}, {inst.J})"]

    erros: list[str] = []
    if not np.isin(y, (0, 1)).all():
        erros.append("y tem valores diferentes de 0 e 1")
    if not np.issubdtype(X.dtype, np.integer):
        erros.append("X não é inteira")
    if (X < 0).any():
        erros.append("X tem valores negativos")

    # demanda: cada cliente recebe exatamente o que pede
    recebido = X.sum(axis=1)
    for i in np.flatnonzero(recebido != inst.demandas):
        erros.append(f"cliente {i + 1}: recebe {recebido[i]}, demanda {inst.demandas[i]}")

    # capacidade: facilidade fechada (y = 0) não pode enviar nada
    carga = X.sum(axis=0)
    for j in np.flatnonzero(carga > inst.capacidades * y):
        erros.append(f"facilidade {j + 1}: carga {carga[j]} > capacidade {inst.capacidades[j]} x y={y[j]}")

    # conflito: os dois clientes do par não podem usar a mesma facilidade
    atende = X > 0
    for u, v in inst.pares_conflitantes_0based:
        for j in np.flatnonzero(atende[u] & atende[v]):
            erros.append(f"conflito: clientes {u + 1} e {v + 1} atendidos pela facilidade {j + 1}")
    return erros


def eh_viavel(solucao: Solucao, inst: Instance) -> bool:
    """``True`` se a solução não viola nenhuma restrição."""
    return len(verificar_viabilidade(solucao, inst)) == 0
