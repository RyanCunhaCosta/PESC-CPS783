"""G-TS-n2flex com path relinking sobre a elite da Busca Tabu e do PSO.

Hipótese: H20 (docs/experiments/hypotheses.md)
Baseline: G-TS-n2flex-pr
Diferença: metade do prazo J é da Busca Tabu e metade do PSO-YP; os dois alimentam a mesma elite e o path relinking
    final usa até J/10 a mais.
Autor: Ryan Costa, 2026-12-11

Nocional
    A elite do PSO é diversa e a da Busca Tabu é uniforme. Caminhar entre soluções das duas famílias pode achar soluções
    que nenhuma das duas visita.

Objetivo
    Verificar se o path relinking entre a elite da Busca Tabu e a do PSO melhora o custo em relação às duas
    metaheurísticas, cada uma com J/2.

Implementação
    Etapa 1: Busca Tabu (n2flex) por J/2. Etapa 2: PSO-YP (30 partículas, sem busca local) por J/2. Ambas oferecem as
    melhorias à mesma elite. O algoritmo do nome é o da etapa principal; a variante é híbrida.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control and
      Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Documento do grupo: Pseudocodigo_Path_Relinking.docx (Renan, 2026-12-09).
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.experiments.variants import g_pso_yp_w_9to4_lin_pr
from src.experiments.variants import g_ts_n2flex_pr as baseline
from src.heuristics.constructive import gulosa
from src.heuristics.relinking.elite import ListaElite
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.stages import relinking_das_etapas
from src.metaheuristics.tabu_search.algorithm import busca_tabu

NOME = "G-TS-n2flex-pr_pso"

CONSTRUTIVA = gulosa

PARAMETROS = baseline.PARAMETROS

PARAMETROS_PSO = g_pso_yp_w_9to4_lin_pr.PARAMETROS
"""A etapa do PSO é o G-PSO-YP-w_9to4_lin-pr (o path relinking final roda uma vez só, sobre a elite das duas etapas)."""

PROTOCOLO = {"etapas": "TS n2flex (J/2); PSO-YP (J/2)"}


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    assert PARAMETROS.path_relinking is not None
    elite = ListaElite(PARAMETROS.path_relinking.elite)
    etapa_ts = busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite / 2, elite_compartilhada=elite)
    etapa_pso = pso(inst, PARAMETROS_PSO, CONSTRUTIVA, semente, tempo_limite / 2, elite_compartilhada=elite)
    return relinking_das_etapas(inst, elite, [etapa_ts, etapa_pso], tempo_limite)
