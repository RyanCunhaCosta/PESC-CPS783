"""Modelo exato (MILP) na toy."""

from __future__ import annotations

from src.domain.feasibility import eh_viavel
from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.exact.milp import resolver_milp

OTIMO_TOY = 7932


def test_otimo_da_toy(toy: Instance) -> None:
    sol, _ = resolver_milp(toy)
    assert eh_viavel(sol, toy) and avaliacao(sol, toy) == OTIMO_TOY
