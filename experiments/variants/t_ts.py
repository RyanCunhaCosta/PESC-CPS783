"""Busca Tabu partindo da gulosa com desempate aleatório.

Hipótese: H15 (experiments/hypotheses.md)
Baseline: G-TS
Diferença: construtiva `T` (gulosa com os empates sorteados com a semente) em vez da gulosa `G` (empates pelo índice).
Autor: Ryan Costa, 2026-12-05

Nocional
    A Busca Tabu é determinística, então partir da gulosa dá sempre o mesmo resultado (Std = 0), e partir da aleatória
    (R-TS) dá diversidade, mas com pontos de partida bem piores. Os custos de transporte são inteiros e se repetem muito
    (de 45% das entradas na I_50 a 95% na I_1000), então a gulosa resolve a maioria dos empates pelo índice. Sortear os
    empates dá pontos de partida tão bons quanto a gulosa (o critério é o mesmo) e diferentes entre si: nas instâncias
    do trabalho, 10 sementes dão 10 custos iniciais distintos, na faixa de ±1% do custo da gulosa.

Objetivo
    Verificar se várias partidas boas e diversas melhoram o melhor resultado da Busca Tabu em relação a uma partida
    gulosa única (H15), e se o Avg acompanha o G-TS.

Implementação
    `CONSTRUTIVA = gulosa_desempate` (src/heuristics/constructive/greedy_tiebreak.py): as facilidades são abertas por
    custo fixo/capacidade e os clientes de cada facilidade são atendidos por custo de transporte, ambos com os empates
    desfeitos por um sorteio feito com a semente da rodada. Parâmetros iguais aos do G-TS.

Referências
    - Gulosa do enunciado, com a regra do notebook do Renan (src/heuristics/constructive/greedy.py).
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa_desempate
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "T-TS"

CONSTRUTIVA = gulosa_desempate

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
