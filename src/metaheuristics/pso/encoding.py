"""Como a posição de uma partícula vira um vetor de abertura: chaves aleatórias ou PSO binário.

O bloco de abertura da posição (as ``J`` primeiras coordenadas) tem duas leituras:

- ``ChavesAleatorias`` (padrão): o decodificador sorteia cada facilidade aberta com probabilidade ``sig(x_j)``;
- ``AberturaBinaria`` (``codificacao.abertura_por_velocidade``, Kennedy e Eberhart, 1997): o bloco guarda o próprio
  bit, que a cada movimento é sorteado de novo com probabilidade ``sig(v_j)``.

O resto da posição (a prioridade dos clientes, se houver) é igual nas duas. Cada estratégia sabe sortear o enxame
inicial, posicionar uma solução, ajustar a posição depois do movimento e decodificá-la.
"""

import numpy as np
from numpy.typing import NDArray

from src.domain.solution import Solucao
from src.heuristics.decoder.decoder import Aptidao, Decodificador
from src.heuristics.decoder.representation import Representacao, sigmoide


class ChavesAleatorias:
    """Posição contínua; a abertura é sorteada pelo decodificador com ``P(abrir j) = sig(x_j)``."""

    def __init__(self, representacao: Representacao, decodificador: Decodificador) -> None:
        """Guarda a representação (dimensão, posição de uma solução) e o decodificador."""
        self.representacao = representacao
        self.decodificador = decodificador
        self.dimensao = representacao.dimensao
        self.J = representacao.inst.J

    def sortear(self, n: int, rng: np.random.Generator) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Posições em ``U(-4, 4)`` e velocidades em ``U(-1, 1)`` para ``n`` partículas."""
        x = rng.uniform(-4, 4, (n, self.dimensao))
        v = rng.uniform(-1, 1, (n, self.dimensao))
        return x, v

    def posicao_da_solucao(self, solucao: Solucao) -> NDArray[np.float64]:
        """Posição que decodifica de volta (com alta probabilidade) na própria solução."""
        return self.representacao.posicao_da_solucao(solucao)

    def apos_movimento(self, x: NDArray[np.float64], v: NDArray[np.float64], rng: np.random.Generator) -> None:
        """Ajusta a posição recém-movida (nada a fazer com chaves aleatórias)."""

    def decodificar(self, x: NDArray[np.float64], rng: np.random.Generator) -> tuple[Solucao, Aptidao]:
        """Solução e aptidão da posição ``x``."""
        return self.decodificador.decodificar(x, rng)


class AberturaBinaria(ChavesAleatorias):
    """PSO binário: o bloco de abertura guarda o bit (0 ou 1), sorteado a cada movimento com ``P = sig(v_j)``."""

    def sortear(self, n: int, rng: np.random.Generator) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Como nas chaves aleatórias, mas o bloco de abertura é um bit sorteado com probabilidade 1/2."""
        x, v = super().sortear(n, rng)
        x[:, : self.J] = (rng.random((n, self.J)) < 0.5).astype(float)
        return x, v

    def posicao_da_solucao(self, solucao: Solucao) -> NDArray[np.float64]:
        """A posição contínua da solução, com o bloco de abertura trocado pelo bit."""
        x = super().posicao_da_solucao(solucao)
        x[: self.J] = (x[: self.J] > 0).astype(float)
        return x

    def apos_movimento(self, x: NDArray[np.float64], v: NDArray[np.float64], rng: np.random.Generator) -> None:
        """Sorteia de novo cada bit de abertura com probabilidade ``sig(v_j)``."""
        x[: self.J] = (sigmoide(v[: self.J]) > rng.random(self.J)).astype(float)

    def decodificar(self, x: NDArray[np.float64], rng: np.random.Generator) -> tuple[Solucao, Aptidao]:
        """Decodifica com a abertura fixada pelos bits de ``x``."""
        return self.decodificador.decodificar_abertura(x[: self.J] > 0.5, x)
