"""Rodadas, registro em disco e tabela-resumo."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.evaluation.campaign.catalog import METAHEURISTICAS, parametros_do_experimento
from src.evaluation.campaign.run_records import carregar_rodadas
from src.evaluation.campaign.runner import executar_rodada, rodadas_pendentes
from src.evaluation.campaign.summary_table import tabela_markdown, tabela_resumo


def test_rodadas_gravadas_e_tabela(tmp_path: Path) -> None:
    for mh in METAHEURISTICAS:
        for semente in range(2):
            registro = executar_rodada("I_50", mh, semente, fator_tempo=0.01, diretorio=tmp_path)
            assert registro.viavel, registro.violacoes
            assert registro.mh == mh and registro.parametros == parametros_do_experimento(mh)
    assert rodadas_pendentes(["I_50"], list(METAHEURISTICAS), range(2), tmp_path) == []

    tabela = tabela_resumo(carregar_rodadas(tmp_path))
    assert tabela["MH"].tolist() == list(METAHEURISTICAS)
    assert (tabela["Best"] <= tabela["Max"]).all()
    assert (tabela["Best"] <= tabela["BIni"]).all()
    assert "| I_50 | G-TS |" in tabela_markdown(tabela)


def test_tabela_calcula_metricas_do_enunciado() -> None:
    rodadas = pd.DataFrame(
        {
            "instancia": ["I_50"] * 3,
            "mh": ["G-TS"] * 3,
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
    from src.evaluation.campaign.cli import main

    runs, tabelas = tmp_path / "runs", tmp_path / "tabelas"
    main(
        [
            "run",
            "--instances",
            "I_50",
            "--variants",
            "G-TS",
            "--seeds",
            "1",
            "--time-factor",
            "0.01",
            "--output",
            str(runs),
        ]
    )
    main(["table", "--runs", str(runs), "--output", str(tabelas)])
    assert (tabelas / "summary.csv").exists() and (tabelas / "summary.md").exists()
    assert "| I_50 | G-TS |" in capsys.readouterr().out


def test_pastas_com_underscore_nao_entram_na_tabela(tmp_path: Path) -> None:
    # rodadas substituídas ficam em runs/_replaced/<data>/<MH>/<instância>/ e não podem ser lidas
    antigo = tmp_path / "_replaced" / "2026-12-02" / "PSO-H" / "I_600"
    antigo.mkdir(parents=True)
    (antigo / "seed_00.json").write_text("{}", encoding="utf-8")
    sem_nome = tmp_path / "_replaced" / "PSO-H"
    sem_nome.mkdir(parents=True)
    (sem_nome / "seed_00.json").write_text("{}", encoding="utf-8")
    assert carregar_rodadas(tmp_path).empty


def test_rodar_em_paralelo_mostra_todas_as_rodadas(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from src.evaluation.campaign.cli import main

    main(["run", "--instances", "I_50", "--variants", "G-TS", "R-TS", "--seeds", "1", "--time-factor", "0.01",
          "--processes", "2", "--output", str(tmp_path)])
    saida = capsys.readouterr().out
    assert "[1/2]" in saida and "[2/2]" in saida
    assert len(list(tmp_path.glob("*/I_50/seed_00.json"))) == 2


def test_distribuir_vagas_mantem_quem_continua_e_libera_quem_terminou() -> None:
    from src.evaluation.campaign.cli import distribuir_vagas

    a, b, c, d = ("I_50", "G-TS", 0), ("I_50", "G-TS", 1), ("I_50", "G-TS", 2), ("I_50", "G-TS", 3)
    vagas: dict[tuple[str, str, int], int] = {}
    distribuir_vagas(vagas, [a, b], 2)
    assert sorted(vagas.values()) == [0, 1]
    vaga_de_b = vagas[b]
    distribuir_vagas(vagas, [b, c], 2)  # a terminou, c começou: b mantém a vaga
    assert a not in vagas and vagas[b] == vaga_de_b and vagas[c] != vaga_de_b
    distribuir_vagas(vagas, [b, c, d], 2)  # sem vaga livre, d espera
    assert d not in vagas and len(vagas) == 2
