"""G-PSO-YP com prazo de 1,1 J, sem path relinking (controle de tempo).

Hipótese: H19 (experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin
Diferença: o prazo passa de J para 1,1 J (o mesmo tempo total de `-pr`).
Autor: Ryan Costa, 2026-12-11

Nocional
    O path relinking usa até J/10 segundos a mais. Se o PSO simples, com o mesmo tempo total, chegar ao mesmo custo, o ganho do path relinking era só tempo extra.

Objetivo
    Servir de controle de tempo para `G-PSO-YP-w_9to4_lin-pr`.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YP-w_9to4_lin-t110"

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
    usar_prioridade=True,
    ordem_fixa='demanda',
    abertura_por_velocidade=False,
    busca_local=False,
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
    path_relinking=False,
)

FATOR_DO_PRAZO = 1.1

PROTOCOLO = {"fator_do_prazo": FATOR_DO_PRAZO}


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite * FATOR_DO_PRAZO)
