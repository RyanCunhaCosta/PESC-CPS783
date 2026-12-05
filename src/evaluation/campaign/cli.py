"""Linha de comando dos experimentos: ``run``, ``table``, ``variants`` e ``diff``.

Depois de ``uv sync``, os comandos ficam disponíveis como ``cflp-run``, ``cflp-table``,
``cflp-variants`` e ``cflp-diff`` (registrados em ``[project.scripts]`` no ``pyproject.toml``).
Sem instalar o pacote, use ``python -m src.evaluation.campaign run ...`` a partir da raiz do
repositório.

Exemplos::

    # tudo: 13 instâncias × todas as variantes implementadas × 10 sementes, J segundos por rodada
    uv run cflp-run --processes 6

    # teste rápido: I_50, duas variantes, 2 sementes, 10% do tempo
    uv run cflp-run --instances I_50 --variants G-TS G-PSO-YPL-w_9to4_lin --seeds 2 --time-factor 0.1

    # lista as variantes (nome, status, hipótese, baseline)
    uv run cflp-run --list

    # roda as variantes de uma hipótese, mais os baselines delas (as planejadas são avisadas e puladas)
    uv run cflp-run --hypothesis H9 --instances I_50 I_300 I_1000 --seeds 5

    # tabela-resumo em data/outputs/tables/
    uv run cflp-table

    # gera experiments/index.md a partir de experiments/
    uv run cflp-variants

    # o que muda entre duas configurações (com um nome só, compara com o baseline declarado)
    uv run cflp-diff G-PSO-YP-w_9to4_lin G-PSO-YPL-w_9to4_lin

Rodadas que já têm arquivo gravado são puladas, então ``run`` pode ser
interrompido e retomado; para refazer uma rodada, apague o arquivo dela.
Rodadas em paralelo dividem CPU e memória e a parada é por tempo, então use o
mesmo número de processos para todas as metaheurísticas comparadas.

Em um terminal, ``run`` mostra uma barra de progresso (tqdm) que anda em segundos de orçamento de tempo
(J × fator de cada rodada), por isso o tempo restante estimado já considera que as instâncias grandes demoram
mais. Cada rodada concluída também escreve uma linha; sem terminal (por exemplo, redirecionando para um arquivo
de log), só as linhas aparecem.
"""

import argparse
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

from tqdm import tqdm

from src.evaluation.campaign.catalog import METAHEURISTICAS
from src.evaluation.campaign.run_records import RegistroRodada, carregar_rodadas
from src.evaluation.campaign.runner import executar_rodada, orcamento_de_tempo, rodadas_pendentes
from src.evaluation.campaign.summary_table import tabela_markdown, tabela_resumo
from src.evaluation.campaign.variants import (
    documento_markdown,
    fichas,
    relatorio_diferenca,
    selecionar_por_hipotese,
)
from src.utils.paths import DIR_RODADAS, DIR_TABELAS, INSTANCIAS_TRABALHO, RAIZ

ARQUIVO_VARIANTES = RAIZ / "experiments" / "index.md"

FORMATO_BARRA = "{l_bar}{bar}| [{elapsed}<{remaining}]"
"""Barra do ``cflp-run``: rodadas concluídas, percentual, barra e tempo decorrido < tempo restante."""


def _parser_rodar(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """Argumentos do comando ``run``."""
    parser.add_argument(
        "--instances", nargs="+", default=INSTANCIAS_TRABALHO, help="nomes das instâncias (padrão: as 13 do trabalho)"
    )
    parser.add_argument(
        "--variants", nargs="+", default=None, choices=METAHEURISTICAS, help="variantes implementadas (padrão: todas)"
    )
    parser.add_argument(
        "--hypothesis",
        nargs="+",
        default=None,
        metavar="H#",
        help="roda as variantes dessas hipóteses e os baselines delas (ignora --variants)",
    )
    parser.add_argument("--list", action="store_true", help="lista as variantes e sai, sem rodar nada")
    parser.add_argument("--seeds", type=int, default=10, help="rodadas por MH, com sementes 0..n-1 (padrão: 10)")
    parser.add_argument(
        "--time-factor", type=float, default=1.0, help="multiplica o limite de J segundos (padrão: 1.0)"
    )
    parser.add_argument("--processes", type=int, default=1, help="rodadas em paralelo (padrão: 1)")
    parser.add_argument("--output", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    return parser


def _parser_tabela(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """Argumentos do comando ``table``."""
    parser.add_argument("--runs", type=Path, default=DIR_RODADAS, help="pasta das rodadas")
    parser.add_argument("--output", type=Path, default=DIR_TABELAS, help="pasta das tabelas")
    return parser


def _relatar(feitas: int, total: int, inicio: float, rodada: tuple[str, str, int], registro: RegistroRodada) -> None:
    """Escreve uma linha depois de cada rodada, sem quebrar a barra de progresso."""
    inst, mh, semente = rodada
    status = "ok" if registro.viavel else "INVIÁVEL"
    tqdm.write(
        f"[{feitas}/{total}] {inst} {mh} semente {semente}: {registro.custo} ({status}) "
        f"- {time.perf_counter() - inicio:.0f} s decorridos"
    )


def _listar() -> None:
    """Mostra uma linha por variante: nome, status, hipótese e baseline."""
    todas = fichas()
    largura = max(len(f.nome) for f in todas)
    print(f"{'nome':<{largura}}  {'status':<12}  {'hipótese':<8}  baseline")
    for f in todas:
        print(f"{f.nome:<{largura}}  {f.status:<12}  {f.hipotese or 'base':<8}  {f.baseline or 'n/a'}")


def _escolher_variantes(args: argparse.Namespace) -> list[str]:
    """Variantes a rodar: as da hipótese pedida (mais baselines), as de ``--variants`` ou todas as implementadas."""
    if args.hypothesis:
        rodaveis, planejadas = selecionar_por_hipotese(args.hypothesis)
        if planejadas:
            print(f"Planejadas, ainda não implementadas (puladas): {', '.join(planejadas)}")
        return rodaveis
    return list(args.variants) if args.variants else list(METAHEURISTICAS)


def executar_rodar(args: argparse.Namespace) -> None:
    """Executa as rodadas pendentes e mostra o progresso."""
    if args.list:
        _listar()
        return
    variantes = _escolher_variantes(args)
    if not variantes:
        print("Nenhuma variante implementada para rodar.")
        return
    pendentes = rodadas_pendentes(args.instances, variantes, range(args.seeds), args.output)
    total = len(pendentes)
    print(f"{total} rodada(s) pendente(s) em {args.output}")
    if total == 0:
        return
    inicio = time.perf_counter()

    # a barra anda em segundos de orçamento de tempo (J × fator de cada rodada), não em número de rodadas:
    # assim o tempo restante estimado considera que as instâncias grandes demoram mais
    orcamento = {inst: orcamento_de_tempo(inst, args.time_factor) for inst in {inst for inst, _, _ in pendentes}}
    barra = tqdm(
        total=sum(orcamento[inst] for inst, _, _ in pendentes),
        desc=f"rodadas 0/{total}",
        bar_format=FORMATO_BARRA,
        dynamic_ncols=True,
        disable=None,  # sem terminal (arquivo de log), só as linhas de cada rodada
    )

    def concluir(feitas: int, rodada: tuple[str, str, int], registro: RegistroRodada) -> None:
        barra.update(orcamento[rodada[0]])
        barra.set_description_str(f"rodadas {feitas}/{total}")
        _relatar(feitas, total, inicio, rodada, registro)

    with barra:
        if args.processes <= 1:
            for feitas, (inst, mh, s) in enumerate(pendentes, 1):
                registro = executar_rodada(inst, mh, s, args.time_factor, args.output)
                concluir(feitas, (inst, mh, s), registro)
            return

        # em paralelo: cada rodada vira uma tarefa; os resultados chegam na ordem em que terminam
        with ProcessPoolExecutor(max_workers=args.processes) as executor:
            rodada_da_tarefa = {}
            for inst, mh, s in pendentes:
                tarefa = executor.submit(executar_rodada, inst, mh, s, args.time_factor, args.output)
                rodada_da_tarefa[tarefa] = (inst, mh, s)
            abertas = set(rodada_da_tarefa)
            feitas = 0
            while abertas:
                prontas, abertas = wait(abertas, timeout=1.0, return_when=FIRST_COMPLETED)
                for tarefa in prontas:
                    feitas += 1
                    concluir(feitas, rodada_da_tarefa[tarefa], tarefa.result())
                barra.refresh()  # a cada segundo, para o tempo decorrido andar mesmo sem rodada nova


def executar_tabela(args: argparse.Namespace) -> None:
    """Calcula a tabela-resumo, grava ``summary.csv`` e ``summary.md`` e a mostra."""
    tabela = tabela_resumo(carregar_rodadas(args.runs))
    if tabela.empty:
        print(f"Nenhuma rodada encontrada em {args.runs}.")
        return
    args.output.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(args.output / "summary.csv", index=False)
    markdown = tabela_markdown(tabela)
    (args.output / "summary.md").write_text(markdown + "\n", encoding="utf-8")
    print(markdown)
    print(f"\nGravado em {args.output}")


def _parser_diferenca(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    """Argumentos do comando ``diff``."""
    parser.add_argument("names", nargs="+", metavar="NAME", help="uma variante (compara com o baseline) ou duas")
    return parser


def executar_variantes(args: argparse.Namespace) -> None:
    """Gera ``experiments/index.md`` a partir dos arquivos de ``experiments/variants/``."""
    ARQUIVO_VARIANTES.write_text(documento_markdown(), encoding="utf-8")
    print(f"Gravado em {ARQUIVO_VARIANTES}")


def executar_diferenca(args: argparse.Namespace) -> None:
    """Mostra o que muda entre duas configurações."""
    if len(args.names) > 2:
        raise SystemExit("cflp-diff: informe uma ou duas variantes")
    try:
        print(relatorio_diferenca(*args.names))
    except KeyError as erro:
        raise SystemExit(f"cflp-diff: {erro.args[0]}") from None


def run(argv: list[str] | None = None) -> None:
    """Ponto de entrada do comando ``cflp-run``."""
    parser = _parser_rodar(argparse.ArgumentParser(prog="cflp-run", description="Executa as rodadas do trabalho."))
    executar_rodar(parser.parse_args(argv))


def table(argv: list[str] | None = None) -> None:
    """Ponto de entrada do comando ``cflp-table``."""
    parser = _parser_tabela(argparse.ArgumentParser(prog="cflp-table", description="Gera a tabela-resumo."))
    executar_tabela(parser.parse_args(argv))


def variants(argv: list[str] | None = None) -> None:
    """Ponto de entrada do comando ``cflp-variants``."""
    parser = argparse.ArgumentParser(prog="cflp-variants", description="Gera experiments/index.md.")
    executar_variantes(parser.parse_args(argv))


def diff(argv: list[str] | None = None) -> None:
    """Ponto de entrada do comando ``cflp-diff``."""
    parser = _parser_diferenca(
        argparse.ArgumentParser(prog="cflp-diff", description="Mostra o que muda entre duas configurações.")
    )
    executar_diferenca(parser.parse_args(argv))


def main(argv: list[str] | None = None) -> None:
    """Ponto de entrada de ``python -m src.evaluation.campaign {run,table,variants,diff}``."""
    parser = argparse.ArgumentParser(
        prog="python -m src.evaluation.campaign",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="comando", required=True)
    _parser_rodar(sub.add_parser("run", help="executa as rodadas"))
    _parser_tabela(sub.add_parser("table", help="gera a tabela-resumo"))
    sub.add_parser("variants", help="gera experiments/index.md")
    _parser_diferenca(sub.add_parser("diff", help="mostra o que muda entre duas configurações"))
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    if args.comando == "run":
        executar_rodar(args)
    elif args.comando == "variants":
        executar_variantes(args)
    elif args.comando == "diff":
        executar_diferenca(args)
    else:
        executar_tabela(args)
