r"""Representação da partícula: o que cada posição do vetor significa.

A posição de uma partícula é um vetor real com um ou dois blocos:

- posições $0, \dots, J-1$ (**abertura**): a facilidade $j$ é sorteada
  aberta com probabilidade $\sigma(x_j) = 1 / (1 + e^{-x_j})$;
- posições $J, \dots, J+I-1$ (**prioridade**, opcional): ordem de atendimento
  dos clientes; quem tem o maior valor escolhe facilidade antes.

**Abertura.** É o PSO binário de Kennedy e Eberhart (1997), o mesmo usado na aula
para a mochila: a posição é contínua, e o bit é sorteado com probabilidade dada
pela sigmoide. Posições muito positivas quase sempre abrem a facilidade, muito
negativas quase nunca; perto de zero, a decisão é aleatória.

**Prioridade.** São chaves aleatórias (*random keys*, Bean, 1994): ordenar os
clientes pelo valor da posição dá uma permutação, e qualquer vetor real é uma
permutação válida. Isso deixa o PSO buscar também a ordem em que o
decodificador atende os clientes, que é o que decide quem fica com a capacidade
das facilidades baratas e como os conflitos se resolvem.

**Sem prioridade (PSO-Y).** A partícula tem só o bloco de abertura e os clientes
são atendidos numa ordem fixa, da maior para a menor demanda (os mais difíceis
de encaixar primeiro). A busca fica restrita a escolher ``y``.

**Semente gulosa.** Uma partícula do enxame inicial é posicionada para
reproduzir a solução gulosa (``Representacao.posicao_da_solucao``), o que
garante que o PSO nunca termina pior que a construtiva.
"""

import numpy as np
from numpy.typing import NDArray

from src.domain.instance import Instance
from src.domain.solution import Solucao

POSICAO_ABERTA = 4.0
"""Valor da abertura para "quase certamente aberta" ($\\sigma(4) \\approx 0{,}98$)."""


def sigmoide(x: NDArray[np.float64]) -> NDArray[np.float64]:
    r"""Função logística $\sigma(x) = 1 / (1 + e^{-x})$."""
    return 1.0 / (1.0 + np.exp(-x))


class Representacao:
    """Layout da posição de uma partícula para uma instância.

    Attributes:
        inst: instância.
        usar_prioridade: se a posição tem o bloco de prioridade dos clientes.
        dimensao: tamanho da posição (``J`` ou ``J + I``).

    """

    def __init__(self, inst: Instance, usar_prioridade: bool, ordem_fixa: str = "demanda") -> None:
        """Prepara a representação.

        Args:
            inst: instância.
            usar_prioridade: ``True`` para incluir o bloco de prioridade.
            ordem_fixa: ordem de atendimento sem o bloco de prioridade: ``"demanda"`` (maior demanda primeiro) ou
                ``"custo"`` (cliente com o menor custo mínimo de transporte, ``min_j c_ij``, primeiro). A de custo
                imita a gulosa, que atende os clientes mais baratos antes.

        Raises:
            ValueError: se a ordem fixa for desconhecida.

        """
        self.inst = inst
        self.usar_prioridade = usar_prioridade
        self.dimensao = inst.J + inst.I if usar_prioridade else inst.J
        if ordem_fixa == "demanda":
            self._ordem_fixa = np.argsort(-inst.demandas, kind="stable")
        elif ordem_fixa == "custo":
            self._ordem_fixa = np.argsort(inst.custos_transporte.min(axis=1), kind="stable")
        else:
            raise ValueError(f"Ordem fixa desconhecida: {ordem_fixa}")

    def sortear_abertura(self, posicao: NDArray[np.float64], rng: np.random.Generator) -> NDArray[np.bool_]:
        """Sorteia ``y``: a facilidade ``j`` abre se ``sigmoide(x_j) > r``, ``r ~ U(0, 1)``."""
        return sigmoide(posicao[: self.inst.J]) > rng.random(self.inst.J)

    def ordem_clientes(self, posicao: NDArray[np.float64]) -> NDArray[np.int64]:
        """Ordem de atendimento: decrescente na prioridade, ou fixa (maior demanda primeiro)."""
        if self.usar_prioridade:
            return np.argsort(-posicao[self.inst.J :], kind="stable")
        return self._ordem_fixa

    def posicao_da_solucao(self, solucao: Solucao) -> NDArray[np.float64]:
        """Posição que reproduz (aproximadamente) uma solução conhecida.

        Abertura em ``POSICAO_ABERTA`` para as facilidades abertas e no
        oposto para as fechadas; prioridade decrescente (de +4 a -4) para os
        clientes com menor custo médio de transporte na solução.
        """
        inst = self.inst
        posicao = np.empty(self.dimensao)
        posicao[: inst.J] = np.where(solucao.y == 1, POSICAO_ABERTA, -POSICAO_ABERTA)
        if self.usar_prioridade:
            custo_medio = (solucao.X * inst.custos_transporte).sum(axis=1) / inst.demandas
            posicao[inst.J + np.argsort(custo_medio, kind="stable")] = np.linspace(
                POSICAO_ABERTA, -POSICAO_ABERTA, inst.I
            )
        return posicao
