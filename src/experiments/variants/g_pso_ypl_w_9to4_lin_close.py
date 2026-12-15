"""PSO híbrido com busca local de fechamento de facilidade.

Hipótese: H9 (docs/experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a busca local ganha o movimento de fechar uma facilidade e realocar toda a sua demanda.
Autor: Ryan Costa, 2026-12-04

Nocional
    A busca local atual (N1, N2 e troca parcial, em primeira melhora) só reduz o custo fixo ao esvaziar uma
    facilidade cliente a cliente, passando por estados piores que ela rejeita. O fechamento é um movimento
    composto, que atravessa esse vale.

Objetivo
    Verificar se o fechamento reduz o número de facilidades abertas e melhora o Avg do PSO-YPL (H9).

Implementação
    `busca_local.fechamento=True`: a busca local tenta, no fim de cada passada, fechar cada facilidade aberta
    (`fechar_facilidade`, first_improvement_kernel.py). A demanda de cada cliente vai, em partes se preciso, para
    as facilidades abertas de menor custo de transporte com capacidade livre e sem conflito; o fechamento só vale
    se toda a demanda coube e o custo total diminuiu, senão é desfeito.

Referências
    - Al-Arbo, A. A.; Al-Arbo, Y. (2026). Adaptive Random-key Particle Swarm Optimization with DC-closure
      Local Search for a Two-stage Fixed-charge Transportation Benchmark. Int. J. of Intelligent Engineering
      and Systems, 19(4). Arquivo: docs/articles/Adaptive Random-key Particle Swarm Optimization with
      DC-closure LocalSearch for a Two-stage Fixed-charge Transportation Benchmar.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_ypl_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.parameters import BuscaLocalGbest

NOME = "G-PSO-YPL-w_9to4_lin-close"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, busca_local=BuscaLocalGbest(passadas=5, fechamento=True))
