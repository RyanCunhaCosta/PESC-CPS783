"""Rodadas, registro em disco, migração, tabela-resumo e visualizador."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from src.experiments.catalog import VARIANTES, parametros_da_variante
from src.experiments.cli import main
from src.experiments.progress import distribuir_vagas
from src.experiments.run_records import VERSAO_REGISTRO, carregar_rodadas
from src.experiments.runner import executar_rodada, rodadas_pendentes
from src.reporting.summary_table import tabela_markdown, tabela_resumo
from src.reporting.viewer.build import cortar
from src.utils.paths import DIR_RODADAS
from tools.migrate_run_records import migrar_registro


def test_cortar_usa_a_ultima_melhoria_ate_o_instante() -> None:
    melhorias = [[0, 0.0, 100], [5, 2.0, 90], [9, 5.5, 80], [20, 10.2, 70]]
    assert cortar(melhorias, 10.0) == [100, 90, 90, 90, 90, 80, 80, 80, 80, 70]


def test_cortar_antes_da_primeira_melhoria() -> None:
    assert cortar([[0, 3.0, 50]], 10.0) == [50] * 10


@pytest.mark.slow
def test_rodadas_gravadas_e_tabela(tmp_path: Path) -> None:
    for variante in VARIANTES:
        for semente in range(2):
            registro = executar_rodada("I_50", variante, semente, fator_tempo=0.01, diretorio=tmp_path)
            assert registro.viavel, registro.violacoes
            assert registro.variante == variante and registro.parametros == parametros_da_variante(variante)
    assert rodadas_pendentes(["I_50"], list(VARIANTES), range(2), tmp_path) == []

    tabela = tabela_resumo(carregar_rodadas(tmp_path))
    assert tabela["MH"].tolist() == list(VARIANTES)
    assert (tabela["Best"] <= tabela["Max"]).all()
    assert (tabela["Best"] <= tabela["BIni"]).all()
    assert "| I_50 | G-TS |" in tabela_markdown(tabela)


def test_tabela_calcula_metricas_do_enunciado() -> None:
    rodadas = pd.DataFrame(
        {
            "instancia": ["I_50"] * 3,
            "variante": ["G-TS"] * 3,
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
    main(["run", "--instances", "I_50", "--variants", "G-TS", "R-TS", "--seeds", "1", "--time-factor", "0.01",
          "--processes", "2", "--output", str(tmp_path)])
    saida = capsys.readouterr().out
    assert "[1/2]" in saida and "[2/2]" in saida
    assert len(list(tmp_path.glob("*/I_50/seed_00.json"))) == 2


def test_distribuir_vagas_mantem_quem_continua_e_libera_quem_terminou() -> None:
    a, b, c, d = ("I_50", "G-TS", 0), ("I_50", "G-TS", 1), ("I_50", "G-TS", 2), ("I_50", "G-TS", 3)
    vagas: dict[tuple[str, str, int], int] = {}
    distribuir_vagas(vagas, [a, b], 2)
    assert sorted(vagas.values()) == [0, 1]
    vaga_de_b = vagas[b]
    distribuir_vagas(vagas, [b, c], 2)  # a terminou, c começou: b mantém a vaga
    assert a not in vagas and vagas[b] == vaga_de_b and vagas[c] != vaga_de_b
    distribuir_vagas(vagas, [b, c, d], 2)  # sem vaga livre, d espera
    assert d not in vagas and len(vagas) == 2


@pytest.mark.slow
def test_registros_gravados_estao_no_formato_atual() -> None:
    """Os JSONs da campanha (migrados por ``tools/migrate_run_records.py``) batem com os parâmetros das variantes."""
    arquivos = sorted(DIR_RODADAS.glob("[!_]*/*/seed_*.json"))
    if not arquivos:
        pytest.skip("sem rodadas gravadas")
    for arquivo in arquivos:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        assert dados["versao_registro"] == VERSAO_REGISTRO, arquivo
        assert dados["parametros"] == parametros_da_variante(dados["variante"]), arquivo


def test_migracao_e_idempotente() -> None:
    plano = {
        "mh": "G-TS", "instancia": "I_50", "semente": 0,
        "parametros": {
            "tamanho_lista_tabu": None, "divisor_lista_tabu": 8, "max_iter": None, "max_iter_sem_melhoria": None,
            "vizinhanca_n22": False, "troca_flexivel": False, "relink_periodo": None, "relink_elites": 5,
            "relink_pontos": 10,
        },
    }
    migrado = migrar_registro(plano)
    assert migrado["variante"] == "G-TS" and "mh" not in migrado and migrado["versao_registro"] == 2
    assert migrado["parametros"]["relink"] is None and migrado["parametros"]["path_relinking"] is None
    assert migrar_registro(migrado) == migrado
