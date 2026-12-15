"""G-PSO-YP com path relinking e guia sorteada.

Hipótese: H21 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin-pr
Diferença: a guia é sorteada entre as outras soluções da elite, em vez de ser a mais distante da inicial
    (path_relinking.guia).
Autor: Ryan Costa, 2026-12-11

Nocional
    A guia mais distante dá o caminho mais longo. Se a guia sorteada render o mesmo, a escolha do documento não importa.

Objetivo
    Verificar se a regra da guia mais distante contribui para o ganho do path relinking.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin_pr as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import PathRelinking

NOME = "G-PSO-YP-w_9to4_lin-pr_rand"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, path_relinking=PathRelinking(guia="aleatoria"))
