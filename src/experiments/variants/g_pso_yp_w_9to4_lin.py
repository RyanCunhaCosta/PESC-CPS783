"""PSO com abertura e prioridade dos clientes (chaves aleatórias).

Hipótese: nenhuma (ablação da estrutura: efeito da prioridade)
Baseline: G-PSO-Y-w_9to4_lin
Diferença: a partícula ganha o bloco de prioridade dos clientes (usar_prioridade passa de False para True).
Autor: equipe do projeto (repositório inicial); migrado para experiments/ em 2026-12-04

Nocional
    A partícula ganha um segundo bloco com uma chave aleatória por cliente (random keys, Bean 1994):
    ordenar os clientes pelo valor da chave dá a ordem de atendimento do decodificador. O PSO passa a
    buscar também a ordem, que decide quem fica com a capacidade das facilidades baratas e como os
    conflitos se resolvem.

Objetivo
    Medir o efeito de buscar a ordem de atendimento dos clientes (Y → YP).

Referências
    - Kennedy, J.; Eberhart, R. (1995). Particle swarm optimization. Proc. IEEE ICNN, 1942-1948.
    - Kennedy, J.; Eberhart, R. (1997). A discrete binary version of the particle swarm algorithm.
      Proc. IEEE SMC, 4104-4108.
    - Shi, Y.; Eberhart, R. (1998). A modified particle swarm optimizer. Proc. IEEE ICEC, 69-73.
    - Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and optimization.
      ORSA Journal on Computing, 6(2), 154-160.
"""

from dataclasses import replace

from src.experiments.variants import g_pso_y_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-YP-w_9to4_lin"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, codificacao=replace(baseline.PARAMETROS.codificacao, usar_prioridade=True))
