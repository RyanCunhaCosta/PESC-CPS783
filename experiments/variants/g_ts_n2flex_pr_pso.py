"""G-TS-n2flex com path relinking sobre a elite da Busca Tabu e do PSO.

Hipótese: H20 (experiments/hypotheses.md)
Baseline: G-TS-n2flex-pr
Diferença: metade do prazo J é da Busca Tabu e metade do PSO-YP; os dois alimentam a mesma elite e o path relinking final usa até J/10 a mais.
Autor: Ryan Costa, 2026-12-11

Nocional
    A elite do PSO é diversa e a da Busca Tabu é uniforme. Caminhar entre soluções das duas famílias pode achar soluções que nenhuma das duas visita.

Objetivo
    Verificar se o path relinking entre a elite da Busca Tabu e a do PSO melhora o custo em relação às duas metaheurísticas, cada uma com J/2.

Implementação
    Etapa 1: Busca Tabu (n2flex) por J/2. Etapa 2: PSO-YP (30 partículas, sem busca local) por J/2. Ambas oferecem as melhorias à mesma elite. O algoritmo do nome é o da etapa principal; a variante é híbrida.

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
from src.heuristics.path_relinking.combined import relinking_das_etapas
from src.heuristics.path_relinking.elite import ListaElite
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-TS-n2flex-pr_pso"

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

PARAMETROS_PSO = ParametrosPSO(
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
)

PROTOCOLO = {"etapas": "TS n2flex (J/2); PSO-YP (J/2)"}


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    elite = ListaElite(PARAMETROS.pr_elite)
    etapa_ts = busca_tabu(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite / 2, elite_compartilhada=elite)
    etapa_pso = pso(inst, PARAMETROS_PSO, CONSTRUTIVA, semente, tempo_limite / 2, elite_compartilhada=elite)
    return relinking_das_etapas(inst, elite, [etapa_ts, etapa_pso], tempo_limite)
