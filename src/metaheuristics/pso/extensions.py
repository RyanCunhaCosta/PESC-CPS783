"""Recursos opcionais do PSO, cada um ligado por um grupo de ``ParametrosPSO``.

O laço de ``algorithm.py`` só move o enxame; o resto entra por ganchos de uma ``Extensao``, chamados nesta ordem:

- ``ao_iniciar``: depois de montar o enxame inicial;
- ``ao_decodificar``: a cada partícula decodificada;
- ``ao_melhorar_gbest``: a cada partícula que melhora o gbest;
- ``fim_de_iteracao``: depois de mover todas as partículas, na ordem da lista de extensões;
- ``ao_final``: depois do laço, antes de montar o resultado.

``extras`` devolve o que a extensão acrescenta a ``ResultadoBusca.extras`` (só os recursos ligados aparecem).

| Extensão                    | Grupo de parâmetros | O que faz                                                  |
|-----------------------------|---------------------|------------------------------------------------------------|
| ``BuscaLocalNoGbest``         | ``busca_local``     | busca local na solução do gbest sempre que ele melhora     |
| ``ReinicioPorEstagnacao``     | ``reinicio``        | sorteia de novo as piores partículas quando o enxame estagna |
| ``PathRelinkingNasAlocacoes`` | ``path_relinking``  | elite, PR periódico (opcional) e PR depois do prazo J      |
| ``RelinkNasAberturas``        | ``relink``          | path relinking no vetor de abertura a cada ``periodo``     |
"""

import time
from dataclasses import dataclass
from typing import Any

import numpy as np

from src.domain.instance import Instance
from src.domain.objective import avaliacao
from src.domain.solution import Solucao
from src.heuristics.decoder.decoder import Aptidao
from src.heuristics.local_search.first_improvement import busca_local
from src.heuristics.relinking.after_search import FRACAO_DO_PRAZO, relinking_final
from src.heuristics.relinking.allocation_space.path import path_relinking
from src.heuristics.relinking.elite import ListaElite
from src.heuristics.relinking.opening_space import EliteDeAberturas, caminho_decodificado
from src.heuristics.relinking.parameters import PathRelinking, RelinkAberturas
from src.metaheuristics.pso.encoding import ChavesAleatorias
from src.metaheuristics.pso.incumbent import MelhorDaRodada
from src.metaheuristics.pso.parameters import BuscaLocalGbest, Reinicio
from src.metaheuristics.pso.swarm import Enxame


@dataclass
class Rodada:
    """O estado da rodada que as extensões leem e alteram.

    Attributes:
        inst: instância.
        enxame: o enxame.
        melhor: melhor solução da rodada.
        codificacao: como as posições viram soluções.
        rng: gerador do enxame (movimento, decodificação, reinício e relink).
        inicio: instante de início (``time.perf_counter()``).
        prazo: instante limite (``inicio + tempo_limite``) ou ``None``.
        iteracao: iteração corrente (0 antes do laço).
        sem_melhoria: iterações seguidas sem melhorar o gbest.

    """

    inst: Instance
    enxame: Enxame
    melhor: MelhorDaRodada
    codificacao: ChavesAleatorias
    rng: np.random.Generator
    inicio: float
    prazo: float | None
    iteracao: int = 0
    sem_melhoria: int = 0


class Extensao:
    """Ganchos vazios; cada recurso sobrescreve os que usa."""

    def ao_iniciar(self, r: Rodada, solucao_inicial: Solucao, custo_inicial: int) -> None:
        """Depois de montar o enxame inicial (com a solução da construtiva)."""

    def ao_decodificar(self, r: Rodada, solucao: Solucao, aptidao: Aptidao) -> None:
        """A cada partícula decodificada, antes de atualizar pbest e gbest."""

    def ao_melhorar_gbest(self, r: Rodada, solucao: Solucao, aptidao: Aptidao) -> None:
        """A cada partícula que melhora o gbest."""

    def fim_de_iteracao(self, r: Rodada, gbest_melhorou: bool) -> None:
        """Depois de mover todas as partículas."""

    def ao_final(self, r: Rodada) -> None:
        """Depois do laço."""

    def extras(self) -> dict[str, Any]:
        """O que a extensão acrescenta a ``ResultadoBusca.extras``."""
        return {}


class BuscaLocalNoGbest(Extensao):
    """PSO híbrido: busca local na solução do gbest viável, no início e sempre que ele melhora.

    O resultado não volta para o enxame (a posição do gbest não muda); só entra na melhor solução da rodada.
    """

    def __init__(self, parametros: BuscaLocalGbest) -> None:
        """Guarda o número de passadas e se a busca local fecha facilidades."""
        self.p = parametros

    def _refinar(self, r: Rodada) -> None:
        if r.enxame.gbest_apt[0] == 0:
            sol = busca_local(r.enxame.gbest_sol, r.inst, self.p.passadas, r.prazo, self.p.fechamento)
            r.melhor.registrar((0, avaliacao(sol, r.inst)), sol, "busca local", r.iteracao)

    def ao_iniciar(self, r: Rodada, solucao_inicial: Solucao, custo_inicial: int) -> None:
        """Refina o gbest inicial."""
        self._refinar(r)

    def fim_de_iteracao(self, r: Rodada, gbest_melhorou: bool) -> None:
        """Refina o gbest, se ele melhorou nesta iteração."""
        if gbest_melhorou:
            self._refinar(r)


class ReinicioPorEstagnacao(Extensao):
    """Reinicialização por estagnação: sorteia de novo as piores partículas quando o gbest para de melhorar.

    Depois de ``limite`` iterações sem melhorar o gbest, a fração ``fracao`` das piores partículas é reinicializada
    (a de melhor pbest é preservada) e a contagem de estagnação volta a zero.
    """

    def __init__(self, parametros: Reinicio) -> None:
        """Guarda o limite de estagnação e a fração reinicializada."""
        self.p = parametros
        self.reinicios = 0

    def fim_de_iteracao(self, r: Rodada, gbest_melhorou: bool) -> None:
        """Reinicializa as piores partículas, se o enxame estagnou, e zera a contagem de estagnação."""
        if r.sem_melhoria < self.p.limite:
            return
        enxame = r.enxame
        N = len(enxame.aptidoes)
        melhor_pbest = min(range(N), key=lambda k: enxame.pbest_apt[k])
        outras = (k for k in range(N) if k != melhor_pbest)
        piores = sorted(outras, key=lambda k: enxame.aptidoes[k], reverse=True)[: int(self.p.fracao * N)]
        if not piores:
            return
        x, v = r.codificacao.sortear(len(piores), r.rng)
        enxame.reiniciar(piores, x, v, [r.codificacao.decodificar(x[i], r.rng) for i in range(len(piores))])
        self.reinicios += 1
        r.sem_melhoria = 0

    def extras(self) -> dict[str, Any]:
        """Quantas vezes o enxame foi reinicializado."""
        return {"reinicios": self.reinicios}


class RelinkNasAberturas(Extensao):
    """Path relinking no vetor de abertura, com a prioridade dos clientes do gbest.

    Toda partícula viável é oferecida a um arquivo de aberturas distintas; a cada ``periodo`` iterações, os pontos
    do caminho entre aberturas do arquivo são decodificados, e os que melhoram a melhor solução da rodada são
    registrados (sem voltar para o enxame).
    """

    def __init__(self, parametros: RelinkAberturas) -> None:
        """Cria o arquivo de aberturas com ``elites`` lugares."""
        self.p = parametros
        self.arquivo = EliteDeAberturas(parametros.elites)
        self.relinks_melhores = 0

    def ao_decodificar(self, r: Rodada, solucao: Solucao, aptidao: Aptidao) -> None:
        """Oferece a abertura da partícula ao arquivo."""
        self.arquivo.oferecer(aptidao, solucao.y)

    def fim_de_iteracao(self, r: Rodada, gbest_melhorou: bool) -> None:
        """A cada ``periodo`` iterações, percorre um caminho e registra os pontos que melhoram a rodada."""
        if r.iteracao % self.p.periodo != 0:
            return
        decodificador = r.codificacao.decodificador
        melhorou = False
        for sol, apt in caminho_decodificado(self.arquivo, decodificador, r.enxame.gbest_x, r.rng, self.p.pontos):
            if apt < r.melhor.aptidao:
                r.melhor.registrar(apt, sol, "relink", r.iteracao)
                melhorou = True
        if melhorou:
            self.relinks_melhores += 1

    def extras(self) -> dict[str, Any]:
        """Quantos relinks melhoraram a melhor solução da rodada."""
        return {"relinks_melhores": self.relinks_melhores}


class PathRelinkingNasAlocacoes(Extensao):
    """Path relinking nas alocações: elite das melhorias, PR periódico opcional e PR final depois do prazo J.

    A elite começa com a solução da construtiva e recebe cada gbest viável. Com ``periodicos = n``, o PR roda
    ``n`` vezes ao longo do prazo (por ``J / 10 / (n + 1)`` segundos cada); se melhora o gbest, a solução entra no
    enxame no lugar da pior partícula. O PR final roda depois do laço, por até ``J / 10``.

    Com uma elite compartilhada (variantes que combinam etapas), só a alimenta: nem o PR periódico nem o final
    rodam aqui, e quem passou a elite roda o final.
    """

    def __init__(
        self,
        parametros: PathRelinking,
        tempo_limite: float | None,
        semente: int,
        elite_compartilhada: ListaElite | None,
    ) -> None:
        """Monta a elite (ou usa a compartilhada) e o gerador da guia aleatória (``guia = "aleatoria"``)."""
        self.compartilhada = elite_compartilhada is not None
        self.elite = elite_compartilhada if elite_compartilhada is not None else ListaElite(parametros.elite)
        self.tempo_limite = tempo_limite
        self.rng_guia = np.random.default_rng(semente + 1) if parametros.guia == "aleatoria" else None
        self.n_periodicos = parametros.periodicos if tempo_limite is not None and not self.compartilhada else 0
        self.proximo_periodico = 1
        self.periodicos_melhoraram = 0
        self.info: dict[str, Any] | None = None

    def ao_iniciar(self, r: Rodada, solucao_inicial: Solucao, custo_inicial: int) -> None:
        """A elite começa só com a solução da construtiva."""
        self.elite.oferecer(solucao_inicial, custo_inicial)

    def ao_melhorar_gbest(self, r: Rodada, solucao: Solucao, aptidao: Aptidao) -> None:
        """Oferece o gbest novo à elite, se for viável."""
        if aptidao[0] == 0:
            self.elite.oferecer(solucao, aptidao[1])

    def fim_de_iteracao(self, r: Rodada, gbest_melhorou: bool) -> None:
        """Roda o próximo PR periódico quando chega a sua fração do prazo (e o gbest é viável)."""
        if self.proximo_periodico > self.n_periodicos:
            return
        assert self.tempo_limite is not None
        n = self.n_periodicos
        if time.perf_counter() - r.inicio < self.proximo_periodico * self.tempo_limite / (n + 1):
            return
        self.proximo_periodico += 1
        if r.enxame.gbest_apt[0] != 0:
            return
        duracao = self.tempo_limite * FRACAO_DO_PRAZO / (n + 1)
        resultado = path_relinking(r.inst, self.elite, duracao, self.rng_guia)
        if resultado is None or resultado.custo >= r.enxame.gbest_apt[1]:
            return
        apt = (0, resultado.custo)
        r.enxame.substituir_pior(r.codificacao.posicao_da_solucao(resultado.solucao), resultado.solucao, apt)
        r.melhor.registrar(apt, resultado.solucao, "path relinking", r.iteracao)
        self.elite.oferecer(resultado.solucao, resultado.custo)
        self.periodicos_melhoraram += 1

    def ao_final(self, r: Rodada) -> None:
        """PR final a partir da melhor solução da rodada, se ela é viável e a elite não é compartilhada."""
        if self.compartilhada or r.melhor.aptidao[0] != 0:
            return
        tempo_mh = time.perf_counter() - r.inicio
        solucao, custo, info = relinking_final(
            r.inst, self.elite, r.melhor.solucao, r.melhor.aptidao[1], self.tempo_limite, self.rng_guia
        )
        r.melhor.registrar((0, custo), solucao, "path relinking", r.iteracao)
        self.info = info | {"tempo_mh": tempo_mh, "periodicos_melhoraram": self.periodicos_melhoraram}

    def extras(self) -> dict[str, Any]:
        """Custos antes e depois do PR final (se ele rodou)."""
        return {"path_relinking": self.info} if self.info is not None else {}
