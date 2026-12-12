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

from src.utils.paths import DIR_RODADAS

PERCENTUAIS = range(10, 101, 10)
MODELO = Path(__file__).with_name("template.html")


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
    for arquivo in sorted(diretorio.glob("*/*/seed_*.json")):
        if arquivo.parts[-3].startswith("_"):
            continue
        r = json.loads(arquivo.read_text(encoding="utf-8"))
        if not r["viavel"] or not r["tempo_limite"] or not r["melhorias"]:
            continue
        rodadas = dados.setdefault(r["variante"], {}).setdefault(r["instancia"], [])
        rodadas.append(cortar(r["melhorias"], r["tempo_limite"]))
    return dados


def gerar(saida: Path | None = None, diretorio: Path = DIR_RODADAS) -> Path:
    """Grava a página com os dados embutidos e devolve o caminho dela."""
    saida = saida or diretorio.parent / "viewer.html"
    dados = json.dumps(coletar(diretorio), separators=(",", ":"))
    html = MODELO.read_text(encoding="utf-8").replace("__DADOS__", dados)
    saida.write_text(html, encoding="utf-8")
    return saida
