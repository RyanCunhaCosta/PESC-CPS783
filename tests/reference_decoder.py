"""Decodificador do PSO em Python/NumPy puro, como era antes da versão em numba.

Serve de referência: ``test_decodificador_numba_igual_a_referencia`` confere que a
versão compilada gera exatamente as mesmas soluções.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.evaluation.solution.objective import avaliacao
from src.metaheuristics.pso.representation import Representacao

Aptidao = tuple[int, int]


class DecodificadorReferencia:
    """Decodificador de partículas para uma instância (pré-calcula o que não muda).

    Attributes:
        inst: instância.
        representacao: layout da posição.

    """

    def __init__(self, inst: Instance, representacao: Representacao) -> None:
        """Prepara o decodificador.

        Args:
            inst: instância.
            representacao: layout da posição das partículas.

        """
        self.inst = inst
        self.representacao = representacao
        self._ordem_reparo = np.argsort(inst.razao_custo_capacidade, kind="stable")
        self._custo_abrir = inst.custos_transporte + inst.razao_custo_capacidade[None, :]
        self._sem_custo = np.iinfo(np.int64).max

    def _reparar_capacidade(self, aberta: NDArray[np.bool_]) -> None:
        """Passo 2: abre facilidades até a capacidade aberta cobrir a demanda total."""
        cap = self.inst.capacidades
        if cap[aberta].sum() >= self.inst.demanda_total:
            return
        for j in self._ordem_reparo:
            if not aberta[j]:
                aberta[j] = True
                if cap[aberta].sum() >= self.inst.demanda_total:
                    return

    def decodificar(self, posicao: NDArray[np.float64], rng: np.random.Generator) -> tuple[Solucao, Aptidao]:
        """Gera a solução de uma partícula.

        Args:
            posicao: posição da partícula.
            rng: gerador usado no sorteio da abertura.

        Returns:
            A solução e a sua aptidão ``(demanda não atendida, custo)``.

        """
        inst = self.inst
        C = inst.custos_transporte
        aberta = self.representacao.sortear_abertura(posicao, rng)
        self._reparar_capacidade(aberta)

        X = np.zeros((inst.I, inst.J), dtype=np.int64)
        falta = inst.demandas.copy()
        sobra = inst.capacidades.copy()
        bloqueado = np.zeros((inst.I, inst.J), dtype=bool)  # j atende alguém em conflito com i
        for i in self.representacao.ordem_clientes(posicao):
            while falta[i] > 0:
                livres = (sobra > 0) & ~bloqueado[i]
                livres_abertas = livres & aberta
                if livres_abertas.any():
                    j = int(np.argmin(np.where(livres_abertas, C[i], self._sem_custo)))
                else:
                    livres_closedas = livres & ~aberta
                    if not livres_closedas.any():
                        break  # nenhuma facilidade pode atender o cliente
                    j = int(np.argmin(np.where(livres_closedas, self._custo_abrir[i], np.inf)))
                    aberta[j] = True
                q = min(falta[i], sobra[j])
                X[i, j] += q
                falta[i] -= q
                sobra[j] -= q
                bloqueado[inst.conflitos_vetor[i], j] = True

        y = (aberta & (X.sum(axis=0) > 0)).astype(np.int64)
        solucao = Solucao(y, X)
        return solucao, (int(falta.sum()), avaliacao(solucao, inst))
