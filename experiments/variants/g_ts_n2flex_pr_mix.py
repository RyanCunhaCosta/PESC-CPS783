"""G-TS-n2flex com path relinking sobre a elite de três configurações da Busca Tabu.

Hipótese: H20 (experiments/hypotheses.md)
Baseline: G-TS-n2flex-pr
Diferença: o prazo J é dividido em três etapas (n2flex, n2flex com lista tabu (J+C)/20 e n22) que alimentam a mesma elite; o path relinking final usa até J/10 a mais.
Autor: Ryan Costa, 2026-12-11

Nocional
    Uma Busca Tabu determinística entrega uma elite quase uniforme (diferença de ~180 na I_500), e o path relinking não tem por onde andar. Configurações diferentes caem em regiões diferentes.

Objetivo
    Verificar se a diversidade da elite faz o path relinking melhorar a Busca Tabu, apesar de cada etapa ter só J/3.

Implementação
    Cada etapa roda a Busca Tabu a partir da gulosa por J/3 segundos e oferece as melhorias à elite compartilhada (`elite_compartilhada`). O resultado é o da melhor etapa, melhorado pelo path relinking. `extras["etapas"]` guarda o custo de cada etapa e `extras["path_relinking"]` o custo antes e depois do path relinking.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from dataclasses import replace

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.tabu_search.algorithm import busca_tabu
from src.metaheuristics.tabu_search.parameters import ParametrosTS
from src.heuristics.path_relinking.combined import relinking_das_etapas
from src.heuristics.path_relinking.elite import ListaElite

NOME = "G-TS-n2flex-pr_mix"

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

ETAPAS = (
    PARAMETROS,
    replace(PARAMETROS, tamanho_lista_tabu=None, divisor_lista_tabu=20),
    replace(PARAMETROS, vizinhanca_n22=True, troca_flexivel=False),
)

PROTOCOLO = {"etapas": "TS n2flex; TS n2flex com tabu_jc20; TS n22 (J/3 cada)"}


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    elite = ListaElite(PARAMETROS.pr_elite)
    etapas = [
        busca_tabu(inst, p, CONSTRUTIVA, semente, tempo_limite / len(ETAPAS), elite_compartilhada=elite) for p in ETAPAS
    ]
    return relinking_das_etapas(inst, elite, etapas, tempo_limite)
