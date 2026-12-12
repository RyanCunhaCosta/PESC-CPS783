"""Registro em disco de cada rodada (um arquivo JSON por rodada).

Cada rodada fica em ``data/outputs/runs/<MH>/<instância>/seed_<s>.json``. Guardar
uma rodada por arquivo permite interromper e retomar os experimentos (que somam
dezenas de horas), dividi-los entre computadores e refazer as tabelas a
qualquer momento sem rodar nada de novo.
"""

import json
from collections.abc import Iterator
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from src.domain.feasibility import verificar_viabilidade
from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.utils.paths import DIR_RODADAS

VERSAO_REGISTRO = 2
"""Formato atual dos arquivos de rodada."""


def _agora() -> str:
    """Data e hora atuais, para registrar quando a rodada terminou."""
    return datetime.now().isoformat(timespec="seconds")


@dataclass
class RegistroRodada:
    """Tudo o que se guarda de uma rodada.

    Attributes:
        instancia: nome da instância.
        variante: nome canônico da variante (o ``NOME`` do arquivo em ``src/experiments/variants/``).
        semente: semente da rodada.
        tempo_limite: limite de tempo usado (segundos).
        custo_inicial: custo da construtiva da rodada (base do BIni).
        custo: melhor custo encontrado.
        viavel: resultado do verificador independente na melhor solução.
        violacoes: até 5 violações encontradas pelo verificador (vazio se viável).
        iteracoes: iterações executadas.
        tempo_total: duração da rodada (segundos).
        tempo_ate_melhor: segundos até a melhor solução.
        melhorias: curva de convergência, como ``[iteração, tempo, custo]``.
        y: facilidades abertas na melhor solução.
        alocacoes: entradas não nulas de ``X`` como ``[cliente, facilidade, quantidade]``.
        extras: informações específicas da metaheurística.
        parametros: o ``PARAMETROS`` da variante usado na rodada, como dicionário (aninhado como os parâmetros:
            ``dinamica``, ``codificacao`` e os recursos opcionais, ``None`` quando desligados).
        data_hora: quando a rodada terminou.
        versao_registro: formato do arquivo (2 desde a v1.1; o 1 tinha ``mh`` e ``parametros`` plano, e é
            convertido por ``tools/migrate_run_records.py``).

    """

    instancia: str
    variante: str
    semente: int
    tempo_limite: float | None
    custo_inicial: int
    custo: int
    viavel: bool
    violacoes: list[str]
    iteracoes: int
    tempo_total: float
    tempo_ate_melhor: float
    melhorias: list[list[float]]
    y: list[int]
    alocacoes: list[list[int]]
    extras: dict[str, Any] = field(default_factory=dict)
    parametros: dict[str, Any] = field(default_factory=dict)
    data_hora: str = field(default_factory=_agora)
    versao_registro: int = VERSAO_REGISTRO

    @classmethod
    def de_resultado(
        cls,
        inst: Instance,
        variante: str,
        semente: int,
        tempo_limite: float | None,
        resultado: ResultadoBusca,
        parametros: dict[str, Any] | None = None,
    ) -> "RegistroRodada":
        """Monta o registro e confere a melhor solução com o verificador independente."""
        violacoes = verificar_viabilidade(resultado.solucao, inst)
        X = resultado.solucao.X
        # alocações: só as entradas não nulas de X, como [cliente, facilidade, quantidade]
        alocacoes: list[list[int]] = []
        linhas, colunas = X.nonzero()
        for i, j in zip(linhas, colunas, strict=True):
            alocacoes.append([int(i), int(j), int(X[i, j])])
        melhorias: list[list[float]] = []
        for m in resultado.melhorias:
            melhorias.append([m.iteracao, round(m.tempo, 4), m.custo])
        return cls(
            instancia=inst.nome,
            variante=variante,
            semente=semente,
            tempo_limite=tempo_limite,
            custo_inicial=resultado.custo_inicial,
            custo=resultado.custo,
            viavel=not violacoes,
            violacoes=violacoes[:5],
            iteracoes=resultado.iteracoes,
            tempo_total=resultado.tempo_total,
            tempo_ate_melhor=resultado.tempo_ate_melhor,
            melhorias=melhorias,
            y=resultado.solucao.y.tolist(),
            alocacoes=alocacoes,
            extras=resultado.extras,
            parametros=parametros if parametros is not None else {},
        )

    def salvar(self, diretorio: Path = DIR_RODADAS) -> Path:
        """Grava o registro em JSON e devolve o caminho do arquivo."""
        caminho = caminho_rodada(self.instancia, self.variante, self.semente, diretorio)
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(json.dumps(asdict(self), ensure_ascii=False), encoding="utf-8")
        return caminho


def caminho_rodada(instancia: str, variante: str, semente: int, diretorio: Path = DIR_RODADAS) -> Path:
    """Caminho do arquivo de uma rodada."""
    return diretorio / variante / instancia / f"seed_{semente:02d}.json"


def ler_registros(diretorio: Path = DIR_RODADAS) -> Iterator[dict[str, Any]]:
    """Os registros gravados, um dicionário por arquivo, em ordem de caminho.

    Pastas cujo nome começa por ``_`` (como ``_replaced``) são só registro histórico e ficam de fora.
    """
    for arquivo in sorted(diretorio.glob("*/*/seed_*.json")):
        if arquivo.relative_to(diretorio).parts[0].startswith("_"):
            continue
        yield json.loads(arquivo.read_text(encoding="utf-8"))


def carregar_rodadas(diretorio: Path = DIR_RODADAS) -> pd.DataFrame:
    """Lê todas as rodadas gravadas numa tabela (uma linha por rodada).

    Args:
        diretorio: pasta raiz das rodadas.

    Returns:
        DataFrame com as colunas escalares de ``RegistroRodada`` (sem a
        solução e a curva de convergência). Vazio se não houver rodadas.

    """
    linhas = []
    for dados in ler_registros(diretorio):
        for chave in ("melhorias", "y", "alocacoes", "violacoes", "extras", "parametros"):
            dados.pop(chave, None)
        linhas.append(dados)
    return pd.DataFrame(linhas)
