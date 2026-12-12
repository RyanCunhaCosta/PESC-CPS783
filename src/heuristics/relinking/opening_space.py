r"""Path relinking sobre o vetor de abertura ``y`` (usado pelo PSO e pela Busca Tabu).

Ideia (Glover, Laguna e Martí, 2000): dadas duas boas soluções, uma de **origem** e uma **guia**, percorrer um caminho
que vai de uma à outra e avaliar as soluções intermediárias; entre soluções boas, o caminho entre elas costuma
passar por soluções ainda melhores.

Aqui o caminho é feito no vetor de abertura: partindo de ``y`` da origem, as facilidades em que as duas soluções
diferem são trocadas para o valor da guia, uma parte por vez, numa ordem sorteada. Cada ponto intermediário é
decodificado numa solução completa pelo decodificador do PSO (``Decodificador.decodificar_abertura``), que
cuida de capacidade, conflitos e da alocação dos clientes. Como o caminho pode ter centenas de passos, só até
``max_pontos`` pontos igualmente espaçados são avaliados.

O conjunto de soluções elite (``ArquivoElite``) guarda só o vetor ``y`` e a aptidão das melhores soluções
distintas vistas durante a busca; a guia é a melhor delas e a origem é sorteada entre as demais.
"""

import numpy as np
from numpy.typing import NDArray

Aptidao = tuple[int, int]
"""``(demanda não atendida, custo)``; menor é melhor, em ordem lexicográfica."""


class ArquivoElite:
    """As melhores soluções viáveis e distintas vistas até agora (só ``y`` e a aptidão).

    Attributes:
        tamanho: número máximo de soluções guardadas.
        itens: ``(aptidão, y)`` em ordem crescente de aptidão (o primeiro é o melhor).

    """

    def __init__(self, tamanho: int) -> None:
        """Cria o arquivo vazio.

        Args:
            tamanho: número máximo de soluções guardadas.

        """
        self.tamanho = tamanho
        self.itens: list[tuple[Aptidao, NDArray[np.bool_]]] = []

    def __len__(self) -> int:
        return len(self.itens)

    def oferecer(self, aptidao: Aptidao, y: NDArray[np.integer]) -> bool:
        """Guarda a solução se for viável, distinta das guardadas e melhor que a pior delas.

        Args:
            aptidao: aptidão da solução (só as viáveis, com demanda não atendida zero, entram).
            y: vetor de abertura da solução.

        Returns:
            ``True`` se a solução entrou.

        """
        if aptidao[0] > 0:
            return False
        if len(self.itens) >= self.tamanho and aptidao >= self.itens[-1][0]:
            return False
        aberta = y.astype(bool)
        for _, outro in self.itens:
            if np.array_equal(outro, aberta):
                return False
        self.itens.append((aptidao, aberta.copy()))
        self.itens.sort(key=lambda item: item[0])
        del self.itens[self.tamanho :]
        return True

    def melhor(self) -> tuple[Aptidao, NDArray[np.bool_]] | None:
        """A melhor solução guardada, ou ``None`` se o arquivo estiver vazio."""
        return self.itens[0] if self.itens else None

    def sortear_origem(self, rng: np.random.Generator) -> NDArray[np.bool_] | None:
        """Uma solução sorteada entre as guardadas, exceto a melhor (a guia); ``None`` se não houver."""
        if len(self.itens) < 2:
            return None
        return self.itens[int(rng.integers(1, len(self.itens)))][1]


def pontos_do_caminho(
    origem: NDArray[np.bool_], guia: NDArray[np.bool_], rng: np.random.Generator, max_pontos: int
) -> list[NDArray[np.bool_]]:
    """Pontos intermediários do caminho de ``origem`` a ``guia`` no vetor de abertura.

    Args:
        origem: ``y`` da solução de partida.
        guia: ``y`` da solução de chegada.
        rng: gerador da ordem em que as facilidades são trocadas.
        max_pontos: máximo de pontos intermediários devolvidos (igualmente espaçados no caminho).

    Returns:
        Os vetores ``y`` dos pontos, sem a origem e sem a guia. Vazio se as duas diferirem em menos de 2 facilidades.

    """
    diferentes = np.flatnonzero(origem != guia)
    n = diferentes.size
    if n < 2:
        return []
    rng.shuffle(diferentes)
    passos = np.unique(np.linspace(1, n - 1, num=min(max_pontos, n - 1)).astype(int))
    atual = origem.copy()
    pontos: list[NDArray[np.bool_]] = []
    feitos = 0
    for passo in passos:
        trocar = diferentes[feitos:passo]
        atual[trocar] = guia[trocar]
        feitos = int(passo)
        pontos.append(atual.copy())
    return pontos
