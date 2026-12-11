"""G-PSO-YP com path relinking dentro da busca, além do final.

Hipótese: H22 (experiments/hypotheses.md)
Baseline: G-PSO-YP-w_9to4_lin-pr
Diferença: três path relinkings dentro do prazo J (a 25%, 50% e 75%, até J/40 cada) além do final; a solução melhor entra no enxame (pr_periodico = 3).
Autor: Ryan Costa, 2026-12-11

Nocional
    O path relinking só no fim não influencia o enxame. Dentro da busca, uma solução melhor vira o gbest e guia as partículas.

Objetivo
    Verificar se usar o path relinking ao longo da busca rende mais que usá-lo só no fim, com o mesmo tempo total de 1,1 J.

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

NOME = "G-PSO-YP-w_9to4_lin-pr_per"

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
    path_relinking=True,
    pr_periodico=3,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
