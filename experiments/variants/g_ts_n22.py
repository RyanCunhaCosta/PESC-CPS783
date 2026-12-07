"""Busca Tabu com a vizinhança N2_2.

Hipótese: H11 (experiments/hypotheses.md)
Baseline: G-TS
Diferença: inclui a vizinhança N2_2 na avaliação da vizinhança.
Autor: Ryan Costa, 2026-12-04

Nocional
    Mais movimentos permitem escapar de ótimos locais com facilidades cheias, como acontece na toy com a troca
    parcial. A troca parcial (N2_2) troca q unidades iguais entre dois clientes e duas facilidades, sem alterar as
    cargas das facilidades. Uma vizinhança maior também torna cada iteração mais cara.

Objetivo
    Verificar se acrescentar o N2_2 melhora a Busca Tabu (H11).

Implementação
    `vizinhanca_n22=True`: a vizinhança inclui a troca parcial (partial_swap.py, N2_2) além de N1 e N2.
    Decisão: N2_2 é a troca parcial, a variante do N2 que o repositório já tinha (usada só na busca local do PSO).
    O movimento é `(c1, c2, f1, f2, q)` com q = min das duas cargas, gerado só quando as cargas diferem.

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "G-TS-n22"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosTS(
    tamanho_lista_tabu=8,
    divisor_lista_tabu=None,
    max_iter=None,
    max_iter_sem_melhoria=None,
    vizinhanca_n22=True,
    troca_flexivel=False,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
