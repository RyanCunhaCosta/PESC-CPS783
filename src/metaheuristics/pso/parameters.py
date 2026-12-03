"""Parâmetros do PSO e a origem de cada valor padrão.

- ``n_particulas = 30``: estudo de tamanho do enxame feito durante o desenvolvimento:
  de 10 a 100 partículas, as diferenças não foram estatisticamente significativas.
- ``c1 = c2 = 2,0``: Kennedy e Eberhart (1995); slide 14 do tema 10.
- ``vmax = 4,0``: slide 15 do tema 10 (mesmo valor do PSO binário).
- ``w_inicial = 0,9`` e ``w_final = 0,4``: inércia decrescente de Shi e Eberhart (1998); slide 16.
- ``xlim = 10,0``: limite da posição no PSO binário da mochila visto em aula.
- ``max_iter = 300`` e ``max_sem_melhoria = 50``: suficientes na toy. Nos experimentos,
  a parada é só por tempo e esses dois limites são desligados.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ParametrosPSO:
    """Configuração de uma variante do PSO.

    Os valores padrão vêm da aula (tema 10) e do estudo de tamanho do enxame
    feito durante o desenvolvimento (30 partículas).

    Attributes:
        n_particulas: tamanho do enxame.
        max_iter: limite de iterações (``None`` = sem limite). Sem limite de
            tempo, também define o ritmo de queda da inércia.
        max_sem_melhoria: para após tantas iterações sem melhorar o gbest
            (``None`` = sem limite).
        w_inicial: inércia no início (valor alto favorece a diversificação).
        w_final: inércia no fim (valor baixo favorece a intensificação).
        c1: peso da experiência individual (pbest).
        c2: peso da experiência do enxame (gbest).
        vmax: limite do módulo de cada componente da velocidade.
        xlim: limite do módulo de cada componente da posição.
        usar_prioridade: se ``True``, a partícula tem também um bloco de
            prioridade dos clientes; se ``False``, ela só decide ``y`` e os
            clientes são atendidos numa ordem fixa (maior demanda primeiro).
        busca_local: se ``True`` (PSO híbrido), aplica busca local no gbest
            sempre que ele melhora.
        passadas_busca_local: máximo de passadas de cada busca local.

    """

    n_particulas: int = 30
    max_iter: int | None = 300
    max_sem_melhoria: int | None = 50
    w_inicial: float = 0.9
    w_final: float = 0.4
    c1: float = 2.0
    c2: float = 2.0
    vmax: float = 4.0
    xlim: float = 10.0
    usar_prioridade: bool = True
    busca_local: bool = False
    passadas_busca_local: int = 5
