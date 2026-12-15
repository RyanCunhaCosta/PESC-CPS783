"""PSO só com a abertura das facilidades e ordem fixa de clientes por custo.

Hipótese: H2 (docs/experiments/hypotheses.md)
Baseline: G-PSO-Y-w_9to4_lin
Diferença: ordem fixa de atendimento por custo de transporte, em vez de por demanda decrescente.
Autor: Ryan Costa, 2026-12-04

Nocional
    Imita a regra da gulosa: para cada facilidade, os clientes mais baratos vêm primeiro. O Y atual ordena
    por demanda decrescente e ignora o custo de transporte, o que pode ser ruim para o custo final.

Objetivo
    Medir se a ordem por custo melhora o PSO-Y (H2). Espera-se melhora sobre o Y, sem alcançar o YP.

Implementação
    `ordem_fixa="custo"` (representation.py): os clientes são atendidos em ordem crescente do menor custo de
    transporte, min_j c_ij. É uma ordem global, uma aproximação da gulosa, que ordena por custo para cada
    facilidade; o decodificador escolhe a facilidade de cada cliente depois.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
    - Lai, C.-M.; Chiu, C.-C.; Liu, W.-C.; Yeh, W.-C. (2019). A novel nondominated sorting simplified swarm
      optimization for multi-stage capacitated facility location problems. Applied Soft Computing, 84,
      105684 (reparos aleatório, por custo e por utilidade). Arquivo: docs/articles/A novel nondominated
      sorting simplified swarm optimization.pdf
"""

from dataclasses import replace

from src.experiments.variants import g_pso_y_w_9to4_lin as baseline
from src.heuristics.constructive import gulosa

NOME = "G-PSO-Y-w_9to4_lin-ord_cost"

CONSTRUTIVA = gulosa

PARAMETROS = replace(baseline.PARAMETROS, codificacao=replace(baseline.PARAMETROS.codificacao, ordem_fixa="custo"))
