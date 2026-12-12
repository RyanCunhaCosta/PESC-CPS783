"""Path relinking sobre a lista elite (seção 8 do documento ``Pseudocodigo_Path_Relinking``).

Parte da melhor solução da elite (a inicial) e caminha em direção à solução da elite mais distante dela (a guia).
Em cada iteração gera N1_R e N2_R, escolhe o vizinho de menor custo (N1_R primeiro; empate: o primeiro gerado) e passa
para ele mesmo que custe mais que a corrente. Guarda a melhor solução do caminho. Termina quando não há vizinhos
(inclusive quando a corrente chega à guia) ou quando o tempo do path relinking passa do limite; o limite é conferido no
início de cada iteração e também durante a geração de N2_R, que é o passo caro nas instâncias grandes.

A lista elite não é alterada. Devolve sempre a melhor solução do caminho, que pode ser a própria inicial.
"""

import time
from dataclasses import dataclass

import numpy as np

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.heuristics.neighborhoods.state import EstadoBusca
from src.heuristics.relinking.allocation_space.n1_directed import Passo, melhor_n1, pares_direcionais
from src.heuristics.relinking.allocation_space.n2_directed import melhor_n2
from src.heuristics.relinking.elite import ListaElite


@dataclass
class ResultadoPR:
    """Resultado de uma chamada do path relinking.

    Attributes:
        solucao: melhor solução do caminho.
        custo: custo dela.
        custo_inicial: custo da solução inicial (a melhor da elite, com as facilidades vazias fechadas).
        iteracoes: passos dados em direção à guia.
        tempo: segundos gastos.
        parada: ``"sem vizinhos"``, ``"tempo"`` ou ``"sem guia"``.
        tamanho_elite: soluções na elite.
        dif_inicial: ``DIF_ABSOLUTA`` entre a inicial e a guia (0 se não houve guia).

    """

    solucao: Solucao
    custo: int
    custo_inicial: int
    iteracoes: int
    tempo: float
    parada: str
    tamanho_elite: int
    dif_inicial: int


def _aplicar(estado: EstadoBusca, passo: Passo) -> None:
    """Executa as transferências do passo e mantém ``y`` igual a "carga > 0" nas facilidades tocadas."""
    for cliente, origem, destino, quantidade in passo.transferencias:
        estado.transferir(cliente, origem, destino, quantidade)
    for _, origem, destino, _ in passo.transferencias:
        for f in (origem, destino):
            estado.solucao.y[f] = 1 if estado.carga[f] > 0 else 0
    estado.custo += passo.delta


def path_relinking(
    inst: Instance, elite: ListaElite, tempo_limite: float | None, rng: np.random.Generator | None = None
) -> ResultadoPR | None:
    """Executa o path relinking.

    Args:
        inst: instância.
        elite: lista elite (não é alterada).
        tempo_limite: segundos que o path relinking pode usar (``None`` = sem limite; para quando não houver vizinhos).
        rng: se informado, a guia é sorteada entre as soluções da elite em vez de ser a mais distante.

    Returns:
        O resultado, ou ``None`` se a elite estiver vazia.

    """
    if len(elite) == 0:
        return None
    inicio = time.perf_counter()
    prazo = inicio + tempo_limite if tempo_limite is not None else None
    k_inicial, k_guia = elite.escolher_inicial_e_guia(rng)
    inicial = elite.solucao(k_inicial)
    inicial.fechar_vazias()  # y passa a coincidir com "carga > 0", como o documento supõe
    estado = EstadoBusca(inst, inicial)
    melhor, melhor_custo = estado.solucao.copia(), estado.custo
    custo_inicial = melhor_custo
    if k_guia is None:
        duracao = time.perf_counter() - inicio
        return ResultadoPR(melhor, melhor_custo, custo_inicial, 0, duracao, "sem guia", len(elite), 0)
    guia = elite.solucao(k_guia).X
    dif_inicial = elite.dif_absoluta(k_inicial, k_guia)

    iteracoes, parada = 0, "sem vizinhos"
    while True:
        if prazo is not None and time.perf_counter() > prazo:
            parada = "tempo"
            break
        pares = pares_direcionais(estado.solucao.X, guia)
        if pares is None:
            break
        n1 = melhor_n1(estado, pares)
        n2, estourou = melhor_n2(estado, pares, prazo)
        if estourou:
            parada = "tempo"
            break
        passo = n1 if n2 is None or (n1 is not None and n1.delta <= n2.delta) else n2
        if passo is None:
            break
        _aplicar(estado, passo)
        iteracoes += 1
        if estado.custo < melhor_custo:
            melhor, melhor_custo = estado.solucao.copia(), estado.custo
    return ResultadoPR(
        melhor, melhor_custo, custo_inicial, iteracoes, time.perf_counter() - inicio, parada, len(elite), dif_inicial
    )
