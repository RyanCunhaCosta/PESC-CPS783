"""N2_R: troca de carga entre dois clientes em direção à guia (seção 7 do documento do path relinking).

Clientes distintos ``c1`` e ``c2`` e facilidades ``f1`` e ``f2``: ``c1`` passa carga de ``f1`` para ``f2`` e ``c2`` de
``f2`` para ``f1``, com as quatro condições direcionais (origens acima da guia, destinos abaixo). Na tentativa 1 cada um
transfere o seu excesso completo (``q1`` e ``q2``); só se ela for inviável vale a tentativa 2, em que ambos transferem
``min(q1, q2)``.

Agrupando as combinações ``(c, f1, f2)`` de N1_R por par de facilidades, os candidatos de N2_R são o produto entre o
grupo ``(f1, f2)`` e o grupo espelhado ``(f2, f1)``. Cada par de facilidades é visto uma vez (``f1 < f2``; a troca com
os papéis invertidos é o mesmo vizinho). A viabilidade é conferida só onde algo muda: capacidade das duas
facilidades e conflitos de ``c1`` em ``f2`` e de ``c2`` em ``f1``, considerando que o outro cliente pode sair da
facilidade por completo. O custo vem de delta. O produto é calculado em blocos, para limitar a memória.
"""

import time

import numpy as np

from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.relinking.allocation_space.n1_directed import SEM_VIZINHO, ParesDirecionais, Passo

CELULAS_POR_BLOCO = 2_000_000
INTERVALO_DE_RELOGIO = 32


def melhor_n2(estado: EstadoBusca, pares: ParesDirecionais, prazo: float | None) -> tuple[Passo | None, bool]:
    """O vizinho de menor custo de N2_R e se o ``prazo`` (instante de ``time.perf_counter``) estourou no caminho."""
    J = estado.inst.J
    chave = pares.f1 * J + pares.f2
    ordem = np.argsort(chave, kind="stable")  # dentro de cada grupo, os clientes ficam em ordem crescente
    chaves, inicios, contagens = np.unique(chave[ordem], return_index=True, return_counts=True)
    f1s, f2s = chaves // J, chaves % J
    espelho = np.minimum(np.searchsorted(chaves, f2s * J + f1s), len(chaves) - 1)
    grupos = np.nonzero((f1s < f2s) & (chaves[espelho] == f2s * J + f1s))[0]

    melhor: tuple[tuple[int, int, int, int, int], Passo] | None = None
    for n, g in enumerate(grupos):
        if prazo is not None and n % INTERVALO_DE_RELOGIO == 0 and time.perf_counter() > prazo:
            return None, True
        h = espelho[g]
        a = ordem[inicios[g] : inicios[g] + contagens[g]]
        b = ordem[inicios[h] : inicios[h] + contagens[h]]
        achado = _melhor_do_grupo(
            estado, int(f1s[g]), int(f2s[g]), pares.c[a], pares.excesso[a], pares.c[b], pares.excesso[b]
        )
        if achado is not None and (melhor is None or achado[0] < melhor[0]):
            melhor = achado
    return (melhor[1] if melhor is not None else None), False


def _melhor_do_grupo(
    estado: EstadoBusca, f1: int, f2: int, ca: np.ndarray, qa: np.ndarray, cb: np.ndarray, qb: np.ndarray
) -> tuple[tuple[int, int, int, int, int], Passo] | None:
    """Melhor troca entre os clientes ``ca`` (de f1 para f2) e ``cb`` (de f2 para f1).

    Devolve ``((delta, c1, c2, f1, f2), passo)``; a chave ordena por custo e, no empate, pela ordem do documento.
    """
    inst, X = estado.inst, estado.solucao.X
    ct, fixo = inst.custos_transporte, inst.custos_fixos
    carga1, carga2 = int(estado.carga[f1]), int(estado.carga[f2])
    x_a_f1, x_a_f2 = X[ca, f1], X[ca, f2]  # c1 em f1 (origem) e em f2 (destino)
    x_b_f2, x_b_f1 = X[cb, f2], X[cb, f1]  # c2 em f2 (origem) e em f1 (destino)
    entra_a = x_a_f2 == 0  # c1 passa a usar f2: só então pode haver conflito novo
    entra_b = x_b_f1 == 0
    bloqueio_a, bloqueio_b = estado.bloqueio[ca, f2], estado.bloqueio[cb, f1]
    custo_a = ct[ca, f2] - ct[ca, f1]
    custo_b = ct[cb, f1] - ct[cb, f2]
    melhor: tuple[tuple[int, int, int, int, int], Passo] | None = None
    passo_linhas = max(1, CELULAS_POR_BLOCO // len(cb))
    for i0 in range(0, len(ca), passo_linhas):
        s = slice(i0, i0 + passo_linhas)
        conflito = inst.matriz_conflitos[ca[s]][:, cb]
        resultados = []
        for q1, q2 in ((qa[s, None], qb[None, :]), (np.minimum(qa[s, None], qb[None, :]),) * 2):
            l1, l2 = carga1 - q1 + q2, carga2 + q1 - q2
            sai_b = q2 == x_b_f2[None, :]  # c2 deixa f2 por completo
            sai_a = q1 == x_a_f1[s, None]  # c1 deixa f1 por completo
            ok = (l1 <= inst.capacidades[f1]) & (l2 <= inst.capacidades[f2])
            ok &= ~entra_a[s, None] | (bloqueio_a[s, None] - (conflito & sai_b) == 0)
            ok &= ~entra_b[None, :] | (bloqueio_b[None, :] - (conflito & sai_a) == 0)
            delta = q1 * custo_a[s, None] + q2 * custo_b[None, :] - fixo[f1] * (l1 == 0) - fixo[f2] * (l2 == 0)
            resultados.append((ok, delta, q1 + 0 * q2, q2 + 0 * q1))
        (ok1, d1, q1a, q2a), (ok2, d2, q1b, q2b) = resultados
        ok = ok1 | ok2
        if not ok.any():
            continue
        delta = np.where(ok1, d1, d2)
        k = int(np.argmin(np.where(ok, delta, SEM_VIZINHO)))
        i, j = divmod(k, len(cb))
        usa1 = bool(ok1[i, j])
        q1, q2 = (int(q1a[i, j]), int(q2a[i, j])) if usa1 else (int(q1b[i, j]), int(q2b[i, j]))
        c1, c2 = int(ca[i0 + i]), int(cb[j])
        chave = (int(delta[i, j]), c1, c2, f1, f2)
        if melhor is None or chave < melhor[0]:
            melhor = (chave, Passo(chave[0], [(c1, f1, f2, q1), (c2, f2, f1, q2)]))
    return melhor
