"""Path relinking: nas alocações (elite, caminho, PR final) e no vetor de abertura."""

from __future__ import annotations

import time

import numpy as np
import pytest

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.domain.solution import Solucao
from src.experiments.catalog import executar_modulo
from src.heuristics.constructive import gulosa
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.relinking.after_search import relinking_final
from src.heuristics.relinking.allocation_space.n1_directed import melhor_n1, pares_direcionais
from src.heuristics.relinking.allocation_space.n2_directed import melhor_n2
from src.heuristics.relinking.allocation_space.path import _aplicar, path_relinking
from src.heuristics.relinking.elite import ListaElite
from src.heuristics.relinking.opening_space import EliteDeAberturas, pontos_do_caminho
from src.metaheuristics.tabu_search.algorithm import busca_tabu_de_solucao
from src.metaheuristics.tabu_search.parameters import ParametrosTS


def test_arquivo_elite_guarda_as_melhores_distintas_e_viaveis() -> None:
    arq = EliteDeAberturas(2)
    a, b, c = np.array([1, 0, 1]), np.array([1, 1, 0]), np.array([0, 1, 1])
    assert arq.oferecer((0, 50), a) and arq.oferecer((0, 40), b)
    assert not arq.oferecer((0, 40), b)          # repetida
    assert not arq.oferecer((1, 10), c)          # inviável
    assert not arq.oferecer((0, 60), c)          # pior que a pior guardada (cheio)
    assert arq.oferecer((0, 30), c)              # entra e expulsa a pior
    assert [apt for apt, _ in arq.itens] == [(0, 30), (0, 40)]
    assert arq.melhor() is not None and arq.melhor()[0] == (0, 30)
    assert arq.sortear_origem(np.random.default_rng(0)) is not None
    assert EliteDeAberturas(3).sortear_origem(np.random.default_rng(0)) is None


def test_pontos_do_caminho_ficam_entre_origem_e_guia() -> None:
    origem = np.zeros(10, dtype=bool)
    guia = np.ones(10, dtype=bool)
    pontos = pontos_do_caminho(origem, guia, np.random.default_rng(0), 4)
    assert 1 <= len(pontos) <= 4
    quantidades = [int(p.sum()) for p in pontos]
    assert quantidades == sorted(set(quantidades)) and 0 < quantidades[0] and quantidades[-1] < 10
    assert pontos_do_caminho(origem, origem, np.random.default_rng(0), 4) == []


TS_CURTA = ParametrosTS(
    tamanho_lista_tabu=8,
    divisor_lista_tabu=None,
    max_iter=40,
    max_iter_sem_melhoria=None,
    vizinhanca_n22=False,
    troca_flexivel=True,
)


@pytest.fixture(scope="module")
def duas_solucoes(i50: Instance) -> tuple[Solucao, Solucao]:
    """A gulosa e a solução de uma Busca Tabu curta a partir dela (viáveis e distintas)."""
    inicial = gulosa(i50, 0)
    final = busca_tabu_de_solucao(i50, inicial, TS_CURTA).solucao
    inicial.fechar_vazias()
    final.fechar_vazias()
    return inicial, final


def _vizinhos_ingenuos(inst: Instance, corrente: Solucao, guia: np.ndarray) -> tuple[list[int], list[int]]:
    """Custos de todos os vizinhos viáveis de N1_R e de N2_R, como no pseudocódigo (cópia e avaliação completas)."""
    X, G = corrente.X, guia
    n1: list[int] = []
    n2: list[int] = []
    for c in range(inst.I):
        for f1 in range(inst.J):
            for f2 in range(inst.J):
                if f1 == f2 or X[c, f1] <= G[c, f1] or X[c, f2] >= G[c, f2]:
                    continue
                livre = inst.capacidades[f2] - X[:, f2].sum()
                q = min(X[c, f1] - G[c, f1], livre)
                if q <= 0:
                    continue
                viz = corrente.copia()
                viz.X[c, f1] -= q
                viz.X[c, f2] += q
                viz.y = (viz.X.sum(axis=0) > 0).astype(np.int64)
                if eh_viavel(viz, inst):  # a conferência de conflito do pseudocódigo
                    n1.append(avaliacao(viz, inst))
    for f1 in range(inst.J):
        for f2 in range(inst.J):
            if f1 == f2 or not (corrente.y[f1] and corrente.y[f2]):
                continue
            c1s = [c for c in range(inst.I) if X[c, f1] > G[c, f1] and X[c, f2] < G[c, f2]]
            c2s = [c for c in range(inst.I) if X[c, f2] > G[c, f2] and X[c, f1] < G[c, f1]]
            for c1 in c1s:
                for c2 in c2s:
                    q1, q2 = X[c1, f1] - G[c1, f1], X[c2, f2] - G[c2, f2]
                    for a, b in ((q1, q2), (min(q1, q2),) * 2):
                        viz = corrente.copia()
                        viz.X[c1, f1] -= a
                        viz.X[c1, f2] += a
                        viz.X[c2, f2] -= b
                        viz.X[c2, f1] += b
                        viz.y = (viz.X.sum(axis=0) > 0).astype(np.int64)
                        if eh_viavel(viz, inst):
                            n2.append(avaliacao(viz, inst))
                            break
    return n1, n2


def test_vizinhos_batem_com_a_enumeracao_ingenua(i50: Instance, duas_solucoes: tuple[Solucao, Solucao]) -> None:
    inicial, final = duas_solucoes
    estado = EstadoBusca(i50, inicial)
    pares = pares_direcionais(estado.solucao.X, final.X)
    assert pares is not None
    passo1 = melhor_n1(estado, pares)
    passo2, estourou = melhor_n2(estado, pares, None)
    n1, n2 = _vizinhos_ingenuos(i50, estado.solucao, final.X)
    assert not estourou
    assert (passo1 is None) == (len(n1) == 0)
    assert (passo2 is None) == (len(n2) == 0)
    if passo1 is not None:
        assert estado.custo + passo1.delta == min(n1)
    if passo2 is not None:
        assert estado.custo + passo2.delta == min(n2)


def test_cada_passo_e_viavel_reduz_a_diferenca_e_o_custo_confere(
    i50: Instance, duas_solucoes: tuple[Solucao, Solucao]
) -> None:
    inicial, final = duas_solucoes
    estado = EstadoBusca(i50, inicial)
    dif = int(np.abs(estado.solucao.X - final.X).sum())
    for _ in range(25):
        pares = pares_direcionais(estado.solucao.X, final.X)
        if pares is None:
            break
        n1 = melhor_n1(estado, pares)
        n2, _ = melhor_n2(estado, pares, None)
        passo = n1 if n2 is None or (n1 is not None and n1.delta <= n2.delta) else n2
        if passo is None:
            break
        _aplicar(estado, passo)
        assert eh_viavel(estado.solucao, i50)
        assert estado.custo == avaliacao(estado.solucao, i50)
        nova_dif = int(np.abs(estado.solucao.X - final.X).sum())
        assert nova_dif < dif
        dif = nova_dif
        assert np.array_equal(estado.solucao.y, (estado.solucao.X.sum(axis=0) > 0).astype(np.int64))


def test_elite_sem_clones_e_substitui_a_pior(i50: Instance, duas_solucoes: tuple[Solucao, Solucao]) -> None:
    inicial, final = duas_solucoes
    elite = ListaElite(capacidade=2)
    assert elite.oferecer(inicial, 100)
    assert not elite.oferecer(inicial.copia(), 100)
    assert elite.oferecer(final, 90)
    outra = final.copia()
    outra.X[0, 0] += 1
    assert elite.oferecer(outra, 95)  # cheia: sai a de maior custo (100)
    assert sorted(item.custo for item in elite.itens) == [90, 95]


def test_inicial_e_o_menor_custo_e_guia_a_mais_distante(
    i50: Instance, duas_solucoes: tuple[Solucao, Solucao]
) -> None:
    inicial, final = duas_solucoes
    elite = ListaElite()
    elite.oferecer(inicial, avaliacao(inicial, i50))
    assert elite.escolher_inicial_e_guia() == (0, None)
    elite.oferecer(final, avaliacao(final, i50))
    k_inicial, k_guia = elite.escolher_inicial_e_guia()
    assert avaliacao(elite.solucao(k_inicial), i50) == min(avaliacao(inicial, i50), avaliacao(final, i50))
    assert k_guia is not None and k_guia != k_inicial


def test_path_relinking_devolve_solucao_viavel_sem_piorar(
    i50: Instance, duas_solucoes: tuple[Solucao, Solucao]
) -> None:
    inicial, final = duas_solucoes
    elite = ListaElite()
    for sol in (inicial, final):
        elite.oferecer(sol, avaliacao(sol, i50))
    resultado = path_relinking(i50, elite, None)
    assert resultado is not None
    assert eh_viavel(resultado.solucao, i50)
    assert resultado.custo == avaliacao(resultado.solucao, i50)
    assert resultado.custo <= resultado.custo_inicial
    assert resultado.parada == "sem vizinhos"
    assert len(elite) == 2  # a elite não é alterada


def test_path_relinking_respeita_o_prazo(i50: Instance, duas_solucoes: tuple[Solucao, Solucao]) -> None:
    inicial, final = duas_solucoes
    elite = ListaElite()
    for sol in (inicial, final):
        elite.oferecer(sol, avaliacao(sol, i50))
    inicio = time.perf_counter()
    resultado = path_relinking(i50, elite, 0.0)
    assert resultado is not None and resultado.parada == "tempo"
    assert time.perf_counter() - inicio < 1.0
    assert resultado.custo == resultado.custo_inicial


def test_elite_vazia_e_elite_unitaria(i50: Instance, duas_solucoes: tuple[Solucao, Solucao]) -> None:
    inicial, _ = duas_solucoes
    assert path_relinking(i50, ListaElite(), None) is None
    elite = ListaElite()
    elite.oferecer(inicial, avaliacao(inicial, i50))
    resultado = path_relinking(i50, elite, None)
    assert resultado is not None and resultado.parada == "sem guia" and resultado.iteracoes == 0
    solucao, custo, info = relinking_final(i50, ListaElite(), inicial, avaliacao(inicial, i50), 10.0)
    assert custo == avaliacao(inicial, i50) and info["parada"] == "elite vazia"


def test_guia_sorteada_nao_e_a_inicial(i50: Instance, duas_solucoes: tuple[Solucao, Solucao]) -> None:
    elite = ListaElite(5)
    for solucao in duas_solucoes:
        elite.oferecer(solucao, avaliacao(solucao, i50))
    inicial, guia = elite.escolher_inicial_e_guia(np.random.default_rng(0))
    assert guia is not None and guia != inicial


@pytest.mark.slow
def test_variantes_novas_rodam_e_devolvem_solucao_viavel(i50: Instance) -> None:
    """Rodada curta (tempo fixo) de cada variante nova: viável, custo coerente e extras de path relinking."""
    from src.experiments.variants import (
        g_pso_yp_w_9to4_lin_pr_per as per,
    )
    from src.experiments.variants import (
        g_pso_yp_w_9to4_lin_pr_rand as rand,
    )
    from src.experiments.variants import (
        g_ts_n2flex_pr_mix as mix,
    )
    from src.experiments.variants import (
        g_ts_n2flex_pr_pso as hibrida,
    )

    for modulo in (per, rand, mix, hibrida):
        resultado = executar_modulo(modulo, i50, 0, 3.0)
        assert eh_viavel(resultado.solucao, i50), modulo.NOME
        assert resultado.custo == avaliacao(resultado.solucao, i50), modulo.NOME
        info = resultado.extras["path_relinking"]
        assert info["custo_pr"] <= info["custo_mh"] and resultado.custo == info["custo_pr"], modulo.NOME
