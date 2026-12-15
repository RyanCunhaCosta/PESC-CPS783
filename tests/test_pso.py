"""PSO: dinâmica (inércia e coeficientes), reprodução do notebook e recursos opcionais."""

from __future__ import annotations

from dataclasses import replace

import pytest
from parametros_teste import DINAMICA, pso_iteracoes, pso_por_tempo

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import RelinkAberturas
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.dynamics import coeficientes, inercia
from src.metaheuristics.pso.parameters import BuscaLocalGbest, Dinamica, Reinicio


def _p(**mudancas) -> Dinamica:
    return replace(DINAMICA, **mudancas)


@pytest.mark.parametrize("forma", ["lin", "exp", "quad"])
def test_inercia_comeca_em_wi_e_termina_em_wf(forma: str) -> None:
    p = _p(forma_inercia=forma)
    assert inercia(p, 0.0) == pytest.approx(0.9) and inercia(p, 1.0) == pytest.approx(0.4)


def test_inercia_exp_cai_antes_e_quad_cai_depois_da_linear() -> None:
    meio = {f: inercia(_p(forma_inercia=f), 0.5) for f in ("lin", "exp", "quad")}
    assert meio["exp"] < meio["lin"] < meio["quad"]


def test_inercia_adaptativa_vai_de_wmin_a_wmax_com_a_taxa_de_sucesso() -> None:
    p = _p(forma_inercia="adapt", w_inicial=1.0, w_final=0.0)
    assert inercia(p, 0.3, taxa_sucesso=0.0) == pytest.approx(0.0)
    assert inercia(p, 0.3, taxa_sucesso=1.0) == pytest.approx(1.0)
    assert inercia(p, 0.9, taxa_sucesso=0.25) == pytest.approx(0.25)  # não depende do tempo


def test_forma_de_inercia_desconhecida() -> None:
    with pytest.raises(ValueError, match="forma_inercia"):
        _p(forma_inercia="xyz")


def test_coeficientes_variam_linearmente() -> None:
    p = _p(c1=1.5, c1_final=1.2, c2=1.5, c2_final=1.8)
    assert coeficientes(p, 0.0) == (1.5, 1.5)
    assert coeficientes(p, 1.0) == pytest.approx((1.2, 1.8))
    assert coeficientes(p, 0.5) == pytest.approx((1.35, 1.65))


_pso = pso_iteracoes


OTIMO_TOY = 7932  # ótimo da toy (test_exact.py)

PSO_POR_SIGLA = {
    "PSO-Y": _pso(usar_prioridade=False, busca_local=False),
    "PSO-YP": _pso(usar_prioridade=True, busca_local=False),
    "PSO-YPL": _pso(usar_prioridade=True, busca_local=True),
}


@pytest.mark.parametrize(("sigla", "custo"), [("PSO-YP", 7962), ("PSO-YPL", OTIMO_TOY)])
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


PSO_YPL = PSO_POR_SIGLA["PSO-YPL"]


DIN, COD = PSO_POR_SIGLA["PSO-YPL"].dinamica, PSO_POR_SIGLA["PSO-YPL"].codificacao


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
