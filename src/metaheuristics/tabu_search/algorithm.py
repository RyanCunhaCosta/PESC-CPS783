"""Laço principal da Busca Tabu (versão v2 do Renan, com avaliação vetorizada).

Pseudocódigo::

    s <- solução inicial; melhor <- s; T <- lista tabu vazia
    enquanto o critério de parada não for atingido:
        V <- N1(s) ∪ N2(s), cada vizinho com seu delta          # neighborhoods/
        m <- primeiro de V, em ordem de custo, que
               melhora `melhor` (aspiração) ou não está em T     # selection.py
             (se todos estiverem em T: o de menor custo)
        s <- aplicar m a s;  T <- T + inverso(m)                 # tabu_list.py
        se custo(s) < custo(melhor): melhor <- s
    devolve melhor

A parada fica em ``src/metaheuristics/stopping.py``.

Em relação ao notebook ``tabu_search_renan_v2.ipynb``, a sequência de soluções
visitadas é idêntica (``tests/test_metaheuristics.py`` compara iteração a
iteração). O que muda é a velocidade: a avaliação da vizinhança é vetorizada e
as estruturas auxiliares são atualizadas incrementalmente, o que leva a
iteração na I_1000 para cerca de 0,4 s.

Os parâmetros (``ParametrosTS``) não têm valores padrão: cada experimento declara todos. A v2 usa
lista tabu de tamanho 8, 300 iterações ou 50 sem melhora; nos experimentos, a parada é só por tempo.

Há duas portas de entrada: ``busca_tabu`` recebe a construtiva e a semente e monta a solução
inicial (é o que os experimentos usam); ``busca_tabu_de_solucao`` parte de uma solução já pronta
(útil em testes e para comparar com o notebook).

Referências: Glover, F. (1986). Future paths for integer programming and links
to artificial intelligence. *Computers & Operations Research*, 13(5), 533-549.
Glover, F.; Laguna, M. (1997). *Tabu Search*. Kluwer.
"""

import time
from typing import Any

import numpy as np

from src.domain.instance import Instance
from src.domain.result import Melhoria, ResultadoBusca
from src.domain.solution import Solucao
from src.heuristics.constructive import Construtiva
from src.heuristics.decoder.decoder import Decodificador
from src.heuristics.decoder.representation import Representacao
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.relinking.after_search import relinking_final
from src.heuristics.relinking.elite import ListaElite
from src.heuristics.relinking.opening_space import ArquivoElite, pontos_do_caminho
from src.metaheuristics.stopping import CriterioParada
from src.metaheuristics.tabu_search.parameters import ParametrosTS
from src.metaheuristics.tabu_search.selection import escolher_movimento
from src.metaheuristics.tabu_search.tabu_list import ListaTabu


def _relink(
    arquivo: ArquivoElite,
    decodificador: Decodificador,
    melhor_custo: int,
    parametros: ParametrosTS,
    inst: Instance,
    iteracao: int,
) -> tuple[Solucao, int] | None:
    """Path relinking entre uma elite sorteada e a melhor elite; devolve o melhor ponto que bata ``melhor_custo``.

    Os pontos intermediários do caminho no vetor de abertura são decodificados com a ordem fixa por demanda. O
    sorteio da elite de origem e da ordem das trocas usa uma semente derivada do custo da guia e da iteração, para a
    busca continuar determinística.
    """
    guia = arquivo.melhor()
    rng = np.random.default_rng([int(guia[0][1]) if guia is not None else 0, iteracao])
    origem = arquivo.sortear_origem(rng)
    if guia is None or origem is None:
        return None
    melhor: tuple[Solucao, int] | None = None
    base = np.zeros(inst.J)
    for y in pontos_do_caminho(origem, guia[1], rng, parametros.relink_pontos):
        solucao, aptidao = decodificador.decodificar_abertura(y, base)
        if aptidao[0] == 0 and aptidao[1] < melhor_custo and (melhor is None or aptidao[1] < melhor[1]):
            melhor = (solucao, aptidao[1])
    return melhor


def busca_tabu(
    inst: Instance,
    parametros: ParametrosTS,
    construtiva: Construtiva,
    semente: int,
    tempo_limite: float | None = None,
    guardar_historico: bool = False,
    elite_compartilhada: ListaElite | None = None,
) -> ResultadoBusca:
    """Executa a Busca Tabu a partir da solução devolvida pela construtiva.

    Args:
        inst: instância.
        parametros: configuração da busca.
        construtiva: ``(inst, semente) -> Solucao``; gera a solução inicial (e o BIni).
        semente: semente passada à construtiva.
        tempo_limite: limite de tempo em segundos (``None`` = sem limite).
        guardar_historico: se ``True``, registra o custo corrente e o melhor em
            todas as iterações (para gráficos).
        elite_compartilhada: elite de path relinking de fora (variantes híbridas): recebe as melhorias e o path
            relinking final não roda aqui; quem passou a elite o roda.

    Returns:
        O resultado da rodada.

    """
    inicial = construtiva(inst, semente)
    return busca_tabu_de_solucao(inst, inicial, parametros, tempo_limite, guardar_historico, elite_compartilhada)


def busca_tabu_de_solucao(
    inst: Instance,
    solucao_inicial: Solucao,
    parametros: ParametrosTS,
    tempo_limite: float | None = None,
    guardar_historico: bool = False,
    elite_compartilhada: ListaElite | None = None,
) -> ResultadoBusca:
    """Executa a Busca Tabu a partir de uma solução viável já pronta.

    Args:
        inst: instância.
        solucao_inicial: ponto de partida (viável).
        parametros: configuração da busca.
        tempo_limite: limite de tempo em segundos (``None`` = sem limite).
        guardar_historico: se ``True``, registra o custo corrente e o melhor em
            todas as iterações (para gráficos).
        elite_compartilhada: ver ``busca_tabu``.

    Returns:
        O resultado da rodada. ``extras["parada"]`` informa o critério que parou a busca.

    Raises:
        ValueError: se nenhum critério de parada for informado ou se ``vizinhanca_n22`` e ``troca_flexivel`` forem
            usadas juntas.

    """
    if parametros.vizinhanca_n22 and parametros.troca_flexivel:
        raise ValueError("vizinhanca_n22 e troca_flexivel não podem ser usadas juntas")
    tamanho_lista_tabu = parametros.tamanho_para(inst.J, inst.I)
    parada = CriterioParada(parametros.max_iter, parametros.max_iter_sem_melhoria, tempo_limite)
    inicio = time.perf_counter()
    estado = EstadoBusca(inst, solucao_inicial)
    custo_inicial = estado.custo
    melhor_solucao = estado.solucao.copia()
    melhor_custo = estado.custo
    melhorias = [Melhoria(0, 0.0, melhor_custo)]
    historico: list[dict[str, Any]] = []
    if guardar_historico:
        historico.append({"iteracao": 0, "tempo": 0.0, "atual": estado.custo, "melhor": melhor_custo})
    lista_tabu = ListaTabu(tamanho_lista_tabu)
    iteracao = 0
    sem_melhoria = 0
    arquivo = ArquivoElite(parametros.relink_elites)
    relinks_melhores = 0
    elite_pr = elite_compartilhada if elite_compartilhada is not None else ListaElite(parametros.pr_elite)
    if parametros.path_relinking:
        elite_pr.oferecer(estado.solucao, estado.custo)  # a elite começa só com a solução inicial (gulosa)
    decodificador = None
    if parametros.relink_periodo is not None:
        # decodificador do PSO (sem prioridade) para transformar um vetor de abertura em solução
        decodificador = Decodificador(inst, Representacao(inst, usar_prioridade=False))

    while True:
        motivo = parada.motivo_parada(iteracao, sem_melhoria, time.perf_counter() - inicio)
        if motivo is not None:
            break
        vizinhanca = avaliar_vizinhanca(estado, parametros.vizinhanca_n22, parametros.troca_flexivel)
        if len(vizinhanca) == 0:
            motivo = "sem vizinhos"
            break
        iteracao += 1

        movimento, delta = escolher_movimento(vizinhanca, estado.custo, melhor_custo, lista_tabu)
        lista_tabu.registrar(movimento)
        aplicar_movimento(estado, movimento, delta)

        if estado.custo < melhor_custo:
            melhor_solucao = estado.solucao.copia()
            melhor_custo = estado.custo
            melhorias.append(Melhoria(iteracao, time.perf_counter() - inicio, melhor_custo))
            sem_melhoria = 0
            if parametros.path_relinking:
                elite_pr.oferecer(melhor_solucao, melhor_custo)
        else:
            sem_melhoria += 1
        if decodificador is not None and parametros.relink_periodo is not None:
            arquivo.oferecer((0, estado.custo), estado.solucao.y)
            if iteracao % parametros.relink_periodo == 0:
                melhor_relink = _relink(arquivo, decodificador, melhor_custo, parametros, inst, iteracao)
                if melhor_relink is not None:  # um ponto do caminho melhorou a melhor solução: a busca continua dele
                    solucao_relink, custo_relink = melhor_relink
                    estado = EstadoBusca(inst, solucao_relink)
                    melhor_solucao, melhor_custo = solucao_relink.copia(), custo_relink
                    melhorias.append(Melhoria(iteracao, time.perf_counter() - inicio, melhor_custo))
                    sem_melhoria = 0
                    relinks_melhores += 1
        if guardar_historico:
            historico.append(
                {
                    "iteracao": iteracao,
                    "tempo": time.perf_counter() - inicio,
                    "atual": estado.custo,
                    "melhor": melhor_custo,
                }
            )

    extras_pr: dict[str, Any] = {}
    if parametros.path_relinking and elite_compartilhada is None:
        tempo_mh = time.perf_counter() - inicio
        rng_guia = np.random.default_rng(0) if parametros.pr_guia == "aleatoria" else None
        melhor_solucao, novo_custo, info = relinking_final(
            inst, elite_pr, melhor_solucao, melhor_custo, tempo_limite, rng_guia
        )
        if novo_custo < melhor_custo:
            melhor_custo = novo_custo
            melhorias.append(Melhoria(iteracao, time.perf_counter() - inicio, melhor_custo))
        extras_pr = {"path_relinking": info | {"tempo_mh": tempo_mh}}

    return ResultadoBusca(
        solucao=melhor_solucao,
        custo=melhor_custo,
        custo_inicial=custo_inicial,
        nao_atendida=melhor_solucao.demanda_nao_atendida(inst),
        iteracoes=iteracao,
        tempo_total=time.perf_counter() - inicio,
        tempo_ate_melhor=melhorias[-1].tempo,
        melhorias=melhorias,
        historico=historico,
        extras={"parada": motivo, "tamanho_lista_tabu": tamanho_lista_tabu, "relinks_melhores": relinks_melhores}
        | extras_pr,
    )
