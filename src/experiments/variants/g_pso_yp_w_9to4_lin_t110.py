"""G-PSO-YP com prazo de 1,1 J, sem path relinking (controle de tempo).

Hipótese: H19 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin
Diferença: o prazo passa de J para 1,1 J (o mesmo tempo total de `-pr`).
Autor: Ryan Costa, 2026-12-11

Nocional
    O path relinking usa até J/10 segundos a mais. Se o PSO simples, com o mesmo tempo total, chegar ao mesmo custo, o
    ganho do path relinking era só tempo extra.

Objetivo
    Servir de controle de tempo para `G-PSO-YP-w_9to4_lin-pr`.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.experiments.variants import g_pso_yp_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso

NOME = "G-PSO-YP-w_9to4_lin-t110"

CONSTRUTIVA = gulosa

PARAMETROS = baseline.PARAMETROS

FATOR_DO_PRAZO = 1.1

PROTOCOLO = {"fator_do_prazo": FATOR_DO_PRAZO}


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite * FATOR_DO_PRAZO)
