"""Catálogo das variantes: descobre e executa os arquivos de ``src/experiments/variants/``.

Cada arquivo de ``src/experiments/variants/`` é uma variante e declara ``NOME``, ``CONSTRUTIVA`` e ``PARAMETROS``
(ver ``_modelo.py``). O catálogo importa todos os arquivos da pasta (menos os que começam por ``_``), indexa pelo
``NOME`` e os mantém em ordem alfabética, sem diferenciar maiúsculas, que é a ordem das tabelas e dos nomes de
pasta.

Toda variante é chamada do mesmo jeito: ``executar_variante(nome, instância, semente, tempo_limite)``, que devolve
um ``ResultadoBusca`` (``src/domain/result.py``). A parada é só por tempo, como pede o trabalho.
"""

import importlib
import pkgutil
from dataclasses import asdict
from types import ModuleType
from typing import Any

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO
from src.metaheuristics.tabu_search.algorithm import busca_tabu


def carregar_variantes() -> dict[str, ModuleType]:
    """Importa os arquivos de ``src/experiments/variants/`` e os indexa pelo ``NOME``, em ordem alfabética.

    Raises:
        ValueError: se dois arquivos declararem o mesmo ``NOME``.

    """
    pacote = importlib.import_module("src.experiments.variants")
    modulos: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(pacote.__path__):
        if info.name.startswith("_"):
            continue
        modulo = importlib.import_module(f"src.experiments.variants.{info.name}")
        if modulo.NOME in modulos:
            raise ValueError(f"Nome de variante repetido: {modulo.NOME} ({info.name}.py)")
        modulos[modulo.NOME] = modulo
    return dict(sorted(modulos.items(), key=lambda item: item[0].lower()))


VARIANTES: dict[str, ModuleType] = carregar_variantes()
"""Módulos das variantes, pelo ``NOME``, na ordem usada nas tabelas e nos nomes de pasta."""


def parametros_da_variante(nome: str) -> dict[str, Any]:
    """O ``PARAMETROS`` de uma variante como dicionário, para gravar junto com cada rodada.

    Raises:
        KeyError: se o nome não for de uma variante.

    """
    return asdict(VARIANTES[nome].PARAMETROS)


def executar_variante(nome: str, inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    """Executa uma variante pelo nome.

    Raises:
        KeyError: se o nome não for de uma variante.

    """
    if nome not in VARIANTES:
        raise KeyError(f"Variante desconhecida: {nome}. Opções: {', '.join(VARIANTES)}")
    return executar_modulo(VARIANTES[nome], inst, semente, tempo_limite)


def executar_modulo(modulo: ModuleType, inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    """Executa o arquivo de uma variante.

    Se o arquivo declara ``executar(inst, semente, tempo_limite)``, é ele que roda (variantes com protocolo próprio,
    como as de etapas e as de prazo estendido). Senão, roda a metaheurística dos ``PARAMETROS`` (``ParametrosPSO`` →
    ``pso``; ``ParametrosTS`` → ``busca_tabu``) com a ``CONSTRUTIVA`` do arquivo.
    """
    if hasattr(modulo, "executar"):
        resultado: ResultadoBusca = modulo.executar(inst, semente, tempo_limite)
        return resultado
    if isinstance(modulo.PARAMETROS, ParametrosPSO):
        return pso(inst, modulo.PARAMETROS, modulo.CONSTRUTIVA, semente, tempo_limite)
    return busca_tabu(inst, modulo.PARAMETROS, modulo.CONSTRUTIVA, semente, tempo_limite)
