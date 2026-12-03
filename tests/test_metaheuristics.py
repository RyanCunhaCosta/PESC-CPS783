"""Busca Tabu e variantes do PSO."""

from __future__ import annotations

import pytest
import referencia_renan as ref

from src.domain.instance import Instance
from src.evaluation.solution.feasibility import eh_viavel
from src.evaluation.solution.milp import resolver_milp
from src.evaluation.solution.objective import avaliacao
from src.heuristics.constructive.greedy import solucao_gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.variants import VARIANTES_PSO
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.utils.instance_reader import carregar_instancia

OTIMO_TOY = 7932


def test_otimo_da_toy(toy: Instance) -> None:
    sol, _ = resolver_milp(toy)
    assert eh_viavel(sol, toy) and avaliacao(sol, toy) == OTIMO_TOY


@pytest.mark.parametrize("nome", ["toy", "I_50"])
def test_busca_tabu_igual_ao_notebook(nome: str) -> None:
    inst = carregar_instancia(nome)
    inicial = solucao_gulosa(inst)
    r = busca_tabu(inst, inicial, guardar_historico=True)
    y, X = inicial.como_listas()
    melhor_ref, historico_ref = ref.busca_tabu([y, X], inst, avaliacao(inicial, inst))
    assert r.custo == melhor_ref
    assert [h["melhor"] for h in r.historico] == historico_ref
    assert eh_viavel(r.solucao, inst) and avaliacao(r.solucao, inst) == r.custo


def test_busca_tabu_toy_8011(toy: Instance) -> None:
    assert busca_tabu(toy, solucao_gulosa(toy)).custo == 8011


@pytest.mark.parametrize(("sigla", "custo"), [("PSO-P", 7962), ("PSO-H", OTIMO_TOY)])
def test_pso_reproduz_notebook_na_toy(toy: Instance, sigla: str, custo: int) -> None:
    for semente in range(3):
        r = pso(toy, VARIANTES_PSO[sigla], semente=semente)
        assert r.viavel and r.custo == custo
        assert eh_viavel(r.solucao, toy) and avaliacao(r.solucao, toy) == r.custo


def test_pso_y_nao_atende_toda_a_demanda_da_toy(toy: Instance) -> None:
    # Na toy, com a ordem fixa de clientes, o decodificador sempre deixa demanda sem atender.
    r = pso(toy, VARIANTES_PSO["PSO-Y"], semente=0)
    assert not r.viavel


@pytest.mark.parametrize("sigla", list(VARIANTES_PSO))
def test_pso_com_limite_de_tempo(i50: Instance, sigla: str) -> None:
    from dataclasses import replace

    p = replace(VARIANTES_PSO[sigla], max_iter=None, max_sem_melhoria=None)
    r = pso(i50, p, semente=0, tempo_limite=1.0)
    assert r.tempo_total < 3.0
    assert r.viavel and eh_viavel(r.solucao, i50)
    assert r.custo <= r.custo_inicial
