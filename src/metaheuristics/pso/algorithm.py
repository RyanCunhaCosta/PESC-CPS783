r"""Laço principal do PSO (Otimização por Enxame de Partículas) com decodificador guloso.

Pseudocódigo, seguindo o slide 18 do tema 10::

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
from src.domain.objective import avaliacao
from src.domain.result import ResultadoBusca
from src.heuristics.constructive import Construtiva
from src.heuristics.decoder.decoder import Decodificador
from src.heuristics.decoder.representation import Representacao, sigmoide
from src.heuristics.local_search.first_improvement import busca_local
from src.heuristics.relinking.after_search import relinking_final
from src.heuristics.relinking.allocation_space.path import path_relinking
from src.heuristics.relinking.elite import ListaElite
from src.heuristics.relinking.opening_space import EliteDeAberturas, caminho_decodificado
from src.metaheuristics.pso.dynamics import coeficientes, inercia, mover_particula
from src.metaheuristics.pso.incumbent import MelhorDaRodada
from src.metaheuristics.pso.parameters import ParametrosPSO
from src.metaheuristics.pso.swarm import Enxame
from src.metaheuristics.stopping import CriterioParada


def _refinar_gbest(
    enxame: Enxame, melhor: MelhorDaRodada, inst: Instance, p: ParametrosPSO, prazo: float | None, iteracao: int
) -> None:
    """PSO híbrido: busca local na solução do gbest, se a variante usar e ela for viável."""
    if p.busca_local is not None and enxame.gbest_apt[0] == 0:
        sol = busca_local(enxame.gbest_sol, inst, p.busca_local.passadas, prazo, p.busca_local.fechamento)
        melhor.registrar((0, avaliacao(sol, inst)), sol, "busca local", iteracao)


def _sortear_particulas(
    n: int, D: int, J: int, p: ParametrosPSO, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Posições e velocidades iniciais de ``n`` partículas.

    Posições em ``U(-4, 4)`` e velocidades em ``U(-1, 1)``. No PSO binário (``abertura_por_velocidade``), o bloco de
    abertura da posição é, em vez disso, um bit sorteado com probabilidade 1/2.
    """
    x = rng.uniform(-4, 4, (n, D))
    v = rng.uniform(-1, 1, (n, D))
    if p.codificacao.abertura_por_velocidade:
        x[:, :J] = (rng.random((n, J)) < 0.5).astype(float)
    return x, v


def _decodificar(
    decodificador: Decodificador, x: np.ndarray, J: int, p: ParametrosPSO, rng: np.random.Generator
) -> tuple:
    """Decodifica uma posição: abertura sorteada por ``sig(x)`` ou, no PSO binário, o bit já guardado em ``x``."""
    if p.codificacao.abertura_por_velocidade:
        return decodificador.decodificar_abertura(x[:J] > 0.5, x)
    return decodificador.decodificar(x, rng)


def _reiniciar_piores(
    enxame: Enxame, decodificador: Decodificador, J: int, p: ParametrosPSO, rng: np.random.Generator
) -> int:
    """Reinicialização por estagnação: sorteia de novo a fração ``reinicio.fracao`` das piores partículas.

    A partícula com o melhor pbest é preservada. Devolve quantas foram reinicializadas.
    """
    N, D = enxame.x.shape
    assert p.reinicio is not None
    n = int(p.reinicio.fracao * N)
    melhor_pbest = min(range(N), key=lambda k: enxame.pbest_apt[k])
    piores = sorted((k for k in range(N) if k != melhor_pbest), key=lambda k: enxame.aptidoes[k], reverse=True)[:n]
    if not piores:
        return 0
    x, v = _sortear_particulas(len(piores), D, J, p, rng)
    decodificadas = [_decodificar(decodificador, x[i], J, p, rng) for i in range(len(piores))]
    enxame.reiniciar(piores, x, v, decodificadas)
    return len(piores)


def _relink(
    elite: EliteDeAberturas,
    enxame: Enxame,
    decodificador: Decodificador,
    melhor: MelhorDaRodada,
    pontos: int,
    rng: np.random.Generator,
    iteracao: int,
) -> bool:
    """Path relinking no vetor de abertura, com a prioridade dos clientes do gbest.

    Todo ponto do caminho que melhora a melhor solução da rodada é registrado. Devolve ``True`` se algum melhorou.
    """
    melhorou = False
    for sol, apt in caminho_decodificado(elite, decodificador, enxame.gbest_x, rng, pontos):
        if apt < melhor.aptidao:
            melhor.registrar(apt, sol, "relink", iteracao)
            melhorou = True
    return melhorou


def _pr_periodico(
    inst: Instance,
    elite: ListaElite,
    enxame: Enxame,
    melhor: MelhorDaRodada,
    representacao: Representacao,
    limite: float,
    rng_guia: np.random.Generator | None,
    iteracao: int,
) -> int:
    """Path relinking no meio da busca (``path_relinking.periodicos``): se melhora o gbest, a solução entra no enxame.

    A solução nova substitui a pior partícula (com velocidade zero) e vira o gbest; também entra na elite. Devolve 1
    se melhorou e 0 se não.
    """
    resultado = path_relinking(inst, elite, limite, rng_guia)
    if resultado is None or resultado.custo >= enxame.gbest_apt[1]:
        return 0
    apt = (0, resultado.custo)
    pior = max(range(len(enxame.aptidoes)), key=lambda k: enxame.aptidoes[k])
    x = representacao.posicao_da_solucao(resultado.solucao)
    enxame.x[pior], enxame.v[pior] = x, np.zeros_like(x)
    enxame.solucoes[pior], enxame.aptidoes[pior] = resultado.solucao, apt
    enxame.pbest_x[pior], enxame.pbest_apt[pior] = x.copy(), apt
    enxame.gbest_x, enxame.gbest_apt, enxame.gbest_sol = x.copy(), apt, resultado.solucao
    melhor.registrar(apt, resultado.solucao, "path relinking", iteracao)
    elite.oferecer(resultado.solucao, resultado.custo)
    return 1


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
        O resultado da rodada. ``extras["origem"]`` diz se a melhor solução veio
        do enxame (``"PSO"``) ou da busca local (``"busca local"``).

    Raises:
        ValueError: se nenhum critério de parada for informado.

    """
    p = parametros
    parada = CriterioParada(p.max_iter, p.max_sem_melhoria, tempo_limite)
    inicio = time.perf_counter()
    prazo = inicio + tempo_limite if tempo_limite is not None else None
    rng = np.random.default_rng(semente)
    representacao = Representacao(inst, p.codificacao.usar_prioridade, p.codificacao.ordem_fixa)
    decodificador = Decodificador(inst, representacao)
    D, N, J = representacao.dimensao, p.n_particulas, inst.J

    # construtiva (BIni) e enxame inicial, com uma partícula na solução da construtiva
    semente_solucao = construtiva(inst, semente)
    custo_inicial = avaliacao(semente_solucao, inst)
    x, v = _sortear_particulas(N, D, J, p, rng)
    x[0] = representacao.posicao_da_solucao(semente_solucao)
    if p.codificacao.abertura_por_velocidade:
        x[0, :J] = (x[0, :J] > 0).astype(float)  # a semente guarda o bit (0 ou 1), não a posição contínua
    decodificadas = []
    for k in range(N):
        decodificadas.append(_decodificar(decodificador, x[k], J, p, rng))
    enxame = Enxame(x, v, decodificadas)

    melhor = MelhorDaRodada(enxame.gbest_apt, enxame.gbest_sol, inicio)
    historico: list[dict[str, Any]] = []

    _refinar_gbest(enxame, melhor, inst, p, prazo, 0)
    if guardar_historico:
        historico.append(_linha_historico(0, inicio, enxame, melhor))
    iteracao = 0
    sem_melhoria = 0
    taxa_sucesso = 0.0
    reinicios = 0
    arquivo = EliteDeAberturas(p.relink.elites if p.relink is not None else 0)
    relinks_melhores = 0
    pr = p.path_relinking
    elite_pr = elite_compartilhada if elite_compartilhada is not None else ListaElite(pr.elite if pr else 20)
    rng_guia = np.random.default_rng(semente + 1) if pr is not None and pr.guia == "aleatoria" else None
    n_periodicos = pr.periodicos if pr is not None and tempo_limite is not None and elite_compartilhada is None else 0
    duracao = tempo_limite if tempo_limite is not None else 0.0  # só lido quando há PR periódico
    proximo_periodico, periodicos_melhoraram = 1, 0
    if pr is not None:
        elite_pr.oferecer(semente_solucao, custo_inicial)  # a elite começa só com a solução da construtiva (gulosa)
    while True:
        decorrido = time.perf_counter() - inicio
        motivo = parada.motivo_parada(iteracao, sem_melhoria, decorrido)
        if motivo is not None:
            break
        iteracao += 1
        fracao = parada.fracao_decorrida(iteracao, decorrido)
        w = inercia(p.dinamica, fracao, taxa_sucesso)
        c1, c2 = coeficientes(p.dinamica, fracao)
        gbest_melhorou = False
        enxame.melhoras_pbest = 0
        for k in range(N):
            x_novo, v_novo = mover_particula(
                enxame.x[k], enxame.v[k], enxame.pbest_x[k], enxame.gbest_x, w, c1, c2, p.dinamica, rng
            )
            if p.codificacao.abertura_por_velocidade:  # PSO binário: o bit é sorteado com probabilidade sig(v)
                x_novo[:J] = (sigmoide(v_novo[:J]) > rng.random(J)).astype(float)
            enxame.x[k], enxame.v[k] = x_novo, v_novo
            sol, apt = _decodificar(decodificador, enxame.x[k], J, p, rng)
            if p.relink is not None:
                arquivo.oferecer(apt, sol.y)
            if enxame.atualizar(k, sol, apt):
                gbest_melhorou = True
                melhor.registrar(apt, sol, "PSO", iteracao)
                if pr is not None and apt[0] == 0:
                    elite_pr.oferecer(sol, apt[1])
        taxa_sucesso = enxame.melhoras_pbest / N
        if gbest_melhorou:
            _refinar_gbest(enxame, melhor, inst, p, prazo, iteracao)
            sem_melhoria = 0
        else:
            sem_melhoria += 1
        if p.reinicio is not None and sem_melhoria >= p.reinicio.limite:
            if _reiniciar_piores(enxame, decodificador, J, p, rng):
                reinicios += 1
            sem_melhoria = 0
        if proximo_periodico <= n_periodicos and time.perf_counter() - inicio >= (
            proximo_periodico * duracao / (n_periodicos + 1)
        ):
            proximo_periodico += 1
            if enxame.gbest_apt[0] == 0:
                periodicos_melhoraram += _pr_periodico(
                    inst, elite_pr, enxame, melhor, representacao, duracao / 10 / (n_periodicos + 1), rng_guia, iteracao
                )
        if p.relink is not None and iteracao % p.relink.periodo == 0:
            if _relink(arquivo, enxame, decodificador, melhor, p.relink.pontos, rng, iteracao):
                relinks_melhores += 1
        if guardar_historico:
            historico.append(_linha_historico(iteracao, inicio, enxame, melhor))

    extras_pr: dict[str, Any] = {}
    custo_final = melhor.aptidao[1]
    solucao_final = melhor.solucao
    if pr is not None and melhor.aptidao[0] == 0 and elite_compartilhada is None:
        tempo_mh = time.perf_counter() - inicio
        solucao_final, custo_final, info = relinking_final(
            inst, elite_pr, melhor.solucao, custo_final, tempo_limite, rng_guia
        )
        if custo_final < melhor.aptidao[1]:
            melhor.registrar((0, custo_final), solucao_final, "path relinking", iteracao)
        extras_pr = {"path_relinking": info | {"tempo_mh": tempo_mh, "periodicos_melhoraram": periodicos_melhoraram}}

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
        extras={
            "origem": melhor.origem,
            "parada": motivo,
            "reinicios": reinicios,
            "relinks_melhores": relinks_melhores,
        }
        | extras_pr,
    )
