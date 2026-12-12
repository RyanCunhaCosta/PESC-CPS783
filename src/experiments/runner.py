"""Execução de rodadas individuais e planejamento do que falta rodar.

Protocolo experimental do trabalho (``docs/moodle/assignment/grading_criteria.md``):
cada metaheurística roda 10 vezes em cada uma das 13 instâncias, com sementes
distintas (0 a 9) e parada em ``J`` segundos. A semente controla toda a
aleatoriedade da rodada (construtiva e metaheurística), então qualquer rodada
pode ser reproduzida a partir de ``(instância, MH, semente)``, a menos do número
de iterações, que depende da velocidade da máquina.
"""

import time
from collections.abc import Iterable, MutableMapping
from pathlib import Path

from src.domain.instance import Instance
from src.experiments.catalog import executar_metaheuristica, parametros_do_experimento
from src.experiments.run_records import RegistroRodada, caminho_rodada
from src.utils.instance_reader import carregar_instancia
from src.utils.paths import DIR_RODADAS


def tempo_limite_padrao(inst: Instance) -> float:
    """Critério de parada do trabalho: tantos segundos quantas forem as facilidades."""
    return float(inst.J)


def orcamento_de_tempo(instancia: str, fator_tempo: float = 1.0) -> float:
    """Segundos que uma rodada nesta instância pode usar (J × fator), para estimar o tempo restante."""
    return tempo_limite_padrao(carregar_instancia(instancia)) * fator_tempo


def executar_rodada(
    instancia: str,
    variante: str,
    semente: int,
    fator_tempo: float = 1.0,
    diretorio: Path = DIR_RODADAS,
) -> RegistroRodada:
    """Executa uma rodada, confere a solução e grava o registro.

    Args:
        instancia: nome da instância (por exemplo, ``"I_50"``).
        variante: nome canônico da variante (ver ``catalog.py``).
        semente: semente da rodada.
        fator_tempo: multiplica o tempo limite (``1.0`` = J segundos, como no
            trabalho; valores menores servem para testes rápidos).
        diretorio: onde gravar o registro.

    Returns:
        O registro gravado.

    """
    inst = carregar_instancia(instancia)
    tempo = tempo_limite_padrao(inst) * fator_tempo
    resultado = executar_metaheuristica(variante, inst, semente, tempo)
    registro = RegistroRodada.de_resultado(inst, variante, semente, tempo, resultado, parametros_do_experimento(variante))
    registro.salvar(diretorio)
    return registro


def executar_rodada_avisando(
    ativas: MutableMapping[tuple[str, str, int], float],
    instancia: str,
    variante: str,
    semente: int,
    fator_tempo: float = 1.0,
    diretorio: Path = DIR_RODADAS,
) -> RegistroRodada:
    """Como ``executar_rodada``, mas registra em ``ativas`` o instante de início enquanto a rodada está rodando.

    ``ativas`` é um dicionário compartilhado entre processos (``multiprocessing.Manager().dict()``); a barra de
    progresso o lê para mostrar o que cada processo está fazendo.
    """
    chave = (instancia, variante, semente)
    ativas[chave] = time.time()
    try:
        return executar_rodada(instancia, variante, semente, fator_tempo, diretorio)
    finally:
        ativas.pop(chave, None)


def rodadas_pendentes(
    instancias: Iterable[str],
    variantes: Iterable[str],
    sementes: Iterable[int],
    diretorio: Path = DIR_RODADAS,
) -> list[tuple[str, str, int]]:
    """Combinações ``(instância, MH, semente)`` que ainda não têm registro gravado."""
    pendentes = []
    for inst in instancias:
        for variante in variantes:
            for s in sementes:
                if not caminho_rodada(inst, variante, s, diretorio).exists():
                    pendentes.append((inst, variante, s))
    return pendentes
