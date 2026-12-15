"""Tabelas da apresentação a partir de ``data/outputs/tables/summary.csv``.

Escreve ``docs/presentation/results.md`` com tabelas curtas, no tamanho de um slide:

- desvio médio para o melhor conhecido (o menor Best entre todas as variantes, por instância) e vitórias por
  instância, em cada grupo de comparação usado na apresentação;
- path relinking: custo da metaheurística contra o custo depois do path relinking, na mesma rodada;
- ablações: cada variante extra contra o seu baseline;
- apêndice: o Best de cada variante principal em cada instância.

Uso::

    uv run python docs/presentation/scripts/make_presentation_tables.py
"""

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
SUMARIO = RAIZ / "data" / "outputs" / "tables" / "summary.csv"
SAIDA = RAIZ / "docs" / "presentation" / "results.md"
PR_MH = RAIZ / "docs" / "experiments" / "path_relinking_mh_vs_pr.md"

INSTANCIAS = [
    "I_50",
    "I_100",
    "I_150",
    "I_200",
    "I_250",
    "I_300",
    "I_400",
    "I_500",
    "I_600",
    "I_700",
    "I_800",
    "I_900",
    "I_1000",
]

GRUPOS: dict[str, dict[str, str]] = {
    "Busca Tabu: aleatoriedade na gulosa e tamanho da lista": {
        "G-TS-n2flex": "TS gulosa, lista 8",
        "G-TS-n2flex-tabu_jc20": "TS gulosa, lista (J+C)/20",
        "T-TS-n2flex": "TS desempate aleatório, lista 8",
        "T-TS-n2flex-tabu_jc20": "TS desempate aleatório, lista (J+C)/20",
    },
    "PSO: o que a partícula codifica": {
        "G-PSO-Y-w_9to4_lin": "PSO-Y",
        "G-PSO-YP-w_9to4_lin": "PSO-YP",
        "G-PSO-YPL-w_9to4_lin": "PSO-YPL",
        "G-PSO-YPL-w_9to4_lin-close": "PSO-YPL + fechamento",
    },
    "PSO-YP: número de partículas": {
        "G-PSO-YP-w_9to4_lin": "30 partículas",
        "G-PSO-YP-w_9to4_lin-p50": "50 partículas",
        "G-PSO-YP-w_9to4_lin-p100": "100 partículas",
    },
    "Melhor de cada família": {
        "T-TS-n2flex": "TS desempate aleatório, lista 8",
        "G-TS-n2flex": "TS gulosa, lista 8",
        "G-PSO-YPL-w_9to4_lin-close": "PSO-YPL + fechamento",
    },
}

ABLACOES: list[tuple[str, str, str]] = [
    ("G-PSO-YPL-w_7_const", "G-PSO-YPL-w_9to4_lin", "inércia constante 0,7"),
    ("G-PSO-YPL-w_9to4_exp", "G-PSO-YPL-w_9to4_lin", "inércia 0,9→0,4 exponencial"),
    ("G-PSO-YPL-w_9to4_quad", "G-PSO-YPL-w_9to4_lin", "inércia 0,9→0,4 quadrática"),
    ("G-PSO-YPL-w_adapt", "G-PSO-YPL-w_9to4_lin", "inércia adaptativa"),
    ("G-PSO-YPL-w_9to4_lin-coef_lin", "G-PSO-YPL-w_9to4_lin", "c1, c2 variando no tempo"),
    ("G-PSO-YPL-w_9to4_lin-restart", "G-PSO-YPL-w_9to4_lin", "reinício do enxame"),
    ("G-PSO-YPL-w_9to4_lin-bin_vel", "G-PSO-YPL-w_9to4_lin", "abertura pela sig(v) (PSO binário)"),
    ("G-PSO-YPL-w_9to4_lin-relink", "G-PSO-YPL-w_9to4_lin", "relink nas aberturas durante a busca"),
    ("G-PSO-YPL-w_adapt-close-restart", "G-PSO-YPL-w_9to4_lin", "adaptativa + fechamento + reinício"),
    ("D-PSO-YPL-w_9to4_lin", "G-PSO-YPL-w_9to4_lin", "semente gulosa por demanda (D)"),
    ("R-PSO-YPL-w_9to4_lin", "G-PSO-YPL-w_9to4_lin", "semente aleatória (R)"),
    ("G-PSO-Y-w_9to4_lin-ord_cost", "G-PSO-Y-w_9to4_lin", "PSO-Y: ordem por custo, não por demanda"),
    ("G-PSO-YP-w_9to4_lin-t110", "G-PSO-YP-w_9to4_lin", "PSO-YP com 1,1·J s (tempo do PR)"),
    ("G-PSO-YP-w_9to4_lin-pr", "G-PSO-YP-w_9to4_lin", "PSO-YP + path relinking"),
    ("G-PSO-YP-w_9to4_lin-pr", "G-PSO-YP-w_9to4_lin-t110", "PSO-YP + PR contra PSO-YP com 1,1·J s"),
    ("G-PSO-YP-w_9to4_lin-pr_per", "G-PSO-YP-w_9to4_lin-pr", "PR periódico (1/4, 2/4, 3/4 e fim)"),
    ("G-PSO-YP-w_9to4_lin-pr_rand", "G-PSO-YP-w_9to4_lin-pr", "PR com guia sorteada"),
    ("G-PSO-YP-w_9to4_lin-pr_e5", "G-PSO-YP-w_9to4_lin-pr", "elite de 5"),
    ("G-PSO-YP-w_9to4_lin-pr_e50", "G-PSO-YP-w_9to4_lin-pr", "elite de 50"),
    ("G-TS", "G-TS-n2flex", "TS com N2 só total"),
    ("G-TS-n22", "G-TS-n2flex", "TS com N2 total e parcial separados"),
    ("D-TS", "G-TS", "TS partindo da gulosa por demanda (D)"),
    ("R-TS", "G-TS", "TS partindo de solução aleatória (R)"),
    ("G-TS-relink", "G-TS", "TS + relink nas aberturas"),
]


def _ler() -> pd.DataFrame:
    """Lê o sumário e acrescenta o melhor conhecido de cada instância (menor Best entre todas as variantes)."""
    d = pd.read_csv(SUMARIO)
    d = d[d["Viáveis"] > 0].copy()
    d["Ref"] = d.groupby("Inst")["Best"].transform("min")
    return d


def _pct(x: float) -> str:
    return f"{x:.2f}%"


def _tabela_grupo(d: pd.DataFrame, variantes: dict[str, str]) -> str:
    """Desvio médio para o melhor conhecido e vitórias por instância (Best e Avg), uma linha por variante."""
    sub = d[d["MH"].isin(variantes) & d["Inst"].isin(INSTANCIAS)]
    best = sub.pivot(index="Inst", columns="MH", values="Best")
    avg = sub.pivot(index="Inst", columns="MH", values="Avg")
    ref = sub.groupby("Inst")["Ref"].first()
    comuns = best.dropna().index
    best, avg, ref = best.loc[comuns], avg.loc[comuns], ref.loc[comuns]
    # vitórias: a variante de menor valor na instância (empates contam para todas as empatadas)
    vit_best = best.eq(best.min(axis=1), axis=0).sum()
    vit_avg = avg.eq(avg.min(axis=1), axis=0).sum()
    linhas = [
        f"| Variante | Desvio do Best | Desvio do Avg | Vitórias Best | Vitórias Avg |",
        "|---|---:|---:|---:|---:|",
    ]
    for mh, rotulo in variantes.items():
        db = ((best[mh] - ref) / ref * 100).mean()
        da = ((avg[mh] - ref) / ref * 100).mean()
        linhas.append(
            f"| {rotulo} (`{mh}`) | {_pct(db)} | {_pct(da)} | {vit_best[mh]}/{len(comuns)} | {vit_avg[mh]}/{len(comuns)} |"
        )
    return "\n".join(linhas)


def _tabela_ablacoes(d: pd.DataFrame) -> str:
    """Cada ablação contra o seu baseline: diferença média do Avg e vitórias no Avg, nas instâncias em comum."""
    linhas = [
        "| Mudança | Variante | Baseline | Inst. | Δ Avg médio | Vitórias Avg |",
        "|---|---|---|---:|---:|---:|",
    ]
    for var, base, rotulo in ABLACOES:
        a = d[d["MH"] == var].set_index("Inst")["Avg"]
        b = d[d["MH"] == base].set_index("Inst")["Avg"]
        comuns = a.index.intersection(b.index)
        if len(comuns) == 0:
            continue
        delta = ((a[comuns] - b[comuns]) / b[comuns] * 100).mean()
        vit = int((a[comuns] < b[comuns]).sum())
        linhas.append(f"| {rotulo} | `{var}` | `{base}` | {len(comuns)} | {delta:+.2f}% | {vit}/{len(comuns)} |")
    return "\n".join(linhas)


def _tabela_best(d: pd.DataFrame, variantes: dict[str, str]) -> str:
    """Best de cada variante em cada instância; o menor da linha em negrito."""
    sub = d[d["MH"].isin(variantes)]
    best = sub.pivot(index="Inst", columns="MH", values="Best").reindex(INSTANCIAS)[list(variantes)]
    cab = "| Instância | " + " | ".join(variantes.values()) + " |"
    linhas = [cab, "|---|" + "---:|" * len(variantes)]
    for inst, linha in best.iterrows():
        menor = linha.min()
        celulas = [f"**{int(v)}**" if v == menor else f"{int(v)}" for v in linha]
        linhas.append(f"| {inst} | " + " | ".join(celulas) + " |")
    return "\n".join(linhas)


def _resumo_pr() -> str:
    """Resume ``docs/experiments/path_relinking_mh_vs_pr.md`` (custo da MH contra custo depois do PR, na mesma rodada)."""
    linhas = [l for l in PR_MH.read_text(encoding="utf-8").splitlines() if l.startswith("| I_")]
    tabela = pd.DataFrame(
        [[c.strip() for c in l.strip("|").split("|")] for l in linhas],
        columns=["Inst", "Var", "Rodadas", "MH", "PR", "Ganho", "Melhorou", "Piorou"],
    )
    for c in ["Rodadas", "MH", "PR", "Melhorou", "Piorou"]:
        tabela[c] = tabela[c].astype(int)
    tabela["Ganho"] = tabela["Ganho"].str.rstrip("%").astype(float)
    saida = [
        "| Metaheurística | Rodadas | Melhorou | Piorou | Ganho médio | Maior ganho médio (instância) |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for var, nome in [("PSO", "PSO-YP + PR"), ("TS", "TS + PR")]:
        t = tabela[tabela["Var"] == var]
        topo = t.loc[t["Ganho"].idxmax()]
        saida.append(
            f"| {nome} | {t['Rodadas'].sum()} | {t['Melhorou'].sum()} | {t['Piorou'].sum()} | "
            f"{t['Ganho'].mean():.3f}% | {topo['Ganho']:.3f}% ({topo['Inst']}) |"
        )
    return "Fonte: `docs/experiments/path_relinking_mh_vs_pr.md`.\n\n" + "\n".join(saida)


def main() -> None:
    """Gera ``docs/presentation/results.md``."""
    d = _ler()
    partes = [
        "<!-- Gerado por `uv run python docs/presentation/scripts/make_presentation_tables.py` a partir de "
        "data/outputs/tables/summary.csv. Não edite à mão. -->",
        "",
        "# Resultados para a apresentação",
        "",
        "Desvio = (valor − melhor conhecido) / melhor conhecido, em média sobre as instâncias, onde o melhor conhecido "
        "é o menor Best entre **todas** as 40 variantes naquela instância. Best = melhor custo em 10 rodadas; "
        "Avg = média das 10 rodadas. Vitórias contam empates para todas as empatadas.",
        "",
    ]
    for titulo, variantes in GRUPOS.items():
        partes += [f"## {titulo}", "", _tabela_grupo(d, variantes), ""]
    partes += [
        "## Path relinking (mesma rodada, antes e depois)",
        "",
        _resumo_pr(),
        "",
        "## Ablações (cada mudança contra o seu baseline)",
        "",
        "Δ Avg < 0 é melhora.",
        "",
        _tabela_ablacoes(d),
        "",
        "## Apêndice: Best por instância",
        "",
        _tabela_best(d, GRUPOS["Melhor de cada família"] | GRUPOS["PSO: o que a partícula codifica"]),
        "",
    ]
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text("\n".join(partes), encoding="utf-8", newline="\n")
    print(f"escrito {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
