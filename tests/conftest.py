"""Instâncias compartilhadas pelos testes."""

from __future__ import annotations

import pytest

from src.domain.instance import Instance
from src.utils.instance_reader import carregar_instancia


@pytest.fixture(scope="session")
def toy() -> Instance:
    """Instância de exemplo do enunciado (4 facilidades, 10 clientes, ótimo 7932)."""
    return carregar_instancia("toy")


@pytest.fixture(scope="session")
def i50() -> Instance:
    """Menor instância do trabalho (50 facilidades, 115 clientes)."""
    return carregar_instancia("I_50")


@pytest.fixture(scope="session", params=["toy", "I_50"])
def instancia(request: pytest.FixtureRequest) -> Instance:
    """A toy e a I_50: um teste que pede esta fixture roda nas duas."""
    return carregar_instancia(request.param)
