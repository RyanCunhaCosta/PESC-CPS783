"""Cópia fiel da avaliação de vizinhança do notebook ``notebooks/history/tabu_search_renan_v2.ipynb``.

Serve apenas de referência para os testes: a versão vetorizada em
``src/heuristics/neighborhoods`` precisa gerar exatamente os mesmos
movimentos, com os mesmos custos e na mesma ordem. As únicas adaptações são
receber a ``Instance`` no lugar das listas de objetos ``Cliente``/``Facilidade``
e a solução no formato de listas ``[y, X]``.
"""

from __future__ import annotations

from src.domain.instance import Instance

SolucaoListas = list  # [y, X] com listas Python


def vizinhos_avaliados(
    solucao: SolucaoListas, inst: Instance, avaliacao_atual: int
) -> list[tuple[int, tuple[int, ...]]]:
    """Mesmos movimentos de N1 + N2 do notebook, com a avaliação por delta.

    Returns:
        Lista de ``(avaliação do vizinho, movimento)`` na ordem de geração.
    """
    n_c, n_f = inst.I, inst.J
    capacidade = [int(v) for v in inst.capacidades]
    custo_fixo = [int(v) for v in inst.custos_fixos]
    ct = inst.custos_transporte.tolist()
    y, x = solucao
    carga = [sum(x[i][f] for i in range(n_c)) for f in range(n_f)]
    atendidas = [[f for f in range(n_f) if x[c][f] > 0] for c in range(n_c)]
    resultado: list[tuple[int, tuple[int, ...]]] = []

    for c in range(n_c):
        for f1 in atendidas[c]:
            for f2 in range(n_f):
                if f1 == f2:
                    continue
                if any(x[k][f2] > 0 for k in inst.conflitos[c]):
                    continue
                transferencia = min(x[c][f1], capacidade[f2] - carga[f2])
                if transferencia <= 0:
                    continue
                delta = transferencia * (ct[c][f2] - ct[c][f1])
                if y[f2] == 0:
                    delta += custo_fixo[f2]
                if carga[f1] - transferencia == 0 and y[f1] == 1:
                    delta -= custo_fixo[f1]
                resultado.append((avaliacao_atual + delta, (c, f1, f2)))

    vistos = set()
    for i1 in range(n_c):
        for i2 in range(n_c):
            if i1 == i2:
                continue
            for f1 in atendidas[i1]:
                for f2 in atendidas[i2]:
                    if f1 == f2 or (i2, i1, f2, f1) in vistos:
                        continue
                    if any(k != i2 and x[k][f2] > 0 for k in inst.conflitos[i1]):
                        continue
                    if any(k != i1 and x[k][f1] > 0 for k in inst.conflitos[i2]):
                        continue
                    carga_i1, carga_i2 = x[i1][f1], x[i2][f2]
                    if carga[f1] - carga_i1 + carga_i2 > capacidade[f1]:
                        continue
                    if carga[f2] - carga_i2 + carga_i1 > capacidade[f2]:
                        continue
                    delta = carga_i1 * (ct[i1][f2] - ct[i1][f1]) + carga_i2 * (ct[i2][f1] - ct[i2][f2])
                    resultado.append((avaliacao_atual + delta, (i1, i2, f1, f2)))
                    vistos.add((i1, i2, f1, f2))
    return resultado


def aplicar_movimento(solucao: SolucaoListas, movimento: tuple[int, ...], inst: Instance) -> SolucaoListas:
    """Constrói o vizinho escolhido, como ``aplicar_movimento`` do notebook."""
    vizinha = [solucao[0].copy(), [linha.copy() for linha in solucao[1]]]
    if len(movimento) == 3:
        c, f1, f2 = movimento
        carga_f1 = sum(vizinha[1][i][f1] for i in range(inst.I))
        carga_f2 = sum(vizinha[1][i][f2] for i in range(inst.I))
        transferencia = min(vizinha[1][c][f1], int(inst.capacidades[f2]) - carga_f2)
        vizinha[1][c][f1] -= transferencia
        vizinha[1][c][f2] += transferencia
        vizinha[0][f2] = 1
        if carga_f1 - transferencia == 0:
            vizinha[0][f1] = 0
    else:
        i1, i2, f1, f2 = movimento
        carga_i1, carga_i2 = vizinha[1][i1][f1], vizinha[1][i2][f2]
        vizinha[1][i1][f1] = 0
        vizinha[1][i1][f2] += carga_i1
        vizinha[1][i2][f2] = 0
        vizinha[1][i2][f1] += carga_i2
    return vizinha


def _movimento_tabu(movimento: tuple[int, ...], lista_tabu: list[tuple[int, ...]]) -> bool:
    if len(movimento) == 3:
        return movimento in lista_tabu
    c1, c2, f1, f2 = movimento
    return movimento in lista_tabu or (c2, c1, f2, f1) in lista_tabu


def _movimento_inverso(movimento: tuple[int, ...]) -> tuple[int, ...]:
    if len(movimento) == 3:
        c, f1, f2 = movimento
        return (c, f2, f1)
    c1, c2, f1, f2 = movimento
    return (c1, c2, f2, f1)


def busca_tabu(solucao_inicial: SolucaoListas, inst: Instance, avaliacao_inicial: int,
               tamanho_lista_tabu: int = 8, max_iter: int = 300,
               max_iter_sem_melhoria: int = 50) -> tuple[int, list[int]]:
    """Laço da ``busca_tabu`` do notebook v2. Devolve o melhor custo e o histórico do melhor."""
    solucao_atual = [solucao_inicial[0].copy(), [linha.copy() for linha in solucao_inicial[1]]]
    avaliacao_atual = melhor_avaliacao = avaliacao_inicial
    lista_tabu: list[tuple[int, ...]] = []
    iter_sem_melhoria = iteracao = 0
    historico = [melhor_avaliacao]
    while iteracao < max_iter and iter_sem_melhoria < max_iter_sem_melhoria:
        iteracao += 1
        lista_vizinhos = vizinhos_avaliados(solucao_atual, inst, avaliacao_atual)
        if not lista_vizinhos:
            break
        lista_vizinhos.sort(key=lambda t: t[0])
        escolhido = None
        for avaliacao_vizinho, movimento in lista_vizinhos:
            if avaliacao_vizinho < melhor_avaliacao or not _movimento_tabu(movimento, lista_tabu):
                escolhido = (avaliacao_vizinho, movimento)
                break
        if escolhido is None:
            escolhido = lista_vizinhos[0]
        avaliacao_vizinho, movimento = escolhido
        lista_tabu.append(_movimento_inverso(movimento))
        if len(lista_tabu) > tamanho_lista_tabu:
            lista_tabu.pop(0)
        solucao_atual = aplicar_movimento(solucao_atual, movimento, inst)
        avaliacao_atual = avaliacao_vizinho
        if avaliacao_atual < melhor_avaliacao:
            melhor_avaliacao = avaliacao_atual
            iter_sem_melhoria = 0
        else:
            iter_sem_melhoria += 1
        historico.append(melhor_avaliacao)
    return melhor_avaliacao, historico
