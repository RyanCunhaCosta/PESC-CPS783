"""Heurísticas construtivas."""

from __future__ import annotations

import numpy as np

from src.domain.instance import Instance
from src.evaluation.solution.feasibility import eh_viavel
from src.evaluation.solution.objective import avaliacao
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.constructive.randomized import solucao_aleatoria_viavel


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
