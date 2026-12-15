"""Formulação MILP do CFLP com conflitos, resolvida pelo HiGHS (via SciPy).

Variáveis: ``x[i, j]`` (inteira, quantidade enviada), ``z[i, j]`` (binária, o
cliente ``i`` usa a facilidade ``j``) e ``y[j]`` (binária, facilidade aberta)::

    min  Σ_j f_j y_j + Σ_i Σ_j c_ij x_ij
    s.a. Σ_j x_ij = d_i                 (demanda)
         Σ_i x_ij <= s_j y_j            (capacidade)
         x_ij <= d_i z_ij,  z_ij <= y_j (ligação)
         z_uj + z_vj <= 1               (conflito, para cada par (u, v) e cada j)

Só é viável resolver assim instâncias pequenas, como a toy. Serve para saber
quão longe as metaheurísticas ficam do ótimo.
"""

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

from src.domain.instance import Instance
from src.domain.solution import Solucao


def resolver_milp(inst: Instance, tempo_limite: float | None = None) -> tuple[Solucao, str]:
    """Resolve o modelo exato.

    Args:
        inst: instância (pequena).
        tempo_limite: limite de tempo do solver, em segundos.

    Returns:
        A melhor solução encontrada e a mensagem de status do solver.

    Raises:
        RuntimeError: se o solver não encontrar solução.

    """
    I, J = inst.I, inst.J
    nx = I * J
    n = 2 * nx + J

    def ix(i: int, j: int) -> int:
        return i * J + j

    def iz(i: int, j: int) -> int:
        return nx + i * J + j

    def iy(j: int) -> int:
        return 2 * nx + j

    n_restricoes = I + J + 2 * nx + J * len(inst.pares_conflitantes_0based)
    A = lil_matrix((n_restricoes, n))
    lb = np.full(n_restricoes, -np.inf)
    ub = np.zeros(n_restricoes)
    r = 0
    for i in range(I):  # demanda
        for j in range(J):
            A[r, ix(i, j)] = 1
        lb[r] = ub[r] = inst.demandas[i]
        r += 1
    for j in range(J):  # capacidade
        for i in range(I):
            A[r, ix(i, j)] = 1
        A[r, iy(j)] = -inst.capacidades[j]
        r += 1
    for i in range(I):  # ligação
        for j in range(J):
            A[r, ix(i, j)], A[r, iz(i, j)] = 1, -inst.demandas[i]
            r += 1
            A[r, iz(i, j)], A[r, iy(j)] = 1, -1
            r += 1
    for u, v in inst.pares_conflitantes_0based:  # conflito
        for j in range(J):
            A[r, iz(u, j)], A[r, iz(v, j)] = 1, 1
            ub[r] = 1
            r += 1

    custo = np.concatenate([inst.custos_transporte.ravel(), np.zeros(nx), inst.custos_fixos])
    limite_sup = np.concatenate([np.repeat(inst.demandas, J), np.ones(nx + J)])
    opcoes = {"time_limit": tempo_limite} if tempo_limite is not None else {}
    res = milp(
        custo,
        constraints=LinearConstraint(A.tocsr(), lb, ub),
        integrality=np.ones(n),
        bounds=Bounds(0, limite_sup),
        options=opcoes,
    )
    if res.x is None:
        raise RuntimeError(f"MILP sem solução: {res.message}")
    valores = np.rint(res.x).astype(np.int64)
    return Solucao(valores[2 * nx :], valores[:nx].reshape(I, J)), str(res.message)
