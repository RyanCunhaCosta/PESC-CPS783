r"""Decodificador: transforma a posição de uma partícula numa solução ``(y, X)``.

Passos
------
1. **sorteio da abertura** a partir do bloco de abertura
   (``Representacao.sortear_abertura``, em ``representation.py``);
2. **reparo de capacidade**: se as abertas não comportam a demanda total, abre
   facilidades em ordem crescente de $f_j / s_j$ até comportarem;
3. **ordem dos clientes**: pelo bloco de prioridade ou fixa;
4. **alocação gulosa**: cada cliente, na ordem, recebe da facilidade aberta mais
   barata ($c_{ij}$) que ainda tem capacidade e não atende ninguém em
   conflito com ele, repetindo até completar a demanda (múltiplas fontes). Se
   nenhuma aberta serve, abre a fechada de menor $c_{ij} + f_j / s_j$ (custo
   de transporte mais custo fixo por unidade);
5. **limpeza**: fecha as facilidades que ficaram sem carga.

Garantias
---------
A solução sempre respeita capacidades e conflitos. A única violação possível é
sobrar demanda: quando, para algum cliente, todas as facilidades com capacidade
livre já atendem alguém em conflito com ele.

Aptidão
-------
As partículas são comparadas pelo par (demanda não atendida, custo), em ordem
lexicográfica: qualquer solução completa é melhor que qualquer incompleta, e,
entre completas, vence a de menor custo. É uma alternativa a penalizar a
demanda não atendida na função objetivo, sem precisar calibrar um peso.

Custo
-----
$O(I \cdot J)$ por partícula. É o gargalo do PSO (98,7% a 99,8% do tempo), por isso
os passos 2, 4 e 5 rodam compilados com numba (``decoder_kernel.py``).
"""

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance
from src.domain.solution import Solucao
from src.metaheuristics.pso.decoder_kernel import alocar
from src.metaheuristics.pso.representation import Representacao

Aptidao = tuple[int, int]
"""``(demanda não atendida, custo)``; menor é melhor, em ordem lexicográfica."""


class Decodificador:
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
        self._ordem_reparo = np.argsort(inst.razao_custo_capacidade, kind="stable").astype(np.int64)
        self._custos_transporte = np.ascontiguousarray(inst.custos_transporte, dtype=np.int64)
        self._custos_fixos = np.ascontiguousarray(inst.custos_fixos, dtype=np.int64)
        self._demandas = np.ascontiguousarray(inst.demandas, dtype=np.int64)
        self._capacidades = np.ascontiguousarray(inst.capacidades, dtype=np.int64)
        self._custo_abrir = np.ascontiguousarray(
            inst.custos_transporte + inst.razao_custo_capacidade[None, :], dtype=np.float64
        )
        self._vizinhos = inst.vizinhos_conflito
        self._n_vizinhos = inst.n_vizinhos_conflito

    def decodificar(self, posicao: NDArray[np.float64], rng: np.random.Generator) -> tuple[Solucao, Aptidao]:
        """Gera a solução de uma partícula.

        Args:
            posicao: posição da partícula.
            rng: gerador usado no sorteio da abertura.

        Returns:
            A solução e a sua aptidão ``(demanda não atendida, custo)``.

        """
        aberta = self.representacao.sortear_abertura(posicao, rng)
        return self.decodificar_abertura(aberta, posicao)

    def decodificar_abertura(self, aberta: NDArray[np.bool_], posicao: NDArray[np.float64]) -> tuple[Solucao, Aptidao]:
        """Gera a solução a partir de uma abertura já definida (sem sorteio).

        Usado pelo PSO binário (a abertura vem de ``sig(v)``) e pelo path relinking (a abertura é um ponto do
        caminho entre duas soluções). A prioridade dos clientes, quando existe, vem de ``posicao``.

        Args:
            aberta: vetor ``(J,)`` com as facilidades a abrir.
            posicao: posição de onde se lê a prioridade dos clientes (ou só o bloco de abertura, ignorado).

        Returns:
            A solução e a sua aptidão ``(demanda não atendida, custo)``.

        """
        ordem = np.ascontiguousarray(self.representacao.ordem_clientes(posicao), dtype=np.int64)
        y, X, falta, custo = alocar(
            aberta,
            ordem,
            self._ordem_reparo,
            self._demandas,
            self._capacidades,
            self._custos_transporte,
            self._custos_fixos,
            self._custo_abrir,
            self._vizinhos,
            self._n_vizinhos,
        )
        return Solucao(y, X), (int(falta), int(custo))
