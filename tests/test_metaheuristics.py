"""Busca Tabu e variantes do PSO."""

from __future__ import annotations

from dataclasses import replace

import pytest
import reference_renan as ref
from parametros_teste import TS_V2, pso_iteracoes, pso_por_tempo

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.exact.milp import resolver_milp
from src.heuristics.constructive import gulosa
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.relinking.parameters import RelinkAberturas
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import BuscaLocalGbest, Reinicio
from src.metaheuristics.tabu_search.algorithm import busca_tabu, busca_tabu_de_solucao
from src.utils.instance_reader import carregar_instancia

OTIMO_TOY = 7932

_pso = pso_iteracoes


PSO_POR_SIGLA = {
    "PSO-Y": _pso(usar_prioridade=False, busca_local=False),
    "PSO-P": _pso(usar_prioridade=True, busca_local=False),
    "PSO-H": _pso(usar_prioridade=True, busca_local=True),
}


def test_otimo_da_toy(toy: Instance) -> None:
    sol, _ = resolver_milp(toy)
    assert eh_viavel(sol, toy) and avaliacao(sol, toy) == OTIMO_TOY


@pytest.mark.parametrize("nome", ["toy", "I_50"])
def test_busca_tabu_igual_ao_notebook(nome: str) -> None:
    inst = carregar_instancia(nome)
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


@pytest.mark.parametrize(("sigla", "custo"), [("PSO-P", 7962), ("PSO-H", OTIMO_TOY)])
def test_pso_reproduz_notebook_na_toy(toy: Instance, sigla: str, custo: int) -> None:
    for semente in range(3):
        r = pso(toy, PSO_POR_SIGLA[sigla], gulosa, semente)
        assert r.viavel and r.custo == custo
        assert eh_viavel(r.solucao, toy) and avaliacao(r.solucao, toy) == r.custo


def test_pso_y_nao_atende_toda_a_demanda_da_toy(toy: Instance) -> None:
    # Na toy, com a ordem fixa de clientes, o decodificador sempre deixa demanda sem atender.
    r = pso(toy, PSO_POR_SIGLA["PSO-Y"], gulosa, 0)
    assert not r.viavel


@pytest.mark.parametrize("sigla", list(PSO_POR_SIGLA))
def test_pso_com_limite_de_tempo(i50: Instance, sigla: str) -> None:
    p = replace(PSO_POR_SIGLA[sigla], max_iter=None, max_sem_melhoria=None)
    r = pso(i50, p, gulosa, 0, tempo_limite=1.0)
    assert r.tempo_total < 3.0
    assert r.viavel and eh_viavel(r.solucao, i50)
    assert r.custo <= r.custo_inicial


# ---------------------------------------------------------------------------
# Funcionalidades das variantes (inércia, binário, reinício, relink, fechamento, N2_2)
# ---------------------------------------------------------------------------

PSO_YPL = PSO_POR_SIGLA["PSO-H"]


DIN, COD = PSO_POR_SIGLA["PSO-H"].dinamica, PSO_POR_SIGLA["PSO-H"].codificacao


@pytest.mark.parametrize(
    "mudancas",
    [
        {"dinamica": replace(DIN, forma_inercia="exp")},
        {"dinamica": replace(DIN, forma_inercia="quad")},
        {"dinamica": replace(DIN, forma_inercia="adapt", w_inicial=1.0, w_final=0.0)},
        {"dinamica": replace(DIN, c1=1.5, c1_final=1.2, c2=1.5, c2_final=1.8)},
        {"codificacao": replace(COD, abertura_por_velocidade=True)},
        {"reinicio": Reinicio(limite=20, fracao=0.4)},
        {"relink": RelinkAberturas(periodo=5)},
        {"busca_local": BuscaLocalGbest(passadas=5, fechamento=True)},
        {"codificacao": replace(COD, usar_prioridade=False, ordem_fixa="custo"), "busca_local": None},
    ],
    ids=["exp", "quad", "adapt", "coef_lin", "bin_vel", "restart", "relink", "close", "y_ord_cost"],
)
def test_variacoes_do_pso_dao_solucao_viavel(i50: Instance, mudancas: dict) -> None:
    r = pso(i50, pso_por_tempo(PSO_YPL, **mudancas), gulosa, 0, tempo_limite=1.5)
    assert r.viavel and eh_viavel(r.solucao, i50)
    assert avaliacao(r.solucao, i50) == r.custo and r.custo <= r.custo_inicial


def test_pso_binario_mantem_bits_na_abertura(i50: Instance) -> None:
    p = pso_por_tempo(PSO_YPL, codificacao=replace(COD, abertura_por_velocidade=True))
    r = pso(i50, p, gulosa, 0, tempo_limite=1.0, guardar_historico=True)
    assert r.viavel and r.iteracoes > 5


def test_reinicio_por_estagnacao_dispara_e_e_contado(i50: Instance) -> None:
    r = pso(i50, pso_por_tempo(PSO_YPL, reinicio=Reinicio(limite=10, fracao=0.4)), gulosa, 0, tempo_limite=1.5)
    assert r.extras["reinicios"] >= 1
    sem = pso(i50, pso_por_tempo(PSO_YPL), gulosa, 0, tempo_limite=0.5)
    assert "reinicios" not in sem.extras  # recurso desligado: a chave não aparece


def test_relink_do_pso_e_contado(i50: Instance) -> None:
    r = pso(i50, pso_por_tempo(PSO_YPL, relink=RelinkAberturas(periodo=5)), gulosa, 0, tempo_limite=1.5)
    assert r.extras["relinks_melhores"] >= 0 and r.viavel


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
