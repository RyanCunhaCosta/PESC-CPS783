"""Linha de comando: ``run``, ``table``, ``variants``, ``diff`` e ``viewer``.

Depois de ``uv sync``, os comandos ficam disponíveis como ``cflp-run``, ``cflp-table``, ``cflp-variants``,
``cflp-diff`` e ``cflp-viewer`` (registrados em ``[project.scripts]`` no ``pyproject.toml``). Sem instalar o pacote,
use ``python -m src.experiments run ...`` a partir da raiz do repositório.

Exemplos::

    # tudo: 13 instâncias × todas as variantes × 10 sementes, J segundos por rodada
    uv run cflp-run --processes 6

    # teste rápido: I_50, duas variantes, 2 sementes, 10% do tempo
    uv run cflp-run --instances I_50 --variants G-TS G-PSO-YPL-w_9to4_lin --seeds 2 --time-factor 0.1

    # roda as variantes de uma hipótese, mais os baselines delas
    uv run cflp-run --hypothesis H9 --instances I_50 I_300 I_1000 --seeds 5

    # tabela-resumo em data/outputs/tables/
    uv run cflp-table

    # lista as variantes (nome, hipótese, baseline); sem --list, gera experiments/index.md
    uv run cflp-variants --list

    # o que muda entre duas configurações (com um nome só, compara com o baseline declarado)
    uv run cflp-diff G-PSO-YP-w_9to4_lin G-PSO-YPL-w_9to4_lin

    # página com o corte do tempo (data/outputs/viewer.html), aberta no navegador
    uv run cflp-viewer

Rodadas que já têm arquivo gravado são puladas, então ``run`` pode ser interrompido e retomado; para refazer uma
rodada, apague o arquivo dela. Rodadas em paralelo dividem CPU e memória e a parada é por tempo, então use o mesmo
número de processos para todas as variantes comparadas. O progresso é descrito em ``progress.py``.
"""

import argparse
import sys
import webbrowser
from collections.abc import Callable
from pathlib import Path

from src.experiments.catalog import VARIANTES
from src.experiments.progress import executar_pendentes
from src.experiments.run_records import carregar_rodadas
from src.experiments.runner import rodadas_pendentes
from src.experiments.variant_info import documento_markdown, fichas, relatorio_diferenca, selecionar_por_hipotese
from src.reporting.summary_table import tabela_markdown, tabela_resumo
from src.reporting.viewer.build import SELECAO_INICIAL, gerar
from src.utils.paths import DIR_RODADAS, DIR_TABELAS, INSTANCIAS_TRABALHO, RAIZ

ARQUIVO_VARIANTES = RAIZ / "experiments" / "index.md"


# ---------------------------------------------------------------------------
# Comandos
# ---------------------------------------------------------------------------


def listar() -> None:
    """Mostra uma linha por variante: nome, hipótese e baseline."""
    todas = fichas()
    largura = max(len(f.nome) for f in todas)
    print(f"{'nome':<{largura}}  {'hipótese':<8}  baseline")
    for f in todas:
        print(f"{f.nome:<{largura}}  {f.hipotese or 'base':<8}  {f.baseline or 'n/a'}")


def rodar(args: argparse.Namespace) -> None:
    """Executa as rodadas pendentes e mostra o progresso."""
    if args.list:
        listar()
        return
    if args.hypothesis:
        variantes = selecionar_por_hipotese(args.hypothesis)
    else:
        variantes = list(args.variants) if args.variants else list(VARIANTES)
    pendentes = rodadas_pendentes(args.instances, variantes, range(args.seeds), args.output)
    print(f"{len(pendentes)} rodada(s) pendente(s) em {args.output}")
    if pendentes:
        executar_pendentes(pendentes, args.time_factor, args.output, args.processes)


def tabela(args: argparse.Namespace) -> None:
    """Calcula a tabela-resumo, grava ``summary.csv`` e ``summary.md`` e a mostra."""
    resumo = tabela_resumo(carregar_rodadas(args.runs))
    if resumo.empty:
        print(f"Nenhuma rodada encontrada em {args.runs}.")
        return
    args.output.mkdir(parents=True, exist_ok=True)
    resumo.to_csv(args.output / "summary.csv", index=False)
    markdown = tabela_markdown(resumo)
    (args.output / "summary.md").write_text(markdown + "\n", encoding="utf-8")
    print(markdown)
    print(f"\nGravado em {args.output}")


def variantes(args: argparse.Namespace) -> None:
    """Lista as variantes (``--list``) ou gera ``experiments/index.md`` a partir de ``src/experiments/variants/``."""
    if args.list:
        listar()
        return
    ARQUIVO_VARIANTES.write_text(documento_markdown(), encoding="utf-8")
    print(f"Gravado em {ARQUIVO_VARIANTES}")


def diferenca(args: argparse.Namespace) -> None:
    """Mostra o que muda entre duas configurações."""
    if len(args.names) > 2:
        raise SystemExit("cflp-diff: informe uma ou duas variantes")
    try:
        print(relatorio_diferenca(*args.names))
    except KeyError as erro:
        raise SystemExit(f"cflp-diff: {erro.args[0]}") from None


def visualizador(args: argparse.Namespace) -> None:
    """Gera a página com o corte do tempo e a abre no navegador."""
    caminho = gerar(args.output, args.runs, tuple(args.variants))
    print(f"Gravado em {caminho}")
    if not args.no_open:
        webbrowser.open(caminho.as_uri())


# ---------------------------------------------------------------------------
# Argumentos
# ---------------------------------------------------------------------------


def _configurar_rodar(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--instances", nargs="+", default=INSTANCIAS_TRABALHO, help="nomes das instâncias (padrão: as 13 do trabalho)"
    )
    parser.add_argument("--variants", nargs="+", default=None, choices=VARIANTES, help="variantes (padrão: todas)")
    parser.add_argument(
        "--hypothesis",
        nargs="+",
        default=None,
        metavar="H#",
        help="roda as variantes dessas hipóteses e os baselines delas (ignora --variants)",
    )
    parser.add_argument("--list", action="store_true", help="lista as variantes e sai (o mesmo que cflp-variants --list)")
    parser.add_argument("--seeds", type=int, default=10, help="rodadas por variante, com sementes 0..n-1 (padrão: 10)")
    parser.add_argument("--time-factor", type=float, default=1.0, help="multiplica o limite de J segundos (padrão: 1.0)")
    parser.add_argument("--processes", type=int, default=1, help="rodadas em paralelo (padrão: 1)")
    parser.add_argument("--output", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    parser.set_defaults(func=rodar)


def _configurar_tabela(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--runs", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    parser.add_argument("--output", type=Path, default=DIR_TABELAS, help="pasta das tabelas")
    parser.set_defaults(func=tabela)


def _configurar_variantes(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--list", action="store_true", help="lista as variantes em vez de gerar experiments/index.md")
    parser.set_defaults(func=variantes)


def _configurar_diferenca(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("names", nargs="+", metavar="NAME", help="uma variante (compara com o baseline) ou duas")
    parser.set_defaults(func=diferenca)


def _configurar_visualizador(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--runs", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    parser.add_argument("--output", type=Path, default=None, help="arquivo da página (padrão: data/outputs/viewer.html)")
    parser.add_argument(
        "--variants", nargs="+", default=list(SELECAO_INICIAL), help="variantes marcadas ao abrir a página"
    )
    parser.add_argument("--no-open", action="store_true", help="só grava a página, sem abrir o navegador")
    parser.set_defaults(func=visualizador)


COMANDOS: dict[str, tuple[Callable[[argparse.ArgumentParser], None], str]] = {
    "run": (_configurar_rodar, "executa as rodadas do trabalho"),
    "table": (_configurar_tabela, "gera a tabela-resumo"),
    "variants": (_configurar_variantes, "lista as variantes ou gera experiments/index.md"),
    "diff": (_configurar_diferenca, "mostra o que muda entre duas configurações"),
    "viewer": (_configurar_visualizador, "gera a página com o corte do tempo"),
}
"""Comando -> (configuração dos argumentos, descrição)."""


def _executar(comando: str, argv: list[str] | None) -> None:
    """Ponto de entrada de um comando ``cflp-<comando>``."""
    configurar, descricao = COMANDOS[comando]
    parser = argparse.ArgumentParser(prog=f"cflp-{comando}", description=descricao[0].upper() + descricao[1:] + ".")
    configurar(parser)
    args = parser.parse_args(argv)
    args.func(args)


def run(argv: list[str] | None = None) -> None:
    """``cflp-run``."""
    _executar("run", argv)


def table(argv: list[str] | None = None) -> None:
    """``cflp-table``."""
    _executar("table", argv)


def variants(argv: list[str] | None = None) -> None:
    """``cflp-variants``."""
    _executar("variants", argv)


def diff(argv: list[str] | None = None) -> None:
    """``cflp-diff``."""
    _executar("diff", argv)


def viewer(argv: list[str] | None = None) -> None:
    """``cflp-viewer``."""
    _executar("viewer", argv)


def main(argv: list[str] | None = None) -> None:
    """Ponto de entrada de ``python -m src.experiments {run,table,variants,diff,viewer}``."""
    parser = argparse.ArgumentParser(
        prog="python -m src.experiments", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    for nome, (configurar, descricao) in COMANDOS.items():
        configurar(sub.add_parser(nome, help=descricao))
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    args.func(args)
