"""PSO só com a abertura das facilidades e ordem fixa de clientes por custo.

Hipótese: H2 (experiments/hypotheses.md)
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

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-Y-w_9to4_lin-ord_cost"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosPSO(
    n_particulas=30,
    max_iter=None,
    max_sem_melhoria=None,
    w_inicial=0.9,
    w_final=0.4,
    forma_inercia='lin',
    c1=2.0,
    c1_final=2.0,
    c2=2.0,
    c2_final=2.0,
    vmax=4.0,
    xlim=10.0,
    usar_prioridade=False,
    ordem_fixa='custo',
    abertura_por_velocidade=False,
    busca_local=False,
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
