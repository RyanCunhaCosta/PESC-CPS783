"""Toda variante reproduz exatamente a referência gravada antes da reestruturação (ver ``tests/golden/golden.py``)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).with_name("golden")))

from golden import casos, chave, rodar  # noqa: E402

REFERENCIA = json.loads(Path(__file__).with_name("golden").joinpath("referencia.json").read_text(encoding="utf-8"))
CASOS = list(casos())


def test_referencia_cobre_todos_os_casos():
    assert sorted(chave(*c) for c in CASOS) == sorted(REFERENCIA)


@pytest.mark.slow
@pytest.mark.parametrize("caso", CASOS, ids=[chave(*c) for c in CASOS])
def test_variante_reproduz_a_referencia(caso):
    assert rodar(*caso) == REFERENCIA[chave(*caso)]
