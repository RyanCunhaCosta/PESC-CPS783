"""Linha de comando dos experimentos: ``rodar`` (executa as rodadas) e ``tabela`` (resume).

Depois de ``uv sync``, os comandos ficam disponíveis como ``cflp-rodar`` e
``cflp-tabela`` (registrados em ``[project.scripts]`` no ``pyproject.toml``).
Sem instalar o pacote, use ``python -m src.evaluation.experiments rodar ...`` a partir da raiz do
repositório.

Exemplos::

    # tudo: 13 instâncias × 4 metaheurísticas × 10 sementes, J segundos por rodada
    uv run cflp-rodar --processos 6

    # teste rápido: I_50, Busca Tabu e PSO-H, 2 sementes, 10% do tempo
    uv run cflp-rodar --instancias I_50 --mh TS PSO-H --sementes 2 --fator-tempo 0.1

    # tabela-resumo em data/outputs/tables/
    uv run cflp-tabela

Rodadas que já têm arquivo gravado são puladas, então ``rodar`` pode ser
interrompido e retomado; para refazer uma rodada, apague o arquivo dela.
Rodadas em paralelo dividem CPU e memória e a parada é por tempo, então use o
mesmo número de processos para todas as metaheurísticas comparadas.
"""

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from src.evaluation.experiments.catalog import METAHEURISTICAS
from src.evaluation.experiments.run_records import RegistroRodada, carregar_rodadas
from src.evaluation.experiments.runner import executar_rodada, rodadas_pendentes
from src.evaluation.experiments.summary_table import tabela_markdown, tabela_resumo
from src.utils.paths import DIR_RODADAS, DIR_TABELAS, INSTANCIAS_TRABALHO


def _parser_rodar(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """Argumentos do comando ``rodar``."""
    parser.add_argument(
        "--instancias", nargs="+", default=INSTANCIAS_TRABALHO, help="nomes das instâncias (padrão: as 13 do trabalho)"
    )
    parser.add_argument(
        "--mh", nargs="+", default=METAHEURISTICAS, choices=METAHEURISTICAS, help="metaheurísticas (padrão: todas)"
    )
    parser.add_argument("--sementes", type=int, default=10, help="rodadas por MH, com sementes 0..n-1 (padrão: 10)")
    parser.add_argument(
        "--fator-tempo", type=float, default=1.0, help="multiplica o limite de J segundos (padrão: 1.0)"
    )
    parser.add_argument("--processos", type=int, default=1, help="rodadas em paralelo (padrão: 1)")
    parser.add_argument("--saida", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    return parser


def _parser_tabela(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """Argumentos do comando ``tabela``."""
    parser.add_argument("--rodadas", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    parser.add_argument("--saida", type=Path, default=DIR_TABELAS, help="pasta das tabelas")
    return parser


def _relatar(feitas: int, total: int, inicio: float, rodada: tuple[str, str, int], registro: RegistroRodada) -> None:
    """Mostra uma linha de progresso depois de cada rodada."""
    inst, mh, semente = rodada
    status = "ok" if registro.viavel else "INVIÁVEL"
    print(
        f"[{feitas}/{total}] {inst} {mh} semente {semente}: {registro.custo} ({status}) "
        f"- {time.perf_counter() - inicio:.0f} s decorridos",
        flush=True,
    )


def executar_rodar(args: argparse.Namespace) -> None:
    """Executa as rodadas pendentes e mostra o progresso."""
    pendentes = rodadas_pendentes(args.instancias, args.mh, range(args.sementes), args.saida)
    total = len(pendentes)
    print(f"{total} rodada(s) pendente(s) em {args.saida}")
    inicio = time.perf_counter()

    if args.processos <= 1:
        for feitas, (inst, mh, s) in enumerate(pendentes, 1):
            registro = executar_rodada(inst, mh, s, args.fator_tempo, args.saida)
            _relatar(feitas, total, inicio, (inst, mh, s), registro)
        return

    # em paralelo: cada rodada vira uma tarefa; os resultados chegam na ordem em que terminam
    with ProcessPoolExecutor(max_workers=args.processos) as executor:
        rodada_da_tarefa = {}
        for inst, mh, s in pendentes:
            tarefa = executor.submit(executar_rodada, inst, mh, s, args.fator_tempo, args.saida)
            rodada_da_tarefa[tarefa] = (inst, mh, s)
        for feitas, tarefa in enumerate(as_completed(rodada_da_tarefa), 1):
            _relatar(feitas, total, inicio, rodada_da_tarefa[tarefa], tarefa.result())


def executar_tabela(args: argparse.Namespace) -> None:
    """Calcula a tabela-resumo, grava ``resumo.csv`` e ``resumo.md`` e a mostra."""
    tabela = tabela_resumo(carregar_rodadas(args.rodadas))
    if tabela.empty:
        print(f"Nenhuma rodada encontrada em {args.rodadas}.")
        return
    args.saida.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(args.saida / "resumo.csv", index=False)
    markdown = tabela_markdown(tabela)
    (args.saida / "resumo.md").write_text(markdown + "\n", encoding="utf-8")
    print(markdown)
    print(f"\nGravado em {args.saida}")


def rodar(argv: list[str] | None = None) -> None:
    """Ponto de entrada do comando ``cflp-rodar``."""
    parser = _parser_rodar(argparse.ArgumentParser(prog="cflp-rodar", description="Executa as rodadas do trabalho."))
    executar_rodar(parser.parse_args(argv))


def tabela(argv: list[str] | None = None) -> None:
    """Ponto de entrada do comando ``cflp-tabela``."""
    parser = _parser_tabela(argparse.ArgumentParser(prog="cflp-tabela", description="Gera a tabela-resumo."))
    executar_tabela(parser.parse_args(argv))


def main(argv: list[str] | None = None) -> None:
    """Ponto de entrada de ``python -m src.evaluation.experiments {rodar,tabela}``."""
    parser = argparse.ArgumentParser(
        prog="python -m src.evaluation.experiments",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    _parser_rodar(sub.add_parser("rodar", help="executa as rodadas"))
    _parser_tabela(sub.add_parser("tabela", help="gera a tabela-resumo"))
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if args.comando == "rodar":
        executar_rodar(args)
    else:
        executar_tabela(args)
