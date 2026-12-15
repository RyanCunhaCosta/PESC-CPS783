"""Busca Tabu: reprodução do notebook, lista tabu e variações da vizinhança."""

from __future__ import annotations

from dataclasses import replace

import pytest
from parametros_teste import TS_V2
from references import renan as ref

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.heuristics.constructive import gulosa
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.relinking.parameters import RelinkAberturas
from src.metaheuristics.tabu_search.algorithm import busca_tabu, busca_tabu_de_solucao
from src.metaheuristics.tabu_search.parameters import ParametrosTS


def test_troca_flexivel_nao_pode_ser_usada_com_n22(toy: Instance) -> None:
    p = ParametrosTS(
        tamanho_lista_tabu=8,
        divisor_lista_tabu=None,
        max_iter=10,
        max_iter_sem_melhoria=5,
        vizinhanca_n22=False,
        troca_flexivel=True,
    )
    with pytest.raises(ValueError, match="juntas"):
        replace(p, vizinhanca_n22=True)
    assert busca_tabu(toy, p, gulosa, 0).viavel


def test_tamanho_da_lista_tabu_proporcional_a_instancia() -> None:
    base = ParametrosTS(
        tamanho_lista_tabu=None,
        divisor_lista_tabu=20,
        max_iter=1,
        max_iter_sem_melhoria=None,
        vizinhanca_n22=False,
        troca_flexivel=False,
    )
    assert [base.tamanho_para(j, c) for j, c in [(50, 115), (100, 253), (300, 705), (1000, 2305)]] == [8, 18, 50, 165]
    with pytest.raises(ValueError, match="exatamente um"):
        replace(base, tamanho_lista_tabu=8)


def test_busca_tabu_igual_ao_notebook(instancia: Instance) -> None:
    inst = instancia
    inicial = solucao_gulosa(inst)
    r = busca_tabu_de_solucao(inst, inicial, TS_V2, guardar_historico=True)
    y, X = inicial.como_listas()
    melhor_ref, historico_ref = ref.busca_tabu([y, X], inst, avaliacao(inicial, inst))
    assert r.custo == melhor_ref
    assert [h["melhor"] for h in r.historico] == historico_ref
    assert eh_viavel(r.solucao, inst) and avaliacao(r.solucao, inst) == r.custo


def test_busca_tabu_toy_8011(toy: Instance) -> None:
    assert busca_tabu(toy, TS_V2, gulosa, 0).custo == 8011


def test_busca_tabu_com_construtiva_igual_a_solucao_pronta(toy: Instance) -> None:
    a = busca_tabu(toy, TS_V2, gulosa, 0)
    b = busca_tabu_de_solucao(toy, solucao_gulosa(toy), TS_V2)
    assert a.custo == b.custo and a.custo_inicial == b.custo_inicial


@pytest.mark.parametrize(
    "mudancas",
    [{"vizinhanca_n22": True}, {"troca_flexivel": True}, {"relink": RelinkAberturas(periodo=5)}],
    ids=["n22", "n2flex", "relink"],
)
def test_variacoes_da_busca_tabu_dao_solucao_viavel(i50: Instance, mudancas: dict) -> None:
    p = replace(TS_V2, max_iter=None, max_iter_sem_melhoria=None, **mudancas)
    r = busca_tabu(i50, p, gulosa, 0, tempo_limite=1.5)
    assert r.viavel and eh_viavel(r.solucao, i50) and avaliacao(r.solucao, i50) == r.custo
    assert r.custo <= r.custo_inicial


def test_n22_nao_piora_a_toy_com_iteracoes(toy: Instance) -> None:
    # com a vizinhança maior, a Busca Tabu da toy ainda chega a uma solução viável e não pior que a inicial
    r = busca_tabu(toy, replace(TS_V2, vizinhanca_n22=True), gulosa, 0)
    assert r.viavel and r.custo <= r.custo_inicial
