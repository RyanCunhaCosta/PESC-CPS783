"""Rodadas determinísticas de todas as variantes, para conferir que uma refatoração não muda resultados.

Três modos:

- ``iteracoes``: a variante roda pela sua metaheurística com ``max_iter`` fixo e sem limite de tempo. Não depende do
  relógio, então só muda se a sequência de soluções mudar. As variantes com ``executar`` próprio (``PROTOCOLO``)
  ficam de fora, porque o protocolo delas é definido pelo tempo.
- ``relogio``: o ``executar`` da variante roda com ``time.perf_counter`` trocado por um relógio falso que avança um
  passo fixo a cada leitura. Cobre o que depende do prazo (path relinking final e periódico, etapas, ``t110``), mas é
  sensível ao número de leituras do relógio: uma refatoração que leia o relógio em outros pontos muda o resultado
  sem mudar o método. Se só este modo divergir, investigue antes de atualizar a referência.

- ``ajustado``: como ``iteracoes``, com os parâmetros de ``AJUSTES`` trocados para que recursos que só disparam
  depois de muitas iterações (reinício) rodem.

``uv run python tests/golden/gerar.py`` regrava ``tests/golden/referencia.json``.
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import replace
from types import ModuleType
from typing import Any

import numpy as np

INSTANCIAS = ("toy", "I_50")
SEMENTES = (0, 1)
ITERACOES = {"pso": 40, "ts": 150}
TEMPO_FALSO = 3.0
PASSO_DO_RELOGIO = 0.01

AJUSTES: dict[str, Any] = {
    "G-PSO-YPL-w_9to4_lin-restart": lambda p: replace(p, reinicio=replace(p.reinicio, limite=3)),
    "G-PSO-YPL-w_adapt-close-restart": lambda p: replace(p, reinicio=replace(p.reinicio, limite=3)),
}
"""Variantes cujo recurso não dispara em poucas iterações: no modo ``ajustado`` rodam com os parâmetros assim."""

_CHAVES_DE_TEMPO = {"tempo", "tempo_mh", "tempo_total", "tempo_ate_melhor"}


def _variantes() -> dict[str, ModuleType]:
    from src.experiments.catalog import EXPERIMENTOS

    return dict(EXPERIMENTOS)


def _eh_pso(modulo: ModuleType) -> bool:
    return type(modulo.PARAMETROS).__name__ == "ParametrosPSO"


def _sem_tempo(valor: Any) -> Any:
    """Tira de ``extras`` os valores medidos em segundos (dependem do relógio)."""
    if isinstance(valor, dict):
        return {k: _sem_tempo(v) for k, v in valor.items() if k not in _CHAVES_DE_TEMPO}
    if isinstance(valor, list | tuple):
        return [_sem_tempo(v) for v in valor]
    if isinstance(valor, np.integer):
        return int(valor)
    if isinstance(valor, np.floating):
        return float(valor)
    return valor


def resumo(resultado: Any) -> dict[str, Any]:
    """O que se compara de uma rodada: custos, iterações, solução (hash) e a curva de melhorias."""
    h = hashlib.sha256()
    h.update(np.ascontiguousarray(resultado.solucao.y, dtype=np.int64).tobytes())
    h.update(np.ascontiguousarray(resultado.solucao.X, dtype=np.int64).tobytes())
    return {
        "custo": int(resultado.custo),
        "custo_inicial": int(resultado.custo_inicial),
        "nao_atendida": int(resultado.nao_atendida),
        "iteracoes": int(resultado.iteracoes),
        "solucao": h.hexdigest()[:16],
        "melhorias": [[int(m.iteracao), int(m.custo)] for m in resultado.melhorias],
        "extras": _sem_tempo(dict(resultado.extras)),
    }


@contextmanager
def relogio_falso(passo: float = PASSO_DO_RELOGIO) -> Iterator[None]:
    """Troca ``time.perf_counter`` por um contador que avança ``passo`` a cada leitura."""
    original = time.perf_counter
    estado = {"agora": 0.0}

    def falso() -> float:
        estado["agora"] += passo
        return estado["agora"]

    time.perf_counter = falso  # type: ignore[assignment]
    try:
        yield
    finally:
        time.perf_counter = original  # type: ignore[assignment]


def rodar_iteracoes(modulo: ModuleType, inst: Any, semente: int) -> Any:
    """Roda a metaheurística da variante com ``max_iter`` fixo e sem limite de tempo."""
    from src.metaheuristics.pso.algorithm import pso
    from src.metaheuristics.tabu_search.algorithm import busca_tabu

    if _eh_pso(modulo):
        return pso(inst, replace(modulo.PARAMETROS, max_iter=ITERACOES["pso"]), modulo.CONSTRUTIVA, semente)
    return busca_tabu(inst, replace(modulo.PARAMETROS, max_iter=ITERACOES["ts"]), modulo.CONSTRUTIVA, semente)


def rodar_ajustado(modulo: ModuleType, inst: Any, semente: int) -> Any:
    """Como ``rodar_iteracoes``, com os campos de ``AJUSTES`` trocados para o recurso disparar."""
    ajustado = ModuleType(modulo.__name__)
    ajustado.__dict__.update(modulo.__dict__)
    ajustado.PARAMETROS = AJUSTES[modulo.NOME](modulo.PARAMETROS)
    return rodar_iteracoes(ajustado, inst, semente)


def rodar_relogio(modulo: ModuleType, inst: Any, semente: int) -> Any:
    """Roda o ``executar`` da variante com o relógio falso."""
    from src.experiments.catalog import executar_modulo

    with relogio_falso():
        return executar_modulo(modulo, inst, semente, TEMPO_FALSO)


def casos() -> Iterator[tuple[str, str, str, int]]:
    """``(modo, variante, instância, semente)`` de todas as rodadas da referência."""
    for nome, modulo in _variantes().items():
        for instancia in INSTANCIAS:
            for semente in SEMENTES:
                if not hasattr(modulo, "PROTOCOLO"):
                    yield "iteracoes", nome, instancia, semente
                yield "relogio", nome, instancia, semente
                if nome in AJUSTES:
                    yield "ajustado", nome, instancia, semente


def rodar(modo: str, nome: str, instancia: str, semente: int) -> dict[str, Any]:
    """Executa um caso e devolve o resumo."""
    from src.utils.instance_reader import carregar_instancia

    modulo = _variantes()[nome]
    inst = carregar_instancia(instancia)
    executor = {"iteracoes": rodar_iteracoes, "ajustado": rodar_ajustado, "relogio": rodar_relogio}[modo]
    return resumo(executor(modulo, inst, semente))


def chave(modo: str, nome: str, instancia: str, semente: int) -> str:
    """Chave do caso no arquivo de referência."""
    return f"{modo}|{nome}|{instancia}|{semente}"
