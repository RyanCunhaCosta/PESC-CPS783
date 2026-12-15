"""G-PSO-YP com path relinking dentro da busca, além do final.

Hipótese: H22 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin-pr
Diferença: três path relinkings dentro do prazo J (a 25%, 50% e 75%, até J/40 cada) além do final; a solução melhor
    entra no enxame (path_relinking.periodicos = 3).
Autor: Ryan Costa, 2026-12-11

Nocional
    O path relinking só no fim não influencia o enxame. Dentro da busca, uma solução melhor vira o gbest e guia as
    partículas.

Objetivo
    Verificar se usar o path relinking ao longo da busca rende mais que usá-lo só no fim, com o mesmo tempo total de 1,1
    J.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin_pr as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import PathRelinking

NOME = "G-PSO-YP-w_9to4_lin-pr_per"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, path_relinking=PathRelinking(periodicos=3))
