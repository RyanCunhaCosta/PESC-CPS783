"""Busca Tabu com path relinking entre soluções elite.

Hipótese: H12 (docs/experiments/hypotheses.md)
Baseline: G-TS
Diferença: aplica path relinking entre soluções elite visitadas pela Busca Tabu.
Autor: Ryan Costa, 2026-12-04

Nocional
    Guardar soluções elite durante a busca e explorar o caminho entre elas é a ligação clássica entre busca
    tabu e path relinking (memória adaptativa).

Objetivo
    Verificar se o path relinking melhora a Busca Tabu (H12).

Implementação
    Path relinking (src/heuristics/relinking/opening_space.py) a cada 10 iterações: um arquivo guarda as 5 melhores
    soluções
    distintas visitadas; o caminho vai de uma elite sorteada à melhor no vetor de abertura, com até 10 pontos
    decodificados pelo decodificador do PSO (ordem fixa por demanda). Se um ponto superar a melhor solução, a
    busca continua dele. Os acertos ficam em `extras["relinks_melhores"]`.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control
      and Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Glover, F. A Template for Scatter Search and Path Relinking. Arquivo: docs/articles/path relinking
      97.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_ts as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.parameters import RelinkAberturas

NOME = "G-TS-relink"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, relink=RelinkAberturas(periodo=10))
