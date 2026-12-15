"""PSO híbrido com path relinking entre elites.

Hipótese: H12 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: aplica path relinking entre soluções elite (gbest e pbests) sobre o vetor de abertura `y`.
Autor: Ryan Costa, 2026-12-04

Nocional
    Explora o caminho entre boas soluções em busca de soluções intermediárias melhores, de forma
    complementar à busca local. É a maior implementação do plano.

Objetivo
    Verificar se o path relinking melhora o PSO-YPL (H12).

Implementação
    Path relinking (src/heuristics/relinking/opening_space.py) a cada 10 iterações: um arquivo guarda as 5 melhores
    soluções
    viáveis e distintas vistas; o caminho vai de uma elite sorteada à melhor, trocando no vetor de abertura as
    facilidades em que diferem (ordem sorteada); até 10 pontos intermediários igualmente espaçados são
    decodificados (com a prioridade do gbest). O melhor ponto só entra na melhor solução da rodada, sem voltar ao
    enxame. Os acertos ficam em `extras["relinks_melhores"]`.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control
      and Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Glover, F. A Template for Scatter Search and Path Relinking. Arquivo: docs/articles/path relinking
      97.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import RelinkAberturas

NOME = "G-PSO-YPL-w_9to4_lin-relink"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, relink=RelinkAberturas(periodo=10))
