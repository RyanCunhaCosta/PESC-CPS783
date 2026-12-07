"""Busca Tabu partindo da gulosa por demanda decrescente.

Hipótese: H1 (experiments/hypotheses.md)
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
    Construtiva `demanda` (src/heuristics/constructive/demand.py): abre as facilidades por custo fixo por
    capacidade e atende os clientes por demanda decrescente. Mesmos parâmetros do G-TS.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import demanda
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "D-TS"

CONSTRUTIVA = demanda

PARAMETROS = ParametrosTS(
    tamanho_lista_tabu=8,
    divisor_lista_tabu=None,
    max_iter=None,
    max_iter_sem_melhoria=None,
    vizinhanca_n22=False,
    troca_flexivel=False,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
