"""Catálogo dos experimentos: descobre e executa os arquivos de ``experiments/variants/``.

Cada arquivo de ``experiments/variants/`` é uma variante e declara ``NOME``, ``CONSTRUTIVA``, ``PARAMETROS`` e a
função ``executar(inst, semente, tempo_limite)`` (ver ``experiments/plan.md``). O catálogo importa
todos os arquivos da pasta (menos os que começam por ``_``), indexa pelo ``NOME`` e os mantém em ordem
alfabética, sem diferenciar maiúsculas, que é a ordem das tabelas e dos nomes de pasta.

**Variantes planejadas.** Um arquivo com ``IMPLEMENTADO = False`` é um esqueleto: tem só o docstring (hipótese,
nocional, objetivo, referências, configuração prevista e o que falta implementar) e o ``NOME``. Ele entra em
``TODOS`` e em ``PLANEJADOS``, mas não em ``EXPERIMENTOS`` nem em ``METAHEURISTICAS``, então não roda e não
aparece em ``cflp-run``. Para implementá-la, declare ``CONSTRUTIVA``, ``PARAMETROS`` e ``executar`` e apague a
linha ``IMPLEMENTADO = False``.

Toda variante implementada é chamada do mesmo jeito: ``executar_metaheuristica(nome, instância, semente,
tempo_limite)``, que devolve um ``ResultadoBusca`` (``src/domain/result.py``). A parada é só por tempo,
como pede o trabalho.

Para acrescentar uma variante, crie um arquivo novo em ``experiments/variants/`` a partir de ``_modelo.py``.
"""

import importlib
import pkgutil
import sys
from dataclasses import asdict
from types import ModuleType
from typing import Any

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.utils.paths import RAIZ


def carregar_experimentos() -> dict[str, ModuleType]:
    """Importa os arquivos de ``experiments/variants/`` e os indexa pelo ``NOME``, em ordem alfabética.

    Inclui as variantes planejadas (``IMPLEMENTADO = False``).

    Raises:
        ValueError: se dois arquivos declararem o mesmo ``NOME``.

    """
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))
    pacote = importlib.import_module("experiments.variants")
    modulos: dict[str, ModuleType] = {}
    for info in pkgutil.iter_modules(pacote.__path__):
        if info.name.startswith("_"):
            continue
        modulo = importlib.import_module(f"experiments.variants.{info.name}")
        if modulo.NOME in modulos:
            raise ValueError(f"Nome de experimento repetido: {modulo.NOME} ({info.name}.py)")
        modulos[modulo.NOME] = modulo
    return dict(sorted(modulos.items(), key=lambda item: item[0].lower()))


def esta_implementado(modulo: ModuleType) -> bool:
    """Um arquivo é executável, a menos que declare ``IMPLEMENTADO = False``."""
    return bool(getattr(modulo, "IMPLEMENTADO", True))


TODOS: dict[str, ModuleType] = carregar_experimentos()
"""Todos os arquivos de ``experiments/variants/``, implementados ou planejados, pelo ``NOME``."""

EXPERIMENTOS: dict[str, ModuleType] = {nome: m for nome, m in TODOS.items() if esta_implementado(m)}
"""Módulos das variantes implementadas (as que rodam), pelo ``NOME``."""

PLANEJADOS: list[str] = [nome for nome, m in TODOS.items() if not esta_implementado(m)]
"""Nomes das variantes planejadas, ainda sem implementação (esqueletos)."""

METAHEURISTICAS: list[str] = list(EXPERIMENTOS)
"""Nomes das variantes implementadas, na ordem usada nas tabelas e nos nomes de pasta."""


def parametros_do_experimento(nome: str) -> dict[str, Any]:
    """O ``PARAMETROS`` de uma variante como dicionário, para gravar junto com cada rodada.

    Raises:
        KeyError: se o nome não estiver entre as variantes implementadas.

    """
    return asdict(EXPERIMENTOS[nome].PARAMETROS)


def executar_metaheuristica(nome: str, inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    """Executa uma variante implementada pelo nome.

    Raises:
        KeyError: se o nome não for de uma variante implementada.

    """
    if nome in PLANEJADOS:
        raise KeyError(
            f"Variante planejada, ainda não implementada: {nome} "
            "(veja experiments/variants/ e experiments/hypotheses.md)"
        )
    if nome not in EXPERIMENTOS:
        raise KeyError(f"Variante desconhecida: {nome}. Opções: {', '.join(METAHEURISTICAS)}")
    return EXPERIMENTOS[nome].executar(inst, semente, tempo_limite)
