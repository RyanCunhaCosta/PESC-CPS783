"""G-TS-n2flex com path relinking ao fim da busca.

Hipótese: H18 (experiments/hypotheses.md)
Baseline: G-TS-n2flex
Diferença: depois do prazo J, o path relinking sobre a elite usa até J/10 segundos a mais (path_relinking passa de False
para True).
Autor: Ryan Costa, 2026-12-10

Nocional
    A Busca Tabu determinística fica presa numa região. Soluções elite encontradas ao longo da busca estão em regiões
    diferentes, e o caminho entre a melhor e a mais distante delas passa por soluções que a busca não visitou.

Objetivo
    Verificar se o path relinking melhora a solução que a Busca Tabu entrega ao fim de J, nas instâncias grandes
    (I_500, I_700 e I_1000).

Implementação
    `path_relinking=True`: a elite (até 20 soluções distintas, começando pela gulosa) recebe cada solução que melhora o
    melhor custo da busca. Ao fim do prazo J, o path relinking caminha da melhor solução da elite até a mais distante
    dela com os movimentos direcionais N1_R e N2_R (`src/heuristics/path_relinking/`), por até J/10 segundos. A rodada
    dura até 1,1 J. `extras["path_relinking"]` guarda o custo ao fim de J (`custo_mh`) e depois do path relinking
    (`custo_pr`), para medir o ganho na mesma rodada.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS

NOME = "G-TS-n2flex-pr"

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
    path_relinking=True,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
