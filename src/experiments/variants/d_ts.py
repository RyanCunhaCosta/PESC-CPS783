"""Busca Tabu partindo da gulosa por demanda decrescente.

Hipótese: H1 (docs/experiments/hypotheses.md)
Baseline: G-TS
Diferença: construtiva `D` (gulosa por demanda decrescente) em vez de `G` (gulosa por custo de transporte).
Autor: Ryan Costa, 2026-12-04

Nocional
    Como a Busca Tabu é determinística, o resultado depende só do ponto de partida. Uma gulosa que atende
    primeiro os clientes de maior demanda deve dar uma solução inicial com menos clientes divididos e
    vizinhanças mais úteis.

Objetivo
    Medir se a gulosa por demanda dá soluções finais melhores que a gulosa por custo na Busca Tabu (H1).

Implementação
    Construtiva `demanda` (src/heuristics/constructive/greedy.py): abre as facilidades por custo fixo por
    capacidade e atende os clientes por demanda decrescente. Mesmos parâmetros do G-TS.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
"""

from src.experiments.variants import g_ts as baseline
from src.heuristics.constructive import demanda

NOME = "D-TS"

CONSTRUTIVA = demanda

PARAMETROS = baseline.PARAMETROS
