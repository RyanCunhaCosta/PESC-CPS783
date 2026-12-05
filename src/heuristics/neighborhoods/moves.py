"""Notação dos movimentos N1 e N2 e as operações sobre eles usadas pela lista tabu.

- N1, realocação: ``(c, f1, f2)``; ver ``relocation.py``.
- N2, troca: ``(c1, c2, f1, f2)``; ver ``swap.py``.
- N2_2, troca parcial: ``(c1, c2, f1, f2, q)``; ver ``partial_swap.py``.

Os movimentos são tuplas de inteiros (e não objetos) para que a pertinência na
lista tabu e a comparação sejam baratas e para manter a notação do notebook do Renan.
O tamanho da tupla diz o tipo: 3 posições é N1, 4 é N2 e 5 é N2_2 (a última posição é a quantidade trocada).
"""

Movimento = tuple[int, ...]
"""Um movimento N1 ``(cliente, origem, destino)``, N2 ``(cliente1, cliente2, fac1, fac2)`` ou N2_2 com a quantidade."""


def movimento_inverso(movimento: Movimento) -> Movimento:
    """Movimento que desfaz ``movimento`` (é ele que entra na lista tabu).

    Args:
        movimento: movimento N1 ``(c, f1, f2)``, N2 ``(c1, c2, f1, f2)`` ou N2_2 ``(c1, c2, f1, f2, q)``.

    Returns:
        ``(c, f2, f1)`` para N1, ``(c1, c2, f2, f1)`` para N2 e ``(c1, c2, f2, f1, q)`` para N2_2.

    """
    if len(movimento) == 3:
        c, f1, f2 = movimento
        return (c, f2, f1)
    if len(movimento) == 5:
        c1, c2, f1, f2, q = movimento
        return (c1, c2, f2, f1, q)
    c1, c2, f1, f2 = movimento
    return (c1, c2, f2, f1)


def movimento_equivalente(movimento: Movimento) -> Movimento:
    """Mesma troca N2 escrita com os clientes na ordem inversa.

    ``(c1, c2, f1, f2)`` e ``(c2, c1, f2, f1)`` descrevem a mesma troca (e, na troca parcial,
    ``(c1, c2, f1, f2, q)`` e ``(c2, c1, f2, f1, q)``).
    """
    if len(movimento) == 5:
        c1, c2, f1, f2, q = movimento
        return (c2, c1, f2, f1, q)
    c1, c2, f1, f2 = movimento
    return (c2, c1, f2, f1)
