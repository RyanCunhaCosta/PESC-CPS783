"""Monta a página ``data/outputs/viewer.html`` a partir das rodadas gravadas.

O corte do tempo não precisa rodar nada de novo: cada rodada grava a curva de convergência (``melhorias``), então o
custo que ela tinha em p% do limite de tempo é o da última melhoria até esse instante.

Atenção: o corte equivale a uma rodada mais curta só quando o algoritmo não usa o limite de tempo por dentro. Vale
para a Busca Tabu; no PSO, a inércia e os coeficientes seguem a fração do tempo decorrido, então uma rodada com limite
menor poderia dar outro resultado.
"""

import json
from pathlib import Path
from typing import Any

from src.experiments.run_records import ler_registros
from src.utils.paths import DIR_RODADAS

PERCENTUAIS = range(10, 101, 10)
MODELO = Path(__file__).with_name("template.html")

SELECAO_INICIAL = ("G-TS", "G-TS-n2flex", "G-TS-n2flex-tabu_jc20", "T-TS-n2flex", "T-TS-n2flex-tabu_jc20")
"""Variantes marcadas ao abrir a página (as que existirem nos dados; sem nenhuma, as quatro primeiras)."""

REFERENCIA = "G-TS"
"""Variante de comparação ao abrir a página (sem ela nos dados, a primeira)."""


def cortar(melhorias: list[list[float]], tempo_limite: float) -> list[int]:
    """Melhor custo disponível em cada percentual do tempo.

    Args:
        melhorias: curva de convergência, como ``[iteração, tempo, custo]``, em ordem de tempo.
        tempo_limite: limite de tempo da rodada, em segundos.

    Returns:
        Um custo por percentual de ``PERCENTUAIS``. O de 100% é o final, mesmo que a última melhoria tenha passado
        um pouco do limite (a iteração em curso termina). Antes da primeira melhoria vale o custo dela.

    """
    custos = []
    for p in PERCENTUAIS:
        ate = [m for m in melhorias if p == 100 or m[1] <= tempo_limite * p / 100]
        custos.append(int((ate or melhorias[:1])[-1][2]))
    return custos


def coletar(diretorio: Path = DIR_RODADAS) -> dict[str, Any]:
    """Lê as rodadas viáveis: ``{variante: {instância: [custos por percentual, um item por semente]}}``."""
    dados: dict[str, Any] = {}
    for r in ler_registros(diretorio):
        if not r["viavel"] or not r["tempo_limite"] or not r["melhorias"]:
            continue
        rodadas = dados.setdefault(r["variante"], {}).setdefault(r["instancia"], [])
        rodadas.append(cortar(r["melhorias"], r["tempo_limite"]))
    return dados


def gerar(
    saida: Path | None = None,
    diretorio: Path = DIR_RODADAS,
    selecao: tuple[str, ...] = SELECAO_INICIAL,
    referencia: str = REFERENCIA,
) -> Path:
    """Grava a página com os dados embutidos e devolve o caminho dela.

    Args:
        saida: arquivo da página (padrão: ``viewer.html`` ao lado da pasta das rodadas).
        diretorio: pasta das rodadas.
        selecao: variantes marcadas ao abrir a página.
        referencia: variante de comparação ao abrir a página.

    """
    saida = saida or diretorio.parent / "viewer.html"
    dados = {"rodadas": coletar(diretorio), "selecao": list(selecao), "referencia": referencia}
    html = MODELO.read_text(encoding="utf-8").replace("__DADOS__", json.dumps(dados, separators=(",", ":")))
    saida.write_text(html, encoding="utf-8")
    return saida
