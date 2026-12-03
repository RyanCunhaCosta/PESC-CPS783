"""Rodadas, registro em disco e tabela-resumo."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.evaluation.experiments.catalog import METAHEURISTICAS
from src.evaluation.experiments.run_records import carregar_rodadas
from src.evaluation.experiments.runner import executar_rodada, rodadas_pendentes
from src.evaluation.experiments.summary_table import tabela_markdown, tabela_resumo


def test_rodadas_gravadas_e_tabela(tmp_path: Path) -> None:
    for mh in METAHEURISTICAS:
        for semente in range(2):
            registro = executar_rodada("I_50", mh, semente, fator_tempo=0.01, diretorio=tmp_path)
            assert registro.viavel, registro.violacoes
    assert rodadas_pendentes(["I_50"], list(METAHEURISTICAS), range(2), tmp_path) == []

    tabela = tabela_resumo(carregar_rodadas(tmp_path))
    assert tabela["MH"].tolist() == list(METAHEURISTICAS)
    assert (tabela["Best"] <= tabela["Max"]).all()
    assert (tabela["Best"] <= tabela["BIni"]).all()
    assert "| I_50 | TS |" in tabela_markdown(tabela)


def test_tabela_calcula_metricas_do_enunciado() -> None:
    rodadas = pd.DataFrame(
        {
            "instancia": ["I_50"] * 3,
            "mh": ["TS"] * 3,
            "viavel": [True] * 3,
            "custo_inicial": [1600, 1524, 1700],
            "custo": [1466, 1500, 1530],
            "tempo_ate_melhor": [1.0, 2.0, 3.0],
        }
    )
    linha = tabela_resumo(rodadas).iloc[0]
    assert linha["BIni"] == 1524 and linha["Best"] == 1466 and linha["Max"] == 1530
    assert linha["Gap"] == pytest.approx(100 * (1524 - 1466) / 1466)
    assert linha["Avg"] == pytest.approx(1498.6667, abs=1e-3)
    assert linha["AvgT"] == pytest.approx(2.0)


def test_linha_de_comando(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from src.evaluation.experiments.cli import main

    runs, tabelas = tmp_path / "runs", tmp_path / "tabelas"
    main(
        [
            "rodar",
            "--instancias",
            "I_50",
            "--mh",
            "TS",
            "--sementes",
            "1",
            "--fator-tempo",
            "0.01",
            "--saida",
            str(runs),
        ]
    )
    main(["tabela", "--rodadas", str(runs), "--saida", str(tabelas)])
    assert (tabelas / "resumo.csv").exists() and (tabelas / "resumo.md").exists()
    assert "| I_50 | TS |" in capsys.readouterr().out
