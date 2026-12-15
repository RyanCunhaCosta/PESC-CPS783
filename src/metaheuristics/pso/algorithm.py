r"""Laço principal do PSO (Otimização por Enxame de Partículas) com decodificador guloso.

Pseudocódigo, seguindo o slide 18 do tema 10 (``docs/moodle/lectures/10_tema10_particle_swarm_optimization.pdf``)::

    inicializar posições x_k e velocidades v_k ao acaso; x_0 <- construtiva  # representation.py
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

**Hibridização.** Na variante PSO-YPL, sempre que o gbest melhora numa iteração
(e é viável), a busca local é aplicada à solução dele. O resultado da busca
local não volta para o enxame (a posição do gbest não muda): ele só entra na
melhor solução da rodada. Assim o enxame mantém a sua dinâmica, e a busca local
funciona como um refinamento das melhores soluções que o enxame encontra.

**Melhor solução da rodada.** É a melhor entre todos os gbests e todas as
saídas da busca local e dos relinkings; ``extras["origem"]`` diz de onde ela veio.

**Organização.** Este laço só move o enxame. A leitura da posição (chaves aleatórias ou PSO binário) fica em
``encoding.py``, e os recursos opcionais (busca local, reinício, relinkings) ficam em ``extensions.py``, ligados
pelos grupos de ``ParametrosPSO``.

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
from src.domain.objective import avaliacao
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import Construtiva
from src.heuristics.decoder.decoder import Decodificador
from src.heuristics.decoder.representation import Representacao
from src.heuristics.relinking.elite import ListaElite
from src.metaheuristics.pso.dynamics import coeficientes, inercia, mover_particula
from src.metaheuristics.pso.encoding import AberturaBinaria, ChavesAleatorias
from src.metaheuristics.pso.extensions import (
    BuscaLocalNoGbest,
    Extensao,
    PathRelinkingNasAlocacoes,
    ReinicioPorEstagnacao,
    RelinkNasAberturas,
    Rodada,
)
from src.metaheuristics.pso.incumbent import MelhorDaRodada
from src.metaheuristics.pso.parameters import Dinamica, ParametrosPSO
from src.metaheuristics.pso.swarm import Enxame
from src.metaheuristics.stopping import CriterioParada


def _codificacao(inst: Instance, p: ParametrosPSO) -> ChavesAleatorias:
    """A leitura da posição escolhida pela variante."""
    representacao = Representacao(inst, p.codificacao.usar_prioridade, p.codificacao.ordem_fixa)
    classe = AberturaBinaria if p.codificacao.abertura_por_velocidade else ChavesAleatorias
    return classe(representacao, Decodificador(inst, representacao))


def _extensoes(
    p: ParametrosPSO, tempo_limite: float | None, semente: int, elite_compartilhada: ListaElite | None
) -> list[Extensao]:
    """Os recursos ligados, na ordem em que rodam ao fim de cada iteração."""
    extensoes: list[Extensao] = []
    if p.busca_local is not None:
        extensoes.append(BuscaLocalNoGbest(p.busca_local))
    if p.reinicio is not None:
        extensoes.append(ReinicioPorEstagnacao(p.reinicio))
    if p.path_relinking is not None:
        extensoes.append(PathRelinkingNasAlocacoes(p.path_relinking, tempo_limite, semente, elite_compartilhada))
    if p.relink is not None:
        extensoes.append(RelinkNasAberturas(p.relink))
    return extensoes


def _mover_enxame(r: Rodada, dinamica: Dinamica, w: float, c1: float, c2: float, extensoes: list[Extensao]) -> bool:
    """Move e decodifica cada partícula, atualizando pbest e gbest. Devolve ``True`` se o gbest melhorou."""
    enxame = r.enxame
    gbest_melhorou = False
    enxame.melhoras_pbest = 0
    for k in range(len(enxame.aptidoes)):
        x, v = mover_particula(enxame.x[k], enxame.v[k], enxame.pbest_x[k], enxame.gbest_x, w, c1, c2, dinamica, r.rng)
        r.codificacao.apos_movimento(x, v, r.rng)
        enxame.x[k], enxame.v[k] = x, v
        sol, apt = r.codificacao.decodificar(enxame.x[k], r.rng)
        for e in extensoes:
            e.ao_decodificar(r, sol, apt)
        if enxame.atualizar(k, sol, apt):
            gbest_melhorou = True
            r.melhor.registrar(apt, sol, "PSO", r.iteracao)
            for e in extensoes:
                e.ao_melhorar_gbest(r, sol, apt)
    return gbest_melhorou


def _linha_historico(r: Rodada) -> dict[str, Any]:
    """Uma linha do histórico por iteração (para os gráficos de convergência)."""
    return {
        "iteracao": r.iteracao,
        "tempo": time.perf_counter() - r.inicio,
        "gbest": r.enxame.gbest_apt[1],
        "melhor": r.melhor.aptidao[1],
        "media": r.enxame.custo_medio(),
        "inviaveis": r.enxame.inviaveis(),
    }


def pso(
    inst: Instance,
    parametros: ParametrosPSO,
    construtiva: Construtiva,
    semente: int,
    tempo_limite: float | None = None,
    guardar_historico: bool = False,
    elite_compartilhada: ListaElite | None = None,
) -> ResultadoBusca:
    """Executa o PSO.

    Args:
        inst: instância.
        parametros: configuração (todos os campos são declarados pelo experimento).
        construtiva: ``(inst, semente) -> Solucao``; gera a partícula semente do enxame
            inicial e define o BIni.
        semente: semente do gerador de números aleatórios do enxame e da construtiva.
        tempo_limite: limite de tempo em segundos (``None`` = sem limite).
        guardar_historico: se ``True``, registra gbest, média e inviáveis por iteração.
        elite_compartilhada: elite de path relinking de fora (variantes híbridas): recebe as melhorias e o path
            relinking final não roda aqui; quem passou a elite o roda.

    Returns:
        O resultado da rodada. ``extras["origem"]`` diz de onde veio a melhor solução (``"PSO"``, ``"busca local"``,
        ``"relink"`` ou ``"path relinking"``); os recursos ligados acrescentam as suas próprias chaves.

    Raises:
        ValueError: se nenhum critério de parada for informado.

    """
    p = parametros
    parada = CriterioParada(p.max_iter, p.max_sem_melhoria, tempo_limite)
    inicio = time.perf_counter()
    prazo = inicio + tempo_limite if tempo_limite is not None else None
    rng = np.random.default_rng(semente)
    codificacao = _codificacao(inst, p)

    # construtiva (BIni) e enxame inicial, com uma partícula na solução da construtiva
    solucao_inicial = construtiva(inst, semente)
    custo_inicial = avaliacao(solucao_inicial, inst)
    x, v = codificacao.sortear(p.n_particulas, rng)
    x[0] = codificacao.posicao_da_solucao(solucao_inicial)
    enxame = Enxame(x, v, [codificacao.decodificar(x[k], rng) for k in range(p.n_particulas)])
    melhor = MelhorDaRodada(enxame.gbest_apt, enxame.gbest_sol, inicio)
    r = Rodada(inst, enxame, melhor, codificacao, rng, inicio, prazo)

    extensoes = _extensoes(p, tempo_limite, semente, elite_compartilhada)
    for e in extensoes:
        e.ao_iniciar(r, solucao_inicial, custo_inicial)
    historico = [_linha_historico(r)] if guardar_historico else []
    taxa_sucesso = 0.0
    while True:
        decorrido = time.perf_counter() - inicio
        motivo = parada.motivo_parada(r.iteracao, r.sem_melhoria, decorrido)
        if motivo is not None:
            break
        r.iteracao += 1
        # w, c1 e c2 dependem da fração do prazo já usada (a inércia adaptativa usa também a taxa de sucesso)
        fracao = parada.fracao_decorrida(r.iteracao, decorrido)
        w = inercia(p.dinamica, fracao, taxa_sucesso)
        c1, c2 = coeficientes(p.dinamica, fracao)
        gbest_melhorou = _mover_enxame(r, p.dinamica, w, c1, c2, extensoes)
        taxa_sucesso = enxame.melhoras_pbest / p.n_particulas
        r.sem_melhoria = 0 if gbest_melhorou else r.sem_melhoria + 1
        # recursos opcionais da variante: busca local no gbest, reinício, relinkings
        for e in extensoes:
            e.fim_de_iteracao(r, gbest_melhorou)
        if guardar_historico:
            historico.append(_linha_historico(r))

    for e in extensoes:
        e.ao_final(r)
    extras: dict[str, Any] = {"origem": r.melhor.origem, "parada": motivo}
    for e in extensoes:
        extras |= e.extras()
    return ResultadoBusca(
        solucao=melhor.solucao,
        custo=melhor.aptidao[1],
        custo_inicial=custo_inicial,
        nao_atendida=melhor.aptidao[0],
        iteracoes=r.iteracao,
        tempo_total=time.perf_counter() - inicio,
        tempo_ate_melhor=melhor.melhorias[-1].tempo if melhor.melhorias else float("nan"),
        melhorias=melhor.melhorias,
        historico=historico,
        extras=extras,
    )
