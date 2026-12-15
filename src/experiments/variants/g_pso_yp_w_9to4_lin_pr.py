"""G-PSO-YP com path relinking ao fim da busca.

Hipótese: H18 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin
Diferença: depois do prazo J, o path relinking sobre a elite usa até J/10 segundos a mais (path_relinking passa de False
para True).
Autor: Ryan Costa, 2026-12-10

Nocional
    Cada vez que o gbest melhora, a solução entra na elite. O caminho da melhor solução até a mais distante da elite
    explora soluções que o enxame, guiado pelo gbest, não decodifica.

Objetivo
    Verificar se o path relinking melhora a solução que o PSO-YP (30 partículas, sem busca local) entrega ao fim de J,
    nas instâncias grandes (I_500, I_700 e I_1000).

Implementação
    `path_relinking=True`: a elite (até 20 soluções distintas, começando pela gulosa) recebe cada solução que melhora o
    melhor custo da busca. Ao fim do prazo J, o path relinking caminha da melhor solução da elite até a mais distante
    dela com os movimentos direcionais N1_R e N2_R (`src/heuristics/relinking/`), por até J/10 segundos. A rodada
    dura até 1,1 J. `extras["path_relinking"]` guarda o custo ao fim de J (`custo_mh`) e depois do path relinking
    (`custo_pr`), para medir o ganho na mesma rodada.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from dataclasses import replace

from src.experiments.variants import g_pso_yp_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import PathRelinking

NOME = "G-PSO-YP-w_9to4_lin-pr"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, path_relinking=PathRelinking())
