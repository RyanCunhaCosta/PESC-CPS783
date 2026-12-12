"""Construtivas: gulosa, gulosa com desempate, por demanda e aleatória."""

from __future__ import annotations

import numpy as np
import pytest

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.heuristics.constructive import demanda, gulosa, gulosa_desempate
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.constructive.randomized import solucao_aleatoria_viavel
from src.utils.instance_reader import carregar_instancia


@pytest.mark.parametrize("nome", ["toy", "I_50", "I_300"])
def test_construtiva_demanda_e_viavel_e_deterministica(nome: str) -> None:
    inst = carregar_instancia(nome)
    a, b = demanda(inst, 0), demanda(inst, 99)
    assert eh_viavel(a, inst) and avaliacao(a, inst) == avaliacao(b, inst)


def test_demanda_atende_o_maior_cliente_na_primeira_facilidade_aberta(toy: Instance) -> None:
    sol = demanda(toy, 0)
    maior = int(np.argmax(toy.demandas))
    primeira = int(np.argsort(toy.razao_custo_capacidade, kind="stable")[0])
    assert sol.X[maior, primeira] > 0


def test_gulosa_desempate_e_viavel_reprodutivel_e_diversa(i50: Instance) -> None:
    inst = i50
    custos = [avaliacao(gulosa_desempate(inst, s), inst) for s in range(6)]
    assert all(eh_viavel(gulosa_desempate(inst, s), inst) for s in range(3))
    assert custos[2] == avaliacao(gulosa_desempate(inst, 2), inst)           # mesma semente, mesma solução
    assert len(set(custos)) > 1                                              # sementes diferentes, soluções diferentes
    base = avaliacao(gulosa(inst, 0), inst)
    assert all(abs(c - base) / base < 0.05 for c in custos)                  # qualidade da mesma ordem da gulosa


def test_gulosa_desempate_sem_empates_relevantes_igual_a_gulosa(toy: Instance) -> None:
    assert avaliacao(gulosa_desempate(toy, 7), toy) == avaliacao(gulosa(toy, 0), toy)


def test_gulosa_na_toy(toy: Instance) -> None:
    sol = solucao_gulosa(toy)
    assert eh_viavel(sol, toy)
    assert avaliacao(sol, toy) == 9175  # valor do notebook do Ryan, com os conflitos em base 0


def test_gulosa_na_i50(i50: Instance) -> None:
    assert eh_viavel(solucao_gulosa(i50), i50)


def test_aleatoria_viavel_e_reprodutivel(i50: Instance) -> None:
    a = solucao_aleatoria_viavel(i50, np.random.default_rng(7))
    b = solucao_aleatoria_viavel(i50, np.random.default_rng(7))
    assert eh_viavel(a, i50)
    assert np.array_equal(a.X, b.X)
