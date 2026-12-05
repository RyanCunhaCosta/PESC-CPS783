"""PSO híbrido com a parte binária atualizada pela velocidade.

Hipótese: H10 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: a abertura é sorteada por `sig(v)` (velocidade), em vez de `sig(x)` (posição).
Autor: Ryan Costa, 2026-12-04

Nocional
    É a forma do PSO binário clássico: a velocidade vira a probabilidade de o bit valer 1. No repositório, a
    sigmoide é aplicada à posição, que é limitada por `xlim`. O efeito sobre a dinâmica é relevante, mas o
    sentido não é certo.

Objetivo
    Verificar se atualizar a abertura por `sig(v)` supera `sig(x)` (H10).

Implementação
    `abertura_por_velocidade=True`: o bloco de abertura da posição guarda o bit (0 ou 1), sorteado com probabilidade
    sig(v) depois de cada movimento (PSO binário clássico). pbest e gbest guardam esses bits e a velocidade
    continua a equação padrão. A semente começa com os bits da solução da construtiva. O bloco de prioridade
    segue contínuo. `vmax` e `xlim` ficam como estão (não foram recalibrados).

Referências
    - Checklist do colega do projeto (anotações de planejamento), item correspondente.
    - Jordehi, A. R.; Jasni, J. (2015). Particle swarm optimisation for discrete optimisation problems: a
      review. Artificial Intelligence Review, 43, 243-258 (seção 3.2.1). Arquivo: docs/articles/Particle
      swarm optimisation for discrete optimisation.pdf
    - Kennedy, J.; Eberhart, R. (1997). A discrete binary version of the particle swarm algorithm. Proc.
      IEEE SMC, 4104-4108. Arquivo:
      docs/articles/A_discrete_binary_version_of_the_particle_swarm_algorithm.pdf
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_9to4_lin-bin_vel"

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
    abertura_por_velocidade=True,
    busca_local=True,
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=None,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
