r"""Laço principal do PSO (Otimização por Enxame de Partículas) com decodificador guloso.

Pseudocódigo, seguindo o slide 18 do tema 10::

    inicializar posições x_k e velocidades v_k ao acaso; x_0 <- gulosa       # representation.py
    decodificar cada x_k numa solução e avaliar                              # decoder.py
    pbest_k <- x_k;  gbest <- melhor pbest                                   # swarm.py
    enquanto o critério de parada não for atingido:
        w <- inércia (cai de 0,9 a 0,4 ao longo do tempo)                    # dynamics.py
        para cada partícula k:
            v_k <- w v_k + c1 r1 (pbest_k - x_k) + c2 r2 (gbest - x_k)       # dynamics.py
            x_k <- x_k + v_k
            decodificar x_k; atualizar pbest_k e gbest                       # decoder.py, swarm.py
        se gbest melhorou e a variante é híbrida: busca local no gbest       # heuristics/local_search
    devolve a melhor solução vista

**Por que um decodificador.** O PSO original opera em $\mathbb{R}^n$, e o CFLP tem
variáveis binárias ($y$) e inteiras ($X$). Em vez de adaptar as equações de
movimento ao espaço discreto, a partícula continua contínua e um decodificador
guloso a transforma numa solução. Assim as equações da aula são usadas sem mudança,
e o decodificador garante capacidade e conflitos por construção.

**Hibridização.** Na variante PSO-H, sempre que o gbest melhora numa iteração
(e é viável), a busca local é aplicada à solução dele. O resultado da busca
local não volta para o enxame (a posição do gbest não muda): ele só entra na
melhor solução da rodada. Assim o enxame mantém a sua dinâmica, e a busca local
funciona como um refinamento das melhores soluções que o enxame encontra.

**Melhor solução da rodada.** É a melhor entre todos os gbests e todas as
saídas da busca local; ``extras["origem"]`` diz de onde ela veio.

Referências:

- Kennedy, J.; Eberhart, R. (1995). Particle swarm optimization. *Proc. IEEE ICNN*, 1942-1948.
- Kennedy, J.; Eberhart, R. (1997). A discrete binary version of the particle swarm
  algorithm. *Proc. IEEE SMC*, 4104-4108.
- Shi, Y.; Eberhart, R. (1998). A modified particle swarm optimizer. *Proc. IEEE ICEC*, 69-73.
- Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and
  optimization. *ORSA Journal on Computing*, 6(2), 154-160.
"""

import time
from typing import Any

import numpy as np

from src.domain.instance import Instance
from src.domain.result import ResultadoBusca
from src.evaluation.solution.objective import avaliacao
from src.heuristics.constructive.greedy import solucao_gulosa
from src.heuristics.local_search.first_improvement import busca_local
from src.metaheuristics.pso.decoder import Decodificador
from src.metaheuristics.pso.dynamics import inercia, mover_particula
from src.metaheuristics.pso.incumbent import MelhorDaRodada
from src.metaheuristics.pso.parameters import ParametrosPSO
from src.metaheuristics.pso.representation import Representacao
from src.metaheuristics.pso.swarm import Enxame
from src.metaheuristics.stopping import CriterioParada


def _refinar_gbest(
    enxame: Enxame, melhor: MelhorDaRodada, inst: Instance, p: ParametrosPSO, prazo: float | None, iteracao: int
) -> None:
    """PSO híbrido: busca local na solução do gbest, se a variante usar e ela for viável."""
    if p.busca_local and enxame.gbest_apt[0] == 0:
        sol = busca_local(enxame.gbest_sol, inst, p.passadas_busca_local, prazo)
        melhor.registrar((0, avaliacao(sol, inst)), sol, "busca local", iteracao)


def _linha_historico(iteracao: int, inicio: float, enxame: Enxame, melhor: MelhorDaRodada) -> dict[str, Any]:
    """Uma linha do histórico por iteração (para os gráficos de convergência)."""
    return {
        "iteracao": iteracao,
        "tempo": time.perf_counter() - inicio,
        "gbest": enxame.gbest_apt[1],
        "melhor": melhor.aptidao[1],
        "media": enxame.custo_medio(),
        "inviaveis": enxame.inviaveis(),
    }


def pso(
    inst: Instance,
    parametros: ParametrosPSO | None = None,
    semente: int = 0,
    tempo_limite: float | None = None,
    guardar_historico: bool = False,
) -> ResultadoBusca:
    """Executa o PSO.

    Args:
        inst: instância.
        parametros: configuração (ver ``variants.py``); ``None`` usa os valores
            padrão de ``ParametrosPSO``.
        semente: semente do gerador de números aleatórios.
        tempo_limite: limite de tempo em segundos (``None`` = sem limite).
        guardar_historico: se ``True``, registra gbest, média e inviáveis por iteração.

    Returns:
        O resultado da rodada. ``extras["origem"]`` diz se a melhor solução veio
        do enxame (``"PSO"``) ou da busca local (``"busca local"``).

    Raises:
        ValueError: se nenhum critério de parada for informado.

    """
    p = parametros if parametros is not None else ParametrosPSO()
    parada = CriterioParada(p.max_iter, p.max_sem_melhoria, tempo_limite)
    inicio = time.perf_counter()
    prazo = inicio + tempo_limite if tempo_limite is not None else None
    rng = np.random.default_rng(semente)
    representacao = Representacao(inst, p.usar_prioridade)
    decodificador = Decodificador(inst, representacao)
    D, N = representacao.dimensao, p.n_particulas

    # construtiva (BIni) e enxame inicial, com uma partícula na solução gulosa
    gulosa = solucao_gulosa(inst)
    custo_inicial = avaliacao(gulosa, inst)
    x = rng.uniform(-4, 4, (N, D))
    v = rng.uniform(-1, 1, (N, D))
    x[0] = representacao.posicao_da_solucao(gulosa)
    decodificadas = []
    for k in range(N):
        decodificadas.append(decodificador.decodificar(x[k], rng))
    enxame = Enxame(x, v, decodificadas)

    melhor = MelhorDaRodada(enxame.gbest_apt, enxame.gbest_sol, inicio)
    historico: list[dict[str, Any]] = []

    _refinar_gbest(enxame, melhor, inst, p, prazo, 0)
    if guardar_historico:
        historico.append(_linha_historico(0, inicio, enxame, melhor))
    iteracao = 0
    sem_melhoria = 0
    while True:
        decorrido = time.perf_counter() - inicio
        motivo = parada.motivo_parada(iteracao, sem_melhoria, decorrido)
        if motivo is not None:
            break
        iteracao += 1
        w = inercia(p, parada.fracao_decorrida(iteracao, decorrido))
        gbest_melhorou = False
        for k in range(N):
            enxame.x[k], enxame.v[k] = mover_particula(
                enxame.x[k], enxame.v[k], enxame.pbest_x[k], enxame.gbest_x, w, p, rng
            )
            sol, apt = decodificador.decodificar(enxame.x[k], rng)
            if enxame.atualizar(k, sol, apt):
                gbest_melhorou = True
                melhor.registrar(apt, sol, "PSO", iteracao)
        if gbest_melhorou:
            _refinar_gbest(enxame, melhor, inst, p, prazo, iteracao)
            sem_melhoria = 0
        else:
            sem_melhoria += 1
        if guardar_historico:
            historico.append(_linha_historico(iteracao, inicio, enxame, melhor))

    return ResultadoBusca(
        solucao=melhor.solucao,
        custo=melhor.aptidao[1],
        custo_inicial=custo_inicial,
        nao_atendida=melhor.aptidao[0],
        iteracoes=iteracao,
        tempo_total=time.perf_counter() - inicio,
        tempo_ate_melhor=melhor.melhorias[-1].tempo if melhor.melhorias else float("nan"),
        melhorias=melhor.melhorias,
        historico=historico,
        extras={"origem": melhor.origem, "parada": motivo},
    )
