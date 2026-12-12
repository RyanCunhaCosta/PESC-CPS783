"""Inventário das variantes: fichas, alias, tabelas geradas, seleção por hipótese e diferença."""

from __future__ import annotations

import types
from pathlib import Path

import pytest

from src.experiments import catalog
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
    arquivo = RAIZ / "experiments" / "index.md"
    assert arquivo.read_text(encoding="utf-8") == documento_markdown(), "rode `uv run cflp-variants`"


def test_documento_lista_todas_as_variantes() -> None:
    texto = documento_markdown()
    assert all(f"`{nome}`" in texto for nome in NOMES)


def test_selecionar_por_hipotese_inclui_baselines() -> None:
    rodaveis, planejadas = selecionar_por_hipotese(["H3"])
    assert rodaveis == ["G-PSO-YPL-w_9to4_lin", "G-TS", "R-PSO-YPL-w_9to4_lin", "R-TS"]
    assert planejadas == []


@pytest.fixture
def com_planejada(monkeypatch: pytest.MonkeyPatch) -> str:
    """Registra uma variante falsa só planejada (hipótese H9, baseline G-PSO-YPL-w_9to4_lin) no catálogo."""
    nome = "G-PSO-YPL-w_9to4_lin-teste"
    modulo = types.ModuleType("src.experiments.variants.fake")
    modulo.__doc__ = """Variante falsa de teste.

Hipótese: H9 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: busca local estendida (campo novo a criar).
Autor: teste
Status: planejada (ainda não implementada)

Nocional
    x

Objetivo
    x

Configuração prevista
    - construtiva: `gulosa`.

Pendente
    - tudo.

Referências
    - x
"""
    modulo.NOME = nome  # type: ignore[attr-defined]
    modulo.IMPLEMENTADO = False  # type: ignore[attr-defined]
    monkeypatch.setitem(catalog.TODOS, nome, modulo)
    monkeypatch.setattr(catalog, "PLANEJADOS", [*catalog.PLANEJADOS, nome])
    return nome


def test_selecionar_por_hipotese_separa_planejadas(com_planejada: str) -> None:
    rodaveis, planejadas = selecionar_por_hipotese(["H9"])
    assert "G-PSO-YPL-w_9to4_lin-close" in rodaveis and "G-PSO-YPL-w_9to4_lin" in rodaveis
    assert planejadas == [com_planejada]


def test_hipotese_inexistente() -> None:
    with pytest.raises(KeyError, match="H99"):
        selecionar_por_hipotese(["H99"])


def test_diferenca_entre_implementadas() -> None:
    assert diferenca("G-PSO-YP-w_9to4_lin", "G-PSO-YPL-w_9to4_lin") == [
        ("busca_local.passadas", None, 5),
        ("busca_local.fechamento", None, False),
    ]
    assert diferenca("G-TS", "R-TS") == [("construtiva", "gulosa", "aleatoria")]


@pytest.mark.parametrize("nome", NOMES)
def test_variante_implementada_difere_do_baseline(nome: str) -> None:
    ficha = next(f for f in fichas() if f.nome == nome)
    baseline = next((f for f in fichas() if f.nome == ficha.baseline), None)
    if not ficha.implementado or baseline is None or not baseline.implementado:
        pytest.skip("só confere pares de variantes implementadas")
    assert diferenca(baseline.nome, nome), f"{nome} tem a mesma configuração que o baseline {baseline.nome}"


def test_relatorio_com_um_nome_usa_o_baseline() -> None:
    texto = relatorio_diferenca("R-TS")
    assert "A: G-TS" in texto and "B: R-TS" in texto
    assert "construtiva: 'gulosa' -> 'aleatoria'" in texto


def test_relatorio_de_planejada_mostra_a_configuracao_prevista(com_planejada: str) -> None:
    texto = relatorio_diferenca(com_planejada)
    assert "só planejada" in texto and "construtiva: `gulosa`" in texto


def test_relatorio_sem_baseline() -> None:
    with pytest.raises(KeyError, match="baseline"):
        relatorio_diferenca("G-TS")
    with pytest.raises(KeyError, match="desconhecida"):
        relatorio_diferenca("X-TS")


def test_cli_listar(capsys: pytest.CaptureFixture[str]) -> None:
    main(["run", "--list"])
    saida = capsys.readouterr().out
    assert all(nome in saida for nome in NOMES)
    assert "implementada" in saida


def test_cli_diferenca(capsys: pytest.CaptureFixture[str]) -> None:
    main(["diff", "G-TS", "R-TS"])
    assert "construtiva" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["diff", "G-TS", "R-TS", "R-TS"])
    with pytest.raises(SystemExit):
        main(["diff", "nao-existe"])


def test_cli_rodar_por_hipotese(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], com_planejada: str
) -> None:
    main(["run", "--hypothesis", "H9", "--instances", "I_50", "--seeds", "1", "--time-factor", "0.01",
          "--output", str(tmp_path)])
    saida = capsys.readouterr().out
    assert "puladas" in saida and com_planejada in saida
    gravadas = sorted(p.name for p in tmp_path.iterdir())
    assert gravadas == ["G-PSO-YPL-w_9to4_lin", "G-PSO-YPL-w_9to4_lin-close"]
