"""Inventário das variantes (fichas, alias, índice, hipótese, diferença) e linha de comando."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.experiments.cli import main
from src.experiments.variant_info import (
    campos_do_nome,
    diferenca,
    documento_markdown,
    fichas,
    montar_nome,
    relatorio_diferenca,
    selecionar_por_hipotese,
)
from src.utils.paths import RAIZ

NOMES = [f.nome for f in fichas()]


@pytest.mark.parametrize("nome", NOMES)
def test_nome_ida_e_volta(nome: str) -> None:
    assert montar_nome(**campos_do_nome(nome)) == nome


def test_aliases_exemplos_e_unicos() -> None:
    por_nome = {f.nome: f.alias for f in fichas()}
    assert por_nome["G-TS"] == "TS"
    assert por_nome["R-TS"] == "TS(R)"
    assert por_nome["D-PSO-YPL-w_9to4_lin"] == "PSO-YPL(D)"
    assert por_nome["G-PSO-YPL-w_9to4_lin"] == "PSO-YPL"
    assert por_nome["G-PSO-YPL-w_7_const"] == "PSO-YPL(7_const)"
    assert por_nome["G-PSO-Y-w_9to4_lin-ord_cost"] == "PSO-Y(ord_cost)"
    assert por_nome["G-PSO-YPL-w_adapt-close-restart"] == "PSO-YPL(adapt+close+restart)"
    assert len(set(por_nome.values())) == len(por_nome)


def test_documento_gerado_esta_atualizado() -> None:
    arquivo = RAIZ / "docs" / "experiments" / "index.md"
    assert arquivo.read_text(encoding="utf-8") == documento_markdown(), "rode `uv run cflp-variants`"


def test_documento_lista_todas_as_variantes() -> None:
    texto = documento_markdown()
    assert all(f"`{nome}`" in texto for nome in NOMES)


def test_selecionar_por_hipotese_inclui_baselines() -> None:
    assert selecionar_por_hipotese(["H3"]) == ["G-PSO-YPL-w_9to4_lin", "G-TS", "R-PSO-YPL-w_9to4_lin", "R-TS"]


def test_hipotese_inexistente() -> None:
    with pytest.raises(KeyError, match="H99"):
        selecionar_por_hipotese(["H99"])


def test_diferenca_entre_variantes() -> None:
    assert diferenca("G-PSO-YP-w_9to4_lin", "G-PSO-YPL-w_9to4_lin") == [
        ("busca_local.passadas", None, 5),
        ("busca_local.fechamento", None, False),
    ]
    assert diferenca("G-TS", "R-TS") == [("construtiva", "gulosa", "aleatoria")]


@pytest.mark.parametrize("nome", NOMES)
def test_variante_difere_do_baseline(nome: str) -> None:
    ficha = next(f for f in fichas() if f.nome == nome)
    if ficha.baseline is None:
        pytest.skip("variante sem baseline")
    assert diferenca(ficha.baseline, nome), f"{nome} tem a mesma configuração que o baseline {ficha.baseline}"


def test_relatorio_com_um_nome_usa_o_baseline() -> None:
    texto = relatorio_diferenca("R-TS")
    assert "A: G-TS" in texto and "B: R-TS" in texto
    assert "construtiva: 'gulosa' -> 'aleatoria'" in texto


def test_relatorio_sem_baseline() -> None:
    with pytest.raises(KeyError, match="baseline"):
        relatorio_diferenca("G-TS")
    with pytest.raises(KeyError, match="desconhecida"):
        relatorio_diferenca("X-TS")


@pytest.mark.parametrize("argv", [["variants", "--list"], ["run", "--list"]], ids=["variants", "run"])
def test_cli_listar(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    main(argv)
    saida = capsys.readouterr().out
    assert all(nome in saida for nome in NOMES)
    assert "H9" in saida and "baseline" in saida


def test_cli_diferenca(capsys: pytest.CaptureFixture[str]) -> None:
    main(["diff", "G-TS", "R-TS"])
    assert "construtiva" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["diff", "G-TS", "R-TS", "R-TS"])
    with pytest.raises(SystemExit):
        main(["diff", "nao-existe"])


def test_cli_rodar_por_hipotese(tmp_path: Path) -> None:
    main(
        [
            "run",
            "--hypothesis",
            "H9",
            "--instances",
            "I_50",
            "--seeds",
            "1",
            "--time-factor",
            "0.01",
            "--output",
            str(tmp_path),
        ]
    )
    gravadas = sorted(p.name for p in tmp_path.iterdir())
    assert gravadas == ["G-PSO-YPL-w_9to4_lin", "G-PSO-YPL-w_9to4_lin-close"]
