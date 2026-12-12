"""PSO híbrido com path relinking entre elites.

Hipótese: H12 (experiments/hypotheses.md)
Baseline: G-PSO-YPL-w_9to4_lin
Diferença: aplica path relinking entre soluções elite (gbest e pbests) sobre o vetor de abertura `y`.
Autor: Ryan Costa, 2026-12-04

Nocional
    Explora o caminho entre boas soluções em busca de soluções intermediárias melhores, de forma
    complementar à busca local. É a maior implementação do plano.

Objetivo
    Verificar se o path relinking melhora o PSO-YPL (H12).

Implementação
    Path relinking (src/heuristics/relinking/opening_space.py) a cada 10 iterações: um arquivo guarda as 5 melhores soluções
    viáveis e distintas vistas; o caminho vai de uma elite sorteada à melhor, trocando no vetor de abertura as
    facilidades em que diferem (ordem sorteada); até 10 pontos intermediários igualmente espaçados são
    decodificados (com a prioridade do gbest). O melhor ponto só entra na melhor solução da rodada, sem voltar ao
    enxame. Os acertos ficam em `extras["relinks_melhores"]`.

Referências
    - Glover, F.; Laguna, M.; Martí, R. (2000). Fundamentals of scatter search and path relinking. Control
      and Cybernetics, 29(3), 653-684. Arquivo: docs/articles/path relinking.pdf
    - Glover, F. A Template for Scatter Search and Path Relinking. Arquivo: docs/articles/path relinking
      97.pdf
"""

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import gulosa
from src.metaheuristics.pso.algorithm import pso
from src.metaheuristics.pso.parameters import ParametrosPSO

NOME = "G-PSO-YPL-w_9to4_lin-relink"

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
    busca_local=True,
    fechamento_na_busca_local=False,
    passadas_busca_local=5,
    reinicio_limite=None,
    reinicio_fracao=0.4,
    relink_periodo=10,
    relink_elites=5,
    relink_pontos=10,
)


def executar(inst: Instance, semente: int, tempo_limite: float) -> ResultadoBusca:
    return pso(inst, PARAMETROS, CONSTRUTIVA, semente, tempo_limite)
