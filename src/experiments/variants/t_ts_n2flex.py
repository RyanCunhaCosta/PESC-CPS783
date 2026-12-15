"""Busca Tabu com troca única, partindo da gulosa com desempate aleatório.

Hipótese: H15 (docs/experiments/hypotheses.md)
Baseline: G-TS-n2flex
Diferença: a gulosa inicial tem os empates sorteados com a semente (`T`), em vez de resolvidos pelo índice.
Autor: Ryan Costa, 2026-12-07

Nocional
    Combina a troca única, total ou parcial (`n2flex`), com a partida gulosa de empates sorteados (`T`), que dá
    soluções iniciais diferentes entre as sementes.

Objetivo
    Verificar se o desempate sorteado muda o resultado da troca única (H15).

Implementação
    `troca_flexivel=True`, construtiva `gulosa_desempate` e lista tabu com 8 posições.

Referências
    - Glover, F.; Laguna, M. (1997). Tabu Search. Kluwer.
"""

from src.experiments.variants import g_ts_n2flex as baseline
from src.heuristics.constructive import gulosa_desempate

NOME = "T-TS-n2flex"

CONSTRUTIVA = gulosa_desempate

PARAMETROS = baseline.PARAMETROS
