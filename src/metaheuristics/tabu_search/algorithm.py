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

Em relação ao notebook ``notebooks/history/tabu_search_renan_v2.ipynb``, a sequência de soluções
visitadas é idêntica (``tests/test_tabu_search.py`` compara iteração a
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
from src.domain.result import ResultadoBusca
from src.domain.solution import Solucao
from src.heuristics.constructive import Construtiva
from src.heuristics.decoder.decoder import Aptidao, Decodificador
from src.heuristics.decoder.representation import Representacao
from src.heuristics.neighborhoods.neighborhood import aplicar_movimento, avaliar_vizinhanca
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.relinking.after_search import relinking_final
from src.heuristics.relinking.elite import ListaElite
from src.heuristics.relinking.opening_space import RelinkPeriodico
from src.heuristics.relinking.parameters import PathRelinking, RelinkAberturas
from src.metaheuristics.incumbent import MelhorDaRodada
from src.metaheuristics.stopping import CriterioParada
from src.metaheuristics.tabu_search.parameters import ParametrosTS
from src.metaheuristics.tabu_search.selection import escolher_movimento
from src.metaheuristics.tabu_search.tabu_list import ListaTabu


class _RelinkNaBusca(RelinkPeriodico):
    """Relink nas aberturas na Busca Tabu: a busca continua do ponto do caminho que melhora a melhor solução.

    A solução corrente de cada iteração é oferecida à elite de aberturas. Os pontos do caminho são decodificados com a
    ordem fixa por demanda (o decodificador do PSO, sem prioridade). O sorteio da origem e da ordem das trocas usa uma
    semente derivada do custo da guia e da iteração, para a busca continuar determinística.
    """

    def __init__(self, inst: Instance, parametros: RelinkAberturas) -> None:
        """Cria a elite de aberturas e o decodificador sem prioridade."""
        super().__init__(parametros)
        self.decodificador = Decodificador(inst, Representacao(inst, usar_prioridade=False))
        self.sem_prioridade = np.zeros(inst.J)

    def ponto_melhor(
        self, estado: EstadoBusca, melhor: MelhorDaRodada, iteracao: int
    ) -> tuple[Solucao, Aptidao] | None:
        """Oferece a solução corrente à elite e, no período, devolve o melhor ponto que bate a melhor da rodada."""
        self.oferecer((0, estado.custo), estado.solucao.y)
        if not self.no_periodo(iteracao):
            return None
        guia = self.elite.melhor()
        rng = np.random.default_rng([int(guia[0][1]) if guia is not None else 0, iteracao])
        return self.melhor_ponto(melhor.aptidao, self.decodificador, self.sem_prioridade, rng)


def _path_relinking_final(
    inst: Instance,
    elite: ListaElite,
    parametros: PathRelinking,
    melhor: MelhorDaRodada,
    tempo_limite: float | None,
    iteracao: int,
) -> dict[str, Any]:
    """Path relinking nas alocações depois do prazo, a partir da melhor solução; devolve o ``extras`` dele."""
    tempo_mh = time.perf_counter() - melhor.inicio
    rng_guia = np.random.default_rng(0) if parametros.guia == "aleatoria" else None
    solucao, custo, info = relinking_final(inst, elite, melhor.solucao, melhor.custo, tempo_limite, rng_guia)
    melhor.registrar((0, custo), solucao, "path relinking", iteracao)
    return {"path_relinking": info | {"tempo_mh": tempo_mh}}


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
        ValueError: se nenhum critério de parada for informado.

    """
    tamanho_lista_tabu = parametros.tamanho_para(inst.J, inst.I)
    parada = CriterioParada(parametros.max_iter, parametros.max_iter_sem_melhoria, tempo_limite)
    inicio = time.perf_counter()
    estado = EstadoBusca(inst, solucao_inicial)
    custo_inicial = estado.custo
    melhor = MelhorDaRodada((0, estado.custo), estado.solucao.copia(), inicio, "Busca Tabu")
    historico: list[dict[str, Any]] = []
    if guardar_historico:
        historico.append({"iteracao": 0, "tempo": 0.0, "atual": estado.custo, "melhor": melhor.custo})
    lista_tabu = ListaTabu(tamanho_lista_tabu)
    relink = _RelinkNaBusca(inst, parametros.relink) if parametros.relink is not None else None
    pr = parametros.path_relinking
    elite_pr: ListaElite | None = None
    if pr is not None:
        elite_pr = elite_compartilhada if elite_compartilhada is not None else ListaElite(pr.elite)
        elite_pr.oferecer(estado.solucao, estado.custo)  # a elite começa só com a solução inicial (gulosa)

    iteracao = 0
    sem_melhoria = 0
    while True:
        motivo = parada.motivo_parada(iteracao, sem_melhoria, time.perf_counter() - inicio)
        if motivo is not None:
            break
        # V <- N1(s) ∪ N2(s), já com o delta de custo de cada vizinho
        vizinhanca = avaliar_vizinhanca(estado, parametros.vizinhanca_n22, parametros.troca_flexivel)
        if len(vizinhanca) == 0:
            motivo = "sem vizinhos"
            break
        iteracao += 1
        # m <- melhor vizinho não tabu (ou tabu que bate o melhor global); aplica m mesmo que piore
        movimento, delta = escolher_movimento(vizinhanca, estado.custo, melhor.custo, lista_tabu)
        lista_tabu.registrar(movimento)  # o inverso de m fica proibido pelas próximas iterações
        aplicar_movimento(estado, movimento, delta)

        if estado.custo < melhor.custo:
            melhor.registrar((0, estado.custo), estado.solucao.copia(), "Busca Tabu", iteracao)
            sem_melhoria = 0
            if elite_pr is not None:
                elite_pr.oferecer(melhor.solucao, melhor.custo)
        else:
            sem_melhoria += 1
        # variantes "-relink": se o caminho entre aberturas achou um ponto melhor, a busca continua dele
        if relink is not None and (ponto := relink.ponto_melhor(estado, melhor, iteracao)) is not None:
            estado = EstadoBusca(inst, ponto[0])
            melhor.registrar(ponto[1], ponto[0].copia(), "relink", iteracao)
            sem_melhoria = 0
        if guardar_historico:
            tempo = time.perf_counter() - inicio
            historico.append({"iteracao": iteracao, "tempo": tempo, "atual": estado.custo, "melhor": melhor.custo})

    extras: dict[str, Any] = {"parada": motivo, "tamanho_lista_tabu": tamanho_lista_tabu}
    if relink is not None:
        extras["relinks_melhores"] = relink.relinks_melhores
    if pr is not None and elite_pr is not None and elite_compartilhada is None:
        extras |= _path_relinking_final(inst, elite_pr, pr, melhor, tempo_limite, iteracao)

    return ResultadoBusca(
        solucao=melhor.solucao,
        custo=melhor.custo,
        custo_inicial=custo_inicial,
        nao_atendida=melhor.solucao.demanda_nao_atendida(inst),
        iteracoes=iteracao,
        tempo_total=time.perf_counter() - inicio,
        tempo_ate_melhor=melhor.melhorias[-1].tempo,
        melhorias=melhor.melhorias,
        historico=historico,
        extras=extras,
    )
