"""Lista tabu: a memória de curto prazo da Busca Tabu.

O que é proibido
----------------
Depois de aplicar um movimento, o seu **inverso** fica proibido por
``tamanho`` iterações: para N1 ``(c, f1, f2)``, o inverso é ``(c, f2, f1)``
(devolver a carga); para N2 ``(c1, c2, f1, f2)``, é ``(c1, c2, f2, f1)``. Isso
impede a busca de desfazer o passo que acabou de dar, que é o que a faria
voltar ao ótimo local de onde saiu (ciclagem).

Guardar movimentos, e não soluções inteiras, é a forma usual na Busca Tabu: é
barato (tuplas pequenas) e proíbe uma família de soluções "parecidas" com as
recentes, não só as idênticas.

Tamanho
-------
O padrão é 8, o valor do notebook do Renan. Uma lista curta intensifica (a busca
fica perto da região atual); uma longa diversifica. O tamanho é um parâmetro de
``busca_tabu`` (``algorithm.py``).
"""

from src.heuristics.neighborhoods.moves import Movimento, movimento_equivalente, movimento_inverso


class ListaTabu:
    """Lista tabu de tamanho fixo, com os inversos dos últimos movimentos aplicados.

    Um movimento é tabu se ele (ou, para N2, a sua forma equivalente) estiver na
    lista. Quando a lista enche, o movimento mais antigo sai.

    Attributes:
        tamanho: número máximo de movimentos guardados.
        itens: movimentos proibidos, do mais antigo para o mais recente.

    """

    def __init__(self, tamanho: int) -> None:
        """Cria a lista vazia.

        Args:
            tamanho: número máximo de movimentos guardados.

        """
        self.tamanho = tamanho
        self.itens: list[Movimento] = []

    def __len__(self) -> int:
        return len(self.itens)

    def registrar(self, movimento_aplicado: Movimento) -> None:
        """Proíbe o inverso do movimento que acabou de ser aplicado."""
        self.itens.append(movimento_inverso(movimento_aplicado))
        if len(self.itens) > self.tamanho:
            self.itens.pop(0)  # sai o mais antigo

    def eh_tabu(self, movimento: Movimento) -> bool:
        """``True`` se o movimento está proibido."""
        if movimento in self.itens:
            return True
        if len(movimento) == 4:
            return movimento_equivalente(movimento) in self.itens
        return False
