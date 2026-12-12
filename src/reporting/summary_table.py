"""Tabela-resumo pedida no trabalho, calculada a partir das rodadas gravadas.

Para cada instância e metaheurística, sobre as rodadas (10 no trabalho):

- **BIni**: melhor custo inicial da heurística construtiva;
- **Best**: melhor custo final;
- **Gap** = (BIni − Best) / Best × 100%;
- **Max**: pior custo final;
- **Avg** e **Std**: média e desvio padrão amostral (n − 1) dos custos finais;
- **AvgT**: tempo médio, em segundos, até a melhor solução de cada rodada.

As estatísticas de custo usam só as rodadas com solução viável; a coluna
``Viáveis`` mostra quantas foram.

O Gap aqui mede o quanto a metaheurística melhora a construtiva (como definido
pela professora), não a distância até o ótimo, que é desconhecido nas
instâncias do trabalho.
"""

from typing import Any

import pandas as pd

from src.experiments.catalog import METAHEURISTICAS
from src.utils.paths import INSTANCIAS_TRABALHO

COLUNAS = ["Inst", "MH", "Rodadas", "Viáveis", "BIni", "Best", "Gap", "Max", "Avg", "Std", "AvgT"]
"""Colunas da tabela-resumo, na ordem de apresentação."""

COLUNAS_NUMERICAS = ["BIni", "Best", "Max", "Avg", "Std", "AvgT"]
"""Colunas mostradas com duas casas decimais no Markdown."""


def _linha_resumo(inst: str, variante: str, grupo: pd.DataFrame) -> dict[str, Any]:
    """Calcula as métricas de uma (instância, MH) a partir das suas rodadas."""
    viaveis = grupo[grupo["viavel"]]
    custos = viaveis["custo"]
    tem_viavel = len(custos) > 0
    bini = int(grupo["custo_inicial"].min())
    best = int(custos.min()) if tem_viavel else None
    return {
        "Inst": inst,
        "MH": variante,
        "Rodadas": len(grupo),
        "Viáveis": len(viaveis),
        "BIni": bini,
        "Best": best,
        "Gap": 100.0 * (bini - best) / best if best else None,
        "Max": int(custos.max()) if tem_viavel else None,
        "Avg": float(custos.mean()) if tem_viavel else None,
        "Std": float(custos.std(ddof=1)) if len(custos) > 1 else None,
        "AvgT": float(viaveis["tempo_ate_melhor"].mean()) if tem_viavel else None,
    }


def _posicao_na_tabela(linha: dict[str, Any]) -> tuple[int, int]:
    """Chave de ordenação: instância (ordem do trabalho) e depois MH (ordem do catálogo).

    Instâncias fora da lista do trabalho (como a toy) vêm primeiro; MHs fora do
    catálogo vêm por último.
    """
    if linha["Inst"] in INSTANCIAS_TRABALHO:
        pos_inst = INSTANCIAS_TRABALHO.index(linha["Inst"])
    else:
        pos_inst = -1
    if linha["MH"] in METAHEURISTICAS:
        pos_mh = METAHEURISTICAS.index(linha["MH"])
    else:
        pos_mh = 99
    return pos_inst, pos_mh


def tabela_resumo(rodadas: pd.DataFrame) -> pd.DataFrame:
    """Calcula a tabela-resumo.

    Args:
        rodadas: uma linha por rodada, como devolvido por ``carregar_rodadas``
            (``src/experiments/run_records.py``).

    Returns:
        Uma linha por (instância, MH), com as colunas de ``COLUNAS``.

    """
    if rodadas.empty:
        return pd.DataFrame(columns=COLUNAS)
    linhas = []
    for (inst, variante), grupo in rodadas.groupby(["instancia", "variante"], sort=False):
        linhas.append(_linha_resumo(str(inst), str(variante), grupo))
    linhas.sort(key=_posicao_na_tabela)  # sort é estável: empates mantêm a ordem de leitura
    return pd.DataFrame(linhas, columns=COLUNAS)


def _formatar(valor: Any, coluna: str) -> str:
    """Texto de uma célula: ``-`` para vazio, Gap em %, números com duas casas."""
    if valor is None or pd.isna(valor):
        return "-"
    if coluna == "Gap":
        return f"{float(valor):.2f}%"
    if coluna in COLUNAS_NUMERICAS:
        return f"{float(valor):.2f}"
    return str(valor)


def tabela_markdown(tabela: pd.DataFrame) -> str:
    """Formata a tabela-resumo em Markdown (duas casas decimais, Gap em %)."""
    cabecalho = "| " + " | ".join(COLUNAS) + " |"
    alinhamentos = []
    for coluna in COLUNAS:
        alinhamentos.append("---" if coluna in ("Inst", "MH") else "---:")
    separador = "|" + "|".join(alinhamentos) + "|"
    linhas = [cabecalho, separador]
    for _, linha in tabela.iterrows():
        celulas = []
        for coluna in COLUNAS:
            celulas.append(_formatar(linha[coluna], coluna))
        linhas.append("| " + " | ".join(celulas) + " |")
    return "\n".join(linhas)
