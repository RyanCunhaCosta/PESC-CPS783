"""Busca Tabu com troca única, total ou parcial, para cada par de clientes.

Hipótese: H14 (experiments/hypotheses.md)
Baseline: G-TS-n22
Diferença: em vez de N2 e N2_2 como movimentos separados, cada par de clientes e facilidades tem uma única troca, a
melhor entre a total e a parcial.
Autor: Ryan Costa, 2026-12-05

Nocional
    O G-TS-n22 soma a troca total (N2) e a parcial (N2_2) à vizinhança, então um par de cargas diferentes tem dois
    movimentos. A parcial é a total sem a realocação do excedente |a - b| (as cargas das facilidades não mudam), e só
    ela é válida quando a total estoura uma capacidade. Escolher a melhor das duas para cada par mantém essa cobertura
    com uma vizinhança menor, o que deixa a escolha do próximo movimento mais barata. A avaliação é feita numa só
    passada, e não em duas. Em troca, perde-se a segunda melhor opção do par (por exemplo, quando a melhor é tabu e
    a outra não).

Objetivo
    Verificar se a troca única supera as trocas separadas (G-TS-n22) no mesmo tempo, e se acompanha o G-TS (H14).

Implementação
    `troca_flexivel=True` (flexible_swap.py): para cada par de entradas com carga, valem a troca total (N2) e a parcial
    (N2_2, só quando as cargas diferem); fica a de menor delta, e a total em caso de empate. Quando só uma é válida,
    fica a que existe. Os movimentos mantêm a notação de 4 posições (total) e 5 posições (parcial), então a lista tabu
    e a aplicação do movimento são as mesmas. Não pode ser usada junto com `vizinhanca_n22`.

Referências
    - Resultado do piloto de H11 (G-TS-n22): melhorou o custo na I_50 e na I_300, mas perdeu na I_1000 por fazer
      3 a 4 vezes menos iterações por segundo.
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "G-TS-n2flex"

CONSTRUTIVA = gulosa

PARAMETROS = ParametrosTS(
    tamanho_lista_tabu=8,
    divisor_lista_tabu=None,
    max_iter=None,
    max_iter_sem_melhoria=None,
    vizinhanca_n22=False,
    troca_flexivel=True,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
