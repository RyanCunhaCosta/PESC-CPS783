"""G-PSO-YP com path relinking e elite de 5 soluções.

Hipótese: H21 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin-pr
Diferença: a capacidade da elite passa de 20 para 5 (path_relinking.elite).
Autor: Ryan Costa, 2026-12-11

Nocional
    Uma elite menor guarda só as soluções mais recentes e melhores, que tendem a ser parecidas; o caminho fica mais
    curto.

Objetivo
    Medir a sensibilidade do path relinking ao tamanho da elite.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin_pr as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import PathRelinking

NOME = "G-PSO-YP-w_9to4_lin-pr_e5"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, path_relinking=PathRelinking(elite=5))
