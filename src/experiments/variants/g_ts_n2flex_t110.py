"""G-TS-n2flex com prazo de 1,1 J, sem path relinking (controle de tempo).

Hipótese: H19 (experiments/hypotheses.md)
Baseline: G-TS-n2flex
Diferença: o prazo passa de J para 1,1 J (o mesmo tempo total das variantes com path relinking).
Autor: Ryan Costa, 2026-12-11

Nocional
    O path relinking usa até J/10 segundos a mais. Se a Busca Tabu simples, com o mesmo tempo total, chegar ao mesmo custo, o ganho atribuído ao path relinking era só tempo extra.

Objetivo
    Servir de controle de tempo para `G-TS-n2flex-pr`: comparar o custo em 1,1 J sem path relinking com o custo depois do path relinking.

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

NOME = "G-TS-n2flex-t110"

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
    path_relinking=False,
)

FATOR_DO_PRAZO = 1.1

PROTOCOLO = {"fator_do_prazo": FATOR_DO_PRAZO}


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite * FATOR_DO_PRAZO)
