"""Ordem das camadas de ``src/``: cada pacote só importa os das camadas abaixo dele.

    domain ← utils ← heuristics, exact ← metaheuristics ← experiments ← reporting

A exceção é a linha de comando (``src/experiments/cli.py``), que é a porta de entrada de tudo e por isso também usa
``reporting`` (tabela-resumo e visualizador).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from src.utils.paths import RAIZ

CAMADA = {"domain": 0, "utils": 1, "heuristics": 2, "exact": 2, "metaheuristics": 3, "experiments": 4, "reporting": 5}
PONTOS_DE_ENTRADA = {Path("experiments/cli.py")}
SRC = RAIZ / "src"
MODULOS = sorted(p for p in SRC.rglob("*.py") if len(p.relative_to(SRC).parts) > 1)


def _pacotes_importados(arquivo: Path) -> set[str]:
    """Pacotes de ``src`` (primeiro nível) importados por um arquivo."""
    pacotes = set()
    for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
        nomes = [no.module] if isinstance(no, ast.ImportFrom) and no.module else []
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        pacotes |= {n.split(".")[1] for n in nomes if n.startswith("src.") and n.count(".") >= 1}
    return pacotes


def test_todo_pacote_tem_camada() -> None:
    assert {p.relative_to(SRC).parts[0] for p in MODULOS} == set(CAMADA)


@pytest.mark.parametrize("arquivo", MODULOS, ids=lambda p: p.relative_to(SRC).as_posix())
def test_importa_so_camadas_de_baixo(arquivo: Path) -> None:
    relativo = arquivo.relative_to(SRC)
    if relativo in PONTOS_DE_ENTRADA:
        return
    pacote = relativo.parts[0]
    acima = {p for p in _pacotes_importados(arquivo) if p != pacote and CAMADA[p] >= CAMADA[pacote]}
    assert not acima, f"{relativo} ({pacote}) importa {sorted(acima)}, que não estão abaixo dele"
