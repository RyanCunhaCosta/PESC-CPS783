"""Parâmetros usados pelos testes (parada por iterações, como na v2 do notebook e na toy)."""

from dataclasses import replace

from src.metaheuristics.pso.parameters import BuscaLocalGbest, Codificacao, Dinamica, ParametrosPSO
from src.metaheuristics.tabu_search.parameters import ParametrosTS

DINAMICA = Dinamica(
    w_inicial=0.9, w_final=0.4, forma_inercia="lin", c1=2.0, c1_final=2.0, c2=2.0, c2_final=2.0, vmax=4.0, xlim=10.0
)
"""A dinâmica de todas as variantes de referência (Shi e Eberhart, 1998; slides do tema 10)."""

BUSCA_LOCAL = BuscaLocalGbest(passadas=5, fechamento=False)


def pso_iteracoes(usar_prioridade: bool, busca_local: bool) -> ParametrosPSO:
    """PSO com parada por iterações (300, ou 50 sem melhora), como na toy."""
    return ParametrosPSO(
        n_particulas=30,
        max_iter=300,
        max_sem_melhoria=50,
        dinamica=DINAMICA,
        codificacao=Codificacao(usar_prioridade=usar_prioridade, ordem_fixa="demanda", abertura_por_velocidade=False),
        busca_local=BUSCA_LOCAL if busca_local else None,
    )


def pso_por_tempo(p: ParametrosPSO, **mudancas: object) -> ParametrosPSO:
    """Mesma configuração, com parada só por tempo e as mudanças pedidas."""
    return replace(p, max_iter=None, max_sem_melhoria=None, **mudancas)


TS_V2 = ParametrosTS(
    tamanho_lista_tabu=8,
    divisor_lista_tabu=None,
    max_iter=300,
    max_iter_sem_melhoria=50,
    vizinhanca_n22=False,
    troca_flexivel=False,
)
"""Parâmetros da v2 do notebook do Renan (parada por iterações)."""
