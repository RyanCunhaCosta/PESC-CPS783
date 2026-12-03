"""Leitura das instâncias, avaliação e verificador de viabilidade."""

from __future__ import annotations

import numpy as np
import pytest

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.evaluation.solution.feasibility import verificar_viabilidade
from src.evaluation.solution.objective import avaliacao
from src.utils.instance_reader import carregar_instancia, parse_instance_text
from src.utils.paths import INSTANCIAS_TRABALHO


def test_toy_lida_corretamente(toy: Instance) -> None:
    assert (toy.J, toy.I, toy.n_conflitos) == (4, 10, 3)
    assert toy.capacidades.tolist() == [95, 30, 30, 35]
    assert toy.custos_transporte[0].tolist() == [23, 70, 45, 65]
    # par (2, 5) do arquivo vira (1, 4) em base 0
    assert toy.conflitos[1] == {4} and toy.conflitos[4] == {1}
    assert toy.matriz_conflitos.sum() == 2 * toy.n_conflitos


@pytest.mark.parametrize("nome", INSTANCIAS_TRABALHO)
def test_instancias_do_trabalho(nome: str) -> None:
    inst = carregar_instancia(nome)
    assert inst.J == int(nome.split("_")[1])
    assert inst.custos_transporte.shape == (inst.I, inst.J)
    assert len(inst.pares_conflitantes_0based) == inst.n_conflitos


def test_validacao_da_instancia() -> None:
    texto = """Facilidades = 1; Clientes = 1; Capacidades = [5]; CustosFixos = [1]; Demandas = [9];
    CustosTransporte = [| 1 |]; Conflitos = 0; ParesConflitantes = [];"""
    with pytest.raises(ValueError, match="Capacidade total"):
        parse_instance_text(texto)


def test_verificador_aponta_cada_restricao(toy: Instance) -> None:
    sol = Solucao.vazia(toy)
    assert any("cliente 1" in e for e in verificar_viabilidade(sol, toy))
    sol.X[1, 0] = toy.demandas[1]
    sol.X[4, 0] = toy.demandas[4]  # clientes 2 e 5 conflitam
    erros = verificar_viabilidade(sol, toy)
    assert any("conflito: clientes 2 e 5" in e for e in erros)
    assert any("facilidade 1" in e for e in erros)  # carga numa facilidade fechada


def test_avaliacao(toy: Instance) -> None:
    sol = Solucao.vazia(toy)
    sol.y[0] = 1
    sol.X[0, 0] = 10
    assert avaliacao(sol, toy) == 600 + 10 * 23
    assert sol.demanda_nao_atendida(toy) == toy.demanda_total - 10
    assert np.array_equal(Solucao.de_listas(*sol.como_listas()).X, sol.X)
